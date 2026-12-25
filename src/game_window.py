"""Bounded X11 operations for the exclusive offline desktop operator."""
import ctypes as C
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

from src.preflight import APP, EXE

_HELPER = (sys.executable, "-c", (
    "import sys; from src.game_window import _x11, _verified_key; "
    "_verified_key(*sys.argv[1:]) if len(sys.argv) > 2 else "
    "_x11(int(sys.argv[1]) if len(sys.argv) > 1 else None)"
))
_COMMANDS = ("wmctrl", "xprop", "xdpyinfo", "import")
_KEYS = {"Return", "Escape", "Up", "Down", "Left", "Right", "space"}


def _run(*args, timeout=2):
    try:
        return subprocess.run(
            args, env={**os.environ, "LC_ALL": "C.UTF-8"}, stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=True, timeout=timeout,
        ).stdout
    except subprocess.TimeoutExpired as exc:
        raise TimeoutError(f"{Path(args[0]).name} exceeded {timeout}s") from exc
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(f"{Path(args[0]).name} exited with status {exc.returncode}") from exc
    except OSError as exc:
        raise RuntimeError(f"{Path(args[0]).name} unavailable ({exc.errno})") from exc


def _desktop():
    if not re.fullmatch(r":[0-9]+(?:\.[0-9]+)?", os.getenv("DISPLAY", "")):
        raise RuntimeError("Local X11 or XWayland display required")
    if os.getenv("XDG_SESSION_TYPE") not in ("x11", "wayland"):
        raise RuntimeError("Unknown desktop session")
    if not re.fullmatch(rb"Name:\s+KWin", _run("wmctrl", "-m").split(b"\n")[0], re.I):
        raise RuntimeError("KWin EWMH support required")


def desktop_probe():
    result = {
        "session": os.getenv("XDG_SESSION_TYPE", "unknown"),
        "commands": {name: bool(shutil.which(name)) for name in _COMMANDS},
        "ready": False,
    }
    try:
        if not all(result["commands"].values()):
            raise RuntimeError("Missing desktop commands")
        _desktop()
        _run("xdpyinfo")
        _active(0)
        _run("import", "-version")
        _run(*_HELPER)
        result["ready"] = True
    except (RuntimeError, TimeoutError) as exc:
        result["error"] = str(exc)
    return result


def _process(install_dir):
    if Path("/proc/1/comm").read_text().strip() not in {"systemd", "init"}:
        raise RuntimeError("Host process visibility required")
    candidates = []
    for comm in Path("/proc").glob("[0-9]*/comm"):
        try:
            name = comm.read_text(errors="replace").strip().lower()
        except FileNotFoundError:
            continue
        if name.startswith(("supermegabase", "super mega base")):
            candidates.append(comm.parent)
    if len(candidates) != 1:
        raise RuntimeError(f"Expected one SMB4 process, found {len(candidates)}")
    proc = candidates[0]
    if proc.stat().st_uid != os.getuid() or not (install_dir / EXE).is_file():
        raise RuntimeError("Unverified user or installation")
    argv = (proc / "cmdline").read_bytes().split(b"\0")
    if not any(arg.replace(b"\\", b"/").split(b"/")[-1].lower() == EXE.encode() for arg in argv):
        raise RuntimeError("Game executable missing from process arguments")
    if not (proc / "cwd").samefile(install_dir):
        if f"SteamAppId={APP}".encode() not in (proc / "environ").read_bytes().split(b"\0"):
            raise RuntimeError("Game directory and Steam app ID unverified")
    started = (proc / "stat").read_text().rsplit(")", 1)[1].split()[19]
    return int(proc.name), started


