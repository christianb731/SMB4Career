"""Reclassify a guarded session's private offline smoke-test evidence."""
import argparse
import json
import re
from tempfile import NamedTemporaryFile

from . import routes
from .bridge_report import rows

STAGES = (
    "play-offline", "exhibition-offline", "watch-unassigned", "ready-nemesis-moose",
    "sakura-day", "yatter-play", "confirm-play-ball", "nemesis-moose-load",
    "yatter-batting", "jock-up-next", "nemesis-one-out", "resume-offline",
)


def _captures(folder, gaps, failures):
    references = {}
    requested = {}
    results = {}
    for row in rows(folder, "actions.jsonl", gaps):
        key = row.get("id")
        kind = row.get("kind")
        if kind == "release_failed" or row.get("release_error"):
            failures.append(f"{key} release failed")
        if row.get("capture_error"):
            gaps.append(f"{key} capture failed")
        if kind not in ("requested", "result") or not isinstance(key, str):
            continue
        if kind == "requested":
            requested[key] = row.get("request")
            continue
        req = row.get("request")
        if key in results or not isinstance(req, dict) or requested.get(key) != req:
            gaps.append(f"{key} unmatched or duplicate action")
            continue
        results[key] = row
        if req.get("op") == "wait":
            if not row.get("ok"):
                gaps.append(f"{key} wait failed: {row.get('error', 'unknown')}")
            for name in row.get("wait_frames", []):
                if isinstance(name, str) and re.fullmatch(r"[0-9]{6}\.png", name):
                    references.setdefault(name, []).append(dict(id=key, field="wait_frames"))
        if req.get("op") in ("input", "recover") and not _sent(row):
            failures.append(f"{key} {row.get('error', 'incomplete dispatch or release')}")
        for field in ("before", "after", "error_frame", "latest_frame"):
            capture = row.get(field)
            if capture is None:
                continue
            png = capture.get("png") if isinstance(capture, dict) else None
            if not isinstance(png, str) or not re.fullmatch(r"[0-9]{6}\.png", png):
                gaps.append(f"{key} invalid {field}")
                continue
            references.setdefault(png, []).append(dict(id=key, field=field))
    for key, req in requested.items():
        if key not in results:
            gaps.append(f"{key} missing result")
            if isinstance(req, dict) and req.get("op") in ("input", "recover"):
                failures.append(f"{key} missing input result")
    return references, results


def _sent(row):
    return (row.get("ok") is True and row.get("dispatch") == "sent"
            and row.get("released") is True and not row.get("release_error"))


def _pause(results, matches, lower):
    backs = []
    for key, row in results.items():
        req = row["request"]
        after = row.get("after")
        if not isinstance(after, dict) or not isinstance(after.get("png"), str):
            continue
        after = after["png"]
        if matches.get(after) != "resume-offline":
            continue
        if req.get("op") in ("capture", "wait") and row.get("ok") is True:
            for before, first, action in backs:
                if after > first:
                    return dict(action=action, before=before, after=first,
                                confirmation=after, confirmation_action=key)
        before = row.get("before")
        if not isinstance(before, dict) or not isinstance(before.get("png"), str):
            continue
        before = before["png"]
        if (req.get("op") in ("input", "recover") and req.get("buttons") == ["BACK"]
                and not req.get("axes") and _sent(row) and matches.get(before) == "nemesis-one-out"
                and lower < before < after):
            backs.append((before, after, key))
    return None


