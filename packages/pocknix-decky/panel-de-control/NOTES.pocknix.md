# Notas de pocknix sobre el plugin vendido "Panel de Control"
- **v0.121.0** (release `panel-de-control-v0.121.0`, publicada el 2026-12-30 18:14 UTC), re-vendorizada el 31/12 desde `Panel.de.Control.zip`. Panel usa su propia copia de Lossless Scaling (no toca la configuración de otras herramientas; repone las opciones de lanzamiento al abrir la ficha del juego) y funciona con juegos de Heroic y Lutris (nuevo `_bridge` + `--pdc-lossless` en `mako.py`, nuevo `py_modules/upscalers/lsfg_shared.py`). HDR se conserva con cualquier generador de frames (opción SDR por juego). El instalador incluye PawnIO para los sensores de la CPU y el HUD es editable (plantillas, estilos y diseño propio; FPS, tiempo de fotograma y 1 % bajo procedentes de las presentaciones DXGI del juego, `hud_v2/frames.py`). `py_modules/upscalers/mako.py` CAMBIA respecto a 0.120.0 (diff de 344 líneas): el parche ARM MAKO vuelve a aplicar con offsets (22 hunks OK, el #17 con fuzz 1) sin rebase manual; la coerción 4->5 al guardar ya la trae el propio parche ARM, así que `ensure_engine4_coercion` queda como idempotente. Anclajes de `pocknix-panel-control-patch` verificados sobre los ficheros nuevos: power bridge en main.py sigue única (`_recover_tdp_startup_state` + `_probe_tdp_backend(force=True)`); `DeviceProfile("ayn_odin3", …)` presente; el ancla del auto-updater MAKO en service.py CAMBIÓ upstream (ya no se comprueba `status.get("foreign")`) -> `AUTOUPD_OLD`/`AUTOUPD_NEW` actualizados en las DOS copias del script (overlay y rootfs, ahora idénticas y sincronizadas). El nuevo `dist/index.js` ya trae `staticClasses?.Title` (optional chaining): el parche de frontend sigue siendo no-op.
- **v0.120.0** (release `panel-de-control-v0.120.0`, publicada el 2026-12-29 17:23 UTC), re-vendorizada el 30/12 desde `Panel.de.Control.zip`. TDP compartido con Steam (ya no se pisa), aviso si hay otro plugin de TDP (p. ej. PowerTools), Auto-TDP por debajo de 60 FPS, TDP por juego recordado al salir, mods de Linux por juego (Luma/ReShade/OptiScaler, nuevo `upscalers/external_mods.py`) y boton para apagar el control de TDP. `py_modules/upscalers/mako.py` IDENTICO al de 0.119.1, asi que el parche ARM MAKO sigue aplicando limpio sin rebase; anclajes de `pocknix-panel-control-patch` verificados (power bridge en main.py: el ancla `_recover_tdp_startup_state` + `_probe_tdp_backend` sigue unica; coercion 4->5 en mako.py identico; auto-updater MAKO en service.py: el ancla de `refresh_engine` coincide). El nuevo `dist/index.js` ya usa `staticClasses?.Title` (optional chaining), asi que el parche de frontend queda como no-op.
- **v0.118.1** (release `panel-de-control-v0.118.1`, publicada el 2026-12-22 22:48 UTC), re-vendorizada el 23/12 desde `Panel.de.Control.zip`; `py_modules/upscalers/mako.py` IDENTICO al de 0.116 (diff 0), asi que el parche ARM MAKO (172 lineas, restaurado en pocknix-system-overlay -21) sigue aplicando limpio. El PR upstream #1524 (Renderer aarch64 en hosts ARM) SIGUE abierto sin mergir: la integracion ARM es nuestra via overlay.
- **v0.116.0** (release `panel-de-control-v0.116.0`, publicada el 2026-12-21), re-vendorizada el 22/12 desde `Panel.de.Control.zip`; parche ARM MAKO rebasado a `mako.py` de 0.116 (LSFG4/shaders 5.9 desactivados en ARM, motor 5 ARM 5.0.0 intacto).

- **v0.111.0** (release `panel-de-control-v0.111.0`, publicada el 2026-12-16 19:07), re-vendorizada el 17/12; parche ARM MAKO rebasado a `mako.py` 0.111.0 (shaders vkBasalt no disponibles en la build ARM Ken5998 v5.0.0; se mantiene motor 5/ARM). Trae instalación automática de mods de escalado y parámetros de Steam, más escaladores y arreglos de mando/ventilador/pantalla.
- **v0.110.0** (release `panel-de-control-v0.110.0`, publicada el 2026-12-15 18:12), re-vendorizada el 16/12; parche ARM MAKO aplica limpio sobre `mako.py` 5.5.0.
- **v0.109.1** (release `panel-de-control-v0.109.1`, publicada el 2026-12-13 23:24), re-vendorizada el 14/12 desde `Panel.de.Control.zip`; incluye 0.109.0 (HUD v2 con FPS y temperaturas) y 0.109.1 (fix Cromo/`artifact_too_large` y temas). Parche ARM MAKO rebasado a `mako.py` 5.5.0: se mantiene el Renderer 5.0.0 arm64 y el resto de deltas.

Plugin upstream: https://github.com/Hooandee/panel-de-control

## Versión vendida

- **v0.106.0** (release `panel-de-control-v0.106.0`, publicada el 2026-12-08), re-vendorizada el 09/12 desde `Panel.de.Control.zip`; el parche ARM MAKO sigue aplicando limpio y se mantiene el Renderer 5.0.0 en ARM.
- **v0.105.0** (release `panel-de-control-v0.105.0`, publicada el 2026-12-07), re-vendorizada el 08/12 desde `Panel.de.Control.zip`; `mako.py` no cambia respecto a 0.104, así que el parche ARM MAKO sigue aplicando limpio y se mantiene el Renderer 5.0.0 en ARM.
- **v0.102.0** (release `panel-de-control-v0.102.0`, publicada el 2026-12-02), re-vendorizada el 04/12 desde `Panel.de.Control.zip`; parche ARM MAKO rebasado a `mako.py` 0.102.0 (upstream ya va por Renderer 5.5.0 x86; en ARM se mantiene 5.0.0).
- **v0.101.1** (release `panel-de-control-v0.101.1`, publicada el 2026-12-01; commit `a6075eb`
  del 02/12), re-vendorizada el 02/12 desde `Panel.de.Control.zip`. Sin delta propio de
  `hdr=True` (upstream ya lo trae); el parche ARM de MAKO se ha rebasado al nuevo `mako.py`.
- **v0.96.0** (release `panel-de-control-v0.96.0`, publicada el 2026-11-25), re-vendorizada el
  26/11. Ya traía `hdr=True` en `ayn_odin3` (PR #947 mergeado) y el arreglo del frontend
  (`DFL.staticClasses.Title` ya no existe), así que los dos parches locales anteriores son
  **no-op** y se mantienen solo como red.

## Parche local: MAKO en aarch64 (`upscalers/mako.py`)

Upstream solo conoce el Renderer **x86_64** y rechaza instalar en ARM (`mako_arch`). El parche
(`overlay/usr/share/pocknix/patches/panel-de-control-arm64-mako.patch`) añade:

- `VERSION5_ARM = "5.0.0"` y `ASSET5_ARM` → `MAKO-Renderer-v5.0.0-linux-arm64.tar.gz` de
  `Ken5998/mako-arm64` (v0.1.0, sha256 `3bace05d…`), la build comunitaria del Renderer. El
  upstream x86 ya va por 5.5.0; en ARM se fija 5.0.0 para que `_prepare_fg` (5.5+) no se
  dispare (el `mako-cli` arm64 5.0.0 no necesita ese warm-up).
- `PAYLOAD5_ARM` → sin `lib32/` ni `VkLayer_MAKO_render.x86.json` (en ARM hay un único JSON) y
  con `lib/libmako-render-scaling.so`.
- En ARM: `supported` incluye aarch64, el motor por defecto es el **5** (el 4 no existe para
  ARM), los perfiles con `engine=4` se leen como 5 y `install()` ignora la línea 4.

El plugin **se autoactualiza**, así que `overlay/usr/local/bin/pocknix-panel-control-patch`
re-aplica este parche (idempotente, con backup `.orig-arm64`) además de los dos anteriores.


- **v0.82.1** (release `panel-de-control-v0.82.1`, publicada el 2026-11-03), actualizada el 4/11
  desde `Panel.de.Control.zip`. Incluye la sección Ambiente (fondos/música/radio), cola de
  reproducción, enlaces por QR, arreglo de caída con Steam beta, cierre de juegos colgados y
  que los temas recuerden sus ajustes. El `hdr=True` de `ayn_odin3` ya está upstream.
- **v0.70.1** (release `panel-de-control-v0.70.1`, publicada el 2026-10-14),
  descargada del asset `Panel.de.Control.zip`.
- Versión anterior en la imagen: **v0.66.0** (copia del 2026-10-12).
- El salto incluye el soporte del **AYN Odin 3** (`b0b7d612 feat(arm): support the
  AYN Odin 3 on Armada`, 2026-10-13) y nuevos ficheros: `py_modules/remote_access.py`,
  `py_modules/display/input_wake.py`, `py_modules/display/screen_sleep.py` y los binarios
  `bin/dropbear-*`.

## Parche local de pocknix (temporal)

`py_modules/device_profiles.py`, perfil `ayn_odin3` → se añade `hdr=True`:

```python
    DeviceProfile("ayn_odin3", "AYN Odin 3", "Snapdragon 8 Elite", "qualcomm",
                  1, 6, 10, 10, dt_compatible=("ayn,odin3",), experimental=True,
                  panel="oled", hdr=True, arch="arm"),
```

- **pocknix: `hdr=True` en `ayn_odin3` (PR #947 a Hooandee, pendiente de merge)**.
- El perfil `ayn_thor` **NO** se toca.
- En la v0.70.1 este perfil viene **sin** `hdr=True` (el PR #947 aún no está mergeado),
  así que la edición es necesaria.
- **Cómo revertirlo**: al re-vendorizar una release que ya traiga `hdr=True` en
  `ayn_odin3`, esta edición deja de ser necesaria (no duplicar `hdr=True`).

## Re-aplicado automático en el dispositivo (16/10/2026)

Este plugin es el único que **se autoactualiza** desde GitHub (botón en el QAM →
`py_modules/self_updater.py`), y cada release **borra** el `hdr=True` de la copia
instalada en `/home/deck/homebrew/plugins/Panel de Control/`. Para no depender de que
nadie lo repare a mano, el paquete **`pocknix-system-overlay`** instala un script
(`/usr/local/bin/pocknix-panel-control-patch`) + una unidad `.path` que vigila
`device_profiles.py` + un `.service` (al boot) + un `.timer` (cada 15 min) que **re-aplican
`hdr=True` de forma idempotente y robusta (AST, no `sed`)**.

- Ficheros del centro: `overlay/usr/local/bin/pocknix-panel-control-patch`,
  `overlay/etc/systemd/system/pocknix-panel-control-patch.{service,path,timer}`.
- Documentación completa: `docs/PANEL-CONTROL-HDR-PATCH-20261016.md`.
- **Solución definitiva**: el PR #947 a Hooandee (cuando se mergee y salga en release, el script
  queda como no-op).

## Cómo actualizar (procedimiento, 25/10/2026)

Datos del 02/12: vendemos **v0.101.1** (01/12).
**Ya no llevamos delta propio**: nuestro parche `hdr=True` en el perfil `ayn_odin3` entró en
upstream (PR #947, **mergeado el 17/10**; `main` lo tiene). O sea, actualizar = sustituir.

```bash
cd <repo>/pocknix-odin3-support
V=panel-de-control-v0.101.1    # <- el que diga tools/check-hooandee.sh
curl -L -o /tmp/pdc.zip "https://github.com/Hooandee/panel-de-control/releases/download/$V/Panel.de.Control.zip"
rm -rf packages/pocknix-decky/panel-de-control
mkdir -p /tmp/pdc && unzip -q -o /tmp/pdc.zip -d /tmp/pdc
cp -a "/tmp/pdc/Panel de Control/." packages/pocknix-decky/panel-de-control/
echo "$V" > packages/pocknix-decky/panel-de-control/VENDORED
# el zip NO trae NOTES.pocknix.md: recuperarlo de git
git checkout -- packages/pocknix-decky/panel-de-control/NOTES.pocknix.md
```

Después: **bump de `pkgrel`** en `packages/pocknix-decky/PKGBUILD`, `tools/sync-to-os.sh`,
`make packages PKG="pocknix-decky"`, `stage-shared` + `publish-shared`.
**Comprobar antes** que upstream no cambió `plugin.json` de forma incompatible (api_version 1) y
que `flags` sigue llevando `root`.

Vigilancia: `tools/check-hooandee.sh` (enganchado a `check-upstream-daily.sh`), que compara
`VENDORED` con el último release y marca `<<< ACTUALIZAR`.

## 0.119.1 (re-vendorizado 27/12/2026)

- Actualizado desde `panel-de-control-v0.119.0` a `panel-de-control-v0.119.1`
  (release 26/12/2026, asset `Panel.de.Control.zip`).
- Upstream toca 46 ficheros respecto a 0.119.0: `main.py`, `dist/index.js`,
  `package.json`, `bin/ryzenadj`, recetas de juegos, `shared/upscalers/catalog.json`,
  contrato analytics y multiples modulos py (`auto_tdp`, `device_profiles/quirks`,
  `fans/*`, `hud_v2/*`, `kiosk/native/*`, `tdp/*`, `upscalers/*` incluido `mako.py`,
  `self_updater.py`, `journal.py`, `pdc_report/collector.py`, `product_analytics.py`,
  accesorios JSAUX Pixel). Ficheros nuevos upstream: `py_modules/plugin_copies.py`
  y `py_modules/accessories/jsaux_pixel/sleep_guard.py`.
- `py_modules/upscalers/mako.py` CAMBIA en 0.119.1 (a diferencia de 0.118.1->0.119.0),
  pero el parche ARM MAKO de runtime (`overlay/usr/share/pocknix/patches/panel-de-control-arm64-mako.patch`)
  aplica limpio (`patch -p1 --forward --dry-run`, hunks con offsets, sin rechazos).
- Anclajes del script `pocknix-panel-control-patch` verificados en 0.119.1:
  hook power bridge en `main.py` (`_recover_tdp_startup_state` + `_probe_tdp_backend`,
  1 ocurrencia), coercion 4->5 al guardar perfil en `mako.py` (ancla `ENGINE4_OLD`,
  1 ocurrencia) y bloqueo auto-updater MAKO en ARM en `service.py:refresh_engine`
  (ancla `AUTOUPD_OLD`, 1 ocurrencia). Ninguno presente de antemano.
- No se empaqueta MAKO upstream x86_64; el Renderer arm64 5.0.0 de Ken5998 lo
  instala el propio plugin y el parche de runtime se reaplica tras autoupdate.
