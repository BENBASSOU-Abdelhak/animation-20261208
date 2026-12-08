# Bible du style « nuit éclairée »

Le style tient en une phrase : **des dessins à plat, très simples, au contour d'encre fin, plongés dans une
pénombre bleutée que percent des lampes chaudes**. Tout le reste en découle. Les fichiers `gabarit/src/dessin.py`
et `gabarit/src/studio.py` l'implémentent ; `exemple-lustig/src/plans.py` et `plans_suite.py` montrent treize
plans finis.

Ce style a été validé après deux versions refusées. Les deux échecs venaient de la même erreur : ajuster des
réglages (un peu plus de lumière, un trait un peu plus épais) au lieu de respecter les principes ci-dessous. Si
une image ne « fait » pas le style, chercher **quel principe elle viole**, pas quel curseur pousser.

## 1. Les sept principes

1. **À plat.** Aplats de couleur, aucun dégradé sur les objets, aucune texture. Le volume vient uniquement de la
   lumière posée par-dessus.
2. **Contour d'encre fin et constant.** `ENCRE = #140F1C`, épaisseur `EP = 4,5 px` en 1080p, bouts ronds. Les
   détails secondaires descendent à 2–3 px ; rien n'est plus épais que `EP`.
3. **La lumière est une couche, pas une couleur.** On dessine le décor en pleine couleur (`sc.art`), puis on
   **multiplie** par une carte de lumière (`sc.lum`) qui part d'une pénombre bleutée : ce qui n'est pas sous une
   lampe tombe dans le bleu nuit, personnages compris.
4. **Chaque lumière a une source visible** dans l'image : suspension, lampe de bureau, réverbère, fenêtre,
   enseigne, écran. La source brille (`sc.emi`), projette un cône ou une flaque (`sc.lum`).
5. **Personnages-gabarits minuscules de visage.** Grosse tête ronde, corps capsule, jambes en deux traits, pas de
   bras au repos, yeux en deux petits ovales. On les reconnaît à un chapeau, une moustache, une couleur.
6. **Tout claque.** Rien ne glisse mollement : une pose remplace l'autre d'un coup, les objets tombent en
   0,15–0,2 s avec dépassement puis rebond amorti. Seule la caméra est lente et continue.
7. **Le décor parle.** Chaque plan contient du texte **dans** l'image (plaque, pancarte, calendrier, dossier,
   enseigne, étiquette), en capitales manuscrites. L'habillage (cartouches, titre) vient par-dessus, non éclairé.

## 2. La scène et ses quatre couches

```python
sc = Scene(ambiance=(0.31, 0.34, 0.46))   # pénombre : la couleur de ce qui n'est pas éclairé
c = sc.art                                 # contexte cairo du dessin
```

| Couche | Contenu | Composition |
|---|---|---|
| `sc.art` | Décor, objets, personnages, en pleine couleur | base |
| `sc.lum` | Carte de lumière : `ambiance` + formes additionnées | floutée (`flou`), **multipliée** × 1,22 |
| `sc.emi` | Ce qui brille : ampoules, enseignes, chiffres lumineux | floutée (22 px et 5 px), fusion « écran » × `halo` |
| `sc.hud` | Cartouches, titre, feuilles tenues au premier plan | posée après la lumière, jamais assombrie |

Puis vignettage (`vignette`), fondu au noir (`sc.noir` de 0 à 1) et grain léger. `sc.composer(i)` rend l'image.

### Outils de lumière

| Appel | Usage |
|---|---|
| `sc.cone(x, y, demi_haut, demi_bas, ybas, couleur, force, fuite)` | Faisceau d'une lampe : part de l'abat-jour, s'élargit jusqu'au sol ou à la table |
| `sc.flaque(x, y, rx, ry, couleur, force)` | Tache de lumière au sol ou sur une table, sous un cône |
| `sc.lueur(x, y, r, couleur, force)` | Lumière ronde et douce : autour d'un objet qu'il faut lire (pancarte, panneau, visage) |
| `sc.lueur(…, couche="emi")` | Halo d'une source : ampoule, enseigne, lune, vitre éclairée |
| `sc.plein_jour(force)` | Annule la pénombre (rare : souvenir heureux, écran blanc) |
| `sc.camera(zoom, cx, cy)` | Cadre les trois couches ensemble — **à appeler avant de dessiner** |

Couleur de lampe par défaut : `CHAUD = (1.0, 0.86, 0.62)`. Une source froide (lune, écran) : `(0.6, 0.65, 1.0)`.

### Réglages éprouvés

