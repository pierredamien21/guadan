"""Mixage de la bande son (T31) : chaque piste de voix à son créneau de video/script.md, la musique
abaissée sous la voix, l'ensemble à −16 LUFS et −1 dBTP (D-17, D-20). Rien d'autre que ffmpeg.

Usage (WSL) : python3 video/mixer.py <dossier des voix> <musique.mp3> <sortie.wav>
"""
import json
import re
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).with_name("script.md")
CARTE = 1.2        # s laissées à la carte de titre au début d'une partie numérotée
FIN = 5.0          # écran final, après la dernière partie
MUSIQUE_DB = -15   # gain de la musique : environ 20 dB sous la voix pendant la parole (mesuré)


def creneaux() -> list[tuple[str, int, int]]:
    """(numéro, début, fin) en secondes, pour chaque ligne du tableau du script."""
    out = []
    for ligne in SCRIPT.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\| (\w+) \| (\d):(\d\d) – (\d):(\d\d) \|", ligne)
        if m:
            out.append((m[1], int(m[2]) * 60 + int(m[3]), int(m[4]) * 60 + int(m[5])))
    return out


def decalage(numero: str) -> float:
    """Une partie qui commence par une carte (1, 2, 3a, 4, 5) laisse la carte passer ; 3b et 3c
    enchaînent ; l'accroche (0) démarre presque tout de suite."""
    if numero == "0":
        return 0.5
    return CARTE if numero.isdigit() or numero.endswith("a") else 0.3


def ffmpeg(*args: str) -> str:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *args], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr[-2000:])
    return r.stderr


def main() -> None:
    voix, musique, sortie = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    parties = creneaux()
    total = parties[-1][2] + FIN
    entrees, filtres, noms = [], [], []
    fmt = "aformat=sample_rates=48000:channel_layouts=stereo"
    for i, (numero, debut, _) in enumerate(parties):
        entrees += ["-i", str(voix / f"{numero}.wav")]
        ms = int((debut + decalage(numero)) * 1000)
        filtres.append(f"[{i}]{fmt},adelay={ms}:all=1[v{i}]")
        noms.append(f"[v{i}]")
    n = len(parties)
    entrees += ["-i", musique]
    filtres += [
        f"{''.join(noms)}amix=inputs={n}:normalize=0,apad=whole_dur={total}[voix]",
        "[voix]asplit[voixm][cle]",
        f"[{n}]{fmt},atrim=0:{total},asetpts=N/SR/TB,volume={MUSIQUE_DB}dB,"
        f"afade=t=in:d=1.5,afade=t=out:st={total - 5}:d=5[mus]",
        # la musique baisse d'environ 8 dB quand la voix parle, remonte en 0,6 s après
        "[mus][cle]sidechaincompress=threshold=0.015:ratio=6:attack=30:release=600[fond]",
        "[voixm][fond]amix=inputs=2:normalize=0[mix]",
    ]
    graphe = ";".join(filtres)
    brut = Path(sortie).with_suffix(".brut.wav")
    ffmpeg("-y", *entrees, "-filter_complex", graphe, "-map", "[mix]", "-c:a", "pcm_f32le", str(brut))

    # normalisation en deux passes : mesure, puis correction linéaire
    mesure = ffmpeg("-i", str(brut), "-af", "loudnorm=I=-16:TP=-1:LRA=11:print_format=json", "-f", "null", "-")
    m = json.loads(mesure[mesure.rindex("{"):mesure.rindex("}") + 1])
    ffmpeg("-y", "-i", str(brut), "-af",
           "loudnorm=I=-16:TP=-1:LRA=11:linear=true:"
           f"measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
           f"measured_thresh={m['input_thresh']}:offset={m['target_offset']},aresample=48000",
           "-c:a", "pcm_s24le", sortie)
    brut.unlink()
    print(f"{sortie} : {total:.0f} s ; avant normalisation {m['input_i']} LUFS, crête {m['input_tp']} dBTP")


if __name__ == "__main__":
    main()
