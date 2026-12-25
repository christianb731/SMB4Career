"""Opt-in playback of the first reviewed offline keyboard Exhibition."""
from .automation import validate_action


def wait(state, template=None, seconds=10):
    req = dict(op="wait", expect=state, timeout_s=seconds)
    if template:
        req["template"] = template
    return req


def press(state, template, button, destination, delay):
    req = dict(op="input", before=state, template=template, buttons=[button],
               expect=destination, hold_ms=120, delay_ms=delay, timeout_s=10)
    validate_action(req, nested=True)
    return req


def plan(cfg, folder):
    menu = [press(*step) for step in cfg["route"]]
    if not menu or menu[0]["template"] != "play-pad-prompts":
        raise ValueError("Missing initial offline menu check")
    for step in menu:
        if step["buttons"][0] not in {"A", "LEFT", "RIGHT"}:
            raise ValueError("Unreviewed menu button")
    # Wait for the first batter's HUD with no outs, the next batter's card AND
    # one out. The templates read layout, not player identity: the HUD side
    # follows batter handedness (a left-handed batter puts it on the left), and
    # a switch hitter changes side with the opposing pitcher. A walk,
    # substitution or missed identification requires review. Never send a
    # blind pause or a swing.
    play = [wait("loading", "nemesis-moose-load"),
            wait("batting", ["lhb-no-outs", "rhb-no-outs"], 60),
            wait("batting", "up-to-bat", 60),
            wait("batting", "nemesis-one-out", 20),
            press("batting", "nemesis-one-out", "BACK", "pause", 700),
            wait("pause", "resume-offline", 5)]
    labels = {"ea-ready", "blocked-online"}
    for step in menu + play:
        validate_action(step, nested=True)
        label = step["template"]
        labels.update(label if isinstance(label, list) else [label])
    for label in sorted(labels):
        path = folder / (label + ".json")
        if path.is_symlink() or not path.is_file():
            raise ValueError("Missing private smoke template " + label)
    return menu, play


def steps(menu, play):
    """The driver sends each result back before another request is generated."""
    first = yield wait("main_menu", seconds=60)
    if first["after"]["template"] == "play-offline":
        menu = menu[1:]  # Already using keyboard prompts.
    for step in menu + play:
        result = yield step
        if (step["template"] == "stadium-focus"
                and result["after"]["template"] == "apple-day"):
            # E19. A short Right can land one venue before Sakura Hills.
            # Recheck Apple before moving and still require Sakura before A.
            yield press("settings", "apple-day", "RIGHT", "settings", 900)
