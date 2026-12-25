"""Offline JSONL analysis or guarded manual input. This program never drives a game."""
import argparse
from collections import Counter
from contextlib import closing, nullcontext
import csv
import json
import math
from pathlib import Path
import queue
import shutil
import sys
import threading
import time
import traceback
from uuid import uuid4

from . import preflight as pf
from .observer import Observer
from .telemetry import Timeline, REQUIRED, FIELDS


def live_lines(duration, interval):
    inbox = queue.Queue()
    def read():
        try:
            for line in sys.stdin:
                inbox.put(line)
        finally:
            inbox.put(None)
    threading.Thread(target=read, daemon=True).start()
    end = time.monotonic()+duration
    tick = time.monotonic()
    while time.monotonic() < end:
        if time.monotonic() >= tick:
            yield None
            tick = time.monotonic() + interval
        try:
            item = inbox.get(timeout=max(0,min(tick,end)-time.monotonic()))
        except queue.Empty:
            continue
        if item is None:
            return
        yield item
    raise TimeoutError("Observation window expired. End the game normally.")


def attachment(name, folder, i):
    source = pf.PRIVATE/"captures"/name
    if (source.name != name or source.suffix.lower() != ".png" or source.is_symlink()
            or not source.is_file() or source.stat().st_size>32_000_000):
        raise ValueError("Use a local game PNG filename under artifacts/private/captures/")
    with source.open("rb") as f:
        if f.read(8) != b"\x89PNG\r\n\x1a\n":
            raise ValueError("Bad PNG signature")
    target = folder/f"capture-{i}.png"
    shutil.copyfile(source,target)
    return target.name


