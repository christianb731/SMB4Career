import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from src import game_record


class RecordingTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "trace.json"
        self.now = 0
        self.guard = Mock()
        self.snapshot = Mock(return_value=dict(state="menu", template="menu", png="first.png"))
        self.pad = Mock()
        self.pad.sample.return_value = ([], {})
        fake_time = Mock()
        fake_time.monotonic.side_effect = lambda: self.now
        fake_time.sleep.side_effect = self.advance
        for target, value in (("time", fake_time), ("RecordPad", Mock(return_value=self.pad))):
            replacement = patch.object(game_record, target, value)
            replacement.start()
            self.addCleanup(replacement.stop)

    def advance(self, seconds):
        self.now += seconds

    def run_recording(self, seconds):
        return game_record.record(2, seconds, self.guard, self.snapshot, self.path)

    def test_record_steps_and_snapshot_transitions(self):
        self.pad.sample.side_effect = [([], {}), (["A"], {"RX": 0.5}), (["A"], {"RX": 0.5})]
        self.snapshot.side_effect = [dict(state="menu"), dict(state="unknown")]
        result = self.run_recording(.06)
        trace = json.loads(self.path.read_text())
        self.assertTrue(result["unknown"])
        self.assertEqual(result["steps"], 2)
        self.assertEqual(self.path.stat().st_mode & 0o777, 0o600)
        self.assertEqual(trace["replay"], dict(op="sequence", steps=[
            dict(op="input", buttons=[], axes={}, hold_ms=20, delay_ms=0,
                 before="menu", expect="menu"),
            dict(op="input", buttons=["A"], axes={"RX": .5}, hold_ms=40, delay_ms=0,
                 before="menu", expect="unknown"),
        ]))
        self.pad.close.assert_called_once()

    def test_long_neutral_wait_is_split(self):
        summary = self.run_recording(11)
        steps = json.loads(self.path.read_text())["replay"]["steps"]
        self.assertEqual([step["hold_ms"] for step in steps], [5000, 5000, 1000])
        self.assertGreater(summary["snapshots"], 2)

    def test_keep_oversized_trace_for_review(self):
        self.pad.sample.side_effect = lambda: ([], {"LX": self.now / 5})
        result = self.run_recording(3)
        self.assertTrue(result["exceeds_step_limit"])
        self.assertGreater(result["steps"], 128)

    def test_stop_on_guard_failure(self):
        self.guard.side_effect = [None, None, None, RuntimeError("lost focus")]
        with self.assertRaisesRegex(RuntimeError, "lost focus"):
            self.run_recording(2)
        self.pad.sample.assert_called_once()
        self.pad.close.assert_called_once()
        trace = json.loads(self.path.read_text())
        self.assertFalse(trace["complete"])
        self.assertEqual(trace["error"], "lost focus")
        self.assertNotIn("replay", trace)

    def test_old_recording_preserved(self):
        self.path.write_text("old")
        with self.assertRaises(FileExistsError):
            self.run_recording(1)
        self.assertEqual(self.path.read_text(), "old")
        game_record.RecordPad.assert_not_called()

    def test_bound_duration_before_device_access(self):
        for seconds in (True, -1, 0, 31, float("nan"), "1"):
            with self.assertRaises(ValueError):
                self.run_recording(seconds)
        game_record.RecordPad.assert_not_called()
