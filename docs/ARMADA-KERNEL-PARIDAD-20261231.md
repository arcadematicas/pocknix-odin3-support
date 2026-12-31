# Paridad kernel Armada 31/12/2026 — SM8750 (kernel-next 7.3.11) y SM8250 (7.2)

Continuación de `ARMADA-KERNEL-PARIDAD-20261229.md`. Armada va en kernel **7.4**;
nosotros: SM8750 en `kernel-next` (7.3.11) y SM8250 en `odin3-sm8750` (7.2).

## SM8750 — kernel-next (rama kernel-next, commits 93a8e4d3 + 9e2c0d63)

Portados 7 (del bloque SM8750 de la serie de armada):
- `20-sm8750/0038d-arm64-dts-qcom-sm8750-Fix-xo-clock-supply-of-SD-host.patch` (DTS sd host xo, bi_tcxo_div2 19.2 MHz)
- `40-armada-upstream/0536-...-gpi-set-IEOB-on-linked-I2C-GO-TRE.patch`
- `40-armada-upstream/0538-...-gpi-order-ring-writes-before-the-doorbell.patch`
- `40-armada-upstream/0539-...-gpi-read-events-after-the-ring-pointer.patch`
- `36-kettle/1423-wifi-ath12k-protect-TX-during-associated-range-scans.patch` (armada 1023)
- `36-kettle/1424-wifi-ath12k-settle-the-country-after-a-split-scan.patch` (armada 1025)
- `36-kettle/1425-wifi-ath12k-finish-an-aborted-scan-on-disconnect.patch` (armada 1026)

- 1022 ya estaba en kernel-next como `36-kettle/1422-wifi-ath12k-split-WCN7860-scans-by-firmware-ranges.patch`; 1023/1025/1026 aplican encima (en ese orden).
- `0528a/b/c` (ASoC qcom sm8250): NO van al SM8750 — es `sound/soc/qcom/sm8250.c`; nuestro SM8750 usa `sc8280xp` (`qcom,sm8750-sndcard`) y tiene `CONFIG_SND_SOC_SM8250` sin activar. Van al stack SM8250. Se añaden a `check-upstream.waived` para el bloque SM8750.
- **0528d** (`ASoC: qcom: sc8280xp: limit the headphone gain to 0 dB`, nuevo en armada el 31/12 17:06 UTC): portado como `40-armada-upstream/0528d-...` (commit 9e2c0d63). NO aplica tal cual (el 7.4 de armada no tiene el caso RX; el nuestro sí, por 2606, que limita RX_RX0/RX_RX1 Digital a 84 solo en máquinas `ayn,odin3[/portal]`): se amplía ese bloque con RX_RX2 (84) y el amplificador HPHL/HPHR (20 = 0 dB) dentro del mismo check de máquina. `snd_soc_limit_volume` con control inexistente es un no-op (dev_dbg), así que los valores van tal cual.
- Verificado: stack 7.3.11 completo aplica desde cero (239 parches, 0 fallos); `make kernel DEVICE=sm8750` OK (boot image qcom-abl 18.612.224 B, md5 eb13ac716d51a350c89bc7ea0800cc83); 0 errores. No empaquetado ni instalado en la Portal. (Build previo sin 0528d: Image 46.774.784 B, md5 af1b80261c7fe17a0e0e41b3675898e8.)

## SM8250 — pocknix-os odin3-sm8750 (commits 634024ad + 4f8f0f2b)

Portados 15 a `kernel/sm8250/patches/20-sm8250/`:
- 0096 (q6asm PCM 24-bit), 0099 (q6dsp S24_LE/S32_LE MI2S), 0101 (q6afe ancho HDMI 32-bit), 0097 (sm8250 DP prepare sin display)
- 0637, 0638, 0639 (hdmi-codec: ELD, lock, restart al reconectar)
- 0640, 0641 (drm-msm-dp: cerrar audio antes del idle; no esperar audio en suspend)
- 0642 (sm8250: parar puerto DP al apagar display), 0644 (q6afe: parar puerto DP antes del codec)
- 0114 (power-supply qcom_fg Gen4), 0528a/b/c (máquina sm8250: suspender tarjeta, límites 0 dB)
- **0643** (drm-msm-dp turn audio off/on with the display): rebasado a 7.2 y portado (commit 4f8f0f2b; waiver eliminado en el centro, 80cbc02).
- Verificado: stack 7.2 completo aplica desde cero (89 parches tras el rebase, 0 `.rej`).

### Corrección tras el primer port (commit 4f8f0f2b)

- **0640 se aplicaba con fuzz en la función equivocada** (`msm_dp_bridge_hpd_enable` en vez del path de disable) y llamaba a `msm_dp_display_audio_notify_disable()`, que no existe en 7.2 → el stack no compilaba. Rebasado: se extrae el wait de audio a `msm_dp_display_audio_notify_disable(dp, msm_dp_display)` (mismo cuerpo que 7.4, con el `audio_enabled=false` dentro) y se llama desde `msm_dp_display_disable()` y desde `msm_dp_bridge_atomic_disable()` **antes** de `msm_dp_ctrl_push_idle()` — el equivalente en 7.2 del movimiento que hace el parche en 7.4 (allí el `atomic_disable` ya empujaba el link a idle antes de esperar el audio, igual que el 7.2 puro).
- **0641** sin cambios: su hunk encaja ahora dentro del helper nuevo (check `pm_suspend_in_progress()`).
- **0643** portado a mano sobre 0640/0641 rebasados: mutex en `msm_dp_audio_private`, `msm_dp_audio_start/resume/suspend`, `prepare` reescrito (`guard(mutex)` + start si `power_on`, sin rc/goto), shutdown con guard + `channels=0`, `mutex_init` en `msm_dp_audio_get`, y las llamadas de `dp_display.c` (`resume` en `post_enable`, `suspend` en notify_disable).
- Verificado: stack 7.2 con los rebasados aplica desde cero (89 parches, 0 `.rej`); `make kernel DEVICE=sm8250` OK (raw Image 45.357.568 B, md5 f2e2188f84fbaf1c467edcc6a05a36bb). El warn `extra dtb cq8725s-ayn-odin3.dtb not built` es preexistente (no lo introducen estos parches).

## Chivato (`tools/check-upstream.sh`)

Tras portes y correcciones: `FALTAN de armada (reales): 0` (SM8750: 20 presentes por contenido, 11 waived; SM8250: 0). Resumen: `ROCKNIX=0, armada=0`. `check-sync.sh` OK.

## Pendiente

- Probar el kernel de kernel-next en la Portal (no se ha empaquetado/instalado).
