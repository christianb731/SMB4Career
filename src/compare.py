"""Compare recorded PA evidence by assigned side, independent of asserted ownership."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import argparse


def compare(folders):
    rows = []
    for folder in folders:
        meta = json.loads((folder/"session.json").read_text())
        assignments = {e["id"]:e["assignment"] for e in meta["config"]["experiments"]}
        appearances = {}
        with (folder/"events.jsonl").open() as stream:
            for line in stream:
                rec = json.loads(line)
                s = rec.get("state")
                if not s or not s["pa"] or s["replay"] or rec["kind"]=="snapshot":
                    continue
                key = tuple(s[k] for k in ("experiment","match","segment","simulation","pa"))
                pa = appearances.setdefault(key,defaultdict(list))
                pa[rec["kind"]].append(s)
        counts = Counter()
        for key, events in appearances.items():
            starts, ends = events["pa_started"],events["pa_completed"]
            first = (starts or ends or next(v for v in events.values() if v))[0]
            side = {"top":"away","bottom":"home"}.get(first["half"])
            label = assignments[key[0]].get(side,"unknown")
            flags = []
            if len(starts)!=1 or len(ends)!=1:
                flags.append("incomplete")
            if not starts or not ends or not starts[0]["batter_guid"] or (
                    starts[0]["batter_guid"]!=ends[0]["batter_guid"]):
                flags.append("unconfirmed_identity")
            if not events["pitch_released"]:
                flags.append("no_release")
            if not first["control"]:
                flags.append("unknown_owner")
            if events["control_changed"]:
                flags.append("inspect_control_edge")
            counts[(key[0],side,label,first["control"],tuple(flags))]+=1
        rows.append({"session":meta["session"], "origin":meta["origin"],
                     "errors":len(meta["errors"]), "missing":meta["missing"],
                     "groups":[dict(experiment=e,side=side,planned=label,reported=owner,flags=flags,
                                    appearances=n) for (e,side,label,owner,flags),n in counts.items()]})
    return rows


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folders", nargs="+",type=Path)
    print(json.dumps(compare(p.parse_args().folders),indent=2))
