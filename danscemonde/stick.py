"""Personnages « bonhomme bâton » : grosse tête ronde ombrée, très grands yeux, bouche très expressive,
membres épais aux bouts arrondis. Toujours dessinés par ce module pour garder les mêmes proportions.

Perso(nom, cheveux=..., couleur_cheveux=..., ...) décrit un personnage une fois pour tout l'épisode.
perso.draw(dst, x, y, h, pose, face, t, ...) le dessine, pieds en (x, y), hauteur h pixels.
"""
import math
import numpy as np
from PIL import Image, ImageDraw
from core import ball, soft_shadow, paste_c, rgba, mix, shade, clamp, lerp, ease, rng

INK = (38, 30, 50)
SKIN = (252, 246, 236)
SS = 2  # sur-échantillonnage pour des traits lisses

# ------------------------------------------------------------------ poses
# angles en degrés depuis la verticale vers le bas ; positif = vers l'avant (sens du regard).
# bras : (épaule, avant-bras) absolus ; jambes : (cuisse, tibia) absolus. a = bras arrière, b = bras avant.
POSES = {
    "debout":    dict(a=(-14, -6), b=(14, 6), la=(-7, -3), lb=(7, 3)),
    "attente":   dict(a=(-6, 10), b=(8, 25), la=(-6, -2), lb=(6, 2)),
    "montre":    dict(a=(-12, -4), b=(95, 92), la=(-8, -3), lb=(9, 4)),
    "choc":      dict(a=(-150, -165), b=(150, 165), la=(-16, -12), lb=(16, 12), lean=-6),
    "mains_tete": dict(a=(-125, -225), b=(125, 225), la=(-9, -4), lb=(9, 4)),
    "pleure":    dict(a=(25, 160), b=(30, 168), la=(-6, -2), lb=(6, 2), lean=8, tilt=10),
    "joie":      dict(a=(-145, -160), b=(145, 160), la=(-12, -6), lb=(12, 6)),
    "reflechit": dict(a=(-10, 25), b=(25, 160), la=(-6, -2), lb=(6, 2), tilt=-6),
    "hausse":    dict(a=(-65, -150), b=(65, 150), la=(-7, -3), lb=(7, 3), tilt=8),
    "peur":      dict(a=(35, 130), b=(40, 140), la=(-14, -6), lb=(14, 6), lean=-8, crouch=0.06),
    "colere":    dict(a=(-40, 35), b=(40, -35), la=(-14, -6), lb=(14, 6)),
    "tend":      dict(a=(-10, 0), b=(70, 70), la=(-7, -3), lb=(7, 3), lean=4),
    "donne":     dict(a=(55, 70), b=(70, 80), la=(-7, -3), lb=(7, 3), lean=6),
    "salue":     dict(a=(-12, -4), b=(140, 175), la=(-7, -3), lb=(7, 3)),
    "assis":     dict(a=(10, 60), b=(15, 70), la=(85, 5), lb=(92, 2), crouch=0.24),
    "genoux":    dict(a=(10, 40), b=(15, 50), la=(60, -95), lb=(80, -100), crouch=0.2, lean=10),
    "effondre":  dict(a=(15, 40), b=(20, 45), la=(75, -100), lb=(85, -105), crouch=0.24, lean=28, tilt=22),
    "supplie":   dict(a=(70, 120), b=(75, 125), la=(60, -95), lb=(80, -100), crouch=0.2, lean=6),
    "bras_croises": dict(a=(25, 95), b=(30, -95), la=(-8, -3), lb=(8, 3)),
    "recule":    dict(a=(40, 120), b=(50, 125), la=(-18, -10), lb=(10, 18), lean=-14),
    "court":     dict(a=(-50, 20), b=(50, 120), la=(-40, -80), lb=(45, 10), lean=14),
    "marche":    dict(a=(-14, -6), b=(14, 6), la=(-7, -3), lb=(7, 3)),
    "triomphe":  dict(a=(-12, -4), b=(160, 175), la=(-10, -4), lb=(10, 4), lean=-4),
}

