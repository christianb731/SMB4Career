# Control ownership

**Best current explanation, medium confidence for outward behavior.** The game assigns participants to teams before play. Co-op schedules duties by role. Device engagement and actor selection can change independently. Static UI evidence and [public reports](NATIVE_EVIDENCE.md) cannot establish the implementation. No ownership memory, API or controller type was identified.

| Competing model | Test and distinguishing observation | Remaining alternative |
|---|---|---|
| Match or team fixed at start | Compare B01/B02 versus B03 and inspect both in-game menus for side/AI choice | No visible option could still conceal per-action checks |
| Team plus scheduled roles | B04 swaps the batting device with each completed PA and pitching device with each inning | A precomputed turn list produces the same pattern |
| Participant bound to device | B05 reconnect restores the same duty even if device changes | Human input rerouting proves nothing about CPU autonomy |
| Batter or actor owns control | Same player in two turns, after substitution, and as runner keeps same participant independently of slot | A nine-batter cycle should invert simple alternating duties unless reset |
| Phase/action assist | Compare hands-off human, human role with explicit input and CPU. Track responses by phase | Automated fielding or runners, takes and reaction animation can resemble CPU play |

Use identical categories in [B01–B05](../experiments/BASELINE.md). Within each compare one role and side at a time. First compare away B01 vs B03, then B02 vs B03 for opponent differences. Match Ego, count, outs, occupied bases, fatigue, substitutions and camera where possible. Record mismatches instead of pooling dissimilar samples.

Classify an indicator as persistent across phases, phase-limited, short-lived at a boundary, device-linked or team-linked. Repeat with sides reversed and hardware unchanged. Recheck with a different participant and the same team. A shifted reticle or vanished prompt is a correlation. Require native assignment evidence plus behavior. The existence of assist logic does not show that a human team has a dormant full CPU controller. Whether Watch uses identical state, who constructs the AI, whether a PA refreshes human/CPU choice, and whether input, AI and camera need reinitialization remain unanswered.
