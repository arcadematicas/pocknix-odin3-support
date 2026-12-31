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
| 2026-11-27 | Peanuts (igawa6) | https://github.com/igawa6/peanuts-native/pull/130 | PR | open · 16 comentarios · 09/12 · **0.2.0 ya salió, solo APK** | ellos | Revisión de `davdxpx` terminada; falta decisión de `igawa6` sobre el host Linux. `Peanuts Native 0.2.0` no trae Linux ARM64; no cambiar Odin a APK. Esperar PR. |
| 2026-11-28 | RustDesk | https://github.com/rustdesk/rustdesk/issues/17301 | Issue | open · 0 comentarios · 28/11 | ellos | Abierto con stack y evidencia; el `.deb` es el workaround (paquete `calvos-rustdesk` 1.5.3-3). |
| 2026-09 | ArmadaOS | https://github.com/armada-os/armada/issues/402 | Issue | **closed** (resuelto) | hecho | Nada; referencia de la carga de batería. |
| 2026-11-28 | SymphonyRecomp | https://github.com/BlackLabelHQ/SymphonyRecomp/issues/178 | Issue | **closed** · 1 comentario · 28/11 | hecho | `flafmg`: fuera de alcance (no está pensado para ARM/móvil), `shadermod` ya va integrado y hay que quitarlo, y el log no les sirve (quieren imagen). Opcional: reprobar sin `shadermod` con GL core 3.3/2.1. |
| 2026-11-28 | ReTri (peiikai) | https://github.com/peiikai/ReTri/issues/143 | Issue | open · 8 comentarios · **30/11 17:50 · save adjunto en GitHub** | ellos | `--load-save 1` permitió las 10 pruebas: 5 con `PCORE=0` + 5 sin, **0 cuelgues** (60 fps, 3.880-4.245 frames). Save adjuntado por Fransis (GitHub no acepta adjuntos por API). Preguntado qué escenario lo hace más probable (sesión larga, zona, input) para otra tanda. |
| 2026-11-28 | Peanuts (igawa6) | https://github.com/igawa6/peanuts-native/issues/7 | Issue (referencia) | **closed** (v0.1.1) | hecho | EoW crasheaba sin las fuentes de consola. Resuelto en CalvOS con `calvos-peanuts-firmware` (paquete `calvos-peanuts 0.1.0-3`) + guía `docs/guias/PEANUTS.md`. |
| 2026-11-28 | Peanuts (igawa6) | https://github.com/igawa6/peanuts-native/issues/103 | Issue | open · 9 comentarios · 29/11 | **nosotros** | `igawa6` descarta save y GPU: es espera interna. **0.1.10** trae `DM_STALL_DUMP=12` (página del juego › Advanced › Extra environment). Cuando salga: reproducir, esperar 1 min, `Storage › Share log…` y adjuntar. |

| 2026-12-04 | Zelda 3 HD (ghost19880) | https://github.com/ghost19880/zelda3/pull/2 | PR | open · 3 comentarios · 03/12 · pendiente review | ellos | Revisar el shader CRT MIT y el selector; no tocar hasta que conteste. Release del fork publicada y comentada en #6. |
| 2026-12-04 | Zelda 3 HD (ghost19880) | https://github.com/ghost19880/zelda3/issues/6 | Issue | **closed** · 2 comentarios · 04/12 | hecho | Propuesta de RA local; cerrado. No insistir. |
| 2026-12-04 | Zelda 3 HD (ghost19880) | https://github.com/ghost19880/zelda3/issues/7 | Issue | open · upstream mergió el zoom (31/12) | ellos | Upstream implementó el zoom del mapa en master (872626a, c8149de, 2adb0c1 → 75e5a0c); ya lo tenemos en linux-hd-ra-local vía merge ea9a29f. Sin acción; esperar cierre upstream, no insistir. |
| 2026-12-05 | Zelda 3 HD (ghost19880) | https://github.com/ghost19880/zelda3/pull/8 | PR | **closed (no merge)** · 3 comentarios · 09/12 | hecho | Rumble ampliado y volumen MSU independiente, rebasado sobre `b9e94a0`; cerrado sin integrar. No insistir. |
| 2026-12-03 | Zelda 3 HD (ghost19880) | https://github.com/ghost19880/zelda3/pull/3 | PR | **closed** (no merge) · 1 comentario · 03/12 | hecho | Referencia de los scripts de build Linux; cerrado. |
| 2026-12-03 | Zelda 3 HD (ghost19880) | https://github.com/ghost19880/zelda3/pull/4 | PR | **closed** (no merge) · 1 comentario · 03/12 | hecho | Fix de 60 Hz/VSync integrado por otra vía; cerrado. |
| 2026-12-03 | Zelda 3 HD (ghost19880) | https://github.com/ghost19880/zelda3/pull/5 | PR | **closed** (no merge) · 2 comentarios · 03/12 | hecho | MSU: comentario con el pack/config; cerrado. |
| 2026-12-31 | Zelda 3 HD-2D (promptnpray) | https://github.com/promptnpray/zelda-a-link-to-the-past-3d-remaster/issues/21 | Issue | open · 0 comentarios · 31/12 | ellos | Ofertados nuestros aportes sobre `hd2d-merge` (`arcadematicas/zelda3`, `ddb358d`): RA local, rewind, cheats, items X/L/R + inventario 6 columnas, aspecto/>60 Hz, traducciones kTexts. Esperar respuesta; si quieren, separar PRs (RA primero). |
| 2026-12-27 | FF6 HD-2D (saieno) | https://github.com/saieno/FF6-HD2D/issues/19 | Issue | open · 0 comentarios · 27/12 | ellos | Pedido: textos/traduccion externa sobre la ROM USA 1.0 (la traduccion ES se detecta como modified -> HD-2D parcial) + build Linux aarch64. Otros piden lo mismo: #34 ES, #35 FR, #36 DE, #22/#47 hacks. Sin respuesta. |

