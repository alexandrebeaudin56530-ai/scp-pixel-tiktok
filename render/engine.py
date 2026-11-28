"""Moteur d'animation pixel art : décors, personnages et créatures dessinés et animés par le programme.

Tout est dessiné sur une grille basse résolution (135 x 240), puis agrandi x8.
Aucune image externe : le style reste 100 % rétro.
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw

GW, GH = 135, 240
FLOOR = 186          # ligne des pieds
INK = (10, 9, 14)    # contour des sprites


def hexc(s):
    s = s.lstrip("#"); return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def sh(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)


def mix(a, b, k):
    return tuple(int(a[i] * (1 - k) + b[i] * k) for i in range(3))


# =================================================================== DÉCORS
# Chaque décor renvoie (image, lumières). Lumière = (x, y, rayon, intensité, clignote)

def bg_corridor(ww, seed, opt):
    im = Image.new("RGB", (ww, GH), (16, 18, 20)); d = ImageDraw.Draw(im)
    wall, wall2, seam = (40, 56, 52), (46, 64, 60), (26, 36, 34)
    if opt.get("variant") == "grey":
        wall, wall2, seam = (52, 54, 60), (60, 62, 68), (34, 36, 40)
    d.rectangle((0, 0, ww, 56), fill=(18, 20, 22))
    for y in (46, 51):
        d.rectangle((0, y, ww, y + 3), fill=(44, 46, 50)); d.line((0, y, ww, y), fill=(70, 72, 76))
    d.rectangle((0, 57, ww, FLOOR), fill=wall)
    for x in range(0, ww, 22):
        d.rectangle((x, 60, x + 20, 104), fill=wall2); d.rectangle((x, 108, x + 20, 150), fill=wall2)
        d.line((x + 21, 57, x + 21, FLOOR), fill=seam)
        for yy in (62, 102, 110, 148):
            d.point((x + 2, yy), fill=(80, 96, 92)); d.point((x + 18, yy), fill=(80, 96, 92))
    for x in range(-10, ww + 10, 8):   # bande de danger
        d.polygon([(x, 160), (x + 4, 160), (x, 166), (x - 4, 166)], fill=(190, 160, 40))
    d.rectangle((0, 158, ww, 159), fill=seam); d.rectangle((0, 167, ww, 168), fill=seam)
    r = random.Random(seed)
    for x in range(30, ww - 20, 80):   # portes
        x += r.randint(-6, 6)
        d.rectangle((x, 112, x + 18, FLOOR), fill=(22, 30, 30), outline=(70, 84, 80))
        d.rectangle((x + 2, 114, x + 16, 130), fill=(14, 20, 22))
        d.rectangle((x + 20, 122, x + 22, 124), fill=(200, 40, 40) if r.random() < .5 else (40, 200, 90))
    for x in range(10, ww, 50):         # grilles d'aération
        d.rectangle((x, 72, x + 14, 80), fill=(24, 30, 30))
        for yy in range(73, 80, 2): d.line((x + 1, yy, x + 13, yy), fill=(54, 66, 64))
    d.rectangle((0, FLOOR, ww, GH), fill=(22, 26, 26))
    for y in range(FLOOR + 3, GH, 7): d.line((0, y, ww, y), fill=(28, 34, 34))
    lights = []
    for x in range(20, ww, 45):
        d.rectangle((x - 6, 56, x + 6, 58), fill=(230, 240, 220)); lights.append((x, 60, 70, 1.0, True))
    return im, lights


def bg_cell(ww, seed, opt):
    steel = opt.get("variant") == "steel"
    base = (52, 56, 62) if steel else (60, 58, 56)
    im = Image.new("RGB", (ww, GH), sh(base, .6)); d = ImageDraw.Draw(im)
    d.rectangle((0, 50, ww, FLOOR), fill=base)
    r = random.Random(seed)
    if steel:
        for x in range(0, ww, 16):
            d.line((x, 50, x, FLOOR), fill=sh(base, .75))
            for y in range(56, FLOOR, 18): d.point((x + 3, y), fill=sh(base, 1.4))
    else:
        for _ in range(40):
            x, y = r.randint(0, ww), r.randint(52, FLOOR - 4)
            d.rectangle((x, y, x + r.randint(2, 6), y + 1), fill=sh(base, .85))
        x, y = r.randint(20, ww - 20), 70
        for _ in range(12):   # fissure
            nx, ny = x + r.randint(-3, 3), y + r.randint(2, 5); d.line((x, y, nx, ny), fill=sh(base, .55)); x, y = nx, ny
    d.rectangle((4, 96, 34, FLOOR), fill=(70, 74, 80), outline=(30, 32, 36))     # porte blindée
    d.rectangle((8, 100, 30, FLOOR - 4), outline=(46, 48, 54))
    d.ellipse((13, 128, 25, 140), outline=(150, 150, 150)); d.line((19, 128, 19, 140), fill=(150, 150, 150)); d.line((13, 134, 25, 134), fill=(150, 150, 150))
    d.rectangle((ww - 18, 52, ww - 6, 58), fill=(40, 40, 46)); d.rectangle((ww - 22, 58, ww - 14, 62), fill=(30, 30, 34))  # caméra
    d.rectangle((0, FLOOR, ww, GH), fill=sh(base, .45))
    for y in range(FLOOR + 4, GH, 8): d.line((0, y, ww, y), fill=sh(base, .5))
    d.ellipse((ww // 2 - 5, FLOOR + 10, ww // 2 + 5, FLOOR + 13), fill=sh(base, .3))
    return im, [(ww // 2, 54, 85, 0.9, True), (ww - 18, 60, 6, 0.6, False)]


def bg_bedroom(ww, seed, opt):
    im = Image.new("RGB", (ww, GH), (24, 30, 58)); d = ImageDraw.Draw(im)
    for x in range(0, ww, 6): d.line((x, 0, x, 150), fill=(28, 36, 66))
    for x in range(3, ww, 12):
        for y in range(10, 150, 14): d.point((x, y), fill=(44, 54, 90))
    d.rectangle((0, 150, ww, FLOOR), fill=(58, 40, 30))
    for x in range(0, ww, 18): d.line((x, 150, x, FLOOR), fill=(42, 28, 22))
    d.line((0, 150, ww, 150), fill=(80, 58, 42))
    wx = ww // 2 + 10
    d.rectangle((wx - 26, 64, wx + 26, 112), fill=(150, 150, 160)); d.rectangle((wx - 23, 67, wx + 23, 109), fill=(14, 20, 46))
    d.line((wx, 67, wx, 109), fill=(150, 150, 160)); d.line((wx - 23, 88, wx + 23, 88), fill=(150, 150, 160))
    d.ellipse((wx + 10, 72, wx + 16, 78), fill=(220, 220, 210))
    for sx, sy in ((wx - 15, 74), (wx - 8, 96), (wx + 6, 100)): d.point((sx, sy), fill=(230, 230, 230))
    d.rectangle((wx - 34, 60, wx - 24, 116), fill=(150, 40, 40)); d.rectangle((wx + 24, 60, wx + 34, 116), fill=(150, 40, 40))
    d.rectangle((wx - 36, 58, wx + 36, 61), fill=(90, 60, 40))
    d.rectangle((14, 80, 34, 96), fill=(150, 110, 50)); d.rectangle((16, 82, 32, 94), fill=(60, 120, 140))
    d.polygon([(16, 94), (22, 86), (27, 92), (32, 88), (32, 94)], fill=(50, 90, 60))
    d.rectangle((0, FLOOR, ww, GH), fill=(40, 28, 22))
    for y in range(FLOOR + 3, GH, 6): d.line((0, y, ww, y), fill=(52, 36, 28))
    d.rectangle((8, 168, 70, 178), fill=(120, 80, 50)); d.rectangle((8, 160, 14, FLOOR), fill=(120, 80, 50))   # lit
    d.rectangle((66, 164, 70, FLOOR), fill=(120, 80, 50)); d.rectangle((14, 162, 66, 168), fill=(60, 80, 150))
    d.rectangle((14, 160, 26, 166), fill=(220, 220, 220))
    d.rectangle((84, 168, 100, FLOOR), fill=(120, 80, 50)); d.rectangle((84, 160, 100, 167), fill=(20, 20, 20))     # réveil
    d.text((86, 160), "3:00", fill=(230, 40, 40))
    return im, [(wx, 88, 60, 0.7, False), (92, 163, 12, 0.5, False)]


def bg_lab(ww, seed, opt):
    im = Image.new("RGB", (ww, GH), (70, 76, 78)); d = ImageDraw.Draw(im)
    for x in range(0, ww, 10):
        for y in range(52, FLOOR, 10): d.rectangle((x, y, x + 9, y + 9), outline=(60, 66, 68))
    d.rectangle((0, 0, ww, 50), fill=(30, 32, 34))
    r = random.Random(seed)
    for x in range(8, ww - 30, 44):
        d.rectangle((x, 150, x + 36, 154), fill=(90, 92, 96)); d.rectangle((x + 2, 154, x + 4, FLOOR), fill=(50, 52, 56)); d.rectangle((x + 32, 154, x + 34, FLOOR), fill=(50, 52, 56))
        d.rectangle((x + 6, 134, x + 22, 148), fill=(20, 24, 26), outline=(40, 44, 46)); d.rectangle((x + 12, 148, x + 16, 150), fill=(40, 44, 46))
        d.rectangle((x + 26, 92, x + 40, 94), fill=(80, 60, 40))
        for k in range(3): d.rectangle((x + 27 + k * 4, 84, x + 29 + k * 4, 92), fill=[(80, 160, 90), (160, 70, 60), (70, 110, 170)][(k + x) % 3])
    d.rectangle((0, FLOOR, ww, GH), fill=(54, 58, 60))
    for x in range(0, ww, 12): d.line((x, FLOOR, x, GH), fill=(48, 52, 54))
    return im, [(x, 52, 70, 1.0, True) for x in range(25, ww, 50)]


def bg_forest(ww, seed, opt):
    im = Image.new("RGB", (ww, GH)); d = ImageDraw.Draw(im)
    for y in range(GH):
        d.line((0, y, ww, y), fill=mix((8, 10, 28), (26, 30, 52), y / GH))
    r = random.Random(seed)
    for _ in range(40): d.point((r.randint(0, ww), r.randint(0, 120)), fill=(200, 200, 210))
    d.ellipse((ww - 40, 40, ww - 24, 56), fill=(230, 228, 210))
    for layer, col, base in ((0, (18, 24, 34), 150), (1, (10, 14, 20), 170)):
        for x in range(-10, ww + 10, 14 + layer * 6):
            x += r.randint(-4, 4); h = r.randint(70, 120)
            d.polygon([(x, base - h), (x - 12, base + 20), (x + 12, base + 20)], fill=col)
            d.rectangle((x - 2, base + 10, x + 2, FLOOR), fill=col)
    d.rectangle((0, FLOOR, ww, GH), fill=(14, 18, 16))
    for _ in range(60): d.point((r.randint(0, ww), r.randint(FLOOR, GH)), fill=(24, 34, 26))
    return im, [(ww - 32, 48, 90, 0.6, False)]


def bg_void(ww, seed, opt):
    im = Image.new("RGB", (ww, GH)); d = ImageDraw.Draw(im)
    for y in range(GH):
        d.line((0, y, ww, y), fill=mix((30, 6, 8), (4, 2, 4), abs(y - GH * .45) / (GH * .6)))
    return im, []


def bg_cube(ww, seed, opt):
    im, _ = bg_lab(ww, seed, opt); d = ImageDraw.Draw(im)
    d.rectangle((0, 50, ww, FLOOR), fill=(34, 38, 42))
    for x in range(0, ww, 12): d.line((x, 50, x, FLOOR), fill=(30, 34, 38))
    cx = ww // 2
    d.rectangle((cx - 40, 92, cx + 40, FLOOR), fill=(92, 96, 104), outline=(40, 42, 46))
    d.polygon([(cx - 40, 92), (cx - 28, 80), (cx + 52, 80), (cx + 40, 92)], fill=(116, 120, 128))
    d.polygon([(cx + 40, 92), (cx + 52, 80), (cx + 52, FLOOR - 12), (cx + 40, FLOOR)], fill=(70, 74, 80))
    for y in (104, 130, 156): d.line((cx - 40, y, cx + 40, y), fill=(76, 80, 88))
    for x in range(cx - 40, cx + 40, 6):
        d.polygon([(x, FLOOR - 6), (x + 3, FLOOR - 6), (x + 6, FLOOR), (x + 3, FLOOR)], fill=(190, 160, 40))
    d.rectangle((0, FLOOR, ww, GH), fill=(40, 42, 46))
    return im, [(cx, 52, 90, 1.0, True)]


def bg_lasers(ww, seed, opt):
    im = Image.new("RGB", (ww, GH), (14, 14, 18)); d = ImageDraw.Draw(im)
    for x in range(0, ww, 16):
        d.rectangle((x + 2, 70, x + 12, 80), fill=(30, 30, 36), outline=(50, 50, 58)); d.point((x + 7, 75), fill=(200, 40, 40))
    d.rectangle((0, FLOOR, ww, GH), fill=(22, 22, 28))
    for x in range(0, ww, 12):
        for y in range(FLOOR + 2, GH, 12): d.rectangle((x + 1, y, x + 10, y + 9), outline=(34, 34, 42))
    return im, []


def bg_spot(ww, seed, opt):
    """Salle noire éclairée par un projecteur au plafond (ouverture façon dossier)."""
    im = Image.new("RGB", (ww, GH), (8, 8, 10)); d = ImageDraw.Draw(im)
    for y in range(0, FLOOR):
        d.line((0, y, ww, y), fill=mix((10, 10, 12), (26, 24, 26), y / FLOOR))
    d.rectangle((0, FLOOR, ww, GH), fill=(14, 13, 15))
    for y in range(FLOOR + 4, GH, 9): d.line((0, y, ww, y), fill=(18, 17, 19))
    cx = ww // 2
    d.polygon([(cx - 10, 40), (cx + 10, 40), (cx + 46, FLOOR + 6), (cx - 46, FLOOR + 6)], fill=(40, 36, 38))
    d.ellipse((cx - 48, FLOOR - 4, cx + 48, FLOOR + 12), fill=(52, 48, 50))
    d.rectangle((cx - 6, 34, cx + 6, 40), fill=(60, 60, 64))
    return im, [(cx, 120, 95, 0.9, False)]


PLACES = {"corridor": bg_corridor, "cell": bg_cell, "bedroom": bg_bedroom, "lab": bg_lab, "forest": bg_forest,
          "void": bg_void, "spot": bg_spot, "cube": bg_cube, "lasers": bg_lasers}


# =================================================================== PERSONNAGES
HUMANS = {
    "guard": dict(body=(34, 38, 46), legs=(26, 28, 34), head=(20, 22, 26), face=(70, 80, 100), arm=(34, 38, 46)),
    "scientist": dict(body=(218, 220, 214), legs=(60, 62, 72), head=(70, 50, 36), face=(226, 186, 156), arm=(218, 220, 214)),
    "dclass": dict(body=(226, 116, 40), legs=(200, 100, 34), head=(40, 30, 24), face=(200, 150, 120), arm=(226, 116, 40)),
}


def draw_human(d, x, fy, kind, action, ph, facing, t, S=1.8):
    c = HUMANS.get(kind, HUMANS["guard"])
    k = lambda v: int(round(v * S))
    sw = {"walk": 3, "run": 5, "flee": 5}.get(action, 0) * math.sin(ph) * S
    bob = int(abs(math.sin(ph)) * 2) if action in ("walk", "run", "flee") else int((math.sin(t * 2) + 1) / 2)
    if action == "panic": x += int(math.sin(t * 40) * 2)
    hip = fy - k(12) - bob
    lw = k(3); aw = k(2)
    d.line((x - k(1), hip, x - k(1) + sw, fy), fill=sh(c["legs"], .8), width=lw)
    d.line((x + k(1), hip, x + k(1) - sw, fy), fill=c["legs"], width=lw)
    d.rectangle((x - k(4), hip - k(11), x + k(4), hip), fill=c["body"])
    if kind == "scientist":
        d.line((x, hip - k(10), x, hip), fill=sh(c["body"], .8))
    if kind == "guard":
        d.rectangle((x - k(4), hip - k(3), x + k(4), hip - k(2)), fill=(60, 54, 40))
    if action in ("panic", "flee"):
        d.line((x - k(3), hip - k(10), x - k(6), hip - k(18)), fill=c["arm"], width=aw); d.line((x + k(3), hip - k(10), x + k(6), hip - k(18)), fill=c["arm"], width=aw)
    elif action == "point":
        d.line((x, hip - k(9), x + facing * k(10), hip - k(10)), fill=c["arm"], width=aw)
    elif action == "flashlight":
        d.line((x, hip - k(9), x + facing * k(7), hip - k(7)), fill=c["arm"], width=aw)
        d.rectangle((x + facing * k(7) - 1, hip - k(8), x + facing * k(9), hip - k(6)), fill=(200, 200, 190))
    elif action == "type":
        d.line((x, hip - k(9), x + facing * k(6), hip - k(5) + int(math.sin(t * 20))), fill=c["arm"], width=aw)
    else:
        d.line((x - k(4) * facing, hip - k(10), x - k(4) * facing - sw, hip - k(2)), fill=sh(c["arm"], .8), width=aw)
        d.line((x + k(2) * facing, hip - k(10), x + k(2) * facing + sw, hip - k(2)), fill=c["arm"], width=aw)
    hy = hip - k(19)
    d.rectangle((x - k(3), hy, x + k(3), hy + k(7)), fill=c["face"])
    d.rectangle((x - k(3), hy - 1, x + k(3), hy + k(2)), fill=c["head"])
    if kind == "guard":
        d.rectangle((x - k(3), hy + k(2), x + k(3), hy + k(4)), fill=c["face"])
    d.rectangle((x + k(2) * facing, hy + k(4), x + k(2) * facing, hy + k(4) + 1), fill=(10, 10, 10))
    if action == "flashlight":
        return [(x + facing * k(30), hip - k(6), k(26), 0.9, False)]
    return []


# =================================================================== CRÉATURE PARAMÉTRABLE
class Creature:
    def __init__(self, P):
        self.P = P
        hm = P.get("height_m", 2.0)
        self.H = max(30, int(hm / 1.75 * 54 * P.get("scale", 1.0)))
        self.col = hexc(P.get("color", "#d8d4c8"))
        b = P.get("build", "thin")
        self.lw = max(2, int(self.H * {"thin": .05, "normal": .08, "bulky": .13}.get(b, .06)))
        self.tw = max(4, int(self.H * {"thin": .16, "normal": .24, "bulky": .38}.get(b, .2)))
        self.leg = int(self.H * .46 * P.get("legs", 1.0))
        self.torso = int(self.H * .32)
        self.head = max(4, int(self.H * .15 * P.get("head_size", 1.0)))
        am = P.get("arms_m")
        self.arm = int(am / 1.75 * 54 * P.get("scale", 1.0)) if am else int(self.H * .42 * P.get("arms", 1.0))

    def draw(self, d, x, fy, action, ph, facing, t, glow):
        P, H, col = self.P, self.H, self.col
        dark = sh(col, .62)
        if P.get("rigid"):
            action, ph = "idle", 0
        hunch = P.get("posture") == "hunched"
        lean = int(H * .12) if hunch else 0
        bob = 0
        if action == "run": lean += int(H * .12); bob = int(abs(math.sin(ph)) * 2)
        if action in ("cover", "scream", "cry"):
            x += int(math.sin(t * 30) * (1 if action == "cry" else 2))
        leg = self.leg
        if action == "sit":
            hip = (x, fy - int(H * .12))
            knee = (x + facing * int(H * .22), fy - int(H * .28)); foot = (x + facing * int(H * .3), fy)
            legs = [(knee, foot), ((knee[0] - facing * 2, knee[1] + 1), (foot[0] - facing * 3, fy))]
            sho = (x + facing * int(H * .1), hip[1] - self.torso + int(H * .06))
        elif action == "crawl":
            hip = (x - facing * int(H * .2), fy - int(leg * .6))
            s = math.sin(ph) * H * .12
            legs = [((hip[0] + s, fy - leg * .3), (hip[0] + s - facing * 3, fy)), ((hip[0] - s, fy - leg * .3), (hip[0] - s - facing * 3, fy))]
            sho = (hip[0] + facing * self.torso, hip[1] - 2)
        else:
            amp = {"walk": .22, "run": .42}.get(action, 0)
            s = math.sin(ph) * leg * amp
            hip = (x, fy - leg - bob)
            k1 = (x + s * .6 + facing * 1, fy - leg // 2); k2 = (x - s * .6 + facing * 1, fy - leg // 2)
            legs = [(k2, (x - s, fy)), (k1, (x + s, fy))]
            sway = math.sin(t * 1.6) * 1 if action == "idle" else 0
            sho = (x + facing * lean + sway, hip[1] - self.torso)
        # bras
        A = self.arm
        sw = math.sin(ph + math.pi) * A * {"walk": .25, "run": .45}.get(action, 0)
        hx = sho[0] + facing * int(self.head * .2); hy = sho[1] - self.head - 1
        if action in ("cover", "scream", "cry"):
            hands = [((sho[0] - facing * 4, sho[1] + 4), (hx - facing * 1, hy + 2)), ((sho[0] + facing * 5, sho[1] + 4), (hx + facing * 2, hy + 3))]
        elif action in ("reach", "lunge"):
            hands = [((sho[0] + facing * A * .5, sho[1] + 2), (sho[0] + facing * A, sho[1] - 2)), ((sho[0] + facing * A * .45, sho[1] + 4), (sho[0] + facing * A * .95, sho[1] + 2))]
        elif action == "sit":
            hands = [((sho[0] + facing * A * .3, sho[1] + A * .35), (legs[0][0][0] + facing * 2, legs[0][0][1])), ((sho[0] + facing * A * .25, sho[1] + A * .4), (legs[0][0][0], legs[0][0][1] + 3))]
        elif action == "crawl":
            s2 = math.sin(ph + math.pi) * H * .12
            hands = [((sho[0] + s2, fy - A * .5), (sho[0] + s2 + facing * 4, fy)), ((sho[0] - s2, fy - A * .5), (sho[0] - s2 + facing * 4, fy))]
        else:
            hang = math.sin(t * 1.6) * 1
            hands = [((sho[0] - facing * 2 - sw * .5, sho[1] + A * .5), (sho[0] - facing * 1 - sw + hang, sho[1] + A)),
                     ((sho[0] + facing * 2 + sw * .5, sho[1] + A * .5), (sho[0] + facing * 2 + sw + hang, sho[1] + A))]
        lw = self.lw
        # membres arrière
        (kn, ft) = legs[0]; d.line([hip, kn, ft], fill=dark, width=lw, joint="curve")
        (el, hd) = hands[0]; d.line([sho, el, hd], fill=dark, width=max(2, lw - 1), joint="curve")
        # extras
        if P.get("tail"):
            pts = [(hip[0] - facing * (i * 3), hip[1] + math.sin(t * 3 + i * .6) * 3 + i) for i in range(8)]
            d.line(pts, fill=dark, width=max(2, lw - 1))
        for k in range(P.get("tentacles", 0)):
            pts = [(sho[0] - facing * (2 + i * 2), sho[1] + 4 + k * 3 + math.sin(t * 4 + i * .8 + k) * 3 + i) for i in range(10)]
            d.line(pts, fill=dark, width=2)
        # torse
        tw = self.tw
        d.polygon([(hip[0] - tw * .35, hip[1]), (hip[0] + tw * .35, hip[1]), (sho[0] + tw * .5, sho[1] + 2), (sho[0] - tw * .5, sho[1] + 2)], fill=col)
        if P.get("ribs"):
            for i in range(3):
                yy = sho[1] + 4 + i * 3; d.line((sho[0] - tw * .3, yy, sho[0] + tw * .3, yy), fill=dark)
        if P.get("spikes"):
            for i in range(4):
                px = sho[0] - facing * tw * .4; py = sho[1] + 2 + i * 4
                d.polygon([(px, py), (px - facing * 4, py + 1), (px, py + 3)], fill=dark)
        r = random.Random(7)
        for m in P.get("marks", []):
            for _ in range(3):
                mx = r.uniform(hip[0] - tw * .3, hip[0] + tw * .3); my = r.uniform(sho[1] + 3, hip[1] - 2)
                d.line((mx, my, mx + r.randint(-2, 2), my + r.randint(1, 4)), fill=hexc(m))
        # tête
        hs = self.head; shape = P.get("head", "oval")
        if action == "scream": hy += int(math.sin(t * 25) * 1)
        box = {"oval": (hx - hs * .4, hy - hs * .5, hx + hs * .4, hy + hs * .5),
               "round": (hx - hs * .5, hy - hs * .5, hx + hs * .5, hy + hs * .5),
               "long": (hx - hs * .32, hy - hs * .75, hx + hs * .32, hy + hs * .45),
               "wide": (hx - hs * .65, hy - hs * .4, hx + hs * .65, hy + hs * .45)}.get(shape)
        if shape == "square":
            d.rectangle((hx - hs * .45, hy - hs * .5, hx + hs * .45, hy + hs * .5), fill=col)
        elif shape == "skull":
            d.ellipse((hx - hs * .45, hy - hs * .55, hx + hs * .45, hy + hs * .3), fill=col)
            d.rectangle((hx - hs * .28, hy + hs * .1, hx + hs * .28, hy + hs * .5), fill=col)
        elif shape == "snout":
            d.ellipse((hx - hs * .4, hy - hs * .45, hx + hs * .4, hy + hs * .4), fill=col)
            d.polygon([(hx, hy - hs * .2), (hx + facing * hs * 1.1, hy + hs * .05), (hx + facing * hs * 1.0, hy + hs * .35), (hx, hy + hs * .35)], fill=col)
        elif shape != "none":
            d.ellipse(box, fill=col)
        if P.get("hair") == "long":
            for i in range(-2, 3):
                d.line((hx + i * 1.5, hy - hs * .45, hx + i * 2 - facing, hy + hs * .9), fill=(20, 18, 18), width=1)
        # yeux et bouche
        E = P.get("eyes", {}); ecol = hexc(E.get("color", "#101010"))
        n = E.get("count", 2)
        ex = hx + facing * hs * .12
        for i in range(n):
            off = (i - (n - 1) / 2) * max(2, hs * .3)
            es = E.get("size", 1); px_, py_ = int(round(ex + off)), int(round(hy - hs * .12))
            d.rectangle((px_ - es + 1, py_, px_ + es - 1, py_ + es - 1), fill=ecol)
            if E.get("glow"): glow.append((ex + off, hy - hs * .1, 6, 0.8, False))
        mouth = P.get("mouth", "none")
        open_ = action in ("scream", "lunge")
        my = hy + hs * .22
        if mouth == "jaw" and open_:
            jh = hs * (1.1 + .3 * math.sin(t * 12))
            d.polygon([(hx - hs * .3, my - 1), (hx + hs * .3, my - 1), (hx + hs * .2, my + jh), (hx - hs * .2, my + jh)], fill=(20, 6, 8))
            for k in range(-2, 3): d.point((hx + k * 1.5, my), fill=(240, 240, 230))
        elif mouth in ("teeth", "jaw"):
            d.line((hx - hs * .25, my, hx + hs * .25, my), fill=(20, 8, 8), width=2 if open_ else 1)
            for k in range(-1, 2): d.point((hx + k * 2, my), fill=(240, 240, 230))
        elif mouth == "slit":
            d.line((hx - hs * .2, my, hx + hs * .2, my), fill=(20, 8, 8))
        elif mouth == "smile":
            d.line((hx - hs * .25, my - 1, hx, my + 1, hx + hs * .25, my - 1), fill=(150, 30, 30))
        # membres avant
        (kn, ft) = legs[1]; d.line([hip, kn, ft], fill=col, width=lw, joint="curve")
        (el, hd) = hands[1]; d.line([sho, el, hd], fill=col, width=max(2, lw - 1), joint="curve")
        if P.get("claws"):
            for k in (-2, 0, 2): d.line((hd[0], hd[1], hd[0] + facing * 2 + k * .5, hd[1] + 3), fill=(230, 230, 220))

    def closeup(self, d, cx, cy, size, action, t, glow):
        P, col = self.P, self.col
        dark = sh(col, .55)
        if action == "scream": cx += int(math.sin(t * 30) * 2)
        R = size
        d.ellipse((cx - R * .78, cy - R, cx + R * .78, cy + R * .9), fill=dark)
        d.ellipse((cx - R * .72, cy - R * .96, cx + R * .7, cy + R * .82), fill=col)
        E = P.get("eyes", {}); ecol = hexc(E.get("color", "#101010"))
        n = E.get("count", 2)
        for i in range(n):
            ex = cx + (i - (n - 1) / 2) * R * .55
            d.ellipse((ex - R * .16, cy - R * .38, ex + R * .16, cy - R * .14), fill=sh(col, .4))
            d.ellipse((ex - R * .09, cy - R * .32, ex + R * .09, cy - R * .2), fill=ecol)
            if E.get("glow"): glow.append((ex, cy - R * .26, 14, 1.0, False))
        mouth = P.get("mouth", "none")
        if mouth in ("jaw", "teeth") or action == "scream":
            op = {"scream": .9 + .2 * math.sin(t * 10), "open": .6}.get(action, .08)
            if mouth == "jaw" and action == "scream": op *= 1.6
            top, bot = cy + R * .2, cy + R * .2 + R * op
            d.ellipse((cx - R * .32, top - 2, cx + R * .32, bot), fill=(18, 4, 6))
            for k in range(-3, 4):
                tx = cx + k * R * .08
                d.polygon([(tx - 2, top), (tx + 2, top), (tx, top + 4)], fill=(236, 232, 220))
                if op > .3: d.polygon([(tx - 2, bot - 1), (tx + 2, bot - 1), (tx, bot - 5)], fill=(236, 232, 220))
        elif mouth == "smile":
            d.line((cx - R * .3, cy + R * .3, cx, cy + R * .4, cx + R * .3, cy + R * .3), fill=(150, 30, 30), width=3)
        for m in P.get("marks", []):
            r = random.Random(hash(m) & 255)
            for _ in range(4):
                mx, my = cx + r.uniform(-R * .5, R * .5), cy + r.uniform(-R * .7, R * .6)
                d.line((mx, my, mx + r.randint(-6, 6), my + r.randint(3, 10)), fill=hexc(m), width=2)


# =================================================================== OBJETS
def draw_prop(d, kind, x, fy, t, glow):
    if kind == "flashlight":
        d.rectangle((x, fy - 3, x + 7, fy - 1), fill=(170, 170, 160)); d.rectangle((x + 7, fy - 4, x + 9, fy), fill=(220, 220, 200))
        glow.append((x + 22, fy - 3, 20, 0.9, False))
    elif kind == "statue_base":
        d.rectangle((x - 8, fy - 4, x + 8, fy), fill=(90, 88, 84))
    elif kind == "blood":
        d.ellipse((x - 8, fy - 1, x + 8, fy + 2), fill=(90, 14, 14))


# =================================================================== LUMIÈRE ET TEINTES
def lighting(arr, lights, ambient, t, seed, flicker=True):
    h, w = arr.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    L = np.full((h, w), ambient, np.float32)
    for i, (lx, ly, r, inten, fl) in enumerate(lights):
        k = inten
        if fl and flicker:
            rnd = random.Random(int(t * 12) * 31 + i + seed).random()
            k *= 0.25 if rnd < 0.06 else (0.85 + 0.15 * rnd)
        dist = np.sqrt((xx - lx) ** 2 + ((yy - ly) * 0.8) ** 2)
        L += k * np.clip(1 - dist / r, 0, 1) ** 1.5
    L = np.round(np.clip(L, 0, 1.25) * 6) / 6   # paliers de lumière façon rétro
    return arr * L[..., None]


CCTV = np.array([[6, 22, 12], [18, 60, 32], [40, 110, 60], [90, 170, 110], [190, 240, 200]], np.float32)


def tint(arr, kind, t):
    if kind == "cctv":
        lum = arr @ np.array([0.3, 0.59, 0.11], np.float32)
        lv = np.clip((lum / 255) ** 0.8 * 5, 0, 4.99).astype(int)
        return CCTV[lv]
    if kind == "red":
        return arr * np.array([1.2, 0.5, 0.45], np.float32)
    if kind == "night":
        return arr * np.array([0.7, 0.8, 1.15], np.float32)
    return arr


def outline(layer):
    """Ajoute un contour sombre d'1 pixel autour des sprites (RGBA)."""
    a = np.asarray(layer).copy()
    al = a[..., 3] > 0
    grow = al.copy()
    grow[1:] |= al[:-1]; grow[:-1] |= al[1:]; grow[:, 1:] |= al[:, :-1]; grow[:, :-1] |= al[:, 1:]
    ring = grow & ~al
    a[ring] = (*INK, 255)
    return Image.fromarray(a)