def run(cfg, folder, source=None, env=pf.DEFAULT_ENV, automation=None):
    timeline = Timeline(cfg)
    live = source is None
    if automation is not None and not live:
        raise ValueError("Automation requires a guarded live session")
    session = folder.name
    folder.mkdir(mode=0o700, parents=True, exist_ok=False)
    clock = time.monotonic_ns
    start = clock()
    totals = Counter()
    errors = []
    metrics = Counter()
    origin = "guarded_manual" if live else "file_unverified"
    metadata = dict(session=session, origin=origin, config=cfg, start=pf.now().isoformat(),
                    game=None, capabilities=["manual_observations","jsonl"], automated_game_read=False)
    def save():
        (folder/"session.json").write_text(json.dumps(metadata,indent=2)+"\n")
    save()
    with (folder/"observations.jsonl").open("w",encoding="utf-8") as inputs, (folder/"events.jsonl").open("w",encoding="utf-8") as log, (
            folder/"events.csv").open("w",encoding="utf-8",newline="") as table:
        writer = csv.writer(table)
        columns = [*REQUIRED, "simulation","pa","event_id",*FIELDS]
        writer.writerow(["session","ns","line","event","target_role","reason",*columns])
        def emit(line, kind, **payload):
            record = dict(session=session, ns=clock()-start, line=line, kind=kind, **payload)
            print(json.dumps(record,allow_nan=False),file=log,flush=True)
            state = payload.get("state",{})
            writer.writerow([session,record["ns"],line,kind,payload.get("target_role"),
                             payload.get("reason"),*[json.dumps(state.get(k),ensure_ascii=False) for k in columns]])
            totals[kind] += 1
        def fail(i, exc, row=None):
            msg = f"line {i}: {type(exc).__name__}: {exc}"
            errors.append(msg)
            emit(i,"invalid",reason=msg,trace=traceback.format_exc(),
                 rejected=row if isinstance(row,dict) else None, last_observed=timeline.prev)
            timeline.prev = None
        try:
            smoke_root = getattr(automation, "offline_root", None)
            guard = pf.live_guard(env,cfg,smoke_root=smoke_root) if live else nullcontext({})
            with guard as report:
                if live:
                    observer = Observer(cfg)
                    metadata["capabilities"].append("linux_joystick_inventory")
                    if cfg["screenshots"]:
                        metadata["capabilities"].append("game_png_drop_folder")
                    metadata["game"] = {k:report[k] for k in ("build_id","sha256","file_version")}
                    save()
                    print("Guard held. Offline Exhibition only. Keep this terminal open through game exit.",flush=True)
                if automation is not None:
                    metadata["capabilities"].append("local_game_bridge")
                    save()
                    stream = closing(automation.stream(folder,report,cfg,timeline))
                elif live:
                    stream = nullcontext(live_lines(cfg["duration_s"],observer.interval))
                else:
                    stream = source.open(encoding="utf-8")
                with stream as rows:
                    for i,line in enumerate(rows,1):
                        tick = clock()
                        row = None
                        try:
                            if isinstance(line,dict) and automation is not None:
                                emit(i,"bridge",action=line)
                                continue
                            if line is None:
                                for event, detail in observer.poll():
                                    state = {k:(timeline.prev or {}).get(k) for k in columns}
                                    if event == "capture":
                                        detail["copy"] = attachment(detail["file"],folder,
                                                                    f"auto-{totals[event]}")
                                    emit(i,event, host=detail, last_observed=state)
                                metrics["polls"] = observer.samples
                                continue
                            row = json.loads(line, parse_constant=reject_number, parse_float=finite_float)
                            print(json.dumps(row), file=inputs, flush=True)
                            if isinstance(row,dict) and row.get("screenshot"):
                                if not cfg["screenshots"]:
                                    raise ValueError("Screenshots disabled")
                                row["screenshot"] = attachment(row["screenshot"],folder,i)
                            records = timeline.observe(row,(tick-start)/1e9)
                            for rec in records:
                                emit(i,**rec)
                            metrics["accepted"] += 1
                            if not records:
                                metrics["suppressed"] += 1
                        except (KeyError,ValueError,TypeError,OSError) as exc:
                            fail(i,exc,row)
                            if cfg["failure"] == "stop":
                                break
                        finally:
                            elapsed = clock()-tick
                            metrics["processing_ns"] += elapsed
                            metrics["max_ns"] = max(metrics["max_ns"],elapsed)
                    if live and observer.pending:
                        timeline.warnings.append("Unstable or incomplete PNG at shutdown")
        except (Exception,KeyboardInterrupt) as exc:
            fail(0,exc)
    gaps = timeline.gaps()
    if not metrics["accepted"]:
        gaps.append("No valid observations")
    metadata.update(end=pf.now().isoformat(), elapsed_ns=clock()-start, metrics=metrics,
                    events=totals, errors=errors, missing=gaps, duplicates=timeline.duplicates,
                    per_experiment=timeline.counts, target_observations=timeline.roles)
    save()
    status = "INVALID" if errors else "INCOMPLETE" if gaps else "COVERAGE MET"
    summary = [f"{session} | {origin} | {status}", "Coverage counts only. No control transition certified.",
               f"Target samples {dict(timeline.roles)}", f"Duplicates {timeline.duplicates}",
               *[f"{e} {dict(v)}" for e,v in timeline.counts.items()], *errors, *gaps]
    (folder/"summary.txt").write_text("\n".join(summary)+"\n")
    print(folder, *summary,sep="\n")
    return 2 if errors else int(bool(gaps))


def reject_number(value):
    raise ValueError(f"Nonfinite number {value}")


def finite_float(value):
    f = float(value)
    return f if math.isfinite(f) else reject_number(value)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config", type=Path, default=pf.ROOT/"config/diagnostics.json")
    p.add_argument("--env", type=Path, default=pf.DEFAULT_ENV)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--file",type=Path)
    group.add_argument("--live",action="store_true")
    args = p.parse_args()
    folder = pf.PRIVATE/"sessions"/uuid4().hex
    try:
        if args.file and (not args.file.is_file() or args.file.suffix != ".jsonl"):
            raise ValueError("Use a saved .jsonl file")
        return run(pf.load(args.config),folder,args.file,args.env)
    except Exception as exc:
        pf.log(dict(action="runner_failure", error=str(exc), trace=traceback.format_exc()))
        print(f"Runner initialization failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
