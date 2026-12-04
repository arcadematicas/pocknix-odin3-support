#!/usr/bin/env bash
# preparar-release.sh — deja una release lista para Telegram: trocea la imagen en
# partes < 4 GB (3.984.588.800 B, la convención de siempre), escribe los checksums
# y publica el anuncio en el tema *releases* del grupo de CalvOS.
#
# Los ficheros NO se suben solos: a un mensaje del bot no se le pueden añadir
# adjuntos. El anuncio queda publicado y Fransis responde a él con las partes.
#
# Uso:
#   tools/preparar-release.sh                 imprime el anuncio sin enviarlo
#   tools/preparar-release.sh --publicar      lo envía al tema de releases
#   tools/preparar-release.sh --publicar --notas "cosa1; cosa2"
#
# Variables: POCKNIX_PART_SIZE (bytes; por defecto 3984588800 = 3,98 GB)

HERE="$(cd "$(dirname "$0")" && pwd)"
OS_DIR="${POCKNIX_OS_DIR:-$(cd "$HERE/../.." && pwd)/pocknix-os}"
[ -r "$OS_DIR/scripts/lib.sh" ] || { echo "no encuentro $OS_DIR/scripts/lib.sh (define POCKNIX_OS_DIR)" >&2; exit 2; }
# shellcheck source=/dev/null
source "$OS_DIR/scripts/lib.sh"

PART_SIZE="${POCKNIX_PART_SIZE:-3984588800}"
PUBLICAR=0
NOTAS=""
while [ $# -gt 0 ]; do
  case "$1" in
    --publicar) PUBLICAR=1; shift ;;
    --notas) NOTAS="$2"; shift 2 ;;
    -h|--help) sed -n '2,18p' "$0"; exit 0 ;;
    *) die "opción desconocida: $1" ;;
  esac
done

ZST="$( { ls -1t "${IMAGE_DIR}/${CALVOS_IMAGE_BASENAME:-calvos}-${SOC}"-*-sd.img.zst 2>/dev/null || true; } | head -1 )"
[ -n "${ZST}" ] || die "no hay imagen comprimida en ${IMAGE_DIR} — lanza antes 'make publish-image'"
BASE="$(basename "${ZST}")"
STAMP="$(printf '%s' "${BASE}" | sed -E 's/^[^-]+-[^-]+-([0-9]{8})-.*/\1/')"
HUMAN_DATE="$(date -d "${STAMP}" '+%d/%m/%Y' 2>/dev/null || echo "${STAMP}")"

need_tool split
need_tool sha256sum

if [ ! -f "${ZST}.part00" ] || [ "${ZST}" -nt "${ZST}.part00" ]; then
  log "troceando ${BASE} ($(du -h "${ZST}" | cut -f1)) en partes de $((PART_SIZE/1024/1024)) MiB"
  rm -f "${ZST}".part[0-9][0-9]
  split -b "${PART_SIZE}" -d --numeric-suffixes=0 --suffix-length=2 "${ZST}" "${ZST}.part"
  ok "partes creadas"
else
  log "las partes ya están al día"
fi

PARTS=( "${ZST}".part[0-9][0-9] )
log "escribiendo checksums"
( cd "${IMAGE_DIR}" && sha256sum "$(basename "${ZST}")".part[0-9][0-9] \
    > "$(basename "${ZST}")-SHA256SUMS.txt" )
SHAFILE="${ZST}-SHA256SUMS.txt"
FULL_SUM="$(sha256sum "${ZST}" | cut -d' ' -f1)"

{
  printf '<b>CalvOS · %s</b>\n' "${HUMAN_DATE}"
  printf '%s-%s · %s comprimida\n\n' "${CALVOS_IMAGE_BASENAME:-calvos}" "${SOC}" "$(du -h "${ZST}" | cut -f1)"

  printf '<b>Partes</b> — %d, máximo %d MiB cada una\n' "${#PARTS[@]}" "$((PART_SIZE/1024/1024))"
  for p in "${PARTS[@]}"; do
    printf '· <code>%s</code> · %s\n' "$(basename "$p")" "$(du -h "$p" | cut -f1)"
  done

  printf '\n<b>sha256 del fichero completo</b>\n<code>%s</code>\n' "${FULL_SUM}"

  printf '\n<b>sha256 por parte</b>\n'
  ( cd "${IMAGE_DIR}" && sha256sum "$(basename "${ZST}")".part[0-9][0-9] ) \
    | awk '{ n=split($2,a,".part"); printf "· part%s: <code>%s</code>\n", a[2], $1 }'

  if [ -n "${NOTAS}" ]; then
    printf '\n<b>Cambios</b>\n'
    IFS=';' read -ra N <<<"${NOTAS}"
    for n in "${N[@]}"; do printf '· %s\n' "$(echo "$n" | sed 's/^ *//')"; done
  fi

  printf '\n<b>Descargar y comprobar</b>\n'
  printf '<code>cat %s.part* &gt; img.zst\nsha256sum img.zst</code>\n' "${BASE}"
  printf 'Debe coincidir con el sha256 de arriba.\n'

  printf '\n<b>Flashear</b>\n'
  printf '<code>zstd -d -c img.zst | sudo dd of=/dev/sdX bs=4M status=progress oflag=sync</code>\n'

  printf '\n<i>Las partes y el SHA256SUMS van adjuntos en la respuesta a este mensaje.</i>'
} > /tmp/anuncio-release.html

echo "──────────────────────────────────────────────"
cat /tmp/anuncio-release.html
echo
echo "──────────────────────────────────────────────"
echo "partes: ${#PARTS[@]} | checksums: $(basename "${SHAFILE}")"

if [ "${PUBLICAR}" = 1 ]; then
  AQUI="$(dirname "$0")"
  MID="$("${AQUI}/calvos-tg.sh" --releases --pin "$(cat /tmp/anuncio-release.html)" | tail -1)"
  [ -n "${MID}" ] || die "no se pudo publicar el anuncio"
  ok "anuncio publicado y fijado (mensaje ${MID})"
  # Los checksums sí caben en la Bot API (50 MB): van adjuntos como respuesta.
  "${AQUI}/calvos-tg.sh" --releases --reply "${MID}" -f "${SHAFILE}" \
    "SHA256SUMS de $(basename "${ZST}")" >/dev/null \
    && ok "checksums adjuntos en la respuesta" \
    || warn "no se pudieron adjuntar los checksums (súbelos a mano)"
  log "responde a ese mensaje con: ${BASE}.part*"
else
  warn "no publicado (añade --publicar)"
fi