| 2026-11-11 | TOTK PC Recomp | https://github.com/valentderah/totk-pc-recomp/issues/492 | Issue | open · 6 comentarios · 11/11 | ellos | Build Linux aarch64; esperar respuesta del autor. |
| 2026-12-02 | Hooandee (panel) | https://github.com/Hooandee/panel-de-control/issues/1259 | Issue | open · 0 comentarios · 12/11 | nosotros | Feature de conector externo; falta seguimiento. |
| 2026-09-14 | Pocknix (shuuri) | https://github.com/shuuri-labs/pocknix-os/issues/54 | Issue | **closed** · 11 comentarios · 04/12 | hecho | Odin 3 + kernel Adreno; integrado en el soporte oficial de Pocknix. |
| 2026-10-22 | Pocknix (shuuri) | https://github.com/shuuri-labs/pocknix-os/pull/135 | PR | **merged** · 10 comentarios · 09/12 · beta `v0.5.0-odin3-beta.1` | hecho | Beta para Odin 3 publicada; probar en SD nueva y reportar en #217. Nuestro árbol lleva su propia base y no se ha mergeado. |
| 2026-12-09 | Pocknix (shuuri) | https://github.com/shuuri-labs/pocknix-os/pull/211 | PR | **merged** · 4 comentarios · 09/12 | hecho | Flip 2: apaga gamepad MCU/LEDs en s2idle y sube kernel sm8250 a 21. Especifico de Flip 2; no afecta a Odin ni al kernel RP5 que llevamos. |
| 2026-10-03 | Pocknix (shuuri) | https://github.com/shuuri-labs/pocknix-os/issues/92 | Issue | open · 1 comentario · 03/10 | ellos | BTF/DWARF del kernel; esperar. |
| 2026-09-09 | ROCKNIX | https://github.com/ROCKNIX/distribution/pull/2840 | PR | open · 2 comentarios · 09/09 | ellos | Bypass charging SM8750; esperar. |
| 2026-10-21 | ArmadaOS | https://github.com/armada-os/armada/issues/766 | Issue | open · 0 comentarios · 21/10 · release 20261109 ya activa micrófono Odin 3 | nosotros | Verificar si sigue el fallo; si no, cerrar o comentar que la release lo resuelve. |
| 2026-12-11 | ArmadaOS | https://github.com/armada-os/armada/issues/989 | Issue | open · 0 comentarios · 11/12 | ellos | Odin 3 Portal: DTB `odin3portal` sin `cdsp`/`cdsp.mbn`; NPU/Vela no arranca. Comprobar al recibir la Portal y comparar con DTB `odin3`. |
| 2026-10-29 | Moonlight | https://github.com/moonlight-stream/moonlight-qt/issues/2081 | Issue | open · 1 comentario · 29/10 | ellos | HDR ARM; esperar. |
| 2026-09-22 | Proton Salkim | https://github.com/nanomatters/proton-salkim/issues/61 | Issue | open · 0 comentarios · 22/09 | ellos | Builds ARM64; esperar. |

| 2026-12-13 | Pocknix (shuuri) | https://github.com/shuuri-labs/pocknix-os/issues/217#issuecomment-7669565498 | Comment | open · 1 comentario (nuestro) · 13/12 | ellos | Beta Odin 3: falta `/etc/steamos-oobe-image` y los stubs mandatory/initial; Steam salta la OOBE y pide login sin WiFi. Solución de nuestro árbol descrita; esperar respuesta. |

## Vigilancia Qualcomm / Snapdragon (17/12/2026)

