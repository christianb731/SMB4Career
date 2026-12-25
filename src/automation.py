"""Guard-scoped SMB4 actions. No general command or desktop execution interface."""
from collections import Counter
import json
from pathlib import Path
import subprocess
import time
from uuid import uuid4

from . import preflight as pf
from .game_input import Gamepad, Keyboard, validate
from .game_window import Window
from .game_vision import Vision, STATES, difference


class Stopped(RuntimeError):
    pass


def number(value, lower, upper):
    if type(value) not in (int,float) or not lower <= value <= upper:
        raise ValueError(f"Expected number from {lower} to {upper}")
    return value


SIMPLE = set("status launch activate capture release connect disconnect close finish results telemetry_start telemetry_stop".split())
FIELDS = {op:set() for op in SIMPLE} | {
    "input":{"buttons","axes","hold_ms","delay_ms","before","expect","template","timeout_s"},
    "wait":{"expect","timeout_s","template"},
    "record":{"seconds"},
    "experiment":{"id","match","segment","steps"},
    "sequence":{"steps"},
    "recover":{"before","expect","buttons","timeout_s","template"},
}
UNSAFE = {"dialog","unknown","loading"}


def validate_action(req, nested=False):
    if not isinstance(req,dict) or not isinstance(req.get("op"),str):
        raise ValueError("Expected action object")
    op = req["op"]
    if op not in FIELDS or set(req)-{"op"}-FIELDS[op]:
        raise ValueError("Unsupported operation or parameters")
    if nested and op not in {"input","wait","capture","recover"}:
        raise ValueError("Only input, wait, capture and recovery steps allowed")
    if op in ("sequence","experiment"):
        steps = req.get("steps")
        if not isinstance(steps,list) or not 1 <= len(steps) <= 128:
            raise ValueError("Expected 1 to 128 steps")
        for step in steps:
            validate_action(step,True)
        if op=="experiment":
            for key in ("id","match","segment"):
                if not isinstance(req.get(key),str) or not 1 <= len(req[key]) <= 64:
                    raise ValueError("Experiment needs id, match and segment")
    if op in ("input","recover"):
        if not isinstance(req.get("before"),str) or req["before"] not in STATES-UNSAFE:
            raise ValueError("A reviewed source state is required")
        validate(req.get("buttons",[]),req.get("axes",{}))
        number(req.get("hold_ms",100),1,5000)
        number(req.get("delay_ms",300),0,5000)
        if op=="recover" and (req["before"]!="pause" or req.get("buttons")!=["B"]):
            raise ValueError("Only a single back action from recognized pause is supported")
    if "expect" in req or op in ("wait","recover") or (nested and op=="input"):
        if not isinstance(req.get("expect"),str) or req["expect"] not in STATES-{"unknown","dialog"}:
            raise ValueError("Expected a known destination state")
    if "template" in req:
        label = req["template"]
        if op == "wait" and isinstance(label, list):
            if not 1 <= len(label) <= 8 or not all(isinstance(t, str) and t for t in label):
                raise ValueError("Expected one to eight template labels")
        elif not isinstance(label, str) or not label:
            raise ValueError("Expected template label")
    number(req.get("timeout_s",5),.1,60)
    if op=="record":
        number(req.get("seconds"),.2,30)


