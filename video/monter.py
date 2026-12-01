"""Montage de la vidéo (T32) : 1080 x 1350, 30 i/s, voix anglaise, sous-titres incrustés (FR et EN).

Prérequis (dans WSL) : voix (video/voix.py script sortie/voix), scènes (video/scenes.sh, sous
Windows), terminaux réels (video/brut/*.cast), musique dans video/musique/.
Usage : python3 video/monter.py   → video/sortie/guadan-fr.mp4 et guadan-en.mp4
"""
import json
import subprocess
import sys
from pathlib import Path

import mixer

V = Path(__file__).resolve().parent
S = V / "sortie"
SCENES, TERM, PLANS = S / "scenes", S / "terminaux", S / "plans"
IPS = 30
POLICE = "/usr/share/fonts/truetype/ubuntu/UbuntuMono[wght].ttf"
MUSIQUE = next((V / "musique").glob("*.mp3"))
# enregistrements réels : (fichier, vitesse affichée ×N) ; aucune compression des temps morts
TERMINAUX = {"3a": ("1-analyse", 5), "3b": ("2-reproduction", 1), "3c": ("3-version-corrigee", 8)}
CRASH_3A = 95.6  # s dans 1-analyse.cast où s'affiche « fuzzing : plantage prouvé »


def lancer(*args) -> None:
    r = subprocess.run([str(a) for a in args], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"{' '.join(map(str, args[:6]))}…\n{r.stderr[-2500:]}")


def duree(fichier: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                        str(fichier)], capture_output=True, text=True)
    return float(r.stdout)


def chronologie() -> list[tuple[float, float, str]]:
    """(début, fin, plan) ; un plan est une scène PNG ou « term-<partie> »."""
    c = {n: (d, f) for n, d, f in mixer.creneaux()}
    plans = [(0, c["0"][1], "titre")]

    def partie(num, carte, apres):
        d, f = c[num]
        plans.append((d, d + mixer.CARTE, carte))
        plans.extend(apres(d + mixer.CARTE, f))

    partie("1", "carte-1", lambda a, b: [(a, b, "alertes")])

    def idee(a, b):
        # le schéma s'allume pendant la phrase qui décrit les étapes (2e phrase), le rapport à la 5e
        p = json.loads((S / "voix" / "2.json").read_text())
        p2d, p2f = a + p[1]["debut"], a + p[1]["fin"]
        rapport = a + p[4]["debut"]
        l = p2f - p2d
        return [(a, p2d, "idee"), (p2d, p2d + .3 * l, "idee-0"), (p2d + .3 * l, p2d + .62 * l, "idee-1"),
                (p2d + .62 * l, rapport, "idee-2"), (rapport, b, "idee-3")]

    partie("2", "carte-2", idee)
    partie("3a", "carte-3", lambda a, b: [(a, b, "term-3a")])
    plans += [(*c["3b"], "term-3b"), (*c["3c"], "term-3c")]
    partie("4", "carte-4", lambda a, b: [(a, b, "resultats")])
    partie("5", "carte-5", lambda a, b: [(a, b, "essai")])
    plans.append((c["5"][1], c["5"][1] + mixer.FIN, "fin"))
    return plans


def plan_fixe(png: Path, images: int, sortie: Path) -> None:
    lancer("ffmpeg", "-y", "-loop", "1", "-framerate", IPS, "-i", png, "-frames:v", images,
           "-vf", "format=yuv420p", "-c:v", "libx264", "-crf", "14", "-preset", "veryfast",
           "-tune", "stillimage", sortie)


def plan_terminal(partie: str, images: int, sortie: Path) -> None:
    nom, vitesse = TERMINAUX[partie]
    gif = TERM / f"{nom}.gif"
    fin_gif = duree(gif)
    entrees = ["-loop", "1", "-framerate", IPS, "-i", SCENES / f"term-{partie}.png"]
    graphe = "[0]null[fond]"
    if partie == "3a":  # l'entrée trouvée s'affiche quand le terminal annonce le plantage
        entrees += ["-loop", "1", "-framerate", IPS, "-i", SCENES / "term-3a-fin.png"]
        graphe = f"[0][1]overlay=enable='gte(t,{CRASH_3A / vitesse:.2f})'[fond]"
    entrees += ["-i", gif]
    n = 2 if partie == "3a" else 1
    graphe += f";[fond][{n}]overlay=40:260:eof_action=repeat,format=yuv420p"
    if vitesse > 1:  # horloge du temps réel, figée à la fin de l'enregistrement
        horloge = PLANS / f"horloge-{partie}.txt"
        horloge.write_text(f"real time %{{eif:floor(min(t,{fin_gif})*{vitesse}/60):d}}:"
                           f"%{{eif:mod(floor(min(t,{fin_gif})*{vitesse}),60):d:2}}")
        graphe += (f",drawtext=fontfile='{POLICE}':textfile='{horloge}':fontsize=30:"
                   f"fontcolor=0xc9b597:x=w-80-tw:y=152")
    lancer("ffmpeg", "-y", *entrees, "-filter_complex", graphe, "-frames:v", images, "-r", IPS,
           "-c:v", "libx264", "-crf", "14", "-preset", "veryfast", sortie)


def main() -> None:
    PLANS.mkdir(parents=True, exist_ok=True)
    lancer(sys.executable, V / "mixer.py", S / "voix", MUSIQUE, S / "bande-son.wav")
    lancer(sys.executable, V / "sous_titres.py", S / "voix", S / "sous-titres")
    liste = []
    for i, (debut, fin, plan) in enumerate(chronologie()):
        images = round(fin * IPS) - round(debut * IPS)
        clip = PLANS / f"{i:02}-{plan}.mp4"
        if plan.startswith("term-"):
            plan_terminal(plan[5:], images, clip)
        else:
            plan_fixe(SCENES / f"{plan}.png", images, clip)
        liste.append(f"file '{clip}'")
        print(f"{debut:6.2f} – {fin:6.2f}  {plan}")
    (PLANS / "liste.txt").write_text("\n".join(liste) + "\n")
    images_seules = PLANS / "images.mp4"
    lancer("ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", PLANS / "liste.txt", "-c", "copy", images_seules)
    for langue in ("fr", "en"):
        sortie = S / f"guadan-{langue}.mp4"
        lancer("ffmpeg", "-y", "-i", images_seules, "-i", S / "bande-son.wav",
               "-vf", f"ass='{S / 'sous-titres' / f'{langue}.ass'}'", "-map", "0:v", "-map", "1:a",
               "-c:v", "libx264", "-crf", "18", "-preset", "slow", "-pix_fmt", "yuv420p",
               "-profile:v", "high", "-r", IPS, "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
               "-movflags", "+faststart", "-shortest", sortie)
        print(f"{sortie} : {duree(sortie):.2f} s")


if __name__ == "__main__":
    main()
