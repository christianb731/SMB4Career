import errno
import sys
import unittest
from unittest.mock import Mock, call, patch

from src import game_input, native_pad


class NativePadTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(sys.modules, {"evdev": None}))
        self.lib = Mock()
        self.enterContext(patch.object(native_pad, "library", return_value=self.lib))
        self.lib.libevdev_new.return_value = 42
        self.lib.libevdev_enable_event_code.return_value = 0
        self.lib.libevdev_uinput_write_event.return_value = 0

        def create(device, fd, result):
            self.assertEqual((device, fd), (42, -2))
            result._obj.value = 123
            return 0

        self.lib.libevdev_uinput_create_from_device.side_effect = create

    def test_probe_and_recording_do_not_open_output(self):
        self.assertEqual(game_input.pad_backend(), "libevdev.so.2")
        with self.assertRaisesRegex(RuntimeError, "recording requires python-evdev"):
            game_input.RecordPad(2)
        self.lib.libevdev_new.assert_not_called()

    def test_missing_library(self):
        native_pad.library.side_effect = OSError("missing library")
        self.assertIsNone(game_input.pad_backend())
        with self.assertRaises(OSError):
            game_input.Gamepad()

    def test_capabilities_frame_and_neutral_close(self):
        pad = game_input.Gamepad()
        self.lib.libevdev_set_name.assert_called_once_with(42, b"SMB4 Offline Research Pad")
        self.lib.libevdev_set_id_bustype.assert_called_once_with(42, 6)
        self.lib.libevdev_set_id_vendor.assert_called_once_with(42, 0)
        self.lib.libevdev_set_id_product.assert_called_once_with(42, 0)
        self.lib.libevdev_free.assert_called_once_with(42)
        enabled = self.lib.libevdev_enable_event_code.call_args_list
        self.assertEqual([item.args[2] for item in enabled if item.args[1] == 1],
                         [304, 305, 307, 308, 315, 314, 310, 311, 317, 318])
        self.assertEqual({code: (info._obj.minimum, info._obj.maximum)
                          for _, kind, code, info in (item.args for item in enabled) if kind == 3},
                         {0: (-32767, 32767), 1: (-32767, 32767), 2: (0, 255),
                          3: (-32767, 32767), 4: (-32767, 32767), 5: (0, 255),
                          16: (-1, 1), 17: (-1, 1)})
        pad.send(["B", "UP"], {"RX": -1, "LT": 1})
        write = self.lib.libevdev_uinput_write_event
        write.assert_any_call(pad.device.handle, 1, 305, 1)
        write.assert_any_call(pad.device.handle, 3, 17, -1)
        write.assert_any_call(pad.device.handle, 3, 3, -32767)
        write.assert_any_call(pad.device.handle, 3, 2, 255)
        handle = pad.device.handle
        self.assertEqual(write.call_args, call(handle, 0, 0, 0))
        write.reset_mock()
        pad.close()
        pad.close()
        self.assertEqual(write.call_count, 19)
        self.assertTrue(all(item.args[-1] == 0 for item in write.call_args_list))
        self.lib.libevdev_uinput_destroy.assert_called_once_with(handle)

    def test_capability_error_prevents_creation(self):
        self.lib.libevdev_enable_event_code.return_value = -errno.EINVAL
        with self.assertRaises(OSError) as error:
            game_input.Gamepad()
        self.assertEqual(error.exception.errno, errno.EINVAL)
        self.lib.libevdev_uinput_create_from_device.assert_not_called()
        self.lib.libevdev_free.assert_called_once_with(42)

    def test_creation_error_releases_description(self):
        self.lib.libevdev_uinput_create_from_device.side_effect = None
        self.lib.libevdev_uinput_create_from_device.return_value = -errno.EACCES
        with self.assertRaises(PermissionError):
            game_input.Gamepad()
        self.lib.libevdev_free.assert_called_once_with(42)
        self.lib.libevdev_uinput_destroy.assert_not_called()

    def test_sync_error_still_destroys_pad(self):
        pad = game_input.Gamepad()
        self.lib.libevdev_uinput_write_event.side_effect = [0] * 18 + [-errno.EIO]
        with self.assertRaises(OSError) as error:
            pad.close()
        self.assertEqual(error.exception.errno, errno.EIO)
        self.lib.libevdev_uinput_destroy.assert_called_once()
