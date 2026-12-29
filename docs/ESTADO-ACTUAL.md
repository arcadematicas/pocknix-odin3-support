# Estado actual del proyecto — 29/12/2026

Instantánea pública del estado de **CalvOS** (repo `pocknix-odin3-support` + fork
`arcadematicas/pocknix-os`). El detalle cronológico vive en [`../CHANGELOG.md`](../CHANGELOG.md)
y en la memoria interna (`docs/MEMORY/`).

## Dispositivos

CalvOS ya **no es solo para la AYN Odin 3**: el árbol cubre la **familia SM8750** con una sola
imagen y un solo kernel, y la placa se elige al arrancar (`/usr/lib/pocknix/boards/<board>.conf`
según `/proc/device-tree/model`):

| Placa | SoC | Estado |
|---|---|---|
| AYN Odin 3 | SM8750 | ✅ soportada (misma imagen/kernel) |
| AYN Odin 3 Portal | SM8750 | ✅ **validada** (consola de pruebas actual) |
| KONKR Pocket FIT Elite | SM8750 | ✅ misma imagen/kernel (placa en árbol) |

Y en el fork `pocknix-os` conviven además las familias **SM8250** (Retroid Pocket 5, Flip 2,
Mini/Mini V2, Thor Lite, MANGMI Pocket Max) y **SM8550** (Odin 2 / Mini / Portal, Retroid
Pocket 6, AYN Thor, Retroid Pocket Nova, AYANEO Pocket…), cada una con su imagen (una por SoC,
selección de placa en arranque).

## Versiones clave (Portal, 29/12/2026)

| Componente | Versión |
|---|---|
| Kernel | **`linux-pocknix-sm8750 7.3.11-3`** (rama `kernel-next`; la estable `odin3-sm8750` sigue en **7.2.15**) |
| BSP SM8750 | **`pocknix-bsp-sm8750 0.2.0-82`** (de `kernel-next`: cmdline `s2idle`, drop-in SSC) |
| InputPlumber | **`0.86.0-2`** (desde fuente, parches SSC de Armada) |
| Steam / Decky | `pocknix-steam 0.1.0-87` · `pocknix-decky 0.1.0-94` (Panel de Control 0.119.1) |
| Mesa / Turnip | 26.3.2 + Turnip propia + Turnip de Valve per‑game |
| `mem_sleep` | `[s2idle] deep` (`mem_sleep_default=s2idle`) |

## Novedades de este bloque (29/12/2026)

- **Giroscopio y acelerómetro (Qualcomm SSC)**: pila completa `pd-mapper` + `hexagonrpcd` +
  `libssc` + **InputPlumber con los parches SSC de Armada** (PR upstream #590 rebasado a
  0.86: driver SSC/FastRPC, autocalibración, enablement, suspensión, mount correction) y
  drop-in `inputplumber.service.d/10-fastrpc.conf` (`INPUTPLUMBER_FASTRPC=1`) en el BSP.
  El CompositeDevice expone `Gyroscope:Center` y `Accelerometer:Center`; Steam lo adopta como
  **Steam Deck Controller** (target `deck`). Log: `SSC sensors opened`, `Gyro bias learned`.
- **Kernel 7.3.11-3** (rama `kernel-next`): comparados los 321 parches de Armada con los 222
  nuestros y **portados 9** relevantes para SM8750 (DPU MERGE_3D command mode, flip event tras
  vblank, −EINVAL sin SSPP, typec mux array init, brightness-levels helper + icna35xx
  backlight lineal, icna35xx frame-length serializado, iris SM8750 core on, q6asm-dai
  periods). Ver [`ARMADA-KERNEL-PARIDAD-20261229.md`](ARMADA-KERNEL-PARIDAD-20261229.md).
- **Validado en la Portal**: arranque, panel DSI, backlight, audio `SM8750-AYN-Portal`,
  Steam, giro SSC, **s2idle** con despertar por botón y por alarma RTC (+25 s, mismo
  boot_id, `success=1 fail=0`).
- **Estudio de imagen y kernel únicos** para todos los dispositivos:
  [`IMAGEN-UNICA-KERNEL.md`](IMAGEN-UNICA-KERNEL.md) (modelo Armada, fases, costes y riesgos).

## Pendientes

- Probar el **giro en Steam** (layout del mando → Giroscopio) y añadir el toggle/orientación
  en el Panel de Control y la `INPUTPLUMBER_SSC_MOUNT_CORRECTION` por placa.
- **Micrófono del Odin 3 (no Portal)**: sin parche aplicable (Armada usa `wcd938x`, nosotros
  `wcd939x`); el micrófono de la Portal funciona.
- **Resto de la lista de Armada**: límite de carga en Steam (SM8750), modo de bajo consumo en
  descargas, standby SM8750 −40 %.
- **Refresco 60/120 Hz en caliente** + curva de brillo (la parte de kernel icna35xx está
  portada; falta validarla y la parte de UI).
- **CDSP/NPU**, FEX thunks, Remote Play de baja latencia, Lepton/Android y Turnip seleccionable.
- **Imagen/kernel único**: Fase 1 (`device-env` tipo Armada) y Fase 2 (fusionar pilas
  SM8750+SM8550).
- Publicar en R2 / pushear lo pendiente: `kernel-next` (`e8617a2b`, `10901e20`), `inputplumber
  0.86.0-2`, `pocknix-bsp-sm8750 0.2.0-82`.

## Cuidado con el BSP

El BSP de la rama `odin3-sm8750` (7.2.15) lleva `mem_sleep_default=deep` y `zz-wifi`; el de
`kernel-next` lleva `s2idle` y `zzz-sensors-settle`. En la Portal (kernel-next) hay que instalar
el BSP construido en `pocknix-os-next`, y tras cambiar el cmdline ejecutar
`/usr/lib/pocknix/pocknix-bls-deploy` para regenerar `/flash/loader/entries/pocknix.conf`.
