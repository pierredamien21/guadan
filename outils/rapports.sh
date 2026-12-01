#!/usr/bin/env bash
# Régénère les vrais rapports publiés dans site/rapports/<cas>/ avec le code actuel, dans WSL.
# Les chemins de la machine sont remplacés par /chemin/vers. Le rapport muparser vient de
# video/enregistrer.sh (même exécution que la vidéo) : le lancer avant.
# Usage : bash -ic 'bash outils/rapports.sh'  (-i pour la clé Groq de ~/.bashrc)
set -euo pipefail
R="$(cd "$(dirname "$0")/.." && pwd)"
T=$(mktemp -d)
export PYTHONPATH="$R"

publier() { # cas, dossier de sortie de guadan
  mkdir -p "$R/site/rapports/$1"
  sed "s#$2#/chemin/vers#g" "$2/rapport.html" > "$R/site/rapports/$1/index.html"
}

for c in debordement-tas ub-entier vieux-code dep-manquante; do
  python3 -m guadan analyse "$R/exemples/$c" --sortie "$T/$c" --fuzz-duree 0 || true
  publier "$c" "$T/$c"
done
python3 -m guadan analyse "$R/exemples/alertes" --sortie "$T/alertes" --declencheurs 3 --fuzz-duree 0 || true
publier alertes "$T/alertes"
python3 -m guadan analyse "$R/exemples/parseur-fragile" --sortie "$T/parseur-fragile" --fuzz-duree 60 || true
publier parseur-fragile "$T/parseur-fragile"
publier muparser ~/guadan-travail/rapport

# aucun chemin de la machine ne doit rester
! grep -l -e "$T" -e "$R" -e "$HOME" "$R"/site/rapports/*/index.html
rm -rf "$T"
