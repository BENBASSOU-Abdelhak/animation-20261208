"""Ligne de temps de l'exemple, partagée par l'image (rendre.py) et le son (bande_son.py).

Tout est calé sur la voix off réellement générée (voir temps.py) : rien n'est minuté à la main.
"""
from temps import HAUTEUR, IPS, LARGEUR, MOTS, R, afficher, mot, q  # noqa: F401

DUREE = 45.0             # durée totale de la vidéo (s)

# --- Plans : (nom, début, fin) ------------------------------------------------------
_c1 = R["v2"]["debut"] - 0.25
_c2 = R["v3"]["debut"] - 0.14
_c3 = R["v4"]["debut"] - 0.12
_c4 = mot("signe", R["v4"]["debut"]) - 0.30
_c5 = R["v5"]["debut"] - 0.12
_c6 = R["v6"]["debut"] - 0.20


PLANS = [
    ("P1_paris_nuit", 0.0, q(_c1)),
    ("P2_salon_crillon", q(_c1), q(_c2)),
    ("P3_balance", q(_c2), q(_c3)),
    ("P4a_poisson", q(_c3), q(_c4)),
    ("P4b_signature", q(_c4), q(_c5)),
    ("P5_carton", q(_c5), q(_c6)),
    ("P6_rue_titre", q(_c6), q(R["v7"]["debut"] - 0.40)),
    ("P7_journal", q(R["v7"]["debut"] - 0.40), q(R["v8"]["debut"] - 0.12)),
    ("P8_faux_papier", q(R["v8"]["debut"] - 0.12), q(R["v9"]["debut"] - 0.12)),
    ("P9a_pot_de_vin", q(R["v9"]["debut"] - 0.12), q(R["v9b"]["debut"] - 0.10)),
    ("P9b_gare", q(R["v9b"]["debut"] - 0.10), q(R["v10"]["debut"] - 0.12)),
    ("P10_honte", q(R["v10"]["debut"] - 0.12), q(R["v11"]["debut"] - 0.12)),
    ("P11_retour", q(R["v11"]["debut"] - 0.12), DUREE),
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
    afficher(PLANS, EV)
