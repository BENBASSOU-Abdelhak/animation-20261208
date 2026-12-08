"""Première partie de la vidéo (0 → 22 s) : l'accroche et le titre. Chaque fonction reçoit le temps absolu t (s) et rend une Scene.

Mise en scène reprise du style étudié : décors frontaux très meublés, accessoires qui portent du texte,
personnages de taille moyenne, pénombre percée par des lampes, poussée de caméra lente et continue,
poses qui changent d'un coup, clignements, cartouches tapés lettre par lettre.
"""
import math

import cairo
import numpy as np

from dessin import (ENCRE, EP, H, L, cartouche_tape, clamp, claque, courbe, ease_in_out, ellipse, largeur_texte,
                    oeil_clignant, pluie, poly, remplir_tracer, ressort, rrect, source, texte, trait)
from montage import EV, PLANS, R
from studio import (Scene, boite, calendrier, carafe, ecrit, fenetre_nuit, fumee, horloge, lampe_banquier, perso,
                    suspension, telephone, tour, verre)

DEBUT = {nom: a for nom, a, b in PLANS}
FIN = {nom: b for nom, a, b in PLANS}
CHAUD = (1.0, 0.86, 0.62)
PRUNE, ROUILLE, OR, CREME = "#5B3A6B", "#B5622E", "#E3B341", "#F4EEDC"


def poussee(sc, nom, t, z0, z1, cx=L / 2, cy=H / 2, cx1=None, cy1=None):
    """Poussée de caméra lente et continue sur toute la durée du plan (vitesse constante)."""
    k = clamp((t - DEBUT[nom]) / (FIN[nom] - DEBUT[nom]))
    sc.camera(z0 + (z1 - z0) * k, cx + ((cx1 or cx) - cx) * k, cy + ((cy1 or cy) - cy) * k)


def parle(t, a, b, pas=0.13):
    """Bouche qui bat pendant que le personnage « parle » (entre a et b)."""
    return a <= t <= b and int((t - a) / pas) % 2 == 0


def lustig(c, x, y, s, **p):
    base = dict(corps=PRUNE, cravate=OR, detail="pochette", chapeau="haut", ruban="#8E5AAE", moustache="fine", monocle=True,
                paupieres=0.32, sourcils="malin", bouche="rictus")
    base.update(p)
    return perso(c, x, y, s, **base)


def poisson(c, x, y, s, **p):
    base = dict(corps=ROUILLE, cravate="#3A2A22", detail="gilet", chapeau="melon", couleur_chapeau="#4A3526", ruban="#2A1E18",
                moustache="grosse", peau="#F2C9A0")
    base.update(p)
    return perso(c, x, y, s, **base)


