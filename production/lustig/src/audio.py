"""Bande son entièrement synthétisée en code : musique, effets sonores, mixage, volume final.

Musique : jazz-noir parisien, 100 BPM, ré mineur.
  contrebasse (Karplus-Strong), balais (bruit filtré), piano (synthèse additive), musette (anches désaccordées),
  la musique se retire sous le carton (P5) et finit sur un coup d'orchestre au titre.
Effets : calés sur montage.EV (pluie, pops d'étiquettes, souffles, impact de la tour, compteur, plume,
  billets, tampon, pas, scintillement, boum du titre).
Mixage : la musique est baissée sous la voix par compression déclenchée par la voix (« sidechain »).
Volume final : loudnorm en deux passes, -14 LUFS intégrés, crête vraie visée -1,5 dBTP (marge sous le plafond de -1 dBTP).

Sorties : audio/musique.wav, audio/effets.wav, audio/mix_avant_norme.wav, audio/mix_final.wav (48 kHz stéréo)
"""
import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from montage import DUREE, EV, PLANS, R as R_  # noqa: E402

ICI = Path(__file__).resolve().parent.parent
SR = 48000
N = int(DUREE * SR)
RNG = np.random.default_rng(1925)
DEBUT = {nom: a for nom, a, b in PLANS}
FIN = {nom: b for nom, a, b in PLANS}


# ------------------------------------------------------------------ outils
def piste():
    return np.zeros((N, 2), np.float32)


def poser(p, son, t, gain=1.0, pan=0.0):
    """Pose un son mono (ou stéréo) dans la piste p à l'instant t, panoramique pan ∈ [-1, 1]."""
    i = int(t * SR)
    if i >= N or i + len(son) <= 0:
        return
    if son.ndim == 1:
        g = np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * np.sqrt(2)
        son = son[:, None] * g[None, :]
    a, b = max(0, i), min(N, i + len(son))
    p[a:b] += gain * son[a - i:b - i]


def passe_bas(x, f, ordre=2):
    return sosfilt(butter(ordre, f, "low", fs=SR, output="sos"), x)


def passe_haut(x, f, ordre=2):
    return sosfilt(butter(ordre, f, "high", fs=SR, output="sos"), x)


def passe_bande(x, f1, f2, ordre=2):
    return sosfilt(butter(ordre, [f1, f2], "band", fs=SR, output="sos"), x)


def env(n, attaque=0.005, decl=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(attaque, 1e-4)) * np.exp(-t / decl)


def bruit(d):
    return RNG.standard_normal(int(d * SR)).astype(np.float32)


