"""Dans ce monde... #4 : « La Clé ».
Règle : à ta naissance, on te donne une clé. Elle ouvre la porte de la personne qui t'aimera le plus.
Twist : la clé de Mia n'ouvre aucune porte, ni celle de sa mère, ni celle d'Hugo. La nuit où elle veut la jeter,
elle ouvre la porte d'une pouponnière : la personne qui l'aimera le plus n'était pas encore née. C'est le bébé
abandonné ce matin-là, dont la clé toute neuve ouvre la porte de Mia.
"""
import math
from PIL import Image, ImageDraw, ImageFilter
from stick import Perso
from decors import Decor, Interieur, Rue, Projecteur, SKIES
from core import (BW, BH, HORIZON, VPX, FAR_Y, NEAR_Y, CHAR_H, W, H, grad_v, add_glow, multiply_light, rgba, shade,
                  mix, rng, place, toward_vp)
from film import Plan, A

OR = (255, 200, 70)
JAUNE = (255, 214, 64)

CAST = {
    "mia": Perso("Mia", cheveux="meche", couleur_cheveux=(214, 104, 52), accessoire="collier",
                 couleur_acc=(250, 196, 70), taille=0.92),
    "hugo": Perso("Hugo", cheveux="court", couleur_cheveux=(236, 200, 110), accessoire="cravate",
                  couleur_acc=(60, 150, 200)),
    "clara": Perso("Clara", cheveux="long", couleur_cheveux=(34, 26, 30), accessoire="noeud",
                   couleur_acc=(230, 60, 110), taille=0.9),
    "mere": Perso("Mère de Mia", cheveux="chignon", couleur_cheveux=(150, 90, 70), lunettes=True,
                  accessoire="echarpe", couleur_acc=(110, 80, 170)),
    "papy": Perso("Papy", cheveux="chauve", chapeau="chapeau", couleur_chapeau=(90, 110, 160), accessoire="echarpe",
                  couleur_acc=(230, 120, 60), taille=0.92),
    "mamie": Perso("Mamie", cheveux="chignon", couleur_cheveux=(232, 232, 240), accessoire="collier",
                   couleur_acc=(250, 196, 70), taille=0.86),
    "voisine": Perso("Voisine", cheveux="boucles", couleur_cheveux=(120, 60, 40), accessoire="sac",
                     couleur_acc=(90, 180, 120)),
    "voisin": Perso("Voisin", cheveux="touffe", couleur_cheveux=(60, 50, 50), chapeau="bonnet",
                    couleur_chapeau=(220, 90, 60)),
    "gardienne": Perso("Gardienne", cheveux="chignon", couleur_cheveux=(190, 190, 200), lunettes=True,
                       accessoire="tablier", couleur_acc=(250, 236, 220)),
    "bebe": Perso("Bébé", cheveux="touffe", couleur_cheveux=(250, 210, 120), accessoire="collier",
                  couleur_acc=(250, 196, 70), taille=0.42),
}


