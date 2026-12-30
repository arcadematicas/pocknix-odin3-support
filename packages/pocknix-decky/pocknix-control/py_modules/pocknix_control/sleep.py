"""Consumo por suspension: ultimos ciclos pre/post del hook de bateria.

No reimplementa el calculo: llama a pocknix-sleep-report (overlay) y trocea su tabla.
"""
from .host import host

REPORT = "/usr/local/bin/pocknix-sleep-report"


def sleep_report(cycles=3):
    try:
        limit = max(1, min(int(cycles), 10))
    except (TypeError, ValueError):
        limit = 3
    proc = host([REPORT, "-n", str(limit)], timeout=20)
    if proc is None or proc.returncode != 0:
        detail = ((proc.stderr if proc else "") or "").strip()[-200:]
        return {"available": False, "rows": [], "summary": "", "error": detail or "no se pudo leer el informe"}
    rows = []
    summary = ""
    for line in (proc.stdout or "").splitlines():
        if "->" in line and "%/h" in line:
            parts = line.split()
            try:
                rows.append({
                    "from": f"{parts[0]} {parts[1]}",
                    "to": f"{parts[2]} {parts[3]}",
                    "duration": parts[4],
                    "cap0": parts[5],
                    "cap1": parts[7],
                    "delta": parts[8],
                    "rate": parts[9],
                    "watts": parts[11],
                    "verdict": parts[12],
                })
            except IndexError:
                continue
        elif "Media:" in line:
            summary = line.strip()
    return {"available": True, "rows": rows, "summary": summary, "error": ""}
