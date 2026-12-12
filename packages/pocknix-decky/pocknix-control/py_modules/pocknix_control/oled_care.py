"""OLED Care — pixel refresher for the AYN Odin 3 OLED panel.

Runs /usr/local/bin/oled-refresher (a small SDL2 binary that paints
fullscreen 3x3px random-noise cells for a few seconds) to prevent
OLED image retention / burn-in, mirroring AYN OdinSettings' "Pixel
refresher".

The display discovery and privilege drop live in
/usr/local/bin/oled-refresher-run, shared with the automatic daemon. This
module only starts that helper and reads its state; it never guesses the
Wayland socket or runs SDL as root.
"""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

REFRESHER_BIN = Path("/usr/local/bin/oled-refresher")
RUNNER_BIN = Path("/usr/local/bin/oled-refresher-run")
# Estado que deja oled-care-daemon.py (en /run: tmpfs, se reinicia con el equipo).
# Es lo que permite decir en la pestana Lighting CUANDO fue el ultimo refresco y
# por que se salto el ultimo intento.
STATE_PATH = Path("/run/pocknix/oled-care.json")
DEFAULT_DURATION = 3  # seconds per pass
DEFAULT_PASSES = 3
CELL_PX = 3


def refresher_available() -> bool:
    return (
        REFRESHER_BIN.is_file()
        and os.access(REFRESHER_BIN, os.X_OK)
        and RUNNER_BIN.is_file()
        and os.access(RUNNER_BIN, os.X_OK)
    )


def refresher_running() -> bool:
    try:
        out = subprocess.run(
            ["pgrep", "-x", "oled-refresher"],
            capture_output=True, text=True, timeout=5,
        )
        return bool(out.stdout.strip())
    except (OSError, subprocess.SubprocessError):
        return False


def run_refresher(duration: int | None = None, passes: int | None = None) -> dict:
    """Launch the OLED pixel refresher (non-blocking)."""
    if not refresher_available():
        raise RuntimeError("oled-refresher is not installed on this image")
    if refresher_running():
        raise RuntimeError("An OLED refresh is already in progress")
    dur = max(1, int(duration or DEFAULT_DURATION))
    pas = max(1, int(passes or DEFAULT_PASSES))
    subprocess.Popen(
        [
            str(RUNNER_BIN),
            "--origin", "manual",
            "--duration", str(dur),
            "--passes", str(pas),
            "--cell-px", str(CELL_PX),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    return oled_care_status()


def oled_care_status() -> dict:
    try:
        estado = json.loads(STATE_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        estado = {}
    return {
        "available": refresher_available(),
        "running": refresher_running(),
        "defaultDuration": DEFAULT_DURATION,
        "defaultPasses": DEFAULT_PASSES,
        # Del daemon automatico (puede faltar si aun no ha arrancado)
        "daemonUp": bool(estado.get("started")),
        "lastRefresh": estado.get("lastRefresh"),
        "lastSkip": estado.get("lastSkip"),
        "lastError": estado.get("lastError"),
        "lastMode": estado.get("lastMode"),
        "lastOrigin": estado.get("lastOrigin"),
        "lastActivity": estado.get("lastActivity"),
        "count": estado.get("count", 0),
        "idleSeconds": estado.get("idleSeconds", 0),
    }
