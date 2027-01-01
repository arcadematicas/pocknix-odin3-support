# S2idle de la Portal: isla SSC — causa y fix (01/01/2027)

## Síntoma
La Portal (kernel 7.3.11-3) entra en s2idle y **reinicia o se cuelga** justo tras
`PM: suspend entry (s2idle)` (reset de watchdog PMIC/SoC ~90-120 s, sin panic;
pstore/ramoops no lo captura, netconsole no existe en este kernel, no hay
/dev/watchdog). Mismo kernel que el 29/12 que pasó x3.

## Causa raíz (confirmada)
`armada-ssc` (armada-os/armada): **"con island mode activado, un s2idle entrado
justo después de cerrar un sensor cuelga el SoC"** (patch 0001-turn-off-ssc-island-mode).
El hook `zz-inputplumber` (o inputplumber-suspend.service) cierra los sensores SSC
justo antes de dormir -> con `enable_island=1` el ADSP cuelga el SoC.

En nuestra Portal la isla NO se apagaba de verdad en el boot:
- El helper `hexagonfs-island-off.py` (msm-firmware-loader 1.8.0-6) solo parcheaba
  `registry/pakala_power_0.json.power.island` (log: "copiado registry ... island off
  -> registry ..."). NO parcheaba el config: en el arranque, msm-firmware-loader.sh
  falla el mount de vendor ("mount point does not exist") y link_path no crea
  sensors/config -> el script no veía `BASE/config` y salía sin tocarlo.
- `/usr/lib/firmware/sensors/config/pakala_power_0.json` (pocknix-sensors-config)
  tiene `enable_island.data = "1"`.
- Verificado con s2idle: con fastrpc (giroscopio SSC) OFF el s2idle pasaba;
  con fastrpc ON y el config sin parchear, crasheaba; con island=0 en config+registry
  y fastrpc ON, pasa.

## Fix (en este repo, msm-firmware-loader 1.8.0-7)
- `hexagonfs-island-off.py`: `_ensure_config_dir()` — si `BASE/config` no existe
  (el link_path falló), copia `/usr/lib/firmware/sensors/config` a
  `BASE/config` y lo parchea; si es symlink lo copia; si es dir lo parchea.
  Luego parchea `pakala_power_0.json`. El registry como antes.
- Además (en la Portal, no en paquete): habilitado `inputplumber-suspend.service`
  (como Armada: HookSleep/HookWake a InputPlumber antes/después de dormir) con
  drop-in `armada.conf` que acota a `busctl --timeout=5` y usa `-` en el start.

## Verificación (Portal, 01/01/2027)
- Reboot con 1.8.0-7: log `copiado config desde /usr/lib/firmware/sensors/config`,
  `island off -> .../config/pakala_power_0.json` y registry; config island=0,
  registry island=0.
- s2idle (RTC + suspend) con fastrpc ON: `PM: suspend entry (s2idle)` ...
  `System returned from sleep operation 'suspend'` ... `PM: suspend exit`,
  mismo boot_id, WiFi/tailscale OK. Dos ciclos pasados.
- Pendiente: el wake por alarma RTC no esperó los 45 s en los dos últimos ciclos
  (resume ~2 s) — revisar; no afecta al suspend/resume.

## Archivos tocados
- packages/msm-firmware-loader/hexagonfs-island-off.py (fix)
- packages/msm-firmware-loader/PKGBUILD (pkgrel 6 -> 7)
- Portal: paquete instalado; inputplumber-suspend.service habilitado + drop-in
  /etc/systemd/system/inputplumber-suspend.service.d/armada.conf
