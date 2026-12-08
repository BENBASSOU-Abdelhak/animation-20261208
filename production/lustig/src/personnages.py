"""Personnages originaux, construits sur le gabarit relevé dans la vidéo analysée (analyse/04, §2.1) :

- tête : grand cercle (≈ 48 % de la hauteur), chair unie, dégradé radial vers la lumière,
  liseré lumineux en croissant du côté de la source, ombre douce du côté opposé ;
- corps : haricot sans cou ; vêtement = un aplat + quelques traits (col, cravate, boutons) ;
- membres : simples traits noirs, pas de mains (un petit moignon tout au plus) ;
- visage : deux petits ovales noirs avec reflet, sourcils en arc fin, pas de nez,
  bouche en arc ou bouche ouverte rouge et blanche ; chaque personnage = un ou deux attributs.

Personnages (originaux) :
- Victor Lustig : haut-de-forme à ruban prune, manteau prune, moustache fine bouclée,
  cicatrice sur la joue gauche (détail historique), moignons gris (gants).
- André Poisson : chapeau melon, moustache de morse, joues rouges, veste ocre, corps large.
- Ferrailleurs : vus de dos, casquettes.

Repère : pieds en (0, 0), l'axe y vers le bas (les hauteurs sont négatives).
"""
import math

import cairo

from dessin import ENCRE, EP, courbe, degrade_lin, degrade_rad, ellipse, halo, poly, remplir_tracer, rgb, rrect, \
    source, trait

PRUNE_OMBRE, PRUNE, PRUNE_CLAIR = "#3A1C46", "#5E2E6E", "#8A4C9C"
OCRE_OMBRE, OCRE, OCRE_CLAIR = "#7E3F1E", "#B9662E", "#DE9450"
PEAU = ("#FADDB2", "#EBB984", "#A86F43")   # clair, base, ombre
GANT = "#BDB6C8"

# gabarit commun (unités : s = 1)
JAMBE = 72          # longueur des jambes
CORPS_H = 182       # hauteur du corps-haricot
R_TETE = 104        # rayon de la tête
COU = 26            # recouvrement tête / corps (pas de cou)


# ------------------------------------------------------------------ éléments du gabarit
def corps_haricot(c, larg_bas, larg_haut, y_bas, y_haut, remplissage):
    """Corps en haricot : base arrondie large, haut plus étroit, épaules tombantes."""
    lb, lh = larg_bas / 2, larg_haut / 2
    h = y_bas - y_haut
    c.move_to(-lh, y_haut + 10)
    c.curve_to(-lh - 6, y_haut - 8, lh + 6, y_haut - 8, lh, y_haut + 10)
    c.curve_to(lh + h * 0.10, y_haut + h * 0.35, lb + 8, y_bas - h * 0.30, lb, y_bas - h * 0.08)
    c.curve_to(lb - 6, y_bas + 6, -lb + 6, y_bas + 6, -lb, y_bas - h * 0.08)
    c.curve_to(-lb - 8, y_bas - h * 0.30, -lh - h * 0.10, y_haut + h * 0.35, -lh, y_haut + 10)
    c.close_path()
    remplir_tracer(c, remplissage)


