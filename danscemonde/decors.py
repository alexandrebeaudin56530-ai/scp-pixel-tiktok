"""Décors 3D chaleureux (perspective à un point de fuite, ombres douces, lumières avec halo, étalonnage chaud).

Chaque décor est rendu une seule fois en grand (BW x BH) puis filmé par la caméra.
- Interieur(...)  : pièce (mur du fond, murs latéraux, sol, plafond) + objets (fenetre, porte, tableau, lampe...).
- Rue(...)        : rue en perspective, immeubles des deux côtés, réverbères, ciel.
- Exterieur(...)  : parc / campagne / plage : ciel, collines, sol, arbres, chemin.
- Projecteur(...) : fond sombre avec un faisceau de lumière (moments dramatiques, révélations).
Paramètres communs : heure = "jour" | "soir" | "nuit", et des couleurs (r, g, b) au choix.
Pour un décor vraiment nouveau, écris une classe dans l'épisode qui hérite de Decor et dessine dans build().
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from core import (BW, BH, HORIZON, VPX, NEAR_Y, FAR_Y, grad_v, add_glow, multiply_light, vignette, bloom, grade,
                  to_img, ball, rgba, mix, shade, rng, lerp, toward_vp, depth_y, scale_at, soft_shadow, paste_c)

SKIES = {
    "jour": [(0, (110, 170, 235)), (0.6, (175, 215, 245)), (1, (245, 235, 215))],
    "soir": [(0, (60, 50, 120)), (0.45, (220, 110, 120)), (0.8, (255, 170, 110)), (1, (255, 215, 150))],
    "nuit": [(0, (10, 14, 40)), (0.7, (30, 40, 90)), (1, (70, 60, 110))],
}
LIGHTS = {"jour": (255, 246, 230), "soir": (255, 200, 150), "nuit": (170, 180, 255)}


class Decor:
    heure = "soir"
    _cache = None

    def __init__(self, heure="soir", seed=1, **kw):
        self.heure = heure
        self.seed = seed
        self.kw = kw
        self.light = LIGHTS.get(heure, LIGHTS["soir"])
        self.glows = []      # (x, y, r, couleur) : lampes qui scintillent un peu à l'écran

    # à redéfinir : remplit self.a (float BH x BW x 3) et dessine avec self.img / self.d
    def build(self):
        raise NotImplementedError

    def render(self):
        if self._cache is not None:
            return self._cache
        self.a = np.zeros((BH, BW, 3), np.float32)
        self.img = None
        self.build()
        a = self.flush()
        a = bloom(a, threshold=205, radius=36, strength=0.5)
        a = grade(a, warm={"jour": 0.05, "soir": 0.1, "nuit": -0.04}.get(self.heure, 0.06))
        a *= vignette(BW, BH, 0.35)[:, :, None]
        a = np.clip(a, 0, 255)
        self._cache = a.astype(np.uint8)
        self._blur = np.array(Image.fromarray(self._cache).filter(ImageFilter.GaussianBlur(9)))
        return self._cache

    # -------------------------------------------------- outils de dessin (couche Pillow par-dessus le tableau)
    def canvas(self):
        if self.img is None:
            self.img = to_img(self.a).convert("RGBA")
            self.d = ImageDraw.Draw(self.img)
        return self.d

    def flush(self):
        if self.img is not None:
            self.a = np.array(self.img.convert("RGB"), np.float32)
            self.img = None
        return self.a

    def glow(self, x, y, r, col, strength=0.6):
        self.flush()
        add_glow(self.a, x, y, r, col, strength)

    def soft(self, layer_fn, blur=12):
        """Dessine des formes floues (ombres, brume) via une couche floutée."""
        self.flush()
        lay = Image.new("RGBA", (BW, BH), (0, 0, 0, 0))
        layer_fn(ImageDraw.Draw(lay))
        lay = lay.filter(ImageFilter.GaussianBlur(blur))
        base = to_img(self.a).convert("RGBA")
        base.alpha_composite(lay)
        self.a = np.array(base.convert("RGB"), np.float32)

    def box(self, x0, y0, x1, y1, col, k=0.1, top=True, light_side=-1):
        """Boîte 3D : face avant (x0,y0)-(x1,y1), profondeur vers le point de fuite."""
        d = self.canvas()
        tl, tr = toward_vp(x0, y0, k), toward_vp(x1, y0, k)
        bl, br = toward_vp(x0, y1, k), toward_vp(x1, y1, k)
        if top and y0 > HORIZON:
            d.polygon([(x0, y0), (x1, y0), tr, tl], fill=rgba(shade(col, 0.25)))
        elif y1 < HORIZON:
            d.polygon([(x0, y1), (x1, y1), br, bl], fill=rgba(shade(col, -0.25)))
        if x1 < VPX:
            d.polygon([(x1, y0), tr, br, (x1, y1)], fill=rgba(shade(col, -0.18)))
        elif x0 > VPX:
            d.polygon([(x0, y0), tl, bl, (x0, y1)], fill=rgba(shade(col, -0.18)))
        d.rectangle([x0, y0, x1, y1], fill=rgba(col))
        # dégradé doux sur la face avant
        d.rectangle([x0, y0, x1, y0 + (y1 - y0) * 0.08], fill=rgba(shade(col, 0.12)))
        d.rectangle([x0, y1 - (y1 - y0) * 0.1, x1, y1], fill=rgba(shade(col, -0.12)))

    def ground_shadow(self, x, y, rx, ry=None, alpha=110):
        self.flush()
        img = to_img(self.a).convert("RGBA")
        paste_c(img, soft_shadow(rx, ry or rx * 0.22, alpha), x, y)
        self.a = np.array(img.convert("RGB"), np.float32)

    def sphere(self, x, y, r, col, gloss=0.3):
        self.flush()
        img = to_img(self.a).convert("RGBA")
        paste_c(img, ball(r, r, col, rim=self.light, gloss=gloss), x, y)
        self.a = np.array(img.convert("RGB"), np.float32)

    def tree(self, x, y, s, col=(90, 160, 80), trunk=(110, 72, 50)):
        """Arbre arrondi (tronc + boules de feuillage) dont le pied est en (x, y), échelle s."""
        self.ground_shadow(x, y, 170 * s, 36 * s)
        d = self.canvas()
        d.rounded_rectangle([x - 22 * s, y - 330 * s, x + 22 * s, y], radius=10 * s, fill=rgba(trunk))
        r = rng(int(x * 7 + y))
        for k in range(7):
            ang = r.uniform(0, math.tau)
            rr = r.uniform(0, 90) * s
            self.sphere(x + math.cos(ang) * rr, y - 400 * s + math.sin(ang) * rr * 0.7, r.uniform(85, 125) * s,
                        shade(col, r.uniform(-0.12, 0.1)), gloss=0.12)

    def lamp_post(self, x, y, s, col=(255, 200, 120)):
        d = self.canvas()
        d.rectangle([x - 8 * s, y - 520 * s, x + 8 * s, y], fill=rgba((50, 46, 60)))
        d.rounded_rectangle([x - 34 * s, y - 590 * s, x + 34 * s, y - 520 * s], radius=12 * s, fill=rgba((60, 54, 70)))
        d.ellipse([x - 26 * s, y - 580 * s, x + 26 * s, y - 530 * s], fill=rgba(col))
        self.ground_shadow(x, y, 40 * s, 10 * s)
        self.glow(x, y - 555 * s, 260 * s, col, 0.55)
        self.glows.append((x, y - 555 * s, 120 * s, col))

    def window(self, x0, y0, x1, y1, heure=None, frame=(250, 240, 225), curtains=(200, 80, 90)):
        heure = heure or self.heure
        sky = grad_v(int(x1 - x0), int(y1 - y0), SKIES[heure])
        self.flush()
        self.a[int(y0):int(y0) + sky.shape[0], int(x0):int(x0) + sky.shape[1]] = sky
        d = self.canvas()
        d.rectangle([x0, y0, x1, y1], outline=rgba(frame), width=22)
        d.line([((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)], fill=rgba(frame), width=14)
        d.line([(x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)], fill=rgba(frame), width=14)
        d.rectangle([x0 - 30, y1, x1 + 30, y1 + 26], fill=rgba(shade(frame, -0.1)))
        if curtains:
            for side in (-1, 1):
                cx = x0 - 20 if side < 0 else x1 + 20
                d.rounded_rectangle([cx - 70, y0 - 60, cx + 70, y1 + 80], radius=40, fill=rgba(curtains))
                for k in range(3):
                    d.line([(cx - 40 + k * 40, y0 - 40), (cx - 40 + k * 40, y1 + 60)], fill=rgba(shade(curtains, -0.15)), width=8)
        if heure == "jour":
            self.glow((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0), (255, 250, 230), 0.35)
        elif heure == "soir":
            self.glow((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0), (255, 170, 110), 0.35)


# ====================================================================== intérieur
class Interieur(Decor):
    """Pièce en perspective.
    mur, sol, plafond : couleurs ; motif_sol : "parquet" | "carrelage" | "moquette" ;
    objets : liste de tuples, par exemple
      ("fenetre", x)  ("porte", x)  ("tableau", x, couleur)  ("horloge", x)  ("etagere", x)
      ("lampe", x, profondeur)  ("plante", x, profondeur)  ("table", x, profondeur, couleur)
      ("canape", x, profondeur, couleur)  ("bureau", x, profondeur)  ("lit", x, profondeur, couleur)
      ("ecran", x)  ("guirlande",)  ("tapis", x, profondeur, couleur)  ("banniere", x, couleur, "TEXTE")
    x va de 0 (gauche) à 1 (droite) du mur du fond ; profondeur de 0 (devant) à 1 (fond).
    """

    def __init__(self, mur=(236, 196, 160), sol=(160, 104, 70), plafond=(245, 225, 200), motif_sol="parquet",
                 objets=(), heure="soir", lampe_plafond=True, seed=1):
        super().__init__(heure, seed)
        self.mur, self.sol, self.plafond, self.motif = mur, sol, plafond, motif_sol
        self.objets = list(objets)
        self.lampe_plafond = lampe_plafond

    def build(self):
        L, R, T, B = 300, BW - 300, 360, FAR_Y - 20
        self.wall = (L, R, T, B)
        mur, sol = self.mur, self.sol
        a = self.a
        # mur du fond
        a[:, :] = grad_v(BW, BH, [(0, shade(mur, -0.25)), (0.2, shade(mur, -0.1)), (0.5, mur), (1, mur)])
        # sol
        fl = grad_v(BW, BH - B, [(0, shade(sol, -0.25)), (1, shade(sol, 0.1))])
        a[B:] = fl
        d = self.canvas()
        # plafond
        d.polygon([(0, 0), (BW, 0), (R, T), (L, T)], fill=rgba(self.plafond))
        # murs latéraux
        d.polygon([(0, 0), (L, T), (L, B), (0, BH + 700)], fill=rgba(shade(mur, -0.16)))
        d.polygon([(BW, 0), (R, T), (R, B), (BW, BH + 700)], fill=rgba(shade(mur, -0.2)))
        # plinthes
        d.rectangle([L, B - 34, R, B], fill=rgba(shade(mur, -0.35)))
        # motif du sol
        if self.motif == "parquet":
            for k in range(-14, 15):
                x = VPX + k * 95
                d.line([toward_vp(x, B, 0)[0], B, VPX + k * 420, BH], fill=rgba(shade(sol, -0.18)), width=4)
        elif self.motif == "carrelage":
            for k in range(-14, 15):
                d.line([VPX + k * 95, B, VPX + k * 420, BH], fill=rgba(shade(sol, 0.25)), width=5)
            y = B
            step = 40
            while y < BH:
                d.line([0, y, BW, y], fill=rgba(shade(sol, 0.25)), width=5)
                step *= 1.32
                y += step
        # coins du mur (ombre portée douce)
        self.soft(lambda dd: (dd.rectangle([L - 30, T, L + 50, B], fill=(0, 0, 0, 70)),
                              dd.rectangle([R - 50, T, R + 30, B], fill=(0, 0, 0, 70)),
                              dd.rectangle([L, B - 40, R, B + 60], fill=(0, 0, 0, 60))), blur=30)
        objs = sorted(self.objets, key=lambda o: -(o[2] if len(o) > 2 and isinstance(o[2], (int, float)) else 2))
        for o in objs:
            getattr(self, "o_" + o[0])(*o[1:])
        if self.lampe_plafond:
            x = VPX
            d = self.canvas()
            d.line([x, T - 200, x, 520], fill=rgba((60, 50, 60)), width=6)
            d.pieslice([x - 110, 470, x + 110, 650], 180, 360, fill=rgba((250, 225, 160)))
            self.glow(x, 600, 700, (255, 210, 150), 0.42)
            self.glows.append((x, 600, 150, (255, 210, 150)))
        self.flush()
        multiply_light(self.a, VPX, 900, 1600, self.light, 0.35)

    # --- objets du mur (x : 0..1 sur le mur du fond)
    def wx(self, x):
        L, R, T, B = self.wall
        return lerp(L + 80, R - 80, x)

    def o_fenetre(self, x, *_):
        cx = self.wx(x)
        self.window(cx - 170, 560, cx + 170, 1100)

    def o_porte(self, x, col=(140, 90, 60), *_):
        cx = self.wx(x)
        L, R, T, B = self.wall
        d = self.canvas()
        d.rectangle([cx - 150, B - 760, cx + 150, B], fill=rgba(shade(col, -0.3)))
        d.rectangle([cx - 130, B - 740, cx + 130, B], fill=rgba(col))
        for yy in (B - 700, B - 360):
            d.rectangle([cx - 100, yy, cx + 100, yy + 280], outline=rgba(shade(col, -0.18)), width=8)
        d.ellipse([cx + 80, B - 400, cx + 110, B - 370], fill=rgba((240, 200, 90)))

    def o_tableau(self, x, col=(90, 140, 200), *_):
        cx = self.wx(x)
        d = self.canvas()
        d.rectangle([cx - 130, 640, cx + 130, 860], fill=rgba((90, 60, 40)))
        d.rectangle([cx - 110, 660, cx + 110, 840], fill=rgba(col))
        d.ellipse([cx - 60, 700, cx + 10, 770], fill=rgba(shade(col, 0.4)))
        d.polygon([(cx - 110, 840), (cx - 20, 740), (cx + 50, 800), (cx + 110, 740), (cx + 110, 840)], fill=rgba(shade(col, -0.3)))

    def o_horloge(self, x, *_):
        cx = self.wx(x)
        self.sphere(cx, 640, 95, (250, 240, 220), gloss=0.4)
        d = self.canvas()
        d.ellipse([cx - 95, 545, cx + 95, 735], outline=rgba((70, 50, 50)), width=12)
        d.line([cx, 640, cx, 575], fill=rgba((40, 30, 40)), width=10)
        d.line([cx, 640, cx + 45, 660], fill=rgba((40, 30, 40)), width=10)

    def o_etagere(self, x, *_):
        cx = self.wx(x)
        d = self.canvas()
        r = rng(int(cx))
        for yy in (700, 900):
            d.rectangle([cx - 160, yy, cx + 160, yy + 22], fill=rgba((120, 80, 55)))
            bx = cx - 150
            while bx < cx + 140:
                bw = r.randint(24, 46)
                bh = r.randint(90, 150)
                d.rectangle([bx, yy - bh, bx + bw, yy], fill=rgba(mix((200, 80, 80), (80, 120, 200), r.random())))
                bx += bw + 4

    def o_ecran(self, x, *_):
        cx = self.wx(x)
        d = self.canvas()
        d.rounded_rectangle([cx - 230, 640, cx + 230, 920], radius=16, fill=rgba((30, 28, 40)))
        d.rectangle([cx - 210, 660, cx + 210, 900], fill=rgba((60, 120, 200)))
        self.glow(cx, 780, 380, (120, 180, 255), 0.35)

    def o_guirlande(self, *_):
        L, R, T, B = self.wall
        r = rng(7)
        pts = [(lerp(L + 40, R - 40, k / 16), T + 90 + math.sin(k / 16 * math.pi * 3) * 40) for k in range(17)]
        d = self.canvas()
        d.line(pts, fill=rgba((60, 50, 50)), width=4)
        for (px, py) in pts:
            c = [(255, 200, 90), (255, 120, 120), (140, 220, 255), (180, 255, 150)][r.randrange(4)]
            d.ellipse([px - 12, py - 6, px + 12, py + 22], fill=rgba(c))
            self.glows.append((px, py + 8, 40, c))
        for (px, py) in pts:
            self.glow(px, py + 8, 70, (255, 210, 140), 0.35)

    def o_banniere(self, x, col=(200, 60, 70), texte="", *_):
        from core import font
        cx = self.wx(x)
        d = self.canvas()
        d.rectangle([cx - 300, 430, cx + 300, 560], fill=rgba(col))
        d.polygon([(cx - 300, 560), (cx - 300, 600), (cx - 260, 560)], fill=rgba(shade(col, -0.3)))
        if texte:
            f = font(80)
            tw = d.textlength(texte, font=f)
            d.text((cx - tw / 2, 448), texte, font=f, fill=(255, 245, 230, 255))

    # --- objets au sol (x 0..1 de l'écran, profondeur 0..1)
    def floor_pt(self, x, depth):
        from core import place
        return place(x, depth)

    def o_lampe(self, x, depth=0.8, col=(255, 210, 140), *_):
        fx, fy, s = self.floor_pt(x, depth)
        d = self.canvas()
        self.ground_shadow(fx, fy, 70 * s, 18 * s)
        d.rectangle([fx - 7 * s, fy - 560 * s, fx + 7 * s, fy], fill=rgba((60, 50, 50)))
        d.ellipse([fx - 60 * s, fy - 16 * s, fx + 60 * s, fy + 10 * s], fill=rgba((60, 50, 50)))
        d.polygon([(fx - 70 * s, fy - 520 * s), (fx + 70 * s, fy - 520 * s), (fx + 45 * s, fy - 650 * s),
                   (fx - 45 * s, fy - 650 * s)], fill=rgba((250, 225, 170)))
        self.glow(fx, fy - 570 * s, 420 * s, col, 0.55)
        self.glows.append((fx, fy - 570 * s, 120 * s, col))

    def o_plante(self, x, depth=0.8, col=(80, 160, 90), *_):
        fx, fy, s = self.floor_pt(x, depth)
        self.ground_shadow(fx, fy, 80 * s, 20 * s)
        d = self.canvas()
        d.polygon([(fx - 60 * s, fy - 130 * s), (fx + 60 * s, fy - 130 * s), (fx + 45 * s, fy), (fx - 45 * s, fy)],
                  fill=rgba((200, 110, 80)))
        for k in range(6):
            ang = -math.pi / 2 + (k - 2.5) * 0.35
            self.sphere(fx + math.cos(ang) * 90 * s, fy - 180 * s + math.sin(ang) * 120 * s, 62 * s,
                        shade(col, (k % 3) * 0.06), gloss=0.15)

    def o_table(self, x, depth=0.6, col=(150, 95, 60), *_):
        fx, fy, s = self.floor_pt(x, depth)
        self.ground_shadow(fx, fy, 260 * s, 50 * s)
        d = self.canvas()
        for lx in (-200, 200):
            d.rectangle([fx + (lx - 10) * s, fy - 300 * s, fx + (lx + 10) * s, fy], fill=rgba(shade(col, -0.3)))
        self.box(fx - 260 * s, fy - 330 * s, fx + 260 * s, fy - 290 * s, col, k=0.06)

    def o_bureau(self, x, depth=0.55, col=(120, 85, 65), *_):
        fx, fy, s = self.floor_pt(x, depth)
        self.ground_shadow(fx, fy, 280 * s, 50 * s)
        self.box(fx - 260 * s, fy - 320 * s, fx + 260 * s, fy, col, k=0.07)
        d = self.canvas()
        d.rectangle([fx - 120 * s, fy - 520 * s, fx + 120 * s, fy - 360 * s], fill=rgba((30, 30, 40)))
        d.rectangle([fx - 108 * s, fy - 508 * s, fx + 108 * s, fy - 372 * s], fill=rgba((90, 160, 230)))
        d.rectangle([fx - 12 * s, fy - 360 * s, fx + 12 * s, fy - 320 * s], fill=rgba((30, 30, 40)))
        self.glow(fx, fy - 440 * s, 220 * s, (140, 200, 255), 0.3)

    def o_canape(self, x, depth=0.75, col=(200, 90, 90), *_):
        fx, fy, s = self.floor_pt(x, depth)
        self.ground_shadow(fx, fy, 330 * s, 60 * s)
        self.box(fx - 300 * s, fy - 360 * s, fx + 300 * s, fy - 120 * s, shade(col, -0.08), k=0.05)
        self.box(fx - 300 * s, fy - 170 * s, fx + 300 * s, fy, col, k=0.08)
        for sx in (-1, 1):
            self.box(fx + sx * 300 * s - 50 * s, fy - 250 * s, fx + sx * 300 * s + 50 * s, fy, shade(col, -0.12), k=0.08)

    def o_lit(self, x, depth=0.7, col=(120, 150, 220), *_):
        fx, fy, s = self.floor_pt(x, depth)
        self.ground_shadow(fx, fy, 360 * s, 60 * s)
        self.box(fx - 340 * s, fy - 420 * s, fx - 290 * s, fy, (130, 90, 60), k=0.05)
        self.box(fx - 300 * s, fy - 200 * s, fx + 330 * s, fy, (240, 235, 225), k=0.12)
        self.box(fx - 120 * s, fy - 215 * s, fx + 330 * s, fy - 60 * s, col, k=0.12)
        self.sphere(fx - 210 * s, fy - 230 * s, 60 * s, (250, 250, 245))

    def o_tapis(self, x, depth=0.5, col=(180, 70, 80), *_):
        fx, fy, s = self.floor_pt(x, depth)
        d = self.canvas()
        d.ellipse([fx - 380 * s, fy - 60 * s, fx + 380 * s, fy + 60 * s], fill=rgba(col))
        d.ellipse([fx - 320 * s, fy - 42 * s, fx + 320 * s, fy + 42 * s], outline=rgba(shade(col, 0.3)), width=int(10 * s))


# ====================================================================== rue
class Rue(Decor):
    """Rue en perspective. couleurs : liste de couleurs de façades ; enseignes : liste de textes de boutiques."""

    def __init__(self, heure="soir", couleurs=((230, 150, 110), (240, 200, 140), (170, 120, 170), (120, 170, 190)),
                 sol=(120, 110, 120), enseignes=(), seed=3, pluie_sol=False):
        super().__init__(heure, seed)
        self.cols = list(couleurs)
        self.sol = sol
        self.enseignes = list(enseignes)
        self.wet = pluie_sol

    def build(self):
        a = self.a
        a[:, :] = grad_v(BW, BH, SKIES[self.heure])
        r = rng(self.seed)
        if self.heure == "nuit":
            for _ in range(160):
                x, y = r.uniform(0, BW), r.uniform(0, HORIZON * 0.9)
                add_glow(a, x, y, r.uniform(3, 7), (255, 255, 255), 0.9)
            add_glow(a, BW * 0.72, 380, 90, (255, 255, 230), 1.6)
        elif self.heure == "soir":
            add_glow(a, VPX, HORIZON - 120, 520, (255, 190, 120), 0.9)
        # ville lointaine (brume)
        d = self.canvas()
        x = 0
        haze = mix(SKIES[self.heure][-1][1], (120, 110, 150), 0.35)
        while x < BW:
            w = r.randint(60, 140)
            hgt = r.randint(140, 420)
            d.rectangle([x, HORIZON - hgt, x + w, HORIZON + 40], fill=rgba(haze))
            x += w + r.randint(0, 20)
        # sol : trottoirs + route
        sol = self.sol
        road = [(VPX - 60, HORIZON), (VPX + 60, HORIZON), (BW + 500, BH), (-500, BH)]
        d.polygon([(0, HORIZON), (BW, HORIZON), (BW, BH), (0, BH)], fill=rgba(shade(sol, 0.15)))
        d.polygon(road, fill=rgba(sol))
        for k in range(14):  # lignes centrales
            t0, t1 = (k / 14) ** 2.2, ((k + 0.5) / 14) ** 2.2
            y0, y1 = lerp(HORIZON, BH, t0), lerp(HORIZON, BH, t1)
            w0, w1 = lerp(3, 30, t0), lerp(3, 30, t1)
            d.polygon([(VPX - w0, y0), (VPX + w0, y0), (VPX + w1, y1), (VPX - w1, y1)], fill=rgba((250, 235, 190)))
        # façades des deux côtés (boîtes vers le point de fuite)
        for side in (-1, 1):
            depth_steps = [0.0, 0.33, 0.55, 0.7, 0.8, 0.87]
            for i in range(len(depth_steps) - 1, -1, -1):
                k = depth_steps[i]
                k2 = depth_steps[i + 1] if i + 1 < len(depth_steps) else 0.92
                xo = VPX + side * 1500
                yb = BH + 200
                fx0, fy0 = toward_vp(xo, yb, k)
                fx1, fy1 = toward_vp(xo, yb, k2)
                hgt0 = (2400 + r.randint(-300, 400)) * (1 - k)
                hgt1 = hgt0 * (1 - k2) / (1 - k)
                col = self.cols[(i + (side > 0)) % len(self.cols)]
                poly = [(fx0, fy0), (fx1, fy1), (fx1, fy1 - hgt1), (fx0, fy0 - hgt0)]
                d.polygon(poly, fill=rgba(col))
                d.line([(fx0, fy0 - hgt0), (fx1, fy1 - hgt1)], fill=rgba(shade(col, -0.3)), width=int(18 * (1 - k)) + 2)
                # fenêtres
                for row in range(1, 5):
                    for c in range(2):
                        u0, u1 = 0.15 + c * 0.42, 0.42 + c * 0.42
                        v = row / 5.4
                        pts = []
                        for (u, vv) in ((u0, v), (u1, v), (u1, v + 0.1), (u0, v + 0.1)):
                            xx = lerp(fx0, fx1, u)
                            yb_ = lerp(fy0, fy1, u)
                            hh = lerp(hgt0, hgt1, u)
                            pts.append((xx, yb_ - hh * (1 - vv)))
                        lit = r.random() < (0.75 if self.heure != "jour" else 0.0)
                        wc = (255, 210, 140) if lit else shade(col, -0.35)
                        d.polygon(pts, fill=rgba(wc))
                # vitrine et enseigne au rez-de-chaussée
                if i < 3:
                    pts = []
                    for (u, vv) in ((0.12, 0.78), (0.88, 0.78), (0.88, 0.97), (0.12, 0.97)):
                        pts.append((lerp(fx0, fx1, u), lerp(fy0, fy1, u) - lerp(hgt0, hgt1, u) * (1 - vv)))
                    d.polygon(pts, fill=rgba((255, 225, 170) if self.heure != "jour" else (170, 210, 230)))
                    aw = [(pts[0][0], pts[0][1] - 40 * (1 - k)), (pts[1][0], pts[1][1] - 40 * (1 - k2)), pts[1], pts[0]]
                    d.polygon(aw, fill=rgba(((200, 60, 70), (60, 130, 90), (60, 90, 170))[i % 3]))
        self.flush()
        # réverbères
        for k, side in ((0.12, -1), (0.12, 1), (0.45, -1), (0.45, 1), (0.66, -1), (0.66, 1)):
            x, y = toward_vp(VPX + side * 900, BH - 150, k)
            self.lamp_post(x, y, 1 - k * 0.9 if k else 1, (255, 205, 130))
        if self.wet:
            self.flush()
            refl = self.a[:HORIZON][::-1][: BH - HORIZON] * 0.25
            self.a[HORIZON:HORIZON + refl.shape[0]] = self.a[HORIZON:HORIZON + refl.shape[0]] * 0.8 + refl
        multiply_light(self.a, VPX, HORIZON, 1500, self.light, 0.25)


# ====================================================================== extérieur
class Exterieur(Decor):
    """Parc, campagne, plage... type = "parc" | "campagne" | "plage" | "foret"."""

    def __init__(self, type="parc", heure="jour", herbe=(120, 180, 90), seed=5, arbres=None, chemin=True,
                 objets=()):
        super().__init__(heure, seed)
        self.type, self.grass, self.arbres, self.chemin = type, herbe, arbres, chemin
        self.objets = list(objets)

    def build(self):
        a = self.a
        night = {"jour": 0.0, "soir": -0.15, "nuit": -0.58}.get(self.heure, 0)
        self.grass = shade(self.grass, night)
        path_col = shade((225, 200, 150), night)
        a[:, :] = grad_v(BW, BH, SKIES[self.heure])
        r = rng(self.seed)
        if self.heure == "jour":
            add_glow(a, BW * 0.25, 420, 300, (255, 250, 220), 1.0)
        elif self.heure == "soir":
            add_glow(a, VPX + 200, HORIZON - 60, 600, (255, 170, 100), 1.0)
        else:
            for _ in range(160):
                add_glow(a, r.uniform(0, BW), r.uniform(0, HORIZON), r.uniform(3, 7), (255, 255, 255), 0.9)
            add_glow(a, BW * 0.7, 380, 100, (255, 255, 230), 1.5)
        # nuages
        if self.heure != "nuit":
            def clouds(dd):
                for _ in range(6):
                    cx, cy = r.uniform(0, BW), r.uniform(200, HORIZON - 350)
                    for k in range(5):
                        rr = r.uniform(50, 110)
                        dd.ellipse([cx + k * 70 - rr, cy - rr * 0.7, cx + k * 70 + rr, cy + rr * 0.7], fill=(255, 250, 245, 200))
            self.soft(clouds, blur=14)
        d = self.canvas()
        sky_end = SKIES[self.heure][-1][1]
        if self.type == "plage":
            sea = (60, 150, 200) if self.heure == "jour" else (90, 90, 150)
            d.rectangle([0, HORIZON - 40, BW, HORIZON + 260], fill=rgba(sea))
            for k in range(8):
                y = HORIZON + k * 34
                d.line([0, y, BW, y], fill=rgba(shade(sea, 0.15)), width=3)
            d.rectangle([0, HORIZON + 260, BW, BH], fill=rgba((240, 215, 160)))
        else:
            # collines lointaines (perspective atmosphérique)
            for layer in range(3):
                col = mix(self.grass, sky_end, 0.55 - layer * 0.2)
                pts = [(0, BH)]
                base = HORIZON - 60 + layer * 70
                for x in range(0, BW + 60, 60):
                    pts.append((x, base - 120 * math.sin(x / (300 + layer * 90) + layer * 2 + self.seed) - 60))
                pts.append((BW, BH))
                d.polygon(pts, fill=rgba(col))
            self.flush()
            self.a[HORIZON + 140:] = grad_v(BW, BH - HORIZON - 140, [(0, shade(self.grass, -0.05)), (1, shade(self.grass, 0.08))])
            d = self.canvas()
            if self.chemin:
                d.polygon([(VPX - 30, HORIZON + 140), (VPX + 30, HORIZON + 140), (VPX + 600, BH), (VPX - 600, BH)],
                          fill=rgba(path_col))
        n = self.arbres if self.arbres is not None else (9 if self.type in ("parc", "foret") else 3)
        if self.type == "foret":
            n = 16
        spots = []
        for i in range(n):
            side = -1 if i % 2 else 1
            k = r.uniform(0.15, 0.85)
            x, y = toward_vp(VPX + side * r.uniform(700, 1400), BH + 100, k)
            spots.append((y, x, 1 - k))
        for y, x, s in sorted(spots):
            if self.type == "plage":
                continue
            self.tree(x, y, s * 1.6, col=((70, 150, 80) if self.heure != "nuit" else (40, 80, 70)))
        for o in self.objets:
            getattr(self, "o_" + o[0])(*o[1:])
        self.flush()
        multiply_light(self.a, VPX, HORIZON, 1600, self.light, 0.25)

    def o_banc(self, x, depth=0.5, col=(150, 95, 60)):
        from core import place
        fx, fy, s = place(x, depth)
        self.ground_shadow(fx, fy, 260 * s, 40 * s)
        self.box(fx - 230 * s, fy - 180 * s, fx + 230 * s, fy - 150 * s, col, k=0.05)
        self.box(fx - 230 * s, fy - 330 * s, fx + 230 * s, fy - 260 * s, col, k=0.02)
        d = self.canvas()
        for lx in (-200, 200):
            d.rectangle([fx + (lx - 10) * s, fy - 150 * s, fx + (lx + 10) * s, fy], fill=rgba((60, 60, 70)))

    def o_lampadaire(self, x, depth=0.5):
        from core import place
        fx, fy, s = place(x, depth)
        self.lamp_post(fx, fy, s * 1.3)

    def o_arbre(self, x, depth=0.6, col=(80, 160, 80)):
        from core import place
        fx, fy, s = place(x, depth)
        self.tree(fx, fy, s * 1.5, col)


# ====================================================================== projecteur (moments dramatiques)
class Projecteur(Decor):
    def __init__(self, couleur=(255, 220, 170), fond=(40, 28, 50), heure="nuit", seed=9):
        super().__init__(heure, seed)
        self.col, self.fond = couleur, fond
        self.light = couleur

    def build(self):
        a = self.a
        a[:, :] = grad_v(BW, BH, [(0, shade(self.fond, -0.5)), (0.6, self.fond), (1, shade(self.fond, -0.3))])
        cx, cy = VPX, NEAR_Y - 150

        def beam(dd):
            dd.polygon([(cx - 120, -100), (cx + 120, -100), (cx + 520, cy + 60), (cx - 520, cy + 60)],
                       fill=rgba(self.col, 70))
            dd.ellipse([cx - 560, cy - 70, cx + 560, cy + 190], fill=rgba(self.col, 130))
        self.soft(beam, blur=40)
        add_glow(self.a, cx, cy + 60, 700, self.col, 0.35)
        r = rng(4)
        for _ in range(90):
            x = cx + r.uniform(-400, 400)
            y = r.uniform(0, cy)
            add_glow(self.a, x, y, r.uniform(3, 6), self.col, 0.6)
