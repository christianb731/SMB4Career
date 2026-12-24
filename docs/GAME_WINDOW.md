# Offline SMB4 window checks

Use the bridge in a normal desktop terminal from the project root under the sole guarded offline session. The desktop probe runs with the game closed.

```sh
python3 -m src.bridge doctor
python3 -m unittest -v tests.test_game_window
```

The doctor’s `display.ready` indicates local KWin, a local X11 display, tools and Xlib access. Dependencies are Python 3.11+, libX11.so.6, wmctrl, xprop, xdpyinfo and ImageMagick import. A Wayland session needs an XWayland game window visible to KWin through EWMH. Native Wayland surfaces lack the required XID. A missing display, unknown compositor, unsupported property or denied X connection blocks this adapter. Run the host on the actual desktop.

## Identity and focus

The bridge takes the install directory from the authorized preflight. The adapter requires one matching host process owned by the current user, the game executable in its arguments, and either the install directory as its working directory or an exact Steam app ID match. It checks the unique managed client against its PID, expected title and normal window type. Dialogs, transient windows and duplicate clients block operations. The first valid observation pins process ID, start tick and XID for that instance. A changed window after startup requires operator review.

Status can report an unfocused client. Explicit activation asks KWin to focus that exact window and waits briefly for confirmation. Further operations require KWin’s active XID and X input focus to match the client itself. Child-only focus, application switches and unexpected modal windows can therefore interrupt a run. Focus sampling leaves gaps between checks. In-game prompts and overlays drawn into the game frame require visual review.

* Capture uses ImageMagick’s numeric window selector. It checks focus and geometry around capture and saves the returned PNG exclusively to a new private path. A black, occluded or stale rendered frame requires inspection. The adapter has no desktop capture fallback.
* The keyboard path targets Return, Escape, arrows and space at the verified client. A timed child rechecks identity and focus and uses XSendEvent with propagation disabled and a zero mask, addressing the window creator. See the [Xlib event specification](https://www.x.org/releases/X11R7.6/doc/libX11/specs/libX11/libX11.pdf#page=236). Wine or the game may ignore synthetic events. Check the resulting frame before continuing. After focus loss the same adapter instance may release each key it successfully pressed once, directly to the original XID after checking PID, start tick and window identity again. Identity changes or ambiguity block release. A timeout can leave delivery unknown. Stop and inspect the game before resuming.
* Close sends a window manager close request to the focused game client. Resolve any confirmation prompt manually and verify process exit before ending the guard.

The tests use fabricated process records, client listings, frames and a mock Xlib. Live title spelling, Proton PID visibility, XWayland focus, usable image content and key acceptance remain unverified. Keep captures and diagnostics private. Record rejected checks and unknown results in the session log.
