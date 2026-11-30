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
