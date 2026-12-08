#!/usr/bin/env bash
# Prépare un nouveau projet d'animation : copie le moteur, installe les polices, vérifie les outils.
#   bash .claude/skills/animation-2d-nuit/scripts/nouveau_projet.sh <nom-du-projet> [dossier-parent]
# Crée <dossier-parent>/<nom-du-projet>/ (par défaut : production/<nom-du-projet>/).
set -euo pipefail
SKILL="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
NOM="${1:?nom du projet attendu (ex. : affaire-du-collier)}"
CIBLE="${2:-production}/$NOM"
if [ -e "$CIBLE/src/studio.py" ]; then echo "Le projet $CIBLE existe déjà : rien n'est écrasé."; else
  mkdir -p "$CIBLE/src" "$CIBLE/audio/prises" "$CIBLE/rendu"
  cp "$SKILL"/gabarit/src/*.py "$CIBLE/src/"
  cp -r "$SKILL/gabarit/polices" "$CIBLE/"
  cp "$SKILL/gabarit/.gitignore" "$CIBLE/.gitignore"
  echo "Projet créé : $CIBLE"
fi
# polices (libres, licence OFL) : installées pour l'utilisateur courant
mkdir -p ~/.local/share/fonts && cp "$SKILL"/gabarit/polices/*.ttf ~/.local/share/fonts/ && fc-cache -f >/dev/null 2>&1 || true
for p in Bangers Caveat Kalam; do fc-list : family | grep -i "$p" >/dev/null && echo "police $p : ok" || echo "police $p : ABSENTE"; done
# outils
command -v ffmpeg >/dev/null && echo "ffmpeg : ok" || echo "ffmpeg : ABSENT (apt-get install -y ffmpeg)"
python3 - <<'PY'
import importlib
manque = []
for module, paquet in (("cairo", "pycairo"), ("numpy", "numpy"), ("PIL", "pillow"), ("scipy", "scipy"), ("faster_whisper", "faster-whisper")):
    try:
        importlib.import_module(module)
        print(f"{paquet} : ok")
    except ImportError:
        manque.append(paquet)
        print(f"{paquet} : ABSENT")
if manque:
    print("À installer : pip install " + " ".join(manque))
    print("(si pycairo ne compile pas : apt-get install -y libcairo2-dev pkg-config python3-dev)")
PY
echo "À écrire dans $CIBLE : script.md, voix.json, prononciation.json, src/montage.py, src/plans.py, src/bande_son.py"
echo "Modèle complet : $SKILL/exemple-lustig/"
