"""Generate a private offline evidence review for a guarded bridge session."""

import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import re
import stat
import sys
from tempfile import NamedTemporaryFile

from . import preflight as pf


def rows(folder, name, warnings):
    path = folder / name
    try:
        if not stat.S_ISREG(path.lstat().st_mode):
            raise ValueError("Unsafe session log")
    except FileNotFoundError:
        warnings.append(f"Missing {name}")
        return
    with path.open("rb") as stream:
        for number, line in enumerate(stream, 1):
            try:
                row = json.loads(line)
            except (ValueError, RecursionError):
                row = None
            if not isinstance(row, dict) or row.get("session") != folder.name:
                warnings.append(f"Invalid or incomplete {name} line {number}")
                continue
            yield row


def actions(folder, warnings):
    requests = {}
    results = {}
    for item in rows(folder, "actions.jsonl", warnings):
        kind = item.get("kind")
        if kind in ("rejected", "release_failed"):
            warnings.append(f"{kind} at {item.get('elapsed_ms')} ms: {item.get('error')}")
            continue
        key = item.get("id")
        if kind not in ("requested", "result") or not isinstance(key, str) or not key:
            warnings.append("Invalid action record")
            continue
        target = requests if kind == "requested" else results
        if key in target:
            warnings.append(f"Duplicate {kind} for {key}")
            continue
        target[key] = item

    for key in dict.fromkeys([*requests, *results]):
        start = requests.get(key, {})
        end = results.get(key, {})
        if not start or not end:
            warnings.append(f"{key} missing {'request' if not start else 'result'}")
        req = start.get("request", end.get("request", {}))
        if not isinstance(req, dict):
            warnings.append(f"Invalid request for {key}")
            req = {}
        if isinstance(req.get("steps"), list):
            completed = end.get("steps", [])
            if not isinstance(completed, list):
                completed = []
            for i, step in enumerate(req["steps"]):
                child = results.get(completed[i]) if i < len(completed) and isinstance(completed[i], str) else None
                if not child or child.get("parent") != key or child.get("request") != step:
                    warnings.append(f"{key} step {i+1} missing or inconsistent")
        yield action_row(folder, key, req, start, end, warnings)


def action_row(folder, key, req, start, end, warnings):
    row = dict(id=key, parent=start.get("parent", end.get("parent")), op=req.get("op"),
               request=json.dumps(req, sort_keys=True), requested_utc=start.get("utc"),
               result_utc=end.get("utc"), start_ms=start.get("elapsed_ms"),
               end_ms=end.get("elapsed_ms"), duration_ms=end.get("duration_ms"),
               ok=end.get("ok"), dispatch=end.get("dispatch", "unknown"),
               received=end.get("received"), responded=end.get("responded"),
               visual_transition=end.get("visual_transition"))
    for field in ("dispatch_interval_ms", "released", "expected", "expectation_met",
                  "frame_delta", "timeout", "recovery_attempts", "error", "release_error",
                  "capture_error"):
        row[field] = end.get(field)
    for field in ("before", "after", "error_frame"):
        frame = end.get(field)
        if not isinstance(frame, dict):
            frame = {}
        row[field + "_state"] = frame.get("state")
        row[field + "_utc"] = frame.get("utc")
        row[field + "_png"] = None
        name = frame.get("png")
        if isinstance(name, str) and re.fullmatch(r"[0-9]{6,}\.png", name):
            path = folder / "frames" / name
            if not path.parent.is_symlink() and not path.is_symlink() and path.is_file():
                row[field + "_png"] = "frames/" + name
        if frame and not row[field + "_png"]:
            warnings.append(f"{key} missing or invalid {field} PNG")
    return row


def cell(value):
    if value is None:
        return "unknown"
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def write_table(stream, records):
    fields = [
        "id", "parent", "op", "request", "requested_utc", "result_utc", "start_ms",
        "end_ms", "duration_ms", "ok", "dispatch", "received", "responded", "visual_transition",
        "dispatch_interval_ms", "released", "expected", "expectation_met", "frame_delta",
        "timeout", "recovery_attempts", "error", "release_error", "capture_error",
        "before_state", "before_utc", "before_png", "after_state", "after_utc", "after_png",
        "error_frame_state", "error_frame_utc", "error_frame_png",
    ]
    writer = csv.DictWriter(stream, fieldnames=fields)
    writer.writeheader()
    for row in records:
        writer.writerow({key: cell(value) for key, value in row.items()})


def health_summary(folder, warnings):
    if not (folder / "host_health.jsonl").exists():
        return ["Host memory samples unavailable."]
    samples = list(rows(folder, "host_health.jsonl", warnings))
    result = [f"Host memory samples collected: {len(samples)}."]
    for key, label, op in (
        ("MemAvailable_kB", "Minimum available RAM (KiB)", min),
        ("SwapFree_kB", "Minimum free swap (KiB)", min),
        ("memory_full_avg10", "Peak 10-second full memory pressure (%)", max),
        ("VmRSS_kB", "Peak sampled game RSS (KiB)", max),
        ("VmSwap_kB", "Peak sampled game swap (KiB)", max),
    ):
        values = [s[key] for s in samples if type(s.get(key)) in (int, float)]
        if values:
            result.append(f"- {label} | {op(values)}")
    kills = [s["oom_kill"] for s in samples if type(s.get("oom_kill")) is int]
    if len(kills) >= 2:
        delta = kills[-1] - kills[0]
        result.append(f"- System-wide OOM kill count change | {delta}. Victim identity unavailable.")
        if delta > 0:
            warnings.append("The host reported an OOM kill. Check system evidence before retrying.")
    return result