def freq(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def ecrire(nom, x):
    x = np.clip(x, -1, 1)
    with wave.open(str(ICI / "audio" / nom), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


# ------------------------------------------------------------------ instruments
def contrebasse(f, d=0.6):
    """Corde pincée par Karplus-Strong, timbre sombre."""
    n = int(d * SR)
    p = int(SR / f)
    buf = passe_bas(RNG.uniform(-1, 1, p), 1200).astype(np.float64)
    out = np.empty(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * 0.996
    out = passe_bas(out, 900) * env(n, 0.004, 0.45)
    return (out / (np.abs(out).max() + 1e-9)).astype(np.float32)


def piano(fs, d=1.2):
    """Accord de piano : partiels légèrement inharmoniques, attaque nette, extinction exponentielle."""
    n = int(d * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for f in fs:
        for k, a in ((1, 1.0), (2, 0.45), (3, 0.22), (4, 0.12), (5, 0.06)):
            fk = f * k * np.sqrt(1 + 0.0004 * k * k)
            out += a * np.sin(2 * np.pi * fk * t) * np.exp(-t * (1.6 + 0.9 * k))
    out *= np.minimum(1, t / 0.003)
    return (out / (np.abs(out).max() + 1e-9)).astype(np.float32)


def musette(f, d, vibrato=5.6):
    """Accordéon musette : trois anches désaccordées (battement), trémolo léger, filtrées."""
    n = int(d * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for desac in (-0.012, 0.0, 0.014):
        ph = 2 * np.pi * f * (1 + desac) * t + 0.02 * np.sin(2 * np.pi * vibrato * t)
        out += 2 * (ph / (2 * np.pi) % 1) - 1  # dent de scie
    out = passe_bas(out, 2600)
    a = np.minimum(1, t / 0.04) * np.minimum(1, (d - t) / 0.06)
    return (out * a / 3).astype(np.float32)


def balai(d=0.25, accent=1.0):
    n = int(d * SR)
    x = passe_bande(bruit(d), 2500, 9000) * env(n, 0.015, 0.09) * accent
    return x.astype(np.float32)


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


def coup_orchestre(d):
    """Accord de ré mineur : cuivres (dents de scie) + timbale + cymbale."""
    n = int(d * SR)
    tt = np.arange(n) / SR
    coup = np.zeros(n)
    for m in (38, 50, 53, 57, 62, 65, 69):
        for desac in (-0.004, 0.004):
            coup += 2 * ((freq(m) * (1 + desac) * tt) % 1) - 1
    coup = passe_bas(coup, 3200) * np.exp(-tt / 0.9) * np.minimum(1, tt / 0.01)
    timbale = np.sin(2 * np.pi * (55 * tt - 10 * tt * tt)) * np.exp(-tt / 0.6)
    cymb = passe_haut(bruit(d), 5000)[:n] * np.exp(-tt / 1.2)
    coup = coup / np.abs(coup).max() * 0.5 + timbale * 0.6 + cymb * 0.12
    return (coup * np.minimum(1, (d - tt) / 0.15)).astype(np.float32)


# ------------------------------------------------------------------ effets
def souffle(d=0.35, f0=600, f1=3500, gain=1.0):
    """Souffle (« whoosh ») : bruit passe-bande dont le centre glisse."""
    n = int(d * SR)
    x = bruit(d)
    out = np.zeros(n)
    blocs = 16
    for k in range(blocs):
        a, b = k * n // blocs, (k + 1) * n // blocs
        fc = f0 + (f1 - f0) * k / blocs
        out[a:b] = passe_bande(x, fc * 0.7, min(fc * 1.4, 20000))[a:b]
    e = np.sin(np.pi * np.arange(n) / n) ** 2
    return (out * e * gain).astype(np.float32)


def pop(f0=900, f1=300, d=0.09):
    n = int(d * SR)
    t = np.arange(n) / SR
    ph = 2 * np.pi * (f0 * t + (f1 - f0) * t * t / (2 * d))
    return (np.sin(ph) * env(n, 0.001, d / 3)).astype(np.float32)


def tic(f=3200, d=0.025):
    n = int(d * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) * np.exp(-t / 0.006) + 0.3 * bruit(d)[:n] * np.exp(-t / 0.003)).astype(np.float32)


def ding(f=1760, d=0.9):
    n = int(d * SR)
    t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t / (0.5 / k)) for k, a in ((1, 1), (2.76, 0.4), (5.4, 0.2)))
    return (x * np.minimum(1, t / 0.002)).astype(np.float32)


def impact(d=1.4):
    """Impact lourd : boum grave descendant, craquement, résonance métallique."""
    n = int(d * SR)
    t = np.arange(n) / SR
    boum = np.sin(2 * np.pi * (70 * t - 18 * t * t)) * np.exp(-t / 0.35)
    crac = passe_bas(bruit(d), 1800) * np.exp(-t / 0.08)
    metal = sum(np.sin(2 * np.pi * f * t) * np.exp(-t / 0.5) for f in (196, 311, 467, 701)) * 0.15
    x = boum * 1.0 + crac * 0.5 + metal
    return (x / np.abs(x).max()).astype(np.float32)


def grattement(d, f1=2000, f2=7000, rugosite=40):
    """Frottement (plume, feutre) : bruit filtré modulé en amplitude irrégulièrement."""
    n = int(d * SR)
    t = np.arange(n) / SR
    x = passe_bande(bruit(d), f1, f2)
    mod = 0.5 + 0.5 * np.abs(np.sin(2 * np.pi * rugosite * t + 3 * np.sin(2 * np.pi * 7 * t)))
    return (x * mod * np.minimum(1, t / 0.01) * np.minimum(1, (d - t) / 0.03)).astype(np.float32)


def pas_chaussure(d=0.18):
    n = int(d * SR)
    t = np.arange(n) / SR
    x = passe_bande(bruit(d), 150, 2500) * np.exp(-t / 0.03) + 0.4 * np.sin(2 * np.pi * 90 * t) * np.exp(-t / 0.04)
    clapot = passe_bande(bruit(d), 1500, 6000) * np.exp(-((t - 0.03) / 0.03) ** 2) * 0.35  # pavés mouillés
    return (x + clapot).astype(np.float32)


def pluie_continue(t0, t1, gain, sourd=False):
    d = t1 - t0
    g = bruit(d)
    gauche = passe_bande(g, 400, 9000 if not sourd else 2200)
    droite = passe_bande(np.roll(g, 2311) * 0.9 + 0.1 * bruit(d)[:len(g)], 400, 9000 if not sourd else 2200)
    # gouttes isolées
    for _ in range(int(d * 18)):
        i = RNG.integers(0, len(g) - 2000)
        k = tic(RNG.uniform(2500, 6000), 0.012) * RNG.uniform(0.3, 1)
        (gauche if RNG.uniform() < 0.5 else droite)[i:i + len(k)] += k * 1.5
    x = np.stack([gauche, droite], 1)
    n = len(x)
    fondu = np.minimum(1, np.minimum(np.arange(n) / (0.06 * SR), (n - np.arange(n)) / (0.06 * SR)))
    return (x * fondu[:, None] * gain).astype(np.float32)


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


# ------------------------------------------------------------------ mixage
def lire_voix():
    with wave.open(str(ICI / "audio" / "voix_off.wav")) as w:
        assert w.getframerate() == SR
        v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    out = np.zeros(N, np.float32)
    out[:min(N, len(v))] = v[:N]
    return out


def enveloppe_voix(v, attaque=0.012, relache=0.30):
    """Suiveur d'enveloppe : réagit vite quand la voix arrive, relâche lentement."""
    e = np.abs(passe_bande(v, 150, 4000))
    bloc = 240  # 5 ms
    m = e[:len(e) // bloc * bloc].reshape(-1, bloc).max(1)
    out = np.zeros_like(m)
    aa, rr = np.exp(-0.005 / attaque), np.exp(-0.005 / relache)
    s = 0.0
    for i, x in enumerate(m):
        s = aa * s + (1 - aa) * x if x > s else rr * s + (1 - rr) * x
        out[i] = s
    env_ = np.repeat(out, bloc)
    return np.pad(env_, (0, len(e) - len(env_)), mode="edge")


def loudnorm(entree, sortie, cible=-14.0, crete=-1.5, lra=11.0):
    """Normalisation de sonie EBU R128 en deux passes (mesure puis correction linéaire)."""
    filtre = f"loudnorm=I={cible}:TP={crete}:LRA={lra}"
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(entree), "-af", filtre + ":print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True)
    txt = r.stderr
    mesure = json.loads(txt[txt.rindex("{"):txt.rindex("}") + 1])
    filtre2 = (f"{filtre}:measured_I={mesure['input_i']}:measured_TP={mesure['input_tp']}"
               f":measured_LRA={mesure['input_lra']}:measured_thresh={mesure['input_thresh']}"
               f":offset={mesure['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(entree), "-af", filtre2, "-ar", str(SR),
                    str(sortie)], check=True)
    return mesure


def main():
    voix = lire_voix()
    mus = musique()
    sfx = effets()
    ecrire("musique.wav", mus)
    ecrire("effets.wav", sfx)

    # baisse de la musique sous la voix : jusqu'à -20 dB quand la voix parle ;
    # les effets sont eux aussi baissés de 6 dB sous la voix (les impacts restent nets, mais jamais devant le texte)
    e = enveloppe_voix(voix)
    k = np.clip(e / 0.06, 0, 1)
    gain_db = -20.0 * k
    gain_sfx = 10 ** (-6.0 * k / 20)
    gain_mus = 10 ** (gain_db / 20)
    # la musique réduite pendant P5 est déjà gérée ; on laisse le coup d'orchestre passer plein pot
    for a, b in ((EV["titre"], EV["titre"] + 1.6), (EV["fin"], DUREE)):
        gain_mus[int(a * SR):int(b * SR)] = np.maximum(gain_mus[int(a * SR):int(b * SR)], 0.7)
    # voix : léger traitement (passe-haut, présence), centrée
    v = passe_haut(voix, 80)
    v = v + 0.25 * passe_bande(v, 2500, 5000)
    mix = 1.5 * np.stack([v, v], 1) + 0.6 * mus * gain_mus[:, None] + 0.5 * sfx * gain_sfx[:, None]
    mix = np.tanh(mix * 1.1) / 1.1  # écrêtage doux de sécurité
    ecrire("mix_avant_norme.wav", mix.astype(np.float32))
    parle = e > 0.05
    db = lambda x: 20 * np.log10(np.sqrt((x[parle] ** 2).mean()) + 1e-9)
    print(f"Pendant les répliques : voix {db(1.5 * v):.1f} dB, musique {db(0.6 * mus[:, 0] * gain_mus):.1f} dB, "
          f"effets {db(0.5 * sfx[:, 0] * gain_sfx):.1f} dB")
    mesure = loudnorm(ICI / "audio" / "mix_avant_norme.wav", ICI / "audio" / "mix_final.wav")
    print("Avant normalisation :", {k: mesure[k] for k in ("input_i", "input_tp", "input_lra")})
    print(f"Baisse de la musique sous la voix : moyenne {gain_db[voix != 0].mean():.1f} dB pendant les répliques")


if __name__ == "__main__":
    main()
