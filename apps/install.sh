#!/bin/bash
# Instaluje programy z apps/lista.txt bez pakietow zalecanych (xournalpp ciagnalby caly TeX Live).
set -euo pipefail
mapfile -t P < <(grep -v '^#' "$(dirname "$0")/lista.txt" | awk 'NF{print $1}')
sudo dnf install --setopt=install_weak_deps=False "${P[@]}"
