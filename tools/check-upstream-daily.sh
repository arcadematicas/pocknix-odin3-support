#!/usr/bin/env bash
# check-upstream-daily.sh — ejecuta check-upstream.sh, guarda el informe del dia y
# resalta las NOVEDADES respecto a la ejecucion anterior.
#
# Lo lanza el timer de usuario `pocknix-upstream-check.timer` (cada dia a las 08:15),
# pero tambien se puede ejecutar a mano:
#   tools/check-upstream-daily.sh [--repo DIR]
#
# Salidas:
#   ~/.local/share/pocknix/upstream/YYYY-MM-DD.txt   informe del dia (90 dias)
#   ~/.local/share/pocknix/upstream/latest.txt       enlace al ultimo
#   ~/.local/share/pocknix/upstream/last-fingerprint.txt   estado para calcular novedades
#   journal (stdout): solo el bloque de NOVEDADES
#
# Lo que no se atienda ese dia NO se pierde: queda en el informe y, cuando se revisa,
# se anota en docs/UPSTREAM-BACKLOG.md (que es la memoria de decisiones).
set -u
export LC_ALL=C
# Token GitHub para las consultas Python (no se imprime).
export GITHUB_TOKEN="${GITHUB_TOKEN:-$(cat "$HOME/.config/git/github-token" 2>/dev/null || true)}"

HERE="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)"
REPO="${HOME}/pocknix-odin3-project/pocknix-os"
while [ $# -gt 0 ]; do
  case "$1" in
    --repo) REPO="$2"; shift 2 ;;
    -h|--help) sed -n '2,20p' "$0"; exit 0 ;;
    *) shift ;;
  esac
done

OUTDIR="${XDG_DATA_HOME:-${HOME}/.local/share}/pocknix/upstream"
mkdir -p "${OUTDIR}"

# --- MAKO arm64: SOLO el fork comunitario (Ken5998) ---------------------------
# El MAKO oficial (eugeniosegala) no publica binario ARM y no nos interesa para la Odin.
# Lo que seguimos es el fork que compila el Renderer v5 para aarch64. Ver docs/FRAME-GEN-ARM.md.
mako_line() {
  timeout 40 python3 - <<'PY' 2>/dev/null || echo "MAKO arm64: sin datos (red)"
import json, os, urllib.request
UA = {"User-Agent": "pocknix-upstream-check", "Accept": "application/vnd.github+json"}
if os.environ.get("GITHUB_TOKEN"):
    UA["Authorization"] = "token " + os.environ["GITHUB_TOKEN"]
def get(u):
    req = urllib.request.Request(u, headers=UA)
    return json.load(urllib.request.urlopen(req, timeout=20))
try:
    rel = get("https://api.github.com/repos/Ken5998/mako-arm64/releases?per_page=5")
except Exception:
    print("MAKO arm64: sin datos (API)"); raise SystemExit
if not rel:
    print("MAKO arm64 (Ken5998): sin releases"); raise SystemExit
r = rel[0]
assets = [a.get("name", "") for a in r.get("assets", [])]
arm = [a for a in assets if "arm64" in a.lower() or "aarch64" in a.lower()]
print("MAKO arm64 (Ken5998): %s (%s) | assets=%d | arm64=%s" % (
    r.get("tag_name", "?"), (r.get("published_at") or "")[:10], len(assets),
    ", ".join(arm) if arm else "NO"))
PY
}
# --- Hooandee: plugins que van en la imagen -----------------------------------
# Delegado en tools/check-hooandee.sh. El "Panel de Control" se vende y se autoactualiza en el
# dispositivo, pero una imagen NUEVA sigue sembrando nuestra copia semilla; y "Colores" no se
# vende, aunque sus fallos de descarga acaban en nuestro tejado. Solo avisa: actualizar es un build.
HOOANDEE_LINES="$("${HERE}/check-hooandee.sh" 2>/dev/null || echo 'Hooandee: sin datos (API)')"

