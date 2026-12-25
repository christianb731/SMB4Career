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

## Provider handoff (Codex and Claude Code)

Work may be run by the separate agent-handoff-orchestrator tool (`handoff`), which switches between Codex and Claude Code near usage limits. A run started by it has `HANDOFF_PROVIDER` set and a task prompt with a handoff record. In that run you are the main orchestrator for Git: commit milestones with `scripts/milestone` as above. The Codex sandbox has no network, so a failed push from inside it is expected. The tool pushes retained commits after the run with a normal push and verifies the remote tip. Report the local hash either way. Treat the repository and these docs as authoritative over the handoff record, and never repeat an entry from the record's failed approaches or the ledger's disproven hypotheses without new evidence.

Game ownership across providers uses the lock `game`. Run `handoff lock acquire game --note "<purpose>"` before any bridge command other than `doctor`. If it is refused, stay offline from the game. Before ending a run that used the game: let any automatic route finish, use `python3 -m src.bridge release` only when no automatic steps are running, record the session ID, pause state and last action in the ledger or your report, then `handoff lock release game --note "<state>"`. If you must stop mid-session, keep the lock. The tool parks it after your process exits and records `scripts/game-state` (a read-only summary that never contacts the bridge). Never restart or close SMB4 only because the provider changed.

Whenever a task is completed, checkpointed, blocked, failed or cancelled partway, end your report with the next tasks to queue for the handoff tool. Give one to three bounded tasks, in priority order, as ready-to-run commands such as `handoff task add "<objective>" -c research|development|routine -p <1-5> -d <dependency> -a "<acceptance>"`. Pick the tier from the model strategy table. Keep live-game tasks separate from offline ones, and never suggest a step that AGENTS.md or the ledger rules out. In a handoff run, put these commands at the end of `next_action`, after the precise next step of the current task. If a run was interrupted before it could report, the next agent to pick up the project gives the suggestions.

Operator terminals: tasks marked `--terminal host-smoke` or `--terminal host` make the operator's `handoff run` open the guarded bridge host in a new desktop terminal and wait until the operator has answered its checks (`scripts/game-state --ready`). Agents never run `handoff terminal`, never answer or close that terminal, and never change `terminals` or `hooks` in `.handoff/config.json` without the operator's explicit approval. The tool refuses both from inside a provider run and while that file has uncommitted changes.
