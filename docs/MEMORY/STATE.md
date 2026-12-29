## 29/12/2026 (cierre 2) — apps x86 en el escritorio: thunk GL de FEX empaquetado (BSP 83)

- **Objetivo de Fransis**: ejecutar cualquier app x86 (ELF, AppImage) en el escritorio sin tocar nada, máxima compatibilidad.
- **Implantado y verificado en la Portal** (detalle en `docs/FEX-THUNKS-X86-20261229.md`):
  - binfmt_misc (ELF x86/x86_64) → `/usr/lib/pocknix/fex-run` (wrapper estático aarch64 `fex/fex-run.c`: `LD_PRELOAD=libgcc_s.so.1:libstdc++.so.6` para los guest thunks, quita el argv0 duplicado de binfmt flag `P`) → `/usr/bin/FEX`. Override en `/etc/binfmt.d/FEX-x86*.conf` (systemd-binfmt); `/usr/lib/binfmt.d` restaurado a fex-emu.
  - `pocknix-fex-thunks` (python idempotente) + `pocknix-fex-thunks.service` (enabled, oneshot): `Config.json` `ThunksDB.GL=1` y overlay GL (y drm) de `ThunksDB.json` ampliado a `/usr/lib`, `/usr/lib32`, multiarch y pressure-vessel.
  - Solo GL: Vulkan thunk = SIGSEGV (vulkaninfo/vkcube); drm thunk rompe el ICD x86 de Turnip (`drmModeFreePropertyBlob`). Vulkan sigue por Turnip x86 26.2.4; GL por Mesa 26.3.2 del host (Adreno 830). `glxgears` 60 fps. AppImage x86 (appimagetool) OK con FUSE. Apps con libGL propia: no se interceptan (rutas exactas del overlay). Guest thunks restaurados a los originales (el wrapper aporta el preload).
- **Empaquetado/publicado**: `pocknix-bsp-sm8750 0.2.0-83` (R2 `sm8750`, delta +1 -1; centro y next BSP alineados), `packages/soc/fex-emu/Config.json` con GL=1. fex-emu no se reconstruyó.
- Pendiente: commit/push de árboles; prueba de Fransis con un recomp/app x86.