def report(session):
    if not re.fullmatch("[a-f0-9]{32}", session):
        raise ValueError("Invalid session ID")
    folder = pf.PRIVATE / "sessions" / session
    if folder.resolve(strict=True) != folder.absolute():
        raise ValueError("Unsafe session directory")
    path = folder / "session.json"
    if not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError("Invalid metadata file")
    meta = json.loads(path.read_text())
    if not isinstance(meta, dict) or meta.get("session") != session or meta.get("origin") != "guarded_manual":
        raise ValueError("Guarded session metadata required")
    warnings = []
    if not meta.get("game"):
        warnings.append("Guarded build metadata absent. Check for a blocked preflight.")
    if not meta.get("end"):
        warnings.append("Partial snapshot. Regenerate after the session ends.")
    warnings.extend(meta.get("errors", []))
    warnings.extend(meta.get("missing", []))
    records = list(actions(folder, warnings))
    counts = Counter()
    for event in rows(folder, "events.jsonl", warnings):
        kind = event.get("kind")
        if isinstance(kind, str):
            counts[kind] += 1
        if kind == "invalid":
            warnings.append(event.get("reason", "Invalid event"))
    if not records:
        warnings.append("No actions recorded")
    if not counts:
        warnings.append("No telemetry events recorded")

    def candidates(predicate):
        return ", ".join(row["id"] for row in records if predicate(row)) or "missing"

    health = health_summary(folder, warnings)
    lines = [
        f"# Private bridge review for {session}", "",
        "Acceptance pending manual review. Verify the ordered frames and timestamps against independent observations.",
        f"Build metadata: {json.dumps(meta.get('game'))}",
        f"Session interval: {meta.get('start')} to {meta.get('end', 'open or interrupted')}",
        f"Event counts: {dict(counts)}",
        f"Actions: {len(records)}, failed: {sum(r['ok'] is False for r in records)}, "
        f"timeouts: {sum(r['timeout'] is True for r in records)}, "
        f"recovery attempts: {sum(r['recovery_attempts'] == 1 for r in records)}", "",
        "## Host health", "", *health, "", "## Provisional acceptance checklist", "",
        "Each candidate needs independent review. Labels and event counts can reflect the same frame.",
        "- [ ] Confirm launch and the focused game window. Candidates: " +
        candidates(lambda r: r["dispatch"] == "steam_invoked"),
    ]
    for state, description in [
        ("main_menu", "Main menu"), ("exhibition_setup", "Offline Exhibition selection"),
        ("settings", "Exhibition settings"), ("loading", "Loading screen"),
        ("batting", "Batter at the plate"), ("pa_complete", "Real plate appearance completion and ruling"),
        ("pause", "Pause menu capture"),
    ]:
        ids = candidates(lambda r: r["after_state"] == state and r["after_png"])
        lines.append(f"- [ ] {description}. Frame candidates: {ids}")
    lines += [
        f"- [ ] Match the batter, result and next appearance or inning change to continuous evidence "
        f"and PA identifiers. Recorded pa_completed events: {counts['pa_completed']}.",
        "- [ ] Confirm game input receipt independently for each dispatch. Compare timestamps, "
        "focus, device and the visible response. Check for other input sources.",
        "- [ ] Verify release, bounded waits, recovery outcomes and normal game exit.",
        "", "## Gaps and failures", "",
        *[f"- {message}" for message in warnings or ["No recorded gaps"]],
        "", "## Actions", "",
        "Dispatch describes the sender. Receipt requires game evidence. Visual transition records "
        "a classifier change. Review automation_actions.csv for requests, timings and frame references.", "",
    ]
    for row in records:
        refs = " ".join(row[k] for k in ("before_png", "after_png", "error_frame_png") if row[k])
        lines.append(f"- {row['id']} {row['op']} at {cell(row['start_ms'])} ms, "
                     f"duration {cell(row['duration_ms'])} ms, dispatch {row['dispatch']}, "
                     f"receipt {cell(row['received'])}, visual transition {cell(row['visual_transition'])}. "
                     f"{refs} {row['error'] or ''}")
    with NamedTemporaryFile(mode="w", dir=folder, delete=False, newline="") as table:
        write_table(table, records)
    with NamedTemporaryFile(mode="w", dir=folder, delete=False) as review:
        review.write("\n".join(lines) + "\n")
    Path(table.name).replace(folder / "automation_actions.csv")
    Path(review.name).replace(folder / "automation_report.md")
    return folder


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("session")
    args = parser.parse_args()
    try:
        print(report(args.session))
        return 0
    except (OSError, ValueError, TypeError, RecursionError) as exc:
        print(f"Report unavailable: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
