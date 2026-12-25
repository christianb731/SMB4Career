"""Offline fixtures for the dedicated desktop smoke entry point."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from src import bridge, unattended as u


class UnattendedTests(TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        for folder in ("config", "logs", "userdata/1/config"):
            (self.root / folder).mkdir(parents=True)
        self.pref = self.root / "config/loginusers.vdf"
        self.pref.write_text('"WantsOfflineMode" "1"')
        self.log = self.root / "logs/connection_log.txt"
        self.log.write_text("[time] [Logged Off, 0, 0]")
        self.cfg = self.root / "userdata/1/config/localconfig.vdf"
        self.cfg.write_text('"' + u.pf.APP + '" { "LastPlayed" "1" "cloud" { } }')
        self.enterContext(patch.object(u.pf, "libraries", return_value=([self.root], [])))
        self.inventory = dict(errors=[], unexpected_files=[], game_process="not_seen",
                              sha256="test", reference_metadata_match=True)
        self.env = dict(expected_sha256="test")

    def test_nested_profile_and_launch_options(self):
        self.assertEqual(u.check(self.env, self.inventory), self.root)
        self.cfg.write_text(self.cfg.read_text()[:-1] + '"LaunchOptions" "other" }')
        with self.assertRaisesRegex(RuntimeError, "launch options"):
            u.check(self.env, self.inventory)

    def test_conflicting_or_unknown_steam_state(self):
        for state in ("Logged On", "Logging On", "Connecting", "Disconnected"):
            self.log.write_text("[time] [Logged Off, 0, 0]\n[time] [" + state + ", 0, 0]")
            with self.assertRaises(RuntimeError):
                u.offline(self.root)
        self.log.write_text("[time] [Logged Off, 0, 0]")
        self.pref.write_text('"WantsOfflineMode" "0"')
        with self.assertRaises(RuntimeError):
            u.offline(self.root)

    def test_inventory_mismatch(self):
        for key, value in (("sha256", "changed"), ("unexpected_files", ["other"]),
                           ("game_process", "unknown"), ("reference_metadata_match", False)):
            with patch.dict(self.inventory, {key: value}), self.assertRaises(RuntimeError):
                u.check(self.env, self.inventory)

    def test_fixed_route(self):
        with patch("sys.argv", ["bridge", "auto-smoke"]), patch.object(bridge, "host") as host:
            bridge.main()
            args = host.call_args.args[0]
            self.assertTrue(host.call_args.kwargs["unattended"])
            self.assertTrue(args.launch and args.smoke and args.ready)
            self.assertFalse(args.pad)
            self.assertIsNone(args.record_device)
