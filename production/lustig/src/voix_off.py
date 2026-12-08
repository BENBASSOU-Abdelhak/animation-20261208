"""Génère la voix off avec Piper (synthèse vocale locale) et le lexique de prononciation.

Chaque réplique du découpage est synthétisée séparément, puis posée sur la ligne de temps
avec des silences choisis. On écrit :
  audio/voix_off.wav           voix seule, 48 kHz mono
  audio/voix_off_timing.json   début et fin de chaque réplique (sert à caler l'animation)

Usage : python3 src/voix_off.py CHEMIN_VERS_fr_FR-tom-medium.onnx
"""
import json
import re
import sys
import unicodedata
import wave
from pathlib import Path

import numpy as np
from scipy.signal import resample_poly

from piper_tts import PiperVoice, SynthesisConfig

ICI = Path(__file__).resolve().parent.parent
SR = 48000
PRISES_MAX = 6
TOURS_MAX = 5
sys.path.insert(0, str(Path(__file__).resolve().parent))

# Répliques : (identifiant, texte, silence AVANT la réplique en secondes)
REPLIQUES = [
    ("v1", "Paris, mai 1925.", 0.3),
    ("v2", "À l'hôtel de Crillon, un homme en haut-de-forme vend la tour Eiffel.", 0.35),
    ("v3", "Pas une maquette. La vraie.", 0.3),
    ("v3b", "Sept mille trois cents tonnes de fer.", 0.12),
    ("v4", "Un ferrailleur, André Poisson, signe, et il paie.", 0.3),
    ("v5", "Un seul problème : la tour n'était pas à vendre.", 0.3),
    ("v6", "Voici comment Victor Lustig a vendu la tour Eiffel.", 0.4),
]


def charger_lexique():
    brut = json.loads((ICI / "prononciation.json").read_text(encoding="utf-8"))
    return {k.lower(): v["api"] for k, v in brut.items() if not k.startswith("_")}


def phonemiser(voix, texte, lexique):
    """Phonétise le texte ; les mots du lexique reçoivent leur API imposée."""
    motif = re.compile(r"(?<![\w-])(" + "|".join(re.escape(m) for m in sorted(lexique, key=len, reverse=True)) + r")(?![\w-])",
                       re.IGNORECASE)
    phonemes, utilises = [], []

    def morceau(txt):
        """Phonétise un morceau de texte en gardant ponctuation et espaces de bord."""
        tete = re.match(r"^[\s,;:.!?]*", txt).group(0)
        queue = re.search(r"[\s,;:.!?]*$", txt).group(0)
        coeur = txt[len(tete):len(txt) - len(queue)] if queue else txt[len(tete):]
        for c in tete:
            phonemes.append(" " if c.isspace() else c)
        if coeur:
            for i, phrase in enumerate(voix.phonemize(coeur)):
                if i:
                    phonemes.append(" ")
                phonemes.extend(phrase)
        for c in queue:
            phonemes.append(" " if c.isspace() else (": " if c == ":" else c))

    pos = 0
    for m in motif.finditer(texte):
        morceau(texte[pos:m.start()])
        phonemes.extend(unicodedata.normalize("NFD", lexique[m.group(1).lower()]))
        utilises.append(m.group(1))
        pos = m.end()
    morceau(texte[pos:])
    phonemes = [x for p in phonemes for x in (list(p) if len(p) > 1 else [p])]
    while phonemes and phonemes[-1] in " .":
        phonemes.pop()
    if phonemes and phonemes[-1] not in ".!?":
        phonemes.append(".")
    # espaces propres autour des mots insérés
    sortie = []
    for p in phonemes:
        if p == " " and sortie and sortie[-1] == " ":
            continue
        sortie.append(p)
    return sortie, utilises


