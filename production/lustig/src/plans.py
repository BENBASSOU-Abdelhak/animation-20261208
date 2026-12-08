"""Les sept plans de l'échantillon, au plus près de la grammaire de la vidéo analysée.

Chaque plan dessine UNE image au temps absolu t dans quatre calques (dessin.Calques) :
  fond (décor, flouté = profondeur de champ), perso (net), premier (premier plan, flouté), hud (habillage).
Il renvoie les réglages de composition : flou du décor, du premier plan, des personnages, force du halo.

Règles relevées dans la source et appliquées ici :
- caméra : poussée lente et continue sur presque tous les plans ;
- personnages : poses tenues puis changées d'un coup, petits rebonds, clignements de 3 images ;
- lumière motivée : chaque personnage reçoit un liseré du côté de la source visible du plan ;
- profondeur de champ : décor flou derrière les personnages, bascule de point sur l'action ;
- étiquettes et titre : cartouche sombre, capitales manuscrites tapées lettre par lettre.
"""
import math

import cairo
import numpy as np

from dessin import (ENCRE, H, L, camera, cartouche_tape, clamp, claque, courbe, degrade_lin, degrade_rad, degrade_v,
                    ease_in, ease_in_out, ellipse, halo, largeur_texte, oeil_clignant, pluie, poly, ressort, rgb,
                    rrect, texte, trait)
from decors import (OR, ROUGE, boiseries, ciel_nuit, etoiles, lerp, lune, lustre, pancarte, paves, plateau,
                    reverbere, toits)
from montage import EV, PLANS
from personnages import GANT, PRUNE, ferrailleur_de_dos, lustig, poisson, tour_eiffel

DEBUT = {nom: a for nom, a, b in PLANS}
FIN = {nom: b for nom, a, b in PLANS}
ACC_LIEU = "#C9A54A"      # accent des étiquettes de lieu
ACC_LUSTIG = "#9A5BB0"
ACC_POISSON = "#D9813F"


def secousse(t, t0, force=14.0, freq=17.0, amort=9.0):
    r = ressort(t, t0, freq, amort)
    return force * r, force * 0.6 * ressort(t, t0 + 0.013, freq * 1.3, amort)


def poussee(cal, t, nom, z0, z1, cx=L / 2, cy=H / 2, dx=0.0, dy=0.0):
    """Poussée de caméra lente et continue (sur les trois calques de scène)."""
    u = (t - DEBUT[nom]) / (FIN[nom] - DEBUT[nom])
    z = lerp(z0, z1, u)
    for c in cal.tous():
        c.save()
        camera(c, zoom=z, cx=cx, cy=cy, dx=dx, dy=dy)


def fin_camera(cal):
    for c in cal.tous():
        c.restore()


def cone_doux(c, x, y, demi_larg_bas, ybas, couleur, alpha=0.3, couches=7):
    """Cône volumétrique aux bords doux : plusieurs cônes superposés de plus en plus étroits."""
    r, g, b, _ = rgb(couleur)
    for k in range(couches):
        f = 1 - k / couches
        grad = cairo.LinearGradient(0, y, 0, ybas)
        grad.add_color_stop_rgba(0, r, g, b, alpha / couches * 1.6)
        grad.add_color_stop_rgba(1, r, g, b, alpha / couches * 0.35)
        c.move_to(x - 10 * f, y)
        c.line_to(x + 10 * f, y)
        c.line_to(x + demi_larg_bas * f, ybas)
        c.line_to(x - demi_larg_bas * f, ybas)
        c.close_path()
        c.set_source(grad)
        c.fill()


def ombre_sol(c, x, y, rx, ry=None, a=0.45):
    ellipse(c, x, y, rx, ry or rx * 0.16, (0, 0, 0, a), contour=False)


