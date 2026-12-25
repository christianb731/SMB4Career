"""Linux/Steam preflight. No launching, game writes or active save restoration."""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import mmap
import os
from pathlib import Path
import platform
import re
import shutil
import struct
import sys
import uuid

APP = "1487210"
EXE = "supermegabaseball.exe"
ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT / "artifacts/private"
DEFAULT_ENV = ROOT / "config/environment.example.json"
REFERENCE = ("17068112", "1.0.67709.0")
LOCK = Path(f"/tmp/smb4-{os.getuid()}-{APP}.lock")
TOOLS = ("smb4-mod-tools", "smb4-league-import-tool", "smb-tools", "SMB4ModManager.exe")


def now():
    return datetime.now(timezone.utc)


def load(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Expected JSON object in {path.name}")
    return data


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def pe_info(path):
    # Read the string field. The numeric fixed field truncates build numbers >65535.
    with path.open("rb") as stream, mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as data:
        offset = struct.unpack_from("<I", data, 60)[0]
        if data[:2] != b"MZ" or data[offset:offset+6] != b"PE\0\0\x64\x86":
            raise ValueError("Not a Windows x64 PE")
        key = "VS_VERSION_INFO\0".encode("utf-16-le")
        start = data.find(key)
        if start < 6:
            return None
        length = struct.unpack_from("<H", data, start-6)[0]
        info = data[start:start+length-6].decode("utf-16-le", errors="replace")
        match = re.search(r"FileVersion\0+([0-9.]+)\0", info)
        return match.group(1) if match else None


def values(path, key):
    if not path.is_file():
        return []
    return re.findall(rf'^\s*"{key}"\s+"([^"]*)"', path.read_text(errors="replace"), re.I | re.M)


def libraries(env):
    home = Path.home()
    roots = {p.resolve() for p in (home/".local/share/Steam", home/".steam/steam",
                                   home/".var/app/com.valvesoftware.Steam/.local/share/Steam")}
    libraries = roots.copy()
    for root in roots:
        libraries.update(Path(s).resolve() for s in values(root/"steamapps/libraryfolders.vdf", "path"))
    if env.get("steam_library"):
        libraries = {Path(env["steam_library"]).expanduser().resolve()}
    return roots, sorted(p for p in libraries if (p/f"steamapps/appmanifest_{APP}.acf").is_file())


def process_state():
    proc = Path("/proc")
    for comm in proc.glob("[0-9]*/comm"):
        try:
            if comm.read_text(errors="replace").strip().lower().startswith(("supermegabase", "super mega base")):
                return "running"
        except FileNotFoundError:
            continue
        except PermissionError:
            return "unknown"
    if (proc/"1/comm").read_text().strip() not in {"systemd", "init"}:
        return "unknown"
    return "not_seen"


def proton_cache(path):
    """Recognize the observed Proton cache in both writing and finalized form."""
    if path.name not in {"vkd3d-proton.cache", "vkd3d-proton.cache.write"}:
        return False
    try:
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 16 * 1024 * 1024:
            return False
        with path.open("rb") as stream:
            return stream.read(4) == b"VKS\x04"
    except OSError:
        return False


def inventory(env):
    roots, candidates = libraries(env)
    commands = env.get("required_commands", ["steam"])
    if not isinstance(commands, list) or not all(isinstance(s, str) and s for s in commands):
        raise ValueError("required_commands must be a list of command names")
    paths = [ROOT, ROOT/"vendor", ROOT.parent, Path.home()/"Downloads", Path.home()/"Programs"]
    paths.extend(Path(p).expanduser() for p in env.get("tool_roots", []))
    prefs = [v for root in roots for v in values(root/"config/loginusers.vdf", "WantsOfflineMode")]
    result = {
        "platform": platform.system(), "kernel": platform.release(), "arch": platform.machine(),
        "python": platform.python_version(), "game_process": process_state(),
        "libraries": list(map(str, candidates)), "steam_offline_preferences": prefs,
        "display_env": {name: bool(os.getenv(name)) for name in ("WAYLAND_DISPLAY", "DISPLAY")},
        "input_directory": Path("/dev/input").is_dir(),
        "controllers": [p.read_text().strip() for p in Path("/sys/class/input").glob("js*/device/name")],
        "commands": {cmd: shutil.which(cmd) for cmd in sorted(set(commands + ["steam", "spectacle", "grim", "xdotool"]))},
        "community_candidates": [str(p/name) for p in paths for name in TOOLS if (p/name).exists()],
        "build_id": None, "file_version": None, "sha256": None, "save_dir": None, "errors": [],
    }
    errors = result["errors"]
    if len(candidates) != 1:
        errors.append(f"Expected one app {APP} manifest, found {len(candidates)}. Set steam_library.")
        return result
    apps = candidates[0]/"steamapps"
    manifest = apps/f"appmanifest_{APP}.acf"
    fields = {k: next(iter(values(manifest, k)), None) for k in ("appid", "installdir", "buildid", "StateFlags")}
    result.update(build_id=fields["buildid"], steam_state=fields["StateFlags"])
    folder = fields["installdir"]
    if fields["appid"] != APP or not folder or folder in (".", "..") or Path(folder).name != folder:
        errors.append("Invalid app ID or install directory in Steam manifest")
        return result
    if fields["StateFlags"] != "4":
        errors.append("Steam StateFlags differs from fully installed baseline (4)")
    game = apps/"common"/folder
    prefix = apps/"compatdata"/APP
    result["install_dir"] = str(game)
    result["prefix_version"] = (prefix/"version").read_text().strip() if (prefix/"version").is_file() else None
    if not result["prefix_version"]:
        errors.append("Proton prefix version unavailable")
    saves = prefix/"pfx/drive_c/users/steamuser/AppData/Local/Metalhead/Super Mega Baseball 4"
    profiles = [p.parent for p in saves.glob("*/master.sav")]
    if env.get("save_dir"):
        profiles = [Path(env["save_dir"]).expanduser().resolve()]
    if len(profiles) == 1 and (profiles[0]/"master.sav").is_file():
        result["save_dir"] = str(profiles[0])
    else:
        errors.append("Expected a unique save profile with master.sav. Check save_dir.")
    exe = game/EXE
    if not exe.is_file():
        errors.append(f"{EXE} missing")
        return result
    result["sha256"] = digest(exe)
    try:
        result["file_version"] = pe_info(exe)
    except (ValueError, struct.error) as exc:
        errors.append(f"PE version lookup failed ({exc})")
    result["reference_metadata_match"] = (result["build_id"], result["file_version"]) == REFERENCE
    result["unexpected_files"] = sorted(
        p.name for p in game.iterdir()
        if p.is_symlink() or (p.name.lower() not in {EXE, "steam_api64.dll", "game.cfg", "d3d12"}
                              and not proton_cache(p)))
    if (game/"D3D12").is_dir():
        for parent, dirs, files in os.walk(game/"D3D12", onerror=raise_error):
            for name in dirs + files:
                path = Path(parent)/name
                if name.lower().endswith((".dll", ".exe", ".orig", ".bak", ".mod", ".asi")) or path.is_symlink():
                    result["unexpected_files"].append(str(path.relative_to(game)))
    if not (game/"D3D12/assets").is_dir() or not (game/"steam_api64.dll").is_file():
        errors.append("Missing D3D12 assets or Steam API library")
    return result


def hashes(root):
    if root.is_symlink() or not (root/"master.sav").is_file():
        raise ValueError("Missing master.sav or linked root")
    files = {}
    for parent, dirs, names in os.walk(root, onerror=raise_error):
        for name in dirs + names:
            path = Path(parent)/name
            if path.is_symlink() or not (path.is_dir() or path.is_file()):
                raise ValueError("Refusing symlinks or special files in saves")
            if path.is_file():
                files[str(path.relative_to(root))] = digest(path)
    if "master.sav" not in files:
        raise ValueError("Profile incomplete")
    return files


def raise_error(exc):
    raise exc


def backup_dir(key):
    if not isinstance(key, str) or not re.fullmatch("[0-9a-f]{32}", key):
        raise ValueError("backup_id must identify a verified local snapshot")
    folder = PRIVATE/"backups"/key
    if folder.is_symlink():
        raise ValueError("Refusing linked backup")
    return folder


def verified(key):
    folder = backup_dir(key)
    manifest = load(folder/"manifest.json")
    if not manifest.get("files") or hashes(folder/"data") != manifest["files"]:
        raise ValueError("Backup manifest mismatch")
    return manifest["files"]


def backup(save_dir):
    source = Path(save_dir)
    if PRIVATE.resolve().is_relative_to(source.resolve()):
        raise ValueError("Save directory contains backup location")
    files = hashes(source)
    key = uuid.uuid4().hex
    folder = backup_dir(key)
    folder.mkdir(mode=0o700, parents=True)
    shutil.copytree(source, folder/"data", symlinks=True)
    if hashes(folder/"data") != files or hashes(source) != files:
        raise ValueError("Profile changed during backup. Snapshot incomplete.")
    (folder/"manifest.json").write_text(json.dumps({"utc": now().isoformat(), "files": files}))
    return {"backup_id": key, "files": len(files)}


def restore(key):
    files = verified(key)
    staging = PRIVATE/"restores"/uuid.uuid4().hex
    staging.mkdir(mode=0o700, parents=True)
    shutil.copytree(backup_dir(key)/"data", staging/"data", symlinks=True)
    if hashes(staging/"data") != files:
        raise ValueError("Staged restoration failed verification")
    return {"verified_staging": str(staging/"data"), "files": len(files)}


def blockers(env, experiment, report, *, automatic=False):
    errors = list(report["errors"])
    if experiment.get("mode") != "offline_exhibition" or not experiment.get("experiments"):
        errors.append("Load a nonempty offline_exhibition batch")
    if not report.get("reference_metadata_match"):
        errors.append("Unreviewed reference version")
    for key in ("build_id", "file_version", "sha256"):
        if not report[key] or report[key] != env.get("expected_"+key):
            errors.append(f"Missing or mismatched expected_{key}")
    for cmd in set(["steam", *env.get("required_commands", [])]):
        if not report["commands"][cmd]:
            errors.append(f"Missing command {cmd}")
    if sys.version_info < (3, 11) or report["platform"] != "Linux" or report["arch"] != "x86_64":
        errors.append("Requires Python 3.11+ and x86_64 Linux")
    if not any(report["display_env"].values()):
        errors.append("No desktop display variable")
    if report["game_process"] != "not_seen":
        errors.append("Game running or host process visibility unavailable")
    if report.get("unexpected_files"):
        errors.append("Unexpected installation entries. Review unexpected_files.")
    if not automatic:
        att = env.get("attestation", {})
        if not isinstance(att, dict):
            raise ValueError("Invalid attestation")
        for key in ("offline", "clean_install_and_launch_options", "game_closed", "no_other_worker"):
            if att.get(key) is not True:
                errors.append(f"Missing session confirmation of {key}")
        try:
            if not 0 <= (now() - datetime.fromisoformat(att.get("checked_at_utc"))).total_seconds() <= 900:
                raise ValueError
        except (TypeError, ValueError):
            errors.append("checked_at_utc must be timezone-aware and within the last 15 minutes")
    if report["save_dir"]:
        try:
            if verified(env.get("backup_id")) != hashes(Path(report["save_dir"])):
                errors.append("Save profile differs from snapshot. Create a fresh backup.")
        except (OSError, ValueError) as exc:
            errors.append(f"Backup check failed ({exc})")
    return errors


@contextmanager
def exclusive():
    # Linux advisory lock shared by all cooperating copies under the same uid.
    try:
        fd = os.open(LOCK, os.O_CREAT | os.O_NOFOLLOW | os.O_RDWR, 0o600)
    except OSError as exc:
        raise RuntimeError(f"Cannot open game-session lock ({exc})") from exc
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise RuntimeError("Another SMB4 testing worker holds the lock") from exc
        except OSError as exc:
            raise RuntimeError(f"Cannot acquire game-session lock ({exc})") from exc
        yield
    finally:
        os.close(fd)


def log(record):
    PRIVATE.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (PRIVATE/"preflight.jsonl").open("a", encoding="utf-8") as stream:
        print(json.dumps({"utc": now().isoformat(), **record}), file=stream, flush=True)


@contextmanager
def live_guard(environment_path: Path, experiment_config: dict, *, smoke_root=None):
    with exclusive():
        try:
            env = load(environment_path)
            report = inventory(env)
            if smoke_root is not None:
                from .unattended import check
                if not env.get("automatic_smoke") or check(env, report) != smoke_root:
                    raise ValueError("Automatic desktop checks changed")
                report["verification"] = "automatic_offline_keyboard"
            report["blockers"] = blockers(env, experiment_config, report, automatic=smoke_root is not None)
            log({"action": "check", "report": report, "experiment": experiment_config})
        except (ValueError, OSError, TypeError) as exc:
            raise RuntimeError(f"Preflight initialization failed ({exc})") from exc
        if report["blockers"]:
            raise RuntimeError(" | ".join(report["blockers"]))
        yield report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("inventory", "check", "backup", "restore"))
    parser.add_argument("--env", type=Path, default=DEFAULT_ENV)
    parser.add_argument("--config", type=Path, default=ROOT/"config/diagnostics.json")
    parser.add_argument("--backup-id")
    args = parser.parse_args()
    try:
        if args.action == "check":
            from .telemetry import validate_config
            experiment = load(args.config)
            validate_config(experiment)
            with live_guard(args.env, experiment) as report:
                print(json.dumps(report, indent=2))
            return 0
        with exclusive():
            env = load(args.env)
            if args.action == "restore":
                report = restore(args.backup_id or env.get("backup_id"))
            else:
                report = inventory(env)
                if args.action == "backup":
                    if report["errors"] or report["game_process"] == "running":
                        raise RuntimeError("Game detected or installation invalid. Inspect inventory.")
                    report = {**backup(report["save_dir"]), "process_check": report["game_process"]}
            log({"action": args.action, "report": report})
            print(json.dumps(report, indent=2))
            return 0
    except (RuntimeError, OSError, ValueError, TypeError, KeyError) as exc:
        failure = {"action": args.action, "error": str(exc)}
        try:
            log(failure)
        except OSError as error:
            failure["log_error"] = str(error)
        print(json.dumps(failure), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
