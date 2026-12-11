"""Dans ce monde... #3 : « Le Premier Ennemi ».
Règle : un chiffre flotte au-dessus de ta tête et compte les gens qui te détestent en secret.
Twist : Lina, toujours à zéro, voit un matin un « 1 ». Elle accuse tout le monde (et son chiffre explose),
mais le tout premier qui la détestait, c'était elle-même, depuis sa mauvaise note.
"""
import math
from PIL import ImageDraw
from stick import Perso
from decors import Interieur, Exterieur, Projecteur
from core import BW, VPX, grad_v, rgba, shade, mix, rng
from film import Plan, A

VERT = (90, 225, 120)
ROUGE = (255, 70, 70)

LINA = dict(cheveux="boucles", couleur_cheveux=(52, 32, 30), accessoire="noeud", couleur_acc=(255, 190, 40), taille=0.8)
CAST = {
    "lina": Perso("Lina", **LINA),
    "reflet": Perso("Reflet de Lina", **LINA),
    "zoe": Perso("Zoé", cheveux="queue", couleur_cheveux=(240, 200, 90), accessoire="sac", couleur_acc=(80, 170, 230),
                 taille=0.8),
    "frere": Perso("Tom", cheveux="pic", couleur_cheveux=(120, 70, 40), chapeau="casquette",
                   couleur_chapeau=(240, 120, 40), taille=0.9),
    "mere": Perso("Mère", cheveux="chignon", couleur_cheveux=(90, 50, 40), accessoire="collier",
                  couleur_acc=(60, 170, 160)),
    "pere": Perso("Père", cheveux="court", couleur_cheveux=(40, 34, 34), lunettes=True, accessoire="cravate",
                  couleur_acc=(200, 80, 60)),
    "prof": Perso("Prof", cheveux="chauve", lunettes=True, accessoire="cravate", couleur_acc=(120, 60, 160)),
    "voisin": Perso("Voisin", cheveux="touffe", couleur_cheveux=(200, 200, 205), chapeau="chapeau",
                    couleur_chapeau=(70, 110, 80), accessoire="echarpe", couleur_acc=(200, 60, 60)),
    "passante": Perso("Passante", cheveux="long", couleur_cheveux=(200, 90, 50), accessoire="sac",
                      couleur_acc=(240, 120, 170)),
    "eleve1": Perso("Élève", cheveux="meche", couleur_cheveux=(40, 30, 60), chapeau="bonnet",
                    couleur_chapeau=(90, 200, 160), taille=0.8),
    "eleve2": Perso("Élève 2", cheveux="queue", couleur_cheveux=(30, 24, 24), accessoire="noeud",
                    couleur_acc=(160, 90, 220), taille=0.78),
}


