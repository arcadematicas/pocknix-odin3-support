> **01/01/2027 — Portal kernel 7.3.11-5 + SMAS/SMW MSU-1 + release Alien; ESCritorio PC: Dolphin sin clic derecho**: kernel 7.3.11-5 (SoundWire 0540 + 3 dtbs) instalado en la Portal, publicado a R2; `pocknix-bls-deploy` blindado (`d69a807`) y guards en `build-kernel.sh`; SMAS MSU-1 (IPS real, 82 tracks) y SMW MSU-1 (IPS no-op, 55 tracks, sin ROM USA limpia); release `v0.9.9-linux-beta1` de Alien (x86_64, sin GameData) y copia lista con datos en `ROMS16TB/decomps/alien trylogi/Alien-Trilogy-Enhanced-Linux-Listo/`. **Pendiente**: (1) prueba in-game SMAS/SMW en la Portal; (2) ROM USA limpia de SMW para IPS real; (3) prueba ActRaiser; (4) KZ4 01.81 (necesita fPKG/dump); (5) PC: reinstalar `pocknix-upstream-check.timer` y arreglar/retirar `vigia-odin-sync.service`; (6) PC escritorio: clic derecho en Dolphin no abre menú (sin diagnosticar; rehacer `SUDO_ASKPASS` y repro con sesión gráfica); (7) opcional: quitar SD de rescate de la Portal y limpiar `/tmp/opencode`.

> **31/12/2026 — Paridad kernel Armada CERRADA (cierre 2)**: 0640 rebasado (iba con fuzz a la función equivocada y llamaba a msm_dp_display_audio_notify_disable(), inexistente en 7.2 -> no compilaba; ahora helper extraido y llamado antes de push_idle), 0643 rebasado y portado a mano sobre 0640/0641 (waive eliminado) y 0528d portado a kernel-next (nuevo en armada 17:06 UTC; amplía 2606 con RX_RX2 + HPHL/HPHR 0 dB). Stacks 239/89 aplican y ambos kernels compilan (md5 eb13ac71... / f2e2188f...). Commits: kernel-next 9e2c0d63, odin3-sm8750 4f8f0f2b, centro 80cbc02 (pusheados). **Pendiente**: empaquetar/probar los kernels nuevos en los dispositivos (Portal offline; RP5 con el compañero).

> **31/12/2026 — Strata: mantenimiento automatico y guardia en el PC**: `strata-mantenimiento.sh` + timer (10 min tras arranque + 12:00 y 20:00, Persistent) (strata update si hay novedades, reinicia servicio y verifica) y `strata-guardia.sh` + timer cada minuto (reinicia strata-qwen.service si 127.0.0.1:8090 no responde; anti-bucle 10 min; cede durante mantenimiento). avisar-telegram.sh con token valido. Actualizado a Control 0.1.100 / motor 0.1.100 (terminal 0.2.48). Sin pendientes.

> **31/12/2026 — Zelda3 HD-2D: merge upstream v1.4.2** (`ddb358d`, push fork OK): menu 12 idiomas, save states, pagina Gameplay, camara nueva; nuestro Fase 1 conservado (compat settings). Binario actualizado en ROMS16TB `Zelda3-HD2D-Linux-x86_64/zelda3` (backup 1.4.1 al lado). Doc plan `2ae0f0d`. Pendiente: Portal (staging/zip pre-Fase 1 -> reconstruir), Fase 2 (HdAch, Hero Mode, HUD/menu) y 3-4.

> **31/12/2026 — Plan calvOS (cola anotada, se ataca más tarde)**: (1) **Re-vendor Hooandee Panel de Control 0.121.0** (release 30/12 18:14 UTC; vamos en 0.120.0 / `pocknix-decky 97`) -> `pocknix-decky 98`: comprobar anclajes de `pocknix-panel-control-patch` (mako.py, power bridge, auto-updater, device profile) + parche ARM MAKO, `sync-to-os`/`check-sync` antes de `make packages`, instalar/publicar; (2) **arreglar o retirar `vigia-odin-sync.service`**: falla cada dia 09:30 (no encuentra `pocknix-odin3-support/tools/deploy-to-device.sh`); (3) **parches armada pendientes**: SM8750 9 (0038d DTS xo-clk SD host; 0536/0538/0539 GPI DMA I2C; 1025/1026 ath12k scan; 0528a/b/c audio SM8250) y SM8250 5 (0096/0097/0099/0101 q6asm/q6dsp/DP audio; 0114 battery Gen4) — ROCKNIX=0; re-ejecutar `check-upstream-daily.sh` tras portarlos (RESUELTO 31/12 noche: portados todos + 0528d, paridad armada=0); (4) **Deckard**: paquete nuevo `deckard-eeprom-20261230.1-1-aarch64` (evaluar); `mr-1363` = CI (NO pinear); candidato mesa; (5) **ARMSX2**: commits 30/12 (second-screen panels; release 3.1) — evaluar si aplica a DeckStation; (6) **Zelda3 HD-2D**: Fase 2 (logros ghost HdAch, Hero Mode, HUD/menu de objetos) y Fases 3-4; al despertar la Portal: reconstruir staging/zip (los del 31/12 son pre-Fase 1) y validar in-game (logros, toast, rewind con Q, cheats, menu ES). Nota chivato: la linea "FEX ACTUALIZAR" de hoy es falso positivo (mismo 2612.1).

> **31/12/2026 — Zelda3 HD-2D: Fase 1 CERRADA (rewind + cheats + widescreen/>60 Hz + toast + gameplay GBA)**: `hd2d-merge` de `arcadematicas/zelda3` hasta `43bb735` (push `fork` OK). Rewind `43bb735` (snapshots SNES incrementales, tecla `q`, hasta 60 s/256 MiB; tests dev `--hd2d-dev rewind` byte a byte OK); cheats `5e6799c` (pagina TRUCOS, 10 prefs `cheat_*` apagadas; `--hd2d-dev cheats` OK); widescreen 4:3/16:9/16:10/18:9 + >60 Hz `1e68f9c`/`047d9c7`; toast VWF `68d62ab`; items X/L/R + inventario 6 columnas `b8724b05`/`21afcb5`. Plan en `~/zelda3-build/docs/PLAN-FUSION-HD2D.md` (secciones Fase 1 - avance). **Pendiente**: (1) prueba in-game en la Portal (staging/zip actuales son pre-Fase 1 -> reconstruir al despertar la Portal); (2) Fase 2 (HdAch ghost, Hero Mode, HUD/menu de objetos); (3) Fases 3-4.

