# Vidéo de démonstration sur LinkedIn : format, voix off, musique, mixage

Recherche documentaire des 30 novembre et 1er décembre 2026. Les pages citées ont été lues pendant ces deux jours.

**Légende de fiabilité** (même convention que `modeles-gratuits.md`)

- **[V]** : page primaire lue pendant cette recherche (aide LinkedIn, page LinkedIn Marketing Solutions, carte de modèle, dépôt, PyPI, licence, norme). Les pages ont été téléchargées puis réduites à leur texte ; les chiffres cités sont ceux de la page.
- **[E]** : seul un extrait de moteur de recherche ou une source secondaire qui cite une source primaire a été vu.
- **[NC]** : non confirmé (avis d'agence ou de blog, règle de métier, déduction de ma part).

---

## 1. Recommandations

1. **Format** : MP4 H.264 + AAC, **1080 × 1350 (4:5)**, 30 i/s, `-movflags +faststart`, quelques dizaines de Mo. Le 4:5 est le rapport que LinkedIn recommande pour la vidéo publicitaire [V] ; garder les textes loin des bords (zones de sécurité) [V]. Si le terminal devient illisible en 4:5, repli sur 1:1 (1080 × 1080).
2. **Durée** : 2 min 30 à 3 min, avec l'essentiel dans les **10 premières secondes** (consigne LinkedIn pour la vidéo [V]). Limite technique : 15 min [V].
3. **Voix** : **Kokoro-82M** (Apache 2.0, poids et voix), voix `af_heart` (seule voix notée A) ou `am_michael` / `am_fenrir` (C+) pour une voix masculine. Exécution sous WSL2 aarch64 avec Python 3.12 via `uv` : `kokoro` n'accepte pas Python 3.14 [V].
4. **Musique** : **Pixabay Music**, morceau sans marque « Content ID », certificat de licence téléchargé. Pas d'attribution exigée, usage commercial permis [V]. Choisir un morceau ambient ou lo-fi calme, instrumental, vers 70 à 90 BPM (piano doux, nappes, arpège de synthé léger, sans batterie marquée) [NC : choix éditorial].
5. **Niveaux** : voix finale à **−16 LUFS intégrés**, **true peak ≤ −1 dBTP** (`loudnorm` en deux passes). Musique environ **18 à 20 dB sous la voix** pendant la parole, éventuellement atténuée automatiquement par `sidechaincompress` [NC pour l'écart].
6. **Sous-titres** : français incrustés, avec une police large et des bords libres. Ne pas activer en plus les sous-titres automatiques de LinkedIn : ils seraient en anglais par-dessus le français [NC : affichage non vérifié]. Le fichier SRT téléversable est optionnel et n'existe que sur ordinateur [V].
7. **Publication** : vidéo native (pas de lien YouTube), vignette personnalisée, 0 à 3 hashtags. Le post doit se suffire à lui-même. Lien GitHub dans le corps du texte ou dans le premier commentaire : l'effet sur la portée est contesté [E]. Publier un matin ou en début d'après-midi en semaine [E].

---

## 2. Vidéo LinkedIn : spécifications actuelles

### 2.1 Vidéo native publiée par un membre (aide LinkedIn) [V]

Source : [Share videos on LinkedIn](https://www.linkedin.com/help/linkedin/answer/a7174587) et [Video sharing troubleshooting](https://www.linkedin.com/help/linkedin/answer/a548372) (mêmes chiffres).

| Paramètre | Valeur |
|---|---|
| Taille de fichier | 75 Ko à **5 Go** |
| Durée | **3 s** (ordinateur) ou 2 s (appli mobile) à **15 min** |
| Résolution | 256 × 144 à 4096 × 2304 |
| Rapport d'image | **1:2.4 à 2.4:1** (le 9:16, le 4:5, le 1:1 et le 16:9 sont tous admis) |
| Images par seconde | 10 à 60 |
| Débit | 192 kbit/s à 30 Mbit/s |
| Conteneurs et codecs acceptés | MP4, MOV, AVI, WebM, MKV, WMV, VC1, MPEG-1/2, DV, QTRLE, TSCC2. ProRes peut être téléversé mais n'est pas traité ([a548372](https://www.linkedin.com/help/linkedin/answer/a548372)) |
| Zones de sécurité | Garder les bords (haut, bas, côtés) libres de textes et de logos, que l'interface LinkedIn peut recouvrir |
| Une vidéo par post | Oui ([FAQ](https://www.linkedin.com/help/linkedin/answer/83106)) |

La page « Pages et Career Pages » donne encore 10 min et exclut le MOV, mais elle date de « 4 years ago » ([a1311816](https://www.linkedin.com/help/linkedin/answer/a1311816)). L'article sur le partage de vidéos est plus récent et donne 15 min. Prudence : rester bien sous 10 min ne coûte rien.

**Codecs non précisés pour la vidéo organique.** La fiche des publicités vidéo, plus stricte, demande du MP4, H.264 ou VP8, moins de 30 i/s, de l'audio AAC ou MPEG-4 et un échantillonnage inférieur à 64 kHz ([a424737](https://www.linkedin.com/help/linkedin/answer/a424737), [specs LMS](https://business.linkedin.com/advertise/ads/sponsored-content/video-ads/specs)). LMS recommande 30 i/s [V]. Respecter ces valeurs couvre les deux cas.

### 2.2 Sous-titres [V]

- Sur ordinateur, après le téléversement : **Captions**, puis « Add auto captions », « Review captions » ou **« Video Caption File »**. Les sous-titres automatiques sont pris en charge dans **10 langues** ; la liste n'est pas donnée ([a7174587](https://www.linkedin.com/help/linkedin/answer/a7174587)).
- Sur mobile : sous-titres automatiques seulement, pas de fichier ([a7174587](https://www.linkedin.com/help/linkedin/answer/a7174587)).
- Le fichier doit être au format **SRT** ; l'ajout se fait sur ordinateur, pour un profil personnel ou une Page ([Add Closed Captions](https://www.linkedin.com/help/linkedin/answer/a552177), article de « 5 years ago »). Pour la publicité, LinkedIn précise : SRT, texte seul, sans mise en forme ([a424737](https://www.linkedin.com/help/linkedin/answer/a424737)).
- **Une seule langue ?** Les pages décrivent toujours « un » fichier SRT par vidéo. Aucune ne parle de pistes multilingues. Non confirmé, mais rien n'indique qu'on puisse en joindre plusieurs.

### 2.3 Vignette personnalisée [V]

- Sur ordinateur : **Video thumbnail**, puis « Upload video thumbnail » ([a7174587](https://www.linkedin.com/help/linkedin/answer/a7174587)). Pas de spécification publiée pour la vidéo organique.
- Pour la publicité : JPG ou PNG, 2 Mo au plus, **même rapport d'image et même résolution que la vidéo** ([a424737](https://www.linkedin.com/help/linkedin/answer/a424737)). À appliquer par défaut : par exemple 1080 × 1350 en PNG.

### 2.4 Vidéo native ou lien YouTube

- [V] Un post contient soit un lien, soit une image, pas les deux. Pour un lien, LinkedIn génère un aperçu à partir du site ([a7174587](https://www.linkedin.com/help/linkedin/answer/a7174587)).
- [V] Les publicités vidéo doivent être des fichiers téléversés, pas des liens YouTube ou Vimeo ([a424737](https://www.linkedin.com/help/linkedin/answer/a424737)). Seule la vidéo native peut donc être sponsorisée plus tard.
- [V] Les vidéos publicitaires se lancent automatiquement **sans le son** dans le fil ([page Video Ads LMS](https://business.linkedin.com/advertise/ads/sponsored-content/video-ads)).
- [NC] Le lancement automatique des vidéos natives organiques, le lecteur YouTube intégré ou non au fil, et les statistiques de visionnage réservées à la vidéo native : affirmations courantes dans les blogs, mais je n'ai pas trouvé de page d'aide LinkedIn qui les énonce.

---

## 3. Ce qui marche le mieux sur LinkedIn

### 3.1 Sources LinkedIn (premières)

| Point | Ce que dit LinkedIn | Source |
|---|---|---|
| Premières secondes | « Show the most impactful content in the first 10 seconds of your video » | [V] [Aide Video ads](https://www.linkedin.com/help/linkedin/answer/a424737) (conseils publicitaires) |
| Sous-titres | « Consider adding subtitles to your video » ; recommandés « strongly » car les vidéos démarrent sans le son | [V] [a424737](https://www.linkedin.com/help/linkedin/answer/a424737), [Video Ads LMS](https://business.linkedin.com/advertise/ads/sponsored-content/video-ads) |
| Rapport d'image | 4:5 (720 × 900) marqué **« Recommended ratio »** pour la publicité vidéo ; 4:5, 9:16, 16:9 et 1:1 acceptés. Pour les images, la verticale est recommandée pour le taux de clic sur mobile. | [V] [a424737](https://www.linkedin.com/help/linkedin/answer/a424737), [specs image LMS](https://business.linkedin.com/advertise/ads/sponsored-content/single-image-ads/specs) |
| Durée | Publicité : 15 à 30 s recommandées pour être éligible à tous les emplacements. Guide LinkedIn de 2018 : « 90 seconds is a good average », 30 à 60 s pour la notoriété, **2 à 6 min** pour le bas de tunnel, avec moins de visionnages complets mais des spectateurs plus engagés. | [V] [a424737](https://www.linkedin.com/help/linkedin/answer/a424737), [PDF LMS 2018](https://business.linkedin.com/content/dam/lem/business/en/advertise/ads/brand-awareness/how-linkedin-turns-up-the-heat-on-their-own-marketing-campaigns.pdf) (créé le 29/04/2018 d'après ses métadonnées) |
| Type de contenu | LinkedIn encourage notamment à « showing off a new product your startup just launched » | [V] [FAQ vidéo](https://www.linkedin.com/help/linkedin/answer/83106) |

Limite : ces consignes visent surtout la **publicité**. Aucune page LinkedIn lue ne donne de durée optimale pour une vidéo organique.

### 3.2 Propos d'employés LinkedIn rapportés par une source secondaire [E]

Rishi Jobanputra, Sr. Director of Product Management chez LinkedIn, s'exprime publiquement sur son profil. Ses propos sont rapportés, avec dates et captures, par [2pr.io](https://2pr.io/blog/linkedin-algorithm-according-to-linkedin) (page du 19/11/2026). Je n'ai pas pu ouvrir les posts d'origine.

- **Liens** (14/08/2025) : pas de pénalité annoncée. Il faut que le post « could stand alone without the link ».
- **Hashtags** : « a nice to have, not a need to have ».
- **Heure** : quand l'audience est en ligne, « often weekday mornings or early afternoons in their local time zone. But timing isn't everything ».
- **Programmation** (09/02/2026) : programmer un post ne change pas sa diffusion ; éviter d'en programmer plusieurs à la suite.

### 3.3 Études et avis d'agence (à prendre comme tels)

- **Lien dans le post** : les mesures divergent, d'après [fast-growth.fr](https://fast-growth.fr/linkedin-algorithm-2026-proven-invented/) [E].
  - Ordinal : −26,5 % de portée sur plus de 900 000 posts. Ordinal vend un outil qui déplace les liens en commentaire.
  - Richard van der Blom : −18,8 % de portée médiane.
  - Saywhat : effet inverse, sur 397 605 posts.
  - Le chiffre de « −60 % » repris par [Forbes](https://www.forbes.com/sites/jodiecook/2026/07/30/the-linkedin-link-penalty-cutting-your-reach-by-60/) n'a pas de source identifiable. Forbes dit aussi que le lien en premier commentaire subit la même baisse [NC].
- **Durée** : l'étude d'OpusClip sur 251 000 clips compte les durées *produites* (30 à 60 s le plus souvent), pas leurs performances ([opus.pro](https://www.opus.pro/research/linkedin-video-guide)) [E].
- « 85 % des vidéos LinkedIn regardées sans le son », « 60 à 90 s idéal » : chiffres de blogs ([avocadosocial](https://avocadosocial.com/linkedin-video-updates-and-tips-for-2025/)) sans source primaire trouvée [NC].
- « Le carré et le vertical font mieux que l'horizontal » : avis d'agence ([socialbee](https://socialbee.com/blog/social-media-video-sizes-for-every-platform/)) [NC]. Cela rejoint toutefois la recommandation 4:5 de LinkedIn pour la publicité.

**Conséquence pratique.** Le contenu (un terminal) se lit mieux en large. Le 4:5 n'est conseillé par LinkedIn que pour la publicité. Faire un essai de lisibilité sur un téléphone avant de choisir entre 4:5 et 1:1.

---

## 4. Voix off anglaise de synthèse, gratuite et locale

### 4.1 Qualité perçue : TTS Arena V2 (lu le 01/12/2026) [V]

[TTS Arena V2](https://tts-agi-tts-arena-v2.hf.space/leaderboard) classe les modèles par votes à l'aveugle (Bradley-Terry, prompts en anglais).

| Modèle | Note (IC 95 %) | Rang /47 | Votes |
|---|---|---|---|
| Chatterbox | 1489 ± 19 | 30 | 2,6 k |
| **Kokoro v1.0** | **1476 ± 20** | 33 | 1,9 k |
| CosyVoice 2.0 | 1380 | 42 | 426 |
| StyleTTS 2 | 1370 | 44 | 163 |

- Kokoro y est désigné **« Best open weights »**, c'est-à-dire le mieux noté des modèles qu'on peut héberger soi-même.
- L'écart entre Chatterbox et Kokoro est dans les marges d'erreur.
- Piper, XTTS, F5-TTS, Pocket TTS et Kitten TTS ne figurent pas dans le classement.
- Les meilleurs modèles du classement (Aurora : 1694, MiniMax, ElevenLabs) sont propriétaires et payants.

### 4.2 Comparatif

PyPI a été consulté le 01/12/2026 pour les roues (*wheels*) ARM64.

| Modèle | Licence des poids | Licence des voix | Publication LinkedIn | CPU ARM64 sans GPU | Remarques |
|---|---|---|---|---|---|
| **Kokoro-82M** | **Apache 2.0** [V] ([carte](https://huggingface.co/hexgrad/Kokoro-82M)) | Incluses, même licence. 54 voix, dont `af_heart` (seule notée **A**), `af_bella` (A−), `bf_emma` (B−), `am_michael` / `am_fenrir` / `am_puck` (C+) [V] ([VOICES.md](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md)) | **Oui.** « deployed in numerous projects and commercial APIs » [V] | `kokoro` 0.9.4 est du Python pur, mais demande **Python < 3.13** [V]. `torch` 2.15 a des roues Linux aarch64, **pas de roue Windows ARM64 sur PyPI** [V]. Variante `kokoro-onnx` 0.6.1 (MIT, Python < 3.14) ; `onnxruntime` 1.32 a des roues Linux aarch64 **et** Windows ARM64 [V] | 82 M de paramètres. Il faut `espeak-ng` pour la phonétisation [V]. `kokoro-onnx` annonce « near real-time on macOS M1 », environ 300 Mo (80 Mo quantifié) [V] ([README](https://github.com/thewh1teagle/kokoro-onnx)). Pas de clonage de voix. |
| **Chatterbox / Turbo / Nano** (Resemble AI) | **MIT** [V] | Clonage à partir d'un échantillon : il faut fournir sa propre voix | Oui, mais **chaque fichier porte un filigrane audio Perth** imperceptible [V] | `chatterbox-tts` en Python pur, PyTorch (donc WSL aarch64). **Nano** (110 M) : « 3x faster than realtime on 8 CPU cores » [V]. Turbo : 350 M ; original et multilingue : 500 M. | **Projet retiré en août 2026**, archivé sans maintenance [V] ([README](https://github.com/resemble-ai/chatterbox)). Testé par l'éditeur sous Python 3.11. |
| **Pocket TTS** (Kyutai) | **CC BY 4.0** : **attribution exigée** [V] ([HF](https://huggingface.co/kyutai/pocket-tts)) | Variable selon la voix : CC0, CC BY 4.0, et **CC BY-NC** pour les voix Expresso et EARS [V] ([tts-voices](https://huggingface.co/kyutai/tts-voices)) | Oui, avec attribution et une voix non NC | Conçu pour le CPU, Python 3.10 à **3.14**, 2 cœurs, « ~6x real-time » sur MacBook Air M4 [V] ([README](https://github.com/kyutai-labs/pocket-tts)) | Le modèle est **à accès restreint** (*gated*) sur Hugging Face : il faut un compte et accepter des conditions. Absent de TTS Arena. |
| **Piper** (OHF-Voice) | Moteur **GPL-3.0** (`piper-tts` 1.8.0) [V] | **Variable selon la voix** [V] ([cartes](https://huggingface.co/rhasspy/piper-voices)) : `joe` CC0, `norman` domaine public, `libritts_r` CC BY 4.0, **`ryan` CC BY-NC-SA**, `lessac` licence Blizzard 2013, `amy` à vérifier | Oui avec `joe`, `norman` ou `libritts_r` (CC BY : créditer) ; **non** avec `ryan` | Roue Linux aarch64 ; **pas de roue Windows ARM64** [V]. Très léger (VITS / ONNX). | Qualité nettement plus robotique (avis répandu [NC]) ; absent de TTS Arena |
| **Coqui XTTS-v2** | **Coqui Public Model License : non commercial**, y compris pour les sorties [V] ([licence](https://huggingface.co/coqui/XTTS-v2/blob/main/LICENSE.txt)) | Clonage | **À éviter** : « non-commercial » couvre le modèle **et ses sorties** ; un post qui fait la promotion d'un outil est ambigu | Code maintenu par la communauté (`coqui-tts` 0.28, MPL-2.0) [V] ; modèle de 2023 | Lourd sur CPU [NC] |
| **F5-TTS** | Code MIT ; **poids CC BY-NC 4.0** (données Emilia) [V] ([README](https://github.com/SWivid/F5-TTS)) | Clonage | **À éviter** (NC) | PyTorch, modèle de diffusion, lent sur CPU [NC] | — |
| Kitten TTS 2 mini | Apache 2.0 (publié le 13/11/2026) [V] ; `kitten-tts-2` est sous une licence « other » | Intégrées | Oui | Très petit, prévu pour le CPU [NC] | Trop récent, non évalué par TTS Arena |

### 4.3 Recommandation : Kokoro-82M

C'est le meilleur modèle à poids ouverts de TTS Arena. Sa licence est la plus simple : Apache 2.0, sans attribution, sans filigrane, sans accès restreint. Il est petit (82 M) et prévu pour le CPU. Il ne clone pas de voix, ce qui est sans importance ici.

Installation proposée, **non testée sur cette machine** :

```bash
# WSL2 Ubuntu aarch64
sudo apt install espeak-ng
uv venv -p 3.12 .venv-tts && . .venv-tts/bin/activate   # kokoro exige Python < 3.13
uv pip install "kokoro>=0.9.4" soundfile                  # PyTorch CPU aarch64 depuis PyPI
python -c "from kokoro import KPipeline; import soundfile as sf
p=KPipeline(lang_code='a')
for i,(g,ph,a) in enumerate(p('Hello from guadan.', voice='af_heart')): sf.write(f'v{i}.wav', a, 24000)"
```

Points à noter :

- Kokoro produit du son à 24 kHz (exemple de la carte du modèle) [V]. Rééchantillonner à 48 kHz au mixage.
- Repli : `kokoro-onnx` sous Windows ARM64 natif. `onnxruntime` y a une roue cp311 à cp313 [V] ; la disponibilité d'`espeak-ng` dans cette configuration n'est pas vérifiée.
- Second choix si l'on veut une voix plus expressive : **Chatterbox-Nano**, en tenant compte du filigrane, de l'archivage du projet et du clonage d'une voix dont on a les droits.

---

## 5. Musique de fond libre de droits

| Source | Licence | Attribution | Usage sur LinkedIn | Risque de réclamation |
|---|---|---|---|---|
| **Pixabay Music** | Licence de contenu Pixabay (mise à jour le 20/10/2026) : usage gratuit, commercial ou non, modification permise. Interdit : revendre le morceau seul, le présenter comme sien. Contenus antérieurs au 09/01/2019 : CC0 [V] ([résumé](https://pixabay.com/service/license-summary/), [conditions](https://pixabay.com/service/terms/)) | **Non requise** (appréciée : « by [Contributor] via Pixabay ») [V] | **Oui** : l'incorporer à une vidéo n'est pas un usage « Standalone » [V] | **Content ID** : beaucoup de compositeurs Pixabay enregistrent leurs morceaux ; un indicateur est affiché sur la page du morceau ; un **certificat de licence** téléchargeable sert à contester [V] ([blog Pixabay](https://pixabay.com/blog/posts/how-to-clear-a-youtube-content-id-claim-with-a-pix-190/)). Pixabay précise que tous les contributeurs ne signalent pas leurs morceaux. |
| **Incompetech** (Kevin MacLeod) | **CC BY 4.0** gratuit, ou licence standard payante sans crédit [V] ([licences](https://incompetech.com/music/royalty-free/licenses/)) | **Requise**, visible : « Title Kevin MacLeod (incompetech.com) » plus la licence [V] ([FAQ](https://incompetech.com/music/royalty-free/faq.html)) | Oui : « Probably. Be sure to credit me » pour les usages non listés [V]. Crédit à mettre dans le texte du post. | Faible [NC] ; la FAQ a une rubrique Content ID dont le contenu n'a pas été lu |
| **Free Music Archive** | **Licence choisie par chaque artiste** (CC BY, BY-SA, BY-NC…) ; FMA ne peut rien licencier elle-même [V] ([guide](https://freemusicarchive.org/License_Guide)) | Toujours requise (CC) | Seulement CC BY ou CC BY-SA ; **éviter NC**, car FMA reconnaît que la limite commerciale est floue [V] ([FAQ](https://freemusicarchive.org/faq)) | Certains artistes utilisent Content ID ; FMA ne peut pas lever les réclamations [V] |
| **ccMixter** (dig.ccmixter.org) | Par morceau : « free for commercial use » (CC BY) ou « only non-commercial » ; certains morceaux en licence payante [V] ([licences](https://dig.ccmixter.org/licenses)) | Requise | Filtrer « free for commercial use » | Non documenté [NC] |
| **YouTube Audio Library** | Licence propre à YouTube ou CC selon le morceau ; accessible **uniquement dans YouTube Studio**, avec un compte [V] ([aide](https://support.google.com/youtube/answer/3376882)) | Selon le morceau (CC : crédit obligatoire) | **Non établi.** L'aide dit seulement que YouTube « can't give legal guidance… on issues with music that can occur off the platform » [V]. Les conditions détaillées, derrière la connexion, n'ont pas été lues. | Sans réclamation **sur YouTube** [V] ; aucune garantie ailleurs |

**LinkedIn et Content ID.** Content ID est un système de Google propre à YouTube [V] (blog Pixabay ci-dessus). La [politique de droit d'auteur de LinkedIn](https://www.linkedin.com/legal/copyright-policy) décrit une procédure **DMCA de notification et contre-notification**, et des suspensions de compte en cas d'atteintes répétées [V]. Elle ne mentionne aucune détection automatique par empreinte. Le risque Content ID ne joue donc que si la même vidéo est publiée aussi sur YouTube [NC : absence de détection automatique non confirmée].

**Recommandation.** Pixabay Music. Choisir un morceau **sans indicateur Content ID**, télécharger le certificat de licence et le garder avec les sources de la vidéo. Créditer quand même l'auteur dans le post, par courtoisie. Le téléchargement depuis Pixabay peut demander un compte (non vérifié) ; il se fait depuis un navigateur.

Type de morceau [NC, choix éditorial] : ambient, lo-fi ou « corporate minimal », 70 à 90 BPM, instrumental, timbres doux (piano feutré, nappes, arpège de synthé), pas de mélodie chantée ni de caisse claire en avant. Il doit pouvoir être coupé en boucle sans à-coup sur environ 3 min.

---

## 6. Réglages de mixage

| Paramètre | Valeur | Source |
|---|---|---|
| Loudness intégrée du mix final | **−16 LUFS** (±1) | [V] Apple Podcasts : « around −16 dB LKFS, with a +/- 1 dB tolerance » ([Apple](https://podcasters.apple.com/support/893-audio-requirements)). [V] AES TD1008 : parole à −18 LUFS (+1) en *Dialog Integrated* ; flux mêlant parole et musique entre −18 et −16 LUFS ([TD1008, PDF](https://aes.org/wp-content/uploads/2026/10/20210924_TD1008_v3.13.pdf)). **LinkedIn ne publie aucune cible** : rien trouvé dans l'aide. |
| Crête vraie (true peak) | **≤ −1 dBTP** avant l'encodage AAC | [V] AES TD1008 et Apple. TD1008 ajoute que le dépassement de crête augmente quand le débit baisse. |
| Musique sous la voix | **−18 à −20 dB** sous la voix, en mesure comparable (moyenne contre moyenne), puis réglage à l'oreille. Concrètement : voix à −16 LUFS, musique seule vers −34 à −36 LUFS pendant la parole, remontée de quelques dB dans les silences. | [NC] Règle de métier ([pureaudioinsight](https://pureaudioinsight.com/blogs/content-production/background-music-volume-how-loud-should-it-be), [WeVideo](https://www.wevideo.com/blog/how-to-set-audio-levels)) ; aucune norme trouvée. |
| Format audio | AAC, 48 kHz, stéréo, 160 à 192 kbit/s | [V] AAC demandé et échantillonnage < 64 kHz (fiche publicité LinkedIn) ; le débit est mon choix [NC] |

Outils ffmpeg documentés [V] ([ffmpeg-filters](https://ffmpeg.org/ffmpeg-filters.html)) :

- `loudnorm` : normalisation EBU R128 ; cible la loudness intégrée, le LRA et la crête vraie ; un ou deux passages ; suréchantillonne à 192 kHz en mode dynamique, donc fixer `-ar 48000` en sortie.
- `sidechaincompress` : atténue la musique quand la voix parle.
- `amix` : mélange les pistes.
- `ebur128` : mesure.

Enchaînement suggéré [NC] :

1. Normaliser la voix seule à −16 LUFS.
2. Régler le gain de la musique.
3. Appliquer `sidechaincompress` (musique, clé = voix).
4. Faire `amix`, puis `loudnorm` en deux passes sur le mix (`I=-16:TP=-1:LRA=11`).
5. Vérifier avec `ebur128`.

---

## 7. Ce qui n'a pas pu être vérifié

- **Durée optimale et rapport d'image pour la vidéo organique** : LinkedIn ne publie de conseils que pour la publicité, plus un guide de 2018. Aucune étude chiffrée récente n'a été lue à la source.
- **Effet d'un lien (corps ou premier commentaire) et des hashtags** : les propos de l'employé LinkedIn ne sont connus que par 2pr.io, les posts d'origine n'ont pas été ouverts. Les études (Ordinal, van der Blom, Saywhat) sont connues par une synthèse, pas lues.
- **Lancement automatique sans le son de la vidéo organique**, lecture de YouTube dans le fil, statistiques propres à la vidéo native : non trouvés dans l'aide LinkedIn.
- **Sous-titres** : un fichier SRT par langue ou un seul ? Liste des 10 langues automatiques ? Les sous-titres LinkedIn sont-ils affichés par défaut, et se superposent-ils aux sous-titres incrustés ? Spécifications de la vignette pour la vidéo organique (seules celles de la publicité sont publiées).
- **Vitesse réelle de Kokoro, Chatterbox-Nano ou Pocket TTS sur Snapdragon X** sous WSL2 : aucun chiffre publié, à mesurer.
- **Installation de `espeak-ng` et de `uv` Python 3.12** sur Ubuntu 26.04 aarch64 : non testée. Existence d'une roue PyTorch Windows ARM64 hors PyPI (index pytorch.org) : non vérifiée.
- **Licence de la voix Piper `amy`** (renvoie au dépôt mimic3-voices, non lu) ; contenu de la rubrique Content ID de la FAQ Incompetech.
- **Conditions détaillées de la YouTube Audio Library** pour un usage hors de YouTube (derrière une connexion).
- **Absence de détection automatique des droits sur LinkedIn** : déduite de sa politique DMCA, pas affirmée par LinkedIn.
- **Écart musique/voix de −18 à −20 dB** : règle de métier, sans norme trouvée.
- Kokoro : dernière mise à jour du dépôt de poids le 10/04/2025 ; activité de maintenance du paquet `kokoro` non vérifiée.
