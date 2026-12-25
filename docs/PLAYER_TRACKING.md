# Player tracking gate

**Stored identities reproduced. Live tracking unverified.** On the local build, immutable stock reads matched the league filename UUID to t_leagues.GUID in stored byte order. t_baseball_players.GUID joins the name view and the player’s team. t_lineups → t_starting_lineups selects the DH variant. t_batting_orders and t_defensive_positions join by startingLineupID. Rotation joins by lineupGUID. Reject missing, duplicate, cross-team or zero keys. A rotation candidate is separate from the eight stored defensive positions. The non-DH stock batting order has only eight stored slots per team on average in this league. Runtime completion of that order is unresolved.

Use the away leadoff GUID as the proposed target, never the slot itself. Distinguish the league instance, current GUID, historical originalGUID, save-local integer, team and actor lifetime. Local IDs and names have narrower scope. See [save evidence](SAVE_RESEARCH.md).

| Role | Required evidence for a live hit | Current gap |
|---|---|---|
| Batter | Active order and actual PA record agree on side and target at delivery | Card and visible name only until a compatible live source exists |
| Runner | Target on a specific occupied base or moving runner, including after contact and before the next pitch | No reliable live GUID source |
| Fielding | Current defensive slot joined to same-play fielder or receiver, independently checked against lineup | Static slots cannot follow a substitution |
| Pitcher | Active pitcher in this play, refresh after relief | Rotation does not prove current pitcher |
| Bench | Positive inactive listing for this GUID | A missing actor cannot establish bench status |

Validate across two appearances of the same player, a change of half, a substitution, replay, a second match and a new process. Include a same-name negative control and a non-target in the prior slot. Record incorrect hits, ambiguous observations, gaps and exact matches separately for every role. Check game state again on each side of an observation when a trusted feed permits it. Reject stale actors and unresolved substitutions. Keep the original lineup for attributing the prior play. A replay must never generate a second live ruling.

Require independent corroboration of the targeted batter and PA boundary through the intended test window with no unresolved mismatches before control transfer work. Repeat after interruption before trusting resumed state. Season persistence requires a later same-lineage check. The public [runtime report](https://github.com/smb-modding-community/smb4-mod-tools/blob/f0b1032d8acd432cc41e396be09568fbd382aef0/knowledge-base/gameplay_telemetry.md) is a procedure and a benchmark, not a locally available stream.