> **31/12/2026 — Zelda3 HD-2D: Fase 1 (opciones gameplay GBA) avanzadas y pusheadas**: en `hd2d-merge` de `arcadematicas/zelda3`: `b8724b05c86` items en botones X/L/R (prefs `item_on_x`/`item_on_lr` del menú HD-2D con defaults que siguen `item_switch`; lógica de botones de objeto de ghost adaptada al núcleo; NO portados los equip loops ni `filtered_joypad_lr2`) y `21afcb5ca0b` inventario extendido a 6 columnas (bit `kFeatures0_ExtendedInventory`, pref `extended_inventory`, migración al cambiar el estilo; el menú `hd_inv.c` de ghost NO se porta). `make -j4` -Werror + smoke OK (sin y con prefs nuevos; prefs de prueba restaurados). Push fork OK (`68d62ab..21afcb5`); plan de fusión actualizado en `zelda3-build` (`0917d94`). **Pendiente**: prueba manual in-game; resto de Fase 1 (rewind/cheats); Fases 2-4 del plan.

> **31/12/2026 — Zelda 3 fusión HD+HD-2D: Fase 0 (spike) ejecutada y pusheada**: rama `hd2d-merge` en `arcadematicas/zelda3` (base promptnpray v1.4.1 `1f12899`; commits `8ca3d08` RA locales + menú ES, `f18ef17` build aarch64, `e28fb14` gitignore): RA locales (rcheevos, 109 logros ALTTP) portados a HD-2D y menú EN/DE/ES. Builds x86_64 + aarch64 OK con smoke (RA init: 109 activadas). Plan completo y resultado de la Fase 0 en `~/zelda3-build/docs/PLAN-FUSION-HD2D.md` (`7c8d22d`). **Pendiente**: (1) prueba manual in-game de la fusionada (desbloqueo real, toast, persistencia, menú ES); (2) al despertar la Portal (offline el 31/12): instalar `zelda3-20261231-upstream-ra.zip` (fork sin fusión, upstream 75e5a0c/zoom) en `/home/deck/zelda3-es` y después evaluar la fusionada (staging `~/zelda3-hd2d-merge-20261231-staging/` + zip `~/zelda3-20261231-hd2d-fusion.zip`); (3) Fases 1-4 del plan (gameplay GBA, HdAch ghost, rewind/cheats, contenido GBA grande, HUD/menú moderno, pulido+ARM64).

> **30/12/2026 — pocknix-decky 97 instalado y publicado**: Panel de Control 0.120.0 (TDP compartido con Steam, TDP por juego, mods de Linux por juego, auto-TDP <60fps) re-vendorizado en el centro (`64fd9c7`) y el árbol (`cd4701da`), ambos pusheados. Instalado en la Odin (`0.1.0-97` + `pocknix-decky-sync`; el loader NO se reinició, modo juego) y publicado a `r2:pocknix/shared` (HTTP 200; check-published limpio para decky). El Panel de homebrew se actualizará solo vía su self-updater desde el QAM. Pendiente: reiniciar Decky para ver CalvOS Control 96+ (SSH/suspensión/calibración mando), revisión de paridad Armada #1243/#1256, MTP opcional.

> **30/12/2026 — pocknix-decky 96 (CalvOS Control: SSH, suspensión y calibración de mando)**: en el QAM (Sistema) hay interruptor SSH (`pocknix-ssh`), últimos ciclos de suspensión (`pocknix-sleep-report`) y calibración guiada del mando (`pocknix-gamepad-calibration`). Paquete `pocknix-decky-0.1.0-96` construido y commiteado; **falta instalarlo en la Odin** (se cayó de red durante el deploy). Además `lib.sh` del árbol arreglado para kernel 7.4 (chroot ENOSPC en `move_mount`). Pendiente: instalar -96 + probar en pantalla; MTP queda por ver (sin `umtp-responder` empaquetado).

> **29/12/2026 — pocknix-decky 94 (re-vendor Panel 0.119.1)**: Hooandee Panel de Control 0.119.1 re-vendorizado (mako.py cambia; parche ARM aplica con offsets; anclajes OK), build 0.1.0-94, stage-shared + publish-shared a R2, instalado en Portal (homebrew 0.119.1 + parche ARM). Commit `b9ce86c2`. Pendiente: probar el Panel en la Portal y los juegos con mangohud/fossilize; WiFi tras reinicio. (El canal Steam Deckard normalizado a `steamdeck_publicbeta`: decisión del 29/12 = MANTENER, el publicbeta 1798075442 es más nuevo que la semilla Deckard 1797911173; ver STATE.)

> **27/12/2026 (cierre 5) — Deckard/Steam formalizado publicado + prueba de paquetes Deckard**: `pocknix-steam 87` + `pocknix-decky 93` publicados a R2 e instalados en la Portal (verificado: lógica `-deckard`, `pocknix-deckard-seed`, guard `linux_arm64_beta_*`). De los paquetes Deckard nuevos se instalaron y probaron 3 de bajo riesgo: `mangohud 0.8.5.rc1`, `deckard-vulkan-layers 20261107` (la layer implícita `VK_LAYER_fossilize` queda auto-activada) y `xdg-desktop-portal-gamescope 0.1.38`; el stack Vulkan quedó sano (`vulkaninfo` exit 0, Adreno 830 + turnip). `gamescope 3.17.2` y `deckard-mesa 27.0.0_devel` se evaluaron pero **NO se instalaron** (sustituirían el stack tuned; Deckard-target = Steam Frame, la Portal es Adreno 830). **Pendiente**: (1) Fransis prueba juegos con mangohud/fossilize — si hay problema, `pacman -R deckard-vulkan-layers-linux-aarch64` revierte la layer implícita; (2) gamescope/mesa Deckard: no adoptados (probar solo con rollback); (3) WiFi a veces no asocia tras reiniciar; (4) Re-vendor Panel 0.119.1 → decky pkgrel 94.

> **27/12/2026 (cierre 3) — Portal OK (steam 86 + decky 92) + FF6 HD-2D + F.E.A.R. 360 base y packs + Paper Jam portable**: Portal con `pocknix-steam 0.1.0-86` + `pocknix-decky 0.1.0-92` (cliente 1798075442, `-clientbeta linux_arm64_publicbeta`, Decky v4.0.0, DB CSS live); FF6 HD-2D portable con ROM ES (fan-patch FF6ESP, `hd-2d partial`) y BGM importado; F.E.A.R. base extraído (`fear/assets`) + packs de texturas (4.717 y 5.843 sustituciones; `fear_texture_pack` activo en ambos settings) y lanzador de colección; Paper Jam v1.0 con AppImage y `RECOMPLAUNCHER_DATA` en `portable/` (copia EUR 132800 → sin cheats 60 fps; corre a 30). Pack de texturas `4x Texture Pack` (52.889 PNG) instalado en `portable/textures` y verificado cargando. F.E.A.R. 360 en español con `--user_language=5` en `fear-linux.sh` (menú e intro en español). **Pendiente**: (1) Fransis prueba FEAR (packs) y Paper Jam; (2) decidir borrado de fuentes ISO/RAR/ZIP en `ROMS16TB/decomps`; (3) restos Odin del cierre anterior (parches calientes a paquetes, `deckard-steam-rel`, WiFi); (4) `strata-qwen.service` (~12 GB VRAM) parar antes de juegos 3D.

