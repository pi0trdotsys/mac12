#!/bin/bash
# Domyslna przegladarka dla linkow i dla Xfce (bez sudo).   bash apps/domyslna-przegladarka.sh falkon | firefox
set -euo pipefail
case "${1:-}" in
falkon)  app=org.kde.falkon.desktop ;;
firefox) app=org.mozilla.firefox.desktop ;;
*)  echo "Uzycie: $0 falkon|firefox"; exit 2 ;;
esac
[[ -f "/usr/share/applications/$app" ]] || { echo "Brak programu: $1"; exit 1; }
H="$HOME/.local/share/xfce4/helpers"; RC="$HOME/.config/xfce4/helpers.rc"
if [[ "$1" == falkon ]]; then    # Xfce nie ma gotowego wpisu dla Falkona
    mkdir -p "$H"
    cat >"$H/falkon.desktop" <<'D'
[Desktop Entry]
Version=1.0
Type=X-XFCE-Helper
NoDisplay=true
Name=Falkon
Icon=org.kde.falkon
StartupNotify=true
X-XFCE-Category=WebBrowser
X-XFCE-Binaries=falkon;
X-XFCE-Commands=%B;
X-XFCE-CommandsWithParameter=%B "%s";
D
fi
mkdir -p "$(dirname "$RC")"; touch "$RC"
sed -i '/^WebBrowser=/d' "$RC"; echo "WebBrowser=$1" >>"$RC"
xdg-mime default "$app" x-scheme-handler/http x-scheme-handler/https text/html application/xhtml+xml
echo "Domyslna przegladarka: $1"
