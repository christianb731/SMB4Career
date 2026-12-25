# Automation notes · 24 December 2026

**E15 reached pause after the first out in a live, agent-directed Exhibition.** See [evidence and limits](EXHIBITION_ACCEPTANCE.md). E16 reproduced autonomous navigation and needed an agent recovery after a batting recognition timeout. The revised replay needs independent live validation. Never run the old desktop recorder alongside this host.

## Operator next session

From a normal KDE desktop terminal in the project folder with SMB4 closed, Steam offline, clean launch options and no other tester, run the following command when the agent is ready.

```sh
python3 -m src.bridge host --launch --smoke
```

Answer the checks truthfully. Leave the terminal open and allow the game to keep focus. Tell Codex the host is ready or send the error. No manual screenshots needed initially. Stop with Ctrl+C in that terminal or `python3 -m src.bridge stop` from the project root. Verify the game exits normally if the helper stops. The guard has a 90-minute limit. If a backup changed, follow [preflight](PREFLIGHT.md) before retrying. Do not weaken sandbox permissions.

## Replay scope

The opt-in smoke command starts the guarded keyboard host, waits for READY, rechecks it, and follows [the E15 route](../experiments/automation/exhibition.json). A private template set matching the installed executable is required. Use the same English UI and aspect ratio. The expected start is Nemesis at Moose with the captured split Ego and a random stadium. The route selects Sakura Hills, Day/Fair, three innings and DH on. It checks for the first batter's HUD with no outs, the next batter's Up to Bat card and one out, then requests pause, verifies a second pause frame and waits for review. It sends no swings. A walk, a different fixture, unexpected prompts, focus loss or missed visual evidence can stop the route. Never resubmit a failed route blindly. Keep the host open for review. Emergency stop remains available throughout.

The batting templates describe layout, not players. `lhb-no-outs` and `rhb-no-outs` read only fixed HUD parts: the SUBSTITUTE and STRATEGIZE buttons, the STAMINA label, the SP badge, the pitcher panel's VEL/JNK/ACC and MOJO/FITNESS labels, and the out lights showing zero outs. The batter's POW/CON/SPD labels were dropped after E42, because a trait banner (for example Outside Pitch) slides across them as the HUD appears. They read no names, faces or stat bars. The HUD sits on the side opposite the batter: a left-handed batter stands on the right with the HUD on the left, and a right-handed batter is the mirror image. A switch hitter therefore changes side with the opposing pitcher's hand. The zero-out lights stop these templates from matching at one out, where `nemesis-one-out` must win, because a wait accepts only the single best label. `up-to-bat` reads only the team logo on the card and the SUBSTITUTE and PLAY BALL! buttons. The see-through header, labels and PRESSURE box varied with the stadium behind them. Player identity in the fixed lineup comes from the visual review, not from the templates. Both the 16:9 and 16:10 sets contain all three, and the old player-specific files are kept with a `.player-specific.retired` suffix.

For stepwise discovery use `python3 -m src.bridge host --launch`. Add `--ready` to advance only the calibrated startup prompt. During automatic steps inspect actions.jsonl and host_health.jsonl directly. Wait until the route stops before sending normal commands. A matching ONLINE indicator is a blocking dialog, including when the underlying menu also matches. Verify Steam Offline Mode before launch. If an online indicator appears, stop navigation and exit normally. On this machine the display and controller device are accessible only to the desktop host. No additional desktop permissions are needed for keyboard mode.

## Orchestrator

1. Run `python3 -m unittest -q`. Review the private desktop-probe.json and current.json under artifacts/private/bridge. The CLI uses single-use, short-lived local JSON requests and only SMB4 operations. No network listener or arbitrary shell. X11, Wayland and session bus connect all returned EPERM in the agent sandbox. PID 1 was Codex and /dev/input and /dev/uinput were absent. The operator's desktop is the authority. Steam Input and Proton compatibility remain unknown.
2. Check `python3 -m src.bridge status` then `python3 -m src.bridge capture`. If startup is still in progress, read the private session actions.jsonl first. No implicit retries. Use activate only for a verified game window. If necessary check [window conditions](GAME_WINDOW.md). Steam screenshots remain a separate fallback via src.steam_captures.
3. Have Terra review unfamiliar private sessions/SESSION/frames/NNNNNN.png. No accepting notices or entering online modes. Calibrate reviewed states using `python3 -m src.routes learn SESSION NNNNNN.png STATE LABEL '[[0,0,1,1]]'` with distinctive normalized regions replacing the whole-frame example. Test held-out frames with `python3 -m src.routes inspect SESSION NNNNNN.png`. See [screen calibration](GAME_VISION.md). There are no shipped real templates.
4. Only after confirming the actual screen and button, use a single reviewed command such as `python3 -m src.bridge send '{"op":"input","before":"title","buttons":["A"],"hold_ms":100,"delay_ms":500}'`. Verify both frames. Dispatch, game receipt, response and state recognition are separate. Stop on ambiguity. Use `python3 -m src.routes draft SESSION ACTION_ID ...` to generate a candidate route from reviewed inputs. Review and save private JSON, then use `python3 -m src.bridge run FILE`. An experiment request has op experiment, id B01, unique match and segment labels and a steps list. Each input step requires before and expect. Use wait with expect and timeout_s. Never assume a changed label proves a completed PA.
5. Run the [B01 session card](../experiments/BASELINE.md), verify final ruling and next batter, pause and capture. Check results, request close only when appropriate, confirm exit then finish. Review with `python3 -m src.bridge_report SESSION`. Preserve failures in the ledger. Use `python3 -m src.smoke_review SESSION` for the separate visual smoke review. Verify the first out and the next batter independently. The B01 event coverage report still requires player observations.

