"""Rend chaque plan image par image (30 i/s) en mp4 séparé, puis les assemble.

  python3 src/rendre.py            rend tous les plans (4 processus en parallèle) puis assemble
  python3 src/rendre.py P3_balance ne rend que ce plan

Sorties : rendu/plans/<plan>.mp4 (image seule), rendu/image_seule.mp4 (assemblage).
"""
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from montage import IPS, PLANS, LARGEUR, HAUTEUR  # noqa: E402

ICI = Path(__file__).resolve().parent.parent
DOSSIER = ICI / "rendu" / "plans"


def rendre_plan(plan):
    from dessin import Calques, PostCalques
    from plans import FONCTIONS
    nom, debut, fin = plan
    i0, i1 = round(debut * IPS), round(fin * IPS)
    DOSSIER.mkdir(parents=True, exist_ok=True)
    sortie = DOSSIER / f"{nom}.mp4"
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{LARGEUR}x{HAUTEUR}",
         "-r", str(IPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
         "-r", str(IPS), str(sortie)], stdin=subprocess.PIPE)
    post = PostCalques()
    t0 = time.time()
    for i in range(i0, i1):
        ff.stdin.write(image(FONCTIONS[nom], i, post).tobytes())
    ff.stdin.close()
    ff.wait()
    return nom, i1 - i0, time.time() - t0


def image(fonction, i, post):
    """Rend l'image n° i : la fonction du plan dessine ses quatre calques, puis composition et post-traitement."""
    from dessin import Calques
    cal = Calques()
    r = fonction(cal, i / IPS)
    return post.composer(cal, i, flou_fond=r.get("flou_fond", 0), flou_premier=r.get("flou_premier", 0),
                         flou_perso=r.get("flou_perso", 0), halo_supp=r.get("halo", 1.0))


def assembler():
    liste = ICI / "rendu" / "plans.txt"
    liste.write_text("".join(f"file 'plans/{nom}.mp4'\n" for nom, _, _ in PLANS))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(liste),
                    "-c", "copy", str(ICI / "rendu" / "image_seule.mp4")], check=True)


if __name__ == "__main__":
    choix = [p for p in PLANS if len(sys.argv) < 2 or p[0] in sys.argv[1:]]
    # les plans les plus longs d'abord, pour bien répartir la charge
    choix.sort(key=lambda p: p[1] - p[2])
    with Pool(4) as pool:
        for nom, n, d in pool.imap_unordered(rendre_plan, choix):
            print(f"{nom:18s} {n:4d} images en {d:5.1f} s")
    assembler()
    print("Assemblé : rendu/image_seule.mp4")
