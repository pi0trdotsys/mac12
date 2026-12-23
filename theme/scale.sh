#!/bin/bash
# Wieksze czcionki i elementy interfejsu (Xfce, X11, ekran 2304x1440), bez sudo.
#   bash theme/scale.sh big [DPI]   elementy 2x, czcionki wg DPI (domyslnie 80, czyli 167%; 72=150%, 88=183%)
#   bash theme/scale.sh restore     ustawienia sprzed pierwszego powiekszenia
# Uruchamiac po theme/macos9.sh install, bo tamten skrypt ustawia wlasne DPI i panel.
set -euo pipefail
P9_URL=https://github.com/grassmunk/Platinum9.git
P9_REV=d3d2080c1a2d5772714d089d1dc1daeeb41db008
HERE="$(cd "$(dirname "$0")" && pwd)"
FRAME="$HOME/.themes/PlatiPlus-2x"
BACKUP="$HOME/.config/mac12-scale-backup.tsv"

settings() { cat <<S
xsettings|/Gdk/WindowScalingFactor|int|2
xsettings|/Xft/DPI|int|$1
xsettings|/Gtk/CursorThemeName|string|Adwaita
xsettings|/Gtk/CursorThemeSize|int|24
xfwm4|/general/theme|string|PlatiPlus-2x
xfce4-panel|/panels/panel-1/size|uint|24
S
}

make_frame() {  # PlatiPlus (22 px) powiekszony dokladnie 2x: kazdy piksel XPM powielony
    local tmp; tmp="$(mktemp -d)"
    git clone -q "$P9_URL" "$tmp/p9"
    git -C "$tmp/p9" -c advice.detachedHead=false checkout -q "$P9_REV"
    python3 -I - "$tmp/p9/PlatiPlus/xfwm4" "$tmp/out" <<'PY'
import os, re, sys
src, dst = sys.argv[1:]
os.makedirs(dst)
for n in sorted(os.listdir(src)):
    p = os.path.join(src, n)
    if n == 'themerc':
        t = open(p).read()
        t = re.sub(r'(?m)^((?:button_offset|button_spacing|title_\w*offset\w*|maximized_offset)=)(-?\d+)',
                   lambda m: m[1] + str(2 * int(m[2])), t)
        open(os.path.join(dst, n), 'w').write(t)
    elif n.endswith('.xpm'):
        s = re.findall(r'"((?:[^"\\]|\\.)*)"', open(p, encoding='latin-1').read())
        h = s[0].split(); w, r, c, cpp = map(int, h[:4])
        rows = s[1 + c:1 + c + r]
        assert len(rows) == r and all(len(x) == w * cpp for x in rows), n
        out = [f'{2*w} {2*r} {c} {cpp}'] + s[1:1 + c]
        for x in rows:
            y = ''.join(x[i:i + cpp] * 2 for i in range(0, len(x), cpp))
            out += [y, y]
        open(os.path.join(dst, n), 'w', encoding='latin-1').write(
            '/* XPM */\nstatic char * x[] = {\n' + ',\n'.join(f'"{l}"' for l in out) + '};\n')
PY
    python3 -I "$HERE/buttons.py" "$tmp/out"; touch "$tmp/out/.przyciski-1"
    mkdir -p "$FRAME"; rm -rf "$FRAME/xfwm4"; mv "$tmp/out" "$FRAME/xfwm4"; rm -rf "$tmp"
}

case "${1:-}" in
big)
    dpi="${2:-80}"
    [[ "$dpi" =~ ^[0-9]+$ ]] && (( dpi >= 60 && dpi <= 110 )) || { echo "DPI: 60-110"; exit 2; }
    [[ -e "$FRAME/xfwm4/.przyciski-1" ]] || make_frame
    if [[ ! -e "$BACKUP" ]]; then
        settings "$dpi" | while IFS='|' read -r ch p t _; do
            printf '%s|%s|%s|%s\n' "$ch" "$p" "$t" "$(xfconf-query -c "$ch" -p "$p")"
        done >"$BACKUP.tmp"; mv "$BACKUP.tmp" "$BACKUP"
    fi
    settings "$dpi" | while IFS='|' read -r ch p t v; do xfconf-query -c "$ch" -p "$p" -n -t "$t" -s "$v"; done
    # Przy skali 2x zasobnik ukladal ikony w dwoch nachodzacych rzedach.
    for id in $(xfconf-query -c xfce4-panel -lv | awk '$2=="systray"{print $1}'); do
        xfconf-query -c xfce4-panel -p "$id/single-row" -n -t bool -s true
    done
    xfce4-panel -r
    echo "Gotowe. Wyloguj sie i zaloguj, zeby objelo wszystkie programy." ;;
restore)
    while IFS='|' read -r ch p t v; do xfconf-query -c "$ch" -p "$p" -n -t "$t" -s "$v"; done <"$BACKUP"
    echo "Przywrocono." ;;
*)  echo "Uzycie: $0 big [DPI] | restore"; exit 2 ;;
esac
