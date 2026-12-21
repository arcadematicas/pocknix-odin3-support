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