> **27/12/2026 — Eclipse/Deckard CERRADO en Portal (cliente Steam Deckard + Decky v4 + DB live)**: pin de la DB de deckthemes y luego salto al cliente Deckard `r1797911173` (rama `linux_arm64_beta_8614…`, manifiesto vivo en Valve) con `-deckard` en `pocknix-steam` + guard `linux_arm64_beta_*` (si no, el bootstrapper baja a `steamdeck_stable` 1792618285); SteamUI paso a Vite -> Decky Loader v4.0.0 activado (v3.3.1 es webpack) y DB de CSS en live (chmod 644). Tema OK en Home y Ajustes, Decky/Panel/PocknixControl visibles. **Pendiente**: (1) pasar los parches calientes a los paquetes (pocknix-steam `-deckard`, pocknix-steam-channel `linux_arm64_beta_*`, pocknix-decky v4.0.0 + gating, siembra/tracking `deckard-steam-rel` en check-armada-deckard.sh); (2) evaluar paquetes Deckard mas nuevos (gamescope 3.17.2, mangohud 0.8.5rc1, mesa 27.0.0 devel, vulkan-layers, gamescope wsi x86_64, xdg-desktop-portal-gamescope); (3) publicar pocknix-decky 92 y commitear `base-extras.list` (glibc/gcc-libs); (4) WiFi a veces no asocia tras reiniciar (esperar/reintentar).

> **27/12/2026 — CERRADO (chivatos)**: corregidos los dos falsos positivos diarios en `pocknix-odin3-support` (master = `dd5170a`, pusheado a `arcadematicas`): armada SM8750 comparado por contenido contra `kernel-next` (13 del 27/12 → 0 faltantes reales; waivers `0038b`/`0049c` por chip-id A830) y `watch-hakux` con ruta PKGBUILD correcta + chequeo R2 (no re-notifica `0.39.1`). Sin cambios en `pocknix-os`, sin builds ni instalaciones. Pendiente: nada de este bloque.

> **26/12/2026 (cierre 2)**: blocker lpass sm8250 RESUELTO (quitados 1140-1144 del stack, commit `26ae7ce2c`; pila 73 ok/0 fail) y push a arcadematicas (`odin3-sm8750` = `26ae7ce2c`, 0/0). Retenidos siguen staged sin commitear (veredicto: los 3 son reversiones obsoletas -> no commitear; decision Fransis). Pendiente: publicar `pocknix-decky 92` en R2 si se quiere y build/test RP5 por el companero.

> **26/12/2026 (cierre) — SM8250 (RP5)**: 0060b y 0208 traídos REBASEADOS sobre nuestra base (adaptados, verificados 0 fallos con los 78 parches en orden C sobre linux-7.2; 0208 era obligatorio para la coherencia de 0210 — `scaled`/`clamp`) y el bloque commiteado en árbol y centro (7 + 3 commits, ver STATE.md). Pendientes: (1) decidir si se quitan del stack los `1140`-`1149` (lpass, "Reversed (previously applied)" -> `build-kernel.sh` moriría en un build sm8250; preexistente de `a2144342`); (2) disposición de los cambios NO commiteados de `pocknix-os` (staged/untracked, respaldados en `/tmp/opencode/sm8250-close-backup-20261226-133412/`): firmware pkgrel 9->5 (regresión de -9 publicado, restaurado a HEAD), DTS×3 sm8750 (revierte `7268c15e` NB7 en Portal), `0620`-`0624` -> `.disabled` (WIP), `build-sd-image.sh` (revierte branding); (3) pushear los commits de hoy a `arcadematicas` (no hecho); (4) `pocknix-decky 92` commiteado pero NO publicado en R2 (fuera de scope del bloque); (5) el build/test de la RP5 sigue por el compañero con calvOS (los nuevos drivers dependen del Kconfig de cada device).

> **26/12/2026 — SM8250 (RP5)**: traídos 17 huecos reales de ROCKNIX/armada a `pocknix-os/kernel/sm8250/patches/20-sm8250/` y verificados sobre una extracción fresca de `linux-7.2` (71 ok, 0 fallos; ver STATE.md). Pendientes: (1) rebase de armada `0060b` (mangmi-pocket-max triggers) sobre nuestro `0060_Mangmi-Pocket-Max-SPI-joypad` y de ROCKNIX `0208` (qseed module params) sobre `0205` — ambos con waiver en el chivato, no traídos; **(RESUELTO en la entrada de cierre de arriba: traídos rebasados y verificados)**; (2) el build de la RP5 con la pila nueva NO se ha lanzado (el tester es el compañero con calvOS en RP5); los nuevos drivers (panels Mangmi Air Y Pro / ayaneo-ar18, st7123, hynitron-cst66xx, hid ayaneo) dependen del Kconfig que cada device active; (3) los 5 `1140`-`1144` (lpass-*) salen "Reversed (previously applied)" en el dry-run porque ya están en el tarball de 7.2 → decidir si se quitan del stack (preexistente, no de este bloque).

> **26/12/2026 — gamescope (task 2)**: el árbol estaba regresado al estado pre-23/12 (pkgrel 1/6, libliftoff `0012/0013` reactivados y `--fake-output-mm` de vuelta en la CLI). Restaurado a HEAD = estado validado y publicado (`gamescope …-3`, `gamescope-session-steam 20260928-7`); backup en `/tmp/opencode/sm8250-block-backup-20261226-131022/gamescope-task2-orig/`. No hay nada que construir ni publicar: ya están live en R2 desde el 23/12. Si la regresión era intencional (experimento con libliftoff), el estado está recuperable del backup.

> **25/12/2026 — kernel 7.3.11-2 validado + publicado**: `linux-pocknix-sm8750 7.3.11-2` (SoundWire 2607/2608 + ARMADA 0533/0534/0535, pkgrel 2) en Portal; s2idle 3 ciclos RTC OK (mismo boot_id, sdw/wcd939x/q6apm/audio intactos, 0 clsh, wifi reasocia ~7 s); publicado en R2 sm8750 (`make stage`+`publish` con `POCKNIX_STAGE_CHECK_SOCS=sm8750`; cherry-pick `b48a3afc`→`8f368b0d` en kernel-next) y `pacman -Sy` OK. **Pendiente**: (1) deep-suspend/ath12k sigue sin resolver (s2idle default; test de deep pendiente); (2) **PC: strata no arranca** tras Oops de amdgpu/KFD por OOM (VRAM huérfana 11.5/12.8 GiB) → reboot del PC; reducir contexto/prompt (182k) o cerrar apps para evitar OOM; (3) BSP 81 en fuente (quita hooks wifi) sin construir; (4) `make snapshot` para hostear las 6 deps ALARM en base pinada. **Ramas**: `odin3-sm8750` = 7.2.15 (estable), `kernel-next` = 7.3.x (ambas pusheadas).

