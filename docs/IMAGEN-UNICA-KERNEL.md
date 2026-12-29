# Estudio: una imagen y un kernel para todos los dispositivos

**Fecha**: 29/12/2026 · **Estado**: propuesta (sin cambios de código asociados todavía)

Pregunta de Fransis: *"estudiar la posibilidad de unificar los dispositivos en una única imagen y kernel"*.
Este documento mide qué tenemos, qué hace Armada y qué costaría hacerlo en Pocknix.

---

## 0. Resumen

- **Hoy ya hay una imagen por SoC** (no por placa): `devices/{sm8250,sm8550,sm8750}`; dentro de cada
  SoC la placa se elige en tiempo de arranque (`/usr/lib/pocknix/boards/<board>.conf` por
  `/proc/device-tree/model`). Lo que NO está unificado es el **SoC**.
- **Armada** sí tiene una imagen y **un solo kernel** para todos los SoC (uno de sus grandes
  atractivos): una pila de parches, un `.config` (defconfig + fragmento), todos los `.dtb` en
  `/usr/lib/modules/<kver>/dtb/qcom/`, EFI `dtbloader` para elegir dtb y `device-env` para el
  perfil de placa en runtime.
- **En Pocknix el arranque qcom-abl ya admite varios dtbs en un solo `KERNEL`** (se concatenan al
  boot image y el ABL elige por `qcom,msm-id`/`board-id`; sm8550 ya lo hace con 12 placas y
  sm8750 con 3). Por eso el bloqueo no es el arranque sino **unificar la pila de parches del
  kernel**, que hoy diverge por SoC (73 / 99 / 234 parches en 7.2.x; 222 en la rama `kernel-next`
  7.3.11).

Veredicto: **viable**, por fases y empezando por SM8750+SM8550 (los dos qcom-abl, mucho en común).
La parte barata (modelo `device-env` de Armada + perfil de placa) se puede hacer ya; la cara es
fusionar kernels (semanas de trabajo y validación).

---

## 1. Lo que tenemos hoy (medido en `pocknix-os` / `pocknix-os-next`)

| SoC | perfil de imagen | kernel | parches (rama actual) | dtbs que compila | arranque |
|---|---|---|---|---|---|
| SM8250 | familia SM8250: RP5, Flip2, Thor Lite, Mini, Pocket Max… (8 .dts) | 7.2 | 73 | 8 | `arm-efi`: GRUB (`devicetree /boot/grub/<board>.dtb`) |
| SM8550 | familia SM8550: Odin 2/Mini/Portal, RP6, Thor, AYNEO… (12+ .dts) | 7.2 | 99 | 12+ | `qcom-abl`: boot image con **todos** los dtbs; el ABL elige por board-id |
| SM8750 | familia SM8750: Odin 3, Odin 3 Portal, KONKR Pocket FIT Elite (3 .dts) | 7.2.15 (`odin3-sm8750`) / **7.3.11-2** (`kernel-next`, en la Portal) | 234 / 222 | 3 | `qcom-abl`: boot image con los 3 dtbs |

Piezas que ya encajan con el modelo de Armada:

- `devices/<soc>/profile.conf` ya dice literalmente *"One image per SoC, runtime board selection
  within it"* (sm8250, sm8550, sm8750). Un perfil de build por SoC: labels, cmdline, BSP.
- `pocknix-bsp-sm8750` trae `boards/odin3.conf` + `boards/odin3portal.conf` y un `device.conf`
  que las carga según `/proc/device-tree/model` — es el germen del `device-env` de Armada.
- `build-kernel.sh` (`stage_dtbs` + concatenación al boot image) admite N dtbs por SoC sin
  cambios; sm8550 ya lo usa con todos sus boards.
- Los paquetes `shared` (Steam, gamescope, mesa, DE) ya son comunes a todos los SoC; lo único
  por SoC son `linux-pocknix-<soc>`, `pocknix-firmware-<soc>` y `pocknix-bsp-<soc>`.

Lo que diverge:

- **Versión de kernel** por SoC (7.2 / 7.2 / 7.3.11).
- **Pila de parches** por SoC: `kernel/<soc>/patches/{05-speedup,10-mainline,20-<soc>,25-armada-sleep,
  26-audio,30-version,35-nextfix,36-kettle,40-armada-upstream,90-disabled}`. En la rama
  `kernel-next` (7.3.11) hay 222 parches; en sm8550/sm8250 los suyos no se han rebasado a 7.3.
- **Config**: `kernel/<soc>/config/linux.aarch64.conf` distinto por SoC (defconfig + fragment
  sería el modelo unificado).

---

## 2. Lo que hace Armada (medido en `~/armada-os`, HEAD `681b46a`)