# --- Holodor: proyecto hermano (Holo Core + kernel ROCKNIX) para Odin 3/RP5 ----------
# Interesa su release (Odin 3), sus issues abiertos (bugs que nos afectan: p. ej. el ACD de la
# GPU, issue #3) y la fecha del ultimo commit. Ver docs/HOLODOR-HALLAZGOS.md.
holodor_line() {
  timeout 50 python3 - <<'PY' 2>/dev/null || echo "HOLODOR: sin datos (red)"
import json, os, urllib.request
UA = {"User-Agent": "pocknix-upstream-check", "Accept": "application/vnd.github+json"}
if os.environ.get("GITHUB_TOKEN"):
    UA["Authorization"] = "token " + os.environ["GITHUB_TOKEN"]
def get(u):
    req = urllib.request.Request(u, headers=UA)
    return json.load(urllib.request.urlopen(req, timeout=20))
try:
    rel = get("https://api.github.com/repos/transentient/holodor/releases?per_page=10")
    iss = get("https://api.github.com/repos/transentient/holodor/issues?state=open&per_page=10&sort=updated&direction=desc")
    com = get("https://api.github.com/repos/transentient/holodor/commits?per_page=1")
except Exception:
    print("HOLODOR: sin datos (API)"); raise SystemExit
od = [r for r in rel if "rp5" not in str(r.get("tag_name", "")).lower()] or rel
r = od[0] if od else {}
issues = [i for i in iss if "pull_request" not in i]
last_commit = (com[0]["commit"]["author"]["date"][:10] if com else "?")
extra = ""
if issues:
    i0 = issues[0]
    extra = " | ultimo: #%s %s (%s)" % (i0["number"], i0["title"][:70], i0["updated_at"][:10])
print("HOLODOR: release %s (%s) | issues abiertos=%d | ultimo commit %s%s" % (
    r.get("tag_name", "?"), (r.get("published_at") or "")[:10], len(issues), last_commit, extra))
PY
}

HOLODOR_LINE="$(holodor_line)"

# --- Nova-Deck: otro SteamOS para Snapdragon (Odin 3) --------------------------------
# Su DTS y su pila de parches son referencia directa (audio DP, display, GPU).
# Ver docs/NOVA-DECK-HALLAZGOS.md.
novadeck_line() {
  timeout 50 python3 - <<'PY' 2>/dev/null || echo "NOVADECK: sin datos (red)"
import json, os, urllib.request
UA = {"User-Agent": "pocknix-upstream-check", "Accept": "application/vnd.github+json"}
if os.environ.get("GITHUB_TOKEN"):
    UA["Authorization"] = "token " + os.environ["GITHUB_TOKEN"]
def get(u):
    req = urllib.request.Request(u, headers=UA)
    return json.load(urllib.request.urlopen(req, timeout=20))
try:
    rel = get("https://api.github.com/repos/Nova-Deck/os-build/releases?per_page=1")
    iss = get("https://api.github.com/repos/Nova-Deck/os-build/issues?state=open&per_page=100")
    com = get("https://api.github.com/repos/Nova-Deck/os-build/commits?per_page=1")
except Exception:
    print("NOVADECK: sin datos (API)"); raise SystemExit
r = rel[0] if rel else {}
issues = [i for i in iss if "pull_request" not in i]
last = com[0]["commit"]["author"]["date"][:10] if com else "?"
print("NOVADECK: release %s (%s) | issues abiertos=%d | ultimo commit %s" % (
    r.get("tag_name", "?"), (r.get("published_at") or "")[:10], len(issues), last))
PY
}

NOVADECK_LINE="$(novadeck_line)"

