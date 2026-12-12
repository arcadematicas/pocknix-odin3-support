import os
import select
import time
import subprocess
import syslog
import glob
import sys
import json

# Configuration
IDLE_SECONDS = int(os.environ.get("OLED_CARE_IDLE_SECONDS", "600"))
DURATION = int(os.environ.get("OLED_CARE_DURATION", "3"))
PASSES = int(os.environ.get("OLED_CARE_PASSES", "3"))
REFRESHER_RUN = "/usr/local/bin/oled-refresher-run"
DEVICE_RESCAN_SECONDS = 60

# Estado para que el plugin (pestana Lighting) pueda decir QUE HACE y CUANDO fue
# el ultimo refresco. En /run (tmpfs): es informativo y se reinicia con el equipo.
STATE_PATH = "/run/pocknix/oled-care.json"

# Reproduccion de medios: lo que el usuario hace SIN tocar el mando. Sin esto,
# a los 10 min de inactividad el flash de 9 s interrumpia un video o una cancion.
# En modo juego no se usa el detector de audio (el sonido del propio juego no
# debe impedir el refresco); solo se saltan reproductores conocidos.
MEDIA_PROCESSES = (
    "mpv", "mplayer", "vlc", "celluloid", "totem", "smplayer",
    "kodi", "kodi.bin", "plexmediaplayer", "jellyfinmediaplayer",
)
# El propio refrescador (y cualquier cosa nuestra) abre un stream de audio que
# queda en "running" para siempre -> hay que ignorarlo o la deteccion seria
# siempre positiva.
AUDIO_NOISE = ("pocknix", "oled-refresher", "python", "pipewire alsa")


def session_uid():
    candidates = []
    for d in sorted(glob.glob("/run/user/[0-9]*")):
        try:
            uid = int(os.path.basename(d))
        except ValueError:
            continue
        if uid == 0:
            continue
        if glob.glob(d + "/gamescope-*") or glob.glob(d + "/wayland-*"):
            candidates.append(uid)
    if 1001 in candidates:
        return 1001
    return candidates[0] if candidates else 1001


DECK_RUNTIME_DIR = f"/run/user/{session_uid()}"


def _pgrep_exact(name):
    try:
        return subprocess.run(["pgrep", "-x", name],
                              capture_output=True).returncode == 0
    except Exception:
        return False


def audio_stream_running():
    """¿Hay un stream de audio REAL en reproduccion? (pw-dump, no pactl: el PCM
    de ALSA queda RUNNING siempre porque PipeWire mantiene el dispositivo)."""
    try:
        env = os.environ.copy()
        env["XDG_RUNTIME_DIR"] = DECK_RUNTIME_DIR
        out = subprocess.run(["pw-dump"], capture_output=True, text=True,
                             timeout=6, env=env)
        if out.returncode != 0:
            return False
        for obj in json.loads(out.stdout or "[]"):
            if obj.get("type") != "PipeWire:Interface:Node":
                continue
            info = obj.get("info") or {}
            props = info.get("props") or {}
            if "Stream/Output/Audio" not in (props.get("media.class") or ""):
                continue
            if (info.get("state") or "") != "running":
                continue
            nombre = (props.get("application.name") or props.get("node.name") or "").lower()
            if any(ruido in nombre for ruido in AUDIO_NOISE):
                continue
            return True
    except Exception:
        pass
    return False


def media_process_playing():
    for name in MEDIA_PROCESSES:
        if _pgrep_exact(name):
            return name
    return None


def game_mode_active():
    """gamescope owns the visible output in Game Mode; its socket is the reliable
    marker (Steam can also run in the desktop session)."""
    if glob.glob("/run/user/*/gamescope-*"):
        return True
    return _pgrep_exact("gamescope")


def display_off():
    """True if every backlight we can see is at zero. Never wake the panel just
    to refresh pixels: an off OLED does not accumulate retention."""
    found = False
    for path in glob.glob("/sys/class/backlight/*/brightness"):
        try:
            with open(path, "r", encoding="utf-8") as f:
                found = True
                if int(f.read().strip()) != 0:
                    return False
        except (OSError, ValueError):
            continue
    return found


def write_state(**campos):
    """Deja el estado para el plugin (best effort, nunca debe tumbar el daemon)."""
    try:
        os.makedirs(os.path.dirname(STATE_PATH), exist_ok=True)
        actual = {}
        try:
            with open(STATE_PATH, "r", encoding="utf-8") as f:
                actual = json.load(f)
        except Exception:
            actual = {}
        actual.update(campos)
        actual["updated"] = int(time.time())
        tmp = STATE_PATH + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(actual, f)
        os.replace(tmp, STATE_PATH)
    except Exception:
        pass


