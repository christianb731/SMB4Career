"""Local SMB4-only automation CLI. Run the guarded host in a desktop terminal."""
import argparse
import json
import os
from pathlib import Path
import re
import signal
import stat
import sys
from tempfile import NamedTemporaryFile
import time
from uuid import uuid4

from . import desktop, preflight as pf, runner

MAX_REQUEST = 128 * 1024


def publish(path, data):
    """Publish a complete JSON object atomically, never following a destination link."""
    with NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as stream:
        json.dump(data, stream, allow_nan=False)
    Path(stream.name).replace(path)


def read(path, limit=MAX_REQUEST):
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as src:
        info = os.fstat(src.fileno())
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
                or info.st_size > limit or info.st_nlink != 1):
            raise ValueError("Invalid local message")
        data = json.loads(src.read(limit), parse_constant=runner.reject_number,
                          parse_float=runner.finite_float)
        if not isinstance(data, dict):
            raise ValueError("Expected JSON object")
        return data


def secure_dir(path):
    info = path.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise ValueError("Bridge requires owner-only directories")
    return path


def root():
    secure_dir(pf.PRIVATE)
    path = pf.PRIVATE / "bridge"
    path.mkdir(mode=0o700, exist_ok=True)
    return secure_dir(path)


class Channel:
    def __init__(self, session):
        self.session = session
        self.path = root() / session
        self.path.mkdir(mode=0o700)
        self.nonce = uuid4().hex
        self.active = True
        self.last = 0
        self.heartbeat(force=True)

    def heartbeat(self, force=False):
        now = time.monotonic()
        if force or now - self.last > 1:
            self.last = now
            publish(root() / "current.json", dict(session=self.session, nonce=self.nonce,
                                                  updated=now, active=self.active))

    def take(self):
        self.heartbeat()
        claim = self.path / "claimed"
        try:
            (self.path / "request.json").replace(claim)
        except FileNotFoundError:
            return None
        try:
            data = read(claim)
            if set(data) != {"nonce","created","request"} or data["nonce"] != self.nonce:
                raise ValueError("Stale or replayed command")
            if type(data["created"]) not in (int,float) or not 0 <= time.monotonic()-data["created"] < 8:
                raise ValueError("Command expired")
            if not isinstance(data["request"], dict):
                raise ValueError("Invalid command")
            return data["request"]
        finally:
            claim.unlink(missing_ok=True)

    def reply(self, result):
        reply = self.path / (self.nonce+".json")
        self.nonce = uuid4().hex
        self.heartbeat(force=True)
        publish(reply,result)

    def close(self):
        self.active = False
        self.heartbeat(force=True)


def client(request, timeout=130):
    current = read(root()/"current.json")
    sid, nonce = current["session"],current["nonce"]
    if not all(re.fullmatch("[0-9a-f]{32}",s) for s in (sid,nonce)):
        raise ValueError("Invalid session")
    path = secure_dir(root()/sid)
    if not current["active"]:
        raise RuntimeError("No active bridge")
    if request == {"op":"stop"}:
        (path/"STOP").touch(mode=0o600,exist_ok=True)
        return {"ok":True, "stop_requested":True, "release_confirmed":False}
    if not 0 <= time.monotonic()-current["updated"] < 5:
        raise RuntimeError("Bridge heartbeat missing")
    if (path/"STOP").exists():
        raise RuntimeError("Stopped. Restart from desktop for new authorization.")
    # One outstanding command. Never retry a timed out dispatch.
    import fcntl
    fd = os.open(path/"client.lock",os.O_WRONLY|os.O_CREAT|os.O_NOFOLLOW,0o600)
    try:
        fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if (path/"request.json").exists() or read(root()/"current.json")["nonce"] != nonce:
            raise RuntimeError("Concurrent command, inspect session first")
        payload = dict(nonce=nonce, created=time.monotonic(), request=request)
        if len(json.dumps(payload,allow_nan=False))>MAX_REQUEST:
            raise ValueError("Command too large")
        publish(path/"request.json",payload)
        reply = path/(nonce+".json")
        end = time.monotonic()+timeout
        while time.monotonic() < end:
            if reply.is_file():
                return read(reply, 4*1024*1024)
            time.sleep(.08)
        (path/"STOP").touch(mode=0o600)
        raise TimeoutError("Unknown dispatch status. Stop requested. Inspect action log.")
    finally:
        os.close(fd)