> **24/12/2026 (noche) — gate debt RESUELTA**: el gate `stage-check` ya modela repos externos — `es_external()` lee `config/packages/base-extras.list` y cuenta las deps ALARM de peanuts/rustdesk/fastrpc (zenity, qt6-wayland, gst-plugins-base, gst-plugin-pipewire, xdotool, libyaml) como proveídas por ALARM externo. `make stage-check-shared` pasa limpio SIN TEMP_DROP/NOCHECK (árbol `b48a3afc`, centro `c03f326`). El pendiente (b) de abajo ya está hecho; queda solo el `make snapshot` que hosteará esas 6 deps en la base pinada (pesado).


> **24/12/2026 (consolidación + publish verificado)**: `pocknix-os` consolidado — `odin3-sm8750` es la rama del proyecto (`gamescope-3.17` fusionada y borrada; ver STATE.md). El **publish R2 está COMPLETO y verificado** en la ruta raíz `r2:pocknix/{shared,sm8750}/` (todos los paquetes del pass-2 live; el subpath `repo/` es obsoleto) → el "Decidir publish R2 (bloqueado por el gate)" de abajo ya está RESUELTO; no hay nada que publicar. Pendientes reales: (a) despertar la Portal si sigue dormida, para los restos de instalación/validación; (b) gate debt (TEMP_DROP de las 5 deps Arch de peanuts/rustdesk) → considerar modelar repos externos para que el gate pase limpio sin parches.

> **24/12/2026 (repo al día)**: centro y árbol commiteados y pusheados (ver STATE.md, sección "repo al día"); scripts deploy y AGENTS.md corregidos. Este bloque no deja pendientes nuevos. (Actualización 24/12: el publish R2 quedó completo y verificado en la ruta raíz de R2; solo queda despertar la Portal para los restos.)

> **24/12/2026 — GTA Stories Recompiled (LCS/VCS) castellano**: posible vía mod `replace disc=TEXT/ENGLISH.GXT file=...` (el loader lo soporta; probado en docs/LCS.md) + `tools/gxt_edit.py` para editar cadenas. Fuentes del GXT español: disco Europe SLES extraído aparte, o traducción manual. Pendiente: confirmar los .GXT dentro de `GTA_VCS.iso` (está en la carpeta source) y montar el mod si Fransis lo pide.

- **DEVICE ÚNICO (24/12/2026)**: solo existe la AYN Odin 3 Portal (192.168.4.26, Tailscale 100.126.142.62). El antiguo "Odin" (192.168.4.22) ya no existe — ignora menciones viejas a "la Odin".

> **24/12/2026 (cierres)**: KVitals instalado y validado en Portal; WiFi tras despertar arreglado (restaurado hook post zzz-calvos-wifi-recover de backup; 43 s hasta CONNECTED_GLOBAL). Pendientes: BSP 81 en fuente quita zz-wifi+recover → decidir si se deja un recover post para 7.3+; rebuild kernel-next con 2607/2608 (SoundWire); Odin -Syu al encenderse.

> **24/12/2026 (cierre avanzado)**: KVitals 3.4.0-1 + pocknix-desktop-full 0.1.0-8 publicados en shared (R2). Pendiente: Portal dormida → al despertar `pacman -S kvitals pocknix-desktop-full` + quitar la copia manual `~/.local/share/plasma/plasmoids/org.kde.plasma.kvitals` (verificar versión, la manual del 14/12 puede ser más nueva que v3.4.0) + validar applet en el panel.

> **24/12/2026 (cierre)**: PUBLICADO en R2 todo lo validado (kernel 7.3.11, turnip 20261224, hexagon stack, firmware -9, bootloader 1.2-3, decky 91, core 7, calvos-control, fastrpc, hexagonrpc -3, libssc -2); Portal con -Sy + -Su --print OK. Pendiente: (1) KVitals (widget consumos): build + publish-shared + instalar en Portal. (2) Rebuild kernel-next con 2607/2608 (SoundWire). (3) Los TEMP_DROP de deps Arch / extra / alarm son parche del modelo del gate; considerar modelar repos externos. (4) La Odin se pondrá al día con -Syu al encenderse.

> **24/12/2026 — PENDIENTE**: (1) Despertar la Portal (offline desde ~14:00, botón físico) → instalar `pocknix-decky 0.1.0-91` (timer opt-in) y validar loader v3.3.1 + Panel en modo juego. (2) **Decidir publish R2** (bloqueado por el gate): A) completar pass-2 publicando fastrpc + pocknix-hexagon-dsp-sm8750 + calvos-control (ya buildeados) + kernel 7.3.11 + turnip 20261224 + decky 91 — pero las 5 deps Arch (zenity/qt6-wayland/gst-*/xdotool) de peanuts/rustdesk seguirán FAIL-eando el gate; B) `POCKNIX_STAGE_NOCHECK` para el delta limpio (+2/-2, validado en Portal) y dejar la rot preexistente para después; C) aplazar el publish. (3) Próximo ciclo: reconstruir kernel-next con 2607/2608 (SoundWire) y validar audio tras resume. (4) mesa/vkfd 26.3.2 y fex 2612.1 ya están live en R2 (22/12); la Odin se pondrá al día con su próximo -Syu.

> **24/12/2026 — PENDIENTE al encender la Portal**: (1) instalar `linux-pocknix-sm8750 7.3.11-1` en Portal (pacman -U; el hook regenera /flash/KERNEL), reboot y validar boot/s2idle/audio/WiFi → publicar. (2) Vigilar el rebuild de Turnip en el PC (`/tmp/pkg-turnip.log`, horas bajo qemu); al terminar validar+publicar `pocknix-turnip-arm 20261224-1`. (3) Validar+publicar FEX 2612.1 (+mesa/vkfd 26.3.2). (4) Armada: portar 0090/0091 a `pocknix-os/kernel/sm8750/patches/`. (5) `pocknix-decky`: desactivar el timer de auto-update por defecto (pendiente desde 23/12).

> **23/12/2026 — Super Metroid Rebirth AppImage**: `chmod +x` a `SuperMetroidRebirthAssets` (el `AppRun` `cp -Rf` conservaba 644 de un resto x86_64 -> `Permission denied` al regenerar assets). Syncthing: carpeta `rebirth-appimage` (PC<->Portal) con `saves/` + `options.json` y `.stignore` whitelist (excluye mods/assets/binarios); sincronizada 100%. `rebirth-user` viejo queda stale.

