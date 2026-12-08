# Exemple : « L'homme qui a vendu la tour Eiffel » (45 s)

Les fichiers propres à un projet, tels qu'ils ont servi pour une vidéo livrée et validée. À lire comme modèle,
pas à recopier : les personnages, les décors et le texte d'un nouveau sujet sont à créer.

| Fichier | Ce qu'il montre |
|---|---|
| `script.md` | Résumé, table des plans, textes à l'écran, fiche des personnages |
| `voix.json` | 13 répliques en 2 parties (accroche, suite), avec leurs pauses |
| `prononciation.json` | Graphies de synthèse, notes, homophones |
| `src/montage.py` | Coupes et événements calés sur les répliques et les mots |
| `src/plans.py` | Personnages récurrents, décor-plateau `salon()`, 7 plans dont carton noir et titre |
| `src/plans_suite.py` | Vues de dessus, bureau, gare, retour au décor d'ouverture avec un détail changé |
| `src/bande_son.py` | Grille jazz-noir, reprises de la mélodie, bruitage de chaque événement |

Pour le faire tourner : créer un projet avec `scripts/nouveau_projet.sh`, y copier ces fichiers, y placer les
prises de voix (`audio/prises/*.mp3`, conservées dans `production/lustig/audio/prises/` du dépôt d'origine),
puis suivre les étapes 3.4 à 8 de `SKILL.md`.
