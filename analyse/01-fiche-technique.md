# 01 · Fiche technique

| Rubrique | Valeur |
|---|---|
| Vidéo analysée | `https://www.youtube.com/watch?v=_MG4v3foET8` |
| Titre affiché à l'écran | *How a Chinese Spy Got Inside Nvidia* (« Comment une espionne chinoise a infiltré NVIDIA ») |
| Genre | Documentaire d'enquête animé (« explainer narratif »), actualité économique et géopolitique |
| Sujet | La relation entre Jensen Huang (PDG de NVIDIA) et Alice Huang (dirigeante de MegaSpeed), présentée par la vidéo, d'après le *New York Times* et un mémo du gouvernement américain, comme une opération d'influence chinoise surveillée par le renseignement américain |
| Fichiers source | `paper-billions-partie1.mp4`, `partie2.mp4`, `partie3.mp4` (mis bout à bout sans coupure) |
| Durée totale | **19 min 48 s** (1 187,9 s), en trois parties de 6 min 36 s |
| Vidéo | H.264, 854 × 480 (16:9), 30 images/s, ≈ 470 kbit/s *(copie de travail basse définition ; l'original YouTube est vraisemblablement en 1080p ou plus)* |
| Audio | AAC mono 48 kHz ; sonie intégrée −14,2 LUFS ; plage de sonie 2,2 LU |
| Langue | Anglais (américain) |
| Technique d'animation (déduite) | 2D en pantins articulés (personnages « bonhomme-haricot »), décors 2D frontaux et décors en perspective de type 3D rendus en cartoon, compositing avec lumières volumétriques, bloom, profondeur de champ et vignettage |
| Nombre de plans (détection automatique) | ≈ 363, durée moyenne 3,3 s, médiane 2,5 s |
| Cartons noirs à texte | 60 (151 s, 12,7 % de la durée), dont 8 titres de chapitre et le titre de la vidéo |
| Personnages distincts | ≈ 40 (dont une dizaine récurrents) |
| Décors récurrents | ≈ 10 « plateaux » (voir `04-direction-artistique.md`) |
| Voix | 1 narrateur (≈ 80 % des segments) + des voix de personnages (≈ 20 %) |
| Débit de voix | 159 mots/min en moyenne (≈ 3 140 mots) |
| Structure | Accroche de 41 s + titre + 8 chapitres titrés + boucle finale |

## Méthode d'analyse

1. **Assemblage** des trois parties en un fichier unique (sans réencodage), vérification de la continuité.
2. **Planches-contact** : une image toutes les 2 s, minutée, soit 594 vignettes réparties sur 20 planches d'une minute (`planches/`).
3. **Images de référence** en pleine résolution sur 12 moments-clés (`images/`).
4. **Détection des changements de plan** (seuil de différence d'image 0,25), puis fusion des coupes à moins de 0,4 s d'écart (`donnees/liste-des-plans.csv`).
5. **Détection des cartons noirs** (`donnees/cartons-noirs.csv`).
6. **Mesures d'image** : palette par k-moyennes, luminance moyenne par minute.
7. **Transcription** horodatée au mot (Whisper), puis **relecture** en face des images, **correction des noms propres** et **traduction française** (`07-voix-off-et-dialogues-fr.md`).
8. **Mesures audio** : débit, silences, hauteur de voix (narrateur ou personnage), répartition spectrale du tapis musical, sonie EBU R128.
9. **Découpage technique** reconstruit séquence par séquence (`03-decoupage-technique.md`).

## Limites

- La copie est en 480p : les petits textes à l'écran ont été lus sur les vignettes et peuvent contenir de légères erreurs.
- La détection automatique de plans compte certaines transitions animées comme des coupes et en rate d'autres : les nombres de plans sont des ordres de grandeur.
- L'attribution des répliques aux personnages est déduite de l'image et de la hauteur de voix ; elle est marquée *(?)* quand elle est incertaine.
- Les faits rapportés par la vidéo (accusations d'espionnage, vie privée, chiffres) **n'ont pas été vérifiés** : l'analyse porte sur la fabrication de la vidéo, pas sur la véracité de son contenu.
