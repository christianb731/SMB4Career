from datetime import UTC, datetime
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from src.steam_captures import gather


class SteamCaptures(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.private = self.home / "private"
        self.sid = "a" * 32
        self.record = self.private / "sessions" / self.sid / "session.json"
        self.record.parent.mkdir(parents=True)
        self.meta = dict(session=self.sid, origin="guarded_manual",
                         game=dict(build_id="1", sha256="abc", file_version="1"),
                         start="2026-01-01T00:00:00+00:00")
        self.record.write_text(json.dumps(self.meta))
        self.out = self.private / "review" / self.sid
        self.now = datetime(2026, 1, 1, 0, 0, 10, tzinfo=UTC)
        self.remote = self.home / ".local/share/Steam/userdata/123/760/remote"

    def capture(self, name, offset, app="1487210"):
        path = self.remote / app / "screenshots" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(name.encode())
        stamp = self.now.timestamp() + offset
        os.utime(path, (stamp, stamp))
        return path

    def run_import(self):
        return gather(self.sid, self.private, self.home, self.now)

    def test_window_and_conflict(self):
        self.capture("before.jpg", -11)
        self.capture("first.JPG", -10)
        self.capture("last.png", 0)
        self.capture("future.jpg", 1)
        self.capture("other.png", -5, "42")
        self.capture("text.txt", -5)
        self.assertEqual(self.run_import(), 2)
        self.assertEqual(self.run_import(), 2)
        index = json.loads((self.out / "index.json").read_text())
        self.assertEqual({(self.out / name).read_bytes() for name in index},
                         {b"first.JPG", b"last.png"})
        self.assertNotIn("123/", str(index))
        (self.remote / "1487210/screenshots/last.png").unlink()
        self.assertEqual(self.run_import(), 2)
        self.meta["end"] = "2026-01-01T00:00:05+00:00"
        self.record.write_text(json.dumps(self.meta))
        self.assertEqual(self.run_import(), 2)
        target = next(self.out.glob("*.jpg"))
        target.write_bytes(b"different")
        with self.assertRaises(ValueError):
            self.run_import()
        self.assertEqual(target.read_bytes(), b"different")

    def test_guard(self):
        with self.assertRaises(ValueError):
            gather("../", self.private, self.home, self.now)
        for change in (dict(game=None), dict(origin="file_unverified"), dict(session="x")):
            self.record.write_text(json.dumps(self.meta | change))
            with self.assertRaises((ValueError, TypeError)):
                self.run_import()
        self.record.unlink()
        with self.assertRaises(FileNotFoundError):
            self.run_import()

    def test_links(self):
        path = self.capture("one.jpg", -1)
        link = path.with_name("two.jpg")
        link.symlink_to(path)
        with self.assertRaises(ValueError):
            self.run_import()
        link.unlink()
        self.out.parent.mkdir(exist_ok=True)
        (self.out / "index.json").symlink_to(self.record)
        with self.assertRaises(ValueError):
            self.run_import()
