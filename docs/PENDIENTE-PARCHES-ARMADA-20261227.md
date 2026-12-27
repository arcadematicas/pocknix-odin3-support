# Pendiente: 13 "faltantes" de armada en el informe 2026-12-27 (análisis por contenido)

Fecha: 2026-12-27 · Alcance: **solo lectura**, sin checkout/build/commit · Objetivo: decidir qué portar a `kernel-next` (Linux 7.3.11-2, la que corre en la Odin 3 Portal).

## 1. Origen de la serie y causa de los falsos positivos

- `tools/check-upstream-daily.sh` invoca `tools/check-upstream.sh`, que descarga
  `https://raw.githubusercontent.com/armada-os/armada/main/packages/kernel/patches/series`
  y extrae el bloque `# ============== SM8750 ==============` (45 parches). Comprobado que el
  bloque coincide **exactamente** con el clon local `upstream-check/armada` (`4258fd09`)
  y con la serie `main` en vivo a 27/12.
- `check-upstream.sh:141` construye `our_patches.txt` con los basenames del **checkout actual**
  (`odin3-sm8750`, rama 7.2.15), y la comparación es **por nombre de fichero**, no por contenido.
  Por eso aparecen como "FALTAN" parches que `kernel-next` ya lleva con otro número/ruta
  (`26-audio/26xx`, `20-sm8750/2109`, `2114`, `2115`, `40-armada-upstream/`).
- Método de este análisis: `git ls-tree`/`git show kernel-next:<path>` (sin cambiar de rama),
  comparación de subjects + *diff bodies* normalizados (hunks) contra los 13 parches de
  `upstream-check/armada/packages/kernel/patches/`, y verificación en el fuente 7.3.11 ya
  extraído y parcheado en `pocknix-os-next/build/kernel/sm8750/linux-7.3.11`.

## 2. Clasificación de los 13 "faltantes"

