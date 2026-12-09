# Guide des épisodes « Dans ce monde... »

Série indépendante de Dr Pixel : **aucun pixel art, aucun Roblox, aucun personnage pixelisé, pas d'OpenArt.**
Style : bonshommes bâton (stickman) simples et expressifs, grosse tête ronde ombrée, très grands yeux, bouche très
expressive, dans des décors 3D chauds, colorés et lumineux. Vidéo verticale 1080×1920, 45 à 60 secondes.

Chaque épisode est un fichier Python `danscemonde/episodes/epNNN.py` (NNN = numéro suivant, sur 3 chiffres).
Le pousser lance le workflow GitHub **« Rendu Dans ce monde »** (8 à 15 minutes) qui génère la voix Gemini,
cale les plans et les sous-titres mot à mot sur la voix, ajoute musique et bruitages, et publie la release
`dcm-NNN` (ou `dcm-NNN-rX` si `META["rev"] = X`) avec 6 images `apercu_*.jpg` :
`https://github.com/alexandrebeaudin56530-ai/scp-pixel-tiktok/releases/download/<tag>/<META["file"]>`

**Modèle de référence : `danscemonde/episodes/ep001.py`.** Copie sa structure.

## 1. Ce qu'un épisode définit

- `CAST` : les personnages, `Perso(nom, cheveux, couleur_cheveux, accessoire, couleur_acc, chapeau, couleur_chapeau,
  lunettes, taille)` (voir `stick.py`). Un personnage garde exactement la même description pendant tout l'épisode.
  cheveux : `court`, `long`, `queue`, `chignon`, `boucles`, `pic`, `meche`, `touffe`, `chauve` ;
  accessoire : `cravate`, `echarpe`, `noeud`, `collier`, `medaille`, `tablier`, `sac`, `cape` ;
  chapeau : `casquette`, `chapeau`, `haut_de_forme`, `couronne`, `bonnet`.
- `DECORS` : `Interieur(...)`, `Rue(...)`, `Exterieur(...)`, `Projecteur(...)` (voir `decors.py`), avec couleurs,
  heure (`jour`, `soir`, `nuit`) et objets. **Décors nouveaux à chaque épisode** : change les couleurs, l'heure, les
  objets, et crée si besoin une nouvelle classe de décor dans l'épisode (héritée de `Decor`, avec `build()`).
- `PLANS` : 20 à 26 `Plan(...)`. **Un plan = une phrase lue de 5 à 10 mots = 2 à 3 secondes.**
  `Plan(texte, decor, cam, acteurs=[A(...)], cible, fx, texte_ecran, texte_pos, compteur, trans, sfx, dessin, cam2)`.
  Mets les mots forts entre `*astérisques*` (sous-titre jaune). Pas de `…` ni `—` dans le texte.
  - cam : `large`, `moyen`, `gros`, `tres_gros`, `reaction` (zoom brusque sur un visage), `travelling`, `zoom`
    (avance vers la cible), `recul`, `plongee_lente`. Varie : jamais deux fois le même plan de suite.
  - `A(nom, x, d, pose, face, look, vers, marche, court, a, parle, tremble, regard, etiquette, aura, taille,
    opacite, saut, apparait, disparait)` : x 0..1 (gauche-droite), d 0..1 (devant-fond). `pose="debout>choc"` et
    `face="content>horreur"` changent au moment `a` (fraction du plan). `opacite="1>0.3"` fait s'effacer.
    Poses : debout, attente, montre, choc, mains_tete, pleure, joie, reflechit, hausse, peur, colere, tend, donne,
    salue, assis, genoux, effondre, supplie, bras_croises, recule, court, triomphe.
    Visages : neutre, content, heureux, rire, triste, pleure, choc, horreur, peur, colere, mefiant, malicieux,
    determine, soulage, gene, emerveille, inquiet, endormi, fier, vide.
  - fx : pluie, neige, poussiere, confettis, billets, coeurs, tremble, rouge, clignote, noir_blanc, sepia, lumiere,
    flash_fin. trans : coupe, flash, whip, zoom, noir. sfx : boum, whoosh, ding, tic, battement, pop, glitch.
  - `texte_ecran="365 JOURS"` (grand texte), `compteur=(365, 0, " JOURS")` (nombre animé),
    `etiquette="-1 JOUR"` au-dessus d'une tête, `dessin=fonction(img, t, ctx)` pour un objet sur mesure
    (`ctx.w2s(x, y)` convertit monde -> écran, `ctx.zoom` donne l'échelle).
- `META` : `title` (« Dans ce monde #N : Titre »), `file` (`DansCeMonde-NNN-Titre.mp4`, sans accents ni espaces),
  `voice` (`Orus`, voix de la série), `musique` (`tension`, `triste`, `mystere`, `espoir`), `tiktok_title`
  (court), `caption` (accroche « Dans ce monde, ... » + question qui pousse à commenter + hashtags
  #danscemonde #histoire #animation #stickman #storytime #fyp).

## 2. Règles d'écriture

- Le **premier plan commence par « Dans ce monde, »** et pose la règle en moins de 3 secondes (2 plans maximum).
- Narration totale 950 à 1 200 caractères (la voix Orus lit environ 21 caractères par seconde, soit 45 à 58 s), rapide, au présent, phrases courtes, tension croissante.
- Retournement final vraiment inattendu, puis dernier plan = question directe au spectateur (avec `texte_ecran`).
- Personnages cohérents d'un plan à l'autre (mêmes noms de CAST), décors et éclairage cohérents dans une scène.
- Pas de gore, pas de personnes réelles ni de personnages existants, pas de marques.

## 3. Vérifier avant de pousser

```
python3 danscemonde/planche.py danscemonde/episodes/epNNN.py /tmp/planche.jpg
```
(une image au milieu de chaque plan, environ 30 s), regarde `/tmp/planche.jpg` avec l'outil Read : visages lisibles,
personnages dans le cadre, sous-titres lisibles, rien de cassé. Corrige et recommence si besoin.
Ajoute ensuite la ligne `NNN | titre | règle du monde | retournement` à `danscemonde/HISTORIQUE.txt`.
