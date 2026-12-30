"""Helper para ejecutar comandos NATIVOS (aarch64) como root desde el backend del plugin.

Este Python es un invitado x86_64 bajo FEX cuyo rootfs ensombrece bash/systemctl: una
llamada directa correria un script aarch64 con un bash x86. systemd-run se lo entrega a
PID 1, que ejecuta en el host con su propio interprete y sus unidades.
"""
from .system import run_cmd


def host(args, timeout=30):
    return run_cmd(
        ["systemd-run", "--quiet", "--collect", "--wait", "--pipe", *args],
        timeout=timeout,
    )
