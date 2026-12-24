# Automation handoff · 24 December 2026

**Prototype. No live acceptance yet.** The prior manual session E08 ended. No verified navigation, input, PA or pause capture. Resume here before player-lock research. Never run the old desktop recorder alongside this host.

## Operator next session

From a normal KDE desktop terminal in the project folder with SMB4 closed, Steam offline, clean launch options and no other tester, run the following command when the agent is ready.

```sh
python3 -m src.bridge host --launch
```

Answer the checks truthfully. Leave the terminal open and allow the game to keep focus. Tell Codex the host is ready or send the error. No manual screenshots needed initially. Stop with Ctrl+C in that terminal or `python3 -m src.bridge stop` from the project root. Verify the game exits normally if the helper stops. The guard has a 90-minute limit. If a backup changed, follow [preflight](PREFLIGHT.md) before retrying. Do not weaken sandbox permissions.

## Orchestrator

1. Run `python3 -m unittest -q`. Review the private desktop-probe.json and current.json under artifacts/private/bridge. The CLI uses single-use, short-lived local JSON requests and only SMB4 operations. No network listener or arbitrary shell. X11, Wayland and session bus connect all returned EPERM in the agent sandbox. PID 1 was Codex and /dev/input and /dev/uinput were absent. The operator's desktop is the authority. Steam Input and Proton compatibility remain unknown.
2. Check `python3 -m src.bridge status` then `python3 -m src.bridge capture`. If startup is still in progress, read the private session actions.jsonl first. No implicit retries. Use activate only for a verified game window. If necessary check [window conditions](GAME_WINDOW.md). Steam screenshots remain a separate fallback via src.steam_captures.
3. Have Terra review unfamiliar private sessions/SESSION/frames/NNNNNN.png. No accepting notices or entering online modes. Calibrate reviewed states using `python3 -m src.routes learn SESSION NNNNNN.png STATE LABEL '[[0,0,1,1]]'` with distinctive normalized regions replacing the whole-frame example. Test held-out frames with `python3 -m src.routes inspect SESSION NNNNNN.png`. See [screen calibration](GAME_VISION.md). There are no shipped real templates.
4. Only after confirming the actual screen and button, use a single reviewed command such as `python3 -m src.bridge send '{"op":"input","before":"title","buttons":["A"],"hold_ms":100,"delay_ms":500}'`. Verify both frames. Dispatch, game receipt, response and state recognition are separate. Stop on ambiguity. Use `python3 -m src.routes draft SESSION ACTION_ID ...` to generate a candidate route from reviewed inputs. Review and save private JSON, then use `python3 -m src.bridge run FILE`. An experiment request has op experiment, id B01, unique match and segment labels and a steps list. Each input step requires before and expect. Use wait with expect and timeout_s. Never assume a changed label proves a completed PA.
5. Run the [B01 session card](../experiments/BASELINE.md), verify final ruling and next batter, pause and capture. Check results, request close only when appropriate, confirm exit then finish. Review with `python3 -m src.bridge_report SESSION`. Preserve failures in the ledger. A complete live end-to-end test remains outstanding.

Default targeted keyboard uses XSendEvent and may be ignored. Optional virtual pad requires existing authorized uinput access, dedicated session and python-evdev. Local package index lists python313-evdev for Python 3.13. Check `python3 -m src.bridge doctor` on the desktop before considering installation. Use --pad only with no competing consumers or desktop bindings. A virtual pad is system-wide despite foreground checks. Never run the host as root. Recording is opt-in via --record-device N and a record request. See [input and replay](GAME_INPUT.md). Review drafts before `python3 -m src.routes replay TRACE`. No game protection changes.
