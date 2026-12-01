# Serie de audio WCD939x de armada (29/11/2026) — estado en nuestro kernel

Armada publicó el 29/11 una tanda de fixes de audio para el WCD939x (el códec del Odin 3). Esto es
lo que ha entrado, lo que ya teníamos y lo que queda.

## Ya lo teníamos (aplican como "previously applied")

| Parche armada | Dónde estaba ya |
|---|---|
| `0081` volumen analógico de auriculares | `2109-...-armada.patch` (idéntico, comprobado con diff) |
| `0082` ventana del puerto class-H | dentro de nuestro stack de soundwire/class-H |
| `0084` no recorrer interrupciones sin regmap | idem |
| `0086` `qcom,ssp-period` | idem (por eso `qcom,ssp-period = <6>` del DTS **sí** lo lee el driver) |

## Añadidos el 30/11 (kernel `7.2.15-12`)

| Parche | Qué hace | Nombre en el árbol |
|---|---|---|
| `0087` | lee la versión del códec una sola vez, en el bus | `2114-ASoC-wcd939x-read-the-codec-version-once-armada.patch` |
| `0088` | descarta la primera rampa de impedancia de HPH_L (leía bajo) | `2115-ASoC-wcd939x-fix-the-first-impedance-ramp-on-HPH_L-armada.patch` |

Verificado en el fuente compilado: `wcd939x_read_version()` existe y el comentario
*"The first HPH_L ramp after this setup reads low; discard it"* está en `wcd939x.c`.
`Image` cambió (`9fbbb9bb…` frente a `e074044b…` del `-11`).

## Pendientes (conflicto de contexto, hay que fusionarlos a mano)

| Parche | Qué hace | Estado |
|---|---|---|
| `0083` | el arranque del class-H solo lo hace el primer canal (si no, fuerza valores ya puestos) | 1 de 2 hunks aplica |
| `0089` | resetear un códec sin trimear cuando el bus SoundWire corre (`BIAS_VBG_FINE_ADJ`, compander que muta señales fuertes) | 1 de 3 hunks aplica |

`0089` es el más interesante: describe justo el síntoma de "auriculares que se oyen raros hasta que
se reenchufa". Merece una fusión dedicada, no un `patch -p1` a ciegas.

## Cómo validar en la Odin (cuando esté encendida)

1. `sudo pacman -U linux-pocknix-sm8750-7.2.15-12-*.pkg.tar.xz` y reiniciar.
2. **Audio**: auriculares enchufados, música, 4 replugs; comparar con el estado actual (el zumbido
   aparecía en ~3 de cada 4 replugs).
3. **Suspensión**: 3 ciclos `rtcwake` (120 s, 600 s, 1800 s) con el mismo `boot_id`.
4. **Dock**: DP a 4K60 y audio por DP (parches 0622-0624 restaurados).
5. Si algo falla: `linux-pocknix-sm8750-7.2.15-8` sigue en `localrepo` para volver.

## Prueba en la Odin (01/12/2026) — con auriculares reales

Kernel `7.2.15-12` (con `0087` + `0088`).

### Lo bueno: el zumbido ha desaparecido

5 replugs seguidos y **ningún zumbido**. Era el objetivo de la serie y se da por resuelto.

### Lo que apareció después

1. **Caída brusca de volumen en el 2.º replug**: el driver deja `HPHL/HPHR Volume` en
   **18 de 24** (nivel conservador) y de ahí no sube. Con el volumen del sistema al máximo
   suena muy bajo.
2. **Techo real del amplificador: 21/24**. A 22 va bien, pero **23 y 24 entrecortan**: el
   class-H entra en protección con estos auriculares. No es un bug, es el límite físico.
3. **El sink `AYN Odin 3 EQ` desaparece un instante en el replug**: el filter-chain se
   recarga y PipeWire cae al sink crudo (`Built-in Audio Headphones playback`). Cosmético,
   pero explica el "otro nombre" que se ve en el selector de volumen.
4. `HPHL Impedance = 64/64` — valor sospechoso; el parche **`0089`** (pendiente de fusionar)
   va justo de un códec que queda sin trimear y da lecturas raras.

### Arreglo del volumen

`/usr/bin/pocknix-hph-level` + `pocknix-hph-level.service` (usuario), en
**`pocknix-bsp-sm8750 0.2.0-67`**: mientras el jack está conectado, mantiene
`HPHL/HPHR Volume` en `CALVOS_HPH_VOLUME` (**21** por defecto). Sondea cada 2 s y corrige
si el driver lo baja.

**Pendiente**: instalar el `0.2.0-67` en la Odin (construido, sin desplegar) y repetir los
replugs para confirmar que el volumen se mantiene y no hay cortes.

## Prueba del 02/12/2026 — el códec sin trimear era la causa (0089)

Con el kernel `7.2.15-12` (0087+0088, sin 0089) el síntoma empeoró: a volumen alto se
entrecortaba y a veces se caía un canal o los dos, todo el rato. Leído el código por debugfs
(`/sys/kernel/debug/regmap/sdw:3:0:0217:010e:00:3-wcd939x_csr/registers`):

| Registro | Valor leído | Valor correcto |
|---|---|---|
| `BIAS_VBG_FINE_ADJ` (0x3029) | **0x55** | 0xa5 |
| `INTR_MASK_2` (0x346d) | **0x0e** | 0x3e |

Es exactamente el caso de **`0089`**: sin los trims del power-on, el compander del HPH muta las
señales fuertes. Se fusionó tal cual como
`2605-ASoC-wcd939x-reset-an-untrimmed-codec-once-the-SoundWire-bus-runs.patch` (`patch -p1` limpio,
el árbol ya tenía 0087/0088) y se instaló el kernel **`7.2.15-13`** con `pkgrel=13`.

Resultado en la Odin: **volumen a tope limpio, sin cortes de canal, y varios replugs seguidos OK.**
La nota de debugfs puede seguir leyendo `0x55` porque el registro no es volátil y el regmap
devuelve la caché; lo que manda es la escucha.

### La ganancia de PA no sirve como volumen

Con el compander activo (perfil de auriculares), poner `HPHL/HPHR Volume` de 21 a 0 **no cambia
nada** (probado). El único control útil es el volumen digital del RX macro:

- `RX_RX0/RX_RX1 Digital Volume`, rango 0..124, dB −84..+40, **84 = 0 dB** (el valor del BootSequence).
- Por eso el slider del sink físico (PipeWire) hoy es software: `PlaybackMixerElem "HP Digital"` no
  existe en el remap (solo se define `HP Volume` → HPHL/HPHR, que no manda).

### Pendiente para la próxima sesión

1. En `AYN-Odin3.conf` (y Portal/dock) añadir al remap
   `"name='HP Digital Playback Volume'"` → `RX_RX0/RX_RX1 Digital Volume` (como armada PR #834).
2. Capar esos dos controles a **84 (0 dB)** en `sound/soc/qcom/sc8280xp.c` para
   `ayn,odin3`/`ayn,odin3portal` con `snd_soc_limit_volume()`. Sin el cap, 100 % del slider =
   +40 dB. Después: kernel **-14** y BSP **-68**.
3. Repetir replugs y comprobar que el slider mueve el control digital y que el máximo sigue limpio.
