# Chivato Qualcomm / Snapdragon

Última revisión: 2026-12-17.

## Qué vigila

Script: `tools/check-qualcomm.py` (solo stdlib de Python). Estado:
`~/.local/share/watch-qualcomm/state.json`. Avisa por Telegram (canal de
`~/peanuts-watch/telegram.env`) solo cuando cambia algo.

### GitHub (`qualcomm-linux`, `qualcomm`)

Con seguimiento de ramas y últimos commits:

- `qualcomm-linux/kernel`: `main`, `qcom-next`, `qcom-next-staging`,
  `linux-next` y todas las ramas `qcom-*` (incluye `qcom-7.2`, `qcom-7.3`,
  `qcom-6.18.y`, `qcom-6.19`...). Se ignoran las `qcom-next-candidate-*` y `tmp/`.
- `qualcomm-linux/kernel-topics`: ramas nuevas o eliminadas y cambios en las
  ramas cuyo nombre casa con GPU/Adreno, display/DPU, USB, audio, NPU/FastRPC,
  CDSP, remoteproc, Wi-Fi/ath12k, PHY, thermal, power, PMIC, PCIe, UFS,
  IOMMU/SMMU, SM8750/Pineapple/Sun.

Último commit de la rama por defecto:

- `qualcomm-linux/kernel-config`
- `qualcomm-linux/meta-qcom`
- `qualcomm-linux/pkg-mesa`
- `qualcomm-linux/kgsl`
- `qualcomm-linux/video-driver`
- `qualcomm-linux/trusted-firmware-a`
- `qualcomm-linux/optee_os`
- `qualcomm/qcom-usb-kernel-drivers`
- `qualcomm/fastrpc`

### CodeLinaro (GitLab público)

- `clo/la/kernel/msm-5.15` (proyecto 53431): ramas nuevas/eliminadas y
  cambios en las ramas cuyo nombre incluye `8750`, `pineapple`, `sun` o
  `platform` (p. ej. `KERNEL.PLATFORM.*`). No avisa de cada push de las ~93
  ramas para no ahogar.
- Grupo `clo/la/kernel`: proyectos nuevos o desaparecidos (47 el 17/12). Así
  se detecta si abren a público un `msm-6.x` o `msm-7.x`.

## Instalación (PC de build)

Timer de usuario `vigilar-qualcomm.timer`, diario a las **09:20** con
`Persistent=true`; servicio `vigilar-qualcomm.service` con
`ExecStartPre=~/bin/espere-red.sh`:

```bash
systemctl --user list-timers vigilar-qualcomm.timer
python3 tools/check-qualcomm.py --dry-run
python3 tools/check-qualcomm.py --notify --env ~/peanuts-watch/telegram.env
```

Para probar el envío: `--notify --force`. La primera ejecución guarda la
línea base y no manda nada (salvo `--force`).

## Estado inicial (17/12/2026)

- `qualcomm-linux/kernel`: `qcom-7.2` en `b8f0c6b1` (2026-10-05), `qcom-7.3`
  en `5b53a9aa` (2026-12-11), `qcom-7.3-es` en `9809ce8a` (2026-12-08),
  `qcom-next` en `e5860b90`; `main` en Linux `7.4-rc7`.
- `qualcomm-linux/kernel-topics`: `tech/mm/gpu` en `5bf43435` (2026-12-14,
  Adreno a8xx speedbin Mahua), `tech/bus/usb/all` en `c13c73ba` (2026-12-11),
  `tech/pm/power` en `9536544e` (rpmhpd gfx/gmxc).
- CodeLinaro público sigue en `clo/la/kernel/msm-5.15` (93 ramas); no hay
  `msm-6.x`/`msm-7.x` públicos en el grupo.

## Pendiente / ampliaciones

- Añadir `qualcomm-linux/*` nuevos si aparecen (p. ej. paquetes de audio,
  firmware, `kgsl` ya incluido).
- Si se confirma una rama SM8750 concreta en GitHub/CodeLinaro, añadirla a
  `heads` o al filtro `branch_re`.
