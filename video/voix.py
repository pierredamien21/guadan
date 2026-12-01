"""Voix anglaise de la vidéo (T31), avec Kokoro-82M en local (kokoro-onnx, licence Apache 2.0).

Prérequis dans WSL : venv ~/kokoro/venv (kokoro-onnx 0.6.1), modèle dans ~/kokoro/modele (D-18).
Usage :
  ~/kokoro/venv/bin/python video/voix.py <voix> <sortie.wav> "texte" [vitesse]
  ~/kokoro/venv/bin/python video/voix.py script <dossier> [voix] [vitesse]
      une piste par ligne du tableau de video/script.md, dite phrase par phrase, avec <n>.json :
      début et fin de chaque phrase (pour les sous-titres), et la durée face au créneau prévu
"""
import json
import re
import sys
from pathlib import Path

import numpy
import soundfile
from kokoro_onnx import Kokoro

from sous_titres import phrases

MODELE = Path.home() / "kokoro" / "modele"
SCRIPT = Path(__file__).with_name("script.md")
VOIX = "af_heart"  # choisie à l'écoute le 2026-12-01 (D-19)
# graphie lue par la voix seulement ; les sous-titres gardent le texte du script
PRONONCIATION = {"UBSan": "U B San"}
PAUSE = 0.3  # s de silence entre deux phrases


def dire(kokoro: Kokoro, voix: str, texte: str, vitesse: float):
    for ecrit, dit in PRONONCIATION.items():
        texte = texte.replace(ecrit, dit)
    return kokoro.create(texte, voice=voix, speed=vitesse, lang="en-us")


def parler(kokoro: Kokoro, voix: str, texte: str, sortie: Path, vitesse: float) -> float:
    echantillons, frequence = dire(kokoro, voix, texte, vitesse)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    # flottant 32 bits : la voix dépasse parfois 1.0, le niveau final est réglé au mixage (−16 LUFS)
    soundfile.write(sortie, echantillons, frequence, subtype="FLOAT")
    return len(echantillons) / frequence


def lignes_du_script() -> list[tuple[str, float, str]]:
    """(numéro, durée du créneau en s, texte anglais) pour chaque ligne du tableau."""
    secondes = lambda t: int(t.split(":")[0]) * 60 + int(t.split(":")[1])  # noqa: E731
    lignes = []
    for ligne in SCRIPT.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\| (\w+) \| (\d:\d\d) – (\d:\d\d) \|.*?\| \*(.+?)\* \|", ligne)
        if m:
            lignes.append((m[1], secondes(m[3]) - secondes(m[2]), m[4]))
    return lignes


def main() -> None:
    kokoro = Kokoro(str(MODELE / "kokoro-v1.0.onnx"), str(MODELE / "voices-v1.0.bin"))
    if sys.argv[1] == "script":
        dossier = Path(sys.argv[2])
        voix = sys.argv[3] if len(sys.argv) > 3 else VOIX
        vitesse = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
        total = 0.0
        dossier.mkdir(parents=True, exist_ok=True)
        for numero, creneau, texte in lignes_du_script():
            morceaux, temps, t = [], [], 0.0
            for phrase in phrases(texte):
                echantillons, frequence = dire(kokoro, voix, phrase, vitesse)
                silence = numpy.zeros(int(PAUSE * frequence), dtype=echantillons.dtype)
                morceaux += [echantillons, silence]
                temps.append({"texte": phrase, "debut": round(t, 3),
                              "fin": round(t + len(echantillons) / frequence, 3)})
                t += len(echantillons) / frequence + PAUSE
            sortie = numpy.concatenate(morceaux[:-1])  # pas de silence après la dernière phrase
            soundfile.write(dossier / f"{numero}.wav", sortie, frequence, subtype="FLOAT")
            (dossier / f"{numero}.json").write_text(json.dumps(temps, ensure_ascii=False, indent=1))
            duree = len(sortie) / frequence
            total += duree
            print(f"{numero:>3} : {duree:5.1f} s pour un créneau de {creneau} s"
                  f"{'  TROP LONG' if duree > creneau else ''}")
        print(f"voix totale : {total:.1f} s")
        return
    voix, sortie, texte = sys.argv[1:4]
    vitesse = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
    duree = parler(kokoro, voix, texte, Path(sortie), vitesse)
    print(f"{sortie} : {duree:.1f} s")


if __name__ == "__main__":
    main()
