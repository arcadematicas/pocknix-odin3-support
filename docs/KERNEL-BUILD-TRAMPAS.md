# Trampas del build del kernel (sm8750)

Recogidas a lo largo del tiempo; la última, del 30/11/2026.

## 1. `make packages` NO compila el kernel

`packages/soc/linux-pocknix-sm8750` solo **empaqueta** lo que hay en
`build/kernel/<soc>/out/`. Si cambias parches o DTS y lanzas `make packages`, el paquete sale con
los binarios viejos y no te enteras.

**Orden correcto**: `make kernel` → `make packages PKG=linux-pocknix-sm8750`.

## 2. Los `.patch.disabled` no siempre se quitan del árbol

Los stacks de parches son *overlays*: `rsync` no borra. Renombrar un parche a `.patch.disabled`
en el centro no garantiza que desaparezca del árbol de compilación. Comprobarlo **en el fuente
compilado**, no en el log. `tools/check-sync.sh` avisa con `STALE` si queda alguno.

Consecuencia vista el 30/11: el kernel `7.2.15-8` ("suspend-safe") tenía el **mismo binario** que el
`7` — los parches nunca se fueron. Comparar `md5sum boot/Image` de los paquetes lo delata.

## 3. `rsync` 3.5 + symlink del usuario + root = ELOOP

```
refusing to follow a symlink owned by an untrusted user
rsync: [Receiver] change_dir#1 ".../build/kernel/.../arch/arm64/boot/dts/" failed:
       Too many levels of symbolic links (40)
```

`build/kernel` (y `build/image`, `stage`, `cache`, `base-mirror`) son **symlinks de `fransis`** a
`/run/media/fransis/ROMS16TB/calvos-archivo/...`. Cuando `make kernel` corre como root, rsync 3.5
se niega a atravesar un symlink cuyo dueño no es root y lo reporta como ELOOP.

**Arreglo** (30/11/2026):

```bash
for l in $(find pocknix-os/build -maxdepth 1 -type l); do sudo chown -h root:root "$l"; done
```

El `-h` cambia el dueño del enlace, no del destino. Tras eso `make kernel` pasa de `install_dts`.

## 4. `rsync -a` conserva el mtime y `make` no recompila

Si copias un `.dtsi` a mano con `rsync -a`, el fichero llega con la fecha vieja y `make` puede
considerar el `.dtb` más nuevo y **no rehacerlo**. Tocar el fichero (`touch`) o borrar el `.dtb`
antes de recompilar.

## 5. `build/kernel/.../out` es lo que manda

Antes de dar por bueno un kernel, mirar `out/dtbs/*.dtb` y `out/Image` (fechas y `md5sum`), y
comparar con el paquete. El 30/11 el `out` era del 26/11 y el paquete "nuevo" salió idéntico.
