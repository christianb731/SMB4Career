# Player lock decision • 24 December 2026

**CONDITIONAL GO for one bounded, unmodified Exhibition investigation.** No player-lock implementation is justified yet. The game’s own co-op tips describe changing who bats each at-bat. This is the closest evidence to the desired timing. The outstanding issue is whether any native action can replace that participant with the CPU and later restore the human within the same simulation. A second prerequisite is trustworthy live player identity. No such action or feed was demonstrated.

**Scorecard:** 0 live matches, 0 observed transfers, no screenshots, 0/20 successful control transfers across 0/3 matches. Build and stored player checks succeeded. The guarded live command refused to start collection. No crash, success or gameplay failure can be inferred. See [experiment ledger](EXPERIMENT_LEDGER.md), [compatibility](COMPATIBILITY.md), [source review](EXISTING_RESEARCH.md), [native controls](NATIVE_EVIDENCE.md) and [save review](SAVE_RESEARCH.md).

## Core questions

| Capability | Rating and confidence | Evidence and unknown | Dependency, complexity and risk | Next check |
|---|---|---|---|---|
| Identify one player | Verified stored IDs, high. Live unverified, medium lead | E03 joins and contributor tracking. Actor lifetime and live joins open | Reliable GUID feed, high. Stale roles | [Tracking gate](PLAYER_TRACKING.md) in B01 |
| Identify human vs CPU | Observable assignment plausible, medium. Internal ownership unknown | Team select, assist and Watch can look similar | Independent prompt, action and input evidence, medium. False positives | Matched B01–B03 |
| Ownership level | Team plus scheduled duties likely, medium | Co-op tips. Separate controller classes and refresh cadence unknown | Two participants, low observation effort. Device confounds | B04 turn sequence |
| Change during play | Unproven, low | Two humans can alternate according to help. CPU slot unknown | Reversible native command, high. Exit or reload | Inspect pause and player menus |
| Transfer consecutive PAs | Blocked, low | Timing clue only. No validated safe point | Finalized ruling and assignment, high. Duplicate PA or runners | Observe pre-windup state |
| CPU resumes independently | Unproven, low | Watch is preselected. No takeover observed | Explicit AI assignment, high. Human idle mistaken for CPU | B03 then gated A |
| Human regains control | Unproven, low | Device reconnection is a different action | Restorable controls, high. Lost input or camera | B05 then gated B |
| Automatic target selection | Blocked, low | No live GUID plus action interface | Reliable roles and repeatable A–C, very high. Wrong batter | Keep D closed |

## Secondary features

These are planning estimates based on existing sources. Phase 9 live investigations remain deferred.

| Feature | Rating and confidence | Evidence and missing fact | Dependency and complexity | Principal risk and next step |
|---|---|---|---|---|
| Batting only | Blocked, low | H06 suggests timing, H08 unresolved | Stable PA and bidirectional control, high | Drift. Require A–C |
| Batting and running | Speculative, low | Co-op splits duties, selected-runner AI unknown | Per-runner assignment, very high | Other runners affected. Observe multi-runner play |
| Starting pitcher | Speculative, low | Inning role exchange, no proof AI handles offense independently | Pitcher identity, relief and duty split, very high | Stale pitcher. Compare relief and next half |
| Defensive lock | Speculative, low | Pursuit assist exists, fixed-player authority unknown | Actor selection and camera, very high | Off-ball gaps. Inspect automatic switching |
| Faster play | Unknown, low | Presentation controls do not measure simulation rate | Supported settings and matched timing, medium | Rendering-only effect. Time equal CPU segments |
| Partial simulation | Weak lead, low | Text indicates remainder of game. Resume may rebuild state | Stop and re-enter action, high | Irreversible completion. Inspect available increments first |
| Franchise integration | Plausible read-only, medium | LIT registry and SMB Tools joins. Exhibition lineage unknown | Exact league and franchise IDs, medium | Wrong profile. Use closed disposable snapshots |
| Persistent progression | Plausible history, medium | Season stats and player news. Transfers, retirement and development continuity uncertain | Season rollover and raw-key checks, high | Alias merge. Compare raw snapshots |
| External companion | Strong reuse candidate, high for existing history | SMB Tools already imports stats. Target continuity unknown | Existing reader and exact GUID audit, medium | Naming collisions. Test alias negatives |
| Native career interface | Unsupported in reviewed tools, low | Event-driven private HUD and fixed stats slots | Supported UI extension, very high | Crashes or incompatible UI. Defer |

## Minimum change decision

A native manual selector, if present, would permit the first proof with **zero game-file changes**. Test its timing before considering automation. If only pregame Watch, two-human rotation, reconnect and simulate-to-end exist, no compatible minimal modification has been identified. Do not invest in speculative control code. If the first session confirms that limit and no supported extension appears, pivot to evaluating a read-only external career history.

[Reproduction card](../experiments/BASELINE.md) · [Transition tests and failure rules](CONTROL_TRANSITIONS.md) · [Priorities](RESEARCH_QUESTIONS.md)
