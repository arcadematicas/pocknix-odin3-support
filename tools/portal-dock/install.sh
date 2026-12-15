#!/bin/sh
# Install the AYN Odin 3 Portal dock/audio glue on the running device.
# Run as root from this directory.
set -eu

[ "$(id -u)" -eq 0 ] || { echo "run as root" >&2; exit 1; }

install -Dm755 pocknix-dock-mode /usr/local/bin/pocknix-dock-mode
install -Dm644 pocknix-dock-mode.service /etc/systemd/system/pocknix-dock-mode.service
install -Dm644 83-pocknix-usb2-disable-ss.rules /etc/udev/rules.d/83-pocknix-usb2-disable-ss.rules
install -Dm755 pocknix-dock-display /usr/local/bin/pocknix-dock-display
install -Dm644 pocknix-dock-display.service /usr/lib/systemd/user/pocknix-dock-display.service

# DP altmode is owned by pocknix-dock-mode; old rules force Pin D or clear state.
[ -e /usr/lib/udev/rules.d/80-sm8750-typec-dp.rules ] && \
    mv /usr/lib/udev/rules.d/80-sm8750-typec-dp.rules /usr/lib/udev/rules.d/80-sm8750-typec-dp.rules.disabled || true
[ -e /etc/udev/rules.d/81-pocknix-usb3-dp.rules ] && \
    mv /etc/udev/rules.d/81-pocknix-usb3-dp.rules /etc/udev/rules.d/81-pocknix-usb3-dp.rules.disabled || true
udevadm control --reload-rules

systemctl daemon-reload
systemctl enable --now pocknix-dock-mode.service

# Portal user audio service. The device user is deck.
if id deck >/dev/null 2>&1; then
    install -Dm755 pocknix-dp-audio /home/deck/.local/bin/pocknix-dp-audio
    install -Dm644 pocknix-dp-audio.service /home/deck/.config/systemd/user/pocknix-dp-audio.service
    chown -R deck:deck /home/deck/.local/bin/pocknix-dp-audio /home/deck/.config/systemd/user/pocknix-dp-audio.service
    su - deck -c 'XDG_RUNTIME_DIR=/run/user/$(id -u) systemctl --user daemon-reload; XDG_RUNTIME_DIR=/run/user/$(id -u) systemctl --user enable --now pocknix-dp-audio.service' || true
    su - deck -c 'XDG_RUNTIME_DIR=/run/user/$(id -u) systemctl --user daemon-reload; XDG_RUNTIME_DIR=/run/user/$(id -u) systemctl --user enable --now pocknix-dock-display.service' || true
    # The EQ filter-chain sink (AYN Odin 3 Portal EQ) fights dp_audio and recreates itself.
    su - deck -c 'XDG_RUNTIME_DIR=/run/user/$(id -u) systemctl --user disable --now filter-chain.service' || true
fi

echo "portal dock/audio glue installed; reboot to validate"
