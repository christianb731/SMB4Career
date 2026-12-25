"""Start and watch the authorized auto-smoke run without holding an agent's shell.

The run is `python3 -m src.bridge auto-smoke` in its own session, with stdin
closed and output in a private log, so an agent's tool timeout, Ctrl+C or exit
cannot signal it. All launch guards stay in the bridge. Stop it with
`python3 -m src.bridge stop`.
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
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    log = bridge.root() / f"agent-smoke-{stamp}.log"
    with open(log, "ab") as out, open(os.devnull, "rb") as null:
        os.chmod(log, 0o600)
        child = subprocess.Popen([sys.executable, "-m", "src.bridge", "auto-smoke"],
                                 cwd=pf.ROOT, stdin=null, stdout=out, stderr=subprocess.STDOUT,
                                 start_new_session=True, close_fds=True)
    state = dict(pid=child.pid, ticks=start_ticks(child.pid), log=str(log.relative_to(pf.ROOT)),
                 started_utc=stamp, before=current().get("session"))
    path = state_path()
    path.write_text(json.dumps(state))
    os.chmod(path, 0o600)
    return state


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
    args = p.parse_args(argv)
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
