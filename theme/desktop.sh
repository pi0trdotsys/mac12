#!/bin/bash
# Niebieski pulpit w stylu Mac OS 9 i bez dolnego panelu Xfce (bez sudo).
#   bash theme/desktop.sh apply | restore
# Definicja dolnego panelu (panel-2) zostaje w xfconf, wiec restore go przywraca.
set -euo pipefail
R=0.388 G=0.388 B=0.612     # #63639C

monitors() {  # nazwy ekranow tak, jak widzi je xfdesktop (bez xrandr)
    python3 -I -c 'import gi
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk
d = Gdk.Display.get_default()
print(*[d.get_monitor(i).get_model() for i in range(d.get_n_monitors())])'
}

panels() {  # numery paneli; panel trzeba zatrzymac, bo przy wyjsciu zapisuje swoj stan
    local args=() n
    for n in "$@"; do args+=(-t int -s "$n"); done
    xfce4-panel --quit 2>/dev/null || true
    for _ in $(seq 1 20); do pgrep -u "$UID" -x xfce4-panel >/dev/null || break; sleep 0.25; done

    xfconf-query -c xfce4-panel -p /panels -n -a "${args[@]}"
    setsid -f xfce4-panel >/dev/null 2>&1 </dev/null
}

case "${1:-}" in
apply)
    mons="$(monitors)"; [[ -n "$mons" ]] || { echo "Nie wykryto ekranu"; exit 1; }
    for m in $mons; do
        for w in $(seq 0 $(( $(xfconf-query -c xfwm4 -p /general/workspace_count) - 1 ))); do
            p=/backdrop/screen0/monitor$m/workspace$w
            xfconf-query -c xfce4-desktop -p $p/image-style -n -t int -s 0
            xfconf-query -c xfce4-desktop -p $p/color-style -n -t int -s 0
            xfconf-query -c xfce4-desktop -p $p/rgba1 -n -a -t double -s $R -t double -s $G -t double -s $B -t double -s 1
        done
    done
    if [[ "$(xfconf-query -c xfce4-panel -p /panels | tail -n +3 | xargs)" != 1 ]]; then panels 1; fi ;;
restore)
    xfconf-query -c xfce4-desktop -p /backdrop -r -R
    panels 1 2 ;;
*)  echo "Uzycie: $0 apply|restore"; exit 2 ;;
esac
