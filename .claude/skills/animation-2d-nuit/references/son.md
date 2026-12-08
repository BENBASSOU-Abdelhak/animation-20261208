# Le son : voix, prononciation, musique, bruitages, mixage

## 1. La voix off

### Ce qui a été retenu (et pourquoi)

- **Synthèse neuronale ElevenLabs**, modèle `eleven_v4`, voix française de conteur grave et posée
  (« Yann - Warm & Deep Storyteller »). Les voix de synthèse embarquées (hors ligne) ont été essayées et
  refusées par l'utilisateur : ne pas y revenir sans le lui dire.
- L'identifiant de voix (`voice_id`) se prend **uniquement** dans la liste renvoyée par l'outil de voix du
  connecteur (`creative_list_voices`) ou auprès de l'utilisateur — jamais de mémoire, y compris celui noté dans
  l'exemple. Chercher une voix française, masculine ou féminine selon le sujet, de type narrateur/conteur ; dire
  laquelle a été choisie. Garder **la même voix pour toute la vidéo**.
- Si le connecteur ElevenLabs n'est pas disponible : le dire, proposer une autre voix de synthèse neuronale
  accessible dans la session, et ne rien générer sans accord.

### Coût : l'annoncer avant

≈ **1 crédit par caractère et par prise**, et une génération rend en général **2 prises** (ne pas modifier ce
réglage). `python3 src/voix_off.py --devis` donne les caractères par partie. Ordre de grandeur : 45 s ≈ 720
caractères ≈ 1 500 crédits ; 10 min ≈ 10 000 caractères ≈ 20 000 crédits, plus 5 à 10 % de reprises. Vérifier
le solde (`account_get_usage`) et donner le chiffre à l'utilisateur avant la première génération. **Ne jamais
relancer un appel pour « réessayer »** : chaque appel est facturé.

### `voix.json`

```json
{
  "synthese": "ElevenLabs eleven_v4 · voix « … » (identifiant)",
  "parties": [
    {"prefixe": "accroche", "repliques": [
      ["v1", "Paris, mai 1925.", 0.30],
      ["v2", "À l'hôtel de Crillon, un homme en chapeau haut-de-forme vend la tour Eiffel.", 0.30]
    ]},
    {"prefixe": "ch1a", "repliques": [["v7", "Tout commence par un article de journal…", 0.60]]}
  ]
}
```

- Une **réplique** = une phrase (ou deux très courtes) = en général un plan. Identifiants uniques et stables
  (`v1`, `v2`, `v3b`… ou `c2_07` en long format) : `montage.py` s'y réfère.
- Le troisième champ est le **silence avant** la réplique dans le montage final : 0,25–0,30 s entre deux
  phrases liées, 0,5–0,7 s pour un changement de séquence, 0,18 s pour un enchaînement rapide. C'est le réglage
  du rythme : resserrer les pauses si la voix dépasse la durée visée.
- Une **partie** = un appel de synthèse = **20 à 25 s de voix (55 à 65 mots)**, coupée à une respiration
  naturelle du récit. Synthétiser une partie d'un seul jet donne une prosodie continue ; phrase par phrase, le
  ton repart de zéro à chaque fois. Plus long, les prises deviennent moins fiables et une erreur coûte plus cher.
- Le `prefixe` nomme les fichiers de prises : `audio/prises/<prefixe>_1.mp3`, `<prefixe>_2.mp3`. Les préfixes
  ne doivent pas commencer par l'identifiant d'une réplique suivi de `_reprise`.

### Générer

1. `python3 src/voix_off.py --texte` : une ligne par partie, déjà passée par la liste de prononciation. Envoyer
   **exactement** cette ligne.
2. Pour chaque partie : appel de synthèse (`creative_generate_speech` avec `prompt`, `model_id`, `voice_id`,
   et le même `flow_id` d'un appel à l'autre pour tout garder sur un seul canevas), puis suivre l'état avec
   `creative_get_flow_run_status` jusqu'à la fin, en respectant le délai indiqué.
