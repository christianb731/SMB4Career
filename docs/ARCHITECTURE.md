# Observation contract

## Isolation and evidence

1. [preflight](../src/preflight.py) inventories, fingerprints, snapshots and locks. [baseline](../src/baseline.py) builds a separate reference card from immutable stock databases. Those identities never populate live fields automatically.
2. [observer](../src/observer.py) polls exposed Linux joystick slots and a dedicated local PNG directory. [telemetry](../src/telemetry.py) checks supplied independent observations, scopes events and matches exact GUIDs. No executable inspection beyond version and digest, process-state heuristic, save interpretation, screen OCR, raw controller input capture or automated runtime sampler is part of this stream.
3. [runner](../src/runner.py) validates the JSON batch before input, holds the live guard and writes private session records. [compare](../src/compare.py) groups PA evidence by experiment, side, planned assignment, reported owner and data gaps. The groups are descriptive. No modification layer exists.

## Input

Supply one JSON object per line, as in [the synthetic excerpt](../tests/fixtures/observations.jsonl). Each row is independent. Unknown means omitted or null. The runner never fills a missing player or controller from the previous frame. Examples of entirely invented observations follow.

```jsonl
{"experiment":"B01","match":"M1","segment":"S1","pa":"1","mark":"pa_started","inning":1,"half":"top","outs":0,"score":[0,0],"phase":"pre_pitch","control":"human","control_evidence":"toy example only","paused":false}
{"experiment":"B01","match":"M1","segment":"S1","pa":"1","mark":"pitch_released","pitch_id":"p1","source_ms":1200,"pitch_outcome":"called_strike"}
{"experiment":"B01","match":"M1","segment":"S1","pa":"1","note":"pitcher identity unreadable","paused":true}
```

| Keys | Contract |
|---|---|
| experiment, match, segment | Required nonempty strings. Use B01–B05 and unique observer labels. Increment segment on reload, rewind, restart, loss of continuity or changed simulation identity. Never resume a closed scope. |
| simulation, pa, play, pitch_id, event_id | Optional simulation identity from a trusted source. PA and pitch IDs are local strings unless separately evidenced. Keep simulation consistently null if unavailable. Assign PA IDs uniquely per segment, independently of scoreboard indices. Use distinct event IDs for multiple runner advances and substitutions. |
| inning, half, score, outs, balls, strikes | Positive inning, top or bottom, [away, home], 0–3 outs, 0–4 balls, 0–3 strikes. Final counts allowed. Decreases in score, inning or sim_time outside a labeled replay/late ruling require review. |
| batting_team, fielding_team, batter_name, batter_guid, pitcher_name, pitcher_guid | Names are descriptive only. GUIDs use nonzero UUIDs. Preserve provenance in note. Never promote a guessed stock match to a live ID. |
| batting_order, defense, runners, bench | Maps from slot strings to GUID or null. Use P for pitcher. Missing implies unobserved. Explicit empty means observed empty. Do not assign a player to bench by elimination. |
| phase, pitch_outcome, pa_outcome, substitution, paused, replay | Report visible phase, actual ruling and participants. Use booleans for pause/replay. Capture boundaries on both sides of a change. |
| controller, connected, inputs, control, control_evidence, focus | Track a specific device, connection boolean, observed input/response and foreground changes. Report human or cpu only with direct supporting evidence. Record the observed role in phase and participant in controller. Unknown ownership stays null. Evidence text is mandatory for an ownership label and still requires review. |
| camera, animation, sim_time, source_ms, note, screenshot, error | Observed state, optional simulation time in seconds, independent capture time in ms relative to segment, annotation, local PNG basename, or source failure. Receipt time and film time have different origins. Preserve raw footage privately. |

Explicit **mark** values are match_started, match_ended, pa_started, pa_completed, pitch_released, ball_in_play, runner_advanced and player_substituted. Start and complete a PA with the same label, including a final pa_outcome on completion. Pitch events require pitch_id. Standalone runner/substitution events may omit pa. Repeat exact marked rows are suppressed. Conflicting repeats, replay markers, malformed IDs, bad counts, conflicting roles and inconsistent final batter/side become invalid. A pinch hitter within an open PA needs review, as attribution can differ from the final batter. Never rewrite the earlier observation. A late ruling for a known open PA uses its old identity without replacing the current PA.

Consecutive non-null evidence generates batter_changed, pitcher_changed, half_changed, control_changed, paused/resumed, replay_started/replay_ended and controller_connected/controller_disconnected. Names alone cannot generate player changes. Explicit events stay separate from automatic edges. A change of side or role can legitimately generate a control edge. A device edge never implies AI takeover.

## Operation

Edit a copy of [diagnostics.json](../config/diagnostics.json) in private storage. Select experiments, settings, planned assignments, minimum expected event counts, target_guid, modules (snapshots, events, identity), events (wildcard or list), failure (continue or stop), verbosity (changes or all), screenshots, sampling_hz, and live duration_s. The boundary is an observation label only. Coverage checks aggregate per experiment across matches. Check each individual match before interpreting results. Remove unavailable scenarios only from a separate planned batch and record the omission.

The live source polls joystick names and new PNG files at up to sampling_hz. Host status logs changes and a 30-second heartbeat. Host connection events are labeled separately, with only the last observed game context if available. A null device list means the inventory is inaccessible. In-game fields depend on incoming observations. Unchanged snapshots are suppressed by default, timed snapshots use receipt time, and events bypass throttling. File imports run at processing speed. Use the saved raw rows and source_ms for retrospective timing. No interpolation across gaps.

With screenshots enabled, direct the operator's **game window only** PNG captures to `artifacts/private/captures/`. The live observer copies new lowercase .png files after two stable polls. Existing files can be referenced by basename in a row. It checks signature and size only. This does not invoke desktop capture. Check the actual tool works before play. Use a second observer or annotate the captures after exiting. Do not type into the recorder during a pitch. Keep paths and account overlays private.

For a local Steam screenshot, run `python3 -m src.steam_captures SESSION_ID` from the project root. This separate read-only source searches standard Steam user directories for app 1487210 screenshots dated within the guarded session, using file modification times. It copies matching JPEG and PNG files into `artifacts/private/review/SESSION_ID/` with a private timestamp and digest index. Run again after new captures. It does not alter the live log. An empty result means no matching files were found. Check the screenshot key, local save location and timestamp before inferring capture failure. A review frame is unverified until the tester checks the game, mode and match context. Reference its anonymous filename in the observation note. The recorder's screenshot field accepts PNGs in the drop folder only.

Output goes to `artifacts/private/sessions/<id>/`. session.json holds UTC times, provenance, config, live version when available, missing assertions, duplicate counts, target observations and processing time. events.jsonl includes monotonic receipt nanoseconds, host detail and exception traces. events.csv flattens the game state with JSON cells. observations.jsonl retains parsed inputs including repeats. summary.txt is the human review queue. Review source line numbers for malformed rows. A hard termination may leave only the initial metadata and flushed rows. Treat a missing end time as incomplete. No coverage outcome certifies correctness.

To repeat an analysis, pass observations.jsonl via --file and use the original config. Referenced PNGs must remain in the private capture folder. Imports carry file_unverified provenance. Retain the original live session ID and build in the notes. Compare multiple outputs with `python3 -m src.compare DIR1 DIR2`. Check scope, errors and raw evidence before combining results.
