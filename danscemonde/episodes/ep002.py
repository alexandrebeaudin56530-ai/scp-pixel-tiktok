"""Dans ce monde... #2 : « L'Ombre volée ».
Règle : si tu fais du mal à quelqu'un, ton ombre t'abandonne pour toujours.
Twist : Noé, né sans ombre et traité de maudit, découvre que sa mère, qui le défend, porte son ombre d'enfant :
elle avait perdu la sienne et a volé celle de son fils à sa naissance.
"""
import math
from PIL import ImageDraw
from stick import Perso
from decors import Decor, Interieur, Rue, Projecteur, SKIES
from core import BW, BH, HORIZON, VPX, FAR_Y, grad_v, add_glow, multiply_light, rgba, shade, mix, rng, W, H
from film import Plan, A

OMBRE = (30, 24, 44)


class SansOmbre(Perso):
    """Noé : aucune ombre au sol, jamais."""

    def draw(self, *a, **k):
        k["shadow"] = False
        return super().draw(*a, **k)


def ombre_de(nom, **kw):
    """Silhouette d'ombre vivante : tout est sombre sauf les yeux."""
    kw.setdefault("couleur_cheveux", OMBRE)
    return Perso(nom, peau=OMBRE, trait=OMBRE, couleur_acc=OMBRE, couleur_chapeau=OMBRE, **kw)


CAST = {
    "noe": SansOmbre("Noé", cheveux="boucles", couleur_cheveux=(214, 112, 48), accessoire="echarpe",
                     couleur_acc=(80, 170, 130), taille=0.74),
    "mere": Perso("Mère", cheveux="long", couleur_cheveux=(46, 32, 40), accessoire="tablier",
                  couleur_acc=(130, 95, 180)),
    "homme": Perso("Homme", cheveux="chauve", chapeau="chapeau", couleur_chapeau=(120, 80, 50), accessoire="cravate",
                   couleur_acc=(190, 60, 60)),
    "boulangere": Perso("Boulangère", cheveux="chignon", couleur_cheveux=(235, 200, 120), accessoire="tablier",
                        couleur_acc=(245, 245, 240)),
    "vieux": Perso("Vieux", cheveux="touffe", couleur_cheveux=(220, 220, 225), lunettes=True, accessoire="echarpe",
                   couleur_acc=(70, 90, 160), taille=0.92),
    "gamin1": Perso("Gamin", cheveux="pic", couleur_cheveux=(50, 40, 35), chapeau="casquette",
                    couleur_chapeau=(60, 120, 210), taille=0.72),
    "gamin2": Perso("Gamine", cheveux="queue", couleur_cheveux=(150, 60, 40), accessoire="noeud",
                    couleur_acc=(240, 90, 150), taille=0.7),
    # les ombres
    "ombre_homme": ombre_de("Ombre de l'homme", cheveux="chauve", chapeau="chapeau"),
    "ombre_boul": ombre_de("Ombre de la boulangère", cheveux="chignon"),
    "ombre_vieux": ombre_de("Ombre du vieux", cheveux="touffe", taille=0.92),
    "ombre_mere": ombre_de("Ombre de la mère", cheveux="long"),
    "ombre_noe": ombre_de("Ombre de Noé", cheveux="boucles", taille=0.74),
}


