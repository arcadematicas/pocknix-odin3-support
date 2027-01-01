"""Giroscopio (Qualcomm SSC) — encendido y correccion de ejes, al estilo de Armada Control.

InputPlumber solo arranca el driver SSC si el servicio lleva INPUTPLUMBER_FASTRPC=1
(drop-in del BSP, 10-fastrpc.conf) y admite rotar los ejes del sensor con
INPUTPLUMBER_SSC_MOUNT_CORRECTION="a,b,c;d,e,f;g,h,i" (parche 0009: se compone delante
de la mount_matrix del yaml del dispositivo).

Este modulo guarda la eleccion en /etc/pocknix/gyro.conf y materializa un drop-in
propio (/etc/systemd/system/inputplumber.service.d/zz-pocknix-gyro.conf) que impone
las dos variables; despues recarga systemd y reinicia inputplumber. Si el reinicio
falla, se deja todo como estaba. Con el mando nativo (sin InputPlumber) quien lee
gyro.conf es pocknix-gamepad-motion, y es ese el que se reinicia.
"""
from pathlib import Path
import subprocess

CONF = Path("/etc/pocknix/gyro.conf")
DROPIN = Path("/etc/systemd/system/inputplumber.service.d/zz-pocknix-gyro.conf")
BASE_DROPIN = Path("/usr/lib/systemd/system/inputplumber.service.d/10-fastrpc.conf")
DEVICE_TREE = Path("/sys/firmware/devicetree/base")
KEYS = ("POCKNIX_GYRO", "POCKNIX_GYRO_CORRECTION")
# Mismas correcciones que Armada Control: invierten los ejes de Steam que dice el nombre.
ORIENTATIONS = {
    "default": None,
    "pitch-roll": "1,0,0;0,-1,0;0,0,-1",
    "pitch-yaw": "-1,0,0;0,-1,0;0,0,1",
    "roll-yaw": "-1,0,0;0,1,0;0,0,-1",
}


def _gyro_service() -> str:
    native = any(DEVICE_TREE.glob("soc@0/*/*/gamepad/native-gamepad"))
    return "pocknix-gamepad-motion" if native else "inputplumber"


def _supported() -> bool:
    return BASE_DROPIN.exists()


def _conf() -> dict:
    try:
        lines = CONF.read_bytes().decode("utf-8", "replace").split("\n")
    except OSError:
        lines = []
    values = {}
    for line in lines:
        for key in KEYS:
            if line.startswith(f"{key}="):
                values.setdefault(key, line[len(key) + 1:])
    return values


def gyro_status() -> dict:
    supported = _supported()
    conf = _conf()
    correction = conf.get("POCKNIX_GYRO_CORRECTION") or None
    orientation = next((k for k, v in ORIENTATIONS.items() if v == correction), "custom")
    return {
        "supported": supported,
        "enabled": supported and conf.get("POCKNIX_GYRO", "") in ("", "1"),
        "orientation": orientation,
    }


def _atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text)
    tmp.replace(path)


def _dropin_text(enabled: bool, correction) -> str:
    lines = [
        "# Generado por CalvOS Control (gyro.py) — no editar a mano.",
        "[Service]",
        f"Environment=INPUTPLUMBER_FASTRPC={1 if enabled else 0}",
    ]
    if correction:
        lines.append(f'Environment=INPUTPLUMBER_SSC_MOUNT_CORRECTION="{correction}"')
    return "\n".join(lines) + "\n"


def _run(cmd) -> None:
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    if proc.returncode != 0:
        raise RuntimeError((proc.stderr or proc.stdout or "command failed").strip())


def _write(**changes) -> dict:
    if not _supported():
        raise RuntimeError("este dispositivo no tiene giroscopio SSC")
    values = {**_conf(), **changes}
    enabled = values.get("POCKNIX_GYRO", "1") in ("", "1")
    correction = values.get("POCKNIX_GYRO_CORRECTION") or None

    previous_conf = CONF.read_bytes() if CONF.exists() else None
    previous_dropin = DROPIN.read_bytes() if DROPIN.exists() else None

    _atomic_write(CONF, "".join(f"{k}={values[k]}\n" for k in KEYS if values.get(k) is not None))
    _atomic_write(DROPIN, _dropin_text(enabled, correction))
    try:
        _run(["/usr/bin/systemctl", "daemon-reload"])
        _run(["/usr/bin/systemctl", "restart", _gyro_service()])
    except Exception:
        try:
            if previous_conf is None:
                CONF.unlink(missing_ok=True)
            else:
                CONF.write_bytes(previous_conf)
            if previous_dropin is None:
                DROPIN.unlink(missing_ok=True)
            else:
                DROPIN.write_bytes(previous_dropin)
            _run(["/usr/bin/systemctl", "daemon-reload"])
        except Exception:
            pass
        raise
    return gyro_status()


def set_gyro_enabled(enabled) -> dict:
    if not isinstance(enabled, bool):
        raise ValueError("invalid gyro enabled state")
    return _write(POCKNIX_GYRO=int(enabled))


def set_gyro_orientation(orientation) -> dict:
    if orientation not in ORIENTATIONS:
        raise ValueError("invalid gyro orientation")
    return _write(POCKNIX_GYRO_CORRECTION=ORIENTATIONS[orientation] or "")
