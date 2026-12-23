#!/bin/bash
# Porownuje mozliwe naprawy zawieszen Wi-Fi, po ok. 70 s kazda (razem ok. 7 min). Niczego nie zapisuje na stale;
# na koncu przywraca zwykly sterownik i Bluetooth.   sudo bash wifi/diagnose.sh "NAZWA SIECI"
# Uwaga: przeladowanie sterownika moze samo zepsuc 5 GHz do restartu (opisane dla BCM43602), wiec wynik "zawiesza sie"
# nie wyklucza naprawy. Najpierw probuj z /etc/modules-load.d/mac12-bluetooth.conf wylaczonym i pelnym wylaczeniem komputera.
set -uo pipefail
[[ $EUID -eq 0 ]] || { echo "Uruchom przez sudo"; exit 1; }
HERE="$(cd "$(dirname "$0")" && pwd)"; NET="${1:?Podaj nazwe sieci}"; S="${2:-60}"; OUT="$(mktemp)"
grep -Fxq "$NET" <<<"$(nmcli -t -f NAME con show)" || { echo "Nie ma zapisanej sieci: $NET"; exit 1; }
unload() { modprobe -r brcmfmac_wcc 2>/dev/null; modprobe -r brcmfmac; }
finish() { trap - EXIT; echo "Przywracam zwykle ustawienia..."; unload; modprobe brcmfmac; modprobe mac12_btfix 2>/dev/null; sleep 5; nmcli -w 30 con up "$NET" >/dev/null 2>&1
    echo; echo "=== PODSUMOWANIE ==="; cat "$OUT"; rm -f "$OUT"; }
trap finish EXIT; trap 'exit 1' INT TERM
try() {  # opis, parametry modulu
    local d="$1" ok=0; shift; echo ">>> $d"; unload || { echo "$d: nie dalo sie przeladowac sterownika" | tee -a "$OUT"; return; }
    modprobe brcmfmac "$@"; sleep 5
    for _ in 1 2 3; do nmcli -w 30 con up "$NET" >/dev/null 2>&1 && { ok=1; break; }; sleep 3; done
    (( ok )) || { echo "$d: brak polaczenia" | tee -a "$OUT"; return; }
    sleep 2; echo "$d: $(QUIET=1 bash "$HERE/test.sh" "$S" | tr '\n' ' ')" | tee -a "$OUT"
}
try "1. zwykly sterownik po przeladowaniu"
try "2. bez wewnetrznego roamingu" roamoff=1
try "3. bez obslugi WPA w karcie" feature_disable=0x82000
try "4. oba naraz" roamoff=1 feature_disable=0x82000
modprobe -r mac12_btfix && try "5. bez modulu Bluetooth"
