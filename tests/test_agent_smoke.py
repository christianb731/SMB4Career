"""Offline checks for the detached agent launcher. Nothing is launched."""
import json
import os
import time
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from src import agent_smoke as a


class AgentSmokeTests(TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.bridge = self.root / "bridge"
        self.bridge.mkdir(mode=0o700)
        self.enterContext(patch.object(a.bridge, "root", return_value=self.bridge))
        self.enterContext(patch.object(a.pf, "ROOT", self.root))
        self.enterContext(patch.object(a.pf, "PRIVATE", self.root))
        self.process = self.enterContext(patch.object(a.pf, "process_state", return_value="not_seen"))
        self.popen = self.enterContext(patch.object(a.subprocess, "Popen"))
        self.popen.return_value.pid = os.getpid()

    def test_start_detaches_with_closed_stdin(self):
        state = a.start()
        args, kwargs = self.popen.call_args
        self.assertEqual(args[0][1:4], ["-m", "src.agent_smoke", "supervise"])
        self.assertEqual(args[0][-1], "")
        self.assertTrue(kwargs["start_new_session"])
        self.assertEqual(kwargs["stdin"].name, os.devnull)
        self.assertEqual(state["ticks"], a.start_ticks(os.getpid()))
        self.assertEqual(json.loads((self.bridge / a.STATE).read_text())["pid"], os.getpid())
        self.assertEqual((self.bridge / a.STATE).stat().st_mode & 0o777, 0o600)

    def test_refuses_second_run_active_marker_and_visible_game(self):
        a.start()
        with self.assertRaisesRegex(RuntimeError, "already running"):
            a.start()
        (self.bridge / a.STATE).unlink()
        (self.bridge / "current.json").write_text(json.dumps(dict(session="s", active=True, nonce="x")))
        with self.assertRaisesRegex(RuntimeError, "marker is active"):
            a.start()
        (self.bridge / "current.json").unlink()
        self.process.return_value = "running"
        with self.assertRaisesRegex(RuntimeError, "SMB4"):
            a.start()
        self.assertEqual(self.popen.call_count, 1)

    def test_reused_pid_is_not_alive(self):
        self.assertFalse(a.alive(dict(pid=os.getpid(), ticks=-1)))
        self.assertFalse(a.alive(None))

    def test_status_reports_new_session_without_nonce(self):
        (self.bridge / "current.json").write_text(json.dumps(dict(session="old", active=False, nonce="x")))
        a.start()
        (self.bridge / "current.json").write_text(json.dumps(dict(session="new", active=True, nonce="secret")))
        actions = self.root / "sessions/new/actions.jsonl"
        actions.parent.mkdir(parents=True)
        actions.write_text('{"op": "wait"}\n')
        report = a.status()
        self.assertTrue(report["running"] and report["new_session"])
        self.assertEqual(report["last_actions"], ['{"op": "wait"}'])
        self.assertNotIn("secret", json.dumps(report))

    def test_wait_returns_when_run_has_exited(self):
        (self.bridge / a.STATE).write_text(json.dumps(dict(pid=os.getpid(), ticks=-1, log="x.log")))
        self.assertFalse(a.wait(30, interval=0)["running"])

    def actions(self, session, rows, age):
        path = self.root / "sessions" / session / "actions.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("".join(json.dumps(r) + "\n" for r in rows))
        stamp = time.time() - age
        os.utime(path, (stamp, stamp))
        return path

    def test_route_idle_needs_a_trailing_result_and_quiet_log(self):
        done = [{"kind": "requested"}, {"kind": "result"}]
        self.assertTrue(a.route_idle(self.actions("s", done, 30), time.time()))
        self.assertFalse(a.route_idle(self.actions("s", done, 2), time.time()))
        waiting = done + [{"kind": "requested"}]
        self.assertFalse(a.route_idle(self.actions("s", waiting, 300), time.time()))
        self.assertFalse(a.route_idle(self.root / "missing.jsonl", time.time()))

    def run_supervisor(self, polls, session=None, age=30, quiet_s=600):
        child = self.popen.return_value
        child.poll.side_effect = [None] * polls + [0] * 5
        child.returncode = 0
        if session:
            (self.bridge / "current.json").write_text(json.dumps(dict(session=session, active=True)))
            self.actions(session, [{"kind": "requested"}, {"kind": "result"}], age)
        sent = []
        with patch.object(a, "notify", side_effect=lambda kind, **v: sent.append(kind)), \
             patch.object(a.time, "sleep"):
            a.supervise(str(self.root / "run.log"), "old", quiet_s=quiet_s)
        return sent

    def test_supervisor_notifies_start_idle_and_done(self):
        self.assertEqual(self.run_supervisor(3, session="new"), ["start", "idle", "done"])
        args = self.popen.call_args[0][0]
        self.assertEqual(args[1:], ["-m", "src.bridge", "auto-smoke"])

    def test_supervisor_warns_when_agent_goes_quiet(self):
        self.assertEqual(self.run_supervisor(3, session="new", age=900),
                         ["start", "idle", "quiet", "done"])

    def test_supervisor_reports_refused_start(self):
        (self.root / "run.log").write_text("Bridge stopped: Need one Steam profile configured for Offline Mode\n")
        self.assertEqual(self.run_supervisor(1), ["start", "refused"])
