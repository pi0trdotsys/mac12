#!/bin/bash
# Lzejszy pasek: bez wolnego miejsca na dysku, swapu, sieci i czasu dzialania; zegar w jednym wierszu (bez sudo).
#   bash theme/panel.sh slim | restore
# Zmienia tylko te elementy, reszta ukladu zostaje. Numery wtyczek odczytuje z ustawien.
set -euo pipefail
BACKUP="$HOME/.config/mac12-panel-slim-backup.txt"; C=xfce4-panel; IDS=/panels/panel-1/plugin-ids
get() { xfconf-query -c $C -p "$1" 2>/dev/null; }
plugin() { xfconf-query -c $C -l | grep -E '^/plugins/plugin-[0-9]+$' | while read -r p; do [[ "$(get "$p")" != "$1" ]] || echo "$p"; done | head -1; }
ids() { get $IDS | tail -n +3 | xargs; }
settings() {
    local load clock; load="$(plugin systemload)"; clock="$(plugin clock)"
    if [[ -n "$load" ]]; then for x in swap network uptime; do echo "$load/$x/enabled bool false"; done; fi
    [[ -z "$clock" ]] || printf '%s\n' "$clock/digital-layout uint 3" "$clock/digital-time-format string %a %-d %b  %H:%M" "$clock/digital-time-font string Mac12 System 11"
}
put() { while read -r p t v; do if [[ "$t" == BRAK ]]; then xfconf-query -c $C -p "$p" -r 2>/dev/null || true; else xfconf-query -c $C -p "$p" -n -t "$t" -s "$v"; fi; done; }
stop() {  # dzialajacy pasek przy wyjsciu zapisuje swoj uklad, wiec najpierw trzeba go zamknac
    xfce4-panel --quit >/dev/null 2>&1 || true
    for _ in $(seq 1 20); do pgrep -u "$UID" -x xfce4-panel >/dev/null || return 0; sleep 0.25; done
}
start() { setsid -f xfce4-panel >/dev/null 2>&1 </dev/null; }
set_ids() { local a=() n; for n in "$@"; do a+=(-t int -s "$n"); done; xfconf-query -c $C -p $IDS -n -a "${a[@]}"; }
case "${1:-}" in
slim)
    if [[ ! -e "$BACKUP" ]]; then
        { echo "ids $(ids)"; settings | while read -r p t _; do if v="$(get "$p")"; then echo "$p $t $v"; else echo "$p BRAK"; fi; done; } >"$BACKUP.tmp"; mv "$BACKUP.tmp" "$BACKUP"
    fi
    disk="$(plugin fsguard)"; keep=()
    for n in $(ids); do [[ "/plugins/plugin-$n" == "$disk" ]] || keep+=("$n"); done
    stop; set_ids "${keep[@]}"; settings | put; start ;;
restore)
    [[ -e "$BACKUP" ]] || { echo "Brak kopii: $BACKUP"; exit 1; }
    read -r _ old < <(head -1 "$BACKUP"); stop
    # shellcheck disable=SC2086
    set_ids $old
    tail -n +2 "$BACKUP" | put; rm -f "$BACKUP"; start ;;
*)  echo "Uzycie: $0 slim|restore"; exit 2 ;;
esac
