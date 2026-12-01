#!/usr/bin/env bash
# Enregistre les séquences de terminal réelles de la vidéo (T30), dans WSL, avec asciinema.
# Prérequis : image guadan-outils, lanceur ~/.local/bin/guadan, clé Groq dans ~/.bashrc,
# muparser cloné dans ~/guadan-travail/muparser. Usage : enregistrer.sh <dossier de sortie>
set -euo pipefail
S="${1:?dossier de sortie}"; mkdir -p "$S"
T=~/guadan-travail
# lanceur « guadan » propre à ce script : rien n'est modifié dans la configuration du shell
export PATH="$S/bin:$PATH"; mkdir -p "$S/bin"
printf '#!/bin/sh\nexec env PYTHONPATH="%s" python3 -m guadan "$@"\n' "$(cd "$(dirname "$0")/.." && pwd)" > "$S/bin/guadan"
chmod +x "$S/bin/guadan"
COLS=64; ROWS=30

seq() { # nom, commande affichée, commande exécutée ; un fichier de script évite tout échappement
  { printf 'printf "\\033[1;33m$\\033[0m %%s\\n" %q\nsleep 1\n%s\nsleep 3\n' "$2" "$3"; } > "$S/$1.sh"
  asciinema rec --overwrite -q --cols "$COLS" --rows "$ROWS" -c "bash $(printf %q "$S/$1.sh")" "$S/$1.cast"
}

cd "$T"
git -C muparser checkout -q 9e28c71   # version qui contient le défaut de la ligne 158
rm -rf rapport
seq 1-analyse "guadan analyse muparser --sortie rapport --fuzz-duree 120" \
    "guadan analyse muparser --sortie rapport --fuzz-duree 120 || true"

# la commande de reproduction écrite dans le rapport, rejouée telle quelle
REPRO=$(python3 -c "import json; r=json.load(open('rapport/rapport.json')); print(r['prouves'][0]['reproduction'])")
seq 2-reproduction "${REPRO:0:60}…" "$REPRO || true"

# la version actuelle de muparser, avec le même harnais : plus rien
cp rapport/travail/fuzz/harnais.cpp harnais.cpp
git -C muparser checkout -q 430ce5c
rm -rf rapport-corrige
seq 3-version-corrigee "guadan analyse muparser --harnais harnais.cpp --fuzz-duree 60 --sans-llm" \
    "guadan analyse muparser --sortie rapport-corrige --harnais harnais.cpp --fuzz-duree 60 --sans-llm || true"
git -C muparser checkout -q 9e28c71
ls -l "$S"
