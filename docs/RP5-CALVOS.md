# CalvOS en Retroid Pocket 5 (preview)

Objetivo: la misma capa CalvOS que en la Odin 3 (Decky/Panel/MAKO/PocknixControl,
`pocknix-system-overlay`, branding) sobre la infraestructura **Pocknix** del RP5
(kernel/BSP/firmware). No es un port de drivers; es un target nuevo del build.

> **No se compila en cada iteración.** Este target se prepara ahora y se compila junto al
> Odin solo en la release (`tools/build-both.sh`, `DEVICES="sm8750 sm8250"`). La RP5 sale
> como preview.

## Base (Pocknix)

- `devices/sm8250`: `rp5.conf`, `rp5-gamepad.yaml`, `pocknix-bsp-sm8250`,
  `linux-pocknix-sm8250`, `pocknix-bootloader-sm8250`.
- RP5: `POCKNIX_GPU_DXVK3=no` (Adreno 650, DXVK2), `POCKNIX_BOOT_STYLE=arm-efi`,
  `POCKNIX_INTERNAL_DISK=/dev/sda`.
- El kernel/BSP/firmware son de Pocknix; **no** se meten parches del Odin (sm8750).

## Capa CalvOS

- `pocknix-decky` (Panel 0.101.1, MAKO arm64, PocknixControl) +
  `pocknix-system-overlay` + `pocknix-branding` en `devices/sm8250/packages.list`.
- `pocknix-decky` depende de FEX; el build va con `POCKNIX_EMULATION=1`.
- `pocknix-turnip-arm` con el tune de sm8250 (A77/Adreno 650), no el armv9 del Odin.
- Perfil RP5 en `device_profiles.py`: `retroid_pocket_5` (1080x1920, 60 Hz, OLED,
  `arch="arm"`, HDR/AMOLED).
- Los ficheros AYN del overlay (udev AYN, `ayn_odin3`, `calvos-work-mode`) son inertes
  en RP5; el `pocknix-panel-control-patch` no toca el perfil RP5. Si molestan, se hace
  una variante `overlay-rp5`.

## Build

```bash
DEVICE=sm8250 make kernel
DEVICE=sm8250 make packages
DEVICE=sm8250 POCKNIX_EMULATION=1 make build
DEVICE=sm8250 make sd-image
```

O `tools/build-both.sh` (sm8750 + sm8250).

## Prueba mínima en RP5

- Arranque desde SD; Panel visible y perfil RP5; audio/altavoces; WiFi/BT;
  suspend/resume; mandos; instalar a interna (`POCKNIX_BOOT_STYLE=arm-efi`);
  recuperación.
- Panel/MAKO: instalar el Renderer arm64 desde el Panel; probar LSFG nativo y MAKO FG
  (host x86 por FEX). El `POCKNIX_GPU_DXVK3=no` limita DXVK3; usar DXVK2.

## Estado

- **Preview**: no es un dispositivo CalvOS soportado. La release del Odin no se bloquea
  si el RP5 falla el smoke test.
- Falta: validar en hardware, ajustar el perfil RP5 si el panel/HDR/refresh difiere y
  decidir si se sube el perfil a Hooandee.
