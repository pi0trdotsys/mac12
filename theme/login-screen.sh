#!/bin/bash
# Ekran logowania (lightdm-gtk-greeter) w stylu Mac OS 9. Wymaga sudo.
#   sudo bash theme/login-screen.sh apply | restore
# Wymaga wczesniejszego: bash theme/macos9.sh install
# DESTDIR=katalog pozwala przecwiczyc skrypt bez zmian w systemie.
set -euo pipefail
D="${DESTDIR:-}"
CONF="$D/etc/lightdm/lightdm-gtk-greeter.conf"
ORIG="$CONF.mac12-orig"
THEME="$D/usr/share/themes/Mac-OS-9-Login"
ICONS="$D/usr/share/icons/NineIcons-Login"
WALL="$D/usr/share/backgrounds/mac12-splot.png"
HERE="$(cd "$(dirname "$0")" && pwd)"
[[ -n "$D" || $EUID -eq 0 ]] || { echo "Uruchom przez sudo"; exit 1; }

setkey() {  # ustaw klucz w sekcji [greeter], takze gdy jest zakomentowany
    if grep -qE "^#?$1=" "$CONF"; then sed -i -E "0,/^#?$1=.*/s||$1=$2|" "$CONF"
    else printf '%s=%s\n' "$1" "$2" >>"$CONF"; fi
}
relabel() { [[ -n "$D" ]] || restorecon -R "$@"; }

case "${1:-}" in
apply)
    home="$(getent passwd "${SUDO_USER:-$USER}" | cut -d: -f6)"
    src="$home/.themes/Mac-OS-9-Classic"; ico="$home/.icons/NineIcons"
    [[ -f "$src/gtk-3.0/gtk.css" && -f "$ico/index.theme" && -f "$CONF" ]] || { echo "Brak motywu lub konfiguracji"; exit 1; }
    rm -rf "$THEME" "$ICONS"; mkdir -p "$THEME" "$ICONS"
    cp -r --no-preserve=all "$src/." "$THEME/"
    cp -r --preserve=links "$ico/." "$ICONS/"
    cat "$HERE/lock-screen.css" >>"$THEME/gtk-3.0/gtk.css"
    chmod -R u=rwX,go=rX "$THEME" "$ICONS"
    [[ -e "$ORIG" ]] || cp -p "$CONF" "$ORIG"
    bg='#63639c'; w="$home/.local/share/backgrounds/mac12-splot.png"
    if [[ -f "$w" ]]; then install -Dm644 "$w" "$WALL"; relabel "$WALL"; bg=/usr/share/backgrounds/mac12-splot.png; fi
    setkey background "$bg"
    setkey user-background false
    setkey theme-name Mac-OS-9-Login
    setkey icon-theme-name NineIcons-Login
    setkey font-name 'Sans 10'
    setkey xft-dpi 160
    chmod 644 "$CONF"
    relabel "$THEME" "$ICONS" "$CONF" "$ORIG"
    echo "Gotowe. Zmiany widac po wylogowaniu. Powrot: sudo bash $0 restore" ;;
restore)
    [[ -e "$ORIG" ]] || { echo "Brak kopii $ORIG"; exit 1; }
    cp -p "$ORIG" "$CONF"; rm -rf "$THEME" "$ICONS" "$ORIG" "$WALL"; relabel "$CONF"
    echo "Przywrocono oryginalny ekran logowania." ;;
*)  echo "Uzycie: sudo bash $0 apply|restore"; exit 2 ;;
esac