class MurCouchant(Decor):
    """Ruelle au soleil couchant : long mur de crépi ocre où les ombres se projettent, pavés, lanternes."""

    def __init__(self, mur=(236, 160, 96), pave=(176, 118, 92), volets=(70, 130, 170), seed=31):
        super().__init__("soir", seed)
        self.mur, self.pave, self.volets = mur, pave, volets

    def build(self):
        a = self.a
        a[:, :] = grad_v(BW, BH, [(0, (90, 60, 140)), (0.18, (235, 110, 120)), (0.3, (255, 175, 110)), (1, (255, 200, 140))])
        add_glow(a, BW * 0.85, 520, 420, (255, 210, 140), 1.2)
        top, base = 640, FAR_Y + 40
        mur = self.mur
        a[top:base] = grad_v(BW, base - top, [(0, shade(mur, -0.12)), (0.5, mur), (1, shade(mur, 0.08))])
        a[base:] = grad_v(BW, BH - base, [(0, shade(self.pave, -0.2)), (1, shade(self.pave, 0.12))])
        d = self.canvas()
        # tuiles en haut du mur
        d.rectangle([0, top - 46, BW, top + 10], fill=rgba((180, 80, 60)))
        for x in range(-20, BW + 40, 70):
            d.ellipse([x, top - 70, x + 76, top - 20], fill=rgba((200, 95, 70)))
        # crépi : taches douces
        r = rng(self.seed)
        for _ in range(140):
            x, y, rr = r.uniform(0, BW), r.uniform(top + 30, base - 30), r.uniform(8, 34)
            d.ellipse([x - rr, y - rr * 0.6, x + rr, y + rr * 0.6], fill=rgba(shade(mur, r.uniform(-0.07, 0.05))))
        # fenêtres à volets
        for cx in (300, 1320):
            self.window(cx - 120, 820, cx + 120, 1160, heure="soir", frame=(250, 236, 214), curtains=None)
            d = self.canvas()
            for sx in (-1, 1):
                x0 = cx + sx * 135
                d.rectangle([min(x0, x0 + sx * 110), 810, max(x0, x0 + sx * 110), 1170], fill=rgba(self.volets))
                for yy in range(830, 1160, 34):
                    d.line([min(x0, x0 + sx * 110) + 10, yy, max(x0, x0 + sx * 110) - 10, yy],
                           fill=rgba(shade(self.volets, -0.2)), width=5)
            d.rectangle([cx - 150, 1170, cx + 150, 1200], fill=rgba((200, 120, 90)))
            for k in range(4):
                self.sphere(cx - 105 + k * 70, 1160, 34, (230, 80, 100) if k % 2 else (250, 200, 80), gloss=0.2)
        # porte bleue au centre
        d = self.canvas()
        d.rounded_rectangle([VPX - 150, base - 700, VPX + 150, base], radius=140, fill=rgba(shade(self.volets, -0.25)))
        d.rounded_rectangle([VPX - 125, base - 675, VPX + 125, base], radius=120, fill=rgba(self.volets))
        d.ellipse([VPX + 70, base - 360, VPX + 100, base - 330], fill=rgba((245, 200, 90)))
        # pavés
        y, step, row = base + 10, 34, 0
        while y < BH:
            off = (row % 2) * step
            x = -off
            while x < BW:
                d.rounded_rectangle([x + 4, y + 4, x + step * 2 - 4, y + step - 4], radius=step * 0.3,
                                    fill=rgba(shade(self.pave, r.uniform(-0.12, 0.08))))
                x += step * 2
            y += step
            step = int(step * 1.12) + 1
            row += 1
        # lanternes
        for lx in (560, 1060):
            d = self.canvas()
            d.line([lx, top + 20, lx, top + 140], fill=rgba((50, 40, 50)), width=8)
            d.rounded_rectangle([lx - 34, top + 140, lx + 34, top + 240], radius=10, fill=rgba((255, 215, 140)),
                                outline=rgba((50, 40, 50)), width=6)
            self.glow(lx, top + 190, 200, (255, 200, 120), 0.6)
            self.glows.append((lx, top + 190, 60, (255, 200, 120)))
        self.flush()
        # rai de soleil rasant (lumière chaude venant de la droite)
        self.soft(lambda dd: dd.polygon([(BW, top), (BW, base + 300), (0, base + 500), (0, base - 200)],
                                        fill=(255, 190, 110, 60)), blur=60)
        multiply_light(self.a, BW * 0.8, HORIZON, 1700, self.light, 0.3)