# --- Zaviya: SteamOS para ARM (ex "Unofficial SteamOS-ARM-Port") ----------------
# Soporta SM8750 (Odin 3) y SM8250 (Retroid Pocket 5), entre otros handhelds.
# Seguimos releases, issues abiertos y ultimo commit; cualquier novedad que toque
# SM8750/SM8250 debe avisar (ver tambien check-upstream.sh secciones 3/5).
zaviya_line() {
  timeout 60 python3 - <<'PY' 2>/dev/null || echo "ZAVIYA: sin datos (red)"
import json, os, re, urllib.request
UA = {"User-Agent": "pocknix-upstream-check", "Accept": "application/vnd.github+json"}
if os.environ.get("GITHUB_TOKEN"):
    UA["Authorization"] = "token " + os.environ["GITHUB_TOKEN"]
def get(u):
    req = urllib.request.Request(u, headers=UA)
    return json.load(urllib.request.urlopen(req, timeout=25))
base = "https://api.github.com/repos/hashtagbasit/Zaviya"
try:
    rel = get(base + "/releases?per_page=5")
    iss = get(base + "/issues?state=open&per_page=100&sort=updated&direction=desc")
    com = get(base + "/commits?sha=main&per_page=30")
except Exception:
    print("ZAVIYA: sin datos (API)"); raise SystemExit
r = rel[0] if rel else {}
issues = [i for i in iss if "pull_request" not in i]
last = com[0]["commit"]["author"]["date"][:10] if com else "?"
chip = re.compile(r"sm8750|cq8725|odin\s?3|odin3|odin-portal|sm8250|\brp5\b|retroid|pocket\s?5", re.I)
chips = []
for c in com:
    msg = c["commit"]["message"].splitlines()[0]
    if chip.search(msg):
        chips.append("%s %s" % (c["sha"][:7], msg[:70]))
extra = " | ultimo: #%s %s (%s)" % (issues[0]["number"], issues[0]["title"][:60], issues[0]["updated_at"][:10]) if issues else ""
chip_msg = " | commits chip: %s" % ("; ".join(chips[:3]) if chips else "ninguno en los ultimos 30")
print("ZAVIYA: release %s (%s) | issues abiertos=%d | ultimo commit %s%s%s" % (
    r.get("tag_name", "?"), (r.get("published_at") or "")[:10], len(issues), last, extra, chip_msg))
PY
}

ZAVIYA_LINE="$(zaviya_line)"

# --- Lepton: fork de Waydroid de Valve (Deckard/Steam Frame) -------------------------
# Solo hay publicado el "pegamento" (lepton-compat). Vigilamos el repo de Deckard por si
# aparecen mas paquetes lepton-* o la imagen de Android. Ver docs/LEPTON-EVALUACION.md.
lepton_line() {
  timeout 70 bash -c '
    html=$(curl -fsSL -m 50 -H "User-Agent: pocknix-upstream-check" \
      "https://holo-packages.steamos.cloud/archlinux-deckard-hotfixes/" 2>/dev/null) || {
      echo "LEPTON: sin datos (red)"; exit 0; }
    pkgs=$(printf "%s" "$html" | grep -oE "lepton[^\"<> ]*\.pkg\.tar\.zst" | sort -u)
    if [ -z "$pkgs" ]; then echo "LEPTON: sin paquetes publicados"; exit 0; fi
    n=$(printf "%s\n" "$pkgs" | wc -l | tr -d " ")
    compat=$(printf "%s\n" "$pkgs" | grep -m1 "lepton-compat-[0-9]" | sed -E "s/^lepton-compat-([0-9.]+)-[0-9]+-aarch64.*/\1/")
    others=$(printf "%s\n" "$pkgs" | grep -v "lepton-compat" | head -5 | tr "\n" " ")
    echo "LEPTON: paquetes=${n} | compat=${compat:-?} | otros=${others:-ninguno}"
  '
}

LEPTON_LINE="$(lepton_line)"