Targeted XSendEvent keyboard input opened Exhibition and paused the game in E15. Real key-down duration included process and focus checks. Do not use these timings for swings. Optional virtual pad mode needs authorized uinput access and a dedicated session. This machine has libevdev.so.2 but lacks python-evdev. Live gamepad discovery remains unverified. Use --pad only with no competing consumers or desktop bindings. Never run as root. Recording requires python-evdev and explicit device selection. See [input and replay](GAME_INPUT.md).

## Detached start for agents

`python3 -m src.agent_smoke start` starts the same `src.bridge auto-smoke` run in its own process session, with stdin closed and output in a private `artifacts/private/bridge/agent-smoke-<UTC>.log`. An agent's tool timeout, interrupt or exit can't signal it. Before launching, the command refuses if a previous detached run is still alive, the bridge marker is active or SMB4 is visible. All other checks stay inside `auto-smoke`. `python3 -m src.agent_smoke status` reports the PID, log tail, new session ID and the last few actions without the nonce. `python3 -m src.agent_smoke wait --timeout N` returns when the run exits or after N seconds. Stop with `python3 -m src.bridge stop`. Cleanup and review are unchanged.

A supervisor process owns the bridge and sends desktop notifications with `notify-send`. Notifications are best effort and never affect the run.

| Notification | When | What the operator does |
| --- | --- | --- |
| SMB4 test starting | Before launch | Keep off the mouse and keyboard. E23 showed that moving the mouse switches the menus to mouse mode and stops the route. |
| Automatic steps finished | The route stopped, by passing or failing; the game stays open for review | Keep hands off while the agent reviews. |
| Is Claude still there? | No bridge activity for 10 minutes after the route stopped; repeats every 10 minutes. This is an alert, not a time limit. The game stays open for as long as the agent needs, up to the guard's own 90-minute limit. | Check the terminal. Claude may be waiting for an answer. If the agent is gone, run `python3 -m src.bridge stop` from the project root. |
| Claude is done with the game | The bridge host exited after finish, stop or a failure | The computer is free. |
| SMB4 test did not start | The guards refused before any session started | Read the reason. Nothing was launched. |

Answering the agent in a terminal takes focus away from the game, and close then refuses with `SMB4 lost foreground or X input focus` (E24). Use `python3 -m src.bridge activate` on the verified game window, then close. Project hooks in `.claude/settings.json` also send a desktop popup whenever Claude Code asks a question or needs permission.

E20 and E21 were started from an agent's own command context and both ended in an interrupt signal whose sender is unknown. Detaching removes one candidate source: the agent's shell. Treat that as untested until a detached run either completes or fails some other way.

## Direct desktop start for Codex

With the operator's authorization for offline Exhibition, run the exact approved command from this checkout in the desktop execution context.

```sh
python3 -m src.bridge auto-smoke
```

This starts one keyboard smoke run immediately. Keep Steam running in Offline Mode, SMB4 closed and the game focused after launch. The desktop probe must see the actual host processes and display. The normal guarded host retains its interactive questions. This dedicated command verifies the Steam offline preference and latest logged connection state, checks a unique local launch profile and installation inventory, then repeats the checks under the existing exclusive guard with the pinned build and save backup. Steam records can be stale. Confirm the in-game OFFLINE label from the saved frames. The route stops on a recognized online indicator or unexpected selection. The private templates for 16:9 remain in the build directory. The 16:10 layout uses its own `16x10/` subdirectory. Each layout requires independent calibration. The startup file inventory checks the original set only. A missing live layout or selection may stop the route after launch. In particular the 16:10 set has no positive ONLINE sample. Keep the Steam checks and explicit OFFLINE menu regions in place.

For keyboard smoke runs the 120 ms horizontal arrow tap uses one helper. It revalidates the target before release and the host checks focus again afterward. The logged dispatch interval includes verification overhead. If Right from Random shows Apple Field, the route can send one more Right after verifying Apple Field again. It still requires the Sakura Hills Day/Fair template before confirming the stadium. An unexpected selection stops dispatch.

Monitor the private action log until the automatic route finishes or stops. The host stays available for evidence review. Use the usual close, status and finish procedure. Emergency stop is `python3 -m src.bridge stop`. The command prefix can be saved in Codex permissions for future runs. This starts a single session on demand and installs no login service.