- **Un kernel** (`packages/kernel`, `BASE.env VERSION=7.4` en HEAD; la imagen del 09/11 llevaba
  7.2.6): fuente kernel.org + **una pila de 321 parches** para todos los SoC (los parches
  sensibles a SoC van con gate; p.ej. `0509 pmic_glink_altmode: defer for late mux only on
  SM8750`), config = `arm64 defconfig` + `config/armada-kernel.config.overrides`.
- **Instala todos los dtbs** en `/usr/lib/modules/<kver>/dtb/qcom/` (29 en la imagen 7.2.6:
  `cq8725s-ayn-odin3.dtb`, `cq8725s-ayn-odin3portal.dtb`, `sm8750-konkr-pf-elite.dtb` y los de
  SM8250/SM8550/SM8650/Eliza…). El repo tiene 59 ficheros `.dts`.
- **`dtbloader`** (`dtbloaderaa64.efi` en `/usr/lib/dtbloader`, copiado a la ESP como driver
  EFI `EFI/systemd/drivers/`): *"picks the devicetree for the running device and installs it in
  the UEFI configuration table"* — plataformas cuyo firmware no trae dtb. Es sustituto de
  nuestro "todos los dtbs concatenados al boot image".
- **`device-env`** (`/usr/libexec/armada/device-env`): lee `model` de
  `/sys/firmware/devicetree/base/model`, lo mapea a un perfil
  `/usr/lib/armada/devices/<perfil>.conf` (31 perfiles; `ayn-odin-3.conf`: orientación `right`,
  650 nits HDR; `ayn-odin-3-portal.conf`: `left`, 750 nits, gamma, backlight 0.01/0.84), aplica
  `defaults.conf`, deriva por `ARMADA_SOC_CLASS` la topología de cores/IRQ, el modo de
  suspensión según `/sys/power/mem_sleep` y **tags de features** (gyro si hay datos SSC para ese
  id, npu si el model está en `hexagon-dsp/conf.d/armada.yaml`, rgb si hay perfiles…), y exporta
  ~35 variables `ARMADA_*` que consumen gamescope, brillo, etc.
- **Datos por dispositivo** dentro de la misma imagen: `/usr/share/armada/ssc/<device-id>`, UCM
  por carpeta (`AYN/Odin3`, `AYN/Odin3Portal`), InputPlumber device yaml por `compatible`,
  perfiles RGB, etc.

---

## 3. Qué haría falta en Pocknix para "un kernel + una imagen"

### 3.1. Kernel único (la parte cara)

Dos variantes:

- **A. Kernel.org multiplataforma + una pila (modelo Armada).** Un solo `linux-7.3.11` (o 7.4),
  un solo `.config` (defconfig + fragmento), una pila de parches con gates por SoC, todos los
  dtbs de los 3 SoC. Ventajas: una versión que subir/bisectar, un paquete, una imagen que lo
  lleva; los parches genéricos ya se benefician los 3. Coste: fusionar y rebasar las tres pilas
  (73 + 99 + 234, con solapamientos y conflictos en drivers comunes: `pmic_glink_altmode`,
  soundwire, dpu, ath12k, UFS…) y validar en las 3 familias. Trabajo de **semanas**, no de un
  día; las placas de SM8250/SM8550 hacen de test de regresión.
- **B. Mantener kernels por SoC** (estado actual): en una imagen "única" viajarían 3 paquetes de
  kernel+módulos (≈3×45 MB Image + módulos + firmware de cada SoC). Es posible (los paquetes
  pueden convivir si las versiones no chocan: `linux-pocknix-sm8750`, …) pero el bootloader
  tiene que arrancar el `KERNEL` correcto del SoC: el ABL de cada SoC ya busca SOLO sus dtbs en
  la sección de dtbs concatenados (por `msm-id`), así que un `KERNEL` que concatenara los dtbs de
  los 3 SoC y llevara el `Image` de uno solo NO vale: habría que ir a un `Image` común (variante
  A) o a un menú/multi-boot por SoC (feo).

Conclusión: si se quiere de verdad **un kernel**, es la variante A. Si solo se quiere una
imagen que sirva para todas las placas *de un mismo SoC*, ya existe (familias por SoC).

### 3.2. Imagen única (rootfs)

- El rootfs ya es casi común: lo único por SoC son `linux-pocknix-<soc>`,
  `pocknix-firmware-<soc>` y `pocknix-bsp-<soc>`. Con kernel único (A) se podría empaquetar
  `linux-pocknix-qcom` + `pocknix-firmware-{sm8250,sm8550,sm8750}` + BSPs coexistentes
  (servicios con `ConditionPathExists`/`ConditionPathMatch` sobre `/proc/device-tree/compatible`)
  y un único `device-env` que cargue el perfil de placa.
