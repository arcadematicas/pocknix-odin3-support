# NEXT — cola de trabajo (2026-12-02)

Orden acordado con Fransis. Se lee al empezar; se actualiza al cerrar cada bloque.

1. ✅ **Chivato** (hecho 02/12): `ExecStartPre=/home/fransis/bin/espere-red.sh` +
   `After/Wants=network-online.target` en `vigilar-releases`, `revisar-upstream`,
   `mako-check` y `vigia-odin-sync` (y `vigilar-peanuts`/`vigilar-deckard` de sistema).
   Reejecutar `watch-releases.py --notify --force` y `mako-check`; informe de MAKO v0.1.0,
   Hooandee 0.101.1/`a6075eb`, ARMSX2 3.0.1 y Syluxium.

2. 🔄 **`pocknix-decky` / Panel / MAKO** (02/12: `pocknix-decky` 0.1.0-76 y
   `pocknix-system-overlay` 0.1.0-16 construidos y en `/tmp/opencode/stage`; el watcher los
   instalará cuando vuelva la Odin):
   - Hooandee Panel de Control **0.101.1** (release 01/12, commit `a6075eb`) y
     **MAKO arm64 v5.0.0** (`Ken5998/mako-arm64` v0.1.0, rasterizador
     `MAKO-Renderer-v5.0.0-linux-arm64`); el paquete vendoriza 0.76.0 + MAKO 3.2.0 x86.
   - Subir `pocknix-decky` a pkgrel 76, ajustar `mako`/`mako-aarch64.patch` y
     `pocknix-control`, construir, instalar en la Odin y actualizar el PR **#1524**.
   - Actualizar `docs/MAKO-AARCH64.md`/`FRAME-GEN-ARM.md`.

3. 🔄 **BSP 69** (02/12: paquete construido y en stage): `pocknix-hph-level` fuera del
   `PKGBUILD`/`.install` y binario/servicio borrados; pendiente instalar (watcher).

4. ⛔ **Kernel 7.2.15-15 + Turnip** (bloqueado por WIP sin commitear; revisar antes):
   - ROCKNIX **#3680** (UCSI altmode/DP, probado en Odin 3).
   - ROCKNIX **#3655** (parar ADSP en suspend).
   - Armada **0090/0091** (SoundWire resume/re-enum).
   - Mesa **MR!46796** (Turnip UBWC/3D CS): **mergeado**; devel pin `be1c9063`; paquete
     `20261202` en build (watcher `/tmp/opencode/turnip-watch.sh`).
   - Build/instalar; probar DP, suspend y BL3.

5. **ARMSX2 3.0.1** en DeckStation: catálogo/Updater e instalación en la Odin.

6. **Juegos** (después del sistema): SkywardRecomp **v0.8.6** (#19), ReTri **v0.2.0** y test
   #143, Peanuts #103 (build de prueba con `DM_STALL_DUMP=12`), Vita3K (firmware/juego).
   AM2R y Condemned quedan bloqueados por el 1.1 y el TU.

7. **RP5 preview** (target `sm8250`, **solo en release**): target ya preparado
   (`pocknix-decky` 77 + `pocknix-system-overlay` + `pocknix-branding` en
   `devices/sm8250/packages.list`, perfil `retroid_pocket_5`, `docs/RP5-CALVOS.md`). No se
   compila en cada iteración: al publicar la release se lanza
   `DEVICES="sm8750 sm8250" PUBLICAR=1 tools/build-both.sh`. El kernel/BSP/firmware son de
   Pocknix. Smoke test en el RP5 del amigo; la release del Odin no se bloquea si falla.

8. ✅ **Zelda 3 HD (extra, 02/12 noche)**: repo https://github.com/arcadematicas/zelda3
   (rama `linux-hd`, `03c5c89`), release `linux-hd-2026.12.02` con x86_64 y aarch64.
   Carpeta híbrida: Linux x86_64, Windows `844f8ca` (launcher 1.8.2) y `zelda3-aarch64`,
   compartiendo `msu/`, `sprites-gfx/`, `saves/` y `zelda3_assets.dat` 761.116 B (es+it).
   Windows (Wine) y x86_64 (Xvfb) validados; **aarch64 pendiente de probar en la Odin**
   (`zelda3-aarch64` + `run-zelda3-arm64.sh` en la carpeta del juego y tar.gz en la padre).
9. **Zelda 3 HD upstream**: revisar `ghost19880/zelda3` cada poco; si hay commits nuevos,
   rebasar `linux-hd`, rebuild x86_64/aarch64 (`build-linux.sh`/`build-linux-arm64.sh`) y
   actualizar la release. No meter ROM ni assets en git.
