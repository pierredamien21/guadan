# Journal des décisions

Une décision n'est jamais effacée. Si elle change, on ajoute une nouvelle entrée qui dit laquelle
elle remplace. Statuts : acceptée, remplacée par D-xx.

## D-01 — Cible : C/C++ avec CMake uniquement
- **Date** : 2026-11-13 — **Statut** : acceptée
- **Pourquoi** : preuve objective par les sanitizers, jeux de bugs réels exploitables, les outils
  grand public ne compilent pas le code.
- **Écarté** : Python seul (preuve moins objective), les deux langages (trop pour une personne).
- **Conséquence** : le build automatique C/C++ échoue souvent ; périmètre restreint et annoncé.
- **Source** : `docs/research/choix-cible-codeguardian.md`

## D-02 — Rapport à deux niveaux : prouvé, non prouvé
- **Date** : 2026-11-13 — **Statut** : acceptée
- **Pourquoi** : la règle « sans preuve, pas de constat » donnerait trop peu de résultats, la
  génération d'une preuve ne réussissant que dans 20 à 30 % des cas en un essai selon la recherche.
- **Écarté** : rapport limité aux seuls constats prouvés.
- **Conséquence** : le filtre « prouvé » est appliqué par du code, jamais par le LLM.

## D-03 — Pipeline déterministe, LLM à trois endroits
- **Date** : 2026-11-13 — **Statut** : acceptée
- **Pourquoi** : lancer CMake, CTest ou un analyseur ne demande pas de LLM.
- **Écarté** : les six agents spécialisés de l'idée d'origine.
- **Conséquence** : le LLM sert à diagnostiquer un échec de build, écrire un test déclencheur,
  expliquer un constat. LangGraph sert à l'enchaînement, à la reprise et à la validation humaine.

