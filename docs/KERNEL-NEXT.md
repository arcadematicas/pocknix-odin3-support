# Kernel siguiente / Next — revisión 21/12/2026

Estado actual: **7.2.15 + stack ROCKNIX 7.2** (220 parches en
`kernel/sm8750/patches/`: 18 speedup, 23 mainline, 158 sm8750, 11 armada-sleep, 7 audio, 3 version).
ROCKNIX master sigue fijando SM8750 en 7.2 (otros SoC como H700/SM6115/SM8550 ya en 7.3.5).
No hay rebase hecho por ROCKNIX para SM8750; el estado de `docs/MEMORY/STATE.md` ya anotaba
7.3.7 pendiente de rebase.

## kernel.org y Qualcomm

| Fuente | Versión | Estado / utilidad |
|---|---|---|
| kernel.org mainline | **7.4** | Nuevo; base más moderna, más conflicts que 7.3 |
| kernel.org stable | **7.3.10** | Objetivo intermedio recomendado |
| `qualcomm-linux/kernel` `main` | **7.4.0** | Linux 7.4 + cambios Qualcomm |
| `qualcomm-linux/kernel` `qcom-next` | **7.4.0-rc7** | Next de Qualcomm; incluye Ayntec qcs8550 Odin2/Thor, no DTS AYN Odin3/Portal; 47 conflictos |
| `qualcomm-linux/kernel` `qcom-7.3` / `qcom-7.3-es` | **7.3.0** | Línea estable Qualcomm 7.3 |
| `qualcomm-linux/kernel` `qcom-7.2` | **7.2.0** | Línea base actual; fixes DP/cámara/Kalambo ya revisados en `QUALCOMM-WATCH.md` |

Todas las ramas Qualcomm tienen solo `sm8750-mtp/qrd` (no `cq8725s-ayn-*`): nuestros DTS de
Odin 3/Portal siguen siendo propios y hay que portarlos igualmente.

## Prueba de compatibilidad (dry-run, 21/12/2026)

Se extrajeron árboles limpios y se intentó aplicar el stack actual en orden con
`patch -p1 --fuzz=5`, saltando los parches que fallan (no se ha modificado el árbol ni la Portal):

| Base | Aplican | Fallan | Notas |
|---|---:|---:|---|
| Linux **7.3.10** | **191/220** | **29** | `05-speedup` 18/18; `10-mainline` 21/23; `20-sm8750` 134/158; `30-version` 3/3 |
| Linux **7.4** | **186/220** | **34** | `05-speedup` 12/18; `10-mainline` 20/23; `20-sm8750` 132/158; `30-version` 3/3 |
| `qcom-next` 7.4-rc7 | **173/220** | **47** | `05-speedup` 12/18; `10-mainline` 14/23; `20-sm8750` 129/158; `30-version` 3/3 |

Fallos representativos (7.3.10/7.4): panel Chipone ICNA35XX/ICNA3520, Adreno 830 catalog y
perfmode_bw, WCD939x HPH HiFi, audioreach channel maps, DP audio prepare, NB7/UCSI/altmode,
clocks lpass WSA/VA/RX/TX, media iris, Bluetooth RTL8733BU, serial geni sleep y audio SoundWire.
Algunos pueden estar ya absorbidos por upstream; otros son parches ROCKNIX/Armada que habrá que
rebasear. La cifra es orientativa: los parches que fallan no se aplicaron, y algunos siguientes
podrían fallar por esa causa.

## Recomendación

1. No saltar directamente a 7.4 en la rama principal.
2. Crear una rama/worktree de tanteo **`kernel-next`** sobre **Linux 7.3.10** (es estable, tiene
   menos conflictos y encaja con la dirección de ROCKNIX hacia 7.3):
   - rebasar los 29 fallos, empezando por panel, audio (WCD939x/LPASS), Adreno 830, DP/UCSI y
     armada-sleep;
   - portar/validar los DTS `cq8725s-ayn-*` y la config `linux.aarch64.conf`;
   - compilar `Image` + DTBs y arrancar primero en la Portal con kernel 7.2.15 en `/flash/KERNEL.bak`
     y snapshot btrfs para rollback; no tocar el paquete 7.2.15 hasta tener arranque/audio/DP buenos.
