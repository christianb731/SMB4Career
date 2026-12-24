from types import SimpleNamespace
import unittest
from unittest.mock import Mock, call, patch

from src import game_input as controls


class InputTests(unittest.TestCase):
    def test_invalid_states(self):
        for buttons, axes in [
            ("A", {}), (["A", "A"], {}), (["UP", "DOWN"], {}), (["META"], {}),
            ([], {"LX": float("nan")}), ([], {"RT": -0.01}), ([], {"LY": True}),
            ([], {"LT": 1.1}), ([], {"Z": 0}), ([], None),
        ]:
            with self.subTest(buttons=buttons, axes=axes), self.assertRaises(ValueError):
                controls.validate(buttons, axes)

    def test_keyboard_replaces_state_and_releases_alias_once(self):
        emit = Mock()
        keyboard = controls.Keyboard(emit)
        keyboard.send(["A", "START"], {})
        keyboard.send(["A"], {})
        for buttons, axes in [(["Y"], {}), ([], {"LX": 0})]:
            with self.assertRaises(ValueError):
                keyboard.send(buttons, axes)
        keyboard.send(["DOWN"], {})
        keyboard.close()
        keyboard.close()
        self.assertEqual(emit.call_args_list, [
            call("Return", True), call("Return", False), call("Down", True), call("Down", False)
        ])

    def test_keyboard_can_release_after_failed_press(self):
        emit = Mock(side_effect=[OSError(), None])
        keyboard = controls.Keyboard(emit)
        with self.assertRaises(OSError):
            keyboard.send(["B"], {})
        keyboard.release()
        emit.assert_called_with("Escape", False)


class DeviceTests(unittest.TestCase):
    def setUp(self):
        codes = SimpleNamespace(EV_KEY=1, EV_ABS=3, BUS_VIRTUAL=6, BTN_GAMEPAD=304,
                                ABS_HAT0X=16, ABS_HAT0Y=17)
        for index, name in enumerate((controls._PAD | controls._DPAD).values()):
            setattr(codes, name, 304 + index)
        for index, name in enumerate(controls._ABS.values()):
            setattr(codes, name, index)
        self.c = codes
        self.evdev = Mock(ecodes=codes)
        fake = patch.object(controls, "_evdev", return_value=self.evdev)
        fake.start()
        self.addCleanup(fake.stop)
        self.reader = self.evdev.InputDevice.return_value
        self.reader.name = "Test"
        self.reader.info.bustype = 3
        self.keys = [codes.BTN_SOUTH, codes.BTN_EAST]
        self.caps = {codes.EV_KEY: self.keys, codes.EV_ABS: [codes.ABS_X, codes.ABS_Y,
                                                           codes.ABS_Z, codes.ABS_HAT0Y]}
        self.reader.capabilities.return_value = self.caps

    def test_full_frame_and_neutral_close(self):
        pad = controls.Gamepad()
        writer = self.evdev.UInput.return_value
        c = self.c
        pad.send(["A", "LEFT"], {"LY": -1, "RT": 1})
        writer.write.assert_any_call(c.EV_KEY, c.BTN_SOUTH, 1)
        writer.write.assert_any_call(c.EV_ABS, c.ABS_HAT0X, -1)
        writer.write.assert_any_call(c.EV_ABS, c.ABS_Y, -32767)
        writer.write.assert_any_call(c.EV_ABS, c.ABS_RZ, 255)
        writer.syn.assert_called_once()
        writer.reset_mock()
        pad.close()
        pad.close()
        self.assertEqual(len(writer.write.call_args_list), 18)
        self.assertTrue(all(item.args[2] == 0 for item in writer.write.call_args_list))
        writer.syn.assert_called_once()
        writer.close.assert_called_once()

    def test_close_on_write_failure(self):
        pad = controls.Gamepad()
        writer = self.evdev.UInput.return_value
        writer.write.side_effect = OSError()
        with self.assertRaises(OSError):
            pad.close()
        writer.close.assert_called_once()

    def test_invalid_index(self):
        for index in (-1, True, "1", 1.1):
            with self.assertRaises(ValueError):
                controls.RecordPad(index)
        self.evdev.InputDevice.assert_not_called()

    def test_reject_mixed_device_and_noncontroller_before_sampling(self):
        for keys in (self.keys + [30], [30], [], [self.c.BTN_SOUTH]):
            self.caps[self.c.EV_KEY] = keys
            with self.assertRaises(ValueError):
                controls.RecordPad(1)
        self.assertEqual(self.reader.close.call_count, 4)
        self.reader.active_keys.assert_not_called()

    def test_reject_virtual_sources(self):
        for name, bus in ((controls._NAME, 3), ("Test", self.c.BUS_VIRTUAL)):
            self.reader.name = name
            self.reader.info.bustype = bus
            with self.assertRaises(ValueError):
                controls.RecordPad(1)
        self.reader.capabilities.assert_not_called()

    def test_current_state_only(self):
        c = self.c
        self.reader.active_keys.return_value = [c.BTN_EAST]
        self.reader.absinfo.side_effect = {
            c.ABS_X: SimpleNamespace(min=-10, max=10, value=-5),
            c.ABS_Y: SimpleNamespace(min=0, max=256, value=128),
            c.ABS_Z: SimpleNamespace(min=0, max=255, value=255),
            c.ABS_HAT0Y: SimpleNamespace(value=-1),
        }.__getitem__
        pad = controls.RecordPad(7)
        self.evdev.InputDevice.assert_called_once_with("/dev/input/event7")
        self.assertEqual(pad.sample(), (["B", "UP"], {"LX": -0.5, "LY": 0, "LT": 1}))
        self.reader.read.assert_not_called()
        self.reader.grab.assert_not_called()
        pad.close()
        self.reader.close.assert_called_once()
