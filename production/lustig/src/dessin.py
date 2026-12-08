"""Moteur de dessin : primitives à contour épais, lumière, post-traitement, courbes d'animation.

Tout est vectoriel (pycairo), image par image. Convention : 1920 × 1080, origine en haut à gauche.
"""
import math

import cairo
import numpy as np
from PIL import Image, ImageFilter

L, H = 1920, 1080
ENCRE = "#140F1C"          # couleur de tous les contours
EP = 7.0                   # épaisseur standard des contours (px)


# ------------------------------------------------------------------ couleurs
def rgb(h, a=1.0):
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)


def melange(c1, c2, t):
    a, b = rgb(c1), rgb(c2)
    return "#%02X%02X%02X" % tuple(int(255 * (a[i] * (1 - t) + b[i] * t)) for i in range(3))


def source(c, couleur):
    if isinstance(couleur, str):
        c.set_source_rgba(*rgb(couleur))
    elif isinstance(couleur, tuple):
        c.set_source_rgba(*couleur)
    else:
        c.set_source(couleur)


def degrade_v(y0, y1, haut, bas):
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgba(0, *rgb(haut))
    g.add_color_stop_rgba(1, *rgb(bas))
    return g


def degrade_lin(x0, y0, x1, y1, arrets):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for p, col in arrets:
        g.add_color_stop_rgba(p, *(rgb(col) if isinstance(col, str) else col))
    return g


def degrade_rad(x, y, r, arrets):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    for p, col in arrets:
        g.add_color_stop_rgba(p, *(rgb(col) if isinstance(col, str) else col))
    return g


# ------------------------------------------------------------------ formes
def remplir_tracer(c, remplissage, contour=True, ep=EP, couleur_contour=ENCRE):
    if remplissage is not None:
        source(c, remplissage)
        c.fill_preserve() if contour else c.fill()
    if contour:
        c.set_line_width(ep)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        source(c, couleur_contour)
        c.stroke()
    elif remplissage is None:
        c.new_path()


def poly(c, pts, remplissage, contour=True, ep=EP):
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.close_path()
    remplir_tracer(c, remplissage, contour, ep)


def ellipse(c, x, y, rx, ry, remplissage, contour=True, ep=EP, angle=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(angle)
    c.scale(rx, ry)
    c.arc(0, 0, 1, 0, 2 * math.pi)
    c.restore()
    remplir_tracer(c, remplissage, contour, ep)


def rrect(c, x, y, w, h, r, remplissage, contour=True, ep=EP):
    r = min(r, w / 2, h / 2)
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    c.close_path()
    remplir_tracer(c, remplissage, contour, ep)


def trait(c, pts, couleur=ENCRE, ep=EP, alpha=1.0):
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.set_line_width(ep)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    r, g, b, _ = rgb(couleur)
    c.set_source_rgba(r, g, b, alpha)
    c.stroke()


def courbe(c, p0, p1, p2, p3, couleur=ENCRE, ep=EP):
    c.move_to(*p0)
    c.curve_to(*p1, *p2, *p3)
    c.set_line_width(ep)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    source(c, couleur)
    c.stroke()


def membre(c, pts, couleur, ep_int, ep_contour=EP):
    """Membre « tube » : un trait épais d'encre, puis la couleur par-dessus (contour net)."""
    trait(c, pts, ENCRE, ep_int + 2 * ep_contour)
    trait(c, pts, couleur, ep_int)


def lumiere_cone(c, x, y, x0, x1, ybas, couleur, alpha=0.35):
    """Cône de lumière volumétrique (additif visuel par dégradé)."""
    g = cairo.LinearGradient(0, y, 0, ybas)
    r, gg, b, _ = rgb(couleur)
    g.add_color_stop_rgba(0, r, gg, b, alpha)
    g.add_color_stop_rgba(1, r, gg, b, 0.0)
    c.move_to(x - 12, y)
    c.line_to(x + 12, y)
    c.line_to(x1, ybas)
    c.line_to(x0, ybas)
    c.close_path()
    c.set_source(g)
    c.fill()


def halo(c, x, y, r, couleur, alpha=0.6):
    r_, g_, b_, _ = rgb(couleur)
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, r_, g_, b_, alpha)
    g.add_color_stop_rgba(1, r_, g_, b_, 0)
    c.arc(x, y, r, 0, 2 * math.pi)
    c.set_source(g)
    c.fill()


