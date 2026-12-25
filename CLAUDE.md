@AGENTS.md

<!-- Shared project instructions live in AGENTS.md. Add only Claude-specific notes below; never copy project knowledge here. -->

## Claude Code notes

AGENTS.md names Codex models. Use these Claude equivalents for the same roles and keep the same rules about who decides:

| AGENTS.md role | Codex model | Claude model |
|---|---|---|
| Orchestration, smb4-research | gpt-6.3-astra | opus (high effort; escalate effort for the cases AGENTS.md lists) |
| smb4-development, smb4-analysis | gpt-6.2-sol | sonnet |
| smb4-game-test (visual judgment) | gpt-6.1-terra | sonnet, reading the frame images directly |
| smb4-routine | gpt-6-luna | haiku |

Claude Code runs without the Codex sandbox. That changes nothing about the limits in AGENTS.md: no game launches, desktop input, process injection, memory writes or online modes from an agent session. Live play still goes through the operator's guarded host only.

## Low-usage handoffs

Follow [the Claude Code handoff guide](docs/CLAUDE_HANDOFF.md) when the orchestrator requests a checkpoint or Claude reports low remaining usage. In a managed run, return the structured checkpoint at the next safe boundary so the orchestrator can persist it and resume the task.
