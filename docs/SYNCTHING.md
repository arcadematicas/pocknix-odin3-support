# Syncthing en CalvOS

Syncthing sincroniza **partidas y configuraciones pequeñas** entre la Odín y el PC. No está pensado
para mover juegos enteros ni para sincronizar cachés de shaders.

## Servicio

El paquete `syncthing` corre como servicio de sistema por usuario:

- Odín: `syncthing@deck.service`
- PC: `syncthing@<usuario>.service`

El panel escucha solo en `http://127.0.0.1:8384/` y no se expone a la red. Para abrirlo desde otro
equipo, usa RustDesk, SSH con túnel o el navegador local.

## CLI

`pocknix-syncthing` (paquete `pocknix-tools`):

```text
pocknix-syncthing status     # installed, state, active, user, id, url
pocknix-syncthing install    # instala el paquete (root)
pocknix-syncthing on|off     # habilita/deshabilita el servicio (root)
pocknix-syncthing open       # abre el panel local
pocknix-syncthing id         # muestra el ID del dispositivo
```

`calvos-welcome` lo ofrece como servicio opcional en la página **Servicios** y `pocknix-tools` lo
añade al menú de mantenimiento.

## Carpetas

La configuración inicial de CalvOS sincroniza:

- `rebirth-user`: `user/` de Super Metroid Rebirth.
- `deckstation-saves`: `/opt/deckstation/saves` en la Odín y la carpeta equivalente de DeckStation
  en el PC.
- `wwhd-states` y `wwhd-user`: partida y savestates de Wind Waker HD. Se configuran en un solo
  sentido, Odín -> PC: la Odín es `sendonly` y el PC `receiveonly`. Así una partida más reciente de
  la Odín no puede ser sobrescrita por una copia vieja del PC. El PC guarda una copia de seguridad
  de sus datos anteriores antes de recibir los de la Odín.

Las carpetas se comparten desde el panel de Syncthing. No compartas la biblioteca completa de
juegos. Para partidas de emuladores o juegos que no estén en DeckStation, añade solo la carpeta de
saves concreta.

## Conflictos

Activa versionado escalonado (30 días) en las carpetas compartidas. Si el mismo juego se abre en las
dos máquinas, Syncthing puede crear `.sync-conflict-*`; cierra el juego antes de cambiar de equipo.
