#!/bin/bash
# Szuka zawieszen Wi-Fi: pinguje router przez karte Wi-Fi (takze gdy telefon jest podlaczony kablem).
#   bash wifi/test.sh [sekundy]
T=${1:-90}; I=${WIFI_IF:-$(basename "$(dirname "$(ls -d /sys/class/net/*/wireless | head -1)")")}
G=$(ip -4 route show default dev "$I" | awk '{print $3;exit}')
[[ -n "$G" ]] || { echo "Wi-Fi nie jest polaczone"; echo "WYNIK: BRAK POLACZENIA"; exit 1; }
[[ -n "${QUIET:-}" ]] || { echo "Mierze $T s przez $I, nie przelaczaj sieci..."; iw dev "$I" link | grep -E 'freq|signal'; }
ping -I "$I" -D -O -i 0.2 -w "$T" "$G" | awk -F'[][]' '/^\[/{if(!a)a=$2; z=$2} /bytes from/{r++; if($2-(p?p:a)>0.7) s=s sprintf(" %.1fs",$2-(p?p:a)); p=$2} /no answer/{l++}
  END{if(z-(p?p:a)>0.7) s=s sprintf(" %.1fs(na koncu)",z-(p?p:a)); printf "odpowiedzi %d, brak %d, przerwy:%s\n",r,l,s?s:" zadnych"; print (l>5||!r?"WYNIK: Wi-Fi sie zawiesza":"WYNIK: OK")}'