> **23/12/2026 — Decky v4.0.0 volvió por el timer del paquete**: restaurado v3.3.1 en `homebrew` + `pocknix-decky-update.timer` desactivado y neutralizado con drop-in (`ConditionPathExists=/etc/pocknix-decky-update.allow`) en Portal; loader reiniciado en escritorio y modo juego OK. **Pendiente paquete `pocknix-decky`**: no habilitar el timer de update por defecto o que el updater no supere v3.3.1 mientras v4.x siga roto en ARM64 (el drop-in solo cubre esta Portal).

> **23/12/2026 — Peanuts**: `~/Games` pasa de symlink a **bind mount** (fstab; `home-deck-Games.mount`) para que `--games` vea los packs; `calvos-peanuts 0.1.0-5` (wrapper con PYTHONPATH de la venv PyQt6) publicado en shared+sm8750 e instalado; accesos .desktop y Steam regenerados a `/opt/peanuts/PeanutsNative.AppImage`.

> **23/12/2026 — Panel/MAKO cerrado**: backups de plugins fuera de `~/homebrew/plugins` (el backup 0.116 se cargaba como plugin duplicado); bloqueo del auto-updater MAKO x86 en ARM en `pocknix-panel-control-patch`; `pocknix-decky -90` (sin plugin oficial Mako) y `pocknix-system-overlay -22` publicados e instalados. MAKO = solo Renderer arm64 5.0.0 (Ken5998) del Panel. **Pendiente**: probar MAKO en juego (WWHD 30->60).

> **23/12/2026 (bloque MAKO/Panel/hakuX)**: MAKO arm64 **DESBLOQUEADO** en Portal (renderer x86->aarch64, capa Vulkan carga; FIX del overlay -20 con parche obsoleto -> overlay -21 publicado; decky -89 con Panel 0.118.1 publicado). hakuX 0.39.1 publicado+instalado. **Queda**: prueba de juego de MAKO (Fransis, WWHD 30->60 / perfiles del Panel) y `pocknix-turnip-arm 20261214` (Mesa pesado, aplazado).

> **23/12/2026 — CERRADO**: juegos instalados en Portal; Peanuts `0.1.0-4` instalado y selftest OK; dock validado con TV (DP+audio+s2idle); gamescope 3.17.1 r3 + pocknix-steam 82 + gamescope-session-steam 7 **publicados a R2**. Queda pendiente de chivatos: hakuX 0.39.1 (prebuilt), Panel 0.118.1, turnip 20261214, **MAKO arm64 renderer v5.0.0 de Ken5998 (probar)**.

> **22/12/2026 — Gamescope 3.17.1 reparado en Portal (PENDIENTE validar TV/HDR/audio)**: r3 instalado con parche 0014 corregido y sin parches libliftoff zpos/ENODEV; pocknix-steam 0.1.0-82 y gamescope-session-steam 20260928-7 sin `--fake-output-mm`; sesión activa en DSI, sin crash. Falta conectar TV al dock y validar DP/HDR/audio/s2idle antes de publicar en R2. Cambios locales en rama `gamescope-3.17`.

# NEXT — cola de trabajo (2026-12-04)

> **27/12/2026 — Deckard permanente en el árbol**: steam 87 (-deckard + guard linux_arm64_beta_* + pocknix-deckard-seed) y decky 93 (comentario del gating) commiteados y pusheados (`2852afbc`, `102536a4`); deckard-steam-rel en el chivato. Pendiente al despertar la Portal: instalar 87+93 y validar el boot con -deckard (hot-patches bks `.bak-20261227` como respaldo); luego evaluar los paquetes Deckard nuevos (gamescope 3.17.2-3, mangohud 0.8.5.rc1, mesa 27.0.0_devel, vulkan-layers, gamescope-wsi). El 93 viejo (Panel 0.119.1, loader v3.3.1) quedó en ~/backups/pocknix-os-rollback-20261227/; su reprise será el 94.


> **21/12/2026 — WTune AppImage ARM64**: `wtune-bin 1.0.1-1` + `pocknix-store 0.1.0-10` (catalogo Desktop mode) publicados en `[pocknix-shared]`; AppImage en R2 `wtune/1.0.1/` (sha256 `699411f8...b64929b`). **Instalado y validado en la Portal** (ventana OpenGL 1100x660, audio 44,1 kHz, mando Xbox 360, 0 cortes; snapshot 0031); pendiente solo uso normal. Ver `docs/WTUNE.md`.

> **19/12/2026 — CalvOS Control**: prototipo QML instalado en Portal (`calvos-control 0.1.0-1`, rama `calvos-control`); `--welcome` + `--tools` (SSH/Compartir/Syncthing) cargan en Wayland/offscreen. Falta revisar aspecto en pantalla y migrar módulos de Tools.

> **18/12/2026 — Zelda al día**: `linux-hd-ra-local` fusionada con upstream `564b2b5` (`b894ed0`);
> zip `/home/fransis/zelda3-20261218-upstream-ra.zip`. Pendiente instalar cuando se encienda Portal.
> Panel 0.113.0 y ARMSX2 3.0.4 anotados; Panel no urgente; ARMSX2 valorar updater/paquete.

> **17/12/2026 noche — CDSP/NPU**: CDSP/HTP v79 validado en Portal (kernel 28, fastrpc 1.0.10,
> hexagon-dsp, BSP 76), suspend deep + healthcheck PASS; sin QNN/QAIRT no da inferencia aún.
> Documentado en `docs/CDSP-NPU-ESTADO-2026-12.md`; rama fusionada en `updates-20261206`.
> Odin 3 no será objetivo futuro (CDSP/HTP equivalente, DTS común). Vigilar Vela/QNN/AI Hub/Armada
> para usos futuros; sin QNN/QAIRT no hay inferencia HTP.

> **17/12/2026 — cierre bloque paquetes**: staging `/home/fransis/pocknix-20261217/` (Odin/Portal) y
> `rp5-sm8250/` (RP5) con SHA256SUMS; Zelda `linux-hd-ra-local` actualizado y subido; revisión DP Qualcomm
> para kernel 28 en `QUALCOMM-WATCH.md`. Siguiente: encender Odin/Portal, instalar y validar; dock/DP/4K pendientes de hardware.

Orden acordado con Fransis. Se lee al empezar; se actualiza al cerrar cada bloque.

> **Pausa CalvOS (04/12/2026)**: imágenes Odin/RP5 cerradas y subidas a Telegram.
> Release `calvos-1.4`. No tocar kernel 7.3.7 ni paquetes nuevos durante la pausa;
> al retomar: validar imágenes en hardware, corregir `kernel-cmdline` del BSP
> sm8250 y `rclone.conf` de root. Zelda3 aarch64 ya actualizado en la Odin.

0. **Odin 3 Portal (en camino)**: al recibirla, seguir `docs/ODIN3-PORTAL.md`: identidad/DTB,
   `cdsp`/`fastrpc`/NPU, 30 Hz/OpenABL 1.3, audio/mic, gyro/rumble, suspensión y DP. No tocar la
   interna; probar en SD. Comparar con Armada 20261109 y el fix `c8d36d97` de Batocera 44.

