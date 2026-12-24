"""Copy Steam screenshots by modification time for private, offline review."""
import argparse
from datetime import UTC, datetime
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile

from . import preflight as pf


def checked(path):
    if path.resolve() != path.absolute():
        raise ValueError("Symlink or traversal")
    return path


def utc(value):
    stamp = datetime.fromisoformat(value)
    if stamp.utcoffset() != UTC.utcoffset(None):
        raise ValueError("Expected UTC")
    return stamp


def screenshots(home):
    for root in (".local/share/Steam", ".steam/steam",
                 ".var/app/com.valvesoftware.Steam/.local/share/Steam"):
        if (home / root).is_symlink():
            continue
        users = checked(home / root / "userdata")
        if users.is_dir():
            for user in users.iterdir():
                if user.name.isdecimal():
                    folder = checked(user / "760/remote/1487210/screenshots")
                    if folder.is_dir():
                        yield from folder.iterdir()


def gather(session, private, home, now):
    if not re.fullmatch("[0-9a-f]{32}", session):
        raise ValueError("Invalid session ID")
    record = checked(private / "sessions" / session / "session.json")
    meta = json.loads(record.read_text())
    if (meta["session"] != session or meta["origin"] != "guarded_manual"
            or not all(meta["game"][key] for key in ("build_id", "sha256", "file_version"))):
        raise ValueError("Guard required")
    start = utc(meta["start"])
    end = utc(meta["end"]) if "end" in meta else now
    if not start <= end <= now:
        raise ValueError("Invalid interval")

    folder = checked(private / "review" / session)
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    index = checked(folder / "index.json")
    entries = {}
    if index.exists():
        for name in json.loads(index.read_text()):
            if not re.fullmatch(r"\d{8}T\d{6}\.\d{9}Z-[a-f0-9]{12}\.(jpg|png)", name):
                raise ValueError("Invalid index")
            digest = sha256(checked(folder / name).read_bytes()).hexdigest()
            if digest[:12] != name[-16:-4]:
                raise ValueError("Capture conflict")
            stamp = datetime.strptime(name[:22], "%Y%m%dT%H%M%S.%f").replace(tzinfo=UTC)
            entries[name] = dict(utc=stamp.isoformat(), sha256=digest)
    for source in screenshots(home):
        suffix = source.suffix.lower()
        if suffix not in (".jpg", ".png") or not checked(source).is_file():
            continue
        info = source.stat()
        seconds, nanos = divmod(info.st_mtime_ns, 10**9)
        stamp = datetime.fromtimestamp(seconds, UTC).replace(microsecond=nanos // 1000)
        if not start <= stamp <= end:
            continue
        data = source.read_bytes()
        if source.stat().st_ctime_ns != info.st_ctime_ns:
            raise ValueError("Capture changed during import")
        digest = sha256(data).hexdigest()
        name = stamp.strftime("%Y%m%dT%H%M%S") + f".{nanos:09}Z-{digest[:12]}{suffix}"
        target = checked(folder / name)
        if target.exists():
            if target.read_bytes() != data:
                raise ValueError("Capture conflict")
        else:
            with target.open("xb") as stream:
                stream.write(data)
        entries[name] = dict(utc=stamp.isoformat(), sha256=digest)
    with NamedTemporaryFile("w", dir=folder, delete=False) as stream:
        json.dump(entries, stream, indent=2, sort_keys=True)
    Path(stream.name).replace(index)
    return len(entries)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("session_id")
    args = parser.parse_args()
    try:
        count = gather(args.session_id, pf.PRIVATE, Path.home(), datetime.now(UTC))
    except (OSError, ValueError, TypeError, KeyError, OverflowError):
        parser.error("Check guarded session, capture paths and file integrity")
    print(f"{count} private captures indexed")


if __name__ == "__main__":
    main()