## D-04 — Rendu : outil Docker, action GitHub, site vitrine statique
- **Date** : 2026-11-13 — **Statut** : acceptée
- **Pourquoi** : utilisable par d'autres et gratuit à héberger sur un dépôt public.
- **Écarté** : service web où l'on colle son dépôt (coût des serveurs et du modèle, exécution de
  code inconnu), application de bureau (n'apporte rien de plus que le rapport HTML).

## D-05 — Modèle : tout service compatible avec le format d'API d'OpenAI, gratuit par défaut
- **Date** : 2026-11-13 — **Statut** : acceptée, modèle précis à choisir à l'étape 0
- **Pourquoi** : aucun coût, ni pour le projet ni pour ses utilisateurs, qui branchent un modèle local
  ou une offre gratuite.
- **Conséquence** : un modèle plus faible donne moins de constats prouvés ; la comparaison entre
  modèles entre dans l'évaluation.

## D-06 — Abandon du nom « CodeGuardian »
- **Date** : 2026-11-13 — **Statut** : acceptée, nom définitif à choisir
- **Pourquoi** : Rubrik et Akamai ont chacun un produit « Code Guardian ».
- **Conséquence** : « Guadan » sert de nom de travail ; sa disponibilité n'est pas vérifiée.

## D-07 — Jeux de bugs sur les machines GitHub x86-64, développement en natif ARM64
- **Date** : 2026-11-13 — **Statut** : acceptée
- **Pourquoi** : la machine de développement est en ARM64, ARVO et BugsC++ sont en amd64
  uniquement, et AddressSanitizer plante sous émulation QEMU (`CHECK failed:
  sanitizer_allocator_primary32.h:292`) alors qu'il fonctionne en natif ARM64.
- **Écarté** : émulation x86-64 locale (preuve par sanitizer impossible).
- **Conséquence** : il faut un dépôt GitHub public dès l'étape 0. L'outil doit fonctionner sur
  arm64 et sur amd64. Les petits dépôts d'exemple servent au développement local.

## D-08 — Modèle par défaut : Groq gratuit ; l'action GitHub fonctionne aussi sans modèle
- **Date** : 2026-11-23 — **Statut** : acceptée ; précise D-05 sans la remplacer
- **Pourquoi** : GitHub Models est retiré depuis le 2026-07-30, API comprise : le `GITHUB_TOKEN`
  ne donne plus accès à aucun modèle gratuit. Groq publie des limites gratuites utilisables
  (gpt-oss-120b : 30 req/min, 1 000 req/jour, 8 000 jetons/min, 200 000 jetons/jour). Mistral,
  Hugging Face, Together et Cerebras n'ont pas d'API gratuite sans paiement.
- **Écarté** : Gemini gratuit par défaut (quotas non publiés, données utilisées pour
  l'entraînement, et ses conditions réservent aux services payants les applications proposées
  à des utilisateurs de l'EEE, de Suisse et du Royaume-Uni). Il reste possible au choix de
  l'utilisateur. Modèle local par défaut (trop lent sans GPU) : gardé comme mode « rien ne sort ».
- **Conséquences** :
  - L'action GitHub demande une clé fournie par l'utilisateur, en secret. Sans clé, elle
    produit quand même le rapport sans LLM (build, tests, sanitizers, alertes non prouvées).
  - Le plafond de 8 000 jetons/min impose de tronquer les logs envoyés au modèle.
  - Le code de l'utilisateur part chez un tiers : l'outil doit le dire avant le premier appel.
- **Source** : `docs/research/modeles-gratuits.md`

## D-09 — Les bugs connus peuvent aussi être rejoués en natif, en recompilant depuis les sources
- **Date** : 2026-11-23 — **Statut** : acceptée ; complète D-07 sans la remplacer
- **Pourquoi** : `experiences/etape0/temoin_25402.sh` extrait la preuve de concept de l'image
  ARVO sans la lancer, recompile muparser avec Clang et ASan, et reproduit la faille sur ARM64
  en 18 s (`heap-buffer-overflow`, `READ of size 8`, `muParserBase.cpp:1242`).
- **Conséquence** : les images x86-64 restent réservées aux machines GitHub, mais le
  développement local peut utiliser de vrais bugs, à condition de recompiler le projet.

## D-10 — Rôle du LLM : trier et outiller, pas prouver seul chaque alerte
- **Date** : 2026-11-23 — **Statut** : acceptée le 2026-11-23
- **Pourquoi** (expériences de l'étape 0, `experiences/etape0/`) :
  - Les 40 alertes de cppcheck et clang-tidy sur muparser ratent la vraie faille (ARVO 25402).
  - Groq `gpt-oss-120b` gratuit, sur 6 cas : aucune fausse preuve, et les 5 fausses alertes sont
    écartées avec une raison juste (vérifiée pour les alertes 1 et 2). Mais il déclare la vraie
    faille « impossible à déclencher », y compris avec la fonction fautive en contexte.
  - libFuzzer 5 min (avec ou sans graines et dictionnaire, environ 520 000 exécutions) ne la
    trouve pas non plus. La preuve de concept d'ARVO la déclenche en 18 s.
  - Le plafond gratuit de Groq (8 000 jetons/min) interdit d'envoyer un fichier de 1 900 lignes.
- **Proposition** :
  - Les preuves viennent d'abord des tests existants et de campagnes de fuzzing longues sous
    sanitizers (sur les machines GitHub), pas de tests écrits par le LLM alerte par alerte.
  - Le LLM sert à : diagnostiquer les échecs de build, écrire harnais, graines et dictionnaires
    de fuzzing, trier les alertes non prouvées en expliquant pourquoi, expliquer les preuves.
  - La génération de tests déclencheurs reste une tentative bornée, jamais une promesse.
  - D-02 (rapport prouvé / non prouvé, filtre appliqué par du code) est inchangée.
- **À trancher** : valider, ou retester avec un modèle plus fort avant de décider.

## D-11 — Pipeline en Python sans framework ; LangGraph seulement si l'étape 2 le justifie
- **Date** : 2026-11-23 — **Statut** : acceptée ; remplace la partie LangGraph de D-03
- **Pourquoi** : depuis D-10, le pipeline est déterministe et l'outil ne modifie jamais le dépôt
  de l'utilisateur ; la pause de validation humaine prévue par D-03 n'a donc pas d'objet. La
  reprise après interruption se fait en réutilisant les sorties déjà écrites dans le dossier de
  travail.
- **Écarté** : LangGraph pour tout le pipeline (dépendance lourde sans usage).
- **Conséquence** : LangGraph sera réexaminé pour la boucle LLM de l'étape 2 (essai, erreur,
  nouvel essai) ; s'il est retenu, il restera confiné au module `guadan/llm`.

## D-12 — Image d'outils sur Ubuntu 24.04, multi-architecture
- **Date** : 2026-11-23 — **Statut** : acceptée
- **Pourquoi** : Ubuntu 24.04 fournit clang 18 et CMake 3.28, qui accepte encore les vieux
  `cmake_minimum_required` ; CMake 4 (Ubuntu 26.04) les refuse (constaté à l'étape 0 sur
  muparser). arm64 pour la machine de développement, amd64 pour GitHub et la plupart des utilisateurs.
- **Écarté** : image sur la dernière Ubuntu ; image amd64 seule.

## D-13 — Pas de LangGraph pour les boucles LLM
- **Date** : 2026-11-24 — **Statut** : acceptée ; tranche la question laissée ouverte par D-11
- **Pourquoi** : les quatre usages du LLM (réparation du build, harnais de fuzzing, déclencheurs,
  tri) sont des boucles de 1 à 3 essais, chacune en moins de 60 lignes de Python, sans état à
  reprendre entre deux exécutions. Un framework n'y ajouterait qu'une dépendance.
- **Conséquence** : guadan reste sans dépendance d'exécution (bibliothèque standard seulement).

## D-14 — Un harnais écrit par le LLM ne peut définir que les points d'entrée de libFuzzer
- **Date** : 2026-11-24 — **Statut** : acceptée ; protège D-02
- **Pourquoi** : sur muparser, gpt-oss-120b a bouchonné des fonctions d'OpenMP (`__kmpc_fork_call`
  vide) pour faire lier son harnais. Un harnais qui redéfinit un symbole de la bibliothèque peut
  fabriquer un plantage inexistant, donc une fausse preuve. Le défaut trouvé ce jour-là était réel
  (rejoué avec un harnais propre), mais rien ne le garantissait.
- **Conséquences** : consigne explicite ; liaison avec `-fopenmp` quand le projet l'utilise ; tout
  harnais qui définit une autre fonction à lien C que `LLVMFuzzerTestOneInput` ou
  `LLVMFuzzerInitialize` est refusé et renvoyé au modèle.

## D-15 — Le compilateur de guadan neutralise -Werror et accepte des drapeaux ajoutés en dernier
- **Date** : 2026-11-24 — **Statut** : acceptée
- **Pourquoi** : 7 des 12 cas de la première évaluation ne compilaient pas, même dans leur version
  corrigée : vieux code face à clang 18 (`register` interdit en C++17 dans exiv2, nouveaux
  avertissements changés en erreurs par le `-Werror` de cpp_peglib et du GoogleTest de yaml_cpp).
  Ce ne sont pas des défauts à signaler, et ils empêchent toute analyse. Un `-Wno-error` dans
  `CMAKE_CXX_FLAGS` ne suffit pas : il est placé avant le `-Werror` du projet, qui l'emporte.
- **Choix** : enveloppes `guadan-clang` et `guadan-clang++` dans l'image, qui ajoutent `-Wno-error`
  puis les drapeaux validés (`--drapeau`, ou proposés par le LLM, D-10) après toutes les options du
  projet. Drapeaux permis : `-W…`, `-std=…`, `-D…`, jamais `-f…` (rien ne peut toucher aux
  sanitizers). La réparation par le LLM couvre désormais aussi l'étape de compilation.
- **Vérifié** : exemple `vieux-code` ; Groq propose `-Wno-register` et C++14, 1 157 jetons.

## D-16 — 64 Mo de pile pour tout ce que guadan exécute
- **Date** : 2026-11-26 — **Statut** : acceptée ; protège D-02
- **Pourquoi** : sur cJSON (version `6d9f244`), le test `misc_tests` échouait avec un
  `stack-overflow` ASan dans `cJSON_Duplicate_rec`, ce qui faisait une fausse preuve. Avec les options de
  guadan (ASan, UBSan, `-O0`), les cadres grossissent et la récursion voulue de 10 000 niveaux
  (`CJSON_CIRCULAR_LIMIT`) dépasse 8 Mo ; avec 64 Mo, ou avec ASan seul, le test passe. Vérifié en
  rejouant le test dans les trois configurations.
- **Choix** : `--ulimit stack=64 Mo` sur chaque conteneur, et dans la commande de reproduction.
  Une récursion infinie déborde toujours, quelle que soit la pile.
- **Conséquence** : cJSON : 0 constat prouvé, 19 tests sur 19 réussis. L'évaluation est relancée pour
  vérifier que yaml_cpp-1 (`stack-overflow`) reste retrouvé.

## D-17 — Vidéo LinkedIn : 4:5, voix anglaise, sous-titres français, enregistrements réels
- **Date** : 2026-12-01 — **Statut** : acceptée (voix et musique : outils à confirmer)
- **Pourquoi** : sur LinkedIn, la vidéo native se lit surtout sur téléphone et sans le son ; le
  format 4:5 occupe plus d'écran que le 16:9, et des sous-titres incrustés rendent la vidéo lisible
  muette (`docs/research/video-linkedin.md`). La voix anglaise vise un public large, les sous-titres
  français le public francophone.
- **Choix** : 1080 × 1350, environ 2 min 45 en cinq parties (`video/script.md`) ; terminal filmé avec
  asciinema et rendu par agg, uniquement à partir d'exécutions réelles (`video/enregistrer.sh`) ;
  toute accélération affichée « ×N ». Voix de synthèse et musique sous licence libre, à choisir à
  l'écoute avant téléchargement.
- **Conséquence** : le site et la vidéo montrent la même exécution de muparser (ligne 159, entrée
  `0||5e55`) ; la ligne 158 de `docs/evaluation.md` reste la trace d'une exécution antérieure.

## D-18 — Voix de la vidéo : Kokoro-82M en local, par kokoro-onnx
- **Date** : 2026-12-01 — **Statut** : acceptée (voix précise à choisir à l'écoute)
- **Pourquoi** : voix anglaise naturelle, gratuite, utilisable commercialement (Apache 2.0) et
  produite sur la machine, sans service en ligne (`docs/research/video-linkedin.md`). kokoro-onnx
  évite PyTorch : 178 Mo de paquets et 354 Mo de modèle au lieu de plusieurs Go.
- **Choix** : venv `~/kokoro/venv` dans WSL, `kokoro-onnx==0.6.1` installé avec
  `--ignore-requires-python` (il déclare Python < 3.14, WSL a 3.14 ; le paquet est en pur Python et
  `onnxruntime` 1.32 existe pour cp314 aarch64 ; synthèse vérifiée). Modèle de la publication
  `model-files-v1.0` : `kokoro-v1.0.onnx` (325 532 387 octets, sha256 `7d5df8ec…3636a6c5`) et
  `voices-v1.0.bin` (28 214 398 octets, sha256 `bca610b8…c29f1fbf7d`). Script `video/voix.py`,
  sortie WAV en flottant 32 bits.
- **Conséquence** : « guadan » est prononcé /ɡwˈɑːdən/. Rien n'est installé hors de `~/kokoro`.

## D-19 — Voix retenue : af_heart
- **Date** : 2026-12-01 — **Statut** : acceptée ; précise D-18
- **Pourquoi** : choisie à l'écoute de trois échantillons (af_heart, am_michael, am_fenrir).
- **Choix** : `af_heart`, vitesse 1,0. « UBSan » est lu « U B San » (table `PRONONCIATION` de
  `video/voix.py`) ; les sous-titres gardent « UBSan ».
- **Conséquence** : à cette vitesse, le premier texte ne donnait que 100 s de voix pour 2 min 50 ; le
  texte a été complété (contexte de muparser, entrée trouvée, prérequis, clé facultative) : 134 s.

## D-20 — Musique : « Soft Corporate Piano Background 2 » (Megis-music, Pixabay)
- **Date** : 2026-12-01 — **Statut** : acceptée
- **Pourquoi** : choisie parmi trois morceaux calmes de plus de 2 min 55 dont la page ne
  porte pas « Content ID Registered » (huit autres écartés pour cette raison). Marqué « généré par
  IA » par Pixabay ; licence Pixabay Content License.
- **Choix** : fichier dans `video/musique/`, hors de git (la licence interdit la redistribution du
  morceau seul). Au mixage : musique 18 à 20 dB sous la voix, abaissée pendant la parole
  (sidechaincompress), ensemble à −16 LUFS, crête −1 dBTP.
- **Conséquence** : morceau plus mélodique que les deux autres ; le niveau sous la voix sera vérifié
  à l'écoute.

## D-21 — Montage : ×5 avec horloge du temps réel, pas de QR code
- **Date** : 2026-12-01 — **Statut** : acceptée ; précise D-17
- **Pourquoi** : l'analyse filmée dure 101 s ; à ×4 elle débordait de son créneau de 25 s. Les temps
  morts ne sont jamais compressés (agg `--idle-time-limit 1000`) : seule une vitesse constante,
  affichée, garde la séquence honnête. Sur LinkedIn, la vidéo se regarde surtout sur téléphone, où
  un QR code ne sert à rien.
- **Choix** : analyse à ×5, version corrigée à ×8, reproduction en temps réel ; chaque plan accéléré
  porte « ×N » et une horloge du temps réel (0:00 à 1:42 pour l'analyse). La voix dit « sped up five
  times ». Écran final : adresses du dépôt et du site. Scènes fixes dans `video/scenes.html`, textes
  anglais à l'écran, sous-titres français (ou anglais) incrustés, calés phrase par phrase sur la voix.
- **Conséquence** : la liste des 38 alertes du site, qui venait d'une exécution plus ancienne, est
  remplacée par celle de l'exécution filmée (mêmes 38 alertes au total, règles différentes).

## D-22 — Pas de version courte de la vidéo
- **Date** : 2026-12-01 — **Statut** : acceptée ; remplace l'export de 45 s prévu par D-17
- **Pourquoi** : la version complète (2 min 55) porte les cinq parties ; une version courte en
  retirerait la démonstration réelle, qui est l'argument.
- **Choix** : deux exports seulement, sous-titres français et sous-titres anglais.
