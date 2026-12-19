#!/usr/bin/env python3
"""Vigilante de recomps con build Linux ARM en el catálogo de RecompLauncher.

Descarga https://recomplauncher.com/pc-catalog.json (el catálogo completo, que
incluye `files` concretos), clasifica las apps con `systems` Linux y separa:
  - arm64: nombre con aarch64/arm64/armv8 (no macos/android/.app.tar),
  - armhf: armhf/armv7/arm32/linux-arm (no sirve en nuestra Portal aarch64),
  - genericos: Linux sin token de arquitectura conocido,
  - sospechosos: token ARM en nombre macos/android/.app.tar o datos que se
    contradicen entre `files.linux` y la plantilla `assets.linux`.

El estado por defecto vive en ~/.local/share/watch-recomps/state.json y solo
se usa para avisar por Telegram de altas/cambios en ARM (o transición desde
genérica). La primera ejecución sin estado crea la línea base en silencio.
Con --dry-run no se guarda estado ni se envía nada.

Uso:
  check-recomps.py --dry-run                 # imprime, no guarda ni envía
  check-recomps.py --json                    # informe como JSON
  check-recomps.py --report informe.txt      # exporta el informe en texto
  check-recomps.py --all                     # añade el listado de genéricos
  check-recomps.py --notify                  # guarda estado y avisa si hay cambios
  check-recomps.py --notify --force          # avisa siempre (prueba)
  check-recomps.py --state DIR --env RUTA
"""

import argparse
import datetime
import json
import os
import pathlib
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

UA = "calvos-recomp-watch/1.0 (stdlib)"
CATALOG_URL = "https://recomplauncher.com/pc-catalog.json"
MAX_MSG = 3900
TIMEOUT = 45
INTENTOS = 3

RE_ARM64 = re.compile(r"aarch64|arm64|armv8", re.I)
RE_ARMHF = re.compile(r"armhf|armv7|arm32|linux-arm", re.I)
RE_BAD = re.compile(r"macos|darwin|android|\.apk|\.dmg|\.app\.tar", re.I)
RE_X86 = re.compile(
    r"(?<![a-z0-9])linux(?:32|64)?(?![a-z0-9])|x64|amd64|x86_64|i386|i686|x86",
    re.I,
)


def descargar_catalogo(url=CATALOG_URL, timeout=TIMEOUT, intentos=INTENTOS):
    """Descarga y valida el catálogo completo; falla sin devolver datos parciales."""
    ultimo = None
    for n in range(1, intentos + 1):
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": UA, "Accept": "application/json"}
            )
            with urllib.request.urlopen(req, timeout=timeout) as r:
                datos = json.loads(r.read().decode("utf-8"))
            if not isinstance(datos, dict) or not isinstance(datos.get("apps"), list):
                raise RuntimeError("catálogo sin apps[]")
            return datos
        except (urllib.error.URLError, OSError, ValueError, RuntimeError) as e:
            ultimo = e
            if n < intentos:
                time.sleep(1.5 * n)
    raise RuntimeError(
        "no se pudo descargar %s tras %d intentos: %s: %s"
        % (url, intentos, type(ultimo).__name__, ultimo)
    )


def es_linux(app):
    sistemas = app.get("systems") or []
    if isinstance(sistemas, str):
        sistemas = [sistemas]
    return any(str(s).lower() == "linux" for s in sistemas)


def asset_linux(app):
    """Devuelve (nombre concreto o plantilla, plantilla). Muestra el concreto si existe."""
    f = (app.get("files") or {}).get("linux")
    concreto = ""
    if isinstance(f, dict):
        concreto = str(f.get("name") or "")
    elif isinstance(f, str):
        concreto = f
    plantilla = (app.get("assets") or {}).get("linux") or ""
    if not isinstance(plantilla, str):
        plantilla = ""
    return (concreto or plantilla), plantilla