def report(session):
    folder, vision = routes.review(session)
    meta = json.loads((folder / "session.json").read_text())
    gaps, failures = [], []
    references, results = _captures(folder, gaps, failures)
    frames = folder / "frames"
    if frames.is_symlink():
        raise ValueError("Unsafe frame directory")
    names = sorted(p.name for p in frames.glob("*.png") if re.fullmatch(r"[0-9]{6}\.png", p.name))
    matches = {}
    unlinked = {}
    blocked = []
    unreferenced = 0
    previous = -1
    for name in names:
        index = int(name[:-4])
        if index > previous + 1:
            gaps.append(f"Missing frames {previous+1:06d} through {index-1:06d}")
        previous = index
        if name not in references:
            unreferenced += 1
        try:
            visual = vision.classify(routes.image(folder, name))
        except (OSError, ValueError):
            gaps.append(f"Invalid frame {name}")
            continue
        if visual.get("state") == "unknown" or visual.get("reason", "matched") != "matched":
            continue
        label = visual.get("template")
        if label == "blocked-online":
            blocked.append(name)
        if label in ("yatter-left", "yatter-right"):
            label = "yatter-batting"
        if label in STAGES and name in references:
            matches[name] = label
        elif label in STAGES:
            unlinked.setdefault(label, []).append(name)
    for name in sorted(references.keys() - set(names)):
        gaps.append(f"Missing capture {name}")
    if unreferenced:
        gaps.append(f"{unreferenced} frames without action references, including possible wait polls")
    ordered, missing = [], []
    lower = jock = ""
    for stage in STAGES:
        png = next((name for name, label in matches.items() if name > lower and label == stage), None)
        if png is None:
            missing.append(stage)
            continue
        ordered.append(dict(template=stage, png=png, captures=references[png]))
        if stage == "jock-up-next":
            jock = png
        lower = png
    pause = _pause(results, matches, jock)
    if pause:
        ordered = [item for item in ordered if item["template"] not in STAGES[-2:]]
        for stage, field in zip(STAGES[-2:], ("before", "after")):
            png = pause[field]
            ordered.append(dict(template=stage, png=png, captures=references[png]))
    data = dict(session=session, game=meta["game"], start=meta.get("start"), end=meta.get("end"),
                frames=len(names), ordered=ordered, missing=missing, blocked_online=blocked,
                pause=pause, input_failures=failures, capture_gaps=gaps, unlinked=unlinked)
    lines = ["# Offline smoke review", "", f"Session `{session}`", f"Build `{meta['game']['sha256']}`",
             f"Interval {data['start']} to {data['end']}", f"Frames reviewed {len(names)}", "",
             "## Ordered visual evidence", ""]
    for item in ordered:
        lines.append(f"- {item['template']} [{item['png']}](frames/{item['png']})")
    if unlinked:
        lines.extend(["", "## Unlinked visual matches excluded from ordered evidence", ""])
        for label, images in unlinked.items():
            lines.append(f"- {label} " + ", ".join(f"[{n}](frames/{n})" for n in images))
    lines.extend(["", "Missing or out of order: " + (", ".join(missing) or "none"), "",
                  "## BACK dispatch and second pause capture", ""])
    if pause:
        lines.append(f"Sent and released BACK `{pause['action']}`, confirmation `{pause['confirmation_action']}`.")
        for field in ("before", "after", "confirmation"):
            png = pause[field]
            lines.append(f"- {field} [{png}](frames/{png})")
    else:
        lines.append("Missing matched BACK transition or independent pause capture.")
    lines.extend(["", "## blocked-online", ""] + ([f"- [{p}](frames/{p})" for p in blocked] or ["None observed."]))
    for heading, issues in (("Input failures", failures), ("Capture gaps", gaps)):
        lines.extend(["", "## " + heading, ""] + (["- " + issue for issue in issues] or ["None recorded."]))
    lines.extend(["", "Visual matches and dispatch logs only. Plate appearance outcome and acceptance remain unverified."])
    for suffix, content in (("json", json.dumps(data, indent=2)), ("md", "\n".join(lines))):
        with NamedTemporaryFile(mode="w", dir=folder, delete=False) as output:
            output.write(content + "\n")
        (folder / output.name).replace(folder / ("smoke_review." + suffix))
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("session")
    args = parser.parse_args()
    try:
        data = report(args.session)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
