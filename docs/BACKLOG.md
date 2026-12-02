# Backlog CalvOS (vivo)

Actualizado: **27/11/2026 (noche)**. Este es el único sitio donde se apunta lo que queda;
cuando algo se cierra, se borra de aquí y queda en el historial (`docs/historico/`, CHANGELOG,
commits). Cada punto lleva **siguiente acción** y quién la puede hacer.

Leyenda: `[ ]` pendiente · `[x]` hecho · **(F)** Fransis delante · **(A)** Alfred solo.

---

## 0. Como se trabaja (para no perder nada)

- **Fransis pide en el chat**, en lenguaje normal; no hace falta que consulte nada. Alfred lo
  apunta aqui (si es trabajo nuestro) o en `docs/UPSTREAM-TRACKER.md` (si es en un repo ajeno),
  con siguiente accion. Si es una idea sin fecha, va a **Ideas** al final.
- **Para consultar**: solo hay dos sitios. `docs/BACKLOG.md` = lo que debemos hacer.
  `docs/UPSTREAM-TRACKER.md` = lo que hemos abierto/comentado fuera y en que estado esta
  (`Depende de: ellos / nosotros / hecho`).
- Al **empezar una sesion** se lee el backlog; al **cerrar algo**, se tacha/mueve al historial y
  se commit. Nada se queda solo en la conversacion.


---

## 1. Odin 3 — pruebas en la consola

- [ ] **(F)** Peanuts: abrir launcher, ver Metroid / Astral Chain / Echoes of Wisdom, preparar uno
      (10-40 min) y jugar. En el log debe verse `language: DM_LANG=es is es`.
      **EoW ya preparado y arrancando** (28/11) tras importar las fuentes del firmware 22.1.0
      (`DM_FONT_DIR` en su `.env`; ver `docs/PEANUTS.md`). Queda jugarlo un rato.
      ⚠️ **Se congela tras el encuentro con Ganon** (imagen parada, sprites/UI corruptos, audio
      sigue; el juego no crashea): es el issue **#103** de Peanuts (también en Android), **no es
      nuestro**; reportado el 28/11 con el log exacto. Esperar su respuesta.
- [ ] **(F)** **ReTri ARM** (Echoes of Wisdom, nativo aarch64): ya instalado y con setup
      (`/home/games/linux/ReTri`). Probado: picos de 55-59 fps, **artefactos gráficos**
      (`[tex] type mismatch`) y **congelación con el audio siguiendo**. Ver
      `docs/RETRI-ARM-20261128.md`. Siguiente: reportar a `peiikai/ReTri` con el log y decidir
      si se prueba un nightly nuevo.
- [ ] **(F)** Mando en modo juego con Peanuts (Steam Input ON y OFF). En escritorio ya va con
      `SDL_GAMECONTROLLER_IGNORE_DEVICES=0x2020/0x3001`.
- [ ] **(F)** RustDesk: escala **100 % + reconectar**; si el cursor cuadra, decidir 100 % o cliente
      web.
- [ ] **(F)** VA-API real: Moonlight H.264/HEVC y 4K HEVC en mpv; consumo; que no interfiera con
      captura/Steam.
- [ ] **(F)** DeckStation: PS2 (`ICO`/`Shadow of the Colossus`), PS3 (`Saint Seiya`), openbor.
- [ ] **(F)** MAKO 5 en Wind Waker: sin FG / FG ×2. LSFG (motor 4) no existe en ARM (documentado).
- [ ] **(F)** Audio: auriculares varias veces (SSP) y *crackle* de Proton/FEX (armada#893; probar
      solo `api.alsa.headroom=1024`).
