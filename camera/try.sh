#!/bin/bash
# Proba kamery FaceTime HD do najblizszego restartu; modulu nie instaluje.
# Na stale zostaje tylko oprogramowanie kamery w /usr/lib/firmware/facetimehd.
#   sudo bash camera/try.sh
set -euo pipefail
[[ $EUID -eq 0 ]] || { echo "Uruchom przez sudo"; exit 1; }
DRV_REV=4159eef064e4170cbd94fd6c633cbd04bf589c4d
FW_REV=961774dc3bbcb77c5b1ed257b179fb37d0d9534e
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
get() { git clone -q "https://github.com/patjak/$1.git" "$tmp/$1"; git -C "$tmp/$1" -c advice.detachedHead=false checkout -q "$2"; }
get facetimehd "$DRV_REV"; get facetimehd-firmware "$FW_REV"
make -s -j2 -C "/usr/src/kernels/$(uname -r)" M="$tmp/facetimehd" modules
[[ -f /usr/lib/firmware/facetimehd/1675_01XX.dat ]] || bash "$tmp/facetimehd-firmware/facetimehd-firmware-install.sh"
restorecon -R /usr/lib/firmware/facetimehd
modprobe -a videodev videobuf2-v4l2 videobuf2-common videobuf2-dma-sg
sync
insmod "$tmp/facetimehd/facetimehd.ko"
sleep 5
echo "--- urzadzenie"; ls -l /dev/video* || true
echo "--- dziennik jadra"; journalctl -k -b --no-pager -o cat | grep -iE 'facetimehd|fthd' | tail -25
