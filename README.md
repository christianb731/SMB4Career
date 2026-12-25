# SMB4 player-lock feasibility

**CONDITIONAL GO for a short offline menu and co-op investigation only.** Zero live transitions demonstrated. The installed data describes a human co-op role change each at-bat. A CPU replacement for one participant remains unverified. [Decision and feature ratings](docs/CAREER_FEASIBILITY.md) · [Local compatibility](docs/COMPATIBILITY.md) · [Next steps](docs/NEXT_STEPS.md)

This Linux/Steam project inspects an authorized local copy and records observations. The authorized [local bridge](docs/AUTOMATION.md) can launch the unmodified game, capture its window and send guarded controls. See the [first live Exhibition](docs/EXHIBITION_ACCEPTANCE.md). The manual recorder accepts independently observed facts. No public live GUID sampler was found. Unknown fields stay null.

## Reproduce the desk investigation

Use Python 3.11+ in this folder. The game is unnecessary for the tests and fixture. The fixture deliberately omits most of the batch, so the final command returns **1**.

```sh
python3 -m unittest -v
python3 -m src.preflight inventory
python3 -m src.baseline --plan
python3 -m src.runner --file tests/fixtures/observations.jsonl
```

Run `python3 -m src.compare artifacts/private/sessions/<session-id>` on one or more result directories. Inspect summary.txt, session.json, observations.jsonl, events.jsonl and events.csv locally. JSONL is authoritative. Exit 0 means configured observation counts met, 1 means incomplete, 2 means invalid or blocked. None proves a transition.

The baseline command reads immutable installed SQLite data, creates a local lineup card and defaults to the away leadoff GUID. Never present this as an active roster read. For the complete seven-asset and menu comparison, follow [dependencies](docs/DEPENDENCIES.md) then run the following.

```sh
python3 -m src.baseline --tools vendor/smb4-mod-tools/tools --full --plan
```

## Manual recorder fallback

**Desktop preflight passed in E08.** The recorder can run in a desktop terminal while the agent reviews files. Direct control of the desktop from this sandbox is unavailable. Read [preflight](docs/PREFLIGHT.md), the [batch card](experiments/BASELINE.md) and the [observation format](docs/ARCHITECTURE.md) first. For a new session on this prepared machine, run the following command in a normal desktop terminal with the game closed. Answer the four prompts only after checking each condition. Launch SMB4 manually from offline Steam only after **Guard held** appears. Never start a second guard for an active session.

```sh
python3 -m src.desktop
```

Keep the terminal open until game exit. No typing during play. Use an independent observer or enter timestamped observations from game-only captures afterward. End input with Ctrl+D. Do not let the configured time limit expire while playing.

## Evidence and responsibilities

- [Existing research](docs/EXISTING_RESEARCH.md), [native features](docs/NATIVE_EVIDENCE.md), [save evidence](docs/SAVE_RESEARCH.md) and [known limits](docs/KNOWN_LIMITATIONS.md).
- [Player identity](docs/PLAYER_TRACKING.md), [ownership](docs/CONTROL_OWNERSHIP.md), [transition gates](docs/CONTROL_TRANSITIONS.md) and [ranked questions](docs/RESEARCH_QUESTIONS.md).
- [Hypotheses](docs/HYPOTHESES.md) and [experiments and failures](docs/EXPERIMENT_LEDGER.md).

[AGENTS.md](AGENTS.md#model-strategy) assigns the five worker roles and the Astra orchestrator. Codex CLI 0.180.0 supports subagents here. The managed .codex directory is read-only, so [custom agent definitions](https://developers.openai.com/codex/subagents/) are staged as TOML under agents/ for a writable project’s .codex/agents/. In this workspace dispatch workers explicitly with the corresponding model and effort. Claude Code uses the matching definitions in .claude/agents/; [CLAUDE.md](CLAUDE.md) maps each role to its Claude model.

This workspace started without a usable Git repository. Keep the ignore rules when moving it. Never publish artifacts/, vendor/, local configuration, saves, screenshots or game data.
