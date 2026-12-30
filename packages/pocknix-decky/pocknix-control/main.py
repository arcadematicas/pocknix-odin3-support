import asyncio
import sys
from pathlib import Path

# Decky spawns the backend as `python main.py` from the plugin dir; make sure the
# bundled py_modules tree is importable regardless of the working dir / PYTHONPATH.
sys.path.insert(0, str(Path(__file__).resolve().parent / "py_modules"))

from pocknix_control.config import build_config
from pocknix_control.configio import apply_config, config_dir, export_config, read_config
from pocknix_control.led import (restore_led, set_led, set_led_enabled, set_led_linked,
                                 set_led_side_enabled, set_led_sides)
from pocknix_control.mako import mako_status
from pocknix_control.modes import set_fan_mode, set_lavd_mode, set_scx_mode, set_scx_scheduler
from pocknix_control.cleanup import clean, scan, biggest
from pocknix_control.desktop import (desktop_flavour, set_desktop_flavour,
                                     switch_to_desktop)
from pocknix_control.system_info import system_status
from pocknix_control.oled_care import oled_care_status, run_refresher
from pocknix_control.hdr import hdr_status, set_hdr
from pocknix_control.gyro import gyro_status, set_gyro_enabled, set_gyro_orientation
from pocknix_control.sdcard import detect_sdcard, format_sdcard
from pocknix_control.sharing import install_samba, set_share, share_status
from pocknix_control.snapshots import reboot_system, snapshot_status, start_rollback
from pocknix_control.tweaks import patch_tweaks, save_tweaks
from pocknix_control.updates import check_updates, start_update, update_status
from pocknix_control.report import collect_report as _collect_report, send_report as _send_report
from pocknix_control.remote import set_ssh, ssh_status
from pocknix_control.sleep import sleep_report
from pocknix_control.calib import (calib_action, calib_poll, calib_reset, calib_start,
                                   calib_status)


