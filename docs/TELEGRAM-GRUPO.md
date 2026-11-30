# Grupo de Telegram de CalvOS

Grupo: https://t.me/+Pz1kfKX8UZs0OWE0
Uso: diario/changelog del proyecto y publicación de builds oficiales.

## Datos ya configurados (30/11/2026)

| | |
|---|---|
| Bot | **@c4lv0sbot** (admin del grupo, creado con @BotFather) |
| `chat_id` | `-1003987878953` |
| Foro | sí; dos temas usados por el bot |
| Tema **changelogs** | **84** (`CALVOS_TG_THREAD_CHANGELOG=84`) |
| Tema **releases** | **14** (`CALVOS_TG_THREAD_RELEASES=14`) |
| Config | `~/.config/calvos-telegram.env` (chmod 600) en portátil y en el PC |

Publicar:

```bash
tools/calvos-tg.sh --diario "texto"          # changelogs (con fecha)
tools/calvos-tg.sh "texto"                   # changelogs
tools/calvos-tg.sh --releases "texto"        # releases
tools/calvos-tg.sh --releases -f build.zst "build 2026-12-01"
tools/calvos-tg.sh -t 14 "texto"             # a un tema concreto
```

Funciona desde los dos equipos. Pendiente: engancharlo a `make publish-image` para que la build se
anuncie sola en releases con el `.zst` y el `SHA256SUMS`.

## Flujo de release (imagen → partes → anuncio)

Todo va a Telegram; en R2 no se publican imágenes (ocupan demasiado).

```bash
DEVICE=sm8750 make sd-image        # construye build/image/sm8750/pocknix-sm8750-sd.img
DEVICE=sm8750 make publish-image   # comprime a .zst fechado + .sha256 (sin remoto: no sube)
DEVICE=sm8750 make release         # trocea en <4 GB, checksums y MUESTRA el anuncio
DEVICE=sm8750 make release ARGS=--publicar   # lo publica en el tema releases
```

`make release` deja en `build/image/sm8750/`:

- `pocknix-sm8750-AAAAMMDD-sd.img.zst.part00…` — partes de **3.984.588.800 B** (3,98 GB, la
  convención de siempre; cabe en el límite de 4 GB de Telegram)
- `pocknix-sm8750-AAAAMMDD-sd.img.zst-SHA256SUMS.txt` — checksums de todas las partes

y publica un mensaje con: fecha, tamaño, lista de partes, **sha256 del fichero completo**, sha256 de
cada parte, cómo unirlas (`cat …part* > img.zst`), cómo comprobarlas y cómo flashear.

**Los ficheros no se suben solos**: a un mensaje de un bot no se le pueden añadir adjuntos. El
anuncio queda publicado y Fransis **responde a ese mensaje** con las partes.

El anuncio se **fija** automáticamente en el tema (el anterior deja de estarlo) y el bot adjunta el
`SHA256SUMS` como respuesta, que sí cabe en el límite de 50 MB de la Bot API.

Opcional: `ARGS="--publicar --notas \"kernel 7.2.15-12; audio 0087/0088; DTB HBR3\""` añade la lista
de cambios al anuncio.

## Cierre del día

`tools/cierre-dia.sh` resume lo del día (commits del repo de soporte, paquetes construidos en
`build/localrepo`, pendientes nuestros del tracker) y lo publica en changelogs con la fecha.

```bash
tools/cierre-dia.sh --dry-run   # ver lo que saldría
tools/cierre-dia.sh             # publicar (si no hay entrada ya)
tools/cierre-dia.sh --forzar    # publicar aunque no haya cambios
```

Timer de usuario en el PC: `calvos-cierre-dia.timer`, **21:00** con `Persistent=true` (si el PC
estaba apagado, se lanza al encender). Marca por día en `~/.local/state/calvos-tg/` para no
duplicar.
