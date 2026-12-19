# Recomps Linux ARM — vigilante

`tools/check-recomps.py` consulta el catálogo público completo de RecompLauncher
(`https://recomplauncher.com/pc-catalog.json`, ~17 MB; **no** usar
`pc-catalog-web.json`, que no trae `assets`/`files`) y lista las apps con
`systems` que incluyen `linux` y cuyo asset Linux parece ARM.

Es stdlib-only: no depende de `requests` ni de paquetes externos.

## Uso

```bash
python3 tools/check-recomps.py --dry-run              # imprime, sin guardar ni enviar
python3 tools/check-recomps.py --json                 # informe como JSON
python3 tools/check-recomps.py --report /tmp/recomps.txt --all
python3 tools/check-recomps.py --notify               # guarda estado y avisa solo si hay cambios ARM
python3 tools/check-recomps.py --notify --env ~/peanuts-watch/telegram.env
python3 tools/check-recomps.py --notify --force       # prueba de envío (avisa aunque no haya cambios)
```

- `--dry-run`: **no** crea ni modifica `state.json` y **no** envía Telegram.
- `--all`: añade el listado completo de genéricos (por defecto solo se cuenta).
- `--json`: imprime solo JSON en stdout; los mensajes de estado van a stderr.
- `--report RUTA`: exporta el informe legible a un fichero.

## Estado y avisos

Estado por defecto: `~/.local/share/watch-recomps/state.json` (cambiable con
`--state DIR`). Guarda `updated`, el mapa de apps ARM (`id`, `tag`, asset
concreto y arch) y los ids genéricos vistos.

La primera ejecución sin estado crea la línea base **en silencio**. Con
`--notify`, se envía un mensaje a Telegram solo si:

- aparece una app ARM nueva (`arm64`/`armhf`),
- cambia su `tag`/archivo (o pasa de `arm64` a `armhf`),
- una app que estaba en `genericos` pasa a ARM.

Cambios irrelevantes del catálogo (p. ej. `updated`, downloads, descripción,
assets x86 o genéricos que siguen sin arquitectura) **no** generan aviso.
Credenciales: `TG_TOKEN`/`TG_CHAT` del entorno o de `~/peanuts-watch/telegram.env`.

**Timer futuro (no implementado aún):** cuando se decida vigilar diariamente,
programar `check-recomps.py --notify` con `cron`/systemd timer en el PC, sin
tocar dispositivos. Hoy se ejecuta a mano.

## Categorías

| Categoría | Criterio | Uso en la Portal aarch64 |
|---|---|---|
| `arm64` | nombre con `aarch64`/`arm64`/`armv8`, sin `macos`/`darwin`/`android`/`.apk`/`.dmg`/`.app.tar` | **Sí**, prioridad |
| `armhf` | `armhf`/`armv7`/`arm32`/`linux-arm` (sin ser arm64) | **No**: armhf de 32 bits no lo ejecuta nativamente un aarch64 de 64 bits |
| `sospechosos` | token ARM en nombre macOS/Android/`.app.tar`, o `files.linux` y `assets.linux` se contradicen | Revisar a mano |
| `genericos` | Linux sin token de arquitectura reconocible | Desconocido: puede ser portátil, x86 sin declarar o ARM sin marcar |
| x86 (ignorado) | `linux`, `linux32/64`, `x64`, `amd64`, `x86_64`, `i386`, `i686`, `x86` | Se descarta del informe |

Se muestra el nombre concreto de `files.linux.name` cuando existe; si no, se
usa la plantilla de `assets.linux`. Si hay ambos, manda el concreto (la
plantilla se conserva en el JSON como `template` para depurar).

## Caveats

- Un `.AppImage` ARM64 **puede necesitar FUSE** (`libfuse2`) en el sistema.
- Un `.flatpak` no es un ejecutable directo: hay que instalarlo con Flatpak y
  además existir para la arquitectura `aarch64`.
- En `armhf` no confiar: aunque el nombre diga `linux-arm`, suele ser 32 bits;
  la Portal no lo ejecuta sin capa de compatibilidad.
- Los genéricos sin arquitectura no son fiables: muchos `.tar.gz`/`AppImage` sin
  sufijo son x86_64 en la práctica. `--all` sirve para revisarlos.
- El catálogo cambia varias veces al día: los recuentos son una foto de `updated`.

## Modo deep: releases de GitHub vía proxy público

`--deep` consulta `https://recomplauncher.com/api/gh.php?repo=<owner>/<repo>`:
**no usa `api.github.com` ni tokens personales**. Solo repos con forma
`owner/repo`; GitLab/SourceForge/Forgejo/Codeberg se saltan.

```bash
python3 tools/check-recomps.py --deep --dry-run
python3 tools/check-recomps.py --deep --deep-scope linux --limit 15 --dry-run
python3 tools/check-recomps.py --deep --deep-scope all --json
python3 tools/check-recomps.py --deep --repo jorio/BillyFrontier --dry-run
python3 tools/check-recomps.py --deep --refresh-gh --dry-run
```

- `--deep-scope linux` (por defecto): solo repos de apps con `linux` en
  `systems`. `all`: todos los repos GitHub del catálogo (~1700; usar `--limit`).
- `--limit N`: consulta solo los primeros N repos ordenados; `--repo` consulta
  uno solo. **Ambos son de prueba**: no reemplazan la sección profunda del
  estado, para no disparar avisos falsos en la siguiente ejecución completa.
- Caché: `~/.local/share/watch-recomps/gh-cache/<owner>__<repo>.json`, TTL 6 h.
  Si falla la red se usa la caché aunque esté caducada (se marca `cache_vieja`).
  `--refresh-gh` ignora la caché. Un repo que falle no aborta el resto
  (concurrencia moderada, 4 hilos, reintentos y timeout).
- `--dry-run` no crea ni modifica `state.json` ni envía Telegram; **sí** puede
  escribir la caché de GitHub.

Clasificación de assets (se recorren hasta 30 releases y todos sus assets; se
guarda la release más reciente con match):

| Categoría | Criterio |
|---|---|
| `github_arm64` | `aarch64|arm64|armv8` y pista Linux (`linux`, `.appimage`, `.flatpak`, `.deb`, `.rpm`, `.tar.*`); sin `macos|darwin|android|.apk|.dmg|.app.tar` |
| `github_arm64_sospechoso` | token ARM sin pista Linux clara (p. ej. `.zip`) o nombre macOS/Android/`.app.tar` |
| `github_armhf` | `armhf|armv7|arm32|linux-arm` sin token arm64 |

Cada entrada guarda `tag`, asset principal, `browser_download_url`, repo y los
`id/nombre/juego` de las apps del catálogo que apuntan a ese repo. Se marca
`catalog_arm64` si el repo ya está en el ARM64 del catálogo; si no, `github_only`
(lo que falta en RecompLauncher y destaca el informe).

El estado guarda una sección `deep.repos`; la primera ejecución con deep sin
sección previa es silenciosa. Con `--notify` solo se avisa de altas/cambios de
`tag`/asset ARM de GitHub (`🆕GH`/`♻️GH`), nunca de ruido del catálogo.