def tete_ronde(c, cx, cy, r, lumiere=(0.6, -0.5), rim="#FFE3A6", force_rim=1.0, peau=PEAU):
    """Tête-cercle éclairée : dégradé vers la lumière, ombre propre opposée, liseré en croissant."""
    lx, ly = lumiere
    n = math.hypot(lx, ly) or 1
    lx, ly = lx / n, ly / n
    g = degrade_rad(cx + lx * r * 0.35, cy + ly * r * 0.35, r * 1.55,
                    [(0, peau[0]), (0.45, peau[1]), (1, peau[2])])
    c.arc(cx, cy, r, 0, 2 * math.pi)
    remplir_tracer(c, g, contour=False)
    c.save()
    c.arc(cx, cy, r, 0, 2 * math.pi)
    c.clip()
    # liseré lumineux : disque moins disque décalé (croissant du côté de la lumière)
    if force_rim > 0:
        c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        c.arc(cx, cy, r, 0, 2 * math.pi)
        c.new_sub_path()
        c.arc(cx - lx * r * 0.11, cy - ly * r * 0.11, r, 0, 2 * math.pi)
        rr, gg, bb, _ = rgb(rim)
        c.set_source_rgba(rr, gg, bb, 0.55 * force_rim)
        c.fill()
        c.arc(cx, cy, r, 0, 2 * math.pi)
        c.new_sub_path()
        c.arc(cx - lx * r * 0.045, cy - ly * r * 0.045, r, 0, 2 * math.pi)
        c.set_source_rgba(1, 0.97, 0.88, 0.9 * force_rim)
        c.fill()
        c.set_fill_rule(cairo.FILL_RULE_WINDING)
    # reflet spéculaire doux, en haut côté lumière
    halo(c, cx + lx * r * 0.45 - 0.2 * r, cy - r * 0.55, r * 0.45, "#FFFFFF", 0.22)
    c.restore()
    c.arc(cx, cy, r, 0, 2 * math.pi)
    remplir_tracer(c, None)


def yeux(c, cx, cy, r, etat="ouverts", regard=(0.0, 0.0), ecart=0.33, taille=1.0):
    """Petits ovales noirs avec reflet ; 'fermes' (clignement), 'joie' (arcs), 'clin' (œil droit fermé)."""
    for cote in (-1, 1):
        ex = cx + cote * ecart * r + regard[0] * r * 0.08
        ey = cy + regard[1] * r * 0.06
        rx, ry = 0.068 * r * taille, 0.105 * r * taille
        ferme = etat == "fermes" or (etat == "clin" and cote == 1)
        if ferme:
            courbe(c, (ex - rx * 1.4, ey + ry * 0.2), (ex - rx * 0.5, ey + ry * 0.9), (ex + rx * 0.5, ey + ry * 0.9),
                   (ex + rx * 1.4, ey + ry * 0.2), ENCRE, 0.05 * r)
        elif etat == "joie":
            courbe(c, (ex - rx * 1.5, ey + ry * 0.5), (ex - rx * 0.6, ey - ry * 0.9), (ex + rx * 0.6, ey - ry * 0.9),
                   (ex + rx * 1.5, ey + ry * 0.5), ENCRE, 0.05 * r)
        else:
            ellipse(c, ex, ey, rx, ry, "#140F1C", contour=False)
            ellipse(c, ex + rx * 0.35, ey - ry * 0.4, rx * 0.38, rx * 0.38, "#FFFFFF", contour=False)


def sourcils(c, cx, cy, r, gauche=(0.0, 0.0), droit=(0.0, 0.0), ecart=0.33, ep=0.04):
    """Sourcils en arc fin. Chaque côté : (hauteur, inclinaison) ; hauteur > 0 = levé."""
    for cote, (h, inc) in ((-1, gauche), (1, droit)):
        bx = cx + cote * ecart * r
        by = cy - 0.24 * r - h * 0.12 * r
        w = 0.13 * r
        y_int = by + inc * 0.06 * r     # bout intérieur (vers le nez)
        y_ext = by - inc * 0.06 * r
        xi, xe = bx - cote * w, bx + cote * w
        courbe(c, (xi, y_int), (bx - cote * w * 0.3, by - 0.045 * r), (bx + cote * w * 0.3, by - 0.045 * r), (xe, y_ext),
               ENCRE, ep * r)


