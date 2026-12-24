# techContext — comandos, rutas y presupuesto de tokens

## Acceso

- **PC**: `ssh pc-local` (192.168.4.60, `fransis`). Sudo:
  `printf '%s\n' "$PC_SUDO" | sudo -S ...` con `PC_SUDO` de
  `~/.config/calvos-secrets.env` (600). No imprimir el valor.
- **Portal (ÚNICO device)**: `sshpass -p "$ODIN_PASS" ssh -o StrictHostKeyChecking=no \
  -o UserKnownHostsFile=/tmp/opencode/ucm/kh_portal deck@192.168.4.26`
  (o Tailscale `100.126.142.62`). `ODIN_PASS` del secret. La clave del PC no está
  autorizada en la Portal; usar contraseña. Sudo en la Portal: `pocknix`.
  **NO hay más device**: el antiguo "Odin" (192.168.4.22) ya no existe; solo está la
  AYN Odin 3 Portal (SM8750). Ignorar referencias viejas a "la Odin".
- **Odin display** (AppImage/UI): `XDG_RUNTIME_DIR=/run/user/1001 DISPLAY=:1
  DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1001/bus
  APPIMAGE_EXTRACT_AND_RUN=1 QT_QPA_PLATFORM=xcb`.
- **Modo trabajo Odin**: `sudo calvos-work-mode on|off|status` (baja perfil, apaga
  pantalla, inhibe suspensión; `off` restaura).

## Build (PC)

- `cd ~/pocknix-odin3-project/pocknix-os`
- `DEVICE=sm8750 sudo make kernel` → log `/tmp/kernel-*.log`; luego
  `DEVICE=sm8750 PKG=linux-pocknix-sm8750 sudo make packages`.
- BSP: `DEVICE=sm8750 PKG=pocknix-bsp-sm8750 sudo make packages`.
- Paquetes en `build/localrepo/sm8750/`. Instalar en la Odin con
  `sudo pacman -U --noconfirm ...`; el post_install reconstruye `/flash/KERNEL`.
- Parches de kernel: `kernel/sm8750/patches/<subdir>/` (p. ej. `26-audio`).
  UCM/BSP: `devices/sm8750/packages/pocknix-bsp-sm8750/` y
  `pocknix-odin3-support/packages/pocknix-bsp-sm8750/`.

## DeckStation / panel (Odin)

- `/opt/deckstation/Apps/<Emu>/`; `scripts/deploy-lanzar-sh.sh`,
  `scripts/deckstation-configs.sh`; plugins en `~/homebrew/plugins`.
- Panel de Control/MAKO: `~/.local/share/panel-de-control/mako/5/bin/mako-launch`;
  caché de upscalers en `~/homebrew/settings/Panel de Control/upscalers/cache/`.
- Descargas: `~/Descargas/`.

## Chivatos / Telegram

- Timers del PC: `vigilar-releases`, `revisar-upstream`, `mako-check`,
  `vigia-odin-sync`, `vigilar-qualcomm` (usuario) y `vigilar-peanuts`,
  `vigilar-deckard` (sistema).
- Scripts: `~/watch-releases/watch-releases.py`, `tools/upstream-tracker.py`,
  `tools/check-upstream-daily.sh`, `tools/check-qualcomm.py`; estados en
  `~/.local/share/upstream-tracker/` y `~/.local/share/watch-qualcomm/`.
- Qualcomm/Snapdragon: `docs/QUALCOMM-WATCH.md` (repos GitHub qualcomm-linux/qualcomm
  y CodeLinaro msm-5.15 + grupo clo/la/kernel).
- Telegram: `~/peanuts-watch/telegram.env` y `~/.config/calvos-telegram.env`
  (600); publicar con `tools/calvos-tg.sh`.
- **Regla de uso**: solo resúmenes de bloque al tema 84 (arreglado/añadido/pendiente); nada de
  estados intermedios, "voy a...", disculpas ni conversación. Máximo 1 mensaje al cerrar un
  bloque; si no hay nada cerrado, no se manda. No duplicar a mano lo que ya manda el chivato.

## Mirror / git

- PC: `~/pocknix-odin3-project/{pocknix-os,pocknix-odin3-support,pocknix-os-upstream}`.
- Portátil: `~/.local/share/pocknix-mirror` (read-only) y
  `~/bin/pocknix-mirror-sync.sh`.
- `pocknix-odin3-support` → `arcadematicas/pocknix-odin3-support` (master).
- `pocknix-os` → `origin` `shuuri-labs/pocknix-os` (solo fetch) y
  `arcadematicas` (push; rama de trabajo actual `lepton`).
- DeckStation ARM → `stshunz/deckstation-arm`; clon local `~/deckstation-arm`.

## Presupuesto de tokens (reglas)

- Al empezar: `docs/MEMORY/STATE.md` + `NEXT.md` + `techContext.md`, el
  `AGENTS.md` y `docs/INDEX.md`. **No** leer el `.opencode_memory.md` entero ni el
  archivo de 835 KB.
- Usar `rg`, `sed -n`, `git log -1 --format`, `git diff --stat`; no `find /`, no
  `cat` de más de ~200 líneas, no recorrer los 16TB.
- No repetir `pacman -Q`, `uname`, `git status` ni `ping/ssh` si el `STATE` lo
  dice; no reconsultar GitHub si `docs/UPSTREAM-TRACKER.md` o el chivato ya
  tienen el dato.
- Preguntar una vez lo que no esté en `STATE`/`techContext` y apuntarlo.
- Subagentes solo si son independientes y hay cuota; si la cuota gratuita está
  agotada, hacerlo a mano.

## Secretos

- `~/.config/calvos-secrets.env` (600) en cada máquina:
  `ODIN_PASS`, `PC_SUDO`. **Nunca** en el repo, `AGENTS.md` ni `docs/MEMORY`.
