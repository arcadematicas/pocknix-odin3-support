"""Calibracion guiada del mando desde el QAM.

El CLI pocknix-gamepad-calibration es un protocolo JSON por lineas (stdin/stdout) pensado
para que lo dirija una UI: `calibrate` emite POCKNIX:{...}; por stdin `save`/`discard` y
cualquier linea = latido. Si la UI se congela (3 s sin latido durante la captura) el CLI
aborta y restaura el mando.

Aqui se lanza via systemd-run (host aarch64) con tuberias: un hilo lee stdout, otro stderr,
otro late cada segundo. poll() devuelve el ultimo estado emitido.
"""
import json
import subprocess
import threading
import time

from .host import host
from .system import _clean_env

CALIB = "/usr/bin/pocknix-gamepad-calibration"
PREFIX = "POCKNIX:"
HEARTBEAT_S = 1.0

_lock = threading.Lock()
_session = None


def calib_status():
    proc = host([CALIB, "status", "--json"], timeout=15)
    if proc is None or proc.returncode != 0:
        detail = ((proc.stderr if proc else "") or "").strip()[-200:]
        return {"available": False, "driver": "", "saved": False, "running": False,
                "stale_intercept": False, "defaults_recorded": False,
                "error": detail or "no disponible"}
    try:
        data = json.loads(proc.stdout or "{}")
    except ValueError:
        data = {}
    if not isinstance(data, dict):
        data = {}
    for key, default in (("available", False), ("driver", ""), ("saved", False),
                         ("running", False), ("stale_intercept", False),
                         ("defaults_recorded", False)):
        data.setdefault(key, default)
    data["error"] = ""
    with _lock:
        live = _session is not None and not _session.finished
    if live:
        data["running"] = True
    return data


class _Session:
    def __init__(self):
        self.proc = subprocess.Popen(
            ["systemd-run", "--quiet", "--collect", "--wait", "--pipe", CALIB, "calibrate"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
            env=_clean_env(),
        )
        self.state = {}
        self.stderr = []
        self.finished = False
        self.returncode = None
        self._stop = threading.Event()
        self._write_lock = threading.Lock()
        threading.Thread(target=self._read_out, daemon=True).start()
        threading.Thread(target=self._read_err, daemon=True).start()
        threading.Thread(target=self._wait, daemon=True).start()
        threading.Thread(target=self._beat, daemon=True).start()

    def _read_out(self):
        try:
            for raw in self.proc.stdout:
                line = raw.strip()
                if not line.startswith(PREFIX):
                    continue
                try:
                    payload = json.loads(line[len(PREFIX):])
                except ValueError:
                    continue
                if isinstance(payload, dict):
                    self.state.update(payload)
        except (OSError, ValueError):
            pass
        finally:
            self._stop.set()

    def _read_err(self):
        try:
            for raw in self.proc.stderr:
                line = raw.strip()
                if line:
                    self.stderr.append(line)
                    if len(self.stderr) > 20:
                        del self.stderr[:-20]
        except (OSError, ValueError):
            pass

    def _wait(self):
        try:
            self.returncode = self.proc.wait()
        except (OSError, subprocess.SubprocessError):
            self.returncode = 1
        self.finished = True
        self._stop.set()

    def _send(self, text):
        with self._write_lock:
            if self.proc.poll() is not None:
                return False
            try:
                self.proc.stdin.write(text)
                self.proc.stdin.flush()
                return True
            except (OSError, ValueError):
                return False

    def _beat(self):
        while not self._stop.wait(HEARTBEAT_S):
            if not self._send("\n"):
                return

    def action(self, action):
        if action not in ("save", "discard"):
            raise ValueError("accion invalida")
        if self.finished or not self._send(action + "\n"):
            raise RuntimeError("la calibracion ya ha terminado")

    def snapshot(self):
        state = dict(self.state)
        state["running"] = not self.finished
        state["exit"] = self.returncode
        if self.returncode not in (None, 0) and not state.get("error"):
            tail = " ".join(self.stderr[-3:]).strip()
            state["error"] = tail or f"el proceso termino con codigo {self.returncode}"
        return state


def calib_start():
    global _session
    with _lock:
        if _session is not None and not _session.finished:
            raise RuntimeError("ya hay una calibracion en curso")
        try:
            _session = _Session()
        except (OSError, subprocess.SubprocessError) as error:
            raise RuntimeError(f"no se pudo lanzar la calibracion: {error}")
        session = _session
    time.sleep(0.3)
    return session.snapshot()


def calib_poll():
    with _lock:
        session = _session
    if session is None:
        return {"running": False, "phase": None, "exit": None}
    return session.snapshot()


def calib_action(action):
    with _lock:
        session = _session
    if session is None:
        raise RuntimeError("no hay calibracion en curso")
    session.action(action)
    return session.snapshot()


def calib_reset():
    proc = host([CALIB, "reset"], timeout=60)
    if proc is None or proc.returncode != 0:
        detail = ((proc.stderr if proc else "") or "").strip()[-200:]
        raise RuntimeError(f"No se pudo restablecer la calibracion: {detail or 'sin detalle'}")
    return calib_status()
