#!/usr/bin/env bash
# cierre-dia.sh — resumen del día para el tema *changelogs* de CalvOS.
#
# Mira qué se hizo hoy (commits del repo de soporte, paquetes construidos y
# pendientes del tracker), monta un mensaje corto y lo publica con calvos-tg.
# Si no hubo nada, no publica. Una entrada por día (marca en ~/.local/state).
#
# Uso:
#   tools/cierre-dia.sh              publica si hay algo nuevo
#   tools/cierre-dia.sh --forzar     publica aunque ya haya entrada o no haya cambios
#   tools/cierre-dia.sh --dry-run    lo imprime sin publicar
set -uo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
OS_DIR="${POCKNIX_OS_DIR:-$(cd "$HERE/../.." && pwd)/pocknix-os}"
SUPPORT="$(cd "$HERE/.." && pwd)"
TODAY="$(date +%F)"
STAMP_DIR="${XDG_STATE_HOME:-$HOME/.local/state}/calvos-tg"
STAMP="$STAMP_DIR/diario-$TODAY"
FORZAR=0; DRY=0
for a in "$@"; do
  case "$a" in
    --forzar) FORZAR=1 ;;
    --dry-run) DRY=1 ;;
    -h|--help) sed -n '2,14p' "$0"; exit 0 ;;
  esac
done
mkdir -p "$STAMP_DIR"
if [ -e "$STAMP" ] && [ "$FORZAR" = 0 ]; then
  echo "ya hay entrada de hoy ($TODAY); usa --forzar"; exit 0
fi

# --- commits de hoy en el repo de soporte ---
COMMITS="$(git -C "$SUPPORT" log --since="$TODAY 00:00" --pretty='· %s' 2>/dev/null | head -8)"

# --- paquetes construidos hoy ---
PKGS="$(find "$OS_DIR/build/localrepo" -maxdepth 2 -name '*.pkg.tar.xz' -newermt "$TODAY 00:00" \
          -printf '%f\n' 2>/dev/null | sed -E 's/-[0-9][^-]*-[^-]*-[a-z0-9_]+\.pkg\.tar\.xz$//' | sort -u | head -10)"

# --- pendientes nuestros en el tracker ---
PEND="$(grep -c '| \*\*nosotros\*\* |' "$SUPPORT/docs/UPSTREAM-TRACKER.md" 2>/dev/null || echo 0)"

if [ -z "$COMMITS" ] && [ -z "$PKGS" ] && [ "$FORZAR" = 0 ]; then
  echo "sin novedades hoy; no se publica"; exit 0
fi

MSG="<b>Cierre del día · $(date '+%d/%m/%Y')</b>"
[ -n "$PKGS" ] && MSG+=$'\n\n<b>Construido</b>\n'"$(printf '%s\n' "$PKGS" | sed 's/^/· /')"
[ -n "$COMMITS" ] && MSG+=$'\n\n<b>Commits</b>\n'"$COMMITS"
[ "$PEND" -gt 0 ] 2>/dev/null && MSG+=$'\n\n<i>Pendientes de nosotros: '"$PEND"' en el tracker.</i>'
MSG+=$'\n\n<i>Detalle en UPSTREAM-TRACKER y docs/.</i>'

if [ "$DRY" = 1 ]; then
  printf '%s\n' "$MSG"
  exit 0
fi

"$HERE/calvos-tg.sh" --diario "$MSG" || { echo "no se pudo publicar" >&2; exit 1; }
touch "$STAMP"
echo "publicado en changelogs ($TODAY)"