- **Chivato diario**: `tools/check-qualcomm.py` (`vigilar-qualcomm.timer`, 09:20;
  Telegram; estado en `~/.local/share/watch-qualcomm/state.json`).
- **GitHub**: `qualcomm-linux/{kernel,kernel-topics,kernel-config,meta-qcom,pkg-mesa,kgsl,video-driver,trusted-firmware-a,optee_os}` y `qualcomm/{fastrpc,qcom-usb-kernel-drivers}`.
- **CodeLinaro**: `clo/la/kernel/msm-5.15` (ramas nuevas/relevantes) y grupo `clo/la/kernel` (proyectos nuevos).
- Detalle y criterios: `docs/QUALCOMM-WATCH.md`.

## Vigilancia de chips SM8750 (Odin 3) / SM8250 (RP5) y Zaviya (26/12/2026)

- **Zaviya** (`hashtagbasit/Zaviya`, ex *Unofficial SteamOS-ARM-Port*): SteamOS para ARM con
  soporte de **SM8750 (Odin 3)** y **SM8250 (Retroid Pocket 5)**. Se siguen releases, issues
  abiertos y commits en `tools/check-upstream-daily.sh` (`zaviya_line`) y en
  `tools/check-upstream.sh` (sección 4 + sección 5 de vigilancia de chips).
- **Chivato SM8750 + SM8250**: `tools/check-upstream.sh` compara parches de ambos SoC contra
  ROCKNIX `next` (`devices/SM8750` y `devices/SM8250`) y los bloques `SM8750` / `SM8250` del
  `series` de armada; además lista **cualquier commit** de pocknix, ROCKNIX, armada o Zaviya que
  mencione SM8750/Odin 3/CQ8725S o SM8250/RP5/Retroid/Pocket 5 (kernel, paquetes, board/dts).
- **Waivers**: `tools/check-upstream.waived` incluye los 13 falsos positivos de armada SM8750
  (renombrados en nuestro árbol: 0038b→0038, 0049c→0049, 0081→2109, 0082→2603, 0083→2604,
  0084→2600, 0086→2602, 0087→2114-…-armada, 0088→2115-…-armada, 0089→2605; y 0533/0534/0535
  ya presentes en `kernel-next`).

## Novedades de distribuciones (11/12/2026)

- **ArmadaOS 20261109** — soporte de AYN Odin 3 Portal: pantalla OLED 60/120 Hz, táctil, audio,
  micrófono, mando, gyro, rumble, RGB, Wi-Fi/BT, USB-C/DP, límite de carga y suspensión. Es la
  referencia más completa para la Portal. Issue abierto: **#989** (cDSP/NPU).
- **Batocera 44** (`batocera-44`, 18/11) — fixes de Odin: 30 Hz con OpenABL 1.2, `rmtfs`/módem,
  apagado, barra de menú y Wi-Fi. Ver `docs/BATOCERA-44-ODIN3.md` y `docs/ODIN3-PORTAL.md`.
- **ROCKNIX 20261202** — imagen SM8750 para Ayn Odin3 y Konkr PF Elite; no lista la Portal.
- **Peanuts Native 0.2.0** (10/12) — release grande solo APK Android; el host Linux ARM64 sigue
  en el PR #130, sin merge.
- **Pocknix `v0.5.0-odin3-beta.1`** — beta de Odin 3; #217 sin reportes de usuarios.

## Tiendas de AppImages (revisar 28/11/2026)

- **metalmike17/appimage-vault** — https://github.com/metalmike17/appimage-vault: catálogo de
  AppImages (aarch64/x86). Tarea: ver qué sirve para la Odin (emuladores, herramientas), comparar
  con nuestra tienda (`calvos-appman` / `pocknix-decky` store) y valorar integrar el catálogo o
  sacar paquetes sueltos (`calvos-*`).

## Vigilancia: proyectos sin release Linux ARM64

| Fecha | Proyecto | Enlace | Qué buscamos | Estado hoy | Depende de | Siguiente acción |
|---|---|---|---|---|---|---|
| 2026-12-07 | ctrnative (zeranemesis) | https://github.com/zeranemesis/ctrnative | Host Linux/aarch64 o build ARM64 para CalvOS | Solo Windows x64 + APK Android ARM64 experimental; sin Linux. Usa picanative (WebGPU/D3D12 y Vulkan Android), MIT, requiere volcados propios | ellos | Revisar releases/commits; avisar si aparece host Linux ARM64, rama aarch64 o port comunitario. No empaquetar aún. |
| 2026-12-07 | picanative (zeranemesis) | https://github.com/zeranemesis/picanative | Backend WebGPU/Dawn con Vulkan en Linux ARM64 | D3D12 en Windows, Vulkan en Android; sin host Linux documentado | ellos | Seguir como dependencia de ctrnative; no empaquetar hasta que haya host Linux. |
