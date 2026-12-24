from pathlib import Path
import tempfile
from unittest import TestCase
from unittest.mock import patch

from src import observer, runner


class ObserverTests(TestCase):
    def test_host_changes_and_png(self):
        with tempfile.TemporaryDirectory() as d, patch.object(observer.pf, "PRIVATE",Path(d)), patch.object(
                observer,"devices",side_effect=[{},{"js1":"pad"},{},None]):
            o=observer.Observer({"sampling_hz":2,"screenshots":True})
            self.assertEqual(list(o.poll()),[("host_sample",{"joysticks":{}})])
            (o.path/"game.png").write_bytes(b"\x89PNG\r\n\x1a\n")
            events = dict(o.poll())
            self.assertIn("host_connected",events)
            self.assertNotIn("capture",events)
            events = dict(o.poll())
            self.assertIn("host_disconnected",events)
            name = runner.attachment(events["capture"]["file"],Path(d),1)
            self.assertTrue((Path(d)/name).is_file())
            self.assertEqual(list(o.poll()),[("host_sample",{"joysticks":None})])
            with self.assertRaises(ValueError):
                runner.attachment("../capture-1.png",Path(d),2)
