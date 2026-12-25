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

### Workers

The Codex role files in `agents/*.toml` have Claude Code twins in `.claude/agents/smb4-*.md`, with the same names, scopes and limits. Dispatch them with the Agent tool's `subagent_type` (for example `smb4-analysis`). If you change a role, change both files. Workers never run Git; the main session is the orchestrator and keeps every decision. Do small, clear steps inline instead of starting a worker, because each worker starts cold.

### Reading Codex-era docs

- The ledger, hypotheses and next steps name models as people: "Astra" means the orchestrator (you) or smb4-research, "Sol" means smb4-development or smb4-analysis, "Terra" means smb4-game-test and "Luna" means smb4-routine. Historical entries such as "Terra confirmed frame 27" record who made the observation. Leave them as written.
- "The sandbox" in COMPATIBILITY.md, KNOWN_LIMITATIONS.md, AUTOMATION.md and the ledger means the Codex sandbox, where PID 1 was Codex, host processes were hidden and X11 and Wayland returned EPERM. Claude Code runs in the user's normal session, so host processes and the desktop may be visible. You may use that visibility for read-only offline checks such as `python3 -m src.preflight inventory`. Record the result as observed from a Claude Code session, never as an operator's confirmation. It grants no permission to touch the desktop, the game window or input devices.
- Instructions such as "tell Codex the host is ready" mean the active agent, whichever provider it is.
- `scripts/milestone` pushes directly. Claude Code normally has network access, so a failed push is a real failure: report the hash and error as AGENTS.md says.

## Resume work and prepare Codex to continue

Follow [the checkpoint procedure](docs/CLAUDE_CONTINUITY.md). Read `artifacts/private/continuity/current.md` before continuing an authorized task. As Claude Code, check available usage and context at startup, every five minutes during active work, at milestones and before long operations. Keep the note ready for Codex, including when readings are unavailable. Apply the shared 20% preparation and 10% stop thresholds and respond immediately to limit warnings. Verify the saved note before stopping.