# --- FEX-Emu: emulador x86/x86-64 (paquete soc-overrides/fex-emu) ----------------
# Es la pieza que mas rendimiento mueve en juegos de Steam/Proton. Comparamos la
# ultima release de FEX con el pkgver de nuestro PKGBUILD (que se compila desde git).
fex_line() {
  timeout 50 python3 - "${HERE}/../packages/soc-overrides/fex-emu/PKGBUILD" <<'PY' 2>/dev/null || echo "FEX: sin datos (red)"
import json, os, re, sys, urllib.request
UA = {"User-Agent": "pocknix-upstream-check", "Accept": "application/vnd.github+json"}
if os.environ.get("GITHUB_TOKEN"):
    UA["Authorization"] = "token " + os.environ["GITHUB_TOKEN"]
def get(u):
    req = urllib.request.Request(u, headers=UA)
    return json.load(urllib.request.urlopen(req, timeout=20))
ours = "?"
try:
    txt = open(sys.argv[1], encoding="utf-8").read()
    m = re.search(r"^pkgver=(.+)$", txt, re.M)
    if m:
        ours = m.group(1).strip()
except Exception:
    pass
try:
    rel = get("https://api.github.com/repos/FEX-Emu/FEX/releases?per_page=1")
except Exception:
    print("FEX: sin datos (API) | nuestro pkgver=%s" % ours); raise SystemExit
r = rel[0] if rel else {}
tag = r.get("tag_name", "?")
pub = (r.get("published_at") or "")[:10]
# FEX-2611 vs 2611.20261105.8f92e80 -> comparar el numero de release
ours_rel = ours.split(".")[0] if ours != "?" else "?"
newer = tag.startswith("FEX-") and ours_rel != "?" and tag[4:] != ours_rel
print("FEX: release %s (%s) | nuestro pkgver=%s%s" % (
    tag, pub, ours, " <<< ACTUALIZAR" if newer else ""))
PY
}

FEX_LINE="$(fex_line)"

# --- Batocera: paquetes y correcciones (repo principal) -------------------------
# Seguimos su release, issues abiertos y el ultimo commit; ademas el ultimo cambio
# bajo package/batocera, que es donde caen las recetas/correcciones que nos interesan.
batocera_line() {
  timeout 60 python3 - <<'PY' 2>/dev/null || echo "BATOCERA: sin datos (red)"
import json, os, urllib.request
from pathlib import Path
UA = {"User-Agent": "pocknix-upstream-check", "Accept": "application/vnd.github+json"}
if os.environ.get("GITHUB_TOKEN"):
    UA["Authorization"] = "token " + os.environ["GITHUB_TOKEN"]
try:
    tok = (Path.home() / ".config/git/github-token").read_text().strip()
    if tok:
        UA["Authorization"] = "token " + tok
except Exception:
    pass
def get(u):
    req = urllib.request.Request(u, headers=UA)
    return json.load(urllib.request.urlopen(req, timeout=25))
base = "https://api.github.com/repos/batocera-linux/batocera.linux"
try:
    rel = get(base + "/releases?per_page=1")
    iss = get(base + "/issues?state=open&per_page=1")
    com = get(base + "/commits?per_page=1")
    pkg = get(base + "/commits?path=package/batocera&per_page=1")
except Exception:
    print("BATOCERA: sin datos (API)"); raise SystemExit
r = rel[0] if rel else {}
issues = [i for i in iss if "pull_request" not in i]
last = com[0]["commit"]["author"]["date"][:10] if com else "?"
pkg_date = pkg[0]["commit"]["author"]["date"][:10] if pkg else "?"
pkg_msg = (pkg[0]["commit"]["message"].splitlines()[0][:60] if pkg else "?")
print("BATOCERA: release %s (%s) | issues abiertos=%d | ultimo commit %s | package/batocera %s (%s)" % (
    r.get("tag_name", "?"), (r.get("published_at") or "")[:10], len(issues), last, pkg_date, pkg_msg))
PY
}

BATOCERA_LINE="$(batocera_line)"

MAKO_LINE="$(mako_line)"

RAW="$(mktemp)"
"${HERE}/check-upstream.sh" --repo "${REPO}" > "${RAW}" 2>&1 || true

