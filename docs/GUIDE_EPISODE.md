# Guide d'écriture d'un épisode (format « dossier SCP » en pixel art)

Chaque épisode est un fichier `episodes/NNN.json` (NNN = numéro du SCP : `173.json`, `049.json`, `3008.json`).
Le pousser sur `main` lance la fabrication sur GitHub Actions (environ 3 à 5 minutes). La vidéo est publiée
en release `ep-NNN` (ou `ep-NNN-rX` si `"rev": X`), avec 6 images d'aperçu `apercu_*.jpg` :
`https://github.com/alexandrebeaudin56530-ai/scp-pixel-tiktok/releases/download/<tag>/SCP-NNN.mp4`

**Modèle de référence validé par le propriétaire : `episodes/096.json`.** Copie sa structure.

## 1. Champs de l'épisode

```json
{
 "number": "SCP-173", "class": "Euclide", "nickname": "La Sculpture",
 "author": "Moto42", "source": "https://scp-wiki.wikidot.com/scp-173",
 "tts": "gemini_full", "voice": "Charon",
 "caption": "…", "creature": { … }, "scenes": [ … ]
}
```

- `class` en français : Sûr, Euclide, Keter, Thaumiel, Neutralisé.
- `tts` et `voice` : **toujours** `"gemini_full"` et `"Charon"` (voix choisie par le propriétaire).
- `caption` : une accroche + une question + `#scp #scpfoundation #scpNNN #horreur #pixelart`
  + le crédit obligatoire `· SCP-NNN par <auteur>, scpwiki.com, CC BY-SA 3.0`.

## 2. Texte : fluide, fait pour l'oral

Toute la narration est lue d'un seul bloc, scène après scène. Le texte doit couler naturellement :
- 950 à 1 200 caractères au total (vidéo de 75 à 90 s) ;
- phrases liées par des virgules et des mots de liaison, ton calme et mystérieux, tutoiement du spectateur ;
- **jamais** de points de suspension `…`, de tirets `—` ou de deux-points `:` (ils créent des arrêts brusques) ;
- `text` = le sous-titre affiché ; `say` (facultatif) = ce qui est lu si différent. Utilise `say` pour le numéro :
  `"Voici S.C.P. un sept trois"` / `"S.C.P. zéro quatre neuf"` / `"S.C.P. trois mille huit"` ;
- n'invente aucun fait : tout vient de la page officielle du wiki (classe, description, comportement, confinement).

## 3. Structure (13 scènes, dans cet ordre)

| # | Scène | Rôle |
|---|---|---|
| 1 | `place: "spot"` + `header` + créature `idle` au centre (`x: 67`) + `hit` | accroche choc (1 phrase). `censor: true` seulement si son visage est dangereux. `header` = une consigne en MAJUSCULES, 25 caractères max (ex. `"NE CLIGNE PAS DES YEUX"`) |
| 2 | `type: "radar"` | 1 phrase de menace ; `caption` = texte du radar en MAJUSCULES (ex. `"MOUVEMENT DÉTECTÉ"`) |
| 3 | `type: "title"` + `header: "FONDATION SCP — DOSSIER"` | « Voici SCP-NNN, un objet de classe X que la Fondation surnomme … » |
| 4 | description physique, `tint: "cctv"`, `big` (taille), `ruler: true`, la créature + un garde pour l'échelle | |
| 5 | `type: "closeup"` sur un détail (`action`: `idle`, `open` ou `scream`) + `label` | |
| 6-7 | comportement habituel, puis déclencheur (`hit`, `alarm`, `sfx`) | |
| 8 | le moment dangereux : poursuite/attaque (`world: 300`, `camera: {"follow": 0}`, `big`) | |
| 9 | conséquences (`lights: "off"`, `tint: "night"`, `props`) | |
| 10-11 | procédures de confinement (`cube`, `cell`, `lasers`, `label`) | |
| 12 | chute inquiétante avec `blackouts` (la créature se rapproche à chaque coupure) | |
| 13 | `type: "outro"`, **texte fixe** : `"Abonne-toi pour découvrir un nouveau SCP chaque soir à 20h."`, `say` : `"Abonne-toi pour découvrir un nouveau S.C.P. chaque soir à vingt heures."` | |

Le nombre de scènes peut varier de 11 à 14 selon le SCP, mais garde toujours les scènes 1, 2, 3 et la dernière.

## 4. Décors (`place`) et réglages d'une scène