# =================================================================== P1 — Paris la nuit
def p1_paris_nuit(cal, t):
    tl = t - DEBUT["P1_paris_nuit"]
    poussee(cal, t, "P1_paris_nuit", 1.0, 1.07, cy=H * 0.55)
    c = cal.fond
    ciel_nuit(c, "#090822", "#4A2950", horizon=900)
    etoiles(c, t=t)
    lune(c, 330, 210, 62)
    for i, (yy, vx) in enumerate(((250, 22), (330, 14))):
        x0 = -300 + vx * t + i * 500
        ellipse(c, x0, yy, 420, 26, (0.18, 0.14, 0.3, 0.75), contour=False)
        ellipse(c, x0 + 900, yy + 30, 380, 22, (0.18, 0.14, 0.3, 0.6), contour=False)
    allumage = claque(t, 0.10, 0.2)
    halo(c, 1230, 520, 520, "#FF9C45", 0.20 * clamp(allumage))
    tour_eiffel(c, 1230, 890, 760, lumieres=allumage > 0.5, t=t, alpha_treillis=0.35 + 0.3 * clamp(allumage))
    toits(c, 860, 11, "#2B2140", fenetres=True, allumage=clamp(tl / 1.2), echelle=0.75, decalage=-14 * tl)
    toits(c, 960, 23, "#1A1428", fenetres=True, allumage=clamp(tl / 0.9 + 0.2), echelle=1.05, decalage=-30 * tl)
    pluie(cal.perso, t, 1, n=220, alpha=0.28)
    fin_camera(cal)
    cartouche_tape(cal.hud, t, EV["etiquette_paris"], "PARIS · MAI 1925", 60, H - 120, accent=ACC_LIEU)
    return dict(flou_fond=0, halo=1.0)


# =================================================================== P2 — Salon du Crillon
FENETRE = (1360, 110, 470, 640)


def p2_salon(cal, t):
    poussee(cal, t, "P2_salon_crillon", 1.0, 1.08, cx=L * 0.5, cy=H * 0.5)
    c = cal.fond
    boiseries(c)
    fx, fy, fw, fh = FENETRE
    c.save()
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
    tp = EV["pancarte_tombe"]
    if t >= tp:
        chute = clamp((t - tp) / 0.12)
        py = lerp(fy - 120, fy + 250, ease_in(chute))
        pancarte(c, fx + fw / 2, py, 0.5 * ressort(t, tp + 0.12, 1.6, 2.2), s=0.62)
    c.restore()
    rrect(c, fx, fy, fw, fh, 6, None, ep=12)
    trait(c, [(fx + fw / 2, fy), (fx + fw / 2, fy + fh)], "#2D2620", 10)
    trait(c, [(fx, fy + fh * 0.42), (fx + fw, fy + fh * 0.42)], "#2D2620", 10)
    rrect(c, fx - 30, fy + fh - 6, fw + 60, 34, 6, "#4A3A2A", ep=6)
    for cote in (-1, 1):
        bx = fx - 40 if cote < 0 else fx + fw + 40
        poly(c, [(bx, 60), (bx + 70 * cote, 60), (bx + 40 * cote, 980), (bx - 30 * cote, 980)],
             degrade_lin(bx - 70, 0, bx + 70, 0, [(0, "#4A1020"), (1, "#7A2234")]), ep=6)
    for ax in (170, 1060):                                      # appliques murales (sources motivées)
        halo(c, ax, 300, 150, "#FFC870", 0.45)
        rrect(c, ax - 22, 280, 44, 40, 10, "#F6E2B0", ep=4)
    lustre(c, 700, 150, t)
    c.rectangle(0, 900, L, 200)
    c.set_source(degrade_v(900, H, "#3B2518", "#1E120B"))
    c.fill()
    for i in range(12):
        trait(c, [(i * 180 - 200, 1080), (i * 180 + 40, 900)], "#2A190F", 3)
    trait(c, [(0, 900), (L, 900)], ENCRE, 6)
    halo(c, 700, 960, 520, "#FFB860", 0.18)                     # flaque de lumière du lustre

    p = cal.perso
    ombre_sol(p, 560, 1004, 170)
    ombre_sol(p, 1130, 1004, 150)
    # Poisson (à gauche) écoute Lustig ; à la chute de la pancarte, il se tourne vers la fenêtre, ébahi
    kp = claque(t, tp + 0.10, 0.10, 2.2)
    poisson(p, 560, 1000, 1.45,
            regard=(0.8, 0.1) if kp <= 0 else (1.0, -0.6), taille_yeux=1.0 + 0.35 * clamp(kp),
            sourcils_h=clamp(kp), bouche="o" if kp > 0 else "cache", ouverture=clamp(kp),
            yeux="fermes" if oeil_clignant(t, (4.25, 5.4)) else "ouverts",
            rebond=12 * max(0, ressort(t, tp + 0.10, 3.0, 6.0)), tete=-0.04 * clamp(kp),
            main_d=(118, -88) if kp <= 0 else (150, -250), main_g=(-118, -88) if kp <= 0 else (-150, -250),
            lumiere=(0.5, -1.0))
    # Lustig (à droite, devant la fenêtre) : petit balancement, puis geste sec vers la tour
    kl = claque(t, EV["lustig_pointe"], 0.10, 2.4)
    respir = 3 * math.sin(t * 2.4)
    lustig(p, 1130, 1000, 1.55, rebond=respir,
           main_d=(85, -95) if kl <= 0 else (lerp(85, 250, clamp(kl, 0, 1.2)), lerp(-95, -400, clamp(kl, 0, 1.2))),
           main_g=(-85, -95) if kl <= 0 else (-95, -110),
           regard=(-0.7, 0.0) if kl <= 0 else (0.9, -0.4), tete=0.0 if kl <= 0 else 0.06,
           yeux="fermes" if oeil_clignant(t, (3.55, 4.9, 6.75)) else "ouverts",
           bouche="malin", sourcil_g=(0.6, -0.2) if kl <= 0 else (1.0, -0.4), lumiere=(-0.6, -1.0))
    pr = cal.premier
    ferrailleur_de_dos(pr, 230, 1180, 1.6, veste="#1A1522")
    ferrailleur_de_dos(pr, 1720, 1200, 1.75, veste="#16121D", casquette="#2A2230")
    fin_camera(cal)
    cartouche_tape(cal.hud, t, EV["etiquette_crillon"], "HÔTEL DE CRILLON", 60, H - 120, accent=ACC_LIEU)
    # bascule de point : quand la pancarte tombe, la mise au point passe des personnages à la fenêtre
    bascule = ease_in_out((t - tp) / 0.25)
    return dict(flou_fond=lerp(7, 0.5, bascule), flou_perso=lerp(0, 5, bascule), flou_premier=11, halo=1.0)


