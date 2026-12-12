# OLED care en escritorio y modo juego

Estado: **12/12/2026**. El pixel refresher ya no depende de un único socket ni de
que Steam esté cerrado.

## Qué fallaba

1. **Escritorio:** `oled-care-daemon.py` lanzaba SDL con `WAYLAND_DISPLAY=wayland-0`
   escrito a mano. En la Portal el socket real es `wayland-1`, así que el refresco
   no abría ventana.
2. **CPU al 20 % y sin llegar nunca al timeout:** uno de los `/dev/input/event*`
   se recreó (gamepad) y el daemon conservaba el fd del inodo borrado. `poll()`
   devolvía `POLLNVAL` sin parar; se contaba como actividad y el idle no llegaba.
3. **Modo juego:** el daemon se saltaba explícitamente cualquier proceso
   `steam`/`gamescope`. El timer de 4 h era la única vía y no cubría el idle.
4. **Ventana 1×1 en gamescope:** `SDL_WINDOW_FULLSCREEN_DESKTOP` sin window
   manager deja el renderer en 1×1. Además, gamescope no compone una ventana X11
   normal: hay que marcarla como `GAMESCOPE_EXTERNAL_OVERLAY`.

## Implementación

- **`/usr/local/bin/oled-refresher-run`** (nuevo): descubre la sesión real
  (`/run/user/<uid>/wayland-*` o `gamescope-*`), elige el compositor visible,
  lanza SDL como el usuario `deck` y actualiza `/run/pocknix/oled-care.json`.
  Usa `flock` para no solapar refrescos.
  - Escritorio: Wayland (`wayland-1`, no hardcodeado); X11 como respaldo.
  - Modo juego: Xwayland de gamescope (`DISPLAY=:0`); Wayland de gamescope como
    respaldo.
- **`oled-refresher`**: ventana borderless 1920×1080, creada oculta y marcada
  con `GAMESCOPE_EXTERNAL_OVERLAY` + `GAMESCOPE_NO_FOCUS` antes de mostrarla.
  También fija `_NET_WM_WINDOW_OPACITY` para forzar a steamcompmgr a recalcular
  la capa external-overlay.
- **`oled-care-daemon.py`**: ya no se salta Steam/gamescope. Refresca tras
  10 min sin input en ambos modos, salvo pantalla apagada, reproductor de medios
  conocido o (solo en escritorio) audio en reproducción. Corrige fds de input
  comparando inodo, no solo nombre.
- **`oled-refresher-auto`**: el timer de 4 h solo actúa si el estado confirma
  inactividad; nunca interrumpe una partida o un vídeo.
- **Panel de Control / Decky**: `run_refresher()` usa el helper compartido; el
  backend expone `lastError`, `lastMode`, `lastOrigin` y `lastActivity`.

## Pruebas hechas en la Portal

- Escritorio: `desktop-wayland`, salida 1920×1080, `count` incrementado.
- Modo juego real: `game-x11`, salida 1920×1080, propiedad
  `GAMESCOPE_EXTERNAL_OVERLAY=1` verificada con `xprop`.
- Daemon: CPU baja y estable (antes ~20 %), ya no conserva fds `(deleted)`.
- Auto: con `OLED_CARE_IDLE_SECONDS=3` refrescó solo tras el idle.

Pendiente: confirmar visualmente el destello sobre una partida real en modo
juego (la captura de gamescope no incluye la capa external-overlay).
