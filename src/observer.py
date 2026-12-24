"""Passive Linux device observations and opt-in game-only screenshot drop folder."""
from pathlib import Path
import time
from . import preflight as pf


def devices():
    # Don't open input devices or capture raw keystrokes.
    if not Path("/dev/input").is_dir() or not Path("/sys/class/input").is_dir():
        return None
    return {
        p.name:(p/"device/name").read_text().strip() for p in Path("/sys/class/input").glob("js*")}


class Observer:
    def __init__(self, cfg):
        self.interval = 1/cfg["sampling_hz"]
        self.screens = cfg["screenshots"]
        self.path = pf.PRIVATE/"captures"
        self.done = set()
        if self.screens:
            self.path.mkdir(parents=True, exist_ok=True,mode=0o700)
            self.done.update(self.path.glob("*.png"))
        self.pending = {}
        self.previous = None
        self.last = -float("inf")
        self.samples = 0

    def poll(self):
        start = time.monotonic()
        current = devices()
        self.samples += 1
        changed = self.previous != current
        if changed or start-self.last >= 30:
            yield "host_sample", {"joysticks":current}
            self.last = start
        if self.previous is not None and current is not None and changed:
            for slot in sorted(set(current)|set(self.previous)):
                if current.get(slot) != self.previous.get(slot):
                    if slot in self.previous:
                        yield "host_disconnected", {"slot":slot,"name":self.previous[slot]}
                    if slot in current:
                        yield "host_connected", {"slot":slot,"name":current[slot]}
        self.previous = current
        if self.screens:
            for file in sorted(self.path.glob("*.png")):
                if file in self.done or file.is_symlink() or not file.is_file():
                    continue
                stat = file.stat()
                stamp = stat.st_size,stat.st_mtime_ns
                if self.pending.get(file) == stamp:
                    self.done.add(file)
                    self.pending.pop(file)
                    yield "capture", {"file":file.name,"mtime_ns":stamp[1]}
                else:
                    self.pending[file] = stamp