| Situation | `ambiance` | Autres | Lumières |
|---|---|---|---|
| Intérieur de nuit (salon, bureau) | `(0.31, 0.34, 0.46)` | — | 2 ou 3 suspensions : `cone` force 0,7–0,8 + `flaque` 0,35–0,45 ; lampe de bureau |
| Rue de nuit | `(0.30, 0.35, 0.56)` | `flou=11` | 1 réverbère (cône large), vitrines, enseigne en `emi`, lueur froide sur le monument |
| Grand extérieur, ville | `(0.40, 0.46, 0.68)` | `flou=12` | Fenêtres et monument en `emi`, pluie |
| Écran-graphique (schéma, chiffres) | `(0.50, 0.54, 0.70)` | `flou=14, vignette=0.7` | Lueur large derrière le sujet ; chiffres en `emi` |
| Insert vu de dessus (table, papiers) | `(0.36, 0.40, 0.54)` | `flou=30, vignette=0.7` | Une grande `flaque` chaude sur le sujet — le flou 30 évite un bord dur |
| Carton noir | `(1, 1, 1)` | `vignette=0.35, halo=0.6` | Aucune ; le texte est dessiné aussi dans `emi` (gris) pour un léger halo |

Repères : ≈ 40 % de l'image doit rester sombre ; le sujet du plan est toujours dans une lumière ; on doit pouvoir
lire chaque texte du décor (ajouter une `lueur` dessus si besoin).

## 3. Les personnages

```python
xh, yh, R = perso(c, x, y, s, corps="#5B3A6B", chapeau="haut", moustache="fine", …)
```

`(x, y)` est le point au sol entre les pieds ; `s = 1` donne 256 px de haut. Proportions fixes : tête de rayon
52·s (≈ 40 % de la hauteur), corps capsule 86 × 122·s, jambes 52·s. Renvoie le centre et le rayon de la tête
(utile pour poser une bulle, une goutte, un objet).

| Paramètre | Valeurs |
|---|---|
| `corps`, `col`, `cravate`, `peau` | Couleurs ; `col=None` et `cravate=None` pour un ouvrier |
| `detail` | `"bretelles"`, `"gilet"` (boutons et chaîne de montre), `"pochette"`, `"tablier"` |
| `cheveux`, `couleur_cheveux` | `"casque"`, `"raie"`, `"couronne"` (chauve à tempes) |
| `chapeau`, `couleur_chapeau`, `ruban` | `"haut"`, `"melon"`, `"casquette"` ; `chapeau_dy`, `chapeau_rot` pour le soulever |
| `moustache`, `monocle` | `"fine"`, `"grosse"` ; `True` |
| `face` | `1` regarde à droite, `-1` à gauche (le visage est décalé de ce côté) |
| `regard` | `(dx, dy)` entre −1 et 1 |
| `paupieres` | 0 à 1 : 0,3 = œil mi-clos (malin, las) |
| `sourcils` | `"neutre"`, `"fronce"`, `"haut"` (surprise), `"inquiet"`, `"malin"` (un seul levé) |
| `bouche` | `"sourire"`, `"rictus"`, `"neutre"`, `"ouverte"` (parle), `"o"` (stupeur) |
| `cligne`, `clin` | Yeux fermés ; clin d'un seul œil |
| `bras_g`, `bras_d` | `None` (au repos : **pas de bras**) ou `(dx, dy)` de la main depuis l'épaule |
| `marche` | Phase en radians (`t * 13`) ; ajouter `saut=abs(sin(t*13))*7` et `penche` |
| `assis` | Sans jambes : derrière une table, un bureau, un guichet |
| `dos` | Vu de dos (premier plan, foule) |
| `ombre` | `"g"` ou `"d"` : la moitié du visage dans l'ombre — donne tout de suite l'allure « film noir » |
| `saut`, `penche`, `sueur` | Sursaut (px), inclinaison de la tête, goutte de sueur |

### Créer un personnage récurrent

Une fonction par personnage, qui fixe ses attributs et laisse le jeu libre :

```python
def lustig(c, x, y, s, **p):
    base = dict(corps=PRUNE, cravate=OR, detail="pochette", chapeau="haut", moustache="fine", monocle=True,
                paupieres=0.32, sourcils="malin", bouche="rictus")
    base.update(p)
    return perso(c, x, y, s, **base)
```

- **Un personnage = une couleur-signature + un ou deux attributs.** Deux personnages d'une même scène ne partagent
  ni couleur ni chapeau.
- Tailles usuelles : `s` = 1,7 pour le héros debout au premier plan ; 1,2–1,3 pour des personnages assis derrière
  une table ; 0,6–0,9 pour des silhouettes lointaines. Portrait serré : zoomer la caméra, pas le personnage.
- Un attribut manquant (lunettes, barbe, coiffe, uniforme) s'ajoute **dans `studio.py`** comme nouvelle valeur
  d'un paramètre existant, dessiné avec les mêmes primitives et le même trait — jamais en changeant les
  proportions de base.
