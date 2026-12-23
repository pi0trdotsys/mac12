#!/bin/bash
# Motyw Mac OS 9 dla Xfce, tylko dla biezacego uzytkownika (bez sudo).
#   bash theme/macos9.sh install   pobierz przejrzane wersje i wlacz motyw
#   bash theme/macos9.sh restore   przywroc ustawienia sprzed pierwszej instalacji
set -euo pipefail

GTK_URL=https://github.com/B00merang-Project/Mac-OS-9-Classic.git
GTK_REV=ca8a5d2a3fb1976cf904133574a3d0022ac2cf71
P9_URL=https://github.com/grassmunk/Platinum9.git
P9_REV=d3d2080c1a2d5772714d089d1dc1daeeb41db008
BACKUP="$HOME/.config/macos9-theme-backup.tsv"

# kanal | wlasciwosc | typ | wartosc
SETTINGS='xsettings|/Net/ThemeName|string|Mac-OS-9-Classic
xsettings|/Net/IconThemeName|string|NineIcons
xsettings|/Xft/DPI|int|120
xfwm4|/general/theme|string|PlatiPlus26
xfwm4|/general/button_layout|string||HMC
xfce4-panel|/panels/dark-mode|bool|false
xfce4-panel|/panels/panel-1/size|uint|32'

fetch() {  # url rewizja katalog
    git clone -q "$1" "$3"
    git -C "$3" -c advice.detachedHead=false checkout -q "$2"
    [[ "$(git -C "$3" rev-parse HEAD)" == "$2" ]]
}

case "${1:-}" in
install)
    tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
    fetch "$GTK_URL" "$GTK_REV" "$tmp/gtk"
    fetch "$P9_URL" "$P9_REV" "$tmp/p9"
    rm -rf "$tmp/gtk/.git"
    # Poprawki ikon: nazwa motywu zapasowego (wielkosc liter) i zerwane dowiazania.
    sed -i 's/^Inherits=.*/Inherits=Adwaita,AdwaitaLegacy,gnome,hicolor/' "$tmp/p9/NineIcons/index.theme"
    find "$tmp/p9/NineIcons" -xtype l -delete
    # Adwaita nie ma ikony "99-100%, laduje sie"; bez niej zasobnik pokazuje ikone zastepcza.
    mkdir -p "$tmp/p9/NineIcons/status/symbolic"
    ln -s /usr/share/icons/Adwaita/symbolic/status/battery-level-100-charged-symbolic.svg \
        "$tmp/p9/NineIcons/status/symbolic/battery-level-100-charging-symbolic.svg"

    mkdir -p ~/.themes ~/.icons
    for pair in "gtk:$HOME/.themes/Mac-OS-9-Classic" "p9/PlatiPlus26:$HOME/.themes/PlatiPlus26" "p9/NineIcons:$HOME/.icons/NineIcons"; do
        rm -rf "${pair#*:}"; cp -a "$tmp/${pair%%:*}" "${pair#*:}"
    done

    # Jednolite ikony paska (bateria, Wi-Fi, glosnik, Bluetooth, Kawa)
    python3 -I "$(dirname "$0")/icons.py" ~/.icons/NineIcons

    if [[ ! -e "$BACKUP" ]]; then
        while IFS='|' read -r ch prop type _; do
            printf '%s\t%s\t%s\t%s\n' "$ch" "$prop" "$type" "$(xfconf-query -c "$ch" -p "$prop")"
        done <<<"$SETTINGS" >"$BACKUP"
    fi
    while IFS='|' read -r ch prop type val; do
        xfconf-query -c "$ch" -p "$prop" -n -t "$type" -s "$val"
    done <<<"$SETTINGS"
    echo "Motyw wlaczony. Powrot: bash $0 restore"
    ;;
restore)
    while IFS=$'\t' read -r ch prop type val; do
        xfconf-query -c "$ch" -p "$prop" -n -t "$type" -s "$val"
    done <"$BACKUP"
    echo "Przywrocono poprzednie ustawienia. Pliki motywu zostaly w ~/.themes i ~/.icons."
    ;;
*)  echo "Uzycie: $0 install|restore"; exit 2 ;;
esac