| `place` | Décor |
|---|---|
| `spot` | salle noire sous un projecteur (ouverture) |
| `corridor` | couloir de confinement métallique, portes, bande de danger (`variant: "grey"` possible) |
| `cell` | cellule en béton avec porte blindée et caméra (`variant: "steel"` = acier) |
| `cube` | grand hall avec une cellule cubique en acier au centre |
| `lasers` | salle de capteurs (ajoute `"lasers": true`) |
| `lab` | laboratoire avec écrans et étagères |
| `bedroom` | chambre de nuit (fenêtre, lune, lit, réveil 3:00) |
| `forest` | forêt de nuit |
| `void` | fond sombre (pour les gros plans) |

Réglages : `tint` (`cctv` vision verte, `red` alarme, `night` bleu nuit) · `lights` (`flicker` par défaut, `steady`, `off`) ·
`ambient` (0.3 à 0.6) · `alarm: true` (gyrophare + sirène) · `hit: true` (secousse + impact) · `shake: true` ·
`blackouts: [0.5, 0.8]` (coupures de courant à 50 % et 80 % de la scène) · `blinks: [0.6]` (paupières qui se ferment) ·
`world: 300` (décor plus large pour une poursuite) · `camera: {"follow": 0}` ou `{"pan": [0, 165]}` ·
`sfx: ["scream", "steps", "scrape", "glitch", "alarm"]`.

Textes à l'écran : `big` (gros chiffre rouge, ex. `"2,38 M"`), `ruler: true` (règle à côté de la créature),
`label` (étiquette en bas, ex. `"Cellule 5x5x5 m"`), `header` (bandeau rouge en haut).

## 5. Personnages (`actors`)

```json
{"who": "scp", "x": 20, "to": 110, "action": "walk", "end": "idle", "facing": 1, "delay": 0.1, "until": 0.9}
```

- `who` : `scp` (la créature), `guard` (garde), `scientist` (chercheur), `dclass` (classe D en orange).
- `x` / `to` : position de 0 à 135 (largeur de l'écran ; jusqu'à `world` si le décor est plus large).
- `action` : `idle`, `walk`, `run`, `crawl`, `sit`, `cover` (se cache le visage), `cry`, `scream`, `reach`, `lunge`
  (créature) ; `idle`, `walk`, `run`, `flee`, `panic`, `point`, `flashlight`, `type` (humains).
- `positions` + `actions` : position et action après chaque coupure de `blackouts` (téléportation, ex. SCP-173).
- `props` : `[{"kind": "flashlight", "x": 50}]` (aussi `statue_base`).

## 6. La créature (`creature`)

```json
"creature": {"height_m": 2.38, "scale": 1.25, "build": "thin", "color": "#e4e1d6", "posture": "hunched",
             "head": "oval", "head_size": 1.1, "eyes": {"count": 2, "color": "#f6f6f0", "glow": false},
             "mouth": "jaw", "arms_m": 1.5, "ribs": true}
```

- `height_m` : taille réelle ; `scale` ajuste. Hauteur à l'écran = `height_m / 1.75 × 54 × scale` pixels, à garder
  **entre 45 et 120** (créature géante : baisse `scale` ; petite : monte-le).
- `build` : `thin`, `normal`, `bulky` · `posture` : `upright`, `hunched` · `color` : couleur de peau en hexadécimal.
- `head` : `oval`, `round`, `long`, `wide`, `square`, `skull`, `snout` (museau), `none`.
- `eyes` : `count` (0 à 4), `color`, `glow` (yeux lumineux), `size` (1 à 3).
- `mouth` : `none`, `slit`, `teeth`, `jaw` (mâchoire qui s'ouvre en grand), `smile`.
- Extras : `arms_m` ou `arms` (facteur), `legs` (facteur), `ribs`, `spikes`, `tail`, `tentacles` (nombre),
  `claws`, `hair: "long"`, `marks: ["#a03020"]` (taches de peinture), `rigid: true` (statue immobile, ex. SCP-173).
- Pour un SCP qui n'est pas une créature (objet, lieu), utilise des humains et les décors ; mets une créature
  simple seulement si c'est cohérent.

## 7. Règles de contenu

- Pas de gore explicite, pas de nudité, pas de personnes réelles. Évoque la violence sans la montrer.
- Pas de texte copié du wiki : reformule (le wiki est sous CC BY-SA, le crédit est dans la légende).
- Vérifie les 6 images d'aperçu de la release avant de programmer la publication.
