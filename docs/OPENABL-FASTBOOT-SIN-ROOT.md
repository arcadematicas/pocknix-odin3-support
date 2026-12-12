# OpenABL en una consola nueva, desde fastboot (sin root en Android)

Última versión comprobada: **OpenABL 1.3** (8/12/2026). Este documento cubre la
instalación desde un PC y la actualización desde Linux; no hay que confundir las dos.

Cuándo se usa la vía fastboot: la consola viene con **Android de serie** (sin CalvOS, sin
Linux instalado) y **sin root**, así que los scripts del kit (`backup_abl.sh`,
`flash_abl.sh`) no pueden hacer `dd` a `abl_a`/`abl_b`. También vale si el sistema Linux
está roto y no arranca.

Es la vía que se usó el **22/11/2026** en la Odin reparada y la que se usó para estrenar
la **Odin 3 Portal**.

## Por qué no vale la vía normal

`pocknix-update-abl` (ver [`guias/ARRANQUE-OPENABL.md`](guias/ARRANQUE-OPENABL.md)) se
ejecuta **desde Linux ya instalado**: respalda los dos slots con `dd` en `/flash/openabl/`,
copia los `.img` a una SD/USB si hay, escribe los dos slots y verifica cada uno. En una
consola recién salida de fábrica no hay Linux que ejecutar.

La alternativa **no necesita root** y además es **más segura para estrenar**: el `abl` es
A/B, así que se escribe **solo el slot inactivo** y se cambia el activo. El ABL de serie se
queda intacto en el otro slot y la vuelta atrás es un cambio de slot, sin `dd` de rescate.

## Antes de tocar nada

| Comprobación | Comando / valor |
|---|---|
| Bootloader **desbloqueado** | `fastboot getvar unlocked` → `unlocked: yes`. Si dice `no`, hay que desbloquear (borra datos) antes de seguir. |
| Batería | > 50 % y cable enchufado |
| Cable | **corto, de datos**, a un puerto directo de la placa (no hub, no frontal) |
| ELF correcto (1.3) | `abl_signed-SM8750.elf`, **532.480 B**, sha256 `e09011ca498bbfb36fa88dca8421d18eb1b6a9f50c2af535c9c08749b373b4c4` |
| Herramientas | `android-tools` (`adb`, `fastboot`) |

En un PC de escritorio, si `fastboot` solo funciona como root, se arregla con una regla udev:

```bash
echo 'SUBSYSTEM=="usb", ATTR{idVendor}=="18d1", MODE="0666"' | sudo tee /etc/udev/rules.d/51-android.rules
sudo udevadm control --reload-rules && sudo udevadm trigger
# desenchufar y reenchufar
```

Dónde está el ELF: dentro del paquete `pocknix-bootloader-sm8750`, en
`/usr/share/pocknix/bootloader/openabl/abl_signed-SM8750.elf`. En el centro también se puede
sacar del `.pkg.tar.zst` compilado sin tocar la consola.

## Instalador para usuarios

Todo lo de abajo está automatizado en [`../tools/openabl-flash/`](../tools/openabl-flash/README.md):
`flash-openabl.sh` (Linux) y `flash-openabl.cmd` (Windows, doble clic). Descarga **OpenABL
1.3**, verifica el sha256, se niega a tocar el slot activo, pide escribir `FLASH` y no
reinicia la consola.

**Aviso para una consola que ya arranca OpenABL:** este instalador escribe el slot
**inactivo** y lo activa. En nuestra Portal eso significaría sobrescribir `abl_b`, que hoy
es el ABL de serie. No lo uses para "actualizar" sin decidir antes si quieres conservar ese
fallback; para eso está la sección de actualización.

## Receta

1. **Entrar en el fastboot de verdad** (el del ABL, no `fastbootd`):
   apagar del todo → mantener **Volumen −** → enchufar el cable → soltar cuando salga la
   pantalla de fastboot. Si no entra: **Power + Volumen −**.
   > `fastbootd` (el de recovery) **no** sirve para `abl`: solo ve particiones lógicas.
   > Sirve como puente: `fastboot reboot bootloader`.