- Valorar seguimiento de parches en `lore.kernel.org` (linux-arm-msm) o de
  `patchwork`; de momento el chivato cubre repositorios, no listas.

## Decisiones 17/12/2026

- **Kernel 27 Odin 3/Portal**: añadido `0037-phy-qcom-eusb2-repeater-reset-and-host-cm-lx-at-init.patch`,
  adaptado de `qualcomm-linux/kernel-topics` (`tech/bus/usb/all`, `c13c73ba`). Togglea EN_CTL1 y
  programa CM.Lx host en init (relevante para USB2 conectado al arranque/reboot y dock USB2) y
  amplía el timeout de RPTR_OK a 1000us. En 7.2.15 hay que añadir `base +` a los registros.
- **Descartados por ahora**: speedbin `a8xx Mahua/X2-85` (`tech/mm/gpu`, `5bf43435`) no es SM8750
  (Adreno 830) ni RP5 (Adreno 650); `rpmhpd gfx/gmxc` (`tech/pm/power`, `9536544e`) es para
  Glymur/X2-85 con CLX, no para nuestros SoCs.
- **Turnip/Mesa para RP5 y Odin 3**: importados de Armada a Mesa 26.3.1 los parches 0026, 0028,
  0029 (Turnip general) y 0031–0034 (A650/RP5, 8-bit storage y UBWC 32 KiB). Quedan fuera 0027 y
  0030 (solo A7xx/A740).
- **`qualcomm-linux/kernel` `qcom-7.2`/`qcom-7.3`**: `qcom-7.3` va por cámara/Kalambo/Mahua y
  board DTS; `qcom-7.2` tiene DP FROMLIST de agosto (link-training downgrade/LTTPR/qmp-combo) y
  fix de fuga SMB del eUSB2 repeater: revisar frente a nuestro stack de DP/Portal antes de tocar.

## Revisión DP qcom-7.2 (17/12/2026)

Probados contra nuestro `linux-7.2.15` + parches actuales:
- Aplican limpio: `f3b4af67` (continuar downgrade de link training con cable aún conectado),
  `04772904` (saltar init LTTPR si no hay LTTPR) y `0a4f4ff5` (retrasar mux Type-C mientras el PHY
  DP inicializa). Candidatos para kernel 28/Portal.
- No aplica tal cual: `04318996` (limpiar `force_link_train` al tener éxito el training); hay que
  rebasarlo si se decide meter.
- No se han metido todavía en el kernel 27; quedan anotados para la siguiente vuelta.

## Revisión 21/12/2026 — firmware SM8750 00052 y kernel 7.4 / Next

- **`meta-qcom` `firmware-qcom-boot-sm8750` 00052**: son binarios NHLOS de arranque para la
  placa de referencia SM8750-MTP (`xbl_s.melf`, `xbl_config.elf`, `tz.mbn`, `hypvm.mbn`,
  `aop.mbn`, `cpucp.elf`, `uefi.elf`, `uefi_sec.mbn`...), 15,7 MB, descargados por Yocto/QDL.
  No son blobs de rootfs ni entran en `pocknix-firmware-sm8750`; flashearlos en Odin/Portal
  (artefacto `test-device-public`) no está validado y es arriesgado. Ver `docs/KERNEL-NEXT.md`.
- **Kernel**: kernel.org tiene mainline **7.4** y stable **7.3.10**; `qualcomm-linux/kernel`
  tiene `main` 7.4.0, `qcom-next` 7.4.0-rc7 y `qcom-7.3`/`qcom-7.3-es` 7.3.0. ROCKNIX sigue
  fijando SM8750 en 7.2. Prueba de compatibilidad del stack actual (220 parches): 7.3.10
  191 aplican / 29 fallan; 7.4 186 / 34; qcom-next 173 / 47. Plan propuesto: rama de tanteo
  `kernel-next` sobre 7.3.10 antes de saltar a 7.4/qcom-next. Detalle en `docs/KERNEL-NEXT.md`.
