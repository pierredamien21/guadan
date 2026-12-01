# guadan — diagnostic prouvé de dépôts C/C++

[![CI](https://github.com/pierredamien21/guadan/actions/workflows/ci.yml/badge.svg)](https://github.com/pierredamien21/guadan/actions/workflows/ci.yml)
[![Version](https://img.shields.io/github/v/release/pierredamien21/guadan)](https://github.com/pierredamien21/guadan/releases)
[![Licence : MIT](https://img.shields.io/badge/licence-MIT-blue.svg)](LICENSE)

*[English version](README.md) · [Site](https://pierredamien21.github.io/guadan/) · [Rapports d'exemple](https://pierredamien21.github.io/guadan/#rapports)*

**guadan** compile un dépôt C/C++ CMake dans un conteneur isolé avec AddressSanitizer et
UndefinedBehaviorSanitizer, lance ses tests, le fuzz et passe les analyseurs statiques. Il rend
ensuite ses constats à deux niveaux de preuve :

- **Prouvé** : un défaut *observé à l'exécution* (build en échec, test qui échoue, rapport de
  sanitizer, plantage trouvé par fuzzing puis rejoué), toujours accompagné de la commande exacte
  qui le reproduit.
- **Non prouvé** : les alertes d'analyse statique (cppcheck, clang-tidy) qu'aucune exécution n'a
  confirmées.

Le niveau « prouvé » est décidé par du code déterministe, jamais par un modèle de langage. Un LLM
gratuit, facultatif, ne sert que d'outil : il répare les builds, écrit des harnais de fuzzing,
tente des tests déclencheurs bornés et explique les alertes.

![La commande de reproduction écrite dans un rapport guadan, relancée dans un terminal : UBSan signale la même erreur à muParserBytecode.cpp:159](site/img/rejeu.jpg)

*Figure 1 — La commande de reproduction d'un rapport guadan sur muparser `9e28c71`, relancée telle
quelle : même erreur UBSan, même ligne, indépendamment de l'outil qui l'a trouvée.*

---

## Sommaire

1. [Motivation](#1-motivation)
2. [Méthode](#2-méthode)
3. [Installation et utilisation](#3-installation-et-utilisation)
4. [Évaluation](#4-évaluation)
5. [Limites et menaces à la validité](#5-limites-et-menaces-à-la-validité)
6. [Reproduire les résultats](#6-reproduire-les-résultats)
7. [Organisation du dépôt](#7-organisation-du-dépôt)
8. [Citation, licence et remerciements](#8-citation-licence-et-remerciements)

## 1. Motivation

Appliqués à un code C/C++ inconnu, les analyseurs statiques produisent couramment des centaines
d'avertissements, pour la plupart sans rapport avec un défaut réel. Sur les douze défauts de
BugsC++ étudiés plus bas, cppcheck et clang-tidy émettent **3 768** alertes au total ; pour deux
défauts seulement sur douze, une alerte tombe dans le code modifié par le correctif, et c'est à
chaque fois une alerte parmi environ 555. Rien ne permet de savoir laquelle compte.

guadan inverse la règle : un constat n'est présenté comme un défaut que si le défaut a été
*exécuté* et observé par un oracle (une assertion de test ou un sanitizer), et si l'observation se
rejoue en une commande. Tout le reste est conservé, explicitement étiqueté « non prouvé ».

## 2. Méthode

### 2.1 Chaîne de traitement

```
dépôt ──copie──▶ dossier de travail (le dépôt d'origine n'est jamais modifié)
  │
  ├─ phase A, réseau autorisé : configuration CMake avec Clang 18, ASan et UBSan ; paquets apt
  │     └─ échec → le LLM propose paquets, options CMake ou drapeaux de compilation,
  │                validés par liste blanche puis essayés (deux tentatives au plus)
  ├─ phase B, sans réseau     : compilation, CTest (sortie JUnit), cppcheck, clang-tidy
  ├─ fuzzing                  : harnais libFuzzer (fourni, ou écrit par le LLM),
  │                             plantage minimisé puis rejoué sous sanitizers
  ├─ LLM (facultatif)         : tests déclencheurs bornés pour les alertes les plus graves, tri
  └─ rapport                  : rapport.json + rapport.html
```

Drapeaux de compilation : `-fsanitize=address,undefined -fno-sanitize-recover=undefined
-fno-omit-frame-pointer -g`. Le `-Werror` du projet est neutralisé par des enveloppes du
compilateur, pour qu'un avertissement ne masque pas une preuve à l'exécution.

### 2.2 Critère de preuve

Un constat est **prouvé** si et seulement si l'un des événements suivants a été observé à
l'exécution :

| Oracle | Preuve conservée dans le rapport |
|---|---|
| Échec du build | journal du build, étape en échec |
| Test CTest en échec | résultat JUnit, sortie du test |
| Rapport ASan / UBSan | rapport du sanitizer, premier cadre du projet dans la pile |
| Plantage en fuzzing | entrée minimisée, rejeu sous sanitizers |
| Test déclencheur écrit par le LLM | source du test ; il ne prouve une alerte que si un sanitizer signale un défaut *à la ligne de cette alerte* |

Chaque constat prouvé porte une commande `docker run …` autonome qui le reproduit. Le modèle de
langage n'étiquette jamais un constat : sa production ne peut qu'engendrer de nouvelles
*exécutions*, jugées ensuite par les mêmes oracles. Cette séparation vient d'une expérience
préalable où un modèle gratuit a écarté à raison cinq fausses alertes sur six, mais a déclaré
impossible à déclencher une vraie faille (ARVO 25402) ([décision D-10](docs/decisions.md)).

### 2.3 Modèle de menace

Le code analysé est considéré comme hostile.

- Exécution en deux phases : réseau pendant la seule configuration (phase A), aucun ensuite
  (`--network none`).
- `--cap-drop ALL`, `no-new-privileges`, limites de mémoire, de processus et de processeur, pile
  de 64 Mio ; les variables d'environnement de l'hôte ne sont pas transmises au conteneur.
- Image de base épinglée (`ubuntu:24.04` par empreinte).
- Toute sortie d'outil est échappée dans le rapport HTML ; un nom de test ne peut pas injecter de
  commande dans la commande de reproduction ; les DTD sont refusées à la lecture du JUnit ; un
  harnais écrit par le LLM qui redéfinit un symbole du projet est rejeté ([D-14](docs/decisions.md)).
- Avant le premier appel à un LLM, guadan indique quels extraits du dépôt seront envoyés (journaux,
  en-têtes, code autour des alertes) et à quel fournisseur. `--sans-llm` n'envoie rien.

## 3. Installation et utilisation

**Prérequis :** Linux ou WSL 2, Docker, Python ≥ 3.10. Aucune dépendance Python.

```bash
git clone https://github.com/pierredamien21/guadan && cd guadan
docker build -t guadan-outils docker/
python3 -m guadan analyse /chemin/vers/projet --sortie /tmp/rapport-guadan
```

Le rapport est écrit dans `rapport.html` et `rapport.json`. Code de sortie : `0` sans constat
prouvé, `1` avec au moins un constat prouvé, `2` en cas d'erreur d'usage.

| Option | Effet |
|---|---|
| `--apt PAQUET` | installe un paquet Ubuntu avant le build (répétable) |
| `--drapeau OPTION` | ajoute un drapeau de compilation validé, ex. `-Wno-register`, `-std=c++14` (répétable) |
| `--fuzz-duree S` | durée de la campagne de fuzzing en secondes (défaut 120 ; il faut un harnais ou une clé) |
| `--harnais F.cpp` | utilise le harnais libFuzzer fourni au lieu d'un harnais écrit par le LLM |
| `--declencheurs N` | le LLM tente un test déclencheur pour les N alertes les plus graves |
| `--sans-tri` | ne pas faire trier les alertes non prouvées par le LLM |
| `--sans-llm` | ne jamais contacter de modèle, même si une clé est définie |

**Modèle de langage (facultatif).** Toute API compatible OpenAI convient ; par défaut, l'offre
gratuite de Groq (`openai/gpt-oss-120b`).

```bash
export GUADAN_API_KEY=...        # ou GROQ_API_KEY
export GUADAN_API_URL=...        # facultatif, autre service compatible OpenAI
export GUADAN_MODEL=...          # facultatif
```

Sans clé, tout fonctionne sauf ce que fait le modèle. Une analyse avec fuzzing et tri a consommé
de 5 000 à 20 000 jetons dans nos mesures ; l'offre gratuite de Groq en accorde 200 000 par jour.

**Action GitHub.**

```yaml
- uses: actions/checkout@v4
- uses: pierredamien21/guadan@main
  with:
    chemin: .
    fuzz-duree: "120"
    cle-llm: ${{ secrets.GUADAN_API_KEY }}   # facultatif
```

Le rapport est publié en artefact `rapport-guadan`, un résumé s'affiche sur la page du job, et le
job échoue s'il y a un constat prouvé (`echouer-si-prouve: "false"` l'en empêche).

## 4. Évaluation

Protocole complet, rapports bruts et discussion : [docs/evaluation.md](docs/evaluation.md).

### 4.1 Défauts réels de BugsC++, sans LLM

**Jeu de données.** Douze défauts de [BugsC++](https://github.com/Suresoft-GLaDOS/bugscpp) dans
quatre projets CMake — cpp-peglib (1, 2, 3, 6), yaml-cpp (1, 10), exiv2 (2, 3, 4, 5), md4c (1, 2)
— figés dans [`eval/jeu.json`](eval/jeu.json). Chaque défaut est analysé dans sa version
**boguée** et sa version **corrigée**, sans LLM ni fuzzing, sur les machines x86-64 de GitHub
([`evaluation.yml`](.github/workflows/evaluation.yml)).

**Métriques.**
- *Retrouvé* : au moins un constat prouvé sur la version boguée qui n'existe pas sur la version
  corrigée (critère différentiel).
- *Localisé* : ce constat, ou un cadre de sa pile, tombe à ±2 lignes d'une ligne modifiée par le
  correctif de BugsC++.
- *Fausse preuve* : un constat attribué au défaut qui existe aussi sur la version corrigée.

**Résultats.**

| | Valeur |
|---|---|
| Builds réussis | 11 / 12 |
| Défauts retrouvés | **5 / 12**, et **5 / 5** parmi ceux dont les tests tournent sous CTest |
| Défauts localisés | 1 / 5 (cpp-peglib-2, UBSan `reference binding to null pointer`) |
| Fausses preuves | **0** |
| Alertes statiques sur les mêmes versions | 3 768 (alertes dans la zone du correctif pour 2 défauts sur 12) |

Les cinq défauts retrouvés comprennent un rapport UBSan (cpp-peglib-2), un dépassement de pile ASan
dû à une récursion infinie (yaml-cpp-1, qui persiste avec 64 Mio de pile) et trois erreurs de
logique révélées par un test en échec (cpp-peglib-1, cpp-peglib-3, yaml-cpp-10). Les six défauts
non retrouvés (exiv2, md4c) appartiennent à des projets qui lancent leurs tests par leurs propres
scripts et non par CTest : guadan n'avait rien à exécuter. cpp-peglib-6 échoue à l'édition de liens
dans ses deux versions (échec préexistant, non compté comme preuve). Tableau par cas et fichiers
`rapport.json` bruts : [`eval/resultats/`](eval/resultats/).

### 4.2 Étude de cas : muparser, avec un LLM gratuit

Sur muparser `9e28c71`, cppcheck et clang-tidy signalent 38 alertes, aucune sur les lignes
fautives. Avec un harnais de fuzzing écrit par le modèle gratuit, une campagne de 120 secondes a
prouvé un comportement indéfini dans le pré-calcul des constantes (`muParserBytecode.cpp:158–159`,
`(int)x && (int)y` et `(int)x || (int)y` sur des doubles hors de l'intervalle d'un `int`). Deux
exécutions indépendantes ont trouvé les entrées `88e8&&2` (ligne 158) et `0||5e55` (ligne 159,
après 51 995 exécutions). Avec le même harnais, la version corrigée en amont, `430ce5c`, ne donne
aucun constat prouvé après 103 963 exécutions. Les deux rapports sont publics :
[rapports d'exemple](https://pierredamien21.github.io/guadan/#rapports).

### 4.3 Ce qu'apporte le modèle de langage (études de cas)

| Projet | Action du LLM | Résultat | Jetons |
|---|---|---|---|
| `exemples/dep-manquante` | réparation de la configuration : `zlib1g-dev` | build et test réussis | 611–807 |
| `exemples/vieux-code` | réparation de la compilation : `-Wno-register` | build et test réussis | 980–1 157 |
| `exemples/parseur-fragile` | harnais de fuzzing et graines | `stack-buffer-overflow` prouvé à `parseur.cpp:12` | 7 294–8 000 |
| `exemples/alertes` | test déclencheur et tri de 3 alertes | alerte réelle prouvée, fausse alerte non prouvée à raison | 2 334–2 418 |
| muparser `9e28c71` | harnais de fuzzing, tri de 38 alertes | comportement indéfini prouvé (§ 4.2) | 15 366–20 695 |

Ce sont des études de cas qui montrent ce que le modèle apporte, pas un échantillon statistique.
La sortie du LLM n'est pas déterministe : lors d'une régénération, le harnais écrit pour
`parseur-fragile` ne compilait pas et rien n'a été prouvé ; une seconde tentative a réussi.

### 4.4 Projets actuels, fuzzés en continu

Sur des versions récentes de muparser, tinyxml2, cJSON et yaml-cpp, guadan n'a rien prouvé de
nouveau, ce qu'on attend de projets fuzzés en continu par OSS-Fuzz. L'exercice a révélé une fausse
preuve de guadan lui-même (une récursion profonde voulue de cJSON débordait une pile de 8 Mio sous
sanitizers), corrigée en donnant 64 Mio de pile à chaque conteneur ([D-16](docs/decisions.md) ;
détail dans [docs/demo-projets.md](docs/demo-projets.md)).

## 5. Limites et menaces à la validité

- **Échantillon réduit.** Douze défauts dans quatre projets ; les chiffres décrivent ces cas, pas
  les projets C/C++ en général.
- **Découverte des tests.** Seul CTest est exécuté ; les projets à lanceur de tests maison ne
  donnent aucune preuve à l'exécution au-delà du build (6 des 12 défauts).
- **Réglages manuels.** exiv2 et cpp-peglib ont demandé des paquets et drapeaux déclarés (listés
  dans l'évaluation) ; le LLM sait les proposer mais n'a pas été utilisé, pour la reproductibilité
  et le quota.
- **Portée du fuzzing.** Le fuzzing ne trouve que ce que son harnais atteint dans le temps donné,
  et ne faisait pas partie de l'expérience BugsC++.
- **Localisation grossière.** ±2 lignes autour du correctif ; un défaut peut se manifester loin de
  sa correction.
- **Architectures.** x86-64 pour BugsC++, ARM64 pour les études de cas avec LLM.
- **Périmètre.** CMake et Linux seulement ; les dépendances absentes doivent s'installer par apt.
- **Comparaison de modèles.** Groq face à un modèle local n'a pas été mesuré.

## 6. Reproduire les résultats

```bash
# tests unitaires (sans Docker), puis tests d'intégration (image Docker requise)
python3 -m pytest -q -m "not docker"
python3 -m pytest -q -m docker

# évaluation BugsC++ sur les machines de GitHub, puis agrégation des rapports bruts
gh workflow run evaluation.yml
python3 -m eval.agreger eval/resultats

# projets d'exemple au résultat connu d'avance
python3 -m guadan analyse exemples/debordement-tas --sortie /tmp/r --sans-llm
```

Résultat attendu de chaque projet d'exemple : [`exemples/README.md`](exemples/README.md).

## 7. Organisation du dépôt

| Chemin | Contenu |
|---|---|
| `guadan/` | l'outil : bac à sable, build, tests, sanitizers, analyse statique, fuzzing, client LLM, rapport |
| `docker/` | image d'outils épinglée (Clang 18, cppcheck, clang-tidy, libFuzzer) et enveloppes du compilateur |
| `tests/` | tests unitaires et d'intégration |
| `exemples/` | petits projets CMake au résultat connu d'avance |
| `eval/` | jeu BugsC++ figé, script d'agrégation, résultats bruts |
| `docs/` | décisions de conception (`decisions.md`), évaluation, études, recherche préalable |
| `site/` | site du projet et rapports d'exemple publiés |
| `action.yml` | action GitHub |

## 8. Citation, licence et remerciements

```bibtex
@software{guadan,
  title  = {guadan: proven diagnostics for C/C++ repositories},
  author = {pierredamien21},
  year   = {2026},
  url    = {https://github.com/pierredamien21/guadan},
  note   = {Version 0.1.0}
}
```

Distribué sous [licence MIT](LICENSE).

Les défauts de l'évaluation viennent de [BugsC++](https://github.com/Suresoft-GLaDOS/bugscpp) et
d'[ARVO](https://github.com/n132/ARVO-Meta), elles-mêmes issues d'OSS-Fuzz. L'étude de cas utilise
[muparser](https://github.com/beltoforion/muparser) (licence BSD), dont les auteurs avaient déjà
corrigé le défaut en amont.
