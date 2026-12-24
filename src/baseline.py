"""Read-only evidence from installed data. No account or process data is used as game state."""
import argparse
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
from contextlib import closing
from uuid import UUID

from . import preflight as pf


def roster(database, config):
    """Resolve stored lineup variants. Never imply that these are the active players."""
    settings = config["settings"]
    found = []
    for path in sorted(database.glob("league-????????-*.sqlite")):
        with closing(sqlite3.connect(path.as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
            db.execute("PRAGMA query_only=ON")
            leagues = db.execute("SELECT GUID FROM t_leagues WHERE name=?", (settings["league"],)).fetchall()
            if not leagues:
                continue
            if leagues != [(UUID(path.stem[7:]).bytes,)]:
                raise ValueError("Ambiguous league or filename/identity mismatch")
            players = {}
            for guid, team, first, last in db.execute("""
                SELECT p.GUID, p.teamGUID, v.firstName, v.lastName FROM t_baseball_players p
                LEFT JOIN v_baseball_player_info v ON p.GUID=v.baseballPlayerGUID"""):
                if not isinstance(guid,bytes) or len(guid) != 16 or not any(guid) or guid in players:
                    raise ValueError("Non-unique or malformed player key")
                players[guid] = team, " ".join((first,last)) if first and last else None
            result = {"schema": db.execute("PRAGMA user_version").fetchone()[0],
                      "players": len(players), "league_guid": str(UUID(bytes=leagues[0][0])),
                      "missing_names": sum(name is None for _,name in players.values()), "teams": {}}
            for side, name in config["teams"].items():
                rows = db.execute("""
                    SELECT t.GUID,l.GUID,s.startingLineupID FROM t_teams t
                    JOIN t_lineups l ON l.teamGUID=t.GUID
                    JOIN t_starting_lineups s ON s.lineupGUID=l.GUID
                    WHERE t.teamName=? AND s.usesDesignatedHitter=?""", (name, settings["dh"])).fetchall()
                if len(rows) != 1:
                    raise ValueError(f"Missing or ambiguous starting lineup for {side}")
                team, lineup, start = rows[0]
                slots = {}
                for role, sql, key in (
                    ("batting","SELECT battingOrder,baseballPlayerGUID FROM t_batting_orders WHERE startingLineupID=?",start),
                    ("defense","SELECT defensivePosition,baseballPlayerGUID FROM t_defensive_positions WHERE startingLineupID=?",start),
                    ("rotation","SELECT pitchingRotation,pitcherGUID FROM t_pitching_rotations WHERE lineupGUID=?",lineup)):
                    entries = {}
                    seen = set()
                    for slot, guid in db.execute(sql+" ORDER BY 1",(key,)):
                        if guid not in players or players[guid][0] != team or slot in entries or guid in seen:
                            raise ValueError(f"Ambiguous or unrostered {side} {role} slot {slot}")
                        seen.add(guid)
                        entries[slot] = {"guid": str(UUID(bytes=guid)), "name": players[guid][1]}
                    slots[role] = entries
                if (len(slots["batting"]) != 8 + int(settings["dh"]) or len(slots["defense"]) != 8
                        or settings["rotation_slot"] not in slots["rotation"]):
                    raise ValueError(f"Incomplete stock lineup for {side}")
                result["teams"][side] = slots
            found.append(result)
    if len(found) != 1:
        raise ValueError("Expected one matching stock league")
    return found[0]


def menu(game, tools, full):
    # Only use a trusted local checkout. No extraction to disk.
    os.environ["SMB4_GAME"] = str(game)
    sys.path.insert(0, str(tools.resolve()))
    import setup_lab
    from smb4 import localization, clusterwrite
    cache, checks = {}, {}
    for key, (source, asset, expected) in setup_lab.FILES.items():
        english = source == "@localization/localization.en-US.mt"
        if full or english:
            raw = setup_lab.extract(source, asset, cache)
            checks[key] = setup_lab.sha1(raw) == expected
            if english:
                strings, _ = localization.strings(clusterwrite.decode(raw))
    filters = {
        "pause_labels": r"^PauseMenu/[^/]+$",
        "co_op": r"/CooperativePlay",
        "disconnect": r"^ControllerDisconnected",
        "watch": r"SpectateAIGame|/WatchGame$",
        "pause_reassignment": r"reassign|swap ?(side|team|control)|switch ?(side|team|control)|change ?(side|team|control)|take ?(over|control)|player ?lock|watch ?game",
    }
    hits = {}
    for category, pattern in filters.items():
        matches = []
        for key, value in strings.items():
            if category == "pause_reassignment":
                if not key.startswith("PauseMenu/"):
                    continue
                key_text = key+" "+(value or "")
            else:
                key_text = key
            if re.search(pattern, key_text, re.I):
                matches.append(key)
                if (category in ("co_op", "watch") or key in (
                        "ControllerDisconnected/Message", "PauseMenu/ConfirmSimulate",
                        "PauseMenu/WidgetErrorHandler/Simulate/Long", "PauseMenu/ConfirmEndGame/Exhibition")):
                    print(key, value, file=sys.stderr)
        hits[category] = len(matches)
    return {"assets": checks, "strings": len(strings), "key_counts": hits}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--env", type=Path, default=pf.DEFAULT_ENV)
    parser.add_argument("--config", type=Path, default=pf.ROOT/"config/diagnostics.json")
    parser.add_argument("--tools", type=Path, help="Trusted smb4-mod-tools/tools folder")
    parser.add_argument("--full", action="store_true", help="Also compare the other six lab assets")
    parser.add_argument("--plan", action="store_true", help="Write a private B01 lineup card and target config")
    args = parser.parse_args()
    cfg = pf.load(args.config)
    info = pf.inventory(pf.load(args.env))
    if not info.get("reference_metadata_match"):
        raise SystemExit("Missing or incompatible game. Run preflight inventory.")
    game = Path(info["install_dir"])
    result = roster(game/"D3D12/assets/database/baseball", cfg)
    out = {k:v for k,v in result.items() if k not in ("teams","league_guid")}
    out["stored_slots"] = {s:{k:len(v) for k,v in roles.items()} for s,roles in result["teams"].items()}
    if args.tools:
        out.update(menu(game, args.tools, args.full))
    print(json.dumps(out, indent=2))
    if not all(out.get("assets", {}).values()):
        raise SystemExit("Lab mismatch. Investigate before testing.")
    if args.plan:
        pf.PRIVATE.mkdir(parents=True, exist_ok=True, mode=0o700)
        cfg["target_guid"] = cfg.get("target_guid") or result["teams"]["away"]["batting"][1]["guid"]
        for name, obj in (("stock.json",result), ("batch.json", cfg)):
            (pf.PRIVATE/name).write_text(json.dumps(obj, indent=2)+"\n")


if __name__ == "__main__":
    main()