# ================================================================== P1 · Paris, la nuit
def p1_paris_nuit(t):
    sc = Scene(ambiance=(0.40, 0.46, 0.68), flou=12)
    c = sc.art
    poussee(sc, "P1_paris_nuit", t, 1.0, 1.09, 960, 560, 1010, 520)
    c.rectangle(-200, -200, L + 400, H + 400)
    source(c, "#1D2748")
    c.fill()
    rng = np.random.default_rng(3)
    for _ in range(70):
        ex, ey, r = rng.uniform(0, L), rng.uniform(0, 520), rng.uniform(1.5, 3.2)
        ellipse(c, ex, ey, r, r, "#DDE6FF", contour=False)
    ellipse(c, 1650, 190, 70, 70, "#F3EBD0")
    ellipse(c, 1626, 172, 14, 14, "#DCD2B4", contour=False)
    ellipse(c, 1672, 214, 9, 9, "#DCD2B4", contour=False)
    sc.lueur(1650, 190, 260, (0.8, 0.85, 1.0), 0.55, "emi")
    # immeubles du fond, fenêtres allumées
    xx = -60
    while xx < L + 60:
        w, hh = rng.uniform(150, 260), rng.uniform(190, 330)
        boite(c, xx, 830 - hh, w, hh + 20, "#2B3558")
        poly(c, [(xx - 8, 830 - hh), (xx + w + 8, 830 - hh), (xx + w - 22, 830 - hh - 44), (xx + 22, 830 - hh - 44)], "#39446B")
        for i in range(int((w - 30) // 46)):
            for j in range(int((hh - 30) // 62)):
                allume = rng.random() < 0.42
                fx, fy = xx + 26 + i * 46, 830 - hh + 26 + j * 62
                boite(c, fx, fy, 22, 36, "#F6C453" if allume else "#1D2542", ep=3)
                if allume:
                    sc.emi.rectangle(fx, fy, 22, 36)
                    sc.emi.set_source_rgba(1, 0.78, 0.3, 0.6)
                    sc.emi.fill()
                    sc.lueur(fx + 11, fy + 18, 60, CHAUD, 0.35)
        xx += w
    # la tour, éclairée par en dessous
    tour(c, 1130, 832, 690, couleur="#8A6B52")
    for u in np.linspace(0.05, 0.98, 22):
        d = 690 * (0.010 + 0.225 * u ** 2.35)
        for cote in (-1, 1):
            sc.lueur(1130 + cote * d, 832 - 690 * (1 - u), 9, (1.0, 0.85, 0.45), 0.9, "emi")
    sc.lueur(1130, 700, 520, CHAUD, 0.75)
    sc.lueur(1130, 330, 330, CHAUD, 0.55)
    # trottoir, chaussée
    boite(c, -200, 830, L + 400, 80, "#6C7186")
    boite(c, -200, 902, L + 400, 400, "#3C4257")
    for k in range(-2, 22):
        trait(c, [(k * 110 + 20, 830), (k * 110, 902)], ENCRE, 2.2, alpha=0.5)
    # colonne Morris et son affiche
    boite(c, 250, 470, 170, 380, "#2F5D4A")
    poly(c, [(232, 470), (438, 470), (404, 420), (266, 420)], "#27503F")
    c.arc(335, 420, 62, math.pi, 2 * math.pi)
    c.close_path()
    remplir_tracer(c, "#27503F")
    trait(c, [(335, 358), (335, 330)], ENCRE, EP)
    boite(c, 238, 842, 194, 22, "#27503F")
    boite(c, 272, 512, 126, 176, CREME)
    ecrit(c, "EXPOSITION", 335, 548, 21, "#B23A2E")
    ecrit(c, "ARTS DÉCO", 335, 576, 21, ENCRE)
    tour(c, 335, 660, 62, couleur="#B23A2E", ep=2.5, treillis=False, fenetres=CREME)
    ecrit(c, "PARIS 1925", 335, 682, 17, ENCRE)
    boite(c, 272, 706, 126, 110, "#E3B341")
    ecrit(c, "CE SOIR", 335, 748, 22, ENCRE)
    ecrit(c, "BAL MUSETTE", 335, 782, 18, "#B23A2E")
    # réverbère
    boite(c, 618, 380, 16, 470, "#23262F")
    boite(c, 604, 838, 44, 20, "#23262F")
    poly(c, [(596, 380), (656, 380), (646, 318), (606, 318)], "#FFF2C4")
    poly(c, [(590, 318), (662, 318), (626, 290)], "#23262F")
    sc.lueur(626, 350, 60, (1.0, 0.9, 0.6), 1.0, "emi")
    sc.cone(626, 380, 40, 330, 900, CHAUD, 0.8)
    sc.flaque(626, 880, 360, 60, CHAUD, 0.5)
    # automobile des années 1920
    v = 1500 + math.sin(t * 9) * 1.2
    boite(c, v, 730, 250, 110, "#27304F", r=14)
    boite(c, v + 250, 780, 120, 60, "#27304F", r=8)
    boite(c, v + 28, 748, 80, 52, "#9CC3E6", r=6)
    boite(c, v + 128, 748, 90, 52, "#9CC3E6", r=6)
    boite(c, v - 16, 716, 290, 20, "#1A2038", r=8)
    for wx in (v + 60, v + 300):
        ellipse(c, wx, 846, 40, 40, "#16181F")
        ellipse(c, wx, 846, 17, 17, "#A9A9B5")
    ellipse(c, v + 372, 800, 13, 13, "#FFF2C4")
    sc.lueur(v + 380, 800, 70, (1.0, 0.9, 0.6), 0.9, "emi")
    poly(sc.lum, [(v + 380, 790), (v + 380, 812), (L + 100, 900), (L + 100, 740)], (1.0, 0.9, 0.7, 0.45), contour=False)
    # pluie fine, puis l'étiquette de lieu
    pluie(sc.hud, t, 11, n=150, couleur="#C6D4F2", alpha=0.20, vitesse=1700)
    cartouche_tape(sc.hud, t, EV["etiquette_paris"], "PARIS", 80, 900, 52, accent=OR, sous_titre="MAI 1925", taille_st=38)
    return sc


# ================================================================== le salon de l'hôtel de Crillon (décor de P2 et P4a)
def salon(sc, t, zoom_poisson=False, tp=None, mois="MAI", bis=False):
    """bis : la seconde vente, un mois plus tard (autres clients, calendrier, pancarte « ENCORE ! »)."""
    tp = EV["pancarte_tombe"] if tp is None else tp
    c = sc.art
    c.rectangle(-300, -300, L + 600, H + 600)
    source(c, "#7C95A8")
    c.fill()
    for x0, w in ((-40, 110), (350, 380), (760, 420), (1210, 180), (1780, 200)):      # panneaux moulurés
        c.rectangle(x0 + 24, 130, w - 48, 440)
        c.set_line_width(3)
        source(c, "#A5B9C8")
        c.stroke()
    boite(c, -300, 600, L + 600, 210, "#5B7084")
    boite(c, -300, 596, L + 600, 14, "#D9B45A", ep=3)
    boite(c, -300, 800, L + 600, 400, "#7A5236")
    for k in range(-3, 24):
        trait(c, [(k * 120 + 40, 812), (k * 120 - 60, 1100)], ENCRE, 2.2, alpha=0.45)
    boite(c, -300, 800, L + 600, 14, "#4A3122", ep=3)
    # porte et sa plaque
    boite(c, 96, 220, 236, 584, "#6B4A33")
    boite(c, 122, 250, 184, 220, "#7A573D", ep=3)
    boite(c, 122, 500, 184, 270, "#7A573D", ep=3)
    ellipse(c, 300, 500, 11, 11, OR)
    boite(c, 136, 150, 156, 46, "#D9B45A", r=6)
    ecrit(c, "SALON BLEU", 214, 184, 26, ENCRE)
    # calendrier, pendule, plan encadré
    calendrier(c, 420, 190, 120, mois=mois)
    horloge(c, 660, 250, 58, heure=23.1)
    boite(c, 806, 168, 328, 268, "#D9B45A")
    boite(c, 826, 188, 288, 228, "#27507A", ep=3)
    tour(c, 970, 398, 180, couleur="#27507A", ep=2.6, treillis=True, fenetres="#27507A")
    ecrit(c, "PLAN N° 7", 880, 222, 20, "#DCE8F5")
    trait(c, [(1060, 220), (1060, 396)], "#DCE8F5", 2)
    ecrit(c, "300 m", 1086, 312, 18, "#DCE8F5", angle=-math.pi / 2)
    fenetre_nuit(c, sc, 1440, 170, 300, 400, t)
    # la pancarte tombe du plafond
    kp = claque(t, tp, 0.2, 1.8)
    if kp > 0:
        yp = -260 + 480 * min(kp, 1.2) + ressort(t, tp + 0.2, 4, 7) * 14
        for dx in (-90, 90):
            trait(c, [(1255 + dx, -40), (1255 + dx, yp + 10)], ENCRE, 3)
        c.save()
        c.translate(1255, yp)
        c.rotate(ressort(t, tp + 0.15, 2.4, 4) * 0.05)
        boite(c, -128, 0, 256, 190, CREME, r=8)
        c.rectangle(-116, 12, 232, 166)
        c.set_line_width(5)
        source(c, "#C9362B")
        c.stroke()
        ecrit(c, "À VENDRE", 0, 62, 44, "#C9362B")
        tour(c, -62, 168, 88, couleur="#8A6B52", ep=2.4, treillis=False, fenetres=CREME)
        ecrit(c, "TOUR", 44, 108, 30, ENCRE)
        ecrit(c, "EIFFEL", 44, 144, 30, ENCRE)
        if bis:
            c.save()
            c.translate(40, 182)
            c.rotate(-0.22)
            boite(c, -92, -24, 184, 48, "#FFD75E", r=6)
            ecrit(c, "ENCORE !", 0, 12, 34, "#C9362B")
            c.restore()
        c.restore()
        sc.lueur(1255, yp + 95, 260, CHAUD, 0.75)
    # --- les ferrailleurs, assis derrière la table
    choc = t >= tp + 0.12
    hop = max(0.0, ressort(t, tp + 0.12, 3.2, 6)) * 16
    vend = t >= EV["bandeau_poisson"] + 0.1 and zoom_poisson

    def cl(*ts):
        return oeil_clignant(t, ts)

    perso(c, 930, 770, 1.22, corps="#7A5C8E" if bis else "#4E6E8E", chapeau="melon" if bis else "casquette",
          couleur_chapeau="#2E2A36" if bis else "#3B4A5E", face=-1, assis=True, cravate=None,
          col=None, detail="bretelles", regard=(-1, 0), sourcils="haut" if choc else "neutre", bouche="o" if choc else "neutre",
          saut=hop, cligne=cl(4.3, 6.1, 12.6), couleur_cheveux="#3A2A22")
    perso(c, 1130, 770, 1.22, corps="#8E6E3E" if bis else "#5F7A52", cheveux="raie" if bis else "couronne",
          couleur_cheveux="#B5622E" if bis else "#8A8A8A", face=-1, assis=True, col="#E8E2D0",
          detail="tablier", regard=(-1, -0.3), sourcils="haut" if choc else "fronce", bouche="o" if choc else "neutre",
          saut=hop * 0.7, cligne=cl(3.6, 5.4, 13.4), peau="#E9B98A")
    autre = dict(corps="#3E6E7A", chapeau="casquette", couleur_chapeau="#6B4A33", moustache="fine", detail="bretelles",
                 cravate=None) if bis else {}
    poisson(c, 1340, 770, 1.26, face=-1, assis=True, **autre,
            regard=(0.2, 0) if vend else (-1, -0.2), sourcils="haut" if (vend or choc) else "inquiet",
            bouche="ouverte" if vend else ("o" if choc else "neutre"), sueur=choc and not vend,
            saut=hop * 0.9 + (max(0.0, ressort(t, EV["bandeau_poisson"] + 0.1, 3, 6)) * 18 if zoom_poisson else 0),
            bras_d=(40, -150) if vend else None, cligne=cl(4.9, 12.2, 13.9))
    # --- la table, son tapis vert et ses accessoires
    poly(c, [(600, 668), (1650, 668), (1716, 742), (534, 742)], "#5A3A29")
    poly(c, [(660, 680), (1590, 680), (1632, 730), (618, 730)], "#2F6B4F", ep=3)
    boite(c, 534, 742, 1182, 26, "#4A2F22")
    boite(c, 560, 768, 1130, 190, "#553526")
    for x0 in (590, 960, 1330):
        c.rectangle(x0, 792, 330, 140)
        c.set_line_width(3)
        source(c, "#3A241A")
        c.stroke()
    poly(c, [(820, 692), (1010, 692), (1024, 724), (806, 724)], "#E8D9A8", ep=3)           # dossier du « ministère »
    ecrit(c, "MINISTÈRE DES P.T.T.", 915, 713, 15, "#7A2E2E")
    poly(c, [(1090, 696), (1230, 696), (1242, 722), (1078, 722)], CREME, ep=3)
    ecrit(c, "CONFIDENTIEL", 1160, 714, 14, "#C9362B")
    lampe_banquier(c, sc, 720, 716)
    sc.cone(720, 622, 60, 190, 742, CHAUD, 0.7)
    carafe(c, 1470, 716)
    verre(c, 1530, 720, plein=None)
    verre(c, 1040, 722, 0.9, plein=None)
    telephone(c, 1610, 722)
    ellipse(c, 1300, 716, 30, 8, "#8E949E")                                               # cendrier et cigare
    trait(c, [(1296, 708), (1330, 700)], "#6B4A33", 7)
    fumee(c, 1334, 696, t)
    # --- suspensions et leurs cônes de lumière
    for sx, f in ((820, 0.72), (1150, 0.78)):
        suspension(c, sc, sx, 140)
        sc.cone(sx, 144, 62, 360, 760, CHAUD, f)
        sc.flaque(sx, 716, 340, 50, CHAUD, 0.35)
    suspension(c, sc, 400, 140)
    sc.cone(400, 144, 62, 310, 930, CHAUD, 0.82)
    sc.flaque(400, 920, 330, 60, CHAUD, 0.45)


def p2_salon_crillon(t):
    sc = Scene(ambiance=(0.31, 0.34, 0.46))
    poussee(sc, "P2_salon_crillon", t, 1.0, 1.08, 960, 545, 940, 530)
    salon(sc, t)
    c = sc.art
    pointe = t >= EV["lustig_pointe"]
    lustig(c, 400, 930, 1.72, face=1, regard=(1, -0.4) if pointe else (0.6, 0),
           bras_d=(118, -96) if pointe else None,
           saut=max(0.0, ressort(t, EV["lustig_pointe"], 3.5, 7)) * 14,
           bouche="ouverte" if parle(t, R["v2"]["debut"], R["v2"]["fin"]) else "rictus",
           cligne=oeil_clignant(t, [3.9, 5.7]), ombre="g")
    cartouche_tape(sc.hud, t, EV["etiquette_crillon"], "HÔTEL DE CRILLON", 80, 900, 50, accent=OR,
                   sous_titre="PLACE DE LA CONCORDE", taille_st=34)
    return sc


def p4a_poisson(t):
    sc = Scene(ambiance=(0.31, 0.34, 0.46))
    poussee(sc, "P4a_poisson", t, 1.62, 1.74, 1270, 590, 1300, 580)
    salon(sc, t, zoom_poisson=True)
    cartouche_tape(sc.hud, t, EV["bandeau_poisson"], "ANDRÉ POISSON", 80, 880, 56, accent="#E0803C",
                   sous_titre="FERRAILLEUR", taille_st=38)
    return sc


# ================================================================== P3 · pas une maquette : la vraie
def p3_balance(t):
    sc = Scene(ambiance=(0.50, 0.54, 0.70), flou=14, vignette=0.7)
    c = sc.art
    choc = EV["vraie_tour_tombe"] + 0.16
    sec = ressort(t, choc, 9, 9) * 16
    sc.camera(1.0 + 0.05 * clamp((t - DEBUT["P3_balance"]) / (FIN["P3_balance"] - DEBUT["P3_balance"])), 960, 540 + sec)
    c.rectangle(-300, -300, L + 600, H + 600)
    source(c, "#1E2740")
    c.fill()
    for k in range(-2, 30):                              # quadrillage de tableau technique
        trait(c, [(k * 80, -100), (k * 80, H + 100)], "#3A4668", 1.6, alpha=0.55)
        trait(c, [(-100, k * 80), (L + 100, k * 80)], "#3A4668", 1.6, alpha=0.55)
    boite(c, -300, 900, L + 600, 400, "#2A3350")
    # --- à gauche : la maquette sur un guéridon, sous une suspension
    km = claque(t, EV["maquette_apparait"], 0.18)
    barree = t >= EV["maquette_barree"]
    c.save()
    c.translate(-180, 0)
    boite(c, 330, 700, 300, 22, "#6B4A33")
    boite(c, 468, 722, 24, 150, "#6B4A33")
    poly(c, [(400, 900), (560, 900), (520, 872), (440, 872)], "#6B4A33")
    c.restore()
    suspension(c, sc, 300, 250)
    sc.cone(300, 254, 60, 300, 900, CHAUD, 0.55 if barree else 0.85)
    c.save()
    c.translate(-180, 0)
    if km > 0:
        c.save()
        c.translate(480, 700)
        c.scale(min(km, 1.15), min(km, 1.15))
        tour(c, 0, 0, 250, couleur="#9A9AA6" if barree else "#C7A45A", ep=3.4)
        boite(c, -70, -6, 140, 12, "#3A2A22", ep=3)
        c.restore()
        ecrit(c, "MAQUETTE", 480, 968, 46, CREME)
        courbe(c, (330, 950), (300, 900), (310, 820), (372, 760), CREME, 4)
        poly(c, [(372, 760), (350, 772), (366, 786)], CREME, ep=2)
    if barree:
        kb = claque(t, EV["maquette_barree"], 0.14, 2.0)
        for a, b in (((330, 420), (630, 740)), ((630, 420), (330, 740))):
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            trait(c, [(mx + (a[0] - mx) * kb, my + (a[1] - my) * kb), (mx + (b[0] - mx) * kb, my + (b[1] - my) * kb)],
                  "#E0392B", 16)
        trait(c, [(360, 984), (604, 984)], "#E0392B", 7)
    c.restore()
    # --- à droite : la bascule, puis la vraie tour qui s'écrase dessus
    boite(c, 900, 880, 700, 34, "#4E5670")
    boite(c, 860, 846, 780, 36, "#8E949E")
    for x0 in (900, 1570):
        boite(c, x0, 914, 30, 30, "#3A4058")
    ecrit(c, "BASCULE PUBLIQUE", 1250, 908, 22, CREME)
    ellipse(c, 1730, 560, 120, 120, CREME)                                                # cadran
    for k in range(11):
        a = -2.2 + k * 0.44
        trait(c, [(1730 + math.sin(a) * 96, 560 - math.cos(a) * 96), (1730 + math.sin(a) * 110, 560 - math.cos(a) * 110)], ENCRE, 3)
    ecrit(c, "TONNES", 1730, 620, 22, "#7A2E2E")
    boite(c, 1716, 680, 28, 170, "#8E949E")
    pese = clamp((t - choc) / 0.25) if t > choc else 0
    ang = -2.2 + 4.0 * pese + ressort(t, choc + 0.25, 3.2, 5) * 0.35
    trait(c, [(1730, 560), (1730 + math.sin(ang) * 92, 560 - math.cos(ang) * 92)], "#E0392B", 6)
    ellipse(c, 1730, 560, 10, 10, ENCRE, contour=False)
    if t >= EV["vraie_tour_tombe"]:
        k = clamp((t - EV["vraie_tour_tombe"]) / 0.16) ** 2
        ecr = 1 - 0.07 * max(0.0, ressort(t, choc, 5, 8))
        c.save()
        c.translate(1250, 846 - (1 - k) * 1100)
        c.scale(1 / ecr, ecr)
        tour(c, 0, 0, 640, couleur="#8A6B52")
        c.restore()
        sc.lueur(1250, 520, 560, CHAUD, 0.85)
        if t > choc:
            for cote in (-1, 1):                      # poussière de l'impact
                d = clamp((t - choc) / 0.5)
                ellipse(c, 1250 + cote * (200 + 150 * d), 850 - 20 * d, 46 * (1 - d) + 10, 30 * (1 - d) + 6,
                        (0.85, 0.85, 0.9, 0.7 * (1 - d)), contour=False)
        if t > choc + 0.25:
            ecrit(c, "LA VRAIE", 1590, 300, 60, OR, angle=0.06)
            courbe(c, (1560, 330), (1520, 390), (1450, 420), (1370, 424), OR, 5)
            poly(c, [(1370, 424), (1392, 410), (1394, 438)], OR, ep=2)
    # --- le compteur : gros chiffres manuscrits lumineux
    if t >= EV["compteur_debut"]:
        k = ease_in_out((t - EV["compteur_debut"]) / (EV["compteur_fin"] - EV["compteur_debut"]))
        n = int(round(7300 * k / 100) * 100) if k < 1 else 7300
        s = f"{n:,}".replace(",", " ") + " TONNES"
        ech = 1 + 0.10 * max(0.0, ressort(t, EV["compteur_fin"], 4, 7))
        for cc, coul in ((c, "#FFD75E"), (sc.emi, "#B98A1E")):
            cc.save()
            cc.translate(770, 190)
            cc.scale(ech, ech)
            texte(cc, s, 0, 0, 104, police="Kalam", gras=True, couleur=coul)
            cc.restore()
        if k >= 1:
            ecrit(c, "DE FER", 770, 262, 54, CREME)
            trait(c, [(450, 288), (1090, 288)], "#FFD75E", 6)
        sc.lueur(770, 190, 520, (1.0, 0.9, 0.6), 0.6)
    return sc


# ================================================================== P4b · la signature (vue de dessus)
def _signature(n):
    pts = []
    for i in range(n + 1):
        u = i / 140
        x = u * 300 + 26 * math.sin(u * 30) * (1 - 0.5 * u)
        y = -22 * math.sin(u * 43 + 0.6) * (1 - 0.55 * u) - 10 * u
        pts.append((x, y))
    return pts


def p4b_signature(t):
    sc = Scene(ambiance=(0.36, 0.40, 0.54), flou=30, vignette=0.7)
    c = sc.art
    poussee(sc, "P4b_signature", t, 1.02, 1.10, 960, 540, 1000, 560)
    c.rectangle(-300, -300, L + 600, H + 600)
    source(c, "#5A3A29")
    c.fill()
    for k in range(14):
        courbe(c, (-300, k * 90 + 20), (500, k * 90 - 10), (1300, k * 90 + 50), (L + 300, k * 90 + 10), "#49301F", 3)
    rrect(c, 230, 120, 1460, 850, 26, "#2F6B4F")
    for cx, cy in ((230, 120), (1690, 120), (230, 970), (1690, 970)):
        dx, dy = (1 if cx < 960 else -1), (1 if cy < 540 else -1)
        poly(c, [(cx, cy), (cx + dx * 120, cy), (cx, cy + dy * 120)], "#3A2A22")
    # tasse de café vue de dessus
    ellipse(c, 430, 330, 96, 96, CREME)
    ellipse(c, 430, 330, 62, 62, "#E8E2D0")
    ellipse(c, 430, 330, 50, 50, "#4A2B1A", ep=3)
    rrect(c, 486, 318, 54, 24, 12, CREME)
    fumee(c, 430, 320, t, 1.6)
    # encrier et buvard
    boite(c, 1440, 190, 110, 110, "#23262F", r=14)
    ellipse(c, 1495, 245, 34, 34, "#151B4A")
    boite(c, 1380, 700, 230, 150, "#E7A6A0", r=10)
    ecrit(c, "BUVARD", 1495, 786, 26, "#B8635B")
    # cendrier et cigare
    ellipse(c, 410, 800, 76, 76, "#8E949E")
    ellipse(c, 410, 800, 50, 50, "#6B7078", ep=3)
    trait(c, [(380, 830), (470, 742)], "#6B4A33", 16)
    trait(c, [(462, 750), (472, 740)], "#E86A3A", 16)
    sc.lueur(470, 742, 40, (1.0, 0.5, 0.2), 0.8, "emi")
    fumee(c, 480, 730, t + 0.4, 1.5)
    # le contrat
    c.save()
    c.translate(950, 545)
    c.rotate(-0.045)
    boite(c, -300, -385, 600, 770, "#F6F0DC")
    ecrit(c, "CONTRAT DE VENTE", 0, -310, 50, ENCRE)
    trait(c, [(-230, -288), (230, -288)], ENCRE, 3)
    ellipse(c, 196, 196, 46, 46, None, ep=3)
    ecrit(c, "P.T.T.", 196, 204, 20, "#27507A")
    lignes = [("OBJET :", "LA TOUR EIFFEL"), ("POIDS :", "7 300 TONNES DE FER"), ("VENDEUR :", "V. LUSTIG, MINISTÈRE"),
              ("ACHETEUR :", "A. POISSON")]
    for k, (a, b) in enumerate(lignes):
        yy = -210 + k * 76
        ecrit(c, a, -250, yy, 30, "#7A2E2E", ancre="gauche")
        ecrit(c, b, -80, yy, 30, ENCRE, ancre="gauche", gras=False)
        trait(c, [(-250, yy + 16), (250, yy + 16)], "#B9B2A0", 2)
    for k in range(3):
        trait(c, [(-250, 116 + k * 34), (250 - 90 * (k == 2), 116 + k * 34)], "#B9B2A0", 4)
    ecrit(c, "SIGNATURE :", -250, 268, 28, "#7A2E2E", ancre="gauche")
    trait(c, [(-60, 300), (260, 300)], ENCRE, 2.5)
    # la signature se trace
    ks = clamp((t - EV["signature_debut"]) / (EV["signature_fin"] - EV["signature_debut"]))
    n = int(140 * ks)
    plume = (-50, 290)
    if n > 0:
        pts = [(-50 + x, 286 + y) for x, y in _signature(n)]
        trait(c, pts, "#1B2A7A", 4.5)
        plume = pts[-1]
    # le tampon VENDU
    kt = claque(t, EV["tampon_vendu"], 0.12, 2.6)
    if kt > 0:
        c.save()
        c.translate(20, 130)
        c.rotate(-0.20)
        e = 2.4 - 1.4 * min(kt, 1.0) + 0.06 * ressort(t, EV["tampon_vendu"] + 0.12, 5, 8)
        c.scale(e, e)
        c.set_source_rgba(0.82, 0.16, 0.13, 0.9)
        c.set_line_width(11)
        c.rectangle(-190, -70, 380, 140)
        c.stroke()
        texte(c, "VENDU", 0, 42, 124, police="Bangers", couleur="#D12A22", espacement=6, alpha=0.9)
        c.restore()
    px, py = c.user_to_device(*plume)
    c.restore()
    px, py = c.device_to_user(px, py)
    # les billets glissent sur la table
    kb = claque(t, EV["billets"], 0.22, 1.4)
    if kb > 0:
        for k in range(4):
            c.save()
            c.translate(1500 - 20 * k + (1 - min(kb, 1.1)) * 700, 470 + 16 * k)
            c.rotate(0.30 - 0.16 * k)
            boite(c, -150, -70, 300, 140, ("#BFD9C2", "#C7D3E8", "#E3CFC0", "#BFD9C2")[k], r=6)
            c.rectangle(-134, -54, 268, 108)
            c.set_line_width(2.5)
            source(c, "#4E6E5A")
            c.stroke()
            ellipse(c, -80, 0, 34, 40, None, ep=2.5)
            ecrit(c, "1000", 40, 4, 44, "#35553F")
            ecrit(c, "FRANCS", 40, 40, 22, "#35553F")
            c.restore()
    # la manche et la main de Poisson, la plume au bout
    if t < EV["signature_fin"] + 0.35:
        mx, my = px + 62, py + 74
    else:
        d = ease_in_out((t - EV["signature_fin"] - 0.35) / 0.3)
        mx, my = px + 62 + 520 * d, py + 74 + 420 * d
    trait(c, [(mx + 700, my + 620), (mx + 40, my + 46)], ENCRE, 124)
    trait(c, [(mx + 700, my + 620), (mx + 40, my + 46)], ROUILLE, 114)
    trait(c, [(mx + 70, my + 74), (mx + 22, my + 28)], ENCRE, 128)
    trait(c, [(mx + 70, my + 74), (mx + 22, my + 28)], CREME, 118)
    ellipse(c, mx, my, 58, 52, "#F2C9A0", angle=0.7)
    trait(c, [(mx + 44, my + 62), (mx - 50, my - 62)], ENCRE, 20)
    trait(c, [(mx + 44, my + 62), (mx - 46, my - 56)], "#1E1B22", 12)
    poly(c, [(mx - 46, my - 56), (mx - 52, my - 76), (mx - 62, my - 74), (mx - 58, my - 50)], OR, ep=2.5)
    ellipse(c, mx - 6, my - 2, 26, 19, "#F2C9A0", angle=0.7, ep=3.5)
    # lumière : une lampe hors champ, en haut à gauche
    sc.flaque(900, 520, 720, 440, CHAUD, 0.78)
    sc.lueur(700, 380, 520, CHAUD, 0.35)
    return sc


# ================================================================== P5 · carton noir
def p5_carton(t):
    sc = Scene(ambiance=(1.0, 1.0, 1.0), vignette=0.35, halo=0.6)
    c = sc.art
    c.rectangle(0, 0, L, H)
    source(c, "#08080A")
    c.fill()
    lignes = [["Un", "seul", "problème :"], ["la", "tour", "n'était", "pas", "à", "vendre."]]
    temps = [d for d, _ in EV["carton_mots"]]
    total = sum(len(ligne) for ligne in lignes)
    i, x_pas = 0, 0
    for k, ligne in enumerate(lignes):
        taille, esp = 128, 34
        larg = [largeur_texte(c, m, taille, "Caveat", gras=True) for m in ligne]
        x = L / 2 - (sum(larg) + esp * (len(ligne) - 1)) / 2
        y = 480 + k * 170
        for m, w in zip(ligne, larg):
            t0 = temps[min(len(temps) - 1, int(i * len(temps) / total))] - 0.05
            if t >= t0:
                a = clamp((t - t0) / 0.10)
                for cc, coul in ((c, "#F5F1E6"), (sc.emi, "#55524A")):
                    texte(cc, m, x, y - (1 - a) * 12, taille, police="Caveat", gras=True, couleur=coul, ancre="gauche", alpha=a)
            if m == "pas":
                x_pas = x
            x += w + esp
            i += 1
        if k == 1 and t >= EV["soulignement"]:
            ks = clamp((t - EV["soulignement"]) / 0.22)
            x0, x1 = x_pas - 10, x - esp + 10
            pts = [(x0 + (x1 - x0) * u * ks, y + 34 + 5 * math.sin(u * 9)) for u in np.linspace(0, 1, 30)]
            trait(c, pts, "#E0392B", 9)
    return sc


# ================================================================== P6 · la rue, le clin d'œil, le titre
def p6_rue_titre(t):
    sc = Scene(ambiance=(0.30, 0.35, 0.56), flou=11)
    c = sc.art
    poussee(sc, "P6_rue_titre", t, 1.0, 1.07, 960, 560, 1000, 540)
    c.rectangle(-300, -300, L + 600, H + 600)
    source(c, "#1D2748")
    c.fill()
    rng = np.random.default_rng(5)
    for _ in range(30):
        ellipse(c, rng.uniform(1400, L + 100), rng.uniform(0, 500), 2.4, 2.4, "#DDE6FF", contour=False)
    tour(c, 1720, 820, 520, couleur="#3F4670", ep=3.5, treillis=False, fenetres="#1D2748")
    for x0, w, hh in ((1500, 150, 150), (1650, 200, 110), (1850, 200, 190)):
        boite(c, x0, 820 - hh, w, hh + 10, "#2B3558")
    sc.lueur(1720, 600, 300, (0.6, 0.65, 1.0), 0.3)
    # façade en pierre de taille
    boite(c, -300, -300, 1760, 1120, "#A39A86")
    for j in range(8):
        trait(c, [(-300, 60 + j * 110), (1460, 60 + j * 110)], "#857C69", 2.5)
        for i in range(12):
            xx = i * 150 + (75 if j % 2 else 0) - 100
            if xx < 1440:
                trait(c, [(xx, 60 + j * 110), (xx, 170 + j * 110)], "#857C69", 2.5)
    boite(c, -300, 730, 1760, 90, "#7F7868")
    # boutique : TABAC
    boite(c, 110, 300, 560, 460, "#5E2B2B")
    boite(c, 110, 300, 560, 86, "#7A2E2E")
    ecrit(c, "TABAC · JOURNAUX", 390, 362, 46, CREME)
    boite(c, 150, 420, 300, 280, "#F3D48A")
    sc.emi.rectangle(150, 420, 300, 280)
    sc.emi.set_source_rgba(1.0, 0.8, 0.4, 0.45)
    sc.emi.fill()
    sc.lueur(300, 600, 420, CHAUD, 0.75)
    for j in range(3):
        boite(c, 150, 500 + j * 70, 300, 8, "#6B4A33", ep=3)
        for i in range(6):
            boite(c, 166 + i * 46, 462 + j * 70, 30, 38, ("#C9362B", "#27507A", "#E3B341", "#2F6B4F")[(i + j) % 4], ep=2.5)
    boite(c, 490, 420, 150, 340, "#3F1D1D")
    boite(c, 508, 440, 114, 150, "#F3D48A", ep=3)
    ellipse(c, 512, 610, 9, 9, OR)
    poly(c, [(690, 330), (760, 360), (690, 390)], "#C9362B")                              # la « carotte » du tabac
    # plaque de rue et affiche
    boite(c, 800, 250, 290, 96, "#27507A", r=8)
    c.rectangle(810, 260, 270, 76)
    c.set_line_width(3)
    source(c, CREME)
    c.stroke()
    ecrit(c, "RUE ROYALE", 945, 302, 34, CREME)
    ecrit(c, "8e ARRt", 945, 330, 20, CREME)
    boite(c, 820, 420, 230, 310, CREME)
    tour(c, 935, 650, 180, couleur="#B23A2E", ep=2.6, treillis=False, fenetres=CREME)
    ecrit(c, "VISITEZ", 935, 462, 26, ENCRE)
    ecrit(c, "LA TOUR", 935, 690, 30, "#B23A2E")
    ecrit(c, "300 MÈTRES", 935, 718, 20, ENCRE)
    # trottoir et pavés
    boite(c, -300, 820, L + 600, 110, "#737889")
    boite(c, -300, 924, L + 600, 20, "#565B6C")
    boite(c, -300, 944, L + 600, 400, "#3C4257")
    for k in range(-3, 24):
        trait(c, [(k * 130 + 30, 820), (k * 130, 924)], ENCRE, 2.2, alpha=0.5)
    for j in range(3):
        for i in range(-2, 26):
            rrect(c, i * 96 + (48 if j % 2 else 0) - 100, 960 + j * 46, 84, 36, 10, "#454B62", ep=2.5)
    # réverbère
    boite(c, 1242, 330, 18, 500, "#23262F")
    boite(c, 1226, 816, 50, 24, "#23262F")
    poly(c, [(1218, 330), (1284, 330), (1272, 262), (1230, 262)], "#FFF2C4")
    poly(c, [(1210, 262), (1292, 262), (1251, 230)], "#23262F")
    sc.lueur(1251, 298, 70, (1.0, 0.9, 0.6), 1.0, "emi")
    sc.cone(1251, 330, 44, 400, 900, CHAUD, 0.9)
    sc.flaque(1251, 890, 440, 70, CHAUD, 0.55)
    # --- Lustig entre, s'arrête sous le réverbère, soulève son chapeau, cligne de l'œil
    k = ease_in_out((t - EV["lustig_arrive"]) / max(0.3, EV["lustig_stop"] - EV["lustig_arrive"]))
    x = 1900 - 790 * k
    en_marche = k < 1
    leve = claque(t, EV["chapeau"], 0.14, 2.0)
    clin = t >= EV["clin_oeil"]
    lustig(c, x, 900, 1.7, face=-1, marche=(t * 13 if en_marche else None), saut=abs(math.sin(t * 13)) * 7 if en_marche else 0,
           regard=(-0.6, 0), ombre="d", chapeau_dy=34 * min(leve, 1.15), chapeau_rot=-0.30 * min(leve, 1.1),
           bras_g=(4, -212 - 30 * min(leve, 1.1)) if leve > 0 else None, clin=clin, sourcils="malin",
           bouche="sourire" if clin else "rictus", cligne=oeil_clignant(t, [EV["lustig_stop"] + 0.2]),
           penche=-0.25 if en_marche else 0)
    cartouche_tape(sc.hud, t, EV["bandeau_lustig"], "VICTOR LUSTIG", 80, 880, 56, accent="#B58AD6", sous_titre="ESCROC",
                   taille_st=38)
    # --- le titre
    kt = claque(t, EV["titre"], 0.2, 1.8)
    if kt > 0:
        h = sc.hud
        h.save()
        h.translate(90, 60)
        h.scale(min(kt, 1.08), min(kt, 1.08))
        rrect(h, 0, 0, 900, 250, 12, (0.05, 0.05, 0.08, 0.86), contour=False)
        h.rectangle(0, 0, 10, 250)
        source(h, OR)
        h.fill()
        texte(h, "L'HOMME QUI A VENDU", 40, 96, 72, police="Kalam", gras=True, couleur=CREME, ancre="gauche")
        n = int((t - EV["titre"] - 0.2) * 22)
        if n > 0:
            texte(h, "LA TOUR EIFFEL"[:n], 40, 208, 108, police="Kalam", gras=True, couleur="#FFD75E", ancre="gauche")
        h.restore()
    return sc


FONCTIONS = {
    "P1_paris_nuit": p1_paris_nuit,
    "P2_salon_crillon": p2_salon_crillon,
    "P3_balance": p3_balance,
    "P4a_poisson": p4a_poisson,
    "P4b_signature": p4b_signature,
    "P5_carton": p5_carton,
    "P6_rue_titre": p6_rue_titre,
}

from plans_suite import SUITE  # noqa: E402  (deuxième partie : importée ici, une fois les outils communs définis)

FONCTIONS.update(SUITE)
