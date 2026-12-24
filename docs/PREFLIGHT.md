# Linux Steam preflight

Run from the project root, using Python 3.11+ with standard library modules including SQLite. Work in a local desktop terminal with normal process visibility for the live check. The preflight utility never starts a game or writes the Steam profile.

## Discover and verify the host

```sh
python3 -m src.preflight inventory
python3 -m unittest -v tests.test_preflight
```

Inventory checks the usual Linux Steam and Flatpak roots, additional VDF library paths and app manifest 1487210. With several installations, set `steam_library` to the directory containing the chosen steamapps. The Proton path ends in `pfx/drive_c/users/steamuser/AppData/Local/Metalhead/Super Mega Baseball 4/<profile>`. Set `save_dir` to the active directory containing master.sav only when autodetection fails. Verify that this is the profile Steam will open. Paths accept ~. Multiple profiles require explicit selection.

The upstream [smb4paths helper](https://github.com/smb-modding-community/smb4-mod-tools/blob/f0b1032d8acd432cc41e396be09568fbd382aef0/tools/smb4paths.py) starts with Windows registry and LocalAppData and selects by recency. This Linux adapter handles Proton and refuses ambiguous selections. Inventory looks for community project names in the workspace, vendor, sibling projects, Downloads, Programs and optional `tool_roots` parent folders. A directory match can be a partial checkout. The adapter does not execute discovered files. Use only trusted tools for the [reference checks](COMPATIBILITY.md).

```sh
python3 -m src.baseline --tools vendor/smb4-mod-tools/tools --full --plan
```

This optional comparison requires the reviewed upstream sources. Check every mismatch before testing. Independently review mod manager state, Steam launch options and the installed game. Confirm no other worker is testing the installation. Do not launch a modded or unknown setup. Offline play must be verified by the operator, including confirming Steam is offline and selecting only local Exhibition. A configuration flag, missing network or saved login preference cannot prove this automatically. Stop on unexpected online prompts.

## Prepare the private profile backup

Close SMB4, let Steam finish writes and leave the profile idle. On a new host create the private configuration from the example only if absent.

```sh
test -e config/environment.local.json || cp config/environment.example.json config/environment.local.json
python3 -m src.preflight backup --env config/environment.local.json
```

Record the returned backup ID in `backup_id`. Pin `expected_sha256` to the independently reviewed local installation's observed value. Do not accept version changes by merely replacing a pin. Revalidate reference checks and reassess compatibility first. Only the local environment file stores these host values.

Backup copies the whole chosen directory under `artifacts/private/backups/<id>/data`. Every ordinary file is hashed before and after the copy and verified at destination. Symlinks and special files cause an error. A detected running game blocks backup. Restricted process visibility permits a read-only stability check and copy, recorded with status unknown. This checks byte stability only. Recheck the source against this snapshot with the game closed before live testing. A changed source requires another snapshot. Treat all copies, manifests and logs as private.

To recover a verified copy without touching active files, run the following command. The optional `--backup-id` selects another snapshot.

```sh
python3 -m src.preflight restore --env config/environment.local.json
```

Restore checks the backup against its manifest, copies it to a new unique `artifacts/private/restores/<id>/data` directory and checks the staged bytes again. It never installs files into the active profile or changes cloud registration. A failed verification leaves no usable recovery result. Keep active profile recovery separate from research.

## One-command desktop session on a prepared machine

With the game closed, verify Steam Offline Mode, launch options, mod state, exclusive access and game-only capture readiness. From a normal desktop terminal at the project root run `python3 -m src.desktop`. It uses the private local pins and generated batch, asks for four explicit confirmations, timestamps them in a temporary file and runs the same locked preflight. The temporary file is removed on normal exit or handled interruption. The saved environment file stays unchanged. If a check fails, stop and retain the error. Wait for **Guard held** before starting the game. Keep the terminal open through game exit, then press Ctrl+D. See the [session card](../experiments/BASELINE.md).

## Manual configuration alternative

1. Review the current inventory, expected build and digest, installation, backup and selected configuration. Inspect actual controller mapping in Steam. `js*` discovery may miss virtual or event-only devices. Test keyboard and mouse first if applicable. Defer multi-device experiments until the devices and participants are available.
2. With the game closed, set only verified items under `attestation` to JSON true in the private environment file. Set `checked_at_utc` to the current timezone-aware ISO timestamp from `date -u +%FT%TZ`. The 15-minute freshness check is a local safeguard. Clear these values after each session. The operator remains responsible for monitoring mode and assignments during play.
3. Run the check below. Resolve every blocker. Use the guarded observation command from the main README to hold the lock across actual testing. Start SMB4 manually from Steam only inside a successful guarded session.

```sh
python3 -m src.preflight check --env config/environment.local.json --config config/diagnostics.json
```

Inventory reports discovery errors as data. Check exits 2 on blockers. Private records go to `artifacts/private/preflight.jsonl`. Check and the recorder both validate the offline experiment configuration. Steam is required on PATH, plus any configured `required_commands`. Desktop variables and a prefix version are prerequisites. Manual evidence capture requires no additional command.

The standalone check releases the lock on exit. The live runner repeats checks and holds an advisory flock on a per-user, per-app file in /tmp until the guarded block exits. This coordinates cooperating processes on the same host sharing /tmp. Separate containers, different accounts and programs outside this protocol require explicit coordination. The process check examines visible command names using Linux procfs and treats an unfamiliar PID 1 as unknown. Command renaming or sandboxing can defeat detection, so the closed-game confirmation also matters. Never remove a held lock file. A crashed process releases its lock automatically.
