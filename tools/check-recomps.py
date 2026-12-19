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

El modo --deep consulta las releases de GitHub a través del proxy público de
RecompLauncher (api/gh.php), sin API de GitHub ni tokens personales, y detecta
assets ARM que el catálogo no muestra. GitLab/SourceForge/Forgejo se saltan.

Uso:
  check-recomps.py --dry-run                 # imprime, no guarda ni envía
  check-recomps.py --json                    # informe como JSON
  check-recomps.py --report informe.txt      # exporta el informe en texto
  check-recomps.py --all                     # añade el listado de genéricos
  check-recomps.py --notify                  # guarda estado y avisa si hay cambios
  check-recomps.py --notify --force          # avisa siempre (prueba)
  check-recomps.py --deep --dry-run           # releases GitHub vía proxy público
  check-recomps.py --deep --deep-scope all --limit 20 --json
  check-recomps.py --deep --repo Ken5998/fh2-recompiled-arm64 --dry-run
  check-recomps.py --deep --refresh-gh        # ignora caché de 6 h
  check-recomps.py --state DIR --env RUTA
"""

import argparse
import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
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
GH_PROXY = "https://recomplauncher.com/api/gh.php"
MAX_MSG = 3900
TIMEOUT = 45
INTENTOS = 3
GH_CACHE_TTL = 6 * 3600
GH_TIMEOUT = 25
GH_INTENTOS = 2
GH_MAX_WORKERS = 4
GH_MAX_RELEASES = 30
GH_CATEGORIAS = ("github_arm64", "github_arm64_sospechoso", "github_armhf")

RE_ARM64 = re.compile(r"aarch64|arm64|armv8", re.I)
RE_ARMHF = re.compile(r"armhf|armv7|arm32|linux-arm", re.I)
RE_BAD = re.compile(r"macos|darwin|android|\.apk|\.dmg|\.app\.tar", re.I)
RE_X86 = re.compile(
    r"(?<![a-z0-9])linux(?:32|64)?(?![a-z0-9])|x64|amd64|x86_64|i386|i686|x86",
    re.I,
)
RE_GH_LINUX = re.compile(r"linux|\.appimage|\.flatpak|\.deb|\.rpm|\.tar(?:\.[a-z0-9]+)*", re.I)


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


def normalizar_repo(valor):
    """Acepta owner/repo (o URL de GitHub); descarta otros forges."""
    r = str(valor or "").strip()
    if not r:
        return ""
    m = re.search(r"github\.com[:/]([^/]+/[^/#?]+)", r, re.I)
    if m:
        r = m.group(1)
    elif re.search(r"gitlab|sourceforge|forgejo|codeberg|bitbucket|gitea", r, re.I):
        return ""
    r = r.strip().strip("/")
    if r.lower().endswith(".git"):
        r = r[:-4]
    partes = r.split("/")
    if len(partes) != 2 or not all(partes):
        return ""
    if any(re.search(r"[^A-Za-z0-9_.-]", x) for x in partes):
        return ""
    return partes[0] + "/" + partes[1]


def repos_de_catalogo(catalogo, scope, repo_filtro="", limit=None):
    """Devuelve [(clave_minuscula, {"repo": display, "apps": [...]})]."""
    por_repo = {}
    for app in catalogo.get("apps") or []:
        if scope == "linux" and not es_linux(app):
            continue
        repo = normalizar_repo(app.get("repo"))
        if not repo:
            continue
        clave = repo.lower()
        d = por_repo.setdefault(clave, {"repo": repo, "apps": []})
        d["apps"].append({
            "id": str(app.get("id") or ""),
            "name": app.get("name") or app.get("game") or "",
            "game": app.get("game") or "",
        })
    filtro = normalizar_repo(repo_filtro) if repo_filtro else ""
    if filtro:
        clave = filtro.lower()
        salida = [(clave, por_repo.get(clave, {"repo": filtro, "apps": []}))]
    else:
        salida = [(k, por_repo[k]) for k in sorted(por_repo)]
    if limit is not None:
        salida = salida[: max(0, limit)]
    return salida


def ruta_cache_gh(cache_dir, repo):
    owner, nombre = repo.split("/", 1)
    seguro = lambda x: re.sub(r"[^A-Za-z0-9_.-]", "_", x)
    return pathlib.Path(cache_dir) / (seguro(owner) + "__" + seguro(nombre) + ".json")


def consultar_gh(repo, cache_dir, refresh=False):
    """Releases del proxy público. Nunca lanza: devuelve error por repo."""
    cache = ruta_cache_gh(cache_dir, repo)
    if not refresh and cache.exists():
        try:
            if time.time() - cache.stat().st_mtime < GH_CACHE_TTL:
                datos = json.loads(cache.read_text(encoding="utf-8"))
                if isinstance(datos, list):
                    return {"releases": datos, "desde_cache": True, "cache_vieja": False, "error": ""}
        except Exception:
            pass
    url = GH_PROXY + "?repo=" + urllib.parse.quote(repo, safe="/")
    ultimo = None
    for n in range(1, GH_INTENTOS + 1):
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": UA, "Accept": "application/json"}
            )
            with urllib.request.urlopen(req, timeout=GH_TIMEOUT) as r:
                datos = json.loads(r.read().decode("utf-8"))
            if not isinstance(datos, list):
                raise RuntimeError("respuesta inesperada del proxy GH")
            try:
                cache.parent.mkdir(parents=True, exist_ok=True)
                tmp = cache.with_name(cache.name + ".tmp")
                tmp.write_text(json.dumps(datos, ensure_ascii=False) + "\n", encoding="utf-8")
                os.replace(tmp, cache)
            except OSError:
                pass  # la caché es best-effort
            return {"releases": datos, "desde_cache": False, "cache_vieja": False, "error": ""}
        except Exception as e:
            ultimo = e
            if n < GH_INTENTOS:
                time.sleep(0.8 * n)
    if cache.exists():
        try:
            datos = json.loads(cache.read_text(encoding="utf-8"))
            if isinstance(datos, list):
                return {"releases": datos, "desde_cache": True, "cache_vieja": True, "error": ""}
        except Exception:
            pass
    return {
        "releases": [],
        "desde_cache": False,
        "cache_vieja": False,
        "error": "%s: %s" % (type(ultimo).__name__, ultimo),
    }


def fecha_release(rel):
    for k in ("published_at", "created_at", "updated_at"):
        v = rel.get(k)
        if v:
            return str(v)
    return ""


def clase_asset_gh(nombre):
    """Clase de un asset de release: arm64, arm64_sospechoso o armhf."""
    n = nombre or ""
    arm = bool(RE_ARM64.search(n))
    hf = bool(RE_ARMHF.search(n))
    malo = bool(RE_BAD.search(n))
    linux = bool(RE_GH_LINUX.search(n))
    if arm and malo:
        return "github_arm64_sospechoso"
    if hf and malo:
        return None
    if arm:
        return "github_arm64" if linux else "github_arm64_sospechoso"
    if hf:
        return "github_armhf"
    return None


def prioridad_asset_gh(nombre):
    n = (nombre or "").lower()
    pts = 0
    if "linux" in n:
        pts += 20
    if ".appimage" in n:
        pts += 8
    if ".tar" in n:
        pts += 6
    if ".deb" in n or ".rpm" in n or ".flatpak" in n:
        pts += 5
    if ".zip" in n:
        pts += 1
    return (-pts, n)


def analizar_deep(catalogo, info, scope, limit, refresh, repo_filtro, cache_dir):
    repos = repos_de_catalogo(catalogo, scope, repo_filtro, limit)
    cache_dir = pathlib.Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    resultados = {}
    errores = []
    if repos:
        with ThreadPoolExecutor(max_workers=GH_MAX_WORKERS) as ex:
            futuras = {
                ex.submit(consultar_gh, datos["repo"], cache_dir, refresh): clave
                for clave, datos in repos
            }
            for fut in as_completed(futuras):
                clave = futuras[fut]
                try:
                    resultados[clave] = fut.result()
                except Exception as e:
                    resultados[clave] = {"releases": [], "desde_cache": False, "cache_vieja": False, "error": type(e).__name__}
                    errores.append("%s: %s" % (clave, type(e).__name__))

    catalog_arm = set()
    for it in info.get("arm64") or []:
        r = normalizar_repo(it.get("repo"))
        if r:
            catalog_arm.add(r.lower())

    categorias = {c: [] for c in GH_CATEGORIAS}
    con_releases = 0
    for clave, datos in repos:
        res = resultados.get(clave) or {}
        if res.get("error"):
            errores.append("%s: %s" % (datos["repo"], res["error"]))
            continue
        if res.get("releases"):
            con_releases += 1
        mejores = {}
        for rel in (res.get("releases") or [])[:GH_MAX_RELEASES]:
            if not isinstance(rel, dict):
                continue
            tag = str(rel.get("tag_name") or "")
            fecha = fecha_release(rel)
            for a in (rel.get("assets") or []):
                if not isinstance(a, dict):
                    continue
                nombre = str(a.get("name") or "")
                cat = clase_asset_gh(nombre)
                if not cat:
                    continue
                asset = {
                    "name": nombre,
                    "url": str(a.get("browser_download_url") or ""),
                    "size": a.get("size") or 0,
                }
                actual = mejores.get(cat)
                if actual is None or (fecha, tag) > (actual["date"], actual["tag"]):
                    mejores[cat] = {"tag": tag, "date": fecha, "assets": [asset]}
                elif (fecha, tag) == (actual["date"], actual["tag"]):
                    actual["assets"].append(asset)
        for cat in GH_CATEGORIAS:
            best = mejores.get(cat)
            if not best:
                continue
            assets = sorted(best["assets"], key=lambda x: prioridad_asset_gh(x["name"]))
            primario = assets[0]
            en_catalogo = clave in catalog_arm
            categorias[cat].append({
                "repo": datos["repo"],
                "tag": best["tag"],
                "published_at": best["date"],
                "asset": primario["name"],
                "url": primario["url"],
                "size": primario["size"],
                "assets": assets,
                "apps": datos["apps"],
                "catalog_arm64": en_catalogo,
                "github_only": (not en_catalogo) if cat != "github_armhf" else False,
                "desde_cache": bool(res.get("desde_cache")),
                "cache_vieja": bool(res.get("cache_vieja")),
            })
    for items in categorias.values():
        items.sort(key=lambda x: (x["repo"].lower(), x["tag"]))
    return {
        "scope": scope,
        "proxy": GH_PROXY,
        "repos_consultados": len(repos),
        "repos_con_releases": con_releases,
        "limite": limit or 0,
        "repo_filtro": repo_filtro or "",
        "cache_dir": str(cache_dir),
        "cache_ttl_h": GH_CACHE_TTL // 3600,
        "errores": errores,
        "resumen": {c: len(v) for c, v in categorias.items()},
        "resumen_detalle": {
            "github_arm64_catalogo": sum(1 for x in categorias["github_arm64"] if x["catalog_arm64"]),
            "github_only": sum(1 for x in categorias["github_arm64"] if x["github_only"]),
        },
        **categorias,
    }


def indice_deep(info):
    salida = {}
    for cat in GH_CATEGORIAS:
        for it in (info.get("deep") or {}).get(cat) or []:
            repo = normalizar_repo(it.get("repo"))
            if not repo:
                continue
            clave = repo.lower() + "|" + cat
            salida[clave] = {
                "repo": repo,
                "arch": cat.replace("github_", ""),
                "tag": it.get("tag") or "",
                "asset": it.get("asset") or "",
                "url": it.get("url") or "",
                "github_only": bool(it.get("github_only")),
                "catalog_arm64": bool(it.get("catalog_arm64")),
            }
    return salida


def diff_deep(viejo, info):
    """Avisa solo de altas/cambios de assets ARM de GitHub."""
    if not info.get("deep") or not isinstance(viejo, dict):
        return []
    if "deep" not in viejo:  # primera vez con deep: baseline silenciosa
        return []
    anterior = ((viejo.get("deep") or {}).get("repos") or {})
    nuevo = indice_deep(info)
    cambios = []
    for clave in sorted(nuevo):
        b = nuevo[clave]
        a = anterior.get(clave)
        if not a:
            cambios.append("🆕GH %s [%s]: %s — %s" % (b["repo"], b["arch"], b["tag"] or "?", b["asset"]))
            continue
        detalles = []
        if str(a.get("tag", "")) != str(b["tag"]):
            detalles.append("tag %s → %s" % (a.get("tag", "?") or "?", b["tag"] or "?"))
        if str(a.get("asset", "")) != str(b["asset"]):
            detalles.append("asset %s → %s" % (a.get("asset", "?") or "?", b["asset"] or "?"))
        if detalles:
            cambios.append("♻️GH %s [%s]: %s" % (b["repo"], b["arch"], "; ".join(detalles)))
    return cambios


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
    cambios.extend(diff_deep(viejo, info))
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


def seccion_deep(lineas, deep, cambios=None):
    r = deep.get("resumen") or {}
    det = deep.get("resumen_detalle") or {}
    lineas.append("")
    lineas.append("🔎 Deep GitHub (proxy RecompLauncher, sin API/token):")
    lineas.append(
        "  scope: %s | repos: %d | con releases: %d | límite: %s | filtro: %s | caché: %dh"
        % (
            deep.get("scope") or "?",
            deep.get("repos_consultados") or 0,
            deep.get("repos_con_releases") or 0,
            deep.get("limite") or 0,
            deep.get("repo_filtro") or "-",
            deep.get("cache_ttl_h") or 0,
        )
    )
    lineas.append(
        "  github_arm64: %d (en catálogo %d, github_only %d) | arm64_sospechoso: %d | armhf: %d"
        % (
            r.get("github_arm64") or 0,
            det.get("github_arm64_catalogo") or 0,
            det.get("github_only") or 0,
            r.get("github_arm64_sospechoso") or 0,
            r.get("github_armhf") or 0,
        )
    )
    if deep.get("errores"):
        lineas.append("  errores (%d): %s" % (len(deep["errores"]), "; ".join(deep["errores"][:4])))

    def lista(titulo, items):
        lineas.append("  %s (%d):" % (titulo, len(items)))
        if not items:
            lineas.append("    (ninguno)")
            return
        for it in items:
            apps = ", ".join((a.get("id") or a.get("name") or "?") for a in (it.get("apps") or [])[:3])
            if len(it.get("apps") or []) > 3:
                apps += "…"
            lineas.append(
                "    - %s | %s | %s — %s%s"
                % (it.get("repo") or "?", it.get("tag") or "?", it.get("asset") or "?", it.get("url") or "?", (" | apps: " + apps) if apps else "")
            )
            if it.get("cache_vieja"):
                lineas.append("      (usada caché vieja: fallo de red)")

    arm64 = deep.get("github_arm64") or []
    lista("Solo GitHub (github_only) — faltan en RecompLauncher", [x for x in arm64 if x.get("github_only")])
    lista("ARM64 ya en catálogo", [x for x in arm64 if not x.get("github_only")])
    lista("ARM64 sospechosos", deep.get("github_arm64_sospechoso") or [])
    lista("ARMHF", deep.get("github_armhf") or [])
    if cambios:
        lineas.append("  Actualizaciones GitHub desde el estado anterior:")
        for c in cambios:
            lineas.append("    - " + c)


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
    if info.get("deep"):
        seccion_deep(lineas, info["deep"], info.get("deep_cambios") or [])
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
    ap.add_argument("--deep", action="store_true", help="consulta releases GitHub por el proxy público (sin token)")
    ap.add_argument("--deep-scope", choices=("linux", "all"), default="linux", help="repos a consultar en --deep (por defecto linux)")
    ap.add_argument("--limit", type=int, metavar="N", help="limita a N repos en --deep (pruebas)")
    ap.add_argument("--refresh-gh", action="store_true", help="ignora la caché de releases GitHub (6 h)")
    ap.add_argument("--repo", metavar="OWNER/REPO", help="consulta solo este repo GitHub")
    ap.add_argument("--state", metavar="DIR", help="directorio de state.json y cache/")
    ap.add_argument("--env", metavar="RUTA", help="telegram.env")
    args = ap.parse_args()

    if args.limit is not None and args.limit < 0:
        ap.error("--limit debe ser >= 0")
    if (args.limit is not None or args.repo) and not args.deep:
        ap.error("--limit y --repo requieren --deep")
    if args.repo:
        repo_norm = normalizar_repo(args.repo)
        if not repo_norm:
            ap.error("--repo debe ser OWNER/REPO de GitHub")
        args.repo = repo_norm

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
    if args.deep:
        info["deep"] = analizar_deep(
            catalogo, info, args.deep_scope, args.limit, args.refresh_gh,
            args.repo, state_dir / "gh-cache"
        )
    viejo = cargar_estado(state_file)
    cambios, baseline = diff_estados(viejo, info)
    if info.get("deep"):
        info["deep_cambios"] = [c for c in cambios if "GH" in c]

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

    estado_guardar = estado_nuevo(info)
    profundo_parcial = args.deep and (args.limit is not None or bool(args.repo))
    if args.deep and not profundo_parcial:
        estado_guardar["deep"] = {
            "updated": info["updated"],
            "repos": indice_deep(info),
        }
    elif isinstance(viejo, dict) and "deep" in viejo:
        estado_guardar["deep"] = viejo["deep"]
    if profundo_parcial:
        notificar("Deep parcial: estado profundo no reemplazado.", args.json)
    try:
        guardar_estado(state_file, estado_guardar)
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