# =================================================================== P3 — Balance (insert graphique)
PIVOT = (960, 440)
BRAS = 500


def p3_balance(cal, t):
    t_imp = EV["vraie_tour_tombe"] + 0.16
    sx, sy = secousse(t, t_imp, 22)
    poussee(cal, t, "P3_balance", 1.0, 1.06, dx=sx, dy=sy)
    c = cal.fond
    c.rectangle(-50, -50, L + 100, H + 100)
    c.set_source(degrade_rad(960, 380, 1100, [(0, "#2A2240"), (1, "#07060C")]))
    c.fill()
    cone_doux(c, 960, -40, 760, 1080, "#FFE3A8", 0.28)
    ellipse(c, 960, 1010, 620, 60, (1, 0.9, 0.6, 0.12), contour=False)
    p = cal.perso
    if t < t_imp:
        a = -0.06 * clamp(claque(t, EV["maquette_apparait"], 0.2))
    else:
        a = 0.22 - 0.30 * ressort(t, t_imp, 2.2, 4.5) * 0.6
    px, py = PIVOT
    ga = (px - BRAS * math.cos(a), py - BRAS * math.sin(a))
    dr = (px + BRAS * math.cos(a), py + BRAS * math.sin(a))
    poly(p, [(800, 1010), (1120, 1010), (1040, 950), (880, 950)], "#6B4E22", ep=7)
    rrect(p, 935, py, 50, 560, 12, degrade_lin(935, 0, 985, 0, [(0, "#8A6A2A"), (0.5, "#F0CF7A"), (1, "#7A5A20")]))
    plateau(p, *ga)
    plateau(p, *dr)
    p.save()
    p.translate(px, py)
    p.rotate(a)
    poly(p, [(-BRAS - 10, -8), (0, -26), (BRAS + 10, -8), (BRAS + 10, 8), (0, 18), (-BRAS - 10, 8)],
         degrade_lin(0, -26, 0, 18, [(0, "#F5DB8F"), (1, "#8A6A2A")]))
    p.restore()
    ellipse(p, px, py, 30, 30, OR, ep=6)
    poly(p, [(px - 10, py - 30), (px, py - 120), (px + 10, py - 30)], OR, ep=5)
    km = claque(t, EV["maquette_apparait"], 0.18, 2.8)
    if km > 0:
        bx, by = ga[0], ga[1] + 300
        p.save()
        p.translate(bx, by)
        p.scale(clamp(km, 0, 1.4), clamp(km, 0, 1.4))
        tour_eiffel(p, 0, 0, 190, ep=5, lumieres=False, alpha_treillis=0.5)
        p.restore()
        kb = clamp((t - EV["maquette_barree"]) / 0.14)
        if kb > 0:
            k1, k2 = clamp(kb * 2), clamp(kb * 2 - 1)
            trait(p, [(bx - 110, by - 210), (bx - 110 + 220 * k1, by - 210 + 230 * k1)], ROUGE, 22)
            if k2 > 0:
                trait(p, [(bx + 110, by - 210), (bx + 110 - 220 * k2, by - 210 + 230 * k2)], ROUGE, 22)
    tv = EV["vraie_tour_tombe"]
    if t >= tv:
        bx, by = dr[0], dr[1] + 300
        y = lerp(-80, by, ease_in((t - tv) / 0.16))
        ecrase = 1 - 0.12 * max(0, ressort(t, t_imp, 4, 7))
        p.save()
        p.translate(bx, y)
        p.scale(1 / ecrase, ecrase)
        halo(p, 0, -300, 420, "#FF9C45", 0.25)
        tour_eiffel(p, 0, 0, 640, t=t)
        p.restore()
        if t >= t_imp:
            u = t - t_imp
            rng = np.random.default_rng(7)
            for i in range(26):
                ang = rng.uniform(math.pi * 1.05, math.pi * 1.95)
                v = rng.uniform(250, 700)
                r = rng.uniform(14, 40) * (1 - clamp(u / 0.9))
                if r > 1:
                    ellipse(p, bx + math.cos(ang) * v * u * 1.4, by + math.sin(ang) * v * u * 0.5 + 300 * u * u, r,
                            r * 0.8, (0.85, 0.75, 0.6, 0.55 * (1 - clamp(u / 0.9))), contour=False)
            if u < 0.07:
                p.rectangle(-50, -50, L + 100, H + 100)
                p.set_source_rgba(1, 0.95, 0.85, 0.55 * (1 - u / 0.07))
                p.fill()
    fin_camera(cal)
    # compteur : chiffres manuscrits dorés
    h = cal.hud
    k = claque(t, EV["compteur_debut"], 0.18)
    if k > 0:
        pr = ease_in_out((t - EV["compteur_debut"]) / (EV["compteur_fin"] - EV["compteur_debut"]))
        n = int(round(7300 * pr / 10) * 10) if pr < 1 else 7300
        h.save()
        h.translate(960, 150)
        h.scale(clamp(k, 0, 1.3), clamp(k, 0, 1.3))
        texte(h, f"{n:,}".replace(",", " "), 0, 0, 140, police="Kalam", gras=True, couleur=OR, contour=ENCRE, ep=12)
        texte(h, "TONNES", 0, 70, 56, police="Kalam", gras=True, couleur="#F4EEDC", contour=ENCRE, ep=8)
        h.restore()
        if pr >= 1:
            e = clamp((t - EV["compteur_fin"]) / 0.3)
            if e < 1:
                for j in range(10):
                    an = j * math.pi / 5
                    r0, r1 = 180 + 120 * e, 220 + 160 * e
                    trait(h, [(960 + r0 * math.cos(an), 120 + r0 * math.sin(an) * 0.6),
                              (960 + r1 * math.cos(an), 120 + r1 * math.sin(an) * 0.6)], OR, 6 * (1 - e))
    return dict(flou_fond=0, halo=1.15)


