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

Claude Code runs without the Codex sandbox. That changes nothing about the limits in AGENTS.md: no process injection, memory writes, online modes or desktop input of your own.

### Starting the bridge without the user

The user authorized one exception on 25 December 2026: when the current task is an authorized live smoke run, Claude may start the fixed keyboard Exhibition itself with `python3 -m src.agent_smoke start`. Read [the detached start](docs/AUTOMATION.md#detached-start-for-agents) first.

- Use only this launcher. It runs `src.bridge auto-smoke` in its own session so your tool timeouts, interrupts or exit cannot stop it. Never run `auto-smoke` or `host` directly from the Bash tool. `.claude/settings.json` asks before `host`, `launch`, `activate`, `send`, `run` and `restore`. Use those only when the user approves that specific command.
- You are the single operator. Start only when no other agent owns the game, the progress note shows no active session and the user hasn't paused the work. The launcher refuses when a run is alive, the bridge marker is active or SMB4 is visible. All launch checks stay in the bridge. Never weaken or skip them.
- The launcher's supervisor sends the user desktop notifications: hands off at start, automatic steps finished, possible lost connection after 10 quiet minutes, and done when the host exits. Finish cleanup promptly so the user isn't left waiting. Avoid asking the user anything while the game is open. If you must ask, expect them to click away from the game: run `python3 -m src.bridge activate` before close.
- Save the progress note before starting. Watch with `python3 -m src.agent_smoke wait --timeout 540` in the background, or with `status`. Send no bridge commands while the route runs. Then review the frames, clean up with close, status and finish, check the saves and generate both reports, as AUTOMATION.md describes.
- Stop immediately on any ONLINE indicator, account prompt or unexpected screen: `python3 -m src.bridge stop`. Never retry a failed route without diagnosis, and never start more than one run per diagnosis.

### Workers

The Codex role files in `agents/*.toml` have Claude Code twins in `.claude/agents/smb4-*.md`, with the same names, scopes and limits. Dispatch them with the Agent tool's `subagent_type` (for example `smb4-analysis`). If you change a role, change both files. Workers never run Git; the main session is the orchestrator and keeps every decision. Do small, clear steps inline instead of starting a worker, because each worker starts cold.

### Reading Codex-era docs

- The ledger, hypotheses and next steps name models as people: "Astra" means the orchestrator (you) or smb4-research, "Sol" means smb4-development or smb4-analysis, "Terra" means smb4-game-test and "Luna" means smb4-routine. Historical entries such as "Terra confirmed frame 27" record who made the observation. Leave them as written.
- "The sandbox" in COMPATIBILITY.md, KNOWN_LIMITATIONS.md, AUTOMATION.md and the ledger means the Codex sandbox, where PID 1 was Codex, host processes were hidden and X11 and Wayland returned EPERM. Claude Code runs in the user's normal session, so host processes and the desktop may be visible. You may use that visibility for read-only offline checks such as `python3 -m src.preflight inventory`. Record the result as observed from a Claude Code session, never as an operator's confirmation. It grants no permission to touch the desktop, the game window or input devices.
- Instructions such as "tell Codex the host is ready" mean the active agent, whichever provider it is.
- `scripts/milestone` pushes directly. Claude Code normally has network access, so a failed push is a real failure: report the hash and error as AGENTS.md says.

## Resume work and prepare Codex to continue

Follow [the checkpoint procedure](docs/CLAUDE_CONTINUITY.md). Read `artifacts/private/continuity/current.md` before continuing an authorized task. As Claude Code, check available usage and context at startup, every five minutes during active work, at milestones and before long operations. Keep the note ready for Codex, including when readings are unavailable. At 10% remaining or less, write and verify the handoff for Codex, then stop safely.