class Automation:
    def __init__(self, launch, pad, record_device, channel_factory, probe, *, ready=False, smoke=False):
        self.offline_root = None
        self.autostart = launch
        self.ready = ready
        self.smoke = smoke
        self.pad = pad
        self.record_device = record_device
        self.channel_factory = channel_factory
        self.probe = probe
        self.device = None
        self.telemetry = True
        self.pending = []
        self.metrics = Counter()
        self.done = False
        self.launched = False
        self.last_frame = None
        self.current = None
        self.frame_count = 0
        self.frames_bytes = 0
        self.context = None
        self.start = None
        self.launcher = None

    def log(self, **data):
        row = dict(session=self.folder.name, utc=pf.now().isoformat(),
                   elapsed_ms=round(1000*(time.monotonic()-self.start)), **data)
        with (self.folder/"actions.jsonl").open("a") as log:
            print(json.dumps(row,allow_nan=False),file=log,flush=True)
        self.pending.append(row)

    def check(self):
        self.channel.heartbeat()
        if (self.channel.path/"STOP").exists():
            raise Stopped("Emergency stop requested")
        if time.monotonic() >= self.end:
            raise Stopped("Session time limit reached")
        if time.monotonic() >= self.deadline:
            raise TimeoutError("Action deadline reached")
        self.health.sample(time.monotonic(), self.window._identity)

    def focus(self):
        self.check()
        state = self.window.check()
        self.check()
        return state

    def sleep(self, seconds, held=False):
        until = time.monotonic()+seconds
        while time.monotonic() < until:
            self.check()
            if held:
                self.focus()
            time.sleep(max(0,min(.025,until-time.monotonic())))

    def snap(self, error=False):
        if not error:
            self.check()
        if self.frames_bytes > 768*1024**2:
            raise RuntimeError("Capture budget exhausted")
        path = self.frames / f"{self.frame_count:06d}.png"
        self.frame_count += 1
        self.window.capture(path)
        self.frames_bytes += path.stat().st_size
        visual = self.vision.classify(path)
        self.last_frame = dict(visual,png=path.name,utc=pf.now().isoformat())
        return self.last_frame

    def wait(self, seconds, expect=None, template=None, startup=False, captures=None):
        until = time.monotonic()+seconds
        message = "No matching frame"
        while True:
            self.check()
            try:
                frame = self.snap()
            except (RuntimeError,OSError) as exc:
                if not startup:
                    raise
                message = str(exc)
            else:
                if captures is not None:
                    captures.append(frame["png"])
                if time.monotonic()>until:
                    raise TimeoutError("Capture exceeded wait timeout")
                if frame["state"]=="dialog" and not startup:
                    raise RuntimeError("Unexpected dialog")
                allowed = template if isinstance(template, list) else [template]
                if (not expect or frame["state"]==expect) and (not template or frame["template"] in allowed):
                    return frame
                if template == "ea-ready" and frame["state"] not in {"unknown", "loading"}:
                    raise RuntimeError("Startup passed the reviewed READY prompt")
                message = f"Observed {frame['state']}, expected {expect}"
            if time.monotonic() >= until:
                raise TimeoutError(message)
            self.sleep(1.5 if template == "ea-ready" else .55 if startup else .15)

    def release(self, disconnect=False):
        if self.device:
            device = self.device
            if disconnect:
                self.device = None
                device.close()
            else:
                device.release()

    def connect(self):
        if self.device:
            raise RuntimeError("Input already connected")
        self.device = Gamepad() if self.pad else Keyboard(self.window.key)

    def shutdown(self):
        try:
            self.release(True)
        except Exception as exc:
            self.log(kind="release_failed",error=str(exc))
        finally:
            self.channel.close()

    def launch(self, row):
        if self.launched or pf.process_state() != "not_seen":
            raise RuntimeError("Launch already requested or game status unsafe")
        if self.pad and not self.device:
            self.connect()
        if self.offline_root:
            from .unattended import offline
            offline(self.offline_root)
        self.launched = True
        self.launcher = subprocess.Popen(["steam","-applaunch",pf.APP],stdin=subprocess.DEVNULL,
                                         stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        row["dispatch"] = "steam_invoked"
        row["after"] = self.wait(85,startup=True)
        row["window"] = self.focus()

    def startup_prompt(self, launch):
        """One opt-in startup step. Only an explicit smoke run continues."""
        if not self.ready or not launch["ok"] or self.done:
            return
        if launch["after"]["state"] not in {"unknown", "loading", "title"}:
            return
        self.deadline = min(self.end, time.monotonic() + 90)
        matched = self.action(dict(op="wait", expect="title", template="ea-ready", timeout_s=60))
        if not matched["ok"] or self.done:
            print("READY prompt unavailable. Inspect the private frames.", flush=True)
            return
        # input captures and validates a fresh frame and rechecks foreground focus.
        result = self.action(dict(op="input", before="title", template="ea-ready",
                                  buttons=["A"], hold_ms=120, delay_ms=1400, timeout_s=12))
        print("READY dispatch", result["dispatch"], result.get("error", "review next frame"), flush=True)
        return result

    def operate(self, req, row):
        op = req["op"]
        if op=="launch":
            self.launch(row)
        elif op=="status":
            row["process"] = pf.process_state()
            row["backend"] = "gamepad" if self.pad else "keyboard"
            row["connected"] = self.device is not None
            row["desktop"] = self.probe
            if row["process"]=="running":
                row["window"] = self.window.status()
        elif op=="finish":
            if pf.process_state()!="not_seen":
                raise RuntimeError("Exit SMB4 normally before ending the session")
            self.done = True
        elif op=="results":
            row["metrics"] = dict(self.metrics)
            row["telemetry_counts"] = self.timeline.counts
            row["latest_frame"] = self.last_frame
        elif op in ("telemetry_start","telemetry_stop"):
            self.telemetry = op=="telemetry_start"
        elif op in ("disconnect","release"):
            self.release(op=="disconnect")
        elif op=="connect":
            self.connect()
        elif op=="activate":
            self.window.activate()
            row["window"] = self.focus()
            row["after"] = self.snap()
        elif op in ("sequence","experiment"):
            if op=="experiment":
                if req["id"] not in self.timeline.counts:
                    raise ValueError("Unknown experiment ID")
                self.context = dict(experiment=req["id"],match=req["match"],segment=req["segment"])
            row["steps"] = []
            for step in req["steps"]:
                self.check()
                child = self.action(step,parent=row["id"])
                row["steps"].append(child["id"])
                if not child["ok"]:
                    raise RuntimeError("Sequence stopped: "+child["error"])
            row["after"] = self.last_frame
        else:
            row["window"] = self.focus()
            if op=="wait":
                row["wait_frames"] = []
                row["after"] = self.wait(req.get("timeout_s",5),req["expect"],req.get("template"),
                                         captures=row["wait_frames"])
                return
            row["before"] = before = self.snap()
            if op=="capture":
                row["after"] = before
                return
            if op=="record":
                if self.record_device is None:
                    raise RuntimeError("Recording device was not authorized at startup")
                from .game_record import record
                output = self.folder/(row["id"]+".json")
                row["recording"] = output.name
                row["summary"] = record(self.record_device,req["seconds"],self.focus,self.snap,output)
                row["after"] = self.snap()
                return
            if op=="close":
                self.release(True)
                self.window.close_game()
                row["dispatch"] = "close_requested"
                until = time.monotonic()+5
                while time.monotonic()<until and pf.process_state()=="running":
                    self.sleep(.2)
                if pf.process_state()!="not_seen":
                    raise RuntimeError("Close not confirmed. Check game for an exit dialog.")
                row["exit_observed"] = True
                return
            if before["state"]!=req["before"] or ("template" in req and before["template"]!=req["template"]):
                raise RuntimeError("Unexpected screen or selection. No input sent.")
            if not self.device:
                raise RuntimeError("Connect the authorized backend first")
            if op=="recover":
                row["recovery_attempts"] = 1
            self.focus()
            if self.offline_root:
                from .unattended import offline
                offline(self.offline_root)
            row["dispatch"] = "attempted"
            pressed = time.monotonic()
            try:
                if (self.smoke and not self.pad and req.get("buttons") in (["LEFT"], ["RIGHT"])
                        and req.get("hold_ms") == 120 and not req.get("axes")):
                    row["paired_arrow"] = True
                    self.window.menu_arrow(req["buttons"][0].title())
                    row["dispatch"] = "sent"
                    row["released"] = True
                else:
                    try:
                        self.device.send(req.get("buttons",[]),req.get("axes",{}))
                        row["dispatch"] = "sent"
                        self.sleep(req.get("hold_ms",100)/1000,held=True)
                    finally:
                        self.release()
                        row["released"] = True
            finally:
                row["dispatch_interval_ms"] = round((time.monotonic()-pressed)*1000)
            self.sleep(req.get("delay_ms",300)/1000)
            row["after"] = after = self.wait(req.get("timeout_s",5),req.get("expect"))
            row["frame_delta"] = difference(self.frames/before["png"], self.frames/after["png"])
            row["visual_transition"] = before["state"]!=after["state"]

    def action(self, req, parent=None):
        start = time.monotonic()
        previous = self.last_frame
        row = dict(id=uuid4().hex,parent=parent,request=req,context=self.context,
                   dispatch="not_sent",received=None,responded=None,
                   expected=req.get("expect"),expectation_met=None,window=None,
                   before=None,after=None,telemetry_before=self.timeline.prev,
                   recovery_attempts=0,ok=False)
        self.log(kind="requested",id=row["id"],request=req,parent=parent)
        try:
            validate_action(req)
            self.check()
            self.operate(req,row)
            if row["expected"]:
                row["expectation_met"] = row["after"]["state"]==row["expected"]
            row["ok"] = True
        except (Exception,KeyboardInterrupt) as exc:
            row.update(error=f"{type(exc).__name__}: {exc}",timeout=isinstance(exc,TimeoutError))
            if row["expected"]:
                row["expectation_met"] = False
            try:
                self.release(True)
            except Exception as release_error:
                row["release_error"] = str(release_error)
            if self.last_frame is not previous:
                row["after"] = self.last_frame
            if isinstance(exc,(Stopped,KeyboardInterrupt)):
                self.done = True
            elif self.launched and not row.get("steps"):
                try:
                    row["error_frame"] = self.snap(error=True)
                except Exception as capture_error:
                    row["capture_error"] = str(capture_error)
        row["duration_ms"] = round(1000*(time.monotonic()-start))
        row["telemetry_after"] = self.timeline.prev
        self.metrics["completed" if row["ok"] else "failed"] += 1
        self.log(kind="result",**row)
        return row

    def stream(self, folder, report, cfg, timeline):
        from .host_health import HostHealth

        self.folder = folder
        self.frames = folder/"frames"
        self.frames.mkdir(mode=0o700)
        self.timeline = timeline
        self.window = Window(Path(report["install_dir"]))
        self.vision = Vision(pf.PRIVATE/"templates"/report["sha256"])
        if self.smoke:
            from .exhibition import plan, steps
            smoke_steps = steps(*plan(cfg, self.vision.folder))
            self.context = dict(experiment="SMOKE", match="M1", segment="offline-keyboard")
        self.start = time.monotonic()
        self.health = HostHealth(folder, self.start)
        self.deadline = self.end = self.start + cfg["duration_s"]
        self.channel = self.channel_factory(folder.name)
        print(f"Bridge active {folder.name}. Emergency stop with Ctrl+C.",flush=True)
        try:
            if not self.pad:
                self.connect()
            first = self.autostart
            automatic = None
            tick = 0
            while not self.done:
                self.deadline = self.end
                self.check()
                try:
                    req = {"op":"launch"} if first else automatic or self.channel.take()
                except (ValueError,OSError,TypeError,KeyError,RecursionError) as exc:
                    self.log(kind="rejected",error=str(exc))
                    self.channel.reply({"ok":False,"error":"Rejected local message"})
                    req = None
                if req is not None:
                    self.deadline = min(self.end,time.monotonic()+115)
                    result = self.action(req)
                    if first:
                        ready = self.startup_prompt(result)
                        if self.smoke and ready and ready["ok"]:
                            automatic = next(smoke_steps)
                    elif automatic:
                        automatic = None
                        if result["ok"]:
                            try:
                                automatic = smoke_steps.send(result)
                            except StopIteration:
                                print("Review the pause captures and PA evidence.", flush=True)
                    else:
                        self.channel.reply(result)
                    first = False
                    print(f"{req.get('op')}: {result.get('error','complete')}",flush=True)
                while self.pending:
                    event = self.pending.pop(0)
                    yield event
                    frame = event.get("after")
                    if (self.telemetry and self.context and frame and event.get("kind")=="result"
                            and not event.get("steps")):
                        yield json.dumps(dict(**self.context,phase=frame["state"],note="Visual observation "
                                             +event["id"]+" "+frame["png"]))
                if time.monotonic()>=tick:
                    yield None
                    tick = time.monotonic()+1/cfg["sampling_hz"]
                time.sleep(.05)
        finally:
            self.shutdown()
            summary = dict(session=folder.name,metrics=dict(self.metrics),backend="pad" if self.pad else "keyboard",
                           frames=self.frame_count,verified_handoffs=0,live_acceptance="requires evidence review")
            (folder/"automation.json").write_text(json.dumps(summary,indent=2)+"\n")
            print("Bridge closed. If SMB4 is still running, exit normally.",flush=True)