# =================================================================== P4a — Poisson en gros plan
def p4a_poisson(cal, t):
    poussee(cal, t, "P4a_poisson", 1.0, 1.09, cy=H * 0.42)
    c = cal.fond
    boiseries(c)
    lustre(c, 1500, 120, t)
    for ax in (300, 1000):
        halo(c, ax, 300, 160, "#FFC870", 0.5)
        rrect(c, ax - 22, 280, 44, 40, 10, "#F6E2B0", ep=4)
    rng = np.random.default_rng(12)                         # bokeh de la vitre et des bougies
    for i in range(16):
        bx, by, r = rng.uniform(1200, 1900), rng.uniform(60, 600), rng.uniform(25, 70)
        halo(c, bx, by, r, "#FFC870", 0.35 + 0.1 * math.sin(t * 2 + i))
    p = cal.perso
    # écoute (clignement), puis éclate de rire sur son nom
    rire = claque(t, EV["bandeau_poisson"] - 0.15, 0.10, 2.0)
    secoue = 10 * math.sin(t * 2 * math.pi * 5.5) * clamp(rire) if rire > 0 else 0.0
    poisson(p, 960, 1400 + secoue, 3.0, tete=0.05 * math.sin(t * 3.0) + (0.05 if rire > 0 else 0),
            regard=(0.3, 0.2), yeux="joie" if rire > 0 else ("fermes" if oeil_clignant(t, (11.35,)) else "ouverts"),
            bouche="ouverte" if rire > 0 else "cache", ouverture=0.6 + 0.3 * math.sin(t * 30) * clamp(rire),
            sourcils_h=0.6 if rire > 0 else 0.0, lumiere=(0.6, 0.55), rim="#FFD49A",
            main_d=(190, -200) if rire > 0 else (118, -88), main_g=(-118, -88))
    fin_camera(cal)
    cartouche_tape(cal.hud, t, EV["bandeau_poisson"], "ANDRÉ POISSON", 1240, H - 270, taille=46, accent=ACC_POISSON,
                   sous_titre="FERRAILLEUR")
    return dict(flou_fond=13, halo=1.0)


