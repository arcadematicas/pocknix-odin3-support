<div align="center">

# 🎮 CalvOS

*(🇬🇧 [English version](README.en.md))*

**Arch Linux ARM + Steam, gamescope y emulación para la familia SM8750**
*(Snapdragon 8 Elite · AYN Odin 3 · AYN Odin 3 Portal · KONKR Pocket FIT Elite)*

[![Release](https://img.shields.io/github/v/release/arcadematicas/pocknix-odin3-support?label=CalvOS&color=2f81f7)](https://github.com/arcadematicas/pocknix-odin3-support/releases/latest)
[![Arch](https://img.shields.io/badge/arch-aarch64-orange)]()
[![Kernel](https://img.shields.io/badge/kernel-7.3.11-informational)]()
[![License](https://img.shields.io/badge/license-GPL--2.0-green)]()
[![Upstream](https://img.shields.io/badge/upstream-pocknix--os-8957e5)](https://github.com/shuuri-labs/pocknix-os)

**CalvOS** convierte las consolas **SM8750** (**AYN Odin 3**, **AYN Odin 3 Portal** y **KONKR Pocket FIT Elite**) en una consola/PC de juegos con la experiencia de *SteamOS*:
Steam en **modo juego** dentro de **gamescope**, juegos de Windows con **Proton ARM64 (FEX)**,
**ports Linux de PC (decomps)**, **emuladores listos con DeckStation**, plugins con **Decky**
y un escritorio **KDE Plasma** completo.

Proyecto de **[arcadematicas](https://github.com/arcadematicas)**, construido sobre
**[pocknix-os](https://github.com/shuuri-labs/pocknix-os)** (Arch Linux ARM).

</div>

---

- 📚 **[Manuales de usuario](docs/guias/README.md)** — DeckStation, WProton, decomps Linux, energía/HDR, captura y diagnóstico.
- [Plan de pruebas pendientes (25/10/2026)](docs/PLAN-PRUEBAS-2026-10-25.md) — qué medir, en qué orden y qué decide cada prueba.

## ✨ Lo que llevas de serie

| | |
|---|---|
| 🕹️ **Juegos de Steam** | Cliente **Steam ARM64** nativo en modo juego (gamepadui) dentro de **gamescope** (base OGC). UI a escala correcta (`--fake-output-mm`). |
| 🪟 **Juegos de Windows** | **Proton ARM64 + FEX**; **WProton** (`1.72`) para lanzar `.wsquashfs` con sus runners. |
| 🐧 **Ports Linux de PC** | **Decomps** desde el icono de Steam: AppImage/ELF/.sh con **Box64**, runtime **.NET x86_64** y extracción **persistente** de AppImage (sin `/tmp`). Ver [manual](docs/guias/DECOMP-LINUX.md) y [matriz](docs/CALVOS-DECOMP-COMPAT.md). |
| 🎮 **Emulación** | **DeckStation** (`/opt/deckstation`): **ES-DE** + ~30 emuladores aarch64 (RetroArch + 200 cores, Dolphin, Duckstation, Cemu, Eden, MAME…). **Nuevo**: **PS2 con Armsx2** y **PS3 con RPCS3** (AppImages ARM64, portables dentro de DeckStation). Instalación inicial **sin límites**: resuelve los assets sin la API de GitHub. |
| 🎞️ **Frame generation** | **MAKO en aarch64** gestionado desde el **Panel de Control**: motor propio **MAKO FG** (×2/×3, modo adaptativo) y **LSFG** usando tu **Lossless Scaling**, más escalado MAKO. Sin instalar nada fuera del panel. |
| 🎥 **Vídeo** | **Decodificación por hardware (VA-API)** sobre el decodificador **iris** (`/dev/video0-1`): H.264/HEVC/VP9/AV1 y encode H.264/HEVC. Para **Moonlight**, mpv y navegadores. |
| 🩺 **Informes y captura** | **`calvos-doctor`** (informe redactado, se envía solo si tú quieres) + **`calvos-grabar`** (1080p60 con encoder **H.264 por hardware**) y **`dock-check`** para capturadora. |
| 🧩 **Plugins (Decky)** | **CalvOS Control** (TDP, HDR a mano, OLED care, snapshots, updates), **CSS Loader** y el tema **Eclipse 0.3.2** (autoactualizable). |
| 🖥️ **Escritorio** | **KDE Plasma 6 (Wayland + Plasma Desktop)** con KScreen funcionando. |
| 🖼️ **Pantalla** | **Rotación por hardware** del DPU (sin coste de GPU) y **HDR apagado por defecto** (evita que el QAM/MangoHUD caigan detrás; se enciende a mano). |
| 🔋 **Energía** | Suspensión **`deep` real** (**0,14 %/h** en reposo; un tercio de lo que gastaba `s2idle`), carga con autenticación de batería y % estimado. |
| 🔊 **Audio y mandos** | Stack LPASS + UCM (`SM8750AYN`) con verbos **altavoz/auriculares** y switch automático del jack; **zumbido de auriculares corregido** (SSP del puerto class-H en el SoundWire). **InputPlumber** (gamepad UART + paddles). **Giroscopio y acelerómetro** por el Sensor Core (SSC). |
| 🎯 **Sensores** | ✅ **Giroscopio + acelerómetro** (Qualcomm SSC): `pd-mapper` + `hexagonrpcd` + `libssc`, driver SSC de InputPlumber (`INPUTPLUMBER_FASTRPC=1`, parches de Armada), expuesto a Steam como Steam Deck Controller. |
| 📦 **Actualizaciones** | **Repo pacman propio en Cloudflare R2**, firmado y **sin `[aur]`** → `pacman -Syu` trae todo (kernel, Mesa, Steam, Decky…). |
| 🧱 **Kernel** | **`linux-pocknix-sm8750 7.3.11-3`** (rama `kernel-next`: parches de aceleración, GPU Adreno 830, WiFi `ath12k` WCN7860, batería, audio WCD939x, paridad con Armada) · la rama estable sigue en **7.2.15**. |

## 📥 Instalar

1. **Descarga** las partes de `calvos-sm8750-20261204-sd.img.zst` desde el tema **releases** del grupo de Telegram. La release de GitHub guarda las notas y los SHA256; la imagen no se adjunta por tamaño.
2. **Recompón y graba** en una microSD **64 GB o mayor**:
   ```sh
   cat calvos-sm8750-20261204-sd.img.zst.part* > img.zst
   sha256sum img.zst
   zstd -d -c img.zst | sudo dd of=/dev/sdX bs=4M status=progress oflag=sync
   ```
   *(comprueba el disco con `lsblk` antes — es un `dd`, no perdona)*
3. **Arranca** la Odin con la SD puesta. Usuario **`deck`** / root: contraseña **`pocknix`**.
   SSH viene **OFF** (actívalo en *CalvOS Tools*).

> 💡 La primera vez tarda un poco: la raíz btrfs se expande a toda la tarjeta y Steam se prepara.

## 🔄 Actualizar

```sh
sudo pacman -Syu      # o desde el QAM / CalvOS Control
```

## 📸 Capturas

<p align="center">
  <img src="docs/screenshots/01-biblioteca.jpg" width="49%">
  <img src="docs/screenshots/02-qam-pocknixcontrol.jpg" width="49%">
</p>
<p align="center">
  <img src="docs/screenshots/03-qam-tema-eclipse.jpg" width="49%">
  <img src="docs/screenshots/04-deckstation.jpg" width="49%">
</p>
<p align="center">
  <img src="docs/screenshots/05-wproton.jpg" width="49%">
  <img src="docs/screenshots/06-plasma.jpg" width="49%">
</p>
<p align="center">
  <img src="docs/screenshots/07-pocknix-tools.jpg" width="49%">
  <img src="docs/screenshots/08-ajustes-steam.jpg" width="49%">
</p>
<p align="center">
  <img src="docs/screenshots/09-qam-juego-detras.jpg" width="49%">
  <img src="docs/screenshots/10-sistema.jpg" width="49%">
</p>
<p align="center">
  <img src="docs/screenshots/11-informacion-sistema.jpg" width="49%">
  <img src="docs/screenshots/12-menu-inicio-plasma.jpg" width="49%">
</p>

## 📊 Estado actual (29/12/2026)

| Área | Estado |
|---|---|
| **Dispositivos** | ✅ Familia **SM8750**: **AYN Odin 3**, **AYN Odin 3 Portal** (la validada) y **KONKR Pocket FIT Elite** — misma imagen y kernel, la placa se elige al arrancar (`/usr/lib/pocknix/boards/*.conf` por `/proc/device-tree/model`) |
| **Arranque** | ✅ Kernel **7.3.11-3** (`kernel-next`) en la Portal · rama estable **7.2.15** · OpenABL 1.2 · BSP **0.2.0-82** · par de reparación en `/flash` |
| **Sensores** | ✅ **Giroscopio y acelerómetro** (SSC): `pd-mapper` + `hexagonrpcd` + `libssc` + InputPlumber **0.86.0-2** con los parches SSC de Armada · `Gyroscope:Center`/`Accelerometer:Center` en Steam |
| **Rotación** | ✅ **Por hardware** (DPU en scanout) |
| **Steam** | ✅ Sesión gamescope + Steam gamepadui · canal `linux_arm64_publicbeta` · `pocknix-steam 87` (lógica Deckard) · `pocknix-decky 94` (Panel 0.119.1) |
| **HDR** | ⚠️ **OFF por defecto** (a propósito: con HDR global el QAM/MangoHUD caían detrás). Toggle manual en CalvOS Control |
| **Gráficos** | ✅ **Mesa 26.3.2** + Turnip propia + **Turnip de Valve** (`pocknix-vk-valve`, per-game) |
| **Refresco del panel** | ⚠️ 120 Hz por defecto; **60 Hz funciona si es el primer modo**; aún **no conmuta en caliente** (`docs/REFRESH-60HZ-20261021.md`) |
| **Emulación** | ✅ **DeckStation**: ES-DE + ~30 emuladores aarch64 · PS2 (Armsx2) y PS3 (RPCS3) portables · mandos RetroArch por el pad virtual |
| **WProton** | ✅ **1.72** (`arm-2026-10-11a`) — runners por descargar en su menú |
| **WiFi / BT** | ✅ `ath12k` WCN7860 + **parche anti‑bucle** (`0041b`) |
| **Audio** | ✅ LPASS + UCM · auriculares con volumen real y conmutación automática · zumbido corregido · **micrófono** (Portal) |
| **Frame generation** | ✅ **MAKO aarch64** desde el Panel: MAKO FG y LSFG (Lossless Scaling), ×2/×3 y escalado |
| **Mandos / batería** | ✅ InputPlumber (gamepad UART + paddles) · carga autenticada · límites de salud 70–80 % |
| **Suspensión** | ✅ **s2idle** (botón y RTC), `mem_sleep_default=s2idle` en `kernel-next`; despertar por botón y por alarma RTC validado |
| **CDSP / NPU** | ⚠️ pendiente |
| **Dock / DP** | ✅ DP 1080p60 + audio DP + Ethernet (dock bueno); hotplug pendiente |
| **Micrófono Odin 3 (no Portal)** | ⚠️ pendiente (sin parche aplicable: Armada usa `wcd938x`, nosotros `wcd939x`) |
| **Informes** | 🚀 **`calvOS-reports`** + botón **"Enviar informe"** en CalvOS Control |
| **Streaming** | ✅ **Moonlight + Sunshine** probado (VAAPI). ⚠️ HDR no: el cliente no acepta el decodificador (Iris/P010) — [moonlight-qt#2081](https://github.com/moonlight-stream/moonlight-qt/issues/2081) |
| **Batería** | ✅ % + **tiempo restante** y **salud 98,6 %** tras el parche `battmgr` |

## 🎯 El hito: rotación por hardware

El panel es **1080x1920 portrait** y el escritorio se usa en landscape. Rotar en el
**compositor** cuesta una pasada de GPU **por frame**; rotar en el **scanout del DPU** es gratis.

Conseguirlo requirió dos mitades que tienen que encajar:

1. **Kernel** — los parches de rotación inline del DPU (`0013`, `0067`, `0068`).
2. **gamescope** — el parche `0010` (rebasado del de ROCKNIX) que añade
   `--rotated-output-max-height`, para que gamescope sepa **cuándo** puede rotar en scanout.

Y el detalle que costó más: **la BTF**. Con GCC 16 el DWARF por defecto es DWARF 5, y pahole
generaba BTF de módulos **malformada** → el kernel rechazaba **todos** los módulos (sin audio,
sin mando, sin zram). Fix: `DEBUG_INFO_DWARF4`.

👉 **Guía completa (incluye cómo verificarlo):** [`docs/ROTACION-HARDWARE.md`](docs/ROTACION-HARDWARE.md)

---

## 🗂️ Estructura

| Ruta | Qué es |
|---|---|
| **`kernel/patches/`** | Nuestro set de parches del kernel, por SoC y aplicado en orden numérico: `05-speedup` (18), `10-mainline` (21), `20-sm8750` (145), `25-armada-sleep` (10), `26-audio` (10), `30-version` (3), `35-nextfix` (9), `36-kettle` (12), `40-armada-upstream` (3) — cifras de `kernel-next` (7.3.11) |
| **`kernel/dts/`** | `cq8725s-ayn-common.dtsi` + `cq8725s-ayn-odin3.dts` + `cq8725s-ayn-odin3portal.dts` + `sm8750-konkr-pf-elite.dts` (panel, WiFi, mando, rutas de firmware por placa) |
| **`packages/`** | Paquetes propios: `gamescope` (parche 0010), `pocknix-steam`, `pocknix-bootloader-sm8750`, `pocknix-bsp-sm8750` (daemons/servicios/device.conf), `pocknix-bsp-common`, `linux-pocknix-sm8750`, `soc-overrides` (mesa, turnip, mangohud…), `deckstation-arm`, `suyu-libretro`, `python-pygame-ce`, `pocknix-tools`, `pocknix-desktop` |
| **`overlay/`** | Ficheros que van al rootfs: `pocknix-diag.timer`, `pocknix-oobe-marker.service`, bootanimation, `pocknix-oobe-marker` |
| **`tools/`** | `sync-to-os.sh` + `check-sync.sh` (centro ↔ árbol), `flash-kernel.sh`, `reflash-sd.sh`, `restore-kernel-from-sd.sh`, `deploy-to-device.sh`, `check-mesa.sh`, `push-file.sh` |
| **`scripts/`** | `build-packages.sh` y `build-sd-image.sh` (nuestras versiones; el sync las lleva al árbol) |
| **`docs/`** | Toda la documentación (índice abajo) |
| **`reference/`** | Material de consulta: estudio de ArmadaOS, backups de ABL/kernel, parches superados, variantes de lanzador |
| **`BUILD.md`** | Guía de compilación desde cero para colaboradores |

---

## 🔧 Cómo se trabaja aquí

### Reglas de oro

1. **Se edita SIEMPRE en este repo.** `pocknix-os` es el árbol de compilación: se regenera con
   `tools/sync-to-os.sh`.
2. Tras editar: **`tools/sync-to-os.sh`** y **`tools/check-sync.sh`** (el build llama a este
   último y **aborta si el árbol no coincide con el centro**).
3. **`DEVICE=sm8750` es obligatorio** en `make build` / `make kernel` / `make packages`
   (por defecto compilan `sm8550`).
4. **Lo upstreamable** (kernel, DTS, BSP, fixes de arranque) se saca a la rama `odin3-pr` en
   commits limpios. **Nuestro desarrollo** (DeckStation, MAKO…) se queda en `odin3-sm8750`.

### ⚠️ La trampa del sync (nos ha mordido)

El sync **copia del centro al árbol**, así que **si el centro está más viejo, REVIERTE**
mejoras ya commiteadas. Ya pasó con el PKGBUILD del bootloader (volvía a 1.1.7) y con el parche
`0010` de gamescope (se habría perdido la rotación por HW).

> **Regla**: tras arreglar algo en el árbol, **copiarlo al centro y commitearlo en la misma
> sesión**. Comprobar con `git diff HEAD -- <fichero>` después de cada sync.

### Compilar

```bash
# En el árbol (pocknix-os), tras sincronizar:
JOBS=14 DEVICE=sm8750 ./scripts/build-kernel.sh     # kernel
sudo env DEVICE=sm8750 make packages PKG=gamescope  # paquetes (necesita root)
```

Guía completa: [`BUILD.md`](BUILD.md)

---

## 💡 Lo más valioso (candidato a upstream)

1. **Rotación por hardware en paneles portrait del DPU** — parches de kernel `0013/0067/0068` +
   el parche de gamescope `0010`. Aplica a cualquier SoC con rotador inline (no solo SM8750).
2. **Fix de la BTF con GCC 16** — `DEBUG_INFO_DWARF4`; sin él el kernel rechaza todos los
   módulos y el sistema arranca sin audio/mando/zram. Afecta a cualquier build con GCC ≥ 16.
3. **Adreno a8xx GX-collapse fix** (`0051`) — resuelve el `VkDeviceLost` del compositor en
   Adreno 830. **Complementario** al `0050` de ROCKNIX (los dos son necesarios).
4. **DTS del Odin 3** — soporte SM8750 (panel, WiFi, mando) con firmware ADSP/CDSP en `ayn/odin3/`.
5. **Driver gamepad `rsinput`** (backport) — sin él no se detecta el mando UART del Odin 3.
6. **Suspensión s2idle real + hook de pantalla** — `mem_sleep_default=s2idle`, `pocknix-powerd`
   mirando el **DPMS del conector** (no `bl_power`) y el hook `sleep.d/post/004-display`.
   El bloqueo de `vhci_hcd` (InputPlumber) abortaba el suspend.
7. **Firmware del Odin 3** — `linux-firmware` no trae los blobs (ath12k **WCN7860**,
   `qcom/sm8750/ayn/odin3/`, `aw883xx_acf.bin`, `SM8750-AYN-tplg.bin`). Se bajan de
   `ROCKNIX/extra-firmware` en `make sync`. Ver [`docs/FIRMWARE-ISSUE.md`](docs/FIRMWARE-ISSUE.md).
8. **Carga de batería** — la clave era el `adsp_dtb.mbn` con la config de **autenticación de
   batería** del ADSP. Sin él el firmware entraba en TEST MODE y no cargaba.
9. **Arranque + OOBE** — `pocknix-diag` como timer, gate de gamescope vs panel DSI, marker de la
   OOBE y el `steamos-update apply` que devuelve 0 (→ bucle de reinicio). Ver
   [`docs/BOOT-OOBE-ISSUE.md`](docs/BOOT-OOBE-ISSUE.md).
10. **Pseudo-TDP en SM8750** — el SoC no expone nodo de TDP; la vía práctica es limitar
    `scaling_max_freq` (CPU) y `devfreq max_freq` (GPU), con perfiles bajo/medio/alto.
11. **Patrón per-game con restauración por PID** — el wrapper de Proton escribe
    `/run/pocknix/game-mode`; los daemons aplican el tweak mientras el PID vive y restauran al
    morir. Campos **añadidos al final** para no romper lectores existentes.
12. **MangoHud parcheado SM8750** — el genérico no lee el GPU del SM8750 mainline (busca rutas
    kgsl que no existen); los parches de ROCKNIX apuntan a `gpuss0_thermal` y
    `/sys/class/devfreq/3d00000.gpu`.
13. **Watchdog de la UI de Steam** — `steamwebhelper` bajo FEX/CEF se congela; healthcheck al
    puerto de debug (`127.0.0.1:8080`) para reiniciarlo.
14. **Bootanimation en fb0** — el patrón para splash en handhelds con panel DSI sin EDID:
    dibujar en `/dev/fb0` desde systemd, no Plymouth.
15. **Plugin Decky en la imagen** — CalvOS Control en `/usr/share/decky-plugins/`; Decky lo copia
    a `homebrew/` al arrancar, así que los cambios van en la **fuente** o se pierden.

---

## 📚 Documentación

| Doc | Qué cuenta |
|---|---|
| [`docs/ESTADO-ACTUAL.md`](docs/ESTADO-ACTUAL.md) | **Estado del proyecto (29/12/2026)**: dispositivos, versiones, sensores, kernel y pendientes |
| [`docs/IMAGEN-UNICA-KERNEL.md`](docs/IMAGEN-UNICA-KERNEL.md) | **Estudio: una imagen y un kernel para todos los dispositivos** (modelo Armada, fases, costes) |
| [`docs/ARMADA-KERNEL-PARIDAD-20261229.md`](docs/ARMADA-KERNEL-PARIDAD-20261229.md) | **Paridad de parches con Armada** (321 vs 222): clasificación y 9 portados |
| [`docs/KERNEL-NEXT.md`](docs/KERNEL-NEXT.md) | **Rama `kernel-next`** (7.3.x): parches, validación y estado |
| [`docs/ROTACION-HARDWARE.md`](docs/ROTACION-HARDWARE.md) | **Rotación por hardware**: las 2 trampas, la solución, cómo verificarla, y el fix de la BTF |
| [`docs/ACTUALIZAR-ODIN-DAVIDUSKY-2026-10-23.md`](docs/ACTUALIZAR-ODIN-DAVIDUSKY-2026-10-23.md) | **Guía de actualización para terceros** (Davidusky y Jarvis): repo, clave, `-Syu`, verificación y avisos |
| [`docs/INSTALACION-INTERNA-20261023.md`](docs/INSTALACION-INTERNA-20261023.md) | **Instalar el sistema en la UFS interna** dejando los juegos en la SD (`--exclude /opt`, renombrado de la SD, ABL) |
| [`docs/AUDIO-AURICULARES-20261022.md`](docs/AUDIO-AURICULARES-20261022.md) | **Audio**: volumen real de auriculares (`2109`), compander, conmutación y los amps AW88166 |
| [`docs/WINDWAKER-BATUTA-20261023.md`](docs/WINDWAKER-BATUTA-20261023.md) | Wind Waker: la batuta no registraba arriba/derecha (`stick_deadzone`/`right_stick_range`) |
| [`docs/CALVOS-DOCTOR.md`](docs/CALVOS-DOCTOR.md) | `calvos-doctor`: informe de diagnóstico y envío al colector propio |
| [`docs/GRABAR-VIDEO.md`](docs/GRABAR-VIDEO.md) | Grabar vídeo: capturadora, `calvos-grabar` (H.264 por hardware), `dock-check` |
| [`docs/TAILSCALE.md`](docs/TAILSCALE.md) | Acceso remoto: estado y cómo instalarlo/autenticarlo |
| [`docs/REFRESH-60HZ-20261021.md`](docs/REFRESH-60HZ-20261021.md) | **Refresco 60/120 Hz**: por qué 60 Hz funciona como primer modo y por qué aún no conmuta en caliente |
| [`docs/MIC-SOUNDWIRE-20261021.md`](docs/MIC-SOUNDWIRE-20261021.md) | **Micrófono**: diagnóstico completo (grafo de captura ausente en la tplg → `armada#766`) |
| [`docs/UPSTREAM-BACKLOG.md`](docs/UPSTREAM-BACKLOG.md) | **Backlog de upstream**: qué parches entran, cuáles se waivean y por qué |
| [`docs/PENDIENTE-2026-09-20.md`](docs/PENDIENTE-2026-09-20.md) | Última sesión: resultados, pendientes y notas de trabajo |
| [`docs/BATTERY-ISSUE.md`](docs/BATTERY-ISSUE.md) | Batería: gauge en el firmware ADSP, autenticación, carga |
| [`docs/SUSPEND-ISSUE.md`](docs/SUSPEND-ISSUE.md) | Suspensión s2idle: causa, bloqueos y hooks |
| [`docs/KSCREEN-ISSUE.md`](docs/KSCREEN-ISSUE.md) | Escritorio: por qué Ajustes → Pantalla no veía el panel |
| [`docs/FIRMWARE-ISSUE.md`](docs/FIRMWARE-ISSUE.md) | Imagen limpia sin WiFi/audio: blobs que faltaban |
| [`docs/BOOT-OOBE-ISSUE.md`](docs/BOOT-OOBE-ISSUE.md) | Arranque lento + OOBE de Steam |
| [`docs/IDEAS.md`](docs/IDEAS.md) | Ideas y análisis (ext4 vs F2FS en la UFS interna, etc.) |
| [`docs/ARMADAOS-STUDY.md`](docs/ARMADAOS-STUDY.md) | Estudio de ArmadaOS (qué portamos y qué no) |
| [`docs/MAKO-AARCH64.md`](docs/MAKO-AARCH64.md) | MAKO (frame gen): por qué no funciona en ARM todavía |
| [`docs/session-fixes.md`](docs/session-fixes.md) | Recetario de la sesión de juego (gamescope/Steam) |
| [`docs/PR-DESCRIPTION.md`](docs/PR-DESCRIPTION.md) | Texto del PR upstream #81 (aparcado) |
| [`AGENTS.md`](AGENTS.md) | Contexto profundo del proyecto (para agentes/colaboradores) |

---

## 🤝 Upstream

El **PR #81** ([shuuri-labs/pocknix-os](https://github.com/shuuri-labs/pocknix-os/pull/81)) lleva
el soporte del Odin 3 en su forma "limpia" (rama `odin3-pr`). Está **aparcado** a la espera del
mantenedor. Toda nuestra evolución del día a día vive en `odin3-sm8750`.

## 📄 Notas

- Sin credenciales ni binarios de terceros en el repo (los blobs de firmware se descargan).
- Trabajo hecho en un fork; los artefactos están listos para portar/mergear.

---

## ⚖️ Licencia

**GPL-2.0** (igual que [pocknix-os](https://github.com/shuuri-labs/pocknix-os) y ROCKNIX).
Los componentes de terceros que vendorizamos mantienen **su** licencia (p. ej. DeckStation / WProton: GPL-3.0).
Ver [`LICENSE.md`](LICENSE.md).