# ------------------------------------------------------------------ texte
def texte(c, s, x, y, taille, police="Bangers", couleur="#FFFFFF", contour=None, ep=8,
          ancre="centre", gras=False, alpha=1.0, espacement=0.0):
    c.select_font_face(police, cairo.FONT_SLANT_NORMAL,
                       cairo.FONT_WEIGHT_BOLD if gras else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(taille)
    ext = c.text_extents(s)
    larg = ext.x_advance + espacement * max(0, len(s) - 1)
    if ancre == "centre":
        x0 = x - larg / 2
    elif ancre == "droite":
        x0 = x - larg
    else:
        x0 = x
    c.move_to(x0, y)
    if espacement:
        for ch in s:
            c.text_path(ch)
            c.rel_move_to(espacement, 0)
    else:
        c.text_path(s)
    r, g, b, _ = rgb(couleur)
    if contour:
        c.set_line_width(ep)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        rr, gg, bb, _ = rgb(contour)
        c.set_source_rgba(rr, gg, bb, alpha)
        c.stroke_preserve()
    c.set_source_rgba(r, g, b, alpha)
    c.fill()
    return larg


def largeur_texte(c, s, taille, police="Bangers", gras=False):
    c.select_font_face(police, cairo.FONT_SLANT_NORMAL,
                       cairo.FONT_WEIGHT_BOLD if gras else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(taille)
    return c.text_extents(s).x_advance


# ------------------------------------------------------------------ animation
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out_back(x, s=2.2):
    x = clamp(x)
    x -= 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2


def ease_in_out(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def ease_in(x):
    x = clamp(x)
    return x * x * x


def claque(t, t0, duree=0.16, depassement=2.4):
    """Courbe « snap » : 0 avant t0, monte en `duree` avec dépassement, puis tient 1."""
    if t <= t0:
        return 0.0
    return ease_out_back((t - t0) / duree, depassement)


def sur_deux(t, ips=30):
    """Quantifie le temps « sur deux images » : les personnages bougent par poses tenues 2 images."""
    return math.floor(t * ips / 2) * 2 / ips


def ressort(t, t0, freq=5.0, amort=6.0):
    """Oscillation amortie après un impact (0 au repos)."""
    if t < t0:
        return 0.0
    d = t - t0
    return math.exp(-amort * d) * math.sin(2 * math.pi * freq * d)


# ------------------------------------------------------------------ post-traitement
class Post:
    """Halo lumineux (bloom), vignettage et grain, appliqués à chaque image."""

    def __init__(self, force_halo=0.55, seuil=0.62, vignette=0.42, grain=3.0):
        self.force_halo, self.seuil, self.grain = force_halo, seuil, grain
        yy, xx = np.mgrid[0:H, 0:L].astype(np.float32)
        d = np.sqrt(((xx - L / 2) / (L / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
        self.vig = (1 - vignette * np.clip(d - 0.25, 0, 1) ** 1.6 * 1.6).astype(np.float32)[..., None]

    def __call__(self, surface, indice, halo_supp=1.0):
        buf = np.ndarray((H, L, 4), np.uint8, surface.get_data())
        img = buf[..., [2, 1, 0]].astype(np.float32) / 255.0      # BGRA -> RGB
        lum = img.max(axis=2, keepdims=True)
        brillant = np.clip((lum - self.seuil) / (1 - self.seuil), 0, 1) * img
        petit = Image.fromarray((brillant * 255).astype(np.uint8)).resize((L // 4, H // 4), Image.BILINEAR)
        flou1 = np.asarray(petit.filter(ImageFilter.GaussianBlur(6)).resize((L, H), Image.BILINEAR), np.float32) / 255
        flou2 = np.asarray(petit.filter(ImageFilter.GaussianBlur(22)).resize((L, H), Image.BILINEAR), np.float32) / 255
        img = img + self.force_halo * halo_supp * (0.6 * flou1 + 0.9 * flou2)
        img = img * self.vig
        rng = np.random.default_rng(indice)
        img = img + rng.normal(0, self.grain / 255, (H // 2, L // 2, 1)).repeat(2, 0).repeat(2, 1).astype(np.float32)
        return (np.clip(img, 0, 1) * 255).astype(np.uint8)


def nouvelle_image():
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, L, H)
    c = cairo.Context(surf)
    c.set_antialias(cairo.ANTIALIAS_BEST)
    return surf, c


def camera(c, zoom=1.0, cx=L / 2, cy=H / 2, dx=0.0, dy=0.0, rot=0.0):
    """Applique un cadrage : zoom autour de (cx, cy), décalage, rotation légère."""
    c.translate(L / 2 + dx, H / 2 + dy)
    c.rotate(rot)
    c.scale(zoom, zoom)
    c.translate(-cx, -cy)


# ------------------------------------------------------------------ habillage
def etiquette(c, t, t0, s, x=70, y=H - 120, accent="#E3B341", taille=46):
    """Étiquette de lieu ou de date, bas gauche : cartouche sombre + barre d'accent, entrée qui claque."""
    k = claque(t, t0, 0.2)
    if k <= 0:
        return
    w = largeur_texte(c, s, taille) + 60
    c.save()
    c.translate(x, y)
    c.scale(1, clamp(k, 0, 1.3))
    rrect(c, 0, -34, w * min(1, k), 70, 10, "#0E0B16", ep=5)
    c.rectangle(0, -34, 14, 70)
    source(c, accent)
    c.fill()
    if k > 0.5:
        texte(c, s, 34, 18, taille, couleur="#F4EEDC", ancre="gauche", espacement=2, alpha=clamp((k - 0.5) * 3))
    c.restore()


def bandeau(c, t, t0, nom, fonction, x=90, y=H - 170, accent="#E3B341"):
    """Bandeau nominatif : nom en capitales + fonction, barre verticale d'accent."""
    k = claque(t, t0, 0.22)
    if k <= 0:
        return
    w = max(largeur_texte(c, nom, 64), largeur_texte(c, fonction, 40)) + 80
    c.save()
    c.translate(x - (1 - min(k, 1)) * 60, y)
    rrect(c, 0, -60, w, 128, 12, (0.055, 0.043, 0.086, 0.92), ep=5)
    c.rectangle(0, -60, 16, 128)
    source(c, accent)
    c.fill()
    texte(c, nom, 40, 0, 64, couleur="#FFFFFF", ancre="gauche", espacement=2, alpha=clamp(k))
    texte(c, fonction, 42, 48, 40, couleur=accent, ancre="gauche", espacement=1.5, alpha=clamp(k))
    c.restore()


def pluie(c, t, graine, n=260, couleur="#9FB3D9", alpha=0.35, vitesse=1900, angle=0.22, zone=(0, 0, L, H)):
    """Pluie déterministe : chaque goutte est une fonction du temps (rendu image par image reproductible)."""
    rng = np.random.default_rng(graine)
    xs = rng.uniform(zone[0] - 200, zone[2], n)
    ph = rng.uniform(0, 1, n)
    lg = rng.uniform(26, 60, n)
    v = rng.uniform(0.8, 1.2, n) * vitesse
    hz = zone[3] - zone[1] + 120
    r, g, b, _ = rgb(couleur)
    c.set_line_width(2.2)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        y = zone[1] - 60 + ((ph[i] * hz + v[i] * t) % hz)
        x = xs[i] + (y - zone[1]) * angle
        c.move_to(x, y)
        c.line_to(x + lg[i] * angle, y + lg[i])
        c.set_source_rgba(r, g, b, alpha * (0.5 + 0.5 * ph[i]))
        c.stroke()


# ================================================================== rendu en calques (profondeur de champ)
POLICE_ETIQ = "Kalam"   # capitales manuscrites penchées, comme les étiquettes de la vidéo analysée


class Calques:
    """Quatre calques par image : décor (flouté), personnages (nets), premier plan (flouté), habillage (net)."""

    def __init__(self):
        self.s_fond = cairo.ImageSurface(cairo.FORMAT_RGB24, L, H)
        self.s_perso = cairo.ImageSurface(cairo.FORMAT_ARGB32, L, H)
        self.s_premier = cairo.ImageSurface(cairo.FORMAT_ARGB32, L, H)
        self.s_hud = cairo.ImageSurface(cairo.FORMAT_ARGB32, L, H)
        self.fond, self.perso, self.premier, self.hud = (cairo.Context(s) for s in
                                                          (self.s_fond, self.s_perso, self.s_premier, self.s_hud))
        for c in (self.fond, self.perso, self.premier, self.hud):
            c.set_antialias(cairo.ANTIALIAS_BEST)

    def tous(self):
        return (self.fond, self.perso, self.premier)


def _lire(surface, alpha):
    surface.flush()
    buf = np.ndarray((H, L, 4), np.uint8, surface.get_data())
    rgb_ = buf[..., [2, 1, 0]].astype(np.float32) / 255.0   # BGRA -> RGB (prémultiplié)
    if not alpha:
        return rgb_, None
    return rgb_, buf[..., 3:4].astype(np.float32) / 255.0


def _flou(img, rayon):
    """Flou gaussien rapide (à mi-résolution) d'un tableau float RGB(A) ∈ [0, 1]."""
    if rayon <= 0.5:
        return img
    canaux = img.shape[2]
    out = np.empty_like(img)
    for k in range(0, canaux, 3):
        bloc = img[..., k:k + 3]
        n = bloc.shape[2]
        if n < 3:
            bloc = np.concatenate([bloc] + [bloc[..., :1]] * (3 - n), axis=2)
        im = Image.fromarray((np.clip(bloc, 0, 1) * 255).astype(np.uint8)).resize((L // 2, H // 2), Image.BILINEAR)
        im = im.filter(ImageFilter.GaussianBlur(rayon / 2)).resize((L, H), Image.BILINEAR)
        out[..., k:k + n] = (np.asarray(im, np.float32) / 255)[..., :n]
    return out


class PostCalques(Post):
    def composer(self, cal, indice, flou_fond=0.0, flou_premier=0.0, halo_supp=1.0, flou_perso=0.0):
        fond, _ = _lire(cal.s_fond, False)
        perso, a_p = _lire(cal.s_perso, True)
        prem, a_pr = _lire(cal.s_premier, True)
        hud, a_h = _lire(cal.s_hud, True)
        fond = _flou(fond, flou_fond)
        if flou_perso > 0.5:
            z = _flou(np.concatenate([perso, a_p, a_p, a_p], 2), flou_perso)
            perso, a_p = z[..., :3], z[..., 3:4]
        img = perso + fond * (1 - a_p)
        if a_pr.max() > 0:
            if flou_premier > 0.5:
                z = _flou(np.concatenate([prem, a_pr, a_pr, a_pr], 2), flou_premier)
                prem, a_pr = z[..., :3], z[..., 3:4]
            img = prem + img * (1 - a_pr)
        # halo lumineux (bloom) sur les zones claires
        lum = img.max(axis=2, keepdims=True)
        # les personnages ne « brillent » presque pas : seules les sources de lumière du décor font du halo
        brillant = np.clip((lum - self.seuil) / (1 - self.seuil), 0, 1) * img * (1 - 0.85 * a_p)
        petit = Image.fromarray((np.clip(brillant, 0, 1) * 255).astype(np.uint8)).resize((L // 4, H // 4),
                                                                                           Image.BILINEAR)
        f1 = np.asarray(petit.filter(ImageFilter.GaussianBlur(6)).resize((L, H), Image.BILINEAR), np.float32) / 255
        f2 = np.asarray(petit.filter(ImageFilter.GaussianBlur(22)).resize((L, H), Image.BILINEAR), np.float32) / 255
        img = img + self.force_halo * halo_supp * (0.6 * f1 + 0.9 * f2)
        img = img * self.vig
        if a_h.max() > 0:
            img = hud + img * (1 - a_h)
        rng = np.random.default_rng(indice)
        img = img + rng.normal(0, self.grain / 255, (H // 2, L // 2, 1)).repeat(2, 0).repeat(2, 1).astype(np.float32)
        return (np.clip(img, 0, 1) * 255).astype(np.uint8)


# ================================================================== habillage façon vidéo analysée
def cartouche_tape(c, t, t0, s, x, y, taille=40, accent="#7FB24A", fond=(0.07, 0.07, 0.09, 0.82),
                   vitesse=24.0, sous_titre=None, taille_st=30, couleur_st="#CFC6B0"):
    """Cartouche sombre à fin liseré clair et barre d'accent : la boîte s'ouvre d'un coup sec,
    puis le texte se tape lettre par lettre (≈ 24 lettres/s, comme dans la vidéo analysée)."""
    if t < t0:
        return
    k = claque(t, t0, 0.12, 1.6)
    w = largeur_texte(c, s, taille, POLICE_ETIQ, gras=True) + 46
    if sous_titre:
        w = max(w, largeur_texte(c, sous_titre, taille_st, POLICE_ETIQ) + 46)
    h = taille * 1.45 + (taille_st * 1.25 if sous_titre else 0)
    c.save()
    c.translate(x, y)
    ww = w * clamp(k, 0, 1.08)
    rrect(c, 0, 0, ww, h, 7, fond, contour=False)
    c.set_line_width(2)
    c.set_source_rgba(0.85, 0.83, 0.78, 0.55)
    rrect(c, 0, 0, ww, h, 7, None, contour=False)
    c.new_path()
    c.rectangle(1, 1, ww - 2, h - 2)
    c.set_line_width(1.6)
    c.stroke()
    c.rectangle(0, 0, 7, h)
    source(c, accent)
    c.fill()
    n = int((t - t0 - 0.12) * vitesse)
    if n > 0:
        texte(c, s[:n], 24, taille * 1.08, taille, police=POLICE_ETIQ, gras=True, couleur="#F5F1E6", ancre="gauche")
    if sous_titre:
        n2 = int((t - t0 - 0.12 - len(s) / vitesse) * vitesse)
        if n2 > 0:
            texte(c, sous_titre[:n2], 25, taille * 1.08 + taille_st * 1.2, taille_st, police=POLICE_ETIQ,
                  couleur=couleur_st, ancre="gauche")
    c.restore()


def oeil_clignant(t, temps_clins, duree=0.1):
    """Vrai si un clignement est en cours (2 à 3 images, comme dans la vidéo analysée)."""
    return any(tc <= t < tc + duree for tc in temps_clins)