# =================================================================== P4b — La signature (vue de dessus)
def p4b_signature(cal, t):
    st = EV["tampon_vendu"]
    sx, sy = secousse(t, st, 16, 20, 11)
    poussee(cal, t, "P4b_signature", 1.0, 1.05, dx=sx, dy=sy)
    c = cal.fond
    c.rectangle(-40, -40, L + 80, H + 80)
    c.set_source(degrade_rad(960, 540, 1200, [(0, "#5A2E1C"), (1, "#1E0E08")]))
    c.fill()
    rng = np.random.default_rng(2)
    for i in range(30):
        y = rng.uniform(-40, H + 40)
        courbe(c, (-40, y), (600, y + rng.uniform(-30, 30)), (1300, y + rng.uniform(-30, 30)), (L + 40, y),
               "#3A1C10", rng.uniform(2, 5))
    halo(c, 900, 480, 760, "#FFC870", 0.16)                      # douche de lumière de la lampe de bureau
    p = cal.perso
    p.save()
    p.translate(900, 520)
    p.rotate(-0.06)
    rrect(p, -340, -430, 680, 880, 6, (0, 0, 0, 0.35), contour=False)
    rrect(p, -350, -440, 680, 880, 6, "#D9CBAA", ep=6)
    texte(p, "ACTE DE CESSION", 0, -340, 62, police="Kalam", gras=True, couleur="#2A1E18")
    trait(p, [(-250, -310), (250, -310)], "#2A1E18", 3)
    for i, s in enumerate(["Objet : la tour Eiffel,", "Champ-de-Mars, Paris.", "7 300 tonnes de fer,",
                           "à démolir et à revendre."]):
        texte(p, s, -280, -230 + i * 62, 46, police="Caveat", couleur="#3A2C24", ancre="gauche")
    for i in range(3):
        trait(p, [(-280, 40 + i * 44), (280, 40 + i * 44)], "#B8A88A", 3)
    texte(p, "Signature de l'acquéreur :", -280, 230, 38, police="Caveat", couleur="#5A4A3A", ancre="gauche")
    a, b = EV["signature_debut"], EV["signature_fin"]
    k = clamp((t - a) / (b - a))
    sig = "A. Poisson"
    lw = largeur_texte(p, sig, 96, police="Caveat", gras=True)
    x0, y0 = -150, 330
    if k > 0:
        p.save()
        p.rectangle(x0 - 10, y0 - 100, lw * k + 10, 150)
        p.clip()
        texte(p, sig, x0, y0, 96, police="Caveat", couleur="#1B2A6A", ancre="gauche", gras=True)
        p.restore()
    trait(p, [(x0 - 20, y0 + 20), (x0 + lw + 30, y0 + 12)], "#1B2A6A", 3, alpha=clamp(k * 3 - 2))
    if 0 < k < 1 or a - 0.3 < t < a:
        p.save()
        p.translate(x0 + lw * k, y0 - 20 + 14 * math.sin(k * 40))
        p.rotate(-0.7)
        poly(p, [(0, 0), (16, -30), (30, -300), (-4, -300), (-10, -30)], "#2A1530", ep=5)
        poly(p, [(0, 0), (12, -40), (-8, -40)], OR, ep=4)
        p.restore()
    p.restore()
    # insert : la main gantée de Lustig (seul plan où une main est dessinée, comme dans la source)
    kb = claque(t, EV["billets"], 0.18, 2.0)
    km = claque(t, EV["signature_debut"] - 0.4, 0.3, 1.2)
    mx = lerp(-260, 250, clamp(km))
    trait(p, [(-200, 180), (mx - 30, 200)], ENCRE, 92)
    trait(p, [(-200, 180), (mx - 30, 200)], PRUNE, 78)
    ellipse(p, mx + 20, 205, 62, 48, GANT, ep=6)
    for j in range(4):
        ellipse(p, mx + 80, 170 + j * 24, 22, 11, GANT, ep=5)
    if kb > 0:
        for j in range(4):
            bx = lerp(1700, mx + 150 - j * 8, clamp(kb)) + j * 18
            by = lerp(900, 230 + j * 10, clamp(kb))
            p.save()
            p.translate(bx, by)
            p.rotate(-0.25 + j * 0.06)
            rrect(p, -150, -70, 300, 140, 8, "#9FC39A", ep=5)
            rrect(p, -132, -54, 264, 108, 6, None, ep=3)
            ellipse(p, 0, 0, 40, 40, "#C9E0C2", ep=4)
            texte(p, "1000", 0, 14, 36, police="Kalam", gras=True, couleur="#3D5A3A")
            texte(p, "F", -100, -14, 32, police="Kalam", gras=True, couleur="#3D5A3A")
            p.restore()
    kt = claque(t, st, 0.09, 1.6)
    if kt > 0:
        e = 1.8 - 0.8 * clamp(kt, 0, 1.2)
        a_t = clamp(kt * 1.4)
        p.save()
        p.translate(1060, 640)
        p.rotate(-0.22)
        p.scale(e, e)
        p.rectangle(-230, -90, 460, 180)
        p.set_line_width(16)
        p.set_source_rgba(0.85, 0.2, 0.18, 0.9 * a_t)
        p.stroke()
        texte(p, "VENDU", 0, 50, 140, police="Kalam", gras=True, couleur=ROUGE, alpha=0.92 * a_t)
        p.restore()
    fin_camera(cal)
    return dict(flou_fond=0, halo=0.35)


