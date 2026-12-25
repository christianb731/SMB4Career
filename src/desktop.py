"""Collect fresh operator confirmations for one guarded desktop batch."""
import json
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import uuid4

from . import preflight, runner

QUESTIONS = {
    "offline": "Is Steam offline and will you use only local Exhibition?",
    "clean_install_and_launch_options": "Have you verified a clean installation, mod manager state and launch options?",
    "game_closed": "Have you verified SMB4 is closed?",
    "no_other_worker": "Have you verified no other worker is testing this installation?",
}


def main(automation=None, *, unattended=False):
    try:
        if (not unattended and not sys.stdin.isatty()) or preflight.process_state() != "not_seen":
            raise ValueError("Use a desktop terminal with visible host processes and SMB4 closed.")
        environment = preflight.load(preflight.DEFAULT_ENV.with_name("environment.local.json"))
        batch = preflight.load(preflight.ROOT / "experiments/automation/exhibition.json"
                               if getattr(automation, "smoke", False) else preflight.PRIVATE / "batch.json")
        if unattended:
            from .unattended import check
            if not automation.smoke or not automation.autostart or automation.pad or automation.record_device is not None:
                raise ValueError("Unattended mode requires the keyboard smoke fixture")
            automation.offline_root = check(environment, preflight.inventory(environment))
            environment.pop("attestation", None)
            environment["automatic_smoke"] = True
        else:
            confirmations = {}
            for key, question in QUESTIONS.items():
                if input(f"{question} [yes/no] ").strip().lower() != "yes":
                    raise ValueError("Session confirmation declined.")
                confirmations[key] = True
            confirmations["checked_at_utc"] = preflight.now().isoformat()
            environment["attestation"] = confirmations
        folder = preflight.PRIVATE / "sessions" / uuid4().hex
        with NamedTemporaryFile(mode="w", dir=preflight.PRIVATE, suffix=".json") as temporary:
            json.dump(environment, temporary)
            temporary.flush()
            return runner.run(batch, folder, env=Path(temporary.name), automation=automation)
    except (EOFError, KeyboardInterrupt, OSError, ValueError) as error:
        print(f"Desktop session stopped ({error or type(error).__name__})", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
