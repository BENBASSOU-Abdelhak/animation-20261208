---
name: animation-2d-nuit
description: Fabrique de A à Z une vidéo d'animation 2D en français, long format (de 45 s à 20 min), dans le style « histoire vraie racontée la nuit » — personnages à tête ronde et corps capsule, contour d'encre fin, pénombre bleutée percée de lampes chaudes, cartouches tapés lettre par lettre, voix off de conteur, jazz-noir et bruitages synthétisés. Tout est généré en code (pycairo, numpy, ffmpeg) plus une voix de synthèse vérifiée par reconnaissance vocale. À utiliser dès que l'utilisateur donne un sujet et demande une animation, une vidéo animée, un épisode, un documentaire animé ou « une vidéo dans ce style », ou veut rallonger, corriger ou refaire une vidéo produite ainsi.
---

# Animation 2D « nuit éclairée » : du sujet à la vidéo

L'utilisateur donne **un sujet**. Tu livres un fichier mp4 (1920 × 1080, 30 i/s, son à −14 LUFS) : histoire
recherchée, script, voix off, images, musique, bruitages, mixage. Tout est en **français** : réponses, script,
voix, textes à l'écran, noms de fichiers et commentaires du code.

Ce skill contient :

| Chemin | Rôle |
|---|---|
| `gabarit/src/` | Le moteur, à copier tel quel dans chaque projet (ne pas le réécrire) |
| `exemple-lustig/` | Une vidéo complète de 45 s (« L'homme qui a vendu la tour Eiffel ») : **le modèle à imiter** pour les fichiers propres à un projet |
| `references/style.md` | La bible du style : personnages, lumière, décors, mouvement, textes — **à lire avant de dessiner** |
| `references/ecriture.md` | Structure long format, règles de script, découpage — **à lire avant d'écrire** |
| `references/son.md` | Voix de synthèse, prononciation, musique, bruitages, mixage — **à lire avant la voix** |
| `scripts/nouveau_projet.sh` | Crée le projet, installe les polices, vérifie les outils |

## Règles qui ne se discutent pas

1. **Originalité.** Le style est une grammaire (formes, lumière, rythme). Les personnages, les décors, le texte
   et la musique sont créés pour le sujet. Ne jamais reproduire les personnages ou les plans d'une vidéo existante.
2. **Exactitude.** Histoire vraie = faits vérifiés (dates, noms, chiffres, lieux). Chercher des sources avant
   d'écrire ; ce qui est incertain est dit comme tel (« selon… ») ou retiré. Une réplique inventée ne doit
   jamais ressembler à une citation réelle. Prudence particulière pour les personnes vivantes.
3. **La voix commande l'image.** On ne minute rien à la main : la voix est générée d'abord, puis chaque coupe,
   chaque texte, chaque geste et chaque bruitage est calé sur les mots réellement prononcés.
4. **Regarder avant de rendre.** Aucune image n'est supposée correcte : on rend des planches d'images-clés et on
   les regarde (outil de lecture d'images) à chaque plan écrit.
5. **Les crédits de voix sont ceux de l'utilisateur.** Annoncer le coût avant de générer, ne jamais relancer une
   génération « pour réessayer », ne refaire qu'une réplique fautive à la fois.
6. **Dire ce qui a été vérifié, et comment.** Tu ne peux ni écouter ni regarder la vidéo en continu : tu contrôles
   par images-clés, par mesures (durée, LUFS, crête) et par reconnaissance vocale. Le dire tel quel dans le
   compte rendu, sans prétendre davantage.

## Déroulement

Pour une vidéo de plus de 2 minutes, **livrer d'abord l'accroche (20 à 45 s) complète et finie**, la montrer,
puis continuer chapitre par chapitre. Chaque chapitre repasse par les étapes 3 à 8 ; les chapitres déjà validés
ne sont pas re-rendus.

### 1. Préparer le projet

```bash
bash .claude/skills/animation-2d-nuit/scripts/nouveau_projet.sh <nom-du-projet>
```

Crée `production/<nom-du-projet>/` avec `src/` (le moteur), `polices/`, `audio/prises/`, `rendu/`. Toutes les
commandes suivantes se lancent depuis ce dossier. Installer ce que le script signale absent.

### 2. Chercher, puis écrire (`script.md`)

Lire `references/ecriture.md`. Résultat attendu dans `script.md` : le résumé sourcé, la table des plans
(image · voix · texte à l'écran), la fiche des personnages (silhouette, attribut, couleur-signature) et la
palette des trois couleurs-sens. Repères : **≈ 2,7 mots par seconde** pauses comprises (162 mots/min) ; une phrase
= une idée visuelle = un plan de **2 à 6 s** ; un carton noir toutes les 20 s au plus.

### 3. La voix (`voix.json`, `prononciation.json`)

Lire `references/son.md`. En bref :

1. Écrire `voix.json` (parties d'environ 20 à 25 s, répliques avec leur pause) et `prononciation.json`
   (chaque nom propre, date, nombre, mot étranger).
2. `python3 src/voix_off.py --devis` → annoncer à l'utilisateur le nombre de caractères et le coût estimé.
3. `python3 src/voix_off.py --texte` → une ligne par partie = un appel de synthèse ; enregistrer les prises
   dans `audio/prises/<prefixe>_<n>.mp3`.
4. `python3 src/voix_off.py` puis `python3 src/verifier_voix.py` → choisit la meilleure prise, assemble
   `audio/voix_off.wav`, écrit les mots horodatés. Verdict attendu : **OK** (taux d'erreur ≤ 5 %, tous les noms
   réentendus). Sinon, refaire la seule réplique fautive avec une autre graphie (`<id>_reprise_<n>.mp3`).

### 4. La ligne de temps (`src/montage.py`)

Modèle : `exemple-lustig/src/montage.py`. On y déclare `DUREE`, `PLANS = [(nom, début, fin), …]` et
`EV = {événement: instant}`, uniquement à partir de `R["v3"]["debut"]` (répliques) et de `mot("signe")`
(mots). Règles de calage :

- une coupe tombe **0,10 à 0,25 s avant** la réplique qu'elle illustre (`q()` arrondit à l'image) ;
- un texte ou un objet apparaît **0,05 à 0,10 s avant** le mot qui le nomme ;
- un impact (tampon, chute) tombe **sur** le mot ou juste après (+0,10 s) ;
- `DUREE` = fin de la voix + 1 à 1,5 s (accord final, fondu au noir).

`python3 src/montage.py` imprime la table : la relire à chaque changement de voix.

### 5. Dessiner les plans (`src/plans.py`)

Lire `references/style.md`, puis écrire une fonction par plan : `def p3_xxx(t) -> Scene`, enregistrée dans
`FONCTIONS = {"P3_xxx": p3_xxx}` sous le nom utilisé dans `PLANS`. Modèle : `exemple-lustig/src/plans.py`
et `plans_suite.py` (un fichier par chapitre en long format, chacun ajouté à `FONCTIONS`).

Ordre de travail : d'abord les **personnages récurrents** (une fonction par personnage qui fixe ses attributs),
puis les **décors-plateaux** réutilisés (une fonction par décor, paramétrée), puis les plans un par un.
Après **chaque** plan :

```bash
python3 src/apercu.py /chemin/planche.jpg P3_xxx
```

et regarder la planche. Liste des défauts à traquer : `references/style.md`, section « Pièges ».

### 6. Rendre l'image

```bash
python3 src/rendre.py             # tous les plans, puis assemblage → rendu/image_seule.mp4
python3 src/rendre.py P3_xxx P4_yyy   # seulement ces plans (les autres sont repris tels quels)
```

Compter ≈ 0,5 s de calcul par image sur 4 cœurs (45 s de vidéo ≈ 3 min ; 10 min ≈ 40 min) : lancer en
arrière-plan et ne re-rendre que les plans modifiés.

### 7. Le son (`src/bande_son.py`)

Modèle : `exemple-lustig/src/bande_son.py`. Écrire `musique()` (grille, tempo, instruments de `son.py`, retraits
et reprises calés sur les plans) et `effets()` (un bruitage par événement de `EV`), puis :

```bash
python3 src/bande_son.py          # → audio/mix_final.wav (musique baissée sous la voix, −14 LUFS)
```

### 8. Assembler et contrôler

```bash
python3 src/finaliser.py ../../out/<nom-du-projet>.mp4   # durée, images, taille, LUFS, crête → verdict
python3 src/verifier_mix.py ../../out/<nom-du-projet>.mp4 # Whisper réécoute le mp4 final : la voix passe-t-elle ?
python3 src/apercu.py /chemin/planche_finale.jpg          # une image par plan : dernier coup d'œil
```

Attendu : durée exacte, −14 LUFS ± 0,5, crête ≤ −1 dBTP, taux d'erreur de la voix ≤ 5 % **dans le mp4 final**.

### 9. Livrer

- La vidéo dans `out/<nom-du-projet>.mp4` (≈ 1 Mo par seconde ; au-delà de 95 Mo, monter `-crf` à 23–24 dans
  `finaliser.py` ou livrer par chapitres : GitHub refuse les fichiers de plus de 100 Mo).
- Un `README.md` dans le projet : sujet et sources, commandes pour tout refaire, voix utilisée, résultats des
  contrôles.
- Envoyer le fichier à l'utilisateur, et dire en quelques lignes ce qui a été fait, ce qui a été vérifié et
  comment, et les défauts connus. Commit et push seulement si l'utilisateur le demande ou l'a déjà demandé pour
  ce projet.

## Reprendre une vidéo existante

| Demande | Ce qu'on refait |
|---|---|
| Changer une phrase | La réplique seule (`<id>_reprise_<n>.mp3`), puis étapes 3.4 → 8 ; les plans dont les instants bougent |
| Rallonger | Ajouter une partie à `voix.json` (les prises existantes sont réutilisées), de nouveaux plans, augmenter `DUREE` |
| Corriger un plan | Le plan, sa planche, `rendre.py <plan>`, `finaliser.py` |
| Changer la musique | `bande_son.py`, `finaliser.py`, `verifier_mix.py` |
| « Le style ne va pas » | Ne pas retoucher des valeurs au hasard : relire `references/style.md`, comparer une planche aux principes un par un, reconstruire ce qui s'en écarte |