# =================================================================== P5 — Carton noir manuscrit
# (texte, indice du mot de la voix) ; le texte se tape lettre par lettre au rythme de la voix
CARTON = [("Un", 0), ("seul", 1), ("problème :", 2), ("la", 3), ("tour", 4), ("n'était", 5), ("pas", 7),
          ("à", 8), ("vendre.", 9)]


def p5_carton(cal, t):
    c = cal.fond
    c.rectangle(0, 0, L, H)
    c.set_source_rgb(0.0, 0.0, 0.0)
    c.fill()
    h = cal.hud
    temps = [m[0] for m in EV["carton_mots"]]
    taille = 112
    esp = largeur_texte(h, " ", taille, police="Caveat")
    pos_soul = []
    for ligne, y in ((CARTON[:3], 470), (CARTON[3:], 640)):
        total = sum(largeur_texte(h, m, taille, police="Caveat") for m, _ in ligne) + esp * (len(ligne) - 1)
        x = (L - total) / 2
        for mot_txt, i in ligne:
            w = largeur_texte(h, mot_txt, taille, police="Caveat")
            t0 = temps[i] - 0.03
            j = CARTON.index((mot_txt, i)) + 1
            t1 = temps[CARTON[j][1]] - 0.03 if j < len(CARTON) else t0 + 0.35
            duree = max(0.08, min(t1 - t0, 0.3))
            n = len(mot_txt) if t >= t0 + duree else int(len(mot_txt) * clamp((t - t0) / duree) + 0.999)
            if t >= t0 and n > 0:
                texte(h, mot_txt[:n], x, y, taille, police="Caveat", couleur="#FFFFFF", ancre="gauche")
            if mot_txt == "pas":
                pos_soul = [x, y]
            if mot_txt == "vendre.":
                pos_soul.append(x + w - 16)
            x += w + esp
    ks = clamp((t - EV["soulignement"]) / 0.22)
    if ks > 0 and len(pos_soul) == 3:
        x0, y0, x1 = pos_soul
        n = 24
        pts = [(lerp(x0 - 10, x1 + 10, i / n), y0 + 30 + 5 * math.sin(i * 0.9)) for i in range(int(n * ks) + 1)]
        if len(pts) > 1:
            trait(h, pts, ROUGE, 9)
    return dict(flou_fond=0, halo=0.0)