| # armada | Subject / qué hace | Clasificación | Equivalente en `kernel-next` | Estado en fuente 7.3.11 extraída |
|---|---|---|---|---|
| `0038b` | `arm64: dts: qcom: sm8750: keep the A830 chip id 0x44050000` | **NO APLICABLE (ya cubierto)** — adaptación de armada a un base donde upstream había pasado a `0x44050001`; nuestro 7.3.11 stock **no** trae ese nodo GPU, y nuestro `0038` ya añade `qcom,adreno-44050000`. `patch --dry-run -p1` FALLA el hunk (#1 at 3585). | `20-sm8750/0038-arm64-dts-qcom-sm8750-add-GPU-nodes.patch` (compatible `qcom,adreno-44050000`) | `sm8750.dtsi:3593` = `qcom,adreno-44050000` |
| `0049c` | `drm/msm/a8xx: accept the A830 chip id 0x44050000` | **NO APLICABLE (ya cubierto)** — toca `drivers/gpu/drm/msm/adreno/a8xx_catalog.c`, fichero inexistente en 7.3.11 (el catálogo está en `a6xx_catalog.c`); nuestro `0049` ya registra A830 con `0x44050000`. `patch --dry-run -p1`: `can't find file to patch`. | `20-sm8750/0049-drm-msm-a8xx-add-adreno-830-catalog.patch` (`.chip_ids = ADRENO_CHIP_IDS(0x44050000)` + `adreno_is_a830()`) | `a6xx_catalog.c:2709` y `adreno_gpu.h:614` = `0x44050000` |
| `0081` | `ASoC: codecs: wcd939x: fix the HPHL/HPHR Volume controls` (PA gain real, no bits spare) | **YA PRESENTE** (idéntico) | `20-sm8750/2109-ASoC-wcd939x-fix-headphone-analog-volume-controls-armada.patch` | `wcd939x.c:2848/2850` usa `HPH_NEW_INT_PA_GAIN_CTL_L/R` |
| `0082` | `ASoC: codecs: wcd939x-sdw: program the class-H port's window` (DP2 `SDW_DPN_FULL`) | **YA PRESENTE** (idéntico) | `26-audio/2603-ASoC-wcd939x-sdw-program-the-class-H-port-window.patch` | `wcd939x-sdw.c:72` `.type = SDW_DPN_FULL` |
| `0083` | `ASoC: codecs: wcd-clsh: run the v3 class-H start-up only for the first headphone channel` | **YA PRESENTE** (idéntico) | `26-audio/2604-ASoC-wcd-clsh-run-the-class-H-start-up-only-once.patch` | `wcd-clsh-v2.c:557/655` `if (!ctrl->buck_users && !ctrl->flyback_users)` |
| `0084` | `ASoC: codecs: wcd-common: skip the interrupt loop without a regmap` (evita oops IRQ RX SDW en s2idle) | **YA PRESENTE** (idéntico; formato diff plano vs git) | `26-audio/2600-ASoC-wcd-common-skip-the-interrupt-loop-without-a-regmap.patch` | `wcd-common.c:131` `if (!regmap) return 0;` |
| `0086` | `soundwire: qcom: add an optional SSP period` (`qcom,ssp-period`, audio fuzzy en Odin 3) | **YA PRESENTE** (idéntico; formato diff plano vs git) | `26-audio/2602-soundwire-qcom-add-an-optional-SSP-period.patch` | `qcom.c:98` `SSP_PERIOD_MASK`, `:1606` property |
| `0087` | `ASoC: codecs: wcd939x: read the codec version once it is on the bus` | **YA PRESENTE** (idéntico) | `20-sm8750/2114-ASoC-wcd939x-read-the-codec-version-once-armada.patch` | `wcd939x.c:216` `unsigned int version;` |
| `0088` | `ASoC: codecs: wcd939x: fix the first impedance ramp on HPH_L` (jack mono / surge) | **YA PRESENTE** (idéntico) | `20-sm8750/2115-ASoC-wcd939x-fix-the-first-impedance-ramp-on-HPH_L-armada.patch` | `wcd939x.c:2425` `EFUSE_REG_21 + flag_l_r` |
| `0089` | `ASoC: codecs: wcd939x: reset an untrimmed codec once the SoundWire bus runs` (compander mutea > -30 dBFS) | **YA PRESENTE** (idéntico) | `26-audio/2605-ASoC-wcd939x-reset-an-untrimmed-codec-once-the-SoundWire-bus-runs.patch` | `wcd939x.c:3302` `BIAS_VBG_FINE_ADJ` |
| `0533` | `soc: qcom: apr: Publish GPR callback before client probe` (timeout APM en probe) | **YA PRESENTE** (idéntico; commit `fd221cd0`) | `40-armada-upstream/0533-soc-qcom-apr-publish-the-GPR-callback-before-client-probe.patch` | `drivers/soc/qcom/apr.c:371` callback antes del probe |
| `0534` | `ASoC: qdsp6: q6apm: ask for the SPF state again until the DSP answers` | **YA PRESENTE** (idéntico; commit `fd221cd0`) | `40-armada-upstream/0534-ASoC-qdsp6-q6apm-ask-for-the-spf-state-again-until-the-dsp-answers.patch` | `q6apm.c:151` `APM_STATE_QUERY_TIMEOUT` |
| `0535` | `misc: fastrpc: fix use-after-free of fastrpc_user in dma-buf ops` | **YA PRESENTE** (idéntico; commit `fd221cd0`) | `40-armada-upstream/0535-misc-fastrpc-fix-use-after-free-of-fastrpc_user-in-dma-buf-ops.patch` | `drivers/misc/fastrpc.c:860` `fastrpc_release` |

**Resumen:** 11 **YA PRESENTES** por contenido en `kernel-next` (9 con diff idéntico; `0084`/`0086` idénticos salvo formato de cabecera/contexto), 2 **NO APLICABLES / YA CUBIERTOS** (`0038b`, `0049c`: el ID A830 de nuestro stack ya es `0x44050000`, el que esos parches quieren conservar), **0 en mainline pendientes de portar**, **0 faltantes reales**.

Nota sobre el centro `pocknix-odin3-support/kernel/`: contiene el stack de la rama `odin3-sm8750` (7.2.15), con `2109` y `2600-2605`, pero **no** `2114`/`2115` ni `40-armada-upstream/`. Esos residen hoy solo en `kernel-next` del árbol, que es la rama viva; al sincronizar centro↔árbol conviene reflejarlos para que el informe diario (que lee el checkout del árbol) deje de arrastrar falsos positivos.

## 3. Plan de port a `kernel-next`

**No hay ningún parche que portar.** La serie wcd939x/SoundWire/clsh/APR/fastrpc de armada ya está integrada y validada en la Portal con 7.3.11-2 (`fd221cd0`: s2idle x3, audio intacto, 0 clsh, wifi). Meter `0038b`/`0049c` sería **regresivo**: no aplican sobre 7.3.11 y, si se rebasaran a la fuerza, forzarían un ID que ya tenemos.

Acciones recomendadas (fuera de este bloque, sin tocar el kernel):
1. En `tools/check-upstream.sh`, resolver la comparación de armada **por subject/hunks** (o contra `kernel-next` además del checkout activo), y añadir a `tools/check-upstream.waived` los dos no aplicables `0038b` y `0049c` con motivo "nuestro stack ya mantiene A830 0x44050000; no existe a8xx_catalog.c en 7.3.11". Así el informe diario baja de 13 falsos positivos a 0.
2. Revisar `0038b`/`0049c` **solo si** en el futuro subimos a un kernel donde upstream cambie el compatible a `0x44050001` o mueva el catálogo a `a8xx_catalog.c` (vigilar Mesa ≥ 26.3 y cachés de shaders Vulkan).
3. No tocar `26-audio/`, `20-sm8750/2109|2114|2115` ni `40-armada-upstream/` sin una incidencia concreta de audio en la Portal: el perfil UCM y el cap de volumen (`2606`) están calibrados sobre ese conjunto.

Riesgo: **nulo** para `kernel-next` (ningún cambio de código). Riesgo de *ruido de proceso*: si se aplican waivers sin análisis por contenido, podría ocultarse un parche realmente nuevo de armada con nombre parecido; por eso se recomienda primero la comparación por contenido.

## 4. Pruebas en la Portal tras cualquier rebuild de 7.3.11-2 (aunque no haya portes)

- **Audio_local (clops/auriculares)**: reproducción de tono -20 dBFS y pista de música por jack ≥ 3 min sin cortes (valida `0089` trim `BIAS_VBG_FINE_ADJ=0xa5`, `0083` class-H sin clipping, `2606` cap 0 dB); comprobar `0 clsh` en `dmesg`, `wcd939x` versión v2.0 (`0087`) y detección estéreo de auriculares 54 Ω (`0088`).
- **SoundWire**: `cat /sys/kernel/debug/soundwire/master` / `dmesg | grep -i sdw` sin `MAX_RETRY`, `AUTO_ENUM_FAILED` ni `SWR unknown interrupt` (`0084`, `0086`, `2607`, `2608`).
- **s2idle**: 3 ciclos `systemctl suspend` con RTC, mismo `boot_id`, pantalla/KWin/WiFi vivos, sin oops en `wcd_interrupt_callback` ni errores UFS/APM; repetir con dock (DP + audio DP + carga).
- **CDSP/fastrpc**: arranque de juego/servicio Hexagon y `dmesg | grep -i fastrpc` sin use-after-free al cerrar fd con dma-buf exportado (`0535`).
- **GPU/Vulkan**: `vulkaninfo` y caché de shaders estable con `0x44050000` (`0038`/`0049`).
- **Rollback**: snapshot btrfs previo / paquete `linux-pocknix-sm8750 7.3.11-2` instalado en la Portal.

## Apéndice: bloque SM8750 completo de armada (45 parches, serie `main` a 2026-12-27)

| Fichero | Subject |
|---|---|
| `0026-dt-bindings-arm-qcom-ids-Add-SoC-ID-for-CQ8725S.patch` | dt-bindings: arm: qcom,ids: Add SoC ID for CQ8725S |
| `0027-soc-qcom-socinfo-Add-CQ8725S-SoC-ID.patch` | soc: qcom: socinfo: Add CQ8725S SoC ID |
| `0038b-arm64-dts-qcom-sm8750-keep-the-A830-chip-id-0x44050000.patch` | arm64: dts: qcom: sm8750: keep the A830 chip id 0x44050000 |
| `0038c-arm64-dts-qcom-sm8750-poll-the-GPU-thermal-zones-while-throttling.patch` | arm64: dts: qcom: sm8750: poll the GPU thermal zones while throttling |
| `0035-arm64-dts-qcom-sm8750-set-CPU-capacity-dmips-mhz.patch` | arm64: dts: qcom: sm8750: set CPU capacity-dmips-mhz |
| `0037-arm64-dts-qcom-sm8750-add-CPU-thermal-cooling.patch` | arm64: dts: qcom: sm8750: add CPU thermal cooling |
| `0556a-arm64-dts-qcom-sm8750-add-the-soccp.patch` | arm64: dts: qcom: sm8750: add the SoCCP |
| `0049c-drm-msm-a8xx-accept-the-A830-chip-id-0x44050000.patch` | drm/msm/a8xx: accept the A830 chip id 0x44050000 |
| `0039-wifi-ath12k-add-initial-hardware-definition-for-WCN7.patch` | wifi: ath12k: add initial hardware definition for WCN7860 |
| `0040-wifi-ath12k-send-QDSS-config-when-CNSS_QDSS_CFG_MISS.patch` | wifi: ath12k: send QDSS config when CNSS_QDSS_CFG_MISS_V01 is disabled |
| `0041-wifi-ath12k-disable-CNSS_QDSS_CFG_MISS_V01-for-the-W.patch` | wifi: ath12k: disable CNSS_QDSS_CFG_MISS_V01 for the WCN7860 |
| `0042-PCI-pwrctrl-pwrseq-add-support-for-WCN7860.patch` | PCI/pwrctrl: pwrseq: add support for WCN7860 |
| `0043-power-sequencing-qcom-wcn-add-support-for-WCN7860.patch` | power: sequencing: qcom-wcn: add support for WCN7860 |
| `0045-Bluetooth-qca-add-WCN7860-support.patch` | Bluetooth: qca: add WCN7860 support (rebased onto 7.1) |
| `0066-scsi-ufs-ufs-qcom-add-sm8750-compatible.patch` | scsi: ufs: ufs-qcom: add SM8750 controller compatible |
| `0509-soc-qcom-pmic_glink_altmode-defer-until-mux-switch-ready.patch` | soc: qcom: pmic_glink_altmode: defer for late mux only on SM8750 |
| `0517-usb-typec-mux-dont-swallow-EPROBE_DEFER.patch` | usb: typec: mux: initialize the mux duplicate-filter array |
| `0519-usb-typec-ucsi-clear-USB-role.patch` | usb: typec: ucsi: clear USB role when partner lacks USB data |
| `0603-ASoC-codecs-wcd939x-keep-the-codec-resumed-while-a-ja.patch` | ASoC: codecs: wcd939x: keep the codec resumed while a jack is set |
| `0060-ASoC-qcom-sc8280xp-enable-MI2S-bit-clock-on-BE-startup.patch` | ASoC: qcom: sc8280xp: enable all MI2S bit clocks |
| `0072-ASoC-lpass-rx-macro-add-HPH-PCM-mode.patch` | ASoC: lpass-rx-macro: add HPH PCM mode |
| `0073-ASoC-wcd939x-add-HPH-PCM-HiFi-mode.patch` | ASoC: wcd939x: add HPH PCM (HiFi) mode |
| `0081-ASoC-wcd939x-fix-headphone-analog-volume-controls.patch` | ASoC: codecs: wcd939x: fix the HPHL/HPHR Volume controls |
| `0082-ASoC-wcd939x-sdw-program-the-class-H-port-window.patch` | ASoC: codecs: wcd939x-sdw: program the class-H port's window |
| `0083-ASoC-wcd-clsh-run-the-class-H-start-up-only-once.patch` | ASoC: codecs: wcd-clsh: run the v3 class-H start-up only for the first headphone channel |
| `0084-ASoC-wcd-common-skip-the-interrupt-loop-without-a-regmap.patch` | ASoC: codecs: wcd-common: skip the interrupt loop without a regmap |
| `0074-soundwire-qcom-PCM-data-port-format-enable.patch` | soundwire: qcom: PCM data port format enable |
| `0086-soundwire-qcom-add-an-optional-SSP-period.patch` | soundwire: qcom: add an optional SSP period |
| `0087-ASoC-wcd939x-read-the-codec-version-once-it-is-on-the-bus.patch` | ASoC: codecs: wcd939x: read the codec version once it is on the bus |
| `0088-ASoC-wcd939x-fix-the-first-impedance-ramp-on-HPH_L.patch` | ASoC: codecs: wcd939x: fix the first impedance ramp on HPH_L |
| `0089-ASoC-wcd939x-reset-an-untrimmed-codec-once-the-SoundWire-bus-runs.patch` | ASoC: codecs: wcd939x: reset an untrimmed codec once the SoundWire bus runs |
| `0075-ASoC-wsa884x-preserve-Pocket-S2-compander-gain.patch` | ASoC: wsa884x: preserve compander gain on Pocket S2 and Pocket FIT |
| `0612-ROCKNIX-odin3-q6apm-start-mi2s-port-at-prepare.patch` | ASoC: qdsp6: q6apm-lpass: start RX port at prepare |
| `0613-ASoC-q6apm-scope-prepare-start-to-MI2S.patch` | ASoC: qdsp6: scope prepare-time port start to MI2S |
| `0528-ASoC-qcom-sc8280xp-suspend-the-card-and-its-streams.patch` | ASoC: qcom: sc8280xp: suspend the card and its streams |
| `0529-ASoC-qdsp6-q6apm-fail-the-graph-open-when-the-DSP-rejects-it.patch` | ASoC: qdsp6: q6apm: fail the graph open when the DSP rejects it |
| `0530-ASoC-qdsp6-release-AudioReach-graphs-across-system-suspend.patch` | ASoC: qdsp6: release AudioReach graphs across system suspend |
| `0531-ASoC-qcom-sc8280xp-release-the-board-i2s-clock-across-system-suspend.patch` | ASoC: qcom: sc8280xp: release the board I2S clock across system suspend |
| `0532-hwmon-pwm-fan-optionally-run-the-fan-while-charging-in-s2idle.patch` | hwmon: pwm-fan: optionally run the fan while charging in s2idle |
| `0533-soc-qcom-apr-publish-the-GPR-callback-before-client-probe.patch` | soc: qcom: apr: Publish GPR callback before client probe |
| `0534-ASoC-qdsp6-q6apm-ask-for-the-spf-state-again-until-the-dsp-answers.patch` | ASoC: qdsp6: q6apm: ask for the SPF state again until the DSP answers |
| `0535-misc-fastrpc-fix-use-after-free-of-fastrpc_user-in-dma-buf-ops.patch` | misc: fastrpc: fix use-after-free of fastrpc_user in dma-buf ops |
| `1021-wifi-ath12k-fix-single-pdev-frequency-ranges.patch` | wifi: ath12k: fix frequency range for single-pdev devices |
| `1022-wifi-ath12k-split-WCN7860-scans-by-firmware-ranges.patch` | wifi: ath12k: split WCN7860 scans by firmware ranges |
| `1023-wifi-ath12k-protect-TX-during-associated-range-scans.patch` | wifi: ath12k: protect TX during associated range scans |