> **12/12/2026 — Suspensión/carga/mandos**: `s2idle` y `deep` OK, PD 9 V/3 A, audio/mic/rumble OK;
> `pocknix-gamepad-quit` reinstalado. Siguiente: CDSP/NPU; DP/dock y sensores locales pendientes.
- **13/12/2026 — Dock/DP Portal**: resuelto con kernel 7.2.15-23, force_dp D y audio dp_audio. Pendiente validar suspension.

> **13/12/2026 — SD Shuuri Pocknix**: la tarjeta anterior no era la beta oficial; ya está
> escrita la `v0.5.0-odin3-beta.1` verificada. Falta instalar OpenABL en la Odin 3 y arrancar
> la SD. Ver `docs/SHUURI-SD-20261213.md`.
> **12/12/2026 — OLED care**: arreglado en escritorio y modo juego; helper único,
> overlay externo de gamescope y daemon sin bucle de CPU. Falta confirmar el destello
> sobre una partida real. Ver `docs/OLED-CARE-2026-12.md`.
> **12/12/2026 — dock/DP**: el dock actual no detecta pantalla; es el dock, no la Portal.
> Pendiente repetir con dock bueno: DP/altmode, audio, USB, carga y suspensión.
> **12/12/2026 — HDR Portal**: perfil 420 nits, device id y WSI env listos; Wind Waker
> recomp no expone el toggle (aceptado). Siguiente hueco de hardware: CDSP/NPU.
> **12/12/2026 — dump Android Portal**: volcado completo en el PC; firmware Portal
> (`adsp`, `adsp_dtb`, `acf`) y splash nuevo ya en `pocknix-os`. Falta `persist`, CDSP/NPU y
> probar el splash en la consola.
> **12/12/2026 — Android recuperado**: OpenABL **1.3** ya en `abl_a` (Android arranca). Falta
> instalar `pocknix-tools 0.1.0-33` + `pocknix-bootloader-sm8750 1.2-3`; **no** flashear `abl_b`
> ni ejecutar `pocknix-update-abl`: `mixed` intencional para conservar el fallback stock.
> Procedimiento ABL actualizado a 1.3 + `openabl-update` en `docs/OPENABL-FASTBOOT-SIN-ROOT.md`.
> Backups ABL en el portátil.
> **11/12/2026 — Portal operativa**: audio, pinctrl y batería funcionan con el kernel
> `7.2.15-21`; carga confirmada a ~3 A. Queda CDSP/NPU, suspensión/DP y prueba de altavoz.
> Paquete: `/run/media/fransis/ROMS16TB/calvos-portal-kernel-7.2.15-21/`.

1. ✅ **Chivato** (hecho 02/12): `ExecStartPre=/home/fransis/bin/espere-red.sh` +
   `After/Wants=network-online.target` en `vigilar-releases`, `revisar-upstream`,
   `mako-check` y `vigia-odin-sync` (y `vigilar-peanuts`/`vigilar-deckard` de sistema).
   Reejecutar `watch-releases.py --notify --force` y `mako-check`; informe de MAKO v0.1.0,
   Hooandee 0.101.1/`a6075eb`, ARMSX2 3.0.1 y Syluxium.

2. ✅ **`pocknix-decky` / Panel / MAKO** (instalados en la Odin 02/12 20:55:
   decky 0.1.0-76 + overlay 0.1.0-16; Panel 0.101.1 y parche MAKO ARM aplicado):
   - Hooandee Panel de Control **0.101.1** (release 01/12, commit `a6075eb`) y
     **MAKO arm64 v5.0.0** (`Ken5998/mako-arm64` v0.1.0, rasterizador
     `MAKO-Renderer-v5.0.0-linux-arm64`); el paquete vendoriza 0.76.0 + MAKO 3.2.0 x86.
   - Subir `pocknix-decky` a pkgrel 76, ajustar `mako`/`mako-aarch64.patch` y
     `pocknix-control`, construir, instalar en la Odin y actualizar el PR **#1524**.
   - Actualizar `docs/MAKO-AARCH64.md`/`FRAME-GEN-ARM.md`.

3. ✅ **BSP 69** (instalado 02/12 20:55): `pocknix-hph-level` fuera del `PKGBUILD`/`.install`;
   servicio y binario retirados de la Odin.

4. ✅/🔄 **Kernel 7.2.15-15 + Turnip** (Turnip ✅; **15 instalado** y suspend 120/600 PASS;
   **16 GPU 2170/2171 descartado** por fallo de suspensión). Audio: sink Speaker al 25 %
   corregido a 100 % y estable. The Quarry OK con Valve 26.3.0 + MAKO; el fix del wrapper
   (`346af369`) debe entrar en la imagen. DP/dock no disponible; imagen después:
   - ROCKNIX **#3680** (UCSI altmode/DP, probado en Odin 3).
   - ROCKNIX **#3655** (parar ADSP en suspend).
   - Armada **0090/0091** (SoundWire resume/re-enum).
   - Mesa **MR!46796** (Turnip UBWC/3D CS): **mergeado**; devel pin `be1c9063`; paquete
     `20261202` **instalado** (8 Mesas + 27.0.0devel).
   - Pendiente: DP/dock (no disponible); suspend PASS; BL3 descartado.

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
   (rama `linux-hd`, `a1406d0`), release `linux-hd-es-audio-2026.12.03` con x86_64, aarch64 y
   Windows `.exe`. Menús/opciones, objetos/equipo y HUD en español; selector de shaders; fix de
   60 Hz + VSync; **fix de audio MSU**. Carpeta híbrida con `msu/`, `sprites-gfx/`,
   `shaders/retroarch` (39 MB) y `zelda3_assets.dat` 761.116 B. ARM64 copiado a
   `/home/deck/zelda3-es`; Windows `zelda3.exe` sustituido y probado en Wine.
   PRs #2 (menú ES + shaders) y #3 (build Linux) abiertas al upstream `ghost19880/zelda3`;
   pendientes de revisión.
9. **Zelda 3 HD upstream**: revisar `ghost19880/zelda3` cada poco; si hay commits nuevos,
   rebasar `linux-hd`, rebuild x86_64/aarch64 (`build-linux.sh`/`build-linux-arm64.sh`) y
   actualizar la release. No meter ROM ni assets en git.
10. **Zelda 3 HD fase 2**: HUD, objetos, build Windows, fix 60 Hz + VSync y audio MSU ✅;
    quedan cheats/textos de ayuda. RetroCrisis es `.slangp` (Vulkan) y no lo carga el motor
    `.glslp`: equivalentes GLSL ya en el menú; si se quiere el pack exacto, convertir presets.
    Revisar upstream antes de rebasar.

