import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from src import desktop


class DesktopTests(unittest.TestCase):
    def setUp(self):
        private = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch.object(desktop.preflight, "PRIVATE", private))
        self.enterContext(patch.object(desktop.sys.stdin, "isatty", return_value=True))
        self.state = self.enterContext(patch.object(desktop.preflight, "process_state", return_value="not_seen"))
        self.run_batch = self.enterContext(patch.object(desktop.runner, "run"))
        self.prompt = self.enterContext(patch("builtins.input"))
        self.enterContext(patch.object(desktop.preflight, "load", return_value={}))

    def test_unavailable_or_running(self):
        for state in ("unknown", "running"):
            self.state.return_value = state
            self.assertEqual(desktop.main(), 2)
        self.prompt.assert_not_called()
        self.run_batch.assert_not_called()

    def test_declined(self):
        self.prompt.side_effect = ["yes"] * 3 + ["y"]
        self.assertEqual(desktop.main(), 2)
        self.run_batch.assert_not_called()

    def test_cleanup(self):
        self.prompt.side_effect = ["yes"] * 4
        self.run_batch.side_effect = KeyboardInterrupt
        self.assertEqual(desktop.main(), 2)
        self.assertFalse(self.run_batch.call_args.kwargs["env"].exists())
