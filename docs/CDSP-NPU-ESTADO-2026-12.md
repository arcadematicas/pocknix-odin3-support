# CDSP/NPU en Odin 3 y Portal — estado y novedades (12/12/2026)

> Investigación read-only con subagentes (upstream, árbol local y volcados Android).
> No se ha modificado ningún paquete, DTS ni firmware. La Portal no estaba accesible
> por red al cerrar la investigación; el estado en vivo no se ha reverificado.

## Resumen

- **No es un problema de hardware ni de "fusible"**: el kernel 7.2.15 de CalvOS ya
  incluye el soporte de `remoteproc_cdsp` para SM8750 (Linux 6.16, commit
  `58471055a`). Lo que falta es **habilitar el nodo, poner el firmware en la ruta
  correcta y añadir la pila FastRPC/cDSP de usuarios**.
- **La novedad real es Armada**: en mainline (no en su release pública) ya tiene
  CDSP activo en la DTS común de Odin 3/Portal y un runtime FastRPC/cDSP probado en
  Odin 3. Nuestro fork de Pocknix va por detrás y tiene el nodo `disabled` con una
  ruta de firmware que no coincide con el paquete.
- **La NPU no es un bloque aparte**: el "NPU" es el HTP v79 dentro del CDSP. No hay
  `nsp.mbn` ni driver `nsp`; sin CDSP no hay NPU. Para IA hace falta además QNN/QAIRT
  (propietario); sin eso solo hay `/dev/fastrpc-cdsp`.
- **Para juegos/Steam no aporta nada directo**. Solo Vela (FSR4/frame-gen en NPU) lo
  usa, y tiene fallos deterministas en algunas unidades. No debe ser crítico para la
  release.

## Estado local (verificado)

- `cq8725s-ayn-odin3.dts`: `&remoteproc_cdsp` con
  `firmware-name = "qcom/sm8750/cdsp.mbn", "qcom/sm8750/cdsp_dtb.mbn"` y
  `status = "disabled"`.
- `cq8725s-ayn-odin3portal.dts`: `&remoteproc_cdsp { status = "disabled"; }` **sin**
  `firmware-name`; si se habilitara buscaría `cdsp.mdt`, que no existe en Portal.
- No hay nodo CDSP en `cq8725s-ayn-common.dtsi`.
- Kernel: `CONFIG_QCOM_FASTRPC=y`, `CONFIG_QCOM_Q6V5_PAS=m`; **falta**
  `CONFIG_DMABUF_HEAPS_SYSTEM` (Armada lo activó para el runtime).
- Paquete `pocknix-firmware-sm8750`: manifiesto con CDSP de Odin 3 en
  `qcom/sm8750/ayn/odin3/`, pero el DTS de Odin 3 lee la ruta "bare"
  `qcom/sm8750/cdsp.mbn`; **no coinciden**. Portal no tiene blobs CDSP en el manifiesto.
- No hay `fastrpcd`/`cdsprpcd`/`libcdsprpc.so` ni reglas udev para `/dev/fastrpc-cdsp`.

## Firmware y hashes

| Blob | Tamaño | SHA256 |
|---|---:|---|
| Odin 3 AYN `cdsp.mbn` (ROCKNIX/Armada) | 3.867.048 | `13d8e2174803abd8bf74d499fc6b1ffb7276f654a0966e6a32075c34db96e0ce` |
| Odin 3 AYN `cdsp_dtb.mbn` | 36.664 | `d40f817847fa1f58b9ededffb8064d999a365746def359922054feec9800d70c` |
| linux-firmware `qcom/sm8750/cdsp.mbn` | 3.920.296 | `e046b64ba8a9604c605f5bb87ea4676ee211d93ec0272ae47acd7de741f80417` |
| linux-firmware `qcom/sm8750/cdsp_dtb.mbn` | 36.664 | `6531a722d3eb6f67a356d0fd5de5f531da42e35f13073e01d2d095d5a4f46e9a` |

