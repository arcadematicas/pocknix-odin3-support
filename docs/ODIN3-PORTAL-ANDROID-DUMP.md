# Odin 3 Portal — extracción del Android 15 (12/12/2026)

Extracción del Android de la Portal para conservar **hardware, drivers, firmware y
configuraciones exclusivas** y para portar su `bootanimation` a CalvOS.

- Fuente: `Odin3_Portal` (product `sun`, board `Odin3_Portal`), Android 15,
  build `eng.Odin3P.20261202.184949`, slot `_b`, `ro.boot.hardware.revision=Qualcomm Dragonwing Q8`.
- Acceso: **ADB por Wi-Fi** (`192.168.4.23:37945`, emparejado). `adb root` no está
  disponible (build de producción); `/mnt/vendor/persist` y `odm/etc/build.prop` son
  root-only y quedaron fuera.
- Volcado completo (fuera de git): `/home/fransis/odin3-portal-android-dump` en el PC y
  el portátil, con `SHA256SUMS`. Incluye `vendor-etc.tar`, `vendor-firmware.tar`,
  `vendor-dsp.tar`, `vendor-dlkm-modules.tar`, `system-dlkm-modules.tar`,
  `vendor-lib64-hw.tar`, `acdbdata.tar`, `odm.tar`, `getprop.txt` y `bootanimation.zip`.
- Artefactos pequeños versionados aquí: `artifacts/odin3-portal-android/` (17 MB).
  Incluye sólo lo exclusivo o directamente útil: calibración `vtdr6130`, hápticos,
  configs de sensores `pakala_*`, audio `sku_sun` + ACDB `sun_qrd*` + `aw883xx_acf.bin`,
  `versioninfo.txt`, lista de módulos y previews del bootanimation.

## Hardware observado

| Pieza | Dato |
|---|---|
| SoC | SM8750, plataforma `sun`, CQ8725S |
| Panel | `vtdr6130,o3p` (Visionox AMOLED), DSI-1, **1080x1920**, 120/60 Hz, HDR10, 420 nits, rotación 90 |
| Táctil | **FocalTech `fts_ts`** (DTS: `focaltech,ft5426`), 1080x1920 |
| Hápticos | `qcom,hv-haptics` (PMIH0108), `Hapticsconfig.xml`/`HapticsPolicy.xml` |
| Sensores | QST **qmi8658** (accel/giro), QST **qmc6308** (magnetómetro), ROHM **BU52053** (Hall); SSC con configs `pakala_*` |
| Audio | tarjeta `sun-qrd-snd-card`, codec WCD939x, smart PA **AW883xx**, tplg `SM8750-AYN-Portal-tplg.bin`, ACDB `sun_qrd*` |
| Carga | ADSP + `adsp_dtb` con autenticación de batería |
| WiFi/BT | WCN7860 (ath12k), módulos/firmware del BSP |
| Almacenamiento | UFS KIOXIA THGJFJT2T85BAT0C |
| NPU/CDSP | **sin firmware `cdsp` en Android**; el nodo sigue pendiente en Linux |

## Lo que se ha integrado ya en pocknix-os

- `devices/sm8750/firmware/qcom/sm8750/ayn/odin3portal/`:
  - `adsp.mbn` 21.792.960 B, sha256 `9f61225f…` (del Android 20261202; el viejo de
    ArmadaOS 20261127 queda como `.bak` en `vendor/calvos-firmware`).
  - `adsp_dtb.mbn` 168.620 B, sha256 `3cc95e31…`.
  - `aw883xx_acf.bin` 144.920 B, sha256 `45942be0…`.
  - `soccp.mbn` ya estaba.
- Splash: `frames-odin3portal.raw.zst` generado desde `bootanimation.zip` y el player
  elige stream según el modelo del DT (`*Portal*`).

## Pendiente

- `/mnt/vendor/persist`: calibración de sensores/táctil, MACs, etc. Es root-only en
  Android; se puede extraer desde CalvOS montando `sda5` en solo lectura.
- **CDSP/NPU**: no hay `cdsp`/`cdsp_dtb` en `/vendor/firmware` del Android. Habrá que
  probar el `cdsp.mbn` de Odin 3 (mismo SoC) o buscarlo en otra OTA/ROCKNIX.
- ACDB y QDCM son formatos de Android; se guardan como referencia. Para Linux habría que
  mapear la calibración de brillo/color al driver del panel o a un perfil ICC.
- El XML de hápticos y los configs `pakala_*` son de la HAL de Android; el driver Linux
  usa DT, pero sirven para contrastar waveforms/sensores.
- El `bootanimation.zip` original (65 MB) está en el volcado y en
  `pocknix-os/overlay/bootanimation-odin3portal.zip` (ignorado por git); no se versiona.