- Animaux, véhicules, monuments : même grammaire (formes géométriques pleines, contour `EP`, deux ou trois
  détails). Voir `tour()` dans `studio.py` pour un monument.

### Faire jouer un personnage

| Intention | Recette |
|---|---|
| Il parle | `bouche="ouverte" if parle(t, a, b) else "rictus"` (bat toutes les 0,13 s) |
| Il vit | `cligne=oeil_clignant(t, [3.9, 5.7])` : 1 clignement toutes les 2–4 s, à des instants différents pour chacun |
| Il réagit | À l'instant `t0` : sourcils `"haut"`, bouche `"o"`, `saut=max(0, ressort(t, t0, 3.2, 6)) * 16`, `sueur=True` |
| Il désigne | `bras_d=(118, -96)` à partir de `t0`, avec un petit `saut` au même instant |
| Il salue | `chapeau_dy`, `chapeau_rot` et `bras_g` pilotés par `claque(t, t0, 0.2)` |
| Il marche | `x` avance linéairement, `marche=t*13`, `saut`, `penche=-0.25` ; arrêt net puis pose |
| Complice | `clin=True` + `bouche="sourire"` + un « ding » dans la bande son |

Les changements de pose sont **instantanés** (`t >= t0`), accompagnés d'un `ressort`. Jamais d'interpolation
lente entre deux expressions.

## 4. Décors et familles de plans

Tout décor commence par un fond qui déborde (`c.rectangle(-300, -300, L + 600, H + 600)`) : la caméra zoome et
se déplace, il ne doit jamais apparaître de bord.

| Famille | Composition | Exemple |
|---|---|---|
| **Plateau frontal** | Mur (panneaux, moulures), plinthe, sol à lattes ; meubles de face ; 8 à 12 accessoires dont 3 ou 4 portent du texte ; 2 ou 3 lampes | `salon()` |
| **Extérieur nuit** | Ciel bleu nuit, étoiles ou pluie, silhouettes de toits, un monument ; façade ou réverbère au premier plan | `p1_paris_nuit`, `p6_rue_titre` |
| **Insert vu de dessus** | Table en bois veiné (`table_dessus`), un document ou des objets, des mains qui entrent dans le cadre | `p4b_signature`, `p7_journal`, `p9a_pot_de_vin` |
| **Écran-graphique** | Fond sombre quadrillé, l'idée en objets (balance, flèches, piles), gros chiffres manuscrits lumineux | `p3_balance` |
| **Portrait** | Le plateau, caméra zoomée à 1,6–1,75 sur un personnage, bandeau nominatif | `p4a_poisson` |
| **Carton noir** | Fond `#08080A`, phrase en Caveat gras blanc cassé tapée mot à mot sur la voix, un mot souligné de rouge | `p5_carton` |

Accessoires fournis par `studio.py` : `lampe_banquier`, `suspension`, `horloge`, `calendrier`, `fenetre_nuit`,
`telephone`, `carafe`, `verre`, `fumee`, `tour`, plus `boite` et `ecrit` pour tout le reste (plaques, dossiers,
pancartes, étiquettes). Écrire les nouveaux accessoires sur le même modèle : 5 à 15 lignes, formes pleines,
contour.

Un **décor-plateau** est une fonction paramétrée (`salon(sc, t, mois="JUIN", bis=True)`), réutilisée dans
plusieurs plans avec un cadrage et un détail différents : c'est ce qui rend le long format faisable.

## 5. Mouvement

| Outil (`dessin.py`) | Effet |
|---|---|
| `claque(t, t0, duree=0.16, depassement=2.4)` | 0 → 1 d'un coup sec avec dépassement : apparitions, chutes, tampons |
| `ressort(t, t0, freq, amort)` | Oscillation amortie après un choc : rebond d'un objet, sursaut, secousse de caméra |
| `ease_in_out`, `ease_in`, `clamp` | Seulement pour la caméra et les tracés (soulignement, signature) |
| `poussee(sc, nom, t, z0, z1, cx, cy, cx1, cy1)` | Poussée de caméra lente et continue sur tout le plan : zoom +5 à +8 % |
| `oeil_clignant`, `parle` | Vie des personnages |
| `pluie`, `fumee` | Ambiances déterministes (fonction du temps) |

Règles : **chaque plan a une poussée de caméra** (sauf cartons) ; **chaque plan a au moins un événement**
calé sur un mot ; un objet lourd qui tombe secoue la caméra (`ressort` sur `cy`) ; deux événements ne tombent
jamais sur la même image. Tout doit être une **fonction pure de `t`** (pas d'état, graines fixes pour l'aléa) :
c'est ce qui permet de rendre une image isolée et de paralléliser.

## 6. Textes

