# Vidéos SCP en pixel art — Kakkou ☆

Chaque fichier `episodes/XXX.json` décrit une vidéo (texte de la narration, images, effets).
À chaque ajout, GitHub Actions fabrique la vidéo gratuitement :

- voix : Microsoft Edge TTS (voix française « Henri ») ;
- images : générées par IA (Pollinations), puis pixelisées ;
- musique : chiptune sombre générée par le programme ;
- montage : `render/render.py` (Python + ffmpeg).

La vidéo est publiée dans les **Releases** du dépôt, avec un lien public utilisé par Metricool pour la programmer sur TikTok.

Les textes SCP sont sous licence CC BY-SA 3.0 (scpwiki.com) : chaque épisode crédite l'auteur dans sa description.
