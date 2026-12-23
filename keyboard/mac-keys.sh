#!/bin/bash
# Skroty jak na Macu (X11, bez sudo i bez programu w tle): sam uklad klawiatury zamienia Cmd+litera na Ctrl+litera.
#   bash keyboard/mac-keys.sh install | restore | load
# Cmd+C = Ctrl+Insert i Cmd+V = Shift+Insert, zeby w terminalu Cmd+C kopiowalo, a Ctrl+C nadal przerywalo program.
# Cmd+Q = Alt+F4, Cmd+gora = Alt+F10 (caly ekran), Cmd+dol = Alt+F9 (schowaj). Cmd+lewo/prawo (pol ekranu) i Cmd+spacja
# (szukanie programow) obsluguje Xfce. Cmd+E, Cmd+R i Cmd+P zostaja przy skrotach Xfce.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
BIN="$HOME/.local/share/mac12/keyboard"; AUTO="$HOME/.config/autostart/mac12-klawiatura.desktop"
BACKUP="$HOME/.config/mac12-keyboard-backup.txt"; CSS="$HOME/.config/gtk-3.0"
ACC="$HOME/.config/xfce4/terminal/accels.scm"; PASTE='<Actions>/terminal-window/paste-selection'
K=xfce4-keyboard-shortcuts

# xfwm4 zna jeden klawisz na czynnosc, wiec KP_Left i KP_Right (klawiatura numeryczna) ustepuja strzalkom
keys() { cat <<S
/xfwm4/custom/<Super>KP_Left BRAK
/xfwm4/custom/<Super>KP_Right BRAK
/xfwm4/custom/<Super>Left tile_left_key
/xfwm4/custom/<Super>Right tile_right_key
/commands/custom/<Super>space xfce4-appfinder
S
}
put() {  # wczytuje pary "wlasciwosc wartosc"; BRAK usuwa
    while read -r p v; do
        if [[ "$v" == BRAK ]]; then xfconf-query -c $K -p "$p" -r 2>/dev/null || true; else xfconf-query -c $K -p "$p" -n -t string -s "$v"; fi
    done
}
plain() {  # zwykly uklad: te same ustawienia, bez dodatku mac12
    local a=() k v
    while read -r k v; do a+=("-${k%:}" "$v"); done < <(setxkbmap -query | grep -E '^(layout|variant):')
    setxkbmap "${a[@]}"
}
load() {
    setxkbmap -print | sed -e '/xkb_types/s/include "complete"/include "complete+mac12"/' \
        -e '/xkb_symbols/s/include "\([^"]*\)"/include "\1+mac12"/' | xkbcomp -w0 "-I$1/xkb" - "$DISPLAY"
}
case "${1:-}" in
load) load "$HERE" ;;
install)
    mkdir -p "$BIN" "$(dirname "$AUTO")" "$CSS" "$(dirname "$ACC")"
    cp -r "$HERE/xkb" "$HERE/mac-keys.sh" "$BIN/"
    load "$BIN"
    printf '[Desktop Entry]\nType=Application\nName=Skroty Mac12\nExec=bash "%s" load\nOnlyShowIn=XFCE;\n' "$BIN/mac-keys.sh" >"$AUTO"
    if [[ ! -e "$BACKUP" ]]; then
        keys | while read -r p _; do echo "$p $(xfconf-query -c $K -p "$p" 2>/dev/null || echo BRAK)"; done >"$BACKUP.tmp"; mv "$BACKUP.tmp" "$BACKUP"
    fi
    keys | put
    # terminal: Shift+Insert wkleja schowek (domyslnie zaznaczenie); Ctrl+Shift+V dziala jak dotad
    cp "$HERE/terminal-keys.css" "$CSS/terminal-keys.css"; touch "$CSS/gtk.css"
    grep -q terminal-keys.css "$CSS/gtk.css" || { printf '@import url("terminal-keys.css");\n'; cat "$CSS/gtk.css"; } >"$CSS/gtk.css.mac12"
    [[ ! -s "$CSS/gtk.css.mac12" ]] || mv "$CSS/gtk.css.mac12" "$CSS/gtk.css"; rm -f "$CSS/gtk.css.mac12"
    touch "$ACC"; sed -i "\|$PASTE|d" "$ACC"; echo "(gtk_accel_path \"$PASTE\" \"\")" >>"$ACC"
    echo "Gotowe. Terminal wczyta zmiane po zamknieciu wszystkich jego okien." ;;
restore)
    plain; rm -f "$AUTO"
    [[ ! -e "$BACKUP" ]] || put <"$BACKUP"
    rm -f "$BACKUP"; [[ ! -e "$CSS/gtk.css" ]] || sed -i '/terminal-keys.css/d' "$CSS/gtk.css"; [[ ! -e "$ACC" ]] || sed -i "\|$PASTE|d" "$ACC"
    echo "Przywrocono." ;;
*)  echo "Uzycie: $0 install|restore|load"; exit 2 ;;
esac
