## 29/12/2026 (cierre) — kernel 7.3.11-3 + BSP 82 validados en la Portal (s2idle RTC OK)

- **Instalado en la Portal** `linux-pocknix-sm8750 7.3.11-3` (md5 pkg `d8645d94…`, Image md5 `a6a54ab5…`, pkgrel 3) y `pocknix-bsp-sm8750 0.2.0-82` (md5 `0640e90e…`). Commits en `kernel-next`: `e8617a2b` (9 parches Armada), `10901e20` (pkgrel 3 + BSP 82). Sin push, sin publicar a R2.
- **Incidencia y arreglo de BSP**: el BSP 81 instalado por la mañana se había construido en `pocknix-os` (línea 7.2.15: `mem_sleep_default=deep` + `zz-wifi`) y al instalarse en la Portal (kernel-next) revirtió el cmdline a `deep`. Se reconstruyó el BSP en `pocknix-os-next` (kernel-next) con el drop-in `inputplumber/10-fastrpc.conf` (pkgrel 82), se instaló (con `--overwrite` sobre `zzz-sensors-settle` que quedaba sin dueño) y se regeneró el loader (`/usr/lib/pocknix/pocknix-bls-deploy`); `/flash/loader/entries/pocknix.conf` con `mem_sleep_default=s2idle` → `mem_sleep = [s2idle] deep`.
- **Validación en Portal (7.3.11-3)**: arranque OK, panel DSI conectado, backlight, audio `SM8750-AYN-Portal`, Steam arriba, sin errores DPU/DSI/iris/typec; InputPlumber `SSC sensors opened`, CompositeDevice con `Gyroscope:Center` + `Accelerometer:Center`; `s2idle`: ciclo con despertar por botón (22:08:08→22:14:38) y ciclo RTC +25 s (22:19:53→22:20:09), mismo boot_id, `success=1 fail=0`. Un intento intermedio con `systemctl suspend --no-block` acabó en arranque en frío (22:18:05) — no reproducible con el método limpio (alarma y suspend en la misma sesión); `pstore` no está registrado (ramoops sin efecto), así que no dejó log.
- **Pendiente**: push de `kernel-next` y publicar a R2 cuando Fransis lo diga; prueba del giro en Steam (layout del mando); Fase 1 del estudio de imagen única (device-env).

## 29/12/2026 (noche) — giro SSC en la Portal + paridad de kernel con Armada + estudio de imagen única

- **Giro (SSC) en la Portal**: `inputplumber 0.86.0-2` (build desde fuente con los 5 parches SSC de Armada rebasados a 0.86) y `pocknix-bsp-sm8750 0.2.0-81` (drop-in `inputplumber.service.d/10-fastrpc.conf`, `INPUTPLUMBER_FASTRPC=1`) instalados con `pacman -U`. Log: `SSC sensors opened` + `Gyro bias learned`. El CompositeDevice expone ya `Gyroscope:Center` y `Accelerometer:Center`; Steam cambia el target a `deck` (Steam Deck Controller) por D-Bus y el hidraw del mando emite ~90 informes/s. `50-ayn_odin3portal.yaml` idéntico al de Armada. Pendiente: Fransis prueba el giro en el layout del mando (Steam button → Configuración del mando → Editar diseño → Giroscopio).
- **Kernel 7.3.11 (`kernel-next`)**: comparados 321 parches de Armada vs 222 nuestros (asunto + Jaccard): 192 sin equivalente; 74 de SM8750/Odin 3; **9 portados** (20-sm8750 2126–2133 + 26-audio 2609: DPU MERGE_3D command mode, flip event tras vblank, dpu -EINVAL sin SSPP, typec mux array init, brightness-levels helper + icna35xx backlight lineal, icna35xx frame-length serializado, iris SM8750 core on, q6asm-dai periods). Equivalencias ya existentes: 0509, 1002, 0086→2602, 1187→1466, 0613, 0068a, 0038b/0049c; no aplican WCN7750/WCN7860, wcd938x, eliza, SM8550/8650… Detalle en `docs/ARMADA-KERNEL-PARIDAD-20261229.md`.
- **Build OK**: `make kernel DEVICE=sm8750` → Image md5 `a6a54ab59f5201ba157fec6edd1860f8` (20-sm8750 145, 26-audio 10), commit `e8617a2b` en `kernel-next` (sin push; sin empaquetar/instalar en la Portal; pendiente validar en dispositivo).
- **Estudio imagen única**: `docs/IMAGEN-UNICA-KERNEL.md` (familias por SoC ya existentes; Armada = 1 kernel + dtbloader + device-env; fases: 1) device-env barato, 2) fusionar pilas SM8750+SM8550, 3) paquete único, 4) imagen única; riegos: 73/99/222 parches divergentes, arranque GRUB de SM8250).

## 29/12/2026 — pocknix-decky 94: re-vendor Panel de Control 0.119.1 (publicado en R2 + instalado en Portal)

- **Re-vendor**: Hooandee Panel de Control **0.119.1** (release 26/12, `panel-de-control-v0.119.1`) sobre `packages/shared/pocknix-decky/panel-de-control/`. `mako.py` cambia (nuevo `_lossless_launcher`, `profile_games`/`lossless_blocked`) y el parche ARM MAKO de overlay sigue aplicando limpio (con offsets, exit 0); anclajes de `pocknix-panel-control-patch` verificados (power bridge `_recover_tdp_startup_state`, coercion 4->5 `ENGINE4_OLD`, auto-updater `AUTOUPD_OLD`). `NOTES.pocknix.md` y `VENDORED` actualizados; PKGBUILD pkgrel 94. Upstream: watts TDP en Steam Deck/ROG/Ally/Legion, Auto-TDP, jsaux_pixel sleep_guard, plugin_copies.
- **Build**: `pocknix-decky 0.1.0-94` en `build/localrepo/shared`; `make stage-shared PKG=pocknix-decky` con `POCKNIX_STAGE_CHECK_OFFLINE=1 POCKNIX_STAGE_CHECK_SOCS=sm8750` (delta +1/-1, gate ok con avisos) + `make publish-shared` a `r2:pocknix/shared` (firma `pocknix-repo@arcadematicas`, verificado).
- **Portal**: instalado 0.1.0-94 (`pacman -U`); `pacman -Sy` ve 0.1.0-94 en el repo. Panel en homebrew 0.119.1 con parche ARM aplicado (`ASSET5_ARM`) y `power_bridge.py` presente. Cliente Steam sigue en `linux_arm64_publicbeta` (1798075442), `package/beta = steamdeck_publicbeta` (el canal Deckard sembrado el 27/12 se normalizó: no hay -deckard en marcha).
- **Commit**: `b9ce86c2` en `odin3-sm8750` (arcadematicas/pocknix-os).
- **Incidencias**: `PKG=pocknix-decky make packages` recorre todo shared; fallaron (avisos, build anterior intacto) `gamescope-session-steam` (dep `mangohud` no resuelta) y `pocknix-bsp-common` (sha256 array) — parecen preexistentes; además empezó a construir `fex-emu` bajo qemu y se **paró** (decky ya estaba hecho; chroot limpio, sin mounts).
- **Pendiente**: (1) Fransis prueba el Panel 0.119.1 en la Portal (TDP/ventiladores) y los juegos con overlay mangohud/fossilize; (2) WiFi a veces no asocia tras reiniciar; (3) **RESUELTO el 29/12**: se MANTIENE el canal publicbeta. El cliente actual `linux_arm64_publicbeta` 1798075442 es MÁS nuevo que la semilla Deckard r1797911173 (re-sembrar sería un downgrade); Decky v4.0.0 + Panel + temas verificados con él. La maquinaria Deckard queda dormida pero operativa: `pocknix-steam 87` pasa `-deckard` si `package/beta` es `linux_arm64_beta_*`, `pocknix-deckard-seed` re-siembra y el chivato `check-armada-deckard.sh` rastrea `deckard-steam-rel`; si Deckard publica algo más nuevo que publicbeta, se siembra y ya.

## 27/12/2026 (cierre 5) — Deckard/Steam formalizado y publicado (steam 87 + decky 93); paquetes Deckard nuevos evaluados y 3 de bajo riesgo instalados

- **Publicado + instalado en la Portal**: `pocknix-steam 0.1.0-87` + `pocknix-decky 0.1.0-93` publicados a R2 `[pocknix-shared]` (firma GPG `pocknix-repo@arcadematicas`; los artefactos se convirtieron zst→xz a la convención del repo; el gate `stage-shared` pasó con `POCKNIX_STAGE_CHECK_OFFLINE=1` + `POCKNIX_STAGE_CHECK_SOCS=sm8750`, porque el árbol `sm8550` no existe en R2 y el check intentaba fetchear su DB). Instalados en la Portal (`pacman -Sy` + `-S`; el aviso "up to date -- reinstalling" = un timer de la Portal ya los había subido a 87/93 tras el publish). Verificado: lanzador con lógica `-deckard` (regla `linux_arm64_beta_*`), guard del channel que conserva ese canal, `/usr/bin/pocknix-deckard-seed` presente, `bash -n` OK. Los hot-patches `.bak-20261227` quedan como respaldo. Cliente actual (Valve publicbeta con UI Vite) + Decky v4 intactos.
- **Paquetes Deckard nuevos (punto 2) — evaluados desde `holo-packages.steamos.cloud/archlinux-deckard-hotfixes/`**:
  - **INSTALADOS y probados (aditivos, vía `pacman -U`; la Portal tiene `LocalFileSigLevel=Optional`)**: `mangohud 1:0.8.5.rc1.r48.g136eea3d-3` (upgrade limpio desde 0.8.4; deps nuevas `libtracefs`/`libtraceevent` resueltas de repos fiables), `deckard-vulkan-layers-linux-aarch64 20261107.1-5` (layers Valve fossilize ya existían + la implícita `VK_LAYER_fossilize` de Deckard auto-cargada por el ICD loader; tools `fossilize-*`; `fdm_injection`/`rpo` explícitas opt-in), `xdg-desktop-portal-gamescope 0.1.38.c99b9f7-4` (backend de portal para gamescope, coexiste con gtk/kde). Salud verificada: `vulkaninfo --summary` exit 0, **GPU = Adreno (TM) 830**, `driverName = turnip Mesa driver`, apiVersion 1.4.363, sin errores; los 4 portals (gtk/kde/gamescope + base) intactos. Snapshots btrfs 0050-0052.
  - **EVALUADOS, NO instalados (riesgo alto, decisión Fransis: mantener el stack tuned)**: `gamescope 3.17.2-3` (nuestro es `1:3.17.1.rocknix` epoch-1 parcheado para la Portal; el de Deckard es epoch-0 y va para el Steam Frame → pacman no lo trataría como upgrade y sustituiría el build tuned) y `deckard-mesa-linux-aarch64 27.0.0_devel+gitf599f2b8-6` (`conflict = mesa`, `provides = mesa` 27.0; sustituiría el stack turnip/`pocknix-turnip-arm 20261224`/`vulkan-freedreno` tuned; Deckard-target = Steam Frame, no la Odin 3 con Adreno 830).
  - Ya más nuevos nosotros (sin acción): `fex-emu 2612.1`, `vulkan-icd-loader 1.4.363`.
- **Pendiente**: (1) Fransis prueba los juegos con el overlay de mangohud + el pipeline caching de fossilize (si algo va mal, `pacman -R deckard-vulkan-layers-linux-aarch64` revierte la layer implícita — ojo: ya existían las `VK_LAYER_VALVE_steam_fossilize_*` de Valve, posible solapamiento). (2) gamescope/mesa Deckard: no instalar (Frame-oriented); si se quisiera probar, con rollback. (3) WiFi a veces no asocia tras reiniciar. (4) Re-vendor Panel 0.119.1 en decky → pkgrel 94.

## 27/12/2026 (cierre 3) — Portal steam 86 + decky 92; FF6 HD-2D portable; F.E.A.R. 360 base + packs; Paper Jam (Zakuro) portable

- **Portal (Odin 3) — CERRADO OK**: `pocknix-steam 0.1.0-86` + `pocknix-decky 0.1.0-92` instalados desde R2 (la DB local estaba desactualizada → `sudo pacman -Sy`). Cliente Steam build `1798075442` (23-dic), rama `-clientbeta linux_arm64_publicbeta` (el guard mantiene `package/beta = steamdeck_publicbeta`), Decky v4.0.0, DB de CSS Loader live (63246 traducciones, md5 `19f9ef37…`), tema OK en Home y Ajustes, Decky/Panel/PocknixControl visibles.
- **FF6 HD-2D portable** (`/run/media/fransis/ROMS16TB/decomps/FF6 HD2D/FF6-HD-2D-1.0.0a-linux-x86_64/`): lanzar SOLO con `./ff6hd-portable.sh` (el binario directo escribe en `$HOME`); `portable/config` + `portable/data` con rutas relativas (`folder = .`, `pr_install = FF6PixelRemaster`). ROM ES: fan-patch FF6ESP (Rod Mérida/Crackowia) sobre FF III USA 1.0 → `Final Fantasy III (USA) [ES].sfc` CRC32 `27DF2572`; el juego reporta `hd-2d partial` / `FINAL FANTASY 3 (modified)` (no hay traducción externa: "Game text follows your ROM"). Banda sonora importada por GUI desde el bundle de Pixel Remaster `ff6_bgm_assets_all_*` (105 pistas, 372,9 s, 1,1 GB); limpiado el fuente. Sin escrituras en `$HOME`. Issue upstream: https://github.com/saieno/FF6-HD2D/issues/19 (traducción externa + build ARM64; etiqueta `enhancement` no aplicada, sin permiso).
- **F.E.A.R. 360 Recompiled 1.7** (`/run/media/fransis/ROMS16TB/decomps/F.E.A.R/FEAR360/`): juego base extraído del RAR de 2 partes (symlinks `part1/part2`) → ISO 7.834.892.288 B → `xdvdfs.py` → `fear/assets` (`default.xex` sha256 `e7fccdf6…` ✓ soportado; Files `a51deed1…`). Packs de texturas PC construidos (venv numpy+Pillow; parcheado `texture-pack/font_atlas.py` a `Layout.BASIC` por el fallo raqm de Pillow 13): `fear/texture_pack` 4.717 sustituciones / 1,4 GB (`360-packed-base 263, no-pc-file 192, 360-not-2d 85, quality-gate 80, duplicate-key 59, font-redrawn 8, 360-short 1`), `fearfiles/texture_pack` 5.843 / 1,7 GB (`--expansions FEARXP2,FEARXP`). Activado `fear_texture_pack = "texture_pack"` en ambos `user/settings.toml` (también `fear_mkb = true`). `fear360.desktop` → `fear-linux.sh` (menú de colección con los dos juegos). Limpiados `texwork`, `files-texwork`, venv. Nota: lanzado desde SSH muere al cerrar la sesión (logind); desde escritorio/`systemd-run --user` va bien.
- **Mario & Luigi: Paper Jam (Zakuro/3dsrecomp v1.0) portable** (`/run/media/fransis/ROMS16TB/decomps/super marios/Mario y luigi paper jam/`): AppImage con `RECOMPLAUNCHER_DATA=.../portable`; `--prepare --game="…Paper Jam Bros..3ds"` con gcc (17 min) → `portable/` 774 MB (`game/game.3ds`, `recompiled/0004000000132800.so` 230 MB, `data/zakuro/settings.toml`: english/vulkan/resolution 3). **Ojo**: title id `0004000000132800` = copia EUR (el README apunta a USA `0004000000132700`) → `cheats/` vacío, sin cheat de 60 FPS (corre a 30 fps nativo; la ventana marcó 29,9). Lanzador `MarioLuigiPaperJam-portable.sh` + `~/.local/share/applications/mario-luigi-paper-jam.desktop`; borrado `….AppImage.home` vacío; nada en `$HOME` (`~/.local/share/mario-luigi-paper-jam-recomp` no existe). `strata-qwen.service` ocupa ~12 GB VRAM tras el arranque (pararlo temporalmente para juegos 3D).
- **F.E.A.R. en español**: el idioma del runtime es el cvar `user_language` del SDK (XLanguage; 5 = Spanish; por defecto 1 = English; no está en `settings.toml` del juego). Añadido `--user_language=5` al array `args` de `fear-linux.sh` (backup `fear-linux.sh.bak-20261227`) → lo heredan el menú de colección y los dos juegos vía `collection-linux.toml`; verificado menú (Campaña/Acción instantánea/Opciones) e intro en español. El panel *Recompilation Settings* de la recomp sigue en inglés (UI del port, sin traducir). Nota: `fear/fear.toml` con `[kernel] user_language` NO sirve en este build (el cvar es plano `--user_language`).
- **Pack de texturas Paper Jam (Citra/Azahar)**: instalado el `4x Texture Pack` de zillaHD (GameBanana mod 679668, archivo `0004000000132700.7z` 1,4 GB, md5 `a4989932…`, 52.889 PNG, 1,7 GB) en `portable/textures/` (subcarpetas `character-pixel-art`, `environment-structure`, `other`, `paper`, `text-font-hud`); Zakuro lo carga (`texture pack in …, 52889 pictures, textures hashed as Citra uploaded them`), `texture_packs = true`, F5 lo conmuta, `hardware_rasterizer = true`. Borrado `.pack-tmp`. Alternativa para pixel art puro: `4x PixelArt+` (mod 680601, 1,0 GB). Descarga: aria2c -x8 (GameBanana limita a ~150 KB/s por conexión; con 8 conexiones bajo en ~6 min).
- **Pendiente**: (1) Fransis prueba en vivo los packs de FEAR y Paper Jam; (2) decidir borrado de fuentes ISO/RAR/ZIP en `ROMS16TB/decomps`; (3) Paper Jam: 60 fps/cheats solo con copia USA; (4) restos Odin del cierre anterior (parches calientes a paquetes, `deckard-steam-rel`, WiFi).

