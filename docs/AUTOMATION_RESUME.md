# SMB4 automation notes · 24 December 2026

**Next milestone — E17 / H17.** Validate one uninterrupted, unattended keyboard replay from launch through the first out and a confirmed pause on the next batter. Leave player-lock work on hold. No ownership transfers have been demonstrated.

## Current state

- The last bridge was inactive at last review. Both completed offline runs exited normally and the save hashes matched the backup. The working tree contains uncommitted bridge changes and new files. Preserve them and the ignored private templates. The last test run passed 111 tests and `git diff --check` was clean.
- E15 `814928571fe245dc817dfc6142a13a53` reached pause with agent guidance at 2–2 on Jock Sports. E16 `040fda69ee6a4966bfec412e73afb327` navigated autonomously but timed out on the first batter. An agent recovery paused at 0–0 on Sports. Neither run qualifies as unattended acceptance.
- Sancha Silvio replaced Joeffrey Rockman as the starter. Switch hitter Javy Yatter and the HUD moved sides. The revised wait accepts either Yatter layout, the Sports detector avoids a translucent background, and future waits log intermediate frames. The changes were checked against saved captures only. Do not repeat the original pitcher-specific wait.

## Resume

1. Read [AGENTS.md](../AGENTS.md), [automation](AUTOMATION.md), [live evidence](EXHIBITION_ACCEPTANCE.md) and the latest [ledger](EXPERIMENT_LEDGER.md) entries. Use Astra for decisions, Sol for code and analysis, Terra for unfamiliar frames and Luna for routine checks. Keep one live operator. Run `python3 -m unittest -q`.
2. Check the active flag and session ID in `artifacts/private/bridge/current.json` without exposing the nonce. If already active, monitor that session. Otherwise the user starts the following in a KDE terminal with Steam in Offline Mode, SMB4 closed, clean launch options and no competing tester. Earlier exits coincided with severe memory pressure. Keep unneeded heavy apps closed.

   ```sh
   cd ~/Projects/SMB4RTTS
   python3 -m src.bridge host --launch --smoke
   ```

3. Answer the desktop checks and leave the terminal open and game focused. The sandbox cannot start the desktop host. No manual gameplay or screenshots. Use the keyboard route without `--pad`. During replay read the session's `actions.jsonl`, `host_health.jsonl` and `frames/` under `artifacts/private/sessions/`. Avoid issuing bridge commands while automatic steps run. Stop on online status, account prompts or unsafe focus. Emergency stop is Ctrl+C on the host or `python3 -m src.bridge stop`.
4. Verify OFFLINE, Nemesis at Moose, Sakura Hills, Day/Fair, three innings, DH on and unchanged split Ego. This [smoke fixture](../experiments/automation/exhibition.json) is separate from the Moose–Sirloins B01 plan. Expect no swings. Check Yatter, the actual first out, Sports, one out on the HUD, released Escape and two separate pause frames. Review the entire action history for timeouts, retries and intervention. A walk, missed frame or recovery is an incomplete unattended run. Preserve the evidence and diagnose before retrying.
5. After review, use `python3 -m src.bridge close` only when appropriate, confirm process exit with `python3 -m src.bridge status`, then `python3 -m src.bridge finish`. Verify save hashes. Generate both private reports with the actual session ID.

   ```sh
   python3 -m src.bridge_report SESSION_ID
   python3 -m src.smoke_review SESSION_ID
   ```

6. Update [H17](HYPOTHESES.md), the experiment ledger and acceptance report. Separate visual rulings from native telemetry. A pause on batter two does not establish a safe transition boundary. Keep game files, saves, captures and learned templates private.