class ChambreMiroir(Interieur):
    """Chambre lavande à la tombée de la nuit : papier peint étoilé, guirlande, grand miroir sur pied au fond."""

    def build(self):
        super().build()
        L, R, T, B = self.wall
        d = self.canvas()
        # petites étoiles du papier peint
        r = rng(77)
        for _ in range(70):
            x, y = r.uniform(L + 20, R - 20), r.uniform(T + 40, B - 80)
            if abs(x - VPX) < 230:
                continue
            s = r.uniform(6, 12)
            d.polygon([(x, y - s), (x + s * 0.3, y - s * 0.3), (x + s, y), (x + s * 0.3, y + s * 0.3), (x, y + s),
                       (x - s * 0.3, y + s * 0.3), (x - s, y), (x - s * 0.3, y - s * 0.3)],
                      fill=rgba(shade(self.mur, 0.35)))
        # grand miroir ovale sur pied
        cx, top, bot = VPX, 1150, 1610
        self.ground_shadow(cx, 1600, 230, 34)
        d = self.canvas()
        for sx in (-1, 1):
            d.line([cx + sx * 120, bot - 60, cx + sx * 190, 1612], fill=rgba((150, 100, 50)), width=16)
        d.ellipse([cx - 205, top - 20, cx + 205, bot + 10], fill=rgba((214, 160, 70)))
        d.ellipse([cx - 188, top - 4, cx + 188, bot - 6], fill=rgba((150, 100, 50)))
        self.flush()
        glass = grad_v(352, int(bot - top - 22), [(0, (150, 160, 200)), (0.6, (110, 110, 160)), (1, (80, 76, 120))])
        from PIL import Image
        import numpy as np
        mask = Image.new("L", (352, glass.shape[0]), 0)
        ImageDraw.Draw(mask).ellipse([0, 0, 351, glass.shape[0] - 1], fill=255)
        m = np.array(mask, np.float32)[:, :, None] / 255
        y0, x0 = int(top + 8), int(cx - 176)
        zone = self.a[y0:y0 + glass.shape[0], x0:x0 + 352]
        self.a[y0:y0 + glass.shape[0], x0:x0 + 352] = zone * (1 - m) + glass * m
        self.soft(lambda dd: (dd.polygon([(cx - 120, top + 60), (cx - 60, top + 30), (cx - 150, bot - 120),
                                          (cx - 175, bot - 200)], fill=(255, 255, 255, 70)),
                              dd.polygon([(cx + 40, top + 40), (cx + 70, top + 50), (cx - 40, bot - 60),
                                          (cx - 70, bot - 80)], fill=(255, 255, 255, 40))), blur=10)
        self.glow(cx, top + 140, 260, (200, 210, 255), 0.25)


DECORS = {
    "parc": Exterieur("parc", heure="soir", herbe=(140, 190, 100), seed=23,
                      objets=[("banc", 0.2, 0.55, (90, 120, 170)), ("lampadaire", 0.85, 0.45)]),
    "salon": Interieur(mur=(96, 166, 172), sol=(226, 204, 170), plafond=(240, 232, 214), motif_sol="carrelage",
                       objets=[("fenetre", 0.2), ("tableau", 0.62, (250, 170, 90)), ("horloge", 0.88),
                               ("canape", 0.55, 0.8, (240, 120, 100)), ("plante", 0.06, 0.6, (70, 170, 110)),
                               ("tapis", 0.5, 0.4, (250, 210, 90)), ("guirlande",)], heure="jour"),
    "chambre": ChambreMiroir(mur=(186, 160, 220), sol=(120, 86, 110), plafond=(220, 205, 235), motif_sol="moquette",
                             objets=[("lit", 0.12, 0.72, (250, 150, 180)), ("lampe", 0.93, 0.62, (255, 190, 130)),
                                     ("fenetre", 0.12)], heure="nuit", lampe_plafond=False),
    "classe": Interieur(mur=(244, 232, 186), sol=(150, 170, 200), plafond=(250, 246, 232), motif_sol="carrelage",
                        objets=[("ecran", 0.5), ("fenetre", 0.08), ("fenetre", 0.92), ("horloge", 0.5),
                                ("bureau", 0.25, 0.7, (180, 130, 80)), ("bureau", 0.78, 0.7, (180, 130, 80)),
                                ("plante", 0.95, 0.55, (90, 180, 90))], heure="jour"),
    "cour": Exterieur("campagne", heure="jour", herbe=(160, 200, 110), seed=41, arbres=4,
                      objets=[("arbre", 0.12, 0.7, (230, 150, 70)), ("banc", 0.8, 0.6, (200, 80, 80))]),
    "verite": Projecteur(couleur=(255, 130, 150), fond=(46, 14, 48)),
}