## 27/12/2026 (cierre 4) — Deckard permanente en el árbol (steam 87 + decky 93); worktree pocknix-os restaurado

- **Punto 4 (worktree regresado)**: el worktree `pocknix-os` estaba otra vez regresado a un estado viejo (steam 81, decky 93 con loader v3.3.1, gamescope pkgrel 1, firmware -5, 0620-0624 -> .disabled, DTS NB7, build-sd-image.sh), como el gamescope del 26/12. Respaldo completo en `~/backups/pocknix-os-rollback-20261227/` (worktree-tracked.patch + untracked.tar/list) y restaurado a HEAD `b8c6c4f9` (git restore + borrado de los untracked respaldados + worktree prune); `git status` limpio. El WIP decky 93 viejo (re-vendor Panel 0.119.1 + loader v3.3.1, sin publicar) queda en el respaldo; su reprise, si se hace, será el 94.
- **Punto 1 (Deckard permanente)**: los hot-patches del 27/12 en la Portal (`-deckard` en /usr/bin/pocknix-steam y guard linux_arm64_beta_* en pocknix-steam-channel, bks `.bak-20261227`) pasan al árbol como **pocknix-steam 0.1.0-87** (commits `2852afbc` + `102536a4`, pusheados a arcadematicas/odin3-sm8750):
  - `pocknix-steam-channel`: el guard conserva `linux_arm64_beta_*` (canal del cliente Deckard, p.ej. `linux_arm64_beta_861407927dc8efb407da7cf`); `client_channel`/`client_select` sin cambios (su mapeo es el comportamiento verificado en la Portal con el hot-patch).
  - `pocknix-steam`: pasa `-deckard` al cliente si `package/beta` es `linux_arm64_beta_*` (sin el flag el bootstrap normaliza la beta a steamdeck_stable y baja el cliente; flag del RUNSTEAM.sh de Deckard).
  - `pocknix-deckard-seed` (nuevo, /usr/bin): siembra el cliente Deckard sobre un árbol Steam existente: descarga el `deckard-steam-rel` más nuevo de holo-packages.steamos.cloud (build r mayor, excluye -debug/-assert), extrae `usr/lib/steam/steam.tar.zst` (árbol Steam completo, ~13.802 entradas/~2,3 GB, con `package/beta`) y lo aplica sobre ~/.local/share/Steam; flags `--steam`/`--backup`/`--dry-run`/`--version`. Verificado en el PC: dry-run sobre `deckard-steam-rel-r1797911173+65a91fdc-1-aarch64` (370 MB) OK y guard conservando/revertiendo el canal correcto. NO instala las partes de sistema del paquete Deckard (udev/systemd/steam-http-loader).
  - **pocknix-decky 0.1.0-93**: solo comentario del gating al día en `pocknix-decky-update.service` (el bundle v4.0.0 funciona con el cliente Deckard/SteamUI Vite; quien rompe contra Vite es v3.x/webpack — el comentario viejo decía lo contrario) + binario `PluginLoader-arm64-v4.0.0` comiteado (mismo patrón que el v3.3.1 ya trackeado). El gating no cambia de comportamiento: timer opt-in con `/etc/pocknix-decky-update.allow` y la última release estable de Decky es v4.0.0 (2026-12-16), así que el updater no hace nada salvo release nueva.
  - `check-armada-deckard.sh` (support): `deckard-steam-rel` añadido a `INTERES_DECKARD` + cabecera (seguimiento de nuevas versiones del cliente Deckard).
- **Pendiente**: (1) al despertar la Portal: instalar `pocknix-steam 87` + `pocknix-decky 93` y validar que el cliente Deckard arranca con -deckard (los hot-patches `.bak-20261227` quedan como respaldo hasta validar); el cliente ya está sembrado a mano el 27/12, `pocknix-deckard-seed` es opcional ahí. (2) Evaluar los paquetes Deckard más nuevos (punto 2 del cierre anterior: gamescope 3.17.2-3, mangohud 0.8.5.rc1, deckard-mesa 27.0.0_devel, deckard-vulkan-layers, gamescope-wsi). (3) WiFi a veces no asocia tras reiniciar. (4) Re-vendor Panel 0.119.1 en decky (el 93 viejo del respaldo) si se quiere -> pkgrel 94.

## 27/12/2026 — Eclipse: pin de la DB + salto al cliente Steam de Deckard (SteamUI Vite) + Decky v4

- **Eclipse (causa raiz)**: la DB de deckthemes (api.deckthemes.com) va por delante del cliente instalado (publicbeta `1793740892`, UI webpack); `css_inject.py` mapea `data[uid][-1]` y reescribe selectores a clases que el cliente no tiene -> Home/planetas rotos. Fix A: snapshot del 24-dic en `~/homebrew/themes/css_translations.json` (copia `.broken-20261227`), `chmod 444` -> tema OK tras reinicio (verificado).
- **Cliente Deckard (B)**: `deckard-steam-rel-r1797911173+65a91fdc` (repo `holo-packages.steamos.cloud/archlinux-deckard-hotfixes/`, 22-dic): payload `usr/lib/steam/steam.tar.zst` (371 MB) extraido sobre `~/.local/share/Steam` (backup `~/deckard-steam-backup-20261227`, 2,3 GB). Su `package/beta` = `linux_arm64_beta_861407927dc8efb407da7cf`; manifiesto vivo en la CDN de Valve = `1797911173` (publicbeta 1793740892). **Clave**: sin `-deckard` el bootstrapper normaliza la beta a `steamdeck_stable` (1792618285, 21-oct) y baja el cliente; con `-deckard` (flag del RUNSTEAM.sh de Deckard) la mantiene. Parches calientes en Portal: `-deckard` en `/usr/bin/pocknix-steam` (bak `.bak-20261227`), `linux_arm64_beta_*` permitido en `/usr/lib/pocknix/pocknix-steam-channel` (bak `.bak-20261227`).
- **Decky (SteamUI Vite)**: el cliente Deckard es Vite (`library.js` `__vite__mapDeps`), sin `webpackChunksteamui`: Decky 3.3.1 (webpack) rompe (`TypeError ... reading 'push'`, `chunk-CFxgpTYP.js`). Activado **Decky Loader v4.0.0** (binario del backup `PluginLoader.bak-v4.0.0-failing-20261222`, sha `2c448e66…`, `.loader.version`=v4.0.0; bak v3.3.1 en `PluginLoader.bak-v3.3.1-20261227-1512`). El fallo `jsx` de v4 del 22/12 era por correr contra el cliente webpack viejo.
- **CSS Loader + Vite**: con el cliente Vite hay que usar la DB **live** (reescribe nombres webpack -> clases Vite; p.ej. `gamepadpagedsettings_PagedSettingsDialog_PageListColumn_2EZ3o` -> `bJnp2JbJE5I-`): pin quitado (`chmod 644`), refetch (md5 `19f9ef37…`, 2.859.905 B, 63246 traducciones). Ajustes con tema OK.
- **Deckard vs nuestro**: mas nuevos -> `gamescope 3.17.2-3` (nuestro 3.17.1.rocknix), `mangohud 0.8.5.rc1.r48` (0.8.4.r184), `deckard-mesa-linux-aarch64/x86_64 27.0.0_devel+gitf599f2b8` (nuestro 26.3.1/turnip-20261224), `deckard-gamescope-layer-x86_64 3.17.2-3` (no tenemos), `deckard-vulkan-layers-linux-aarch64 20261107.1-5` (rpo/fdm_injection/fossilize, no tenemos), `xdg-desktop-portal-gamescope 0.1.38`; nuestros mas nuevos -> `fex-emu 2612.1` (Deckard solo trae `fex-wtf` = TUI de stats 2606), `vulkan-icd-loader 1.4.363.0` (Deckard 1.4.309.0).
- **Pendiente**: (1) hacer permanente en el arbol (pocknix-os): `-deckard` en `pocknix-steam`, `linux_arm64_beta_*` en `pocknix-steam-channel`, `pocknix-decky` con loader v4.0.0 + gating, siembra/seguimiento de `deckard-steam-rel` (+ anadirlo a `INTERES_DECKARD` de `check-armada-deckard.sh`); (2) evaluar paquetes Deckard mas nuevos (gamescope/mangohud/mesa/vulkan-layers/gamescope-wsi); (3) `pocknix-decky 92` sin publicar y `base-extras.list` (glibc/gcc-libs) commit; (4) WiFi a veces no asocia tras reiniciar (esperar/reintentar).

## 27/12/2026 — Falsos positivos del chivato diario corregidos (armada SM8750 + hakuX), pusheado
- **armada (`tools/check-upstream.sh` + `.waived`)**: comparación por contenido (subjects/ficheros normalizados) contra `kernel-next` vía `git archive` (sin checkout), con degradación elegante + `AVISO` si la ref falta. Los 13 "FALTAN" del 27/12: 11 ya presentes por contenido con otro nombre (`0081`-`0084`, `0086`-`0089`, `0533`-`0535`), 2 waivers documentados (`0038b`/`0049c`: nuestro 7.3.11 mantiene chip-id A830 `0x44050000`; upstream cambió a `0x44050001`, aplicar sería regresivo). Resultado: `FALTAN de armada (reales): 0`, `ROCKNIX=0, armada=0`. Nota en `docs/PENDIENTE-PARCHES-ARMADA-20261227.md`.
- **hakuX (`tools/watch-hakux.sh`)**: ruta real del PKGBUILD (`pocknix-os/packages/shared/libretro-hakux/PKGBUILD`) y contraste con versión publicada en R2 (`r2:pocknix/shared/`); una ejecución ya no re-notifica `0.39.1` (`al día: 0.39.1 (PKGBUILD 0.39.1, R2 0.39.1)`).
- **Portátil**: `~/bin/pocknix-mirror-sync.sh` exporta `kernel-next` en solo lectura a `$DST/os/kernel-next`; el informe diario del espejo da 0 faltantes reales. Commits `408cb86`, `82f042e`, `dd5170a` en `pocknix-odin3-support` master, pusheados a `arcadematicas` (`origin/master` = `dd5170a`).

# STATE — CalvOS / AYN Odin 3 / DeckStation
- **DEVICE ÚNICO (24/12/2026)**: solo existe la AYN Odin 3 Portal (192.168.4.26, Tailscale 100.126.142.62). El antiguo "Odin" (192.168.4.22) ya no existe — ignora menciones viejas a "la Odin".


## 26/12/2026 — PC (sobremesa): swap en NVMe SHARE + diagnostico de strata (Qwen4)

- **Sintoma**: RAM 29/31 GiB y swap 30/31 GiB llenas; el motor strata (`strata-host`, Qwen4-35B-A3B Compact 256K, API 127.0.0.1:8090) volco core a las 14:49 y ya no cargaba ("native dense upload ... out of memory").
- **Causas**: (1) `/tmp` es tmpfs y tenia **8,9 GiB** en `/tmp/opencode` (extracciones de kernel de las verificaciones del dia: sm8250-close 3,5G, sm8250-review 1,9G, kernchk 1,8G, sm8250-verify 1,8G -> borradas, quedan 125M); (2) la **unica swap era zram0** (31,2G zstd, prio 100, sin swap en disco) y llena; (3) tras el crash quedaron ~18 GiB de swap huerfano en zram (cgroup `app.slice`, sin proceso vivo: VmSwap real sumado 4,4G).
- **Hecho**: `btrfs filesystem mkswapfile -s 32G /run/media/fransis/SHARE/swapfile` (NVMe `nvme0n1p2` WD Blue SN570 2TB; subvol top-level id 5, sin snapshots; flag C=nocow) + fstab (backup `/etc/fstab.bak-20261226`): montaje SHARE (`UUID=d63c983a-1ff5-4651-b4e1-9e9dd9662de7`, nofail) y swapfile `pri=10` (zram sigue prio 100). Activado y verificado (`swapon --show`: zram 100 + swapfile 32G prio 10; unidad `run-media-fransis-SHARE-swapfile.swap` desde fstab). El montaje del SHARE antes era transitorio (udisks), ahora persiste en fstab.
- **Pendiente**: `strata-qwen.path`/`.service` parados (estaban en bucle de fallo). Los ~21,7 GiB de swap huerfano en zram siguen ahi -> **hace falta reboot del PC** para limpiarlo y que strata vuelva a cargar (con 32G RAM libre + swapfile de 32G).
- **Aviso preexistente**: `findmnt --verify` da error en la entrada fstab de 8TB (UUID 18b44e55 no coincide con sdb1 actual c4ec0ac6); no tocado.

## 26/12/2026 (cierre 2) — blocker lpass sm8250 resuelto, push a arcadematicas y veredicto de retenidos