# Huella: solo las lineas que implican una decision (versiones marcadas, parches que
# faltan, resumen). Asi "novedad" = algo que merece mirarse, no ruido de commits.
fp_now="$( { grep -aE '(<<<|ACTUALIZAR|FALTAN|^ +- |Resumen:)' "${RAW}"; printf '%s\n' "${HOOANDEE_LINES}"; printf '%s\n' "${MAKO_LINE}"; printf '%s\n' "${HOLODOR_LINE}"; printf '%s\n' "${NOVADECK_LINE}"; printf '%s\n' "${ZAVIYA_LINE}"; printf '%s\n' "${LEPTON_LINE}"; printf '%s\n' "${FEX_LINE}"; printf '%s\n' "${BATOCERA_LINE}"; } | sed -E 's/[[:space:]]+/ /g' | sort -u )"

day="$(date +%F)"
if [ -f "${OUTDIR}/last-fingerprint.txt" ]; then
  novedades="$(comm -13 "${OUTDIR}/last-fingerprint.txt" <(printf '%s\n' "${fp_now}"))"
else
  novedades="(primera ejecucion: se toma todo como referencia)"
fi

{
  echo "# Informe upstream ${day}"
  echo
  echo "## Novedades respecto a la ejecucion anterior"
  if [ -n "${novedades}" ]; then printf '%s\n' "${novedades}"; else echo "(sin novedades)"; fi
  echo
  echo "## Hooandee (plugins)"
  printf '%s\n' "${HOOANDEE_LINES}"
  echo
  echo "## MAKO (seguimiento ARM)"
  printf '%s\n' "${MAKO_LINE}"
  echo "  (aarch64=SI significa que la release ya trae binarios ARM: avisar y probar)"
  echo
  echo "## Holodor (proyecto hermano: Holo Core + kernel ROCKNIX)"
  printf '%s\n' "${HOLODOR_LINE}"
  echo "  (sus bugs de kernel/GPU nos afectan; ver docs/HOLODOR-HALLAZGOS.md)"
  echo
  echo "## Nova-Deck (SteamOS para Snapdragon; referencia de DTS/parches)"
  printf '%s\n' "${NOVADECK_LINE}"
  echo "  (ver docs/NOVA-DECK-HALLAZGOS.md: audio DP, display, GPU)"
  echo
  echo "## Zaviya (SteamOS ARM; SM8750 Odin 3 + SM8250 RP5)"
  printf '%s\n' "${ZAVIYA_LINE}"
  echo "  (releases/issues/commits; cualquier cambio de SM8750 o SM8250 avisa)"
  echo
  echo "## Lepton (fork de Waydroid de Valve; buscar paquetes nuevos)"
  printf '%s\n' "${LEPTON_LINE}"
  echo "  (ver docs/LEPTON-EVALUACION.md: solo lepton-compat publico)"
  echo
  echo "## FEX (emulador x86/x86-64; paquete soc-overrides/fex-emu)"
  printf '%s\n' "${FEX_LINE}"
  echo "  (si marca ACTUALIZAR: cambiar _commit/pkgver en packages/soc-overrides/fex-emu y compilar)"
  echo
  echo "## Batocera (paquetes y correcciones)"
  printf '%s\n' "${BATOCERA_LINE}"
  echo "  (seguimos release, issues y el commits de package/batocera)"
  echo
  echo "## Informe completo"
  cat "${RAW}"
} > "${OUTDIR}/${day}.txt"

printf '%s\n' "${fp_now}" > "${OUTDIR}/last-fingerprint.txt"
ln -sfn "${OUTDIR}/${day}.txt" "${OUTDIR}/latest.txt"
find "${OUTDIR}" -maxdepth 1 -name '20??-??-??.txt' -mtime +90 -delete 2>/dev/null || true
rm -f "${RAW}"

# stdout -> journal: solo el bloque de novedades
awk '/^## Novedades/{f=1;next} /^## Informe completo/{f=0} f' "${OUTDIR}/${day}.txt" | sed '/^[[:space:]]*$/d'
echo "informe: ${OUTDIR}/${day}.txt"