- linux-firmware añadió `cdsp.mbn`/`cdsp_dtb.mbn`/`cdspr.jsn` el **18/11/2025**
  (`094f6b61`, actualización `6b986839` 03/03/2026; `Notice_cdsp.txt` `aa05d145`
  05/03/2026). Licencia **`LICENSE.qcom-2`**, redistribuible.
- El volcado Android de **Portal** **no trae** `cdsp`/`cdsp_dtb` bajo
  `/vendor/firmware`; su `vendor_dsp/cdsp` (skels, `fastrpc_shell_3`,
  `fastrpc_shell_unsigned_3`) es **idéntico byte a byte** al `dspso.bin` del ROM
  stock del Odin 3. El firmware CDSP de Odin 3 es reutilizable en Portal; Armada lo
  hace así desde la DTS común.
- Build ID del set de Odin 3/Portal: **CDSP.HT.3.1-00847.1**. El de linux-firmware
  es **00889**; no mezclar runtime/skels de builds distintos sin probar.

## Qué hay nuevo upstream

- **Kernel**: `58471055a` "arm64: dts: qcom: sm8750: Add CDSP" (12/03/2025, Linux
  6.16) añade `remoteproc@32300000`, `qcom,sm8750-cdsp-pas` (fallback
  `sm8650-cdsp-pas`), `cdsp_mem`, `q6_cdsp_dtb_mem` y 11 FastRPC compute CBs. En
  7.x se añaden los CBs de ADSP. Nuestro 7.2.15 ya lo trae.
- **QDA**: `[PATCH v4 00/25] accel/qda` (01/11/2026) sustituye `drivers/misc/fastrpc`
  por un driver DRM accel con `qcom,sm8750`; **no mergeado**. No es necesario para
  probar CDSP.