- **Blocker sm8250 RESUELTO**: verificado sobre el tarball `linux-7.2` que solo los 5 parches lpass `1140`-`1144` (rx/tx/va/wsa macro runtime PM + Kconfig PM_CLK) daban `Reversed (previously applied)` (5 de 78); el resto de la pila (1145-1150 incluidos) aplicaba limpio. Quitados del stack `kernel/sm8250/patches/20-sm8250/` en commit `26ae7ce2c` (encima de `a2144342`, sin reescribir historia). **Verificado en extraccion fresca: 73 ok, 0 fallos.** NO se toco `build-kernel.sh` (ya no hay parche que de Reversed).
- **Push a `arcadematicas`**: `pocknix-os` rama `odin3-sm8750` `b48a3afc..26a7ce2c` (11 commits: los 10 del bloque + el de quitar los lpass). Fast-forward limpio verificado (11/0 antes, 0/0 despues). `pocknix-odin3-support` master iba 5 adelante de origin; se pushea con este cierre.
- **Retenidos staged (sin commitear; veredicto)**: los 3 son reversiones obsoletas -> NO commitear: (a) DTS x3 sm8750 revierte `7268c15e` (mueve el NB7 a common.dtsi y en Portal quita `status="okay"` de `&remoteproc_adsp` y deja cdsp disabled = regresion de audio/CDSP Portal); (b) `0620`-`0624` -> `.disabled` es WIP viejo (02/12) que se reactivaron el 13/12 para el dock/altmode; (c) `build-sd-image.sh` revierte el branding `CALVOS_IMAGE_BASENAME` (`5c8cf200`). Quedan staged para decision de Fransis.
- **Suelto**: `pocknix-decky 92` sigue sin publicar en R2 (cosmetico); el build/test de la pila sm8250 en RP5 lo hace el companero.

## 26/12/2026 (cierre) — SM8250 (RP5): 0060b y 0208 rebasados y traídos; commits del bloque en árbol y centro

- **Task 1 CERRADA**: los 2 pendientes de rebase se traen ADAPTADOS (no dispensados):
  - `0060b` (armada/mangmi triggers): hunk 1 verbatim; hunk 2 adaptado a nuestro driver mas antiguo (`adc[0]`/`adc[3]` + `MCU_BRAKE_MAX`/`MCU_GAS_MAX`; estado final `max(v - antideadzone, 0)`).
  - `0208` (ROCKNIX/qseed module params): hunk 2 adaptado a vanilla 7.2 (que quito `!inline_rotation` entre 7.1.2 y 7.2) conservando la asignacion `scaled = ...` y la excepcion del DE sin escala; resto verbatim. **Obligatorio, no opcional**: `0210` usa `scaled` (solo lo declara 0208) y referencia las lineas `clamp(dpu_de_*)`; sin 0208 la pila tenia un error de compilacion latente (0210 solo aplicaba con `--fuzz=5`).
- **Verificado**: extraccion fresca de `linux-7.2` + los 78 parches de la pila en orden `LC_ALL=C` -> **0 fallos**; estados finales de los ficheros confirmados (mangmi y dpu_plane: firma `bool multirect`, `bool scaled;` declarada+asignada, valores clamp, bloque LUT, callers want_scaler/multirect). El fuzz solo lo usan parches preexistentes (0002, 0005, 0010, 0011, 0018, 0057, 0058, 0060-0063, 0504, 1148, 9999); ninguno de los nuevos.
- **Fix `scripts/build-kernel.sh`**: `apply_patches` itera ahora con `LC_ALL=C sort` — el collation `es_ES` ordena `0008a-` antes que `0008-` (que crea retroid.c) y `0060b-` antes que `0060_`, rompiendo la pila. Los pares reordenados de sm8750 (0041a/b, 0049/0049b, 0556/0556a) comprobados disjoint. `bash -n` OK.
- **Commits `pocknix-os`** (rama `odin3-sm8750`, 7): `f38dc626` pocknix-decky 92 (re-vendor Panel de Control 0.119.0 + upscalers mhgu/pdc-gpuinfo.dll + auto-update opt-in desde 91), `a4540c5d` libretro-hakux 0.39.1, `9048dac1` pocknix-desktop-full 8 + kvitals, `4ac59b45` 26-audio 2607/2608 (contenido identico al centro `ea8d0dd`, sha256 verificado), `0a4504fa` calvos-peanuts 5, `f0173dcf` sm8250 0060b+0208, `c0a47707` build-kernel.sh orden C.
- **Commits `pocknix-odin3-support`** (3): `16b744a` chivato vigilancia SM8750/SM8250/Zaviya, `d5e0fe9` waivers (0060b/0208 ya no pendientes; 3 falsos positivos se mantienen), `167c862` decky centro 92 (panel-de-control identico al arbol, `diff -rq` vacio; el wrapper PKGBUILD difiere a proposito centro-fex vs pocknix-steam).
- **NO commiteados (sospechosos/WIP, dejados como se encontraron + reportados)**: `pocknix-firmware-sm8750` pkgrel 9->5 (regresion: -9 esta publicado en R2 e instalado en la Portal; **restaurado a HEAD**, diff guardado en el backup), DTS x3 sm8750 (mueve el redriver NB7 de odin3.dts a common.dtsi, revirtiendo `7268c15e` "Portal no tiene NB7VPQ904M"), `0620`-`0624` -> `.disabled` (WIP; el STATE viejo dice "NO tocar sin revisar"), `build-sd-image.sh` (revierte el branding `CALVOS_IMAGE_BASENAME` de `5c8cf200`). Pendientes de decision de Fransis.
- **1140-1149 (lpass)**: blocker de build preexistente — rc=1 ("Reversed (previously applied)") y `build-kernel.sh` haria `die` en un build sm8250; entraron con `a2144342` (sync 17/12). Pendiente decidir si se quitan del stack (ya anotado en NEXT).
- **Backups**: `/tmp/opencode/sm8250-close-backup-20261226-133412/` (pila 20-sm8250 original, waived, build-kernel.sh, diffs staged completos de ambos repos, firmware 9->5) y el anterior `/tmp/opencode/sm8250-block-backup-20261226-131022/`.
- **No pusheado**: los commits de hoy son locales; el estado de push a `arcadematicas` (odin3-sm8750 / master) no se ha verificado en este bloque.
- **Nota menor**: el changelog del PKGBUILD de decky en el arbol salta de -88 a pkgrel=92 (sin entradas 89-92); el del centro si las tiene. Cosmetico.

## 26/12/2026 — SM8250 (RP5): 17 huecos reales de ROCKNIX/armada traídos a la pila del kernel; gamescope confirmado en el estado validado

- **Chivato SM8250 revisado a mano** (informe `~/.local/share/pocknix/upstream/2026-12-26.txt`, sección 3): de los 23 "faltantes" (13 ROCKNIX + 10 armada) solo **19 son huecos reales únicos**. Falsos positivos de armada: `0014-sm8250-ath11k-fix-wifi-mac` (su hunk de `ath11k/mac.c` ya está en nuestro `0014-fix-wifi-and-bt-mac.patch`), `9998-sm8250-gpu-tuning` (idéntico a nuestro `9998-gpu-tuning.patch`, diff vacío) y `9999-sm8250-disable-coresight-stm` (su único hunk ya está en nuestro `9999-remove-log-spam.patch`). Además `0067-arm64-dts-qcom-pm8150l-add-lcdb-node` aparece repetido en las dos listas (contar una vez).
- **Traídos 17 parches** a `pocknix-os/kernel/sm8250/patches/20-sm8250/`, conservando el basename original de upstream (el chivato compara por basename, así que no los volverá a reportar): ROCKNIX `0018` typec PMIC (terminación en PR-swap), `0019` DP audio link-down, `0064` panel Mangmi Air Y Pro, `0065` hynitron-cst66xx, `0066` regulator qcom-pm8150l-lcdb, `0067` DTS lcdb, `0068` dwc3-qcom-legacy sin crash al suspender, `0201` rotador SDE, `0202` rotación de plano completo, `0205` qseed detail enhancer, `0210` qseed filter LUTs, `0506` calibración frame-length del panel visionox; armada `0008a` retroid triggers, `0301` panel ayaneo-ar18, `0302` st7123, `0303` hid ayaneo-pocket-micro2, `0304` wcd938x zdet ramp.
- **Verificado**: pila completa (`10-mainline` + `20-sm8250` + `30-version`, 76 parches) aplicada con `patch -p1 --fuzz=5` sobre una extracción fresca de `linux-7.2.tar.xz` → **71 ok, 0 fallos**, y los 17 nuevos entran con rc=0 (algunos con offset). Los 5 `1140`-`1144` (lpass-rx/tx/va/wsa/macro) salen "Reversed (previously applied)" porque ya están en el tarball de 7.2: es preexistente, este bloque no los toca.
- **NO traídos (pendientes de rebase, con waiver nuevo en `pocknix-odin3-support/tools/check-upstream.waived`)**: **(RESUELTO en la sección de cierre de arriba: ambos traídos rebasados y verificados)**
  - armada `0060b-input-mangmi-pocket-max-keep-trigger-conversion-independent-of-calibration`: hunk 1 con offset -71 y **hunk 2 FAILED en la línea 459**; nuestro `0060_Mangmi-Pocket-Max-SPI-joypad.patch` trae un driver más antiguo (sin `var->ch_tl`/`var->ch_tr`). Opciones: rebasar sobre el driver viejo o actualizar el driver. Reject en `/tmp/opencode/sm8250-review/src/linux-7.2/drivers/input/joystick/mangmi-pocket-max.c.rej`.
  - ROCKNIX `0208-drm-msm-dpu-qseed-detail-enhancer-module-params`: **hunk 2 FAILED en la línea 526** (1 de 6 hunks en secuencia, 2 de 6 aislado); pide el contexto `&& !inline_rotation` de ROCKNIX (base 7.1.2), que no existe en nuestro 7.2 + `0205`. Solo añade module params sobre `0205`, así que omitirlo es seguro. Reject en `/tmp/opencode/sm8250-review/src/linux-7.2/drivers/gpu/drm/msm/disp/dpu1/dpu_plane.c.rej`.
- **Gamescope (task 2)**: el árbol tenía 4 ficheros con cambios locales que **regresaban** el estado validado y publicado del 23/12 — `packages/soc/gamescope/PKGBUILD` bajaba pkgrel 3→1 y reactivaba los parches libliftoff `0012/0013` (zpos/ENODEV, ya asociados a SIGSEGV con la base OGC), y `packages/shared/gamescope-session-steam/{PKGBUILD,sessions.d/steam}` bajaban pkgrel 7→6 y devolvían `--fake-output-mm` a la CLI (Valve 3.17.1 ya no lo acepta; va por `GAMESCOPE_FAKE_OUTPUT_MM`). El staged era exactamente el contenido de `677268cc` (pre-r3), mtime 26/12 11:27. **Restaurados a HEAD** = estado validado: `gamescope 1:3.17.1.rocknix.20261203.1058731-3` y `gamescope-session-steam 20260928-7`, con el parche `0014` ya corregido. Backup del estado anterior: `/tmp/opencode/sm8250-block-backup-20261226-131022/gamescope-task2-orig/` (+ `staged-diff-pocknix-os.patch`). Nada que publicar: esos dos ya están live en R2 desde el 23/12.
- **Backup completo del bloque**: `/tmp/opencode/sm8250-block-backup-20261226-131022/` (pila sm8250 original, los 4 ficheros de gamescope y los diffs staged de ambos repos).
- **Sin cambios en `kernel-next`** (7.3.x) ni en la rama sm8750: este bloque solo toca `kernel/sm8250/` y el chivato.

## 25/12/2026 — kernel 7.3.11-2 (SoundWire 2607/2608 + ARMADA 0533/0534/0535) validado en Portal y publicado en R2; strata del PC caído por Oops amdgpu

- **Kernel 7.3.11-2**: rama `kernel-next` de `pocknix-os-next` con pkgrel 1→2 (commits `fd221cd0` kernel + `8f368b0d` cherry-pick de `b48a3afc` stage-check/base-extras), pusheada a `arcadematicas/kernel-next`. Paquete `linux-pocknix-sm8750-7.3.11-2-aarch64.pkg.tar.xz` (78285688 B, md5 `24b2c048…`), `boot/Image` md5 `d16984eb…`, 306 `.ko`, sin anidamiento.
- **Portal**: instalado con `pacman -U --noconfirm` (snapshots pre-update 0046/0047; backup `/home/deck/kernel-backup-20261225-pre-7.3.11-2/`); hook regeneró `/flash/KERNEL` (md5 `a65bda44…` = `KERNEL.md5`). Reboot OK: `7.3.11 #1 SMP PREEMPT Fri Dec 25 11:47:40 CET 2026`. **s2idle 3 ciclos RTC** (20 s, vía `rtcwake -m no -s 20 && systemctl suspend`): mismo boot_id, 3× `System returned from sleep`, `[s2idle] deep`; SoundWire 4 dispositivos (`2:0:…:4`, `3:0:…:3`) y `wcd939x_codec` bound intactos; `aplay -l` 3 devices; `pw-play` OK; `wlan0` reasocia tras cada resume (~7 s); **0** `SWR bus clsh`; solo `SWR Port collision detected` en boot (10.65 s). Deep no re-probado; s2idle sigue por defecto.
- **Publicado R2 sm8750**: `linux-pocknix-sm8750 7.3.11-2` live en `r2:pocknix/sm8750` (db rebuild; 7.3.11-1 pruneado) vía `make stage PKG=linux-pocknix-sm8750` + `make publish DEVICE=sm8750` con `POCKNIX_STAGE_CHECK_SOCS=sm8750` (gate limpio gracias al cherry-pick de base-extras); Portal `pacman -Sy` + `-Su --print` OK.
- **Strata del PC**: el motor murió en un prompt de 182k tokens (preset Compact 256K) con el host sin memoria (page allocation failure 15:57:47; `amdgpu failed to pin userptr` / `validate_invalid_user_pages: failed to validate BO`; Oops `amdgpu_amdkfd_restore_userptr_worker` → NULL deref en `sg_alloc_table_from_pages_segment`, 15:58:13). Desde entonces los reinicios del motor fallan con `native dense upload blk.7.attn_k/v.weight: out of memory` y el servidor se rinde tras 3 intentos; `mem_info_vram_used` 11.5/12.8 GiB sin proceso strata vivo (VRAM/memoria huérfana del Oops) → hace falta **reboot del PC**.

## 24/12/2026 (noche) — gate debt RESUELTA: el gate modela repos externos vía base-extras.list

- **Repos externos modelados en el gate**: `scripts/stage-check.sh` (árbol) añadió `es_external()`, que lee `config/packages/base-extras.list` (el registro del proyecto de extras ALARM hosteados para pocknix) y cuenta una dep listada ahí como proveída por ALARM externo (nota, no FAIL). Se hostean las 6 deps ALARM que arrastran los paquetes pocknix y no están en la base congelada: `zenity`, `qt6-wayland`, `gst-plugins-base`, `gst-plugin-pipewire`, `xdotool` (calvos-peanuts/rustdesk) y `libyaml` (fastrpc).
- **Verificado**: `make stage-check-shared` pasa limpio (exit 0) SIN `TEMP_DROP` ni `NOCHECK` (con `POCKNIX_STAGE_CHECK_SOCS=sm8750`, el workaround aparte del ruido de universos vacíos). Las 6 deps salen como NOTE `external`. Commits: árbol `pocknix-os` `b48a3afc`, centro `pocknix-odin3-support` `c03f326`.
- **Pendiente (pesado, no hecho)**: el próximo `make snapshot` hosteará esas 6 deps en la base pinada `[pocknix-base]` para que los devices las resuelvan del snapshot y no del ALARM en vivo. El gate ya pasa; falta que la base live las porte.

