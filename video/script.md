# Script de la vidéo LinkedIn (T32) : voix anglaise, sous-titres français

Format 1080 × 1350 (4:5), 30 i/s, environ 2 min 45. Mixage −16 LUFS, crête −1 dBTP, musique
calme 18 à 20 dB sous la voix. Sous-titres français incrustés ; une version sous-titrée en anglais.

Tout ce qui est montré vient des enregistrements réels de `video/brut/` (`video/enregistrer.sh`) :
muparser 9e28c71, 1 constat prouvé (`muParserBytecode.cpp:159:35`, entrée `0||5e55`, 51 995
exécutions), reproduction rejouée, puis 0 constat sur la version corrigée 430ce5c (103 963
exécutions). Toute attente accélérée porte la mention « ×N » à l'écran.

Règles de fond : ne citer que des chiffres de `docs/evaluation.md` ou des enregistrements ; dire
« bugs prouvés », jamais une proportion ; ne pas dire « failles de sécurité ».

| # | Temps | À l'écran | Voix (anglais) | Sous-titre (français) |
|---|---|---|---|---|
| 0 | 0:00 – 0:08 | « Proven ▭ or nothing. », puis la ligne UBSan qui apparaît | *Thirty-eight warnings. One real bug. And not one of the warnings points at it.* | Trente-huit alertes. Un vrai bug. Et aucune alerte ne le désigne. |
| 1 | 0:08 – 0:35 | Carte « 1 · The problem » ; la liste des 38 alertes de muparser défile | *Static analysers on a C or C++ project produce hundreds of warnings. Most of them don't matter, so people stop reading them, and real bugs hide in the noise. Take this version of muparser, an open-source math expression parser. Cppcheck and clang-tidy raise thirty-eight warnings. None of them points at the line that actually breaks.* | Sur un projet C ou C++, les analyseurs statiques produisent des centaines d'alertes. La plupart ne comptent pas, alors on cesse de les lire, et les vrais bugs se cachent dans le bruit. Prenons cette version de muparser, un analyseur d'expressions mathématiques open source. Cppcheck et clang-tidy lèvent trente-huit alertes. Aucune ne pointe la ligne qui casse vraiment. |
| 2 | 0:35 – 1:05 | Carte « 2 · The idea » ; schéma copie → phase A → phase B → rapport (curseur du site) | *guadan takes the opposite approach: it only calls something proven if it saw it happen. It copies your repository into a Docker sandbox, builds it with AddressSanitizer and UBSan, then runs it offline: your tests, and fuzzing. A free language model can repair a broken build or write a fuzzing harness, but it never decides what is proven. Only execution does. And every proven finding comes with the exact command to see it again.* | guadan prend le contre-pied : il ne déclare prouvé que ce qu'il a vu se produire. Il copie votre dépôt dans un bac à sable Docker, le compile avec AddressSanitizer et UBSan, puis l'exécute hors ligne : vos tests, et du fuzzing. Un modèle de langage gratuit peut réparer un build cassé ou écrire un harnais de fuzzing, mais il ne décide jamais ce qui est prouvé. Seule l'exécution décide. Et chaque constat prouvé vient avec la commande exacte pour le revoir. |
| 3a | 1:05 – 1:30 | Carte « 3 · A real run » ; `1-analyse.cast` accéléré ×5 avec horloge du temps réel, puis l'entrée trouvée en gros | *Here is a real run on muparser, sped up five times. guadan builds the project, runs its test, and sets the thirty-eight warnings aside as unproven. Then the model writes a fuzzing harness, and the fuzzer starts feeding expressions to the parser. About a minute in, it finds one that breaks it: zero, or, five times ten to the fifty-five.* | Voici une vraie exécution sur muparser, accélérée cinq fois. guadan compile le projet, lance son test et met les trente-huit alertes de côté, en « non prouvé ». Puis le modèle écrit un harnais, et le fuzzer envoie des expressions à l'analyseur. Au bout d'une minute environ, il en trouve une qui le casse : zéro, ou, cinq fois dix puissance cinquante-cinq. |
| 3b | 1:30 – 1:45 | `2-reproduction.cast` en temps réel | *The report gives one command. Run it again, and you get the same error, on the same line: a double converted to int that does not fit. That is undefined behaviour, and now it is proven.* | Le rapport donne une commande. On la relance : même erreur, même ligne, un double converti en int qui n'y tient pas. C'est un comportement indéfini, et il est maintenant prouvé. |
| 3c | 1:45 – 2:00 | `3-version-corrigee.cast` accéléré ×8 avec horloge du temps réel | *Now the same harness, on the version the muparser authors fixed. Over a hundred thousand runs, and nothing is proven. No false alarm, just a clean report.* | Maintenant le même harnais, sur la version corrigée par les auteurs de muparser. Plus de cent mille exécutions, et rien n'est prouvé. Pas de fausse alerte : un rapport propre. |
| 4 | 2:00 – 2:25 | Carte « 4 · Results » ; section « What guadan proved » du site | *We also measured guadan on real bugs from open-source projects. It proved six, each with its reproduction command, and not a single false proof on the benchmark. More than three thousand static warnings were kept aside as unproven, instead of being thrown at you. The full method and numbers are public on GitHub.* | Nous avons aussi mesuré guadan sur de vrais bugs de projets open source. Il en a prouvé six, chacun avec sa commande de reproduction, sans aucune fausse preuve sur le banc d'essai. Plus de trois mille alertes statiques sont restées à part, en « non prouvé », au lieu de vous être jetées à la figure. La méthode et les chiffres complets sont publics sur GitHub. |
| 5 | 2:25 – 2:50 | Carte « 5 · Try it » ; les trois commandes, l'adresse du site, le QR code | *Try it on your own project. You need Docker, on Linux or WSL. Clone the repository, build the image, and run guadan analyse on your folder. A free Groq key is optional: without it, everything still works except the model. guadan is free, open source, and also runs as a GitHub Action. The link is in the comments.* | Essayez-le sur votre projet. Il faut Docker, sous Linux ou WSL. Clonez le dépôt, construisez l'image, et lancez guadan analyse sur votre dossier. Une clé Groq gratuite est facultative : sans elle, tout fonctionne sauf le modèle. guadan est gratuit, open source, et fonctionne aussi en action GitHub. Le lien est en commentaire. |

## Écran final (5 s)

```
git clone https://github.com/pierredamien21/guadan && cd guadan
docker build -t guadan-outils docker/
python3 -m guadan analyse ./mon-projet --sortie /tmp/rapport
```

github.com/pierredamien21/guadan et pierredamien21.github.io/guadan, en grand (pas de QR code : la vidéo se
regarde surtout sur téléphone, D-21).

## Exports

- `sortie/guadan-fr.mp4` : voix anglaise, sous-titres français incrustés (LinkedIn FR).
- `sortie/guadan-en.mp4` : voix anglaise, sous-titres anglais incrustés.
- `sortie/guadan-45s.mp4` : accroche, 3b, 4, écran final (pas encore monté).

Fabrication : `voix.py script` → `scenes.sh` (Windows) → `monter.py` (mixage, sous-titres, plans,
export), décrite en tête de chaque script.
