#!/bin/bash
# Gladzik jak w macOS, tylko dla biezacego uzytkownika (bez sudo).
# Gesty wymagaja pakietu i uslugi: sudo dnf install touchegg && sudo systemctl enable --now touchegg
#   bash touchpad/setup.sh
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
# Stukniecie = klikniecie. Naturalne przewijanie i prawy klik dwoma palcami sa juz wlaczone.
xfconf-query -c pointers -p /Apple_SPI_Touchpad/Properties/libinput_Tapping_Enabled -n -t int -s 1
install -Dm 644 "$here/touchegg.conf" ~/.config/touchegg/touchegg.conf
echo "Gotowe."