def _client(pid):
    matches = []
    for row in _run("wmctrl", "-lp").splitlines():
        fields = row.split(maxsplit=3)
        if len(fields) >= 3 and fields[2] == str(pid).encode():
            matches.append(int(fields[0], 16))
    if len(matches) != 1 or matches[0] <= 1:
        raise RuntimeError(f"Expected one SMB4 client, found {len(matches)}")
    xid = matches[0]
    data = _run("xprop", "-id", hex(xid), "_NET_WM_PID", "_NET_WM_NAME", "WM_NAME",
                "_NET_WM_WINDOW_TYPE", "WM_TRANSIENT_FOR", "_NET_WM_STATE").decode(errors="replace")
    lines = data.splitlines()
    if f"_NET_WM_PID(CARDINAL) = {pid}" not in lines:
        raise RuntimeError("Window PID mismatch")
    if ("_NET_WM_WINDOW_TYPE(ATOM) = _NET_WM_WINDOW_TYPE_NORMAL" not in lines
            or "WM_TRANSIENT_FOR(" in data or "_NET_WM_STATE_MODAL" in data):
        raise RuntimeError("Dialog or unverified window type")
    title = next((line.split(" = ", 1)[1] for line in lines
                  if line.startswith(("_NET_WM_NAME(UTF8_STRING) = ", "WM_NAME(STRING) = "))), "")
    if not re.fullmatch(r'"Super Mega Baseball(?:™|®)? 4(?:™|®)?"', title, re.I):
        raise RuntimeError("Unrecognized SMB4 window title")
    return xid, title[1:-1]


def _active(xid):
    data = _run("xprop", "-root", "_NET_ACTIVE_WINDOW").strip()
    match = re.fullmatch(rb"_NET_ACTIVE_WINDOW\(WINDOW\): window id # (0x[0-9a-fA-F]+)", data)
    if not match:
        raise RuntimeError("Window manager focus unavailable")
    return int(match[1], 16) == xid


