"""Le « studio » : scène à quatre couches, carte de lumière, personnages et accessoires.

Principe du style (version 3) :
  1. l'image est dessinée à plat, en pleine couleur, avec un contour d'encre fin (couche `art`) ;
  2. une carte de lumière (couche `lum`) part d'une pénombre bleutée et reçoit des formes de
     lumière (cônes de lampes, flaques au sol, fenêtres) ; elle est floutée puis MULTIPLIÉE
     sur l'image : ce qui n'est pas éclairé tombe dans le noir bleu, personnages compris ;
  3. les sources lumineuses (couche `emi`) ajoutent leur halo par-dessus ;
  4. les textes d'habillage (couche `hud`) sont posés après la lumière.
"""
import math

import cairo
import numpy as np
from PIL import Image, ImageFilter

from dessin import (ENCRE, EP, H, L, clamp, courbe, ellipse, poly, remplir_tracer, rgb, rrect, source,
                    texte, trait)

PEAU = "#EFC193"
MANUSCRIT = "Kalam"


# ================================================================== scène et composition
def _ctx(surface, echelle=1.0):
    c = cairo.Context(surface)
    c.set_antialias(cairo.ANTIALIAS_BEST)
    if echelle != 1.0:
        c.scale(echelle, echelle)
    return c


def _lire(surface):
    w, h = surface.get_width(), surface.get_height()
    return np.ndarray((h, w, 4), np.uint8, surface.get_data())


