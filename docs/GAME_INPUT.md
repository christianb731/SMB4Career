# Offline input adapters

Use the guarded bridge from the normal desktop session. The adapters themselves have no window targeting, timeout or emergency stop. Only the sole authorized operator may use them, during approved offline actions. Keep recordings private. A device accepting a report provides no evidence about game focus, player assignment or transfer.

## Host requirements

The keyboard adapter calls the desktop bridge's X11 key emitter. Virtual output uses [python-evdev](https://python-evdev.readthedocs.io/en/latest/apidoc.html) when present. If that package is absent, the same gamepad mapping uses the installed [libevdev.so.2 uinput API](https://www.freedesktop.org/software/libevdev/doc/latest/group__uinput.html) through ctypes. Recording always requires python-evdev. Check the bridge interpreter without creating a device.

```sh
python3 -c 'from src.game_input import pad_backend; print(pad_backend())'
```

The bridge diagnostic field `pad_backend` reports `python-evdev`, `libevdev.so.2` or null if unavailable. Virtual output requires explicit `--pad`, writable /dev/uinput, dedicated session confirmation and session authorization. The library may also try to open the new event node. Recording requires read access to the one selected /dev/input/eventN node. Use existing user permissions. If unavailable, stop and report the missing prerequisite. Keep the bridge unprivileged.

## State format

Each send replaces the entire previous state. Omitted controls return to neutral. Buttons are a list of unique names. Axes are a dictionary of finite numbers. Opposite directions on the same D-pad axis are invalid.

| Controls | Linux virtual gamepad | Keyboard |
| --- | --- | --- |
| A, B, X, Y | South, east, north, west Linux button codes respectively | Return, Escape, space, unsupported |
| START, BACK | Start, select | Return, Escape |
| UP, DOWN, LEFT, RIGHT | Hat 0 | Arrow keys |
| LB, RB, LS, RS | Shoulder buttons and stick clicks | Unsupported |
| LX, LY, RX, RY | X, Y, RX, RY from −1 to 1, positive right and down | Unsupported |
| LT, RT | Z, RZ from 0 released to 1 pressed | Unsupported |

Keyboard aliases share one held key. The virtual controller identifies itself as **SMB4 Offline Research Pad** on the virtual bus. Its reports are system-wide. Check discovery and mapping separately in an authorized session. Steam Input, SDL and Proton may expose different layouts. See the [Linux gamepad specification](https://docs.kernel.org/input/gamepad.html).

Recording takes an explicit event number. Confirm the current physical pad's event number each session. The adapter rejects virtual-bus devices, its own name, missing south/east buttons or X/Y stick, and keys outside the gamepad and D-pad ranges. This excludes some controllers with extra media or auxiliary buttons. Sampling uses current key and axis queries without grabbing the device. It can miss short taps between samples. The device's declared axis limits determine normalization. Check resting positions and trigger mappings before relying on a recording.

## Offline regression

Run `python3 -m unittest -v tests.test_game_input tests.test_native_pad` for synthetic cases. They exercise validation, release, failed writes, device filtering, sampling and native capability setup with fake devices. No host input permissions or game session are required.

## Record and review a short trace

The host's `--record-device N` prompt authorizes a specific pad for explicit recording requests. During an authorized offline session, keep the game focused, begin at a recognized screen, and use a short request such as the following.

```sh
python3 -m src.bridge send '{"op":"record","seconds":3}'
```

The recording window lasts up to 30 seconds. The recorder checks the session guard before each sample, sleeps up to 20 ms between polls and captures the initial and final views plus intermediate views roughly once a second. Each synchronous capture pauses polling. Review `max_poll_gap_ms` for gaps. A focus or emergency failure interrupts the trace. The private file uses exclusive creation and mode 0600. A partial trace includes an error and omits the replay.

Review the JSON file locally. Each changed state has a relative `at_ms`, `duration_ms`, buttons and axes. Snapshots preserve state labels and capture references. The `replay` object is a draft sequence for manual review. Neutral frames represent waits. Holds over five seconds split into multiple steps. A step's `before` and `expect` come from the latest sampled screen at each boundary. Inputs between captures can span unobserved screen changes. Correct these labels using independent observations and resolve unknown states before running anything. The summary flags traces above 128 steps. Analog noise may require manual simplification. Review the bridge's total duration and size limits as well. Keep reviewed commands under artifacts/private/.

Run `python3 -m unittest -v tests.test_game_record` for synthetic timing, guard failure, file permissions, duration bounds and replay checks.