3. Télécharger chaque prise (`curl -sS -o audio/prises/<prefixe>_<n>.mp3 "<url>"`).
4. Les prises sont **conservées dans le dépôt** : elles ont coûté des crédits et permettent de tout refaire
   sans repayer.

### Juger, assembler

```bash
python3 src/voix_off.py        # réécoute chaque prise avec Whisper large-v3, garde la meilleure par partie,
                               # coupe dans les silences, pose les pauses → audio/voix_off.wav + voix_off_timing.json
python3 src/verifier_voix.py   # taux d'erreur sur les mots, contrôle de chaque nom → audio/verification_voix.json
```

`verification_voix.json` contient aussi `mots_horodates` : c'est la source de `mot("…")` dans `montage.py`.
Verdict **OK** = taux d'erreur ≤ 5 % et tous les noms de `prononciation.json` réentendus.

Le juge est **Whisper `large-v3`** (faster-whisper, CPU, int8). Le modèle `medium` s'est trompé sur des noms
propres quelle que soit la voix : ne pas l'utiliser pour juger. Le son est décodé par ffmpeg vers numpy (passer
un chemin de fichier à faster-whisper plante dans cet environnement).

### Reprises

Si une réplique est mal dite (nom écorché, mot avalé) :

1. Corriger la **graphie** dans `prononciation.json` (voir ci-dessous).
2. Regénérer **cette seule réplique** et l'enregistrer sous `audio/prises/<id>_reprise_1.mp3`,
   `<id>_reprise_2.mp3`.
3. Relancer `voix_off.py` : la reprise remplace la réplique si Whisper ne l'entend pas moins bien.

Une reprise isolée n'a pas tout à fait la prosodie de la partie : la réserver aux vraies fautes.

## 2. La liste de prononciation (`prononciation.json`)

```json
{
  "_homophones": {"haute forme": "haut de forme", "à": "a"},
  "Lustig":  {"ecriture": "Loustig", "note": "Nom autrichien : ou fermé, g dur."},
  "1925":    {"ecriture": "mille neuf cent vingt-cinq", "note": "Millésime en toutes lettres."},
  "Crillon": {"ecriture": "Crillon", "note": "Dit juste sans réécriture ; « Criyon » essayé, n'apporte rien."}
}
```

- **Chaque** nom propre, date, nombre, sigle et mot étranger du script y figure, même s'il est déjà bien dit :
  la liste sert de liste de contrôle (Whisper doit réentendre chaque clé).
- `ecriture` est ce qu'on envoie à la voix à la place de la clé (mot entier, casse ignorée). Recettes :
  nom étranger → graphie phonétique française (« Loustig ») ; années → toutes lettres ; sigles → lettres
  séparées ou épelées (« P.T.T. » → « pé té té ») ; grands nombres → toutes lettres.
- Écrire d'abord la graphie la plus naturelle, et ne réécrire qu'après avoir entendu (par Whisper) une faute :
  une graphie « de secours » inutile peut dégrader une diction déjà juste.
- **Penser à toutes les occurrences** : la réécriture s'applique partout, mais une variante (pluriel, élision,
  majuscule accentuée) non listée passe telle quelle. Relire la sortie de `--texte` avant d'envoyer.
- `_homophones` : quand Whisper écrit autrement un son identique (« haute forme » pour « haut-de-forme »), ce
  n'est pas une faute de la voix. Le déclarer ici pour qu'il ne compte pas comme erreur — et, si l'oreille peut
  hésiter aussi, reformuler le script (« en chapeau haut-de-forme »).

## 3. La musique (`bande_son.py`, fonction `musique()`)

Tout est synthétisé avec les instruments de `son.py` — rien n'est téléchargé, donc aucun droit à gérer.

| Instrument | Appel | Rôle |
|---|---|---|
| Contrebasse pincée | `contrebasse(freq(midi), duree)` | Une noire par temps : c'est elle qui fait avancer |
| Balais | `balai(duree, accent)` | Swing, accent sur 2 et 4, contretemps léger |
| Piano | `piano([freq(n) …], duree)` | Accords plaqués sur le 1 et le « et » de 2 |
| Musette / anches | `musette(freq(midi), duree)` | La mélodie, par reprises |
| Coup d'orchestre | `coup_orchestre(duree)` | Titre et accord final |