# ====================================================================== décors sur mesure
class PontNuit(Decor):
    """Pont de pierre la nuit : parapet au premier plan, fleuve noir, reflets de lune et de lampadaires."""

    def __init__(self, pierre=(120, 112, 140), eau=(16, 26, 58), seed=61):
        super().__init__("nuit", seed)
        self.pierre, self.eau = pierre, eau

    def build(self):
        a = self.a
        a[:, :] = grad_v(BW, BH, SKIES["nuit"])
        r = rng(self.seed)
        for _ in range(180):
            add_glow(a, r.uniform(0, BW), r.uniform(0, HORIZON - 200), r.uniform(3, 7), (255, 255, 255), 0.9)
        mx, my = BW * 0.28, 520
        add_glow(a, mx, my, 160, (255, 250, 220), 1.6)
        d = self.canvas()
        d.ellipse([mx - 70, my - 70, mx + 70, my + 70], fill=rgba((255, 250, 225)))
        # ville lointaine sur l'autre rive
        x = -20
        while x < BW:
            w, hh = r.uniform(70, 160), r.uniform(120, 380)
            col = mix((40, 40, 80), (70, 60, 110), r.uniform(0, 1))
            d.rectangle([x, HORIZON - hh, x + w, HORIZON + 10], fill=rgba(col))
            for wy in range(int(HORIZON - hh + 20), HORIZON - 10, 34):
                for wx in range(int(x + 12), int(x + w - 14), 30):
                    if r.uniform(0, 1) < 0.35:
                        d.rectangle([wx, wy, wx + 12, wy + 16], fill=rgba((255, 210, 120)))
            x += w + r.uniform(0, 20)
        # fleuve
        self.flush()
        top = HORIZON + 10
        a[top:] = grad_v(BW, BH - top, [(0, shade(self.eau, 0.5)), (0.4, self.eau), (1, shade(self.eau, -0.4))])
        d = self.canvas()
        for k in range(26):
            y = top + 12 + k * k * 3.2
            ww = 40 + k * 14
            d.line([mx - ww, y, mx + ww, y], fill=rgba((255, 245, 200), 170 - k * 5), width=4 + k // 5)
        for lx in (560, 1120):
            for k in range(14):
                y = top + 20 + k * 40
                d.line([lx - 20 - k * 3, y, lx + 20 + k * 3, y], fill=rgba((255, 200, 120), 150 - k * 9), width=4)
        # tablier du pont (sol où marchent les personnages)
        deck = FAR_Y - 60
        self.flush()
        a[deck:] = grad_v(BW, BH - deck, [(0, shade(self.pierre, -0.35)), (1, shade(self.pierre, -0.05))])
        d = self.canvas()
        y, step = deck, 30
        while y < BH:
            d.line([0, y, BW, y], fill=rgba(shade(self.pierre, -0.45)), width=4)
            step = int(step * 1.25) + 2
            y += step
        # parapet du fond : balustres
        d.rectangle([0, deck - 210, BW, deck - 170], fill=rgba(shade(self.pierre, 0.1)))
        for bx in range(20, BW, 70):
            d.rounded_rectangle([bx, deck - 170, bx + 34, deck], radius=14, fill=rgba(shade(self.pierre, -0.1)))
        d.rectangle([0, deck - 20, BW, deck + 10], fill=rgba(shade(self.pierre, -0.25)))
        # lampadaires
        for lx in (560, 1120):
            self.lamp_post(lx, deck - 10, 0.9)
        self.flush()
        multiply_light(self.a, BW * 0.3, HORIZON, 1800, self.light, 0.3)


class Pouponniere(Interieur):
    """Chambre de pouponnière la nuit : papier peint à lunes, veilleuse, berceau blanc au centre."""

    def build(self):
        super().build()
        L, R, T, B = self.wall
        d = self.canvas()
        r = rng(91)
        for _ in range(40):
            x, y = r.uniform(L + 40, R - 40), r.uniform(T + 60, B - 300)
            rr = r.uniform(12, 22)
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=rgba(shade(self.mur, 0.3)))
            d.ellipse([x - rr + 8, y - rr - 4, x + rr + 8, y + rr - 4], fill=rgba(self.mur))
        # berceau (au sol, profondeur 0.45, au centre)
        fx, fy, s = place(0.5, 0.45)
        self.ground_shadow(fx, fy, 330 * s, 50 * s)
        col = (250, 246, 240)
        d = self.canvas()
        top = fy - 300 * s
        d.rectangle([fx - 300 * s, top, fx + 300 * s, top + 24 * s], fill=rgba(col))
        for k in range(11):
            bx = fx - 290 * s + k * 58 * s
            d.rectangle([bx, top, bx + 14 * s, fy - 60 * s], fill=rgba(shade(col, -0.08)))
        d.rectangle([fx - 300 * s, fy - 80 * s, fx + 300 * s, fy - 50 * s], fill=rgba(shade(col, -0.12)))
        for lx in (-300, 285):
            d.rectangle([fx + lx * s, top - 30 * s, fx + (lx + 18) * s, fy], fill=rgba(shade(col, -0.18)))
        # mobile au-dessus du berceau
        d.line([fx, top - 320 * s, fx, top - 190 * s], fill=rgba((90, 80, 100)), width=5)
        d.line([fx - 150 * s, top - 190 * s, fx + 150 * s, top - 190 * s], fill=rgba((90, 80, 100)), width=5)
        for k, c in enumerate([(255, 200, 90), (140, 200, 255), (255, 150, 190)]):
            xx = fx - 150 * s + k * 150 * s
            d.line([xx, top - 190 * s, xx, top - 120 * s], fill=rgba((90, 80, 100)), width=3)
            self.sphere(xx, top - 100 * s, 26 * s, c, gloss=0.4)
            d = self.canvas()
        self.glow(fx, top - 80 * s, 520, (255, 220, 160), 0.35)