def clase_de_nombre(nombre):
    """Clase de un nombre de asset: arm64/armhf/x86/generico/sospechoso."""
    nombre = nombre or ""
    arm = bool(RE_ARM64.search(nombre))
    hf = bool(RE_ARMHF.search(nombre))
    malo = bool(RE_BAD.search(nombre))
    if (arm or hf) and malo:
        return "sospechoso"
    if arm:
        return "arm64"
    if hf:
        return "armhf"
    if malo and not RE_X86.search(nombre):
        return "sospechoso"
    if RE_X86.search(nombre):
        return "x86"
    return "generico"


def clasificar_app(app):
    nombre, plantilla = asset_linux(app)
    cls = clase_de_nombre(nombre)
    cls_tpl = clase_de_nombre(plantilla) if plantilla and plantilla != nombre else cls
    if "sospechoso" in (cls, cls_tpl):
        return "sospechosos", nombre, plantilla
    brazos = {"arm64", "armhf"}
    if cls in brazos or cls_tpl in brazos:
        return (cls if cls == cls_tpl else "sospechosos"), nombre, plantilla
    if "generico" in (cls, cls_tpl):
        return "genericos", nombre, plantilla
    return None, nombre, plantilla


def analizar(catalogo):
    apps = catalogo.get("apps") or []
    categorias = {
        "arm64": [],
        "armhf": [],
        "genericos": [],
        "sospechosos": [],
    }
    ignorados_x86 = 0
    for app in apps:
        if not es_linux(app):
            continue
        cat, nombre, plantilla = clasificar_app(app)
        if cat is None:
            ignorados_x86 += 1
            continue
        aid = str(app.get("id") or "")
        item = {
            "id": aid,
            "name": app.get("name") or app.get("game") or app.get("title") or aid,
            "game": app.get("game") or "",
            "repo": app.get("repo") or "",
            "tag": app.get("tag") or app.get("version") or "",
            "asset": nombre,
            "arch": cat if cat in ("arm64", "armhf") else "",
            "url": "https://recomplauncher.com/game/" + urllib.parse.quote(aid, safe=""),
        }
        if plantilla and plantilla != nombre:
            item["template"] = plantilla
        if cat == "sospechosos":
            item["arch"] = "?"
        categorias[cat].append(item)
    for items in categorias.values():
        items.sort(key=lambda x: (x["name"].lower(), x["id"]))
    return {
        "fuente": CATALOG_URL,
        "updated": catalogo.get("updated") or "",
        "total_apps": len(apps),
        "linux_apps": sum(es_linux(a) for a in apps),
        "ignorados_x86": ignorados_x86,
        "resumen": {k: len(v) for k, v in categorias.items()},
        **categorias,
    }


def indice_arm(info):
    salida = {}
    for cat in ("arm64", "armhf"):
        for it in info[cat]:
            salida[it["id"]] = {
                "name": it["name"],
                "repo": it["repo"],
                "tag": it["tag"],
                "asset": it["asset"],
                "arch": cat,
            }
    return salida


def estado_nuevo(info):
    return {
        "updated": info["updated"],
        "apps": indice_arm(info),
        "genericos": sorted(it["id"] for it in info["genericos"]),
    }


