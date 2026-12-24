# Offline screen calibration

Use Python 3.11+ and ImageMagick 7 (`magick` on PATH). Run
`python3 -m unittest -v tests.test_game_vision` to reproduce the synthetic
checks. Four tests use tiny generated PNGs and skip when ImageMagick is
missing. Game recognition accuracy is unmeasured. The repository ships
zero calibrated templates.

## Prepare a private set

Use a fresh folder under `artifacts/private/` per game build, language,
capture framing, UI scale and aspect ratio. Use regular, opaque, game-only
PNG files. Keep templates private because they contain recoverable pixels.
Use an independently reviewed state and one unique label per example.
Labels accept 1–64 ASCII letters, digits, underscores and hyphens with an
alphanumeric first character. Existing files are protected from replacement.

From the project root, import the API and supply your reviewed sample,
state, boxes and label. Reserve a different frame for validation.

```python
from pathlib import Path
from src.game_vision import Vision, difference, STATES

vision = Vision(Path("artifacts/private/templates") / build_profile)
vision.learn(sample_png, state, boxes, label)
print(vision.classify(held_out_png))
print(difference(sample_png, held_out_png))
```

Choose a list of 1–16 boxes. Each box is a list of four fractions
`[x, y, width, height]` relative to the entire frame, measured from the
upper left. Divide horizontal measurements by frame width and vertical
measurements by frame height. Select stable, distinctive elements large
enough to survive resizing. Include a second cue where several screens
share one panel. Avoid animated backgrounds, transient highlights and
changing scores. Check every state against held-out examples, similar
menus, overlays, fades and unrelated screens. Record errors and unknowns
with build, capture source and experiment. Review false positives before
reusing a profile.

## Interpret a result

Each frame passes through ImageMagick once to obtain a 192 × 108 sRGB
thumbnail. Each template stores its regions and sampled pixels in one JSON
file. Reserve the directory exclusively for these files. A region's error
is mean absolute byte difference divided by 255. The worst region sets
the template error. Each state keeps its lowest error. A match requires
aspect ratio within 1%, error at most 0.035 and a lead of at least 0.025
over any competing state. A reviewed blocking dialog within the error threshold takes priority, even over a better menu match. These are provisional synthetic thresholds.

Read `state` first. Missing templates, invalid data, decoder failures,
poor matches and ambiguous results return `unknown`. Inspect `reason`
for details. Even an unknown result may have a high `score` (one minus
error) and a nearest `template`. A single trained state has no competing
state to challenge it. A shared background or an overlay outside the
boxes can cause a false match. Whole-frame `difference` ranges from 0
to 1 and raises on decoding failures. Small changes can disappear during
resizing. Screen similarity alone cannot establish player identity,
ownership, a completed appearance or a safe control boundary.
