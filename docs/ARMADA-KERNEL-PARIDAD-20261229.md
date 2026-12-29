# Paridad de parches de kernel: Armada vs Pocknix (SM8750 / Odin 3)

**Fecha**: 29/12/2026 · **Base comparada**: Armada `~/armada-os/packages/kernel/patches` (321 parches)
vs `pocknix-os-next/kernel/sm8750/patches` (rama `kernel-next`, kernel 7.3.11, 222 parches).

## Método

1. Se extrae el `Subject:` de cada parche y el conjunto de líneas cambiadas (`+`/`-` del diff).
2. Un parche de Armada se da por **equivalente** si coincide el asunto normalizado o si el
   Jaccard del conjunto de líneas cambiadas con algún parche nuestro es ≥ 0,55.
3. Resultado: **192 parches de Armada sin equivalente** (de 321); 129 ya tienen equivalente.
4. Filtro por palabras clave de SM8750/Odin 3 (`sm8750`, `odin`, `ayn`, `wcn7750`, `ath12k`,
   `q6apm`, `q6asm`, `wcd93x`, `lpass`, `fastrpc`, `adsp`, `cdsp`, `dpu`, `dsi`, `a830`, `ufs`,
   `pmic_glink`, `altmode`, `typec`, `dmic`, `soundwire`, `icna`, `vtdr`, `backlight`, `iris`,
   `rsinput`, `haptics`…): **74 candidatos**.

## Clasificación de los 74

### Portados el 29/12 (9)

| Nuestro | Armada | Asunto |
|---|---|---|
| `20-sm8750/2126-…-armada.patch` | `0078a` | drm/msm/dpu: program MERGE_3D for command mode encoders |
| `20-sm8750/2127-…-armada.patch` | `0108` | drm/msm/dpu: send the flip event after the vblank irq in video mode |
| `20-sm8750/2128-….patch` | `0517` | usb: typec: mux: initialize the mux duplicate-filter array |
| `20-sm8750/2129-…-armada.patch` | `0077b` | drm/msm/dpu: return -EINVAL when no SSPP is free |
| `20-sm8750/2130-…-armada.patch` | `0059` | drm/panel: add a DT-overridable brightness levels helper |
| `20-sm8750/2131-…-armada.patch` | `0060` | drm/panel: icna35xx: expose a luminance-linear backlight scale |
| `20-sm8750/2132-…-armada.patch` | `0518a` | drm/panel: icna35xx: serialise live frame-length writes |
| `20-sm8750/2133-…-armada.patch` | `1042` | media: iris: leave the SM8750 core on when no session is open |
| `26-audio/2609-…-armada.patch` | `0012` | ASoC: qcom: q6asm-dai: Change some default periods |

Notas: `0059` es dependencia de `0060` (API `drm_panel_bl_levels_*`; sin ella no compila). El
fichero de Armada `0077b` venía truncado (sin salto de línea final); se restauró al copiarlo.
`0060`/`0518a` aplican con fuzz 5 sobre nuestro `panel-chipone-icna35xx.c` (que ya trae 1033/1034).

### Ya estábamos equivalentes (sin tocar)

- `0509` pmic_glink_altmode (nuestro `20-sm8750/0509`, versión ROCKNIX sin gate SM8750; nosotros
  somos solo SM8750, así que no hace falta el gate).
- `1002` input: rsinput: scoped haptics force-feedback bridge (nuestro `20-sm8750/1002`).
- `0086` soundwire: optional SSP period → nuestro `26-audio/2602`.
- `1187` ath12k: MAC buffer ring back to 2048 → nuestro `36-kettle/1466`.
- `0613` q6apm: scope prepare-time port start to MI2S → nuestro `q6apm-lpass-dais.c` ya filtra
  `q6apm_lpass_dai_is_mi2s(id)` (ROCKNIX).
- `0068a` dpu: drop the SM8750 DSPP gamma block → el 7.3.11 ya no tiene `.gc` en
  `sm8750_dspp_sblk`.
- `0038b`/`0049c` A830 chip id 0x44050000 → nuestro `20-sm8750/0049` ya usa ese id.

### No aplican a nuestra placa/SM8750 (de otros SoC o dispositivos)

- **WCN7750 (ath12k/BT, 22 parches: 1140–1161, 1166, 1183 + 1023)**: nuestro Wi-Fi es **WCN7860**
  (DTS `qcom,wcn7860-*`), ya soportado (0039–0042, 0501, 1021, 1138/1139, 36-kettle 1422/1466).
- **Eliza/SM8845 (1162/1163 UFS, 1167–1169 DPU, 1184/1186/1188 ADSP/CDSP/iris, 1174–1179 audio
  es8326, 1175 MI2S clocks, 1180 s32 playback "Duo")**.
- **SM8550/SM8650**: 0004 IFPC Adreno 740, 0066 inline rotation SM8550/SM8650, 0623 dts fastrpc
  sm8550/sm8650, 0085 sc8280xp SoundWire suspend, 0011 WSA2 SM8650, 0316/etc.
- **Otros handhelds**: Odin 2/Mini (0055 Synaptics, 0058 backlight Odin2mini, 0059 hynitron),
  Ayaneo/Mangmi (0054 goodix, 0054 regulator sgm3804, 0060 sy7758, 0060a icna35xx mangmi, 0063
  HL7139, 0064 ChipOne TDDI, 0064 Mangmi panel, 0065 hynitron cst66xx, 0090/0091, 0303 Ayaneo
  MICRO2, 1302–1318 Retroid/Sitronix/AW86927/himax), 0075 wsa884x Pocket S2/FIT,
  0036/0060/1174 sc8280xp/Primary I2S, 0109/0113 SM8250 DPU, 0100 revert 16-bit audio,
  0110/0110a/0110b/0111 rotator offline/SSPP por CRTC (pantalla doble Thor Lite).
- **WCD938x (0200 DMIC DAPM, 0304 zdet)**: nuestro códec es **WCD9395** (`wcd939x`, DTS).
- **0570 soundwire clock-stop del puerto haptics PMIC**: nuestro háptico es `qcom,hv-haptics`
  (I2C), no el puerto SoundWire.
- **0518b icna35xx: calibrar ICNA3512** (Odin 2 Portal / panel ICNA3512); el Odin 3 usa ICNA3520
  (misma codificación que ya tenemos) — pendiente si algún día nos toca un 3512.

### Pendientes de decidir (no portados hoy)

- `0518b` (ver arriba).
- `0110/0110a/0110b/0111` (rotación offline, SSPP por CRTC) — solo hacen falta en pantalla doble
  o con planos rotados; no lo necesitamos ahora.
- `1180` (q6apm-dai s32 playback) — solo si un altavoz pide S32_LE; hoy Speaker abre y suena.
- `0066` inline rotation SM8550/SM8650 — no aplica.
- `1042` ya portado; `0613` ya equivalente.

## Resultado del build

`make kernel DEVICE=sm8750` en `pocknix-os-next` (kernel-next, 7.3.11) con los 9 nuevos:
`20-sm8750` 145 parches, `26-audio` 10; todo aplicado (fuzz 5). `Image` 46.774.784 B, md5
`a6a54ab59f5201ba157fec6edd1860f8`, 0 errores. Commit `e8617a2b` en la rama `kernel-next`
(sin push, sin empaquetar ni instalar en la Portal todavía).
