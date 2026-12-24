# First offline session card

Goal: identify whether the stock game presents a native, reversible controller option at a settled plate appearance (PA). No transfer trials or gameplay modifications. Treat this as observational reconnaissance of the menus and tracking evidence.

## Setup

1. Follow [preflight](../docs/PREFLIGHT.md). Run the baseline with --plan before the session. Inspect the private stock.json and batch.json. Plan Super Mega League, away Moose at home Sirloins, Motor Yard, three innings, DH on, Ego 50, first rotation choice, default other settings. These are proposed settings. If unavailable record the exact alternative, fix it for every comparison and rerun the reviewed batch configuration. Photograph settings before changing them. No edited league or franchise. Use one disposable Exhibition at a time.
2. Review the [recorder contract](../docs/ARCHITECTURE.md). Confirm game-only screenshots are available. Start the guarded runner as in README. Wait for Guard held. Launch normally from offline Steam. Stop on online status, an account prompt, a different build or missing evidence. Use Play → Exhibition. Avoid arrows on the team screen where they may change Ego. Compare the order with the card and record the actual starters, DH, defense and device assignment. A mismatch invalidates the stock prediction. Do not edit the roster to force a match.
3. One process can host several **distinct** Exhibitions. Allocate M1, M2, … and new segment labels for discontinuities. Keep focus and devices fixed. Capture team select, pregame order, first pre-pitch HUD, final ruling and next settled batter, pause and player menus (all pages and disabled controls), return to play, replay exit, substitution and final linescore. Annotate the capture clock and visible input response. Never infer a GUID from a name.

## Capture without changing focus

If Steam screenshots work offline, use the configured screenshot key while the game is in focus. Start with one test capture. Check the capture notification and avoid account overlays. Take subsequent shots at the final ruling, the settled next batter, each pause or player menu page and the resumed HUD. For B03 use the same sequence. Retain the session and match labels. Do not change ownership during this observation run.

The analyst can collect these local files with `python3 -m src.steam_captures SESSION_ID` while the guard remains open or after it ends. The import is separate from the running recorder's PNG folder. Preserve source times and identify which frames belong to which match before entering observations. A timestamp alone cannot prove that a PA completed or identify who had control. If the game does not save a Steam screenshot, use the existing game-only PNG folder.

## Order by information value

| ID | Change | Observations |
|---|---|---|
| B01 | P1 away, home CPU | Complete a normal human PA. After the final call, wait until runners and score settle. Inspect pause, player and device options before the next windup, then back out. Record two more appearances including deliberate input, one hands-off pitch if safe, and an ordinary response afterward. Observe the defensive half, pitching, fielding, runner selection and assisted movement. |
| B03 | Same teams, select Watch Game | Compare the same away lineup and first settled PA boundary. Record CPU swing or independent decisions, camera options, available pause controls and subsequent play. No menu action that simulates to the end. |
| B02 | P1 home, away CPU | Compare away CPU batting to B01 and B03 with human pitching. Compare home batting with B01 pitching. Record the different pitching source as a confound. |
| B04 | Two local humans on away team if available | Track P1/P2 responsibility for every PA and runner, and pitching versus fielding across innings. Inspect availability of CPU as a partner without changing an active assignment. Check repeated batter after a nine-player cycle if feasible. |
| B05 | Two local humans on opposing teams if available | Compare team and device prompts. Only after a normal baseline, observe one physical disconnect at a settled pause if supported and safe. Reconnect the same device. Check a deliberate normal input. Stop on failed recovery. Record any native reassignment labels without invoking them. |

For each scenario collect the same inning, half, score, count, outs, batter/pitcher, runner, role, assignment, action, response, focus, camera, ruling, substitution and timing fields. Capture that a menu was inspected even when the sought item is absent. Mark unavailable modes separately. A user/device picker is insufficient evidence of CPU substitution.

## Additional coverage without repeated starts

During normal play annotate pitches, fouls, walks, strikeouts, groundouts, flyouts, singles, extra bases, multiple runners and a runner-only play as opportunities occur. After the matched comparisons collect an available replay, a pinch hitter, defensive replacement and pitching change in the later innings of a Play game. Record before/after roles and restore normal playback. Do not force outcomes or alter the compared window. Mark missing cases. A new Exhibition tests match reset. A later process restart needs a new guarded session. Resume only if the tested mode actually offers it. Never open personal franchises for coverage.

Exit normally and restore any changed settings. Confirm closure, wait two polls for captures, then end recorder input. Re-run inventory, clear attestations, retain the evidence and record every deviation in the ledger. Any crash, freeze, lost input or missing record takes priority over finishing the batch. Preserve the last good frame, failure time, device status and uncompleted PA. Stop the experiment and do not attempt a change.
