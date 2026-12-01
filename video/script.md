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
| 0 | 0:00 – 0:08 | « Proven ▭ or nothing. », puis la ligne UBSan qui apparaît | *Thirty-eight warnings. One real bug. Guess which one the tools missed.* | Trente-huit alertes. Un vrai bug. Devinez lequel les outils ont raté. |
| 1 | 0:08 – 0:35 | Carte « 1 · The problem » ; la liste des 38 alertes de muparser défile | *Static analysers on a C or C++ project produce hundreds of warnings. Most of them don't matter, so people stop reading. On this version of muparser, cppcheck and clang-tidy raise thirty-eight. None of them points at the line that actually breaks.* | Sur un projet C ou C++, les analyseurs statiques produisent des centaines d'alertes. La plupart ne comptent pas, alors on cesse de les lire. Sur cette version de muparser : trente-huit alertes. Aucune ne pointe la ligne qui casse vraiment. |
| 2 | 0:35 – 1:05 | Carte « 2 · The idea » ; schéma copie → phase A → phase B → rapport (curseur du site) | *guadan takes the opposite approach: it only calls something proven if it saw it happen. It builds your repository with AddressSanitizer and UBSan in a sandbox with no network, runs your tests, and fuzzes your code. A free language model can repair the build or write a fuzzing harness, but it never decides what is proven. Only execution does.* | guadan prend le contre-pied : il ne déclare prouvé que ce qu'il a vu se produire. Il compile le dépôt avec AddressSanitizer et UBSan dans un bac à sable sans réseau, lance les tests et fuzz le code. Un modèle gratuit peut réparer le build ou écrire un harnais, mais il ne décide jamais ce qui est prouvé. Seule l'exécution décide. |
| 3a | 1:05 – 1:30 | Carte « 3 · A real run » ; `1-analyse.cast` accéléré (×4 affiché) | *Here is a real run on muparser. Build, tests, static analysis, then a fuzzing campaign with a harness the model wrote. About a minute in, the fuzzer hits a crash.* | Voici une vraie exécution sur muparser. Build, tests, analyse statique, puis une campagne de fuzzing avec un harnais écrit par le modèle. Au bout d'une minute environ, le fuzzer provoque un plantage. |
| 3b | 1:30 – 1:45 | `2-reproduction.cast` en temps réel | *The report gives one command. Run it again, and you get the same error, on the same line: a double converted to int that does not fit. That is undefined behaviour, and now it is proven.* | Le rapport donne une commande. On la relance : même erreur, même ligne. Un double converti en int qui n'y tient pas. C'est un comportement indéfini, et il est maintenant prouvé. |
| 3c | 1:45 – 2:00 | `3-version-corrigee.cast` accéléré (×4 affiché) | *Same harness on the version the muparser authors fixed: over a hundred thousand runs, nothing proven.* | Même harnais sur la version corrigée par les auteurs de muparser : plus de cent mille exécutions, rien de prouvé. |
| 4 | 2:00 – 2:25 | Carte « 4 · Results » ; section « What guadan proved » du site | *On real bugs from open-source projects, guadan proved six, each with its reproduction command, and not a single false proof on the benchmark. More than three thousand static warnings were kept aside as unproven, instead of being thrown at you.* | Sur de vrais bugs de projets open source, guadan en a prouvé six, chacun avec sa commande de reproduction, sans aucune fausse preuve sur le banc d'essai. Plus de trois mille alertes statiques sont restées à part, en « non prouvé ». |
| 5 | 2:25 – 2:50 | Carte « 5 · Try it » ; les trois commandes, l'adresse du site, le QR code | *Try it on your own project. Clone the repository, build the Docker image, and run guadan analyse on your folder. It is free and open source, works without any key, and also runs as a GitHub Action. The link is in the comments.* | Essayez-le sur votre projet. Clonez le dépôt, construisez l'image Docker, lancez guadan analyse sur votre dossier. Gratuit, open source, sans clé obligatoire, et aussi en action GitHub. Le lien est en commentaire. |

## Écran final (5 s)

```
git clone https://github.com/pierredamien21/guadan && cd guadan
docker build -t guadan-outils docker/
python3 -m guadan analyse ./mon-projet --sortie /tmp/rapport
```

pierredamien21.github.io/guadan · QR code vers le site.

## Exports

- `sortie/guadan-fr.mp4` : voix anglaise, sous-titres français incrustés (LinkedIn FR).
- `sortie/guadan-en.mp4` : voix anglaise, sous-titres anglais incrustés.
- `sortie/guadan-45s.mp4` : accroche, 3b, 4, écran final.