def copie(img, t, ctx):
    """Copie d'examen avec un énorme 4/20 rouge, qui tombe en tournant."""
    from core import font, W, H
    d = ImageDraw.Draw(img, "RGBA")
    k = min(1, t / 0.5)
    cx, cy = W * 0.66, H * (0.2 + 0.04 * k)
    ang = math.radians(-8 + 14 * k)
    w, h = 330, 420
    pts = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    rot = [(cx + x * math.cos(ang) - y * math.sin(ang), cy + x * math.sin(ang) + y * math.cos(ang)) for x, y in pts]
    d.polygon([(x + 14, y + 18) for x, y in rot], fill=(0, 0, 0, 90))
    d.polygon(rot, fill=(252, 250, 240, 255), outline=(120, 120, 140, 255))
    for i in range(7):
        yy = -h / 2 + 150 + i * 42
        a = (cx + (-w / 2 + 40) * math.cos(ang) - yy * math.sin(ang), cy + (-w / 2 + 40) * math.sin(ang) + yy * math.cos(ang))
        b = (cx + (w / 2 - 40) * math.cos(ang) - yy * math.sin(ang), cy + (w / 2 - 40) * math.sin(ang) + yy * math.cos(ang))
        d.line([a, b], fill=(150, 180, 220, 255), width=4)
    f = font(150)
    txt = "4/20"
    tw = d.textlength(txt, font=f)
    d.text((cx - tw / 2, cy - h / 2 + 10), txt, font=f, fill=(220, 30, 40, 255))
    d.ellipse([cx - tw / 2 - 30, cy - h / 2 + 20, cx + tw / 2 + 30, cy - h / 2 + 200], outline=(220, 30, 40, 255),
              width=8)


