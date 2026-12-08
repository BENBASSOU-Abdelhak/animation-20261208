"""Les sept plans de l'échantillon. Chaque fonction dessine UNE image au temps absolu t (secondes).

Signature commune : plan(c, t) -> force du halo (1.0 par défaut). `c` est un contexte cairo vierge 1920×1080.
Tous les instants viennent de montage.EV, eux-mêmes calés sur la voix off réelle.
"""
import math

import numpy as np

from dessin import (ENCRE, H, L, bandeau, camera, clamp, claque, courbe, degrade_lin, degrade_rad, degrade_v,
                    ease_in, ease_in_out, ellipse, etiquette, halo, largeur_texte, lumiere_cone, melange, pluie, poly,
                    remplir_tracer, ressort, rrect, source, sur_deux, texte, trait)
from montage import EV, PLANS
from personnages import GANT, PRUNE, PRUNE_OMBRE, ferrailleur_de_dos, lustig, poisson, tour_eiffel

DEBUT = {nom: a for nom, a, b in PLANS}
FIN = {nom: b for nom, a, b in PLANS}
OR = "#E3B341"
ROUGE = "#D8322F"


def lerp(a, b, k):
    return a + (b - a) * k


def secousse(t, t0, force=14.0, freq=17.0, amort=9.0):
    """Tremblement de caméra après un impact."""
    r = ressort(t, t0, freq, amort)
    return force * r, force * 0.6 * ressort(t, t0 + 0.013, freq * 1.3, amort)


# =================================================================== décors réutilisables
def ciel_nuit(c, haut="#0B0A24", bas="#3A2448", horizon=H):
    c.rectangle(0, 0, L, H)
    c.set_source(degrade_v(0, horizon, haut, bas))
    c.fill()


def etoiles(c, graine=3, n=90, ymax=520, t=0.0):
    rng = np.random.default_rng(graine)
    for i in range(n):
        x, y, r = rng.uniform(0, L), rng.uniform(0, ymax), rng.uniform(0.8, 2.2)
        a = 0.35 + 0.35 * math.sin(t * rng.uniform(1, 4) + i)
        c.arc(x, y, r, 0, 2 * math.pi)
        c.set_source_rgba(1, 0.95, 0.85, a)
        c.fill()


def lune(c, x, y, r):
    halo(c, x, y, r * 4.5, "#B9A6E8", 0.22)
    ellipse(c, x, y, r, r, degrade_rad(x - r * 0.3, y - r * 0.3, r * 1.4, [(0, "#FFF6DA"), (1, "#E5CF9A")]), ep=6)
    for dx, dy, rr in ((-0.3, 0.1, 0.18), (0.25, -0.25, 0.12), (0.2, 0.35, 0.1)):
        ellipse(c, x + dx * r, y + dy * r, rr * r, rr * r, "#D6BE88", contour=False)


