# inputplumber — patches SSC

Origen: el paquete `inputplumber` de ArmadaOS (`/home/fransis/armada-os/packages/inputplumber/`),
que construye InputPlumber **0.83.0** en el commit `4ed1f50c7801e4f91fd17ce1a7b2b9d8d8b82e69`
de ShadowBlip/InputPlumber con estos parches (su `PATCHES.md` los documenta). El PR upstream de
origen es ShadowBlip/InputPlumber#590 (sigue Draft, NO mergeado) -> el soporte SSC NO está en
ninguna release, ni en la 0.86.0: por eso este paquete pasa de tarball prebuilt a build de fuente.

Los parches 0001/0002/0004 de Armada (gamepad share raw, force feedback, KONKR Pocket FIT) NO
se traen: son para otras cosas y 0.86 ya trae lo equivalente o no los necesitamos.

- `0005-feat-ssc-qualcomm-sensor-core-support.patch`
  El driver SSC completo (FastRPC + libssc vía dlopen, driver `src/drivers/ssc/`, source
  `src/input/source/fastrpc/`, DBus FastRPCDevice, polkit, udev misc->fastrpc).
  **REBASADO a 0.86.0** (Armada lo trae para 0.83). Dos hunks de 0.83 no aplican sobre 0.86 y
  se reescricieron (este fichero es el resultado del rebase, regenerado con git sobre el tag
  v0.86.0 — el resto del contenido es el de Armada/PR#590):
  - `Cargo.toml`: la dep `libloading = "0.9.0"` se inserta en la posición alfabética de 0.86
    (después de `libc`; en 0.83 el contexto era `inotify`).
  - `src/input/manager.rs`: el hunk de `WatchEvent::Create` (mapeo de rutas /dev->subsystem de
    0.83) se sustituye por el equivalente de 0.86, que reescribió el watch udev con
    `MonitorBuilder`: se añade `.match_subsystem("misc")` y se salta los dispositivos misc que
    NO son fastrpc. El resto de la lógica (fastrpc_enabled con INPUTPLUMBER_FASTRPC=1,
    get_dbus_path, registro de SourceFastRpcInterface, discover_devices("misc") filtrado por
    prefijo fastrpc) aplica tal cual.
  Verificación del rebase: los 5 parches aplican sin reject sobre el tarball limpio
  `v0.86.0.tar.gz` y `cargo check` (host x86_64, 29/12/2026) pasa el crate entero.
- `0006-feat-ssc-gyro-auto-calibration.patch` — auto-calibración del bias del giroscopio
  (`src/drivers/gyro_bias.rs`, `gyro_auto_calibration: true` en los device YAMLs). Tal cual de Armada.
- `0007-feat-ssc-device-enablement.patch` — activa el grupo `imu` (fastrpc + mount_matrix +
  auto-calibration) en los device YAMLs, incluido `50-ayn_odin3.yaml` (QMI8658; la Portal es
  la misma familia SM8750). Tal cual de Armada.
- `0008-feat-ssc-suspend-source-devices-across-system-sleep.patch` — suspend/resume de los
  source devices (el SSC no lo hace el kernel) en el sleep del Manager; `SUSPEND_TARGET_DEVICES_ON_SLEEP`
  opt-out. Tal cual de Armada.
- `0009-feat-ssc-mount-correction-from-the-environment.patch` — corrección de la orientación
  del IMU desde el entorno (`INPUTPLUMBER_SSC_MOUNT_CORRECTION`). Tal cual de Armada. Opcional
  en runtime (el mount_matrix del YAML ya cubre la Odin 3).

## Runtime

- El driver SSC solo se inicializa con `Environment=INPUTPLUMBER_FASTRPC=1` en
  `inputplumber.service` (drop-in `10-fastrpc.conf` que instala pocknix-bsp-sm8750).
- El driver dlopen()a `libssc` (+ glib/gobject/gio) y habla con el Sensor Core del ADSP vía
  QRTR/FastRPC; la cadena ADSP (pd-mapper, hexagonrpcd, pocknix-sensors-tree, libssc) la trae
  el BSP sm8750 como dependencia real desde el 16/10/2026
  (ver docs/SENSORES-ODIN3-2026-10-15.md).
- El device YAML `50-ayn_odin3.yaml` (del propio upstream 0.86 + parche 0007) define el IMU
  con mount_matrix QMI8658 y `gyro_auto_calibration: true`.
