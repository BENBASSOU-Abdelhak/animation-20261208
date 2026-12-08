# « L'homme qui a vendu la tour Eiffel » : vidéo complète de 45 s

Histoire vraie de l'escroc Victor Lustig, Paris, mai 1925. Le style général (formes plates, contours épais,
éclairage de nuit, mouvements qui « snappent ») reprend celui de la vidéo analysée dans `../../analyse/`.
Les personnages, le décor et l'histoire sont originaux.

**Résultat : `out/video.mp4`** (45 s, à la racine du dépôt) ; `out/sample.mp4` est l'ancien échantillon de 22 s
- image : 1920 × 1080, 30 images/s, 630 images (H.264) ;
- son : 48 kHz stéréo (AAC 256 kb/s), −14,5 LUFS intégrés, crête vraie −1,1 dBTP.

## Chaîne de production (tout en code)

| Étape | Script | Sortie |
|---|---|---|
| 1. Voix off : synthèse vocale neuronale (ElevenLabs `eleven_v4`, voix française « Yann - Warm & Deep Storyteller »), texte passé par la liste de prononciation `prononciation.json` ; les prises (`audio/prises/`) sont jugées par Whisper, la meilleure est retenue, coupée dans les silences et espacée | `src/voix_off.py` | `audio/voix_off.wav`, `audio/voix_off_timing.json` |
| 2. Vérification de la voix seule : Whisper `large-v3`, taux d'erreur sur les mots + contrôle de chaque nom de la liste | `src/verifier_voix.py` | `audio/verification_voix.json` |
| 3. Ligne de temps : plans et événements calés sur les mots réellement prononcés | `src/montage.py` | — |
| 4. Dessin vectoriel (pycairo) image par image : art à plat, carte de lumière multipliée, halos, habillage, vignettage, grain | `src/dessin.py`, `src/studio.py`, `src/plans.py`, `src/plans_suite.py` | — |
| 5. Rendu de chaque plan en mp4 (4 processus), puis assemblage | `src/rendre.py` | `rendu/plans/*.mp4`, `rendu/image_seule.mp4` |
| 6. Musique + effets synthétisés, baisse de la musique sous la voix, loudnorm en deux passes | `src/audio.py` | `audio/mix_final.wav` |
| 7. Réunion de l'image et du son (ffmpeg), puis réécoute du mp4 final par Whisper | `src/verifier_mix.py` | `audio/verification_mix.json` |

```bash
python3 src/voix_off.py --texte   # texte exact à synthétiser (script + liste de prononciation)
python3 src/voix_off.py           # juge les prises de audio/prises/ et fabrique la voix off
python3 src/verifier_voix.py
python3 src/rendre.py
python3 src/audio.py
ffmpeg -y -i rendu/image_seule.mp4 -i audio/mix_final.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 21 -pix_fmt yuv420p -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest ../../out/video.mp4
python3 src/verifier_mix.py
```

## Contrôles
- Voix seule : 0 % d'erreur sur les mots ; tous les noms du lexique sont reconnus tels quels.
- Mp4 final (voix + musique + effets, après encodage) : 3,3 % d'erreur (2 mots sur 61).
  Les deux écarts viennent de la voix de synthèse elle-même : « Crillon » entendu « Crayon »,
  « haut-de-forme » entendu « eau de forme ».
- Musique pendant les répliques : baissée de 19,5 dB en moyenne sous la voix.

## Version 2 : alignement sur la vidéo analysée

Comparaison image par image avec la source (gros plans de visages, séquences de 40 images consécutives),
puis corrections :

| Poste | Source | Version 1 | Version 2 |
|---|---|---|---|
| Visage | Tête-cercle ≈ 48 % de la hauteur, petits yeux ovales avec reflet, sourcils en arc fin, pas de nez | Tête en œuf, nez, yeux en amande | Gabarit de la source ; attributs propres à nos personnages (haut-de-forme, moustaches, cicatrice) |
| Corps | Haricot sans cou, membres en simple trait, pas de mains | Losange, bras en tube, mains | Haricot, membres en trait, moignons gris pour les gants de Lustig |
| Lumière | Liseré lumineux sur les têtes du côté de la source, profondeur de champ, cônes doux, flaques au sol | Décor net, pas de liseré | Rendu en calques : décor flouté, liseré orienté vers la lampe du plan, bascule de point sur la pancarte, cône doux et flaque sous le réverbère |
| Mouvement | Poussée de caméra lente et continue, poses changées d'un coup, clignements, marche fluide | Personnages « sur deux » | Poussée continue sur chaque plan, poses qui claquent, clignements de 3 images, marche image par image |
| Textes | Cartouche sombre à liseré fin, capitales manuscrites tapées lettre par lettre | Police BD lourde (Bangers), entrée en zoom | Kalam (capitales manuscrites), texte tapé lettre par lettre ; carton noir tapé au rythme de la voix |

