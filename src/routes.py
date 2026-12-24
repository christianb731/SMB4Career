"""Review captured frames, calibrate a build, and reproduce approved menu routes."""
import argparse
import json
from pathlib import Path
import re

from . import preflight as pf
from .automation import validate_action
from .bridge import client, read
from .game_vision import Vision, STATES


def review(session):
    if not re.fullmatch("[0-9a-f]{32}", session):
        raise ValueError("Expected a session ID")
    folder = pf.PRIVATE/"sessions"/session
    if folder.resolve()!=folder.absolute():
        raise ValueError("Invalid session path")
    meta = read(folder/"session.json",4*1024**2)
    if (meta["session"]!=session or "local_game_bridge" not in meta["capabilities"]
            or meta["origin"]!="guarded_manual" or not meta.get("game")):
        raise ValueError("Expected a guarded bridge session")
    digest = meta["game"]["sha256"]
    if not re.fullmatch("[a-f0-9]{64}",digest):
        raise ValueError("Invalid build fingerprint")
    return folder, Vision(pf.PRIVATE/"templates"/digest)


def image(folder, name):
    if not re.fullmatch(r"[0-9]{6}\.png",name):
        raise ValueError("Use a frame basename from this session")
    path = folder/"frames"/name
    if path.resolve()!=path.absolute() or not path.is_file():
        raise ValueError("Invalid capture location")
    return path


def reviewed_route(folder, vision, ids):
    """Reclassify both ends of selected actions, including first-time discovery."""
    actions = {}
    for line in (folder/"actions.jsonl").read_text().splitlines():
        row = json.loads(line)
        if row["kind"]=="result":
            actions[row["id"]]=row
    steps=[]
    for key in ids:
        row=actions[key]
        req=row["request"]
        if not row["ok"] or req["op"]!="input" or row["dispatch"]!="sent" or not row.get("released"):
            raise ValueError("Use only reviewed, released input actions")
        before=vision.classify(image(folder,row["before"]["png"]))
        after=vision.classify(image(folder,row["after"]["png"]))
        if before["state"]==after["state"] and before["template"]==after["template"]:
            raise ValueError("No distinguishable screen or selection change")
        if after["state"] in ("unknown","dialog"):
            raise ValueError("Unverified destination")
        steps.append(dict(req,before=before["state"],template=before["template"],expect=after["state"]))
        steps.append(dict(op="wait",expect=after["state"],template=after["template"]))
    route=dict(op="sequence",steps=steps)
    validate_action(route)
    return route


def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="op",required=True)
    for op in ("learn","inspect","draft"):
        s=sub.add_parser(op)
        s.add_argument("session")
        if op=="draft":
            s.add_argument("ids",nargs="+")
        else:
            s.add_argument("frame")
        if op=="learn":
            s.add_argument("state",choices=sorted(STATES-{"unknown"}))
            s.add_argument("label")
            s.add_argument("regions",type=json.loads)
    sub.add_parser("replay").add_argument("trace",type=Path)
    args=p.parse_args()
    if args.op=="replay":
        trace=read(args.trace,4*1024**2)
        if trace.get("complete") is not True or trace["replay"].get("op")!="sequence":
            p.error("Only complete reviewed recordings are eligible")
        validate_action(trace["replay"])
        result=client(trace["replay"])
        print(json.dumps(result,indent=2))
        return 0 if result["ok"] else 2
    folder,vision=review(args.session)
    if args.op=="draft":
        print(json.dumps(reviewed_route(folder,vision,args.ids),indent=2))
        return 0
    png=image(folder,args.frame)
    if args.op=="learn":
        vision.learn(png,args.state,args.regions,args.label)
    print(json.dumps(vision.classify(png),indent=2))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