def bouche(c, cx, cy, r, forme="sourire", ouverture=0.0, coin=0.0):
    """'sourire' (arc), 'malin' (arc asymétrique), 'o' (petit ovale), 'ouverte' (D rouge, dents, langue)."""
    if forme == "o":
        ellipse(c, cx, cy, 0.07 * r + 0.03 * r * ouverture, 0.08 * r + 0.07 * r * ouverture, "#5A1620",
                ep=0.035 * r)
        return
    if forme == "ouverte":
        w, h = 0.26 * r, (0.12 + 0.18 * ouverture) * r

        def chemin():
            c.move_to(cx - w, cy - 0.02 * r)
            c.curve_to(cx - w * 0.4, cy + 0.02 * r, cx + w * 0.4, cy + 0.02 * r, cx + w, cy - 0.02 * r)
            c.curve_to(cx + w * 0.8, cy + h, cx - w * 0.8, cy + h, cx - w, cy - 0.02 * r)
            c.close_path()
        c.save()
        chemin()
        c.clip_preserve()
        source(c, "#6E1424")
        c.fill()
        rrect(c, cx - w, cy - 0.06 * r, 2 * w, 0.09 * r, 0.02 * r, "#FFFFFF", contour=False)
        ellipse(c, cx + 0.03 * r, cy + h * 0.95, w * 0.55, h * 0.45, "#E0505A", contour=False)
        c.restore()
        chemin()
        remplir_tracer(c, None, ep=0.04 * r)
        return
    w = 0.17 * r
    if forme == "malin":
        courbe(c, (cx - w, cy - 0.01 * r), (cx - w * 0.3, cy + 0.07 * r), (cx + w * 0.5, cy + 0.06 * r),
               (cx + w * 1.15, cy - 0.07 * r - coin * 0.05 * r), ENCRE, 0.04 * r)
    else:
        courbe(c, (cx - w, cy - 0.02 * r), (cx - w * 0.4, cy + 0.08 * r), (cx + w * 0.4, cy + 0.08 * r),
               (cx + w, cy - 0.02 * r), ENCRE, 0.04 * r)


def membre_trait(c, a, b, ep=7.5, flexion=0.12):
    """Bras ou jambe : un seul trait noir légèrement courbe."""
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    dx, dy = b[0] - a[0], b[1] - a[1]
    nx, ny = -dy * flexion, dx * flexion
    courbe(c, a, (mx + nx, my + ny), (mx + nx, my + ny), b, ENCRE, ep)


def jambes(c, ecart, marche=None, pied="#0F0C14", longueur=JAMBE):
    for cote in (-1, 1):
        ang = 0.0 if marche is None else 0.42 * math.sin(marche + (0 if cote < 0 else math.pi))
        hanche = (cote * ecart, -longueur)
        pied_xy = (hanche[0] + longueur * math.sin(ang), -longueur + longueur * math.cos(ang))
        membre_trait(c, hanche, pied_xy, 7.5, 0.0)
        ellipse(c, pied_xy[0] + 7, pied_xy[1] - 4, 15, 7, pied, ep=4)


# ------------------------------------------------------------------ Victor Lustig
LUSTIG = dict(incl=0.0, tete=0.0, regard=(0.25, 0.0), yeux="ouverts", bouche="malin", ouverture=0.0,
              sourcil_g=(0.6, -0.2), sourcil_d=(0.0, 0.5), chapeau=0.0, main_d=(85, -95), main_g=(-85, -95),
              marche=None, lumiere=(0.7, -0.5), rim="#FFD9A0", force_rim=1.0, rebond=0.0)