DECORS = {
    "matin": Rue(heure="jour", couleurs=((170, 220, 200), (250, 196, 170), (240, 230, 160), (200, 180, 230)),
                 sol=(190, 180, 175), seed=51),
    "studio": Interieur(mur=(236, 196, 96), sol=(130, 90, 70), plafond=(250, 236, 200), motif_sol="parquet",
                        objets=[("fenetre", 0.22), ("etagere", 0.78), ("lampe", 0.06, 0.6, (255, 200, 140)),
                                ("plante", 0.95, 0.55, (70, 160, 100)), ("tapis", 0.5, 0.4, (70, 130, 170))],
                        heure="soir", lampe_plafond=False),
    "palier": Interieur(mur=(206, 120, 104), sol=(220, 210, 190), plafond=(240, 222, 210), motif_sol="carrelage",
                        objets=[("porte", 0.12, (60, 110, 150)), ("porte", 0.88, (120, 160, 90)),
                                ("horloge", 0.5), ("plante", 0.5, 0.9, (80, 150, 90))], heure="soir"),
    "chez_hugo": Interieur(mur=(110, 120, 170), sol=(90, 70, 70), plafond=(170, 170, 210), motif_sol="moquette",
                           objets=[("porte", 0.5, (170, 60, 60)), ("tableau", 0.12, (240, 170, 90)),
                                   ("lampe", 0.92, 0.7, (255, 190, 120))], heure="nuit"),
    "pont": PontNuit(),
    "ruelle": Rue(heure="nuit", couleurs=((90, 80, 140), (70, 100, 130), (130, 90, 120)), sol=(60, 60, 84),
                  seed=57, pluie_sol=True, enseignes=("POUPONNIÈRE", "BOULANGERIE")),
    "pouponniere": Pouponniere(mur=(246, 206, 214), sol=(170, 150, 190), plafond=(250, 230, 236),
                               motif_sol="moquette", objets=[("fenetre", 0.12), ("guirlande",),
                                                             ("lampe", 0.92, 0.65, (255, 200, 150))],
                               heure="nuit", lampe_plafond=False),
    "verite": Projecteur(couleur=(255, 206, 120), fond=(40, 30, 70)),
}