- **Armada** (`armada-os/armada`):
  - `32f1bc5573` (14/11/2026): mueve CDSP a `cq8725s-ayn-common.dtsi` con
    `firmware-name = "qcom/sm8750/ayn/odin3/cdsp.mbn"`/`cdsp_dtb.mbn` y
    `status = "okay"`; afecta a **Odin 3 y Portal**.
  - `022f5c66ff` (06/12/2026): paquete `fastrpc-1.0.10`, `cdsprpcd`, reglas udev
    `61-armada-fastrpc.rules`, `CONFIG_DMABUF_HEAPS_SYSTEM=y`, runtime DSP
    (`fastrpc_shell_unsigned_3`, `libc++`, `libc++abi`) emparejado con el build del
    firmware. Probado en Odin 3; **su release pública 20261109 aún no lo incluye**
    (issue #989 abierto).
- **Pocknix upstream** (`shuuri-labs/pocknix-os`): el DTS de Odin 3 tiene CDSP
  `status = "okay"` y ruta namespaced `ayn/odin3`. **Nuestro fork
  (`arcadematicas/pocknix-os`) lo tiene `disabled` y con ruta bare**: divergencia
  local, no decisión documentada.
- **ROCKNIX**: DTS de Odin 3 con CDSP `okay` y firmware, pero **sin paquetes
  FastRPC/cdsprpcd**; en la práctica no hay NPU.
- **Prueba real en Odin 3** (Holodor, kernel `linux-pocknix-sm8750 7.1.3-33`):
  CDSP arriba, `qnn-platform-validator` detecta **Hexagon V79**, ~**4,5 TOPS INT8**.
  Necesitó FastRPC 1.0.8 + QNN 2.42 + `fastrpc_shell_unsigned_3` de `dsp_a`.
- **Vela** (FSR4/FG en NPU): algunas Odin 3 funcionan (14.671 frames FSR4 sin
  errores); otras fallan el self-check HMX de forma determinista. La Portal sin CDSP
  se resolvió en el mainline de Armada (#10).

## Qué falta exactamente

1. **DTS**: habilitar CDSP en común para Odin 3/Portal y usar
   `qcom/sm8750/ayn/odin3/cdsp.mbn`/`cdsp_dtb.mbn`.
2. **Firmware**: garantizar que el paquete instala esos blobs en la ruta que lee el
   DTS; Portal puede usar los de Odin 3 (mismo SoC y mismo `dspso`).
3. **Kernel**: `CONFIG_DMABUF_HEAPS` + `CONFIG_DMABUF_HEAPS_SYSTEM=y`.
4. **Usuarios**: `libcdsprpc.so`, `cdsprpcd`, `fastrpc_shell_unsigned_3` y
   `libc++`/`libc++abi` emparejados; regla udev para `/dev/fastrpc-cdsp`.
5. **Opcional IA**: QNN/QAIRT propietario y modelos; sin esto solo hay FastRPC.
6. **No hay NPU/NSP aparte**: no buscar `nsp.mbn` ni driver `nsp`.

## Plan propuesto (no ejecutado)

1. Rama `cdsp-npu-armada` en `pocknix-os`; sin tocar release.
2. Portar DTS común de Armada (`32f1bc5573`) y el runtime FastRPC (`022f5c66ff`),
   adaptado a Pocknix (sin `armada.yaml`/grupo `armada`).
3. Añadir `DMABUF_HEAPS_SYSTEM` y el manifiesto de firmware para Portal.
4. Probar primero en **Odin 3**; comprobar `remoteproc`/`/dev/fastrpc-cdsp`,
   arranque, suspensión, audio y temperaturas. Luego Portal.
5. Solo después, QNN/Vela. Mantenerlo fuera del camino crítico de la release.

## Riesgos / límites

- El release de Armada aún no incluye el runtime; el issue #989 sigue abierto.
- El firmware 00847.1 de Odin 3 debe ir con su runtime; no mezclar con 00889.
- La Portal no tiene blobs CDSP propios; usa los de Odin 3. No se ha probado en vivo.
- Los fallos HMX de Vela parecen depender de la unidad; no es un fallo universal.
- No se ha verificado el estado en vivo de Odin 3 (sin red) ni Portal (sin ruta).

## Enlaces

- https://github.com/torvalds/linux/commit/58471055a
- https://github.com/armada-os/armada/commit/32f1bc5573
- https://github.com/armada-os/armada/commit/022f5c66ff
- https://github.com/armada-os/armada/issues/989
- https://github.com/shuuri-labs/pocknix-os
- https://gitlab.com/kernel-firmware/linux-firmware/-/commit/094f6b61
- https://github.com/ROCKNIX/extra-firmware
- https://github.com/mayusi/odin3-npu-teardown/issues/1
- https://github.com/zrprod9-cmyk/vela/issues/7
- https://github.com/The412Banner/Odin3Portal-Tools

## Resultado 17/12/2026 — Portal (primera prueba real)

- Rama `cdsp-npu-armada`; paquetes en `/home/fransis/pocknix-cdsp-20261217/`.
- Instalado en Portal por fases, con snapshot 0019 (userspace+BSP 76) y 0020 (kernel 28).
- Tras reiniciar: **CDSP running** (`remoteproc2`, firmware `qcom/sm8750/ayn/odin3/cdsp.mbn`),
  `/dev/fastrpc-cdsp` root:fastrpc 0640, `cdsprpcd` activo (0 reinicios) cargando
  `libc++.so.1`/`libc++abi.so.1`; ADSP/sensores OK. Portal apagada tras la prueba.
- Falta QNN/QAIRT para inferencia HTP. Portal queda validada (CDSP/HTP equivalente al Odin 3);
  Odin 3 no será objetivo futuro, pero la configuración común sirve para ambas.
- 17/12/2026 noche: **suspensión deep PASS** en Portal (mismo boot_id, cdsp running,
  cdsprpcd activo, nodos presentes). **`fastrpc-healthcheck` PASS**: CDSP Online,
  UnsignedPD Yes, FastRPC Support Yes. Falta QNN/QAIRT para inferencia HTP real.

## Cierre 17/12/2026 — CDSP/HTP v79 operativo en Portal

> **Actualización posterior**: la rama `cdsp-npu-armada` se fusionó (fast-forward) en
> `updates-20261206` y se subió a `arcadematicas/pocknix-os` (HEAD `fff278e8`). Odin 3 no será
> objetivo futuro; Portal es la referencia validada y el hardware CDSP/HTP es equivalente.

### Estado actual (Portal)
- Kernel **7.2.15-28** con DTS CDSP `okay` + `DMABUF_HEAPS`/`DMABUF_HEAPS_SYSTEM`.
- Paquetes instalados: `fastrpc 1.0.10-1`, `pocknix-hexagon-dsp-sm8750 0.1.0-1`,
  `pocknix-bsp-sm8750 0.2.0-76`, `pocknix-firmware-sm8750 0.1.0-7`.
- `remoteproc2 = cdsp state=running` con `qcom/sm8750/ayn/odin3/cdsp.mbn`; `/dev/fastrpc-cdsp`
  `root:fastrpc 0640`; `cdsprpcd.service` activo y estable; ADSP + `hexagonrpcd-adsp-sensorspd`
  activos; audio/sensores sin regresión.
- Suspensión **deep** probada: 303 s, mismo `boot_id`, CDSP/adsp/soccp siguen `running`,
  `cdsprpcd` 0 reinicios, nodos presentes. `fastrpc-healthcheck`: **CDSP Online, UnsignedPD Yes,
  FastRPC Support Yes**; build ID `CDSP.HT.3.1-00847.1-PAKALA-1_20250416_224322`.
  ADSP sale sin shell build ID (esperado: no instalamos runtime de ADSP; sensores usan hexagonrpcd).
- Snapshot previo 0019 (userspace+BSP 76) y 0020 (kernel 28); backup kernel 26 en
  `/home/deck/rollback/cdsp-20261217/`; `/flash` con ~289 MiB libres.
- Portal apagada tras la validación.

### Cambios y artefactos (rama `pocknix-os` `cdsp-npu-armada`, subida a arcadematicas)
- Commits `591c95ea` (port DTS/fastrpc/runtime), `bd81ce68` (config/comentario y make -j),
  `fff278e8` (fastrpc a `/usr/bin`).
- Paquetes en `/home/fransis/pocknix-cdsp-20261217/` con `SHA256SUMS` y `README-TEST.txt`.
- `pocknix-hexagon-dsp-sm8750`: runtime `fastrpc_shell_unsigned_3`, `libc++.so.1`, `libc++abi.so.1`
  desde dump Android (byte-idénticos a Armada), YAML para `AYN Odin 3`/`AYN Odin 3 Portal`,
  drop-in `cdsprpcd` solo SM8750 y máscaras de adsprpcd/sdsprpcd/gdsp/cdsp1/cdsprpcd@ para no
  pisar `hexagonrpcd`/sensores.
- `fastrpc 1.0.10` con parches udev PR 372/441; `fastrpc-healthcheck` compilado en PC y copiado
  a `/home/deck/cdsp-test-20261217/` para diagnóstico.

### Pendiente / cuándo será útil
- **QNN/QAIRT** propietario (no está en repositorios públicos) y modelos compilados para
  **Hexagon V79**; sin eso solo hay FastRPC/CDSP, no inferencia HTP. El `qnn-platform-validator`
  de Holodor usó FastRPC 1.0.8 + QNN 2.42; nuestra base es FastRPC 1.0.10.
- **Vela** (FSR4/frame-gen en NPU) y otros clientes QNN podrían aprovecharlo, pero no están
  instalados y en algunas unidades Vela falla self-check HMX; no es crítico para la release.
- **Odin 3**: no será objetivo futuro; no bloquea nada. El DTS común, `fastrpc` y
  `pocknix-hexagon-dsp-sm8750` cubren ambas placas por si hiciera falta.
- **HexEn** no es portable directo: Windows ARM64 + Snapdragon X2 Elite (V81, 80 TOPS) y pesos
  DLSS 5 BYO; nuestra NPU es V79 (~4,5 TOPS) en Linux.
- Documentación de rollback: `pocknix-rollback --to 0019` (userspace+BSP 76) o `--to 0017/0016`
  para kernel 26; `/flash/KERNEL.bak` y `/home/deck/rollback/cdsp-20261217/`.
- Ruido conocido en logs: `oemconfig.so`/`mod_table.c`/`cdsprpcd.farf` en `cdsprpcd`, warning
  `cfg80211`/`iwd` tras resume, errores UFS timestamp/Bluetooth previos; no afectan a CDSP.
