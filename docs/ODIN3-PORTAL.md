# AYN Odin 3 Portal — soporte en CalvOS (preparado 11/11/2026)

La Portal es **SM8750** como la Odin 3, pero cambia el **panel** (`vtdr6130,o3p` frente a
`chipone,icna3520`), el **firmware del ADSP** (ruta propia `ayn/odin3portal/`) y el perfil de
audio/mando. La idea es que **la misma imagen** arranque en las dos consolas: el board se elige
por el modelo del device-tree.

Referencia: **ArmadaOS**, commit `b031deef99a095104ef234c5a0705850152dffe1`
(PRs #857 "Device: AYN Odin 3 Portal", #862 "polish", #873 "DT fixes"). ROCKNIX no tiene
soporte de la Portal (solo la Odin 2 Portal en SM8550).

## Qué se añade

| Pieza | Dónde |
|---|---|
| DTS `cq8725s-ayn-odin3portal.dts` | `kernel/dts/` (BSD-3-Clause, autores originales) |
| Panel `vtdr6130,o3p` + calibración de frame length | `kernel/patches/20-sm8750/2160,2161` (**activos** desde 25/11/2026; el driver COG lo traen los parches de ROCKNIX `2157`–`2159`) |
| Board `odin3portal.conf` + dispatch por modelo | `packages/pocknix-bsp-sm8750/boards/`, `device.conf` |
| UCM `AYN/Odin3Portal` (HiFi = el de Odin 3) | BSP → `/usr/share/alsa/ucm2/` |
| InputPlumber `50-ayn_odin3portal.yaml` | BSP → `/usr/share/inputplumber/devices/` |
| Firmware `ayn/odin3portal/{adsp,adsp_dtb,aw883xx_acf,soccp}` | `devices/sm8750/firmware/` + `pocknix-firmware-sm8750/paths` |

## Cómo se cambia de una a otra

No hay rama ni imagen distinta. Al arrancar:

1. **Volume −** con la consola apagada → menú de OpenABL.
2. **Device model** → `AYN Odin 3 Portal` (sale del `.dtb`, no de una lista fija).
3. **Start**.

El kernel arranca con ese DT y `device.conf` enciende el board `odin3portal.conf`
(modelo de DT `"AYN Odin 3 Portal"`). Si el modelo no está en la lista, cae en los valores de
Odin 3 y lo registra en el log — no se queda en negro por eso.

## Qué queda por validar cuando llegue la unidad

Sin hardware no se puede comprobar nada de esto; el bring-up es a ciegas:

- **Panel**: init del `vtdr6130,o3p`, orientación (el DTS pide `rotation = 270`) y que no
  salga en negro. El driver COG ya lleva el `o3p` (parche `2160`) y `frame_len_120/60`
  existe para calibrar (`2161`); ojo: el **ABL** tiene que arrancar con *Device model =
  AYN Odin 3 Portal* o no habrá árbol de dispositivo para ese panel.
- **Instalación del bootloader**: la Portal llega con Android de serie y **sin root**, así que
  no vale el kit por `adb`: se usa **fastboot al slot inactivo** (`fastboot flash abl_b` +
  `--set-active=b`), como en la Odin reparada el 22/11. Antes, `fastboot getvar unlocked` debe
  decir `yes`. Receta y trampas: [`OPENABL-FASTBOOT-SIN-ROOT.md`](OPENABL-FASTBOOT-SIN-ROOT.md).
  Instalador para el PC (Linux/Windows): [`tools/openabl-flash/`](../tools/openabl-flash/README.md).
- **Brillo**: curva y máximo (`ARMADA_BACKLIGHT_MAX` de Armada es específico de su stack;
  el nuestro es `pocknix-panel-calib` + powerdevil).
- **HDR**: nits y colorimetría. Nuestro perfil de gamescope es
  `overlay/usr/share/gamescope/scripts/10-armada/ayn.icna3520.oled.lua` (device_id
  `ayn-odin-3`). La Portal necesitará su propio perfil y su `GAMESCOPE_INTERNAL_DEVICE_ID`.
- **Refresco**: el parche 2161 permite calibrar `frame_len`; hay que medirlo.
- **Audio**: UCM `Odin3Portal` (comparte `HiFi.conf` con Odin 3) y los amps con su
  `aw883xx_acf.bin` propio.
- **Mando**: el YAML nuevo espera `AYN Odin3 Portal Gamepad` y `gpio-keys-paddles`, target
  `xbox-elite`; comprobar sticks, gatillos y paddles.
- **Suspensión y carga**: mismos parches que la Odin 3; verificar resume y batería.

## Notas

- El DTS de Armada trae `armada,dpu-8bpc-dither` (tenemos el parche 2100) y desactiva
  `remoteproc_cdsp`/`remoteproc_mpss`. Ojo: **ArmadaOS #989** reporta que en la Portal eso deja
  sin `cdsp`/NPU (Vela/FSR por NPU); hay que confirmar si es intencional o falta el firmware.
- Licencias: DTS BSD-3-Clause, parches GPL-2.0 (kernel). Los blobs de firmware son vendor
  (misma política que los del ADSP de la Odin 3: se guardan en `devices/sm8750/firmware/`).

## Actualización 11/12/2026 — lo que hay fuera y checklist

La base del documento sigue siendo válida. Esto es lo nuevo desde el 11/11:

- **ArmadaOS 20261109** ya soporta la Portal (pantalla OLED 60/120 Hz, táctil, audio, micrófono,
  mando, gyro, rumble, RGB, Wi-Fi/BT, USB-C/DP, límite de carga y suspensión). Es la referencia
  más completa.
- **ArmadaOS #989** (11/12): el DTB `odin3portal` no expone `cdsp` ni `cdsp.mbn`, y sin
  `/dev/fastrpc-cdsp` no arranca Vela/NPU. Con el DTB `odin3` normal sí aparece, pero no sirve
  para la pantalla de la Portal. Es el hueco principal del NPU, no del arranque.
- **Batocera 44** (`batocera-44`, 18/11) tiene fixes de Odin que sirven de referencia:
  `c8d36d97` (30 Hz con OpenABL 1.2), `a3638a92` (rmtfs/módem y reinicio), `d2dd0cff` (apagado),
  `1d988bbd` (barra de menú) y `4690dc0e` (ahorro Wi-Fi). Ver `docs/BATOCERA-44-ODIN3.md`.
- **ROCKNIX 20261202** publica imagen SM8750 para Ayn Odin3 / Konkr PF Elite; no lista la Portal.
- **Pocknix `v0.5.0-odin3-beta.1`** es beta para Odin 3, no para Portal; #217 sigue sin reportes.

Checklist al recibirla (sin tocar la interna; SD nueva y backups de ABL):

1. `cat /proc/device-tree/model` y `compatible`; `uname -a`; `/flash/KERNEL`; versión de OpenABL.
2. Tres arranques en frío; Steam, orientación, 60/120 Hz, táctil, HDR/brillo y el posible 30 Hz
   con OpenABL 1.2.
3. `ls /sys/class/remoteproc`, `/dev/fastrpc-*` y
   `/usr/lib/firmware/qcom/sm8750/ayn/odin3portal/`; comparar con `odin3`; probar NPU/Vela.
4. Altavoces, auriculares, micrófono, altavoces tras desenchufar auriculares, `wpctl status`,
   límite de carga y batería.
5. Sticks, gatillos, paddles, gyro, rumble y RGB.
6. Suspensión 5+ min, resume, sesión y Wi-Fi/BT; DP/dock: pendiente con dock bueno (el actual no detecta pantalla).
7. Reportar en Pocknix **#217** con salida cruda y fotos; para Portal, issue propio si no la
   detecta.

Acciones: comparar/portar el DTB y `cdsp.mbn` de Armada sin romper el panel; mirar el fix de
30 Hz de Batocera antes de tocar el kernel; si Pocknix #135 no trae DTB de Portal, valorar un PR
pequeño solo de DTB/firmware. Peanuts 0.2.0 sigue siendo APK Android; no cambia el host Linux.

## SD antigua comprobada (11/12/2026)

La SD que estaba montada en la Odin 3 lleva `POCKNIX_IMAGE_BUILD=2026-09-26`,
base `20260826.2`, `linux-pocknix-sm8750 7.2.12-16`, BSP `0.2.0-32`. Solo tiene
`cq8725s-ayn-odin3.dtb`; no tiene `odin3portal.dtb`, ni firmware `ayn/odin3portal`, ni board
`odin3portal.conf`. **No sirve para la Portal**: si arranca, lo hará con el DTB/perfil de Odin 3
y el panel `vtdr6130,o3p` no estará inicializado. Hay que grabar una imagen nueva desde el árbol
actual (que sí tiene DTS/board/firmware de Portal) y elegir **AYN Odin 3 Portal** en OpenABL.

## 11/12/2026 — OpenABL instalado

La Portal se conectó en fastboot y se instaló **OpenABL 1.2** con
`tools/openabl-flash/flash-openabl.sh`:

- ELF validado: 532.480 B, sha256 `0dba7b90…e33c3a`.
- Slot activo de partida: `a`.
- Escrito: `abl_b`; activado: `b`.
- Slot `a` conserva el ABL de serie.
- `fastboot getvar current-slot` confirma `b`.
- La consola no se reinició desde el script.

Siguiente: apagar, mantener Volumen −, elegir **AYN Odin 3 Portal** en OpenABL, Linux y la SD
con una imagen nueva. La SD antigua (2026-09-26) no sirve: no tiene `odin3portal.dtb`.

## 11/12/2026 — SD preparada

Grabada `calvos-sm8750-20261204-sd.img` (CalvOS 1.4, kernel **7.2.15-15**, BSP 69) en la SD
de 119 GB (`/dev/sde`, label `ROCKNIX` + `POCKNIX_ROOT`).

- Partes unidas y SHA256 del `.zst` verificado: `342e1a9d…f836`.
- Imagen descomprimida: 26.728.202.240 B; primeros y últimos 16 MiB comparados contra la SD.
- La SD contiene `cq8725s-ayn-odin3portal.dtb`, `odin3portal.conf`, el YAML de InputPlumber y
  firmware `ayn/odin3portal` (ADSP/ADSP_DTB/AW883XX/SOCCP).
- **Falta `cdsp.mbn` en `ayn/odin3portal`**, igual que reporta Armada #989; el NPU/Vela no
  arrancará hasta añadirlo/portarlo.
- SD desmontada. Siguiente: Vol − → OpenABL → **AYN Odin 3 Portal** → Linux → SD → Start.

## 11/12/2026 — primera sesión en CalvOS 1.4

La Portal arrancó desde la SD. El modelo es correcto (`AYN Odin 3 Portal`), Wi-Fi funciona
(`wlan0`, 192.168.4.26) y la rotación quedó en `left`. SSH por clave funciona con la clave del PC
en `@home/deck/.ssh/authorized_keys`.

Pendiente, ya con evidencia:

- **Audio**: `--- no soundcards ---`; `pinctrl@7760000` queda en deferred probe y los dos
  soundwire esperan `rx-swr-active-state`/`tx-swr-active-state`. `7660000.codec` dice
  `va_macro: unable to get macro clock`. No es UCM: falta el soporte de pinctrl/clocks LPASS.
  ArmadaOS tiene la serie `0557`-`0565` (macros LPASS a pm-clock) y `0565` de pinctrl.
- **Batería**: `battery` existe pero `capacity/status/voltage_now/current_now` dan
  `Resource temporarily unavailable` y `upower` marca 0 Wh. `battmgr.jsn` ya está copiado en
  `ayn/odin3portal` y `qcom_battmgr` carga, pero no sirve datos. ArmadaOS lleva los parches
  `0901`-`0904` de `qcom-battmgr`.
- **Pantalla**: `POCKNIX_PANEL_ORIENT=left`; confirmar si ya está bien.
- **Wi-Fi/SSH**: correctos.

Conclusión: no es un ajuste de configuración; hay que **rebasar/portar los parches de Armada al
kernel 7.2.15** (audio/pinctrl y battmgr) y reconstruir la imagen, o probar la Portal con
ArmadaOS 20261109 como referencia.

## 11/12/2026 — auditoría Armada y build 7.2.15-19

Comparado Armada `20261109` con nuestro árbol. Lo que faltaba y se ha metido:

- `0557`/`0558`/`0559`: macros LPASS WSA/VA a pm-clock y mclk WSA.
- `0565`: pinctrl SM8650 LPASS a runtime-suspend seguro.
- Topología **`SM8750-AYN-Portal-tplg.bin`** (Armada la tiene enlazada a
  `SM8750-AYN-tplg.bin`); añadida a `devices/sm8750/firmware` y a `paths` del paquete
  `pocknix-firmware-sm8750` (pkgrel 6).

Build:

- `linux-pocknix-sm8750 7.2.15-19` compilado y empaquetado en
  `/run/media/fransis/ROMS16TB/calvos-portal-kernel-7.2.15-19/`.
- `pocknix-firmware-sm8750 0.1.0-6` empaquetado en la misma carpeta.
- **No instalado aún**; la Portal se apagó/desconectó antes de copiarlo.

Sigue pendiente:

- **Batería**: `qcom_battmgr` tiene `service_up=false`; por eso todos los atributos dan
  EAGAIN. Los parches `0901`/`0902`/`0904` de Armada **no aplican limpiamente** a esta base:
  nuestro `qcom_battmgr.c` ya lleva parte de ellos (`CHARGE_NOW`, `unit`) y `0902`/`0904`
  rompen la compilación. Hay que comparar el flujo PMIC-GLINK/ADSP, no solo el driver.
- **Audio**: faltaba topología; ya está. Hay que arrancar con el kernel 19 y comprobar si
  `7760000.pinctrl` sale de deferred y aparece la tarjeta.
- **Pinctrl**: si sigue deferred con 19, hay que mirar el `clocks`/`cambistmclkcc` y comparar
  el DTB de Armada; no es solo el módulo `pinctrl_sm8650_lpass_lpi`.
- **CDSP/NPU**: sigue faltando `cdsp` en el DTB `odin3portal` (Armada #989); no afecta a
  audio/batería, solo a Vela/NPU.

## 11/12/2026 — causa real: ADSP deshabilitado

El DTB de la Portal tenía **`remoteproc@6800000` (ADSP) en `status = "disabled"`**. Eso explicaba a la vez:

- `pinctrl@7760000` en deferred (sus relojes vienen de `q6prmcc`/ADSP).
- SoundWire/VA macro sin reloj y `--- no soundcards ---`.
- Batería con `service_up=false` y todos los atributos en EAGAIN.

Se puso `status = "okay"` en el DTB en caliente y, tras reiniciar:

- ADSP arranca (`remoteproc1: adsp is running`).
- Aparece tarjeta `SM8750-AYN-Portal`.
- `pinctrl@7760000` enlaza con `qcom-sm8650-lpass-lpi-pinctrl`.
- Batería pasa a reportar `51%`, `Discharging`, voltaje y corriente reales.
- **No** hay que tocar UCM ni topología para que exista la tarjeta; la topología ya estaba puesta.

El cambio queda en el DTS (`&remoteproc_adsp { status = "okay"; }`) y en el paquete
`linux-pocknix-sm8750-7.2.15-20`, junto con un arreglo de `qcom_battmgr`:

- Las respuestas a `BATTMGR_USB_PROPERTY_SET (0x33)` no se reconocían; el driver
  esperaba un segundo y dejaba `charge_behaviour`/`usb_charge_now` sin aplicar.
- El parche `0905` trata `0x33` igual que `BATTMGR_BAT_PROPERTY_SET`.

Pendiente de probar en la Portal (se desconectó antes de instalar el paquete 20):

- Cargador conectado: `qcom-battmgr-usb` online, UCSI dice Charging, pero la batería
  sigue `Discharging` y el USB solo reporta 9 mA. Con `0905` el SET ya debería completar;
  hay que ver si el firmware acepta la propiedad 14 y empieza a cargar.
- Si sigue igual, probar otro cargador/cable USB-C PD y revisar el contrato PD/redriver.
- Paquete: `/run/media/fransis/ROMS16TB/calvos-portal-kernel-7.2.15-20/`.

## 11/12/2026 — batería: propiedad USB activa en bajo

Probando `charge_behaviour` en la Portal:

- `inhibit-charge` → **Charging**, corriente positiva (~3,1 A), USB ~1,8–2,5 A.
- `auto` → **Discharging**, USB 9 mA.

Es decir, en este firmware la propiedad OEM 14 (`usb_charge_now`) es **activa en bajo**:
`0` activa la carga y `1` la inhibe. El driver la estaba enviando al revés, así que
`enable_worker` y `auto` apagaban la carga.

El parche `0906` invierte el mapeo (`auto → 0`, `inhibit-charge → 1`) y deja el
`enable_worker` en `0`. El paquete **`linux-pocknix-sm8750-7.2.15-21`** está compilado
y en `/run/media/fransis/ROMS16TB/calvos-portal-kernel-7.2.15-21/`.

Mientras se instala, el workaround en el kernel 20 es:

```sh
echo inhibit-charge > /sys/class/power_supply/battery/charge_behaviour
```

Con eso la Portal carga a ~3 A. La Portal se desconectó de la red antes de instalar el
paquete 21; queda pendiente instalarlo y comprobar que `auto` ya carga tras reiniciar.

## 11/12/2026 — cierre: audio, batería y carga

Instalado y arrancado **`linux-pocknix-sm8750-7.2.15-21`** en la Portal.

- ADSP: `okay` y `adsp: running`.
- Tarjeta de sonido: `SM8750-AYN-Portal`; PipeWire ve `Built-in Audio Speaker playback`
  y `Internal microphone`.
- `pinctrl@7760000`: enlazado con `qcom-sm8650-lpass-lpi-pinctrl`.
- Batería: `Charging`, ~66 %, ~2,98 A; USB ~2,98 A.
- `charge_behaviour=[auto]`; el parche `0906` ya deja `auto` cargando (propiedad 14
  activa en bajo).

Notas de mantenimiento:

- `/flash` es FAT de 253 MiB y se llena con `Image`, `Image.bak`, `KERNEL`, `KERNEL.bak`
  y el tar de módulos. Si un hook falla por espacio, borrar backups y el tar de módulos,
  y ejecutar `/usr/lib/pocknix/pocknix-bls-deploy` a mano. Ahora mismo queda ~146 MiB libres.
- El tar de módulos de reparación no está en `/flash` tras la limpieza; se puede regenerar
  con `/usr/local/bin/pocknix-kernel-pair`.
- Pendiente: CDSP/NPU (`cdsp` sigue disabled y sin firmware), suspensión/DP y prueba de
  altavoces con sonido real.

## 12/12/2026 — Android no arrancaba tras la instalación interna

Tras instalar CalvOS en la interna, Android dejó de arrancar: el ABL cargaba el slot `a`,
mostraba `Unable to get Frame Config` / `Failed to add memory space` y el kernel arrancaba
sin consola (`console=ttynull`), pero Android se quedaba en negro.

Lo que se comprobó (todo intacto):

- `super` (sda15) con las particiones lógicas A/B: `system`, `vendor`, `product`, `odm`,
  `system_ext`, `vendor_dlkm`, `system_dlkm` y sus `-cow`.
- `boot_a` = `boot_b`, `vendor_boot_a`, `dtbo_a`, `vbmeta_a`, `vbmeta_system_a` válidos.
- AVB desactivado (`vbmeta` con algoritmo NONE; `Boot State: orange`); `misc` vacío.
- `metadata` 64 MiB f2fs y `userdata` 17.2 GiB f2fs.

Dos fallos reales, en este orden:

1. **`userdata`/`metadata` sin las features de Android.** El instalador dejaba `userdata`
   sin formatear (solo `dd` de 8 MiB) y `metadata` con las claves FBE del Android anterior.
   La `fstab` de `vendor_boot` pide `f2fs` con `encrypt`, `extra_attr` y `project_quota`
   (y `encrypt`, `extra_attr` para `metadata`). Se corrigió el instalador; ver
   `pocknix-tools 0.1.0-33`.
2. **OpenABL 1.2 no pasaba `androidboot.verifiedbootstate`** al kernel en dispositivos
   desbloqueados. Con los datos ya correctos, Android seguía sin arrancar; v1.3 lo añade.
   Flasheado **OpenABL 1.3** en `abl_a` (SM8750, ELF `e09011ca…`) y Android arrancó.

Estado y pendientes:

- `abl_a` = OpenABL 1.3. `abl_b` = ABL original de Qualcomm (fallback). Ese `mixed` es
  **intencional**: conserva una vuelta atrás real.
- Pendiente instalar en la consola el kit `pocknix-bootloader-sm8750 1.2-3` (openabl 1.3) y
  `pocknix-tools 0.1.0-33`. **No ejecutar** `pocknix-update-abl` mientras se quiera conservar
  `abl_b`: escribe los dos slots. Procedimiento y política actual en
  [`OPENABL-FASTBOOT-SIN-ROOT.md`](OPENABL-FASTBOOT-SIN-ROOT.md).
- Backups: `~/openabl-backup/` en el portátil (`abl_a-v1.2.img`, `abl_b-stock.img`,
  `misc-before.img`). En la consola, `pocknix-update-abl` deja los `.img` en `/flash`.


## 13/12/2026 — Dock/DP y audio resueltos

Kernel **7.2.15-23** con 0620-0624, UCSI 0625 y WCD939x 0626. El dock se fuerza a
Pin Assignment D (2 lanes DP + USB3); C/E de 4 lanes mataba el xHCI. TV, teclado y
Ethernet estables. Audio por `hw:0,3` con sink `dp_audio` por defecto y servicio
`pocknix-dp-audio`; volumen sobre `dp_audio`. Pendiente validar suspension.

## 20/12/2026 — Dock Portal: carga, audio y límite real USB3/DP

Tras auditar Armada/ROCKNIX (Armada #858/#940/#960/#976, ROCKNIX #3642-#3645/#3680) y probar en la Portal:

**Causa de que no cargara**
- El parche `0906` invertía `USB_CHARGE_ENABLE` (activa-baja) para el firmware viejo. El firmware stock de la Portal (`8569960_QUECTEL_SH89BD_X7G2_9130MAH...`, 9130 mAh / 4,5 V) usa polaridad normal activa-alta: con `0906` el `auto` inhibía la carga (`constant_charge_current=0`, `Discharging`). Quitado `0906` en kernel 7.2.15-30/31.
- El firmware ADSP de la Portal era el del Odin 3 (`8055207_..._8000MAH`, 4,4 V, límite por defecto 16 A). Actualizado en `pocknix-firmware-sm8750 0.1.0-9` al par stock de Armada #976 (`adsp.mbn` 21.911.944 B md5 `3be2644c...`; `adsp_dtb.mbn` 167.736 B md5 `27fb03db...`). La Portal reporta ya `model_name=...9130MAH...`, `charge_full_design=9281000`, `voltage_max=4500000`, `constant_charge_current_max=13000000`, `constant_charge_current=7200000`.

**Cambios de kernel/BSP (linux-pocknix-sm8750 7.2.15-31, BSP 0.2.0-80)**
- DTS común (`cq8725s-ayn-common.dtsi`): `link-frequencies` HBR3 en `&mdss_dp0_out` (Armada #858) y `mode-switch;` en `&usb`.
- Parches 0627-0632 de Armada #960/ROCKNIX (QMP combo DP-only, reloj UTMI/PIPE de dwc3, xHCI power_lost) y `0623` reducido a UCSI. `0907` (ROCKNIX 0051, `input_current_limit` escribible) queda incluido pero el firmware stock ignora el SET en SM8750.
- `pocknix-dock-mode`: deja el altmode estándar (sin `force_dp` ni desactivar SuperSpeed), solo garantiza `autosuspend=-1` y `usb_role=host`; acepta `data_role` con formato `[host] device`.
- `pocknix-dp-audio`: se salta la ruta `dp_audio` cuando el EQ del panel está activo (`pdc-eq.conf`/sink EQ) para no pelear con Panel de Control. `pocknix-audio-jack`: guard `dock_active()` (pausa en Portal con DP conectado).
- Eliminada la regla `83-pocknix-usb2-disable-ss.rules`; regla 80 solo para Odin 3 (nunca `force_dp` en Portal).

**Validado en la Portal (reinicio limpio + pantalla y cargador Xiaomi en el dock)**
- DP: Pin Assignment C (`svid=0xff01 mux_ctrl=2`), `card1-DP-1=connected`, EDID de 256 B; audio perfil `Dock (HDMI, Headphones, Mic, Speaker)`, sink por defecto `AYN Odin 3 Portal EQ`, enlaces `effect_output.pdc_eq` -> `Dock__HDMI`, `filter-chain` y servicios activos.
- Carga: entrada USB 8,48-8,69 V / 2,44 A, `current_max=2,45 A`, batería +3,3-3,7 A con `constant_charge_current=7,2 A`; a 81 % con límite de carga 80 % el firmware marca `Full` y corta (comportamiento esperado).
- USB/red: hub USB2 + teclado/mando + Ethernet r8152 con enlace 1000 Mb/s full (por USB2 480 Mb/s); sin errores de xHCI/PHY (`-110`, `Host halt failed`) tras los parches.

**Límite real de este dock (no hay fix software en los gits)**
- Forzar Pin D con `force_dp` antes del altmode da HPD pero **sin EDID/video** (`edid=0`, `DP disconnected`/falso) y el contrato PD baja a 5 V/1,5 A (batería lenta o descargando); con el altmode estándar en C (4 carriles DP) el hub USB3 del dock se cae a USB2 y Ethernet queda a 480 Mb/s. Sin pantalla/altmode el hub USB3 sí negocia 5 Gbps, pero el dock se queda en 5 V/1,5 A (sin PD rápida). Es una limitación de firmware/hardware de este dock al combinar 4 carriles DP + PD + hub USB3; HBR3/0627-0632 lo dejaron estable, pero no cambian la selección C/D del dock. Se prioriza **video EDID + audio + carga rápida 9 V**; Ethernet queda limitada a USB2.
- Fichero de rollback: snapshot btrfs pre-transacción 0025/0026/0027; paquetes anteriores en `build/localrepo/sm8750/` del PC; backups en `/root/portal-fix-backup-20261220` de la Portal.

