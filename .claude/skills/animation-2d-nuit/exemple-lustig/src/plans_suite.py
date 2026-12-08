"""Deuxième partie de la vidéo (22 s → 45 s) : comment Lustig s'y est pris, et la suite.

P7  le journal        : l'article qui donne l'idée (vue de dessus)
P8  le faux papier    : Lustig à son bureau, l'en-tête du ministère, les six ferrailleurs
P9a le pot-de-vin     : l'argent et l'enveloppe (vue de dessus)
P9b la gare           : le train de Vienne, la valise
P10 la honte          : Poisson renonce à porter plainte
P11 le retour         : un mois plus tard, la tour est de nouveau « à vendre »
"""
import math

import numpy as np

from dessin import (ENCRE, EP, H, L, cartouche_tape, clamp, claque, courbe, ease_in_out, ellipse, oeil_clignant, poly,
                    remplir_tracer, ressort, rrect, source, texte, trait)
from montage import EV, R
from plans import CHAUD, CREME, DEBUT, FIN, OR, PRUNE, ROUILLE, lustig, parle, poisson, poussee, salon
from studio import (Scene, boite, calendrier, ecrit, fenetre_nuit, fumee, horloge, lampe_banquier, perso, telephone, tour)

BOIS = "#5A3A29"


def table_dessus(c, tapis=None):
    """Plateau de table vu de dessus : bois veiné, et éventuellement un sous-main."""
    c.rectangle(-300, -300, L + 600, H + 600)
    source(c, BOIS)
    c.fill()
    for k in range(14):
        courbe(c, (-300, k * 90 + 20), (500, k * 90 - 10), (1300, k * 90 + 50), (L + 300, k * 90 + 10), "#49301F", 3)
    if tapis:
        rrect(c, 230, 120, 1460, 850, 26, tapis)
        for cx, cy in ((230, 120), (1690, 120), (230, 970), (1690, 970)):
            dx, dy = (1 if cx < 960 else -1), (1 if cy < 540 else -1)
            poly(c, [(cx, cy), (cx + dx * 120, cy), (cx, cy + dy * 120)], "#3A2A22")


def tasse(c, x, y, t, s=1.0):
    ellipse(c, x, y, 96 * s, 96 * s, CREME)
    ellipse(c, x, y, 62 * s, 62 * s, "#E8E2D0")
    ellipse(c, x, y, 50 * s, 50 * s, "#4A2B1A", ep=3)
    rrect(c, x + 56 * s, y - 12 * s, 54 * s, 24 * s, 12 * s, CREME)
    fumee(c, x, y - 10, t, 1.6 * s)


