"""Acceso remoto (SSH): unica implementacion en pocknix-ssh (pocknix-tools).

Aqui solo se consulta/spawnea: on/off necesitan root y el plugin ya corre como root.
"""
from .host import host

SSH = "/usr/bin/pocknix-ssh"


def _kv(text):
    out = {}
    for line in (text or "").splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            out[key.strip()] = value.strip()
    return out


def ssh_status():
    proc = host([SSH, "status"], timeout=15)
    if proc is None or proc.returncode != 0:
        return {"available": False, "on": False, "active": False}
    data = _kv(proc.stdout)
    return {
        "available": True,
        "on": data.get("state") == "on",
        "active": data.get("active") == "active",
    }


def set_ssh(on):
    proc = host([SSH, "on" if on else "off"], timeout=60)
    if proc is None or proc.returncode != 0:
        detail = ((proc.stderr if proc else "") or "").strip()[-200:]
        raise RuntimeError(
            f"No se pudo {'encender' if on else 'apagar'} SSH: {detail or 'sin detalle'}"
        )
    return ssh_status()
