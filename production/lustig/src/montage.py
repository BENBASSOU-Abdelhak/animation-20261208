"""Ligne de temps de l'échantillon, partagée par l'image (rendre.py) et le son (audio.py).

Tout est calé sur la voix off réellement générée : début et fin de chaque réplique
(audio/voix_off_timing.json) et horodatage des mots (audio/verification_voix.json).
"""
import json
from pathlib import Path

ICI = Path(__file__).resolve().parent.parent
IPS = 30                 # images par seconde
LARGEUR, HAUTEUR = 1920, 1080
DUREE = 45.0             # durée totale de l'échantillon (s)

_timing = json.loads((ICI / "audio" / "voix_off_timing.json").read_text(encoding="utf-8"))
_verif = json.loads((ICI / "audio" / "verification_voix.json").read_text(encoding="utf-8"))
R = {r["id"]: r for r in _timing["repliques"]}
MOTS = _verif["mots_horodates"]


def mot(texte, apres=0.0):
    """Instant (s) où le mot commence dans la voix, cherché après `apres`."""
    cible = texte.lower()
    for m in MOTS:
        if m["debut"] >= apres and m["mot"].lower().strip(".,:;!?'’").endswith(cible.strip("'")):
            return m["debut"]
    raise KeyError(texte)


# --- Plans : (nom, début, fin) ------------------------------------------------------
_c1 = R["v2"]["debut"] - 0.25
_c2 = R["v3"]["debut"] - 0.14
_c3 = R["v4"]["debut"] - 0.12
_c4 = mot("signe", R["v4"]["debut"]) - 0.30
_c5 = R["v5"]["debut"] - 0.12
_c6 = R["v6"]["debut"] - 0.20


def _q(t):
    """Arrondi à l'image près : les coupes tombent sur une image entière."""
    return round(t * IPS) / IPS


PLANS = [
    ("P1_paris_nuit", 0.0, _q(_c1)),
    ("P2_salon_crillon", _q(_c1), _q(_c2)),
    ("P3_balance", _q(_c2), _q(_c3)),
    ("P4a_poisson", _q(_c3), _q(_c4)),
    ("P4b_signature", _q(_c4), _q(_c5)),
    ("P5_carton", _q(_c5), _q(_c6)),
    ("P6_rue_titre", _q(_c6), _q(R["v7"]["debut"] - 0.40)),
    ("P7_journal", _q(R["v7"]["debut"] - 0.40), _q(R["v8"]["debut"] - 0.12)),
    ("P8_faux_papier", _q(R["v8"]["debut"] - 0.12), _q(R["v9"]["debut"] - 0.12)),
    ("P9a_pot_de_vin", _q(R["v9"]["debut"] - 0.12), _q(R["v9b"]["debut"] - 0.10)),
    ("P9b_gare", _q(R["v9b"]["debut"] - 0.10), _q(R["v10"]["debut"] - 0.12)),
    ("P10_honte", _q(R["v10"]["debut"] - 0.12), _q(R["v11"]["debut"] - 0.12)),
    ("P11_retour", _q(R["v11"]["debut"] - 0.12), DUREE),
]

# --- Événements (en secondes, temps absolu) ------------------------------------------
EV = {
    "etiquette_paris": 0.45,
    "etiquette_crillon": mot("hôtel"),
    "lustig_pointe": mot("vend", R["v2"]["debut"]) - 0.08,
    "pancarte_tombe": mot("tour", R["v2"]["debut"]),
    "maquette_apparait": R["v3"]["debut"] - 0.05,
    "maquette_barree": mot("maquette") + 0.35,
    "vraie_tour_tombe": mot("vraie") - 0.12,
    "compteur_debut": R["v3b"]["debut"],
    "compteur_fin": R["v3b"]["debut"] + 1.25,
    "bandeau_poisson": mot("andré") - 0.05,
    "signature_debut": mot("signe") - 0.10,
    "signature_fin": mot("signe") + 0.45,
    "billets": mot("il", mot("signe")) - 0.10,
    "tampon_vendu": mot("paie") + 0.12,
    "carton_mots": [(m["debut"], m["mot"]) for m in MOTS if R["v5"]["debut"] - 0.2 <= m["debut"] <= R["v5"]["fin"]],
    "soulignement": R["v5"]["fin"] - 0.05,
    "lustig_arrive": R["v6"]["debut"] - 0.20,
    "lustig_stop": mot("victor") - 0.25,
    "bandeau_lustig": mot("victor"),
    "chapeau": mot("vendu", R["v6"]["debut"]) - 0.15,
    "clin_oeil": mot("vendu", R["v6"]["debut"]) + 0.15,
    "titre": mot("tour", R["v6"]["debut"]) - 0.05,
    # --- deuxième partie (22 s → 45 s)
    "journal_titre": mot("tour", R["v7"]["debut"]) - 0.05,
    "journal_cercle": mot("fortune") - 0.05,
    "papier": mot("faux") - 0.08,
    "tampon_ministere": mot("ministère", R["v8"]["debut"]) + 0.15,
    "six": mot("six") - 0.05,
    "enveloppe": R["v9"]["debut"] + 0.55 * (R["v9"]["fin"] - R["v9"]["debut"]) - 0.25,
    "main_gantee": R["v9"]["fin"] - 0.35,
    "gare_etiquette": R["v9b"]["debut"] + 0.15,
    "train_part": R["v9b"]["fin"] - 0.25,
    "plainte": R["v10"]["debut"] + 0.25,
    "plainte_barree": mot("jamais") - 0.03,
    "juin": mot("mois") - 0.10,
    "lustig_revient": mot("revient") - 0.12,
    "pancarte2": mot("seconde") - 0.10,
    "fin": R["v11"]["fin"] + 0.10,
}

if __name__ == "__main__":
    for nom, a, b in PLANS:
        print(f"{nom:18s} {a:6.2f} → {b:6.2f}  ({b - a:4.2f} s, {round((b - a) * IPS)} images)")
    for k, v in EV.items():
        print(k, v if not isinstance(v, list) else len(v))
