"""Décors et accessoires réutilisables (ciel, toits, boiseries, lustre, pancarte, balance, pavés, réverbère)."""
import math

import numpy as np

from dessin import (ENCRE, H, L, courbe, degrade_lin, degrade_rad, degrade_v, ellipse, halo, melange, poly,
                    remplir_tracer, rgb,
                    rrect, texte, trait)

OR = "#E3B341"
ROUGE = "#D8322F"


def lerp(a, b, k):
    return a + (b - a) * k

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
    texte(c, txt, 0, 112, 50, police="Kalam", gras=True, couleur=ROUGE)
    c.restore()


def plateau(c, x, y, r=170):
    """Plateau de balance suspendu par trois chaînes (point d'attache en x, y ; plateau 300 px plus bas)."""
    for dx in (-r * 0.85, 0, r * 0.85):
        trait(c, [(x, y), (x + dx, y + 300)], "#B89A5A", 4)
    c.move_to(x - r, y + 300)
    c.curve_to(x - r * 0.7, y + 350, x + r * 0.7, y + 350, x + r, y + 300)
    c.close_path()
    remplir_tracer(c, degrade_lin(x - r, 0, x + r, 0, [(0, "#8A6A2A"), (0.5, "#E8C770"), (1, "#8A6A2A")]))
    ellipse(c, x, y, 9, 9, OR, ep=4)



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


