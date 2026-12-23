#!/bin/bash
# Dodatki Mac OS 9 (bez sudo): czcionka, ikony paska, tapeta, kursor, dzwieki, terminal, Kawa.
#   bash theme/extras.sh install | restore      Po theme/macos9.sh install uruchomic ponownie.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; SHARE="$HOME/.local/share"; GTK="$HOME/.config/gtk-3.0"
BACKUP="$HOME/.config/mac12-extras-backup.txt"; WALL="$SHARE/backgrounds/mac12-splot.png"
T=xfce4-terminal
PAL='#000000;#B00000;#007000;#805000;#0000B0;#900090;#006C80;#707070;#505050;#D00000;#008800;#A06800;#3333CC;#B000B0;#008499;#303030'
settings() { cat <<S
xfwm4 /general/title_font string Mac12 System 13
xsettings /Gtk/CursorThemeName string Mac12-Classic
xsettings /Net/SoundThemeName string Mac12
xsettings /Net/EnableEventSounds bool true
xsettings /Net/EnableInputFeedbackSounds bool true
xsettings /Gtk/Modules string canberra-gtk-module
xfce4-panel /plugins/plugin-1/button-icon string mac12-menu
$T /color-foreground string #000000
$T /color-background string #FFFFFF
$T /color-cursor-use-default bool false
$T /color-cursor string #63639C
$T /color-cursor-foreground string #FFFFFF
$T /color-selection-use-default bool false
$T /color-selection string #000000
$T /color-selection-background string #CCCCFF
$T /color-palette string $PAL
$T /font-use-system bool false
$T /font-name string DejaVu Sans Mono 10
S
    xfconf-query -c xfce4-desktop -l | grep -E '^/backdrop/.*/image-style$' | sed 's|/image-style$||' | while read -r p; do
        echo "xfce4-desktop $p/last-image string $WALL"; echo "xfce4-desktop $p/image-style int 5"; done
}
case "${1:-}" in
install)
    tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT; python3 -I "$HERE/make-assets.py" "$tmp"
    install -Dm644 "$HERE/font/Mac12System.otf" "$SHARE/fonts/mac12/Mac12System.otf"; fc-cache "$SHARE/fonts"
    install -Dm644 "$tmp/mac12-splot.png" "$WALL"
    mkdir -p "$SHARE/sounds" ~/.icons
    rm -rf "$SHARE/sounds/Mac12" ~/.icons/Mac12-Classic
    cp -r "$tmp/sounds/Mac12" "$SHARE/sounds/"; cp -r "$tmp/cursors/Mac12-Classic" ~/.icons/
    python3 -I "$HERE/icons.py" ~/.icons/NineIcons
    python3 -I "$HERE/app-icons.py" ~/.icons/NineIcons
    install -Dm755 "$HERE/../apps/mac12-kawa" ~/.local/bin/mac12-kawa
    sed "s|@HOME@|$HOME|" "$HERE/../apps/mac12-kawa.desktop" >"$tmp/mac12-kawa.desktop"
    install -Dm644 "$tmp/mac12-kawa.desktop" "$SHARE/applications/mac12-kawa.desktop"
    install -Dm644 "$tmp/mac12-kawa.desktop" ~/.config/autostart/mac12-kawa.desktop
    install -Dm644 "$HERE/panel-font.css" "$GTK/panel-font.css"
    grep -qs panel-font.css "$GTK/gtk.css" || echo '@import url("panel-font.css");' >>"$GTK/gtk.css"
    # awatar konta: AccountsService (ekran logowania) i ~/.face
    mkdir -p "$SHARE/mac12"; python3 -I "$HERE/avatar.py" "$SHARE/mac12/awatar.png"
    [[ ! -f "$HERE/../local/awatar.png" ]] || cp "$HERE/../local/awatar.png" "$SHARE/mac12/awatar.png"   # wlasny, poza repo
    cp "$SHARE/mac12/awatar.png" ~/.face
    busctl call org.freedesktop.Accounts "/org/freedesktop/Accounts/User$UID" org.freedesktop.Accounts.User SetIconFile s "$SHARE/mac12/awatar.png"
    if [[ ! -e "$BACKUP" ]]; then
        settings | while read -r c p t _; do
            if v="$(xfconf-query -c "$c" -p "$p" 2>/dev/null)"; then echo "$c $p $t $v"; else echo "$c $p BRAK"; fi
        done >"$BACKUP.tmp"; mv "$BACKUP.tmp" "$BACKUP"
    fi
    settings | while read -r c p t v; do xfconf-query -c "$c" -p "$p" -n -t "$t" -s "$v"; done
    # programy zasobnika pamietaja stare ikony
    i="$(xfconf-query -c xsettings -p /Net/IconThemeName)"; xfconf-query -c xsettings -p /Net/IconThemeName -s Adwaita; sleep 1
    xfconf-query -c xsettings -p /Net/IconThemeName -s "$i"; xfce4-panel -r
    pgrep -f '[b]in/mac12-kawa' >/dev/null || setsid -f ~/.local/bin/mac12-kawa >/dev/null 2>&1 </dev/null
    echo "Gotowe. Dzwieki, kursor i czcionka obejma wszystko po ponownym zalogowaniu." ;;
restore)
    while read -r c p t v; do
        if [[ "$t" == BRAK ]]; then xfconf-query -c "$c" -p "$p" -r 2>/dev/null || true; else xfconf-query -c "$c" -p "$p" -n -t "$t" -s "$v"; fi
    done <"$BACKUP"
    sed -i '/panel-font.css/d' "$GTK/gtk.css"; pkill -f '[b]in/mac12-kawa' || true; rm -f ~/.config/autostart/mac12-kawa.desktop
    xfce4-panel -r; echo "Przywrocono. Pliki dodatkow i ikony paska zostaly na dysku." ;;
*)  echo "Uzycie: $0 install|restore"; exit 2 ;;
esac
