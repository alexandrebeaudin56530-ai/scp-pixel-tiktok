# Guide d'écriture d'un épisode

Chaque épisode est un fichier `episodes/NNN.json` (NNN = numéro du SCP, ex. `049.json`, `3008.json`).
Le pousser sur `main` lance la fabrication de la vidéo (15 à 25 min). La vidéo est ensuite publiée en release
`ep-NNN` avec 5 images d'aperçu (`apercu_*.jpg`).

## Contenu

- Source : la page officielle `https://scp-wiki.wikidot.com/scp-NNN`. N'invente aucun fait : classe, taille,
  comportement et procédures de confinement viennent de la page.
- Durée visée : 70 à 90 secondes, soit 10 à 13 scènes.
- Ton : narrateur de documentaire inquiétant, phrases courtes, tutoiement du spectateur.
- Structure :
  1. une accroche choc (1 phrase) ;
  2. l'écran titre (`"type": "title"`) : « Voici SCP-NNN, de classe X. Surnommé : … » ;
  3. la description physique, avec un chiffre marquant en `big` (taille, vitesse…) ;
  4. le comportement, puis le moment où tout bascule (`"hit": true`) ;
  5. les procédures de confinement ;
  6. une chute ou une question pour faire réagir dans les commentaires ;
  7. la scène de fin (`"type": "outro"`), toujours le même texte.
- Les nombres et sigles s'écrivent en toutes lettres dans `say` (ex. `"S.C.P. zéro quatre-neuf"`,
  `"dix-neuf heures trente"`), et normalement dans `text` (affiché en sous-titre).
- Pas de gore explicite, pas de nudité, pas de personnes réelles.

## Champs d'une scène

| champ | rôle |
|---|---|
| `text` | sous-titre affiché ET texte lu (sauf si `say` existe) |
| `say` | texte lu à voix haute, si différent (chiffres en lettres, sigles) |
| `type` | `image` (défaut), `title`, `outro` |
| `image` | description EN ANGLAIS de l'image (le style pixel art est ajouté automatiquement) |
| `tint` | `cctv` (vision nocturne verte), `red` (alarme), `night` (bleu nuit), ou rien |
| `camera` | `up`, `down`, `left`, `right`, `still`, `shake` |
| `big` | gros texte rouge pixel (ex. `"2,38 M"`, `"35 KM/H"`) |
| `ruler` | `true` pour une règle rouge de mesure à droite |
| `label` | petite étiquette en bas (ex. `"Cellule 5x5x5 m"`) |
| `hit` | `true` : secousse + impact sonore au début de la scène |
| `seed` | nombre fixe pour l'image (change-le pour obtenir une autre image) |

Champs de l'épisode : `number` (ex. `"SCP-049"`), `class` (en français : Sûr, Euclide, Keter, Thaumiel),
`nickname`, `author`, `source`, `voice` (`fr-FR-HenriNeural`), `rate`, `pitch`, `caption`, `scenes`,
et `rev` (à augmenter pour refaire une vidéo déjà publiée).

## Règles pour les descriptions d'images (important)

Le générateur d'images prend les mots au pied de la lettre :

- ne jamais écrire « humanoid », « woman », « person », « body » seuls pour une créature : il dessine alors une
  personne réaliste. Écrire plutôt « a gaunt pale monster », « a creature », « a skeletal ghoul », etc. ;
- décrire une seule chose simple par image : un lieu + éventuellement une créature + une action ;
- préférer des plans larges ou des silhouettes, plus lisibles en pixel art ;
- jamais de texte dans l'image.

## Légende (`caption`)

Une phrase d'accroche + une question + 5 hashtags (`#scp #scpfoundation #scpNNN #horreur #pixelart`)
+ le crédit obligatoire : `· SCP-NNN par <auteur>, scpwiki.com, CC BY-SA 3.0`.
