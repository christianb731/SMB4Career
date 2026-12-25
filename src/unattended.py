"""Desktop checks for the operator-authorized, fixed keyboard Exhibition."""
import re

from . import preflight as pf


def offline(root):
    preferences = pf.values(root / "config/loginusers.vdf", "WantsOfflineMode")
    if preferences != ["1"]:
        raise RuntimeError("Need one Steam profile configured for Offline Mode")
    log = root / "logs/connection_log.txt"
    with log.open("rb") as stream:
        stream.seek(max(0, log.stat().st_size - 65536))
        lines = stream.read().decode(errors="replace").splitlines()
    state = next((line for line in reversed(lines) if re.match(
        r"^\[[^\]]+\] \[(?:Logging On|Logged On|Logging Off|Logged Off|Connecting|Connected|Disconnected),", line)), "")
    if "[Logged Off," not in state:
        raise RuntimeError("Latest Steam connection state must be Logged Off")


def check(environment, report):
    roots, _ = pf.libraries(environment)
    clients = [root for root in roots if (root / "config/loginusers.vdf").is_file()]
    if len(clients) != 1:
        raise RuntimeError("Need one identifiable Steam client")
    root = clients[0]
    offline(root)
    configs = list(root.glob("userdata/*/config/localconfig.vdf"))
    if len(configs) != 1:
        raise RuntimeError("Cannot verify a unique Steam launch profile")
    data = configs[0].read_text()
    blocks = []
    for match in re.finditer(r'"' + pf.APP + r'"\s*\{', data):
        depth = 1
        for token in re.finditer(r'"(?:\\.|[^"\\])*"|[{}]', data[match.end():]):
            depth += (token[0] == "{") - (token[0] == "}")
            if depth == 0:
                block = data[match.end():match.end()+token.start()]
                if '"LastPlayed"' in block:
                    blocks.append(block)
                break
        if depth:
            raise RuntimeError("Incomplete Steam configuration")
    if len(blocks) != 1 or any(re.search(r'"LaunchOptions"\s*"(?!")', block, re.I) for block in blocks):
        raise RuntimeError("Cannot verify clean SMB4 Steam launch options")
    if report["errors"] or report["unexpected_files"] or report["game_process"] != "not_seen":
        raise RuntimeError("Check installation inventory and close SMB4 before unattended launch")
    if report["sha256"] != environment["expected_sha256"] or not report["reference_metadata_match"]:
        raise RuntimeError("Unexpected game version or fingerprint")
    return root
