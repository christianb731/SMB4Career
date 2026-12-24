"""Linux input adapters. The caller owns focus checks, timing and emergency stops."""

BUTTONS = set("A B X Y START BACK LB RB LS RS UP DOWN LEFT RIGHT".split())
AXES = set("LX LY RX RY LT RT".split())
_KEYS = {
    "A": "Return", "START": "Return", "B": "Escape", "BACK": "Escape",
    "X": "space", "UP": "Up", "DOWN": "Down", "LEFT": "Left", "RIGHT": "Right",
}
_PAD = {
    "A": "BTN_SOUTH", "B": "BTN_EAST", "X": "BTN_NORTH", "Y": "BTN_WEST",
    "START": "BTN_START", "BACK": "BTN_SELECT", "LB": "BTN_TL", "RB": "BTN_TR",
    "LS": "BTN_THUMBL", "RS": "BTN_THUMBR",
}
_DPAD = {direction: "BTN_DPAD_" + direction for direction in ("UP", "DOWN", "LEFT", "RIGHT")}
_ABS = {"LX": "ABS_X", "LY": "ABS_Y", "RX": "ABS_RX", "RY": "ABS_RY",
        "LT": "ABS_Z", "RT": "ABS_RZ"}
_NAME = "SMB4 Offline Research Pad"


def validate(buttons, axes):
    if type(buttons) is not list or any(type(b) is not str or b not in BUTTONS for b in buttons):
        raise ValueError("Expected a list of recognized buttons")
    if len(buttons) != len(set(buttons)):
        raise ValueError("Duplicate button")
    if {"UP", "DOWN"} <= set(buttons) or {"LEFT", "RIGHT"} <= set(buttons):
        raise ValueError("Opposite directions")
    if type(axes) is not dict:
        raise ValueError("Expected an axis dictionary")
    for axis, value in axes.items():
        if axis not in AXES or type(value) not in (float, int):
            raise ValueError("Unknown axis or invalid value")
        minimum = 0 if axis in ("LT", "RT") else -1
        if not minimum <= value <= 1:
            raise ValueError("Axis outside normalized range")


class Keyboard:
    def __init__(self, emit):
        self.emit = emit
        self.held = set()

    def send(self, buttons, axes):
        validate(buttons, axes)
        if axes or set(buttons) - _KEYS.keys():
            raise ValueError("Unsupported keyboard control")
        desired = {_KEYS[b] for b in buttons}
        for key in sorted(self.held - desired):
            self.emit(key, False)
            self.held.remove(key)
        for key in sorted(desired - self.held):
            self.held.add(key)
            self.emit(key, True)

    def release(self):
        self.send([], {})

    def close(self):
        self.release()


def _evdev(*, output=False):
    try:
        import evdev
    except ModuleNotFoundError as exc:
        if exc.name != "evdev":
            raise
        if not output:
            raise RuntimeError("Gamepad recording requires python-evdev") from exc
        from . import native_pad
        native_pad.library()
        return native_pad
    return evdev


def pad_backend():
    """Check output support without opening uinput."""
    try:
        backend = _evdev(output=True)
        return "python-evdev" if backend.__name__ == "evdev" else "libevdev.so.2"
    except (ImportError, AttributeError, OSError):
        return None


def _limits(axis):
    if axis in ("LT", "RT"):
        return 0, 255
    return -32767, 32767


class Gamepad:
    def __init__(self):
        evdev = _evdev(output=True)
        self.codes = c = evdev.ecodes
        absolute = [(getattr(c, code), evdev.AbsInfo(0, *_limits(axis), 0, 0, 0))
                    for axis, code in _ABS.items()]
        for code in (c.ABS_HAT0X, c.ABS_HAT0Y):
            absolute.append((code, evdev.AbsInfo(0, -1, 1, 0, 0, 0)))
        capabilities = {c.EV_KEY: [getattr(c, code) for code in _PAD.values()],
                        c.EV_ABS: absolute}
        self.device = evdev.UInput(capabilities, name=_NAME, vendor=0, product=0,
                                   bustype=c.BUS_VIRTUAL)

    def send(self, buttons, axes):
        validate(buttons, axes)
        c = self.codes
        for button, code in _PAD.items():
            self.device.write(c.EV_KEY, getattr(c, code), int(button in buttons))
        for axis, code in _ABS.items():
            value = round(axes.get(axis, 0) * _limits(axis)[1])
            self.device.write(c.EV_ABS, getattr(c, code), value)
        self.device.write(c.EV_ABS, c.ABS_HAT0X, ("RIGHT" in buttons) - ("LEFT" in buttons))
        self.device.write(c.EV_ABS, c.ABS_HAT0Y, ("DOWN" in buttons) - ("UP" in buttons))
        self.device.syn()

    def release(self):
        self.send([], {})

    def close(self):
        if self.device is not None:
            try:
                self.release()
            finally:
                self.device.close()
                self.device = None


def _normalize(info, trigger):
    span = info.max - info.min
    if span <= 0:
        raise ValueError("Invalid controller axis range")
    fraction = max(0, min(1, (info.value - info.min) / span))
    return fraction if trigger else 2 * fraction - 1


class RecordPad:
    """Read a selected controller's current state without consuming event history."""

    def __init__(self, index):
        if type(index) is not int or not 0 <= index <= 2**20 - 1:
            raise ValueError("Expected a Linux event index")
        evdev = _evdev()
        c = evdev.ecodes
        self.device = evdev.InputDevice(f"/dev/input/event{index}")
        try:
            if self.device.name == _NAME or self.device.info.bustype == c.BUS_VIRTUAL:
                raise ValueError("Select a physical gamepad")
            caps = self.device.capabilities(absinfo=False)
            keys = set(caps.get(c.EV_KEY, []))
            absolute = set(caps.get(c.EV_ABS, []))
            gamepad_keys = set(range(c.BTN_GAMEPAD, c.BTN_THUMBR + 1))
            gamepad_keys.update(getattr(c, code) for code in _DPAD.values())
            if not {c.BTN_SOUTH, c.BTN_EAST} <= keys or not keys <= gamepad_keys:
                raise ValueError("Expected a dedicated gamepad without other key types")
            if not {c.ABS_X, c.ABS_Y} <= absolute:
                raise ValueError("Missing gamepad stick")
            self.buttons = {button: getattr(c, code) for button, code in (_PAD | _DPAD).items()
                            if getattr(c, code) in keys}
            self.axes = {axis: getattr(c, code) for axis, code in _ABS.items()
                         if getattr(c, code) in absolute}
            self.hats = {code: directions for code, directions in (
                (c.ABS_HAT0X, ("LEFT", "RIGHT")), (c.ABS_HAT0Y, ("UP", "DOWN")))
                if code in absolute}
        except BaseException:
            self.close()
            raise

    def sample(self):
        active = set(self.device.active_keys())
        buttons = {button for button, code in self.buttons.items() if code in active}
        for code, (negative, positive) in self.hats.items():
            value = self.device.absinfo(code).value
            if value:
                buttons.add(negative if value < 0 else positive)
        axes = {axis: _normalize(self.device.absinfo(code), axis in ("LT", "RT"))
                for axis, code in self.axes.items()}
        result = sorted(buttons)
        validate(result, axes)
        return result, axes

    def close(self):
        if self.device is not None:
            self.device.close()
            self.device = None
