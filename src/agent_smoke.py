"""Start and watch the authorized auto-smoke run without holding an agent's shell.

The run is `python3 -m src.bridge auto-smoke` in its own session, with stdin
closed and output in a private log, so an agent's tool timeout, Ctrl+C or exit
cannot signal it. All launch guards stay in the bridge. Stop it with
`python3 -m src.bridge stop`.

A small supervisor owns the bridge process and sends desktop notifications so the
operator knows when to keep hands off, when the automatic steps have finished, when
the agent has gone quiet and when the game has been released.
"""
import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone

from . import bridge, preflight as pf

STATE = "agent_smoke.json"
IDLE_S = 10        # no new action row after a result: the route has stopped
QUIET_S = 600      # stopped route with no agent bridge command for this long

MESSAGES = dict(
    start=("SMB4 test starting", "Claude is running the game. Please don't touch the mouse or "
           "keyboard until you get the 'done' notification."),
    idle=("SMB4 automatic steps finished", "Claude is reviewing the result. The game stays open "
          "for review. Please keep hands off."),
    quiet=("SMB4: is Claude still there?", "Claude hasn't used the game for {minutes} minutes. "
           "This is not a time limit; Claude may be waiting for your answer. If Claude has "
           "stopped responding in your terminal, stop safely with: python3 -m src.bridge stop"),
    done=("SMB4 test: Claude is done with the game", "The game is released. You can use the "
          "computer again."),
    refused=("SMB4 test did not start", "{reason}"),
)


def state_path():
    return bridge.root() / STATE


def start_ticks(pid):
    """Process start time in clock ticks, or None if the PID is gone."""
    try:
        stat = (pf.Path("/proc") / str(pid) / "stat").read_text()
    except OSError:
        return None
    return int(stat.rsplit(")", 1)[1].split()[19])


def alive(state):
    return bool(state) and start_ticks(state["pid"]) == state["ticks"]


def load():
    try:
        return json.loads(state_path().read_text())
    except (OSError, ValueError):
        return None


def current():
    try:
        data = json.loads((bridge.root() / "current.json").read_text())
    except (OSError, ValueError):
        return {}
    return dict(session=data.get("session"), active=data.get("active"))


def start():
    previous = load()
    if alive(previous):
        raise RuntimeError(f"Auto-smoke already running as PID {previous['pid']}")
    if current().get("active"):
        raise RuntimeError("Bridge marker is active. Review that session before starting another")
    if pf.process_state() != "not_seen":
        raise RuntimeError("SMB4 is running or host processes are not visible")
    before = current().get("session")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    log = bridge.root() / f"agent-smoke-{stamp}.log"
    with open(log, "ab") as out, open(os.devnull, "rb") as null:
        os.chmod(log, 0o600)
        child = subprocess.Popen([sys.executable, "-m", "src.agent_smoke", "supervise", str(log),
                                  before or ""],
                                 cwd=pf.ROOT, stdin=null, stdout=out, stderr=subprocess.STDOUT,
                                 start_new_session=True, close_fds=True)
    state = dict(pid=child.pid, ticks=start_ticks(child.pid), log=str(log.relative_to(pf.ROOT)),
                 started_utc=stamp, before=before)
    path = state_path()
    path.write_text(json.dumps(state))
    os.chmod(path, 0o600)
    return state


def notify(kind, **values):
    """Best-effort desktop notification. Never let it affect the run."""
    title, body = MESSAGES[kind]
    print(f"notify {kind}: {body.format(**values)}", flush=True)
    urgency = "critical" if kind in ("start", "quiet") else "normal"
    try:
        subprocess.run(["notify-send", "-a", "SMB4 test", "-u", urgency, "-i", "applications-games",
                        title, body.format(**values)], timeout=10, check=False,
                       stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError):
        pass


def route_idle(path, now, idle_s=IDLE_S):
    """True when the newest action row is a result and nothing followed for idle_s.

    While the route runs, each result is followed by the next request within
    milliseconds, and long waits show as an open request.
    """
    try:
        lines = path.read_text(errors="replace").splitlines()
        last = json.loads(lines[-1]) if lines else None
        age = now - path.stat().st_mtime
    except (OSError, ValueError):
        return False
    return bool(last) and last.get("kind") == "result" and age >= idle_s


def supervise(log, before=None, interval=2.0, quiet_s=QUIET_S):
    before = before or None
    notify("start")
    child = subprocess.Popen([sys.executable, "-m", "src.bridge", "auto-smoke"], cwd=pf.ROOT,
                             stdin=subprocess.DEVNULL, close_fds=True)
    session, idle_sent, last_alert = None, False, 0.0
    while child.poll() is None:
        time.sleep(interval)
        marker = current()
        if session is None and marker.get("session") not in (None, before):
            session = marker["session"]
        if session is None:
            continue
        actions = pf.PRIVATE / "sessions" / session / "actions.jsonl"
        now = time.time()
        if not idle_sent:
            if route_idle(actions, now):
                notify("idle")
                idle_sent = True
            continue
        try:
            touched = actions.stat().st_mtime
        except OSError:
            continue
        if now - max(touched, last_alert) >= quiet_s:
            notify("quiet", minutes=int((now - touched) // 60))
            last_alert = now
    code = child.returncode
    if session is None:
        lines = [line for line in tail(pf.Path(log), 20) if line.strip() and not line.startswith("notify")]
        notify("refused", reason=(lines[-1] if lines else f"bridge exited with code {code}")[:200])
    else:
        notify("done")
    return code


def tail(path, lines):
    try:
        return path.read_text(errors="replace").splitlines()[-lines:]
    except OSError:
        return []


def status(lines=5):
    state = load() or {}
    marker = current()
    session = marker.get("session")
    report = dict(running=alive(state), pid=state.get("pid"), log=state.get("log"),
                  started_utc=state.get("started_utc"), session=session,
                  new_session=bool(state and session) and session != state.get("before"),
                  bridge_active=marker.get("active"), game_process=pf.process_state())
    if state.get("log"):
        report["log_tail"] = tail(pf.ROOT / state["log"], lines)
    if report["new_session"]:
        report["last_actions"] = [line[:400] for line in
                                  tail(pf.PRIVATE / "sessions" / session / "actions.jsonl", lines)]
    return report


def wait(timeout, interval=5.0):
    """Return when the run exits or the timeout passes, whichever is first."""
    deadline = time.monotonic() + timeout
    while alive(load()) and time.monotonic() < deadline:
        time.sleep(interval)
    return status()


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("start")
    sub.add_parser("status").add_argument("--lines", type=int, default=5)
    sub.add_parser("wait").add_argument("--timeout", type=float, default=540)
    sup = sub.add_parser("supervise", help=argparse.SUPPRESS)
    sup.add_argument("log")
    sup.add_argument("before", nargs="?", default="")
    args = p.parse_args(argv)
    if args.cmd == "supervise":
        return supervise(args.log, args.before)
    try:
        result = (start() if args.cmd == "start" else
                  status(args.lines) if args.cmd == "status" else wait(args.timeout))
    except (RuntimeError, OSError, ValueError) as error:
        print(f"Agent smoke refused: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
