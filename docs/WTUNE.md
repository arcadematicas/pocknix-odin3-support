# WTune — reproductor de chiptunes en AppImage ARM64

**Estado:** 21/12/2026 · publicado en `[pocknix-shared]`.

- **Upstream:** <https://github.com/stshunz/WTune> etiqueta `v1.0.1` (GPL-3.0-only). Reproductor
  nativo (Rust + motores C/C++) de VGM/VGZ, SPC, SID, MOD/XM/IT, NSF, GBS, PSF/PSF2, Furnace,
  SC68, MDX, SNDH, WSR...; la ventana usa SDL3.
- **AppImage:** `WTune-1.0.1-aarch64.AppImage`, 38.107.656 B, sha256
  `699411f8ef0e52400131c4f05d14f9ff77f6113e670c18d9234a1e688b64929b`.
  - R2: <https://pub-fd47305874674bf597b27eb7f880e73b.r2.dev/wtune/1.0.1/WTune-1.0.1-aarch64.AppImage>
  - Incluye SDL3 y toda la clausura de bibliotecas ARM64 (47 `.so`, ~76 MB) dentro de
    `usr/bin/lib`; `AppRun` las añade a `LD_LIBRARY_PATH` y respeta `WTUNE_HOME`.
  - Runtime AppImage Type 2 oficial `runtime-aarch64` (continuo, commit `fedfad5`).
- **Paquete:** `wtune-bin 1.0.1-1` (`arch=aarch64`, depende de `fuse2`). Instala el AppImage en
  `/opt/pocknix/apps/wtune/WTune.AppImage`, lanzador `/usr/bin/wtune`, `.desktop` e icono.
  El lanzador fija `WTUNE_HOME=${XDG_DATA_HOME:-$HOME/.local/share}/wtune` para no escribir en `/opt`.
- **Pocknix Store:** `pocknix-store 0.1.0-10` añade `catalogue.d/wtune.conf` (sección Desktop mode)
  e icono. En el mismo lote se publicaron sus dependencias `pocknix-ui 0.1.0-3` y
  `calvos-appman 10.7-1` (no estaban aún en el repo live), más el propio `pocknix-store`.
- **Publicación:** firma `pocknix-repo@arcadematicas`; verificado por URL pública, base
  `pocknix-shared.db` (69 paquetes) y `gpg --verify` del paquete.
  `make stage-shared` se lanzó con `POCKNIX_STAGE_NOCHECK=1` porque el gate actual falla por
  deuda previa (base congelada sin `zenity`/`qt6-wayland`/`gst-plugin-pipewire` etc. y nombres
  nuevos sin meta raíz); se comprobaron a mano las dependencias de los 4 paquetes y son satisfacibles
  con base+ALARM extra.

## Receta de compilación (PC)

El árbol de trabajo quedó en `/home/fransis/wtune-arm` (fuentes en `src/WTune`; no se versiona el
binario en git, solo el AppImage en R2 y el PKGBUILD). Se compiló de forma cruzada en el PC con
`aarch64-linux-gnu-gcc/g++` 16.2 y el rootfs del chroot como sysroot:

- Dependencias ARM64: `libbinio 1.5` y `adplug 2.3.3` compiladas desde fuente; `libsidplayfp 2.5.1`
  desde su tarball de release (la 3.2.0 de Arch ARM rompe la API `ReSIDBuilder`/`play` de WTune),
  `libxmp 4.7.4`, `libgme 0.6.6` y `SDL3 3.4.22` extraídas de Arch ARM; el chroot aportó
  `libsndfile`, `libsamplerate`, `libopenmpt`, `libarchive`, `zlib`, etc.
- Rust: `CARGO_BUILD_TARGET=aarch64-unknown-linux-gnu` y wrapper de enlazado;
  `crates/wtune-core/build.rs` compila `chips/qsf.cpp` con `c++` del target (los scripts de build
  anfitriones se enlazan con `/usr/bin/gcc`).
- Motores: `engines/{midi,sc68,snsf,quattro,chips,retro,furnace,ps2}/build.sh` con el mismo
  toolchain; `wt-pmd` se compiló aparte con Cargo a `aarch64`.
- Empaquetado: `AppDir` + `mksquashfs -comp zstd -b 131072` + `cat runtime-aarch64 fs`; el
  `AppRun` es el de upstream más `LD_LIBRARY_PATH` y `WTUNE_HOME` configurable.
- Validación en qemu (antes de encender Portal): `--formats`, `--info`, `--seconds 1 --wav`,
  GUI con `SDL_VIDEODRIVER=dummy` y extracción del AppImage.
- **Validado en la Portal real (21/12/2026, Plasma Wayland)**: instalado `wtune-bin 1.0.1-1` +
  `pocknix-store 0.1.0-10` desde `[pocknix-shared]` (snapshot 0031); el Store muestra WTune en
  Desktop mode como instalado. `wtune --arcade` abrió ventana 1100x660 con render OpenGL, audio
  16 bits/estereo/44100 Hz, **mando Xbox 360 Controller** detectado (InputPlumber), reprodujo
  la demo QSound 9,2 s con **0 cortes de sonido** y peor vuelta de 6,90 ms; cierre limpio.
