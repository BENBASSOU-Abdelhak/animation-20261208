"""Horloge commune : format de l'image et accès à la voix off réellement générée.

R[id]      : {"debut", "fin", "texte"} de chaque réplique (audio/voix_off_timing.json)
MOTS       : mots horodatés réentendus par Whisper (audio/verification_voix.json)
mot("…")   : instant où un mot commence dans la voix — c'est sur ces instants qu'on cale les coupes,
             les textes à l'écran, les gestes et les effets sonores.
"""
import json
from pathlib import Path

ICI = Path(__file__).resolve().parent.parent
IPS = 30                 # images par seconde
LARGEUR, HAUTEUR = 1920, 1080

_timing = json.loads((ICI / "audio" / "voix_off_timing.json").read_text(encoding="utf-8"))
_verif = json.loads((ICI / "audio" / "verification_voix.json").read_text(encoding="utf-8"))
R = {r["id"]: r for r in _timing["repliques"]}
MOTS = _verif["mots_horodates"]
DUREE_VOIX = _timing["duree"]


def mot(texte, apres=0.0):
    """Instant (s) où le mot commence dans la voix, cherché après `apres`."""
    cible = texte.lower()
    for m in MOTS:
        if m["debut"] >= apres and m["mot"].lower().strip(".,:;!?'’").endswith(cible.strip("'")):
            return m["debut"]
    raise KeyError(texte)


def q(t):
    """Arrondi à l'image près : les coupes tombent sur une image entière."""
    return round(t * IPS) / IPS


def afficher(plans, ev):
    """Imprime la ligne de temps (à lancer après chaque changement de voix ou de découpage)."""
    for nom, a, b in plans:
        print(f"{nom:20s} {a:7.2f} → {b:7.2f}  ({b - a:5.2f} s, {round((b - a) * IPS)} images)")
    for k, v in ev.items():
        print(f"  {k:22s}", round(v, 2) if not isinstance(v, list) else f"{len(v)} instants")
