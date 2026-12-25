"""Offline screen matching against private, manually labeled PNG samples."""

import json
import math
import re
import struct
import subprocess
from pathlib import Path

STATES = {
    "main_menu", "exhibition_setup", "team_selection", "controller_assignment",
    "loading", "batting", "pitching", "active_play", "pa_complete", "pause",
    "substitution", "match_complete", "dialog", "title", "play_menu", "lineup",
    "settings", "unknown",
}

WIDTH, HEIGHT = 192, 108
MAX_ERROR = 0.035
MIN_MARGIN = 0.025
LABEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}")


def _frame(png: Path) -> tuple[float, bytes]:
    if not png.is_file() or png.is_symlink():
        raise ValueError("Expected a regular PNG file")
    data = png.read_bytes()
    if data[:16] != b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR" or len(data) < 24:
        raise ValueError("Invalid PNG header")
    width, height = struct.unpack(">II", data[16:24])
    if not width or not height or width * height > 40_000_000:
        raise ValueError("Invalid image size")
    result = subprocess.run(
        ["magick", "-regard-warnings", "png:-", "-alpha", "remove",
         "-colorspace", "sRGB", "-filter", "Box", "-resize", f"{WIDTH}x{HEIGHT}!",
         "-depth", "8", "rgb:-"],
        input=data, capture_output=True, check=True, timeout=5,
    )
    if len(result.stdout) != WIDTH * HEIGHT * 3:
        raise ValueError("Expected one RGB frame")
    return width / height, result.stdout


def _error(left: bytes, right: bytes) -> float:
    return sum(abs(a - b) for a, b in zip(left, right, strict=True)) / (255 * len(left))


def difference(before: Path, after: Path) -> float:
    """Mean absolute RGB change across the normalized frame. Raises on bad input."""
    return _error(_frame(before)[1], _frame(after)[1])


def _samples(pixels: bytes, regions: list) -> list[bytes]:
    if not isinstance(regions, list) or not 1 <= len(regions) <= 16:
        raise ValueError("Expected 1 to 16 regions")
    samples = []
    for box in regions:
        if not isinstance(box, list) or len(box) != 4 or any(
            type(v) not in (int, float) or not 0 <= v <= 1 for v in box
        ):
            raise ValueError("Expected normalized [x, y, width, height]")
        x, y, w, h = box
        if x + w > 1 or y + h > 1:
            raise ValueError("Region outside frame")
        left, right = round(x * WIDTH), round((x + w) * WIDTH)
        top, bottom = round(y * HEIGHT), round((y + h) * HEIGHT)
        if right <= left or bottom <= top:
            raise ValueError("Empty normalized region")
        samples.append(b"".join(
            pixels[(row * WIDTH + left) * 3:(row * WIDTH + right) * 3]
            for row in range(top, bottom)
        ))
    return samples


def _validate(state: str, label: str) -> None:
    if state not in STATES or state == "unknown":
        raise ValueError("Expected a known state")
    if not LABEL.fullmatch(label):
        raise ValueError("Invalid template label")


class Vision:
    def __init__(self, folder: Path):
        self.folder = folder

    def profile(self, aspect):
        if self.folder.is_symlink():
            raise ValueError("Invalid template directory")
        if abs(aspect / 1.6 - 1) <= 0.01:
            return self.folder / "16x10"
        return self.folder

    def learn(self, png: Path, state: str, regions: list, label: str) -> Path:
        _validate(state, label)
        aspect, pixels = _frame(png)
        samples = _samples(pixels, regions)
        record = dict(version=1, state=state, aspect=aspect, regions=regions,
                      samples=[sample.hex() for sample in samples])
        folder = self.profile(aspect)
        folder.mkdir(mode=0o700, parents=True, exist_ok=True)
        if folder.is_symlink():
            raise ValueError("Invalid template directory")
        path = folder / (label + ".json")
        with path.open("x", encoding="ascii") as stream:
            json.dump(record, stream)
        return path

    def classify(self, png: Path) -> dict:
        result = {"state": "unknown", "score": 0.0, "template": None}
        try:
            if self.folder.is_symlink():
                return dict(result, reason="invalid_folder")
            if not self.folder.exists():
                return dict(result, reason="no_templates")
            aspect, pixels = _frame(png)
            folder = self.profile(aspect)
            if folder.is_symlink():
                return dict(result, reason="invalid_folder")
            if not folder.exists():
                return dict(result, reason="aspect_mismatch")
            paths = sorted(p for p in folder.iterdir() if p.suffix == ".json")
            if not paths:
                return dict(result, reason="no_templates")
            best = {}
            for path in paths:
                if path.is_symlink() or not path.is_file() or path.stat().st_size > 2_100_000:
                    raise ValueError("Invalid template")
                record = json.loads(path.read_text(encoding="ascii"))
                state = record["state"]
                _validate(state, path.stem)
                if record["version"] != 1 or not isinstance(record["samples"], list):
                    raise ValueError("Invalid template format")
                if not math.isfinite(record["aspect"]) or record["aspect"] <= 0:
                    raise ValueError("Invalid template aspect ratio")
                current = _samples(pixels, record["regions"])
                errors = [_error(sample, bytes.fromhex(reference))
                          for sample, reference in zip(current, record["samples"], strict=True)]
                if abs(aspect / record["aspect"] - 1) <= 0.01:
                    candidate = (max(errors), path.stem)
                    if state not in best or candidate < best[state]:
                        best[state] = candidate
        except (OSError, ValueError, TypeError, KeyError, OverflowError, RecursionError,
                subprocess.SubprocessError):
            return dict(result, reason="invalid_input_or_template")
        if not best:
            return dict(result, reason="aspect_mismatch")
        # A menu can still be visible behind a notice or an ONLINE indicator.
        # Never authorize its selection when any reviewed blocker also matches.
        if "dialog" in best and best["dialog"][0] <= MAX_ERROR:
            error, label = best["dialog"]
            return dict(result, state="dialog", candidate="dialog", score=1-error,
                        template=label, reason="matched")
        ranked = sorted((error, label, state) for state, (error, label) in best.items())
        error, label, state = ranked[0]
        result.update(score=1 - error, template=label, candidate=state)
        if error > MAX_ERROR:
            return dict(result, reason="poor_match")
        if len(ranked) > 1 and ranked[1][0] - error < MIN_MARGIN:
            return dict(result, reason="ambiguous", runner_up=ranked[1][2])
        return dict(result, state=state, reason="matched")
