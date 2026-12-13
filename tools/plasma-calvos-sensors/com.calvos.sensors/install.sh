#!/bin/sh
set -eu

DEST="${XDG_DATA_HOME:-$HOME/.local/share}/plasma/plasmoids"
mkdir -p "$DEST" "$HOME/.local/bin"
cp -a com.calvos.sensors "$DEST/"
install -m755 pocknix-sensors "$HOME/.local/bin/pocknix-sensors"

QDBUS="$(command -v qdbus6 || command -v qdbus || true)"
if [ -n "$QDBUS" ]; then
    "$QDBUS" org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript \
        "var d=desktops()[0]; if (!d.widgets().some(function(w){return w.type === 'com.calvos.sensors';})) { d.addWidget('com.calvos.sensors'); }"
fi
