# Compatibility check • 2026-12-24

**Local metadata match, live testing blocked.** The Windows executable installed by Linux Steam matches the community version by build and version string. A Proton prefix and matching files cannot establish that any Windows runtime observer works here.

| Check | Observation | Confidence and limits |
|---|---|---|
| Steam installation | One manifest for app 1487210. Build 17068112, StateFlags 4. | High, direct read. Compare the [upstream fixture build](https://github.com/smb-modding-community/smb4-mod-tools/blob/f0b1032d8acd432cc41e396be09568fbd382aef0/tools/setup_lab.py). |
| Game image | Windows PE x64, FileVersion string 1.0.67709.0, 360362312 bytes. | High. The numeric fixed version field represents the third component as 2173 due to 16-bit truncation. Use the text field. See [community runtime notes](https://github.com/smb-modding-community/smb4-mod-tools/blob/f0b1032d8acd432cc41e396be09568fbd382aef0/knowledge-base/gameplay_telemetry.md). |
| SHA-256 | `d798e5584cc797746ed2657103f0bb8d2e263f7a2fe7fad3923ebe8a48bb6049` | High for the local baseline. No independent reference digest established. |
| Data | All seven upstream fixture hashes matched using the read-only baseline command. No unexpected top-level files or flagged D3D12 extensions. | High for these samples only. Modified assets elsewhere, Steam launch options and external software remain unchecked. |
| Host | openSUSE Tumbleweed x86_64, kernel 7.3.8-1-default, Python 3.13.18, Proton prefix marker 11.0-100. | High for observed environment. Actual compatibility tool selection at next launch unknown. |
| Input and display | Steam and Spectacle on PATH, X11 and Wayland variables set. No joystick entries detected, no /dev/input visible, no grim or xdotool on PATH. | High for local visibility. Connected devices, focus, screenshot capability and in-game mappings remain unverified. |
| Saves | One profile discovered. The backup command copied 47 files, compared SHA-256 across both readings of the source and the copy. Restore verified an independent staging tree. | High for byte stability during the checks. Roughly 95 MiB per private copy. Game closure and save semantics unverified. No active save writes. |
| Offline status | One Steam WantsOfflineMode value of 0 in local metadata. | Insufficient. A persisted preference cannot establish the current mode. |
| Process status | PID 1 is Codex inside a restricted process namespace. | Host game and worker status unknown. Run the guarded session in a desktop user terminal with normal host process visibility. |

## Reproduction

Run the steps in [PREFLIGHT.md](PREFLIGHT.md). Inventory and staged copy operations succeeded. The following command exited 2 with the observed SHA-256 and backup ID pinned in private configuration.

```sh
python3 -m src.preflight check --env config/environment.local.json
```

Preflight logged missing host visibility and missing current confirmations of offline play, clean install and launch options, closed game, and exclusive worker access. The example configuration also lacks a pinned hash and backup ID by design. The local audit log is `artifacts/private/preflight.jsonl`. No match, runtime telemetry or screenshot resulted from these checks.
