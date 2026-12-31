# Paridad kernel Armada 31/12/2026 — SM8750 (kernel-next 7.3.11) y SM8250 (7.2)

Continuación de `ARMADA-KERNEL-PARIDAD-20261229.md`. Armada va en kernel **7.4**;
nosotros: SM8750 en `kernel-next` (7.3.11) y SM8250 en `odin3-sm8750` (7.2).

## SM8750 — kernel-next (rama kernel-next, commit 93a8e4d3)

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
- Verificado: stack 7.3.11 completo aplica desde cero (238 parches, 0 fallos); `make kernel DEVICE=sm8750` OK (Image 46.774.784 B, md5 af1b80261c7fe17a0e0e41b3675898e8); 0 errores. No empaquetado ni instalado en la Portal.

## SM8250 — pocknix-os odin3-sm8750 (commit 634024ad)

Portados 15 a `kernel/sm8250/patches/20-sm8250/`:
- 0096 (q6asm PCM 24-bit), 0099 (q6dsp S24_LE/S32_LE MI2S), 0101 (q6afe ancho HDMI 32-bit), 0097 (sm8250 DP prepare sin display)
- 0637, 0638, 0639 (hdmi-codec: ELD, lock, restart al reconectar)
- 0640, 0641 (drm-msm-dp: cerrar audio antes del idle; no esperar audio en suspend)
- 0642 (sm8250: parar puerto DP al apagar display), 0644 (q6afe: parar puerto DP antes del codec)
- 0114 (power-supply qcom_fg Gen4), 0528a/b/c (máquina sm8250: suspender tarjeta, límites 0 dB)
- **0643** (drm-msm-dp turn audio off/on with the display): NO aplica sobre 7.2 — `msm_dp_audio_prepare` difiere (7.4 trae mutex/guard y añade `msm_dp_audio_start()`), queda waived "pendiente de rebase a 7.2".
- Verificado: stack 7.2 completo aplica desde cero (88 parches, 0 fallos).

## Chivato (`tools/check-upstream.sh`, 2 ejecuciones)

Tras los portes: `FALTAN de armada (reales): 0` (SM8750, 19 presentes por contenido, 11 waived) y `[SM8250] FALTAN de armada: 0`. Resumen: `ROCKNIX=0, armada=0`.

## Pendiente

- Rebase de 0643 a 7.2 (small: adaptar `msm_dp_audio_prepare` sin mutex/guard de 7.4).
- Probar el kernel de kernel-next en la Portal (no se ha empaquetado/instalado).
