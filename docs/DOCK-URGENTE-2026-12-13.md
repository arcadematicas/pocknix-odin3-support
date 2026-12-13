# Dock USB-C/DP — estado y pendiente urgente (13/12/2026)

## Estado que funciona ahora mismo (Portal, 15:43)

- **TV:** `DP-1` connected, EDID 256 B, `1920x1080@60`, `DSI-1` disabled.
- **USB:** hub USB3 `0bda:0411` a **5000**, mando 8BitDo, receptor Logitech y
  Ethernet `r8152` a **5000**.
- **Red:** `enu1u4` a **1000 Mb/s**, carrier on.
- **Audio DP:** sink `ALSA Sink on hw:0,3` como predeterminado.

## Secuencia que lo hace funcionar

1. `echo host > /sys/class/usb_role/a600000.usb-role-switch/role`
   - UCSI ya dice `data_role=host [device]`, pero el role switch se queda en
     `device`. Sin esto no hay xHCI ni USB.
2. `echo -1 > /sys/module/usbcore/parameters/autosuspend`
   - Con `autosuspend=2` el hub USB3 desaparece a los ~9 s y cae a USB2.
3. `echo rev > /sys/devices/platform/pmic-glink/pmic_glink.altmode.0/force_dp`
   y después `echo c > .../force_dp`
   - Orientación reverse + **Pin Assignment C (4 carriles)**. Con **D** el DP
     queda `connected` sin EDID (0 B) y no hay imagen. Con C se lee el EDID.
4. KScreen activa `DP-1` y desactiva `DSI-1` automáticamente.

## Pendiente urgente

- **Persistencia al arranque/hotplug:** servicio que detecte
  `typec/port0/data_role` en `host`, ponga `usb_role=host`, `autosuspend=-1` y
  `force_dp rev+c`. Retirar/reescribir las reglas udev 80 y 81, que fuerzan
  **D** y pisan el estado bueno.
- **Validar 3 ciclos** de arranque con dock y sin dock; comprobar que no rompe
  suspensión ni el arranque sin dock.
- **4K:** el EDID llega solo con 256 B (bloque base); faltan los modos 4K de la
  extensión CEA que Android sí ve. Revisar lectura EDID/AUX de `msm_dp`.
- **Audio DP:** validar volumen/teclas y el perfil UCM `Dock`; hoy el sink existe
  y es el predeterminado.
- **NB7VPQ904M:** `i2c-4 0x1c` no ACK; errores `geni_i2c a94000` +
  `gpi a00000.dma-controller`. Con C no bloquea el EDID, pero hay que investigar
  si falta `enable-gpios`, si el chip no está poblado en la Portal o si el bus
  GPI está roto. Referencia: parche `0052`, Armada #950, ROCKNIX #3680.
- **Estabilidad xHCI:** confirmar que el hub USB3 aguanta >10 min con
  `autosuspend=-1`; si vuelve a caer, revisar el bug de xHCI/Armada.

## Cómo reproducir el estado bueno

```sh
echo host > /sys/class/usb_role/a600000.usb-role-switch/role
echo -1 > /sys/module/usbcore/parameters/autosuspend
echo rev > /sys/devices/platform/pmic-glink/pmic_glink.altmode.0/force_dp
echo c   > /sys/devices/platform/pmic-glink/pmic_glink.altmode.0/force_dp
```

## Implementado 13/12/2026 15:44

- `/usr/local/bin/pocknix-dock-mode` + `pocknix-dock-mode.service` (systemd,
  enabled): detecta `typec/port0` con rol `host`, pone `usb_role=host`,
  `autosuspend=-1` y fuerza `rev` + `c` si el mux no está en C.
- Reglas udev `80-sm8750-typec-dp.rules` y `81-pocknix-usb3-dp.rules`
  desactivadas (`.disabled`): forzaban D y pisaban el estado bueno.
- Verificado en caliente: `DP-1 connected`, EDID 256 B, `1920x1080@60`,
  `DSI-1 disabled`; hub USB3 5000, 8BitDo, Logitech, `r8152` 5000; `enu1u4`
  1000 Mb/s; sink DP `hw:0,3` predeterminado.
- **Pendiente de validar:** arranque con dock y sin dock (3 ciclos), hotplug,
  estabilidad >10 min, 4K/EDID extendido, audio/volumen, NB7 i2c 0x1c sin ACK.
- El binario/servicio aún no está empaquetado en `pocknix-bsp-sm8750`; ahora vive
  solo en la Portal.

## Corrección final 13/12/2026 15:54 (validado tras reinicio)

- Estado estable: **DP-1 connected**, EDID 256 B, 1920x1080@60, DSI-1 off;
  **USB2** hub `0bda:5411`, 8BitDo, Logitech y `r8152` a 480; `enu1u4` con
  enlace 1000 Mb/s; sink DP `hw:0,3` predeterminado.
- **USB3 no es viable con C:** el hub SuperSpeed (2-1) mata el xHCI. La regla
  `83-pocknix-usb2-disable-ss.rules` desactiva `usb2-port1` antes de que
  enumere; el dock queda en USB2 y el xHCI aguanta.
- El servicio `pocknix-dock-mode` ahora fuerza **C antes** de poner `usb_role`
  en host y desactiva el puerto SS. Validado en arranque real.
- Pendiente: 4K (extensión EDID/AUX), audio/volumen y UCM Dock, USB3/D+NB7,
  empaquetar servicio/reglas en BSP, y validar suspensión.

## Audio TV/consola — corregido 13/12/2026 16:09

- Causa: el servicio de usuario `filter-chain.service` mantenía el sink
  `AYN Odin 3 Portal EQ` (`priority.session=2000`) y lo recreaba; el default
  alternaba `dp_audio` <-> `AYN Odin 3 Portal EQ`. Además `pocknix-dp-audio`
  movía cada segundo los streams del altavoz a DP, así que gamescope/Steam
  volvían a engancharlos y se oía el salto TV <-> consola.
- Fix aplicado:
  - `systemctl --user stop/disable filter-chain.service` (sin EQ, el default
    queda en `dp_audio`; estable 15 s).
  - `pocknix-dp-audio` ya no mueve streams en cada vuelta: solo al conectar el
    dock; mantiene `dp_audio` como default y crea el sink si falta.
- Pendiente: recuperar el EQ solo cuando no haya dock (o bajar su prioridad y
  no recrearlo), empaquetar el cambio en el BSP y validar en modo juego.