Couleur par défaut : **jazz-noir en mineur, 90 à 110 BPM**, grille de quatre accords (dans l'exemple : Dm7,
Gm7, Bb7, A7 à 100 BPM). Adapter l'instrument mélodique et le mode au sujet et à l'époque (musette pour Paris
1925 ; écrire un autre timbre sur le modèle de `musette()` — quelques oscillateurs, un filtre, une enveloppe —
pour un autre lieu), en gardant le tapis grave contrebasse + balais.

Dramaturgie :

- La **mélodie revient à chaque étape** du récit et se tait entre deux ; le tapis continue.
- **Retrait** presque total sous les cartons noirs (× 0,12), demi-retrait sur les moments graves.
- **Coupure nette + coup d'orchestre** sur le titre ; la musique revient en fondu (0,6 s) au plan suivant.
- **Fin** : coupure sur `EV["fin"]`, accord final qui s'éteint, 1 à 1,5 s.
- Long format : changer de grille ou de tempo par chapitre (mêmes instruments), pour éviter la boucle audible ;
  un chapitre sombre peut n'avoir que contrebasse et balais.

## 4. Les bruitages (`bande_son.py`, fonction `effets()`)

Un son par événement de `EV`, posé avec `poser(piste, son, instant, gain, pan)` (`pan` de −1 à 1, du côté de
l'écran où ça se passe).

| Événement à l'image | Son |
|---|---|
| Cartouche / étiquette qui s'ouvre | `pop(600, 250)` discret, 0,08 s avant |
| Objet qui arrive, geste vif | `souffle(0.2, 800, 4000)` |
| Objet qui tombe | `souffle` descendant puis `pop` grave filtré, ou `impact()` s'il est lourd |
| Tampon | `impact(0.5)` passé en passe-bas à 400 Hz |
| Écriture, rature, soulignement | `grattement(duree, 1500, 6000, rugosite)` |
| Compteur, machine à écrire, pendule | suite de `tic()` |
| Réussite, clin d'œil, chiffre figé | `ding()` (un ou deux, à la tierce) |
| Pas | `pas_chaussure()` toutes les 0,285 s, panoramique qui suit le personnage |
| Mots d'un carton noir | un `tic` grave par mot |
| Pluie, vapeur, foule | `pluie_continue(t0, t1, gain, sourd=True/False)` ou bruit filtré, très bas (0,01 à 0,05) |
| Changement de plan | micro-`souffle` 0,08 s avant la coupe (sauf vers un carton noir) |

Les bruitages restent **discrets** (gains 0,1 à 0,6) : ils ponctuent, ils ne commentent pas.

## 5. Mixage et volume

`mixer(musique(), effets(), plein_pot=[…])` dans `son.py` :

- voix centrée, passe-haut 80 Hz, léger relief de présence ;
- **musique baissée jusqu'à −20 dB dès que la voix parle** (suiveur d'enveloppe : attaque 12 ms, relâche
  0,3 s), elle remonte dans les silences ; effets baissés de 6 dB sous la voix ;
- `plein_pot` : intervalles où la musique n'est pas baissée (coup d'orchestre du titre, accord final) ;
- écrêtage doux, puis **loudnorm en deux passes : −14 LUFS intégrés, crête vraie −1,5 dBTP** (volume de
  référence de YouTube).

Contrôles : `finaliser.py` mesure LUFS et crête du mp4 ; `verifier_mix.py` fait réécouter le mp4 final par
Whisper — si le taux d'erreur monte par rapport à la voix seule, la musique ou un bruitage masque un mot :
baisser le gain en cause à cet instant.

Limite à dire honnêtement : ces contrôles prouvent que la voix est intelligible et le volume conforme, pas que
la musique est belle. Signaler à l'utilisateur que le son n'a pas été écouté par une oreille.
