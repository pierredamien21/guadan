"""Voix anglaise de la vidéo (T31), avec Kokoro-82M en local (kokoro-onnx, licence Apache 2.0).

Prérequis dans WSL : venv ~/kokoro/venv (kokoro-onnx 0.6.1), modèle dans ~/kokoro/modele.
Usage : ~/kokoro/venv/bin/python video/voix.py <voix> <sortie.wav> "texte" [vitesse]
"""
import sys
from pathlib import Path

import soundfile
from kokoro_onnx import Kokoro

MODELE = Path.home() / "kokoro" / "modele"


def main() -> None:
    voix, sortie, texte = sys.argv[1:4]
    vitesse = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
    kokoro = Kokoro(str(MODELE / "kokoro-v1.0.onnx"), str(MODELE / "voices-v1.0.bin"))
    echantillons, frequence = kokoro.create(texte, voice=voix, speed=vitesse, lang="en-us")
    Path(sortie).parent.mkdir(parents=True, exist_ok=True)
    # flottant 32 bits : la voix dépasse parfois 1.0, le niveau final est réglé au mixage (−16 LUFS)
    soundfile.write(sortie, echantillons, frequence, subtype="FLOAT")
    print(f"{sortie} : {len(echantillons) / frequence:.1f} s à {frequence} Hz")


if __name__ == "__main__":
    main()