## Version 3 : style reconstruit et nouvelle voix

Le dessin a été refait de zéro d'après une nouvelle étude de la vidéo analysée (`src/studio.py`, `src/plans.py`).

| Élément | Avant (v2) | Maintenant (v3) |
|---|---|---|
| Trait | contour épais (7 px), dégradés | contour fin (4,5 px), aplats nets |
| Personnages | silhouettes anguleuses, bras toujours visibles | tête ronde (≈ 40 % de la hauteur), corps en capsule, jambes en traits, bras absents au repos, visage minuscule, reflet en croissant sur la tête |
| Décors | fonds simples floutés | décors frontaux très meublés, accessoires qui portent du texte (calendrier « MAI 1925 », plaque « SALON BLEU », dossier du ministère, contrat, affiches, plaque de rue) |
| Lumière | halo ajouté sur une image claire | pénombre bleutée multipliée sur toute l'image, percée par des cônes de suspensions et de réverbères ; visage coupé moitié lumière, moitié ombre |
| Inserts | — | vue de dessus (contrat, plume, billets, tampon), écran-graphique sombre à gros chiffres manuscrits lumineux |
| Voix | Piper (synthèse locale) | ElevenLabs `eleven_v4`, voix de narration française |

Voix : deux prises complètes, plus une reprise de la deuxième phrase. Whisper `large-v3` réentend tous les noms
(Crillon, Poisson, Lustig, Eiffel). Seule graphie différente : « haut-de-forme » est écrit « haute forme », parce que
les deux se prononcent de la même façon ; cet homophone est déclaré dans `prononciation.json` (`_homophones`) et le
script dit « en chapeau haut-de-forme » pour lever le doute à l'oreille. Taux d'erreur : 0 % sur la voix seule et sur
le mp4 final ; volume final −14,0 LUFS, crête −1,4 dB.

Les personnages (Lustig en haut-de-forme et monocle, Poisson en chapeau melon) et tous les décors sont des créations
originales : seule la grammaire visuelle de la vidéo analysée est reprise.

## Vidéo complète (45 s)

L'échantillon devient l'ouverture (0 → 21 s, jusqu'au titre) ; la suite raconte la méthode et la chute (`src/plans_suite.py`).

| Plan | Temps | Contenu |
|---|---|---|
| P7 journal | 20,9 → 26,9 s | « LE COURRIER DE PARIS » vu de dessus : le titre surligné, le sous-titre cerclé de rouge |
| P8 faux papier | 26,9 → 32,0 s | Lustig à son bureau, l'en-tête du ministère tamponné « OFFICIEL », les six portraits des ferrailleurs |
| P9a pot-de-vin | 32,0 → 33,9 s | les billets, l'enveloppe, la main gantée qui ramasse |
| P9b gare | 33,9 → 36,1 s | gare de l'Est, la valise, le train « PARIS — VIENNE » qui s'ébranle |
| P10 honte | 36,1 → 39,0 s | Poisson dans son bureau, la plainte barrée puis lâchée |
| P11 retour | 39,0 → 45,0 s | un mois plus tard, même salon, autres clients, pancarte « ENCORE ! », clin d'œil, fondu au noir |

Voix : la suite est une seconde synthèse d'un seul jet (`audio/prises/suite_*.mp3`), même voix ; la phrase 8 a été refaite
avec « Loustig » pour garder la même prononciation du nom partout. Contrôle Whisper `large-v3` : 0 % d'erreur sur la voix
seule et sur `out/video.mp4` (un des passages a écrit une fois « peau de vin » pour « pot-de-vin », homophone).
Musique : le thème revient après le titre, se retire sur la honte de Poisson et finit sur un second coup d'orchestre.
Volume final : −14,0 LUFS, crête −1,5 dB. Fait historique : la seconde tentative de vente a échoué, la victime ayant
prévenu la police ; le texte dit donc « revient pour vendre », pas « vend ».