3. Cuando 7.3.10 esté estable en la Portal, evaluar una segunda rama **`kernel-7.4`** o
   **`qcom-next`** partiendo del rebase de 7.3 (los conflictos serán menores que desde 7.2).

Los árboles de prueba están en `/home/fransis/kernel-next-spike/` (`linux-7.3.10`, `linux-7.4`,
`kernel-qcom-next`), fuera del repo y sin tocar el kernel instalado.

## Firmware SM8750 00052 (`meta-qcom`)

- Receta: `recipes-bsp/firmware-boot/firmware-qcom-boot-sm8750_00052.bb` (commit `a1316e5c`).
- Artefacto: `pakala_bootbinaries_00052.zip` desde `softwarecenter.qualcomm.com`, 15.707.545 B,
  sha256 `1e508151d4a3af969e21d2f6a5c3e73d3583091f7a8fe47fde874c86a9c7bcea` (verificado).
- Contenido: 27 archivos NHLOS de arranque para SM8750-MTP: `xbl_s.melf`, `xbl_config.elf`,
  `tz.mbn`, `hypvm.mbn`, `aop.mbn`, `aop_devcfg.mbn`, `cpucp.elf`, `uefi.elf`, `uefi_sec.mbn`,
  `uefi_dtbs.elf`, `imagefv.elf`, `shrm.elf`, `pdp.elf`, etc.
- Cambios del commit: BOOT `00389 -> 00396`, MXF_UEFI `00710 -> 00732`, TZ `10642 -> 10847`;
  fixes de flasheo en dispositivos seguros (binarios firmados) y cuelgue intermitente de
  `QTEE WAITQ_SLEEP` desactivando WAITQ en TZ de Pakala.
- **No aplica a `pocknix-firmware-sm8750`**: ese paquete solo instala blobs de rootfs en
  `/usr/lib/firmware/updates/` (ADSP/CDSP/WiFi/audio), no imágenes de particiones de arranque.
  Estos binarios son para MTP/EDL/QDL y `test-device-public`; flashearlos en Odin/Portal no está
  validado y podría afectar secure boot/TZ. No cambiar nada en la Portal; solo seguirlo si AYN o
  Qualcomm publican un paquete firmado específico o si se abre un problema concreto de TZ.

## Avance 21/12/2026 — rama `kernel-next` sobre 7.3.10

- Worktree: `/home/fransis/pocknix-odin3-project/pocknix-os-next`, rama **`kernel-next`**,
  commit `d48c986f` (pusheada a `arcadematicas/pocknix-os`).
- Base: Linux **7.3.10** estable (sha256 `42d0e97a…30a1`). El árbol principal sigue en 7.2.15;
  la Portal no se ha tocado.
- Rebase: 197 parches aplicados; 24 desactivados en `kernel/sm8750/patches/90-disabled/`
  (22 ya absorbidos/obsoletos en 7.3.10, `0034` UART15 duplicado y `0517` typec mux ya upstream).
  Versiones de Armada `kernel-7.3` usadas para panel ICNA35XX, WCD939x HPH PCM y DPU LUTDMA.
  Rebasados a mano: `0052` rpmhpd (sin `skip_retention_level`), `0073` HPH PCM sobre el API
  `port_config` de 7.3.10, `2601`/`2602` audio, include de `<drm/drm_of.h>` para paneles.
- **Compila limpio** (`make kernel DEVICE=sm8750` con `BUILD_DIR=/home/fransis/kernel-next-build`):
  `Image` 45 MB, `kernelrelease=7.3.10`, 3 DTBs (`cq8725s-ayn-odin3.dtb`, `cq8725s-ayn-odin3portal.dtb`,
  `sm8750-konkr-pf-elite.dtb`), módulos y `KERNEL` boot image listos en
  `/home/fransis/kernel-next-build/image/sm8750/KERNEL`.
