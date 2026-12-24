"""Output-only libevdev adapter for the offline gamepad."""
from ctypes import (CDLL, POINTER, Structure, byref, c_char_p, c_int, c_uint,
                    c_void_p)
from functools import lru_cache
import os
from types import SimpleNamespace

# Linux input.h and input-event-codes.h
ecodes = SimpleNamespace(
    BUS_VIRTUAL=6, EV_SYN=0, SYN_REPORT=0, EV_KEY=1, EV_ABS=3,
    BTN_SOUTH=304, BTN_EAST=305, BTN_NORTH=307, BTN_WEST=308,
    BTN_TL=310, BTN_TR=311, BTN_SELECT=314, BTN_START=315,
    BTN_THUMBL=317, BTN_THUMBR=318,
    ABS_X=0, ABS_Y=1, ABS_Z=2, ABS_RX=3, ABS_RY=4, ABS_RZ=5,
    ABS_HAT0X=16, ABS_HAT0Y=17,
)


class AbsInfo(Structure):
    _fields_ = [(name, c_int) for name in
                ("value", "minimum", "maximum", "fuzz", "flat", "resolution")]


@lru_cache(maxsize=1)
def library():
    """Resolve every required symbol without opening a device."""
    lib = CDLL("libevdev.so.2")
    signatures = {
        "new": (c_void_p, []),
        "free": (None, [c_void_p]),
        "set_name": (None, [c_void_p, c_char_p]),
        "set_id_bustype": (None, [c_void_p, c_int]),
        "set_id_vendor": (None, [c_void_p, c_int]),
        "set_id_product": (None, [c_void_p, c_int]),
        "enable_event_code": (c_int, [c_void_p, c_uint, c_uint, c_void_p]),
        "uinput_create_from_device": (c_int, [c_void_p, c_int, POINTER(c_void_p)]),
        "uinput_destroy": (None, [c_void_p]),
        "uinput_write_event": (c_int, [c_void_p, c_uint, c_uint, c_int]),
    }
    for name, (result, arguments) in signatures.items():
        function = getattr(lib, "libevdev_" + name)
        function.restype = result
        function.argtypes = arguments
    return lib


def _check(status, operation):
    if status < 0:
        raise OSError(-status, f"libevdev {operation}: {os.strerror(-status)}")


class UInput:
    def __init__(self, capabilities, *, name, vendor, product, bustype):
        lib = self.lib = library()
        self.handle = c_void_p()
        device = lib.libevdev_new()
        if not device:
            raise MemoryError("libevdev_new failed")
        try:
            lib.libevdev_set_name(device, name.encode())
            lib.libevdev_set_id_bustype(device, bustype)
            lib.libevdev_set_id_vendor(device, vendor)
            lib.libevdev_set_id_product(device, product)
            for code in capabilities[ecodes.EV_KEY]:
                _check(lib.libevdev_enable_event_code(device, ecodes.EV_KEY, code, None),
                       "enable button")
            for code, info in capabilities[ecodes.EV_ABS]:
                _check(lib.libevdev_enable_event_code(device, ecodes.EV_ABS, code, byref(info)),
                       "enable axis")
            # LIBEVDEV_UINPUT_OPEN_MANAGED asks libevdev to own the uinput fd.
            _check(lib.libevdev_uinput_create_from_device(device, -2, byref(self.handle)),
                   "create pad")
            if not self.handle:
                raise RuntimeError("libevdev returned an empty pad handle")
        finally:
            lib.libevdev_free(device)

    def write(self, event_type, code, value):
        if not self.handle:
            raise ValueError("Closed virtual pad")
        _check(self.lib.libevdev_uinput_write_event(self.handle, event_type, code, value),
               "write event")

    def syn(self):
        self.write(ecodes.EV_SYN, ecodes.SYN_REPORT, 0)

    def close(self):
        if self.handle:
            self.lib.libevdev_uinput_destroy(self.handle)
            self.handle = None