def lustig(c, x, y, s, **pose):
    p = dict(LUSTIG, **pose)
    c.save()
    c.translate(x, y - p["rebond"])
    c.scale(s, s)
    c.rotate(p["incl"])
    jambes(c, 26, p["marche"])
    y_haut, y_bas = -JAMBE - CORPS_H, -JAMBE + 6
    epaule = (48, y_haut + 40)
    # bras arrière (derrière le corps)
    membre_trait(c, (-epaule[0], epaule[1]), p["main_g"], 7.5, -0.12)
    ellipse(c, *p["main_g"], 10, 10, GANT, ep=4)
    # manteau : haricot prune avec lumière latérale
    lx = p["lumiere"][0]
    corps_haricot(c, 150, 104, y_bas, y_haut,
                  degrade_lin(-80, 0, 80, 0, [(0, PRUNE_OMBRE if lx > 0 else PRUNE_CLAIR), (0.5, PRUNE),
                                              (1, PRUNE_CLAIR if lx > 0 else PRUNE_OMBRE)]))
    # plastron blanc, cravate, revers en traits, boutons
    poly(c, [(-20, y_haut + 2), (0, y_haut + 62), (20, y_haut + 2)], "#F2EBDD", ep=4.5)
    poly(c, [(-6, y_haut + 10), (6, y_haut + 10), (4, y_haut + 52), (0, y_haut + 60), (-4, y_haut + 52)], "#2A1530",
         ep=3.5)
    trait(c, [(-30, y_haut + 4), (0, y_haut + 72), (30, y_haut + 4)], ENCRE, 4.5)
    trait(c, [(0, y_haut + 72), (0, y_bas - 4)], ENCRE, 4)
    for k in range(3):
        ellipse(c, -11, y_haut + 92 + k * 28, 4.5, 4.5, "#E3B341", ep=2.5)
    # tête (pivote autour de la base)
    cx, cy = 0, y_haut - R_TETE + COU
    c.save()
    c.translate(0, y_haut + 10)
    c.rotate(p["tete"])
    c.translate(0, -(y_haut + 10))
    tete_ronde(c, cx, cy, R_TETE, p["lumiere"], p["rim"], p["force_rim"])
    r = R_TETE
    yeux(c, cx, cy, r, p["yeux"], p["regard"])
    sourcils(c, cx, cy, r, p["sourcil_g"], p["sourcil_d"])
    # moustache fine bouclée
    for cote in (-1, 1):
        courbe(c, (cx + cote * 0.02 * r, cy + 0.30 * r), (cx + cote * 0.10 * r, cy + 0.26 * r),
               (cx + cote * 0.18 * r, cy + 0.28 * r), (cx + cote * 0.22 * r, cy + 0.23 * r), "#24162A", 0.045 * r)
        c.arc(cx + cote * 0.225 * r, cy + 0.205 * r, 0.022 * r, 0, 2 * math.pi)
        remplir_tracer(c, None, ep=0.022 * r)
    bouche(c, cx + 0.02 * r, cy + 0.42 * r, r, p["bouche"], p["ouverture"], coin=1.0)
    # cicatrice sur la joue gauche du personnage (côté droit de l'image)
    trait(c, [(cx + 0.52 * r, cy - 0.02 * r), (cx + 0.62 * r, cy + 0.24 * r)], "#A9575A", 0.028 * r)
    for k in range(3):
        u = 0.25 + 0.25 * k
        px_, py_ = cx + (0.52 + 0.10 * u) * r, cy + (-0.02 + 0.26 * u) * r
        trait(c, [(px_ - 0.035 * r, py_ + 0.012 * r), (px_ + 0.035 * r, py_ - 0.012 * r)], "#A9575A", 0.02 * r)
    # haut-de-forme (se soulève et bascule)
    lev = p["chapeau"]
    c.save()
    c.translate(cx + 6, cy - 0.78 * r - 70 * lev)
    c.rotate(-0.06 - 0.35 * lev)
    ellipse(c, 0, 0, 0.92 * r, 0.14 * r, "#1A1522", ep=5)
    poly(c, [(-0.56 * r, -2), (-0.6 * r, -1.05 * r), (0.6 * r, -1.05 * r), (0.56 * r, -2)],
         degrade_lin(-0.6 * r, 0, 0.6 * r, 0, [(0, "#0E0B14"), (0.75, "#2A2333"), (1, "#433A50")]), ep=5)
    poly(c, [(-0.57 * r, -4), (-0.58 * r, -0.26 * r), (0.58 * r, -0.26 * r), (0.57 * r, -4)], "#7E3F8E", ep=4)
    ellipse(c, 0, -1.05 * r, 0.6 * r, 0.1 * r, "#2A2333", ep=5)
    trait(c, [(0.36 * r, -0.34 * r), (0.38 * r, -0.95 * r)], "#6A6078", 5, alpha=0.7)
    c.restore()
    c.restore()
    # bras avant
    membre_trait(c, epaule, p["main_d"], 7.5, 0.12)
    ellipse(c, *p["main_d"], 10, 10, GANT, ep=4)
    c.restore()


