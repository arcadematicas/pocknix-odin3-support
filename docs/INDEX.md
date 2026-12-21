# INDEX — dónde está cada cosa (Pocknix / Odin 3 / DeckStation)

Actualizado: 2026-12-11. Si el tema está aquí, abre el documento/commit indicado;
no busques en el archivo de 835 KB ni en la API salvo que falte.

## Odin 3 / Portal

- `docs/ODIN3-PORTAL.md`: estado, checklist de recepción y comparación con Armada/Batocera/ROCKNIX.
- `docs/BATOCERA-44-ODIN3.md`: fixes de Odin en Batocera 44 (30 Hz/OpenABL, rmtfs, apagado).
- `docs/OLED-CARE-2026-12.md`: OLED care en escritorio y modo juego (wayland-1, overlay de gamescope, daemon).
- `docs/SHUURI-SD-20261213.md`: diagnóstico/reparación de la SD Shuuri (Odin 3) que se quedaba negra.
- `docs/SYNCTHING.md`: sincronización PC↔Odin, carpetas y avisos.

## Memoria y arranque

- Estado vivo: `docs/MEMORY/STATE.md`.
- Cola: `docs/MEMORY/NEXT.md`.
- Comandos/rutas/tokens: `docs/MEMORY/techContext.md`.
- Reglas del proyecto: `AGENTS.md` (raíz del soporte). Índice global del PC:
  `/home/fransis/AGENTS.md`.
- Diario: `~/.opencode_memory.md` (solo cabecera + sección); histórico:
  `~/.opencode_memory.archive-20261201.md`.

## Audio / UCM / auriculares

- `docs/AUDIO-SERIE-ARMADA-20261129.md` (0087–0089, pruebas, plan UCM).
- `docs/AUDIO-ZUMBIDO-20261126.md`, `docs/AUDIO-AURICULARES-20261022.md`,
  `docs/AUDIO-ARMADA-ANALISIS.md`.
- Commits: `ad1baac3` (0089, kernel -13), `dd47068c` (kernel -14 + 2606),
  `e776430` (BSP 68, UCM `HP Digital`).
- Parches: `kernel/sm8750/patches/26-audio/2605`, `2606`.

## Kernel / build / suspensión

- `docs/KERNEL-BUILD-TRAMPAS.md`, `docs/SUSPEND-WIFI-20261130.md`,
  `docs/SUSPEND-REGRESION-2026-11-25.md`.
- Scripts: `pocknix-os/scripts/build-kernel.sh`, `build-packages.sh`.
- Hecho: Mesa **MR!46796** (Turnip UBWC/3D CS) mergeado; devel pin `be1c9063`; paquete
  `20261202` (build/watcher).
- Pendiente: ROCKNIX #3680 (UCSI/DP), #3655 (ADSP suspend), Armada 0090/0091.

## Dock / DisplayPort

- `docs/DOCK-AUDIO-TEST.md`; Armada #298 (audio DP), #755/#949/#950;
  ROCKNIX #3680; Armada #992 (DSC).

## DeckStation ARM

- Local: `/home/fransis/deckstation-arm/` (AGENTS.md, README,
  CAMBIOS-REALIZADOS.md, docs/CORES.md).
- Odin: `/opt/deckstation/`; `updater/git.txt`; `configs/es-de`.
- Vita3K: `configs/vita3k`, sistema `psvita`, `Apps/Vita3K`; el AppImage se
  descarga del Updater.

## MAKO / Panel de Control / frame-gen

- `docs/MAKO-AARCH64.md`, `docs/FRAME-GEN-ARM.md`.
- Hooandee Panel de Control 0.101.1; commit `a6075eb`; PR #1524 (nuestro).
- MAKO arm64: `Ken5998/mako-arm64` v0.1.0, `MAKO-Renderer-v5.0.0-linux-arm64`.
- `pocknix-decky`: `packages/shared/pocknix-decky/` (Panel 0.76.0 + MAKO
  3.2.0 + `mako-aarch64.patch` + `pocknix-control`).

## Apps / multimedia

- `docs/WTUNE.md`: WTune (reproductor de chiptunes) en AppImage ARM64, paquete `wtune-bin`
  y entrada en Pocknix Store (publicado en `[pocknix-shared]`, 21/12/2026).

## Peanuts / ReTri / juegos

- Peanuts: `docs/guias/PEANUTS.md`; PR #130; issue #103; `calvos-peanuts`.
- ReTri: `docs/RETRI-ARM-20261128.md`; issue #143; v0.2.0.
- SkywardRecomp: issue #19; v0.8.6.
- AM2R: `/home/deck/AM2ARM-launcher/` (Odin); falta `AM2R_11.zip`.
- Condemned 2: `/run/media/fransis/ROMS16TB/decomps/ Condemned 2 Blood Shot/`;
  el recomp de Windows usa `Assets/`; el nativo necesita el TU.

## Upstream / chivatos / Telegram

- `docs/UPSTREAM-TRACKER.md` (PRs/issues ajenos).
- `docs/BACKLOG.md` (pendientes del proyecto).
- Chivato: `~/watch-releases/watch-releases.py`, `tools/upstream-tracker.py`,
  `tools/check-upstream-daily.sh`, `tools/check-qualcomm.py`; timers del PC.
- Qualcomm / Snapdragon: `docs/QUALCOMM-WATCH.md` (GitHub qualcomm-linux/qualcomm + CodeLinaro).
- Telegram: `tools/calvos-tg.sh`; `~/.config/calvos-telegram.env`.

## Retroid Pocket 5 (preview)

- `docs/RP5-CALVOS.md`: target `sm8250`, capa CalvOS + kernel/BSP/firmware Pocknix.
- `tools/build-both.sh`: build Odin `sm8750` + RP5 `sm8250`; `POCKNIX_EMULATION=1`.
- Listas: `devices/sm8250/packages.list` (pocknix-decky 77, system-overlay, branding) y
  `devices/sm8750/packages.list` (misma capa CalvOS en la imagen del Odin).
- Panel: perfil `retroid_pocket_5` en `device_profiles.py`.

- [Odin 3 Portal — extracción Android 15](ODIN3-PORTAL-ANDROID-DUMP.md)
