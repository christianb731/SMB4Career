"""Short, explicitly authorized controller traces for offline review."""

import json
import os
import time

from .game_input import RecordPad


def _steps(frames, snapshots):
    steps = []
    view = 0
    for frame in frames:
        remaining = frame["duration_ms"]
        start = frame["at_ms"]
        while remaining:
            while view + 1 < len(snapshots) and snapshots[view + 1]["at_ms"] <= start:
                view += 1
            hold = min(5000, remaining)
            end = start + hold
            after = view
            while after + 1 < len(snapshots) and snapshots[after + 1]["at_ms"] <= end:
                after += 1
            steps.append(dict(op="input", buttons=frame["buttons"], axes=frame["axes"],
                              hold_ms=hold, delay_ms=0, before=snapshots[view]["state"],
                              expect=snapshots[after]["state"]))
            remaining -= hold
            start = end
    return steps


def record(index, seconds, guard, snapshot, path):
    if type(seconds) not in (int, float) or not 0 < seconds <= 30:
        raise ValueError("Recording duration must be positive and at most 30 seconds")
    guard()
    frames = []
    snapshots = []
    trace = dict(complete=False, frames=frames, snapshots=snapshots)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as output:
        pad = None
        try:
            pad = RecordPad(index)
            guard()
            initial = snapshot()
            snapshots.append(dict(initial, at_ms=0))
            start = time.monotonic()
            deadline = start + seconds
            next_capture = start + 1
            last_poll = start
            max_gap = 0
            while time.monotonic() < deadline:
                guard()
                now = time.monotonic()
                if now >= deadline:
                    break
                if now >= next_capture and deadline - now > 0.5:
                    snapshots.append(dict(snapshot(), at_ms=round((now - start) * 1000)))
                    next_capture = now + 1
                    continue
                buttons, axes = pad.sample()
                max_gap = max(max_gap, now - last_poll)
                last_poll = now
                at = round((now - start) * 1000)
                if not frames or buttons != frames[-1]["buttons"] or axes != frames[-1]["axes"]:
                    if frames:
                        frames[-1]["duration_ms"] = at - frames[-1]["at_ms"]
                    frames.append(dict(at_ms=at, buttons=buttons, axes=axes, duration_ms=0))
                time.sleep(min(0.02, max(0, deadline - time.monotonic())))
            if not frames:
                raise RuntimeError("No controller samples during recording window")
            elapsed = round(seconds * 1000)
            max_gap = max(max_gap, deadline - last_poll)
            frames[-1]["duration_ms"] = max(0, elapsed - frames[-1]["at_ms"])
            guard()
            snapshots.append(dict(snapshot(), at_ms=elapsed))
            guard()
            steps = _steps(frames, snapshots)
            trace.update(complete=True, replay=dict(op="sequence", steps=steps))
            return dict(path=str(path), duration_ms=elapsed, frames=len(frames),
                        snapshots=len(snapshots), max_poll_gap_ms=round(max_gap * 1000),
                        steps=len(steps), exceeds_step_limit=len(steps) > 128,
                        unknown=any(s["state"] == "unknown" for s in snapshots))
        except BaseException as exc:
            if frames:
                elapsed = round((min(time.monotonic(), deadline) - start) * 1000)
                frames[-1]["duration_ms"] = max(0, elapsed - frames[-1]["at_ms"])
            trace["error"] = str(exc) or type(exc).__name__
            raise
        finally:
            try:
                if pad is not None:
                    pad.close()
            finally:
                json.dump(trace, output, allow_nan=False, indent=2)
                output.write("\n")