def main():
    modele = sys.argv[1]
    voix = PiperVoice.load(modele)
    sr_voix = voix.config.sample_rate
    lexique = charger_lexique()
    # Débit : un peu plus posé que la valeur par défaut, souffle naturel
    reglages = SynthesisConfig(length_scale=0.88, noise_scale=0.6, noise_w_scale=0.7)

    # Juge des prises : reconnaissance vocale (Whisper) sur chaque prise de chaque réplique
    from faster_whisper import WhisperModel
    from verifier_voix import normaliser
    import difflib
    juge = WhisperModel("medium", device="cpu", compute_type="int8", cpu_threads=4)

    def ecoute(audio):
        a16 = resample_poly(audio, 16000, SR).astype(np.float32)
        segs, _ = juge.transcribe(a16, language="fr", beam_size=5, condition_on_previous_text=False)
        return " ".join(x.text.strip() for x in segs)

    def erreurs(ref, hyp):
        r, h = normaliser(ref), normaliser(hyp)
        sm = difflib.SequenceMatcher(a=r, b=h, autojunk=False)
        return sum(max(a1 - a0, b1 - b0) for op, a0, a1, b0, b1 in sm.get_opcodes() if op != "equal")

    def prendre(ident, texte, ids, deja=0):
        """Enregistre des prises jusqu'à une prise sans erreur (ou PRISES_MAX) ; garde la meilleure."""
        meilleure = None
        for prise in range(deja + 1, deja + PRISES_MAX + 1):
            audio = voix.phoneme_ids_to_audio(ids, reglages)
            audio = resample_poly(audio, SR, sr_voix).astype(np.float32)
            idx = np.flatnonzero(np.abs(audio) > 0.01)          # retire les silences de bord
            audio = audio[max(0, idx[0] - 480): idx[-1] + 2400]
            entendu = ecoute(audio)
            e = erreurs(texte, entendu)
            print(f"   {ident} prise {prise} : {e} erreur(s) · entendu « {entendu} »")
            if meilleure is None or e < meilleure["erreurs"]:
                meilleure = {"audio": audio, "prise": prise, "erreurs": e, "entendu": entendu}
            if e == 0:
                break
        return meilleure

    lignes = []
    for ident, texte, silence in REPLIQUES:
        ph, utilises = phonemiser(voix, texte, lexique)
        ids = voix.phonemes_to_ids(ph)
        lignes.append({"id": ident, "texte": texte, "silence": silence, "ph": ph, "ids": ids,
                       "lexique": utilises, "prises_faites": 0, **prendre(ident, texte, ids)})
        lignes[-1]["prises_faites"] = lignes[-1]["prise"]

    def assembler():
        pistes, t = [], 0.0
        for L in lignes:
            pistes.append(np.zeros(int(L["silence"] * SR), np.float32))
            t += L["silence"]
            L["debut"] = t
            pistes.append(L["audio"])
            t += len(L["audio"]) / SR
            L["fin"] = t
        return np.concatenate(pistes), t

    # Contrôle global : on réécoute le fichier ENTIER (le contexte change ce que l'on entend)
    for tour in range(1, TOURS_MAX + 1):
        voix_off, t = assembler()
        a16 = resample_poly(voix_off, 16000, SR).astype(np.float32)
        segs, _ = juge.transcribe(a16, language="fr", beam_size=5, word_timestamps=True, condition_on_previous_text=False)
        mots = [(m.start, m.end, m.word) for sg in segs for m in sg.words]
        a_reprendre = []
        for L in lignes:
            ecoute_ligne = " ".join(w for s0, e0, w in mots if s0 >= L["debut"] - 0.25 and e0 <= L["fin"] + 0.25)
            L["entendu_dans_le_fichier"] = ecoute_ligne.strip()
            if erreurs(L["texte"], ecoute_ligne) > 0:
                a_reprendre.append(L)
        print(f"Contrôle global, tour {tour} : {len(a_reprendre)} réplique(s) à reprendre "
              + ", ".join(f"{L['id']} (« {L['entendu_dans_le_fichier']} »)" for L in a_reprendre))
        if not a_reprendre:
            break
        if tour == TOURS_MAX:
            break
        for L in a_reprendre:
            n = prendre(L["id"], L["texte"], L["ids"], deja=L["prises_faites"])
            L["prises_faites"] += PRISES_MAX if n["erreurs"] else n["prise"] - L["prises_faites"]
            L.update({k: n[k] for k in ("audio", "prise", "erreurs", "entendu")})

    timing = []
    for L in lignes:
        timing.append({"id": L["id"], "texte": L["texte"], "debut": round(L["debut"], 3), "fin": round(L["fin"], 3),
                       "phonemes": "".join(L["ph"]), "lexique": L["lexique"], "prise_retenue": L["prise"],
                       "entendu_seul": L["entendu"], "entendu_dans_le_fichier": L["entendu_dans_le_fichier"]})
        print(f"{L['id']}  {L['debut']:6.2f} → {L['fin']:6.2f}  prise {L['prise']}  {L['texte']}")
    voix_off = voix_off / (np.abs(voix_off).max() + 1e-9) * 0.89
    (ICI / "audio").mkdir(exist_ok=True)
    with wave.open(str(ICI / "audio" / "voix_off.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((voix_off * 32767).astype(np.int16).tobytes())
    (ICI / "audio" / "voix_off_timing.json").write_text(
        json.dumps({"duree": round(t, 3), "repliques": timing}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Durée totale de la voix : {t:.2f} s")


if __name__ == "__main__":
    main()
