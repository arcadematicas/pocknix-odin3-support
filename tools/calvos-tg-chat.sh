#!/bin/bash
# Averigua el chat_id del grupo tras añadir el bot y escribir algo en el grupo.
set -uo pipefail
ENV="${CALVOS_TG_ENV:-$HOME/.config/calvos-telegram.env}"
. "$ENV"
[ -n "${CALVOS_TG_TOKEN:-}" ] || { echo "falta CALVOS_TG_TOKEN" >&2; exit 2; }
curl -s -m 30 "https://api.telegram.org/bot${CALVOS_TG_TOKEN}/getUpdates" \
 | python3 -c '
import json,sys
d=json.load(sys.stdin)
if not d.get("ok"): print("error:", d.get("description")); raise SystemExit(1)
seen={}
for u in d.get("result",[]):
    for k in ("message","edited_message","channel_post"):
        m=u.get(k) or {}
        c=m.get("chat") or {}
        if c: seen[c.get("id")]=(c.get("title") or c.get("username") or "?", c.get("type"))
if not seen: print("sin mensajes: escribe algo en el grupo y repite"); raise SystemExit(1)
for cid,(t,ty) in seen.items(): print(cid, "|", ty, "|", t)
'