| Élément | Police | Outil | Détail |
|---|---|---|---|
| Lieu, date, bandeau nominatif | Kalam gras, capitales | `cartouche_tape(sc.hud, t, t0, "TEXTE", x, y, taille, accent=…, sous_titre=…)` | Boîte sombre à liseré, barre d'accent à la couleur du personnage ; s'ouvre d'un coup puis se tape à 24 lettres/s ; en bas à gauche (x = 80, y ≈ 880–900) |
| Texte dans le décor | Kalam gras, capitales | `ecrit(c, "TEXTE", x, y, taille, couleur, angle=…)` | Sur `sc.art` : il est éclairé comme le décor |
| Chiffre-clé | Kalam gras, très grand | `ecrit` sur `art` **et** sur `sc.emi` | Couleur-valeur (or), compteur qui défile puis se fige |
| Carton noir | Caveat gras | `texte(…, police="Caveat", gras=True)` | Un mot par instant de `EV["carton_mots"]`, fondu de 0,1 s |
| Titre | Kalam gras | Sur `sc.hud`, boîte sombre, 2e ligne en jaune tapée | Arrive avec `claque` sur le dernier mot de l'accroche |
| Document tenu au premier plan | Kalam | Dessiné sur `sc.hud` | Lisible, non assombri ; tampon rouge qui claque |

Tout texte à l'écran est en français, accents compris sur les capitales (« HÔTEL », « À VENDRE »). Kalam et
Caveat n'ont pas tous les symboles : pas de flèche « → » (utiliser « — » ou dessiner la flèche), vérifier à
l'aperçu tout caractère inhabituel.

## 7. Anatomie d'un plan

```python
def p2_salon(t):
    sc = Scene(ambiance=(0.31, 0.34, 0.46))                      # 1. pénombre
    poussee(sc, "P2_salon", t, 1.0, 1.08, 960, 545, 940, 530)    # 2. caméra (avant tout dessin)
    salon(sc, t)                                                 # 3. décor-plateau, ses lampes, ses figurants
    pointe = t >= EV["heros_pointe"]                             # 4. événements calés sur la voix
    heros(sc.art, 400, 930, 1.72, face=1, ombre="g",             # 5. personnage principal, devant
          bras_d=(118, -96) if pointe else None,
          saut=max(0.0, ressort(t, EV["heros_pointe"], 3.5, 7)) * 14,
          bouche="ouverte" if parle(t, R["v2"]["debut"], R["v2"]["fin"]) else "rictus",
          cligne=oeil_clignant(t, [3.9, 5.7]))
    cartouche_tape(sc.hud, t, EV["etiquette"], "HÔTEL DE CRILLON", 80, 900, 50, accent=OR,
                   sous_titre="PLACE DE LA CONCORDE", taille_st=34)   # 6. habillage
    return sc
```

Ordre de dessin : fond → mur et ses objets → personnages du fond → meubles du premier plan (ils cachent les
jambes des personnages assis) → lampes et leurs cônes → personnage principal → habillage.

Dernier plan : `sc.noir = clamp((t - EV["fin"] - 0.3) / 0.6)` pour le fondu au noir.

## 8. Pièges (tous rencontrés)

À vérifier sur **chaque** planche d'aperçu :

- **Collisions** : une pancarte qui passe devant une suspension, un compteur sur une lampe, un tampon sur un
  titre, un cartouche qui recouvre un visage ou un texte du décor. Déplacer l'un des deux.
- **Sujet dans le noir** : un panneau, un visage ou un document illisible → lui donner une `lueur` ou le placer
  sous un cône.
- **Lumière à bord dur** : une flaque nette en vue de dessus → `flou=30`.
- **Bras « saucisse »** : un bras trop long ou trop épais casse le gabarit. Garder `(dx, dy)` sous ≈ 220·s et
  l'épaisseur par défaut ; pour atteindre un objet, rapprocher l'objet.
- **Cadrage des portraits** : têtes coupées ou collées au bord après zoom → vérifier `cx, cy` de la caméra au
  début **et** à la fin de la poussée.
- **Glyphes absents** : carré vide à la place d'un symbole → changer de caractère.
- **Texte qui déborde** de sa plaque : mesurer avec `largeur_texte` ou réduire la taille.
- **Coupe en retard** : la voix nomme une chose que l'image montre trop tard → avancer la coupe ou l'événement.
- **Plan vide** : moins de 6 accessoires dans un plateau frontal, ou aucun texte dans le décor.
- **Remplacement global dans le code** : relire les lignes touchées (une substitution automatique a déjà cassé
  une initialisation).
- **Dégradés, ombres portées, contours épais, textures** : aucun. Si l'image paraît plate, c'est la lumière
  qu'il faut travailler, pas le dessin.