# ------------------------------------------------------------------ expressions
# yeux : normal, grands, heureux (^^), tristes, colere, fermes, mi_clos, plisses
# sourcils : neutre, hauts, colere, tristes, un_haut ; bouche : sourire, grand_sourire, ouverte, o, cri,
# triste, plate, tremble, coin, dents, bisou
FACES = {
    "neutre":     dict(eyes="normal", brows="neutre", mouth="plate"),
    "content":    dict(eyes="normal", brows="neutre", mouth="sourire"),
    "heureux":    dict(eyes="heureux", brows="hauts", mouth="grand_sourire", blush=True),
    "rire":       dict(eyes="heureux", brows="hauts", mouth="ouverte", blush=True),
    "triste":     dict(eyes="tristes", brows="tristes", mouth="triste"),
    "pleure":     dict(eyes="fermes_tristes", brows="tristes", mouth="tremble", tears=True),
    "choc":       dict(eyes="grands", brows="hauts", mouth="o"),
    "horreur":    dict(eyes="grands", brows="hauts", mouth="cri", sweat=True),
    "peur":       dict(eyes="grands", brows="tristes", mouth="tremble", sweat=True),
    "colere":     dict(eyes="colere", brows="colere", mouth="dents", vein=True),
    "mefiant":    dict(eyes="mi_clos", brows="un_haut", mouth="coin"),
    "malicieux":  dict(eyes="mi_clos", brows="colere", mouth="coin"),
    "determine":  dict(eyes="colere", brows="colere", mouth="plate"),
    "soulage":    dict(eyes="fermes", brows="tristes", mouth="sourire"),
    "gene":       dict(eyes="normal", brows="tristes", mouth="tremble", blush=True, sweat=True),
    "emerveille": dict(eyes="etoiles", brows="hauts", mouth="o"),
    "inquiet":    dict(eyes="normal", brows="tristes", mouth="plate", sweat=True),
    "endormi":    dict(eyes="fermes", brows="neutre", mouth="o"),
    "fier":       dict(eyes="fermes", brows="hauts", mouth="grand_sourire"),
    "vide":       dict(eyes="vides", brows="neutre", mouth="plate"),
}


def _pose(name):
    p = dict(a=(0, 0), b=(0, 0), la=(0, 0), lb=(0, 0), lean=0, tilt=0, crouch=0.0)
    p.update(POSES.get(name, POSES["debout"]))
    return p


def blend_pose(p1, p2, k):
    if isinstance(p1, str):
        p1 = _pose(p1)
    if isinstance(p2, str):
        p2 = _pose(p2)
    out = {}
    for key in p1:
        v1, v2 = p1[key], p2[key]
        if isinstance(v1, tuple):
            out[key] = tuple(lerp(a, b, k) for a, b in zip(v1, v2))
        else:
            out[key] = lerp(v1, v2, k)
    return out


def walk_pose(phase, run=False):
    s = math.sin(phase * 2 * math.pi)
    amp = 1.7 if run else 1.0
    p = _pose("court" if run else "debout")
    p["la"] = (-22 * s * amp, -22 * s * amp - (18 if s > 0 else 4) * amp)
    p["lb"] = (22 * s * amp, 22 * s * amp - (18 if s < 0 else 4) * amp)
    p["a"] = (24 * s * amp, 24 * s * amp + (40 if run else 12))
    p["b"] = (-24 * s * amp, -24 * s * amp + (40 if run else 12))
    p["lean"] = 12 if run else 3
    p["bob"] = abs(math.cos(phase * 2 * math.pi)) * (0.03 if run else 0.015)
    return p


