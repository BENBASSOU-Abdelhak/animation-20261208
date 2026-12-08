"""Vérifie la voix off avec un modèle de reconnaissance vocale (Whisper via faster-whisper).

- Transcrit audio/voix_off.wav en français, avec l'horodatage de chaque mot.
- Compare au texte du script : taux d'erreur sur les mots (TEM, « WER » en anglais).
- Contrôle chaque nom du lexique de prononciation (reconnu ou non, et sous quelle forme).
- Écrit audio/verification_voix.json : le rapport, plus les mots horodatés,
  réutilisés pour caler les textes à l'écran sur la voix.

Usage : python3 src/verifier_voix.py [taille_du_modele]   (par défaut : large-v3)
"""
import difflib
import json
import re
import sys
import unicodedata
import wave
from pathlib import Path

import numpy as np
from scipy.signal import resample_poly
from faster_whisper import WhisperModel

ICI = Path(__file__).resolve().parent.parent

UNITES = "zéro un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize".split()
DIZAINES = {2: "vingt", 3: "trente", 4: "quarante", 5: "cinquante", 6: "soixante"}


def nombre_en_lettres(n):
    """Nombres entiers français jusqu'à 9 999 (suffisant pour les dates et tonnages du script)."""
    if n < 17:
        return UNITES[n]
    if n < 20:
        return "dix " + UNITES[n - 10]
    if n < 70:
        d, u = divmod(n, 10)
        return DIZAINES[d] + ("" if u == 0 else (" et un" if u == 1 else " " + UNITES[u]))
    if n < 80:
        return "soixante " + ("et onze" if n == 71 else nombre_en_lettres(n - 60))
    if n < 100:
        return "quatre vingt" + ("s" if n == 80 else " " + nombre_en_lettres(n - 80))
    if n < 1000:
        c, r = divmod(n, 100)
        tete = "cent" if c == 1 else UNITES[c] + " cent" + ("s" if r == 0 else "")
        return tete + ("" if r == 0 else " " + nombre_en_lettres(r))
    m, r = divmod(n, 1000)
    tete = "mille" if m == 1 else nombre_en_lettres(m) + " mille"
    return tete + ("" if r == 0 else " " + nombre_en_lettres(r))


HOMOPHONES = {k: v for k, v in json.loads((ICI / "prononciation.json").read_text(encoding="utf-8"))
              .get("_homophones", {}).items() if not k.startswith("_")}


def normaliser(texte):
    texte = texte.lower().replace("’", "'")
    texte = re.sub(r"(\d)[\s  ](?=\d{3}\b)", r"\1", texte)  # 7 300 -> 7300
    texte = re.sub(r"\d+", lambda m: " " + nombre_en_lettres(int(m.group())) + " ", texte)
    texte = re.sub(r"[-'’]", " ", texte)
    texte = re.sub(r"[^\w\s]", " ", texte)
    texte = " " + " ".join(texte.split()) + " "
    for entendu, script in HOMOPHONES.items():       # même son, autre graphie : on ramène à la forme du script
        texte = texte.replace(f" {entendu} ", f" {script} ")
    return texte.split()


def sans_accents(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower()


def main():
    taille = sys.argv[1] if len(sys.argv) > 1 else "large-v3"
    timing = json.loads((ICI / "audio" / "voix_off_timing.json").read_text(encoding="utf-8"))
    lexique = [k for k in json.loads((ICI / "prononciation.json").read_text(encoding="utf-8")) if not k.startswith("_")]
    reference = " ".join(r["texte"] for r in timing["repliques"])

    w = wave.open(str(ICI / "audio" / "voix_off.wav"))
    audio = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    sr = w.getframerate()
    audio16 = resample_poly(audio, 16000, sr).astype(np.float32)  # Whisper attend du 16 kHz

    modele = WhisperModel(taille, device="cpu", compute_type="int8", cpu_threads=4)
    segments, info = modele.transcribe(audio16, language="fr", beam_size=5, word_timestamps=True,
                                       initial_prompt=None, condition_on_previous_text=False)
    mots, texte = [], []
    for s in segments:
        texte.append(s.text.strip())
        for m in s.words:
            mots.append({"mot": m.word.strip(), "debut": round(m.start, 3), "fin": round(m.end, 3), "proba": round(m.probability, 3)})
    hypothese = " ".join(texte)

    ref, hyp = normaliser(reference), normaliser(hypothese)
    sm = difflib.SequenceMatcher(a=ref, b=hyp, autojunk=False)
    erreurs, ecarts = 0, []
    for op, a0, a1, b0, b1 in sm.get_opcodes():
        if op != "equal":
            erreurs += max(a1 - a0, b1 - b0)
            ecarts.append({"type": op, "script": " ".join(ref[a0:a1]), "entendu": " ".join(hyp[b0:b1])})
    tem = erreurs / len(ref)

    noms = []
    hyp_sa = [sans_accents(x) for x in hyp]
    for nom in lexique:
        cible = normaliser(nom)
        cible_sa = [sans_accents(x) for x in cible]
        trouve = any(hyp_sa[i:i + len(cible_sa)] == cible_sa for i in range(len(hyp_sa)))
        proche = difflib.get_close_matches(" ".join(cible_sa), [" ".join(hyp_sa[i:i + len(cible_sa)]) for i in range(len(hyp_sa))], n=1, cutoff=0.5)
        noms.append({"nom": nom, "reconnu_tel_quel": trouve, "forme_entendue": proche[0] if proche else None})

    rapport = {
        "modele": f"faster-whisper {taille} (int8, CPU)",
        "langue_detectee": info.language,
        "texte_script": reference,
        "texte_entendu": hypothese,
        "homophones_acceptes": [k for k in HOMOPHONES if f" {k} " in " " + re.sub(r"[^\w\s]", " ", hypothese.lower()) + " "
                                and k != "à"],
        "taux_erreur_mots": round(tem, 4),
        "ecarts": ecarts,
        "noms_du_lexique": noms,
        "mots_horodates": mots,
        "verdict": "OK" if tem <= 0.05 and all(n["reconnu_tel_quel"] for n in noms) else "À REVOIR",
    }
    (ICI / "audio" / "verification_voix.json").write_text(json.dumps(rapport, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Entendu :", hypothese)
    print(f"Taux d'erreur sur les mots : {tem:.1%}")
    for e in ecarts:
        print("  écart :", e)
    for n in noms:
        print("  nom :", n)
    print("Verdict :", rapport["verdict"])


if __name__ == "__main__":
    main()
