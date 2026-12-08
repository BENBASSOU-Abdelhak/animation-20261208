"""Voix off : choisit la meilleure prise de synthèse vocale, l'espace et la pose sur la ligne de temps.

La voix est produite par un modèle de synthèse neuronal (ElevenLabs, modèle eleven_v4,
voix française « Yann - Warm & Deep Storyteller », identifiant rlqCQzyNTVyUMPGBqC31).
Le texte envoyé au modèle est le script passé par la liste de prononciation (prononciation.json) :

  python3 src/voix_off.py --texte      affiche le texte exact à synthétiser
  python3 src/voix_off.py              juge les prises de audio/prises/*.mp3 et fabrique la voix off

Chaque prise est réécoutée par un modèle de reconnaissance vocale (Whisper) : on garde celle
qui a le moins d'erreurs. Une réplique mal entendue peut être refaite seule, avec une autre graphie
(audio/prises/<id>_reprise_*.mp3) : la reprise remplace la réplique si Whisper l'entend mieux. Les mots horodatés servent ensuite à retrouver chaque réplique,
à couper dans les silences et à allonger les respirations entre les phrases.

Sorties : audio/voix_off.wav (48 kHz mono) et audio/voix_off_timing.json.
"""
import difflib
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from scipy.signal import resample_poly

ICI = Path(__file__).resolve().parent.parent
SR = 48000
sys.path.insert(0, str(Path(__file__).resolve().parent))

# Répliques : (identifiant, texte, silence voulu AVANT la réplique en secondes)
REPLIQUES = [
    ("v1", "Paris, mai 1925.", 0.30),
    ("v2", "À l'hôtel de Crillon, un homme en chapeau haut-de-forme vend la tour Eiffel.", 0.30),
    ("v3", "Pas une maquette. La vraie.", 0.30),
    ("v3b", "Sept mille trois cents tonnes de fer.", 0.25),
    ("v4", "Un ferrailleur, André Poisson, signe, et il paie.", 0.30),
    ("v5", "Un seul problème : la tour n'était pas à vendre.", 0.30),
    ("v6", "Voici comment Victor Lustig a vendu la tour Eiffel.", 0.35),
    ("v7", "Tout commence par un article de journal : la tour rouille, et son entretien coûte une fortune.", 0.60),
    ("v8", "Lustig se fabrique un faux papier à en-tête du ministère, et convoque six ferrailleurs.", 0.27),
    ("v9", "Poisson paie, pot-de-vin compris.", 0.27),
    ("v9b", "Lustig file à Vienne avec la valise.", 0.18),
    ("v10", "Trop honteux, Poisson ne porte jamais plainte.", 0.27),
    ("v11", "Alors, un mois plus tard, Lustig revient... pour vendre la tour une seconde fois.", 0.30),
]
# Chaque partie est synthétisée d'un seul jet (prosodie continue) : préfixe des fichiers de prises, répliques couvertes
PARTIES = [("prise", REPLIQUES[:7]), ("suite", REPLIQUES[7:])]


def lexique():
    brut = json.loads((ICI / "prononciation.json").read_text(encoding="utf-8"))
    return {k: v["ecriture"] for k, v in brut.items() if not k.startswith("_")}


def texte_pour_synthese():
    lex = lexique()
    motif = re.compile(r"(?<![\w-])(" + "|".join(re.escape(m) for m in sorted(lex, key=len, reverse=True)) + r")(?![\w-])",
                       re.IGNORECASE)
    cles = {k.lower(): v for k, v in lex.items()}
    return "\n".join(" ".join(motif.sub(lambda m: cles[m.group(1).lower()], t) for _, t, _ in reps) for _, reps in PARTIES)


def decoder(chemin):
    brut = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(chemin), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                          capture_output=True, check=True).stdout
    return np.frombuffer(brut, np.float32).copy()