# ------------------------------------------------------------------ André Poisson
POISSON = dict(tete=0.0, regard=(-0.2, 0.0), yeux="ouverts", bouche="cache", ouverture=0.0, sourcils_h=0.0,
               main_d=(118, -88), main_g=(-118, -88), lumiere=(0.6, -0.5), rim="#FFD9A0", force_rim=1.0,
               rebond=0.0, taille_yeux=1.0)


def poisson(c, x, y, s, **pose):
    p = dict(POISSON, **pose)
    c.save()
    c.translate(x, y - p["rebond"])
    c.scale(s, s)
    jambes(c, 34, None, "#3A2418", longueur=62)
    y_haut, y_bas = -62 - 160, -62 + 6
    membre_trait(c, (-70, y_haut + 40), p["main_g"], 7.5, -0.12)
    lx = p["lumiere"][0]
    corps_haricot(c, 210, 150, y_bas, y_haut,
                  degrade_lin(-110, 0, 110, 0, [(0, OCRE_OMBRE if lx > 0 else OCRE_CLAIR), (0.5, OCRE),
                                                (1, OCRE_CLAIR if lx > 0 else OCRE_OMBRE)]))
    poly(c, [(-26, y_haut + 2), (0, y_haut + 52), (26, y_haut + 2)], "#F1E9DA", ep=4.5)
    for k in range(3):
        ellipse(c, 0, y_haut + 74 + k * 26, 5, 5, "#3B2A22", ep=2.5)
    courbe(c, (6, y_haut + 96), (34, y_haut + 108), (56, y_haut + 102), (70, y_haut + 86), "#E3B341", 4)
    r = R_TETE + 4
    cx, cy = 0, y_haut - r + COU
    c.save()
    c.translate(0, y_haut + 10)
    c.rotate(p["tete"])
    c.translate(0, -(y_haut + 10))
    tete_ronde(c, cx, cy, r, p["lumiere"], p["rim"], p["force_rim"])
    halo(c, cx - 0.5 * r, cy + 0.22 * r, 0.24 * r, "#EE6C5A", 0.5)   # joues rouges
    halo(c, cx + 0.5 * r, cy + 0.22 * r, 0.24 * r, "#EE6C5A", 0.5)
    yeux(c, cx, cy - 0.02 * r, r, p["yeux"], p["regard"], ecart=0.3, taille=p["taille_yeux"])
    h = p["sourcils_h"]
    for cote in (-1, 1):   # sourcils épais, broussailleux
        bx = cx + cote * 0.3 * r
        by = cy - 0.27 * r - h * 0.14 * r
        c.save()
        c.translate(bx, by)
        c.rotate(cote * (0.12 - 0.3 * h))
        rrect(c, -0.13 * r, -0.035 * r, 0.26 * r, 0.07 * r, 0.035 * r, "#4A3326", contour=False)
        c.restore()
    if p["bouche"] != "cache":
        bouche(c, cx, cy + 0.50 * r, r, p["bouche"], p["ouverture"])
    lev = -0.05 * r if p["bouche"] == "ouverte" else 0.0      # la moustache se soulève quand il rit
    c.save()
    c.translate(0, lev)
    # moustache de morse (cache la bouche au repos)
    c.move_to(cx - 0.06 * r, cy + 0.20 * r)
    c.curve_to(cx - 0.36 * r, cy + 0.14 * r, cx - 0.50 * r, cy + 0.30 * r, cx - 0.44 * r, cy + 0.50 * r)
    c.curve_to(cx - 0.30 * r, cy + 0.38 * r, cx - 0.16 * r, cy + 0.36 * r, cx, cy + 0.36 * r)
    c.curve_to(cx + 0.16 * r, cy + 0.36 * r, cx + 0.30 * r, cy + 0.38 * r, cx + 0.44 * r, cy + 0.50 * r)
    c.curve_to(cx + 0.50 * r, cy + 0.30 * r, cx + 0.36 * r, cy + 0.14 * r, cx + 0.06 * r, cy + 0.20 * r)
    c.close_path()
    remplir_tracer(c, "#6A4530", ep=0.035 * r)
    c.restore()
    # chapeau melon
    ellipse(c, cx, cy - 0.66 * r, 1.0 * r, 0.15 * r, "#2B201B", ep=5)
    c.move_to(cx - 0.68 * r, cy - 0.68 * r)
    c.curve_to(cx - 0.7 * r, cy - 1.42 * r, cx + 0.7 * r, cy - 1.42 * r, cx + 0.68 * r, cy - 0.68 * r)
    c.close_path()
    remplir_tracer(c, degrade_lin(cx - 0.7 * r, 0, cx + 0.7 * r, 0, [(0, "#1C1512"), (0.7, "#33261F"), (1, "#5E4A3F")]),
                   ep=5)
    trait(c, [(cx - 0.66 * r, cy - 0.78 * r), (cx + 0.66 * r, cy - 0.78 * r)], "#120E0C", 0.08 * r)
    courbe(c, (cx + 0.22 * r, cy - 1.2 * r), (cx + 0.38 * r, cy - 1.14 * r), (cx + 0.5 * r, cy - 1.0 * r),
           (cx + 0.54 * r, cy - 0.86 * r), "#8A7466", 5)
    c.restore()
    membre_trait(c, (70, y_haut + 40), p["main_d"], 7.5, 0.12)
    c.restore()


