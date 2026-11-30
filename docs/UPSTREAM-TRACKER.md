# Registro de upstream (UPSTREAM-TRACKER)

Aquí se anota **todo lo que tocamos en repositorios ajenos** (PRs, issues y comentarios) y lo que
tenemos **pendiente de tocar**. La columna **Depende de** separa lo que está esperando a otros de
lo que es acción nuestra; así no se confunde "abierto" con "pendiente de nosotros".

## Flujo de trabajo

1. **Se añade una fila al abrir o comentar algo** en un repo ajeno, con fecha, enlace, estado y
   **siguiente acción** (humana).
2. **`tools/upstream-tracker.py`** revisa todas las entradas a diario contra la API de GitHub y
   avisa por Telegram si cambia algo (estado, comentarios, `updated_at`). No edita este fichero.
3. **`Depende de`**: `ellos` = esperando su respuesta; `nosotros` = acción nuestra pendiente;
   `hecho` = cerrado/mergeado, se puede archivar.
4. **Regla permanente**: *todo* mensaje que mandemos a un repo/hilo ajeno (issue, PR, comentario,
   review, Bugzilla, foro, Discord) **entra en esta tabla el mismo día** y **no sale hasta que se
   cierre o se dé por resuelto**. Nada de "ya lo comenté y me olvido": si no está aquí, no existe.
   Fransis pierde la pista, así que el control es responsabilidad nuestra.
5. Estado a **29/11/2026, 22:50** (revisión manual con `--dry-run --report`; el estado local del
   script estaba vacío porque el notificador corre en la Odin).

| Fecha | Proyecto | Enlace | Tipo | Estado hoy | Depende de | Siguiente acción |
|---|---|---|---|---|---|---|
| 2026-09-14 | pocknix (shuuri-labs) | https://github.com/shuuri-labs/pocknix-os/pull/81 | PR | open · 8 comentarios · 12/10 | ellos | Esperar; si sigue parado en diciembre, un ping amable. No rebasar sin que lo pidan. |
| 2026-10-15 | MAKO (eugeniosegala) | https://github.com/eugeniosegala/MAKO/issues/60 | Issue | open · 7 comentarios · 19/11 | ellos | Comentar el estado ARM real (renderer Ken5998 en el panel, coerción 4→5, puente ppd) y dejar claro que no esperamos cambios del autor. |
| 2026-11-22 | SkywardRecomp | https://github.com/Ramasanjaya22/SkywardRecomp/issues/18 | Issue | **closed** (v0.8.3) | hecho | Nada; guardado como referencia (lo arreglaron tras nuestro reporte). |
| 2026-11-23 | SkywardRecomp | https://github.com/Ramasanjaya22/SkywardRecomp/issues/19 | Issue | open · 4 comentarios · 29/11 · **pidiendo cierre** | ellos | Comentado el 29/11 ([#issuecomment-7263954721](https://github.com/Ramasanjaya22/SkywardRecomp/issues/19#issuecomment-7263954721)): no reproduce con v0.8.2, warm y cold cache, 11.000 frames, 60 fps. Esperar a que lo cierren; si vuelve, reabrir con log y contador de frames. |
| 2026-11-27 | Panel de Control (Hooandee) | https://github.com/Hooandee/panel-de-control/pull/1524 | PR | open · 1 comentario (nuestro, `dc51f97`) · **CI verde** · 28/11 · **sin review** | ellos | Esperar review. El **puente ppd→TDP** irá en PR aparte. |
| 2026-11-27 | Peanuts (igawa6) | https://github.com/igawa6/peanuts-native/pull/130 | PR | open · 9 comentarios · 29/11 · **las 3 peticiones hechas** (`9b481f38`) | ellos | `titooo7` añadió pantalla **Firmware…**, `DM_FONT_DIR` y `docs/LINUX.md` (`libxcb-cursor0`, `DM_LANG`). `igawa6`: review tras **0.1.10**; `davdxpx` revisa la ventana. Probar la build cuando salga. |
| 2026-11-28 | RustDesk | https://github.com/rustdesk/rustdesk/issues/17301 | Issue | open · 0 comentarios · 28/11 | ellos | Abierto con stack y evidencia; el `.deb` es el workaround (paquete `calvos-rustdesk` 1.5.3-3). |
| 2026-09 | ArmadaOS | https://github.com/armada-os/armada/issues/402 | Issue | **closed** (resuelto) | hecho | Nada; referencia de la carga de batería. |
| 2026-11-28 | SymphonyRecomp | https://github.com/BlackLabelHQ/SymphonyRecomp/issues/178 | Issue | **closed** · 1 comentario · 28/11 | hecho | `flafmg`: fuera de alcance (no está pensado para ARM/móvil), `shadermod` ya va integrado y hay que quitarlo, y el log no les sirve (quieren imagen). Opcional: reprobar sin `shadermod` con GL core 3.3/2.1. |
| 2026-11-28 | ReTri (peiikai) | https://github.com/peiikai/ReTri/issues/143 | Issue | open · 6 comentarios · **30/11 10:05 · save enviado + pregunta** | **ambos** | `peiikai` descarta driver y t105/t106: lock de recurso del juego (timing) y reconoce el bug de fijar los hilos a **2 de 8 núcleos**. Enviado el **save** (https://files.catbox.moe/wwwiy5.zip, sha256 `d4dad7…`) y probado `LARECOMP_PCORE=0`: 60 fps, 3.288 frames, sin hang, pero `--play` se queda en la intro → **no carga partida**. Preguntado si hay flag/env para arrancar en un save; si no, hacer las 5 cargas a mano y reportar frecuencia. |
| 2026-11-28 | Peanuts (igawa6) | https://github.com/igawa6/peanuts-native/issues/7 | Issue (referencia) | **closed** (v0.1.1) | hecho | EoW crasheaba sin las fuentes de consola. Resuelto en CalvOS con `calvos-peanuts-firmware` (paquete `calvos-peanuts 0.1.0-3`) + guía `docs/guias/PEANUTS.md`. |
| 2026-11-28 | Peanuts (igawa6) | https://github.com/igawa6/peanuts-native/issues/103 | Issue | open · 9 comentarios · 29/11 | **nosotros** | `igawa6` descarta save y GPU: es espera interna. **0.1.10** trae `DM_STALL_DUMP=12` (página del juego › Advanced › Extra environment). Cuando salga: reproducir, esperar 1 min, `Storage › Share log…` y adjuntar. |

## Tiendas de AppImages (revisar 28/11/2026)

- **metalmike17/appimage-vault** — https://github.com/metalmike17/appimage-vault: catálogo de
  AppImages (aarch64/x86). Tarea: ver qué sirve para la Odin (emuladores, herramientas), comparar
  con nuestra tienda (`calvos-appman` / `pocknix-decky` store) y valorar integrar el catálogo o
  sacar paquetes sueltos (`calvos-*`).
