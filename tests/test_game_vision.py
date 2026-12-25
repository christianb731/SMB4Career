import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.game_vision import Vision, difference


@unittest.skipUnless(shutil.which("magick"), "requires ImageMagick")
class VisionTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.vision = Vision(self.root / "templates")
        self.white = self.fixture("white", "white")
        self.black = self.fixture("black", "black")
        self.split = self.fixture("split", "black", "-fill", "white", "-draw", "rectangle 0,0 3,3")
        self.left = [[0, 0, 0.5, 1]]

    def fixture(self, name, color, *options):
        path = self.root / (name + ".png")
        subprocess.run(["magick", "-size", "8x4", "xc:" + color, *options, str(path)], check=True)
        return path

    def test_region_and_difference(self):
        self.assertEqual(self.vision.classify(self.white)["state"], "unknown")
        self.vision.learn(self.split, "main_menu", self.left, "left")
        result = Vision(self.vision.folder).classify(self.white)
        self.assertEqual(result["state"], "main_menu")
        self.assertEqual(result["template"], "left")
        self.assertEqual(result["score"], 1)
        self.assertEqual(self.vision.classify(self.black)["reason"], "poor_match")
        self.assertEqual(difference(self.white, self.split), 0.5)
        self.assertEqual(difference(self.white, self.black), 1)
        self.assertEqual(difference(self.split, self.split), 0)

    def test_each_region_must_match(self):
        self.vision.learn(self.white, "dialog", [[0, 0, 1, 1], [0.5, 0, 0.5, 1]], "dialog")
        self.assertEqual(self.vision.classify(self.split)["score"], 0)

    def test_competing_states(self):
        self.vision.learn(self.white, "batting", self.left, "one")
        self.vision.learn(self.white, "batting", self.left, "two")
        self.assertEqual(self.vision.classify(self.white)["state"], "batting")
        near = self.fixture("near", "#fafafa")
        self.vision.learn(near, "pitching", self.left, "three")
        result = self.vision.classify(self.white)
        self.assertEqual(result["state"], "unknown")
        self.assertEqual(result["reason"], "ambiguous")

    def test_blocking_indicator_overrides_even_a_closer_menu_match(self):
        self.vision.learn(self.white, "main_menu", self.left, "play")
        self.vision.learn(self.fixture("near", "#f7f7f7"), "dialog", self.left, "blocked-online")
        result = self.vision.classify(self.white)
        self.assertEqual(result["state"], "dialog")
        self.assertEqual(result["template"], "blocked-online")

    def test_bad_inputs(self):
        path = self.vision.learn(self.white, "pause", self.left, "safe")
        with self.assertRaises(FileExistsError):
            self.vision.learn(self.black, "pause", self.left, "safe")
        for state, regions, label in [
            ("unknown", self.left, "test"), ("pause", self.left, "../escape"),
            ("pause", [], "test"), ("pause", [[0.8, 0, 0.5, 1]], "test"),
            ("pause", [[0, 0, 0.0001, 1]], "test"),
        ]:
            with self.assertRaises(ValueError):
                self.vision.learn(self.white, state, regions, label)
        with patch("src.game_vision.subprocess.run", side_effect=FileNotFoundError):
            self.assertEqual(self.vision.classify(self.white)["state"], "unknown")
        self.assertEqual(self.vision.classify(path)["state"], "unknown")
        path.write_text("{}")
        self.assertEqual(self.vision.classify(self.white)["state"], "unknown")

    def test_separate_sixteen_ten_profile(self):
        wide = self.fixture("wide", "white")
        tall = self.root / "tall.png"
        subprocess.run(["magick", "-size", "16x10", "xc:black", str(tall)], check=True)
        self.vision.learn(wide, "title", self.left, "ready")
        self.assertEqual(self.vision.classify(tall)["state"], "unknown")
        self.vision.learn(tall, "title", self.left, "ready")
        for png in (wide, tall):
            self.assertEqual(self.vision.classify(png)["template"], "ready")
            self.assertEqual(self.vision.classify(png)["state"], "title")
