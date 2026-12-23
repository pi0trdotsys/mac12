#!/bin/bash
# Kontrola przed restartem, np. po dnf upgrade. Niczego nie zmienia.   bash ~/mac12/check-reboot.sh
# Pyta o haslo, bo wpisy GRUB i initramfs czyta tylko root.
set -uo pipefail
PARAMS=(initcall_blacklist=dw_pci_driver_init mem_sleep_default=s2idle)
MODS=(facetimehd mac12_btfix macbook12-audio)
R="${CHECK_ROOT:-}"   # tylko dla testow: katalog udajacy /
bad=0; warn=0
ok()   { echo "  ok     $*"; }
stop() { echo "  STOP   $*"; bad=1; }
uwaga(){ echo "  uwaga  $*"; warn=1; }

sudo -v || { echo "STOP: bez hasla nie sprawdze parametrow jadra"; exit 1; }
echo "Parametry klawiatury:"
info="$(sudo grubby --info=ALL)" || { echo "STOP: grubby nie dziala"; exit 1; }
k=""; n=0
while IFS= read -r l; do
    case "$l" in
        kernel=*) k="${l#kernel=}"; k="${k//\"/}"; k="${k##*/vmlinuz-}"; [[ "$k" == 0-rescue-* ]] && k="ratunkowe" ;;
        args=*) n=$((n+1)); miss=""
            for p in "${PARAMS[@]}"; do [[ " ${l:6:-1} " == *" $p "* ]] || miss+=" $p"; done
            [[ -z "$miss" ]] && ok "$k" || stop "$k: brakuje$miss" ;;
    esac
done <<<"$info"
(( n )) || stop "nie odczytano zadnego wpisu GRUB"
for p in "${PARAMS[@]}"; do grep -qE "^GRUB_CMDLINE_LINUX=.*$p" "$R/etc/default/grub" || stop "/etc/default/grub: brakuje $p (nowe jadra go nie dostana)"; done

def="$(sudo grubby --default-kernel)"; def="${def##*/vmlinuz-}"
echo "Jadro po restarcie: $def (teraz $(uname -r))"
[[ -s "$R/boot/vmlinuz-$def" ]] && ok "plik jadra" || stop "brak /boot/vmlinuz-$def"
if sudo test -s "$R/boot/initramfs-$def.img"; then
    img="$(sudo lsinitrd "$R/boot/initramfs-$def.img" 2>/dev/null)"
    for m in applespi nvme; do
        if grep -qE "/$m\.ko" <<<"$img" || grep -qE "/$m\.ko" "$R/lib/modules/$def/modules.builtin"; then ok "initramfs: $m"; else stop "initramfs: brak $m"; fi
    done
else stop "brak initramfs dla $def"; fi

echo "Sterowniki dodatkowe:"
st="$(dkms status 2>/dev/null)"
for m in "${MODS[@]}"; do
    if awk -v m="$m/" -v k=", $def," 'index($0,m)==1 && index($0,k) && /: installed/{f=1} END{exit !f}' <<<"$st"; then ok "$m"
    else uwaga "$m nie jest zbudowany dla $def (sudo dkms autoinstall -k $def)"; fi
done
pgrep -x 'dnf5?|dkms|dracut|rpm' >/dev/null && stop "trwa jeszcze instalacja lub budowanie, poczekaj"
free=$(df --output=avail -m "$R/boot" | tail -1); (( free > 200 )) && ok "/boot: $free MB wolne" || uwaga "/boot: tylko $free MB wolne"

echo
if (( bad )); then echo "WYNIK: STOP, nie restartuj."; exit 1
elif (( warn )); then echo "WYNIK: mozna restartowac, ale czesc funkcji (glosniki, kamera, Bluetooth) moze nie dzialac."; exit 2
else echo "WYNIK: mozna restartowac."; fi
