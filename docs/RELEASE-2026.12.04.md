# CalvOS 1.4 — 04/12/2026

Imágenes de **CalvOS 1.4** para la familia **SM8750 (AYN Odin 3)** y **SM8250
(Retroid Pocket 5 / Flip 2)**. Las imágenes se publican en el tema **releases**
del grupo de Telegram en partes de menos de 4 GB; esta release guarda las notas
y los SHA256, no los binarios.

## Imágenes

### SM8750 — AYN Odin 3

- `calvos-sm8750-20261204-sd.img.zst` — 11 GB
- 3 partes: `part00`, `part01`, `part02`
- SHA256 del `.zst`: `342e1a9db9f4fc8bf08116c3b5cc3b40d1463e75ce3e3c978fa3860fb974f836`
- SHA256 de partes:
  - `part00`: `07d6257015519981c50b308648bb6a805d6ff8436e956af15c50ab5282cea800`
  - `part01`: `12ef9087f45cc5de3d08400cc3bf17b75e6f88324b76704f85451bf320c85ab9`
  - `part02`: `91605a862e38ce36fb4224ae7e3e092b8a98845a8cd6d3ed8025ea4347d76e2f`

### SM8250 — Retroid Pocket 5 / Flip 2

- `calvos-sm8250-20261204-sd.img.zst` — 12 GB
- 3 partes: `part00`, `part01`, `part02`
- SHA256 del `.zst`: `6d1cd3f4402ce52db5995661623ae4e317532cce943a5748aced3724d7f06032`
- SHA256 de partes:
  - `part00`: `be8464b92f74320e69ffef09c48cdc811a5b8d878267c2748fe107e0ed978c37`
  - `part01`: `4f52339a991b03cc198f6286a029b23fc77f59331b5fcb47836c947c9d2b5810`
  - `part02`: `916bbbe2941d8f7316fa79e84636e2f2999872cdd91943c9ed4041405cafd041`

## Cambios de esta release

- **Nombres de artefactos CalvOS**: `calvos-<soc>-<fecha>-sd.img.zst` y
  `CALVOS_IMAGE_BASENAME=calvos`; los paquetes internos siguen siendo
  `pocknix-*` para no romper repos, actualizaciones ni ABL.
- **sm8250**: reconstruidos `pocknix-bootloader-sm8250`, `pocknix-dxvk2-donor` y
  `proton-ge-dxvk2`. El bootloader usa **ROCKNIX ABL v1.2** porque el asset
  v1.1.7 ya no existe; el donor DXVK 2.7 se tomó del paquete cachyos ya
  construido.
- **sm8250**: añadido `kernel-cmdline` al rootfs para que `pocknix-bls-deploy`
  pueda escribir `/Image`, los dtbs y la entrada de arranque.
- **Imagen sm8250**: rootfs + `sd-image` completados; kernel **7.2.0**.
- **Odin**: imagen con kernel **7.2.15-15**.
- **Watchers**: token de Telegram corregido (`c4lv0sbot`), `mako-check` y
  releases con token de GitHub, Peanuts ejecutándose como `fransis`, Batocera
  añadido al informe diario y tracker central en un solo host.
- **Zelda 3 HD aarch64**: binario actualizado en la Odin con RA local, menú y
  selector de sprites; no forma parte de la imagen.

## Limitaciones conocidas

- La subida automática a R2 desde root falló (`/root/.config/rclone/rclone.conf`).
  Las imágenes se subieron manualmente a Telegram; los checksums de esta release
  son los locales.
- `sm8250` se construyó con el donor DXVK 2.7.1-788 del paquete cachyos, no con
  el antiguo 2.7.1-467 que ya no está en el mirror. Queda pendiente validarlo en
  el RP5.
- La imagen `sm8250` no se ha probado en hardware; la de Odin tampoco se ha
  reflasheado en esta tanda.
- El BSP de `sm8250` sigue sin incluir `kernel-cmdline`; se añadió a mano al
  rootfs. Hay que corregir el paquete antes de la próxima build.
- **Kernel 7.3.7 pendiente**: no se ha actualizado. Seguimos en 7.2.15 (Odin) y
  7.2.0 (sm8250); hay 181 parches que rebasar.
- El **kernel-cmdline** de sm8250 y los checksums sustituidos son un workaround
  local de esta release, no un cambio upstream.

## Comprobación

```sh
cat calvos-sm8750-20261204-sd.img.zst.part* > img.zst
sha256sum img.zst
# debe dar 342e1a9db9f4fc8bf08116c3b5cc3b40d1463e75ce3e3c978fa3860fb974f836
zstd -d -c img.zst | sudo dd of=/dev/sdX bs=4M status=progress oflag=sync
```

```sh
cat calvos-sm8250-20261204-sd.img.zst.part* > img.zst
sha256sum img.zst
# debe dar 6d1cd3f4402ce52db5995661623ae4e317532cce943a5748aced3724d7f06032
zstd -d -c img.zst | sudo dd of=/dev/sdX bs=4M status=progress oflag=sync
```