- Pendiente: empaquetar, probar arranque/audio/DP/suspensión en la Portal con backup de
  7.2.15-31 y rollback; no publicar hasta validar.

## 22/12/2026 — kernel-next 7.3.10-2 instalado y validado (sin dock)

- Rama `kernel-next` (`pocknix-os-next`), paquete `linux-pocknix-sm8750 7.3.10-2`, snapshot btrfs 0033. El kernel estable anterior (7.2.15-31) sigue en `90-disabled`/backup: `/home/deck/kernel-backup-20261221-7.2.15` + snapshots 0032/0033. No publicado a R2.
- Guías revisadas: Kettle Linux (7.3.5, Odin 3 Portal), Armada `deep-sleep` (`f1e1a08`), ROCKNIX `next` (21/12) y `pocknix-os-shuuri`.
- Parches nuevos: `35-nextfix` (9): 0001 DSI wide-bus/bpp, 0002 dispcc CLK_OPS_PARENT_ENABLE, 0204 tsens (enmascara IRQ lower en suspensión), 0510 ice, 0511 UFS IRQ, 0533/0535/0536 UFS, 1021 ath12k scan timeout. `36-kettle` (12): 1390 PCI iommu-map, 1400/1401/1402 UFS PM/PHY, 1410 pwm-fan quiesce, 1422 ath12k WCN7860 scans, 1461 SoundWire runtime suspend, 1463 gcc-sm8550 PCIe GDSC OFF_ON, 1466 ath12k MAC ring 2048, 1473 fastrpc freezable, 1474 LPASS stop register access, 1475 q6apm-dai queue.
  Descartados: Kettle 1381/1388 no compilan con nuestro rsinput/battmgr; 1423 no aplica por contexto; 1453/1460/1462/1471/1472 ya estaban en 7.3.10.
- DTS común 7.3: `&crypto` disabled (QCE sin driver en 7.3), `&usb` sin `wakeup-source`, `pcieport0` sin `wake-gpios` (7.3 lo arma como IRQ wake), LPASS WSA/WSA2 macros off, `tn@109ab000` off. Se retira el parche activo `0521` (PCIe suspend OPP; Kettle: junto a 0044 impide CX/AOSS/DDR collapse; 0044 ya estaba en 90-disabled).
- Portal: cmdline `mem_sleep_default=s2idle` en `profile.conf`, BSP `kernel-cmdline` y `/usr/lib/pocknix/kernel-cmdline`; loader regenerado con s2idle y sin `oops=panic` (diagnóstico). BSP 81 en fuente: fuera zz-wifi/zzz-calvos-wifi-recover, añadido `zzz-sensors-settle` (Kettle; ventana 45-80 s tras sensores ADSP) y sin auto-enable de fake-suspend; aún sin construir/publicar.
- Ajustes locales Portal: `calvos-portal-bringup.service` deshabilitado (relanzaba `qcom_battmgr` y causaba Oops con power-profiles-daemon), `pocknix-hdr-restore.service` deshabilitado (esperaba 3 min en Plasma y bloqueaba arranque/apagado), `pocknix-fake-suspend.service` masked, `zz-wifi`/`zzz-calvos-wifi-recover` movidos a backup. Backup en `/home/deck/kernel-backup-20261221-7.2.15`.
- Pruebas 7.3.10-2: arranque limpio, guard OK 7.3.10, 0 errores UFS, 0 timeouts APM, crypto/WSA/TNOC disabled en DT vivo; GPU Adreno 830 119.8 fps/Vulkan; altavoz interno rc=0; CDSP healthcheck Online/FastRPC; InputPlumber/CDSP/hexagonrpcd activos.
- Suspensión: **s2idle** 2 ciclos RTC (60 s y 30 s): mismo boot_id, uptime continuo, success=2 fail=0, pantalla/KWin/Plasma, WiFi y SSH de vuelta, sin errores DPU/APM/UFS. **Deep**: 2 ciclos cortos (30/45 s) resumen bien (mismo boot_id y pantalla), pero luego ath12k pierde la conexión y repite `failed to flush transmit queue, data pkts pending 1` / reconnect; el sistema no se cuelga pero la WiFi queda inestable. Se deja s2idle por defecto; deep pendiente de revisar ath12k.
- Pendiente 23/12: dock+monitor/TV+cargador (DP/EDID/audio DP/Ethernet/PD/carga), arranque en frío con dock, un ciclo s2idle con dock; construir/publicar BSP 81 y decidir si se recupera deep tras revisar ath12k.

