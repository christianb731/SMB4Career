# Dependencies and reproducibility

Reference game and platform are in [COMPATIBILITY](COMPATIBILITY.md). The core scripts use Python 3.11+ standard library on x86-64 Linux, including sqlite3, fcntl, mmap and hashlib. Tested here on 3.13.18. Installed Steam app 1487210, the Proton prefix, a verified profile snapshot, operator confirmations and normal host process visibility are required for the live gate. Console, PNG intake and Linux joystick inventory need no game plugin. Spectacle is present but desktop capture was not tested.

## Optional upstream reader

Use a trusted [SMB4 Mod Tools revision](https://github.com/smb-modding-community/smb4-mod-tools/tree/f0b1032d8acd432cc41e396be09568fbd382aef0) for the asset audit. On this machine the GitHub connector supplied a private, ignored subset because shell DNS could not reach GitHub. It contains LICENSE, NOTICE.md, tools/{smb4paths,setup_lab,mtarchive}.py and tools/smb4/{__init__,cluster,clusterinsert,clusterwrite,fixups,localization}.py. These imports work with the standard library. Treat --tools as a Python code trust boundary. Never point it at an unknown directory.

On a clean, network-enabled machine with an empty vendor location, use a checkout instead.

```sh
git clone https://github.com/smb-modding-community/smb4-mod-tools vendor/smb4-mod-tools
git -C vendor/smb4-mod-tools checkout --detach f0b1032d8acd432cc41e396be09568fbd382aef0
python3 -m src.baseline --tools vendor/smb4-mod-tools/tools --full --plan
```

The [full upstream suite](https://github.com/smb-modding-community/smb4-mod-tools/blob/f0b1032d8acd432cc41e396be09568fbd382aef0/tests/run.py) targets Python 3.13 with [NumPy ≥2, Pillow ≥10](https://github.com/smb-modding-community/smb4-mod-tools/blob/f0b1032d8acd432cc41e396be09568fbd382aef0/requirements.txt). On a separate compatible checkout, use isolated Python, SMB4_GAME for installation discovery and only disposable test data. Run `python -I tools/setup_lab.py` then `python -I tests/run.py` from there. Some tests can skip without fixtures or Windows tooling. This project directly compares in-memory payloads with setup_lab.FILES to avoid writing extracted game content. Upstream manager, Zig/Windows color add-on, audio tools and UI build are unnecessary.

[League Import Tool 3b600cd9 and SMB Tools 90d2c102](SAVE_RESEARCH.md) are optional references. Their .NET and Go/Node stacks are unnecessary for this investigation. No franchise applications were installed. There is no validated dependency for live game identity, GUIDs or ownership control. Revisit only if a compatible source appears.
