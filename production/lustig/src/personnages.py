"""Personnages originaux et accessoires récurrents, dessinés en vecteurs et pilotés par une « pose ».

- Victor Lustig : grand, étroit, manteau prune évasé, tête en œuf, haut-de-forme, fine moustache
  bouclée, cicatrice sur la joue gauche (détail historique), gants gris.
- André Poisson : petit, carré comme une enclume, veste ocre rouille, chapeau melon,
  moustache de morse, gros nez.
- Ferrailleurs : silhouettes de dos, casquettes, liseré de lumière.
- La tour Eiffel : silhouette treillissée, éclairage chaud.
"""
import math

from dessin import (ENCRE, EP, courbe, degrade_lin, degrade_rad, ellipse, halo, membre, poly, remplir_tracer,
                    rrect, source, trait)

PRUNE_OMBRE, PRUNE, PRUNE_CLAIR = "#3A1C42", "#5B2D63", "#7E4688"
PEAU_L, PEAU_L_OMBRE = "#E9C29E", "#C9977A"
GANT = "#C3BCCD"
CHAPEAU = "#1C1724"

OCRE_OMBRE, OCRE, OCRE_CLAIR = "#7A3B1C", "#B4612C", "#D98A47"
PEAU_P, PEAU_P_OMBRE = "#E8B28C", "#C68663"
MELON = "#2E221D"
MOUSTACHE_P = "#5A3A28"


def ik(epaule, cible, l1, l2, pli=1):
    """Cinématique inverse à deux segments : renvoie le coude et la main (la main est ramenée à portée)."""
    ex, ey = epaule
    dx, dy = cible[0] - ex, cible[1] - ey
    d = max(1e-3, min(math.hypot(dx, dy), l1 + l2 - 1e-3))
    a = math.atan2(dy, dx)
    cosb = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)
    b = math.acos(max(-1, min(1, cosb)))
    coude = (ex + l1 * math.cos(a + pli * b), ey + l1 * math.sin(a + pli * b))
    main = (ex + d * math.cos(a), ey + d * math.sin(a))
    return coude, main


# ============================================================================== LUSTIG
LUSTIG_DEFAUT = dict(incl=0.0, tete=0.0, regard=0.0, clin=0.0, sourire=0.4, chapeau=0.0,
                     main_d=(98, -250), main_g=(-98, -250), doigt_d=False, marche=None, sourcil=0.0,
                     lumiere=1.0)