- [ ] **(F)** Suspensión tras kernel 8 (audio en suspensión: ROCKNIX#3655).
- [ ] **(F)** SkywardRecomp v0.8.4 **sin** turnipfix; opcional: rama del PR #130 de Peanuts + `.nsp`.

## 2. Paquetes / repo

- [x] **(A)** `calvos-peanuts 0.1.0-1`: instalado en la Odin y **publicado** en el repo sm8750 (R2).
- [x] **(A)** **`calvos-peanuts 0.1.0-3`**: publicado en R2 e instalado en la Odin. Añade
      **`calvos-peanuts-firmware`** (importa las fuentes de consola desde el firmware del
      usuario, `nximport_cli fonts`, y deja `DM_FONT_DIR` en `settings.env`) + aviso en
      post-install + sección en el README del paquete. Probado con `Firmware.22.1.0.zip`:
      `standard.ttf` 2.033.192 B y arranque sin crash. Guía: `docs/guias/PEANUTS.md`.
- [x] **(A)** `calvos-rustdesk` 1.5.3-3: rehecho desde el **`.deb` oficial** (sha256 `fa85e8d3…`),
      compilado, publicado en [pocknix-shared] e **instalado en la Odin** (`/usr/bin/rustdesk` →
      `/usr/share/rustdesk/rustdesk`; el AppImage y el /opt manual fuera). Limpiado el duplicado
      del repo del dispositivo. **Pendiente (F)**: probar conexión + diálogo del portal.
- [ ] **(A)** `appimage-vault`: su catálogo (`catalog.json`, 9.863 apps) es **x86_64-only**; sirve
      como fuente de metadatos/curaduría. Idea: `tools/vault-scan.py` que filtre Games/Media y
      compruebe assets **aarch64** en GitHub para alimentar nuestra tienda.
- [ ] **(A)** PyQt6: empaquetar (`calvos-pyqt6` con el wheel vendorizado) o dejar documentado el
      `pip --break-system-packages`; hoy es un paso manual.
- [ ] **(A)** `pocknix-system-overlay`: publicar el cambio (deps de Peanuts en `packages.list`; la
      env del mando pasó a `calvos-peanuts`).
- [ ] **(A)** **Reconstruir y publicar `pocknix-decky` y `pocknix-desktop`**: el repo ya quita el
      botón de Plasma Mobile del plugin y hace que `pocknix-desktop-select` lo rechace (shell roto,
      27/11/2026). En la Odin ya está parcheado en vivo; falta el paquete para una imagen nueva.
- [ ] **(A)** Gate de publicación: el `glibc` del repo `base` rompe `make stage`; se publica con
      `POCKNIX_STAGE_NOCHECK=1`. Arreglarlo de raíz.
- [ ] **(A)** Chroot de compilación: los permisos de `sudo`/`/etc/sudoers.d` se han corrompido dos
      veces (uid 1000) y makepkg no podía instalar dependencias. Arreglado a mano; investigar qué
      build lo deja así (¿algún `cp -a` como usuario?) y blindarlo.
- [ ] **(A)** Revisar si `pocknix-firmware-sm8750 0.1.0-5` está publicado tras el último cambio.
- [ ] **(A)** `docs/`: mover los pendientes antiguos (fechados) a `docs/historico/` cuando se
      cierren; este backlog manda.

## 3. Upstream — candidatos y estado

**Nuestros cambios que sí son candidatos a upstream** (no los parches de dispositivo):

- [x] **PR #1524 (Panel de Control, Hooandee)** — coerción motor **4→5 al guardar** y test de
      arch no soportada corregidos (`dc51f97`); **CI verde** y comentario puesto (28/11). Solo falta
      el review de Hooandee.
- [ ] **(A)** **PR aparte**: puente `power-profiles-daemon` → nivel TDP (perfiles de energía de
      Plasma en escritorio). No encaja en el PR de MAKO: toca `main.py` y un módulo nuevo.
- [ ] **RustDesk (rustdesk/rustdesk)** — abrir issue: *aarch64 AppImage bundles GStreamer 1.16 +
      libpipewire 0.2 → SIGSEGV (`pw_thread_loop_new`) al capturar con el portal ScreenCast/
      RemoteDesktop en PipeWire 1.x; el `.deb` funciona*. Adjuntar stack y versiones.
- [x] ~~**KDE #466276** (cursor con escalado)~~ — **descartado 29/11**: no se reporta nada.
      El workaround 100 % + reconectar es suficiente.
- [x] ~~**Armada / ROCKNIX**: fix del zumbido~~ — **descartado 29/11**: el fix
      (`qcom,ssp-period = <6>` + `pcm-ports-mask = <0x204>` en `&swr1`,
      docs/AUDIO-ZUMBIDO-20261126.md) **lo dieron ellos**; no hay nada que reportar.
      Solo queda ROCKNIX#3655 (DSP en suspensión) si lo probamos.
- [x] **Peanuts PR #130** — **aceptado upstream**: `titooo7` implementó las tres peticiones
      (pantalla **Firmware…**, `DM_FONT_DIR`, `docs/LINUX.md` con `libxcb-cursor0` y `DM_LANG`)
      en `9b481f38`. `igawa6`: review **después de 0.1.10**; `davdxpx` revisa la ventana.
      Pendiente solo probar la build cuando salga.
- [x] **(A)** **ReTri (peiikai/ReTri)**: **reportado** el 28/11 →
      https://github.com/peiikai/ReTri/issues/143. **29/11**: romfs verificado limpio (1.0.0,
      10.963 ficheros), freeze reproducido y adjuntados log de 60 kB, zip de logs y backtrace de
      55 hilos. **Depende de ellos**: análisis del `[hang]` (mutex del arbiter del recompilador).
      Ver `docs/RETRI-ARM-20261128.md`.
