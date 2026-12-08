# « L'homme qui a vendu la tour Eiffel » : échantillon de 21 s

Histoire vraie de l'escroc Victor Lustig, Paris, mai 1925. Le style général (formes plates, contours épais,
éclairage de nuit, mouvements qui « snappent ») reprend celui de la vidéo analysée dans `../../analyse/`.
Les personnages, le décor et l'histoire sont originaux.

**Résultat : `out/sample.mp4`** (à la racine du dépôt)
- image : 1920 × 1080, 30 images/s, 630 images (H.264) ;
- son : 48 kHz stéréo (AAC 256 kb/s), −14,5 LUFS intégrés, crête vraie −1,1 dBTP.

## Chaîne de production (tout en code)

| Étape | Script | Sortie |
|---|---|---|
| 1. Voix off : synthèse vocale Piper (`fr_FR-tom-medium`), lexique `prononciation.json`, plusieurs prises par réplique jugées par Whisper | `src/voix_off.py` | `audio/voix_off.wav`, `audio/voix_off_timing.json` |
| 2. Vérification de la voix seule : Whisper `medium`, taux d'erreur sur les mots + contrôle de chaque nom | `src/verifier_voix.py` | `audio/verification_voix.json` |
| 3. Ligne de temps : plans et événements calés sur les mots réellement prononcés | `src/montage.py` | — |
| 4. Dessin vectoriel (pycairo) image par image en quatre calques (décor flouté, personnages nets, premier plan flouté, habillage), halo, vignettage, grain | `src/dessin.py`, `src/personnages.py`, `src/decors.py`, `src/plans.py` | — |
| 5. Rendu de chaque plan en mp4 (4 processus), puis assemblage | `src/rendre.py` | `rendu/plans/*.mp4`, `rendu/image_seule.mp4` |
| 6. Musique + effets synthétisés, baisse de la musique sous la voix, loudnorm en deux passes | `src/audio.py` | `audio/mix_final.wav` |
| 7. Réunion de l'image et du son (ffmpeg), puis réécoute du mp4 final par Whisper | `src/verifier_mix.py` | `audio/verification_mix.json` |

```bash
python3 src/voix_off.py CHEMIN/fr_FR-tom-medium.onnx
python3 src/verifier_voix.py
python3 src/rendre.py
python3 src/audio.py
ffmpeg -y -i rendu/image_seule.mp4 -i audio/mix_final.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest ../../out/sample.mp4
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
