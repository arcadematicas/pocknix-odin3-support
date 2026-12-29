#define _GNU_SOURCE
#include <unistd.h>
#include <stdlib.h>
#include <string.h>
#include <stdio.h>

/* CalvOS: interprete binfmt para ELF x86/x86_64 -> FEX.
 * 1) Precarga libgcc_s/libstdc++ del guest: los guest thunks (libGL-guest.so...) los
 *    referencian sin declararlos como NEEDED (si no -> undefined symbol: _Unwind_Resume).
 * 2) binfmt_misc (flag P) entrega [interp, pathname, argv0_original, args...]; FEX cuando
 *    se ejecuta directamente espera [FEX, programa, args...], asi que se quita el duplicado.
 */
int main(int argc, char **argv) {
    const char *pre = "libgcc_s.so.1:libstdc++.so.6";
    const char *old = getenv("LD_PRELOAD");
    if (old && *old) {
        size_t n = strlen(old) + strlen(pre) + 2;
        char *buf = malloc(n);
        if (buf) { snprintf(buf, n, "%s:%s", old, pre); setenv("LD_PRELOAD", buf, 1); free(buf); }
    } else {
        setenv("LD_PRELOAD", pre, 1);
    }
    /* SDL2/SDL3 x86 eligen el backend de audio pipewire y en el guest falla
     * ("Pipewire: Failed to connect stream" con la libpipewire x86 del rootfs);
     * por pipewire-pulse (pulseaudio) va bien. Solo si el usuario no lo fija. */
    if (!getenv("SDL_AUDIODRIVER")) {
        setenv("SDL_AUDIODRIVER", "pulseaudio", 1);
    }
    if (argc > 2 && strcmp(argv[1], argv[2]) == 0) {
        /* layout binfmt con P: argv[2] es el argv[0] original duplicado */
        for (int i = 2; i < argc; i++) argv[i] = argv[i + 1];
        argc--;
    }
    if (argc > 0) argv[0] = "/usr/bin/FEX";
    execv("/usr/bin/FEX", argv);
    perror("pocknix-fex-run: execv /usr/bin/FEX");
    return 127;
}
