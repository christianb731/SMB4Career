"""Turn independent observations into events. Never write to or infer input for SMB4."""
from collections import Counter
import math
from uuid import UUID

FIELDS = """inning half score balls strikes outs batting_team fielding_team batter_name batter_guid
pitcher_name pitcher_guid batting_order defense runners bench phase pitch_id pitch_outcome
pa_outcome substitution paused replay controller connected inputs control control_evidence
sim_time play camera animation focus source_ms note screenshot""".split()
REQUIRED = ("experiment", "match", "segment")
MARKS = {"match_started", "match_ended", "pa_started", "pa_completed", "pitch_released",
         "ball_in_play", "runner_advanced", "player_substituted"}
EDGES = {"paused": ("resumed","paused"), "replay": ("replay_ended","replay_started"),
         "connected": ("controller_disconnected","controller_connected")}
EVENTS = MARKS | {s for pair in EDGES.values() for s in pair} | {
    "batter_changed", "pitcher_changed", "control_changed", "half_changed", "invalid"}
KEYS = set(FIELDS) | set(REQUIRED) | {"simulation", "pa", "mark", "event_id", "error"}
BLANK = dict.fromkeys(FIELDS + ["simulation","pa"])
ROLES = ("batter_guid", "pitcher_guid", "runners", "defense", "bench")


def guid(value):
    key = UUID(str(value))
    if not key.int:
        raise ValueError("zero GUID")
    return str(key)


def valid_id(value):
    return isinstance(value, str) and bool(value.strip())


def validate_config(cfg):
    if cfg["mode"] != "offline_exhibition" or not cfg["experiments"]:
        raise ValueError("Only offline exhibition observations supported")
    if set(cfg["teams"]) != {"home", "away"} or len(set(cfg["teams"].values())) != 2:
        raise ValueError("Need two different teams")
    if type(cfg["sampling_hz"]) not in (int,float) or type(cfg["duration_s"]) not in (int,float):
        raise ValueError("Expected numeric sampling_hz and duration_s")
    if not 0 < cfg["sampling_hz"] <= 240 or not 0 < cfg["duration_s"] <= 86400:
        raise ValueError("Check sampling_hz and duration_s")
    if cfg["verbosity"] not in ("changes","all") or cfg["failure"] not in ("stop","continue"):
        raise ValueError("Invalid verbosity or failure policy")
    if type(cfg["screenshots"]) is not bool or not valid_id(cfg["boundary"]):
        raise ValueError("Invalid screenshot or boundary option")
    if cfg["target_guid"] is not None:
        cfg["target_guid"] = guid(cfg["target_guid"])
    modules = set(cfg["modules"])
    if not modules or modules - {"events","snapshots","identity"}:
        raise ValueError("Unsupported module")
    if not cfg["events"] or set(cfg["events"]) - EVENTS - {"*"}:
        raise ValueError("Unsupported event")
    if cfg["target_guid"] and "identity" not in modules:
        raise ValueError("Target requires identity module")
    ids = set()
    for exp in cfg["experiments"]:
        if not isinstance(exp.get("expected"),dict) or not valid_id(exp["id"]) or exp["id"] in ids or set(exp["assignment"]) != set(cfg["teams"]):
            raise ValueError("Invalid or duplicate experiment or assignment")
        ids.add(exp["id"])
        for name, count in exp["expected"].items():
            if ("events" not in modules or name not in EVENTS or type(count) != int or count < 1
                    or not ("*" in cfg["events"] or name in cfg["events"])):
                raise ValueError(f"Invalid or filtered assertion {name}")


