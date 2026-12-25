# Offline Exhibition automation evidence

## E15 · 24 December 2026

**The live, agent-directed keyboard test reached the requested pause screen.** After desktop authorization, the bridge operated the game, took screenshots and collected telemetry. Codex selected actions while learning the screens. The single-command replay was built afterward. This test covers an Exhibition from startup through a pause after the first batter. It does not validate a player lock, ownership transfer, a swing, a virtual pad or the full B01 research protocol.

Build 17068112, executable 1.0.67709.0, SHA-256 `d798e5584cc797746ed2657103f0bb8d2e263f7a2fe7fad3923ebe8a48bb6049`. Session `814928571fe245dc817dfc6142a13a53` ran from 21:25:10 to 21:31:40 UTC. KDE Wayland, targeted XWayland keyboard input, 2560×1440. Steam logged off before launch and SMB4 displayed OFFLINE. The private folder contains the original PNGs, actions.jsonl, observations.jsonl, events.jsonl, host_health.jsonl, automation_actions.csv and both reviews. Frame numbers below are six-digit PNG basenames.

| Stage | Frames | Observed result |
| --- | --- | --- |
| Startup | 19–29 | First capture at 19 after window discovery attempts. READY persisted on 22–25. Return was followed by loading on 26–27. |
| Main menu | 31–38 | PLAY selected with OFFLINE visible. The first Return changed the prompts. The next Return opened the mode list with Exhibition selected. |
| Assignment | 39–48 | The participant moved from Watch Game to the away slot. Left moved the Ego cursor. Values stayed 87/88/70/88. Three slots showed Join. Ready exposed Next. |
| Settings | 49–52 | Stadium changed from Random to Sakura Hills. Day/Fair, three innings, DH on, automatic runner in the first extra inning, practice off. |
| Lineup and start | 53–58 | Play Ball, lineup confirmation, then a three-inning solo Exhibition loading screen. Telemetry enabled before confirming. |
| First appearance | 85, 95, 104, 113–118 | Javy Yatter led off for Nemesis against Moose pitcher Joeffrey Rockman. No swing command. BALL 1 at 95 mph, then OUT #1 at 93 mph. The next pitching line shows a strikeout. Individual pitch calls are incomplete. |
| Next batter | 121–126 | Jock Sports, order 2. The first pause request failed its visual check on a dark frame. No key sent. The error frame matched the one-out HUD. Reconnected the keyboard and rechecked the source before one Escape. |
| Pause | 127–130 | OFFLINE, top first, 0–0, one out and a 2–2 count. Resume selected, Substitute gray, Options, How to Play, End Game and Exit. No visible reassignment on this screen. Pause came during PA 2. A settled inter-PA boundary was not tested. |
| Cleanup | 130 and host log | Stopped telemetry, requested a normal window close, verified process exit and released the guard. The profile hashes matched the verified pre-launch backup. |

The generic batch metadata lists the planned Moose at Sirloins baseline, Motor Yard and Ego 50. The actual smoke match used **Nemesis at Moose** and the settings above. The live segment identifies the alternate fixture. Do not join this evidence to the planned lineup or target GUID. The dedicated [replay configuration](../experiments/automation/exhibition.json) describes the observed fixture.

The host logged 106 actions including status, wait, capture and experiment records. One action was blocked before dispatch. All 13 sent keyboard actions recorded release. No individual game receipt callback exists. Ordered screen changes support visible response. The evidence includes 72 visual snapshots and 188 host health samples, with no increase in the host OOM counter. There are no native PA identifiers, GUIDs or native PA completion events. The generic coverage report remains incomplete. An independent review in reviewed_observations.jsonl and reviewed_events.jsonl uses local ordinal PA labels. It records two starts, one completed appearance and one pause without changing the original logs. The strikeout and next batter are visual findings independently reviewed by Terra and the orchestrator.

## E29 · First unattended pass · 25 December 2026