## 24/12/2026 (consolidación de ramas + publish verificado) — `odin3-sm8750` es la rama del proyecto; el publish R2 está COMPLETO

- **Ramas `pocknix-os` consolidadas**: la temporal `gamescope-3.17` se fusionó en `odin3-sm8750` (la rama del proyecto del AGENTS.md del centro) por fast-forward y se borró (local + remote). El `odin3-sm8750` viejo del remote era un fósil con 5 commits ya superados → force-push con backup tag `backup-fossil-odin3-sm8750` creado. `lepton` queda como predecessor. HEAD del árbol = `odin3-sm8750`. AGENTS.md del centro (`3523a53`) y del árbol (`2411d1ab`) actualizados a `odin3-sm8750`.
- **Publish R2 VERIFICADO completo** (no hay nada bloqueado que publicar): el repo vivo es la ruta raíz `r2:pocknix/{shared,sm8750}/` — el subpath `repo/` es un layout OBSOLETO con versiones viejas (core 3, decky 48, kernel 7.2.6, turnip 20260918). Todos los paquetes del pass-2 están live y los devices los resuelven (`pacman -Sy` OK): **shared** = fastrpc 1.0.10-1, calvos-control 0.1.0-4, pocknix-decky 0.1.0-91, pocknix-core 0.1.0-7, hexagonrpc 0.5.0-3, libssc 0.4.4-2, kvitals 3.4.0-1, pocknix-desktop-full 0.1.0-8 (76 pkgs + `pocknix-shared.db/.files/.gpg`); **sm8750** = linux-pocknix-sm8750 7.3.11-1, pocknix-turnip-arm 20261224-1, pocknix-hexagon-dsp-sm8750 0.1.0-1, pocknix-firmware-sm8750 0.1.0-9, pocknix-bootloader-sm8750 1.2-3. La "decisión pendiente de Fransis" sobre el gate ya se resolvió (publicó shared primero y luego sm8750, con `POCKNIX_STAGE_CHECK_SOCS=sm8750` + TEMP_DROP para las deps Arch). Deuda real restante: el gate sigue needing TEMP_DROP por las 5 deps Arch de peanuts/rustdesk → considerar modelar repos externos.

## 24/12/2026 (repo al día) — centro y árbol commiteados + pusheados; fixes de review

- **Centro `pocknix-odin3-support`** (rama `master`): los ~134 cambios sin commitear desde el 13/12 se commitearon por bloques y se pusheados a `arcadematicas`: gamescope 3.17.1 (rebase del stack de parches), portal (audio DP + dock + splash + perfil Lua), pocknix-steam, pocknix-tools, calvos-welcome, fex-emu, config/firmware/decky. Los artefactos generados (rootfs/ de system-overlay, *.pkg.tar.zst, PluginLoader local) quedaron en `.gitignore`.
- **Árbol `pocknix-os`** (rama `gamescope-3.17`): pusheada a `arcadematicas`; es la rama de trabajo actual (subsume `odin3-sm8750`, parada desde el 8/11).
- **Scripts deploy** (`tools/`): `push-file.sh`, `deploy-schedulers.sh` y `deploy-to-device.sh` apuntan a la Portal (`192.168.4.26`); fuera las IPs de devices que ya no existen (.22 Odin vieja, .29 ArmadaOS). El `~/.ssh/config` del PC se actualizó (odin-local→.26; odin/pocknix-1→Tailscale 100.126.142.62).
- **Docs**: `AGENTS.md` corregido (rama gamescope-3.17; los `.mbn` de firmware sí van a git desde el 3/10; suyu-libretro se entrega vía el catálogo de la Store; orden de parches 05/10/20/25/26/30/90). `tools/preparar-release.sh` no requería fix: ya hereda `set -euo pipefail` al fuchar `lib.sh`.

## 24/12/2026 (cierre noche) — KVitals instalado en Portal + WiFi tras despertar arreglado

- **KVitals en Portal**: `pacman -S kvitals pocknix-desktop-full` (3.4.0-1 / 0.1.0-8 desde R2); copia manual `~/.local/share/plasma/plasmoids/org.kde.plasma.kvitals` eliminada (era la misma versión 3.4.0) → queda la del paquete en `/usr/share/plasma/plasmoids/org.kde.plasma.kvitals/`.
- **WiFi tras despertar (s2idle, kernel 7.3.11)**: causa = los hooks de sleep `zz-wifi` + `zzz-calvos-wifi-recover` se movieron a backup el 21/12 al pasar al 7.3 (el BSP 80 los lista en `pacman -Ql` pero los ficheros no estaban en `/usr/lib/systemd/system-sleep/`). En 7.3 el driver ath12k ya suspende/reanuda bien (mhi power on OK; no hace falta el truco de `zz-wifi` que quita el PCI antes de dormir) → restaurado SOLO el hook post `zzz-calvos-wifi-recover` desde el backup (`/home/deck/kernel-backup-20261221-7.2.15/`). Ciclo suspend→wake probado: wifi vuelve sola (CONNECTED_GLOBAL a los 43 s del resume vs 64 s antes; primer intento aún hace 4WAY_HANDSHAKE_TIMEOUT y se recupera en el reintento).
- **Nota**: BSP 81 en fuente quita ambos hooks → reconsiderar (dejar un hook post de recuperación para 7.3+). El hook restaurado es fichero local; si se reinstala BSP 80 volvería también `zz-wifi` (truco PCI, innecesario en 7.3).

## 24/12/2026 (cierre) — KVitals empaquetado y publicado (shared) + pocknix-desktop-full 0.1.0-8

- **kvitals 3.4.0-1** (applet de consumos, upstream github.com/yassine20011/kvitals, tag v3.4.0, sha256 86db4905…, GPL-3.0): paquete shared en el centro (commit 2720f53), instala solo `/usr/share/plasma/plasmoids/org.kde.plasma.kvitals/` (metadata.json + contents/), depends plasma-workspace + ksystemstats, arch any.
- **pocknix-desktop-full 0.1.0-8** (root del escritorio): depends += kvitals → todos los devices lo reciben en la próxima actualización y el gate lo ve alcanzable (commit en el centro). Rebuild + stage-shared (gate OK) + publish-shared.
- **Publicado en R2** (shared): kvitals-3.4.0-1 + pocknix-desktop-full-0.1.0-8 (verificado).
- **PENDIENTE**: instalar/validar kvitals en la Portal (la device se volvió a dormir/inaccesible al ir a instalarlo); quitar la copia manual `~/.local/share/plasma/plasmoids/org.kde.plasma.kvitals` (era del 14/12, puede ser posterior a v3.4.0) para usar la del paquete.

## 24/12/2026 (tarde) — PUBLICADO en R2 todo lo validado (gate desbloqueado)

- **Gate desbloqueado**: FAILs iniciales = 1409 ruido de universos vacíos sm8250/sm8550 (POCKNIX_STAGE_CHECK_SOCS=sm8750) + 8 deps colgadas preexistentes. Solución: publish shared primero, luego sm8750; TEMP_DROP solo para deps Arch que el device resuelve vía [extra]/[alarm] (zenity qt6-wayland gst-plugins-base gst-plugin-pipewire xdotool libyaml) y, en el walk sm8750, fastrpc/calvos-control (caché offline del gate pre-publish).
- **Nuevo edge**: `pocknix-core 0.1.0-7` con `optdepends=('fastrpc…')` — el gate shared exige un root que llegue al nombre nuevo; bsp-common no es alcanzable → optdepends en core (commit fe55cd4b, árbol).
- **Publicado shared**: fastrpc 1.0.10-1, calvos-control 0.1.0-4, pocknix-decky 0.1.0-91, hexagonrpc 0.5.0-3, libssc 0.4.4-2, pocknix-core 0.1.0-7 (verificado en R2).
- **Publicado sm8750**: linux-pocknix-sm8750 7.3.11-1, pocknix-turnip-arm 20261224-1, pocknix-hexagon-dsp-sm8750 0.1.0-1, pocknix-firmware-sm8750 0.1.0-9, pocknix-bootloader-sm8750 1.2-3 (verificado en R2).
- **Decky 0.1.0-91 instalado en Portal y validado** (timer disabled, loader v3.3.1); Portal: `pacman -Sy` + `-Su --print` resuelve OK (mesa/vkfd 26.3.2, core 7, etc.) → actualización limpia.
- **No publicado (experimental/no validado)**: calvos-recomps, pocknix-desktop-plasma, pocknix-lepton, pocknix-mesa-android, pocknix-waydroid, proton-cachyos.
- **KVitals** (widget de consumos, github.com/yassine20011/kvitals): el coder dejó `packages/kvitals/` en el centro (PKGBUILD + nodeps); **falta build + publish** (pendiente).

## 24/12/2026 — Portal: kernel 7.3.11 + turnip 20261224 + fex instalados y VALIDADOS; decky 91 buildeado; Armada 2607/2608 portado; publish R2 bloqueado por el gate

- **Portal (encendida + dock por Fransis)**: cerrado Super Metroid Rebirth. Instalados vía pacman -U (PC→Portal): `linux-pocknix-sm8750 7.3.11-1` (hook regeneró /flash/KERNEL, KERNEL.bak guardado), `pocknix-turnip-arm 20261224-1` y `fex-emu 2612.1`. Reboot → **todo validado**: kernel 7.3.11, cero dmesg err/crit, audio SM8750AYNPortal OK, wlan0 UP, s2idle default, turnip carga (`turnip Mesa driver`, Adreno 830), FEX binfmt FEX-x86/FEX-x86_64 registrados.
- **Decky**: `pocknix-decky 0.1.0-91` buildeado en localrepo/shared — timer opt-in (sin symlink en wants/; servicio con `ConditionPathExists=/etc/pocknix-decky-update.allow`), commit `a91f924` (centro, push). **Falta instalar en la Portal** (device se apagó antes).
- **Armada**: portados 0090/0091 (SoundWire: esperar link-stop antes de cortar clock; re-enumerar si falla) como `2607`/`2608` en `26-audio`; commits `ea8d0dd` (centro, push) + `9564860e` (kernel-next); `git apply --check` OK sobre 7.2.15 y 7.3.11. **No entran en el kernel instalado** (para el próximo build).
- **Publish R2 BLOQUEADO por el gate de consistencia** (reciente, posterior a los publishes 22/23 que por eso pasaron): 1422 FAILs = 1409 ruido de universos vacíos (sm8250/sm8550) + 8 deps colgadas **preexistentes** en live: bsp→fastrpc/pocknix-hexagon-dsp-sm8750 y desktop-full→calvos-control (los 3 buildeados en localrepo, release pass-2 sin completar) + peanuts/rustdesk→zenity/qt6-wayland/gst-plugins-base/gst-plugin-pipewire/xdotool (deps Arch que no están en la base congelada de 889). El delta kernel+turnip es +2/-2 limpio y validado en consola. `POCKNIX_STAGE_NOCHECK` está documentado solo para primer-publish de árbol nuevo. **Decisión pendiente de Fransis**.
- **Portal OFFLINE ~14:00** (tras la validación): ping/ssh LAN+Tailscale muertos en portátil y PC (probable suspendido que no despertó, o caída). Odin también offline. Hace falta acción física.

## 24/12/2026 — Pack matinal: kernel 7.3.11 (built+paquetado), Turnip refresh (en build), Armada revisado, FEX listo

- **Kernel 7.3.11 (Portal/kernel-next)**: compilado en worktree `pocknix-os-next` (rama `kernel-next`; parches 35-nextfix/36-kettle aplicados limpios); `kernel.conf` 7.3.10→7.3.11 + sha256 oficial. Paquete `linux-pocknix-sm8750 7.3.11-1` generado en `pocknix-os-next/build/localrepo/sm8750/`. El worktree no tenía chroot y el rootfs base de R2 daba 404 → symlink de `ArchLinuxARM-aarch64-20260826.tar.gz` desde la caché del main. Commits `f378ab89` (kernel-next). El `Error 2` del log es benigno (el `ls` final incluye el glob vacío `shared/*.pkg.tar.*`).
- **Turnip**: `pocknix-turnip-arm` 20261224-1 — refresh `_develcommit` be1c9063→`37685b9c3e31` (mesa main HEAD) + sha256 `fd71c64e…`, `_versions` multi-rama intacta. Commit `8ef59ae5` (gamescope-3.17). Rebuild pesado en background en el PC (`/tmp/pkg-turnip.log`, chroot qemu, horas).
- **Armada (revisado)**: los 13 "FALTAN" del informe son mayormente falsos positivos por nombre (0038*/0049* GPU/A830 activos; 0087/0088/0089 ya están como 2114/2115/2605). Realmente pendientes: **0090/0091** (SoundWire resume/re-enum) → aún no portados.
- **FEX 2612.1 + mesa/vulkan-freedreno 26.3.2**: ya compilados en `pocknix-os/build/localrepo/sm8750/`; falta validar en dispositivo y publicar.
- **Devices apagados**: Odin (.22) y Portal (.26) sin ruta (LAN y Tailscale); Fransis encenderá la Portal más tarde.

## 23/12/2026 — Super Metroid Rebirth (AppImage nuevo): arreglo de arranque + Syncthing PC↔Portal

- **AppImage no abría**: `SuperMetroidRebirthAssets` quedó sin `+x` (644) porque el `AppRun` copia `game/` con `cp -Rf` sobre un `SuperMetroidRebirth/` previo (resto x86_64) y `cp` conserva los permisos del destino; el juego moría en `InstalledAssets.get_IsNeeded()` con `Win32Exception(13) Permission denied`. Fix en Portal: `chmod +x` (755). Restos x86_64 (`SuperMetroidRebirth.x86_64`, `data_Engine_linuxbsd_x86_64`) inofensivos.
- **Syncthing (PC↔Portal)**: nueva carpeta `rebirth-appimage` ("Super Metroid Rebirth saves (AppImage)") en ambos devices apuntando a `SuperMetroidRebirth/` del AppImage (PC `.../SuperMetroid-Rebirth-linux-x86_64/SuperMetroidRebirth`, Portal `/opt/wproton/games/super metroid rebirth arm64/SuperMetroidRebirth`), con `.stignore` whitelist `!/saves`, `!/saves/**`, `!/options.json`, `*` (negaciones ANTES del `*`: Syncthing es first-match; 3 ficheros + dir). Sincroniza `saves/` (chosen, slot1.json) y `options.json`; excluye mods (426M)/assets/binarios por arq. `rebirth-user` viejo (layout `user/`) queda colgado en PC (path inexistente).

## 23/12/2026 — Decky/Panel en modo juego: volvió v4.0.0 por el timer del paquete → v3.3.1 + auto-update neutralizado