def cailloux(img, t, ctx):
    d = ImageDraw.Draw(img, "RGBA")
    for i in range(6):
        p = (t * 1.3 + i * 0.17) % 1.0
        x = W * (0.2 + 0.55 * p)
        y = H * (0.5 - 0.18 * math.sin(p * math.pi)) + i * 18
        r = 18 + (i % 3) * 6
        d.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], fill=(120, 110, 115, 255), outline=(60, 50, 60, 255), width=4)


DECORS = {
    "place": Rue(heure="jour", couleurs=((246, 204, 120), (232, 140, 98), (140, 190, 168), (250, 228, 186)),
                 sol=(178, 144, 122), seed=21),
    "maison": Interieur(mur=(150, 182, 150), sol=(118, 80, 60), plafond=(236, 226, 206), objets=[
        ("fenetre", 0.22), ("etagere", 0.78), ("horloge", 0.5), ("lampe", 0.06, 0.6, (255, 190, 120)),
        ("table", 0.62, 0.62, (176, 118, 80)), ("tapis", 0.45, 0.35, (110, 70, 140)), ("plante", 0.94, 0.62)],
        heure="nuit"),
    "mur": MurCouchant(),
    "aveu": Projecteur(couleur=(170, 200, 255), fond=(22, 26, 58)),
}