- [x] **SkywardRecomp #19** — **comentado 29/11** pidiendo cierre (no reproduce con v0.8.2,
      warm/cold cache, 11.000 frames, 60 fps):
      https://github.com/Ramasanjaya22/SkywardRecomp/issues/19#issuecomment-7263954721
      **Depende de ellos**: que lo cierren.
- [ ] **pocknix PR #81** — esperando review; no tocar.
- [ ] **metalmike17/appimage-vault** — revisar catálogo, ver qué sirve para la Odin y valorar
      integrarlo en la tienda (`calvos-appman` / Decky store).

## 4. Deuda técnica / seguridad

- [ ] **(A)** Kernel: valorar **`CONFIG_USERFAULTFD=y`** (+ `vm.unprivileged_userfaultfd=1`).
      Hoy el kernel de CalvOS no lo trae y los recomp/emuladores que lo usan pierden el *page
      write tracking* (ReTri avisa `[plat] no page write tracking`). Requiere rebuild del kernel
      por paquete y probar suspensión/arranque. Ver `docs/RETRI-ARM-20261128.md`.
- [ ] Historia de git (~370 MB) con blobs borrados: reescribir **solo con visto bueno** de Fransis.
- [ ] Gate de publicación (ver arriba).
- [ ] Revisar permisos de `~/.config/environment.d` vs `/etc/environment.d` (el paquete ya trae el
      de `/etc`; el de usuario puede quedarse para pruebas).

## 5. Rutina automática (PC de sobremesa)

- 09:00 `watch-peanuts.py` · 09:05 `watch-releases.py` · 09:10 `upstream-tracker.py` ·
  09:15 `mako-check.sh` → Telegram. Cada aviso se traslada aquí o se cierra.
- Al empezar una sesión: leer este backlog, elegir 1-2 puntos y actualizarlo al terminar.

## 6. Ideas (sin fecha)

- Tienda de AppImages: revisar `metalmike17/appimage-vault` e integrar lo que sirva.
- Paquete propio de PyQt6 (`calvos-pyqt6`) para no depender de pip.
- Puente Plasma -> perfil de energia para el resto de dispositivos ARM (hoy es de la Odin).

