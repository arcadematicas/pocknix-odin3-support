# Suspensión y Wi-Fi tras el resume (30/11/2026)

## Resultado

Con el kernel **7.2.15-12** (parches DP/GPU restaurados y DTB con HBR3 + `try-power-role=sink`)
la suspensión **funciona**: ciclos de 60/120/300 s con el **mismo `boot_id`** y uptime
continuo. El `-12` no reproduce el cuelgue del 25/11.

## Lo que falla: la Wi-Fi no vuelve sola

En cada resume, `ath12k_wifi7` re-enumera la tarjeta y aparece una interfaz nueva
(`wlan0` → `wlan3`), quedando la anterior en estado `unavailable`. NetworkManager no
reconecta y el dispositivo se queda sin red.

En el kernel se ve un `WARNING: net/wireless/nl80211.c:10577 at nl80211_get_reg_do+0x1d8`
lanzado por `iwd` justo durante la transición (consulta de dominio regulatorio mientras el
wiphy se está registrando/desregistrando). Es un aviso de cfg80211/ath12k, no un oops.

Un `nmcli con up Lacueva` manual lo resuelve, así que el problema es de reconexión, no del
driver en sí.

## Arreglo

Hook **`/usr/lib/systemd/system-sleep/zzz-calvos-wifi-recover`** (en `pocknix-bsp-sm8750`
desde la versión **0.2.0-66**). Corre **después** de `zz-wifi` (que hace el rescan PCI y el
rename a `wlan0`) y, si no hay ninguna `wlanN` conectada, activa la radio y levanta el perfil:

```sh
nmcli radio wifi on
nmcli con up id "${CALVOS_WIFI_PROFILE:-Lacueva}"
```

Hasta 5 intentos, 4 s entre ellos. Perfil configurable con `CALVOS_WIFI_PROFILE`.

**Nombre del fichero**: el orden de `systemd-sleep` es alfabético, así que tiene que empezar por
`zzz` para ejecutarse el último. Un `50-` corre *antes* que `zz-wifi` y no sirve.

## Validación

- 60 s: `delta=90s mismo_boot=si` y `wlan0` con IP, **sin tocar nada** (con el hook instalado).
- 120 s y 300 s: PASS antes del hook.
- Pendiente: ciclo de 30 min y medición de consumo con `zz-drain-log`.

## Deuda

- Reportar a ath12k/cfg80211 el `WARNING` de `nl80211_get_reg_do` en el resume (upstream).
- Mirar por qué `zz-wifi` no siempre consigue renombrar a `wlan0` (NetworkManager puede
  tener la interfaz arriba: `nmcli device set <dev> managed no` antes de renombrar).
