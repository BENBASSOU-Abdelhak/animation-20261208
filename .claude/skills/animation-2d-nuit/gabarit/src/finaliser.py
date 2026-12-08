"""Assemble l'image et le son, puis mesure le fichier obtenu.

  python3 src/finaliser.py [sortie.mp4]      par défaut : rendu/final.mp4

Contrôles imprimés : durée, nombre d'images, taille, sonie intégrée (LUFS) et crête vraie (dBTP).
Attendu : -14 LUFS (± 0,5), crête ≤ -1 dBTP, durée = montage.DUREE.
"""
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from montage import DUREE, IPS  # noqa: E402

ICI = Path(__file__).resolve().parent.parent
sortie = Path(sys.argv[1]) if len(sys.argv) > 1 else ICI / "rendu" / "final.mp4"
sortie.parent.mkdir(parents=True, exist_ok=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(ICI / "rendu" / "image_seule.mp4"),
                "-i", str(ICI / "audio" / "mix_final.wav"), "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-preset", "slow", "-crf", "21", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", "-shortest", str(sortie)], check=True)
sonde = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
                        "stream=nb_read_packets:format=duration", "-of", "csv=p=0", str(sortie)],
                       capture_output=True, text=True).stdout.split()
images, duree = int(sonde[0].strip(",")), float(sonde[1])
mesure = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(sortie), "-af", "ebur128=peak=true", "-f", "null", "-"],
                        capture_output=True, text=True).stderr
resume = mesure[mesure.rindex("Summary:"):]
lufs = float(re.search(r"I:\s+(-?[\d.]+) LUFS", resume).group(1))
crete = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", resume).group(1))
mo = sortie.stat().st_size / 1e6
print(f"{sortie}")
print(f"  durée   {duree:.2f} s (attendu {DUREE:.2f}) · {images} images (attendu {round(DUREE * IPS)})")
print(f"  taille  {mo:.1f} Mo" + ("   ⚠ au-dessus de 100 Mo : GitHub refusera le fichier" if mo > 95 else ""))
print(f"  sonie   {lufs:.1f} LUFS (attendu -14,0) · crête vraie {crete:.1f} dBTP (attendu ≤ -1,0)")
ok = abs(duree - DUREE) < 0.1 and abs(lufs + 14) <= 0.5 and crete <= -1.0
print("  verdict", "OK" if ok else "À REVOIR")
