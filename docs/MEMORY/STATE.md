# STATE — CalvOS / AYN Odin 3 / DeckStation

**Actualizado:** 2026-12-02 (noche). Es la única página de estado; el diario largo es
`~/.opencode_memory.md` y el histórico está en el archivo de 800 KB.

## Máquinas

- **Portátil** `cachyos-ultrabook` — 192.168.4.25 / Tailscale 100.86.246.79. OpenCode; **no**
  tiene árbol editable: solo el espejo `~/.local/share/pocknix-mirror` (read-only) y clones
  locales (`~/deckstation-arm`). Secretos en `~/.config/calvos-secrets.env` (600).
- **PC** `cachyos-x8664` — 192.168.4.60. Árbol único `~/pocknix-odin3-project`:
  `pocknix-os` (se compila), `pocknix-odin3-support` (el centro) y `pocknix-os-upstream`.
  SSH alias `pc-local`. Secretos en su `~/.config/calvos-secrets.env` (600).
- **Odin** `calvos` — 192.168.4.22 / Tailscale 100.92.187.6. Usuario `deck`; DeckStation en
  `/opt/deckstation`; el 16TB está montado en el PC. **No comprobar on/off ni versiones si el
  usuario ya lo dice**; se apunta aquí.

## Odin (último validado)

- Kernel **`7.2.15-14`**: parche `2606` que capa `RX_RX0/RX_RX1 Digital Volume` a **84 (0 dB)**
  en `ayn,odin3`/`ayn,odin3portal`, más `0089` (reset del WCD939x sin trimear).
- BSP **`0.2.0-68`**: UCM con `HP Digital Playback Volume` → `RX_RX0/RX_RX1 Digital Volume`.
- Audio: **0089 resolvió los cortes**; replugs OK. El sink expone `HW_VOLUME_CTRL`, pero
  **PipeWire 1.6.11 sigue moviendo el nodo en software**; el `HP Digital` interno de la UCM no
  es el slider. La ganancia de PA no manda con el compander. `pocknix-hph-level` usa numids
  viejos → **retirar en BSP 69**; el audio queda como está.
- DeckStation/Panel: Hooandee **0.101.1**; MAKO arm64 **`Ken5998/mako-arm64 v0.1.0`**
  (Renderer **v5.0.0 arm64**); `pocknix-decky` vendoriza Panel **0.76.0** + MAKO **3.2.0 x86**
  → actualizar; `pocknix-control` (CalvOS Control) ya detecta MAKO v5; PR **#1524** abierto.
- **Vita3K**: AppImage aarch64 build **4492** en `~/Descargas`, la UI arranca; faltan firmware
  (`PSVUPDAT.PUP`, del usuario) y juegos.
- **ARMSX2 3.0.1**: AppImage Linux arm64 publicado; el `updater/git.txt` de DeckStation ya
  apunta a `ARMSX2/ARMSX2`; falta instalar/probar.

## PC / repos

- `pocknix-odin3-support`: **`e776430`** (BSP 68) pusheado; `docs/MEMORY` nuevo.
- `pocknix-os`: commit **`dd47068c`** (kernel -14 + BSP) en `arcadematicas/pocknix-os` rama
  `lepton`; el paquete `linux-pocknix-sm8750-7.2.15-14` está en `build/localrepo/sm8750`.
  `AGENTS.md` del árbol: `e8e34aab`.
- Memoria/AGENTS: `a765762` (support: STATE/NEXT/techContext/INDEX + reglas), `77c7422`
  (DeckStation AGENTS). El espejo del portátil incluye `docs/MEMORY`, `docs/INDEX.md` y
  `AGENTS.md`; el project-root `AGENTS.md` es symlink al del soporte.
- Docs MAKO: `20f72fd` (MAKO/panel 0.101.1 y parche ARM rebasado; MAKO-AARCH64 histórico).
- MAKO/Panel: support `74b6a01` (decky 76 + system-overlay 16), `534e550` (mako-check
  vendorizado), `7111c7e` (docs), `44063ee` (memoria); pocknix-os `34285976` (decky 76),
  `9f41f93e` (overlay 16), `b3dd52b5` (rootfs con el parche), `7bc798a5` (Turnip devel
  MR!46796).
- **Zelda 3 HD**: fork `arcadematicas/zelda3` (padre `ghost19880/zelda3`), rama por defecto
  `linux-hd` (`03c5c89`): build Linux x86_64/aarch64, `build-linux-arm64.sh` + `Dockerfile.arm64`,
  `zelda3.ini` ES/HD. Sin ROM/assets (gitignore). Release `linux-hd-2026.12.02` con ambos
  binarios. El PAT fino de `git` no crea repos; el fork se hizo con el OAuth de `gh` del PC.
