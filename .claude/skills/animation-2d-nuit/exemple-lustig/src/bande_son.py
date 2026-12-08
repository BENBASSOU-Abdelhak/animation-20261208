"""Bande son de l'exemple : musique et effets propres à cette vidéo (les instruments viennent de son.py).

Musique : jazz-noir parisien, 100 BPM, ré mineur — contrebasse, balais, piano, musette ;
  elle se retire sous le carton (P5), se coupe sur un coup d'orchestre au titre et à la fin.
Effets : calés sur montage.EV.

  python3 src/bande_son.py     fabrique audio/mix_final.wav
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from montage import DUREE, EV, PLANS, R as R_  # noqa: E402
from son import (N, RNG, SR, balai, bruit, contrebasse, coup_orchestre, ding, freq, grattement, impact, mixer,  # noqa: E402
                 musette, pas_chaussure, passe_bande, passe_bas, piano, piste, pluie_continue, pop, poser, souffle, tic)

DEBUT = {nom: a for nom, a, b in PLANS}
FIN = {nom: b for nom, a, b in PLANS}

# ------------------------------------------------------------------ musique
BPM = 100
TEMPS = 60 / BPM
# grille : une mesure (4 temps) par accord — Dm7, Gm7, Bb7, A7 (ré mineur)
GRILLE = [
    ([50, 53, 57, 60], [38, 41, 45, 43]),   # Dm7  : notes du piano, ligne de basse (4 noires)
    ([55, 58, 62, 65], [43, 46, 50, 47]),   # Gm7
    ([58, 62, 65, 68], [46, 50, 53, 45]),   # Bb7
    ([57, 61, 64, 67], [45, 49, 52, 37]),   # A7
]
MELODIE = [(0, 74, 1.5), (1.5, 72, 0.5), (2, 69, 1), (3, 70, 1), (4, 72, 1.5), (5.5, 70, 0.5), (6, 67, 2),
           (8, 70, 1.5), (9.5, 69, 0.5), (10, 65, 1), (11, 67, 1), (12, 69, 2), (14, 61, 2)]


def musique():
    p = piste()
    nb_temps = int(DUREE / TEMPS) + 1
    for b in range(nb_temps):
        t = b * TEMPS
        mesure = (b // 4) % 4
        notes_piano, basse = GRILLE[mesure]
        poser(p, contrebasse(freq(basse[b % 4]), TEMPS * 1.1), t, 0.55, -0.1)
        # balais : swing, accent sur 2 et 4
        poser(p, balai(0.3, 1.0 if b % 2 else 0.6), t, 0.18, 0.35)
        poser(p, balai(0.15, 0.5), t + TEMPS * 0.66, 0.12, 0.35)
        # piano : comping sur le 1 et le « et » de 2
        if b % 4 == 0:
            poser(p, piano([freq(n) for n in notes_piano], 1.4), t, 0.16, -0.25)
        if b % 4 == 1:
            poser(p, piano([freq(n) for n in notes_piano[1:]], 0.8), t + TEMPS * 0.66, 0.11, -0.25)
    # musette : la mélodie revient à chaque étape du récit
    reprises = [(0.0, DEBUT["P3_balance"]), (DEBUT["P6_rue_titre"] - 0.6, EV["titre"]),
                (DEBUT["P8_faux_papier"], DEBUT["P9a_pot_de_vin"]), (DEBUT["P9b_gare"], DEBUT["P10_honte"]),
                (DEBUT["P11_retour"], EV["fin"])]
    for depart, limite in reprises:
        for (tb, note, dur) in MELODIE:
            tt = depart + tb * TEMPS
            if tt < limite:
                poser(p, musette(freq(note), dur * TEMPS * 0.95), tt, 0.10, 0.3)
    t = np.arange(N) / SR
    # retrait de la musique pendant le carton (P5) : on ne garde qu'un souffle grave ; demi-retrait sur la honte (P10)
    for nom, force in (("P5_carton", 0.88), ("P10_honte", 0.55)):
        a, b = DEBUT[nom], FIN[nom]
        retrait = np.clip(np.minimum((t - a) / 0.08, (b - t) / 0.15), 0, 1)
        p *= (1 - force * retrait)[:, None]
    # coupure nette sur le titre (le coup d'orchestre prend le relais), puis la musique revient avec le journal
    i0, i1 = int(EV["titre"] * SR), int(DEBUT["P7_journal"] * SR)
    p[i0:i1] *= np.exp(-(t[i0:i1] - EV["titre"]) / 0.25)[:, None]
    p[i1:] *= np.clip((t[i1:] - DEBUT["P7_journal"]) / 0.6, 0, 1)[:, None]
    # même chose à la toute fin
    i2 = int(EV["fin"] * SR)
    p[i2:] *= np.exp(-(t[i2:] - EV["fin"]) / 0.25)[:, None]
    poser(p, coup_orchestre(3.2), EV["titre"], 0.7)
    poser(p, coup_orchestre(DUREE - EV["fin"]), EV["fin"], 0.7)
    return p



def effets():
    p = piste()
    # ambiances de pluie
    poser(p, pluie_continue(0, FIN["P1_paris_nuit"], 0.05), 0)
    poser(p, pluie_continue(DEBUT["P2_salon_crillon"], FIN["P2_salon_crillon"], 0.010, sourd=True),
          DEBUT["P2_salon_crillon"])
    poser(p, pluie_continue(DEBUT["P6_rue_titre"], FIN["P6_rue_titre"], 0.05), DEBUT["P6_rue_titre"])
    # P1 : la tour s'allume (« clac » électrique)
    poser(p, tic(1200, 0.04), 0.10, 0.5, 0.3)
    poser(p, souffle(0.25, 400, 2500), EV["etiquette_paris"] - 0.12, 0.25)
    poser(p, pop(), EV["etiquette_paris"] - 0.06, 0.25, -0.6)
    # P2
    poser(p, pop(600, 250), EV["etiquette_crillon"] - 0.08, 0.12, -0.6)
    poser(p, souffle(0.22, 800, 4000), EV["lustig_pointe"] - 0.05, 0.5, -0.2)
    poser(p, souffle(0.15, 3000, 600), EV["pancarte_tombe"] - 0.03, 0.4, 0.6)
    poser(p, passe_bas(pop(260, 120, 0.12), 2000).astype(np.float32), EV["pancarte_tombe"] + 0.12, 0.6, 0.6)
    poser(p, ding(2093, 0.6), EV["pancarte_tombe"] + 0.13, 0.08, 0.6)
    # P3
    poser(p, pop(700, 1400, 0.08), EV["maquette_apparait"], 0.35, -0.4)
    poser(p, grattement(0.07, 1500, 6000, 60), EV["maquette_barree"], 0.5, -0.4)
    poser(p, grattement(0.07, 1500, 6000, 60), EV["maquette_barree"] + 0.07, 0.5, -0.4)
    poser(p, souffle(0.2, 300, 1200, 1.0), EV["vraie_tour_tombe"] - 0.04, 0.7, 0.3)
    poser(p, impact(), EV["vraie_tour_tombe"] + 0.16, 0.95, 0.15)
    a, b = EV["compteur_debut"], EV["compteur_fin"]
    k = 0.0
    while True:  # tics d'abord rapides puis plus lents (suit l'accélération du compteur)
        u = k / 26
        if u > 1:
            break
        tt = a + (b - a) * u
        poser(p, tic(2600 + 600 * u), tt, 0.16, 0.0)
        k += 1
    poser(p, ding(1568), b, 0.2)
    # P4
    poser(p, pop(600, 250), EV["bandeau_poisson"] - 0.08, 0.12, -0.6)
    poser(p, grattement(EV["signature_fin"] - EV["signature_debut"], 2500, 8000, 35),
          EV["signature_debut"], 0.10, 0.4)
    poser(p, souffle(0.3, 1500, 5000), EV["billets"] - 0.02, 0.15, 0.6)
    poser(p, grattement(0.25, 1200, 5000, 12), EV["billets"] + 0.05, 0.06, 0.6)
    poser(p, passe_bas(impact(0.5), 400).astype(np.float32), EV["tampon_vendu"] + 0.04, 0.5, 0.1)
    poser(p, souffle(0.08, 4000, 800), EV["tampon_vendu"] - 0.02, 0.12, 0.1)
    # P5 : chaque mot posé d'un petit coup de plume ; soulignement
    for (tm, _m) in EV["carton_mots"]:
        poser(p, tic(1800 + RNG.uniform(-200, 200), 0.03) * 0.8, tm - 0.04, 0.16, RNG.uniform(-0.3, 0.3))
    poser(p, grattement(0.25, 1500, 6000, 50), EV["soulignement"], 0.35, 0.2)
    # P6 : pas sur deux images, arrêt net, chapeau, clin d'œil, titre
    ta, ts = EV["lustig_arrive"], EV["lustig_stop"]
    tp = ta + 0.05
    while tp < ts:
        poser(p, pas_chaussure(), tp, 0.45, -0.5 + (tp - ta) / (ts - ta) * 0.5)
        tp += 0.285
    poser(p, pas_chaussure(0.25), ts, 0.6, 0.0)
    poser(p, pop(600, 250), EV["bandeau_lustig"] - 0.08, 0.12, -0.6)
    poser(p, souffle(0.25, 900, 3500), EV["chapeau"] - 0.03, 0.35, -0.1)
    poser(p, ding(2637, 0.7), EV["clin_oeil"], 0.18, 0.1)
    poser(p, ding(3520, 0.5), EV["clin_oeil"] + 0.06, 0.12, 0.2)
    poser(p, souffle(0.35, 300, 3000), EV["titre"] - 0.3, 0.5)
    # ---------------- deuxième partie
    # P7 : le journal qu'on déplie, le surlignage, le cercle rouge
    poser(p, grattement(0.35, 800, 5000, 14), DEBUT["P7_journal"] + 0.05, 0.22, 0.2)
    poser(p, grattement(0.22, 1500, 6000, 50), EV["journal_titre"], 0.3, 0.0)
    poser(p, grattement(0.30, 1500, 6000, 45), EV["journal_cercle"], 0.35, 0.1)
    # P8 : machine à écrire, la feuille brandie, le tampon, les six portraits
    tt = R_["v8"]["debut"]
    while tt < EV["papier"] - 0.1:
        poser(p, tic(2200 + RNG.uniform(-300, 300), 0.03), tt, 0.14, -0.4)
        tt += 0.09
    poser(p, ding(2349, 0.4), EV["papier"] - 0.12, 0.07, -0.4)
    poser(p, souffle(0.22, 800, 4000), EV["papier"] - 0.04, 0.4, 0.5)
    poser(p, passe_bas(impact(0.5), 400).astype(np.float32), EV["tampon_ministere"] + 0.04, 0.45, 0.5)
    for k in range(6):
        poser(p, pop(500 + 90 * k, 900 + 120 * k, 0.07), EV["six"] + k * 0.09, 0.3, -0.7 + 0.25 * k)
    # P9a : les billets glissent, l'enveloppe claque, la main ramasse
    poser(p, souffle(0.4, 1500, 5000), DEBUT["P9a_pot_de_vin"] + 0.02, 0.2, 0.5)
    poser(p, grattement(0.3, 1200, 5000, 12), DEBUT["P9a_pot_de_vin"] + 0.12, 0.08, 0.5)
    poser(p, passe_bas(pop(260, 120, 0.12), 2000).astype(np.float32), EV["enveloppe"] + 0.05, 0.6, -0.3)
    poser(p, souffle(0.3, 600, 3000), EV["main_gantee"], 0.35, -0.5)
    # P9b : vapeur, pas sur le quai, sifflet, le train s'ébranle
    d = FIN["P9b_gare"] - DEBUT["P9b_gare"]
    vap = passe_bande(bruit(d), 1800, 7000) * (0.6 + 0.4 * np.sin(2 * np.pi * 1.3 * np.arange(int(d * SR)) / SR))
    vap *= np.minimum(1, np.minimum(np.arange(len(vap)) / (0.08 * SR), (len(vap) - np.arange(len(vap))) / (0.08 * SR)))
    poser(p, vap.astype(np.float32), DEBUT["P9b_gare"], 0.035, -0.6)
    tp = DEBUT["P9b_gare"] + 0.1
    while tp < EV["train_part"] - 0.2:
        poser(p, pas_chaussure(), tp, 0.4, -0.5 + (tp - DEBUT["P9b_gare"]) / d)
        tp += 0.285
    poser(p, pop(600, 250), EV["gare_etiquette"] - 0.08, 0.12, -0.6)
    n = int(0.7 * SR)
    ts = np.arange(n) / SR
    sifflet = (np.sin(2 * np.pi * 1180 * ts + 0.6 * np.sin(2 * np.pi * 30 * ts)) + 0.6 * np.sin(2 * np.pi * 1570 * ts))
    sifflet *= np.minimum(1, ts / 0.03) * np.minimum(1, (0.7 - ts) / 0.12)
    poser(p, sifflet.astype(np.float32), EV["train_part"] - 0.25, 0.10, 0.4)
    tc, pas_c = EV["train_part"], 0.26
    while tc < FIN["P9b_gare"]:
        poser(p, passe_bas(impact(0.3), 600).astype(np.float32), tc, 0.25, 0.2)
        tc += pas_c
        pas_c *= 0.82
    # P10 : la pendule, la plainte, les deux traits rouges, la feuille qui tombe
    tk = DEBUT["P10_honte"] + 0.2
    while tk < FIN["P10_honte"]:
        poser(p, tic(1500, 0.03), tk, 0.12, 0.7)
        tk += 0.5
    poser(p, souffle(0.22, 800, 4000), EV["plainte"] - 0.04, 0.35, -0.5)
    poser(p, grattement(0.08, 1500, 6000, 60), EV["plainte_barree"], 0.5, -0.5)
    poser(p, grattement(0.08, 1500, 6000, 60), EV["plainte_barree"] + 0.08, 0.5, -0.5)
    poser(p, souffle(0.35, 3000, 500), EV["plainte_barree"] + 0.45, 0.3, -0.5)
    # P11 : l'étiquette, les pas de Lustig, la pancarte retombe, le clin d'œil
    poser(p, pop(600, 250), EV["juin"] - 0.08, 0.12, -0.6)
    for k in range(2):
        poser(p, pas_chaussure(), EV["lustig_revient"] + 0.02 + k * 0.14, 0.4, -0.7)
    poser(p, souffle(0.15, 3000, 600), EV["pancarte2"] - 0.03, 0.4, 0.4)
    poser(p, passe_bas(pop(260, 120, 0.12), 2000).astype(np.float32), EV["pancarte2"] + 0.12, 0.6, 0.4)
    poser(p, ding(2093, 0.6), EV["pancarte2"] + 0.13, 0.08, 0.4)
    poser(p, ding(2637, 0.7), EV["fin"] - 0.25, 0.18, -0.4)
    poser(p, ding(3520, 0.5), EV["fin"] - 0.19, 0.12, -0.3)
    # coupes : micro-souffles aux changements de plan
    for nom, a0, _ in PLANS[1:]:
        if nom not in ("P5_carton",):
            poser(p, souffle(0.16, 2000, 600), a0 - 0.08, 0.12)
    return p



if __name__ == "__main__":
    mixer(musique(), effets(), plein_pot=[(EV["titre"], EV["titre"] + 1.6), (EV["fin"], DUREE)])
