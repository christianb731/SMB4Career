import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from src import smoke_review as smoke


class SmokeReviewTests(unittest.TestCase):
    def setUp(self):
        self.sid = "a" * 32
        root = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch.object(smoke.routes.pf, "PRIVATE", root))
        self.folder = root / "sessions" / self.sid
        self.frames = self.folder / "frames"
        self.frames.mkdir(parents=True)
        meta = dict(session=self.sid, game={"sha256": "b" * 64}, origin="guarded_manual",
                    capabilities=["local_game_bridge"])
        (self.folder / "session.json").write_text(json.dumps(meta))
        self.labels = {}
        vision = Mock()
        vision.classify.side_effect = lambda path: self.labels[path.name]
        self.enterContext(patch.object(smoke.routes, "Vision", return_value=vision))
        self.enterContext(patch.object(smoke.routes, "client", side_effect=AssertionError))

    def frame(self, label, state="menu"):
        name = f"{len(self.labels):06d}.png"
        (self.frames / name).touch()
        self.labels[name] = dict(template=label, state=state)
        return dict(png=name)

    def action(self, before, after=None, **overrides):
        req = dict(op="capture") if after is None else dict(op="input", buttons=["BACK"])
        key = before["png"]
        common = dict(session=self.sid, request=req, id=key)
        with (self.folder / "actions.jsonl").open("a") as log:
            print(json.dumps(dict(common, kind="requested")), file=log)
            row = dict(common, kind="result", ok=True, before=before, after=after or before,
                       dispatch="sent", released=True)
            row.update(overrides)
            print(json.dumps(row), file=log)

    def test_ordered_and_independent_pause(self):
        for label in smoke.STAGES[:-2]:
            self.action(self.frame(label))
        self.action(self.frame("nemesis-one-out"), self.frame("resume-offline"))
        self.assertIsNone(smoke.report(self.sid)["pause"])
        self.action(self.frame("resume-offline"))
        result = smoke.report(self.sid)
        self.assertEqual(result["missing"], [])
        self.assertEqual(result["pause"]["confirmation"], "000012.png")
        self.assertEqual(json.loads((self.folder / "smoke_review.json").read_text()), result)
        self.assertIn("(frames/000012.png)", (self.folder / "smoke_review.md").read_text())

    def test_failed_release_and_unassociated_blocker(self):
        self.action(self.frame("nemesis-one-out"), self.frame("resume-offline"), released=False)
        self.action(self.frame("resume-offline"))
        self.frame("blocked-online", "dialog")
        self.frame("play-offline")
        result = smoke.report(self.sid)
        self.assertIsNone(result["pause"])
        self.assertTrue(result["input_failures"])
        self.assertIn("play-offline", result["missing"])
        self.assertEqual(result["blocked_online"], ["000003.png"])

    def test_reject_unknown_or_out_of_order_and_flag_gap(self):
        self.action(self.frame("exhibition-offline"))
        self.action(self.frame("play-offline"))
        self.action(self.frame("exhibition-offline", "unknown"))
        self.action(self.frame("watch-unassigned"))
        (self.frames / "000003.png").unlink()
        result = smoke.report(self.sid)
        self.assertTrue(result["capture_gaps"])
        self.assertEqual([row["template"] for row in result["ordered"]], ["play-offline"])

    def test_guarded_paths(self):
        with self.assertRaises(ValueError):
            smoke.report("../escape")
        self.action(self.frame("play-offline"))
        (self.frames / "000000.png").unlink()
        (self.frames / "000000.png").symlink_to(self.folder / "session.json")
        result = smoke.report(self.sid)
        self.assertTrue(result["capture_gaps"])
        self.assertEqual(result["ordered"], [])
