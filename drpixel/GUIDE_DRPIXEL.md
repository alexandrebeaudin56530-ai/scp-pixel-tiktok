# Guide des épisodes « Dr Pixel » (style validé par le propriétaire)

Chaque épisode est un fichier Python `drpixel/episodes/epNNN.py` (NNN = numéro d'épisode sur 3 chiffres,
le suivant dans la liste). Le pousser lance le workflow GitHub **« Rendu Dr Pixel »** (4 à 8 minutes) qui :
génère la voix Gemini **Charon** d'un seul bloc, la cale scène par scène, rend la vidéo 1080×1920 à 30 i/s
et la publie en release `dp-NNN` (ou `dp-NNN-rX` si `META["rev"] = X`) avec 6 images `apercu_*.jpg` :
`https://github.com/alexandrebeaudin56530-ai/scp-pixel-tiktok/releases/download/<tag>/<META["file"]>`

**Modèle de référence : `drpixel/episodes/ep003.py` (SCP-999).** Copie sa structure.

## 1. Ce qu'un épisode doit définir

- `SCENES` : liste de 5 à 8 classes de scène. Chacune a `dur` (durée minimale en secondes) et
  `frame(self, t)` qui renvoie une image RGBA de 180×320 (agrandie ×6). La durée réelle est allongée
  automatiquement pour suivre la voix : les animations doivent donc continuer proprement après leurs
  événements (boucles d'attente), et les fermetures en iris doivent utiliser `self.dur`.
- `NARRATION` : **une entrée par scène**, `{"text": ..., "say": ...}` (`say` = ce qui est lu, facultatif).
  Lis les numéros SCP lettre par lettre : `"S.C.P. neuf neuf neuf"`. Pas de `…`, `—` ni `:` dans le texte lu.
  600 à 1 000 caractères au total, ton chaleureux avec une pointe d'humour et de mystère, tutoiement du spectateur.
  La dernière phrase invite à s'abonner.
- `META` : `title`, `file` (`DrPixel-EPNNN-SCP-XXX.mp4`), `voice: "Charon"`, `tiktok_title` (court),
  `caption` (accroche + question + hashtags + crédit obligatoire `· SCP-XXX par <auteur>, scpwiki.com, CC BY-SA 3.0`).

## 2. Le docteur : toujours le même

Utilise **uniquement** `doctor(...)` et `portrait(...)` de `drpixel/chars.py`, sans modifier leur dessin :
blouse blanche, tenue verte, miroir frontal, lunettes, moustache, stéthoscope, croix rouge.
Poses : `front`/`back` = `down`, `steth`, `point`, `clip`, `coffee`, `wave`, `thumb`, `stretch`, `cast` ;
`phase` (marche), `run=True` (course), `prop` = `bag`, `steth`, `pen`, `clip`, `coffee` ; `mouth` = `neutral`,
`smile`, `open`, `yawn` ; `blink`, `stains`. `portrait(brow, blink, mouth, glint, bubble)` pour les gros plans.
Les autres personnages (créatures, gardes, scientifiques…) sont dessinés dans l'épisode avec la même méthode :
formes simples + `outline()`, palette `P` de `lib.py`.

## 3. Direction artistique (obligatoire)

- Pixel art net à pixels constants (dessin en 180×320). Un plan rapproché se fait en recadrant puis en agrandissant
  **×2 l'image entière** (`img.crop(...).resize((W, H), Image.NEAREST)`), jamais un seul personnage.
- **Décors nouveaux à chaque épisode**, adaptés à l'histoire ; ne réutilise pas ceux d'un épisode précédent.
- Chaque plan a des animations secondaires (lumières, particules, pluie, brouillard, objets qui bougent).
- Varie les plans : plan large, travelling (`camera` qui suit), plan rapproché ×2, gros plan `portrait`.
- Transitions rétro : `iris()` à l'ouverture et à la fermeture ; flash blanc pour une coupure brusque.
- Textes à l'écran avec `caption()` (≤ 28 caractères, police pixel, majuscules accentuées) ;
  ouverture avec le titre « DR PIXEL » + « ÉPISODE N » ; dernière scène avec « À SUIVRE... » et le crédit SCP.
- Pour un SCP effrayant : suggérer sans montrer (ombres, silhouettes, coupures de lumière), pas de gore.

## 4. Vérifier avant de pousser

```
cd drpixel && DRY_RUN=1 python3 build.py episodes/epNNN.py /tmp/essai
```
(voix remplacée par du silence), puis regarde `/tmp/essai/apercu_*.jpg` avec l'outil Read.
