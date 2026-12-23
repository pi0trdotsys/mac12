#!/bin/bash
# Wylacza autostart powiadomien o aktualizacjach i bledach tylko dla tego konta (bez sudo).
#   bash system/autostart.sh trim | restore
# Aktualizacje: recznie, sudo dnf upgrade --refresh, potem check-reboot.sh.
set -euo pipefail
DIR="$HOME/.config/autostart"; MARK="# mac12: autostart wylaczony"
APPS=(org.mageia.dnfdragora-updater org.freedesktop.problems.applet)
case "${1:-}" in
trim)
    mkdir -p "$DIR"
    for a in "${APPS[@]}"; do
        [[ ! -e "$DIR/$a.desktop" ]] || { echo "Pomijam, plik juz jest: $a"; continue; }
        printf '%s\n[Desktop Entry]\nType=Application\nName=%s\nHidden=true\n' "$MARK" "$a" >"$DIR/$a.desktop"
    done ;;
restore)
    for a in "${APPS[@]}"; do if grep -qsxF "$MARK" "$DIR/$a.desktop"; then rm "$DIR/$a.desktop"; fi; done ;;
*)  echo "Uzycie: $0 trim|restore"; exit 2 ;;
esac
echo "Gotowe, obowiazuje od nastepnego zalogowania."
