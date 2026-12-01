#!/usr/bin/env bash
# Rend les scènes fixes de la vidéo (video/scenes.html) en PNG 1080 x 1350, avec Edge sans interface.
# À lancer depuis Git Bash sous Windows. Sortie : video/sortie/scenes/<scène>.png
set -euo pipefail
V="$(cd "$(dirname "$0")" && pwd)"
EDGE="/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
S="$V/sortie/scenes"; mkdir -p "$S"
URL="file:///$(cygpath -m "$V/scenes.html" | sed 's/ /%20/g')"
for s in titre carte-1 carte-2 carte-3 carte-4 carte-5 alertes idee idee:0 idee:1 idee:2 idee:3 \
         term-3a term-3a-fin term-3b term-3c resultats essai fin; do
  "$EDGE" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 \
    --virtual-time-budget=4000 --window-size=1080,1350 \
    --screenshot="$(cygpath -w "$S/${s/:/-}.png")" "$URL?s=$s" 2>/dev/null
done
ls "$S"