def toits(c, base, graine, couleur, fenetres=True, t=0.0, allumage=0.0, echelle=1.0, decalage=0.0):
    """Rangée d'immeubles haussmanniens : toits en mansarde, cheminées, fenêtres chaudes qui s'allument."""
    rng = np.random.default_rng(graine)
    x = -80 + decalage
    while x < L + 80:
        w = rng.uniform(220, 360) * echelle
        h = rng.uniform(150, 300) * echelle
        y = base - h
        # mansarde (toit en zinc incliné)
        m = 60 * echelle
        poly(c, [(x, y), (x + 18 * echelle, y - m), (x + w - 18 * echelle, y - m), (x + w, y), (x + w, base + 400),
                 (x, base + 400)], couleur, ep=6)
        trait(c, [(x, y), (x + w, y)], ENCRE, 6)
        # cheminées
        for k in range(int(rng.integers(1, 4))):
            cx = x + rng.uniform(30, w - 50) * 1.0
            ch = rng.uniform(30, 60) * echelle
            rrect(c, cx, y - m - ch, 26 * echelle, ch + 6, 3, melange(couleur, "#000000", 0.25), ep=5)
            for p in range(int(rng.integers(1, 3))):
                ellipse(c, cx + 6 * echelle + p * 11 * echelle, y - m - ch - 3, 4 * echelle, 6 * echelle,
                        "#8A4A3A", ep=3)
        if fenetres:
            # lucarnes dans la mansarde
            for k in range(int(w // (70 * echelle))):
                lx = x + 30 * echelle + k * 70 * echelle
                seuil = rng.uniform(0, 1)
                allume = seuil < 0.55 and allumage >= seuil
                col = "#FFC867" if allume else melange(couleur, "#000000", 0.35)
                rrect(c, lx, y - m * 0.75, 26 * echelle, 34 * echelle, 10 * echelle, col, ep=4)
                if allume:
                    halo(c, lx + 13 * echelle, y - m * 0.55, 40 * echelle, "#FFB54A", 0.25)
            # fenêtres de façade
            for rang in range(3):
                for k in range(int(w // (64 * echelle))):
                    fx = x + 24 * echelle + k * 64 * echelle
                    fy = y + 30 * echelle + rang * 80 * echelle
                    if fy > base + 300:
                        continue
                    seuil = rng.uniform(0, 1)
                    allume = seuil < 0.42 and allumage >= seuil
                    col = "#FFB851" if allume else melange(couleur, "#000000", 0.3)
                    rrect(c, fx, fy, 30 * echelle, 50 * echelle, 4, col, ep=4)
                    if allume:
                        halo(c, fx + 15 * echelle, fy + 25 * echelle, 60 * echelle, "#FF9F3A", 0.18)
        x += w + rng.uniform(-6, 6)


def boiseries(c, couleur="#1F3A31", sombre="#13251F"):
    """Mur du salon : panneaux de boiserie vert sombre avec moulures dorées."""
    c.rectangle(0, 0, L, H)
    c.set_source(degrade_v(0, H, sombre, couleur))
    c.fill()
    for i in range(7):
        x = 40 + i * 290
        rrect(c, x, 150, 230, 430, 8, melange(couleur, "#000000", 0.15), ep=5)
        rrect(c, x + 20, 170, 190, 390, 6, None, ep=3)
        trait(c, [(x + 22, 172), (x + 208, 172)], OR, 2.5, alpha=0.5)
        rrect(c, x, 640, 230, 260, 8, melange(couleur, "#000000", 0.25), ep=5)
    trait(c, [(0, 612), (L, 612)], "#7A5A2A", 14)
    trait(c, [(0, 612), (L, 612)], ENCRE, 3)


def lustre(c, x, y, t):
    oscille = 0.02 * math.sin(t * 1.3)
    c.save()
    c.translate(x, 0)
    c.rotate(oscille)
    trait(c, [(0, 0), (0, y - 40)], ENCRE, 5)
    halo(c, 0, y, 330, "#FFC870", 0.28)
    for k in range(-3, 4):
        bx = k * 52
        courbe(c, (0, y), (bx * 0.5, y + 40), (bx, y + 40), (bx, y + 10), OR, 7)
        rrect(c, bx - 6, y - 26, 12, 34, 3, "#F4EAD2", ep=3)
        halo(c, bx, y - 34, 34, "#FFE2A0", 0.9)
        ellipse(c, bx, y - 34, 5, 9, "#FFF4D0", contour=False)
    ellipse(c, 0, y + 30, 24, 30, OR, ep=5)
    for k in range(-2, 3):
        ellipse(c, k * 40, y + 62 + abs(k) * -6, 6, 12, "#CFE6FF", ep=3)
    c.restore()


def pancarte(c, x, y, angle, s=1.0, txt="À VENDRE"):
    """Pancarte suspendue à deux cordes (pivot en x, y)."""
    c.save()
    c.translate(x, y)
    c.rotate(angle)
    c.scale(s, s)
    trait(c, [(0, 0), (-70, 60)], "#D8C49A", 3)
    trait(c, [(0, 0), (70, 60)], "#D8C49A", 3)
    ellipse(c, 0, 0, 6, 6, OR, ep=3)
    rrect(c, -110, 58, 220, 78, 8, "#F2E6C9", ep=6)
    rrect(c, -100, 66, 200, 62, 5, None, ep=3)
    texte(c, txt, 0, 112, 46, couleur=ROUGE, espacement=1)
    c.restore()


# =================================================================== P1 — Paris la nuit
def p1_paris_nuit(c, t):
    tl = t - DEBUT["P1_paris_nuit"]
    d = FIN["P1_paris_nuit"] - DEBUT["P1_paris_nuit"]
    c.save()
    camera(c, zoom=1.0 + 0.05 * ease_in_out(tl / d), cy=H * 0.55)
    ciel_nuit(c, "#090822", "#4A2950", horizon=900)
    etoiles(c, t=t)
    lune(c, 330, 210, 62)
    # nuages longs devant la lune
    for i, (yy, vx) in enumerate(((250, 22), (330, 14))):
        x0 = -300 + vx * t + i * 500
        c.save()
        c.translate(x0, yy)
        ellipse(c, 0, 0, 420, 26, (0.18, 0.14, 0.3, 0.75), contour=False)
        ellipse(c, 900, 30, 380, 22, (0.18, 0.14, 0.3, 0.6), contour=False)
        c.restore()
    # la tour, éclairée chaud, qui « s'allume » d'un coup sec
    allumage = claque(t, 0.10, 0.2)
    halo(c, 1230, 520, 520, "#FF9C45", 0.20 * clamp(allumage))
    tour_eiffel(c, 1230, 890, 760, lumieres=allumage > 0.5, t=t, alpha_treillis=0.35 + 0.3 * clamp(allumage))
    # deux plans de toits en parallaxe
    toits(c, 860, 11, "#2B2140", fenetres=True, allumage=clamp(tl / 1.2), echelle=0.75, decalage=-14 * tl)
    toits(c, 960, 23, "#1A1428", fenetres=True, allumage=clamp(tl / 0.9 + 0.2), echelle=1.05, decalage=-30 * tl)
    pluie(c, t, 1, n=220, alpha=0.28)
    c.restore()
    etiquette(c, t, EV["etiquette_paris"], "PARIS · MAI 1925")
    return 1.0


# =================================================================== P2 — Salon du Crillon
FENETRE = (1360, 110, 470, 640)


def p2_salon(c, t):
    tl = t - DEBUT["P2_salon_crillon"]
    d = FIN["P2_salon_crillon"] - DEBUT["P2_salon_crillon"]
    c.save()
    camera(c, zoom=1.04 + 0.04 * ease_in_out(tl / d), cx=L * 0.52, cy=H * 0.52)
    boiseries(c)
    # haute fenêtre : la nuit et la tour au loin
    fx, fy, fw, fh = FENETRE
    c.save()
    rrect(c, fx, fy, fw, fh, 30, None, contour=False)
    c.rectangle(fx, fy, fw, fh)
    c.clip()
    c.rectangle(fx, fy, fw, fh)
    c.set_source(degrade_v(fy, fy + fh, "#0C0B2A", "#4B2A52"))
    c.fill()
    etoiles(c, graine=9, n=30, ymax=fy + 300, t=t)
    halo(c, fx + fw / 2, fy + 380, 260, "#FF9C45", 0.22)
    tour_eiffel(c, fx + fw / 2, fy + fh + 6, 520, t=t, ep=5)
    toits(c, fy + fh - 40, 5, "#1A1428", fenetres=True, allumage=1.0, echelle=0.45)
    pluie(c, t, 4, n=70, alpha=0.3, zone=(fx, fy, fx + fw, fy + fh))
    # pancarte « À VENDRE » qui tombe sur la tour et se balance
    tp = EV["pancarte_tombe"]
    if t >= tp:
        chute = clamp((t - tp) / 0.12)
        py = lerp(fy - 120, fy + 250, ease_in(chute))
        ang = 0.5 * ressort(t, tp + 0.12, 1.6, 2.2)
        pancarte(c, fx + fw / 2, py, ang, s=0.62)
    c.restore()
    rrect(c, fx, fy, fw, fh, 6, None, ep=12)
    trait(c, [(fx + fw / 2, fy), (fx + fw / 2, fy + fh)], "#2D2620", 10)
    trait(c, [(fx, fy + fh * 0.42), (fx + fw, fy + fh * 0.42)], "#2D2620", 10)
    rrect(c, fx - 30, fy + fh - 6, fw + 60, 34, 6, "#4A3A2A", ep=6)
    # rideaux lie-de-vin
    for cote in (-1, 1):
        bx = fx - 40 if cote < 0 else fx + fw + 40
        poly(c, [(bx, 60), (bx + 70 * cote, 60), (bx + 40 * cote, 980),
                 (bx - 30 * cote, 980)], degrade_lin(bx - 70, 0, bx + 70, 0, [(0, "#4A1020"), (1, "#7A2234")]), ep=6)
    lustre(c, 700, 160, t)
    # parquet
    c.rectangle(0, 900, L, 200)
    c.set_source(degrade_v(900, H, "#3B2518", "#1E120B"))
    c.fill()
    for i in range(12):
        trait(c, [(i * 180 - 200, 1080), (i * 180 + 40, 900)], "#2A190F", 3)
    trait(c, [(0, 900), (L, 900)], ENCRE, 6)
    # ombres portées au sol
    ellipse(c, 620, 1000, 190, 26, (0, 0, 0, 0.45), contour=False)
    ellipse(c, 1150, 1000, 200, 26, (0, 0, 0, 0.45), contour=False)

    # Poisson, à droite, regarde Lustig ; sursaute quand la pancarte tombe
    sursaut = claque(t, EV["pancarte_tombe"] + 0.1, 0.15)
    ts = sur_deux(t)
    poisson(c, 1150, 1000, 0.95, regard=-0.6 + 1.2 * clamp(sursaut), sourcils=0.8 * clamp(sursaut),
            bouche=0.6 * clamp(sursaut), rebond=10 * ressort(ts, EV["pancarte_tombe"] + 0.1, 3, 5),
            main_d=(150, -170), main_g=(-150, -170))

    # Lustig : geste sec vers la fenêtre
    kp = claque(sur_deux(t), EV["lustig_pointe"], 0.14, 2.6)
    repos, vise = (98, -250), (330, -560)
    main = (lerp(repos[0], vise[0], kp), lerp(repos[1], vise[1], kp))
    respir = 4 * math.sin(ts * 2.2)
    lustig(c, 620, 1000 + respir * 0.2, 1.08, main_d=main, doigt_d=kp > 0.3, regard=0.6 * clamp(kp),
           tete=-0.05 * clamp(kp), sourire=0.4 + 0.5 * clamp(kp), incl=0.03 * clamp(kp),
           main_g=(-60, -300))

    # ferrailleurs de dos, au premier plan, en contre-jour
    ferrailleur_de_dos(c, 220, 1120, 1.35, teinte="#1A1522")
    ferrailleur_de_dos(c, 1680, 1140, 1.5, teinte="#16121D", casquette="#2A2230")
    c.restore()
    etiquette(c, t, EV["etiquette_crillon"], "HÔTEL DE CRILLON", y=H - 90)
    return 1.0


# =================================================================== P3 — Balance
PIVOT = (960, 440)
BRAS = 500


def plateau(c, x, y, r=170):
    """Plateau de balance suspendu par trois chaînes (point d'attache en x, y ; plateau 300 px plus bas)."""
    for dx in (-r * 0.85, 0, r * 0.85):
        trait(c, [(x, y), (x + dx, y + 300)], "#B89A5A", 4)
    c.move_to(x - r, y + 300)
    c.curve_to(x - r * 0.7, y + 350, x + r * 0.7, y + 350, x + r, y + 300)
    c.close_path()
    remplir_tracer(c, degrade_lin(x - r, 0, x + r, 0, [(0, "#8A6A2A"), (0.5, "#E8C770"), (1, "#8A6A2A")]))
    ellipse(c, x, y, 9, 9, OR, ep=4)


def p3_balance(c, t):
    t_imp = EV["vraie_tour_tombe"] + 0.16
    sx, sy = secousse(t, t_imp, 22)
    c.save()
    c.translate(sx, sy)
    # fond : noir bleuté et projecteur zénithal
    c.rectangle(-50, -50, L + 100, H + 100)
    c.set_source(degrade_rad(960, 380, 1100, [(0, "#2A2240"), (1, "#07060C")]))
    c.fill()
    lumiere_cone(c, 960, -40, 280, 1640, 1080, "#FFE3A8", 0.20)
    ellipse(c, 960, 1010, 620, 60, (1, 0.9, 0.6, 0.10), contour=False)
    # angle du fléau : léger penchant vers la maquette, puis bascule après l'impact
    if t < t_imp:
        a = -0.06 * clamp(claque(t, EV["maquette_apparait"], 0.2))
    else:
        a = 0.22 - 0.30 * ressort(t, t_imp, 2.2, 4.5) * 0.6
    px, py = PIVOT
    ga = (px - BRAS * math.cos(a), py - BRAS * math.sin(a))
    dr = (px + BRAS * math.cos(a), py + BRAS * math.sin(a))
    # socle et colonne
    poly(c, [(800, 1010), (1120, 1010), (1040, 950), (880, 950)], "#6B4E22", ep=7)
    rrect(c, 935, py, 50, 560, 12, degrade_lin(935, 0, 985, 0, [(0, "#8A6A2A"), (0.5, "#F0CF7A"), (1, "#7A5A20")]))
    # plateaux (dessinés avant le fléau pour que les chaînes partent dessous)
    plateau(c, *ga)
    plateau(c, *dr)
    # fléau
    c.save()
    c.translate(px, py)
    c.rotate(a)
    poly(c, [(-BRAS - 10, -8), (0, -26), (BRAS + 10, -8), (BRAS + 10, 8), (0, 18), (-BRAS - 10, 8)],
         degrade_lin(0, -26, 0, 18, [(0, "#F5DB8F"), (1, "#8A6A2A")]))
    c.restore()
    ellipse(c, px, py, 30, 30, OR, ep=6)
    poly(c, [(px - 10, py - 30), (px, py - 120), (px + 10, py - 30)], OR, ep=5)  # aiguille

    # maquette sur le plateau gauche (apparaît d'un claquement), barrée d'une croix rouge
    km = claque(t, EV["maquette_apparait"], 0.18, 2.8)
    if km > 0:
        bx, by = ga[0], ga[1] + 300
        c.save()
        c.translate(bx, by)
        c.scale(clamp(km, 0, 1.4), clamp(km, 0, 1.4))
        tour_eiffel(c, 0, 0, 190, ep=5, lumieres=False, alpha_treillis=0.5)
        c.restore()
        kb = clamp((t - EV["maquette_barree"]) / 0.14)
        if kb > 0:
            k1, k2 = clamp(kb * 2), clamp(kb * 2 - 1)
            trait(c, [(bx - 110, by - 210), (bx - 110 + 220 * k1, by - 210 + 230 * k1)], ROUGE, 22)
            if k2 > 0:
                trait(c, [(bx + 110, by - 210), (bx + 110 - 220 * k2, by - 210 + 230 * k2)], ROUGE, 22)

    # la vraie tour tombe du ciel sur le plateau droit
    tv = EV["vraie_tour_tombe"]
    if t >= tv:
        bx, by = dr[0], dr[1] + 300
        chute = ease_in((t - tv) / 0.16)
        y = lerp(-80, by, chute)
        ecrase = 1 - 0.12 * max(0, ressort(t, t_imp, 4, 7))
        c.save()
        c.translate(bx, y)
        c.scale(1 / ecrase, ecrase)
        halo(c, 0, -300, 420, "#FF9C45", 0.25)
        tour_eiffel(c, 0, 0, 640, t=t)
        c.restore()
        if t >= t_imp:
            # poussière et éclats
            u = t - t_imp
            rng = np.random.default_rng(7)
            for i in range(26):
                ang = rng.uniform(math.pi * 1.05, math.pi * 1.95)
                v = rng.uniform(250, 700)
                r = rng.uniform(14, 40) * (1 - clamp(u / 0.9))
                if r > 1:
                    ex = bx + math.cos(ang) * v * u * 1.4
                    ey = by + math.sin(ang) * v * u * 0.5 + 300 * u * u
                    ellipse(c, ex, ey, r, r * 0.8, (0.85, 0.75, 0.6, 0.55 * (1 - clamp(u / 0.9))), contour=False)
            # trait d'impact : flash
            if u < 0.07:
                c.rectangle(-50, -50, L + 100, H + 100)
                c.set_source_rgba(1, 0.95, 0.85, 0.55 * (1 - u / 0.07))
                c.fill()
    c.restore()

    # compteur doré « 7 300 TONNES »
    k = claque(t, EV["compteur_debut"], 0.18)
    if k > 0:
        p = ease_in_out((t - EV["compteur_debut"]) / (EV["compteur_fin"] - EV["compteur_debut"]))
        n = int(round(7300 * p / 10) * 10) if p < 1 else 7300
        s = f"{n:,}".replace(",", " ")
        c.save()
        c.translate(960, 150)
        c.scale(0.8 * clamp(k, 0, 1.3), 0.8 * clamp(k, 0, 1.3))
        c.rotate(-0.03)
        texte(c, s, 0, 0, 170, couleur=OR, contour=ENCRE, ep=16)
        texte(c, "TONNES", 0, 92, 74, couleur="#F4EEDC", contour=ENCRE, ep=10, espacement=4)
        c.restore()
        if p >= 1:  # petit éclat quand le compteur s'arrête
            e = clamp((t - EV["compteur_fin"]) / 0.3)
            if e < 1:
                for j in range(10):
                    an = j * math.pi / 5
                    r0, r1 = 180 + 120 * e, 220 + 160 * e
                    trait(c, [(960 + r0 * math.cos(an), 140 + r0 * math.sin(an) * 0.6),
                              (960 + r1 * math.cos(an), 140 + r1 * math.sin(an) * 0.6)], OR, 6 * (1 - e))
    return 1.15


# =================================================================== P4a — Poisson en plan rapproché
def p4a_poisson(c, t):
    tl = t - DEBUT["P4a_poisson"]
    ts = sur_deux(t)
    c.save()
    camera(c, zoom=1.0 + 0.03 * tl, cy=H * 0.45)
    c.rectangle(0, 0, L, H)
    c.set_source(degrade_rad(1300, 300, 1300, [(0, "#3C5A48"), (1, "#0E1A15")]))
    c.fill()
    # bokeh du lustre
    rng = np.random.default_rng(12)
    for i in range(14):
        bx, by, r = rng.uniform(1000, 1900), rng.uniform(80, 520), rng.uniform(30, 80)
        halo(c, bx, by, r, "#FFC870", 0.25 + 0.1 * math.sin(t * 2 + i))
    # sourcils qui sautent sur « ferrailleur », bouche bée sur « André Poisson »
    k1 = claque(ts, DEBUT["P4a_poisson"] + 0.35, 0.14, 2.8)
    k2 = claque(ts, EV["bandeau_poisson"], 0.14, 2.8)
    poisson(c, 960, 1320, 2.15, sourcils=0.9 * clamp(k1) - 0.3 * clamp(k2), regard=0.5 * math.sin(ts * 1.5),
            bouche=0.2 + 0.5 * clamp(k2), tete=0.04 * math.sin(ts * 2.0),
            rebond=18 * ressort(ts, DEBUT["P4a_poisson"] + 0.35, 3, 6), main_d=(220, -150), main_g=(-220, -150))
    c.restore()
    bandeau(c, t, EV["bandeau_poisson"], "ANDRÉ POISSON", "FERRAILLEUR", accent="#E0773A")
    return 1.0


# =================================================================== P4b — La signature (vue de dessus)
def p4b_signature(c, t):
    ts = t
    st = EV["tampon_vendu"]
    sx, sy = secousse(t, st, 16, 20, 11)
    c.save()
    c.translate(sx, sy)
    # bureau en acajou
    c.rectangle(-40, -40, L + 80, H + 80)
    c.set_source(degrade_rad(960, 540, 1200, [(0, "#5A2E1C"), (1, "#1E0E08")]))
    c.fill()
    rng = np.random.default_rng(2)
    for i in range(30):
        y = rng.uniform(-40, H + 40)
        courbe(c, (-40, y), (600, y + rng.uniform(-30, 30)), (1300, y + rng.uniform(-30, 30)), (L + 40, y),
               "#3A1C10", rng.uniform(2, 5))
    halo(c, 900, 480, 700, "#FFC870", 0.10)
    # la feuille
    c.save()
    c.translate(900, 520)
    c.rotate(-0.06)
    rrect(c, -340, -430, 680, 880, 6, (0, 0, 0, 0.35), contour=False)
    rrect(c, -350, -440, 680, 880, 6, "#D9CBAA", ep=6)
    texte(c, "ACTE DE CESSION", 0, -340, 64, police="Bangers", couleur="#2A1E18", espacement=3)
    trait(c, [(-250, -310), (250, -310)], "#2A1E18", 3)
    lignes = ["Objet : la tour Eiffel,", "Champ-de-Mars, Paris.", "7 300 tonnes de fer,", "à démolir et à revendre."]
    for i, s in enumerate(lignes):
        texte(c, s, -280, -230 + i * 62, 46, police="Caveat", couleur="#3A2C24", ancre="gauche")
    for i in range(3):
        trait(c, [(-280, 40 + i * 44), (280, 40 + i * 44)], "#B8A88A", 3)
    texte(c, "Signature de l'acquéreur :", -280, 230, 38, police="Caveat", couleur="#5A4A3A", ancre="gauche")
    # signature « A. Poisson » qui s'écrit
    a, b = EV["signature_debut"], EV["signature_fin"]
    k = clamp((t - a) / (b - a))
    sig = "A. Poisson"
    lw = largeur_texte(c, sig, 96, police="Caveat", gras=True)
    x0, y0 = -150, 330
    if k > 0:
        c.save()
        c.rectangle(x0 - 10, y0 - 100, lw * k + 10, 150)
        c.clip()
        texte(c, sig, x0, y0, 96, police="Caveat", couleur="#1B2A6A", ancre="gauche", gras=True)
        c.restore()
    trait(c, [(x0 - 20, y0 + 20), (x0 + lw + 30, y0 + 12)], "#1B2A6A", 3, alpha=clamp(k * 3 - 2))
    # plume qui suit l'écriture
    if 0 < k < 1 or (t < a and t > a - 0.3):
        px = x0 + lw * k
        py = y0 - 20 + 14 * math.sin(k * 40)
        c.save()
        c.translate(px, py)
        c.rotate(-0.7)
        poly(c, [(0, 0), (16, -30), (30, -300), (-4, -300), (-10, -30)], "#2A1530", ep=5)
        poly(c, [(0, 0), (12, -40), (-8, -40)], OR, ep=4)
        c.restore()
    c.restore()  # fin feuille

    # la main gantée de Lustig entre par la gauche, les billets glissent vers elle
    kb = claque(t, EV["billets"], 0.18, 2.0)
    km = claque(t, EV["signature_debut"] - 0.4, 0.3, 1.2)
    mx = lerp(-260, 250, clamp(km))
    trait(c, [(-200, 180), (mx - 30, 200)], ENCRE, 92)
    trait(c, [(-200, 180), (mx - 30, 200)], PRUNE, 78)
    ellipse(c, mx + 20, 205, 62, 48, GANT, ep=6)
    for j in range(4):
        ellipse(c, mx + 80, 170 + j * 24, 22, 11, GANT, ep=5)
    if kb > 0:
        for j in range(4):
            bx = lerp(1700, mx + 150 - j * 8, clamp(kb)) + j * 18
            by = lerp(900, 230 + j * 10, clamp(kb))
            c.save()
            c.translate(bx, by)
            c.rotate(-0.25 + j * 0.06)
            rrect(c, -150, -70, 300, 140, 8, "#9FC39A", ep=5)
            rrect(c, -132, -54, 264, 108, 6, None, ep=3)
            ellipse(c, 0, 0, 40, 40, "#C9E0C2", ep=4)
            texte(c, "1000", 0, 16, 40, couleur="#3D5A3A")
            texte(c, "F", -100, -18, 34, couleur="#3D5A3A")
            c.restore()

    # tampon VENDU
    kt = claque(t, st, 0.09, 1.6)
    if kt > 0:
        e = 1.8 - 0.8 * clamp(kt, 0, 1.2)
        c.save()
        c.translate(1060, 640)
        c.rotate(-0.22)
        c.scale(e, e)
        a_t = clamp(kt * 1.4)
        c.rectangle(-230, -90, 460, 180)
        c.set_line_width(16)
        c.set_source_rgba(0.85, 0.2, 0.18, 0.9 * a_t)
        c.stroke()
        texte(c, "VENDU", 0, 52, 150, couleur=ROUGE, espacement=10, alpha=0.92 * a_t)
        c.restore()
    c.restore()
    return 0.35


# =================================================================== P5 — Carton manuscrit
CARTON = [("Un", 0), ("seul", 1), ("problème :", 2), ("la", 3), ("tour", 4), ("n'était", 5), ("pas", 7),
          ("à", 8), ("vendre.", 9)]


def p5_carton(c, t):
    c.rectangle(0, 0, L, H)
    c.set_source_rgb(0.035, 0.03, 0.05)
    c.fill()
    temps = EV["carton_mots"]
    ligne1, ligne2 = CARTON[:3], CARTON[3:]
    taille = 118
    esp = largeur_texte(c, " ", taille, police="Caveat", gras=True)
    pos_soul = None
    for ligne, y in ((ligne1, 430), (ligne2, 620)):
        total = sum(largeur_texte(c, m, taille, police="Caveat", gras=True) for m, _ in ligne) + esp * (len(ligne) - 1)
        x = (L - total) / 2
        for mot_txt, i in ligne:
            w = largeur_texte(c, mot_txt, taille, police="Caveat", gras=True)
            t0 = temps[i][0] - 0.04
            k = claque(t, t0, 0.12, 2.5)
            if k > 0:
                c.save()
                c.translate(x + w / 2, y - 30)
                c.scale(clamp(k, 0, 1.3), clamp(k, 0, 1.3))
                rouge = mot_txt in ("pas", "à", "vendre.")
                texte(c, mot_txt, 0, 30, taille, police="Caveat", gras=True,
                      couleur="#F1E6CF" if not rouge else "#FFDCD2", alpha=clamp(k * 2))
                c.restore()
            if mot_txt == "pas":
                pos_soul = [x, y]
            if mot_txt == "vendre.":
                pos_soul.append(x + w - 14)
            x += w + esp
    # soulignement rouge tracé à la main sous « pas à vendre »
    ks = clamp((t - EV["soulignement"]) / 0.22)
    if ks > 0 and pos_soul:
        x0, y0, x1 = pos_soul
        n = 24
        pts = [(lerp(x0 - 10, x1 + 10, i / n), y0 + 34 + 6 * math.sin(i * 0.9)) for i in range(int(n * ks) + 1)]
        if len(pts) > 1:
            trait(c, pts, ROUGE, 11)
    return 0.8


# =================================================================== P6 — La rue, Lustig et le titre
def paves(c, y0):
    c.rectangle(0, y0, L, H - y0)
    c.set_source(degrade_v(y0, H, "#1C1A2A", "#0B0A12"))
    c.fill()
    rng = np.random.default_rng(31)
    rang = 0
    y = y0 + 8
    while y < H + 40:
        hpav = 12 + rang * 6
        w = 40 + rang * 18
        x = -rng.uniform(0, w)
        while x < L:
            ellipse(c, x + w / 2, y + hpav / 2, w / 2 - 3, hpav / 2 - 1, "#262338", ep=2.5)
            x += w
        y += hpav + 3
        rang += 1


def reverbere(c, x, ybas, h=620):
    rrect(c, x - 22, ybas - 40, 44, 40, 6, "#1A1622", ep=6)
    rrect(c, x - 10, ybas - h, 20, h - 30, 6, "#221D2C", ep=6)
    trait(c, [(x, ybas - h), (x + 40, ybas - h - 30), (x + 90, ybas - h - 10)], ENCRE, 10)
    trait(c, [(x, ybas - h), (x + 40, ybas - h - 30), (x + 90, ybas - h - 10)], "#221D2C", 5)
    lx, ly = x + 90, ybas - h + 30
    poly(c, [(lx - 34, ly - 40), (lx + 34, ly - 40), (lx + 22, ly + 20), (lx - 22, ly + 20)], "#FFD27A", ep=6)
    poly(c, [(lx - 46, ly - 40), (lx, ly - 76), (lx + 46, ly - 40)], "#221D2C", ep=6)
    return lx, ly


def p6_rue(c, t):
    tl = t - DEBUT["P6_rue_titre"]
    ts = sur_deux(t)
    c.save()
    camera(c, zoom=1.02 + 0.03 * ease_in_out(tl / 4), cx=L * 0.48, cy=H * 0.55)
    ciel_nuit(c, "#0A0A20", "#2E2242", horizon=780)
    # la tour, dans la brume, au loin
    halo(c, 1450, 430, 380, "#FF9C45", 0.16)
    tour_eiffel(c, 1450, 780, 560, t=t, corps="#3A2A33", ep=5, alpha_treillis=0.35)
    c.rectangle(0, 520, L, 300)
    c.set_source(degrade_lin(0, 520, 0, 820, [(0, (0.23, 0.2, 0.33, 0.0)), (1, (0.23, 0.2, 0.33, 0.85))]))
    c.fill()
    # façades latérales
    poly(c, [(-20, -20), (330, 80), (330, 820), (-20, 900)], "#17131F", ep=7)
    for r in range(4):
        rrect(c, 60, 130 + r * 170, 70, 110, 6, "#FFB851" if r in (1, 3) else "#241E2E", ep=5)
        rrect(c, 200, 160 + r * 165, 60, 100, 6, "#241E2E" if r != 2 else "#FFB851", ep=5)
    paves(c, 800)
    # reflets mouillés de la tour et du réverbère
    for i in range(14):
        y = 820 + i * 18
        c.rectangle(1450 - 60 + 8 * math.sin(t * 4 + i), y, 120 - i * 4, 5)
        c.set_source_rgba(1, 0.65, 0.3, 0.18 - i * 0.01)
        c.fill()
    lx, ly = reverbere(c, 560, 900)
    lumiere_cone(c, lx, ly + 10, lx - 340, lx + 340, 960, "#FFD58A", 0.26)
    halo(c, lx, ly, 160, "#FFD27A", 0.6)
    ellipse(c, lx, 930, 360, 40, (1, 0.83, 0.5, 0.14), contour=False)
    # pluie dans le cône (plus visible) et partout ailleurs (discrète)
    pluie(c, t, 6, n=160, alpha=0.18)
    c.save()
    c.move_to(lx - 12, ly)
    c.line_to(lx + 12, ly)
    c.line_to(lx + 340, 960)
    c.line_to(lx - 340, 960)
    c.close_path()
    c.clip()
    pluie(c, t, 8, n=200, couleur="#FFE6B0", alpha=0.6)
    c.restore()

    # Lustig entre en marchant (sur deux), s'arrête net, puis salue et fait un clin d'œil
    ta, tsx = EV["lustig_arrive"], EV["lustig_stop"]
    xs = 760
    if ts < tsx:
        x = lerp(-260, xs, clamp((ts - ta) / (tsx - ta)))
        marche = (ts - ta) * 11
        incl = 0.04
    else:
        x = xs
        marche = None
        incl = -0.07 * ressort(ts, tsx, 2.5, 5)
    kc = claque(ts, EV["chapeau"], 0.14, 2.2)
    retombe = claque(ts, EV["chapeau"] + 0.7, 0.18)
    chap = clamp(kc, 0, 1.3) * (1 - clamp(retombe))
    clin = 1.0 if EV["clin_oeil"] <= ts < EV["clin_oeil"] + 0.33 else 0.0
    main_chap = (lerp(98, 40, clamp(kc)) * (1 - clamp(retombe)) + 98 * clamp(retombe),
                 lerp(-250, -680 - 50 * chap, clamp(kc)) * (1 - clamp(retombe)) - 250 * clamp(retombe))
    ellipse(c, x, 932, 170, 22, (0, 0, 0, 0.5), contour=False)
    lustig(c, x, 930 + (6 * abs(math.sin(marche)) if marche is not None else 0), 0.86, marche=marche, incl=incl,
           chapeau=chap, main_d=main_chap if kc > 0 else (98, -250), clin=clin, regard=0.5 if x >= xs else 0.2,
           sourire=0.9 if ts >= EV["chapeau"] else 0.5, sourcil=0.8 * clin, main_g=(-90, -255))
    # scintillement du clin d'œil
    if clin:
        u = (ts - EV["clin_oeil"]) / 0.33
        sx_, sy_ = x + 0.86 * 60, 930 - 0.86 * 560
        r = 50 * math.sin(math.pi * u)
        for an in (0, math.pi / 2):
            poly(c, [(sx_ + r * math.cos(an), sy_ + r * math.sin(an)), (sx_ + 8 * math.cos(an + math.pi / 2),
                                                                         sy_ + 8 * math.sin(an + math.pi / 2)),
                     (sx_ - r * math.cos(an), sy_ - r * math.sin(an)), (sx_ - 8 * math.cos(an + math.pi / 2),
                                                                        sy_ - 8 * math.sin(an + math.pi / 2))],
                 "#FFF2B8", ep=3)
        halo(c, sx_, sy_, 60, "#FFE9A0", 0.8 * math.sin(math.pi * u))
    c.restore()

    bandeau(c, t, EV["bandeau_lustig"], "VICTOR LUSTIG", "ESCROC", y=H - 150, accent="#B06BC0")
    # titre
    kt = claque(t, EV["titre"], 0.18, 2.4)
    if kt > 0:
        c.save()
        c.rectangle(0, 0, L, H)
        c.set_source_rgba(0.03, 0.02, 0.06, 0.35 * clamp(kt))
        c.fill()
        c.translate(1390, 330)
        c.rotate(-0.04)
        c.scale(clamp(kt, 0, 1.3), clamp(kt, 0, 1.3))
        texte(c, "L'HOMME QUI A VENDU", 0, -40, 84, couleur="#F4EEDC", contour=ENCRE, ep=12, espacement=3)
        texte(c, "LA TOUR EIFFEL", 0, 110, 150, couleur=OR, contour=ENCRE, ep=16, espacement=4)
        c.restore()
    # court fondu au noir final
    f = clamp((t - (FIN["P6_rue_titre"] - 0.4)) / 0.4)
    if f > 0:
        c.rectangle(0, 0, L, H)
        c.set_source_rgba(0, 0, 0, f)
        c.fill()
    return 1.0


FONCTIONS = {
    "P1_paris_nuit": p1_paris_nuit,
    "P2_salon_crillon": p2_salon,
    "P3_balance": p3_balance,
    "P4a_poisson": p4a_poisson,
    "P4b_signature": p4b_signature,
    "P5_carton": p5_carton,
    "P6_rue_titre": p6_rue,
}
