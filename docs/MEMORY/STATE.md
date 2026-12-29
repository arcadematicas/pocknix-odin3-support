## 29/12/2026 (cierre 3) — audio de apps x86: SDL_AUDIODRIVER=pulseaudio en el wrapper (BSP 84)

- Fransis probó Conker y Minish Cap (copiados de /opt/decomps a /opt/wproton/games) desde el escritorio: arrancan bien con el GL thunk, pero **sin sonido**. Log de Conker: `[audio] SDL_OpenAudioDevice failed: Pipewire: Failed to connect stream` (SDL2 x86 elige el backend pipewire y la libpipewire x86 del rootfs no conecta). Con `SDL_AUDIODRIVER=pulseaudio` (pipewire-pulse del host, `paplay` x86 funciona vía `/run/user/1001/pulse/native`) no da error.
- **Arreglo**: `fex/fex-run.c` pone `SDL_AUDIODRIVER=pulseaudio` si el entorno no lo fija. BSP **0.2.0-84** construido, instalado en la Portal (Conker de nuevo: solo `[frontend] SDL 2.32.60`, sin error de audio) y **publicado en R2 sm8750** (+1 -1). Copias en `/opt/wproton/games`: ConkerRecompiled (2.1G), CrashBandicoot_Linux_v1.6.1 (717M), minish cup (263M, AppImage x86).
- Pendiente: confirmar sonido Fransis.