def diagnose():
    import importlib.util
    import shutil
    from .game_window import desktop_probe
    from .game_input import pad_backend
    result = {"host_process_check":pf.process_state(), "session":os.getenv("XDG_SESSION_TYPE"),
              "desktop":os.getenv("XDG_CURRENT_DESKTOP"),
              "display":desktop_probe(),
              "packages": {n:importlib.util.find_spec(n) is not None for n in
                           ("evdev","cv2","PIL","numpy")},
              "commands":{n:bool(shutil.which(n)) for n in
                          ("magick","import","wmctrl","xprop","xdpyinfo","steam","tesseract")},
              "pad_backend":pad_backend(),
              "uinput_exists":Path("/dev/uinput").exists(),
              "uinput_writable":os.access("/dev/uinput",os.W_OK),
              "input_visible":Path("/dev/input").is_dir()}
    return result


def host(args, *, unattended=False):
    from .automation import Automation
    if (args.ready or args.smoke) and not args.launch:
        raise ValueError("--ready and --smoke require --launch")
    if args.smoke and args.pad:
        raise ValueError("The reviewed smoke route uses keyboard prompts")
    report = diagnose()
    print(json.dumps(report,indent=2),flush=True)
    publish(root()/"desktop-probe.json",dict(utc=pf.now().isoformat(),**report))
    if report["host_process_check"] != "not_seen" or (not unattended and not sys.stdin.isatty()):
        raise RuntimeError("Start in a desktop terminal with SMB4 closed")
    if not report["display"]["ready"]:
        raise RuntimeError("Desktop probe failed. See display error above.")
    if not all(report["commands"][key] for key in ("wmctrl","xprop","import","magick","xdpyinfo","steam")):
        raise RuntimeError("Missing desktop dependency. See above.")
    print("This session authorizes local SMB4 launch, window capture, focus, offline controls and graceful close.")
    print("Emergency stop: python3 -m src.bridge stop or Ctrl+C here. Keep this terminal open.")
    if args.smoke:
        print("Replay offline Nemesis at Moose through the first out and pause. Leave the game focused.")
    if args.ready or args.smoke:
        print("After launch, check the EA READY prompt twice, press A once and capture the result.")
    if args.pad:
        if not report["uinput_writable"] or not report["pad_backend"]:
            raise RuntimeError("Virtual pad unavailable. See docs/GAME_INPUT.md.")
        if input("Dedicated game session, no other controller consumers or desktop bindings? [yes/no] ") != "yes":
            return 2
    if args.record_device is not None:
        if input(f"Allow explicit short recordings of gamepad event{args.record_device} only? [yes/no] ")!="yes":
            return 2
    if not unattended and input("Authorize the SMB4-only bridge for this session? [yes/no] ") != "yes":
        return 2
    signal.signal(signal.SIGTERM, interrupt)
    signal.signal(signal.SIGINT, interrupt)
    driver = Automation(args.launch,args.pad,args.record_device,Channel,report,
                        ready=args.ready or args.smoke, smoke=args.smoke)
    return desktop.main(automation=driver, unattended=unattended)


def interrupt(signum, frame):
    raise KeyboardInterrupt(signal.Signals(signum).name)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd",required=True)
    sub.add_parser("auto-smoke", help="authorized offline keyboard Exhibition without terminal prompts")
    h = sub.add_parser("host")
    h.add_argument("--launch",action="store_true")
    h.add_argument("--ready",action="store_true",help="press A once at the reviewed EA READY prompt")
    h.add_argument("--smoke",action="store_true",help="run the calibrated offline keyboard Exhibition")
    h.add_argument("--pad",action="store_true")
    h.add_argument("--record-device",type=int)
    for op in ("doctor","status","capture","activate","launch","close","stop","finish",
               "release","connect","disconnect","results","telemetry_start","telemetry_stop"):
        sub.add_parser(op)
    sub.add_parser("send").add_argument("json")
    sub.add_parser("run").add_argument("file",type=Path)
    args = p.parse_args()
    try:
        if args.cmd=="auto-smoke":
            return host(argparse.Namespace(launch=True, ready=True, smoke=True, pad=False,
                                           record_device=None), unattended=True)
        if args.cmd=="host":
            return host(args)
        if args.cmd=="doctor":
            print(json.dumps(diagnose(),indent=2))
            return 0
        if args.cmd=="run":
            request = read(args.file)
        elif args.cmd=="send":
            request = json.loads(args.json)
        else:
            request = dict(op=args.cmd)
        result = client(request)
        print(json.dumps(result,indent=2))
        return 0 if result.get("ok") else 2
    except (ValueError,OSError,RuntimeError,KeyError,TypeError,ImportError,EOFError,KeyboardInterrupt) as exc:
        print(f"Bridge stopped: {exc or type(exc).__name__}",file=sys.stderr)
        return 2


if __name__=="__main__":
    sys.exit(main())