def billet(c, x, y, rot, couleur="#BFD9C2", s=1.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    boite(c, -150, -70, 300, 140, couleur, r=6)
    c.rectangle(-134, -54, 268, 108)
    c.set_line_width(2.5)
    source(c, "#4E6E5A")
    c.stroke()
    ellipse(c, -80, 0, 34, 40, None, ep=2.5)
    ecrit(c, "1000", 40, 4, 44, "#35553F")
    ecrit(c, "FRANCS", 40, 40, 22, "#35553F")
    c.restore()


def lignes_texte(c, x, y, w, n, pas=17, graine=0):
    """Colonne de faux texte : petits traits gris de longueurs inégales."""
    rng = np.random.default_rng(graine)
    for k in range(n):
        trait(c, [(x, y + k * pas), (x + w * (1.0 if k % 5 != 4 else rng.uniform(0.4, 0.8)), y + k * pas)], "#8E8778", 4)


# ================================================================== P7 · le journal
def p7_journal(t):
    sc = Scene(ambiance=(0.36, 0.40, 0.54), flou=30, vignette=0.7)
    c = sc.art
    poussee(sc, "P7_journal", t, 1.0, 1.13, 960, 540, 1010, 500)
    table_dessus(c)
    tasse(c, 300, 300, t)
    # soucoupe aux croissants
    ellipse(c, 300, 780, 120, 120, CREME)
    for a in (-0.5, 0.6):
        c.save()
        c.translate(300 + 20 * a, 780 + 30 * a)
        c.rotate(a)
        c.move_to(-70, 10)
        c.curve_to(-50, -50, 50, -50, 70, 10)
        c.curve_to(40, -10, -40, -10, -70, 10)
        remplir_tracer(c, "#D9A04E")
        c.restore()
    # le monocle posé sur la table
    ellipse(c, 1700, 250, 52, 52, (0.75, 0.88, 1.0, 0.35), ep=6)
    courbe(c, (1740, 285), (1800, 380), (1700, 430), (1780, 520), OR, 4)
    # le journal
    c.save()
    c.translate(1010, 560)
    c.rotate(0.035)
    boite(c, -520, -470, 1040, 940, "#EFE7D2")
    ecrit(c, "LE COURRIER DE PARIS", 0, -380, 76, ENCRE)
    trait(c, [(-480, -350), (480, -350)], ENCRE, 5)
    ecrit(c, "MAI 1925", -480, -318, 22, ENCRE, ancre="gauche", gras=False)
    ecrit(c, "QUINZE CENTIMES", 480, -318, 22, ENCRE, ancre="droite", gras=False)
    trait(c, [(-480, -300), (480, -300)], ENCRE, 2.5)
    # surlignage du titre, qui claque
    ks = clamp((t - EV["journal_titre"]) / 0.22)
    if ks > 0:
        c.rectangle(-430, -272, 860 * ks, 84)
        c.set_source_rgba(1.0, 0.84, 0.25, 0.85)
        c.fill()
    ecrit(c, "LA TOUR EIFFEL ROUILLE !", 0, -208, 68, ENCRE)
    ecrit(c, "SON ENTRETIEN COÛTE UNE FORTUNE", 0, -136, 38, "#B23A2E")
    # gravure : la tour piquée de rouille
    boite(c, -170, -100, 340, 420, "#E3DAC2", ep=3)
    tour(c, 0, 300, 360, couleur="#8A8172", ep=3)
    for rx, ry, rr in ((-30, 200, 16), (38, 120, 12), (-8, 40, 9), (60, 250, 14), (-70, 270, 11), (10, -20, 7)):
        ellipse(c, rx, ry, rr, rr * 0.8, "#C8642A", ep=2)
    ecrit(c, "FAUT-IL LA DÉMONTER ?", 0, 360, 26, ENCRE)
    for k, x0 in enumerate((-480, 200)):
        lignes_texte(c, x0, -80, 280, 26, graine=k)
    lignes_texte(c, -480, 400, 960, 3, pas=20, graine=5)
    # cercle rouge tracé à la main autour du sous-titre
    kc = clamp((t - EV["journal_cercle"]) / 0.30)
    if kc > 0:
        pts = [(math.cos(a) * 400 + 6 * math.sin(a * 3), -148 + math.sin(a) * 44)
               for a in np.linspace(-2.6, -2.6 + 2 * math.pi * 1.06 * kc, 60)]
        trait(c, pts, "#E0392B", 8)
    c.restore()
    # la main gantée de Lustig tient le journal
    trait(c, [(2300, 1300), (1580, 960)], ENCRE, 150)
    trait(c, [(2300, 1300), (1580, 960)], PRUNE, 140)
    ellipse(c, 1548, 946, 70, 58, "#A9A9B5", angle=0.5)
    ellipse(c, 1508, 906, 30, 22, "#A9A9B5", angle=0.9, ep=3.5)
    sc.flaque(980, 520, 760, 460, CHAUD, 0.78)
    sc.lueur(1010, 330, 420, CHAUD, 0.30)
    return sc


# ================================================================== P8 · le faux papier à en-tête
CLIENTS = [dict(corps="#4E6E8E", chapeau="casquette", couleur_chapeau="#3B4A5E", detail="bretelles", cravate=None, col=None),
           dict(corps="#5F7A52", cheveux="couronne", couleur_cheveux="#8A8A8A", detail="tablier", peau="#E9B98A"),
           dict(corps=ROUILLE, chapeau="melon", couleur_chapeau="#4A3526", ruban="#2A1E18", moustache="grosse", detail="gilet",
                cravate="#3A2A22", peau="#F2C9A0"),
           dict(corps="#7A5C8E", chapeau="melon", couleur_chapeau="#2E2A36", cravate="#C9362B"),
           dict(corps="#8E6E3E", cheveux="raie", couleur_cheveux="#B5622E", moustache="fine", peau="#F2C9A0"),
           dict(corps="#3E6E7A", chapeau="casquette", couleur_chapeau="#6B4A33", detail="bretelles", cravate=None, peau="#E3AE7E")]


def p8_faux_papier(t):
    sc = Scene(ambiance=(0.31, 0.34, 0.46))
    c = sc.art
    poussee(sc, "P8_faux_papier", t, 1.0, 1.07, 960, 545, 990, 530)
    # chambre d'hôtel : papier peint rayé, lambris, parquet
    c.rectangle(-300, -300, L + 600, H + 600)
    source(c, "#8C6A5A")
    c.fill()
    for k in range(-4, 40):
        c.rectangle(k * 64, -300, 30, 920)
        source(c, "#96756A")
        c.fill()
    boite(c, -300, 610, L + 600, 200, "#5E4034")
    boite(c, -300, 604, L + 600, 14, "#D9B45A", ep=3)
    boite(c, -300, 800, L + 600, 400, "#7A5236")
    for k in range(-3, 24):
        trait(c, [(k * 120 + 40, 812), (k * 120 - 60, 1100)], ENCRE, 2.2, alpha=0.45)
    fenetre_nuit(c, sc, 150, 170, 300, 400, t, tour_x=0.6, rideaux="#3F5A7A")
    # porte de la chambre, numérotée
    boite(c, 1560, 210, 250, 594, "#6B4A33")
    boite(c, 1588, 240, 194, 240, "#7A573D", ep=3)
    boite(c, 1588, 510, 194, 262, "#7A573D", ep=3)
    ellipse(c, 1592, 520, 11, 11, OR)
    ellipse(c, 1685, 180, 34, 24, "#D9B45A")
    ecrit(c, "27", 1685, 190, 28, ENCRE)
    # diplôme et pendule
    boite(c, 560, 200, 250, 180, "#D9B45A")
    boite(c, 576, 216, 218, 148, CREME, ep=3)
    ecrit(c, "DIPLÔME", 685, 262, 30, ENCRE)
    ecrit(c, "(FAUX)", 685, 296, 22, "#B23A2E")
    ellipse(c, 685, 334, 16, 16, "#C9362B", ep=3)
    horloge(c, 1380, 250, 56, heure=2.4)
    calendrier(c, 1130, 190, 116)
    # --- Lustig, assis derrière son bureau
    montre = t >= EV["papier"]
    lustig(c, 900, 760, 1.5, assis=True, face=1, regard=(0.8, -0.2) if montre else (0.2, 0.6),
           paupieres=0.2 if montre else 0.5, bras_d=(96, -70) if montre else None,
           saut=max(0.0, ressort(t, EV["papier"], 3.5, 7)) * 12, cligne=oeil_clignant(t, [R["v8"]["debut"] + 0.9]),
           bouche="sourire" if t >= EV["tampon_ministere"] else "rictus", ombre="g")
    # --- le bureau et ce qu'il porte
    poly(c, [(470, 668), (1420, 668), (1480, 742), (410, 742)], BOIS)
    poly(c, [(560, 680), (1330, 680), (1366, 730), (524, 730)], "#2F6B4F", ep=3)
    boite(c, 410, 742, 1070, 26, "#4A2F22")
    boite(c, 436, 768, 1018, 190, "#553526")
    for x0 in (466, 800, 1134):
        c.rectangle(x0, 792, 290, 140)
        c.set_line_width(3)
        source(c, "#3A241A")
        c.stroke()
        ellipse(c, x0 + 145, 862, 9, 9, OR, ep=3)
    # machine à écrire
    boite(c, 560, 640, 210, 76, "#23262F", r=10)
    boite(c, 596, 560, 138, 90, CREME, ep=3)
    for k in range(4):
        trait(c, [(610, 580 + k * 14), (720 - 20 * (k == 3), 580 + k * 14)], "#8E8778", 3)
    boite(c, 548, 628, 234, 16, "#3A3D48", r=6)
    for i in range(7):
        for j in range(2):
            ellipse(c, 584 + i * 27, 668 + j * 22, 8, 6, CREME, ep=2)
    if parle(t, R["v8"]["debut"], EV["papier"], 0.09):
        ellipse(c, 665, 600, 6, 6, ENCRE, contour=False)
    lampe_banquier(c, sc, 1300, 716)
    sc.cone(1300, 622, 60, 190, 742, CHAUD, 0.7)
    # tampons, encreur, pile d'enveloppes
    boite(c, 1090, 700, 90, 20, "#27507A", r=4)
    for k, x0 in enumerate((1010, 1048)):
        boite(c, x0, 676, 24, 40, "#6B4A33", r=5)
        ellipse(c, x0 + 12, 672, 15, 11, "#3A2A22")
    for k in range(5):
        poly(c, [(1152 + k * 3, 716 - k * 7), (1250 + k * 3, 716 - k * 7), (1256 + k * 3, 724 - k * 7), (1146 + k * 3, 724 - k * 7)],
             CREME, ep=2.5)
    # --- lumière
    for sx, yb in ((900, 930), (1500, 900)):
        trait(c, [(sx, -300), (sx, 100)], ENCRE, EP * 0.8)
        poly(c, [(sx - 30, 100), (sx + 30, 100), (sx + 62, 140), (sx - 62, 140)], "#8C2F39")
        ellipse(c, sx, 142, 40, 9, "#FFF2C4", ep=EP * 0.6)
        sc.lueur(sx, 142, 60, (1.0, 0.9, 0.6), 0.9, "emi")
        sc.cone(sx, 146, 62, 380, yb, CHAUD, 0.78)
    # --- le faux papier, tenu au premier plan (comme une pièce à conviction)
    kp = claque(t, EV["papier"], 0.18, 1.6)
    if kp > 0:
        h = sc.hud
        h.save()
        h.translate(1500, 560 + (1 - min(kp, 1.12)) * 700)
        h.rotate(0.07)
        boite(h, -230, -310, 460, 620, "#F6F0DC")
        ecrit(h, "RÉPUBLIQUE FRANÇAISE", 0, -262, 24, ENCRE, gras=False)
        ecrit(h, "MINISTÈRE", 0, -200, 54, ENCRE)
        ecrit(h, "DES POSTES ET TÉLÉGRAPHES", 0, -158, 27, ENCRE)
        trait(h, [(-190, -134), (190, -134)], ENCRE, 3)
        ecrit(h, "OBJET : VENTE DE LA TOUR EIFFEL", -190, -86, 22, "#7A2E2E", ancre="gauche")
        for k in range(8):
            trait(h, [(-190, -40 + k * 34), (190 - 110 * (k == 7), -40 + k * 34)], "#B9B2A0", 4)
        ecrit(h, "Le directeur adjoint,", -190, 260, 22, ENCRE, ancre="gauche", gras=False)
        courbe(h, (30, 262), (70, 220), (90, 290), (130, 244), "#1B2A7A", 4)
        courbe(h, (130, 244), (150, 226), (170, 270), (200, 250), "#1B2A7A", 4)
        kt = claque(t, EV["tampon_ministere"], 0.12, 2.6)
        if kt > 0:
            e = 2.2 - 1.2 * min(kt, 1.0)
            h.save()
            h.translate(120, 150)
            h.rotate(-0.2)
            h.scale(e, e)
            h.set_source_rgba(0.15, 0.31, 0.6, 0.9)
            h.set_line_width(7)
            h.arc(0, 0, 74, 0, 2 * math.pi)
            h.stroke()
            h.arc(0, 0, 56, 0, 2 * math.pi)
            h.set_line_width(3)
            h.stroke()
            texte(h, "OFFICIEL", 0, 10, 26, police="Kalam", gras=True, couleur="#27507A", alpha=0.9)
            h.restore()
        # la main gantée qui tient la feuille
        ellipse(h, -214, 250, 46, 38, "#A9A9B5", angle=0.4)
        h.restore()
    # --- les six ferrailleurs convoqués : six portraits qui claquent l'un après l'autre
    for k, look in enumerate(CLIENTS):
        kk = claque(t, EV["six"] + k * 0.09, 0.14, 2.2)
        if kk <= 0:
            continue
        h = sc.hud
        h.save()
        h.translate(150 + k * 172, 930)
        h.scale(min(kk, 1.15), min(kk, 1.15))
        h.rotate((-0.05, 0.04, -0.02, 0.05, -0.04, 0.03)[k])
        boite(h, -72, -92, 144, 184, CREME, r=6)
        h.save()
        h.rectangle(-60, -80, 120, 124)
        h.clip()
        h.rectangle(-60, -80, 120, 124)
        source(h, "#7C95A8")
        h.fill()
        perso(h, 0, 78, 0.62, assis=True, face=(1 if k % 2 else -1), bouche="neutre", **look)
        h.restore()
        h.rectangle(-60, -80, 120, 124)
        remplir_tracer(h, None, ep=3)
        ecrit(h, f"N° {k + 1}", 0, 78, 28, ENCRE)
        h.restore()
    return sc


# ================================================================== P9a · le pot-de-vin
def p9a_pot_de_vin(t):
    sc = Scene(ambiance=(0.36, 0.40, 0.54), flou=30, vignette=0.7)
    c = sc.art
    poussee(sc, "P9a_pot_de_vin", t, 1.03, 1.10, 960, 540, 930, 550)
    table_dessus(c, tapis="#2F6B4F")
    tasse(c, 1500, 300, t, 0.9)
    # le contrat, déjà tamponné, glissé sur le côté
    c.save()
    c.translate(1420, 700)
    c.rotate(0.22)
    boite(c, -210, -270, 420, 540, "#F6F0DC")
    ecrit(c, "CONTRAT DE VENTE", 0, -214, 36, ENCRE)
    for k in range(7):
        trait(c, [(-170, -160 + k * 44), (170, -160 + k * 44)], "#B9B2A0", 4)
    c.rotate(-0.4)
    c.set_source_rgba(0.82, 0.16, 0.13, 0.9)
    c.set_line_width(8)
    c.rectangle(-130, -46, 260, 92)
    c.stroke()
    texte(c, "VENDU", 0, 30, 84, police="Bangers", couleur="#D12A22", espacement=4, alpha=0.9)
    c.restore()
    # la main de Poisson pousse les billets
    k1 = ease_in_out((t - DEBUT["P9a_pot_de_vin"]) / 0.45)
    gx = 2100 - 1280 * k1
    ex, ey, sx, sy = gx + 110, 410, gx + 700, -260                # la main, puis l'épaule hors champ (en haut à droite)
    trait(c, [(sx, sy), (ex + 0.08 * (sx - ex), ey + 0.08 * (sy - ey))], ENCRE, 124)
    trait(c, [(sx, sy), (ex + 0.08 * (sx - ex), ey + 0.08 * (sy - ey))], ROUILLE, 114)
    trait(c, [(ex + 0.12 * (sx - ex), ey + 0.12 * (sy - ey)), (ex + 0.04 * (sx - ex), ey + 0.04 * (sy - ey))], ENCRE, 128)
    trait(c, [(ex + 0.12 * (sx - ex), ey + 0.12 * (sy - ey)), (ex + 0.04 * (sx - ex), ey + 0.04 * (sy - ey))], CREME, 118)
    for k in range(5):
        billet(c, gx - 190 - 16 * k, 400 + 18 * k, -0.20 + 0.09 * k, ("#BFD9C2", "#C7D3E8", "#E3CFC0")[k % 3])
    ellipse(c, gx + 80, 432, 62, 54, "#F2C9A0")
    boite(c, gx - 420, 250, 300, 54, CREME, r=8)
    ecrit(c, "PRIX DE VENTE", gx - 270, 288, 30, ENCRE)
    # l'enveloppe du pot-de-vin
    ke = claque(t, EV["enveloppe"], 0.16, 2.0)
    if ke > 0:
        c.save()
        c.translate(620, 740)
        c.rotate(-0.10)
        c.scale(min(ke, 1.12), min(ke, 1.12))
        for k in range(3):
            billet(c, -20 + 30 * k, -96, 0.05 * (k - 1), ("#C7D3E8", "#BFD9C2", "#E3CFC0")[k], 0.8)
        boite(c, -230, -110, 460, 230, "#C9A66B", r=8)
        poly(c, [(-230, -110), (230, -110), (0, 30)], "#B8935A")
        boite(c, -150, 40, 300, 60, CREME, r=6)
        ecrit(c, "POT-DE-VIN", 0, 84, 40, "#C9362B")
        c.restore()
    # la main gantée de Lustig ramasse le tout
    if t >= EV["main_gantee"]:
        k2 = ease_in_out((t - EV["main_gantee"]) / 0.3)
        hx = -500 + 760 * k2
        trait(c, [(hx - 700, 1150), (hx, 800)], ENCRE, 150)
        trait(c, [(hx - 700, 1150), (hx, 800)], PRUNE, 140)
        ellipse(c, hx + 40, 780, 76, 62, "#A9A9B5", angle=-0.4)
        ellipse(c, hx + 96, 750, 32, 22, "#A9A9B5", angle=-0.2, ep=3.5)
    sc.flaque(900, 540, 760, 450, CHAUD, 0.78)
    return sc


# ================================================================== P9b · la gare, le train de Vienne
def p9b_gare(t):
    sc = Scene(ambiance=(0.30, 0.35, 0.56), flou=11)
    c = sc.art
    poussee(sc, "P9b_gare", t, 1.0, 1.06, 960, 560, 990, 545)
    c.rectangle(-300, -300, L + 600, H + 600)
    source(c, "#1D2748")
    c.fill()
    # verrière de la gare
    for k in range(-1, 9):
        trait(c, [(k * 260, 330), (k * 260 + 130, 60), (k * 260 + 260, 330)], "#3A4668", 8)
    boite(c, -300, 318, L + 600, 26, "#2B3558")
    # le train : il s'ébranle à la fin du plan
    kd = clamp((t - EV["train_part"]) / 0.9)
    dx = 420 * kd * kd
    c.save()
    c.translate(dx, math.sin(t * 30) * 1.5 * (kd > 0))
    for wx in (-1500, 320):
        boite(c, wx, 400, 1760, 370, "#2F5D4A", r=18)
        boite(c, wx, 400, 1760, 50, "#27503F", r=18)
        boite(c, wx, 590, 1760, 16, OR, ep=3)
        for i in range(6):
            fx = wx + 90 + i * 270
            if wx == 320 and i == 2:
                continue
            boite(c, fx, 470, 190, 104, "#F3D48A", r=8)
            sc.emi.rectangle(fx + dx, 470, 190, 104)
            sc.emi.set_source_rgba(1.0, 0.8, 0.4, 0.42)
            sc.emi.fill()
            trait(c, [(fx + 95, 470), (fx + 95, 574)], ENCRE, 3)
        for i in range(4):
            ellipse(c, wx + 220 + i * 440, 790, 54, 54, "#16181F")
            ellipse(c, wx + 220 + i * 440, 790, 22, 22, "#8E949E")
        boite(c, wx - 40, 730, 40, 30, "#23262F")
    # la porte du wagon et la plaque de destination
    boite(c, 860, 440, 170, 330, "#27503F", r=10)
    boite(c, 884, 462, 122, 120, "#F3D48A", r=6)
    boite(c, 1090, 620, 470, 84, CREME, r=8)
    ecrit(c, "PARIS — VIENNE", 1325, 678, 50, ENCRE)
    c.restore()
    if t >= EV["gare_etiquette"]:
        sc.lueur(1325 + dx, 662, 330, CHAUD, 0.6)
    # quai, bordure, panneau suspendu
    boite(c, -300, 820, L + 600, 130, "#737889")
    boite(c, -300, 820, L + 600, 18, "#E8E2D0", ep=3)
    boite(c, -300, 944, L + 600, 400, "#3C4257")
    for k in range(-3, 24):
        trait(c, [(k * 130 + 30, 838), (k * 130, 944)], ENCRE, 2.2, alpha=0.5)
    for sx in (250, 590):
        trait(c, [(sx, -300), (sx, 150)], ENCRE, 4)
    boite(c, 190, 150, 460, 110, "#27507A", r=8)
    c.rectangle(202, 162, 436, 86)
    c.set_line_width(3)
    source(c, CREME)
    c.stroke()
    ecrit(c, "GARE DE L'EST", 420, 224, 50, CREME)
    horloge(c, 760, 205, 62, heure=23.9)
    trait(c, [(760, -300), (760, 143)], ENCRE, 4)
    # réverbère du quai
    boite(c, 1612, 300, 18, 530, "#23262F")
    poly(c, [(1588, 300), (1654, 300), (1642, 232), (1600, 232)], "#FFF2C4")
    poly(c, [(1580, 232), (1662, 232), (1621, 200)], "#23262F")
    sc.lueur(1621, 268, 70, (1.0, 0.9, 0.6), 1.0, "emi")
    sc.cone(1621, 300, 44, 380, 900, CHAUD, 0.8)
    sc.flaque(1621, 890, 400, 60, CHAUD, 0.5)
    sc.lueur(420, 205, 330, CHAUD, 0.7)
    sc.cone(420, 344, 90, 340, 900, CHAUD, 0.6)
    sc.flaque(420, 880, 340, 60, CHAUD, 0.4)
    sc.cone(945, 440, 80, 330, 900, CHAUD, 0.75)
    sc.flaque(945, 880, 340, 60, CHAUD, 0.5)
    # vapeur de la locomotive
    for k in range(7):
        ph = (t * 0.5 + k / 7) % 1
        ellipse(c, -40 + ph * 700, 760 - ph * 260 - 30 * math.sin(k), 60 + 90 * ph, 44 + 60 * ph,
                (0.9, 0.92, 0.96, 0.5 * (1 - ph)), contour=False)
    # --- Lustig et sa valise : il marche vers la porte, saute dans le wagon
    a, b = DEBUT["P9b_gare"], EV["train_part"] - 0.15
    k = clamp((t - a) / (b - a))
    if t < b:
        s, x, y = 1.55, 330 + 560 * k, 905
        ph = t * 13
        yt = y - 174 * s - abs(math.sin(ph)) * 7
        mx, my = x + 86 * 0.40 * s + 26 * s, yt + 122 * 0.30 * s + 92 * s
        # la valise, d'où dépassent des billets
        for kb, (bx, rot) in enumerate(((-34, -0.35), (6, 0.1), (40, 0.4))):
            billet(c, mx + bx, my + 6, rot + math.pi / 2, ("#BFD9C2", "#C7D3E8", "#E3CFC0")[kb], 0.32)
        boite(c, mx - 76, my + 16, 152, 104, "#8A5A34", r=10)
        boite(c, mx - 76, my + 52, 152, 14, "#5A3A22", ep=3)
        for vx in (-40, 40):
            boite(c, mx + vx - 9, my + 44, 18, 28, OR, ep=3)
        lustig(c, x, y, s, face=1, marche=ph, saut=abs(math.sin(ph)) * 7, penche=0.25, regard=(-0.8, 0),
               bras_d=(26, 92), cligne=oeil_clignant(t, [a + 0.8]), bouche="sourire", ombre="g")
    cartouche_tape(sc.hud, t, EV["gare_etiquette"], "GARE DE L'EST", 80, 880, 56, accent=OR, sous_titre="DIRECTION : VIENNE",
                   taille_st=38)
    return sc


# ================================================================== P10 · Poisson ne porte pas plainte
def p10_honte(t):
    sc = Scene(ambiance=(0.30, 0.33, 0.45))
    c = sc.art
    poussee(sc, "P10_honte", t, 1.0, 1.08, 960, 545, 930, 535)
    # bureau du ferrailleur : mur de briques, enseigne, étagères de ferraille
    c.rectangle(-300, -300, L + 600, H + 600)
    source(c, "#8E5F4C")
    c.fill()
    for j in range(16):
        trait(c, [(-300, j * 44), (L + 300, j * 44)], "#75493A", 2.5)
        for i in range(-2, 22):
            xx = i * 110 + (55 if j % 2 else 0)
            trait(c, [(xx, j * 44), (xx, j * 44 + 44)], "#75493A", 2.5)
    boite(c, -300, 640, L + 600, 170, "#5E4034")
    boite(c, -300, 800, L + 600, 400, "#6C6F7C")
    boite(c, 520, 110, 880, 120, "#23262F", r=8)
    ecrit(c, "POISSON & Cie", 960, 168, 60, OR)
    ecrit(c, "FERS ET MÉTAUX EN GROS", 960, 212, 30, CREME)
    sc.lueur(960, 170, 520, CHAUD, 0.55)
    # étagères : engrenages, tuyaux, poutrelles
    for sy in (330, 470):
        boite(c, 110, sy, 420, 16, "#4A3122")
    for gx, gy, gr in ((180, 290, 38), (290, 300, 28), (420, 286, 42), (200, 436, 32), (330, 430, 38), (450, 440, 28)):
        ellipse(c, gx, gy, gr, gr, "#8E949E")
        ellipse(c, gx, gy, gr * 0.4, gr * 0.4, "#5E6470", ep=3)
        for a in range(8):
            ang = a * math.pi / 4
            trait(c, [(gx + math.cos(ang) * gr, gy + math.sin(ang) * gr), (gx + math.cos(ang) * (gr + 8), gy + math.sin(ang) * (gr + 8))],
                  ENCRE, 7)
    for k in range(4):
        boite(c, 110 + k * 26, 500, 18, 140, "#6B7078", ep=3)
    calendrier(c, 1500, 290, 116)
    horloge(c, 1720, 350, 54, heure=9.7)
    # Poisson, assis, rouge de honte
    reg = (-1, 0.3) if int((t - DEBUT["P10_honte"]) / 0.45) % 2 == 0 else (1, 0.3)
    renonce = t >= EV["plainte_barree"]
    xh, yh, Rt = poisson(c, 960, 770, 1.55, assis=True, face=1 if reg[0] > 0 else -1, regard=reg, sourcils="inquiet",
                         bouche="neutre" if not renonce else "o", sueur=True, paupieres=0.25,
                         cligne=oeil_clignant(t, [DEBUT["P10_honte"] + 1.3]),
                         saut=max(0.0, ressort(t, EV["plainte_barree"], 3, 6)) * 10, ombre="d")
    for cote in (-1, 1):
        ellipse(c, xh + cote * Rt * 0.50, yh + Rt * 0.26, Rt * 0.17, Rt * 0.10, (0.9, 0.3, 0.3, 0.55), contour=False)
    # le bureau
    poly(c, [(520, 668), (1400, 668), (1460, 742), (460, 742)], "#6B7078")
    boite(c, 460, 742, 1000, 26, "#4E525C")
    boite(c, 486, 768, 948, 190, "#5E6470")
    for x0 in (516, 986):
        c.rectangle(x0, 792, 418, 140)
        c.set_line_width(3)
        source(c, "#3F434C")
        c.stroke()
    telephone(c, 1300, 722, 1.1)
    lampe_banquier(c, sc, 640, 716)
    sc.cone(640, 622, 60, 190, 742, CHAUD, 0.7)
    boite(c, 1130, 690, 90, 30, "#8A5A34", r=4)                                          # boîte à cigares
    # suspension
    trait(c, [(960, -300), (960, 250)], ENCRE, EP * 0.8)
    poly(c, [(930, 250), (990, 250), (1022, 290), (898, 290)], "#3A3D48")
    ellipse(c, 960, 292, 40, 9, "#FFF2C4", ep=EP * 0.6)
    sc.lueur(960, 292, 60, (1.0, 0.9, 0.6), 0.9, "emi")
    sc.cone(960, 296, 62, 420, 800, CHAUD, 0.8)
    # --- la plainte, au premier plan : remplie, puis barrée, puis lâchée
    kp = claque(t, EV["plainte"], 0.18, 1.6)
    if kp > 0:
        h = sc.hud
        chute = ease_in_out((t - EV["plainte_barree"] - 0.45) / 0.35) if renonce else 0
        h.save()
        h.translate(400, 600 + (1 - min(kp, 1.1)) * 700 + chute * 800)
        h.rotate(-0.06 - 0.3 * chute)
        boite(h, -230, -300, 460, 600, "#F6F0DC")
        ecrit(h, "COMMISSARIAT DE POLICE", 0, -250, 28, ENCRE, gras=False)
        ecrit(h, "PLAINTE", 0, -180, 70, ENCRE)
        trait(h, [(-190, -156), (190, -156)], ENCRE, 3)
        ecrit(h, "VICTIME :", -190, -100, 26, "#7A2E2E", ancre="gauche")
        ecrit(h, "A. POISSON", -40, -100, 26, ENCRE, ancre="gauche", gras=False)
        ecrit(h, "MOTIF :", -190, -40, 26, "#7A2E2E", ancre="gauche")
        ecrit(h, "ON M'A VENDU", -190, 10, 30, ENCRE, ancre="gauche")
        ecrit(h, "LA TOUR EIFFEL", -190, 54, 30, ENCRE, ancre="gauche")
        for k in range(4):
            trait(h, [(-190, 110 + k * 36), (190 - 100 * (k == 3), 110 + k * 36)], "#B9B2A0", 4)
        if renonce:
            kb = claque(t, EV["plainte_barree"], 0.14, 2.0)
            for p0, p1 in (((-200, -270), (200, 270)), ((200, -270), (-200, 270))):
                trait(h, [(p0[0] * kb, p0[1] * kb), (p1[0] * kb, p1[1] * kb)], "#E0392B", 18)
        h.restore()
    return sc


# ================================================================== P11 · un mois plus tard
def p11_retour(t):
    sc = Scene(ambiance=(0.31, 0.34, 0.46))
    poussee(sc, "P11_retour", t, 1.0, 1.09, 960, 545, 930, 525)
    salon(sc, t, tp=EV["pancarte2"], mois="JUIN", bis=True)
    c = sc.art
    kr = clamp((t - EV["lustig_revient"]) / 0.28)
    if kr > 0:
        pointe = t >= EV["pancarte2"] - 0.15
        clin = t >= EV["fin"] - 0.25
        x = 120 + 280 * ease_in_out(kr)
        lustig(c, x, 930, 1.72, face=1, marche=t * 13 if kr < 1 else None, regard=(1, -0.4) if pointe else (0.6, 0),
               bras_d=(118, -96) if pointe else None, saut=max(0.0, ressort(t, EV["pancarte2"] - 0.15, 3.5, 7)) * 14,
               clin=clin, bouche="sourire" if clin else ("ouverte" if parle(t, EV["lustig_revient"], EV["fin"]) else "rictus"),
               ombre="g")
    cartouche_tape(sc.hud, t, EV["juin"], "UN MOIS PLUS TARD", 80, 900, 50, accent=OR, sous_titre="HÔTEL DE CRILLON, JUIN 1925",
                   taille_st=34)
    sc.noir = clamp((t - (FIN["P11_retour"] - 0.45)) / 0.40)
    return sc


SUITE = {
    "P7_journal": p7_journal,
    "P8_faux_papier": p8_faux_papier,
    "P9a_pot_de_vin": p9a_pot_de_vin,
    "P9b_gare": p9b_gare,
    "P10_honte": p10_honte,
    "P11_retour": p11_retour,
}
