## 29/12/2026 (noche 2) — R2 al día + toggle de giro en CalvOS Control (pocknix-decky 95)

- **Publicado en R2**: `sm8750` `linux-pocknix-sm8750 7.3.11-3` + `pocknix-bsp-sm8750 0.2.0-82` (delta +2 -2) y `shared` `inputplumber 0.86.0-2` (delta +1 -1); la Portal ya los ve con `pacman -Sy` (`pacman -Si` → versiones nuevas).
- **CalvOS Control / pocknix-decky 0.1.0-95** (R2 shared + instalado en Portal, `pocknix-decky-sync` re-sembró el plugin y se reinició el loader):
  - Nuevo `py_modules/pocknix_control/gyro.py` + endpoints `gyro_status` / `set_gyro_enabled` / `set_gyro_orientation`; sección **GIROSCOPIO** en System.tsx (ToggleField + orientación: default / pitch-roll / pitch-yaw / roll-yaw como Armada).
  - Escribe `/etc/pocknix/gyro.conf` y drop-in `/etc/systemd/system/inputplumber.service.d/zz-pocknix-gyro.conf` (`INPUTPLUMBER_FASTRPC=0|1` y `INPUTPLUMBER_SSC_MOUNT_CORRECTION="..."`), `daemon-reload` + `restart inputplumber` con rollback si falla.
  - **Quitado** el botón "Cambiar a Plasma (escritorio)" (sección ESCRITORIO de System.tsx + estado/efectos asociados).
  - Probado en Portal: off → sin SSC ni capacidad Gyroscope; on → `SSC sensors opened`; pitch-roll → drop-in con corrección; default → sin corrección.
- **Re-validado**: audio (tono PipeWire OK, micro RMS 1833), WiFi/BT OK, s2idle SSC disabled/enabled en sleep (22:19-22:20).
- Pendiente: prueba visual del usuario del panel (sección GIROSCOPIO, sin botón de Plasma) y del giro en Steam.

