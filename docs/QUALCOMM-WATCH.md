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
