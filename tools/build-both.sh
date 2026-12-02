#!/usr/bin/env bash
# build-both.sh — build the Odin (sm8750) + RP5 (sm8250) CalvOS images.
# RP5 = Pocknix kernel/BSP/firmware + CalvOS userland (preview).
set -euo pipefail
OS_DIR="${POCKNIX_OS_DIR:-$HOME/pocknix-odin3-project/pocknix-os}"
SUPPORT_DIR="${POCKNIX_SUPPORT_DIR:-$HOME/pocknix-odin3-project/pocknix-odin3-support}"
DEVICES="${DEVICES:-sm8750 sm8250}"
PUBLICAR="${PUBLICAR:-0}"
NOTAS="${NOTAS:-CalvOS: Odin estable + RP5 preview; capa CalvOS compartida.}"
set -a; . "$HOME/.config/calvos-secrets.env"; set +a

run() {
  local dev="$1"; shift
  printf '%s\n' "$PC_SUDO" | sudo -S env DEVICE="$dev" POCKNIX_EMULATION=1 make -C "$OS_DIR" "$@"
}

for dev in $DEVICES; do
  echo "==> $dev: kernel"
  run "$dev" kernel
  echo "==> $dev: packages"
  run "$dev" packages
  echo "==> $dev: build"
  run "$dev" build
  echo "==> $dev: sd-image"
  run "$dev" sd-image
  echo "==> $dev: publish-image"
  run "$dev" publish-image
done

if [ "$PUBLICAR" = 1 ]; then
  for dev in $DEVICES; do
    echo "==> $dev: release"
    ( cd "$SUPPORT_DIR" && POCKNIX_OS_DIR="$OS_DIR" SOC="$dev" tools/preparar-release.sh --publicar --notas "$NOTAS" )
  done
fi