PLANS = [
    # --- la règle
    Plan("Dans ce monde, un *chiffre* flotte au-dessus de ta tête.", "parc", cam="zoom", trans="noir", sfx="whoosh",
         acteurs=[A("passante", 0.2, 0.5, marche=True, vers=(0.34, 0.5), face="content", etiquette="0",
                    couleur_etiquette=VERT),
                  A("voisin", 0.62, 0.25, face="gene", look=-1, etiquette="12", couleur_etiquette=ROUGE)],
         cible="voisin"),
    Plan("Il compte les gens qui te *détestent* en secret.", "parc", cam="moyen", sfx="glitch", fx=["tremble"],
         acteurs=[A("voisin", 0.62, 0.25, pose="mains_tete", face="horreur", look=-1, etiquette="12",
                    couleur_etiquette=ROUGE),
                  A("passante", 0.35, 0.45, pose="montre", face="mefiant", look=1, etiquette="0",
                    couleur_etiquette=VERT)], cible="voisin"),
    Plan("Lina, douze ans, a toujours eu *zéro*.", "salon", cam="gros", trans="whip", sfx="ding", fx=["poussiere"],
         acteurs=[A("lina", 0.5, 0.25, pose="triomphe", face="fier", look=1, etiquette="0", couleur_etiquette=VERT)]),
    Plan("Zéro. La fierté de toute sa famille.", "salon", cam="large", sfx="pop", fx=["confettis"],
         acteurs=[A("pere", 0.2, 0.45, pose="joie", face="rire", look=1, etiquette="2", couleur_etiquette=ROUGE),
                  A("mere", 0.8, 0.45, pose="joie", face="heureux", look=-1, etiquette="1", couleur_etiquette=ROUGE),
                  A("lina", 0.5, 0.25, pose="salue", face="rire", look=1, saut=True, etiquette="0",
                    couleur_etiquette=VERT)], cible="lina"),
    # --- le 1
    Plan("Mais un matin, devant son miroir, elle se *fige*.", "chambre", cam="travelling", trans="flash", sfx="tic",
         acteurs=[A("lina", 0.78, 0.3, pose="debout", face="endormi>choc", look=-1, a=0.6),
                  A("reflet", 0.5, 0.92, face="endormi>choc", look=1, a=0.6, opacite=0.8)], cible="lina"),
    Plan("Au-dessus de sa tête, il y a un *1*.", "chambre", cam="reaction", sfx="boum", fx=["rouge"],
         acteurs=[A("lina", 0.78, 0.3, pose="choc", face="horreur", look=-1, etiquette="1", couleur_etiquette=ROUGE)]),
    Plan("Quelqu'un la déteste. Mais *qui* ?", "chambre", cam="plongee_lente", sfx="battement",
         acteurs=[A("lina", 0.6, 0.35, pose="mains_tete", face="peur", look=-1, tremble=0.5, etiquette="1",
                    couleur_etiquette=ROUGE)]),
    Plan("Pourtant hier, rien de grave. Juste une *mauvaise note*.", "classe", cam="moyen", trans="whip",
         sfx="whoosh", dessin=copie,
         acteurs=[A("prof", 0.3, 0.45, pose="donne", face="mefiant", look=1),
                  A("lina", 0.68, 0.3, pose="debout>effondre", face="choc>triste", look=-1, a=0.5)], cible="lina"),
    # --- l'enquête
    Plan("Lina mène l'enquête. D'abord, Zoé, sa meilleure amie.", "cour", cam="large", trans="flash", sfx="whoosh",
         acteurs=[A("lina", 0.15, 0.3, marche=True, vers=(0.38, 0.3), face="determine", look=1, etiquette="1",
                    couleur_etiquette=ROUGE),
                  A("zoe", 0.7, 0.3, pose="salue", face="content", look=-1, etiquette="0", couleur_etiquette=VERT)],
         cible="lina"),
    Plan("C'est toi ! Tu es *jalouse* de moi !", "cour", cam="tres_gros", sfx="boum", fx=["tremble"],
         acteurs=[A("lina", 0.38, 0.3, pose="montre", face="colere", look=1, parle=True)]),
    Plan("Zoé part en larmes. Le chiffre passe à *2*.", "cour", cam="recul", sfx="glitch",
         acteurs=[A("zoe", 0.7, 0.3, marche=True, vers=(1.05, 0.35), face="pleure", look=1),
                  A("lina", 0.38, 0.3, pose="choc", face="choc", look=1, etiquette="2", couleur_etiquette=ROUGE)],
         cible="lina"),
    Plan("Puis son grand frère, qui se moque toujours d'elle.", "salon", cam="travelling", trans="whip", sfx="whoosh",
         acteurs=[A("frere", 0.3, 0.35, pose="bras_croises", face="malicieux", look=1, etiquette="0",
                    couleur_etiquette=VERT),
                  A("lina", 0.7, 0.3, pose="montre", face="colere", look=-1, parle=True, etiquette="2",
                    couleur_etiquette=ROUGE)], cible="frere"),
    Plan("Elle l'accuse devant tout le monde. *3*.", "salon", cam="gros", sfx="boum", fx=["rouge"],
         acteurs=[A("frere", 0.3, 0.35, pose="recule", face="colere", look=1, etiquette="1",
                    couleur_etiquette=ROUGE),
                  A("lina", 0.7, 0.3, face="mefiant", look=-1, etiquette="3", couleur_etiquette=ROUGE)],
         cible="lina"),
    Plan("À l'école, la rumeur court : Lina accuse tous ses amis.", "classe", cam="large", trans="flash",
         sfx="whoosh",
         acteurs=[A("eleve1", 0.2, 0.55, pose="montre", face="mefiant", look=1, parle=True),
                  A("eleve2", 0.82, 0.55, pose="bras_croises", face="colere", look=-1),
                  A("zoe", 0.66, 0.75, face="triste", look=-1),
                  A("lina", 0.48, 0.25, pose="peur", face="inquiet", look=1, etiquette="3",
                    couleur_etiquette=ROUGE)], cible="lina"),
    Plan("Le chiffre grimpe : sept, douze, *vingt*.", "classe", cam="zoom", sfx="battement", fx=["clignote"],
         compteur=(3, 20, ""), couleur_texte=ROUGE,
         acteurs=[A("lina", 0.48, 0.25, pose="mains_tete", face="horreur", look=1, tremble=0.6)]),
    Plan("Plus personne ne lui parle. Plus *personne*.", "cour", cam="recul", trans="noir", fx=["noir_blanc"],
         acteurs=[A("lina", 0.5, 0.25, pose="assis", face="pleure", look=1, etiquette="20", couleur_etiquette=ROUGE),
                  A("eleve1", 0.2, 0.6, marche=True, vers=(-0.1, 0.65), face="mefiant", look=-1),
                  A("eleve2", 0.8, 0.6, marche=True, vers=(1.1, 0.65), face="colere", look=1)], cible="lina"),
    # --- le miroir
    Plan("Le soir, seule, elle cherche encore *le premier*.", "chambre", cam="large", trans="noir", sfx="tic",
         acteurs=[A("lina", 0.72, 0.32, pose="reflechit", face="inquiet", look=-1, etiquette="20",
                    couleur_etiquette=ROUGE),
                  A("reflet", 0.5, 0.92, pose="reflechit", face="inquiet", look=1, opacite=0.8)], cible="reflet"),
    Plan("Elle fixe son reflet et murmure :", "chambre", cam="zoom", sfx="battement",
         acteurs=[A("reflet", 0.5, 0.92, pose="debout", face="triste", look=1, opacite=0.85)], cible="reflet"),
    Plan("Je suis nulle. Je me *déteste*.", "chambre", cam="tres_gros", fx=["clignote"],
         acteurs=[A("reflet", 0.5, 0.92, pose="pleure", face="pleure", look=1, parle=True, opacite=0.85)]),
    Plan("Au-dessus du reflet, un *1* s'allume.", "chambre", cam="gros", sfx="glitch", fx=["rouge", "tremble"],
         acteurs=[A("reflet", 0.5, 0.92, pose="pleure", face="vide", look=1, opacite=0.9, etiquette="1",
                    couleur_etiquette=ROUGE, aura=(255, 60, 80))]),
    Plan("La toute première personne qui détestait Lina", "chambre", cam="reaction", sfx="boum",
         acteurs=[A("lina", 0.72, 0.32, pose="choc", face="horreur", look=-1, etiquette="20",
                    couleur_etiquette=ROUGE)]),
    Plan("c'était *elle-même*.", "verite", cam="moyen", trans="flash", sfx="boum", fx=["tremble"],
         texte_ecran="ELLE-MÊME", couleur_texte=ROUGE,
         acteurs=[A("lina", 0.5, 0.25, pose="genoux", face="pleure", look=1)]),
    Plan("Depuis ce 4 sur 20, elle ne se pardonnait *rien*.", "verite", cam="tres_gros", sfx="battement",
         acteurs=[A("lina", 0.5, 0.25, pose="genoux", face="triste", look=1, regard=(0, 1))]),
    Plan("Et toi, ton chiffre, il commence par *qui* ?", "chambre", cam="moyen", trans="zoom", sfx="pop",
         texte_ecran="ET TOI ?", couleur_texte=(255, 214, 64),
         acteurs=[A("lina", 0.72, 0.32, pose="montre", face="mefiant", look=1, regard=(0.6, 0), etiquette="?",
                    couleur_etiquette=ROUGE),
                  A("reflet", 0.5, 0.92, pose="montre", face="mefiant", look=-1, opacite=0.8)], cible="lina"),
]

META = {
    "title": "Dans ce monde #3 : Le Premier Ennemi",
    "file": "DansCeMonde-003-LePremierEnnemi.mp4",
    "voice": "Orus",
    "musique": "tension",
    "tiktok_title": "Dans ce monde, on voit qui te déteste 😳",
    "caption": ("Dans ce monde, un chiffre au-dessus de ta tête compte les gens qui te détestent en secret… "
                "Lina a toujours eu zéro. Jusqu'à ce matin. Et toi, ton chiffre, il commence par qui ? 👀 "
                "Dis-le en commentaire. #danscemonde #histoire #animation #stickman #storytime #fyp"),
}
