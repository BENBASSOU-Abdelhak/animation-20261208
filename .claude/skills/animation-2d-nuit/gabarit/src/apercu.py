"""Planche d'images-clés : le seul moyen de VOIR ce qu'on a dessiné avant de rendre toute la vidéo.

  python3 src/apercu.py sortie.jpg 3.2 5.0 12.4     images aux instants donnés (secondes)
  python3 src/apercu.py sortie.jpg P3_balance       4 images réparties dans ce plan
  python3 src/apercu.py sortie.jpg                  1 image par plan (aux deux tiers du plan)

Regarder ensuite la planche avec l'outil de lecture d'images, et corriger avant de rendre.
"""
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from montage import IPS, PLANS  # noqa: E402
from rendre import image  # noqa: E402

sortie, args = sys.argv[1], sys.argv[2:]
noms = {n: (a, b) for n, a, b in PLANS}
ts = []
for x in args:
    if x in noms:
        a, b = noms[x]
        ts += [a + (b - a) * u for u in (0.08, 0.38, 0.68, 0.96)]
    else:
        ts.append(float(x))
if not args:
    ts = [a + (b - a) * 0.66 for _, a, b in PLANS]
ims = []
for t in ts:
    nom = next(n for n, a, b in PLANS if a <= t < b)
    ims.append(Image.fromarray(image(nom, round(t * IPS))).resize((960, 540), Image.LANCZOS))
    print(f"{t:7.2f} s  {nom}")
cols = 1 if len(ims) == 1 else (2 if len(ims) <= 8 else 3)
rangs = (len(ims) + cols - 1) // cols
planche = Image.new("RGB", (960 * cols, 540 * rangs))
for k, im in enumerate(ims):
    planche.paste(im, (960 * (k % cols), 540 * (k // cols)))
planche.save(sortie, quality=88)