def lustig(c, x, y, s, **pose):
    p = dict(LUSTIG_DEFAUT, **pose)
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.rotate(p["incl"])

    # --- jambes (marche : angle alterné)
    phase = p["marche"]
    for cote in (-1, 1):
        ang = 0.0 if phase is None else 0.38 * math.sin(phase + (0 if cote < 0 else math.pi))
        hanche = (cote * 30, -112)
        pied = (hanche[0] + 112 * math.sin(ang), hanche[1] + 112 * math.cos(ang))
        membre(c, [hanche, pied], "#221B2B", 30)
        # chaussure pointue
        c.save()
        c.translate(*pied)
        poly(c, [(-18, -6), (34 * (1 if cote > 0 else 0.9), -4), (40, 6), (-18, 8)], "#0F0C14", ep=5)
        trait(c, [(-6, -2), (18, -2)], "#5E5670", 3)
        c.restore()

    # --- bras arrière (gauche du personnage = côté gauche de l'image)
    ep_g = (-70, -418)
    coude, main = ik(ep_g, p["main_g"], 130, 122, pli=1)
    membre(c, [ep_g, coude, main], PRUNE_OMBRE, 34)
    ellipse(c, main[0], main[1], 21, 21, GANT, ep=5)

    # --- manteau
    c.move_to(-78, -442)
    c.curve_to(-96, -330, -112, -200, -126, -104)
    c.line_to(126, -104)
    c.curve_to(112, -200, 96, -330, 78, -442)
    c.close_path()
    g = degrade_lin(-130, 0, 130, 0, [(0, PRUNE_OMBRE), (0.55 if p["lumiere"] > 0 else 0.45, PRUNE),
                                       (1, PRUNE_CLAIR if p["lumiere"] > 0 else PRUNE_OMBRE)])
    remplir_tracer(c, g)
    # chemise, plastron, cravate
    poly(c, [(-26, -442), (0, -332), (26, -442)], "#EFE6D6", ep=5)
    poly(c, [(-8, -430), (8, -430), (5, -360), (0, -350), (-5, -360)], "#2A1530", ep=4)
    # revers
    poly(c, [(-26, -442), (0, -332), (-34, -380), (-50, -440)], PRUNE_CLAIR, ep=5)
    poly(c, [(26, -442), (0, -332), (34, -380), (50, -440)], PRUNE_CLAIR, ep=5)
    trait(c, [(0, -332), (0, -110)], ENCRE, 5)
    for by in (-300, -238, -176):
        ellipse(c, -14, by, 6, 6, "#E3B341", ep=3)
    # col relevé
    poly(c, [(-56, -440), (-80, -506), (-30, -452)], PRUNE, ep=5)
    poly(c, [(56, -440), (80, -506), (30, -452)], PRUNE_OMBRE, ep=5)

    # --- tête (inclinable autour du cou)
    c.save()
    c.translate(0, -468)
    c.rotate(p["tete"])
    c.translate(0, 468)
    tete_g = degrade_rad(18 * p["lumiere"], -575, 120, [(0, "#F6D8B9"), (0.6, PEAU_L), (1, PEAU_L_OMBRE)])
    ellipse(c, 0, -546, 60, 82, tete_g)
    # oreille
    ellipse(c, -58, -540, 10, 16, PEAU_L_OMBRE, ep=4)
    # sourcils (anguleux, le gauche plus haut : air rusé)
    sc = p["sourcil"]
    for cote, haut in ((-1, 6), (1, 0)):
        bx = cote * 24 + p["regard"] * 6
        trait(c, [(bx - 15, -572 - haut - sc * 8), (bx, -580 - haut - sc * 10), (bx + 15, -574 - haut * 0.4 - sc * 8)],
              ENCRE, 6)
    # yeux en amande
    for cote in (-1, 1):
        ex, ey = cote * 24 + p["regard"] * 8, -556
        if cote == 1 and p["clin"] > 0.5:
            courbe(c, (ex - 12, ey), (ex - 4, ey + 7), (ex + 4, ey + 7), (ex + 12, ey), ENCRE, 6)
        else:
            ellipse(c, ex, ey, 12, 8 * (1 - 0.6 * p["clin"] * (cote == 1)), "#FFFFFF", ep=4)
            ellipse(c, ex + p["regard"] * 4, ey, 6, 6 * (1 - 0.6 * p["clin"] * (cote == 1)), "#1A1424", contour=False)
            ellipse(c, ex + p["regard"] * 4 + 2, ey - 2, 2, 2, "#FFFFFF", contour=False)
    # nez long
    poly(c, [(2, -552), (18, -514), (-1, -510)], "#DDAE89", ep=4)
    # moustache fine bouclée
    for cote in (-1, 1):
        courbe(c, (0, -500), (cote * 18, -506), (cote * 36, -500), (cote * 42, -510), "#1E1520", 7)
        ellipse(c, cote * 44, -514, 4, 4, None, ep=4)
    # sourire en coin
    sr = p["sourire"]
    courbe(c, (-14, -482), (-4, -478 + 4 * sr), (8, -478 + 2 * sr), (18, -488 - 8 * sr), ENCRE, 5)
    # cicatrice (joue gauche du personnage = côté droit de l'image)
    trait(c, [(36, -530), (47, -503)], "#A55E55", 4)
    for k in range(3):
        yy = -526 + k * 9
        xx = 37.5 + k * 4
        trait(c, [(xx - 5, yy + 2), (xx + 5, yy - 2)], "#A55E55", 2.5)

    # --- haut-de-forme (se soulève et bascule)
    lev = p["chapeau"]
    c.save()
    c.translate(10, -618 - 64 * lev)
    c.rotate(-0.08 - 0.35 * lev)
    ellipse(c, 0, 0, 90, 15, CHAPEAU, ep=6)
    poly(c, [(-58, -4), (-62, -128), (62, -128), (58, -4)],
         degrade_lin(-60, 0, 60, 0, [(0, "#0F0C14"), (0.7, "#2B2433"), (1, "#3C3346")]), ep=6)
    poly(c, [(-59, -6), (-60, -30), (60, -30), (59, -6)], "#7B3F82", ep=5)
    ellipse(c, 0, -128, 62, 11, "#2B2433", ep=6)
    trait(c, [(34, -40), (36, -116)], "#5A5066", 6, alpha=0.8)
    c.restore()
    c.restore()  # fin tête

    # --- bras avant (droite de l'image)
    ep_d = (70, -418)
    coude, main = ik(ep_d, p["main_d"], 130, 122, pli=-1)
    membre(c, [ep_d, coude, main], PRUNE, 34)
    if p["doigt_d"]:
        ang = math.atan2(main[1] - coude[1], main[0] - coude[0])
        bout = (main[0] + 34 * math.cos(ang), main[1] + 34 * math.sin(ang))
        membre(c, [main, bout], GANT, 11, 4)
    ellipse(c, main[0], main[1], 22, 22, GANT, ep=5)
    c.restore()


