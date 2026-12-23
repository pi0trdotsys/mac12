#!/bin/bash
# Uslugi zbedne na tym laptopie: brak modemu LTE i kart chipowych, dyski bez Stratis, raporty bledow ABRT.
#   sudo bash system/services.sh trim | restore
#        bash system/services.sh status
# Zostaja: smartd (dysk), cups i avahi (drukarki), rsyslog, firewalld. Pakiety nie sa usuwane.
set -euo pipefail
UNITS=(ModemManager.service stratisd.service mcelog.service pcscd.socket
       abrtd.service abrt-journal-core.service abrt-oops.service abrt-xorg.service)
STATE="${MAC12_STATE:-/var/lib/mac12/services-off}"     # co wylaczyl trim; tylko to przywraca restore

root() { [[ $EUID -eq 0 || -n "${MAC12_STATE:-}" ]] || { echo "Uruchom przez sudo"; exit 1; }; }
case "${1:-}" in
trim)
    root; mkdir -p "$(dirname "$STATE")"; touch "$STATE"
    for u in "${UNITS[@]}"; do
        [[ "$(systemctl is-enabled "$u" 2>/dev/null || true)" == enabled ]] || continue
        grep -qxF "$u" "$STATE" || echo "$u" >>"$STATE"
        systemctl disable --now "$u"
    done
    systemctl stop pcscd.service dnf5daemon-server.service 2>/dev/null || true   # uruchamiane na zadanie
    echo "Wylaczone:"; cat "$STATE" ;;
restore)
    root; [[ -s "$STATE" ]] || { echo "Nie ma czego przywracac"; exit 0; }
    while read -r u; do systemctl enable --now "$u"; done <"$STATE"
    rm -f "$STATE"; echo "Przywrocono." ;;
status)
    for u in "${UNITS[@]}"; do printf '%-28s %-10s %s\n' "$u" "$(systemctl is-enabled "$u" 2>/dev/null || true)" "$(systemctl is-active "$u" || true)"; done ;;
*)  echo "Uzycie: $0 trim|restore|status"; exit 2 ;;
esac