# ====================================================================== la clé dorée
def _cle_layer(px, lueur=1.0):
    """Clé dorée ancienne, dessinée horizontalement (anneau à gauche), px = longueur."""
    S = 3
    w, h = int(px * 1.25) * S, int(px * 0.62) * S
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    cy = h / 2
    L = px * S
    R = L * 0.19
    x0 = w * 0.1
    gold, dark, light = (250, 196, 70), (170, 110, 30), (255, 240, 170)
    # anneau
    d.ellipse([x0, cy - R, x0 + 2 * R, cy + R], fill=dark)
    d.ellipse([x0 + R * 0.15, cy - R * 0.85, x0 + 1.85 * R, cy + R * 0.85], fill=gold)
    d.ellipse([x0 + R * 0.55, cy - R * 0.42, x0 + 1.45 * R, cy + R * 0.42], fill=(0, 0, 0, 0))
    d.ellipse([x0 + R * 0.35, cy - R * 0.7, x0 + R * 0.9, cy - R * 0.25], fill=light)
    # tige
    t = L * 0.055
    d.rectangle([x0 + 1.9 * R, cy - t, x0 + L, cy + t], fill=dark)
    d.rectangle([x0 + 1.9 * R, cy - t * 0.65, x0 + L - 2, cy + t * 0.2], fill=gold)
    # dents
    xe = x0 + L
    d.rectangle([xe - L * 0.24, cy + t, xe - L * 0.17, cy + t + L * 0.16], fill=dark)
    d.rectangle([xe - L * 0.12, cy + t, xe, cy + t + L * 0.22], fill=dark)
    d.rectangle([xe - L * 0.105, cy + t, xe - L * 0.015, cy + t + L * 0.2], fill=gold)
    d.rectangle([xe - L * 0.23, cy + t, xe - L * 0.18, cy + t + L * 0.14], fill=gold)
    lay = lay.resize((w // S, h // S), Image.LANCZOS)
    if lueur > 0:
        a = lay.split()[3].filter(ImageFilter.GaussianBlur(px * 0.08))
        g = Image.new("RGBA", lay.size, (255, 220, 120, 0))
        g.putalpha(a.point(lambda v: int(min(255, v * 0.9 * lueur))))
        g.alpha_composite(lay)
        lay = g
    return lay


_cache = {}


def cle(x, d, taille=0.92, fx=0.32, fy=0.55, look=1, rot=-25, echelle=1.0, tourne=0.0, lueur=1.0, flotte=True,
        apparait=0.0):
    """Renvoie une fonction dessin : la clé tenue près d'un personnage (position monde x, d)."""

    def dessin(img, t, ctx):
        if t < apparait:
            return
        wx, wy, s = place(x, d)
        h = CHAR_H * s * taille
        px, py = wx + fx * h * look, wy - fy * h
        sx, sy = ctx.w2s(px, py)
        size = int(max(30, 0.3 * h * ctx.zoom * echelle))
        key = (size, lueur)
        lay = _cache.get(key)
        if lay is None:
            lay = _cle_layer(size, lueur)
            _cache[key] = lay
        ang = rot + (tourne * min(1, t / 1.2)) + (math.sin(t * 2.2) * 6 if flotte else 0)
        if look < 0:
            lay2 = lay.transpose(Image.FLIP_LEFT_RIGHT)
            ang = -ang
        else:
            lay2 = lay
        r = lay2.rotate(ang, resample=Image.BICUBIC, expand=True)
        bob = math.sin(t * 3) * size * 0.04 if flotte else 0
        img.alpha_composite(r, (int(sx - r.width / 2), int(sy - r.height / 2 + bob)))

    return dessin


def deux_cles(*fns):
    def dessin(img, t, ctx):
        for f in fns:
            f(img, t, ctx)
    return dessin


# ====================================================================== plans
PLANS = [
    # --- la règle
    Plan("Dans ce monde, à ta naissance, on te donne une *clé*.", "matin", cam="zoom", trans="noir", sfx="whoosh",
         fx=["poussiere"], acteurs=[A("mamie", 0.5, 0.25, pose="tend", face="emerveille", look=1)],
         dessin=cle(0.5, 0.25, 0.86, fx=0.42, fy=0.55, echelle=1.3), cible="mamie"),
    Plan("Elle ouvre la porte de celui qui t'aimera *le plus*.", "palier", cam="moyen", sfx="ding", fx=["coeurs"],
         acteurs=[A("papy", 0.78, 0.55, pose="salue", face="heureux", look=-1),
                  A("mamie", 0.4, 0.45, pose="tend", face="rire", look=1)],
         dessin=cle(0.4, 0.45, 0.86, fx=0.42, fy=0.55, echelle=0.9), cible="mamie"),
    Plan("Tout le monde trouve sa porte. Sauf *Mia*.", "studio", cam="gros", trans="whip", sfx="boum",
         acteurs=[A("mia", 0.5, 0.3, pose="tend", face="triste", look=1, regard=(0.5, -0.2))],
         dessin=cle(0.5, 0.3, 0.92, fx=0.3, fy=0.56, echelle=0.95)),
    Plan("Depuis vingt-cinq ans, sa clé n'ouvre *rien*.", "studio", cam="recul", sfx="tic", compteur=(0, 25, " ANS"),
         couleur_texte=OR,
         acteurs=[A("mia", 0.5, 0.3, pose="assis", face="vide", look=1)]),
    # --- les portes
    Plan("La porte de sa propre mère ? *Bloquée*.", "palier", cam="travelling", trans="whip", sfx="tic",
         acteurs=[A("mia", 0.3, 0.6, pose="tend", face="inquiet", look=-1),
                  A("mere", 0.62, 0.45, pose="bras_croises", face="gene", look=-1)],
         dessin=cle(0.3, 0.6, 0.92, fx=0.42, fy=0.55, look=-1, tourne=-12, echelle=0.9), cible="mia"),
    Plan("Sa mère baisse les yeux. Elle le savait *déjà*.", "palier", cam="reaction", sfx="battement",
         acteurs=[A("mere", 0.62, 0.45, pose="reflechit", face="triste", look=-1, regard=(0, 1))]),
    Plan("Puis Mia rencontre Hugo. Il est *parfait*.", "matin", cam="large", trans="flash", sfx="pop", fx=["coeurs"],
         acteurs=[A("mia", 0.3, 0.3, pose="joie", face="heureux", look=1, saut=True),
                  A("hugo", 0.68, 0.32, pose="salue", face="content", look=-1)], cible="mia"),
    Plan("Un soir, le cœur battant, elle essaie sa porte.", "chez_hugo", cam="plongee_lente", trans="noir",
         sfx="battement",
         acteurs=[A("mia", 0.5, 0.55, pose="tend", face="determine", look=1)],
         dessin=cle(0.5, 0.55, 0.92, fx=0.42, fy=0.55, echelle=1.0)),
    Plan("La clé ne tourne *pas*.", "chez_hugo", cam="tres_gros", sfx="glitch", fx=["tremble"],
         acteurs=[A("mia", 0.5, 0.55, pose="tend>choc", face="choc", look=1, a=0.4)],
         dessin=cle(0.5, 0.55, 0.92, fx=0.42, fy=0.55, tourne=-20, echelle=1.0, flotte=False)),
    Plan("Et la porte s'ouvre. De l'intérieur.", "chez_hugo", cam="moyen", sfx="boum",
         acteurs=[A("mia", 0.3, 0.45, pose="recule", face="peur", look=1),
                  A("hugo", 0.62, 0.62, pose="choc", face="gene", look=-1)], cible="hugo"),
    Plan("Derrière lui, il y a *Clara*. Sa clé ouvre chez Hugo.", "chez_hugo", cam="zoom", sfx="glitch", fx=["rouge"],
         acteurs=[A("hugo", 0.45, 0.62, pose="hausse", face="gene", look=1),
                  A("clara", 0.72, 0.68, pose="tend", face="malicieux", look=-1)],
         dessin=cle(0.72, 0.68, 0.9, fx=0.42, fy=0.55, look=-1, echelle=1.0), cible="clara"),
    Plan("C'est elle qu'il aime. Depuis *des mois*.", "chez_hugo", cam="reaction", sfx="boum",
         fx=["tremble"], acteurs=[A("mia", 0.3, 0.45, pose="mains_tete", face="horreur", look=1, tremble=0.5)]),
    Plan("Dans l'immeuble, on chuchote : personne ne l'aimera *jamais*.", "palier", cam="large", trans="whip",
         sfx="whoosh",
         acteurs=[A("voisine", 0.2, 0.55, pose="montre", face="mefiant", look=1, parle=True),
                  A("voisin", 0.8, 0.55, pose="bras_croises", face="malicieux", look=-1),
                  A("mia", 0.5, 0.25, pose="pleure", face="pleure", look=1)], cible="mia"),
    # --- le pont
    Plan("Cette nuit-là, Mia marche jusqu'au *pont*.", "pont", cam="travelling", trans="noir", sfx="whoosh",
         fx=["noir_blanc"],
         acteurs=[A("mia", 0.1, 0.45, marche=True, vers=(0.5, 0.45), face="vide", look=1)], cible="mia"),
    Plan("Elle tend la clé au-dessus de l'eau *noire*.", "pont", cam="gros", sfx="battement",
         acteurs=[A("mia", 0.5, 0.45, pose="tend", face="pleure", look=1, tremble=0.3)],
         dessin=cle(0.5, 0.45, 0.92, fx=0.42, fy=0.55, echelle=1.0, rot=-60)),
    Plan("Ses doigts s'ouvrent. Et soudain, un *cri*.", "pont", cam="reaction", sfx="boum", fx=["clignote"],
         acteurs=[A("mia", 0.5, 0.45, pose="tend>choc", face="pleure>choc", look=1, a=0.55)]),
    Plan("Un bébé pleure derrière une vieille porte.", "ruelle", cam="zoom", trans="whip", sfx="whoosh",
         fx=["pluie"], acteurs=[A("mia", 0.4, 0.3, court=True, vers=(0.55, 0.45), face="inquiet", look=1)],
         texte_ecran="POUPONNIÈRE", couleur_texte=(180, 220, 255)),
    Plan("Mia hésite. Puis glisse sa clé dans la serrure.", "ruelle", cam="tres_gros", sfx="tic", fx=["pluie"],
         acteurs=[A("mia", 0.55, 0.45, pose="tend", face="inquiet", look=1)],
         dessin=cle(0.55, 0.45, 0.92, fx=0.42, fy=0.55, echelle=1.0, flotte=False)),
    Plan("*Clic*. La porte s'ouvre.", "verite", cam="moyen", trans="flash", sfx="ding", fx=["lumiere"],
         texte_ecran="CLIC", couleur_texte=OR,
         acteurs=[A("mia", 0.5, 0.25, pose="choc", face="emerveille", look=1, aura=OR)],
         dessin=cle(0.5, 0.25, 0.92, fx=0.42, fy=0.55, echelle=1.2, tourne=90, lueur=1.4, flotte=False)),
    # --- la pouponnière
    Plan("Dans un berceau, une petite fille, abandonnée ce *matin*.", "pouponniere", cam="zoom", trans="noir",
         sfx="battement", fx=["poussiere"],
         acteurs=[A("bebe", 0.5, 0.48, pose="assis", face="pleure", look=-1),
                  A("mia", 0.36, 0.55, pose="debout", face="choc", look=1)], cible="bebe"),
    Plan("Autour de son cou, une clé *toute neuve*.", "pouponniere", cam="gros", sfx="ding",
         acteurs=[A("bebe", 0.5, 0.48, pose="assis", face="emerveille", look=-1, regard=(-0.5, -0.3))],
         dessin=cle(0.5, 0.48, 0.42, fx=0.05, fy=0.2, echelle=1.3, rot=-90, lueur=1.3)),
    Plan("Le bébé tend les bras vers Mia. Et *sourit*.", "pouponniere", cam="reaction", fx=["coeurs"],
         acteurs=[A("bebe", 0.5, 0.48, pose="joie", face="rire", look=-1)], cible="bebe"),
    Plan("Mia la ramène chez elle. La petite clé ouvre *sa* porte.", "palier", cam="travelling", trans="whip",
         sfx="ding", fx=["lumiere"],
         acteurs=[A("mia", 0.72, 0.6, pose="tend", face="heureux", look=1, aura=(255, 220, 150))],
         dessin=cle(0.72, 0.6, 0.92, fx=0.42, fy=0.55, echelle=0.7, tourne=90, lueur=1.3), cible="mia"),
    Plan("Celle qui l'aimerait le plus n'était pas encore *née*.", "verite", cam="zoom", sfx="boum",
         fx=["poussiere"], texte_ecran="PAS ENCORE NÉE", couleur_texte=OR,
         acteurs=[A("mia", 0.42, 0.3, pose="tend", face="pleure", look=1),
                  A("bebe", 0.58, 0.3, pose="joie", face="heureux", look=-1, aura=(255, 220, 150))],
         cible="bebe"),
    Plan("Et toi, ta clé ouvrirait *quelle* porte ?", "studio", cam="moyen", trans="zoom", sfx="pop",
         texte_ecran="ET TOI ?", couleur_texte=JAUNE,
         acteurs=[A("mia", 0.5, 0.3, pose="montre", face="malicieux", look=1, regard=(0.6, 0))],
         dessin=cle(0.5, 0.3, 0.92, fx=-0.35, fy=0.62, look=1, echelle=0.9)),
]

META = {
    "title": "Dans ce monde #4 : La Clé",
    "file": "DansCeMonde-004-LaCle.mp4",
    "voice": "Orus",
    "musique": "mystere",
    "tiktok_title": "Dans ce monde, une clé ouvre ton âme sœur 🔑",
    "caption": ("Dans ce monde, à ta naissance, on te donne une clé : elle ouvre la porte de celui qui t'aimera "
                "le plus… Celle de Mia n'a jamais rien ouvert. Et toi, ta clé ouvrirait quelle porte ? 🔑 "
                "Dis-le en commentaire. #danscemonde #histoire #animation #stickman #storytime #fyp"),
}
