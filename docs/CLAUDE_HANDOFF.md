# Automatic low-usage handoffs for Claude Code

Use this guide when Claude Code is working on SMB4 and its subscription allowance is running low. The local `handoff` orchestrator reads Claude Code's usage events, supplies a checkpoint instruction and writes the provider's final structured response to the shared record. The next provider receives that record and the task objective. An ordinary interactive Claude chat needs a manual checkpoint unless an external supervisor is running it.

## Operator setup

From the project root, check the installation and current queue before starting a runner.

```sh
handoff doctor
handoff status
handoff task list
handoff usage
```

If Claude usage is unknown or stale, `handoff usage --probe` spends one small Claude request to refresh it. If authentication needs attention, the operator handles it in their own terminal. An unknown reading gives no reliable estimate of remaining allowance.

To start a bounded offline task, select an existing authorized task or create one. Here is an optional example for checking documentation. Add it only once.

```sh
handoff task add "Review Claude checkpoint instructions against the installed handoff CLI" -c routine -p 3 -a "Report discrepancies and verified commands without launching the game"
```

Replace T123 with the chosen task ID. The dry run previews the selection and prompt. The final command lets the orchestrator continue through multiple provider runs for that task.

```sh
handoff use auto
handoff run --dry-run --task T123
handoff run --task T123
```

Auto mode prefers Codex and uses Claude when the switching rules select it. To start a **single Claude run** for a specific task, use `handoff run --once --provider claude --task T123`. After it exits, use `handoff run --task T123` to resume automatic selection if work remains. Forcing Claude for the whole loop can defeat the intended switch. Run one orchestrator at a time. The operator owns provider selection and any desktop terminals.

## When Claude should checkpoint

The installed defaults use the highest **percentage consumed** across the reported subscription windows. Check the repository's `.handoff/config.json` for overrides. Context length and subscription limits are different signals.

| Usage consumed | What happens | Claude's response |
| --- | --- | --- |
| 85% | The next eligible run prompt requests a checkpoint. | Verify the smallest current step and return the record promptly. |
| 90% | The scheduler considers switching at the next run boundary. | Finish the record before starting more work. The other provider needs available capacity. |
| 98% | The supervisor can interrupt a running provider with SIGINT. | Rely on the last durable checkpoint if interrupted. |
| Both providers exhausted | Configured wait or stop behavior applies. | The operator can check reset times with `handoff status`. |

The prepare instruction is evaluated when building the prompt. A long-running Claude call can cross 85% without a new instruction. Keep tasks small enough to end at verifiable boundaries. When a low-usage warning appears during a managed run, checkpoint at the next safe boundary. Avoid starting a new long test or launch while preparing the record. A context compaction alone gives no assurance that another provider received the work.

## Claude's checkpoint procedure

1. Confirm the run has `HANDOFF_PROVIDER=claude` and a task prompt. Read [shared rules](../AGENTS.md), [Claude roles](../CLAUDE.md), the task acceptance criteria, [experiment ledger](EXPERIMENT_LEDGER.md) and [hypotheses](HYPOTHESES.md). Use Opus for orchestration and complex decisions, Sonnet for development, analysis and visual review, and Haiku for repeatable checks.
2. Stop at a reproducible boundary. Collect worker findings, identify unfinished writes and inspect `git status -sb`, `git diff --stat`, `git diff --cached --stat` and `git log -1 --oneline`. Give the next agent exact file names, test commands and outstanding failures. Protect existing user changes.
3. Run the smallest relevant verification that fits. Record skipped tests and reasons. For a meaningful completed milestone the main orchestrator runs `scripts/milestone "What changed" "Why and how verified" path1 path2`. Record the hash and push outcome. Preserve unfinished edits in place and describe them. If a push fails, retain the commit and report its hash for normal retry.
4. Handle any game lock as described below. Record the last verified state even if the run must end abruptly.
5. Return the required structured final response. The orchestrator invokes Claude Code with a JSON schema, validates the result and writes `.handoff/handoff.json` plus queue state. Leave those files to the orchestrator. Keep the first 500 characters of `next_action` sufficient for resumption because the task checkpoint stores a shortened copy. End that field with one to three suggested queue commands. The operator decides which suggestions to enqueue.
6. Use `checkpointed` for work another agent can continue, `blocked` for an external prerequisite, `failed` for a failed task and `completed` when the acceptance criteria are satisfied. Keep evidence, interpretation and missing observations explicit. Retain failed approaches so successors can avoid repeating them.

## Example Claude response

This illustrative offline checkpoint uses all required fields. Replace every example observation with evidence from the current run. Use empty arrays for absent entries. The tool supplies the task ID, provider, timestamps, Git metadata and resource state.

```json
{
  "status": "checkpointed",
  "summary": "Reviewed the Claude run instructions. The threshold comparison is still open.",
  "completed_work": ["Checked the available run flags."],
  "verified_findings": ["handoff run --help lists --once and --task."],
  "failed_approaches": [],
  "tests": [
    {"command": "handoff run --help", "result": "passed", "details": "Both flags were listed."},
    {"command": "python3 -m unittest -v", "result": "skipped", "details": "Read-only documentation review."}
  ],
  "relevant_files": ["docs/CLAUDE_HANDOFF.md", ".handoff/config.json"],
  "outstanding_issues": ["Confirm whether the project overrides the default thresholds."],
  "next_action": "Read the thresholds section of .handoff/config.json and compare it with the installed defaults. Record any differences.\n\nhandoff task add \"Review checkpoint documentation after the comparison\" -c routine -p 3 -a \"List any outdated instructions\"",
  "commits": []
}
```

Allowed test results are `passed`, `failed`, `skipped` and `not_run`. Include only relative paths and concise diagnostics. Keep secrets, account information, game assets, saves and screenshots private.

## Live session handoff

Only an authorized live task uses this section. The operator starts and answers the guarded desktop host. Claude never answers terminal questions, runs `handoff terminal` or edits terminal or hook configuration. Keep offline tasks separate.

- Acquire the shared lock with `handoff lock acquire game --note "Describe the authorized test"` before any bridge operation except doctor. If refused, stay offline. Use `scripts/game-state` for a read-only summary.
- If automatic steps have finished, use `python3 -m src.bridge release`, record session ID, observed pause state, last action, input release result and outstanding issues, then run `handoff lock release game --note "Describe the observed state"`.
- If interrupted mid-route, keep the lock. The orchestrator parks it after the provider exits. The successor checks the parked state and acquires ownership before issuing bridge commands. Preserve the running game across provider switches. Record unknowns when the last screen or release cannot be confirmed.

## Verify and recover

After a run, the operator can inspect the saved state locally.

```sh
handoff status
handoff record
handoff task list
```

Check the task ID, provider, timestamp, source, status, next action, pending edits and game lock. Compare the reported commits with Git. A valid provider report establishes who wrote the checkpoint. Independently confirm experimental claims against the ledger and raw evidence.

If Claude hits a hard limit before returning the schema, the orchestrator can reconstruct an **unverified** record. Inspect the working tree, the last complete action and any parked lock first. Recheck the smallest missing verification before continuing. Preserve failures and stop on conflicting evidence. If both providers are unavailable, resume through the same task ID after capacity returns.

For a standalone Claude Code session, ask Claude to write a private Markdown checkpoint under `artifacts/private/` at the next safe boundary using the fields above. Give the next session its relative path. Use the managed runner for automatic quota monitoring and cross-provider continuation.