2. **Ver el slot activo** (y no obsesionarse si falla, ver trampas):
   ```bash
   fastboot getvar current-slot      # p. ej. current-slot: a
   ```
3. **Flashear el slot INACTIVO** con el ELF de OpenABL 1.3 (si el activo es `a`, va a `b`):
   ```bash
   fastboot flash abl_b /ruta/abl_signed-SM8750.elf
   # esperado: Sending 'abl_b' (520 KB) OKAY / Writing 'abl_b' OKAY / Finished
   ```
4. **Activar ese slot**:
   ```bash
   fastboot --set-active=b
   ```
5. **Arrancar con Volumen −** → menú de OpenABL → *Device model* (p. ej. **AYN Odin 3** o
   **AYN Odin 3 Portal**) → *Boot mode: Linux* → *Boot source* (Internal o SD) → *Start*.
   La primera vez hay que elegir modelo: si no, la pantalla se queda negra.

### Vuelta atrás

| Situación | Cómo |
|---|---|
| Algo no convence y el otro slot tiene el ABL de serie | `fastboot --set-active=a` (desde fastboot), o en el menú de OpenABL *Boot other slot* |
| Quieres volver al bootloader original del todo | El slot con el ABL de serie sigue intacto: actívalo y, si quieres, reescribe el otro con `fastboot flash` |

No hace falta backup previo con `dd` **si no se toca el slot activo**: esa es toda la gracia
de escribir en el inactivo.

### Después: `--status` dirá `mixed` (y es lo correcto)

Con OpenABL ya arrancando, `sudo pocknix-update-abl --status` devolverá `state=mixed` porque los
dos slots **no** son iguales: uno es OpenABL y el otro sigue siendo el ABL de serie.
`running_openabl` dirá `1.3`. No es un error y no hay que "arreglarlo" mientras queramos
conservar el fallback.

## Actualizar OpenABL desde Linux (1.3)

