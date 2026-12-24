"""Best-effort Linux memory diagnostics for a private bridge session."""
import json
import math
import os
from pathlib import Path


def _lines(path):
    try:
        return path.read_text(encoding="ascii", errors="replace").splitlines()
    except OSError:
        return []


def _kilobytes(path, names):
    values = {name + "_kB": None for name in names}
    for line in _lines(path):
        fields = line.split()
        if len(fields) == 3 and fields[0].removesuffix(":") in names and fields[2] == "kB":
            if fields[1].isdigit():
                values[fields[0].removesuffix(":") + "_kB"] = int(fields[1])
    return values


def _process_memory(proc, identity):
    if not isinstance(identity, tuple) or len(identity) != 3:
        return {}
    pid, started, _ = identity
    if type(pid) is not int or pid <= 0:
        return {}
    directory = proc / str(pid)
    memory = _kilobytes(directory / "status", ("VmRSS", "VmSwap"))
    # Validate start ticks after reading status to discard a reused PID.
    stat = _lines(directory / "stat")
    if stat and stat[0].rpartition(")")[2].split()[19:20] == [started]:
        return memory
    return {}


class HostHealth:
    def __init__(self, folder, start, proc=Path("/proc")):
        self.path = folder / "host_health.jsonl"
        self.start = self.next_sample = start
        self.proc = proc

    def sample(self, now, identity):
        if now < self.next_sample:
            return
        self.next_sample = now + 2
        try:
            row = dict(session=self.path.parent.name, elapsed_ms=round((now - self.start) * 1000),
                       oom_kill=None, memory_full_avg10=None)
            row.update(_kilobytes(self.proc / "meminfo", ("MemAvailable", "SwapFree")))
            for line in _lines(self.proc / "vmstat"):
                fields = line.split()
                if len(fields) == 2 and fields[0] == "oom_kill" and fields[1].isdigit():
                    row["oom_kill"] = int(fields[1])
                    break
            for line in _lines(self.proc / "pressure/memory"):
                if line.startswith("full "):
                    for field in line.split():
                        if field.startswith("avg10="):
                            try:
                                pressure = float(field[6:])
                                if math.isfinite(pressure):
                                    row["memory_full_avg10"] = pressure
                            except ValueError:
                                pass
                    break
            row.update(_process_memory(self.proc, identity))
            flags = os.O_WRONLY | os.O_APPEND | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK
            with open(self.path, "a", opener=lambda path, _: os.open(path, flags, 0o600)) as log:
                log.write(json.dumps(row, allow_nan=False) + "\n")
        except (OSError, ValueError, IndexError):
            # Diagnostics must not block actions on unavailable counters or storage.
            return
