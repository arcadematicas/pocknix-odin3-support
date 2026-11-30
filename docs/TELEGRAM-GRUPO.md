# Grupo de Telegram de CalvOS

Grupo: https://t.me/+Pz1kfKX8UZs0OWE0
Uso: diario/changelog del proyecto y publicación de builds oficiales.

## Datos ya configurados (30/11/2026)

| | |
|---|---|
| Bot | **@c4lv0sbot** (admin del grupo, creado con @BotFather) |
| `chat_id` | `-1003987878953` |
| Tema del foro | **84 = changelogs** (`CALVOS_TG_THREAD=84`) |
| Config | `~/.config/calvos-telegram.env` (chmod 600) en portátil y en el PC |

Publicar:

```bash
tools/calvos-tg.sh --diario "texto"        # va al hilo de changelogs
tools/calvos-tg.sh -f build.img.zst "..."  # adjunta la build
```

Funciona desde los dos equipos. Pendiente: engancharlo a `make publish-image` para que la build se
anuncie sola.

## Dos cosas distintas

| Necesidad | Quién lo hace |
|---|---|
| Controlar quién entra (captcha, antispam) | un bot de moderación (ajeno, tipo Rose/Shieldy) |
| Publicar builds y entradas de changelog | **nuestro bot** `calvos-tg` (token propio) |

No conviene usar el bot de `opencode` para esto: ese va por webhook y `getUpdates` fallaría.

## 1. Bot de CalvOS (para publicar)

Solo lo puede crear Fransis, porque hace falta su cuenta de Telegram:

1. Hablar con **@BotFather** → `/newbot` → nombre `CalvOS` → usuario, p. ej. `calvos_bot`.
2. Copiar el token (`123456789:AA...`).
3. Añadirlo al grupo **como administrador** (o al menos como miembro con permiso de enviar).
4. Guardar el token:

```bash
install -d ~/.config
cat > ~/.config/calvos-telegram.env <<'ENV'
CALVOS_TG_TOKEN=123456789:AA...
ENV
chmod 600 ~/.config/calvos-telegram.env
```

5. Escribir cualquier cosa en el grupo y sacar el `chat_id`:

```bash
tools/calvos-tg-chat.sh        # imprime "-100..." | supergrupo | CalvOS
```

Añadirlo al mismo fichero como `CALVOS_TG_CHAT=-100...`.

## 2. Publicar

```bash
tools/calvos-tg.sh "texto"
tools/calvos-tg.sh --diario "kernel 7.2.15-12: audio 0087+0088 y DTB HBR3"
tools/calvos-tg.sh -f salida/pocknix-odin3-sd.img.zst "build 2026-11-30"
echo "texto" | tools/calvos-tg.sh
```

`--diario` antepone la fecha. `-f` adjunta un documento (para las builds, el `.zst` o un
`SHA256SUMS`).

Pendiente de engancharlo a `make publish-image` para que la build se anuncie sola.

## 3. Captcha / control de entradas

Rose (@MissRose_bot) es el estándar para moderación (warns, reglas, federaciones, antiflood), pero
el captcha no es su punto fuerte. Para la puerta de entrada, mejor uno dedicado:

| Bot | Captcha | Extra |
|---|---|---|
| **@Shieldy_bot** | botón "I'm human" con tiempo límite | antispam y antirraid; el más simple de configurar |
| **@TheGuardianBot** | captcha con botones + modo noche | antiraid, purga, bien mantenido |
| **@GroupHelpBot** | captcha clásico | todo en uno, más pesado |

Receta recomendada: **Shieldy** para el captcha + **Rose** para lo demás.

1. Añadir `@Shieldy_bot` al grupo como **administrador** con *Ban users* y *Delete messages*.
2. En el grupo: `/shieldy_on` y seguir el menú del bot en privado (tiempo, acción: ban/kick).
3. Añadir `@MissRose_bot` como admin y configurar `/setwelcome`, `/setrules`, `/setflood`.
4. Activar en el grupo *Group Settings → Permissions*: nadie invita salvo admins, si se quiere cerrar
   del todo la entrada por invitación.

Ojo: el enlace `t.me/+...` es una invitación privada; cualquiera con el enlace entra y pasa por el
captcha. Si quieres control total, usa *Approve new members* del grupo (Telegram nativo) además.
