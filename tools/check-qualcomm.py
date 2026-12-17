#!/usr/bin/env python3
"""Chivato de código público de Qualcomm / Snapdragon.

Vigila dos fuentes, una vez al día, y avisa por Telegram solo cuando cambia algo:
  - GitHub: repositorios seleccionados de las orgs qualcomm-linux y qualcomm
    (kernel, kernel-topics, kernel-config, meta-qcom, pkg-mesa, kgsl,
    video-driver, trusted-firmware-a, optee_os, fastrpc, qcom-usb-kernel-drivers).
  - CodeLinaro (GitLab): ramas públicas de clo/la/kernel/msm-5.15 y proyectos
    nuevos que aparezcan en el grupo clo/la/kernel (p. ej. si abren msm-6.x/7.x).

No hace falta token para CodeLinaro. Para GitHub usa ~/.config/git/github-token
(si existe) o GITHUB_TOKEN. El token/chat de Telegram se leen de
~/peanuts-watch/telegram.env (o de --env).

Uso:
  check-qualcomm.py --dry-run                 # imprime, no envía ni guarda
  check-qualcomm.py --notify                  # guarda estado; envía solo si hay cambios
  check-qualcomm.py --notify --force          # envía siempre (prueba)
  check-qualcomm.py --state DIR --env RUTA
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

UA = "calvos-qualcomm-watch/1.0 (stdlib)"
GH_API = "https://api.github.com"
GL_API = "https://git.codelinaro.org/api/v4"
MAX_MSG = 3900

# Repositorios GitHub con ramas que seguimos. heads: ramas cuyo último commit
# siempre se anuncia; branch_re: además se anuncia cualquier rama que case.
GH_BRANCH_REPOS = [
    {
        "repo": "qualcomm-linux/kernel",
        "heads": ["main", "qcom-next", "qcom-next-staging", "linux-next"],
        "branch_re": r"^qcom-",
        "ignore_re": r"^(qcom-next-candidate-|tmp/)",
    },
    {
        "repo": "qualcomm-linux/kernel-topics",
        "heads": [],
        "branch_re": (
            r"(?i)(sm8750|8750|pineapple|sun|gpu|adreno|display|dpu|usb|audio|sound|"
            r"npu|fastrpc|cdsp|remoteproc|wifi|ath12k|phy|thermal|power|pmic|pcie|ufs|iommu|smmu)"
        ),
        "ignore_re": r"^tmp/",
    },
]

# Repositorios GitHub de los que solo seguimos el último commit de su rama por defecto.
GH_SIMPLE_REPOS = [
    "qualcomm-linux/kernel-config",
    "qualcomm-linux/meta-qcom",
    "qualcomm-linux/pkg-mesa",
    "qualcomm-linux/kgsl",
    "qualcomm-linux/video-driver",
    "qualcomm-linux/trusted-firmware-a",
    "qualcomm-linux/optee_os",
    "qualcomm/qcom-usb-kernel-drivers",
    "qualcomm/fastrpc",
]

# CodeLinaro / GitLab
GL_MSM_PROJECT = "clo/la/kernel/msm-5.15"
GL_MSM_RELEVANT_RE = r"(?i)(8750|sm8750|pineapple|sun|platform)"
GL_GROUP = "clo/la/kernel"


def gh_token():
    tok = os.environ.get("GITHUB_TOKEN", "").strip()
    if not tok:
        p = pathlib.Path.home() / ".config/git/github-token"
        try:
            tok = p.read_text(encoding="utf-8").strip()
        except OSError:
            tok = ""
    return tok


def fetch_json(url, headers=None, timeout=25):
    h = {"User-Agent": UA, "Accept": "application/vnd.github+json"}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def gh_get(path, token):
    headers = {"Authorization": "token " + token} if token else None
    return fetch_json(GH_API + path, headers)


def gl_get(path):
    return fetch_json(GL_API + path)


def short_date(val):
    return (val or "")[:16].replace("T", " ")


def line_commit(sha, date, title, limit=84):
    t = " ".join((title or "").split())
    if len(t) > limit:
        t = t[: limit - 1] + "."
    return "%s (%s) %s" % ((sha or "?")[:8], short_date(date), t)


def gh_branches_names(repo, token):
    out = []
    page = 1
    while True:
        data = gh_get("/repos/%s/branches?per_page=100&page=%d" % (repo, page), token)
        if not isinstance(data, list):
            raise RuntimeError("respuesta inesperada de branches")
        out.extend(b["name"] for b in data if "name" in b)
        if len(data) < 100:
            break
        page += 1
        if page > 10:
            break
    return sorted(set(out))


def gh_last_commit(repo, token, branch=None):
    path = "/repos/%s/commits?per_page=1" % repo
    if branch:
        path += "&sha=" + urllib.parse.quote(branch, safe="")
    data = gh_get(path, token)
    if not isinstance(data, list) or not data:
        raise RuntimeError("respuesta inesperada de commits")
    c = data[0]
    return {
        "sha": c.get("sha", ""),
        "date": short_date(((c.get("commit") or {}).get("author") or {}).get("date", "")),
        "title": " ".join(((c.get("commit") or {}).get("message") or "").splitlines()[:1]),
    }


def gl_branches(project):
    out = []
    page = 1
    enc = urllib.parse.quote(project, safe="")
    while True:
        data = gl_get("/projects/%s/repository/branches?per_page=100&page=%d" % (enc, page))
        if not isinstance(data, list):
            raise RuntimeError("respuesta inesperada de branches GitLab")
        out.extend(data)
        if len(data) < 100:
            break
        page += 1
        if page > 10:
            break
    res = {}
    for b in out:
        c = b.get("commit") or {}
        res[b["name"]] = {
            "sha": c.get("id", ""),
            "date": short_date(c.get("created_at", "")),
            "title": " ".join((c.get("title") or "").splitlines()[:1]),
        }
    return res


def gl_group_projects(group):
    enc = urllib.parse.quote(group, safe="")
    out = []
    page = 1
    while True:
        data = gl_get(
            "/groups/%s/projects?per_page=100&page=%d&order_by=last_activity_at&sort=desc"
            % (enc, page)
        )
        if not isinstance(data, list):
            raise RuntimeError("respuesta inesperada de proyectos GitLab")
        out.extend(data)
        if len(data) < 100:
            break
        page += 1
        if page > 5:
            break
    return sorted(x.get("path_with_namespace", "") for x in out if x.get("path_with_namespace"))


def collect(token):
    """Devuelve (snapshot, errores). El snapshot solo contiene datos obtenidos."""
    snap = {"github": {}, "codelinaro": {}}
    errores = []

    for cfg in GH_BRANCH_REPOS:
        repo = cfg["repo"]
        try:
            allnames = gh_branches_names(repo, token)
            ignore = cfg.get("ignore_re")
            ignore_c = re.compile(ignore) if ignore else None
            names = sorted(n for n in allnames if not (ignore_c and ignore_c.search(n)))
            heads = {}
            wanted = set(cfg.get("heads") or [])
            bre = re.compile(cfg["branch_re"]) if cfg.get("branch_re") else None
            for name in names:
                if name in wanted or (bre and bre.search(name)):
                    heads[name] = gh_last_commit(repo, token, name)
            snap["github"][repo] = {"names": names, "heads": heads}
        except Exception as e:
            errores.append("GitHub %s: %s" % (repo, type(e).__name__))

    for repo in GH_SIMPLE_REPOS:
        try:
            snap["github"][repo] = {"last": gh_last_commit(repo, token)}
        except Exception as e:
            errores.append("GitHub %s: %s" % (repo, type(e).__name__))

    try:
        branches = gl_branches(GL_MSM_PROJECT)
        names = sorted(branches)
        rel = re.compile(GL_MSM_RELEVANT_RE)
        heads = {n: branches[n] for n in names if rel.search(n)}
        snap["codelinaro"][GL_MSM_PROJECT] = {"names": names, "heads": heads}
    except Exception as e:
        errores.append("CodeLinaro %s: %s" % (GL_MSM_PROJECT, type(e).__name__))

    try:
        snap["codelinaro"]["__group__" + GL_GROUP] = {"projects": gl_group_projects(GL_GROUP)}
    except Exception as e:
        errores.append("CodeLinaro grupo %s: %s" % (GL_GROUP, type(e).__name__))

    return snap, errores


def diff_snapshot(old, new):
    """Devuelve lista de líneas de cambio y un resumen de errores no incluidos."""
    cambios = []
    old = old or {}

    # GitHub con ramas
    for cfg in GH_BRANCH_REPOS:
        repo = cfg["repo"]
        if repo not in new.get("github", {}):
            continue
        n = new["github"][repo]
        o = (old.get("github") or {}).get(repo)
        if not o:
            continue
        old_names = set(o.get("names") or [])
        new_names = set(n.get("names") or [])
        added = sorted(new_names - old_names)
        removed = sorted(old_names - new_names)
        for b in added:
            info = (n.get("heads") or {}).get(b)
            if info:
                cambios.append("%s: nueva rama %s — %s" % (repo, b, line_commit(info.get("sha"), info.get("date"), info.get("title"))))
            else:
                cambios.append("%s: nueva rama %s" % (repo, b))
        for b in removed:
            cambios.append("%s: rama eliminada %s" % (repo, b))
        old_heads = o.get("heads") or {}
        for b, info in (n.get("heads") or {}).items():
            if b in added:
                continue
            prev = old_heads.get(b)
            if prev and prev.get("sha") != info.get("sha"):
                cambios.append("%s [%s]: %s" % (repo, b, line_commit(info.get("sha"), info.get("date"), info.get("title"))))

    # GitHub solo último commit
    for repo in GH_SIMPLE_REPOS:
        if repo not in new.get("github", {}):
            continue
        n = new["github"][repo].get("last") or {}
        o = ((old.get("github") or {}).get(repo) or {}).get("last") or {}
        if o and n.get("sha") != o.get("sha"):
            cambios.append("%s: %s" % (repo, line_commit(n.get("sha"), n.get("date"), n.get("title"))))

    # CodeLinaro msm-5.15
    if GL_MSM_PROJECT in new.get("codelinaro", {}):
        n = new["codelinaro"][GL_MSM_PROJECT]
        o = (old.get("codelinaro") or {}).get(GL_MSM_PROJECT)
        if o:
            old_names = set(o.get("names") or [])
            new_names = set(n.get("names") or [])
            for b in sorted(new_names - old_names):
                info = (n.get("heads") or {}).get(b)
                if info:
                    cambios.append("CodeLinaro %s: nueva rama %s — %s" % (GL_MSM_PROJECT, b, line_commit(info.get("sha"), info.get("date"), info.get("title"))))
                else:
                    cambios.append("CodeLinaro %s: nueva rama %s" % (GL_MSM_PROJECT, b))
            for b in sorted(old_names - new_names):
                cambios.append("CodeLinaro %s: rama eliminada %s" % (GL_MSM_PROJECT, b))
            old_heads = o.get("heads") or {}
            for b, info in (n.get("heads") or {}).items():
                prev = old_heads.get(b)
                if prev and prev.get("sha") != info.get("sha"):
                    cambios.append("CodeLinaro %s [%s]: %s" % (GL_MSM_PROJECT, b, line_commit(info.get("sha"), info.get("date"), info.get("title"))))

    # CodeLinaro grupo: proyectos nuevos (p.ej. msm-6.6/msm-7.0 si se abren)
    gkey = "__group__" + GL_GROUP
    if gkey in new.get("codelinaro", {}):
        nproj = set(new["codelinaro"][gkey].get("projects") or [])
        oproj = set(((old.get("codelinaro") or {}).get(gkey) or {}).get("projects") or [])
        if oproj:
            for p in sorted(nproj - oproj):
                cambios.append("CodeLinaro grupo %s: proyecto nuevo %s" % (GL_GROUP, p))
            for p in sorted(oproj - nproj):
                cambios.append("CodeLinaro grupo %s: proyecto desaparecido %s" % (GL_GROUP, p))

    return cambios


def baseline_text(snap):
    lineas = []
    for repo, d in sorted((snap.get("github") or {}).items()):
        if "last" in d:
            c = d["last"]
            lineas.append("%s: %s" % (repo, line_commit(c.get("sha"), c.get("date"), c.get("title"))))
        else:
            heads = d.get("heads") or {}
            if heads:
                for b, c in sorted(heads.items()):
                    lineas.append("%s [%s]: %s" % (repo, b, line_commit(c.get("sha"), c.get("date"), c.get("title"))))
            else:
                lineas.append("%s: %d ramas" % (repo, len(d.get("names") or [])))
    for project, d in sorted((snap.get("codelinaro") or {}).items()):
        if project.startswith("__group__"):
            lineas.append("CodeLinaro %s: %d proyectos" % (GL_GROUP, len(d.get("projects") or [])))
        else:
            lineas.append("CodeLinaro %s: %d ramas" % (project, len(d.get("names") or [])))
    return lineas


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
        print("Telegram: ok:%s" % ("true" if ok else "false"))
        if not ok:
            print("Telegram: " + str(res.get("description", "respuesta inesperada")))
        return ok
    except Exception as e:
        print("Telegram: ok:false (%s)" % type(e).__name__)
        return False


def main():
    ap = argparse.ArgumentParser(description="Chivato de código público Qualcomm/Snapdragon")
    ap.add_argument("--notify", action="store_true", help="envía avisos a Telegram")
    ap.add_argument("--dry-run", action="store_true", help="imprime, no envía ni guarda")
    ap.add_argument("--force", action="store_true", help="envía aunque no haya cambios")
    ap.add_argument("--state", metavar="DIR", help="directorio de state.json")
    ap.add_argument("--env", metavar="RUTA", help="telegram.env")
    args = ap.parse_args()

    state_dir = pathlib.Path(args.state).expanduser() if args.state else pathlib.Path.home() / ".local/share/watch-qualcomm"
    state_file = state_dir / "state.json"
    env_file = pathlib.Path(args.env).expanduser() if args.env else pathlib.Path.home() / "peanuts-watch/telegram.env"
    token = gh_token()

    viejo = {}
    if state_file.exists():
        try:
            viejo = json.loads(state_file.read_text(encoding="utf-8"))
        except Exception as e:
            print("Aviso: state.json ilegible (%s); se empieza de cero" % type(e).__name__, file=sys.stderr)
            viejo = {}

    nuevo, errores = collect(token)
    for e in errores:
        print("Aviso: " + e, file=sys.stderr)

    if not viejo:
        lineas = baseline_text(nuevo)
        print("Primera ejecución: línea base tomada (%d líneas)" % len(lineas))
        for l in lineas:
            print("  " + l)
        cambios = []
    else:
        cambios = diff_snapshot(viejo, nuevo)

    # Mantener estado anterior de lo que falló (no pisar con datos incompletos)
    if errores and viejo:
        # fusionar: lo que no se pudo leer conserva su valor anterior
        for k, v in (viejo.get("github") or {}).items():
            nuevo.setdefault("github", {}).setdefault(k, v)
        for k, v in (viejo.get("codelinaro") or {}).items():
            nuevo.setdefault("codelinaro", {}).setdefault(k, v)

    hoy = datetime.datetime.now(datetime.timezone.utc).strftime("%d/%m/%Y")
    if cambios:
        texto = "📡 Chivato Qualcomm/Snapdragon — %s\n\n" % hoy + "\n".join("- " + c for c in cambios)
    else:
        texto = "📡 Chivato Qualcomm/Snapdragon — %s\n\nSin cambios desde la última revisión." % hoy
    if errores:
        texto += "\n\nAvisos: " + "; ".join(errores[:6])
    if len(texto) > MAX_MSG:
        texto = texto[: MAX_MSG - 40] + "\n…(recortado)"

    if args.dry_run:
        print(texto)
        print("MODO DRY-RUN: no se envía ni se guarda estado.")
        return 0

    # guardar estado siempre salvo dry-run
    state_dir.mkdir(parents=True, exist_ok=True)
    tmp = state_file.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(nuevo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, state_file)
    print("estado: %s" % state_file)

    if not args.notify:
        print(texto)
        print("Sin --notify: no se envía nada.")
        return 0

    if not cambios and not args.force and not viejo:
        print("Primera ejecución: no se envía aviso (línea base guardada).")
        return 0
    if not cambios and not args.force:
        print("Sin cambios: no se envía nada a Telegram.")
        return 0

    tg_token, tg_chat = cargar_telegram(env_file)
    if not tg_token or not tg_chat:
        print("Error: faltan TG_TOKEN/TG_CHAT en %s" % env_file, file=sys.stderr)
        return 2
    return 0 if enviar_telegram(tg_token, tg_chat, texto) else 1


if __name__ == "__main__":
    sys.exit(main())
