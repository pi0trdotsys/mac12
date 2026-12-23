#!/bin/bash
# Cieplejsze barwy ekranu wieczorem (redshift z repo Fedory), wedlug godzin, bez ustalania polozenia.
#   bash apps/wieczor.sh install | restore
set -euo pipefail
CONF="$HOME/.config/redshift/redshift.conf"; AUTO="$HOME/.config/autostart/mac12-wieczor.desktop"
case "${1:-}" in
install)
    command -v redshift >/dev/null || { echo "Najpierw: sudo dnf install redshift"; exit 1; }
    mkdir -p "$(dirname "$CONF")" "$(dirname "$AUTO")"
    [[ -e "$CONF" ]] || cat >"$CONF" <<'C'
[redshift]
temp-day=6500
temp-night=4200
dawn-time=6:30-7:30
dusk-time=19:00-20:30
adjustment-method=randr
fade=1
C
    printf '[Desktop Entry]\nType=Application\nName=Cieple barwy wieczorem\nExec=redshift\nOnlyShowIn=XFCE;\n' >"$AUTO"
    pkill -u "$UID" -x redshift || true; setsid -f redshift >/dev/null 2>&1 </dev/null; echo "Gotowe. Godziny i barwa: $CONF" ;;
restore)
    pkill -u "$UID" -x redshift || true; rm -f "$AUTO"; if command -v redshift >/dev/null; then redshift -x >/dev/null 2>&1 || true; fi; echo "Wylaczone." ;;
*)  echo "Uzycie: $0 install|restore"; exit 2 ;;
esac