- Chivatos: `vigilar-releases`, `revisar-upstream`, `mako-check` y `vigia-odin-sync` (todos
  en el PC). El 02/12 corrieron **antes de que hubiera red** tras el arranque: `watch-releases`
  falló MAKO/Hooandee (`URLError`) y `upstream-tracker` falló MAKO/pocknix #81/Skyward #18;
  el Telegram salió parcial. **Fix pendiente**: `espere-red.sh` + `After=network-online.target`
  y reenvío con `--force`.

## En curso (02/12 tarde)

- **Chivato**: `~/bin/espere-red.sh` + `Wants/After=network-online.target` + `ExecStartPre` en
  `vigilar-releases`, `revisar-upstream`, `mako-check`, `vigia-odin-sync`, `bots-vigia` y los
  system `vigilar-peanuts`/`vigilar-deckard`; `watch-releases --force`, `mako-check` y
  `upstream-tracker` relanzados; Telegram OK (mensajes 225-227).
- **MAKO/Panel/BSP**: paquetes **construidos y verificados** en `/tmp/opencode/stage`:
  `pocknix-bsp-sm8750-0.2.0-69` (47 MB, 0 referencias a hph-level),
  `pocknix-decky-0.1.0-76` (38 MB, Panel 0.101.1) y
  `pocknix-system-overlay-0.1.0-16` (104 MB, parche MAKO con `VERSION5_ARM`). SHA256SUMS
  relativo. `mako-check` valida contra el Panel vendorizado (main solo aviso).
- **Turnip**: Mesa **MR!46796** (UBWC/3D CS) **mergeado**; `pocknix-turnip-arm` con
  `_develcommit=be1c9063` y paquete `20261202` en build (8 Mesas). Watcher
  `/tmp/opencode/turnip-watch.sh` (PID 286089): al terminar lo deja en stage y manda **un**
  resumen; si falla, otro con el motivo.
- **RP5 preview**: target `sm8250` **preparado**, pero **el build no se lanza ahora**: se
  compila junto al Odin solo en la release (`tools/build-both.sh`, `DEVICES="sm8750 sm8250"`).
  La imagen RP5 saldrá como preview; kernel/BSP/firmware de Pocknix, sin parches sm8750.
  Listas con `pocknix-decky` 77/`pocknix-system-overlay`/`pocknix-branding`; perfil
  `retroid_pocket_5`; `docs/RP5-CALVOS.md`.
- **Watcher Odin**: `/tmp/opencode/odin-watch.sh` (PID 235595) comprueba cada 60 s hasta 6 h;
  cuando aparezca la Odin ejecuta `/tmp/opencode/install-odin.sh` (modo trabajo, copia,
  `pacman -U`, retira hph-level, aplica el parche del Panel) y avisa por Telegram.
- **Odin**: offline desde ~13:00 (último aviso 27m); sin USB/ADB; la /22 solo tiene PC y
  portátil. No se pudo poner en modo trabajo a mano; lo hará el watcher al volver.
- **Kernel -15**: el árbol de `pocknix-os` tiene WIP sin commitear (0620-0624/2170/2171 en
  `.disabled`, 2114/2115/2161 nuevos, DTS/HiFi); **NO tocar sin revisar**. Faltan ROCKNIX
  #3680/#3655, Armada 0090/0091 y Turnip MR!46796.

## Bloqueos

- **AM2R nativo**: falta `AM2R_11.zip` (el 1.5 español no vale); el launcher/runtime ARM ya
  pasan el compatibility check.
- **Condemned 2 nativo**: falta el Title Update; el recomp de Windows ya usa la carpeta `Assets`.
- **Peanuts Linux**: el release 0.1.10 es solo APK; el PR #130 (AppImage aarch64) sigue
  open/dirty y sin review de `igawa6`.
- **Vita3K**: firmware y juegos son del usuario; no se empaquetan.

## Última validación

- 02/12: kernel -14/BSP 68 instalados; 0089 y audio; replugs; Vita3K UI; MAKO arm64 v5.0.0
  y Panel 0.101.1 confirmados; chivato con carrera de red.
- 02/12 (noche): **Zelda 3 HD** — build Linux x86_64, **Windows 844f8ca** (launcher 1.8.2) y
  **Linux aarch64** (Debian arm64, glibc máx. 2.35, SDL2) en la misma carpeta, compartiendo
  `msu/`, `sprites-gfx/`, `saves/` y `zelda3_assets.dat` de 761.116 B (es+it). Borrados los `_1`
  (~800 MB). Windows (Wine) y x86_64 (Xvfb) validados; aarch64 renderiza bajo qemu, pendiente
  de la Odin.