- **Arranque**:
  - `qcom-abl` (SM8550/SM8750): ya resuelto — el boot image lleva los dtbs de todas las placas y
    el ABL elige por `board-id`/`msm-id` (lo hace sm8550 con 12 placas). Con kernel único, el
    `KERNEL` llevaría los dtbs de los 3 SoC.
  - `arm-efi`/GRUB (SM8250): aquí el dtb es una línea `devicetree /boot/grub/<board>.dtb` del
    `grub.cfg`. Para una imagen única habría que seleccionar dtb en arranque (¿`dtbloader` EFI?
    ¿variables/`smbios` en GRUB? ¿una entrada de menú por placa?) — es el punto que más diseño
    necesita si SM8250 entra en la imagen única.
- **Tamaño**: añadir firmwares de los 3 SoC (~varios cientos de MB) y un kernel único con todos
  los módulos (más o menos el mismo tamaño que hoy sm8750 + filtros de MACH/QCOM extra). No es
  problema en una imagen de varios GB.
- **Radio de un fallo**: hoy los paquetes shared ya afectan a todos los SoC; con kernel único el
  radio de un parche de driver crece (un cambio de DPU puede tumbar el Panel del Odin 2). Se
  mitiga con gates por SoC y validación por familia antes de publicar.

---

## 4. Plan por fases (propuesta)

- **Fase 0 (hecho)**: familia por SoC con selección de placa en runtime; 3 dtbs en el kernel
  sm8750; 12 en sm8550; 8 en sm8250.
- **Fase 1 (barata, 1–2 días)**: *modelo `device-env`*. Un
  `/usr/libexec/pocknix/device-env` que lea `model` → `/usr/lib/pocknix/boards/<board>.conf` +
  `defaults.conf` y exporte variables (orientación de panel, HDR nits, gamma/min/max de
  backlight, topología de cores, modo de suspensión, tags). Migrar consumidores de valores por
  placa a esas variables (hoy los `boards/*.conf` solo informan; Armada los usa para calibrar
  gamescope/backlight). Con esto ya se ganaría lo que más se nota (curva de brillo, orientación,
  HDR por placa) sin tocar el kernel.
- **Fase 2 (la cara, 1–2 semanas por SoC)**: *kernel único*. Partir de `kernel-next` (7.3.11),
  portar los dts de sm8550 y sm8250 y sus parches con gates por SoC; config = defconfig +
  fragmento; `make dtbs` filtrado. Empezar por **SM8550** (mismo arranque qcom-abl, drivers muy
  parecidos: WCD939x, ICNA, GPU a8xx) y después **SM8250**. Mantener la rama actual como
  rollback.
- **Fase 3**: empaquetado único (`linux-pocknix-qcom`) con todos los dtbs; decidir arranque
  SM8250 (dtbloader vs grub por placa); BSP por SoC coexistentes; `device-env` instalado en un
  paquete común.
- **Fase 4**: imagen única (un solo rootfs), pruebas por familia (lista de comprobación de
  arranque/panel/audio/WiFi/suspensión por placa) y publicación.

---

## 5. Riesgos y recomendación

- La parte que de verdad cuesta es unificar la pila de parches (divergencia 73/99/222 parches y
  drivers compartidos). Sin placas SM8250/SM8550 a mano para validar, tocar eso solo es arriesgado.
- Recomendación: hacer **ya la Fase 1** (device-env/perfil de placa, no toca kernel y sirve tal
  cual para las familias actuales), y decidir la Fase 2 solo si hay acceso a una placa SM8550
  (Odín 2/RP6) para validar. Mientras tanto, "una imagen por SoC con selección de placa en
  arranque" ya es el modelo Armada aplicado a cada SoC, y para el usuario final el resultado es
  el mismo: una imagen sirve para todas las placas de ese SoC.
- Si se hiciera solo SM8750+SM8550 (los qcom-abl), el trabajo es menor y deja a SM8250 fuera
  como imagen aparte (su arranque es GRUB).

---

## 6. Fuentes

- `pocknix-os`: `devices/{sm8250,sm8550,sm8750}/profile.conf`, `kernel/*/kernel.conf`,
  `scripts/build-kernel.sh` (`stage_dtbs`, concatenación de dtbs al boot image).
- `pocknix-os-next` (rama `kernel-next`): kernel 7.3.11-2, 222 parches, 3 dtbs.
- `pocknix-odin3-support`: `packages/pocknix-bsp-sm8750/{device.conf,boards/*.conf}`.
- Armada (`~/armada-os`, HEAD `681b46a`): `packages/kernel/{BASE.env,build.sh,scripts/build-kernel.sh}`,
  `packages/dtbloader/dtbloader.spec`, `system_files/usr/libexec/armada/device-env`,
  `system_files/usr/lib/armada/devices/*.conf`, `packages/armada-ssc/`.
- Imagen Armada 20261109: 29 dtbs en `usr/lib/modules/7.2.6/dtb/qcom/`, `dtbloaderaa64.efi`.
