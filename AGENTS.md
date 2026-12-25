# SMB4 player-lock research

Read README.md, docs/EXPERIMENT_LEDGER.md and docs/HYPOTHESES.md first. The orchestrator owns the decision and selects the next experiment. Use the role definitions in agents/ for scoped work. Only one smb4-game-test worker may hold a live session. Everyone else stays offline from the game. Parallel work needs disjoint file ownership.

## Model strategy

Use GPT-6.3 Astra (`gpt-6.3-astra`) with high reasoning for orchestration. Escalate to its highest available effort (currently `persistent`) for complex reverse engineering, control ownership, architecture, unexplained failures and contradictory evidence. Check available models and efforts before dispatch. If the current session cannot change effort, use a highest-effort Astra research worker for the investigation and retain the final decision with the orchestrator. Never assign ambiguous interpretation to a lower tier.

| Worker | Model | Scope |
|---|---|---|
| smb4-research | gpt-6.3-astra | Complex investigations, alternative explanations and falsification |
| smb4-development | gpt-6.2-sol | Conventional code, reusable diagnostics and tests |
| smb4-analysis | gpt-6.2-sol | Structured comparisons, anomalies and evidence gaps |
| smb4-game-test | gpt-6.1-terra | Visual observations, screenshot interpretation and authorized menu navigation |
| smb4-routine | gpt-6-luna | Predefined experiment scripts, deterministic checks, data collection and documentation |

Prefer a tested script for repeat work. Luna may run predefined checks outside live play. During a live batch the sole operator runs the scripts and retains the lock. Use Terra whenever visual judgment is required. Return discrepancies, source references and raw observations to Astra before deciding what they mean. Minimize total builds, launches and human iterations. After a successful investigation, preserve a reusable command, expected results and a regression fixture wherever practical.

Use the authorized local installation only. Keep the game unmodified. No online modes, protection bypasses, authentication actions, process injection, memory writes, unapproved input automation, franchise edits or installs. Never accept account terms for the player. No proprietary content, private captures, saves, host paths or account identifiers in shareable files. Keep artifacts/ and vendor/ private. Never commit a generated lineup or session.

Use python3 -m unittest -v. Recheck the locked preflight for each live session, even after a standalone check. Record skipped, invalid and failed results. Preserve contrary evidence and disproven hypotheses. Label source, build, experiment, scope and confidence. Never convert a mock, text label, stored lineup or device event into proof of a live assignment. Require independently reliable tracking, a supported mechanism and a validated boundary before any gameplay change. No career features while this gate is closed.

## Automatic Git milestones for every project agent

This is an agent-driven workflow. Invoke the helper automatically at milestone boundaries. When sandbox permissions require review, request approval for the scoped helper command. Use `git pull --ff-only origin main` when synchronization is needed after checking local edits. Workers leave Git operations to the orchestrator.

At session start inspect branch, upstream, remotes, status and staged and unstaged changes. Preserve existing user edits. Only the main orchestrator stages, commits and pushes. Every worker reports owned files, verification and rationale to the orchestrator and waits for coordination before changing shared files.

After each meaningful implementation milestone, completed experiment, verified fix or significant documentation update, automatically commit and push the focused group before moving on. Group related small edits. Review the diff including new files, confirm ownership and exclude game assets, private evidence, credentials, saves and unrelated edits. From the project root use the following command with individual reviewed file paths.

    scripts/milestone "Describe the change" "Explain the reason and verification" path1 path2

The helper targets this repository's main branch on origin. Check the destination first. It runs unittest for code and checks whitespace. Run additional relevant tests when practical. Record any skipped checks and why. If a file contains mixed ownership, stage only reviewed hunks with git add -p, inspect the complete staged diff, run applicable tests, then git commit with a descriptive subject and rationale and git push --no-follow-tags origin HEAD. Leave pre-existing staged changes alone. Coordinate pending worker writes before staging.

Verify the remote branch tip against the local commit. On failure preserve the local commit, report its hash and the error, and retry a normal push when available. Never force-push, rewrite history, or use destructive Git operations without explicit user approval. Keep private captures and diagnostics under artifacts/.

## Session continuity

Follow [the checkpoint procedure](docs/CLAUDE_CONTINUITY.md) automatically. Codex prepares the next session for Claude Code and Claude Code prepares it for Codex. Read the private note at startup. Check available usage and context at startup, every five minutes during active work, at milestones and before long operations. If readings are unavailable, record that and save on the same schedule. At 20% remaining prepare a verified checkpoint. At 10% or a limit warning save immediately and stop safely. Workers report limits and unfinished work to the main agent. Only one operator may own the game. Preserve the active session and record its state before switching operators. The user owns desktop prompts.
