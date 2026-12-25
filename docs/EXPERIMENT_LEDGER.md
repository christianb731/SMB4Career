# Experiment and failure ledger

24 December 2026. Build **R01**, Python 3.13.18 observation-only source. No compiled game components. Source digest `c6f3794b01bb0a02c6f19e90fa7b650e7cd3a7203c335c2d6bacfa74991b450b` from `sha256sum src/*.py config/diagnostics.json | sha256sum`. App 1487210, Steam 17068112, executable 1.0.67709.0. [Local metadata](COMPATIBILITY.md) and [source revisions](EXISTING_RESEARCH.md).

| Experiment | Procedure | Actual result | Classification and follow-up |
|---|---|---|---|
| E00 | Inspect repository, upstream branches, commits, issues and related tools | Workspace had no usable Git repository. Shell Git DNS failed. GitHub connector supplied pinned files and recursive tree. No public live recorder found. | Desk review. Preserve source links. Recheck only on new evidence |
| E01 | Preflight inventory and upstream smb4paths with game override | One manifest and Proton profile. Windows helper found build but missed profile. | Reproduced Linux path gap. Use Proton adapter |
| E02 | Run baseline --tools vendor/smb4-mod-tools/tools --full --plan | Seven upstream digest comparisons succeeded. English table 7,364 entries. Two role tips, zero scoped pause matches. | Local file evidence. No inference about menu reachability. Private baseline-results.json |
| E03 | Inspect shipped raw league schema and join both DH lineups read-only | Schema 1625, 506 players with names, nine batters, eight defensive entries and four rotation entries per selected team | Stored data verified. Private stock.json and batch.json. No live identity |
| E04 | python3 -m unittest -q and synthetic JSONL import | 27 tests passed. Fixture exit 1, one duplicate removed, two releases, three PA starts and completions, one pause/resume and one half change. No match end or B02–05. | Intentional incomplete result. Initial run 2aa22d75a2cc42d79a325c2a588d9364. Final 3aba349cf630416c8489a00c3d3533ce. No live evidence |
| E05 | Snapshot and staged recovery with source and destination hashes | 47 files verified twice at source and matched at both destinations. Host closure unknown. | Byte integrity only. Recheck before play. Original directory untouched |
| E06 | Standalone check and guarded runner with local pins and generated batch | Exit 2. PID namespace obscures game process. Missing offline, clean setup, closed game, single-worker and recent timestamp confirmations. No observations. | Blocked. Initial c68f678ed7e640849a8ac07a80a117b8. Final 0e68698280644bfd9718fd8a63a66be3. Use normal desktop preflight |
| E07 | 24 December 2026, R01. Standalone readiness check with local pins and private batch | Exit 2. Host process visibility unavailable. Offline, clean installation and launch options, game closure, exclusive access and fresh timestamp unconfirmed. | Blocked before launch. No live session. Use the desktop check with the operator present. |
| E08 | 24 December 2026 20:36:56 UTC, R02; build 17068112, executable 1.0.67709.0 | Desktop guard passed; preflight blockers empty. Session `1e2ae369a2794525822a29b1ef9e3450`. Host heartbeat started; initial sample had no joystick slots. No game observation yet. | Guard status only; no live gameplay evidence. Await operator captures. |
| B01–B05 | [First batch](../experiments/BASELINE.md) | Unrun. No screenshots or match IDs | Awaiting operator captures |
| A–D and validation | [Transfer plan](CONTROL_TRANSITIONS.md) | Unrun, zero verified control transfers | Closed pending tracking, mechanism and boundary |

Local evidence is under `artifacts/private/`. Review preflight.jsonl, last-fixture.txt, last-check.txt and sessions/<id>/{session.json,events.jsonl,events.csv,summary.txt}. No account material should be shared. The Windows upstream regression suite and the other two projects’ tests were not run. A fixture expected to return 1 is never counted as a game success.

## Keep these failure modes

* F01. Steam path override alone did not resolve Proton saves. Do not pick the newest account or assume absence of a visible profile means no backup is needed.
* F02. The community contributor’s Watch capture was unsuccessful, Step Out association unreliable, and a camera trial flashed. These are upstream reports only. Do not rerun unrelated camera experiments.
* F03. E06 rejected missing live prerequisites before any game input. Repeating from the same isolated namespace will not supply host evidence. Never set attestations based on a fixture or a stored Steam preference.
* F04. The synthetic excerpt omits target confirmation and two appearances have neither release evidence nor a reported owner. The comparison groups flag both. Recheck the actual timestamps and participant evidence rather than filling gaps.

Append date, build/digest, configuration and hypothesis, expected observation, session ID, actual result, errors, recovery and next discriminating check for every new attempt. Keep negative results when a later attempt succeeds.

## R02 · 24 December 2026

Added the desktop confirmation helper. All 30 automated tests passed, including three mocked desktop cases. The helper rejected noninteractive input with exit 2 as intended. No live launch or game evidence. The original runner and preflight guard are unchanged.

## R03 · 24 December 2026

E09 checked visual access during E08. The active R02 runner continued to emit heartbeats. X11, Wayland and the desktop session bus were inaccessible to the agent. No authorized desktop control tool was available. Sol added an independent Steam screenshot importer and all 33 tests passed. The initial scan returned zero matching local files. This is a collection result only. Await an in-game screenshot before assessing B01. The running guard did not need a restart.

## R04 · 24 December 2026

E10. 33 baseline tests passed before bridge work. Agent desktop socket connections failed with EPERM. E08 closed. Added guarded host, local CLI, capture, recognition, input, trace and review tooling. 80 tests passed at the interim checkpoint including mocks. No live bridge acceptance result. Resume from [automation notes](AUTOMATION.md).

## R05 · 24 December 2026

Build 17068112, executable 1.0.67709.0; bridge/template source digest `d798e5584cc797746ed2657103f0bb8d2e263f7a2fe7fad3923ebe8a48bb6049`. Evidence details remain in `artifacts/private/`.

| Experiment | Procedure | Actual result | Classification and follow-up |
|---|---|---|---|
| E11 | Session `c52779c447f742ec89e41e24e09b2e76`; guarded preflight with the existing snapshot and save-profile check | Preflight rejected unexpected installation entries and a save profile differing from the snapshot. No observations were accepted and no gameplay began. A fresh backup was made only after the profile was verified. | Invalid/blocked before launch; preserve the failed check. Do not treat old backup state as current. Next live session must repeat locked preflight and verify the fresh backup. |
| E12 | Bridge session `cb394dedface47b1bd80504b8cbd12ec`; bridge capture and template training on the ready screen | Terra confirmed frame `000024.png` showed EA READY. The trained `ea-ready` template rejects blank frame `000023.png`. No held-out positive is available. Steam at 16:14:59 local dropped the game PID; `-1` is an unavailable exit code, so cause is unknown. Finish succeeded and the cache finalized as `vkd3d-proton.cache`, now recognized narrowly. No plate appearance, input receipt, or control transition was established. Neither input nor close was requested. | Template result is a limited visual classification, pending a held-out positive and independent sequence review. Check the narrowly recognized cache on the next start. Keep gameplay change gates closed pending reliable live tracking, a supported mechanism and validated boundary. |

## R06 · 24 December 2026

Build 17068112, file version 1.0.67709.0, same executable SHA-256 as E12. Both launches used the guarded keyboard host with the private baseline batch. Each passed locked installation and backup checks. The reports remain in the corresponding private session folders.

- **E13** · `9d35fa9c118f45b0a2e83cc39ec01f58`. Test whether the E12 template generalizes across launches and whether READY responds to one Return. Animated frames 25–26 failed the title match as intended. Frame 27 scored 1.0, independently confirmed by Terra. The pre-input capture and the error capture failed at import and wmctrl respectively. Their old errors combine command failure and timeout. Action `a246e679c3f045b1956a433f928a2ed8` took 20.73 s and sent nothing. Steam stopped tracking the game at 16:20:40 local. No focus change or close request by the bridge. Both E12 and E13 coincided with missing overlay frames and widespread desktop stalls. Immediately after E13, Linux memory pressure full avg60 was 44.70%, with roughly 45 MiB free swap. The host lifetime OOM count was 2 with no baseline or victim identity. Memory exhaustion is plausible, cause unresolved. The Steam GPU process message was from its browser. Guard finished. Retry with more available RAM and periodic pressure and game RSS samples.
- **E14** · `d6cbbf55e4f04c979617cb0fb636879d`. Test startup under reduced host load. 43 samples, minimum available RAM 5,156,808 KiB, peak sampled game RSS 3,947,856 KiB, full avg10 peaked at 0%, OOM counter unchanged. Captures 28 and 29 matched READY. Action `41f46263366344caa30da4cc225b5e7d` sent and released Return. Frame 30 showed a load message alongside READY, 31 showed loading, 32–33 an intro and 34–35 the main menu with PLAY selected. Startup can progress without input, so receipt remains unresolved. Terra confirmed **ONLINE** on both menu frames and Steam logged a connected state during this run, overriding the startup declaration. No Play or Exhibition input. Calibrated a private blocking template on frame 34, confirmed on 35 and before graceful close on 36. Exit verified and guard finished. Save snapshot still matched. Retry only after Steam enters Offline Mode and review the game indicator before Play.

The READY classifier now abstains on the mixed load prompt. A recognized online indicator blocks navigation even if a menu matches. No live PA, pause or control transfer evidence in these sessions.

## R07 · 24 December 2026