class Perso:
    def __init__(self, nom, cheveux="court", couleur_cheveux=(70, 50, 40), peau=SKIN, trait=INK,
                 accessoire=None, couleur_acc=(220, 70, 80), chapeau=None, couleur_chapeau=(60, 70, 150),
                 taille=1.0, lunettes=False, aura=None):
        self.nom = nom
        self.hair = cheveux
        self.hair_col = tuple(couleur_cheveux)
        self.skin = tuple(peau)
        self.ink = tuple(trait)
        self.acc = accessoire          # cravate, echarpe, noeud, collier, cape, sac, tablier, medaille
        self.acc_col = tuple(couleur_acc)
        self.hat = chapeau             # casquette, chapeau, couronne, bonnet, haut_de_forme
        self.hat_col = tuple(couleur_chapeau)
        self.size = taille
        self.glasses = lunettes
        self.aura = aura

    # -------------------------------------------------------------- dessin
    def draw(self, dst, x, y, h, pose="debout", face="neutre", t=0.0, look=1, gaze=(0, 0), talk=False,
             light=(255, 236, 210), shadow=True, tremble=0.0, mouth_open=None, blink_seed=0, alpha=255):
        """Dessine le personnage, pieds en (x, y), hauteur totale h pixels. look = 1 (droite) ou -1."""
        h = h * self.size
        if h < 12:
            return
        p = _pose(pose) if isinstance(pose, str) else pose
        fd = dict(FACES.get(face, FACES["neutre"])) if isinstance(face, str) else dict(face)
        R = 0.21 * h                       # rayon de la tête
        lw = max(2, 0.05 * h)              # épaisseur des membres
        if shadow:
            paste_c(dst, soft_shadow(R * 1.25, R * 0.3, 120), x, y)
        if tremble:
            x += math.sin(t * 61) * tremble * h * 0.012
        # calque local sur-échantillonné
        pad = int(R * 1.6 + lw * 2)
        lw_ = int(h * 0.9 + pad * 2)
        lh_ = int(h + pad * 2)
        S = SS if h < 700 else 1
        lay = Image.new("RGBA", (lw_ * S, lh_ * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        ox, oy = lw_ / 2, h + pad          # pieds dans le calque
        crouch = p.get("crouch", 0.0) * h
        bob = p.get("bob", 0.0) * h + math.sin(t * 2.4 + blink_seed) * 0.006 * h
        lean = math.radians(p.get("lean", 0)) * look
        hip = (ox, oy - 0.36 * h + crouch - bob)
        torso_len = 0.25 * h
        neck = (hip[0] + math.sin(lean) * torso_len, hip[1] - math.cos(lean) * torso_len)
        sh = (lerp(hip[0], neck[0], 0.88), lerp(hip[1], neck[1], 0.88))
        tilt = p.get("tilt", 0) * look
        head = (neck[0] + math.sin(lean) * R * 0.95, neck[1] - math.cos(lean) * R * 0.95)

        def seg(a, ang, L):
            r = math.radians(ang)
            return (a[0] + math.sin(r) * L * look, a[1] + math.cos(r) * L)

        def line(pts, col, w):
            pts_s = [(px * S, py * S) for px, py in pts]
            d.line(pts_s, fill=rgba(col), width=int(w * S), joint="curve")
            for px, py in (pts_s[0], pts_s[-1]):
                r = w * S / 2
                d.ellipse([px - r, py - r, px + r, py + r], fill=rgba(col))

        ink = self.ink
        far = shade(ink, 0.18)
        L1, L2 = 0.175 * h, 0.17 * h
        A1, A2 = 0.14 * h, 0.13 * h
        # jambes
        legs = []
        for key, col in (("la", far), ("lb", ink)):
            th, sh_ = p[key]
            knee = seg(hip, th, L1)
            foot = seg(knee, sh_, L2)
            legs.append((knee, foot, col))
        # bras
        arms = []
        for key, col in (("a", far), ("b", ink)):
            up, lo = p[key]
            el = seg(sh, up + math.degrees(lean) * look, A1)
            hand = seg(el, lo + math.degrees(lean) * look, A2)
            arms.append((el, hand, col))
        # cape derrière le corps
        if self.acc == "cape":
            cc = self.acc_col
            d.polygon([(sh[0] * S - lw * 2 * S, sh[1] * S), (sh[0] * S + lw * 2 * S, sh[1] * S),
                       ((hip[0] - look * 0.16 * h) * S, (hip[1] + 0.12 * h) * S),
                       ((hip[0] - look * 0.30 * h) * S, (hip[1] + 0.08 * h) * S)], fill=rgba(shade(cc, -0.15)))
        # membres arrière
        knee, foot, col = legs[0]
        line([hip, knee, foot], col, lw)
        self._foot(d, foot, look, col, lw, S)
        el, hand, col = arms[0]
        line([sh, el, hand], col, lw)
        d.ellipse([(hand[0] - lw * 0.85) * S, (hand[1] - lw * 0.85) * S, (hand[0] + lw * 0.85) * S,
                   (hand[1] + lw * 0.85) * S], fill=rgba(col))
        # tronc
        line([hip, neck], ink, lw * 1.08)
        # accessoires sur le corps
        self._body_acc(d, neck, hip, lean, lw, h, look, S)
        # membres avant
        knee, foot, col = legs[1]
        line([hip, knee, foot], col, lw)
        self._foot(d, foot, look, col, lw, S)
        el, hand, col = arms[1]
        line([sh, el, hand], col, lw)
        d.ellipse([(hand[0] - lw * 0.9) * S, (hand[1] - lw * 0.9) * S, (hand[0] + lw * 0.9) * S,
                   (hand[1] + lw * 0.9) * S], fill=rgba(col))
        if S > 1:
            lay = lay.resize((lw_, lh_), Image.LANCZOS)
        # tête (patch ombré) + visage dessiné sur un calque à part
        hx, hy = head
        self._hair_back(lay, hx, hy, R, look, t)
        outline_r = R + max(2, lw * 0.42)
        paste_c(lay, qball(outline_r, ink, gloss=0.0, light=(0, 0)), hx, hy)
        paste_c(lay, qball(R, self.skin, rim=light, gloss=0.25), hx, hy)
        self._face(lay, hx, hy, R, fd, t, look, gaze, talk, tilt, mouth_open, blink_seed)
        self._hair_front(lay, hx, hy, R, look, t)
        self._hat(lay, hx, hy, R, look)
        if alpha < 255:
            a = np.array(lay)
            a[:, :, 3] = (a[:, :, 3].astype(np.float32) * alpha / 255).astype(np.uint8)
            lay = Image.fromarray(a)
        dst.alpha_composite(lay, (int(round(x - ox)), int(round(y - oy))))
        return (x - ox + hx, y - oy + hy, R)   # position de la tête (utile pour les bulles, étiquettes)

    # -------------------------------------------------------------- détails
    def _foot(self, d, foot, look, col, lw, S):
        fx, fy = foot
        d.ellipse([(fx - lw * 0.6 + look * lw * 0.3) * S, (fy - lw * 0.55) * S,
                   (fx + lw * 1.1 + look * lw * 0.3) * S, (fy + lw * 0.45) * S], fill=rgba(col))

    def _body_acc(self, d, neck, hip, lean, lw, h, look, S):
        c = self.acc_col
        a = self.acc
        nx, ny = neck
        if a == "cravate":
            pts = [(nx, ny + lw * 0.6), (nx - lw * 0.9, ny + lw * 1.4), (nx - lw * 0.5, ny + 0.16 * h),
                   (nx, ny + 0.19 * h), (nx + lw * 0.5, ny + 0.16 * h), (nx + lw * 0.9, ny + lw * 1.4)]
            d.polygon([(px * S, py * S) for px, py in pts], fill=rgba(c), outline=rgba(shade(c, -0.4)))
        elif a == "echarpe":
            d.rounded_rectangle([(nx - lw * 2.2) * S, (ny - lw * 0.2) * S, (nx + lw * 2.2) * S, (ny + lw * 1.5) * S],
                                radius=lw * S, fill=rgba(c))
            d.polygon([((nx - look * lw) * S, ny * S), ((nx - look * lw * 0.2) * S, ny * S),
                       ((nx - look * lw * 1.8) * S, (ny + 0.13 * h) * S), ((nx - look * lw * 2.8) * S, (ny + 0.12 * h) * S)],
                      fill=rgba(shade(c, -0.12)))
        elif a == "noeud":
            for sgn in (-1, 1):
                d.polygon([(nx * S, (ny + lw) * S), ((nx + sgn * lw * 2.2) * S, (ny) * S),
                           ((nx + sgn * lw * 2.2) * S, (ny + lw * 2.2) * S)], fill=rgba(c))
            d.ellipse([(nx - lw * 0.6) * S, (ny + lw * 0.4) * S, (nx + lw * 0.6) * S, (ny + lw * 1.6) * S],
                      fill=rgba(shade(c, -0.2)))
        elif a == "collier":
            d.arc([(nx - lw * 2.4) * S, (ny - lw * 1.2) * S, (nx + lw * 2.4) * S, (ny + lw * 2.6) * S], 20, 160,
                  fill=rgba(c), width=int(lw * 0.5 * S))
            d.ellipse([(nx - lw * 0.7) * S, (ny + lw * 1.9) * S, (nx + lw * 0.7) * S, (ny + lw * 3.3) * S], fill=rgba(c))
        elif a == "medaille":
            d.line([((nx - lw) * S, ny * S), (nx * S, (ny + lw * 3) * S), ((nx + lw) * S, ny * S)], fill=rgba((200, 60, 70)),
                   width=int(lw * 0.5 * S))
            d.ellipse([(nx - lw * 1.1) * S, (ny + lw * 2.6) * S, (nx + lw * 1.1) * S, (ny + lw * 4.8) * S],
                      fill=rgba((250, 200, 60)), outline=rgba((180, 130, 20)), width=int(lw * 0.3 * S))
        elif a == "tablier":
            d.rounded_rectangle([(nx - lw * 2) * S, (ny + lw * 2) * S, (nx + lw * 2) * S, (hip[1] + lw * 2) * S],
                                radius=lw * S, fill=rgba(c))
        elif a == "sac":
            d.line([((nx - look * lw) * S, ny * S), ((hip[0] + look * lw * 2.5) * S, (hip[1] - lw) * S)],
                   fill=rgba(shade(c, -0.3)), width=int(lw * 0.5 * S))
            d.rounded_rectangle([(hip[0] + look * lw * 1.2 - lw * 1.6) * S, (hip[1] - lw * 2.2) * S,
                                 (hip[0] + look * lw * 1.2 + lw * 1.6) * S, (hip[1] + lw * 0.8) * S],
                                radius=lw * 0.6 * S, fill=rgba(c))

    def _hair_back(self, lay, hx, hy, R, look, t):
        c = self.hair_col
        if self.hair in ("long", "queue"):
            d = ImageDraw.Draw(lay)
            if self.hair == "long":
                d.polygon([(hx - R * 1.06, hy - R * 0.2), (hx + R * 1.06, hy - R * 0.2), (hx + R * 0.95, hy + R * 1.15),
                           (hx + R * 0.35, hy + R * 1.3), (hx - R * 0.35, hy + R * 1.3), (hx - R * 0.95, hy + R * 1.15)],
                          fill=rgba(shade(c, -0.15)))
            else:
                sw = math.sin(t * 3) * R * 0.08
                paste_c(lay, ball(R * 0.42, R * 0.75, c, gloss=0.2), hx - look * R * 1.05 + sw, hy + R * 0.25)
        elif self.hair == "chignon":
            paste_c(lay, ball(R * 0.48, R * 0.44, c, gloss=0.3), hx - look * R * 0.2, hy - R * 1.02)
        elif self.hair == "boucles":
            for i in range(9):
                a = math.pi * (0.95 + i * 0.14)
                paste_c(lay, ball(R * 0.34, R * 0.34, c, gloss=0.25), hx + math.cos(a) * R * 0.98,
                        hy + math.sin(a) * R * 0.9)

    def _hair_front(self, lay, hx, hy, R, look, t):
        c = self.hair_col
        hs = self.hair
        if hs in (None, "chauve"):
            return
        d = ImageDraw.Draw(lay)
        if hs in ("court", "long", "queue", "chignon"):
            # calotte de cheveux sur le haut du crâne avec une mèche
            cap = Image.new("RGBA", lay.size, (0, 0, 0, 0))
            paste_c(cap, ball(R * 1.06, R * 1.06, c, gloss=0.35), hx, hy)
            mask = Image.new("L", lay.size, 0)
            md = ImageDraw.Draw(mask)
            md.pieslice([hx - R * 1.2, hy - R * 1.2, hx + R * 1.2, hy + R * 1.2], 180, 360, fill=255)
            md.ellipse([hx - R * 1.3, hy - R * 0.62, hx + R * 1.3, hy + R * 0.2], fill=0)
            md.polygon([(hx + look * R * 0.05, hy - R * 0.5), (hx + look * R * 0.75, hy - R * 0.62),
                        (hx + look * R * 0.15, hy - R * 0.2)], fill=255)
            lay.paste(cap, (0, 0), Image.fromarray(np.minimum(np.array(mask), np.array(cap)[:, :, 3])))
        elif hs == "pic":
            for i, (dx, hgt) in enumerate(((-0.45, 0.45), (-0.1, 0.62), (0.28, 0.5), (0.6, 0.32))):
                bx = hx + dx * R * look
                d.polygon([(bx - R * 0.22, hy - R * 0.82), (bx + R * 0.05 * look, hy - R * (0.9 + hgt)),
                           (bx + R * 0.24, hy - R * 0.8)], fill=rgba(c))
        elif hs == "meche":
            d.chord([hx - R, hy - R, hx + R, hy + R * 0.2], 190, 350, fill=rgba(c))
            d.polygon([(hx - look * R * 0.6, hy - R * 0.55), (hx + look * R * 0.9, hy - R * 0.75),
                       (hx + look * R * 0.35, hy - R * 0.15)], fill=rgba(c))
        elif hs == "boucles":
            for i in range(6):
                a = math.pi * (1.1 + i * 0.16)
                paste_c(lay, ball(R * 0.3, R * 0.3, c, gloss=0.25), hx + math.cos(a) * R * 0.82,
                        hy + math.sin(a) * R * 0.82)
        elif hs == "touffe":
            for k in range(3):
                a = -math.pi / 2 + (k - 1) * 0.35
                x1, y1 = hx + math.cos(a) * R * 0.95, hy + math.sin(a) * R * 0.95
                d.line([(x1, y1), (x1 + math.cos(a) * R * 0.38, y1 + math.sin(a) * R * 0.38)], fill=rgba(c),
                       width=int(R * 0.12))

    def _hat(self, lay, hx, hy, R, look):
        if not self.hat:
            return
        c = self.hat_col
        d = ImageDraw.Draw(lay)
        if self.hat == "casquette":
            d.chord([hx - R * 1.02, hy - R * 1.08, hx + R * 1.02, hy + R * 0.5], 180, 360, fill=rgba(c))
            d.rounded_rectangle([hx + (look * R * 0.2) - R * 0.1 + (R * 0.5 if look > 0 else -R * 1.4),
                                 hy - R * 0.38, hx + (look * R * 0.2) + (R * 1.4 if look > 0 else -R * 0.5),
                                 hy - R * 0.24], radius=R * 0.07, fill=rgba(shade(c, -0.25)))
        elif self.hat == "chapeau":
            d.ellipse([hx - R * 1.45, hy - R * 0.92, hx + R * 1.45, hy - R * 0.6], fill=rgba(shade(c, -0.2)))
            d.rounded_rectangle([hx - R * 0.78, hy - R * 1.55, hx + R * 0.78, hy - R * 0.72], radius=R * 0.25, fill=rgba(c))
            d.rectangle([hx - R * 0.78, hy - R * 0.95, hx + R * 0.78, hy - R * 0.8], fill=rgba(shade(c, 0.35)))
        elif self.hat == "haut_de_forme":
            d.ellipse([hx - R * 1.3, hy - R * 0.95, hx + R * 1.3, hy - R * 0.65], fill=rgba(c))
            d.rectangle([hx - R * 0.7, hy - R * 2.0, hx + R * 0.7, hy - R * 0.8], fill=rgba(c))
            d.rectangle([hx - R * 0.7, hy - R * 1.05, hx + R * 0.7, hy - R * 0.88], fill=rgba((200, 40, 60)))
        elif self.hat == "couronne":
            g = (250, 205, 60)
            pts = [(hx - R * 0.75, hy - R * 0.82), (hx - R * 0.8, hy - R * 1.55), (hx - R * 0.4, hy - R * 1.15),
                   (hx, hy - R * 1.7), (hx + R * 0.4, hy - R * 1.15), (hx + R * 0.8, hy - R * 1.55), (hx + R * 0.75, hy - R * 0.82)]
            d.polygon(pts, fill=rgba(g), outline=rgba((170, 120, 20)))
            for k in (-0.45, 0, 0.45):
                d.ellipse([hx + k * R - R * 0.09, hy - R * 1.05, hx + k * R + R * 0.09, hy - R * 0.87], fill=rgba((220, 40, 70)))
        elif self.hat == "bonnet":
            d.chord([hx - R * 1.04, hy - R * 1.12, hx + R * 1.04, hy + R * 0.4], 180, 360, fill=rgba(c))
            d.rounded_rectangle([hx - R * 1.06, hy - R * 0.5, hx + R * 1.06, hy - R * 0.25], radius=R * 0.1,
                                fill=rgba(shade(c, 0.3)))
            paste_c(lay, ball(R * 0.26, R * 0.26, shade(c, 0.5)), hx, hy - R * 1.12)

    def _face(self, lay, hx, hy, R, fd, t, look, gaze, talk, tilt, mouth_open, seed):
        d = ImageDraw.Draw(lay)
        fx = hx + look * R * 0.14 + gaze[0] * R * 0.08
        fy = hy + R * 0.05 + gaze[1] * R * 0.05
        eyes = fd.get("eyes", "normal")
        brows = fd.get("brows", "neutre")
        mouth = fd.get("mouth", "plate")
        # clignement
        blink = ((t + 1.3 + seed * 0.77) % 3.7) < 0.12 and eyes not in ("fermes", "heureux", "fermes_tristes", "vides")
        ex = R * 0.38
        ey = fy - R * 0.12
        er_x, er_y = R * 0.27, R * 0.34
        if eyes == "grands":
            er_x, er_y = R * 0.32, R * 0.4
        ink = self.ink
        for side in (-1, 1):
            cx = fx + side * ex
            if eyes in ("heureux",):
                d.arc([cx - er_x, ey - er_y * 0.6, cx + er_x, ey + er_y * 0.9], 200, 340, fill=rgba(ink), width=int(R * 0.09))
                continue
            if eyes in ("fermes", "fermes_tristes") or blink:
                if eyes == "fermes_tristes":
                    d.arc([cx - er_x, ey - er_y * 0.9, cx + er_x, ey + er_y * 0.5], 20, 160, fill=rgba(ink), width=int(R * 0.08))
                else:
                    d.arc([cx - er_x, ey - er_y * 0.7, cx + er_x, ey + er_y * 0.6], 20, 160, fill=rgba(ink), width=int(R * 0.08))
                continue
            # globe
            d.ellipse([cx - er_x - R * 0.03, ey - er_y - R * 0.03, cx + er_x + R * 0.03, ey + er_y + R * 0.03], fill=rgba(ink))
            d.ellipse([cx - er_x, ey - er_y, cx + er_x, ey + er_y], fill=(255, 255, 255, 255))
            if eyes == "vides":
                continue
            # pupille
            pr = R * (0.1 if eyes == "grands" else 0.16)
            px = cx + look * R * 0.07 + gaze[0] * er_x * 0.45
            py = ey + R * 0.04 + gaze[1] * er_y * 0.4
            if eyes == "etoiles":
                self._star(d, px, py, pr * 1.5, (250, 190, 40))
            else:
                d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=rgba(ink))
                d.ellipse([px - pr * 0.55 - pr * 0.25, py - pr * 0.75, px - pr * 0.05, py - pr * 0.2], fill=(255, 255, 255, 255))
                d.ellipse([px + pr * 0.2, py + pr * 0.2, px + pr * 0.5, py + pr * 0.5], fill=(255, 255, 255, 200))
            # paupières (dessinées dans un calque limité au globe de l'oeil)
            if eyes in ("mi_clos", "tristes", "colere"):
                lid = Image.new("RGBA", lay.size, (0, 0, 0, 0))
                ld = ImageDraw.Draw(lid)
                skin = rgba(shade(self.skin, -0.06))
                inner = -side
                hi = ey - er_y - 3
                if eyes == "mi_clos":
                    pts = [(cx - er_x - 3, hi), (cx + er_x + 3, hi), (cx + er_x + 3, ey - er_y * 0.05), (cx - er_x - 3, ey - er_y * 0.05)]
                    edge = [pts[3], pts[2]]
                elif eyes == "tristes":
                    pts = [(cx + inner * er_x * 1.1, hi), (cx - inner * er_x * 1.1, hi), (cx - inner * er_x * 1.1, ey - er_y * 0.15)]
                    edge = [(cx + inner * er_x * 1.1, hi), pts[2]]
                else:
                    pts = [(cx + inner * er_x * 1.1, hi), (cx - inner * er_x * 1.1, hi), (cx + inner * er_x * 1.1, ey - er_y * 0.1)]
                    edge = [(cx - inner * er_x * 1.1, hi), pts[2]]
                ld.polygon(pts, fill=skin)
                ld.line(edge, fill=rgba(ink), width=int(R * 0.08))
                m = Image.new("L", lay.size, 0)
                ImageDraw.Draw(m).ellipse([cx - er_x - R * 0.03, ey - er_y - R * 0.03, cx + er_x + R * 0.03, ey + er_y + R * 0.03], fill=255)
                lay.paste(lid, (0, 0), Image.fromarray(np.minimum(np.array(m), np.array(lid)[:, :, 3])))
        # sourcils
        by = ey - er_y - R * 0.16
        bw = int(R * 0.09)
        for side in (-1, 1):
            cx = fx + side * ex
            inner, outer = cx - side * er_x * 0.8, cx + side * er_x * 0.9
            if brows == "hauts":
                d.arc([cx - er_x, by - R * 0.2, cx + er_x, by + R * 0.12], 200, 340, fill=rgba(ink), width=bw)
            elif brows == "colere":
                d.line([(outer, by - R * 0.12), (inner, by + R * 0.1)], fill=rgba(ink), width=bw)
            elif brows == "tristes":
                d.line([(outer, by + R * 0.06), (inner, by - R * 0.12)], fill=rgba(ink), width=bw)
            elif brows == "un_haut" and side == look:
                d.line([(outer, by - R * 0.18), (inner, by - R * 0.06)], fill=rgba(ink), width=bw)
            else:
                d.line([(outer, by), (inner, by)], fill=rgba(ink), width=bw)
        if self.glasses:
            for side in (-1, 1):
                cx = fx + side * ex
                d.ellipse([cx - er_x * 1.3, ey - er_y * 1.15, cx + er_x * 1.3, ey + er_y * 1.15], outline=rgba(ink),
                          width=int(R * 0.06))
            d.line([(fx - ex + er_x * 1.3, ey), (fx + ex - er_x * 1.3, ey)], fill=rgba(ink), width=int(R * 0.05))
        # joues
        if fd.get("blush"):
            for side in (-1, 1):
                cx = fx + side * ex * 1.25
                lay.alpha_composite(_blush(R), (int(cx - R * 0.2), int(ey + er_y * 0.9)))
        # bouche
        my = fy + R * 0.48
        mw = R * 0.34
        lw = int(max(2, R * 0.08))
        mo = mouth
        if talk:
            k = (math.sin(t * 19) + math.sin(t * 13.3)) * 0.5
            if mo in ("plate", "sourire", "coin", "triste") and k > 0.1:
                mo = "ouverte_petite"
        if mouth_open is not None:
            mo = mouth_open
        red = (170, 40, 60)
        if mo == "sourire":
            d.arc([fx - mw, my - mw * 0.9, fx + mw, my + mw * 0.6], 20, 160, fill=rgba(ink), width=lw)
        elif mo == "grand_sourire":
            d.chord([fx - mw * 1.3, my - mw * 0.9, fx + mw * 1.3, my + mw * 1.0], 0, 180, fill=rgba(ink))
            d.chord([fx - mw * 0.7, my + mw * 0.2, fx + mw * 0.7, my + mw * 0.95], 0, 180, fill=rgba(red))
        elif mo in ("ouverte", "ouverte_petite"):
            k = 1.0 if mo == "ouverte" else 0.55
            d.ellipse([fx - mw * 0.9, my - mw * 0.35 * k, fx + mw * 0.9, my + mw * 0.95 * k], fill=rgba(ink))
            d.ellipse([fx - mw * 0.5, my + mw * 0.35 * k, fx + mw * 0.5, my + mw * 0.85 * k], fill=rgba(red))
        elif mo == "o":
            d.ellipse([fx - mw * 0.42, my - mw * 0.3, fx + mw * 0.42, my + mw * 0.75], fill=rgba(ink))
        elif mo == "cri":
            d.ellipse([fx - mw * 0.75, my - mw * 0.5, fx + mw * 0.75, my + mw * 1.6], fill=rgba(ink))
            d.ellipse([fx - mw * 0.45, my + mw * 0.75, fx + mw * 0.45, my + mw * 1.45], fill=rgba(red))
        elif mo == "triste":
            d.arc([fx - mw, my + mw * 0.1, fx + mw, my + mw * 1.4], 200, 340, fill=rgba(ink), width=lw)
        elif mo == "tremble":
            pts = []
            for i in range(9):
                u = i / 8
                pts.append((fx - mw + u * 2 * mw, my + mw * 0.35 + math.sin(u * math.pi * 4 + t * 30) * mw * 0.12))
            d.line(pts, fill=rgba(ink), width=lw, joint="curve")
        elif mo == "coin":
            d.line([(fx - mw * 0.8, my + mw * 0.3), (fx + mw * 0.4, my + mw * 0.25)], fill=rgba(ink), width=lw)
            d.arc([fx + mw * 0.1, my - mw * 0.35, fx + mw * 0.9, my + mw * 0.35], 0, 110, fill=rgba(ink), width=lw)
        elif mo == "dents":
            d.rounded_rectangle([fx - mw, my - mw * 0.1, fx + mw, my + mw * 0.7], radius=mw * 0.2, fill=(255, 255, 255, 255),
                                outline=rgba(ink), width=lw)
            d.line([(fx - mw, my + mw * 0.3), (fx + mw, my + mw * 0.3)], fill=rgba(ink), width=max(1, lw // 2))
            for k in (-0.5, 0, 0.5):
                d.line([(fx + k * mw, my - mw * 0.1), (fx + k * mw, my + mw * 0.7)], fill=rgba(ink), width=max(1, lw // 2))
        elif mo == "bisou":
            d.ellipse([fx - mw * 0.25, my, fx + mw * 0.25, my + mw * 0.5], outline=rgba(ink), width=lw)
        else:  # plate
            d.line([(fx - mw * 0.7, my + mw * 0.3), (fx + mw * 0.7, my + mw * 0.3)], fill=rgba(ink), width=lw)
        # larmes, sueur, veine
        if fd.get("tears"):
            for side in (-1, 1):
                cx = fx + side * ex
                k = (t * 1.6 + (side + 1) * 0.37) % 1.0
                ty = ey + er_y * 0.6 + k * R * 0.9
                d.ellipse([cx - R * 0.07, ty - R * 0.1, cx + R * 0.07, ty + R * 0.08], fill=(110, 190, 255, int(255 * (1 - k))))
                d.line([(cx, ey + er_y * 0.5), (cx, ey + er_y * 0.5 + R * 0.5)], fill=(140, 205, 255, 160), width=int(R * 0.06))
        if fd.get("sweat"):
            k = (t * 0.9) % 1.0
            sx, sy = hx - look * R * 0.8, hy - R * 0.55 + k * R * 0.4
            d.polygon([(sx, sy - R * 0.2), (sx - R * 0.1, sy + R * 0.02), (sx + R * 0.1, sy + R * 0.02)], fill=(150, 210, 255, 230))
            d.ellipse([sx - R * 0.1, sy - R * 0.05, sx + R * 0.1, sy + R * 0.13], fill=(150, 210, 255, 230))
        if fd.get("vein"):
            vx, vy = hx + look * R * 0.55, hy - R * 0.62
            for a in range(4):
                ang = a * math.pi / 2 + 0.6
                d.arc([vx + math.cos(ang) * R * 0.12 - R * 0.1, vy + math.sin(ang) * R * 0.12 - R * 0.1,
                       vx + math.cos(ang) * R * 0.12 + R * 0.1, vy + math.sin(ang) * R * 0.12 + R * 0.1],
                      math.degrees(ang) + 90, math.degrees(ang) + 200, fill=(220, 40, 50, 255), width=int(R * 0.05))

    def _star(self, d, x, y, r, col):
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            rr = r if i % 2 == 0 else r * 0.45
            pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
        d.polygon(pts, fill=rgba(col))


def qball(r, col, **kw):
    """ball() mis en cache par tailles arrondies puis redimensionné (rapide pendant les zooms)."""
    step = max(1.0, r * 0.05)
    rq = max(2, int(round(r / step) * step))
    b = ball(rq, rq, col, **kw)
    if rq == int(r):
        return b
    size = (max(2, int(b.width * r / rq)), max(2, int(b.height * r / rq)))
    return b.resize(size, Image.BILINEAR)


def _blush(R):
    from core import _cache
    key = ("blush", int(R))
    if key in _cache:
        return _cache[key]
    w, h = int(R * 0.4) + 2, int(R * 0.22) + 2
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    m = np.clip(1 - np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2)), 0, 1)
    a = np.zeros((h, w, 4), np.uint8)
    a[:, :, :3] = (255, 120, 140)
    a[:, :, 3] = (m * 170).astype(np.uint8)
    img = Image.fromarray(a)
    _cache[key] = img
    return img
