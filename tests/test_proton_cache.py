import os
from pathlib import Path
import tempfile
import unittest

from src import preflight


class TestProtonCache(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_cache_names_and_size_limit(self):
        limit = 16 * 1024 * 1024
        for name in ("vkd3d-proton.cache", "vkd3d-proton.cache.write"):
            with self.subTest(name=name):
                path = self.root / name
                path.write_bytes(b"VKS\x04")
                self.assertTrue(preflight.proton_cache(path))
                with path.open("r+b") as cache:
                    cache.truncate(limit)
                self.assertTrue(preflight.proton_cache(path))
                with path.open("ab") as cache:
                    cache.write(b"x")
                self.assertFalse(preflight.proton_cache(path))

    def test_rejects_other_names(self):
        for name in ("VKD3D-proton.cache", "vkd3d-proton.cache.WRITE",
                     "vkd3d-proton.cache.bak", "other-vkd3d-proton.cache"):
            with self.subTest(name=name):
                path = self.root / name
                path.write_bytes(b"VKS\x04")
                self.assertFalse(preflight.proton_cache(path))

    def test_rejects_invalid_headers(self):
        path = self.root / "vkd3d-proton.cache"
        for header in (b"", b"VKS", b"VKS\x03", b"xVKS\x04", b"MZ\x00\x00"):
            with self.subTest(header=header):
                path.write_bytes(header)
                self.assertFalse(preflight.proton_cache(path))

    def test_requires_regular_file_without_symlink(self):
        path = self.root / "vkd3d-proton.cache.write"
        self.assertFalse(preflight.proton_cache(path))
        path.mkdir()
        self.assertFalse(preflight.proton_cache(path))
        path.rmdir()
        target = self.root / "vkd3d-proton.cache"
        target.write_bytes(b"VKS\x04")
        path.symlink_to(target)
        self.assertFalse(preflight.proton_cache(path))
        path.unlink()
        os.mkfifo(path)
        self.assertFalse(preflight.proton_cache(path))
