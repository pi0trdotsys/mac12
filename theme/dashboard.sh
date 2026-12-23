#!/bin/bash
# Motyw Mac OS 9 dla xfdashboard (bez sudo).   bash theme/dashboard.sh install | restore
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; DIR="$HOME/.themes/Mac12/xfdashboard-1.0"
BACKUP="$HOME/.config/mac12-dashboard-backup.txt"
reload() {  # dzialajacy w tle xfdashboard wczytuje motyw dopiero po ponownym uruchomieniu
    if pgrep -u "$UID" -x xfdashboard >/dev/null; then xfdashboard --quit >/dev/null 2>&1 || true; fi
}
case "${1:-}" in
install)
    command -v xfdashboard >/dev/null || { echo "Brak programu: sudo dnf install xfdashboard"; exit 1; }
    mkdir -p "$DIR"
    install -m644 "$HERE"/xfdashboard/*.{css,xml,svg,theme} "$DIR/"
    [[ -e "$BACKUP" ]] || xfconf-query -c xfdashboard -p /theme >"$BACKUP" 2>/dev/null || echo BRAK >"$BACKUP"
    xfconf-query -c xfdashboard -p /theme -n -t string -s Mac12
    reload; echo "Gotowe. Uruchom: xfdashboard --toggle albo przesun 4 palcami w gore." ;;
restore)
    [[ -e "$BACKUP" ]] || { echo "Brak kopii ustawien: $BACKUP"; exit 1; }
    old="$(cat "$BACKUP")"
    if [[ "$old" == BRAK ]]; then xfconf-query -c xfdashboard -p /theme -r; else xfconf-query -c xfdashboard -p /theme -s "$old"; fi
    rm -f "$BACKUP"; reload; echo "Przywrocono poprzedni motyw. Pliki zostaly w $DIR." ;;
*)  echo "Uzycie: $0 install|restore"; exit 2 ;;
esac
