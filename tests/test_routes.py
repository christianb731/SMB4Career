import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock,patch
from src import routes


class Routes(TestCase):
    def setUp(self):
        root=Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch.object(routes.pf,"PRIVATE",root))
        self.sid="1"*32
        self.folder=root/"sessions"/self.sid
        (self.folder/"frames").mkdir(parents=True)
        self.meta=dict(session=self.sid,game={"sha256":"2"*64},origin="guarded_manual",
                       capabilities=["local_game_bridge"])
        (self.folder/"session.json").write_text(json.dumps(self.meta))
        self.a=dict(kind="result",ok=True,dispatch="sent",released=True,id="test",
                    request=dict(op="input",buttons=["A"],before="title"),
                    before=dict(png="000000.png"),after=dict(png="000001.png"))
        for k in ("before","after"):
            (self.folder/"frames"/self.a[k]["png"]).touch()

    def test_review(self):
        self.assertEqual(routes.review(self.sid)[0],self.folder)
        with self.assertRaises(ValueError):
            routes.review("../")
        with self.assertRaises(ValueError):
            routes.image(self.folder,"../x.png")
        self.meta["origin"]="file_unverified"
        (self.folder/"session.json").write_text(json.dumps(self.meta))
        with self.assertRaises(ValueError):
            routes.review(self.sid)

    def test_draft(self):
        (self.folder/"actions.jsonl").write_text(json.dumps(self.a))
        v=Mock()
        one=dict(state="title",template="start")
        two=dict(state="main_menu",template="play")
        v.classify.side_effect=[one,two]
        r=routes.reviewed_route(self.folder,v,["test"])
        self.assertEqual(r["steps"][0]["before"],"title")
        self.assertEqual(r["steps"][1]["template"],"play")
        for bad in (one,dict(state="unknown",template=None),dict(state="dialog",template="terms")):
            v.classify.side_effect=[one,bad]
            with self.assertRaises(ValueError):
                routes.reviewed_route(self.folder,v,["test"])