# ------------------------------------------------------------------ figurants de dos
def ferrailleur_de_dos(c, x, y, s, veste="#2A2433", casquette="#3A3140", lumiere="#F2B45A"):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    corps_haricot(c, 190, 130, 0, -170, veste)
    r = 92
    cy = -170 - r + COU
    c.arc(0, cy, r, 0, 2 * math.pi)
    remplir_tracer(c, "#4A3A30")
    c.move_to(-r * 0.98, cy - 0.1 * r)
    c.curve_to(-r, cy - 1.1 * r, r, cy - 1.1 * r, r * 0.98, cy - 0.1 * r)
    c.close_path()
    remplir_tracer(c, casquette, ep=5)
    rr, gg, bb, _ = rgb(lumiere)
    c.set_source_rgba(rr, gg, bb, 0.75)
    c.set_line_width(6)
    c.arc(0, cy, r - 5, -2.7, -0.45)
    c.stroke()
    c.restore()


# ------------------------------------------------------------------ la tour Eiffel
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
    c.save()
    chemin_tour(c, x, y, h)
    c.clip()
    r, g, b, _ = rgb(treillis)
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
    rrect(c, x - 0.19 * h, y - 0.205 * h, 0.38 * h, 0.028 * h, 3, "#2C1F18", ep=ep * 0.8)
    rrect(c, x - 0.105 * h, y - 0.395 * h, 0.21 * h, 0.022 * h, 3, "#2C1F18", ep=ep * 0.8)
    rrect(c, x - 0.03 * h, y - 0.905 * h, 0.06 * h, 0.03 * h, 3, "#2C1F18", ep=ep * 0.7)
    if lumieres:
        for (u, v) in [(-0.17, -0.19), (0.17, -0.19), (-0.09, -0.385), (0.09, -0.385), (0, -0.9), (0, -1.0),
                       (-0.05, -0.6), (0.05, -0.6), (-0.21, -0.05), (0.21, -0.05)]:
            scint = 0.85 + 0.15 * math.sin(7 * t + 13 * u + 5 * v)
            halo(c, x + u * h, y + v * h, h * 0.05, "#FFC86B", 0.55 * scint)
            ellipse(c, x + u * h, y + v * h, max(2, h * 0.006), max(2, h * 0.006), "#FFF1C4", contour=False)
