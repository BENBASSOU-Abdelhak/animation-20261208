# « L'homme qui a vendu la tour Eiffel » : échantillon de 21 s

Histoire vraie de l'escroc Victor Lustig, Paris, mai 1925. Le style général (formes plates, contours épais,
éclairage de nuit, mouvements qui « snappent ») reprend celui de la vidéo analysée dans `../../analyse/`.
Les personnages, le décor et l'histoire sont originaux.

**Résultat : `rendu/echantillon_lustig_20s.mp4`**
- image : 1920 × 1080, 30 images/s, 630 images (H.264) ;
- son : 48 kHz stéréo (AAC 256 kb/s), −14,5 LUFS intégrés, crête vraie −1,1 dBTP.

## Chaîne de production (tout en code)

| Étape | Script | Sortie |
|---|---|---|
| 1. Voix off : synthèse vocale Piper (`fr_FR-tom-medium`), lexique `prononciation.json`, plusieurs prises par réplique jugées par Whisper | `src/voix_off.py` | `audio/voix_off.wav`, `audio/voix_off_timing.json` |
| 2. Vérification de la voix seule : Whisper `medium`, taux d'erreur sur les mots + contrôle de chaque nom | `src/verifier_voix.py` | `audio/verification_voix.json` |
| 3. Ligne de temps : plans et événements calés sur les mots réellement prononcés | `src/montage.py` | — |
| 4. Dessin vectoriel (pycairo) image par image, halo, vignettage, grain | `src/dessin.py`, `src/personnages.py`, `src/plans.py` | — |
| 5. Rendu de chaque plan en mp4 (4 processus), puis assemblage | `src/rendre.py` | `rendu/plans/*.mp4`, `rendu/image_seule.mp4` |
| 6. Musique + effets synthétisés, baisse de la musique sous la voix, loudnorm en deux passes | `src/audio.py` | `audio/mix_final.wav` |
| 7. Réunion de l'image et du son (ffmpeg), puis réécoute du mp4 final par Whisper | `src/verifier_mix.py` | `audio/verification_mix.json` |

```bash
python3 src/voix_off.py CHEMIN/fr_FR-tom-medium.onnx
python3 src/verifier_voix.py
python3 src/rendre.py
python3 src/audio.py
ffmpeg -y -i rendu/image_seule.mp4 -i audio/mix_final.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest rendu/echantillon_lustig_20s.mp4
python3 src/verifier_mix.py
```

## Contrôles
- Voix seule : 0 % d'erreur sur les mots ; tous les noms du lexique sont reconnus tels quels.
- Mp4 final (voix + musique + effets, après encodage) : 3,3 % d'erreur (2 mots sur 61).
  Les deux écarts viennent de la voix de synthèse elle-même : « Crillon » entendu « Crayon »,
  « haut-de-forme » entendu « eau de forme ».
- Musique pendant les répliques : baissée de 19,5 dB en moyenne sous la voix.
