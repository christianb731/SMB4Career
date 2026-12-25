"""Offline bridge checks using private temporary files and synthetic desktop events."""

import io
import json
import signal
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, call, patch

from src import automation, bridge, game_record


class Clock:
    def __init__(self):
        self.now = 100.0

    def monotonic(self):
        return self.now

    def sleep(self, seconds):
        self.now += seconds


class BridgeTests(unittest.TestCase):
    def test_interruption_names_signal(self):
        for sig in (signal.SIGINT, signal.SIGTERM):
            with self.subTest(signal=sig):
                with self.assertRaisesRegex(KeyboardInterrupt, f"^{sig.name}$"):
                    bridge.interrupt(sig, None)

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.clock = Clock()
        self.enterContext(patch.object(bridge.pf, "PRIVATE", self.root))
        self.enterContext(patch.object(bridge, "time", self.clock))
        self.channel = bridge.Channel("a" * 32)

    def test_one_use_command_and_reply(self):
        def serve(_):
            self.assertEqual(self.channel.take(), {"op": "status"})
            self.assertIsNone(self.channel.take())
            self.channel.reply({"ok": True})

        nonce = self.channel.nonce
        with patch.object(self.clock, "sleep", serve):
            self.assertEqual(bridge.client({"op": "status"}), {"ok": True})
        self.assertNotEqual(self.channel.nonce, nonce)
        self.channel.close()
        with self.assertRaises(RuntimeError):
            bridge.client({"op": "status"})

    def test_expired_or_replayed_command_consumed_once(self):
        for nonce, age in [(self.channel.nonce, 8), ("b" * 32, 0), (self.channel.nonce, -1)]:
            bridge.publish(self.channel.path / "request.json",
                           dict(nonce=nonce, created=self.clock.now - age, request={"op": "release"}))
            with self.assertRaises(ValueError):
                self.channel.take()
            self.assertIsNone(self.channel.take())

    def test_timeout_sets_stop_and_prevents_retry(self):
        with self.assertRaises(TimeoutError):
            bridge.client({"op": "status"}, timeout=.1)
        self.assertTrue((self.channel.path / "STOP").exists())
        with self.assertRaises(RuntimeError):
            bridge.client({"op": "status"})

    def test_emergency_does_not_require_fresh_heartbeat(self):
        self.clock.sleep(6)
        with self.assertRaises(RuntimeError):
            bridge.client({"op": "capture"})
        result = bridge.client({"op": "stop"})
        self.assertTrue(result["stop_requested"])
        self.assertFalse(result["release_confirmed"])
        self.assertTrue((self.channel.path / "STOP").exists())


class ActionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.clock = Clock()
        self.window = Mock()
        self.window.check.return_value = {"focused": True}
        self.window.capture.side_effect = lambda path: path.write_bytes(b"frame")
        self.vision = Mock()
        self.vision.classify.return_value = dict(state="main_menu", template="home")
        self.pad = Mock()
        self.channel = Mock(path=self.folder)
        self.channel.take.return_value = {"op": "finish"}
        self.timeline = Mock(prev=None, counts={"B01": {}})
        self.enterContext(patch("sys.stdout", new=io.StringIO()))
        self.enterContext(patch.object(automation, "time", self.clock))
        self.enterContext(patch.object(automation, "Window", return_value=self.window))
        self.enterContext(patch.object(automation, "Vision", return_value=self.vision))
        self.enterContext(patch.object(automation, "Gamepad", return_value=self.pad))
        self.enterContext(patch.object(automation, "difference", return_value=.4))
        self.enterContext(patch.object(automation.pf, "process_state", return_value="not_seen"))
        self.enterContext(patch.object(automation.subprocess, "Popen", side_effect=AssertionError))
        self.input = dict(op="input", buttons=["A"], before="main_menu", expect="main_menu")

    def start(self, record_device=None, pad=True):
        self.host = automation.Automation(False, pad, record_device, lambda _: self.channel, {})
        return self.host.stream(self.folder, {"install_dir": "fake", "sha256": "fake"},
                                {"duration_s": 300, "sampling_hz": 2}, self.timeline)

    def execute(self, *commands, record_device=None):
        self.channel.take.side_effect = [dict(op="connect"), *commands, dict(op="finish")]
        list(self.start(record_device))
        self.channel.close.assert_called_once()
        return [entry.args[0] for entry in self.channel.reply.call_args_list
                if entry.args[0]["request"]["op"] not in {"connect", "finish"}]

    def test_reject_unsafe_commands(self):
        invalid = [
            [], {"op": "shell"}, {"op": "capture", "path": "elsewhere"},
            dict(self.input, before="loading"), dict(self.input, before="dialog"),
            dict(self.input, buttons=["F1"]), dict(self.input, axes={"RX": 2}),
            dict(self.input, hold_ms=True), dict(self.input, delay_ms=-1),
            dict(self.input, timeout_s=float("nan")), dict(op="record", seconds=31),
            dict(op="sequence", steps=[{"op": "launch"}]),
            dict(op="sequence", steps=[{"op": "capture"}] * 129),
            dict(op="sequence", steps=[dict(op="input", before="pause")]),
            dict(op="recover", buttons=["A"], before="pause", expect="main_menu"),
        ]
        for req in invalid:
            with self.subTest(req=req), self.assertRaises(ValueError):
                automation.validate_action(req)

    def test_visual_change_is_separate_from_receipt(self):
        self.vision.classify.side_effect = [dict(state="main_menu", template="home"),
                                            dict(state="play_menu", template="play")]
        result, = self.execute(dict(self.input, expect="play_menu"))
        self.assertTrue(result["ok"])
        self.assertTrue(result["visual_transition"])
        self.assertTrue(result["expectation_met"])
        self.assertEqual(result["dispatch"], "sent")
        self.assertIsNone(result["received"])
        self.assertIsNone(result["responded"])
        self.assertEqual(self.pad.method_calls, [call.send(["A"], {}), call.release(), call.close()])
        summary = json.loads((self.folder / "automation.json").read_text())
        self.assertEqual(summary["verified_handoffs"], 0)

    def test_mismatched_source_blocks_input(self):
        result, = self.execute(dict(self.input, before="pause"))
        self.assertFalse(result["ok"])
        self.assertEqual(result["dispatch"], "not_sent")
        self.pad.send.assert_not_called()
        self.pad.close.assert_called_once()

    def test_keyboard_rejects_pad_only_button_before_any_keystroke(self):
        self.channel.take.side_effect = [dict(self.input, buttons=["A", "Y"]), dict(op="finish")]
        list(self.start(pad=False))
        result = self.channel.reply.call_args_list[0].args[0]
        self.assertFalse(result["ok"])
        self.window.key.assert_not_called()

    def test_late_matching_capture_times_out(self):
        def delayed_capture(path):
            self.clock.sleep(.5)
            path.write_bytes(b"late")

        self.window.capture.side_effect = delayed_capture
        result, = self.execute(dict(op="wait", expect="main_menu", timeout_s=.2))
        self.assertTrue(result["timeout"])
        self.assertFalse(result["ok"])

    def test_stop_during_hold_releases_and_ends_session(self):
        self.pad.send.side_effect = lambda *_: (self.folder / "STOP").touch()
        result, = self.execute(dict(self.input, hold_ms=500))
        self.assertFalse(result["ok"])
        self.assertTrue(result["released"])
        self.assertTrue(self.host.done)
        self.assertEqual(self.channel.take.call_count, 2)
        self.pad.release.assert_called_once()
        self.pad.close.assert_called_once()

    def test_focus_failure_during_hold(self):
        self.window.check.side_effect = [{"focused": True}, {"focused": True},
                                         RuntimeError("focus lost")]
        result, = self.execute(dict(self.input, hold_ms=1000))
        self.assertFalse(result["ok"])
        self.assertTrue(result["released"])
        self.pad.close.assert_called_once()

    def test_wait_timeout_stops_subsequent_action(self):
        request = dict(op="sequence", steps=[dict(op="wait", expect="pause", timeout_s=.2),
                                             self.input])
        result, = self.execute(request)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["steps"]), 1)
        rows = [json.loads(line) for line in (self.folder / "actions.jsonl").read_text().splitlines()]
        child, = [r for r in rows if r["kind"] == "result" and r["parent"] == result["id"]]
        self.assertTrue(child["timeout"])
        self.assertFalse(child["expectation_met"])
        self.pad.send.assert_not_called()

    def test_recording_authorized_device_only(self):
        with patch.object(game_record, "record", return_value={"steps": 1}) as record:
            result, = self.execute(dict(op="record", seconds=1), record_device=7)
        self.assertTrue(result["ok"])
        record.assert_called_once_with(7, 1, self.host.focus, self.host.snap,
                                       self.folder / result["recording"])
        self.pad.send.assert_not_called()

    def test_recording_disabled_by_default(self):
        with patch.object(game_record, "record") as record:
            result, = self.execute(dict(op="record", seconds=1))
        self.assertFalse(result["ok"])
        record.assert_not_called()

    def test_bad_envelope_does_not_dispatch(self):
        self.channel.take.side_effect = [ValueError("expired"), dict(op="finish")]
        events = list(self.start())
        self.assertEqual(events[0]["kind"], "rejected")
        self.assertFalse(self.channel.reply.call_args_list[0].args[0]["ok"])
        self.pad.send.assert_not_called()

    def ready_launch(self, frames, enabled=True):
        self.vision.classify.side_effect = frames
        self.channel.take.side_effect = [dict(op="finish")]
        stream = self.start()
        self.host.autostart = True
        self.host.ready = enabled
        with patch.object(automation.subprocess, "Popen"):
            return [row for row in stream if row and row["kind"] == "result"]

    def test_ready_is_opt_in(self):
        self.ready_launch([dict(state="title", template="ea-ready")], enabled=False)
        self.pad.send.assert_not_called()

    def test_ready_once_and_capture_unknown_destination(self):
        title = dict(state="title", template="ea-ready")
        blank = dict(state="unknown", template=None)
        records = self.ready_launch([blank, blank, title, title, blank])
        self.pad.send.assert_called_once_with(["A"], {})
        self.pad.release.assert_called_once()
        action, = [row for row in records if row["request"]["op"] == "input"]
        self.assertEqual(action["after"]["state"], "unknown")
        self.assertIsNone(action["received"])
        self.assertIsNone(action["responded"])

    def test_ready_blocks_dialog_after_first_match(self):
        title = dict(state="title", template="ea-ready")
        dialog = dict(state="dialog", template="notice")
        records = self.ready_launch([title, title, dialog, dialog])
        self.pad.send.assert_not_called()
        self.assertEqual(records[-2]["dispatch"], "not_sent")
        self.assertFalse(records[-2]["ok"])

    def test_ready_stops_at_other_menu(self):
        menu = dict(state="main_menu", template="home")
        self.ready_launch([dict(state="loading", template="intro"), menu, menu])
        self.pad.send.assert_not_called()

    def smoke_playback(self, labels, missing=None):
        cfg = automation.pf.load(automation.pf.ROOT / "experiments/automation/exhibition.json")
        from src.telemetry import Timeline
        self.timeline = Timeline(cfg)
        self.vision.folder = self.folder / "templates"
        self.vision.folder.mkdir()
        for name in set([s[1] for s in cfg["route"]] + [
                "ea-ready", "blocked-online", "nemesis-moose-load", "yatter-left", "yatter-right",
                "jock-up-next", "nemesis-one-out", "resume-offline"]):
            if name != missing:
                (self.vision.folder / (name + ".json")).touch()
        self.vision.classify.side_effect = [dict(state=state, template=label) for state, label in labels]
        self.host = automation.Automation(True, False, None, lambda _: self.channel, {},
                                          ready=True, smoke=True)
        with patch.object(automation.subprocess, "Popen"):
            stream = self.host.stream(self.folder, {"install_dir":"fake", "sha256":"fake"},
                                      cfg, self.timeline)
            return [r for r in stream if isinstance(r, dict) and r["kind"] == "result"]

    def test_smoke_route_replays_in_order_and_verifies_pause(self):
        title = ("title", "ea-ready")
        main = ("main_menu", "play-offline")
        setup = ("controller_assignment", "watch-unassigned")
        menu = ("play_menu", "exhibition-offline")
        away = ("team_selection", "away-team")
        ego = ("team_selection", "nemesis-moose-away")
        ready = ("team_selection", "ready-nemesis-moose")
        stadium = ("settings", "stadium-focus")
        sakura = ("settings", "sakura-day")
        lineup = ("lineup", "yatter-play")
        confirm = ("exhibition_setup", "confirm-play-ball")
        loading = ("loading", "nemesis-moose-load")
        out = ("batting", "nemesis-one-out")
        pause = ("pause", "resume-offline")
        results = self.smoke_playback([
            ("unknown", None), title, title, ("loading", "ea-loading"), main, main,
            menu, menu, setup, setup, away, away, ego, ego, ready, ready, stadium, stadium,
            sakura, sakura, lineup, lineup, confirm, confirm, loading, loading,
            ("batting", "yatter-right"), ("batting", "jock-up-next"), out, out, pause, pause])
        self.assertTrue(all(a["ok"] for a in results))
        self.assertEqual([r["request"]["op"] for r in results[-3:]], ["input","wait","finish"])
        self.assertEqual(results[-3]["request"]["buttons"], ["BACK"])
        self.assertEqual(results[-2]["after"]["state"], "pause")
        self.assertEqual(self.window.key.call_args_list[-2:], [call("Escape", True), call("Escape", False)])

    def test_stadium_extra_step_only_on_apple_and_only_once(self):
        from src.exhibition import press, steps
        start = press("settings", "stadium-focus", "RIGHT", "settings", 900)
        confirm = press("settings", "sakura-day", "A", "lineup", 1800)
        for label in ("sakura-day", "apple-day", "other"):
            route = steps([start, confirm], [])
            next(route)
            self.assertEqual(route.send({"after": {"template": "play-pad-prompts"}}), start)
            response = {"after": {"template": label}}
            action = route.send(response)
            if label == "apple-day":
                self.assertEqual(action, press("settings", "apple-day", "RIGHT", "settings", 900))
                action = route.send(response)
            self.assertEqual(action, confirm)

    def test_smoke_stops_on_online_indicator(self):
        title = ("title", "ea-ready")
        blocked = ("dialog", "blocked-online")
        results = self.smoke_playback([title, title, title, ("loading","ea-loading"), blocked, blocked])
        self.assertFalse(results[-2]["ok"])
        self.assertEqual(self.window.key.call_args_list, [call("Return", True), call("Return", False)])

    def test_smoke_require_private_templates_before_launch(self):
        with self.assertRaisesRegex(ValueError, "blocked-online"):
            self.smoke_playback([], missing="blocked-online")
        self.window.key.assert_not_called()

    def test_multiple_templates_only_allowed_while_observing(self):
        labels = ["yatter-left", "yatter-right"]
        self.vision.classify.side_effect = [dict(state="batting", template=t)
                                            for t in ("unrelated", "yatter-left")]
        result, = self.execute(dict(op="wait", expect="batting", template=labels))
        self.assertEqual(result["after"]["template"], "yatter-left")
        self.assertEqual(result["wait_frames"], ["000000.png","000001.png"])
        self.pad.send.assert_not_called()
        with self.assertRaises(ValueError):
            automation.validate_action(dict(self.input, template=labels))
        for bad in ([], [None], [""]):
            with self.assertRaises(ValueError):
                automation.validate_action(dict(op="wait", expect="batting", template=bad))