def cargar_estado(ruta):
    try:
        return json.loads(pathlib.Path(ruta).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None
    except Exception as e:
        print("Aviso: state.json ilegible (%s); se toma nueva línea base" % type(e).__name__, file=sys.stderr)
        return None


def guardar_estado(ruta, estado):
    ruta = pathlib.Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    tmp = ruta.with_name(ruta.name + ".tmp")
    tmp.write_text(json.dumps(estado, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(tmp, ruta)


def diff_estados(viejo, info):
    """Solo altas/cambios ARM y paso genérica -> ARM. Ignora ruido del catálogo."""
    if not isinstance(viejo, dict) or not isinstance(viejo.get("apps"), dict):
        return [], True
    antiguas = viejo.get("apps") or {}
    genericas = set(viejo.get("genericos") or [])
    nuevas = indice_arm(info)
    cambios = []
    for aid in sorted(set(nuevas) - set(antiguas)):
        it = nuevas[aid]
        if aid in genericas:
            cambios.append("🔁 %s pasó de genérica a ARM (%s): %s" % (aid, it["arch"], it["asset"]))
        else:
            cambios.append("🆕 %s nueva app ARM (%s): %s — %s" % (aid, it["arch"], it["name"], it["asset"]))
    for aid in sorted(set(nuevas) & set(antiguas)):
        a, b = antiguas[aid] or {}, nuevas[aid]
        cambios_txt = []
        if str(a.get("tag", "")) != str(b["tag"]):
            cambios_txt.append("tag %s → %s" % (a.get("tag", "?") or "?", b["tag"] or "?"))
        if str(a.get("asset", "")) != str(b["asset"]):
            cambios_txt.append("archivo %s → %s" % (a.get("asset", "?") or "?", b["asset"] or "?"))
        old_arch = a.get("arch") or "?"
        if old_arch != b["arch"]:
            cambios_txt.append("arquitectura %s → %s" % (old_arch, b["arch"]))
        if cambios_txt:
            cambios.append("♻️ %s (%s): %s" % (aid, b["name"], "; ".join(cambios_txt)))
    return cambios, False


def seccion(lineas, titulo, items):
    lineas.append("")
    lineas.append("%s (%d):" % (titulo, len(items)))
    if not items:
        lineas.append("  (ninguna)")
        return
    for it in items:
        extra = (" — %s" % it["game"]) if it.get("game") and it["game"] != it["name"] else ""
        lineas.append("  - [%s] %s%s | tag: %s" % (it["id"], it["name"], extra, it["tag"] or "?"))
        lineas.append("      repo: %s" % (it["repo"] or "?"))
        lineas.append("      asset: %s%s" % (it["asset"], ("  (plantilla: %s)" % it["template"]) if it.get("template") else ""))
        lineas.append("      URL: %s" % it["url"])


def texto_reporte(info, todo=False):
    r = info["resumen"]
    lineas = [
        "📱 Recomps Linux ARM — catálogo de RecompLauncher",
        "updated: %s | fuente: %s" % (info["updated"] or "?", info["fuente"]),
        "apps totales: %d | con Linux: %d | ARM64: %d | ARMHF: %d | genéricos: %d | sospechosos: %d | x86 ignorados: %d"
        % (
            info["total_apps"],
            info["linux_apps"],
            r["arm64"],
            r["armhf"],
            r["genericos"],
            r["sospechosos"],
            info["ignorados_x86"],
        ),
    ]
    seccion(lineas, "ARM64 — utilizables en aarch64", info["arm64"])
    seccion(lineas, "ARMHF — NO ejecutables en nuestra Portal aarch64", info["armhf"])
    seccion(lineas, "Sospechosos — revisar a mano", info["sospechosos"])
    if todo:
        seccion(lineas, "Genéricos — sin arquitectura declarada", info["genericos"])
    else:
        lineas.append("")
        lineas.append("Genéricos: %d (usa --all para listarlos)" % r["genericos"])
    lineas.append("")
    lineas.append("Nota: los AppImage pueden necesitar FUSE; los .flatpak no son ejecutables directos.")
    return "\n".join(lineas)


def cargar_telegram(ruta):
    token = os.environ.get("TG_TOKEN", "").strip()
    chat = os.environ.get("TG_CHAT", "").strip()
    p = pathlib.Path(ruta).expanduser()
    try:
        for linea in p.read_text(encoding="utf-8").splitlines():
            linea = linea.strip()
            if not linea or linea.startswith("#") or "=" not in linea:
                continue
            k, v = linea.split("=", 1)
            k, v = k.strip(), v.strip().strip('"').strip("'")
            if k == "TG_TOKEN" and not token:
                token = v
            elif k == "TG_CHAT" and not chat:
                chat = v
    except OSError:
        pass
    return token, chat


def notificar(texto, json_mode=False):
    """Estado del tool: stderr cuando --json, para no ensuciar el stdout."""
    print(texto, file=sys.stderr if json_mode else sys.stdout)


def enviar_telegram(token, chat, texto):
    chat_id = int(chat) if str(chat).lstrip("-").isdigit() else chat
    cuerpo = json.dumps(
        {"chat_id": chat_id, "text": texto, "disable_web_page_preview": True}
    ).encode("utf-8")
    req = urllib.request.Request(
        "https://api.telegram.org/bot" + token + "/sendMessage",
        data=cuerpo,
        headers={"Content-Type": "application/json", "User-Agent": UA},
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            res = json.load(r)
        ok = bool(res.get("ok"))
        print("Telegram: ok:%s" % ("true" if ok else "false"), file=sys.stderr)
        if not ok:
            print("Telegram: " + str(res.get("description", "respuesta inesperada")), file=sys.stderr)
        return ok
    except Exception as e:
        print("Telegram: ok:false (%s)" % type(e).__name__, file=sys.stderr)
        return False


def main():
    ap = argparse.ArgumentParser(
        description="Descubre recomps nuevos con build Linux ARM en RecompLauncher"
    )
    ap.add_argument("--notify", action="store_true", help="envía avisos a Telegram si hay cambios ARM")
    ap.add_argument("--dry-run", action="store_true", help="imprime, no guarda estado ni envía")
    ap.add_argument("--force", action="store_true", help="envía aunque no haya cambios")
    ap.add_argument("--json", action="store_true", help="imprime el informe como JSON")
    ap.add_argument("--report", metavar="RUTA", help="exporta el informe en texto a RUTA")
    ap.add_argument("--all", action="store_true", help="incluye el listado completo de genéricos")
    ap.add_argument("--state", metavar="DIR", help="directorio de state.json")
    ap.add_argument("--env", metavar="RUTA", help="telegram.env")
    args = ap.parse_args()

    state_dir = pathlib.Path(args.state).expanduser() if args.state else pathlib.Path.home() / ".local/share/watch-recomps"
    state_file = state_dir / "state.json"
    env_file = pathlib.Path(args.env).expanduser() if args.env else pathlib.Path.home() / "peanuts-watch/telegram.env"

    try:
        catalogo = descargar_catalogo()
    except Exception as e:
        print("Error: " + str(e), file=sys.stderr)
        print("Estado no modificado: %s" % state_file, file=sys.stderr)
        return 1

    info = analizar(catalogo)
    viejo = cargar_estado(state_file)
    cambios, baseline = diff_estados(viejo, info)

    texto = texto_reporte(info, args.all)
    if args.report:
        ruta = pathlib.Path(args.report).expanduser()
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(texto + "\n", encoding="utf-8")
        notificar("informe: %s" % ruta, args.json)

    if args.json:
        salida = dict(info)
        salida["cambios"] = cambios
        print(json.dumps(salida, ensure_ascii=False, indent=2))
    else:
        print(texto)

    if args.dry_run:
        notificar("MODO DRY-RUN: estado no guardado y nada enviado.", args.json)
        return 0

    try:
        guardar_estado(state_file, estado_nuevo(info))
    except OSError as e:
        print("Error: no se pudo guardar %s (%s)" % (state_file, e), file=sys.stderr)
        return 1
    notificar("estado: %s" % state_file, args.json)

    if not args.notify:
        notificar("Sin --notify: no se envía nada.", args.json)
        return 0
    if baseline:
        notificar("Primera ejecución: línea base guardada; no se envía aviso.", args.json)
        return 0
    if not cambios and not args.force:
        notificar("Sin cambios ARM: no se envía nada a Telegram.", args.json)
        return 0

    hoy = datetime.datetime.now(datetime.timezone.utc).strftime("%d/%m/%Y")
    msg = "📱 Recomps Linux ARM — %s\n\n" % hoy + "\n".join("- " + c for c in cambios)
    if len(msg) > MAX_MSG:
        msg = msg[: MAX_MSG - 40] + "\n…(recortado)"
    tg_token, tg_chat = cargar_telegram(env_file)
    if not tg_token or not tg_chat:
        print("Error: faltan TG_TOKEN/TG_CHAT en %s" % env_file, file=sys.stderr)
        return 2
    return 0 if enviar_telegram(tg_token, tg_chat, msg) else 1


if __name__ == "__main__":
    sys.exit(main())