- **Síntoma**: Decky/Panel no aparecía en modo juego en Portal. Causa: `homebrew/services/PluginLoader` estaba en **v4.0.0** (12:15; frontend roto en Steam ARM64: `TypeError ... reading 'jsx'`). El paquete `pocknix-decky` trae `pocknix-decky-update.timer` **enabled por defecto** (symlink en `/etc/systemd/system/timers.target.wants/`) y `pocknix-decky-update` sigue la última release estable de GitHub (=v4.0.0); al actualizar el paquete (0.1.0-86→89→90, 23/12) el timer volvió a habilitarse y sustituyó el loader.
- **Arreglo en Portal**: restaurados `homebrew/services/PluginLoader` + `.loader.version` a **v3.3.1** (sha256 `6320bcf9…`, copia del bundle del paquete `/usr/share/decky-loader`); `systemctl disable --now pocknix-decky-update.timer` + drop-in durable `/etc/systemd/system/pocknix-decky-update.service.d/override.conf` con `ConditionPathExists=/etc/pocknix-decky-update.allow` (sobrevive a re-instalaciones del paquete). Loader reiniciado **en escritorio** (nunca en caliente en modo juego) y vuelta a game mode: `Decky Loader v3.3.1`, plugins cargados (Panel de Control 0.118.1, CalvOS Control, Colores, SteamGridDB, CSS Loader), frontend 1337 HTTP 200.
- **PENDIENTE (paquete, PC)**: neutralizar/pinear el auto-update en `pocknix-decky` (no habilitar `pocknix-decky-update.timer` por defecto, o que `pocknix-decky-update` no supere el bundle v3.3.1 mientras v4.x siga roto en ARM64). El drop-in local solo protege a esta Portal.

## 23/12/2026 — Peanuts: discovery de juegos (bind mount) + lanzador con PyQt6 + accesos nuevos

- **Sintoma**: PeanutsNative (nueva) no listaba los juegos ya preparados (`--games` vacio). Causa: `~/Games` era un **symlink** a `/mnt/sd-legacy/opt/decomps/peanuts` (12/12) y `find "$HOME/Games" ... -name pack.tsv` del AppRun no sigue symlinks. Arreglado segun docs/PEANUTS.md: **bind mount** en /etc/fstab (`/mnt/sd-legacy/opt/decomps/peanuts /home/deck/Games none bind,nofail,x-systemd.requires-mounts-for=/mnt/sd-legacy 0 0`) + `home-deck-Games.mount` activo -> `--games` lista los 4 packs (AC, MP Remastered, SMRPG, EoW) con host `yes`.
- **Lanzador**: `calvos-peanuts 0.1.0-5` (support + shared + devices/sm8750, publicado en `[pocknix-shared]` y `[pocknix]` sm8750, instalado en Portal): `/usr/local/bin/peanutsnative` pasa por `PYTHONPATH` la venv `~/Peanuts/venv` (PyQt6) para que el AppRun abra la ventana Qt (antes caia a zenity).
- **Accesos**: `--install` regenerado -> `.desktop` de los 4 juegos + selector apuntan a `/opt/peanuts/PeanutsNative.AppImage`; `--steam` actualizo los 4 atajos de Steam (Exe `/opt/peanuts/PeanutsNative.AppImage` + LaunchOptions con el pack); atajo "PeanutsNative" -> `/usr/local/bin/peanutsnative` e icono nuevo.

## 23/12/2026 — FIX Panel/MAKO: backups-duplicados + auto-updater x86 en ARM; fuera MAKO oficial

- **Panel no actualizaba (causa real)**: las copias `~/homebrew/plugins/Panel de Control.bak-…` (0.116 y v0.102) tenian `plugin.json` y Decky v4 las cargaba como plugins duplicados: el backend activo era el backup (0.116 sin parche ARM). Movidas a `/home/deck/panel-backups/`; Decky reiniciado -> Panel activo 0.118.1 con parche ARM. Ojo: reiniciar `pocknix-decky-loader` con Steam abierto pierde la UI de Decky hasta reiniciar sesion. `VENDORED`/`NOTES` alineados a 0.118.1.
- **MAKO auto-updater pisaba el arm64**: `main.py:_engine_update_loop` -> `service.py:refresh_engine` descubre el ultimo MAKO upstream (5.9.0 x86) y lo instala con `asset=` explicito. Anadido `ensure_arm_no_mako_autoupdate()` en `pocknix-panel-control-patch` (en aarch64 `refresh_engine` -> `unmanaged`).
- **Fuera el MAKO oficial**: `pocknix-decky 0.1.0-90` ya no empaqueta el plugin `Mako` (eugeniosegala v3.2.0, solo x86_64); `pocknix-system-overlay 0.1.0-22`. Ambos construidos, **publicados a `[pocknix-shared]`** e instalados en Portal. Eliminados en Portal plugin + settings/data/logs + `~/.local/bin/mako-diagnostics` + `~/.config|.cache/mako-render` + backup `5.bak-x86-20261223`.
- **MAKO de la Odin = solo Renderer arm64 5.0.0 (Ken5998)** en `~/.local/share/panel-de-control/mako/5` (estado 5.0.0, sha 3bace05d...). Commits: support `550e6aa`, pocknix-os `d2de6c32`.

## 23/12/2026 — MAKO arm64 integrado y desbloqueado, Panel 0.118.1 y hakuX 0.39.1

- **MAKO arm64 (Ken5998/mako-arm64 v0.1.0, Renderer 5.0.0)**: integrado y **desbloqueado en Portal**. El renderer instalado era **x86-64** (el bloqueo original de MAKO en aarch64): sustituido por la build aarch64 (sha `3bace05d...`) -> la capa `VK_LAYER_MAKO_render` ya carga (vulkaninfo con `ENABLE_MAKO=1`, sin mismatch de arch). Backup del prefix x86 en `~/.local/share/panel-de-control/mako/5.bak-x86-20261223`. `mako-cli` (aarch64) operativo (validate/benchmark/debug/inspect). **Pendiente prueba en juego** (WWHD 30->60 o los perfiles MAKO del Panel) con Fransis.
- **FIX regresion parche ARM MAKO**: el `pocknix-system-overlay -20` (ya publicado en R2) traia un rebase **OBSOLETO** del parche ARM (128 lineas sobre el mako.py corto de la era 0.101) que NO aplicaba sobre el mako.py actual (0.116/0.118, 3 hunks fallidos) y rompia MAKO tras el autoactualizar del panel. Restaurado el parche bueno de 172 lineas (el que lleva el dispositivo desde -18) -> `pocknix-system-overlay 0.1.0-21`, reconstruido y **publicado a R2 shared** (corrige la regresion para todos los dispositivos).
- **Panel de Control 0.118.1**: re-vendorizado (release `panel-de-control-v0.118.1`, 22/12); `py_modules/upscalers/mako.py` IDENTICO al de 0.116 (diff 0), asi que el parche ARM MAKO aplica limpio. `pocknix-decky 0.1.0-89` publicado a `[pocknix-shared]` e instalado en Portal. PR upstream #1524 (Renderer aarch64 en hosts ARM) sigue abierto sin mergir: la integracion ARM es nuestra via overlay.
- **hakuX 0.39.1**: `libretro-hakux 0.39.1-1` (prebuilt aarch64, commit fuente `5ad0326d`, sha `94829c40...` verificado contra el .sha256 oficial) publicado a `[pocknix-shared]` e instalado en Portal.
- **Pendiente**: `pocknix-turnip-arm 20261214` (build Mesa pesado, aplazado) y la prueba de juego de MAKO.


## 23/12/2026 — Zelda 3, Super Metroid Rebirth y Peanuts

- **Zelda 3 HD**: `arcadematicas/zelda3` actualizado con upstream `ghost19880@f477e92` (`linux-hd` `8254bdd`, `linux-hd-ra-local` `d4bcb6e`), conservando RA local, rumble, i18n, VSync/MSU. Assets recompilados con `--languages es` + `new_messages_es.txt`; fix encoding de `assets/sprite_sheets.py`. Builds x86_64+aarch64 en `~/zelda3-20261223-upstream-ra.zip`; instalado en Portal (backup `zelda3.bak-20261223`, `zelda3_assets.dat.bak-20261223`).
- **Super Metroid Rebirth v2.1.6 (Portal)**: actualizado desde v1.5 al release oficial ARM64 (`SuperMetroidRebirth.arm64` 71549824 B, runtime nuevo `Engine.so`); assets regenerados 44 s con `SuperMetroidRebirthAssets` nuevo (stamp `assets.made` = versión 2.1.6); `user/options.json` language `spanish` (oficial; sustituye el parche de english.json); `user/` (saves/shaders/filtros) intacto. Backups `~/backups/supermetroid-v1.5-20261223/` + `assets.bak-20261223`. Upstream ya trae español y rumble.
- **Peanuts**: PR #130 cabeza `9707e1ff8` (rebase dev `2bd2dea25`) compilada con `tools/peanuts-build.sh` (ruta nueva `linux/peanuts/build-appimage.sh`) -> `PeanutsNative-9707e1ff8-aarch64.AppImage` (sha256 `ed2e5366...`, 21 MB) subida a R2 `pocknix/peanuts/9707e1ff/` + `SHA256SUMS`; `calvos-peanuts 0.1.0-4` **instalado en Portal 23/12** (vía LAN, sha verificado; también publicado en `[pocknix]` sm8750 y `[pocknix-shared]`). Selftest OK (headless rc=0).
- **Dock Portal VALIDADO 23/12** (con Fransis): TV por HDMI al dock -> DP-1 connected+enabled (DSI interno off); audio por DP (`hw:0,3` -> sink `dp_audio`) oído en la TV; gamescope/Steam sobreviven; **s2idle con dock OK** (suspend/resume limpio, audio DP reconectado). Arreglo en vivo: `filter-chain.service` (EQ) recuperaba el sink default tras cada resume y peleaba con `dp_audio` -> `systemctl --user disable --now filter-chain.service` (ya lo indica `tools/portal-dock/install.sh`). HDR por dock: el TV no publica metadatos HDR en EDID (máx 1080p) — no es gamescope.
- **Gamescope 3.17.1 PUBLICADO 23/12** tras validar TV/dock: `gamescope 1:3.17.1.rocknix.20261203.1058731-3` a `[pocknix]` sm8750 (era `-1` en R2), `pocknix-steam 0.1.0-82` y `gamescope-session-steam 20260928-7` a `[pocknix-shared]` (era `-81`/`-6`). Pendiente del 22/12 = CERRADO.

**Actualizado:** 2026-12-11 (Portal en camino). Es la única página de estado; el diario largo es
`~/.opencode_memory.md` y el histórico está en el archivo de 800 KB.

## 22/12/2026 — Gamescope 3.17.1 (Portal, pendiente validar TV)

- **Gamescope 3.17.1 rebasado y reparado** (rama local `pocknix-os` `gamescope-3.17`): parche
  `0014` reubicado (el hunk de `--rotated-output-max-height` estaba dentro de `case 'r'` con
  `opt_name` sin inicializar → SIGSEGV con `-r 120`); fuera parches `libliftoff` `0012/0013`
  (zpos/ENODEV, ya asociados a crash en base OGC); `pkgrel=3`.
- **Lanzadores**: Valve 3.17.1 ya no acepta `--fake-output-mm` por CLI (usa
  `GAMESCOPE_FAKE_OUTPUT_MM`); quitado flag en `pocknix-steam 0.1.0-82` y
  `gamescope-session-steam 20260928-7` (upstream pocknix ya lo hace así).
- **Instalado en Portal**: `gamescope 1:3.17.1.rocknix.20261203.1058731-3`, `pocknix-steam
  0.1.0-82`, `gamescope-session-steam 20260928-7`; `pocknix-session` activo y sin crash (sale
  por DSI interno). Snapshots 0036/0037.
- **PENDIENTE**: TV/DP estaba desconectado al terminar (sink Samsung se fue a las 19:58);
  validar con TV+dock **TV/DP, HDR, audio y s2idle**, y solo entonces publicar gamescope/lanzadores
  a R2. No publicar todavía.

---
## 21/12/2026 — WTune en repo

- **WTune** `1.0.1` como AppImage ARM64 (`wtune-bin-1.0.1-1`, 37 MB) en R2 `wtune/1.0.1/` y
  `[pocknix-shared]` publicado junto a `pocknix-store 0.1.0-10` (catálogo Desktop mode),
  `pocknix-ui 0.1.0-3` y `calvos-appman 10.7-1`; ver `docs/WTUNE.md`. **Instalado y probado en
  Portal (21/12)**: ventana OpenGL 1100x660, audio 44,1 kHz, mando Xbox 360, demo QSound 9,2 s sin
  cortes, snapshot 0031; Store lo muestra en Desktop mode como instalado.
- **Deuda R2**: `make stage-shared` sigue necesitando `POCKNIX_STAGE_NOCHECK=1` por base congelada
  sin deps de ALARM extra y nombres sin meta raíz; no se tocó el resto de paquetes pendientes.

## 11/12/2026 — estado rápido

- **Odin**: kernel **7.2.15-18**; Syncthing activo (`rebirth-user`, `deckstation-saves`,
  `wwhd-states`, `wwhd-user`); Rebirth y Wind Waker sincronizados con el PC. `calvos-welcome
  0.1.0-3` y `pocknix-tools 0.1.0-31` instalados; snapshots 0079/0080. RustDesk arranca con
  `GDK_BACKEND=x11` (el backend Wayland no crea la ventana GLArea).
- **PC**: Syncthing activo (`syncthing@fransis`), mismas carpetas; Rebirth y DeckStation en
  `idle`; Wind Waker en `sendreceive` (copia inicial Odin→PC y backup del PC conservados).
