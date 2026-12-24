import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from src import bridge_report as br


class ReportTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.sid = "a" * 32
        self.folder = self.root / "sessions" / self.sid
        self.folder.mkdir(parents=True)
        self.enterContext(patch.object(br.pf, "PRIVATE", self.root))
        self.meta = self.folder / "session.json"
        self.meta.write_text(json.dumps(dict(session=self.sid, origin="guarded_manual")))
        self.log = self.folder / "actions.jsonl"

    def append(self, name, **row):
        with (self.folder / name).open("a") as file:
            print(json.dumps(dict(session=self.sid, **row)), file=file)

    def review(self):
        folder = br.report(self.sid)
        with (folder / "automation_actions.csv").open() as stream:
            data = list(csv.DictReader(stream))
        return (folder / "automation_report.md").read_text(), data

    def test_blocked(self):
        text, rows = self.review()
        self.assertEqual(rows, [])
        self.assertIn("blocked preflight", text)
        self.assertIn("No actions", text)

    def test_partial(self):
        self.append("actions.jsonl", kind="requested", id="one",
                    request={"op":"sequence", "steps":[{"op":"capture"}]})
        with self.log.open("a") as stream:
            stream.write('{"session":')
        text, rows = self.review()
        self.assertIn("missing result", text)
        self.assertIn("step 1 missing", text)
        self.assertIn("incomplete actions.jsonl", text)
        self.assertEqual(rows[0]["dispatch"], "unknown")

    def test_dispatch_and_visual_evidence(self):
        frames = self.folder / "frames"
        frames.mkdir()
        (frames / "000004.png").touch()
        self.append("actions.jsonl", kind="requested", id="two", elapsed_ms=7,
                    request={"op":"input", "buttons":["A"]})
        self.append("actions.jsonl", kind="result", id="two", duration_ms=500,
                    dispatch="sent", received=None, visual_transition=True, timeout=True,
                    recovery_attempts=1, ok=False, error="deadline",
                    before={"state":"batting", "png":"../bad.png"},
                    after={"state":"pause", "png":"000004.png"})
        self.append("events.jsonl", kind="pa_completed")
        text, rows = self.review()
        self.assertIn("Recorded pa_completed events: 1", text)
        self.assertIn("Pause menu capture. Frame candidates: two", text)
        self.assertIn("Acceptance pending", text)
        self.assertIn("timeouts: 1", text)
        self.assertIn("deadline", text)
        self.assertNotIn("../bad", text)
        self.assertEqual(rows[0]["received"], "unknown")
        self.assertEqual(rows[0]["visual_transition"], "True")
        self.assertEqual(rows[0]["after_png"], "frames/000004.png")

    def test_paths_and_origin(self):
        with self.assertRaises(ValueError):
            br.report("../" + self.sid)
        self.log.symlink_to(self.meta)
        with self.assertRaises(ValueError):
            br.report(self.sid)
        self.meta.write_text(json.dumps(dict(session=self.sid, origin="file_unverified")))
        with self.assertRaisesRegex(ValueError, "Guarded"):
            br.report(self.sid)
