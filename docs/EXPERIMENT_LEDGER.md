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
| A–D and validation | [Transfer plan](CONTROL_TRANSITIONS.md) | Unrun, zero verified handoffs | Closed pending tracking, mechanism and boundary |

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

E10. 33 baseline tests passed before bridge work. Agent desktop socket connections failed with EPERM. E08 closed. Added guarded host, local CLI, capture, recognition, input, trace and review tooling. 80 tests passed at the interim checkpoint including mocks. No live bridge acceptance result. Resume from [automation handoff](AUTOMATION.md).