# ============================================================================== POISSON
POISSON_DEFAUT = dict(sourcils=0.0, bouche=0.0, regard=0.0, main_d=(150, -150), main_g=(-150, -150),
                      tete=0.0, rebond=0.0)


def poisson(c, x, y, s, **pose):
    p = dict(POISSON_DEFAUT, **pose)
    c.save()
    c.translate(x, y - p["rebond"])
    c.scale(s, s)
    # jambes et bottes
    for cote in (-1, 1):
        membre(c, [(cote * 48, -86), (cote * 52, -10)], "#3B3A44", 44)
        ellipse(c, cote * 60, -6, 42, 18, "#3A2418", ep=6)
    # bras arrière
    coude, main = ik((-128, -312), p["main_g"], 95, 90, pli=1)
    membre(c, [(-128, -312), coude, main], OCRE_OMBRE, 46)
    ellipse(c, main[0], main[1], 27, 25, PEAU_P, ep=5)
    # corps en enclume
    c.move_to(-150, -336)
    c.line_to(150, -336)
    c.curve_to(150, -250, 126, -150, 112, -74)
    c.line_to(-112, -74)
    c.curve_to(-126, -150, -150, -250, -150, -336)
    c.close_path()
    remplir_tracer(c, degrade_lin(-150, 0, 150, 0, [(0, OCRE_OMBRE), (0.5, OCRE), (1, OCRE_CLAIR)]))
    poly(c, [(-34, -336), (0, -244), (34, -336)], "#F1E9DA", ep=5)
    for cote in (-1, 1):  # bretelles visibles dans l'encolure
        trait(c, [(cote * 22, -336), (cote * 8, -262)], "#3B2A22", 6)
    for by in (-214, -166, -118):
        ellipse(c, 0, by, 7, 7, "#3B2A22", ep=3)
    courbe(c, (8, -200), (40, -186), (64, -194), (82, -214), "#E3B341", 4)  # chaîne de montre
    # tête carrée-arrondie
    c.save()
    c.translate(0, -340)
    c.rotate(p["tete"])
    c.translate(0, 340)
    rrect(c, -98, -510, 196, 170, 72, degrade_rad(30, -460, 150, [(0, "#F7CDAA"), (0.65, PEAU_P), (1, PEAU_P_OMBRE)]))
    halo(c, -56, -418, 30, "#E46F5A", 0.45)
    halo(c, 56, -418, 30, "#E46F5A", 0.45)
    sc = p["sourcils"]
    for cote in (-1, 1):
        ex = cote * 38 + p["regard"] * 8
        ellipse(c, ex, -452 - sc * 4, 7, 8 + sc * 4, "#1A1424", contour=False)
        c.save()
        c.translate(ex, -474 - sc * 8)
        c.rotate(cote * (0.18 - sc * 0.35))
        rrect(c, -22, -6, 44, 12, 6, "#3B2A22", ep=0.1)
        c.restore()
    ellipse(c, 0, -420, 27, 23, "#D9876C")
    # moustache de morse
    c.move_to(-12, -404)
    c.curve_to(-60, -410, -92, -392, -86, -352)
    c.curve_to(-64, -372, -36, -378, 0, -380)
    c.curve_to(36, -378, 64, -372, 86, -352)
    c.curve_to(92, -392, 60, -410, 12, -404)
    c.close_path()
    remplir_tracer(c, MOUSTACHE_P)
    if p["bouche"] > 0.05:
        ellipse(c, 0, -364, 12 * p["bouche"] + 4, 14 * p["bouche"] + 3, "#5A1E22", ep=4)
    # chapeau melon
    ellipse(c, 0, -502, 122, 18, MELON, ep=6)
    c.move_to(-86, -506)
    c.curve_to(-86, -590, 86, -590, 86, -506)
    c.close_path()
    remplir_tracer(c, degrade_lin(-86, 0, 86, 0, [(0, "#1F1714"), (0.7, MELON), (1, "#5B463C")]))
    trait(c, [(-84, -516), (84, -516)], "#14100E", 9)
    courbe(c, (30, -570), (48, -560), (60, -545), (64, -525), "#7A6458", 6)
    c.restore()
    # bras avant
    coude, main = ik((128, -312), p["main_d"], 95, 90, pli=-1)
    membre(c, [(128, -312), coude, main], OCRE, 46)
    ellipse(c, main[0], main[1], 27, 25, PEAU_P, ep=5)
    c.restore()


