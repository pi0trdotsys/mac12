#!/bin/bash
# Stala instalacja kamery FaceTime HD i naprawy Bluetooth (MacBook8,1) przez DKMS.
#   sudo bash drivers/install.sh install | remove
#        bash drivers/install.sh status      stan (bez zmian)
#        bash drivers/install.sh test        probna kompilacja w katalogu tymczasowym, bez sudo
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
CAM=facetimehd;  CAM_VER=0.7.0.1; CAM_REV=4159eef064e4170cbd94fd6c633cbd04bf589c4d
FW_REV=961774dc3bbcb77c5b1ed257b179fb37d0d9534e
BT=mac12_btfix;  BT_VER=1.0
FW_DIR=/usr/lib/firmware/facetimehd
LOAD=/etc/modules-load.d/mac12-bluetooth.conf      # stary sposob: Bluetooth przed Wi-Fi
UNIT=/etc/systemd/system/mac12-bluetooth.service

root() { [[ $EUID -eq 0 ]] || { echo "Uruchom przez sudo"; exit 1; }; }
fetch() { git clone -q "https://github.com/patjak/$1.git" "$3"; git -C "$3" -c advice.detachedHead=false checkout -q "$2"; }
conf() { cat >"$3/dkms.conf" <<C
PACKAGE_NAME="$1"
PACKAGE_VERSION="$2"
BUILT_MODULE_NAME[0]="$1"
DEST_MODULE_LOCATION[0]="/extra"
AUTOINSTALL="yes"
C
}
sources() {  # przygotuj oba zrodla w katalogu $1
    fetch facetimehd "$CAM_REV" "$1/$CAM-$CAM_VER"; rm -rf "$1/$CAM-$CAM_VER/.git"
    conf "$CAM" "$CAM_VER" "$1/$CAM-$CAM_VER"
    mkdir -p "$1/$BT-$BT_VER"
    cp "$HERE/../bluetooth/mac12_btfix.c" "$HERE/../bluetooth/Makefile" "$1/$BT-$BT_VER/"
    conf "$BT" "$BT_VER" "$1/$BT-$BT_VER"
}
autostart() {
    rm -f "$LOAD" "$LOAD.off"; install -m644 "$HERE/../bluetooth/mac12-bluetooth.service" "$UNIT"; restorecon "$UNIT"
    systemctl daemon-reload; systemctl enable mac12-bluetooth.service
}
unregister() {
    if [[ -n "$(dkms status -m "$1" -v "$2" 2>/dev/null)" ]]; then dkms remove -m "$1" -v "$2" --all; fi
    rm -rf "/usr/src/$1-$2"
}

case "${1:-}" in
install)
    root; tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
    k="$(uname -r)"; [[ -d "/usr/src/kernels/$k" ]] || { echo "Brak kernel-devel dla $k"; exit 1; }
    mkdir "$tmp/src"; sources "$tmp/src"
    if [[ ! -f "$FW_DIR/1675_01XX.dat" || ! -f "$FW_DIR/firmware.bin" ]]; then
        fetch facetimehd-firmware "$FW_REV" "$tmp/fw"; bash "$tmp/fw/facetimehd-firmware-install.sh"
    fi
    for p in "$CAM $CAM_VER" "$BT $BT_VER"; do
        read -r n v <<<"$p"; unregister "$n" "$v"
        cp -r --no-preserve=mode,ownership "$tmp/src/$n-$v" /usr/src/
        dkms install -m "$n" -v "$v" -k "$k"
    done
    autostart
    restorecon -R "$FW_DIR" "/usr/src/$CAM-$CAM_VER" "/usr/src/$BT-$BT_VER"
    echo; dkms status; echo "Gotowe. Przed restartem sprawdz parametry klawiatury (grubby)." ;;
remove)
    root; systemctl disable mac12-bluetooth.service 2>/dev/null || true; rm -f "$LOAD" "$LOAD.off" "$UNIT"; systemctl daemon-reload
    unregister "$BT" "$BT_VER"; unregister "$CAM" "$CAM_VER"; rm -rf "$FW_DIR"
    echo "Usunieto. Zaladowane moduly znikna po restarcie." ;;
status)
    dkms status; lsmod | grep -E "^($CAM|$BT) " || true
    ls /dev/video0 2>/dev/null || echo "brak kamery"; ls /sys/class/bluetooth
    echo "autostart Bluetooth: $(systemctl is-enabled mac12-bluetooth.service 2>/dev/null || echo wylaczony)"; ls "$LOAD" 2>/dev/null || true ;;
autostart)
    root; autostart; echo "Gotowe: Bluetooth bedzie startowal po Wi-Fi." ;;
no-bluetooth)
    root; systemctl disable mac12-bluetooth.service; rm -f "$LOAD"; echo "Bluetooth nie wlaczy sie przy nastepnym starcie." ;;
test)
    tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT; mkdir "$tmp/src" "$tmp/tree"; sources "$tmp/src"
    for p in "$CAM $CAM_VER" "$BT $BT_VER"; do
        read -r n v <<<"$p"
        dkms build -m "$n" -v "$v" -k "$(uname -r)" --dkmstree "$tmp/tree" --sourcetree "$tmp/src"
        find "$tmp/tree/$n" -name '*.ko*' -path '*module*' -printf '%f %s B\n'
    done ;;
*)  echo "Uzycie: $0 install|remove|autostart|no-bluetooth|status|test"; exit 2 ;;
esac