# =================================================================== P6 — La rue, Lustig et le titre
def p6_rue(cal, t):
    poussee(cal, t, "P6_rue_titre", 1.0, 1.07, cx=L * 0.47, cy=H * 0.56)
    c = cal.fond
    ciel_nuit(c, "#070A1C", "#22243E", horizon=780)
    halo(c, 1450, 430, 380, "#FF9C45", 0.14)
    tour_eiffel(c, 1450, 780, 560, t=t, corps="#3A2A33", ep=5, alpha_treillis=0.35)
    c.rectangle(0, 520, L, 300)
    c.set_source(degrade_lin(0, 520, 0, 820, [(0, (0.15, 0.17, 0.26, 0.0)), (1, (0.15, 0.17, 0.26, 0.9))]))
    c.fill()
    poly(c, [(-20, -20), (330, 80), (330, 820), (-20, 900)], "#141220", ep=7)
    for r in range(4):
        rrect(c, 60, 130 + r * 170, 70, 110, 6, "#FFB851" if r in (1, 3) else "#211C2C", ep=5)
        rrect(c, 200, 160 + r * 165, 60, 100, 6, "#211C2C" if r != 2 else "#FFB851", ep=5)
    paves(c, 800)
    for i in range(14):
        c.rectangle(1450 - 60 + 8 * math.sin(t * 4 + i), 820 + i * 18, 120 - i * 4, 5)
        c.set_source_rgba(1, 0.65, 0.3, 0.16 - i * 0.01)
        c.fill()
    lx, ly = reverbere(c, 640, 900)
    cone_doux(c, lx, ly + 10, 360, 960, "#FFD58A", 0.42)
    halo(c, lx, ly, 170, "#FFD27A", 0.7)
    ellipse(c, lx, 935, 380, 46, (1, 0.82, 0.5, 0.22), contour=False)      # flaque de lumière au sol
    ellipse(c, lx, 935, 220, 26, (1, 0.86, 0.6, 0.22), contour=False)

    p = cal.perso
    ta, ts = EV["lustig_arrive"], EV["lustig_stop"]
    xs = lx + 10
    if t < ts:                                        # marche fluide (image par image), corps qui rebondit
        u = clamp((t - ta) / (ts - ta))
        x = lerp(-260, xs, u)
        marche = (t - ta) * 11.5
        rebond = 9 * abs(math.sin(marche))
        incl = 0.05
    else:                                             # arrêt net, petit tassement
        x, marche, incl = xs, None, -0.06 * ressort(t, ts, 2.5, 5)
        rebond = -6 * max(0, ressort(t, ts, 3, 6))
    dans_lumiere = clamp(1 - abs(x - lx) / 420)
    kc = claque(t, EV["chapeau"], 0.12, 2.0)
    retombe = claque(t, EV["chapeau"] + 0.7, 0.16)
    chap = clamp(kc, 0, 1.3) * (1 - clamp(retombe))
    clin = EV["clin_oeil"] <= t < EV["clin_oeil"] + 0.35
    main_d = (85, -95)
    if kc > 0 and retombe <= 0:
        main_d = (lerp(85, 40, clamp(kc)), lerp(-95, -440 - 45 * chap, clamp(kc)))
    ombre_sol(p, x, 932, 120, a=0.5)
    lustig(p, x, 930, 1.12, marche=marche, rebond=rebond, incl=incl, chapeau=chap, main_d=main_d,
           main_g=(-85, -95) if marche is None else (-85 + 25 * math.sin(marche), -95),
           yeux="clin" if clin else ("fermes" if oeil_clignant(t, (18.4,)) else "ouverts"),
           regard=(0.6, 0.0) if marche is not None else (0.0, 0.1),
           bouche="sourire" if t >= EV["chapeau"] else "malin",
           sourcil_d=(0.0, 0.5) if not clin else (-0.3, 0.8),
           lumiere=(-0.35, -1.0), rim="#FFD27A", force_rim=0.25 + 0.75 * dans_lumiere)
    if clin:
        u = (t - EV["clin_oeil"]) / 0.35
        sx_, sy_ = x + 1.12 * 0.33 * 104 + 18, 930 - 1.12 * (72 + 182 + 104 - 26) - 30
        r = 46 * math.sin(math.pi * u)
        for an in (0, math.pi / 2):
            co, si = math.cos(an), math.sin(an)
            poly(p, [(sx_ + r * co, sy_ + r * si), (sx_ - 7 * si, sy_ + 7 * co), (sx_ - r * co, sy_ - r * si),
                     (sx_ + 7 * si, sy_ - 7 * co)], "#FFF2B8", ep=3)
        halo(p, sx_, sy_, 60, "#FFE9A0", 0.8 * math.sin(math.pi * u))
    pluie(p, t, 6, n=150, alpha=0.16)
    p.save()
    p.move_to(lx - 12, ly)
    p.line_to(lx + 12, ly)
    p.line_to(lx + 360, 960)
    p.line_to(lx - 360, 960)
    p.close_path()
    p.clip()
    pluie(p, t, 8, n=200, couleur="#FFE6B0", alpha=0.6)
    p.restore()
    fin_camera(cal)

    h = cal.hud
    cartouche_tape(h, t, EV["bandeau_lustig"], "VICTOR LUSTIG", 60, H - 200, taille=46, accent=ACC_LUSTIG,
                   sous_titre="ESCROC")
    tt = EV["titre"]
    if t >= tt:                                       # titre tapé, capitales manuscrites
        l1, l2 = "L'HOMME QUI A VENDU", "LA TOUR EIFFEL"
        n = int((t - tt) * 40) + 1
        h.save()
        h.translate(1400, 300)
        h.rotate(-0.03)
        w1 = largeur_texte(h, l1, 78, police="Kalam", gras=True)
        w2 = largeur_texte(h, l2, 132, police="Kalam", gras=True)
        texte(h, l1[:n], -w1 / 2, 0, 78, police="Kalam", gras=True, couleur="#FFFFFF", contour="#0A0810", ep=10,
              ancre="gauche")
        n2 = n - len(l1)
        if n2 > 0:
            texte(h, l2[:n2], -w2 / 2, 140, 132, police="Kalam", gras=True, couleur=OR, contour="#0A0810", ep=12,
                  ancre="gauche")
        h.restore()
    f = clamp((t - (FIN["P6_rue_titre"] - 0.4)) / 0.4)
    if f > 0:
        h.rectangle(0, 0, L, H)
        h.set_source_rgba(0, 0, 0, f)
        h.fill()
    return dict(flou_fond=2.5, halo=1.0)


FONCTIONS = {
    "P1_paris_nuit": p1_paris_nuit,
    "P2_salon_crillon": p2_salon,
    "P3_balance": p3_balance,
    "P4a_poisson": p4a_poisson,
    "P4b_signature": p4b_signature,
    "P5_carton": p5_carton,
    "P6_rue_titre": p6_rue,
}