def check(row):
    if not isinstance(row,dict) or set(row)-KEYS:
        raise ValueError("Expected observation object with known fields")
    if row.get("error"):
        raise ValueError(f"Source failure: {row['error']}")
    for k in REQUIRED:
        if not valid_id(row.get(k)):
            raise ValueError(f"Missing {k} label")
    for k in ("simulation","pa","pitch_id","event_id","controller","note","screenshot",
              "control_evidence","pa_outcome","batter_name","pitcher_name"):
        if row.get(k) is not None and not valid_id(row[k]):
            raise ValueError(f"Expected string for {k}")
    s = BLANK | row
    if s["half"] not in (None,"top","bottom"):
        raise ValueError("Invalid half")
    for k, low, high in (("inning",1,999),("balls",0,4),("strikes",0,3),("outs",0,3)):
        if s[k] is not None and (type(s[k]) != int or not low <= s[k] <= high):
            raise ValueError(f"Invalid {k}")
    if s["score"] is not None and (not isinstance(s["score"],list) or len(s["score"]) != 2
                                  or any(type(n) != int or n < 0 for n in s["score"])):
        raise ValueError("Expected [away,home] score")
    if s["batting_team"] is not None and s["batting_team"] == s["fielding_team"]:
        raise ValueError("Same team on both sides")
    for k in ("sim_time","source_ms"):
        if s[k] is not None and (type(s[k]) not in (int,float) or not math.isfinite(s[k]) or s[k]<0):
            raise ValueError(f"Invalid {k}")
    for k in EDGES:
        if s[k] is not None and type(s[k]) is not bool:
            raise ValueError(f"Invalid {k}")
    if s["connected"] is not None and not s["controller"]:
        raise ValueError("Missing controller ID")
    if s["control"] not in (None, "human", "cpu") or (s["control"] and not s["control_evidence"]):
        raise ValueError("Ownership needs human/cpu plus separate evidence, or null")
    for k in ("batter_guid","pitcher_guid"):
        if s[k] is not None:
            s[k] = guid(s[k])
    for k in ("batting_order","runners","defense","bench"):
        if s[k] is not None:
            if not isinstance(s[k],dict):
                raise ValueError(f"Use slot-to-GUID maps for {k}")
            s[k] = {slot:guid(v) if v is not None else None for slot,v in s[k].items()}
            values = [v for v in s[k].values() if v]
            if len(values) != len(set(values)):
                raise ValueError(f"Duplicate player in {k}")
    mark = s.get("mark")
    if mark is not None:
        if mark not in MARKS or s["replay"]:
            raise ValueError("Unexpected marker or live event during replay")
        if mark not in ("match_started","match_ended") and not s["pa"]:
            if mark not in ("runner_advanced","player_substituted") or not s["event_id"]:
                raise ValueError("Missing PA or standalone event ID")
        if mark == "pa_completed" and not s["pa_outcome"]:
            raise ValueError("Missing final ruling")
        if mark in ("pitch_released","ball_in_play") and not s["pitch_id"]:
            raise ValueError("Missing pitch_id")
        if mark in ("runner_advanced","player_substituted") and not s.get("event_id"):
            raise ValueError("Missing event_id")
    return s


def identify(s, target):
    if not target:
        return "unavailable"
    roles = [k.removesuffix("_guid") for k in ROLES[:2] if target == s[k]]
    for k in ROLES[2:]:
        roles.extend(f"{k}/{slot}" for slot,v in (s[k] or {}).items() if v == target)
    if not roles:
        return "unavailable"
    if len(roles) > 1 and not (len(roles)==2 and "pitcher" in roles and "defense/P" in roles):
        raise ValueError("Ambiguous simultaneous target roles")
    return "+".join(roles)