**The single-command keyboard route reached a verified pause after the first out, with no agent or operator intervention.** Session `9b2630d9afc04fc4802ee3522f639eaf`, build 17068112, same SHA-256 as E15. 2880×1800 (16:10 templates), KDE, Steam logged off and SMB4 showing OFFLINE. Started with `python3 -m src.agent_smoke start`, which runs `src.bridge auto-smoke` detached from the agent.

| Stage | Frames | Observed result |
| --- | --- | --- |
| Menus | 55–79 | Pad-prompt main menu, then OFFLINE Exhibition, away assignment, Nemesis at Moose, Apple Field → Sakura Hills Day/Fair, three innings, DH on, lineup confirmation and loading. All 13 menu inputs were sent and released. |
| First PA | 107–118 | Yatter batting against Rhiannon Cannon (`yatter-right`). He struck out: the pitcher card later reads 0.1 IP and K. Next came the Up to Bat card for Jock Sports. |
| One out | 122 | Top of the 1st, 0–0 count, one out on the scoreboard (`nemesis-one-out`, 1.0). |
| Pause | 123–125 | BACK sent and released. The pause menu appeared on 124 and was confirmed on 125: RESUME, 0-1, 1 OUT, OFFLINE. |
| Cleanup | after 125 | Graceful close, process exit and finish verified. Saves matched the backup. |

Repeatability: E30, E31 and E32 also passed unattended, so E29–E32 are four consecutive passes. All four used the `yatter-right` layout. Limits: no live pass yet with the `yatter-left` (Rockman) layout. The run made no swings, used no virtual pad, read no native PA identifiers and transferred no control. The templates were taught on E22–E28 frames. E26 (a walk) shows the no-swing fixture can stop correctly without reaching one out. Keep player-lock work on hold until repeatability and the research gates in AGENTS.md are met.

## Reproduce and review

Follow [the guarded procedure](AUTOMATION.md). Reprocess an existing session without opening the game.

```sh
python3 -m src.bridge_report 814928571fe245dc817dfc6142a13a53
python3 -m src.smoke_review 814928571fe245dc817dfc6142a13a53
```

The second command reclassifies private frames using current templates. It associates each stage with logged captures, checks release on the pause action and requires an independent confirmation. Check frame 118 and the subsequent batter independently. The live observations and initial recognition failures remain intact. Some templates were learned from this run, so agreement on the same samples is calibration evidence only.

## E16 · Single-command replay and recovery

The operator started the guarded host with `--launch --smoke`. Session `040fda69ee6a4966bfec412e73afb327` used the same build. From startup through the first out, the route ran without agent inputs. The script reproduced the offline menu, team assignment, venue, settings and lineup. The pitcher changed to Sancha Silvio, moving switch hitter Yatter and the batting panel to the opposite side. The original wait for a Rockman-specific batting template timed out at 151 seconds elapsed. No automatic pause followed. **Unattended acceptance remains open.**

The live host saved 143 frames. Frame 104 shows the new pitcher. Frames 122 and 128 identify the first batter. Frame 147 displays OUT #1 at 86 mph. Frame 152 introduces Jock Sports. With the second batter visible, the agent reconnected the keyboard backend and ran one guarded wait, Escape and pause confirmation sequence. Frame 156 shows one out, a strikeout and five pitches. Frames 158–161 show a 0–0 count with one out and a 0–0 score. The pause persisted through a separate capture about 18 seconds later. No verified control transition. The host closed the game normally, finished the session and verified an unchanged save profile.

Reclassification now recognizes the left and right batting layouts and the second batter card without relying on the translucent background. The original action log only linked the last frame of each wait. The offline review lists the earlier Yatter matches separately. Future waits retain all their frame references. The replay still requires Jock Sports and a one-out scoreboard before attempting pause. A walk or different lineup requires review.

Use `python3 -m src.smoke_review 040fda69ee6a4966bfec412e73afb327` for the replay evidence. Only a fresh run that reaches pause without a recovery command can establish unattended success.
