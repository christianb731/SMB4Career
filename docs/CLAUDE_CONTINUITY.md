# Save progress for Codex and Claude Code

The active project agent maintains a private progress note. Codex writes for Claude Code and Claude Code writes for Codex. Both read the note on startup in the same checkout. The main agent owns the file. Workers send their results to that agent so simultaneous writes cannot overwrite each other.

## When to save

Apply these rules throughout each task without waiting for a reminder. The percentages below are project thresholds for **remaining** capacity. They are independent of the provider's own warning settings.

| Signal | Required action |
| --- | --- |
| Every five minutes during active work | Check the UTC clock, available usage and context. Refresh the note and record the next check time. If a tool blocks past the deadline, check immediately when it returns. |
| Starting a task | Read the previous note. Save the current goal, constraints, starting revision and first check. |
| A test finishes, a hypothesis fails, or a meaningful edit is complete | Refresh the note with the result and the next precise action. |
| A long operation is about to start | Save the command, expected result, safe stopping condition and where progress can be checked. |
| Any reported allowance or context window reaches 20% remaining | Finish the smallest safe step, verify it, and save the current state before accepting more work. |
| 10% remaining, a limit warning, or imminent context compression | Write the minimum recovery note immediately. Stop further work once the note is verified. |
| Usage figures unavailable | Record unknown and save at each boundary and every five minutes during active work. Check elapsed time between operations and save before a blocking command. |

Check the readings exposed by the active client at every row above. Record the UTC check time, writing agent, intended recipient, reported remaining allowance, context remaining and any warning. Mark each missing reading unknown. Never estimate account usage from elapsed time. Workers send warnings and partial results to the main agent immediately. At a stop threshold, preserve live ownership and avoid starting new actions. In interactive Claude Code, the operator can inspect subscription usage with `/usage` and context consumption with `/context`. When several windows are visible, use the least remaining percentage. Treat unavailable readings as unknown. These instructions depend on an active agent receiving a turn. A Markdown file cannot poll the account, wake an idle process or launch either client. Regular saves protect progress if a limit arrives without warning.

## Write a durable checkpoint

1. From the repository root inspect `git status -sb`, `git log -1 --oneline`, `git diff --stat` and `git diff --cached --stat`. Identify edits that existed before the task. Record who owns each unfinished change. Include untracked source files.
2. Use `artifacts/private/continuity/current.md` for the latest note. Keep it local. Include the UTC time, branch and short commit hash. Use relative paths. Exclude credentials, personal identifiers, account details and raw game content.
3. Write a complete replacement to a temporary file in that directory. Preserve the last good version as `previous.md` and rename the replacement atomically. Adapt the following example to the actual task before running it. The example is an offline documentation task.

```sh
set -eu
umask 077
folder=artifacts/private/continuity
mkdir -p "$folder"
draft=$(mktemp "$folder/draft.XXXXXX")
{
    date -u '+Updated %Y-%m-%dT%H:%M:%SZ'
    git branch --show-current
    git rev-parse --short HEAD
    cat <<'NOTE'
# Session status
Codex writing for Claude Code. Usage and context unknown.
Record the UTC check time and next check due five minutes later.

# Current objective
Review the documentation links. Finish when all local references resolve.

## User constraints
Keep game research paused. Limit this task to documentation.

## Work completed and evidence
Checked README.md links. The remaining review covers docs/NEXT_STEPS.md.

## Changes and ownership
List the files edited in this task and earlier user changes separately.
Record any local commit hash, push result and pending verification.

## Verification and failures
Record each command, result, failure reason and any skipped checks.
Identify unsuccessful approaches and what evidence would justify a retry.

## Active operations
No active process observed during this example review.

## Next action
Open docs/NEXT_STEPS.md and resolve each relative link from its parent directory.
Report missing targets with the source line. Stop after the documentation review.
NOTE
} > "$draft"
test -s "$draft"
if [ -s "$folder/current.md" ]; then
    cp "$folder/current.md" "$folder/previous.md"
fi
mv "$draft" "$folder/current.md"
head -n 8 "$folder/current.md"
git check-ignore "$folder/current.md"
```

4. Read the saved note back. Confirm the task, timestamp, last result and next action match the working tree. If writing fails, preserve the existing note and put the missing details in the final response. If time is very short, prioritize the goal, current edits, last verified result, any running process and the next safe action.
5. For authorized live testing, record the exclusive operator, session ID, last dispatched input, release confirmation, visible pause state, automatic steps in progress and evidence location. Preserve ownership while actions are active. A new session must verify the operator and current state before sending any input. Keep user-paused work paused until the user explicitly resumes it.

## Continue in either client

Open Codex or Claude Code from the same project root. Both sets of project instructions point here. A concise starting prompt is sufficient.

> Read artifacts/private/continuity/current.md and the project instructions. Check the recorded revision and local edits against Git. Resume the first incomplete authorized step and preserve prior changes.

The incoming agent should compare the saved objective with the latest user request, then read the referenced files and check the reported tests or evidence. If the note is missing or incomplete, inspect `previous.md`, the working tree and the latest project records. Resolve discrepancies before editing. A new checkout needs a private copy of the progress note and any required local evidence because Git excludes artifacts. Once the next step is verified, refresh the checkpoint using the same procedure.