def log(msg):
    syslog.syslog(syslog.LOG_INFO, f"oled-care-daemon: {msg}")
    print(msg, file=sys.stderr)


def launch_refresher():
    if display_off():
        log("Skipping refresher: display is off")
        write_state(lastSkip="pantalla apagada")
        return

    media = media_process_playing()
    if media:
        log(f"Skipping refresher: reproduciendo '{media}'")
        write_state(lastSkip=f"reproduciendo ({media})")
        return

    # En modo juego, el audio del juego no debe impedir el cuidado del OLED:
    # el temporizador de inactividad ya confirma que el usuario no toca nada.
    if not game_mode_active() and audio_stream_running():
        log("Skipping refresher: audio en reproduccion")
        write_state(lastSkip="audio en reproduccion")
        return

    log("Launching refresher...")
    try:
        proc = subprocess.run(
            [REFRESHER_RUN, "--origin", "daemon",
             "--duration", str(DURATION), "--passes", str(PASSES), "--cell-px", "3"],
            capture_output=True,
            text=True,
            timeout=45,
        )
        if proc.returncode == 0:
            log("Refresher finished OK")
        else:
            detail = (proc.stderr or proc.stdout or "").strip()[:500]
            log(f"Refresher failed (rc={proc.returncode}): {detail}")
            write_state(lastAttempt=int(time.time()),
                        lastError=f"rc={proc.returncode} {detail}")
    except subprocess.TimeoutExpired:
        log("Refresher timed out")
        write_state(lastAttempt=int(time.time()), lastError="refresher timeout")
    except Exception as exc:
        log(f"Refresher launch failed: {exc}")
        write_state(lastAttempt=int(time.time()), lastError=str(exc))


def main():
    log("Starting daemon...")
    now = int(time.time())
    write_state(started=now, idleSeconds=IDLE_SECONDS, lastActivity=now)

    poll = select.poll()
    fds = {}
    last_scan = 0.0

    def fd_matches(fd, dev):
        try:
            current = os.fstat(fd)
            path = os.stat(dev)
            return (current.st_dev, current.st_ino) == (path.st_dev, path.st_ino)
        except OSError:
            return False

    def drop_fd(fd):
        try:
            poll.unregister(fd)
        except Exception:
            pass
        try:
            os.close(fd)
        except Exception:
            pass
        fds.pop(fd, None)

    def rescan_devices(force=False):
        """(Re)abre /dev/input/event* — los nodos pueden recrearse en caliente.
        Además comprueba el inodo: un fd de un eventN borrado sigue con el mismo
        nombre en fds, pero poll() devuelve POLLNVAL/HUP sin parar y el daemon
        entra en un bucle de CPU y nunca llega al timeout de inactividad."""
        nonlocal last_scan
        if not force and time.monotonic() - last_scan < DEVICE_RESCAN_SECONDS:
            return
        last_scan = time.monotonic()
        current = set(glob.glob("/dev/input/event*"))
        changed = False
        for fd, dev in list(fds.items()):
            if dev not in current or not fd_matches(fd, dev):
                drop_fd(fd)
                changed = True
        known = set(fds.values())
        for dev in sorted(current - known):
            try:
                fd = os.open(dev, os.O_RDONLY | os.O_NONBLOCK)
            except OSError:
                continue
            try:
                poll.register(fd, select.POLLIN)
            except Exception:
                os.close(fd)
                continue
            fds[fd] = dev
            changed = True
        if changed or force:
            log(f"Input devices monitored: {len(fds)}")

    rescan_devices(force=True)

    last_activity = time.monotonic()
    last_activity_state = 0.0

    while True:
        events = poll.poll(1000)
        active = False
        for fd, revents in events:
            if revents & (select.POLLERR | select.POLLHUP | select.POLLNVAL):
                drop_fd(fd)
                continue
            if revents & select.POLLIN:
                try:
                    data = os.read(fd, 4096)
                except OSError:
                    drop_fd(fd)
                    continue
                if data:
                    active = True

        now_mono = time.monotonic()
        if active:
            last_activity = now_mono
            now_wall = time.time()
            if now_wall - last_activity_state > 30:
                write_state(lastActivity=int(now_wall))
                last_activity_state = now_wall
        elif now_mono - last_activity > IDLE_SECONDS:
            launch_refresher()
            last_activity = now_mono
            write_state(lastActivity=int(time.time()))
            last_activity_state = time.time()

        rescan_devices()


if __name__ == "__main__":
    main()