PLANS = [
    # --- la règle
    Plan("Dans ce monde, si tu fais du mal à quelqu'un...", "place", cam="zoom", trans="noir", sfx="whoosh",
         acteurs=[A("homme", 0.42, 0.3, pose="tend", face="colere", look=1),
                  A("ombre_homme", 0.3, 0.5, pose="tend", face="colere", look=1, opacite=0.8),
                  A("gamin2", 0.66, 0.28, pose="debout>effondre", face="choc>pleure", look=-1, a=0.4)],
         cible="homme"),
    Plan("ton *ombre* t'abandonne. Pour toujours.", "place", cam="moyen", sfx="glitch", fx=["tremble"],
         acteurs=[A("homme", 0.5, 0.3, pose="choc", face="horreur", look=-1),
                  A("ombre_homme", 0.38, 0.5, marche=True, vers=(0.02, 0.55), look=-1, face="malicieux",
                    opacite=0.8, disparait=0.75)], cible="homme"),
    Plan("Ici, chacun surveille l'ombre des autres.", "place", cam="travelling", trans="whip", sfx="whoosh",
         acteurs=[A("boulangere", 0.2, 0.4, face="mefiant", look=1), A("ombre_boul", 0.12, 0.6, opacite=0.75),
                  A("vieux", 0.55, 0.45, face="mefiant", look=-1, regard=(-0.5, 0.5)),
                  A("ombre_vieux", 0.47, 0.65, opacite=0.75, look=-1),
                  A("homme", 0.85, 0.35, face="gene", look=-1, pose="bras_croises")], cible="vieux"),
    Plan("Noé, dix ans, est né *sans ombre*.", "place", cam="gros", trans="flash", sfx="boum", fx=["poussiere"],
         acteurs=[A("noe", 0.5, 0.25, face="triste", look=1, regard=(0, 1))]),
    Plan("Au village, on l'appelle le *maudit*.", "place", cam="large", sfx="battement",
         acteurs=[A("boulangere", 0.15, 0.45, pose="montre", face="colere", look=1),
                  A("vieux", 0.85, 0.45, pose="montre", face="mefiant", look=-1),
                  A("homme", 0.7, 0.6, pose="bras_croises", face="colere", look=-1),
                  A("noe", 0.48, 0.25, pose="peur", face="peur", etiquette="MAUDIT", couleur_etiquette=(255, 80, 80))],
         cible="noe"),
    Plan("Les enfants lui jettent des cailloux en criant.", "place", cam="travelling", trans="whip", sfx="whoosh",
         dessin=cailloux,
         acteurs=[A("gamin1", 0.18, 0.3, pose="tend", face="malicieux", look=1),
                  A("gamin2", 0.3, 0.38, pose="montre", face="rire", look=1),
                  A("noe", 0.78, 0.28, pose="peur", face="peur", look=-1, tremble=0.5)], cible="noe"),
    Plan("Qu'est-ce que tu as fait, *monstre* ?", "place", cam="tres_gros", sfx="boum", fx=["rouge"],
         acteurs=[A("gamin1", 0.4, 0.3, pose="montre", face="colere", look=1, parle=True)]),
    Plan("Mais Noé n'a jamais fait de mal à personne.", "place", cam="recul", trans="whip", fx=["noir_blanc"],
         acteurs=[A("noe", 0.5, 0.3, pose="assis", face="pleure", look=1)]),
    # --- la mère
    Plan("Une seule personne le défend : sa *mère*.", "maison", cam="moyen", trans="noir", sfx="ding",
         acteurs=[A("mere", 0.62, 0.4, pose="salue", face="heureux", look=-1),
                  A("noe", 0.36, 0.32, pose="debout", face="soulage", look=1)], cible="mere"),
    Plan("Elle le serre fort : ce n'est pas ta faute.", "maison", cam="gros", fx=["coeurs"],
         acteurs=[A("mere", 0.56, 0.4, pose="donne", face="soulage", look=-1, parle=True),
                  A("noe", 0.42, 0.34, pose="tend", face="heureux", look=1)], cible="mere"),
    Plan("Bizarrement, elle ne sort *jamais* au soleil.", "maison", cam="plongee_lente", sfx="tic",
         acteurs=[A("mere", 0.3, 0.55, pose="reflechit", face="inquiet", look=-1, regard=(-0.6, -0.3)),
                  A("noe", 0.62, 0.4, pose="attente", face="mefiant", look=-1)], cible="mere"),
    # --- la révélation
    Plan("Mais un soir, le soleil couchant les surprend dehors.", "mur", cam="large", trans="flash", sfx="whoosh",
         acteurs=[A("mere", 0.2, 0.3, marche=True, vers=(0.5, 0.3), face="inquiet", look=1),
                  A("ombre_noe", 0.08, 0.7, marche=True, vers=(0.38, 0.7), face="neutre", look=1, opacite=0.85),
                  A("noe", 0.4, 0.22, marche=True, vers=(0.72, 0.22), face="content", look=1)], cible="mere"),
    Plan("Noé voit l'ombre de sa mère sur le mur.", "mur", cam="zoom", sfx="battement",
         acteurs=[A("noe", 0.82, 0.22, face="content>choc", look=-1, a=0.4),
                  A("mere", 0.56, 0.3, face="inquiet", look=1),
                  A("ombre_noe", 0.26, 0.62, face="neutre", look=1, opacite=0.85)], cible="ombre_noe"),
    Plan("Elle est *petite*. Beaucoup trop petite.", "mur", cam="moyen", sfx="tic",
         acteurs=[A("mere", 0.58, 0.55, face="peur", look=-1, pose="recule"),
                  A("ombre_noe", 0.4, 0.62, face="neutre", look=1, opacite=0.85)], cible="ombre_noe"),
    Plan("C'est l'ombre d'un *enfant*.", "mur", cam="reaction", sfx="boum", fx=["tremble"],
         acteurs=[A("noe", 0.6, 0.22, pose="choc", face="horreur", look=-1)]),
    Plan("Et elle fait *coucou* à Noé.", "mur", cam="gros", sfx="pop", fx=["poussiere"],
         acteurs=[A("ombre_noe", 0.45, 0.62, pose="salue", face="content", look=1, opacite=0.9)]),
    Plan("Sa mère tombe à genoux, en larmes.", "mur", cam="recul", trans="zoom", sfx="boum",
         acteurs=[A("mere", 0.5, 0.3, pose="genoux", face="pleure", look=1),
                  A("ombre_noe", 0.36, 0.66, pose="attente", face="triste", look=1, opacite=0.85),
                  A("noe", 0.8, 0.24, pose="recule", face="choc", look=-1)], cible="mere"),
    # --- l'aveu
    Plan("Il y a dix ans, j'ai fait une chose *terrible*.", "aveu", cam="tres_gros", trans="noir", sfx="battement",
         acteurs=[A("mere", 0.5, 0.3, pose="supplie", face="pleure", look=1, parle=True)]),
    Plan("Mon ombre est partie. J'avais peur d'être *chassée*.", "place", cam="large", trans="flash", sfx="glitch",
         fx=["sepia"], acteurs=[A("mere", 0.45, 0.3, pose="mains_tete", face="horreur", look=-1),
                                A("ombre_mere", 0.35, 0.5, marche=True, vers=(0.0, 0.55), look=-1, opacite=0.8,
                                  disparait=0.7),
                                A("vieux", 0.85, 0.55, face="mefiant", look=-1)], cible="mere"),
    Plan("Alors à ta naissance, j'ai pris la *tienne*.", "maison", cam="zoom", sfx="glitch", fx=["sepia", "clignote"],
         acteurs=[A("mere", 0.62, 0.35, pose="tend", face="determine", look=-1),
                  A("ombre_noe", 0.3, 0.45, vers=(0.5, 0.4), face="peur", look=1, opacite=0.85, taille=0.5)],
         cible="mere"),
    Plan("Depuis dix ans, Noé paie pour sa *mère*.", "mur", cam="gros", trans="noir", texte_ecran="10 ANS",
         fx=["rouge"], sfx="boum", acteurs=[A("noe", 0.55, 0.24, pose="pleure", face="pleure", look=-1)]),
    Plan("L'ombre lui tend la main. Il peut la *reprendre*.", "mur", cam="moyen", sfx="ding", fx=["lumiere"],
         acteurs=[A("ombre_noe", 0.36, 0.6, pose="tend", face="content", look=1, opacite=0.9, aura=(140, 170, 255)),
                  A("noe", 0.66, 0.26, pose="tend", face="choc", look=-1, aura=(255, 210, 140))], cible="noe"),
    Plan("Mais alors, tout le village *saura*.", "mur", cam="large", sfx="battement", fx=["tremble"],
         acteurs=[A("boulangere", 0.12, 0.75, face="mefiant", look=1), A("homme", 0.88, 0.75, face="mefiant", look=-1),
                  A("vieux", 0.25, 0.85, face="choc", look=1),
                  A("mere", 0.35, 0.32, pose="supplie", face="pleure", look=1),
                  A("noe", 0.68, 0.24, pose="reflechit", face="inquiet", look=-1)], cible="noe"),
    Plan("Et toi, tu reprends ton ombre, ou tu la *laisses* ?", "mur", cam="moyen", texte_ecran="ET TOI ?",
         couleur_texte=(255, 214, 64), sfx="pop",
         acteurs=[A("noe", 0.55, 0.24, pose="montre", face="mefiant", look=1, regard=(0.6, 0)),
                  A("ombre_noe", 0.34, 0.6, pose="tend", face="triste", look=1, opacite=0.85)], cible="noe"),
]

META = {
    "title": "Dans ce monde #2 : L'Ombre volée",
    "file": "DansCeMonde-002-LOmbreVolee.mp4",
    "voice": "Orus",
    "musique": "mystere",
    "tiktok_title": "Dans ce monde, ton ombre te quitte 🌑",
    "caption": ("Dans ce monde, si tu fais du mal à quelqu'un, ton ombre t'abandonne pour toujours… "
                "Et Noé est né sans ombre. Toi, tu reprends ton ombre ou tu la laisses à ta mère ? 👀 "
                "Dis-le en commentaire. #danscemonde #histoire #animation #stickman #storytime #fyp"),
}