class Timeline:
    """Scope IDs to a continuous recording. Keep final rulings separate from current PA."""
    def __init__(self, cfg):
        validate_config(cfg)
        self.cfg = cfg
        self.counts = {e["id"]:Counter() for e in cfg["experiments"]}
        self.roles = Counter()
        self.prev = None
        self.scope = None
        self.closed = set()
        self.seen = {}
        self.open = {}
        self.latest_pa = {}
        self.last_sample = -math.inf
        self.last_recorded = None
        self.duplicates = 0
        self.warnings = []

    def observe(self, row, seconds):
        s = check(row)
        exp = s["experiment"]
        if exp not in self.counts:
            raise ValueError("Experiment outside batch")
        scope = tuple(s[k] for k in REQUIRED) + (s["simulation"],)
        if scope in self.closed and self.seen.get((scope,"match_ended",None,None)) == s:
            self.duplicates += 1
            return []
        if scope in self.closed:
            raise ValueError("Reused closed scope. Increment segment after a restart or resume.")
        old = self.prev if scope == self.scope else None
        mark = s.get("mark")
        pa = (*scope,s["pa"])
        identity = (s["batting_team"],s["batter_guid"])
        role = identify(s,self.cfg["target_guid"]) if "identity" in self.cfg["modules"] else None
        if mark:
            key = (scope,mark,s["pa"] if not mark.startswith("match_") else None,
                   s["pitch_id"] if mark in ("pitch_released","ball_in_play") else
                   s.get("event_id") if mark in ("runner_advanced","player_substituted") else None)
            if key in self.seen:
                if self.seen[key] != s:
                    raise ValueError(f"Conflicting repeat of {mark}")
                self.duplicates += 1
                return []
            if mark == "pa_completed" and pa in self.open:
                if any(a and b and a != b for a,b in zip(identity,self.open[pa])):
                    raise ValueError("Final ruling side or batter mismatch. Review substitution.")
            if (mark in ("pa_started","pitch_released","ball_in_play")
                    and (scope,"pa_completed",s["pa"],None) in self.seen):
                raise ValueError("PA ID already finalized")
        current = self.latest_pa.get(scope)
        late = bool(mark=="pa_completed" and current and current != s["pa"] and pa in self.open)
        events = []
        if old and not late:
            for field, pair in EDGES.items():
                if field=="connected" and old["controller"]!=s["controller"]:
                    continue
                if old[field] is not None and s[field] is not None and old[field]!=s[field]:
                    events.append(pair[int(s[field])])
            if not old["replay"] and not s["replay"]:
                for k,name in (("batter_guid","batter_changed"),("pitcher_guid","pitcher_changed"),
                               ("half","half_changed"),("control","control_changed")):
                    if old[k] is not None and s[k] is not None and old[k]!=s[k]:
                        events.append(name)
                for k in ("sim_time","inning"):
                    if old[k] is not None and s[k] is not None and old[k]>s[k]:
                        raise ValueError(f"{k} rewound. Start a fresh segment.")
                if s["score"] and old["score"] and any(a<b for a,b in zip(s["score"],old["score"])):
                    raise ValueError("Score decreased. Check rewind or correction.")
        if self.scope and self.scope != scope:
            self.closed.add(self.scope)
        self.scope = scope
        if mark:
            self.seen[key] = s
            events.append(mark)
            if mark == "pa_started":
                self.open[pa] = identity
            if mark == "pa_completed":
                if pa not in self.open:
                    self.warnings.append(f"{pa} missing start")
                self.open.pop(pa,None)
            if mark == "match_ended":
                self.closed.add(scope)
        if not late:
            self.prev = s
            if s["pa"] and not s["replay"]:
                self.latest_pa[scope] = s["pa"]
        if role and not s["replay"]:
            self.roles[role] += 1
        context = dict(state=s,target_role=role,late_ruling=late)
        out = []
        if "events" in self.cfg["modules"]:
            for event in events:
                if "*" in self.cfg["events"] or event in self.cfg["events"]:
                    self.counts[exp][event] += 1
                    out.append(dict(kind=event, **context))
        due = seconds-self.last_sample >= 1/self.cfg["sampling_hz"]
        if "snapshots" in self.cfg["modules"] and (not old or events or s["note"] or s["screenshot"]
                or (due and (self.cfg["verbosity"]=="all" or s!=self.last_recorded))):
            out.append(dict(kind="snapshot", **context))
            self.last_sample = seconds
            self.last_recorded = s
        return out

    def gaps(self):
        return self.warnings + [f"{key} missing ruling" for key in self.open] + [
            f"{e['id']} {k}: {self.counts[e['id']][k]} of {n}"
            for e in self.cfg["experiments"] for k,n in e["expected"].items()
            if self.counts[e["id"]][k] < n]
