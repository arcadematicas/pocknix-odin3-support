#!/usr/bin/env bash
# watch-hakux.sh — avisa cuando portare-ch/hakuX-lr publique un release linux-vX.Y.Z.
#
# hakuX-lr es el core libretro de Xbox. Su release trae el binario YA COMPILADO
# (hakux-<ver>-aarch64.tar.gz): actualizar = subir pkgver + sha256 del PKGBUILD y
# reconstruir el paquete (que solo empaqueta ficheros). NO se compila el core.
#
# Uso:
#   tools/watch-hakux.sh            # una consulta y sale
#   tools/watch-hakux.sh --wait     # revisa cada 6 h (Ctrl+C para salir)
#
# El aviso va por ~/bin/avisar-telegram.sh si existe; si no, solo por stdout.
# Estado en ~/.local/state/hakux-watch.last (evita repetir el mismo aviso).
set -uo pipefail

REPO="portare-ch/hakuX-lr"
ROOT="$(cd "$(dirname "$0")/.." && pwd -P)"
# El PKGBUILD real vive en el arbol de build (packages/shared/libretro-hakux),
# no en el centro; el centro se mantiene como primera opcion si lo vendoriza.
# Se puede forzar con HAKUX_PKGBUILD=/ruta/al/PKGBUILD.
PKG="${HAKUX_PKGBUILD:-}"
if [ -z "$PKG" ]; then
  for cand in "$ROOT/packages/libretro-hakux/PKGBUILD" \
              "$ROOT/../pocknix-os/packages/shared/libretro-hakux/PKGBUILD" \
              "$ROOT/../os/packages/shared/libretro-hakux/PKGBUILD" \
              "$HOME/pocknix-odin3-project/pocknix-os/packages/shared/libretro-hakux/PKGBUILD"; do
    if [ -f "$cand" ]; then PKG="$cand"; break; fi
  done
  [ -n "$PKG" ] || PKG="$ROOT/../pocknix-os/packages/shared/libretro-hakux/PKGBUILD"
fi
STATE="${XDG_STATE_HOME:-$HOME/.local/state}/hakux-watch.last"
AVISA="$HOME/bin/avisar-telegram.sh"
INTERVALO=21600

[ "${1:-}" = "--wait" ] && { ESPERAR=1; [ -n "${2:-}" ] && INTERVALO="$2"; } || ESPERAR=0

consulta() {
  python3 - "$REPO" <<'PY'
import json, sys, urllib.request
repo = sys.argv[1]
try:
    req = urllib.request.Request("https://api.github.com/repos/%s/releases?per_page=15" % repo)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "calvos-hakux-watch")
    with urllib.request.urlopen(req, timeout=30) as x:
        rs = json.load(x)
except Exception as e:
    print("ERROR %s" % e); raise SystemExit(0)
for rel in rs:
    tag = rel.get("tag_name") or ""
    if not tag.startswith("linux-v"):
        continue
    ver = tag[len("linux-v"):]
    asset = next((a for a in rel.get("assets", []) if a["name"].endswith("-aarch64.tar.gz")), None)
    if asset:
        print("%s\t%s\t%s" % (ver, asset["name"], asset["browser_download_url"]))
        break
PY
}

pkgver="$(sed -n 's/^pkgver=//p' "$PKG" 2>/dev/null | head -1)"
if [ -z "$pkgver" ]; then
  echo "$(date '+%F %T') hakuX-lr: no se encontro pkgver en $PKG"
  exit 0
fi

# Version ya publicada en R2 (el paquete se construye y se sube a r2:pocknix/shared/)
r2ver=""
if command -v rclone >/dev/null 2>&1; then
  r2ver="$(timeout 30 rclone lsf r2:pocknix/shared/ 2>/dev/null \
    | sed -n 's/^libretro-hakux-\([0-9][^-]*\)-[0-9]\+-aarch64\.pkg\.tar\.xz$/\1/p' \
    | sort -V | tail -1)"
fi

salida="$(consulta)"
latest="$(printf '%s' "$salida" | cut -f1)"
asset="$(printf '%s' "$salida" | cut -f2)"
url="$(printf '%s' "$salida" | cut -f3)"

if [ -z "${latest:-}" ]; then
  echo "$(date '+%F %T') hakuX-lr: no se pudo consultar (${salida:-sin salida})"
  exit 0
fi

# Si el release ya esta en el PKGBUILD o ya se publico en R2, no avisar.
done_ver="$(printf '%s\n%s\n' "$pkgver" "${r2ver:-0}" | sort -V | tail -1)"
if [ "$(printf '%s\n%s\n' "$done_ver" "$latest" | sort -V | tail -1)" = "$done_ver" ]; then
  echo "$(date '+%F %T') hakuX-lr al día: $latest (PKGBUILD $pkgver, R2 ${r2ver:-sin datos}); nada que hacer"
  mkdir -p "$(dirname "$STATE")" 2>/dev/null || true
  printf '%s\n' "$latest" > "$STATE" 2>/dev/null || true
  exit 0
fi

prev="$(cat "$STATE" 2>/dev/null || true)"
if [ "$prev" = "$latest" ]; then
  echo "$(date '+%F %T') hakuX-lr: $latest ya avisado; nada que hacer"
  exit 0
fi
msg="hakuX-lr $latest disponible (paquete $pkgver). Core PREBUILT: $asset — subir pkgver/sha256 y reconstruir el paquete (no compilar). $url"
echo "$(date '+%F %T') $msg"
mkdir -p "$(dirname "$STATE")" 2>/dev/null || true
printf '%s\n' "$latest" > "$STATE" 2>/dev/null || true
[ -x "$AVISA" ] && "$AVISA" "$msg" >/dev/null 2>&1 || true
exit 0
