import json
from datetime import timedelta
import os
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch

from src import preflight as p


class TestPreflight(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        for context in (
            patch.object(p, "LOCK", root/"test.lock"),
            patch.object(p, "PRIVATE", root/"private"),
            patch.object(p, "process_state", return_value="not_seen"),
            patch.object(p.shutil, "which", return_value="fake"),
            patch.object(Path, "home", return_value=root),
            patch.dict(os.environ, DISPLAY="test"),
        ):
            context.start()
            self.addCleanup(context.stop)
        self.env = p.load(p.DEFAULT_ENV)
        self.config = root/"test.json"
        self.exp = {"mode": "offline_exhibition", "experiments": [{"id": "B01"}]}
        primary = root/".local/share/Steam/steamapps"
        primary.mkdir(parents=True)
        (primary/"libraryfolders.vdf").write_text(f'"path" "{root}/secondary"')
        apps = root/"secondary/steamapps"
        self.game = apps/"common/SMB"
        (self.game/"D3D12/assets").mkdir(parents=True)
        (self.game/"steam_api64.dll").touch()
        self.manifest = apps/f"appmanifest_{p.APP}.acf"
        self.manifest.write_text('"appid" "1487210"\n"StateFlags" "4"\n"installdir" "SMB"\n"buildid" "17068112"')
        prefix = apps/"compatdata"/p.APP
        profiles = prefix/"pfx/drive_c/users/steamuser/AppData/Local/Metalhead/Super Mega Baseball 4"
        self.source = profiles/"123"
        self.source.mkdir(parents=True)
        (self.source/"master.sav").write_bytes(b"stub")
        (prefix/"version").write_text("version")
        exe = self.game/p.EXE
        data = bytearray(256)
        data[:2] = b"MZ"
        struct.pack_into("<I", data, 60, 80)
        data[80:86] = b"PE\0\0\x64\x86"
        info = "VS_VERSION_INFO\0FileVersion\0\0" "1.0.67709.0\0".encode("utf-16-le")
        struct.pack_into("<H", data, 100, 6+len(info))
        data[106:106+len(info)] = info
        exe.write_bytes(data)
        self.env.update(expected_sha256=p.digest(exe), backup_id=p.backup(self.source)["backup_id"])
        self.env["attestation"] = dict.fromkeys(self.env["attestation"], True)
        self.env["attestation"]["checked_at_utc"] = p.now().isoformat()
        self.config.write_text(json.dumps(self.env))

    def test_guard_holds_exclusive_lock(self):
        with p.live_guard(self.config, self.exp) as report:
            self.assertEqual(str(self.source), report["save_dir"])
            self.assertTrue(report["reference_metadata_match"])
            with self.assertRaisesRegex(RuntimeError, "worker"):
                with p.live_guard(self.config, self.exp):
                    self.fail()
        with p.exclusive():
            self.assertTrue((p.PRIVATE/"preflight.jsonl").is_file())

    def test_install_changed(self):
        (self.game/"version.dll").touch()
        (self.game/p.EXE).write_bytes(b"invalid")
        errors = p.blockers(self.env, self.exp, p.inventory(self.env))
        self.assertIn("Missing or mismatched expected_sha256", errors)
        self.assertIn("Missing or mismatched expected_file_version", errors)
        self.assertIn("Unexpected installation entries. Review unexpected_files.", errors)

    def test_invalid_or_stale_attestation(self):
        self.env["attestation"].update(offline="true", checked_at_utc=(p.now()-timedelta(hours=1)).isoformat())
        errors = p.blockers(self.env, {"mode":"online"}, p.inventory(self.env))
        self.assertEqual(3, len(errors))

    def test_multiple_profiles(self):
        other = self.source.parent/"456"
        other.mkdir()
        (other/"master.sav").touch()
        self.assertIsNone(p.inventory(self.env)["save_dir"])
        self.env["save_dir"] = str(self.source)
        self.assertEqual(str(self.source), p.inventory(self.env)["save_dir"])

    def test_restore_only_stages_and_checks_manifests(self):
        key = self.env["backup_id"]
        (self.source/"master.sav").write_bytes(b"new")
        with self.assertRaisesRegex(RuntimeError, "differs"):
            with p.live_guard(self.config, self.exp):
                self.fail()
        restored = p.restore(key)
        self.assertEqual(b"stub", (Path(restored["verified_staging"])/"master.sav").read_bytes())
        self.assertEqual(b"new", (self.source/"master.sav").read_bytes())
        (p.backup_dir(key)/"data/master.sav").write_bytes(b"damaged")
        with self.assertRaisesRegex(ValueError, "mismatch"):
            p.restore(key)

    def test_refuse_links_and_invalid_ids(self):
        (self.source/"link").symlink_to(self.manifest)
        with self.assertRaisesRegex(ValueError, "symlinks"):
            p.backup(self.source)
        with self.assertRaises(ValueError):
            p.restore("../bad")

    def test_wrong_host_visibility(self):
        with patch.object(p, "process_state", return_value="unknown"):
            with self.assertRaisesRegex(RuntimeError, "process visibility"):
                with p.live_guard(self.config, self.exp):
                    self.fail()
