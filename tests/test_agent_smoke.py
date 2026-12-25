"""Offline checks for the detached agent launcher. Nothing is launched."""
import json
import os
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
        self.assertEqual(args[0][-3:], ["-m", "src.bridge", "auto-smoke"])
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
