#!/bin/bash
# Proba naprawy Bluetooth do najblizszego restartu; niczego nie instaluje.
#   sudo bash bluetooth/try.sh
set -euo pipefail
[[ $EUID -eq 0 ]] || { echo "Uruchom przez sudo"; exit 1; }
here="$(cd "$(dirname "$0")" && pwd)"
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
cp "$here/mac12_btfix.c" "$here/Makefile" "$tmp/"
make -s -C "/usr/src/kernels/$(uname -r)" M="$tmp" modules
modprobe -a 8250_lpss hci_uart
sync
insmod "$tmp/mac12_btfix.ko"
sleep 8
echo "--- kontroler"; ls /sys/class/bluetooth
echo "--- dziennik jadra"; journalctl -k -b --no-pager -o cat | grep -iE 'btfix|bluetooth: hci|BCM|serial0' | tail -25
