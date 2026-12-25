"""Synthetic X11 and proc fixtures only."""
import ctypes
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from src import game_window as gw


class GameWindowTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.proc = self.folder / "42"
        self.proc.mkdir()
        (self.folder / gw.EXE).touch()
        (self.proc / "comm").write_text("SuperMegaBaseba")
        (self.proc / "stat").write_text("42 (a ) b) S " + "0 " * 18 + "735")
        (self.proc / "cmdline").write_bytes(b"wine\0Z:\\Games\\SuperMegaBaseball.exe\0")
        (self.proc / "cwd").symlink_to(self.folder)
        self.clients = b"0x100 0 42 host game\n0x200 0 24 host other\n"
        self.props = (
            b'_NET_WM_PID(CARDINAL) = 42\n_NET_WM_NAME(UTF8_STRING) = "Super Mega Baseball 4"\n'
            b'_NET_WM_WINDOW_TYPE(ATOM) = _NET_WM_WINDOW_TYPE_NORMAL\nWM_TRANSIENT_FOR: not found.\n'
        )
        self.active = 256
        self.focus = 256
        self.png = b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR\0\0\x05\0\0\0\x02\xd0IEND\xaeB`\x82"
        self.window = gw.Window(self.folder)
        self.enterContext(patch.dict(os.environ, DISPLAY=":1", XDG_SESSION_TYPE="wayland"))
        self.enterContext(patch.object(Path, "glob", return_value=[self.proc / "comm"]))
        real_read = Path.read_text
        self.enterContext(patch.object(Path, "read_text", lambda p, **kwargs: (
            "systemd" if p == Path("/proc/1/comm") else real_read(p, **kwargs))))
        self.run_command = self.enterContext(patch.object(gw, "_run", side_effect=self.command))

    def command(self, *args, **kwargs):
        if args == ("wmctrl", "-m"):
            return b"Name: KWin\n"
        if args == ("wmctrl", "-lp"):
            return self.clients
        if args[:2] == ("xprop", "-id"):
            return self.props
        if args[:2] == ("xprop", "-root"):
            return f"_NET_ACTIVE_WINDOW(WINDOW): window id # {hex(self.active)}\n".encode()
        if args == (*gw._HELPER, "256"):
            return f"{self.focus} 1280 720".encode()
        if args[0] == "import":
            return self.png
        return b""

    def test_probe_does_not_require_game_or_expose_titles(self):
        with patch.object(gw.shutil, "which", return_value="available"):
            self.assertTrue(gw.desktop_probe()["ready"])
            os.environ.pop("DISPLAY")
            self.assertFalse(gw.desktop_probe()["ready"])
            with self.assertRaises(RuntimeError):
                self.window.activate()
        self.run_command.assert_any_call("wmctrl", "-m")
        self.assertNotIn("0x100", str(self.run_command.call_args_list))

    def test_unique_process_and_steam_fallback(self):
        (self.proc / "cwd").unlink()
        (self.proc / "cwd").symlink_to(self.proc)
        (self.proc / "environ").write_bytes(b"SteamAppId=14872100\0")
        with self.assertRaisesRegex(RuntimeError, "Steam"):
            self.window.status()
        (self.proc / "environ").write_bytes(b"SteamAppId=1487210\0")
        self.assertEqual(self.window.check()["pid"], 42)
        with patch.object(Path, "glob", return_value=[self.proc / "comm"] * 2):
            with self.assertRaisesRegex(RuntimeError, "found 2"):
                self.window.status()
        (self.proc / "cmdline").write_bytes(b"other.exe\0")
        with self.assertRaisesRegex(RuntimeError, "arguments"):
            self.window.check()

    def test_refuse_duplicate_dialog_bad_title_and_spoofed_pid(self):
        self.clients += b"0x101 0 42 host extra\n"
        with self.assertRaisesRegex(RuntimeError, "found 2"):
            self.window.status()
        self.clients = self.clients.splitlines()[0]
        props = self.props
        for old, new in [(b"NORMAL", b"DIALOG"), (b"Baseball", b"Other"),
                         (b"42", b"24"), (b"WM_TRANSIENT_FOR:", b"WM_TRANSIENT_FOR(WINDOW)")]:
            self.props = props.replace(old, new)
            with self.assertRaises(RuntimeError):
                self.window.activate()

    def test_pin_process_and_window(self):
        self.window.check()
        self.clients = self.clients.replace(b"0x100", b"0x101")
        with self.assertRaisesRegex(RuntimeError, "changed"):
            self.window.close_game()
        self.clients = self.clients.replace(b"0x101", b"0x100")
        (self.proc / "stat").write_text("42 (new) S " + "0 " * 18 + "736")
        with self.assertRaisesRegex(RuntimeError, "changed"):
            self.window.key("Up", True)

    def test_require_both_focus_checks(self):
        for self.active, self.focus in [(256, 512), (512, 256)]:
            self.assertFalse(self.window.status()["focused"])
            with self.assertRaisesRegex(RuntimeError, "focus"):
                self.window.close_game()
            with self.assertRaisesRegex(RuntimeError, "focus"):
                self.window.key("Escape", False)
        self.assertFalse(any("-c" in c.args and "wmctrl" in c.args for c in self.run_command.call_args_list))

    def test_release_only_own_held_key_after_focus_loss(self):
        self.window.key("Return", True)
        self.active = self.focus = 512
        with self.assertRaisesRegex(RuntimeError, "focus"):
            self.window.key("Escape", True)
        with self.assertRaisesRegex(RuntimeError, "held"):
            self.window.key("Escape", False)
        with self.assertRaisesRegex(RuntimeError, "held"):
            gw.Window(self.folder).key("Return", False)
        self.window.key("Return", False)
        self.run_command.assert_called_with(*gw._HELPER, str(self.folder), "42", "735", "256",
                                            "Return", "release-held")
        with self.assertRaisesRegex(RuntimeError, "held"):
            self.window.key("Return", False)

    def test_release_rejects_replacement_window_and_reused_pid(self):
        self.window.key("Return", True)
        self.active = self.focus = 512
        clients = self.clients
        self.clients = clients.replace(b"0x100", b"0x200")
        with self.assertRaisesRegex(RuntimeError, "changed"):
            self.window.key("Return", False)
        self.clients = clients
        (self.proc / "stat").write_text("42 (new) S " + "0 " * 18 + "736")
        with self.assertRaisesRegex(RuntimeError, "changed"):
            self.window.key("Return", False)
        self.assertFalse(any("release-held" in c.args for c in self.run_command.call_args_list))

    def test_focus_loss_immediately_after_dispatch_allows_cleanup(self):
        def lose_focus(*args, **kwargs):
            if args[-1] == "down":
                self.active = self.focus = 512
            return self.command(*args, **kwargs)

        self.run_command.side_effect = lose_focus
        with self.assertRaisesRegex(RuntimeError, "focus"):
            self.window.key("Return", True)
        self.window.key("Return", False)
        self.assertEqual(self.run_command.call_args.args[-1], "release-held")

    def test_menu_arrow_pairs_verified_events_and_cleans_up_timeout(self):
        with patch.object(gw, "_x11") as x11, patch.object(gw.time, "sleep") as sleep:
            gw._verified_key(str(self.folder), "42", "735", "256", "Right", "menu-tap")
            sleep.assert_called_once_with(.120)
            self.assertEqual([c.args for c in x11.call_args_list],
                             [(256, "Right", "down"), (256, "Right", "release-held")])
        with self.assertRaises(RuntimeError):
            self.window.menu_arrow("Return")

        def timeout(*args, **kwargs):
            if args[-1] == "menu-tap":
                raise TimeoutError()
            return self.command(*args, **kwargs)

        self.run_command.side_effect = timeout
        with self.assertRaises(TimeoutError):
            self.window.menu_arrow("Left")
        self.assertEqual(self.run_command.call_args.args[-1], "release-held")
        self.assertFalse(self.window._held)

    def test_targeted_actions(self):
        self.active = 0

        def activate(*args, **kwargs):
            if args == ("wmctrl", "-i", "-a", "0x100"):
                self.active = 256
            return self.command(*args, **kwargs)

        self.run_command.side_effect = activate
        self.window.activate()
        self.window.key("Return", True)
        self.run_command.assert_any_call(*gw._HELPER, str(self.folder), "42", "735", "256", "Return", "down")
        with patch.object(gw, "_x11") as x11:
            gw._verified_key(str(self.folder), "42", "735", "256", "Return", "down")
            x11.assert_called_once_with(256, "Return", "down")
            with self.assertRaisesRegex(RuntimeError, "target changed"):
                gw._verified_key(str(self.folder), "42", "735", "512", "Return", "down")
            self.assertEqual(x11.call_count, 1)
        self.window.close_game()
        self.run_command.assert_called_with("wmctrl", "-i", "-c", "0x100")
        with self.assertRaises(RuntimeError):
            self.window.key("F4", True)

    def test_capture_private_png_and_discard_on_focus_loss(self):
        path = self.folder / "frame.png"
        self.window.capture(path)
        self.assertEqual(path.read_bytes(), self.png)
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        self.run_command.assert_any_call("import", "-silent", "-window", "0x100",
                                         "-depth", "8", "-define", "png:compression-level=1",
                                         "png24:-", timeout=6)
        with self.assertRaises(FileExistsError):
            self.window.capture(path)
        path.unlink()
        self.png = b"bad"
        with self.assertRaisesRegex(RuntimeError, "frame"):
            self.window.capture(path)

        def lose_focus(*args, **kwargs):
            if args[0] == "import":
                self.active = 0
            return self.command(*args, **kwargs)

        self.run_command.side_effect = lose_focus
        with self.assertRaisesRegex(RuntimeError, "focus"):
            self.window.capture(path)
        self.assertFalse(path.exists())

    def test_xlib_direct_only_and_final_focus_guard(self):
        with patch.object(gw.C, "CDLL") as loader:
            lib = loader.return_value
            lib.XOpenDisplay.return_value = 1
            lib.XStringToKeysym.return_value = 65293
            lib.XKeysymToKeycode.return_value = 36
            lib.XGetInputFocus.side_effect = lambda d, f, r: setattr(f._obj, "value", 512)
            with self.assertRaisesRegex(RuntimeError, "focus"):
                gw._x11(256, "Return", "down")
            lib.XSendEvent.assert_not_called()
            self.active = 512
            gw._verified_key(str(self.folder), "42", "735", "256", "Return", "release-held")
            _, window, propagate, mask, event = lib.XSendEvent.call_args.args
            self.assertEqual((window.value, propagate, mask.value), (256, False, 0))
            self.assertEqual(event._obj.key.type, 3)
            self.active = 256
            lib.XGetInputFocus.side_effect = lambda d, f, r: setattr(f._obj, "value", 256)
            gw._x11(256, "Return", "up")
            _, window, propagate, mask, event = lib.XSendEvent.call_args.args
            self.assertEqual((window.value, propagate, mask.value), (256, False, 0))
            self.assertEqual((event._obj.key.type, event._obj.key.keycode), (3, 36))
            self.assertEqual(ctypes.sizeof(gw._Event), 24 * ctypes.sizeof(ctypes.c_long))