**E15** · [Live Exhibition evidence](EXHIBITION_ACCEPTANCE.md) · Session `814928571fe245dc817dfc6142a13a53`, build 17068112, executable 1.0.67709.0, same digest as E12. Test H15 by driving an offline Exhibition through PA 1, then requesting pause. After Steam logged off, OFFLINE was visible. The guarded keyboard host reached the main menu, Exhibition, the selected alternate fixture and the first out. Javy Yatter was followed by Jock Sports. The first pause request was rejected before dispatch on a dark frame. The next checked request sent and released Escape. Pause confirmed on frames 127–130 at 2–2 with one out. Normal window close and guard finish verified, profile byte comparison passed. No swing input, virtual controller test, native PA telemetry or transfer. The default B01–B05 plan remains incomplete.

The live discovery used 112 screenshots and 72 visual snapshots. The offline review recovered 12 ordered visual stages. Frame indices 0–18 precede the first successful window capture. Keep the raw failure and generic coverage gaps. The reviewed visual event stream is separate from the original logs. H16 remains pending a fresh run with the dedicated keyboard configuration. All 17 route checks matched saved frames in an offline precheck. These are calibration samples.

## R08 · 24 December 2026

**E16** · [Replay and recovery](EXHIBITION_ACCEPTANCE.md#e16--single-command-replay-and-recovery) · Session `040fda69ee6a4966bfec412e73afb327`, build 17068112, executable 1.0.67709.0, E12 digest. H16 failed on the original route. The keyboard script reached the match autonomously with the expected fixture. Sancha Silvio started and Yatter batted from the other side. Wait `ad74d813a2d04752a39da0e68666c8de` timed out. A separate agent-issued recovery sequence paused on the next batter at 0–0 with one out. The original action records and visual evidence remain separate. Normal close and backup equality verified. Recognition was revised for both stances and the variable card background. The revised wait logic matched both saved runs offline. H17 requires independent live replay. Do not repeat the pitcher-specific wait or declare an unattended pass from these recordings.

## E17 · 25 December 2026 UTC

Session `97114a3ddc864a22ac78ee6a8706492b` exercised the dedicated desktop auto-smoke command. The guarded host launched without terminal input. The READY wait timed out before any gameplay key dispatch. Frame 42 showed READY at 2880×1800 and offline inspection reported aspect_mismatch against the 2560×1440 templates. The game closed normally and the backup hashes matched. Both reports generated. H17 remains inconclusive. Verify the calibrated display layout before another run. No ownership evidence.

## E18 · 25 December 2026 UTC

Session `8510dd87f83f4c24a57df2c78f7396a5`, E17 build, 2880×1800. H17 incomplete. The new 16:10 profile reached PLAY. The automatic prompt change timed out during calibration. A later selection check refused dispatch when character art appeared behind an arrow. Narrowing the regions to team, assignment and OFFLINE indicators allowed agent-directed navigation. Random → Right showed Swagger Center instead of Sakura Hills. After exploratory stadium navigation the match used Swagger Center, Day/Fair, Nemesis at Moose, three innings and DH. Exclude this fixture from Sakura acceptance.

Private evidence includes Yatter (147), OUT #1 (159), Sports (161), one out (165–166), Taters with two outs (170) and a late pause (172–173). Offline checks rejected the one-out label on 148, 150, 154, 170 and 171. Two reports generated. Normal close verified and save hashes matched. No native PA coverage or control evidence. Requested 120 ms directional commands spanned 728–822 ms including verification and release. Test paired arrows to limit repeat exposure. The measured interval includes overhead and does not establish actual key dwell.

## E19 · 25 December 2026 UTC

Session `2fe08db7be68419a8efdc1c861f308cd`, E17 build, 2880×1800. The paired arrow trial reached away assignment but timed out looking for the old cursor position. After reconnect and calibration the Ego cursor moved from the fourth field (75) to the third (77), with values 87/88/70/88 unchanged. Random (81) → Apple Field (83) → Sakura Hills Day/Fair (85) used two separately guarded Rights. No game started. Closed normally, profile matched, reports generated. H17 remains open. Permit one additional Right on the Apple Field selection only and recheck Sakura before advancing.

## E20 · 25 December 2026 UTC

Session `c45e87ab201d4325aa16948a8c921d67`, same build. Fresh automatic trial interrupted at 41.923 s while waiting for READY. No key sent. The host logged KeyboardInterrupt, which can also represent SIGTERM. Source unknown. Both reports generated. The host exited and doctor still saw SMB4 running. No automatic restart, game close or post-exit save comparison. H17 inconclusive. Recheck process and backup before another authorized launch.

## E21 · 25 December 2026 UTC

Session `55998cdf064342e7a6e231a3874c5061`, E17 build, 2880×1800. E20 process absent and saves matched before launch. The unattended keyboard route reached the game intro without recovery. All 13 inputs recorded dispatch and release. The private review linked eight ordered stages across 69 frames, including offline Exhibition (70), away ready (78), Apple Field intermediate selection (82), Sakura Hills Day/Fair (84), lineup (86), confirmation (88) and Nemesis at Moose loading (90). Frame 104 shows the team intro. The wait for Yatter ended with KeyboardInterrupt at 174.670 s. The bridge exited while the game process remained visible. Host OOM counter unchanged. As in E20, the log cannot distinguish termination signals. Both reports generated. H17 incomplete, with no observed PA, pause or control transfer.

## E22 · 25 December 2026 UTC

Session `b2720b2e53ce4045a026a1d579ad4482`, E17 build, 2880×1800. First run started by Claude Code with `python3 -m src.agent_smoke start`, detached from the agent's shell. The auto-smoke guards passed and the route ran unattended with no interrupt signal, unlike E20 and E21. All 13 keyboard inputs recorded dispatch and release, with no recovery. The route reached Sakura Hills Day/Fair, the lineup, confirmation and Nemesis at Moose loading (87). The Yatter wait timed out at 209.742 s (`83afd08936714a628c1ad2ba9fc6708c`, best `nemesis-one-out` 0.834, poor match).

Visual review by Claude: the Due Up card (108) listed Yatter, Sports and Taters, with Sancha Silvio pitching. Frame 115 shows Yatter batting with the HUD mirrored to the left. Frame 121 shows strike 2. The 16:10 set held only `yatter-left`, taught on E18 frame 156 with Joeffrey Rockman starting and the HUD on the right. This is the E16 starter-dependent mirror at the 16:10 layout. The performance overlay was present in E18 too, so it is not the cause. The HUD appears only between pitches: one of the 18 captures taken during the wait showed it, about 48 s in, with 12 s of the 60 s limit left. The validator caps a wait at 60 s, so the timeout was kept.

A passive capture (123) showed the bottom of the 1st with no pause. Graceful close, process exit and finish verified. Saves matched the verified backup (83 files). Host OOM counter unchanged at 2. Both reports generated: PA 0 of 1, pause 0 of 1. H17 incomplete. No PA completion, pause or control evidence.

After the session, a 16:10 `yatter-right` template was taught on frame 115, using the 16:9 `yatter-right` regions with a shorter name strip that stays above the overlay. A scratch test matched only frame 115 across E22 104–123 and E18 146–174. E18 147 and 156 still match `yatter-left`. No frame was left over for a separate positive check, so the next run is that test. The Sports and one-out templates read the scoreboard, the diamond and the Sports card on the left, which should not depend on the HUD side; this is unverified for Silvio at 16:10.

## E23 · 25 December 2026 UTC

Session `f3e73e4baec04a0289e79bcb1cb28369`, E17 build, 2880×1800. Second detached `agent_smoke` run, testing the E22 `yatter-right` template. Guards passed. READY matched (1.0) and Return was sent and released at 52 s. The following `main_menu` wait timed out at 113 s. No menu input was sent, so the Yatter template was not exercised.

Visual review by Claude: frames 60–82 show the main menu with OFFLINE visible, but with no item focused and no gamepad glyphs in the bottom-left prompts. In E22 frame 62 PLAY! was highlighted and the prompts showed the B, View and Menu glyphs. Region errors against `play-pad-prompts`: PLAY! area 0.283 and the two prompt glyphs 0.105 and 0.142. OFFLINE, the logo and the other menu items matched (≤0.003). The game was showing its keyboard/mouse prompt mode. The cause is unknown. Mouse movement or a mouse event reaching the window is the leading candidate (see the Steam report in NATIVE_EVIDENCE.md). The operator later confirmed touching the mouse during E23 startup, which explains the mode change. The E18 "automatic prompt change" timeout may be the same effect. Agent activity during the run was limited to reading files. It sent no input and no bridge commands until the route had stopped.

Capture 82, graceful close, process exit and finish verified. Saves matched the backup and the OOM counter was unchanged. Both reports generated, with nothing observed after READY. H17 incomplete. Before another run, the operator keeps off the mouse; the launcher now sends a hands-off notification. Decide separately whether to calibrate a recognized mouse-mode menu and a reviewed key that restores focus; that needs its own supervised calibration and must never be a blind input.

## E24 · 25 December 2026 UTC

Session `09a4d43d5f70419f866f91eb95ef4252`, E17 build, 2880×1800. Third detached run, the first with operator notifications. READY matched and Return was sent at 46 s. The `main_menu` wait timed out at 108 s with no menu input. Frames 56–85 show the same keyboard/mouse prompt mode as E23 from the first menu frame, with the same region errors (0.283, 0.105, 0.142). The operator says they may have touched the mouse, so this run neither confirms nor rules out mouse mode starting without a touch. The operator declined live calibration. The first close attempt was refused with `SMB4 lost foreground or X input focus` after the operator clicked away to answer a question. `bridge activate` on the verified window restored focus, and close, process exit and finish were verified. Saves matched the backup. Both reports generated. The start, idle, quiet and done notifications all fired. The quiet alert fired only because the agent was waiting for the operator. H17 incomplete. The next hands-off run decides whether mouse mode happens without a touch.

## E25 · 25 December 2026 UTC

Session `24b59581115649edabb5bfdec0720203`, E17 build, 2880×1800. Fourth detached run, with the operator hands off. The main menu came up in pad-prompt mode, so the E23 and E24 failures came from mouse use. The unattended route got through every menu input without recovery. The 16:10 `yatter-right` template, taught on E22, matched Yatter live at 172 s (0.997, frame 108), against a third starter, Raul Strikes. That gives the E22 template a separate positive. `jock-up-next` matched the Sports card at 200 s (frame 124). The `nemesis-one-out` wait timed out at 222 s with a best of 0.864. Frame 136 shows one out with a 1–2 count.

Cause: the 16:10 one-out template was taught on E18 frame 165 at Swagger Center with a 0–0 count. One region covered the ball and strike lights. The names, inning arrow and diamond regions show the stadium through the see-through scoreboard. Errors on frame 136: 0.028, 0.022, 0.054, 0.074, 0.136.

A passive capture (138) was taken. Graceful close, process exit and finish verified. Saves matched the backup. Both reports generated, with only `nemesis-one-out` and `resume-offline` missing. The start, idle and done notifications fired. H17 incomplete: one out was observed visually, but no pause.

Templates afterwards. These are private; the old files are kept with a `.retired` suffix.
- New 16:10 `nemesis-one-out`, taught on E25 frame 136: the two team-name regions plus one region over the two out lights only. In E25 it matches all one-out frames 128–137 (nine of them separate from the training frame) and rejects zero-out frames 110–121 (0.81). It matches E18 one-out 165–166 at 0.97 (a different stadium) and leaves E18 two-out 170–171 to `two-out`.
- `resume-offline` taught again from E18 frame 172, with the menu-item region narrowed to x 0.414–0.472, clear of a transient loading spinner and the see-through panel. It still matches E18 pause frames 172–174 and nothing else. No Sakura pause frame exists yet, so the next run is its live test.

## E26 · 25 December 2026 UTC

Session `eca66fcfe3d347a4aeab443b3c167489`, E17 build, 2880×1800. Fifth detached run, with the operator hands off. Every menu input went through without recovery. `yatter-right` matched at 171 s (0.992) against a fourth starter, Rhiannon Cannon, and `jock-up-next` matched at 189 s (0.994). The `nemesis-one-out` wait timed out at 211 s (0.805). Frame 131: Yatter walked. The pitcher card reads 0.0 IP and BB, there's a runner on first with the infield at double-play depth, and the scoreboard shows 0 outs. The route stopped correctly. The no-swing fixture allows a walk, which the route treats as incomplete by design. The new one-out template was not tested, because there was no out. Graceful close, process exit and finish verified. Saves matched the backup. Both reports generated. H17 incomplete. Rerun unchanged: no fix is needed for a walk.

## E27 · 25 December 2026 UTC

Session `d65ead6b7a944ed5be4bf2bd0857ab52`, E17 build, 2880×1800. Sixth detached run, with the operator hands off. Every menu input went through without recovery. `yatter-right` matched at 174 s (0.999) and `jock-up-next` at 198 s (1.0). The new `nemesis-one-out` matched live at 205 s (0.997, frame 128), its first live test. BACK was sent and released (686 ms dispatch interval, which includes verification). The pause confirmation then timed out at 220 s with a best of `resume-offline` 0.949 (frame 136).

Visual review by Claude: frames 130–137 show the pause menu with RESUME highlighted, the scoreboard reading 1-0 and 1 OUT, and OFFLINE. Region errors on the E18-taught pause template: 0.0, 0.012, 0.008, and 0.051 on the OFFLINE label, which sits over the dimmed, see-through game view and so picks up the stadium.

Every visual acceptance criterion was met: Yatter's at-bat ended in an out, Sports came next with one out, BACK was sent and released, there were more than two separate pause frames, and nothing was recovered. But the route's own pause verification failed, so E27 does not count as an unattended pass. Graceful close from pause, process exit and finish verified. Saves matched the backup. Both reports generated, with only `resume-offline` missing.

Afterwards, `resume-offline` was taught again on E27 frame 133 (Sakura Hills) with the same narrowed regions, keeping the OFFLINE region. It matches E27 pause frames 130–137 (0.990–1.0, seven separate from the training frame) and no batting frames. E18 Swagger pauses now score 0.948, which is acceptable because Sakura Hills is the fixed fixture. The previous files are kept with a `.retired` suffix. H17 incomplete until a run verifies its own pause.

## E28 · 25 December 2026 UTC

Session `fd18b4220e8040088ea4e6995477104f`, E17 build, 2880×1800. Seventh detached run, with the operator hands off. Every menu input went through without recovery and loading matched at 127 s. The Yatter wait timed out at 190 s. Joeffrey Rockman started, so Yatter batted with the HUD on the right, which is the `yatter-left` layout. The HUD was captured three times (frames 109, 114, 118), but `yatter-left` scored only 0.93. Region errors: name strip 0.073, scoreboard names 0.028 and 0.022, HUD buttons 0.0. `yatter-left` had been taught at Swagger Center in E18, and its name strip and team names sit on see-through panels. This is the same stadium dependence as the one-out (E25) and pause (E27) templates. Graceful close, process exit and finish verified. Saves matched the backup. Both reports generated. H17 incomplete. `yatter-left` was taught again on E28 frame 109 (Sakura Hills) with the same regions. It matches 109, 114 and 118 (0.998–1.0) and gives no false positives in any 16:10 session. E18 Swagger frames no longer match, which is acceptable for the fixed fixture. The E18 file is kept with a `.retired` suffix. Every route template after loading is now taught at Sakura or reads opaque panels only (`jock-up-next`).

## E29 · 25 December 2026 UTC

Session `9b2630d9afc04fc4802ee3522f639eaf`, E17 build, 2880×1800. **First unattended pass of the keyboard smoke route.** Started by Claude Code with `python3 -m src.agent_smoke start`, with the operator hands off. No agent bridge command was sent until the route had finished.
- **Action log:** 22 requests and 22 results, with no errors, no missed expectations and no recovery (no parent actions). 14 inputs were sent and all recorded release: 13 menu inputs, including the permitted second Right at Apple Field, plus BACK.
- **Route:** `yatter-right` matched at 170 s (0.998, frame 107; Rhiannon Cannon starting), `jock-up-next` at 189 s (1.0, frame 118) and `nemesis-one-out` at 196 s (1.0, frame 122). BACK was sent at 201 s. `resume-offline` matched the next frame (0.998, frame 124) and the confirmation (0.993, frame 125).

Visual review by Claude:
- **Menus and fixture:** OFFLINE on the menus (59). Sakura Hills, Day/Fair, 3 innings and DH on (73). The lineup confirmation (77). Nemesis at Moose loading in a 3-inning Exhibition (79).
- **At-bats:** Yatter batting (107). The Up to Bat card for Jock Sports (118). Frame 122 shows Sports batting, top of the 1st, 0–0 count, one out, with the pitcher card reading 0.1 IP and K. So Yatter's at-bat ended in a strikeout.
- **Pause:** two separate pause frames (124, 125), both showing RESUME highlighted, a 0-1 count, 1 OUT and OFFLINE.

Smoke review: no stages missing and the pause identified (123 → 124 → 125). There's no input failure and no online block. The only capture gap is the usual pre-launch numbering, frames 0–25. Graceful close from pause, process exit and finish verified. Saves matched the backup. The host OOM counter was unchanged at 2, and the lowest MemAvailable was about 3.5 GB.

Scope: this shows one unattended pass of the fixed offline smoke fixture. It does not show repeatability, native PA telemetry, a swing, a control transfer or a safe transition boundary. The 16:10 batting, one-out and pause templates were taught on E22, E25, E27 and E28 frames, so this run is their first combined unattended test.

## E30 · 25 December 2026 UTC

Session `ed73f2cfe9d047aea7623aace3909c6c`, E17 build, 2880×1800. Repeatability batch, run 1 of 3. Operator hands off. **Unattended pass.** 22 requests and 22 results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Sancha Silvio started: `yatter-right` matched at 170 s (1.0, frame 107), `jock-up-next` at 191 s (1.0, frame 119) and `nemesis-one-out` at 200 s (0.999, frame 124). BACK was sent at 205 s, and `resume-offline` matched on 126 (0.992) and was confirmed on 127 (0.997). Visual review by Claude: Yatter struck out (the pitcher card on frame 124 reads 0.1 IP and K), the Sports card followed, and the scoreboard shows top of the 1st, 0–0 count, one out. Two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E31 · 25 December 2026 UTC

Session `aab8acd9eb1d429e98241965d0f607e4`, E17 build, 2880×1800. Repeatability batch, run 2 of 3. Operator hands off. **Unattended pass.** 22 requests and 22 results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Raul Strikes started: `yatter-right` matched at 171 s (0.998, frame 108), `jock-up-next` at 198 s (1.0, frame 124) and `nemesis-one-out` at 205 s (0.998, frame 128). BACK was sent at 211 s, and `resume-offline` matched on 130 (0.996) and was confirmed on 131 (0.992). Visual review by Claude: Yatter struck out (the pitcher card on frame 128 reads 0.1 IP and K), the Sports card followed, and the scoreboard shows top of the 1st, 0–0 count, one out. Two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E32 · 25 December 2026 UTC

Session `57240d8c885a4fc7a6050394352a8de7`, E17 build, 2880×1800. Repeatability batch, run 3 of 3. Operator hands off. **Unattended pass.** 22 requests and 22 results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Raul Strikes started: `yatter-right` matched at 170 s (0.999, frame 108), `jock-up-next` at 197 s (1.0, frame 120) and `nemesis-one-out` at 207 s (0.997, frame 124). BACK was sent at 213 s, and `resume-offline` matched on 126 (0.996) and was confirmed on 127 (0.998). Visual review by Claude: the Up to Bat card for Sports followed Yatter. On frame 124 the scoreboard shows top of the 1st, 0–0 count, one out, with Sports at bat. The HUD was hidden between pitches, so Yatter's exact outcome is not visible, but the out is. Two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

**Batch summary (E30–E32):** 3 of 3 unattended passes. Together with E29, that is 4 consecutive passes since the last template change (E28). The intervening failures came from mouse use (E23–E24), stadium- and count-dependent templates (E25, E27, E28) and one walk (E26). Every pass used the `yatter-right` layout (Silvio, Strikes or Cannon starting). The `yatter-left` layout (Rockman) has only offline evidence (E28 frames).

## C01 · Handedness batting templates · 25 December 2026 UTC

Offline calibration change, no game launched. The user asked for templates based on handedness rather than specific players. `yatter-left`, `yatter-right`, `jock-up-next` and `yatter-card` were retired (suffix `.player-specific.retired`) in both the 16:9 and 16:10 sets. In their place:
- `rhb-no-outs`, taught on E15 frame 104 (16:9) and E28 frame 109 (16:10).
- `lhb-no-outs`, taught on E16 frame 128 and E29 frame 107.
- `up-to-bat`, taught on E15 frame 122 and E29 frame 118.

The route waits for `lhb-no-outs` or `rhb-no-outs`, then `up-to-bat`. The smoke review stages are now `first-batter` and `up-to-bat`. The regions read only fixed HUD and card parts. Both HUD templates include the zero-out lights, so they cannot take one-out frames from `nemesis-one-out`. That would happen otherwise, because a wait accepts only the single best label.

Offline checks across all 16:9 and 16:10 sessions:
- `lhb-no-outs` matches every left-handed first-batter HUD frame (E16, E22, E25–E27, E29–E32).
- `rhb-no-outs` matches E15, E28, and E18 at Swagger Center (0.968).
- `up-to-bat` matches both Up to Bat sequences in every session at about 0.99, including E18 (Sports, Taters) and E16 when taught on E15. It matches no other frame.

A first card attempt that included the header, the labels and the PRESSURE box failed held-out frames (errors up to 0.18), because those panels are see-through. Key frames of E15, E16 and E29–E32 still classify through to one out and pause. 128 unit tests pass. Not yet tested live.

## E33 · 25 December 2026 UTC

Session `03a694364faf4577936171d727572a29`, E17 build, 2880×1800. First live test of the C01 handedness templates. Operator hands off. Every menu input went through without recovery. Raul Strikes started. `lhb-no-outs` matched Yatter at 174 s (0.999, frame 111) and `up-to-bat` matched the Sports card at 197 s (0.988, frame 124), so both generic templates have now matched live. The `nemesis-one-out` wait timed out at 219 s. Frame 136 shows a walk: a Good Eye badge, the pitcher card reading 0.0 IP and BB, a runner on first, the infield at double-play depth and 0 outs. The route stopped correctly. On these frames `lhb-no-outs` scored 0.827 because the SUBSTITUTE and STRATEGIZE buttons were hidden. Close, exit and finish verified. Saves matched the backup. Both reports generated. Not a pass, and no fault.

## E34 · 25 December 2026 UTC

Session `5836289a7015412985ccd6d303062f9c`, E17 build, 2880×1800. Operator hands off. Every menu input went through without recovery. Joeffrey Rockman started, and Yatter batted right-handed with the HUD on the right. `rhb-no-outs` matched at 177 s (1.0, frame 112), **the first live match of the right-handed layout**. `up-to-bat` matched the Sports card at 198 s (0.993, frame 124). The `nemesis-one-out` wait timed out at 220 s. Frame 136 shows Sports batting with a runner on first, the infield at double-play depth, 0 outs and a 3–0 count. Yatter walked, so the route stopped correctly. Close, exit and finish verified. Saves matched the backup. Both reports generated. Walks have now stopped 3 of the 13 runs from E22 to E34 that reached the batter (E26, E33, E34), because the fixture never swings.

## E35 · 25 December 2026 UTC

Session `cbd17748557b4085bf23f7c585f96e18`, E17 build, 2880×1800. The operator has gone to bed, so the hands-off condition is guaranteed. **Unattended pass, the first with the C01 handedness templates.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Rhiannon Cannon started: `lhb-no-outs` matched at 172 s (0.998, frame 107), `up-to-bat` matched the Sports card at 193 s (0.99, frame 119) and `nemesis-one-out` at 200 s (0.997, frame 123). BACK was sent at 205 s, and `resume-offline` matched on 125 (0.993) and was confirmed on 126 (0.991). Visual review by Claude: Yatter batting with the HUD on the left, the Sports card, then Sports batting with the pitcher card reading 0.1 IP and K, so Yatter struck out. One out, and two pause frames with OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E36 · 25 December 2026 UTC

Session `411606ca5f1a4ad6b740d767279bd6b1`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass, the first with a right-handed first batter.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Joeffrey Rockman started: `rhb-no-outs` matched Yatter at 173 s (1.0, frame 108), `up-to-bat` matched the Sports card at 189 s (0.988, frame 117) and `nemesis-one-out` at 197 s (0.998, frame 121). BACK was sent at 202 s, and `resume-offline` matched on 123 (0.995) and was confirmed on 124 (0.996). Visual review by Claude: Yatter batting right-handed with the HUD on the right, the Sports card, then Sports batting with one out and no runner on. Two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged. Both handedness layouts have now passed live.

## E37 · 25 December 2026 UTC

Session `db56317abee043b197d575c64f54e6a8`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Raul Strikes started: `lhb-no-outs` matched at 169 s (0.999, frame 104), `up-to-bat` at 197 s (0.983, frame 120) and `nemesis-one-out` at 204 s (0.997, frame 124). BACK was sent at 209 s, and `resume-offline` matched on 126 (0.993) and was confirmed on 127 (0.997). Visual review by Claude: Yatter struck out (the pitcher card reads 0.1 IP and K), the Sports card followed, one out, and two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E38 · 25 December 2026 UTC

Session `cab6d84aa18d4e72bf55b60f0b18485e`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Raul Strikes started: `lhb-no-outs` matched at 174 s (0.999, frame 108), `up-to-bat` at 199 s (0.996, frame 122) and `nemesis-one-out` at 207 s (0.999, frame 126). BACK was sent at 212 s, and `resume-offline` matched on 128 (0.992) and was confirmed on 129 (0.995). Visual review by Claude: Yatter struck out (0.1 IP and K), the Sports card followed, one out, and two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E39 · 25 December 2026 UTC

Session `06ea8e6d86c44fbfba556a0cc851a5c9`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Sancha Silvio started: `lhb-no-outs` matched at 174 s (0.999, frame 106), `up-to-bat` at 199 s (0.988, frame 120) and `nemesis-one-out` at 206 s (0.997, frame 124). BACK was sent at 211 s, and `resume-offline` matched on 126 (0.992) and was confirmed on 127 (0.996). Visual review by Claude: Yatter struck out (0.1 IP and K), the Sports card followed, one out, and two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E40 · 25 December 2026 UTC

Session `1365bf02f8084e7faa01668fb6ab6fbb`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Raul Strikes started: `lhb-no-outs` matched at 173 s (0.999, frame 105), `up-to-bat` at 196 s (0.996, frame 115) and `nemesis-one-out` at 206 s (0.998, frame 119). BACK was sent at 214 s, and `resume-offline` matched on 121 (0.995) and was confirmed on 122 (0.99). Visual review by Claude: Yatter struck out (0.1 IP and K), the Sports card followed, one out, and two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E41 · 25 December 2026 UTC

Session `e3af7d5410494e33afdbf728cad03243`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass, the second with a right-handed first batter.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Joeffrey Rockman started: `rhb-no-outs` matched at 174 s (1.0, frame 107), `up-to-bat` at 194 s (0.991, frame 118) and `nemesis-one-out` at 201 s (1.0, frame 122). BACK was sent at 207 s, and `resume-offline` matched on 124 (0.992) and was confirmed on 125 (0.995). Visual review by Claude: Yatter batting right-handed with the HUD on the right, the Sports card, then one out and two pause frames showing OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E42 · 25 December 2026 UTC

Session `8cca3c1aab0849409b0ef6b84e3e741a`, E17 build, 2880×1800. Overnight, with the operator asleep. Every menu input went through without recovery. Joeffrey Rockman started. The first-batter wait timed out at 193 s, with the best score `rhb-no-outs` 0.808. Diagnosis by Claude from the frames:
- The full right-handed HUD was visible on only one frame, 106, earlier than in E41.
- On that frame every region scored error 0.000 except the batter's POW/CON/SPD labels (0.119). The Outside Pitch trait banner was sliding across them.
- From frame 107 the pitches had begun and the HUD was hidden. Yatter took strike 1 and strike 2 (frames 110 and 112) and was out by frame 118, where Sports bats with the left-handed HUD.

The route stopped correctly. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

**C02 fix (templates only, no code change).** The POW/CON/SPD region was removed from `rhb-no-outs` and `lhb-no-outs` in both the 16:9 and 16:10 sets, which now have six HUD regions plus the zero-out lights. The previous versions are kept as `*.with-pow.retired`. Offline recheck across every session with 93 or more frames:
- E42 frame 106 now matches `rhb-no-outs` at 1.0.
- All earlier HUD matches are kept.
- One-out frames still go to `nemesis-one-out`, with no new false matches.

Residual risk: when the pitcher starts quickly, the HUD may be visible on only one captured frame. If a run misses that frame, the right response is a shorter capture interval in the bridge, not a looser template.

## E43 · 25 December 2026 UTC

Session `057b459958704a9e925a607853fc031d`, E17 build, 2880×1800. Overnight, with the operator asleep. This was the first run with the C02 six-region HUD templates. Every menu input went through without recovery. Sancha Silvio started. `lhb-no-outs` matched at 172 s (0.999, frame 107) and `up-to-bat` at 195 s (0.994, frame 120). The `nemesis-one-out` wait timed out at 218 s. Frame 132 shows a walk: the pitcher card reads 0.0 IP and BB, the infield is at double-play depth and there are 0 outs. The route stopped correctly. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged. The banner case from E42 did not recur, so C02 is not yet tested on it live.

## E44 · 25 December 2026 UTC

Session `99b56d5f42b14509a48f72b04d16d581`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass, the first with the C02 six-region HUD templates.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Sancha Silvio started: `lhb-no-outs` matched at 174 s (0.999, frame 107), `up-to-bat` at 195 s (0.989, frame 119) and `nemesis-one-out` at 202 s (0.998, frame 123). BACK was sent at 207 s, and `resume-offline` matched on 125 (0.994) and was confirmed on 126 (0.997). Visual review by Claude: Yatter batting with the HUD on the left, the Sports card, then one out and two pause frames showing OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E45 · 25 December 2026 UTC

Session `8205a1c077de49f39aa40d8eff86ed4a`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Raul Strikes started. `lhb-no-outs` matched at 175 s (0.999, frame 107), **with the Outside Pitch banner crossing the batter's POW/CON/SPD labels**. This is the E42 case, now handled live by C02. `up-to-bat` matched at 191 s (0.988, frame 116) and `nemesis-one-out` at 198 s (0.999, frame 120). BACK was sent at 203 s, and `resume-offline` matched on 122 (0.996) and was confirmed on 123 (0.992). Visual review by Claude: Yatter struck out (0.1 IP and K), the Sports card followed, one out, and two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E46 · 25 December 2026 UTC

Session `68f5608a5582487083dd35e0f273dc9d`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass, the third with a right-handed first batter.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Joeffrey Rockman started. `rhb-no-outs` matched at 171 s (1.0, frame 105), with the Outside Pitch banner covering the batter's POW/CON labels: exactly the E42 failure, now passed live. `up-to-bat` matched at 192 s (0.989, frame 117) and `nemesis-one-out` at 201 s (1.0, frame 122). BACK was sent at 206 s, and `resume-offline` matched on 124 (0.992) and was confirmed on 125 (0.994). Visual review by Claude: right-handed Yatter with the HUD on the right, the Sports card, then one out and two pause frames showing OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E47 · 25 December 2026 UTC

Session `a9e7710b9f9144e4ac91f5cb98f27a5d`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Sancha Silvio started: `lhb-no-outs` matched at 172 s (0.999, frame 106), `up-to-bat` at 192 s (0.997, frame 118) and `nemesis-one-out` at 199 s (0.997, frame 122). BACK was sent at 205 s, and `resume-offline` matched on 124 (0.995) and was confirmed on 125 (0.99). Visual review by Claude: Yatter struck out (0.1 IP and K), the Sports card followed, one out, and two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E48 · 25 December 2026 UTC

Session `4440f5f693fb4cc6bfe98f42f668279b`, E17 build, 2880×1800. Overnight, with the operator asleep. Every menu input went through without recovery. Joeffrey Rockman started. `rhb-no-outs` matched at 171 s (1.0, frame 105) and `up-to-bat` at 193 s (0.987, frame 117). The `nemesis-one-out` wait timed out at 216 s. Frame 129 shows a walk: a Good Eye badge, the pitcher card reading 0.0 IP and BB, the infield at double-play depth and 0 outs. The route stopped correctly. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E49 · 25 December 2026 UTC

Session `ed34971a46094bf8a8b930c3cabfb0a5`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Raul Strikes started: `lhb-no-outs` matched at 174 s (0.999, frame 108), `up-to-bat` at 189 s (0.997, frame 116) and `nemesis-one-out` at 196 s (0.999, frame 120). BACK was sent at 201 s, and `resume-offline` matched on 122 (0.992) and was confirmed on 123 (0.995). Visual review by Claude: Yatter struck out (0.1 IP and K), the Sports card followed, one out, and two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E50 · 25 December 2026 UTC

Session `a1cf6e7ff936454184c3fa0a77427eab`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Raul Strikes started: `lhb-no-outs` matched at 174 s (0.999, frame 107), `up-to-bat` at 192 s (0.985, frame 117) and `nemesis-one-out` at 199 s (1.0, frame 121). BACK was sent at 204 s, and `resume-offline` matched on 123 (0.995) and was confirmed on 124 (0.996). Visual review by Claude: Yatter struck out (0.1 IP and K), the Sports card followed, one out, and two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

### Handedness-template batch summary (E33–E50)

There were 18 unattended runs with the C01/C02 layout templates:
- **13 passes**: E35–E41, E44–E47, E49 and E50. Four of them had a right-handed first batter: E36, E41, E46 and, through `rhb-no-outs`, E34 before its walk.
- **4 walks**, each stopped correctly at the one-out wait: E33, E34, E43 and E48.
- **1 template miss**, E42. The trait banner hid one region on the only full-HUD frame. C02 fixed it, and the same banner case then passed live in E45 (left-handed) and E46 (right-handed).

All 18 runs had no input failures, no recovery, no ONLINE indicator, saves matching the backup and an unchanged OOM counter. Every passing run's log, sheet and smoke review agree.

## E51 · 25 December 2026 UTC

Session `cfc3bb27afe14542aeaf0f74ee91ecb8`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Sancha Silvio started. `lhb-no-outs` matched at 176 s (0.999, frame 104), with the Outside Pitch banner crossing the batter panel. `up-to-bat` matched at 198 s (0.996, frame 116) and `nemesis-one-out` at 205 s (1.0, frame 120). BACK was sent at 210 s, and `resume-offline` matched on 122 (0.993) and was confirmed on 123 (0.994). Visual review by Claude: Yatter struck out (0.1 IP and K), the Sports card followed, one out, and two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E52 · 25 December 2026 UTC

Session `7668f3a1524e473c86b9b908f52c0606`, E17 build, 2880×1800. Overnight, with the operator asleep. Every menu input went through without recovery. Sancha Silvio started. `lhb-no-outs` matched at 175 s (0.999, frame 108) and `up-to-bat` at 197 s (0.99, frame 120). The `nemesis-one-out` wait timed out at 220 s. Frame 132 shows Sports batting at strike 2, with the infield at double-play depth, runner SPD/ARM indicators and 0 outs. Yatter reached base (the pitch count reads P:5 when Sports came up, consistent with a walk), so no out was recorded. The route stopped correctly. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E53 · 25 December 2026 UTC

Session `2c700fcdf05948a19068be12bad72988`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Raul Strikes started: `lhb-no-outs` matched at 174 s (0.999, frame 107), `up-to-bat` at 202 s (0.988, frame 123) and `nemesis-one-out` at 209 s (0.997, frame 127). BACK was sent at 215 s, and `resume-offline` matched on 129 (0.995) and was confirmed on 130 (0.992). Visual review by Claude: Yatter struck out (0.1 IP and K), the Sports card followed, one out, and two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E54 · 25 December 2026 UTC

Session `a871c8c674ec49c28c1c52b82d1da606`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Rhiannon Cannon started: `lhb-no-outs` matched at 172 s (0.995, frame 106), `up-to-bat` at 194 s (0.987, frame 118) and `nemesis-one-out` at 201 s (0.998, frame 122, mid-pitch with the HUD hidden and the out lights showing one out). BACK was sent at 206 s, and `resume-offline` matched on 124 (0.994) and was confirmed on 125 (1.0). Visual review by Claude: Yatter with the HUD on the left, the Sports card, then Sports batting with one out and two pause frames showing OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E55 · 25 December 2026 UTC

Session `2196efb0a9eb4b5f9503566a954ba09c`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass, the fourth with a right-handed first batter.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Joeffrey Rockman started: `rhb-no-outs` matched at 175 s (1.0, frame 108), `up-to-bat` at 193 s (0.989, frame 118) and `nemesis-one-out` at 200 s (0.999, frame 122). BACK was sent at 206 s, and `resume-offline` matched on 124 (0.992) and was confirmed on 125 (0.992). Visual review by Claude: right-handed Yatter with the HUD on the right, struck out (0.1 IP and K). The Sports card followed, then one out and two pause frames showing OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E56 · 25 December 2026 UTC

Session `bb2a19fd4154482eb9cede7dc525f37f`, E17 build, 2880×1800. Overnight, with the operator asleep. Every menu input went through without recovery. Sancha Silvio started. `lhb-no-outs` matched at 173 s (0.999, frame 105) and `up-to-bat` at 198 s (0.987, frame 119). The `nemesis-one-out` wait timed out at 221 s. Frame 123 shows a walk: the pitcher card reads 0.0 IP and BB, the infield is at double-play depth and there are 0 outs. Frame 131 shows ball 3 to Sports. The route stopped correctly. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E57 · 25 December 2026 UTC

Session `ce62a20f2e9b40fe82a0ef8951074617`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass, the fifth with a right-handed first batter.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Joeffrey Rockman started: `rhb-no-outs` matched at 174 s (1.0, frame 107), `up-to-bat` at 199 s (0.992, frame 121) and `nemesis-one-out` at 206 s (0.999, frame 125, mid-pitch with the HUD hidden). BACK was sent at 211 s, and `resume-offline` matched on 127 (0.992) and was confirmed on 128 (0.993). Visual review by Claude: right-handed Yatter with the HUD on the right, the Sports card, then Sports batting with one out and two pause frames showing OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E58 · 25 December 2026 UTC

Session `c92782085fbc442da0e646909bac33f1`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass, the sixth with a right-handed first batter.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Joeffrey Rockman started: `rhb-no-outs` matched at 174 s (1.0, frame 106), `up-to-bat` at 189 s (0.989, frame 114) and `nemesis-one-out` at 196 s (0.997, frame 118). BACK was sent at 201 s, and `resume-offline` matched on 120 (0.992) and was confirmed on 121 (0.995). Visual review by Claude: right-handed Yatter struck out (0.1 IP and K), the Sports card followed, one out, and two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E59 · 25 December 2026 UTC

Session `f4023b7f99764aecbf40c8e047858644`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Sancha Silvio started: `lhb-no-outs` matched at 173 s (0.999, frame 106), `up-to-bat` at 191 s (0.996, frame 116) and `nemesis-one-out` at 198 s (0.999, frame 120). BACK was sent at 204 s, and `resume-offline` matched on 122 (0.997) and was confirmed on 123 (0.997). Visual review by Claude: Yatter struck out (0.1 IP and K), the Sports card followed, one out, and two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

Running tally E33–E59 (27 unattended runs, handedness templates): 20 passes (6 with a right-handed first batter: E36, E41, E46, E55, E57 and E58), 6 correct stops after the first batter reached base (E33, E34, E43, E48, E52 and E56) and 1 template miss (E42, fixed by C02). Every run had no input failures, no recovery, no ONLINE indicator, saves matching the backup and an unchanged OOM counter.

## E60 · 25 December 2026 UTC

Session `a6ae49977d2a471e905555845896f6e4`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Rhiannon Cannon started: `lhb-no-outs` matched at 172 s (0.997, frame 105), `up-to-bat` at 196 s (0.989, frame 119) and `nemesis-one-out` at 205 s (0.999, frame 124, mid-pitch). BACK was sent at 210 s, and `resume-offline` matched on 126 (0.992) and was confirmed on 127 (0.995). Visual review by Claude: Yatter with the HUD on the left, the Sports card, then Sports batting with one out and two pause frames showing OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E61 · 25 December 2026 UTC

Session `d4ce094515194af3bae29f995d9b672f`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Rhiannon Cannon started: `lhb-no-outs` matched at 174 s (0.997, frame 108), `up-to-bat` at 197 s (0.994, frame 121) and `nemesis-one-out` at 204 s (1.0, frame 125, mid-pitch). BACK was sent at 209 s, and `resume-offline` matched on 127 (0.995) and was confirmed on 128 (0.993). Visual review by Claude: Yatter with the HUD on the left, the Sports card, then Sports batting with one out and two pause frames showing OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E62 · 25 December 2026 UTC

Session `d1fecffe798b45e397c313b246a20163`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Raul Strikes started: `lhb-no-outs` matched at 174 s (0.999, frame 106), `up-to-bat` at 201 s (0.988, frame 121) and `nemesis-one-out` at 208 s (0.997, frame 125). BACK was sent at 213 s, and `resume-offline` matched on 127 (0.992) and was confirmed on 128 (0.996). Visual review by Claude: Yatter struck out (0.1 IP and K), the Sports card followed, one out, and two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E63 · 25 December 2026 UTC

Session `1d01aef53dbf40d59d1a037d62ec568a`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass, the seventh with a right-handed first batter.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Joeffrey Rockman started: `rhb-no-outs` matched at 177 s (1.0, frame 106), `up-to-bat` at 194 s (0.989, frame 116) and `nemesis-one-out` at 201 s (0.997, frame 120). BACK was sent at 207 s, and `resume-offline` matched on 122 (0.995) and was confirmed on 123 (0.993). Visual review by Claude: right-handed Yatter struck out (0.1 IP and K), the Sports card followed, one out, and two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E64 · 25 December 2026 UTC

Session `5fa1924204ed47a1b24640db341b195b`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass, the eighth with a right-handed first batter.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Joeffrey Rockman started: `rhb-no-outs` matched at 174 s (1.0, frame 108), `up-to-bat` at 191 s (0.993, frame 117) and `nemesis-one-out` at 196 s (0.997, frame 120). BACK was sent at 202 s, and `resume-offline` matched on 122 (0.993) and was confirmed on 123 (0.995). Visual review by Claude: right-handed Yatter struck out (0.1 IP and K), the Sports card followed, one out, and two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E65 · 25 December 2026 UTC

Session `de99e3f21e7d4897af7237ea7735bb1e`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Sancha Silvio started: `lhb-no-outs` matched at 173 s (0.999, frame 106), `up-to-bat` at 189 s (0.988, frame 115) and `nemesis-one-out` at 196 s (0.999, frame 119, mid-pitch). BACK was sent at 201 s, and `resume-offline` matched on 121 (0.992) and was confirmed on 122 (0.993). Visual review by Claude: Yatter with the HUD on the left, the Sports card, then Sports batting with one out and two pause frames showing OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E66 · 25 December 2026 UTC

Session `2b28d40eba2346798909256ae94abe58`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass, the ninth with a right-handed first batter.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Joeffrey Rockman started: `rhb-no-outs` matched at 174 s (1.0, frame 107), `up-to-bat` at 196 s (0.991, frame 119) and `nemesis-one-out` at 203 s (0.999, frame 123, mid-pitch). BACK was sent at 208 s, and `resume-offline` matched on 125 (0.992) and was confirmed on 126 (0.996). Visual review by Claude: right-handed Yatter with the HUD on the right, the Sports card, then Sports batting with one out and two pause frames showing OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

Running tally E33–E66 (34 unattended runs, handedness templates): 27 passes (9 with a right-handed first batter), 6 correct reach-base stops and 1 template miss (E42, fixed by C02). Since C02 (E43–E66): 24 runs, 19 passes, 5 reach-base stops and no template misses.

## E67 · 25 December 2026 UTC

Session `5fe763d6f3284e368bb72a6f73e210d2`, E17 build, 2880×1800. Overnight, with the operator asleep. Every menu input went through without recovery. Raul Strikes started. `lhb-no-outs` matched at 172 s (0.999, frame 106) and `up-to-bat` at 201 s (0.991, frame 122). The `nemesis-one-out` wait timed out at 224 s. From frame 126 Sports bats with IF: Double Play, 0 outs on the scoreboard and P:6 on the pitcher card, so Yatter reached base. The last wait frame, 134, was fading to dark, which explains the low best label (`nemesis-moose-load` 0.741) rather than the usual `lhb-no-outs` near 0.81. The route stopped correctly. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E68 · 25 December 2026 UTC

Session `ea27fcfc16e841ae933e485507c3b24a`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Sancha Silvio started: `lhb-no-outs` matched at 175 s (0.999, frame 108), `up-to-bat` at 197 s (0.989, frame 120) and `nemesis-one-out` at 205 s (0.998, frame 125, mid-pitch). BACK was sent at 211 s, and `resume-offline` matched on 127 (0.991) and was confirmed on 128 (0.992). Visual review by Claude: Yatter with the HUD on the left, the Sports card, then Sports batting with one out and two pause frames showing OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E69 · 25 December 2026 UTC

Session `f8c503d816624003a4c3965d2d734cc4`, E17 build, 2880×1800. Overnight, with the operator asleep. Every menu input went through without recovery. Rhiannon Cannon started. `lhb-no-outs` matched at 173 s (0.998, frame 107) and `up-to-bat` at 198 s (0.989, frame 121). The `nemesis-one-out` wait timed out at 221 s. Frame 133 shows a walk: a Good Eye badge, the pitcher card reading 0.0 IP and BB, the infield at double-play depth and 0 outs. The route stopped correctly. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E70 · 25 December 2026 UTC

Session `f4f8f766775f4efa9af9f3fd17801f69`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Sancha Silvio started: `lhb-no-outs` matched at 172 s (0.999, frame 104), `up-to-bat` at 191 s (0.987, frame 115) and `nemesis-one-out` at 198 s (1.0, frame 119). BACK was sent at 204 s, and `resume-offline` matched on 121 (0.997) and was confirmed on 122 (0.994). Visual review by Claude: Yatter struck out (0.1 IP and K), the Sports card followed, one out, and two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

Running tally E33–E70 (38 unattended runs): 29 passes (9 with a right-handed first batter), 8 correct reach-base stops and 1 template miss (E42). Since C02 (E43–E70): 28 runs, 21 passes, 7 reach-base stops and no template misses.

## E71 · 25 December 2026 UTC

Session `ccd59ef9444d4fccb5f3e35b5d2903c4`, E17 build, 2880×1800. Overnight, with the operator asleep. Every menu input went through without recovery. Raul Strikes started. `lhb-no-outs` matched at 175 s (0.999, frame 107) and `up-to-bat` at 203 s (0.991, frame 123, Sports card). **New screen:** from frame 130 the game showed a modal NEW PITCHER dialog (Leaving: Raul Strikes, fitness HURT; Entering: Carla Tolbert, RP; buttons VIEW TRAITS and PROCEED). This is a mid-at-bat injury substitution for the Moose pitcher. The route sent no input and the `nemesis-one-out` wait timed out at 226 s (best label `nemesis-moose-load` 0.774), which is the correct stop for an unexpected screen. Close, exit and finish verified with the dialog still open. Saves matched the backup and the OOM counter was unchanged. No ONLINE indicator appeared. Not a template or route fault. The fixture's random events can include an opposing pitcher injury, so this is a third stop cause alongside walks and hits.

## E72 · 25 December 2026 UTC

Session `b36d66c54cc94525be7f5375424625ea`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Sancha Silvio started: `lhb-no-outs` matched at 174 s (0.999, frame 107), `up-to-bat` at 196 s (0.987, frame 120) and `nemesis-one-out` at 203 s (0.997, frame 124). BACK was sent at 208 s, and `resume-offline` matched on 126 (0.997) and was confirmed on 127 (0.992). Visual review by Claude: Yatter struck out (0.1 IP and K), the Sports card followed, one out, and two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E73 · 25 December 2026 UTC

Session `f6acfe7d7f84495d966d30aad63a5158`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass, the tenth with a right-handed first batter.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Joeffrey Rockman started: `rhb-no-outs` matched at 174 s (1.0, frame 107), `up-to-bat` at 199 s (0.996, frame 121) and `nemesis-one-out` at 206 s (0.997, frame 125). BACK was sent at 212 s, and `resume-offline` matched on 127 (0.993) and was confirmed on 128 (0.998). Visual review by Claude: right-handed Yatter struck out (0.1 IP and K), the Sports card followed, one out, and two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E74 · 25 December 2026 UTC

Session `b3d35d81f5b14756b3fff1751b90cfa4`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass, the eleventh with a right-handed first batter.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Joeffrey Rockman started: `rhb-no-outs` matched at 175 s (1.0, frame 108), `up-to-bat` at 199 s (0.986, frame 122) and `nemesis-one-out` at 206 s (0.997, frame 126). BACK was sent at 212 s, and `resume-offline` matched on 128 (0.993) and was confirmed on 129 (0.995). Visual review by Claude: right-handed Yatter struck out (0.1 IP and K), the Sports card followed, one out, and two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E75 · 25 December 2026 UTC

Session `7a1928614e9548cdbc22fde8c21bafd5`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Rhiannon Cannon started: `lhb-no-outs` matched at 175 s (0.999, frame 107), `up-to-bat` at 190 s (0.997, frame 115) and `nemesis-one-out` at 197 s (0.997, frame 119). BACK was sent at 203 s, and `resume-offline` matched on 121 (0.995) and was confirmed on 122 (0.992). Visual review by Claude: Yatter struck out (0.1 IP and K), the Sports card followed, one out, and two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E76 · 25 December 2026 UTC

Session `46d574f3019a4d67a24662ad65ad4e97`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Rhiannon Cannon started: `lhb-no-outs` matched at 173 s (0.997, frame 106), `up-to-bat` at 190 s (0.988, frame 116) and `nemesis-one-out` at 198 s (0.997, frame 120). BACK was sent at 203 s, and `resume-offline` matched on 122 (0.991) and was confirmed on 123 (0.995). Visual review by Claude: Yatter with the HUD on the left, the Sports card, then Sports batting with one out and two pause frames showing OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

Running tally E33–E76 (44 unattended runs): 34 passes (11 with a right-handed first batter), 8 correct reach-base stops, 1 correct stop on an opposing-pitcher injury dialog (E71) and 1 template miss (E42, fixed by C02). Since C02 (E43–E76): 34 runs, 26 passes, 7 reach-base stops, 1 injury stop and no template misses. Every run had no input failures, no recovery, no ONLINE indicator, saves matching the backup and an unchanged OOM counter.

## E77 · 25 December 2026 UTC

Session `77b857b680004714a03f53638b4aebbb`, E17 build, 2880×1800. Overnight, with the operator asleep. Every menu input went through without recovery. Raul Strikes started. `lhb-no-outs` matched at 175 s (0.999, frame 108) and `up-to-bat` at 202 s (0.996, frame 123). The `nemesis-one-out` wait timed out at 225 s. Frame 135 shows a walk: the pitcher card reads 0.0 IP and BB, the infield is at double-play depth and there are 0 outs. The route stopped correctly. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E78 · 25 December 2026 UTC

Session `cc066266280d4f5eb9b6ed646d24e157`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Rhiannon Cannon started: `lhb-no-outs` matched at 170 s (0.999, frame 105), `up-to-bat` at 197 s (0.992, frame 120) and `nemesis-one-out` at 204 s (1.0, frame 124, mid-pitch). BACK was sent at 209 s, and `resume-offline` matched on 126 (0.992) and was confirmed on 127 (0.993). Visual review by Claude: Yatter with the HUD on the left, the Sports card, then Sports batting with one out and two pause frames showing OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E79 · 25 December 2026 UTC

Session `4399c055d716484f90341716438cf0f4`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Raul Strikes started: `lhb-no-outs` matched at 170 s (0.999, frame 106), `up-to-bat` at 195 s (0.994, frame 120) and `nemesis-one-out` at 203 s (0.997, frame 124). BACK was sent at 208 s, and `resume-offline` matched on 126 (0.994) and was confirmed on 127 (0.998). Visual review by Claude: Yatter struck out (0.1 IP and K), the Sports card followed, one out, and two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E80 · 25 December 2026 UTC

Session `f332d1e1dc5949a3aa870520585814ef`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Rhiannon Cannon started. `lhb-no-outs` matched at 173 s (0.995, frame 106), with the Outside Pitch banner passing. `up-to-bat` matched at 199 s (0.988, frame 120) and `nemesis-one-out` at 206 s (0.999, frame 124). BACK was sent at 211 s, and `resume-offline` matched on 126 (0.994) and was confirmed on 127 (0.994). Visual review by Claude: Yatter struck out (0.1 IP and K), the Sports card followed, one out, and two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

Running tally E33–E80 (48 unattended runs): 37 passes (11 with a right-handed first batter), 9 correct reach-base stops, 1 correct injury-dialog stop (E71) and 1 template miss (E42, fixed by C02). Since C02 (E43–E80): 38 runs, 29 passes and no template misses.

## E81 · 25 December 2026 UTC

Session `e6a5ca62643c4d83b6bead207a1c9e51`, E17 build, 2880×1800. Overnight, with the operator asleep. Every menu input went through without recovery. Rhiannon Cannon started. `lhb-no-outs` matched at 174 s (0.995, frame 106) and `up-to-bat` at 197 s (0.988, frame 119). The `nemesis-one-out` wait timed out at 221 s. Frame 131 shows a walk: the pitcher card reads 0.0 IP and BB, the infield is at double-play depth and there are 0 outs. The route stopped correctly. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E82 · 25 December 2026 UTC

Session `8a690e45d495497fb6590626ecf6634d`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Sancha Silvio started: `lhb-no-outs` matched at 175 s (0.999, frame 106), `up-to-bat` at 194 s (0.987, frame 117) and `nemesis-one-out` at 201 s (0.997, frame 121, mid-pitch). BACK was sent at 206 s, and `resume-offline` matched on 123 (0.991) and was confirmed on 124 (0.992). Visual review by Claude: Yatter with the HUD on the left, the Sports card, then Sports batting with one out and two pause frames showing OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E83 · 25 December 2026 UTC

Session `fdeddc3bcac7496f9b9d491da7178354`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Raul Strikes started: `lhb-no-outs` matched at 171 s (0.999, frame 105), `up-to-bat` at 194 s (0.996, frame 118) and `nemesis-one-out` at 202 s (1.0, frame 122). BACK was sent at 207 s, and `resume-offline` matched on 124 (0.993) and was confirmed on 125 (0.994). Visual review by Claude: Yatter struck out (0.1 IP and K), the Sports card followed, one out, and two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E84 · 25 December 2026 UTC

Session `468593911fa14778b3281199de6b4dae`, E17 build, 2880×1800. Overnight, with the operator asleep. Every menu input went through without recovery. Sancha Silvio started. `lhb-no-outs` matched at 171 s (0.999, frame 106) and `up-to-bat` at 197 s (0.986, frame 121). The `nemesis-one-out` wait timed out at 220 s. Frame 133 shows a walk: the pitcher card reads 0.0 IP and BB, the infield is at double-play depth and there are 0 outs. The route stopped correctly. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E85 · 25 December 2026 UTC

Session `971de05151d74548b9ea9703ccdf1bb6`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass, the twelfth with a right-handed first batter.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Joeffrey Rockman started: `rhb-no-outs` matched at 172 s (1.0, frame 105), `up-to-bat` at 196 s (0.991, frame 118) and `nemesis-one-out` at 203 s (1.0, frame 122). BACK was sent at 208 s, and `resume-offline` matched on 124 (0.995) and was confirmed on 125 (0.992). Visual review by Claude: right-handed Yatter struck out (0.1 IP and K), the Sports card followed, one out, and two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E86 · 25 December 2026 UTC

Session `b5fc84ae10374dadbc10f6d411f39fcd`, E17 build, 2880×1800. Overnight, with the operator asleep. Every menu input went through without recovery. Raul Strikes started. `lhb-no-outs` matched at 171 s (0.999, frame 105) and `up-to-bat` at 201 s (0.99, frame 121). The `nemesis-one-out` wait timed out at 227 s. Frame 130 shows a walk: the pitcher card reads 0.0 IP and BB, the infield is at double-play depth and there are 0 outs. The route stopped correctly. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

Running tally E33–E86 (54 unattended runs): 40 passes (12 with a right-handed first batter), 12 correct reach-base stops, 1 correct injury-dialog stop (E71) and 1 template miss (E42, fixed by C02). Since C02 (E43–E86): 44 runs, 32 passes and no template misses.

## E87 · 25 December 2026 UTC

Session `c2d8e4bb94304652a67317b23becd61b`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass, the thirteenth with a right-handed first batter.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Joeffrey Rockman started: `rhb-no-outs` matched at 175 s (1.0, frame 107), `up-to-bat` at 201 s (0.987, frame 121) and `nemesis-one-out` at 208 s (0.999, frame 125, mid-pitch). BACK was sent at 213 s, and `resume-offline` matched on 127 (0.997) and was confirmed on 128 (0.99). Visual review by Claude: right-handed Yatter with the HUD on the right, the Sports card, then Sports batting with one out and two pause frames showing OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E88 · 25 December 2026 UTC

Session `a4dc0a46a86f460b92d06936c5cb6657`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Sancha Silvio started. `lhb-no-outs` matched at 175 s (0.999, frame 107), with the Outside Pitch banner over the batter panel. `up-to-bat` matched at 189 s (0.989, frame 115) and `nemesis-one-out` at 198 s (1.0, frame 120, mid-pitch). BACK was sent at 203 s, and `resume-offline` matched on 122 (0.997) and was confirmed on 123 (0.99). Visual review by Claude: Yatter with the HUD on the left, the Sports card, then Sports batting with one out and two pause frames showing OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E89 · 25 December 2026 UTC

Session `f5bb910d164d454ea949f3889c0ed00b`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Raul Strikes started: `lhb-no-outs` matched at 172 s (0.999, frame 105), `up-to-bat` at 188 s (0.992, frame 114) and `nemesis-one-out` at 195 s (0.998, frame 118). BACK was sent at 201 s, and `resume-offline` matched on 120 (0.995) and was confirmed on 121 (0.996). Visual review by Claude: Yatter struck out (0.1 IP and K), the Sports card followed, one out, and two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E90 · 25 December 2026 UTC

Session `372c24edd20f467eaa94c05b1c123891`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass, the fourteenth with a right-handed first batter.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Joeffrey Rockman started: `rhb-no-outs` matched at 169 s (1.0, frame 105), `up-to-bat` at 197 s (0.992, frame 121) and `nemesis-one-out` at 204 s (0.997, frame 125, mid-pitch). BACK was sent at 210 s, and `resume-offline` matched on 127 (0.992) and was confirmed on 128 (0.995). Visual review by Claude: right-handed Yatter with the HUD on the right, the Sports card, then Sports batting with one out and two pause frames showing OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

Running tally E33–E90 (58 unattended runs): 44 passes (14 with a right-handed first batter), 12 correct reach-base stops, 1 correct injury-dialog stop (E71) and 1 template miss (E42, fixed by C02). Since C02 (E43–E90): 48 runs, 36 passes and no template misses.

## E91 · 25 December 2026 UTC

Session `e4a42f18edb44dbb8ba296d8deced2f6`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Rhiannon Cannon started: `lhb-no-outs` matched at 174 s (0.996, frame 107), `up-to-bat` at 196 s (0.993, frame 119) and `nemesis-one-out` at 203 s (0.999, frame 123, mid-pitch). BACK was sent at 208 s, and `resume-offline` matched on 125 (0.992) and was confirmed on 126 (0.995). Visual review by Claude: Yatter with the HUD on the left, the Sports card, then Sports batting with one out and two pause frames showing OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E92 · 25 December 2026 UTC

Session `3ca7ada845284f449e3527f60ba44c56`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Raul Strikes started: `lhb-no-outs` matched at 175 s (0.999, frame 109), `up-to-bat` at 197 s (0.989, frame 122) and `nemesis-one-out` at 206 s (0.997, frame 127). BACK was sent at 211 s, and `resume-offline` matched on 129 (0.997) and was confirmed on 130 (0.994). Visual review by Claude: Yatter struck out (0.1 IP and K), the Sports card followed, one out, and two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E93 · 25 December 2026 UTC

Session `248df8e619154ef5a42869c18f786098`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Rhiannon Cannon started: `lhb-no-outs` matched at 172 s (0.999, frame 105), `up-to-bat` at 192 s (0.989, frame 116) and `nemesis-one-out` at 201 s (0.997, frame 121, mid-pitch). BACK was sent at 206 s, and `resume-offline` matched on 123 (0.992) and was confirmed on 124 (0.995). Visual review by Claude: Yatter with the HUD on the left, the Sports card, then Sports batting with one out and two pause frames showing OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E94 · 25 December 2026 UTC

Session `e9f21f0be66a44339a7f985e0301700f`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Sancha Silvio started: `lhb-no-outs` matched at 175 s (0.999, frame 106), `up-to-bat` at 200 s (0.985, frame 120) and `nemesis-one-out` at 207 s (0.997, frame 124). BACK was sent at 212 s, and `resume-offline` matched on 126 (0.993) and was confirmed on 127 (0.994). Visual review by Claude: Yatter struck out (0.1 IP and K), the Sports card followed, one out, and two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E95 · 25 December 2026 UTC

Session `90ac7d46eac04afe94141ea16e2abe2e`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Raul Strikes started. `lhb-no-outs` matched at 175 s (0.999, frame 107), with the Outside Pitch banner over the batter panel. `up-to-bat` matched at 201 s (0.989, frame 122) and `nemesis-one-out` at 208 s (0.998, frame 126). BACK was sent at 214 s, and `resume-offline` matched on 128 (0.995) and was confirmed on 129 (0.998). Visual review by Claude: Yatter struck out (0.1 IP and K), the Sports card followed, one out, and two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

Running tally E33–E95 (63 unattended runs): 49 passes (14 with a right-handed first batter), 12 correct reach-base stops, 1 correct injury-dialog stop (E71) and 1 template miss (E42, fixed by C02). Since C02 (E43–E95): 53 runs, 41 passes and no template misses.

## E96 · 25 December 2026 UTC

Session `f2f2517eb4a74935be2766f36ca11e1b`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Raul Strikes started: `lhb-no-outs` matched at 170 s (0.999, frame 106), `up-to-bat` at 195 s (0.988, frame 120) and `nemesis-one-out` at 202 s (0.997, frame 124). BACK was sent at 207 s, and `resume-offline` matched on 126 (0.996) and was confirmed on 127 (0.992). Visual review by Claude: Yatter struck out (0.1 IP and K), the Sports card followed, one out, and two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E97 · 25 December 2026 UTC

Session `d0b54df89a6e4268b6f439d7f2411a59`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Raul Strikes started. `lhb-no-outs` matched at 175 s (0.999, frame 108), with the Outside Pitch banner over the batter panel. `up-to-bat` matched at 198 s (0.988, frame 121) and `nemesis-one-out` at 206 s (0.997, frame 125). BACK was sent at 211 s, and `resume-offline` matched on 127 (0.995) and was confirmed on 128 (0.992). Visual review by Claude: Yatter struck out (0.1 IP and K), the Sports card followed, one out, and two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

Running tally E33–E97 (65 unattended runs): 51 passes (14 with a right-handed first batter), 12 correct reach-base stops, 1 correct injury-dialog stop (E71) and 1 template miss (E42, fixed by C02). Since C02 (E43–E97): 55 runs, 43 passes and no template misses.

## E98 · 25 December 2026 UTC

Session `003e512cc97442188c705e4fae866354`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Raul Strikes started: `lhb-no-outs` matched at 174 s (0.999, frame 106), `up-to-bat` at 194 s (0.989, frame 117) and `nemesis-one-out` at 201 s (0.997, frame 121). BACK was sent at 206 s, and `resume-offline` matched on 123 (0.992) and was confirmed on 124 (0.995). Visual review by Claude: Yatter struck out (0.1 IP and K), the Sports card followed, one out, and two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

## E99 · 25 December 2026 UTC

Session `6da6c441af5842acac07df0b003b5f20`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Rhiannon Cannon started: `lhb-no-outs` matched at 176 s (0.999, frame 108), `up-to-bat` at 198 s (0.989, frame 120) and `nemesis-one-out` at 205 s (1.0, frame 124). BACK was sent at 211 s, and `resume-offline` matched on 126 (0.994) and was confirmed on 127 (0.994). Visual review by Claude: Yatter struck out (0.1 IP and K), the Sports card followed, one out, and two pause frames show OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

Running tally E33–E99 (67 unattended runs): 53 passes (14 with a right-handed first batter), 12 correct reach-base stops, 1 correct injury-dialog stop (E71) and 1 template miss (E42, fixed by C02). Since C02 (E43–E99): 57 runs, 45 passes and no template misses.

## E100 · 25 December 2026 UTC

Session `c26ab3168d44442580d42461240b52c5`, E17 build, 2880×1800. Overnight, with the operator asleep. **Unattended pass.** 22 route requests and results, with no errors, no missed expectations and no recovery. 14 inputs were sent and all released. Rhiannon Cannon started: `lhb-no-outs` matched at 174 s (0.998, frame 105), `up-to-bat` at 195 s (0.987, frame 117) and `nemesis-one-out` at 203 s (0.998, frame 121, mid-pitch). BACK was sent at 208 s, and `resume-offline` matched on 123 (0.994) and was confirmed on 124 (0.998). Visual review by Claude: Yatter with the HUD on the left, the Sports card, then Sports batting with one out and two pause frames showing OFFLINE. Smoke review: nothing missing and the pause identified. Close, exit and finish verified. Saves matched the backup and the OOM counter was unchanged.

### Overnight batch summary (E33–E100, handedness templates)

There were 68 unattended runs:
- **54 passes**, 14 of them with a right-handed first batter.
- **12 correct stops after the first batter reached base**: E33, E34, E43, E48, E52, E56, E67, E69, E77, E81, E84 and E86.
- **1 correct stop on an opposing-pitcher injury dialog**: E71.
- **1 template miss**: E42, where a trait banner hid one HUD region. C02 fixed it, and E45 and E46 confirmed the fix live.

Since C02 (E43–E100) there were 58 runs, 46 passes and no template misses. Every run had no input failures, no recovery, no ONLINE indicator, saves matching the backup and an unchanged OOM counter. The remaining stop causes come from game randomness inherent to a fixture that never swings. Batch stopped at E100 by Claude: further identical runs add little evidence.