- **Portal**: llega en uno o dos días. Ver `docs/ODIN3-PORTAL.md`; Armada 20261109 ya la soporta,
  pero su DTB `odin3portal` no expone `cdsp`/NPU (Armada #989). Batocera 44 tiene el fix de 30 Hz
  con OpenABL 1.2. Pocknix beta `v0.5.0-odin3-beta.1` es solo Odin 3.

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

- Kernel **`7.2.15-18`** instalado: incluye `2606` (cap `RX_RX0/RX_RX1 Digital Volume` a 84,
  0 dB en `ayn,odin3`/`ayn,odin3portal), `0089` (reset del WCD939x sin trimear) y el cierre de
  audio por perfiles; 16 GPU `2170/2171` descartado por suspensión.
- BSP **`0.2.0-69`** instalado (02/12 20:55): UCM con `HP Digital Playback Volume` →
  `RX_RX0/RX_RX1 Digital Volume`; `pocknix-hph-level` retirado (servicio y binario).
- Audio: **0089 resolvió los cortes**; replugs OK. El sink expone `HW_VOLUME_CTRL`, pero
  **PipeWire 1.6.11 sigue moviendo el nodo en software**; el `HP Digital` interno de la UCM no
  es el slider. La ganancia de PA no manda con el compander. `pocknix-hph-level` usa numids
  viejos → **retirado en BSP 69**; el audio queda como está.
- DeckStation/Panel **instalados** (04/12): Hooandee **Panel 0.102.0**,
  `pocknix-decky 0.1.0-78`, `pocknix-system-overlay 0.1.0-17`; parche MAKO ARM rebasado
  (`VERSION5_ARM=5.0.0`; `pocknix-panel-control-patch` OK); MAKO plugin + payload ARM.
  `pocknix-control` (CalvOS Control) ya detecta MAKO v5; PR **#1524** sigue abierto.
- **Turnip**: `pocknix-turnip-arm 20261202-1` instalado; 8 Mesas (25.0.7…26.3.1) +
  **27.0.0devel** (`be1c9063`, MR!46796).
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
  `linux-hd` (`a1406d0`): build Linux x86_64/aarch64 **y Windows (MinGW)**, `build-linux-arm64.sh`
  + `Dockerfile.arm64`, `zelda3.ini` ES/HD, **menús/opciones, menú de objetos/equipo y avisos del
  HUD en español**, **selector de shaders** y **VSync**. Fixes: la fluidez >60 Hz apagada ya no
  acelera; **audio MSU** ya no se queda mudo/bajo tras cargar o un fundido. Release
  `linux-hd-es-audio-2026.12.03` (x86_64 + aarch64 + Windows .exe). El selector de idiomas se
  queda (es/it/en).
- **Zelda 3 HD · logros locales (03/12)**: rama `linux-hd-ra-local` (`8abd3ea`) en el fork;
  `rcheevos` local, **109 definiciones** de ALTTP (game 355), página "Logros", aviso al
  desbloquear y progreso en `saves/achievements.dat`; x86_64 compilado/probado (109 activadas,
  página y carga de progreso). ARM64/Windows sin compilar (build ARM64 cancelado a petición);
  online RA, launcher y vídeo de intro MSU pendientes.
- **Zelda 3 HD upstream**: PRs abiertas a `ghost19880/zelda3`: **#2** (menú ES + menú de
  objetos/HUD + selector de shaders), **#3** (scripts Linux x86_64/aarch64), **#4** (fix de
  pacing a 60 Hz + VSync, con parse en `[Graphics]`) y **#5** (audio MSU tras cargar/fundido);
  pendientes de revisión del autor. El PAT fino de `git` no crea repos; el fork se hizo con el OAuth de `gh` del PC.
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
- **MAKO/Panel/BSP**: ✅ instalados en la Odin (BSP 69, decky 76, overlay 16); parche MAKO
  ARM aplicado. `mako-check` valida contra el Panel vendorizado (main solo aviso).
- **Turnip**: ✅ `pocknix-turnip-arm 20261202-1` instalado (8 Mesas + 27.0.0devel).
- **RP5 preview**: target `sm8250` **preparado**, pero **el build no se lanza ahora**: se
  compila junto al Odin solo en la release (`tools/build-both.sh`, `DEVICES="sm8750 sm8250"`).
  La imagen RP5 saldrá como preview; kernel/BSP/firmware de Pocknix, sin parches sm8750.
  Listas con `pocknix-decky` 77/`pocknix-system-overlay`/`pocknix-branding`; perfil
  `retroid_pocket_5`; `docs/RP5-CALVOS.md`.
- **Odin**: ✅ online; paquetes instalados 02/12 20:55; **modo trabajo OFF** (perfil medio,
  pantalla encendida) para las pruebas. Zelda 3 HD ARM64 en `/home/deck/zelda3-es` (assets ES,
  sprites, shaders y MSU). Kernel 7.2.15.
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
  (~800 MB). Windows (Wine) y x86_64 (Xvfb) validados; aarch64 renderiza bajo qemu.
- 02/12 20:55: Odin online; BSP 69, decky 76, overlay 16 y Turnip 20261202 instalados;
  `pocknix-hph-level` fuera; Panel 0.101.1 + parche MAKO ARM; luego modo trabajo OFF para
  pruebas (pantalla on).
- 03/12: logros locales RA en `linux-hd-ra-local` (`8abd3ea`): 109 definiciones, menú
  "Logros", aviso y guardado; x86_64 verificado con Xvfb. Build ARM64 cancelado a petición;
  sin conexión online ni subida de puntos.
- 02/12 noche: menús/opciones, menú de objetos/equipo y HUD del Zelda 3 HD en español;
  **selector de shaders**, **fix de 60 Hz** + **VSync** y **fix de audio MSU** (la música no
  se queda muda/baja tras cargar o fundido; captura SDL disk: RMS 20 -> 1600-2500). Windows/
  MinGW `zelda3.exe` compilado y probado en Wine. Commit `a1406d0`, release
  `linux-hd-es-audio-2026.12.03`; ARM64 copiado a `/home/deck/zelda3-es`; PR #4/#5.

## Cierre 04/12/2026 (aplicado en la Odin)

- `pocknix-os` rama **`cierre-20261204`**: `3cc12090` (kernel/audio/DP/GPU, BSP 69,
  mesa/FEX, DeckStation), `3df9f233` (Panel **0.102.0** + parche ARM MAKO) y `4bf3418e`
  (kernel **7.2.15-15**).
- Rama de prueba **`prueba-gpu-20261204`** (`4be1021b`): kernel **7.2.15-16** con GPU
  `2170/2171`. **Descartado**: la primera suspensión de 120 s no volvió a responder; se
  volvió al 15. El 15 pasó suspensión de 120 s y 600 s con el mismo `boot_id`.
- Paquetes en `build/localrepo`: `linux-pocknix-sm8750 7.2.15-15` (y 16 en curso),
  `pocknix-decky 0.1.0-78`, `pocknix-system-overlay 0.1.0-17`, `pocknix-bsp-sm8750 0.2.0-69`,
  `pocknix-bsp-common 0.1.0-31`, `mesa 26.3.1`, FEX 2611; Turnip 20261202 ya en repo.
- **Odin**: acceso SSH restaurado. Instalado **kernel 15**, `pocknix-decky 78`,
  `system-overlay 17` y **Panel 0.102.0** en `/home/deck/homebrew` (MAKO ARM/HDR reaplicados);
  BSP 69, bsp-common 31, mesa 26.3.1 y Turnip 20261202 al día. Modo trabajo armado con servicio
  temporal `calvos-remote-work-mode` (reaplica al arrancar).
- **Pruebas**: kernel 15 suspend 120/600 PASS; Panel 0.102.0 activo; pendientes DP/dock,
  audio/replugs OK; BL3 descartado (apunte erróneo). El kernel 16 GPU no se usa. Imagen solo tras esas pruebas.
- **Audio (04/12)**: tras el 2.º replug el sink `alsa_output...Speaker` quedó al **25 %
  (-36 dB)**; subido a 100 % (también `device.audio_group` y el EQ) y se mantiene. No es el
  códec; si vuelve a caer tras reiniciar, añadir regla de WirePlumber para fijar el sink.
- **The Quarry / Mesa por juego (04/12)**: la selección `26.3.0-valve` ya se aplica. Bug:
  `pocknix-proton-wrapper` solo ponía `VK_DRIVER_FILES`/`VK_ICD_FILENAMES` si estaban vacíos y
  pressure-vessel los pre-sembraba; corregido para que la elección explícita gane. Verificado: el
  override de pressure-vessel carga `/run/host/usr/share/pocknix/vk-arm/26.3.0-valve/libvulkan_freedreno.so`
  (el env literal sigue mostrando el ICD de pv; es normal). Fuente commit `346af369`
  (`cierre-20261204`, pusheado); instalado a mano en la Odin con backup
  `/usr/lib/pocknix/pocknix-proton-wrapper.bak-20261204-fix-mesa`; **falta reconstruir
  `pocknix-steam`/imagen** para que el fix no se pierda. MAKO activo; DP/dock no disponible.
- **Armada**: `0038/0049` (GPU/A830) activos; `0087/0088/0089` en 2114/2115/2605; `2170/2171`
  solo en el kernel de prueba; `0083/0090/0091` pendientes. El informe de 15 es por nombres.
- **Holodor**: release 20261201 con OpenABL v1.1/hooks de audio; kernel 7.1.3 más viejo; no se
  adopta nada.

## Cierre 04/12/2026 — CalvOS 1.4 e imágenes

- Imágenes construidas y subidas a Telegram:
  - `calvos-sm8750-20261204-sd.img.zst` (11 GB, kernel 7.2.15-15), 3 partes.
  - `calvos-sm8250-20261204-sd.img.zst` (12 GB, kernel 7.2.0), 3 partes.
- Branding de artefactos a `calvos-*` (`CALVOS_IMAGE_BASENAME`); paquetes,
  repos y labels internos siguen `pocknix-*` a propósito.
- sm8250: reparados bootloader (`ROCKNIX ABL v1.2`), donor DXVK 2.7 y
  `proton-ge-dxvk2`; `kernel-cmdline` añadido al rootfs (el BSP aún no lo trae);
  corregidos los `.so` de libretro con uid 1000.
- Watchdogs: token Telegram válido, token GitHub en MAKO/releases, Peanuts como
  `fransis`, Batocera añadido y tracker central en el portátil.
- Zelda3 aarch64 actualizado en `/home/deck/zelda3-es` con RA local, menú y
  sprites; release x86_64 `linux-hd-es-ra-2026.12.04`.
- La subida automática a R2 falló por `/root/.config/rclone/rclone.conf`; las
  imágenes se subieron a mano a Telegram y los checksums quedan en la release
  `calvos-1.4`.
- Kernel sin tocar: 7.2.15/7.2.0; 7.3.7 pendiente de rebase (181 parches).
- Limpieza: borradas imágenes/partes locales, rootfs y chroots; conservados
  `build/localrepo`, `cache` y `kernel`.


## 11/12/2026 — Odin 3 Portal operativa

- Portal `192.168.4.26`, kernel **7.2.15-21**, paquete instalado; DTB con **ADSP enabled**.
- Audio: tarjeta `SM8750-AYN-Portal`, sink y micro en PipeWire; pinctrl enlazado.
- Batería: `Charging` ~66 %, ~3 A. La propiedad USB 14 es **activa en bajo**; `auto` ya carga
  con el parche `0906`. Workaround en kernels viejos: `echo inhibit-charge > .../charge_behaviour`.
- `/flash` FAT 253 MiB: hook de boot necesita espacio; limpiar `Image.bak`/`KERNEL.bak`/
  `modules-*.tar.zst` si falla. Hay ~146 MiB libres.
- Pendiente: CDSP/NPU (sin `cdsp`), suspensión/DP y confirmar audio por altavoz.

## 11/12/2026 — instalación interna completada
- `pocknix-install-internal --yes --userdata-gib 16` completado en `/dev/sda`.
- Android userdata reducido a 16 GiB (reset de fábrica); `sda18` ROCKNIX FAT y
  `sda19` POCKNIX_ROOT btrfs (~468 GB), clone de 22 GiB.
- Para arrancar: apagar, quitar la SD y encender; OpenABL arranca la interna antes que SD.

## 12/12/2026 — Portal en modo trabajo
- Keyring Pocknix antiguo 80BE importado desde la SD de 1 TB; `pacman -Syu` OK.
- `calvos-welcome` actualizado a 0.1.0-4: autostart, Herramientas en Servicios y QML con Syncthing.
- Colores: perfil global `profiles.json` pasado a solid/100; LEDs rojos de ambos sticks a 255.
- Zelda 3: restaurado binario antiguo con audio; el nuevo escribía silencio. Launcher lo manda al EQ
  (sink que controlan los botones de volumen), no al ALSA directo.
- WProton: ARM 2.15 es la última compatible; repo ARM 1.60 y x86 2.35 no aplican.
- Shuuri Pocknix: build de prueba en `pocknix-upstream-test` iniciado; SD USB `/dev/sde` reservada.

## 12/12/2026 — Android recuperado en la Portal (OpenABL 1.3 + f2fs)

- Síntoma: Android no arrancaba tras la instalación interna. El ABL cargaba el slot `a` y el
  kernel arrancaba sin consola visible (`console=ttynull`), pero Android se quedaba en negro.
- Diagnóstico: `super` (sda15) intacto con `system/vendor/product/odm` A/B; `boot_a`,
  `vendor_boot_a`, `dtbo_a`, `vbmeta_a` válidos; AVB desactivado (`orange`); `misc` vacío.
  Causa real: **OpenABL 1.2 no pasaba `androidboot.verifiedbootstate`** en dispositivos
  desbloqueados, y Android no llegaba a montar `/data`.
- Arreglo: **OpenABL v1.3** flasheado en `abl_a` y verificado (`e09011ca…`). `abl_b` se dejó
  con el ABL original de Qualcomm como red de seguridad. Android arranca.
- Instalador interno corregido en `pocknix-tools 0.1.0-33`:
  - `userdata`: `mkfs.f2fs -O encrypt,extra_attr,project_quota` (antes solo se borraban 8 MiB).
  - `metadata`: `mkfs.f2fs -O encrypt,extra_attr` (claves FBE viejas impedían montar `/data`).
  - dependencia `f2fs-tools`; `pocknix-uninstall-internal` aplica lo mismo al restaurar.
- `pocknix-bootloader-sm8750 1.2-3`: kit `openabl/` **1.3** con el ELF SM8750 verificado.
  El centro de soporte ya está sincronizado con el árbol (`_openablver=1.3`, tarball
  `be63fc27…`); los instaladores de PC `tools/openabl-flash` también descargan 1.3.
- Estado en la consola: `abl_a` = OpenABL 1.3; `abl_b` = stock. Ese `mixed` es **intencional**:
  conserva el ABL de serie como vuelta atrás. Kits instalados aún 1.2; pendiente `pacman -U` de
  `pocknix-tools-0.1.0-33` + `pocknix-bootloader-sm8750-1.2-3`. **No ejecutar**
  `pocknix-update-abl` mientras se conserve `abl_b`: escribe los dos slots. `openabl-update`
  (nuevo en 1.3, no empaquetado) también escribe ambos. Procedimiento actualizado en
  `docs/OPENABL-FASTBOOT-SIN-ROOT.md`.
- Backups del bootloader en el portátil: `~/openabl-backup/` (`abl_a-v1.2.img`,
  `abl_b-stock.img`, `misc-before.img`).

## 12/12/2026 — extracción del Android 15 de la Portal

- Acceso por ADB Wi-Fi (emparejado); build `eng.Odin3P.20261202.184949`, slot `_b`.
- Volcado completo en `/home/fransis/odin3-portal-android-dump` (PC + portátil, `SHA256SUMS`):
  vendor/etc, firmware, dsp, vendor_dlkm, system_dlkm, lib64/hw, acdbdata, odm y bootanimation.
- Exclusivo de la Portal identificado: panel `vtdr6130,o3p` (1080x1920, 120/60 Hz, HDR10),
  táctil **FocalTech fts_ts**, hápticos `qcom-hv-haptics`, sensores **qmi8658/qmc6308/bu52053**
  (configs `pakala_*`), audio `sun-qrd-snd-card` + **AW883xx** + ACDB `sun_qrd*`, UFS KIOXIA.
- Integrado en `pocknix-os` (commit `67591221`): `adsp.mbn` (sha `9f61225f…`), `adsp_dtb.mbn`
  (`3cc95e31…`) y `aw883xx_acf.bin` (`45942be0…`) de la Portal en
  `qcom/sm8750/ayn/odin3portal/`, y stream `frames-odin3portal.raw.zst` para el splash.
  El player elige Odin 3 u Odin 3 Portal por `/proc/device-tree/model`.
- Artefactos pequeños (17 MB) en `pocknix-odin3-support/artifacts/odin3-portal-android/`
  y doc `docs/ODIN3-PORTAL-ANDROID-DUMP.md`.
- Pendiente: `/mnt/vendor/persist` (root-only; extraer desde CalvOS con `sda5`), CDSP/NPU
  (Android no trae firmware `cdsp`), y probar el splash en la Portal.

## 12/12/2026 — HDR de la Portal (limitación conocida)

- Gamescope reporta `GAMESCOPE_DISPLAY_SUPPORTS_HDR=1` y `HDR_ENABLED=1`; perfil propio
  `ayn.vtdr6130.o3p.oled.lua` (420 nits) y `GAMESCOPE_INTERNAL_DEVICE_ID=ayn-odin-3-portal`.
- Añadidos `ENABLE_HDR_WSI=1`, `DXVK_HDR=1`, `PROTON_ENABLE_HDR=1` y perfil
  `ayn_odin3portal` (hdr) en Panel de Control.
- **Wind Waker HD (recomp nativo)** sigue sin ofrecer el toggle de HDR, incluso con el perfil
  a 650 nits como la Odin 3. Se acepta como limitación del juego/capa WSI; se revierte el
  perfil a los 420 nits reales del panel. El resto de HDR de gamescope queda operativo.

## 12/12/2026 — Suspensión, carga y mandos (Portal)

- **Suspensión**: `s2idle` y `deep` funcionan (`suspend_stats.success=2`). El primer intento
  falló con `vhci_hcd.0` (`EBUSY`); el reintento entra bien. `mem_sleep` por defecto `deep`.
  Despierta con el botón de encendido; pantalla/DSI, gamescope, `wlan0` y audio sobreviven.
- **Carga**: PD a 9 V / ~2,9 A, `Charging`/`Fast`, ~12,8 W netos; límites de salud 70–80 %.
- **Audio/mic/rumble**: tono en el sink `AYN Odin 3 Portal EQ`, micro con pico -3,3 dB y
  vibración OK.
- **`pocknix-gamepad-quit`**: faltaba `/usr/local/bin/pocknix-gamepad-quit` y el servicio de
  usuario reiniciaba cada 3 s. Instalado desde `tools/`; ahora `active (running)`.
- Pendiente: DP/dock, sensores en sesión local, CDSP/NPU. Errores menores recurrentes:
  `ufshcd_set_timestamp_attr -22`, `iwd if_nametoindex`, `ath12k DMA-FQ` y `vhci_hcd` al
  primer suspend.


## 12/12/2026 — Dock/DP de la Portal: prueba no concluyente

- Dock conectado a la Portal; **no detecta la pantalla externa**. El sospechoso es el dock
  (hardware defectuoso), no la consola, así que no se puede concluir nada de DP/altmode.
- No valorar todavía audio por DP, carga a través del dock, USB del dock ni estabilidad al
  conectar/desconectar. Repetir todo con un dock que funcione.
- Pendiente con dock bueno: `dock-check`, `drm_info`/`modetest`, UCSI/altmode, sink de audio
  DP, USB, carga y suspensión con el dock puesto.


## 12/12/2026 — OLED care arreglado en escritorio y modo juego

- Causas: el daemon usaba `WAYLAND_DISPLAY=wayland-0` (la Portal usa `wayland-1`),
  conservaba un fd de `event6` borrado y `poll()` devolvía `POLLNVAL` en bucle
  (~20 % CPU), se saltaba Steam/gamescope y la ventana SDL salía 1x1 en gamescope.
- Implementación: helper `oled-refresher-run` (descubre sesión, ejecuta como `deck`,
  lock y estado), refresher con ventana 1920x1080 + `GAMESCOPE_EXTERNAL_OVERLAY`,
  daemon sin el skip de juego y con comprobación de inodo de los event*.
- Pruebas: escritorio `desktop-wayland`, modo juego real `game-x11`, ambos a
  1920x1080; `xprop` confirma `GAMESCOPE_EXTERNAL_OVERLAY=1`; CPU del daemon estable.
- Pendiente: confirmar visualmente el destello sobre una partida real (la captura
  de gamescope no incluye la capa external-overlay).


## 13/12/2026 — SD Shuuri Pocknix (Odin 3): prueba de la beta oficial

- La tarjeta que había **no era la beta oficial**: usaba `KERNEL`/ROCKNIX ABL,
  kernel 7.2.10 #1, root sin paquetes pocknix en pacman y sin enlaces
  `~/.steam/steam`/`root`; gamescope abortaba con errores de DPU. No sirve para
  validar la beta de Shuuri.
- Se descargó y verificó la beta oficial `v0.5.0-odin3-beta.1`
  (`pocknix-sm8750-20261209-sd.img.zst`, sha256 `70b18e00…b3505`) y se escribió
  en `sde` (dd terminó con FLASH_DONE). La tarjeta tiene ahora `Image` 48 MB,
  `dtbs/`, `loader/entries/pocknix.conf` y `openabl/`; root Pocknix OS 0.5.0
  (base 20261023.1), kernel/módulos 7.2.10.
- La beta **solo arranca por OpenABL**; si la Odin 3 sigue con ROCKNIX ABL hay
  que instalar OpenABL antes de probar. Pendiente: instalarlo y arrancar la SD.
- `pocknix-steam` queda con la reparación idempotente de `~/.steam` (pkgrel 80)
  para nuestras imágenes, aunque la beta de Shuuri es independiente.
- Reporte enviado a `shuuri-labs/pocknix-os#217` (comment 7669565498): la beta 0.1.0-10 no trae
  `/etc/steamos-oobe-image` ni los stubs mandatory/initial; Steam salta la OOBE y pide login sin red.


## 13/12/2026 — Dock/DP y audio de la Portal resueltos

- Kernel **7.2.15-23** instalado en la Portal. Se reactivan `0620`-`0624` (altmode,
  host role, combo PHY, WCD mux) y se anaden `0625` (UCSI no pisa el mux, ROCKNIX
  #3680) y `0626` (guard WCD939x de Armada #755).
- El dock se fuerza a **Pin Assignment D (2 lanes DP + USB3)**; con C/E de 4 lanes
  el xHCI moria a los ~10 s y desaparecian teclado Ethernet. Con D: TV, teclado
  Logitech y Ethernet `r8152` estables.
- Audio DP: PCM `hw:0,3` (MultiMedia4). Servicio de usuario `pocknix-dp-audio`
  activa el mixer, crea `dp_audio`, lo deja por defecto y mueve los streams;
  `pocknix-audio-jack` se ajusta para no devolver el default al altavoz. Las
  teclas de volumen actuan sobre `dp_audio`.
- `pocknix-dp-force.service` deja `force_dp=1` al arrancar. La regla udev de USB
  que colgaba xHCI se retiro.
- Rollback de kernel: `-21` en `/home/deck` y en
  `/run/media/fransis/ROMS16TB/calvos-portal-kernel-7.2.15-21/`.
- Pendiente: validar suspension con este stack (0620-0624 se habian retirado por
  una regresion de suspend).


### Corrección 13/12/2026 15:43 — dock con TV + USB3

El estado anterior (D + sin USB3) no es el bueno. La combinación que funciona
es **USB role host + autosuspend -1 + Pin Assignment C (4 carriles) con
orientación reverse**. Con eso: DP-1 1080p con EDID, hub USB3 5000, Ethernet
1000 y audio `hw:0,3`. No es persistente aún; ver
`docs/DOCK-URGENTE-2026-12-13.md`. Las reglas udev 80/81 que fuerzan D deben
retirarse o reescribirse.

### Corrección final 13/12/2026 15:54 — dock estable TV + USB2

Validado tras reinicio: DP C con EDID 256 B y 1080p; USB2 (8BitDo, Logitech,
`r8152` 480), Ethernet 1000 y audio `hw:0,3`. El USB3 se desactiva a propósito
(regla 83) porque con DP C mata el xHCI. Servicio `pocknix-dock-mode` y reglas
80/81/83 documentados en `docs/DOCK-URGENTE-2026-12-13.md`. Pendiente: 4K,
audio/UCM, USB3/D+NB7, empaquetado y suspensión. Añadido a NEXT el repaso del
Proton ARM de Armada (game-launch/fixups/proton-inject).


### 14/12/2026 — BSP del dock empaquetado

`pocknix-os` **8b3c8cd0**: `pocknix-bsp-sm8750` instala `pocknix-dock-mode`,
`pocknix-dp-audio`, la regla 83 y la 80 con guarda Portal; el servicio queda
habilitado en `multi-user.target` y el de audio en `default.target` del usuario.
Pendiente build/instalación y pruebas en la Portal (apagada). Proton ARM: la
inyección x86 y la reparación `VID_28DE` ya estaban portadas; queda
`armada-fixups`/wrappers #839 y probar mando.
- BSP **0.2.0-74** compilado OK (`makepkg --nodeps`); paquete en `/home/fransis/pocknix-bsp-sm8750-0.2.0-74-any.pkg.tar.zst`. Falta instalarlo en la Portal (apagada) y validar.
- **Panel de Control 0.109.1** re-vendorizado en `pocknix-decky` **0.1.0-85** (commit **a7a98176**): parche ARM MAKO rebasado a `mako.py` 5.5.0 y build OK. Paquete en `/home/fransis/pocknix-decky-0.1.0-85-any.pkg.tar.zst`; falta instalar en la Portal (apagada).

## 14/12/2026 14:10 — Portal accesible por Tailscale (fuera de casa)

- Portal en `100.126.142.62` (Wi-Fi 192.168.1.17, sin dock conectado).
- Instalado `pocknix-decky 0.1.0-85` (snapshot 0014). Panel de Control del
  sistema 0.109.1; copia de `homebrew` actualizada de 0.102.0 a 0.109.1 con
  backup `.bak-v0.102.0-20261214`; `pocknix-panel-control-patch` aplicó MAKO
  arm64 y el puente de energía; Decky Loader reiniciado.
- **No** se instaló `pocknix-bsp-sm8750 0.2.0-74`: el kernel de la Portal sigue
  en 7.2.15-23 y el BSP 74 asume 0618 (kernel 24) para el UCM Dock; instalarlo
  antes podría tumbar el perfil de audio. Queda pendiente de kernel 24.
- `pocknix-bsp-sm8750` sigue 0.2.0-71, `pocknix-steam` 0.1.0-79.

## 14/12/2026 tarde — widget, Proton y pistas de Armada

- Widget propio retirado; instalado **KVitals** (`org.kde.plasma.kvitals`, applet 26)
  desde el repo de Yassine Amjad; `ksystemstats` activo. Muestra CPU/RAM/temp/freq;
  ventilador solo si KSysGuard lo expone.
- **Proton**: `pocknix-steam 0.1.0-81` (commit `d698f08b`) con
  `fix-compat-mapping.py`: borra el wildcard `"0"` de `CompatToolMapping` antes de
  arrancar Steam (con backup). Instalado en la Portal; config limpio.
- **NB7/Portal**: Armada **#949** confirma que la Portal no tiene NB7VPQ904M en
  SS; nuestro DTS común lo añadía. Corregido en `7268c15e`: SS directo en común,
  NB7 solo en Odin 3. Build de kernel lanzado.
- Armada **#949** además: UCSI manda `TYPEC_STATE_USB` tras DP C y apaga el PHY
  combo; workaround confirmado: unbind de `pmic_glink.ucsi.0` (coste: sin gadget
  USB). **#958/#960** merged 10/12 (DP interrupts/suspensión DP-only; parches
  0627-0632) pendientes de portar.
- Otros hilos: Zelda PR #2 cerrado por ghost19880; issue #7 (zoom) abierto y
  favorable. Hooandee PR #1524 sigue sin review; #1259 sin comentarios; shuuri
  #217 sin respuesta; ROCKNIX #3680/#3655 sin comentarios.
- **Kernel 7.2.15-24** compilado con el DTS nuevo (Portal sin NB7, `7268c15e`) y empaquetado aarch64: `/home/fransis/linux-pocknix-sm8750-7.2.15-24-aarch64.pkg.tar.zst`. No instalado en remoto; falta probar arranque y luego BSP 74.

## 17/12/2026 — Paquetes 17/12 y Zelda RA (sin instalar en Odin/Portal)

- Staging **`/home/fransis/pocknix-20261217/`** con `SHA256SUMS`: kernel 27 (`linux-pocknix-sm8750-7.2.15-27`),
  `pocknix-decky 0.1.0-87` + `pocknix-system-overlay 0.1.0-19` (Panel 0.111.0/MAKO ARM), `proton-cachyos 11.0.20261204-1`,
  `gamescope ...-2`, `mesa 2:26.3.1-2` + `vulkan-freedreno 2:26.3.1-2`, y `zelda3-20261217-upstream-ra.zip`.
- Subcarpeta **`rp5-sm8250/`**: `gamescope`, `mesa`, `vulkan-freedreno`, `proton-cachyos-dxvk2 11.0.20261204-1`
  y `proton-ge-dxvk2 11.19-1`. El mirror `pocknix.shuuri.net/mirror` devuelve 404; donor DXVK vendorizado
  en `packages/soc/proton-ge-dxvk2/` (commit OS `27a26118`, donante idéntico a `pocknix-dxvk2-donor`).
- **Zelda**: `linux-hd` fusionado con upstream hasta `96c72a0` (`98e4603`); `linux-hd-ra-local` fusionado con
  `linux-hd` (`2750d7d`) conservando RA local (rcheevos, página propia, badges), logros nuevos de upstream,
  intro/rumble/launcher y selector de sprites. Builds x86_64+aarch64; ramas subidas a `arcadematicas/zelda3`.
- **Qualcomm**: revisados DP qcom-7.2; aplican limpio `f3b4af67`, `04772904`, `0a4f4ff5`; `04318996` requiere rebase.
  Anotado en `docs/QUALCOMM-WATCH.md` (commit `9918330`) para kernel 28.
- Pendiente: instalar/probar en Odin/Portal cuando encienda (FFRS `-dx11`, suspensión, audio, panel, Zelda RA);
  dock/DP/4K siguen bloqueados por hardware.

## 17/12/2026 15:58 — CDSP/HTP v79 ONLINE en Portal (kernel 28)

- Instalado en Portal por fases: `fastrpc 1.0.10-1`, `pocknix-hexagon-dsp-sm8750 0.1.0-1`,
  `pocknix-bsp-sm8750 0.2.0-76` (snapshot 0019) y `linux-pocknix-sm8750 7.2.15-28`
  (snapshot 0020). Boot OK a la primera; `/flash` 289 MiB libres tras limpiar backups
  antiguos; `KERNEL.bak` conservado; backup kernel 26 en `/home/deck/rollback/cdsp-20261217/`.
- Estado tras reinicio: `remoteproc2 = cdsp state=running fw=qcom/sm8750/ayn/odin3/cdsp.mbn`;
  `/dev/fastrpc-cdsp` root:fastrpc 0640; `/dev/fastrpc-cdsp-secure`; `cdsprpcd.service`
  activo, 0 reinicios, abre nodos seguros y carga `libc++.so.1`/`libc++abi.so.1`; ADSP y
  `hexagonrpcd-adsp-sensorspd` siguen activos. `pocknix-hexagon-dsp-sm8750` enmascara
  adsprpcd/sdsprpcd/etc para no conflictuar con sensores.
- Pendiente: probar QNN/QAIRT/HTP real (no instalado aún); validar suspensión con CDSP;
  replicar en Odin 3 (sin tocar aún); Portal quedó apagada.
- Rama `pocknix-os`: `cdsp-npu-armada` (commits `591c95ea`, `bd81ce68`, `fff278e8`),
  paquetes en `/home/fransis/pocknix-cdsp-20261217/`.
- 17/12/2026 noche: suspensión profunda (deep) en Portal con CDSP OK (303 s, mismo boot_id,
  cdsp/adsp/soccp running, cdsprpcd activo 0 reinicios, /dev/fastrpc-cdsp presente; único
  warning ajeno cfg80211/iwd). `fastrpc-healthcheck` (compilado en PC, ejecutado en Portal):
  CDSP Online, UnsignedPD Yes, FastRPC Support Yes; build ID CDSP.HT.3.1-00847.1; ADSP sin
  shell build ID (esperado, no es nuestro target).
- 17/12/2026 cierre: CDSP/HTP v79 **operativo en Portal** (kernel 28, fastrpc 1.0.10,
  pocknix-hexagon-dsp-sm8750, BSP 76); suspend deep y fastrpc-healthcheck PASS. Sin QNN/QAIRT
  no hay inferencia aún; se deja habilitado y documentado en `docs/CDSP-NPU-ESTADO-2026-12.md`.
  Portal apagada; Odin 3 no será objetivo futuro (CDSP/HTP equivalente; DTS común; Portal es la
  referencia validada). Rama `cdsp-npu-armada` fusionada en `updates-20261206` (`fff278e8`).
## 18/12/2026 — novedades de repos y Zelda

- **Zelda 3 HD**: `linux-hd-ra-local` fusionada con `ghost19880/zelda3` `564b2b5` (2 commits nuevos:
  opciones GBA bloqueadas y "Room below in pits" suelos que caen) -> merge `b894ed0`, subido.
  Builds x86_64 + aarch64 OK; zip `/home/fransis/zelda3-20261218-upstream-ra.zip`. Se mantiene
  todo lo nuestro (RA local, logros upstream, intro/rumble/launcher/sprites/shaders/ES/VSync/MSU).
- **Releases 18/12**: Panel de Control 0.113.0 (reportes/analíticas; seguimos en 0.111.0, no urgente);
  ARMSX2 3.0.4 con AppImage Linux arm64 (TV mode/Dynamic Pacing/Vulkan; pendiente decidir si se
  actualiza paquete o se deja al updater de DeckStation); Peanuts PR #130 sigue abierto (repo movido
  a dev e3757a344, sin H.264 aún).
- **Qualcomm**: sin novedades NPU/QNN/CDSP; solo ruido menor (usb driver 1.0.6.9, kernel-config PR #412).
- **Pocknix upstream 17/12**: Moonlight Vulkan (#218), SMB share/tools 34, Dolphin Wii seed, fix UFS
  #226, PRs sm8250 s2idle/USB; no urgente para Portal.
## 19/12/2026 — prototipo CalvOS Control (QML)

- Rama `pocknix-os` `calvos-control` (commit `42094393`): paquete QML `calvos-control 0.1.0-1`
  sobre `pocknix-ui`, con `--welcome` (pantallas actuales del asistente, mismo marcador) y
  `--tools` (panel moderno inicial de Servicios: SSH, Compartir/SMB, Syncthing + botón a
  `pocknix-tools` clásico). Instalado en Portal (snapshot 0021) y cargado sin errores QML en
  offscreen y Wayland; no sustituye aún autostart ni `pocknix-tools` (fallback).
- Pendiente: verlo en pantalla, pulir diseño/navegación mando y migrar el resto de Tools.

> **20/12/2026 — Dock Portal (kernel 31/BSP 80/firmware 9)**: carga rápida restaurada (8,5 V/2,45 A; +3,7 A batería) con firmware ADSP stock Portal 9130 mAh y sin el `0906` invertido; audio EQ->Dock HDMI estable. DP Pin C con EDID y Ethernet USB2 1000 Mb/s; hub USB3 5 Gbps solo sin pantalla/altmode. Forzar Pin D no da EDID y deja PD en 5 V: limitación del dock. Doc en `docs/ODIN3-PORTAL.md`.

## 20/12/2026 — CalvOS Control integrado (QML)

- Rama `pocknix-os` `calvos-control` (merge de `calvos-recomps` + commits de control): `calvos-control 0.1.0-4` completo sobre `pocknix-ui`, con 4 páginas: **Servicios** (SSH/SMB/Syncthing), **Sistema** (equipo, perfil, servicios, base de paquetes y `pocknix-base status`), **Mantenimiento** (modo locked/rolling, snapshots del sistema e internos con rollback, instalador interno, bootloader ABL) y **Juegos/Emulación** (DeckStation, capa de emulación, ajustes por defecto de emuladores, WProton y Lossless.dll de MAKO). Se eliminó el botón de fallback a `pocknix-tools` clásico (el CLI sigue instalado para compatibilidad).
- Integración: `calvos-control` depende de `calvos-welcome`, `konsole` y `kdialog`; `pocknix-desktop-full 0.1.0-7` depende de `calvos-control`; `calvos-welcome 0.1.0-5` autostart delega en `calvos-control --welcome` si existe.
- Validado en Portal: instalados `calvos-control 0.1.0-4`, `calvos-welcome 0.1.0-5`, `pocknix-desktop-full 0.1.0-7`; `Tools.qml` carga sin errores QML/avisos en offscreen y Wayland (`timeout` 5-6 s, log vacío). Acciones de CLI comprobadas: `pocknix-base status` (LOCKED, snapshot 20261118), `pocknix-rollback --list` (0025-0029), `pocknix-layer status` (installed=no), `pocknix-update-abl --status` (uptodate, OpenABL 1.3). `pocknix-roms-init` no existe sin capa de emulación: la UI lo trata como lista vacía, no como error.

## 22/12/2026 — kernel-next 7.3.10-2 en Portal

- Instalado `linux-pocknix-sm8750 7.3.10-2` (snapshot 0033; backup 7.2.15-31 en `/home/deck/kernel-backup-20261221-7.2.15`). Guía Kettle/Armada/ROCKNIX; parches `35-nextfix`+`36-kettle`, DTS 7.3 (crypto/WSA/TNOC off, sin pcie wake-gpios/usb wakeup-source), 0521 retirado.
- Portal: cmdline s2idle; loader sin oops=panic para diagnóstico; deshabilitados `calvos-portal-bringup` (Oops qcom_battmgr), `pocknix-hdr-restore` (bloqueo 3 min), masked `pocknix-fake-suspend`; `zz-wifi`/recover fuera; hook `zzz-sensors-settle`. UFS/APM errors 0; GPU 119.8 fps/Vulkan, audio, CDSP OK.
- Suspensión: s2idle 2/2 ciclos RTC OK (mismo boot_id, pantalla/KWin/WiFi); deep 2 ciclos cortos resumen pero WiFi ath12k flapea después. s2idle queda por defecto; deep no validado a largo.
- Mañana: dock/DP/audio DP/Ethernet/PD+carga, arranque con dock y s2idle con dock; publicar BSP 81 y decidir deep.

## 22/12/2026 — Decky UI en modo juego (rollback loader)

- En Portal el modo juego no mostraba Decky/CalvOS Control/Panel de Control: el auto-update de `pocknix-decky` había instalado Decky Loader `v4.0.0`, cuya frontend falla en la Steam arm64 actual con `TypeError: Cannot read properties of undefined (reading 'jsx')` (`http://localhost:1337/frontend/index.js?v=v4.0.0`).
- Restaurado `PluginLoader` a `v3.3.1` (backup `PluginLoader.bak-v3.3.1-20261219-100507`), `pocknix-decky-loader` arranca v3.3.1 y carga sin error `Colores`, `Panel de Control 0.109.1`, `SteamGridDB`, `MAKO`, `CalvOS Control 0.1.0` y `CSS Loader 2.1.2`; frontend Decky inyectado. Desactivado `pocknix-decky-update.timer` para que no vuelva a subir a v4.0.0; runtime y bundle del paquete (`/usr/share/decky-loader`) quedan en v3.3.1.

## 22/12/2026 — paquetes actualizados y decisiones

- Publicado en `[pocknix-shared]` (R2): `pocknix-decky 0.1.0-88` (Panel 0.116.0 + parche ARM MAKO rebasado), `pocknix-system-overlay 0.1.0-20` e `inputplumber 0.86.0-1`; URLs públicas 200. Gate `stage-shared` falló por deuda preexistente (`zenity`, `qt6-wayland`, `gst-plugin-pipewire`, `xdotool`, `calvos-decomps-tools`, `calvos-dotnet-x86_64`) y se publicó con `POCKNIX_STAGE_NOCHECK=1` tras verificar delta exacto.
- En `pocknix-os` rama `calvos-control` commit `866ec528`: Panel 0.116.0, mesa 26.3.2-1 (0025 rebasado, 12 parches aplican), FEX 2612.1.20261210.89de3589-1, InputPlumber 0.86.0-1.
- Decisión Fransis: **mantener nuestros paquetes Mesa multi-rama** (`25.0`-`26.1` + `26.3` + `26.3.0-valve` + `27.0.0devel git`); no adoptar todavía el `pocknix-turnip-arm 20261214` de upstream que elimina las ramas antiguas.
- **Gamescope 3.17.1 (Valve/ROCKNIX) apuntado**: no actualizar hasta pasar las pruebas de dock/Portal; el salto desde OGC 3.16.31 exige rebasar nuestros 28 parches de HDR/lease/rotación. Si el dock queda OK, nos ponemos con ello.

## 22/12/2026 — validación dock + TV + cargador con kernel 7.3.10-2

- **Arranque en frío con dock conectado** (TV Samsung, cargador, Ethernet): `card1-DP-1` connected/enabled a 1920x1080 60 Hz (EDID Samsung, DSI interna deshabilitada), audio DP con ELD (FL/FR LPCM 48 kHz) y sinks `alsa_output.platform-sound.Dock__HDMI__sink` / `dp_audio`; `enu1u4` a 1000 Mb/s por hub USB3 a 5 Gbps; PD 8.5 V/2.44 A, batería cargando ~13 W (77 %); sin avisos de `qcom-battmgr-usb`; audio por TV confirmado por Fransis.
- **Hotplug en caliente** (antes del reinicio): USB3 + Ethernet 1000 Mb/s funcionan, pero DP-1 queda `disconnected`, PD se queda en 5 V/1.5 A y aparecen ~1478 avisos `qcom-battmgr-usb: driver reporting unavailable enum value 9`. El arranque en frío con dock lo resuelve; queda pendiente revisar hotplug.
- **s2idle con dock**: un ciclo RTC 35 s vía `systemctl suspend` (no `rtcwake -m mem` directo, que se salta los hooks y falla con `vhci_hcd -16`): mismo boot_id, DP-1 connected/enabled, Ethernet up, carga 8.5 V, servicios activos; `zz-inputplumber` suelta/recupera el vhci correctamente; `suspend_stats success=1` (el único fail fue el intento directo con `rtcwake`). El hook registra que el rol USB se pierde durante la suspensión y suspende con role=device; al despertar vuelve a funcionar.

## 24/12/2026 — GTA Stories Recompiled (LCS/VCS): ¿se puede jugar en castellano?

- Pregunta de Fransis sobre `/run/media/fransis/ROMS16TB/decomps/GTA VCS/GTA-Stories-Recompiled-0.3.4-source` (repo `batinium/gta-stories-recompiled`; el `GTA_VCS.iso` USA está dentro de la carpeta source).
- Conclusión: el proyecto SOLO arranca discos USA (SLUS-21423/21590); los docs dicen "Other regions aren't supported". No hay sistema de idiomas propio: ese existe en el proyecto hermano `gta-sa-ps2-recompiled` (`docs/LANGUAGES.md`: forzar idioma, carpeta `languages`, español).
- Vía viable documentada en `docs/LCS.md` (sección Mods): el mod loader tiene `replace disc=TEXT/ENGLISH.GXT file=...` (servir un fichero completo del disco desde el mod, probado y funcionando) y la herramienta `tools/gxt_edit.py` extrae/edita cadenas GXT in-place (misma longitud o menor).
- Plan castellano: servir un GXT español en lugar de `TEXT/ENGLISH.GXT` vía mod `replace` (GXT español extraído de un disco Europe SLES aparte, o traducido con gxt_edit.py). Pendiente: confirmar los .GXT reales del ISO y montar el mod si Fransis lo pide.

## 24/12/2026 — GTA Stories Recompiled: mods de español VCS y LCS

- VCS: el disco USA ya trae `SPANISH.GXT` (idéntico al europeo, 630512 B, 2553 claves = lista idéntica a `ENGLISH.GXT`); mod `replace` en `~/.local/share/GTAStoriesRecomp/VCS/mods` (`spanish/SPANISH.GXT` + `active.txt`: `ENGLISH.GXT`/`AMERICAN.GXT` raíz y `TEXT/`).
- **Bug del loader en VCS**: `kVcsIndex` de `src/game/vcs_mods.cpp` usaba lsnOff=4/sizeOff=8; el índice real VCS (FUN_002209f0 generado) es `{name,0,LSN,size}` → LSN en +8 y tamaño en +0xC (como LCS). El `replace` escribía el tamaño en el campo LSN (corrompía el índice) → cuelgue tras los créditos. Corregido a `{…,16,8,0xC}` + `traceOpen` de `vcs_overrides.cpp` (`e[2]`/`e[3]`); rebuild `--opt lto` (`build/vcs`, ThinLTO, 103 MB).
- LCS: recompilado desde `Grand Theft Auto - Liberty City Stories (USA).iso` (SLUS-21423 v1.01): `generated-lcs/` + `build/lcs/lcs` (ThinLTO, 79 MB). El disco USA solo tiene `TEXT/ENGLISH.GXT` (534868 B); del Europeo (SLES_541.35) se extrajo `TEXT/SPANISH.GXT` (555252 B, mismas 91 tablas y 2481 claves, misma lista). Mod en `~/.local/share/GTAStoriesRecomp/LCS/mods` (`spanish/SPANISH.GXT` + `active.txt` con `replace disc=TEXT/ENGLISH.GXT`).
- Verificado en runs ocultas: VCS LTO pasa créditos y entra en juego (exit 124, sin crash; applied.txt con `was 0x1163a3, 587924`); LCS nueva partida → gameplay en 29 s, captura con texto en español ("Pulsa △ para entrar o salir de un vehículo."). Con crash falso previo al cerrar Xvfb (XIO en X server) → hacer start+newgame+shot+quit dentro del mismo `xvfb-run`.
- Sin packs de texturas en el proyecto: solo `model id=… dff= txd=` (coche/arma), `stream index=` y `replace` de fichero; retextures solo-`.txd` "not used"; ningún pack HD publicado. El GXT PSP español no vale (tabla de acentos propia y 34 claves PS2 de menos).
- Aviso 19:05: al lanzar desde el launcher ambos juegos salían en inglés: `stories_auto.py`/`mods.py` reescribió `active.txt` (solo los packs automáticos) y dejó fuera el mod `spanish` hecho a mano. Fix: alta con `tools/mods.py import` (fichero renombrado `ENGLISH.GXT` → id `espa_ol_castellano`, copia en `source/`); en VCS editar el manifiesto para `disc=ENGLISH.GXT` + entrada `AMERICAN.GXT` (no `TEXT/…`) y `mods.py enable`. Verificado en runs ocultas: VCS sirve ENGLISH/AMERICAN, LCS sirve TEXT\ENGLISH.GXT, sin crash; `stories_auto` ya conserva el mod en active.txt.