# ============================================================================== FERRAILLEURS
def ferrailleur_de_dos(c, x, y, s, teinte="#2A2433", casquette="#3A3140", lumiere="#F2B45A"):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.move_to(-170, 0)
    c.curve_to(-160, -120, -110, -170, 0, -175)
    c.curve_to(110, -170, 160, -120, 170, 0)
    c.close_path()
    remplir_tracer(c, teinte)
    ellipse(c, 0, -230, 72, 78, "#3A2E2A")
    c.move_to(-78, -250)
    c.curve_to(-70, -320, 70, -320, 78, -250)
    c.close_path()
    remplir_tracer(c, casquette)
    # liseré de lumière (contre-jour)
    c.set_line_width(5)
    r = int(lumiere[1:3], 16) / 255, int(lumiere[3:5], 16) / 255, int(lumiere[5:7], 16) / 255
    c.set_source_rgba(*r, 0.7)
    c.arc(0, -230, 70, -2.6, -0.6)
    c.stroke()
    c.restore()


# ============================================================================== TOUR EIFFEL
def chemin_tour(c, x, y, h):
    w0 = 0.24 * h
    c.move_to(x - w0, y)
    c.curve_to(x - 0.20 * h, y - 0.08 * h, x - 0.17 * h, y - 0.14 * h, x - 0.15 * h, y - 0.19 * h)
    c.line_to(x - 0.085 * h, y - 0.38 * h)
    c.curve_to(x - 0.05 * h, y - 0.55 * h, x - 0.035 * h, y - 0.72 * h, x - 0.026 * h, y - 0.88 * h)
    c.line_to(x - 0.012 * h, y - 0.95 * h)
    c.line_to(x, y - 1.0 * h)
    c.line_to(x + 0.012 * h, y - 0.95 * h)
    c.line_to(x + 0.026 * h, y - 0.88 * h)
    c.curve_to(x + 0.035 * h, y - 0.72 * h, x + 0.05 * h, y - 0.55 * h, x + 0.085 * h, y - 0.38 * h)
    c.line_to(x + 0.15 * h, y - 0.19 * h)
    c.curve_to(x + 0.17 * h, y - 0.14 * h, x + 0.20 * h, y - 0.08 * h, x + w0, y)
    c.line_to(x + 0.125 * h, y)
    c.curve_to(x + 0.11 * h, y - 0.07 * h, x + 0.05 * h, y - 0.115 * h, x, y - 0.118 * h)
    c.curve_to(x - 0.05 * h, y - 0.115 * h, x - 0.11 * h, y - 0.07 * h, x - 0.125 * h, y)
    c.close_path()


def tour_eiffel(c, x, y, h, corps="#3E2C24", treillis="#C98B45", lumieres=True, ep=EP, alpha_treillis=0.55,
                t=0.0):
    chemin_tour(c, x, y, h)
    remplir_tracer(c, degrade_lin(x - 0.24 * h, 0, x + 0.24 * h, 0, [(0, "#24180F"), (0.5, corps), (1, "#5C4030")]),
                   contour=False)
    # treillis : croisillons découpés dans la silhouette
    c.save()
    chemin_tour(c, x, y, h)
    c.clip()
    r, g, b = (int(treillis[i:i + 2], 16) / 255 for i in (1, 3, 5))
    c.set_source_rgba(r, g, b, alpha_treillis)
    c.set_line_width(max(1.2, h * 0.004))
    pas = h * 0.035
    k = -h
    while k < h:
        c.move_to(x - 0.3 * h, y + k)
        c.line_to(x + 0.3 * h, y + k - 0.6 * h)
        c.move_to(x + 0.3 * h, y + k)
        c.line_to(x - 0.3 * h, y + k - 0.6 * h)
        k += pas
    c.stroke()
    c.restore()
    chemin_tour(c, x, y, h)
    remplir_tracer(c, None, ep=ep)
    # plateformes
    rrect(c, x - 0.19 * h, y - 0.205 * h, 0.38 * h, 0.028 * h, 3, "#2C1F18", ep=ep * 0.8)
    rrect(c, x - 0.105 * h, y - 0.395 * h, 0.21 * h, 0.022 * h, 3, "#2C1F18", ep=ep * 0.8)
    rrect(c, x - 0.03 * h, y - 0.905 * h, 0.06 * h, 0.03 * h, 3, "#2C1F18", ep=ep * 0.7)
    if lumieres:
        for (u, v) in [(-0.17, -0.19), (0.17, -0.19), (-0.09, -0.385), (0.09, -0.385), (0, -0.9), (0, -1.0),
                       (-0.05, -0.6), (0.05, -0.6), (-0.21, -0.05), (0.21, -0.05)]:
            scint = 0.85 + 0.15 * math.sin(7 * t + 13 * u + 5 * v)
            halo(c, x + u * h, y + v * h, h * 0.05, "#FFC86B", 0.55 * scint)
            ellipse(c, x + u * h, y + v * h, max(2, h * 0.006), max(2, h * 0.006), "#FFF1C4", contour=False)