OpenABL 1.3 añade **`openabl-update`**, que instala una nueva imagen sin fastboot: copia el
ELF y su `.sha256` a `\openabl\update\` en la ESP, y en el siguiente arranque OpenABL los
valida y escribe **los dos slots**. El progreso sale en pantalla; si falla, deja el motivo y
borra los ficheros para que se puedan volver a copiar. No actualiza en arranque de recovery
ni en el cargador, y exige batería suficiente (30 %, o 15 % si está enchufado).

```bash
# si el árbol fuente de OpenABL está disponible/en el PATH:
openabl-update /ruta/abl_signed-SM8750.elf
openabl-update --status
```

`openabl-update` **no viene instalado por el paquete `pocknix-bootloader-sm8750`**: es una
herramienta del árbol fuente de OpenABL. Si no la tienes, la vía integrada sigue siendo
`pocknix-update-abl`.

Ambas herramientas escriben **los dos slots**:

```bash
sudo pocknix-update-abl        # respalda ambos en /flash/openabl/, escribe y verifica
```

Copia después `/flash/openabl/abl_a.img` y `abl_b.img` fuera de la consola: son la única
vuelta atrás al bootloader de serie. Detalle y diagnóstico en este mismo documento.

## Cuándo escribir los dos slots (política actual)

| Caso | Qué hacer |
|---|---|
| Consola nueva, Android de serie, sin Linux | Instalador del PC: escribe **solo el slot inactivo** y lo activa. El de serie queda intacto. |
| Portal actual: `abl_a` = OpenABL 1.3, `abl_b` = stock | **No ejecutar** `pocknix-update-abl` ni `openabl-update` mientras queramos conservar el fallback. `state=mixed` es intencional. |
| El slot activo cambia solo y arranca Android | XBL no cae al otro slot: volver a activar el slot con OpenABL (`fastboot --set-active=a`, o *Boot other slot*). No hace falta reescribir los dos. |
| Decidimos retirar el fallback de serie | Sacar copia de `abl_a.img`/`abl_b.img` fuera de la consola y entonces sí: `pocknix-update-abl` (o `openabl-update`). Queda `state=uptodate` y los dos slots en 1.3. |

El motivo de no escribir ambos por defecto es tener una vuelta atrás real: si el slot de
OpenABL se corrompe, el de serie sigue ahí. La contrapartida es que un OTA de Android puede
cambiar el slot activo y hacer que arranque Android; se corrige activando de nuevo el slot
bueno, no reflasheando.

## Historial: por qué un día volvió a arrancar Android (26/11/2026)

**Síntoma**: tras días arrancando Linux, la consola empezó a arrancar Android y parecía que
"había desaparecido OpenABL".

**Lo que NO pasó**: la partición no se borró. `sudo pocknix-update-abl --status` seguía
viendo `current_b = 0dba7b9` (OpenABL 1.2). Lo que cambió fue el **slot activo**:
`fastboot getvar current-slot` daba `a` y `slot-successful:b` daba `no`.

**Lo que sí pasó**: XBL arranca el ABL del **slot activo** y, como dice el README de
OpenABL, *"XBL starts the ABL in the active slot and never falls back to the other slot"*.
Así que algo cambió el slot activo, no fue un fallback. El candidato natural es el
`update_engine` de Android preparando un OTA sobre el slot inactivo.

En aquel momento la solución que se probó fue escribir los dos slots. Hoy, con la Portal
ya en 1.3 y Android funcionando, la política es la de la tabla de arriba: conservar el
slot de serie y corregir el slot activo si hace falta.

## Historial: lo que pasó el 22/11/2026

- La Odin reparada estaba en **Android de serie**, con depuración USB, pero **sin `su`** → el
  kit no podía escribir. Se intentó por `adb` y no había root.
- El **USB del sobremesa** iba fatal: `device descriptor read/64, error -110`, `error -71`,
  re-enumeraciones y `adb`/`fastboot` que veían el dispositivo pero no le hablaban. Con **otro
  cable** y en el **portátil** (con regla udev) funcionó a la primera.
- 21:44 — primer intento con el ELF de **ROCKNIX** al slot `b`: se colgó (era el enlace USB).
- 21:48 — `fastboot flash abl_b` con **OpenABL 1.2** → **OKAY** (520 KB escritos).
- 21:48 — `fastboot --set-active=b` → **OKAY**.
- ABL de serie **intacto en `a`** hasta hoy: de ahí que esta consola arranque del slot `b`.

## Trampas (todas vividas)

1. **`fastboot getvar all` se cuelga** en este equipo mientras `flash` sí funciona. No pongas
   el flash detrás de un `getvar`: si `fastboot devices` lo lista, intenta el flash directo.
2. **`adb` no es fastboot.** Si `adb shell` no contesta, mira la interfaz USB: `iInterface …
   ADB Interface` (clase 255/protocolo 1) es Android; fastboot es protocolo 3.
3. **Errores `-110` / `-71`** = cable o puerto, no software. Cable corto de datos y puerto
   directo; si el sobremesa falla, prueba el portátil.
4. **Desbloqueo**: sin `unlocked: yes` el flash falla (y no pasa nada). No es un fallo raro:
   es el estado de fábrica.
5. **Primer arranque sin modelo elegido** = pantalla negra. No está roto.
6. Si después instalas Linux en la flash interna, el instalador **debe escribir el payload
   BLS** (`/Image`, `/dtbs`, `/loader/entries/*.conf`); sin él OpenABL no tiene qué arrancar.
   Ya lo hace `pocknix-install-internal` desde el 22/11.
7. **`openabl-update` no está en la imagen por defecto.** Si no aparece, no es un fallo del
   ABL: usa `pocknix-update-abl` o copia la herramienta del árbol fuente.

## Para la Portal (checklist del día)

- [ ] `fastboot getvar unlocked` → `yes` (si no, desbloquear antes de nada).
- [ ] Comprobar el ELF de 1.3: 532.480 B y sha256 `e09011ca…b4c4`.
- [ ] `fastboot flash abl_b` (slot inactivo) y `fastboot --set-active=b`.
- [ ] Volumen − → *Device model = AYN Odin 3 Portal* → *Start* (aquí se ve si el panel
      `vtdr6130,o3p` enciende).
- [ ] Anotar el sha256 del ELF y el slot usado en el vídeo/registro del día.
- [ ] Copiar el ELF y, cuando haya Linux, una copia del slot de serie al PC.
