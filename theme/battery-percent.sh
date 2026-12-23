#!/bin/bash
# Bateria z procentami na gornym pasku (wtyczka xfce4-power-manager). Nie zmienia kolejnosci innych wtyczek.
set -euo pipefail
q() { xfconf-query -c xfce4-panel "$@"; }
if grep -qE '^/plugins/plugin-[0-9]+ +power-manager-plugin$' <<<"$(q -lv)"; then echo "Wtyczka juz jest"; else
    q -lv >~/.config/mac12-panel-przed-bateria.txt
    mapfile -t ids < <(q -p /panels/panel-1/plugin-ids | tail -n +3)
    new=$(( $(q -l | grep -oE '^/plugins/plugin-[0-9]+' | grep -oE '[0-9]+$' | sort -n | tail -1) + 1 ))
    args=(); done=0
    for i in "${ids[@]}"; do
        args+=(-t int -s "$i")
        if [[ "$(q -p "/plugins/plugin-$i")" == systray ]]; then args+=(-t int -s "$new"); done=1; fi
    done
    (( done )) || args+=(-t int -s "$new")
    xfce4-panel --quit; for _ in $(seq 1 20); do pgrep -u "$UID" -x xfce4-panel >/dev/null || break; sleep 0.25; done
    q -p "/plugins/plugin-$new" -n -t string -s power-manager-plugin
    q -p /panels/panel-1/plugin-ids -n -a "${args[@]}"
    setsid -f xfce4-panel >/dev/null 2>&1 </dev/null
fi
xfconf-query -c xfce4-power-manager -p /xfce4-power-manager/show-panel-label -n -t int -s 1   # 1 = procent
xfconf-query -c xfce4-power-manager -p /xfce4-power-manager/show-tray-icon -n -t bool -s false