## 25/12/2026 — kernel 7.3.11-2 (SoundWire 2607/2608 + ARMADA) validado y publicado

- Se añadieron los parches Armada 0090/0091 (SoundWire resume/re-enum) como `2607`/`2608` en `26-audio` y 3 fixes ARMADA upstream (`40-armada-upstream`, commit `8d828573`). pkgrel 1→2 (`fd221cd0` en `kernel-next`) para upgrade limpio.
- `make kernel DEVICE=sm8750` → `Image` md5 `d16984eb34789830afe46794fa27ded4`, 306 `.ko`, `kernelrelease` 7.3.11; paquete `linux-pocknix-sm8750-7.3.11-2-aarch64.pkg.tar.xz` md5 `24b2c048100f370733ae529f9138895e`.
- Instalado en Portal (`pacman -U`) y validado: 3 ciclos s2idle RTC (mismo boot_id, `s2idle` default), sin `SWR bus clsh`, `sdw-master-2/3` + codecs presentes, `aplay -l` y `pw-play` OK tras despertar, WiFi reasociándose sola. Deep sigue sin retestar (ath12k flapea); no se cambia el default.
- Publicado en `r2:pocknix/sm8750` (`make stage PKG="linux-pocknix-sm8750"` + `make publish`, gate limpio con `POCKNIX_STAGE_CHECK_SOCS=sm8750`). `kernel-next` pusheado (`fd221cd0`, `8f368b0d` cherry-pick del fix `base-extras`); `odin3-sm8750` permanece en 7.2.15-31.


## 29/12/2026 — paridad con Armada: 9 parches portados (7.3.11, sin empaquetar)

- Comparación Armada (321 parches) vs kernel-next (222): 192 sin equivalente; 74 candidatos
  SM8750/Odin 3; portados 9 (`20-sm8750/2126`–`2133` y `26-audio/2609`). Ver
  `docs/ARMADA-KERNEL-PARIDAD-20261229.md` para la clasificación completa.
- Build: `make kernel DEVICE=sm8750` → Image md5 `a6a54ab59f5201ba157fec6edd1860f8`; commit
  `e8617a2b` en `kernel-next`. Pendiente: empaquetar (`linux-pocknix-sm8750` pkgrel +1),
  instalar en la Portal y validar (arranque, panel, audio, s2idle); publicar después.

## 29/12/2026 (cierre) — 7.3.11-3 + BSP 82 en la Portal: validado

- `linux-pocknix-sm8750 7.3.11-3` (pkgrel 3) y `pocknix-bsp-sm8750 0.2.0-82` (kernel-next +
  drop-in `inputplumber/10-fastrpc.conf`) instalados y probados en la Portal: arranque, panel
  DSI, audio, Steam, gyro SSC; s2idle con despertar por botón y por RTC +25 s (mismo boot_id,
  `success=1 fail=0`). Commit `10901e20`.
- Cuidado con el BSP: el de la rama `pocknix-os` (7.2.15) lleva `mem_sleep_default=deep` y
  `zz-wifi`; sobre la Portal (kernel-next) hay que instalar el BSP construido en
  `pocknix-os-next`. Tras cambiar el cmdline, ejecutar `/usr/lib/pocknix/pocknix-bls-deploy`
  (regenera `/flash/loader/entries/pocknix.conf`; el hook de kernel no corre al cambiar el BSP).
- `pstore`/ramoops no queda registrado en este kernel (los crashes no dejan log en
  `/sys/fs/pstore`).