class Scene:
    """Quatre couches de dessin. `lum` et `emi` sont à demi-résolution (elles seront floutées)."""

    def __init__(self, ambiance=(0.34, 0.38, 0.55), flou=9, vignette=0.6, halo=0.9):
        self.s_art = cairo.ImageSurface(cairo.FORMAT_RGB24, L, H)
        self.s_lum = cairo.ImageSurface(cairo.FORMAT_RGB24, L // 2, H // 2)
        self.s_emi = cairo.ImageSurface(cairo.FORMAT_RGB24, L // 2, H // 2)
        self.s_hud = cairo.ImageSurface(cairo.FORMAT_ARGB32, L, H)
        self.art, self.hud = _ctx(self.s_art), _ctx(self.s_hud)
        self.lum, self.emi = _ctx(self.s_lum, 0.5), _ctx(self.s_emi, 0.5)
        self.lum.set_source_rgb(*ambiance)
        self.lum.paint()
        self.lum.set_operator(cairo.OPERATOR_ADD)
        self.emi.set_operator(cairo.OPERATOR_ADD)
        self.flou, self.vignette, self.halo = flou, vignette, halo
        self.noir = 0.0                      # fondu au noir final (0 → 1)

    def camera(self, zoom=1.0, cx=L / 2, cy=H / 2):
        """Même cadrage sur l'image, la lumière et les halos."""
        for c in (self.art, self.lum, self.emi):
            c.translate(L / 2, H / 2)
            c.scale(zoom, zoom)
            c.translate(-cx, -cy)

    # --- formes de lumière (dessinées en coordonnées de l'image) -------------------------
    def cone(self, x, y, demi_haut, demi_bas, ybas, couleur=(1.0, 0.86, 0.62), force=0.75, fuite=0.45):
        """Cône d'une lampe : trapèze qui part de l'abat-jour et s'élargit jusqu'à ybas."""
        c = self.lum
        g = cairo.LinearGradient(0, y, 0, ybas)
        g.add_color_stop_rgba(0, *couleur, force)
        g.add_color_stop_rgba(1, *couleur, force * fuite)
        c.move_to(x - demi_haut, y)
        c.line_to(x + demi_haut, y)
        c.line_to(x + demi_bas, ybas)
        c.line_to(x - demi_bas, ybas)
        c.close_path()
        c.set_source(g)
        c.fill()

    def flaque(self, x, y, rx, ry, couleur=(1.0, 0.86, 0.62), force=0.6):
        """Flaque de lumière (ellipse pleine, adoucie par le flou de la carte)."""
        c = self.lum
        c.save()
        c.translate(x, y)
        c.scale(rx, ry)
        c.arc(0, 0, 1, 0, 2 * math.pi)
        c.restore()
        c.set_source_rgba(*couleur, force)
        c.fill()

    def lueur(self, x, y, r, couleur=(1.0, 0.86, 0.62), force=0.6, couche="lum"):
        """Lueur ronde en dégradé (autour d'une ampoule, d'une enseigne…)."""
        c = self.lum if couche == "lum" else self.emi
        g = cairo.RadialGradient(x, y, 0, x, y, r)
        g.add_color_stop_rgba(0, *couleur, force)
        g.add_color_stop_rgba(1, *couleur, 0)
        c.set_source(g)
        c.arc(x, y, r, 0, 2 * math.pi)
        c.fill()

    def plein_jour(self, force=1.0):
        self.lum.set_source_rgba(1, 1, 1, force)
        self.lum.paint()

    # --- composition finale ---------------------------------------------------------------
    _vig = {}

    def composer(self, indice, grain=2.4):
        art = _lire(self.s_art)[:, :, 2::-1].astype(np.float32) / 255
        lum = Image.fromarray(_lire(self.s_lum)[:, :, 2::-1].copy()).filter(ImageFilter.GaussianBlur(self.flou))
        lum = np.asarray(lum.resize((L, H), Image.BILINEAR), np.float32) / 255
        img = np.clip(art * (lum * 1.22), 0, 1)
        emi0 = Image.fromarray(_lire(self.s_emi)[:, :, 2::-1].copy())
        large = np.asarray(emi0.filter(ImageFilter.GaussianBlur(22)).resize((L, H), Image.BILINEAR), np.float32) / 255
        serre = np.asarray(emi0.filter(ImageFilter.GaussianBlur(5)).resize((L, H), Image.BILINEAR), np.float32) / 255
        img = 1 - (1 - img) * (1 - np.clip(large * self.halo, 0, 1)) * (1 - np.clip(serre * 0.55 * self.halo, 0, 1))
        if self.vignette not in Scene._vig:
            yy, xx = np.mgrid[0:H, 0:L].astype(np.float32)
            d = np.sqrt(((xx - L / 2) / (L / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
            Scene._vig[self.vignette] = (1 - self.vignette * np.clip((d - 0.38) / 0.62, 0, 1) ** 1.6)[:, :, None]
        img = img * Scene._vig[self.vignette]
        hud = _lire(self.s_hud).astype(np.float32) / 255        # alpha prémultiplié, ordre BGRA
        img = hud[:, :, 2::-1] + img * (1 - hud[:, :, 3:4])
        if self.noir > 0:
            img = img * (1 - self.noir)
        rng = np.random.default_rng(indice)
        bruit = rng.normal(0, grain / 255, (H // 2, L // 2, 1)).astype(np.float32)
        img = img + bruit.repeat(2, 0).repeat(2, 1)
        return (np.clip(img, 0, 1) * 255).astype(np.uint8)


# ================================================================== petits outils de dessin
def boite(c, x, y, w, h, couleur, ep=EP, r=0):
    if r:
        rrect(c, x, y, w, h, r, couleur, ep=ep)
    else:
        c.rectangle(x, y, w, h)
        remplir_tracer(c, couleur, ep=ep)


def ecrit(c, s, x, y, taille, couleur=ENCRE, ancre="centre", gras=True, police=MANUSCRIT, alpha=1.0, angle=0.0):
    """Texte manuscrit en capitales penchées (accessoires, pancartes, graphiques)."""
    c.save()
    c.translate(x, y)
    c.rotate(angle)
    texte(c, s, 0, 0, taille, police=police, couleur=couleur, ancre=ancre, gras=gras, alpha=alpha)
    c.restore()


def capsule(c, x, yt, w, h, couleur, ep=EP, bas=0.42):
    """Corps en capsule : épaules en demi-cercle, bas arrondi plus plat."""
    r, rb = w / 2, w * bas
    c.new_sub_path()
    c.arc(x, yt + r, r, math.pi, 2 * math.pi)
    c.line_to(x + r, yt + h - rb)
    c.curve_to(x + r, yt + h, x + r * 0.6, yt + h, x + r - rb, yt + h)
    c.line_to(x - r + rb, yt + h)
    c.curve_to(x - r * 0.6, yt + h, x - r, yt + h, x - r, yt + h - rb)
    c.close_path()
    remplir_tracer(c, couleur, ep=ep)


# ================================================================== personnage
def perso(c, x, y, s=1.0, peau=PEAU, corps="#5B3A6B", col="#F4F1E8", cravate=None, detail=None,
          cheveux=None, couleur_cheveux="#1B1620", chapeau=None, couleur_chapeau="#1A171F", ruban="#7A2E3A",
          chapeau_dy=0.0, chapeau_rot=0.0, moustache=None, monocle=False,
          face=1, regard=(0.0, 0.0), paupieres=0.0, cligne=False, clin=False, sourcils="neutre", bouche="sourire",
          bras_g=None, bras_d=None, marche=None, dos=False, ombre=None, penche=0.0, saut=0.0, assis=False,
          sueur=False):
    """Personnage du style : tête ronde (≈ 40 % de la hauteur), corps en capsule, jambes en traits.

    (x, y) : point au sol entre les pieds. s : échelle (1 → 256 px de haut).
    bras_g / bras_d : None (bras absent, comme au repos dans le style) ou (dx, dy) de la main
    par rapport à l'épaule. marche : phase en radians. ombre : "d" ou "g" pour couper le visage.
    """
    ep = max(3.2, EP * (0.75 + 0.25 * s))
    R, w, h, jambe = 52 * s, 86 * s, 122 * s, (0 if assis else 52 * s)
    y -= saut
    yb = y - jambe
    yt = yb - h
    xh, yh = x + penche * 30 * s, yt - R * 0.60
    # --- jambes : deux traits et deux petits pieds
    if not assis:
        for k, cote in enumerate((-1, 1)):
            ph = 0.0 if marche is None else math.sin(marche + k * math.pi)
            px = x + cote * 17 * s + ph * 16 * s
            py = y - (max(0.0, -ph) * 9 * s if marche is not None else 0)
            trait(c, [(x + cote * 15 * s, yb - 6 * s), (px, py - 5 * s)], ENCRE, ep * 1.05)
            ellipse(c, px + face * 7 * s, py - 4 * s, 12 * s, 6 * s, ENCRE, contour=False)
    # --- corps
    capsule(c, x, yt, w, h, corps, ep=ep)
    if not dos:
        c.save()                                      # col, cravate et détails restent dans la capsule
        capsule_chemin(c, x, yt, w, h)
        c.clip()
        if col:
            poly(c, [(x - 24 * s, yt - 4 * s), (x + 24 * s, yt - 4 * s), (x + 3 * s, yt + 40 * s), (x - 3 * s, yt + 40 * s)],
                 col, ep=ep * 0.8)
        if cravate:
            poly(c, [(x - 6 * s, yt + 26 * s), (x + 6 * s, yt + 26 * s), (x + 9 * s, yt + 70 * s), (x, yt + 80 * s),
                     (x - 9 * s, yt + 70 * s)], cravate, ep=ep * 0.7)
        if detail == "bretelles":
            for cote in (-1, 1):
                trait(c, [(x + cote * 24 * s, yt + 6 * s), (x + cote * 27 * s, yt + h)], "#3A2A22", 7 * s)
        elif detail == "gilet":
            trait(c, [(x, yt + 40 * s), (x, yt + h)], ENCRE, ep * 0.7)
            for k in range(3):
                ellipse(c, x + 8 * s, yt + (58 + k * 20) * s, 3 * s, 3 * s, "#E3B341", contour=False)
            courbe(c, (x - 30 * s, yt + 78 * s), (x - 18 * s, yt + 96 * s), (x - 4 * s, yt + 96 * s), (x + 4 * s, yt + 80 * s),
                   "#E3B341", 2.5 * s)
        elif detail == "pochette":
            poly(c, [(x + 18 * s, yt + 50 * s), (x + 34 * s, yt + 50 * s), (x + 26 * s, yt + 40 * s)], "#F4F1E8", ep=ep * 0.5)
        elif detail == "tablier":
            boite(c, x - 26 * s, yt + 52 * s, 52 * s, h, "#D9D2C0", ep=ep * 0.7)
        c.restore()
    # --- bras : absents au repos ; sinon un trait fin et une petite main ronde
    for cote, bras in ((-1, bras_g), (1, bras_d)):
        if bras is None:
            continue
        ex, ey = x + cote * w * 0.40, yt + h * 0.30
        mx, my = ex + bras[0] * s, ey + bras[1] * s
        cx_, cy_ = (ex + mx) / 2 + cote * 10 * s, (ey + my) / 2 + 16 * s
        c.move_to(ex, ey)
        c.curve_to(cx_, cy_, cx_, cy_, mx, my)
        c.set_line_width(ep * 1.05)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        source(c, ENCRE)
        c.stroke()
        ellipse(c, mx, my, 9 * s, 9 * s, peau, ep=ep * 0.7)
    # --- tête
    c.arc(xh, yh, R, 0, 2 * math.pi)
    remplir_tracer(c, peau, ep=ep)
    c.save()
    c.arc(xh, yh, R - ep * 0.4, 0, 2 * math.pi)
    c.clip()
    if cheveux == "casque" or dos:
        c.arc(xh - face * R * (0.0 if dos else 0.55), yh - R * (0.1 if dos else 0.75), R * (1.3 if dos else 1.15), 0, 2 * math.pi)
        source(c, couleur_cheveux)
        c.fill()
    elif cheveux == "raie":
        c.arc(xh - face * R * 0.35, yh - R * 1.05, R * 1.0, 0, 2 * math.pi)
        source(c, couleur_cheveux)
        c.fill()
    elif cheveux == "couronne":
        for cote in (-1, 1):
            ellipse(c, xh + cote * R * 0.98, yh - R * 0.05, R * 0.24, R * 0.42, couleur_cheveux, contour=False)
    if not dos:
        _visage(c, xh, yh, R, s, ep, peau, face, regard, paupieres, cligne, clin, sourcils, bouche, moustache, monocle, sueur)
    if ombre:
        k = 1 if ombre == "d" else -1
        c.rectangle(xh + (0.08 * R if k == 1 else -R * 1.1), yh - R, R * 1.02, 2 * R)
        c.set_source_rgba(0.05, 0.05, 0.13, 0.62)
        c.fill()
    # reflet « vitré » : fin croissant clair près du bord
    c.arc(xh, yh, R * 0.83, math.radians(150), math.radians(248))
    c.set_line_width(max(2.0, 3.2 * s))
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgba(1, 1, 1, 0.5)
    c.stroke()
    c.restore()
    # --- chapeau
    if chapeau:
        c.save()
        c.translate(xh, yh - chapeau_dy * s)
        c.rotate(chapeau_rot)
        if chapeau == "haut":
            boite(c, -R * 0.70, -R * 2.02, R * 1.40, R * 1.30, couleur_chapeau, ep=ep, r=5 * s)
            c.rectangle(-R * 0.70 + ep / 2, -R * 1.02, R * 1.40 - ep, R * 0.26)
            source(c, ruban)
            c.fill()
            rrect(c, -R * 1.18, -R * 0.80, R * 2.36, R * 0.20, R * 0.10, couleur_chapeau, ep=ep)
            trait(c, [(-R * 0.52, -R * 1.86), (-R * 0.52, -R * 1.20)], "#FFFFFF", 2.6 * s, alpha=0.28)
        elif chapeau == "melon":
            c.arc(0, -R * 0.66, R * 0.84, math.pi, 2 * math.pi)
            c.close_path()
            remplir_tracer(c, couleur_chapeau, ep=ep)
            c.rectangle(-R * 0.84 + ep / 2, -R * 0.84, R * 1.68 - ep, R * 0.16)
            source(c, ruban)
            c.fill()
            rrect(c, -R * 1.16, -R * 0.70, R * 2.32, R * 0.17, R * 0.08, couleur_chapeau, ep=ep)
        elif chapeau == "casquette":
            c.move_to(-R * 0.98, -R * 0.52)
            c.curve_to(-R * 0.95, -R * 1.25, R * 0.95, -R * 1.25, R * 0.98, -R * 0.52)
            c.close_path()
            remplir_tracer(c, couleur_chapeau, ep=ep)
            if not dos:
                rrect(c, (R * 0.35 if face > 0 else -R * 1.35), -R * 0.60, R * 1.0, R * 0.15, R * 0.07, couleur_chapeau, ep=ep)
        c.restore()
    return xh, yh, R


def capsule_chemin(c, x, yt, w, h, bas=0.42):
    r, rb = w / 2, w * bas
    c.new_sub_path()
    c.arc(x, yt + r, r, math.pi, 2 * math.pi)
    c.line_to(x + r, yt + h - rb)
    c.curve_to(x + r, yt + h, x + r * 0.6, yt + h, x + r - rb, yt + h)
    c.line_to(x - r + rb, yt + h)
    c.curve_to(x - r * 0.6, yt + h, x - r, yt + h, x - r, yt + h - rb)
    c.close_path()


def _visage(c, xh, yh, R, s, ep, peau, face, regard, paupieres, cligne, clin, sourcils, bouche, moustache, monocle, sueur):
    """Visage minuscule et simple : deux petits ovales, paupières, sourcils fins, petite bouche."""
    fx = xh + face * R * 0.20 + regard[0] * R * 0.06
    ey = yh - R * 0.04 + regard[1] * R * 0.05
    rx, ry = R * 0.085, R * 0.135
    fin = max(2.4, ep * 0.72)
    for k, cote in enumerate((-1, 1)):
        ox = fx + cote * R * 0.30
        ferme = cligne or (clin and cote == face)
        if ferme:
            courbe(c, (ox - rx * 1.7, ey), (ox - rx * 0.6, ey + ry * 0.8), (ox + rx * 0.6, ey + ry * 0.8), (ox + rx * 1.7, ey), ENCRE, fin)
        else:
            ellipse(c, ox + regard[0] * rx * 0.5, ey + regard[1] * ry * 0.3, rx, ry, ENCRE, contour=False)
            if paupieres > 0:
                yl = ey - ry * 1.15 + 2.1 * ry * paupieres
                c.rectangle(ox - rx * 2.0, ey - ry * 1.6, rx * 4.0, yl - (ey - ry * 1.6))
                source(c, peau)
                c.fill()
                trait(c, [(ox - rx * 1.7, yl), (ox + rx * 1.7, yl)], ENCRE, fin)
        # sourcils
        by = ey - R * 0.34
        dx0, dx1, dy0, dy1 = -rx * 1.8, rx * 1.8, 0.0, 0.0
        if sourcils == "fronce":
            dy0, dy1 = (-R * 0.07, R * 0.07) if cote == -1 else (R * 0.07, -R * 0.07)
        elif sourcils == "haut":
            by -= R * 0.12
        elif sourcils == "inquiet":
            dy0, dy1 = (R * 0.07, -R * 0.07) if cote == -1 else (-R * 0.07, R * 0.07)
        elif sourcils == "malin" and cote == face:
            by -= R * 0.13
            dy0, dy1 = (R * 0.03, -R * 0.05) if cote == -1 else (-R * 0.05, R * 0.03)
        trait(c, [(ox + dx0, by + dy0), (ox + dx1, by + dy1)], ENCRE, fin)
    if monocle:
        ox = fx + face * R * 0.30
        c.arc(ox, ey, R * 0.24, 0, 2 * math.pi)
        c.set_source_rgba(0.75, 0.88, 1.0, 0.25)
        c.fill_preserve()
        c.set_line_width(fin * 0.9)
        source(c, "#E3B341")
        c.stroke()
        courbe(c, (ox + face * R * 0.2, ey + R * 0.14), (ox + face * R * 0.5, ey + R * 0.5), (ox + face * R * 0.4, ey + R * 0.9),
               (ox + face * R * 0.15, ey + R * 1.2), "#E3B341", fin * 0.7)
    my = yh + R * 0.46
    if moustache == "fine":
        for cote in (-1, 1):
            courbe(c, (fx, my - R * 0.17), (fx + cote * R * 0.14, my - R * 0.10), (fx + cote * R * 0.26, my - R * 0.12),
                   (fx + cote * R * 0.36, my - R * 0.24), ENCRE, fin * 1.25)
    elif moustache == "grosse":
        for cote in (-1, 1):
            ellipse(c, fx + cote * R * 0.19, my - R * 0.13, R * 0.24, R * 0.105, "#4A3526", ep=fin * 0.8, angle=cote * 0.28)
    if bouche == "sourire":
        courbe(c, (fx - R * 0.17, my), (fx - R * 0.06, my + R * 0.13), (fx + R * 0.06, my + R * 0.13), (fx + R * 0.17, my), ENCRE, fin)
    elif bouche == "rictus":
        courbe(c, (fx - R * 0.12, my + R * 0.05), (fx, my + R * 0.13), (fx + face * R * 0.14, my + R * 0.10),
               (fx + face * R * 0.24, my - R * 0.05), ENCRE, fin)
    elif bouche == "neutre":
        trait(c, [(fx - R * 0.11, my + R * 0.04), (fx + R * 0.11, my + R * 0.04)], ENCRE, fin)
    elif bouche == "ouverte":
        c.move_to(fx - R * 0.17, my - R * 0.01)
        c.curve_to(fx - R * 0.14, my + R * 0.28, fx + R * 0.14, my + R * 0.28, fx + R * 0.17, my - R * 0.01)
        c.close_path()
        remplir_tracer(c, "#5A1F28", ep=fin * 0.9)
        ellipse(c, fx, my + R * 0.15, R * 0.08, R * 0.045, "#E06A6A", contour=False)
    elif bouche == "o":
        ellipse(c, fx, my + R * 0.05, R * 0.075, R * 0.095, "#5A1F28", ep=fin * 0.8)
    if sueur:
        gx, gy = xh - face * R * 0.55, yh - R * 0.35
        c.move_to(gx, gy - R * 0.16)
        c.curve_to(gx + R * 0.12, gy + R * 0.02, gx + R * 0.08, gy + R * 0.12, gx, gy + R * 0.12)
        c.curve_to(gx - R * 0.08, gy + R * 0.12, gx - R * 0.12, gy + R * 0.02, gx, gy - R * 0.16)
        remplir_tracer(c, "#9FD3F2", ep=fin * 0.7)


# ================================================================== la tour (dessin original, à plat)
def tour(c, x, y, h, couleur="#8A6B52", ep=EP, treillis=True, fenetres=None):
    """Tour Eiffel stylisée, pied au point (x, y), hauteur h. Renvoie les ordonnées des étages."""
    def demi(u):                                     # demi-largeur à la hauteur u (0 = sommet, 1 = sol)
        return h * (0.010 + 0.225 * u ** 2.35)
    us = [i / 24 for i in range(25)]
    gauche = [(x - demi(u), y - h * (1 - u)) for u in us]
    droite = [(x + demi(u), y - h * (1 - u)) for u in reversed(us)]
    c.move_to(*gauche[0])
    for p in gauche[1:] + droite:
        c.line_to(*p)
    c.close_path()
    remplir_tracer(c, couleur, ep=ep)
    # arche entre les pieds
    c.save()
    c.translate(x, y + ep)
    c.scale(demi(1.0) * 0.60, h * 0.165)
    c.arc(0, 0, 1, math.pi, 2 * math.pi)
    c.restore()
    c.close_path()
    c.set_operator(cairo.OPERATOR_CLEAR if c.get_target().get_format() == cairo.FORMAT_ARGB32 else cairo.OPERATOR_OVER)
    remplir_tracer(c, fenetres or "#151B2E", ep=ep)
    c.set_operator(cairo.OPERATOR_OVER)
    etages = {}
    for nom, u, e in (("e1", 0.74, 0.030), ("e2", 0.50, 0.022), ("e3", 0.13, 0.014)):
        d = demi(u) + h * 0.022
        yy = y - h * (1 - u)
        boite(c, x - d, yy - h * e / 2, 2 * d, h * e, couleur, ep=ep)
        etages[nom] = yy
    if treillis:
        fin = max(1.6, ep * 0.5)
        for u0, u1, n in ((0.52, 0.72, 2), (0.15, 0.48, 4)):
            for k in range(n):
                a, b = u0 + (u1 - u0) * k / n, u0 + (u1 - u0) * (k + 1) / n
                trait(c, [(x - demi(a), y - h * (1 - a)), (x + demi(b), y - h * (1 - b))], ENCRE, fin, alpha=0.55)
                trait(c, [(x + demi(a), y - h * (1 - a)), (x - demi(b), y - h * (1 - b))], ENCRE, fin, alpha=0.55)
        for cote in (-1, 1):                          # croisillons dans les pieds
            for k in range(3):
                a, b = 0.78 + 0.07 * k, 0.85 + 0.07 * k
                xa0, xa1 = x + cote * demi(a), x + cote * demi(a) * 0.55
                xb0, xb1 = x + cote * demi(b), x + cote * demi(b) * 0.62
                trait(c, [(xa0, y - h * (1 - a)), (xb1, y - h * (1 - min(b, 1)))], ENCRE, fin, alpha=0.5)
                trait(c, [(xa1, y - h * (1 - a)), (xb0, y - h * (1 - min(b, 1)))], ENCRE, fin, alpha=0.5)
    trait(c, [(x, y - h), (x, y - h * 1.055)], ENCRE, ep)
    return etages


# ================================================================== accessoires
def lampe_banquier(c, sc, x, y, s=1.0, allumee=True):
    """Lampe de bureau à abat-jour vert (pied en laiton). (x, y) : centre du socle sur la table."""
    ellipse(c, x, y - 5 * s, 46 * s, 10 * s, "#B8923A")
    boite(c, x - 5 * s, y - 96 * s, 10 * s, 90 * s, "#B8923A")
    poly(c, [(x - 74 * s, y - 96 * s), (x + 74 * s, y - 96 * s), (x + 56 * s, y - 132 * s), (x - 56 * s, y - 132 * s)], "#2F7D55")
    if allumee:
        boite(c, x - 66 * s, y - 97 * s, 132 * s, 7 * s, "#FFF2C4", ep=EP * 0.6)
        sc.emi.rectangle(x - 66 * s, y - 100 * s, 132 * s, 12 * s)
        sc.emi.set_source_rgba(1.0, 0.9, 0.6, 0.9)
        sc.emi.fill()


def suspension(c, sc, x, y, s=1.0, couleur="#2F7D55", ytop=0):
    """Suspension : fil, abat-jour trapézoïdal, ampoule lumineuse."""
    trait(c, [(x, ytop), (x, y - 40 * s)], ENCRE, EP * 0.8)
    poly(c, [(x - 30 * s, y - 40 * s), (x + 30 * s, y - 40 * s), (x + 62 * s, y), (x - 62 * s, y)], couleur)
    ellipse(c, x, y + 2 * s, 40 * s, 9 * s, "#FFF2C4", ep=EP * 0.6)
    sc.emi.save()
    sc.emi.translate(x, y + 2 * s)
    sc.emi.scale(44 * s, 12 * s)
    sc.emi.arc(0, 0, 1, 0, 2 * math.pi)
    sc.emi.restore()
    sc.emi.set_source_rgba(1.0, 0.9, 0.62, 0.95)
    sc.emi.fill()


def horloge(c, x, y, r, heure=11.1, cadre="#F4EEDC"):
    ellipse(c, x, y, r, r, cadre)
    for k in range(12):
        a = k * math.pi / 6
        trait(c, [(x + math.sin(a) * r * 0.80, y - math.cos(a) * r * 0.80), (x + math.sin(a) * r * 0.9, y - math.cos(a) * r * 0.9)],
              ENCRE, 2.2)
    ah, am = (heure % 12) / 12 * 2 * math.pi, (heure % 1) * 2 * math.pi
    trait(c, [(x, y), (x + math.sin(ah) * r * 0.5, y - math.cos(ah) * r * 0.5)], ENCRE, 4.5)
    trait(c, [(x, y), (x + math.sin(am) * r * 0.72, y - math.cos(am) * r * 0.72)], ENCRE, 3.2)


def calendrier(c, x, y, w, mois="MAI", annee="1925"):
    boite(c, x, y, w, w * 1.15, "#F4EEDC")
    boite(c, x, y, w, w * 0.30, "#D9412F")
    ecrit(c, mois, x + w / 2, y + w * 0.235, w * 0.21, "#FFFFFF")
    ecrit(c, annee, x + w / 2, y + w * 0.82, w * 0.34, ENCRE)


def fenetre_nuit(c, sc, x, y, w, h, t=0.0, tour_x=0.5, rideaux="#8C2F39"):
    """Fenêtre sur Paris la nuit : ciel, toits, la tour au loin, croisillons, rideaux."""
    boite(c, x - 12, y - 12, w + 24, h + 24, "#6B4A33")
    c.save()
    c.rectangle(x, y, w, h)
    c.clip()
    c.rectangle(x, y, w, h)
    source(c, "#17203C")
    c.fill()
    rng = np.random.default_rng(7)
    for _ in range(26):
        ex, ey = x + rng.uniform(0, w), y + rng.uniform(0, h * 0.55)
        ellipse(c, ex, ey, 2.2, 2.2, "#DDE6FF", contour=False)
    tour(c, x + w * tour_x, y + h * 0.90, h * 0.62, couleur="#3B3550", ep=3, treillis=False, fenetres="#17203C")
    xx = x - 10
    while xx < x + w:
        ww, hh = rng.uniform(46, 90), rng.uniform(h * 0.12, h * 0.30)
        boite(c, xx, y + h - hh, ww, hh + 10, "#232A45", ep=3)
        for i in range(int(ww // 22)):
            for j in range(int(hh // 30)):
                if rng.random() < 0.45:
                    c.rectangle(xx + 8 + i * 22, y + h - hh + 10 + j * 30, 9, 13)
                    source(c, "#F6C453")
                    c.fill()
                    sc.emi.rectangle(xx + 8 + i * 22, y + h - hh + 10 + j * 30, 9, 13)
                    sc.emi.set_source_rgba(1, 0.78, 0.3, 0.55)
                    sc.emi.fill()
        xx += ww
    c.restore()
    trait(c, [(x + w / 2, y), (x + w / 2, y + h)], "#6B4A33", 10)
    trait(c, [(x, y + h * 0.42), (x + w, y + h * 0.42)], "#6B4A33", 10)
    c.rectangle(x, y, w, h)
    remplir_tracer(c, None)
    for cote in (-1, 1):                                  # rideaux
        x0 = x - 40 if cote == -1 else x + w - 30
        c.move_to(x0, y - 30)
        c.line_to(x0 + 70, y - 30)
        c.curve_to(x0 + 70 - cote * 6, y + h * 0.5, x0 + 70 + cote * 14, y + h * 0.8, x0 + 70 - cote * 4, y + h + 40)
        c.line_to(x0, y + h + 40)
        c.close_path()
        remplir_tracer(c, rideaux)
        for k in (0.33, 0.66):
            trait(c, [(x0 + 70 * k, y - 20), (x0 + 70 * k, y + h + 30)], ENCRE, 2.2, alpha=0.5)
    boite(c, x - 56, y - 46, w + 112, 20, "#B8923A")
    sc.lueur(x + w / 2, y + h / 2, w * 0.9, (0.45, 0.55, 0.95), 0.35)


def telephone(c, x, y, s=1.0):
    """Téléphone « chandelier » des années 1920."""
    ellipse(c, x, y - 6 * s, 30 * s, 9 * s, "#1E1B22")
    boite(c, x - 5 * s, y - 84 * s, 10 * s, 78 * s, "#1E1B22")
    ellipse(c, x, y - 92 * s, 15 * s, 12 * s, "#1E1B22")
    courbe(c, (x + 8 * s, y - 60 * s), (x + 30 * s, y - 64 * s), (x + 28 * s, y - 40 * s), (x + 30 * s, y - 34 * s), ENCRE, EP)
    boite(c, x + 22 * s, y - 62 * s, 14 * s, 40 * s, "#1E1B22", r=5 * s)


def carafe(c, x, y, s=1.0):
    c.move_to(x - 9 * s, y - 70 * s)
    c.line_to(x + 9 * s, y - 70 * s)
    c.line_to(x + 9 * s, y - 50 * s)
    c.curve_to(x + 30 * s, y - 36 * s, x + 26 * s, y, x + 20 * s, y)
    c.line_to(x - 20 * s, y)
    c.curve_to(x - 26 * s, y, x - 30 * s, y - 36 * s, x - 9 * s, y - 50 * s)
    c.close_path()
    remplir_tracer(c, (0.78, 0.9, 0.96, 0.75))
    c.rectangle(x - 19 * s, y - 28 * s, 38 * s, 26 * s)
    c.set_source_rgba(0.55, 0.78, 0.92, 0.7)
    c.fill()


def verre(c, x, y, s=1.0, plein="#E8B64A"):
    poly(c, [(x - 13 * s, y - 34 * s), (x + 13 * s, y - 34 * s), (x + 10 * s, y), (x - 10 * s, y)], (0.85, 0.93, 0.97, 0.8))
    if plein:
        poly(c, [(x - 11.5 * s, y - 20 * s), (x + 11.5 * s, y - 20 * s), (x + 9 * s, y - 2 * s), (x - 9 * s, y - 2 * s)], plein,
             contour=False)


def fumee(c, x, y, t, s=1.0, n=3):
    """Volute de fumée : traits ondulants qui montent et s'effacent."""
    for k in range(n):
        ph = (t * 0.35 + k / n) % 1
        yy = y - ph * 120 * s
        xx = x + math.sin(ph * 7 + k) * 10 * s
        courbe(c, (xx, yy), (xx + 9 * s, yy - 12 * s), (xx - 9 * s, yy - 24 * s), (xx, yy - 36 * s), (0.92, 0.92, 0.95, 0.5 * (1 - ph)),
               2.6 * s)
