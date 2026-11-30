#!/bin/bash
# calvos-tg — publica en el grupo de Telegram de CalvOS (foro con temas).
#
# Uso:
#   calvos-tg "texto"                  al hilo de changelogs (por defecto)
#   calvos-tg --releases "texto"       al hilo de releases/builds
#   calvos-tg -f fichero "texto"       mensaje + documento (builds)
#   calvos-tg -t 14 "texto"            a un hilo concreto
#   calvos-tg --diario "texto"         entrada de changelog con fecha
#   echo "texto" | calvos-tg
#
# Credenciales: ~/.config/calvos-telegram.env
#   CALVOS_TG_TOKEN=...            CALVOS_TG_CHAT=-100...
#   CALVOS_TG_THREAD_CHANGELOG=84  CALVOS_TG_THREAD_RELEASES=14
set -uo pipefail
ENV="${CALVOS_TG_ENV:-$HOME/.config/calvos-telegram.env}"
[ -r "$ENV" ] || { echo "falta $ENV (mira docs/TELEGRAM-GRUPO.md)" >&2; exit 2; }
# shellcheck disable=SC1090
. "$ENV"
[ -n "${CALVOS_TG_TOKEN:-}" ] && [ -n "${CALVOS_TG_CHAT:-}" ] || { echo "faltan CALVOS_TG_TOKEN o CALVOS_TG_CHAT" >&2; exit 2; }

DIARIO=0; FILE=""
THREAD="${CALVOS_TG_THREAD_CHANGELOG:-${CALVOS_TG_THREAD:-}}"
while [ $# -gt 0 ]; do
  case "$1" in
    --diario) DIARIO=1; shift ;;
    --releases|--builds) THREAD="${CALVOS_TG_THREAD_RELEASES:-}" ; shift ;;
    --changelog) THREAD="${CALVOS_TG_THREAD_CHANGELOG:-}" ; shift ;;
    -t|--thread) THREAD="$2"; shift 2 ;;
    -f|--file) FILE="$2"; shift 2 ;;
    -h|--help) sed -n '2,20p' "$0"; exit 0 ;;
    *) break ;;
  esac
done
MSG="${1:-$(cat)}"
[ -n "$MSG" ] || { echo "uso: calvos-tg [--releases|--diario] [-f fichero] \"texto\"" >&2; exit 1; }
[ "$DIARIO" = 1 ] && MSG="$(date '+%d/%m/%Y') — $MSG"

API="https://api.telegram.org/bot${CALVOS_TG_TOKEN}"
if [ -n "$FILE" ]; then
  [ -r "$FILE" ] || { echo "no puedo leer $FILE" >&2; exit 1; }
  RESP=$(curl -s -m 120 -F "chat_id=${CALVOS_TG_CHAT}" \
              ${THREAD:+-F "message_thread_id=${THREAD}"} \
              -F "caption=${MSG}" -F "document=@${FILE}" -F "parse_mode=HTML" "$API/sendDocument")
else
  RESP=$(curl -s -m 30 -X POST "$API/sendMessage" \
              --data-urlencode "chat_id=${CALVOS_TG_CHAT}" \
              --data-urlencode "text=${MSG}" \
              --data-urlencode "parse_mode=HTML" \
              --data-urlencode "disable_web_page_preview=true" \
              ${THREAD:+--data-urlencode "message_thread_id=${THREAD}"})
fi
if printf '%s' "$RESP" | grep -q '"ok":true'; then exit 0; fi
echo "ERROR al publicar:" >&2; printf '%s\n' "$RESP" | head -c 400 >&2; exit 1
