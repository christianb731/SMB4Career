from contextlib import redirect_stdout
from copy import deepcopy
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from src import runner, compare
from src.telemetry import Timeline, check, identify

ROOT = Path(__file__).resolve().parents[1]
BASE = dict(experiment="B01",match="test",segment="1",pa="a")
A, B = (f"00000000-0000-4000-8000-{x:012d}" for x in (1,2))


class Observations(unittest.TestCase):
    def setUp(self):
        self.cfg = json.loads((ROOT/"config/diagnostics.json").read_text())
        self.cfg["target_guid"] = A
        self.t = Timeline(self.cfg)

    def send(self, **kwargs):
        return [r["kind"] for r in self.t.observe(BASE|kwargs,0)]

    def test_gap(self):
        self.send(mark="pa_started")
        self.send(pa="b",mark="pa_started")
        self.assertFalse(self.t.counts["B01"]["pa_completed"])
        self.assertEqual(len(self.t.open),2)

    def test_late(self):
        self.send(mark="pa_started",batter_guid=A)
        self.send(mark="pa_started",pa="b",batter_guid=B,score=[1,0])
        self.send(mark="pa_completed",batter_guid=A,score=[0,0],pa_outcome="single")
        self.assertEqual(self.t.prev["pa"],"b")
        self.assertEqual(len(self.t.open),1)
        self.assertEqual(self.t.counts["B01"]["batter_changed"],1)

    def test_late_across_pause_gap(self):
        self.send(mark="pa_started",batter_guid=A)
        self.send(mark="pa_started",pa="b",batter_guid=B)
        self.send(pa=None,paused=True)
        self.send(mark="pa_completed",batter_guid=A,pa_outcome="out")
        self.assertTrue(self.t.prev["paused"])
        self.assertIn("resumed",self.send(pa="b",paused=False))
        with self.assertRaises(ValueError):
            self.send(mark="pitch_released",pitch_id="3")

    def test_sampling(self):
        self.send(outs=0)
        self.assertEqual(self.send(outs=1),[])
        self.assertEqual(self.t.observe(BASE|{"outs":1},0.51)[0]["kind"],"snapshot")
        self.assertEqual(self.t.observe(BASE|{"outs":1},1.1),[])

    def test_no_inference(self):
        self.send(connected=True,controller="P1",inputs=["swing"])
        events=self.send(connected=False,controller="P1",inputs=[])
        self.assertIn("controller_disconnected",events)
        self.assertNotIn("control_changed",events)
        self.assertIsNone(self.t.prev["control"])
        self.send(control="cpu",control_evidence="synthetic")
        self.assertIn("control_changed",self.send(control="human",control_evidence="synthetic"))

    def test_target(self):
        self.assertEqual(identify(check(BASE|{"batter_name":"name"}),A),"unavailable")
        for field in ["defense","runners","bench"]:
            self.assertEqual(identify(check(BASE|{field:{"1":A}}),A),field+"/1")
        with self.assertRaises(ValueError):
            self.send(batter_guid=A,bench={"1":A})

    def test_sim_change(self):
        self.send(mark="pa_started",simulation="first",batter_guid=A)
        events=self.send(mark="pa_started",simulation="second",batter_guid=B)
        self.assertNotIn("batter_changed",events)
        self.assertEqual(len(self.t.open),2)
        with self.assertRaises(ValueError):
            self.send(simulation="first")

    def test_conflict(self):
        self.send(mark="pa_started",batter_guid=A)
        with self.assertRaises(ValueError):
            self.send(mark="pa_completed",batter_guid=B,pa_outcome="out")
        self.assertEqual(len(self.t.open),1)

    def test_replay(self):
        self.send(replay=False,batter_guid=A)
        self.assertIn("replay_started",self.send(replay=True,batter_guid=B))
        with self.assertRaises(ValueError):
            self.send(replay=True,mark="pa_completed",pa_outcome="walk")
        self.assertIn("replay_ended",self.send(replay=False,batter_guid=A))
        self.assertEqual(self.t.counts["B01"]["batter_changed"],0)

    def test_bad_input(self):
        for kwargs in [dict(outs=4),dict(balls=True),dict(control="cpu"),dict(defense={"a":A,"b":A}),
                       dict(pitcher_guid="???"),dict(score=[0]),dict(mark="pitch_released")]:
            with self.assertRaises(ValueError):
                self.send(**kwargs)

    def test_wrong_config(self):
        for item in [dict(events=["none"]),dict(mode="ranked"),dict(sampling_hz=0),
                     dict(modules=["patch"]),dict(experiments=self.cfg["experiments"]*2)]:
            with self.assertRaises(ValueError):
                Timeline(deepcopy(self.cfg)|item)

    def test_rewind(self):
        self.send(score=[3,1])
        with self.assertRaises(ValueError):
            self.send(score=[2,1])
        self.assertEqual(self.send(segment="2",score=[0,0]),["snapshot"])

    def test_file(self):
        with tempfile.TemporaryDirectory() as d, redirect_stdout(io.StringIO()):
            folder=Path(d)/"fixture"
            code=runner.run(self.cfg,folder,ROOT/"tests/fixtures/observations.jsonl")
            self.assertEqual(code,1)
            data=json.loads((folder/"session.json").read_text())
            self.assertEqual(data["duplicates"],1)
            self.assertEqual(data["events"]["pitch_released"],2)
            self.assertEqual(data["events"]["paused"],1)
            self.assertEqual(data["events"]["pa_completed"],3)
            self.assertEqual(data["events"]["half_changed"],1)
            self.assertTrue(data["missing"])
            self.assertIsNone(data["game"])
            self.assertTrue((folder/"events.csv").exists())
            times=[json.loads(l)["ns"] for l in (folder/"events.jsonl").read_text().splitlines()]
            self.assertEqual(times,sorted(times))
            groups=compare.compare([folder])[0]["groups"]
            self.assertEqual(sum(g["appearances"] for g in groups),3)
            self.assertEqual(sum(g["appearances"] for g in groups if "unknown_owner" in g["flags"]),2)

    def test_guarded_mock(self):
        from contextlib import nullcontext
        report = dict(build_id="mock",sha256="mock",file_version="mock")
        with tempfile.TemporaryDirectory() as d, redirect_stdout(io.StringIO()), patch.object(
                runner.pf,"live_guard",return_value=nullcontext(report)),patch.object(
                runner,"live_lines",return_value=[None,json.dumps(BASE|{"mark":"pa_started"})]):
            folder = Path(d)/"toy"
            cfg = deepcopy(self.cfg)
            cfg["screenshots"] = False
            cfg["experiments"] = cfg["experiments"][:1]
            cfg["experiments"][0]["expected"]={"pa_started":1}
            self.assertEqual(runner.run(cfg,folder),1)
            data=json.loads((folder/"session.json").read_text())
            self.assertEqual(data["metrics"]["polls"],1)
            self.assertIn("missing ruling",data["missing"][0])

    def test_failure(self):
        with tempfile.TemporaryDirectory() as d, redirect_stdout(io.StringIO()):
            source = Path(d)/"bad.jsonl"
            source.write_text("bad json\n"+json.dumps(BASE)+"\n")
            for policy,expected in (("stop",0),("continue",1)):
                folder=Path(d)/policy
                self.assertEqual(runner.run(self.cfg|{"failure":policy},folder,source),2)
                data=json.loads((folder/"session.json").read_text())
                self.assertEqual(data["events"].get("snapshot",0),expected)
                self.assertIn("JSONDecodeError",data["errors"][0])

    def test_guard_blocks_input(self):
        with tempfile.TemporaryDirectory() as d, redirect_stdout(io.StringIO()), patch.object(
                runner.pf,"live_guard",side_effect=RuntimeError("blocked")),patch.object(runner,"live_lines") as stream:
            self.assertEqual(runner.run(self.cfg,Path(d)/"blocked"),2)
            stream.assert_not_called()