class Window:
    def __init__(self, install_dir: Path):
        self.install_dir = Path(install_dir)
        self._identity = None
        self._display = None
        self._held = set()

    def status(self):
        try:
            display = (os.getenv("DISPLAY"), os.getenv("XDG_SESSION_TYPE"))
            if self._display is None:
                _desktop()
                self._display = display
            if display != self._display:
                raise RuntimeError("Desktop changed")
            pid, started = _process(self.install_dir)
            xid, title = _client(pid)
            identity = pid, started, xid
            if self._identity is not None and self._identity != identity:
                raise RuntimeError("SMB4 process or window changed")
            focus, width, height = map(int, _run(*_HELPER, str(xid)).split())
            focused = _active(xid) and focus == xid
            self._identity = identity
            return dict(pid=pid, xid=xid, title=title, focused=focused, width=width, height=height)
        except TimeoutError:
            raise
        except (OSError, ValueError, IndexError) as exc:
            raise RuntimeError("Unable to verify SMB4 desktop identity") from exc

    def check(self):
        state = self.status()
        if not state["focused"]:
            raise RuntimeError("SMB4 lost foreground or X input focus")
        return state

    def activate(self):
        state = self.status()
        if not state["focused"]:
            _run("wmctrl", "-i", "-a", hex(state["xid"]))
            deadline = time.monotonic() + 1
            while time.monotonic() < deadline:
                time.sleep(0.05)
                if self.status()["focused"]:
                    return
            raise RuntimeError("KWin did not focus SMB4")

    def capture(self, path: Path):
        state = self.check()
        # A fixed RGB format avoids palette discovery on full-resolution frames.
        png = _run("import", "-silent", "-window", hex(state["xid"]),
                   "-depth", "8", "-define", "png:compression-level=1", "png24:-", timeout=6)
        if self.check() != state:
            raise RuntimeError("Window changed during capture")
        dimensions = state["width"].to_bytes(4) + state["height"].to_bytes(4)
        if not png.startswith(b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR" + dimensions) or not png.endswith(b"IEND\xaeB`\x82"):
            raise RuntimeError("Incomplete or unexpected SMB4 frame")
        with open(path, "xb", opener=lambda name, flags: os.open(name, flags, 0o600)) as output:
            output.write(png)

    def key(self, key: str, down: bool):
        if key not in _KEYS or type(down) is not bool:
            raise RuntimeError("Unsupported menu key or direction")
        if down:
            self.check()
        elif key not in self._held:
            raise RuntimeError("No held key eligible for release after focus loss")
        else:
            self.status()
        pid, started, xid = self._identity
        try:
            _run(*_HELPER, str(self.install_dir), str(pid), started, str(xid), key,
                 "down" if down else "release-held")
        except RuntimeError as exc:
            raise RuntimeError("Targeted XSendEvent failed or focus changed") from exc
        if down:
            # Preserve release eligibility if focus changed during dispatch.
            self._held.add(key)
            self.check()
        else:
            self._held.remove(key)

    def menu_arrow(self, key):
        """Keep the 120 ms smoke tap inside one bounded X11 helper."""
        if key not in ("Left", "Right") or self._held:
            raise RuntimeError("Expected a single idle menu arrow")
        self.check()
        pid, started, xid = self._identity
        self._held.add(key)
        try:
            _run(*_HELPER, str(self.install_dir), str(pid), started, str(xid), key, "menu-tap")
        except (RuntimeError, TimeoutError):
            # A timeout can interrupt the child between down and release.
            self.key(key, False)
            raise
        self._held.remove(key)
        self.check()

    def close_game(self):
        _run("wmctrl", "-i", "-c", hex(self.check()["xid"]))


def _verified_key(directory, pid, started, xid, key, direction):
    # Revalidate after child startup. Do not trust an XID passed on its own.
    _desktop()
    if _process(Path(directory)) != (int(pid), started) or _client(int(pid))[0] != int(xid):
        raise RuntimeError("SMB4 target changed")
    if direction == "menu-tap":
        if key not in ("Left", "Right"):
            raise RuntimeError("Only horizontal menu arrows support a tap")
        _x11(int(xid), key, "down")
        try:
            time.sleep(.120)
        finally:
            _verified_key(directory, pid, started, xid, key, "release-held")
    else:
        _x11(int(xid), key, direction)


class _KeyEvent(C.Structure):
    _fields_ = [
        ("type", C.c_int), ("serial", C.c_ulong), ("send_event", C.c_int),
        ("display", C.c_void_p), ("window", C.c_ulong), ("root", C.c_ulong),
        ("subwindow", C.c_ulong), ("time", C.c_ulong), ("x", C.c_int), ("y", C.c_int),
        ("x_root", C.c_int), ("y_root", C.c_int), ("state", C.c_uint),
        ("keycode", C.c_uint), ("same_screen", C.c_int),
    ]


class _Event(C.Union):
    _fields_ = [("key", _KeyEvent), ("pad", C.c_long * 24)]


def _x11(xid, key=None, direction=None):
    # Isolate Xlib's fatal display errors and blocking calls in a timed child.
    lib = C.CDLL("libX11.so.6")
    lib.XOpenDisplay.restype = C.c_void_p
    display = C.c_void_p(lib.XOpenDisplay(None))
    if not display:
        raise RuntimeError("X display unavailable")
    try:
        focus = C.c_ulong()
        revert = C.c_int()
        if xid is None:
            lib.XGetInputFocus(display, C.byref(focus), C.byref(revert))
            return
        root = C.c_ulong()
        x, y = C.c_int(), C.c_int()
        width, height, border, depth = (C.c_uint() for _ in range(4))
        window = C.c_ulong(xid)
        if not lib.XGetGeometry(display, window, C.byref(root), C.byref(x), C.byref(y),
                                C.byref(width), C.byref(height), C.byref(border), C.byref(depth)):
            raise RuntimeError("Game window unavailable")
        if key is None:
            lib.XGetInputFocus(display, C.byref(focus), C.byref(revert))
            print(focus.value, width.value, height.value)
            return
        if key not in _KEYS or direction not in ("down", "up", "release-held") or xid <= 1 or xid == root.value:
            raise RuntimeError("Invalid X event")
        lib.XStringToKeysym.restype = C.c_ulong
        lib.XKeysymToKeycode.restype = C.c_ubyte
        symbol = C.c_ulong(lib.XStringToKeysym(key.encode("ascii")))
        code = lib.XKeysymToKeycode(display, symbol)
        if not code:
            raise RuntimeError("Key unmapped")
        if direction != "release-held":
            if not _active(xid):
                raise RuntimeError("Game window inactive")
            lib.XGetInputFocus(display, C.byref(focus), C.byref(revert))
            if focus.value != xid:
                raise RuntimeError("X focus changed")
        event = _Event()
        event.key = _KeyEvent(type=2 if direction == "down" else 3, display=display,
                              window=xid, root=root.value, keycode=code, same_screen=1)
        if not lib.XSendEvent(display, window, False, C.c_long(0), C.byref(event)):
            raise RuntimeError("XSendEvent rejected")
        lib.XSync(display, False)
    finally:
        lib.XCloseDisplay(display)
