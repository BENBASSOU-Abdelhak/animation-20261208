"""Réécoute le son du mp4 FINAL (après mixage et encodage AAC) avec Whisper et le compare au script.

La voix seule est vérifiée par verifier_voix.py ; ce contrôle-ci vérifie que la musique et les effets
ne la masquent pas. Usage : python3 src/verifier_mix.py [fichier.mp4]
"""
import difflib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verifier_voix import normaliser  # noqa: E402

ICI = Path(__file__).resolve().parent.parent
video = sys.argv[1] if len(sys.argv) > 1 else str(ICI / "rendu" / "echantillon_lustig_20s.mp4")
brut = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", video, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                      capture_output=True, check=True).stdout
a16 = np.frombuffer(brut, np.float32)
modele = WhisperModel("medium", device="cpu", compute_type="int8", cpu_threads=4)
segs, _ = modele.transcribe(a16, language="fr", beam_size=5, condition_on_previous_text=False)
hyp = " ".join(s.text.strip() for s in segs)
ref = " ".join(r["texte"] for r in json.loads((ICI / "audio" / "voix_off_timing.json").read_text())["repliques"])
r, h = normaliser(ref), normaliser(hyp)
sm = difflib.SequenceMatcher(a=r, b=h, autojunk=False)
ecarts = [{"script": " ".join(r[a0:a1]), "entendu": " ".join(h[b0:b1])}
          for op, a0, a1, b0, b1 in sm.get_opcodes() if op != "equal"]
err = sum(max(a1 - a0, b1 - b0) for op, a0, a1, b0, b1 in sm.get_opcodes() if op != "equal")
rapport = {"fichier": Path(video).name, "texte_entendu": hyp, "taux_erreur_mots": round(err / len(r), 4),
           "ecarts": ecarts}
(ICI / "audio" / "verification_mix.json").write_text(json.dumps(rapport, ensure_ascii=False, indent=2), encoding="utf-8")
print("Entendu dans le mp4 final :", hyp)
print(f"Taux d'erreur sur les mots : {err / len(r):.1%}")
for e in ecarts:
    print("  écart :", e)