class Plugin:
    # Offload blocking work to a thread so a slow call can't stall Decky's asyncio loop.
    async def get_config(self):
        return await asyncio.to_thread(build_config)

    async def _main(self):
        await asyncio.to_thread(restore_led)

    async def detect_sdcard(self):
        return await asyncio.to_thread(detect_sdcard)

    async def format_sdcard(self, label):
        return await asyncio.to_thread(format_sdcard, label)

    async def share_status(self):
        return await asyncio.to_thread(share_status)

    async def set_share(self, on):
        return await asyncio.to_thread(set_share, on)

    async def install_samba(self):
        return await asyncio.to_thread(install_samba)

    async def set_fan_mode(self, mode):
        await asyncio.to_thread(set_fan_mode, mode)
        return await self.get_config()

    async def set_lavd_mode(self, mode):
        await asyncio.to_thread(set_lavd_mode, mode)
        return await self.get_config()

    async def set_scx_scheduler(self, scheduler):
        await asyncio.to_thread(set_scx_scheduler, scheduler)
        return await self.get_config()

    async def set_scx_mode(self, mode):
        await asyncio.to_thread(set_scx_mode, mode)
        return await self.get_config()

    async def save_tweaks(self, data):
        await asyncio.to_thread(save_tweaks, data)
        return await self.get_config()

    async def patch_tweaks(self, appid, fields):
        await asyncio.to_thread(patch_tweaks, appid, fields)
        return await self.get_config()

    async def export_config(self, appid, name, basename, allow_overwrite):
        return await asyncio.to_thread(export_config, appid, name, basename, allow_overwrite)

    async def config_dir(self):
        return await asyncio.to_thread(config_dir)

    async def read_config(self, path):
        return await asyncio.to_thread(read_config, path)

    async def apply_config(self, path, source_appid, target_appid, target_name):
        return await asyncio.to_thread(apply_config, path, source_appid, target_appid, target_name)

    # Not get_config(): that re-parses the whole Steam library, and a colour slider
    # commits repeatedly while it is being dialled in.
    async def set_led(self, side, r, g, b, brightness):
        return await asyncio.to_thread(set_led, side, r, g, b, brightness)

    async def set_led_side_enabled(self, side, enabled):
        return await asyncio.to_thread(set_led_side_enabled, side, enabled)

    async def set_led_linked(self, linked):
        return await asyncio.to_thread(set_led_linked, linked)

    async def set_led_enabled(self, enabled):
        return await asyncio.to_thread(set_led_enabled, enabled)

    async def set_led_sides(self, sides):
        return await asyncio.to_thread(set_led_sides, sides)

    async def system_status(self):
        return await asyncio.to_thread(system_status)

    # Escritorio: que sabor de Plasma se abre al salir del modo juego. El switch
    # termina gamescope (y con el este plugin), asi que va desacoplado.
    async def desktop_flavour(self):
        return await asyncio.to_thread(desktop_flavour)

    async def set_desktop_flavour(self, name):
        return await asyncio.to_thread(set_desktop_flavour, name)

    async def switch_to_desktop(self, name):
        return await asyncio.to_thread(switch_to_desktop, name)

    async def send_report(self, text: str = "", kind: str = "bug", areas=None):
        # Recoge + redacta + envia al colector propio (calvos-doctor); bloqueante -> hilo.
        return await asyncio.to_thread(_send_report, text, kind, areas)

    async def collect_report(self, text: str = "", areas=None):
        # Solo recoge y guarda el tar.gz (calvos-doctor sin --send); bloqueante -> hilo.
        return await asyncio.to_thread(_collect_report, text, areas)

    async def cleanup_scan(self):
        return await asyncio.to_thread(scan)

    async def cleanup_run(self, ids):
        return await asyncio.to_thread(clean, ids)

    async def cleanup_biggest(self):
        return await asyncio.to_thread(biggest)

    async def oled_care_status(self):
        return await asyncio.to_thread(oled_care_status)

    async def run_oled_refresher(self, duration=None, passes=None):
        print(f"[pocknix] run_oled_refresher called duration={duration} passes={passes}", flush=True)
        return await asyncio.to_thread(run_refresher, duration, passes)

    async def check_updates(self):
        return await asyncio.to_thread(check_updates)

    async def start_update(self):
        return await asyncio.to_thread(start_update)

    async def update_status(self):
        return await asyncio.to_thread(update_status)

    async def snapshot_status(self):
        return await asyncio.to_thread(snapshot_status)

    async def start_rollback(self, snapshot_id):
        return await asyncio.to_thread(start_rollback, snapshot_id)

    async def reboot_system(self):
        return await asyncio.to_thread(reboot_system)

    # MAKO Decky activation is a launch-option edit done in the frontend; this only
    # tells the UI whether the wrapper exists, so the toggle is hidden when the
    # Renderer was never installed.
    async def mako_status(self):
        return await asyncio.to_thread(mako_status)

    # Giroscopio SSC: on/off y correccion de ejes (escribe /etc/pocknix/gyro.conf + drop-in
    # zz-pocknix-gyro.conf y reinicia inputplumber).
    async def gyro_status(self):
        return await asyncio.to_thread(gyro_status)

    async def set_gyro_enabled(self, enabled):
        return await asyncio.to_thread(set_gyro_enabled, enabled)

    async def set_gyro_orientation(self, orientation):
        return await asyncio.to_thread(set_gyro_orientation, orientation)

    # HDR de gamescope: se lee/escribe el atomo X11 GAMESCOPE_DISPLAY_HDR_ENABLED
    # en su Xwayland (:0). El cliente Steam ARM64 no expone el toggle del QAM,
    # asi que desde aqui es la unica forma de activarlo a mano.
    async def hdr_status(self):
        return await asyncio.to_thread(hdr_status)

    async def set_hdr(self, enabled):
        return await asyncio.to_thread(set_hdr, enabled)

    # Acceso remoto (SSH): pocknix-ssh (pocknix-tools) es la unica implementacion; aqui
    # solo el interruptor del QAM. Va por systemd-run (host aarch64), ver host.py.
    async def ssh_status(self):
        return await asyncio.to_thread(ssh_status)

    async def set_ssh(self, on):
        return await asyncio.to_thread(set_ssh, on)

    # Consumo por suspension: ultimos ciclos del hook de bateria (pocknix-sleep-report).
    async def sleep_report(self, cycles=3):
        return await asyncio.to_thread(sleep_report, cycles)

    # Calibracion guiada del mando: dirige el CLI pocknix-gamepad-calibration
    # (protocolo POCKNIX:{...} por stdout; save/discard/latido por stdin).
    async def calib_status(self):
        return await asyncio.to_thread(calib_status)

    async def calib_start(self):
        return await asyncio.to_thread(calib_start)

    async def calib_poll(self):
        return await asyncio.to_thread(calib_poll)

    async def calib_action(self, action):
        return await asyncio.to_thread(calib_action, action)

    async def calib_reset(self):
        return await asyncio.to_thread(calib_reset)
