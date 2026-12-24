import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from src import automation
from src.host_health import HostHealth


class HealthTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.proc = self.folder / "proc"
        self.proc.mkdir()
        self.health = HostHealth(self.folder, 50, self.proc)
        self.identity = (35, "134", 100)

    def rows(self):
        return [json.loads(line) for line in self.health.path.read_text().splitlines()]

    def test_sampling_interval_and_private_fields(self):
        (self.proc / "meminfo").write_text("MemAvailable: 200 kB\nSwapFree: 15 kB\n")
        (self.proc / "vmstat").write_text("oom_kill 7\n")
        (self.proc / "pressure").mkdir()
        (self.proc / "pressure/memory").write_text("some avg10=2.00\nfull avg10=0.54 total=123\n")
        process = self.proc / "35"
        process.mkdir()
        (process / "status").write_text("Name: private\nVmRSS: 56 kB\nVmSwap: 3 kB\n")
        (process / "stat").write_text("35 (name) extra) " + "0 " * 19 + "134")
        self.health.sample(50, None)
        self.health.sample(51.999, self.identity)
        self.health.sample(52, self.identity)
        self.health.sample(54, (35, "135", 100))
        host = dict(session=self.folder.name, MemAvailable_kB=200, SwapFree_kB=15,
                    oom_kill=7, memory_full_avg10=0.54)
        self.assertEqual(self.rows(), [
            dict(host, elapsed_ms=0),
            dict(host, elapsed_ms=2000, VmRSS_kB=56, VmSwap_kB=3),
            dict(host, elapsed_ms=4000),
        ])
        self.assertEqual(self.health.path.stat().st_mode & 0o777, 0o600)

    def test_partial_proc_and_unwritable_destination(self):
        (self.proc / "meminfo").write_text("MemAvailable: unknown kB\nSwapFree: 0 kB")
        (self.proc / "vmstat").write_text("oom_kill unknown")
        self.health.path.mkdir()
        self.health.sample(50, self.identity)
        self.health.path.rmdir()
        self.health.sample(52, self.identity)
        self.assertEqual(self.rows(), [dict(session=self.folder.name, elapsed_ms=2000, MemAvailable_kB=None,
                                           SwapFree_kB=0, oom_kill=None, memory_full_avg10=None)])

    def test_emergency_stop_precedes_sampling(self):
        host = automation.Automation(False, False, None, None, {})
        host.channel = Mock(path=self.folder)
        host.health = Mock()
        host.window = Mock(_identity=self.identity)
        host.deadline = host.end = 70
        with patch.object(automation.time, "monotonic", return_value=51):
            host.check()
            (self.folder / "STOP").touch()
            with self.assertRaises(automation.Stopped):
                host.check()
        host.health.sample.assert_called_once_with(51, self.identity)
