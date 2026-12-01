"""Sous-titres de la vidéo (T32), en français et en anglais, calés sur la voix phrase par phrase.

Chaque phrase anglaise a son minutage (video/voix.py script → <n>.json) ; la phrase française de
même rang dans video/script.md s'affiche au même moment. Une phrase trop longue est coupée en
cartons, au signe de ponctuation le plus proche du milieu, au prorata des caractères.
Usage : python3 video/sous_titres.py <dossier des voix> <dossier de sortie>  → fr/en .srt et .ass
"""
import json
import re
import sys
from pathlib import Path

from mixer import SCRIPT, creneaux, decalage

CARTON = 78      # caractères au plus par carton (deux lignes)
APRES = 0.25     # s de plus à l'écran après la fin de la phrase, sans empiéter sur la suivante


def phrases(texte: str) -> list[str]:
    """Découpe en phrases, la même pour la voix (voix.py) et pour les sous-titres."""
    return [p for p in re.split(r"(?<=[.!?])\s+", texte) if p]


def textes() -> dict[str, tuple[str, str]]:
    out = {}
    for ligne in SCRIPT.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\| (\w+) \| [^|]+\|[^|]+\| \*(.+?)\* \| (.+?) \|$", ligne.strip())
        if m:
            out[m[1]] = (m[2], m[3])
    return out


def couper(texte: str) -> list[str]:
    if len(texte) <= CARTON:
        return [texte]
    milieu = len(texte) / 2
    coupes = [m.end() for m in re.finditer(r"[,:;] ", texte)] or [m.end() for m in re.finditer(r" ", texte)]
    c = min(coupes, key=lambda i: abs(i - milieu))
    return couper(texte[:c].strip()) + couper(texte[c:].strip())


# style incrusté : texte du site sur un bandeau sombre, en bas, en pixels réels de la vidéo 1080 x 1350
ASS = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1350
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Defaut,Ubuntu,50,&H00CFE0E4,&H00CFE0E4,&H180B1A2E,&H00000000,0,0,0,0,100,100,0,0,3,14,0,2,90,90,95,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def temps_ass(t: float) -> str:
    cs = round(t * 100)
    return f"{cs // 360000}:{cs // 6000 % 60:02}:{cs // 100 % 60:02}.{cs % 100:02}"


def horodatage(t: float) -> str:
    ms = round(t * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def main() -> None:
    voix, sortie = Path(sys.argv[1]), Path(sys.argv[2])
    tx = textes()
    cartons = {"fr": [], "en": []}
    for numero, debut, _ in creneaux():
        temps = json.loads((voix / f"{numero}.json").read_text(encoding="utf-8"))
        en, fr = phrases(tx[numero][0]), phrases(tx[numero][1])
        assert len(en) == len(fr) == len(temps), f"partie {numero} : {len(en)} EN, {len(fr)} FR"
        base = debut + decalage(numero)
        for langue, liste in (("fr", fr), ("en", en)):
            for phrase, t in zip(liste, temps):
                morceaux = couper(phrase)
                d0, d1 = base + t["debut"], base + t["fin"]
                total = sum(len(m) for m in morceaux)
                for m in morceaux:
                    d = (d1 - d0) * len(m) / total
                    cartons[langue].append([d0, d0 + d, m])
                    d0 += d
    sortie.mkdir(parents=True, exist_ok=True)
    for langue, liste in cartons.items():
        for i, c in enumerate(liste):
            suivant = liste[i + 1][0] if i + 1 < len(liste) else c[1] + APRES
            c[1] = min(c[1] + APRES, suivant - 0.04)
        srt = "\n".join(f"{i}\n{horodatage(a)} --> {horodatage(b)}\n{t}\n" for i, (a, b, t) in enumerate(liste, 1))
        (sortie / f"{langue}.srt").write_text(srt, encoding="utf-8")
        ass = ASS + "".join(f"Dialogue: 0,{temps_ass(a)},{temps_ass(b)},Defaut,,0,0,0,,{t}\n"
                            for a, b, t in liste)
        (sortie / f"{langue}.ass").write_text(ass, encoding="utf-8")
        print(f"{langue}.srt : {len(liste)} cartons, le plus long {max(len(t) for *_, t in liste)} caractères")


if __name__ == "__main__":
    main()