11. **CalvOS 03/12 (mañana)**: revisar el WIP de `pocknix-os` (DTS/HiFi/parches) y preparar el
    kernel 7.2.15-15 con ROCKNIX #3680/#3655 + Armada 0090/0091; probar DP, suspend y BL3 con
    el Turnip nuevo. PR #1524 (pytest/token), RP5 solo en release, ARMSX2 y juegos.
12. **Chivatos 03/12**: revisar los avisos que entren (MAKO/Panel/Hooandee, ARMSX2, Skyward,
    Peanuts, Deckard, etc.) y aplicar lo que proceda; `docs/UPSTREAM-TRACKER.md`.
13. **Zelda 3 - RetroAchievements (local ✅, online pendiente)**: rama
    `linux-hd-ra-local` (`8abd3ea`) con `rcheevos` local, **109 logros** de ALTTP (game 355),
    página "Logros", aviso al desbloquear y `saves/achievements.dat`; x86_64 probado. Mañana:
    sonido/icono del aviso, build ARM64/Windows, online (`rc_client`, login, hash, puntos,
    ToS/autor), launcher y vídeo de intro.
14. **Zelda 3 - launcher y vídeo de intro (mañana)**: auditar
    `ghost19880/Zelda-3-Launcher-HD` y decidir qué llevar al menú del juego o a un launcher
    propio (setup/ROM/assets/updates vs opciones runtime). Mirar el `.msu` grande del pack de
    vídeo (MSU-1 video) y el emulador que lo reproduce; implementar solo si el formato es
    viable (MSU-1 video fiel o extraer/convertir a un reproductor de intro).

> **12/12/2026 — pendiente Portal**: commitear keyring/welcome/launcher Zelda; probar Shuuri en SD;
> CDSP/NPU, suspensión/DP y micrófono siguen pendientes. RP5 solo release.

## URGENTE 13/12/2026 — Dock: persistir TV + USB3

Ver `docs/DOCK-URGENTE-2026-12-13.md`. Estado bueno confirmado: DP-1 1080p,
USB3 5000, Ethernet 1000 y audio `hw:0,3`. La secuencia es `usb_role=host` ->
`autosuspend=-1` -> `force_dp rev` + `force_dp c`. Falta hacerlo persistente,
retirar las reglas udev que fuerzan D, validar 3 arranques y revisar EDID 4K/AUX
y el NB7 (i2c 0x1c sin ACK).

- **13/12 15:44**: instalado `pocknix-dock-mode.service` en la Portal para
  persistir USB host + autosuspend -1 + DP C; reglas 80/81 desactivadas. Falta
  validar arranque/hotplug y empaquetarlo en `pocknix-bsp-sm8750`.

## Pendiente 13/12 — Proton ARM de Armada