- [x] **(A)** **Kernel `7.2.15-12`** construido, empaquetado e instalado (30/11): DTB con **HBR3 +
      try-power-role=sink**, parches de DP/GPU y la serie de audio armada **0087 + 0088**.
      Suspensión PASS en 60/120/300 s con el mismo `boot_id`.
- [x] **Audio `0083`**: ya estaba como `2604` desde el kernel `-6` (arranque único del class-H).
      **`0089`** fusionado como `2605` en el kernel **`7.2.15-13`** (02/12): el códec leía
      `BIAS_VBG_FINE_ADJ 0x55` (debería ser `0xa5`) e `INTR_MASK_2 0x0e` (debería ser `0x3e`).
      Sin trims, el compander muteaba las señales fuertes y se caían los canales. Validado en la
      Odin: volumen a tope limpio y varios replugs sin cortes.

- [x] **Kernel `7.2.15-12`** instalado en la Odin el 30/11: DTB con HBR3 + `try-power-role=sink`
      confirmado en el DT vivo; suspensión PASS en 60/120/300 s con el mismo `boot_id`.
- [x] **Wi-Fi tras resume**: no reconectaba (`wlan0`→`wlan3`); hook
      `zzz-calvos-wifi-recover` en `pocknix-bsp-sm8750 0.2.0-66`. Ver `docs/SUSPEND-WIFI-20261130.md`.
- [ ] **Pendiente de validar con la Odin**: ciclo de suspensión de 30 min, audio con auriculares
      (4 replugs, serie armada 0087/0088) y dock DP 4K60.
- [ ] Reportar a ath12k/cfg80211 el `WARNING` de `nl80211_get_reg_do` durante el resume.

- [x] **Audio con auriculares (01/12; cerrado el 02/12)**: sin zumbido con `0087`+`0088`; BSP
      `0.2.0-67` instalado con el servicio `pocknix-hph-level` activo. La causa real del
      "se entrecorta" era el códec sin trimear (`0089`), no el UCM: con el compander activo la
      ganancia de PA (`HPHL/HPHR`) **no manda** (probado 21→0: no cambia nada) y el volumen
      digital a 0 dB (84) es limpio y suficiente. Hoy el slider del sink físico es software.
- [ ] **(F/A)** **AM2R nativo ARM64**. Fransis dejó el launcher AM2ARM 1.6.3 en
      `/home/deck/AM2ARM-launcher/` con el 1.5 español, pero el parche solo acepta el **AM2R 1.1
      original** (`data.win` sha256 `36e4a251…`; el 1.5 es `02624b41…`). No está en ningún disco ni
      se descarga (release retirada por Nintendo; AM2ARM solo reparte parches).
      **F**: conseguir `AM2R_11.zip` (o APK/carpeta con su `data.win`) en
      `/home/deck/AM2ARM-launcher/AM2ARM/`. **A**: pasar el patcher y dejar acceso directo.
- [ ] **(A)** **UCM: volumen de auriculares en digital** (para mañana, con calma). En
      `AYN-Odin3.conf` (y `AYN-Odin3Portal.conf` / `dock-kit`) definir
      `HP Digital Playback Volume` → `RX_RX0/RX_RX1 Digital Volume` (como armada PR #834) y
      **capar en el kernel** esos controles a **84 (0 dB)** en `sc8280xp.c` para
      `ayn,odin3`/`ayn,odin3portal`; sin el cap el slider llegaría a +40 dB. Después BSP -68 y
      kernel -14. **Sin el cap NO tocar el UCM.**
- [ ] `HPHL Impedance` leía 64/64; comprobar si el reset de `0089` lo dejó en valores normales.
- [ ] El sink `AYN Odin 3 EQ` parpadea en el replug (recarga del filter-chain); mantener nombre/volumen.
- [ ] Reinicio espontáneo del 01/12 al tocar la Wi-Fi: sin panic ni rastro. Si vuelve,
      `journalctl -b -1 -k` a /var/tmp y mirar `pstore` antes de nada.