def main():
    if "--texte" in sys.argv:
        print(texte_pour_synthese())
        return
    from faster_whisper import WhisperModel
    from verifier_voix import normaliser
    juge = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=4)

    def erreurs_ligne(cible, son):
        a16 = resample_poly(son, 16000, SR).astype(np.float32)
        segs, _ = juge.transcribe(a16, language="fr", beam_size=5, condition_on_previous_text=False)
        entendu = " ".join(x.text.strip() for x in segs)
        sm = difflib.SequenceMatcher(a=cible, b=normaliser(entendu), autojunk=False)
        return sum(max(a1 - a0, b1 - b0) for op, a0, a1, b0, b1 in sm.get_opcodes() if op != "equal"), entendu

    journal, reprises, retenues = [], {}, []
    fondu = int(0.012 * SR)
    pistes, t, timing = [], 0.0, []
    for prefixe, repliques in PARTIES:
        ref = [m for _, tx, _ in repliques for m in normaliser(tx)]
        bornes, n = [], 0                      # indices de mots (dans ref) de chaque réplique
        for _, tx, _ in repliques:
            k = len(normaliser(tx))
            bornes.append((n, n + k))
            n += k

        def ecouter(audio):
            a16 = resample_poly(audio, 16000, SR).astype(np.float32)
            segs, _ = juge.transcribe(a16, language="fr", beam_size=5, word_timestamps=True, condition_on_previous_text=False)
            mots = [(m.word.strip(), m.start, m.end) for sg in segs for m in sg.words]
            hyp, temps = [], []                # un jeton normalisé -> (début, fin) du mot qui le porte
            for w, a, b in mots:
                for j in normaliser(w):
                    hyp.append(j)
                    temps.append((a, b))
            sm = difflib.SequenceMatcher(a=ref, b=hyp, autojunk=False)
            err = sum(max(a1 - a0, b1 - b0) for op, a0, a1, b0, b1 in sm.get_opcodes() if op != "equal")
            carte = {}
            for op, a0, a1, b0, b1 in sm.get_opcodes():
                for d in range(min(a1 - a0, b1 - b0)):
                    carte[a0 + d] = temps[b0 + d]
            return err, " ".join(w for w, _, _ in mots), carte

        meilleure = None
        for p in sorted((ICI / "audio" / "prises").glob(f"{prefixe}_*.mp3")):
            audio = decoder(p)
            err, entendu, carte = ecouter(audio)
            print(f"{p.name} : {err} erreur(s) · entendu « {entendu} »")
            journal.append({"prise": p.name, "erreurs": err, "entendu": entendu})
            if meilleure is None or err < meilleure["err"]:
                meilleure = {"nom": p.name, "err": err, "audio": audio, "carte": carte}
        audio, carte = meilleure["audio"], meilleure["carte"]
        retenues.append(meilleure["nom"])
        print("Prise retenue :", meilleure["nom"])

        def temps_mot(i, cote):
            while i not in carte:              # mot mal reconnu : on prend le voisin
                i += 1 if cote == 0 else -1
            return carte[i][cote]

        def creux(a, b):
            """Instant le plus silencieux entre a et b (fenêtres de 20 ms)."""
            a, b = int(a * SR), max(int(b * SR), int(a * SR) + 960)
            e = [float(np.sqrt(np.mean(audio[i:i + 960] ** 2))) for i in range(a, b, 480)]
            return a + int(np.argmin(e)) * 480 + 480

        # points de coupe entre répliques, dans le creux de chaque silence
        debuts = [temps_mot(a, 0) for a, _ in bornes]
        fins = [temps_mot(b - 1, 1) for _, b in bornes]
        coupes = [0] + [creux(fins[i] - 0.02, debuts[i + 1] + 0.02) for i in range(len(repliques) - 1)] + [len(audio)]
        for i, (ident, texte, pause) in enumerate(repliques):
            morceau = audio[coupes[i]:coupes[i + 1]].copy()
            # reprises d'une seule réplique (audio/prises/<id>_reprise_*.mp3) : une reprise corrige une graphie,
            # elle est retenue dès que Whisper ne l'entend pas moins bien que la prise complète
            cible = normaliser(texte)
            e0, entendu0 = erreurs_ligne(cible, morceau)
            for rp in sorted((ICI / "audio" / "prises").glob(f"{ident}_reprise_*.mp3")):
                essai = decoder(rp)
                e1, entendu1 = erreurs_ligne(cible, essai)
                print(f"   {rp.name} : {e1} erreur(s) « {entendu1} »  (avant : {e0} « {entendu0} »)")
                journal.append({"prise": rp.name, "replique": ident, "erreurs": e1, "entendu": entendu1})
                if e1 <= e0:
                    morceau, e0, entendu0 = essai.copy(), e1, entendu1
                    reprises[ident] = rp.name
            actif = np.flatnonzero(np.abs(morceau) > 0.012)
            d0, d1 = max(0, actif[0] - int(0.03 * SR)), min(len(morceau), actif[-1] + int(0.10 * SR))
            morceau = morceau[d0:d1]
            morceau[:fondu] *= np.linspace(0, 1, fondu)
            morceau[-fondu:] *= np.linspace(1, 0, fondu)
            pistes.append(np.zeros(int(pause * SR), np.float32))
            t += pause
            debut = t + 0.03
            pistes.append(morceau)
            t += len(morceau) / SR
            timing.append({"id": ident, "texte": texte, "debut": round(debut, 3), "fin": round(t - 0.10, 3)})
            print(f"{ident:4s} {debut:6.2f} → {t - 0.10:6.2f}  {texte}")
    voix = np.concatenate(pistes)
    voix = voix / (np.abs(voix).max() + 1e-9) * 0.89
    with wave.open(str(ICI / "audio" / "voix_off.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((voix * 32767).astype(np.int16).tobytes())
    (ICI / "audio" / "voix_off_timing.json").write_text(json.dumps({
        "duree": round(t, 3), "synthese": "ElevenLabs eleven_v4 · voix « Yann - Warm & Deep Storyteller » (rlqCQzyNTVyUMPGBqC31)",
        "texte_synthetise": texte_pour_synthese(), "prises_retenues": retenues, "reprises_retenues": reprises, "prises": journal,
        "repliques": timing}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Durée totale de la voix : {t:.2f} s")


if __name__ == "__main__":
    main()