Revisar `docs/ARMADAOS-STUDY.md` §4 y `docs/ARMADAOS-IMPL.md` §3:
`proton-cachyos-11.0-arm64`, `armada-game-launch` (FEX profiles + inyección de
`libwayland-client.so.0`/`libxkbcommon.so.0` x86 en el prefijo, reparación de
`VID_28DE` en `system.reg`, `DXVK_HUD=none`) y `armada-fixups` (normaliza el id
`proton-cachyos-11.0-arm64` y el wildcard `"0"` de `CompatToolMapping`).
Pocknix ya tiene `pocknix-proton-wrapper` con `inject_x86_protocol_libs`, `repair_wedged_controller`, `DXVK_HUD=none` y los `.so` en `pocknix-steam/proton-inject`; NO reimplementar eso. Pendiente: revisar `armada-fixups`, los nuevos wrappers de plugins de Armada (#839/#1101) y probar el mando en un juego x86. Orden de Proton probado en SM8750:
`proton-experimental-arm64:proton_11-arm64:proton-cachyos-11.0-arm64`.

- **13/12 16:09 audio**: el salto TV/consola era `filter-chain.service`
  (`AYN Odin 3 Portal EQ`, priority 2000) + el bucle de `pocknix-dp-audio`.
  Servicio de EQ desactivado y bucle corregido; default `dp_audio` estable.
  Pendiente: EQ condicional sin dock y empaquetado.


## 14/12/2026 — avances con el PC despierto (Portal apagada)

- Empaquetado en `pocknix-bsp-sm8750` (commit **8b3c8cd0**, pusheado):
  `pocknix-dock-mode` + servicio systemd, regla udev 83, `pocknix-dp-audio` +
  servicio de usuario, y regla 80 con guarda para no tocar el camino del Odin 3.
  El script y la regla 83 solo actúan si el modelo es `*Portal*`.
- Falta construir/instalar el BSP y validar en la Portal (estaba apagada).
- Pendiente Portal: 4K/EDID CEA, NB7 `i2c 0x1c`, EQ condicional sin dock,
  suspensión, confirmar widget y empaquetarlo si se queda.
- Novedades: Hooandee Panel **0.109.1** (13/12 23:24) y 0.109.0 (HUD v2 con
  FPS/temperaturas); Armada 13/12 integró wrappers de plugins en
  `armada-game-launch` (#839/#1101); ROCKNIX 14/12 solo kernel config/S922X.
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

> **20/12/2026 — Dock Portal cerrado (parcial)**: instalados kernel 7.2.15-31 + BSP 0.2.0-80 + firmware 0.1.0-9 en Portal. Video EDID/audio/carga rápida 9 V OK; Ethernet queda por USB2 480 Mb/s porque el dock no mantiene USB3 con 4 carriles DP+PD. Paquetes en `pocknix-os/build/localrepo/sm8750/` y pendientes de publicar a R2. Rollback: snapshots btrfs 0025-0027.

> **20/12/2026 — paquetes dock**: copia en `/home/fransis/pocknix-20261220/` (kernel 7.2.15-31, firmware 0.1.0-9, BSP 0.2.0-80 + SHA256SUMS). `make stage` falla el gate porque el repo LIVE de sm8750 está desfasado (faltan `fastrpc`, `pocknix-hexagon-dsp-sm8750`, `calvos-decomps-tools`, `calvos-dotnet-x86_64` y la base cache no resuelve zenity/qt6-wayland de calvos-peanuts); no se publicó en R2 para no romper el repo.

> **20/12/2026 — CalvOS Control cerrado**: `calvos-control 0.1.0-4` con Tools completo (Servicios/Sistema/Mantenimiento/Juegos) instalado en Portal; autostart de welcome delega en `calvos-control --welcome`; `pocknix-desktop-full 0.1.0-7` lo incluye. Falta solo revisión visual/uso en pantalla por Fransis.

> **22/12/2026 — kernel-next 7.3.10-2 (s2idle OK, dock pendiente)**: instalado en Portal `linux-pocknix-sm8750 7.3.10-2` con parches Kettle/Armada (`35-nextfix` 9 + `36-kettle` 12), DTS 7.3 (crypto/WSA/TNOC off, sin pcie wake-gpios/usb wakeup-source) y 0521 retirado; cmdline s2idle. Pruebas: arranque limpio, guard OK, 0 errores UFS/APM, GPU/audio/CDSP OK, s2idle 2 ciclos RTC con mismo boot_id/pantalla/KWin/WiFi; deep 2 ciclos cortos resumen pero ath12k flapea después (no default). Deshabilitados localmente `calvos-portal-bringup`, `pocknix-hdr-restore`, `pocknix-fake-suspend` (masked), `zz-wifi`/recover; añadido `zzz-sensors-settle`; backup `/home/deck/kernel-backup-20261221-7.2.15`. Pendiente: probar dock+monitor/TV+cargador mañana, arranque con dock, s2idle con dock; construir/publicar BSP 81 y revisar ath12k para deep.

> **22/12/2026 — Decky v3.3.1 restaurado**: loader v4.0.0 daba `TypeError ... reading 'jsx'` en Steam arm64 y ocultaba Decky/Panel/CalvOS Control. Restaurado v3.3.1 en Portal y `pocknix-decky-update.timer` desactivado; pendiente corregir/pinear el updater en el paquete antes de reactivar auto-updates (v4.0.0 sigue siendo la última estable en GitHub).

> **22/12/2026 — repos/paquetes**: shared publicado (`pocknix-decky 88`, `system-overlay 20`, `inputplumber 0.86`). Compilando `fex-emu 2612.1` y `mesa 26.3.2`; luego `make stage PKG="mesa vulkan-freedreno fex-emu"` + publish. Turnip: mantener multi-rama nuestra. **Gamescope 3.17.1 pendiente tras pruebas dock/Portal** (rebasear 28 parches sobre base Valve si todo OK).

> **22/12/2026 — dock OK en frío y s2idle; hotplug pendiente**: con dock+TV+cargador, arranque en frío OK (DP 1080p60, audio DP, Ethernet 1000, PD 8.5 V, batería ~13 W). s2idle con dock OK vía `systemctl suspend` (mismo boot_id, DP/Ethernet/carga). Pendiente: revisar el fallo de altmode/PD al conectar el dock en caliente con el sistema arrancado (DP disconnected + PD 5 V + flood `qcom-battmgr-usb enum 9`). Audio TV confirmado por Fransis.

> **24/12/2026 — GTA Stories mods ES (VCS + LCS)**: VCS funcionando tras corregir `kVcsIndex` (LSN +8 / size +0xC) y rebuild ThinLTO; LCS compilado (`build/lcs/lcs`) con mod `replace TEXT/ENGLISH.GXT` desde el GXT del disco europeo, verificado en run oculta (captura en español). Pendiente: que Fransis lo pruebe en el escritorio. Sin soporte de packs de texturas (solo mods de coches/armas `.dff`+`.txd`).

> **24/12/2026 — mod ES registrado en el gestor**: el launcher reescribía `active.txt` y se perdía el mod manual (inglés). Ahora `espa_ol_castellano` está dado de alta con `tools/mods.py import` (VCS con `disc=ENGLISH.GXT`+`AMERICAN.GXT`, LCS `TEXT/ENGLISH.GXT`), verificado en runs ocultas; pendiente que Fransis relance desde el launcher.

> **29/12/2026 (noche) — giro SSC + kernel Armada + estudio imagen única**: `inputplumber 0.86.0-2` + `pocknix-bsp-sm8750 0.2.0-81` en la Portal; giro SSC abierto (`Gyroscope:Center`) — falta prueba de Fransis en el layout. Kernel-next 7.3.11 con 9 parches de Armada portados (2126–2133, 2609), Image md5 `a6a54ab5…`, commit `e8617a2b`, pendiente empaquetar/probar. Docs: `docs/ARMADA-KERNEL-PARIDAD-20261229.md`, `docs/IMAGEN-UNICA-KERNEL.md` (fase 1 device-env pendiente; unificar kernel requiere SM8550 a mano).

> **29/12/2026 (cierre) — 7.3.11-3 + BSP 82 validados**: kernel 7.3.11-3 (9 parches Armada) y BSP 82 (kernel-next, drop-in SSC, cmdline s2idle) instalados en la Portal y validados: arranque/panel/audio/Steam/gyro SSC; s2idle OK por botón y por RTC (+25 s, same boot_id, success=1). Commits `e8617a2b` + `10901e20` en `kernel-next` (sin push/publicar). OjO: el BSP 81 de `pocknix-os` (7.2.15) revirtió el cmdline a deep → usar siempre el BSP de la rama next para la Portal.

> **29/12/2026 — docs + push**: README ES/EN, ESTADO-ACTUAL.md, CHANGELOG 20-29/12 y README de pocknix-os (dispositivos SM8750) pusheados a arcadematicas (centro 09efa56, odin3-sm8750 02035570, kernel-next 1b6e1e37).

> **29/12/2026 (noche 2)**: R2 al día (7.3.11-3, BSP 82, inputplumber 0.86.0-2, pocknix-decky 95); CalvOS Control con GIROSCOPIO (on/off + orientación) y sin botón de Plasma.

> **29/12/2026 (cierre 2) — FEX thunks GL para apps x86**: cadena binfmt→fex-run→FEX con GL thunk global (Adreno 830/Mesa 26.3.2), AppImage x86 OK; en BSP 83 (R2). Detalle en docs/FEX-THUNKS-X86-20261229.md. Pendiente: prueba de Fransis.

> **29/12/2026 (cierre 3) — audio x86**: `SDL_AUDIODRIVER=pulseaudio` en fex-run (BSP 84, R2 sm8750); Conker/Minish Cap copiados en /opt/wproton/games. Pendiente confirmar sonido.

> **30/12/2026 — SGSR/MangoHud**: mangohud 0.8.5.rc1.r48.g136eea3d en repo+R2 sm8750 (fila UPSCALER con SGSR via gamescope); gamescope ya hacía FSR→SGSR (upstream-0009). Pendiente: integrar toggle Sharp→SGSR en Panel/CalvOS Control junto a MAKO.

> **30/12/2026 (2) — ventilador**: Panel de Control (pocknix-pwm) lee `[fan] min_pwm` de `/etc/armada/power-profiles.conf`; sin fichero floor=51 (no para nunca). BSP 85 lo instala con 0 -> pwm1=0 a 37C con `silent`. R2 sm8750.

> **31/12/2026 — Zelda3 HD-2D toast de logros**: Fase 1 cerrada en `zelda3-hd2d` `hd2d-merge` (`68d62ab`, push fork OK): banner con el fuente VWF del diálogo, cabecera localizada, 5 s, dedup OK. Pendiente: checks visuales extra (cabecera DE, fallback 6x7) y ligar el toast al RT real (hoy solo hook de debug).