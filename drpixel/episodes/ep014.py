"""Dr Pixel - Episode 14: 'Le patient de feu' (SCP-457).
SCP-457 by agatharights, SCP Wiki, CC BY-SA 3.0."""
import math, random
from PIL import Image, ImageDraw
from lib import *
from chars import doctor, portrait, limb

FIRE = [(196, 38, 24), (248, 116, 30), (255, 196, 60), (255, 246, 196)]
ASH = (70, 66, 70)
CHAR = (34, 26, 26)
SUIT = (196, 200, 208)
SUIT_D = (140, 146, 160)
VISOR = (40, 46, 60)
MIST = (190, 214, 236)


# ============================================================ helpers
def tongue_pts(cx, by, w, h, sway, n=8):
    """Teardrop flame tongue: round base at by, tip at by-h."""
    r = max(1.0, w / 2)
    pts = []
    for i in range(n + 1):
        a = math.pi * i / n
        pts.append((cx + r * math.cos(a), by - r + r * math.sin(a)))
    pts.append((cx - r * 0.8 + sway * 0.3, by - r - h * 0.35))
    pts.append((cx + sway, by - max(h, 2 * r)))
    pts.append((cx + r * 0.8 + sway * 0.3, by - r - h * 0.35))
    return pts


PARTS = [  # (dx, dy, w, h) of the humanoid flame at full size (about 64 px tall)
    (-5, 0, 7, 22), (5, 0, 7, 22),           # legs
    (0, -16, 17, 30),                         # torso
    (-12, -22, 6, 20), (12, -22, 6, 20),      # arms
    (0, -40, 12, 18), (0, -50, 6, 16),        # head + crest
]


def flame_figure(img, cx, by, k, t, seed=0, eyes=True, glow_on=True, lean=0.0):
    """SCP-457. k: 0 = matchstick flame, 1 = human-sized figure."""
    d = ImageDraw.Draw(img)
    if glow_on:
        glow(img, cx, by - 10 - 30 * k, 14 + 46 * k, (255, 140, 40), 0.35)
    layers = [(FIRE[0], 1.0), (FIRE[1], 0.74), (FIRE[2], 0.48), (FIRE[3], 0.22)]
    if k < 0.35:
        u = k / 0.35
        w, h = 3 + 9 * u, 7 + 22 * u
        for li, (col, s) in enumerate(layers):
            fl = 1 + 0.18 * math.sin(t * 15 + seed + li)
            sway = 1.5 * math.sin(t * 9 + seed * 2)
            d.polygon(tongue_pts(cx, by - (1 - s) * 1.5, w * s, h * s * fl, sway), fill=rgba(col))
        return
    sc = 0.45 + 0.55 * (k - 0.35) / 0.65
    for li, (col, s) in enumerate(layers):
        for j, (dx, dy, w, h) in enumerate(PARTS):
            fl = 1 + 0.16 * math.sin(t * 13 + seed + j * 1.9 + li)
            sway = 2.5 * math.sin(t * 7 + j * 1.7 + seed) + lean * 6
            px = cx + dx * sc + lean * (-dy) * sc * 0.25
            py = by + dy * sc - (1 - s) * 3
            d.polygon(tongue_pts(px, py, w * sc * (0.55 + 0.45 * s), h * sc * s * fl + 2, sway), fill=rgba(col))
    if eyes and k > 0.55:
        hx = cx + lean * 10 * sc
        hy = by - 44 * sc
        blink = math.sin(t * 1.7 + seed) > 0.96
        for ex in (-3, 2):
            if blink:
                d.line([hx + ex * sc, hy, hx + ex * sc + 2, hy], fill=rgba((90, 20, 10)))
            else:
                d.rectangle([hx + ex * sc, hy - 1, hx + ex * sc + 1, hy + 1], fill=rgba((90, 20, 10)))


def embers(img, t, x0, x1, ybase, n=12, seed=1, height=120, col=(255, 170, 60)):
    d = DR(img)
    r = rng(seed)
    for i in range(n):
        x = r.uniform(x0, x1)
        sp = r.uniform(0.25, 0.6)
        ph = r.random()
        u = (t * sp + ph) % 1
        xx = x + math.sin(t * 2 + i) * 4
        yy = ybase - u * height
        if math.sin(t * 9 + i * 3) > -0.3:
            d.point((xx, yy), fill=rgba(col, int(255 * (1 - u * 0.7))))


def agent(kind='ext', phase=None, blink=False):
    """Containment agent in a sealed flame-retardant suit (facing right). 34x60, feet at y=58."""
    img = new(40, 62)
    d = ImageDraw.Draw(img)
    cx, by = 16, 4
    if phase is not None:
        s = math.sin(phase * 2 * math.pi)
        legs = (90 - s * 18, 90 + s * 18)
        by -= int(round(abs(s)))
    else:
        legs = (90, 90)
    for i, a in enumerate(legs):
        limb(d, cx - 2 + i * 4, by + 36, a, 9, 0, 8, 5, SUIT_D if i == 0 else SUIT)
        ex = cx - 2 + i * 4 + math.cos(math.radians(a)) * 17
        d.rectangle([ex - 3, by + 52, ex + 3, by + 55], fill=rgba((60, 62, 70)))
    d.rounded_rectangle([cx - 9, by + 14, cx + 9, by + 39], radius=4, fill=rgba(SUIT))
    d.rectangle([cx - 9, by + 14, cx - 5, by + 39], fill=rgba(SUIT_D))
    d.rectangle([cx - 8, by + 28, cx + 8, by + 30], fill=rgba((230, 180, 40)))   # reflective band
    d.rectangle([cx - 6, by + 18, cx - 2, by + 26], fill=rgba((120, 126, 140)))   # air tank strap
    # helmet with dark visor
    d.rounded_rectangle([cx - 8, by, cx + 8, by + 15], radius=6, fill=rgba(SUIT))
    d.rounded_rectangle([cx - 3, by + 4, cx + 8, by + 11], radius=2, fill=rgba(VISOR))
    d.line([cx - 1, by + 5, cx + 5, by + 5], fill=rgba((120, 160, 200) if not blink else (70, 90, 120)))
    if kind == 'shield':
        limb(d, cx + 5, by + 18, 30, 7, -40, 6, 4, SUIT)
        d.rectangle([cx + 12, by + 10, cx + 19, by + 46], fill=rgba((150, 156, 170)))
        d.rectangle([cx + 13, by + 16, cx + 18, by + 22], fill=rgba((100, 150, 190)))
        d.line([cx + 14, by + 17, cx + 15, by + 17], fill=rgba((220, 240, 255)))
        for yy in (by + 28, by + 38):
            d.line([cx + 13, yy, cx + 18, yy], fill=rgba((120, 126, 140)))
    elif kind == 'ext':
        limb(d, cx + 5, by + 18, 70, 8, -60, 7, 4, SUIT)
        d.rounded_rectangle([cx + 6, by + 22, cx + 12, by + 40], radius=2, fill=rgba(P['red']))
        d.rectangle([cx + 7, by + 19, cx + 10, by + 22], fill=rgba((40, 40, 46)))
        d.line([cx + 10, by + 20, cx + 16, by + 18], fill=rgba((40, 40, 46)), width=2)
        d.rectangle([cx + 7, by + 28, cx + 11, by + 32], fill=rgba((250, 250, 250)))
    elif kind == 'hose':
        limb(d, cx + 5, by + 18, 10, 8, -10, 7, 4, SUIT)
        d.line([cx - 6, by + 40, cx + 2, by + 26, cx + 20, by + 19], fill=rgba((200, 50, 50)), width=3)
        d.rectangle([cx + 18, by + 17, cx + 24, by + 21], fill=rgba((200, 200, 210)))
    return outline(img)


def tiles(d, x0, y0, x1, y1, col, col_l, col_d, step=14):
    d.rectangle([x0, y0, x1, y1], fill=rgba(col))
    for y in range(y0, y1, step):
        off = (step // 2) if ((y - y0) // step) % 2 else 0
        d.line([x0, y, x1, y], fill=rgba(col_d))
        for x in range(x0 - off, x1, step * 2):
            d.line([x, y, x, y + step], fill=rgba(col_d))
            d.point((x + 2, y + 2), fill=rgba(col_l))


def chamber_bg():
    """Inside of the 5 m x 5 m fireproofed chamber: charcoal tiles, drains, misting bars."""
    bg = new(W, H, rgba((48, 46, 52)))
    d = DR(bg)
    tiles(d, 0, 30, W, 240, (96, 92, 96), (120, 116, 120), (70, 66, 72), 14)
    d.rectangle([0, 0, W, 30], fill=rgba((38, 38, 46)))
    for x in range(10, W, 34):  # misting sprinkler bar
        d.rectangle([x, 30, x + 4, 36], fill=rgba((150, 156, 170)))
    d.rectangle([0, 28, W, 31], fill=rgba((120, 126, 140)))
    d.rectangle([0, 240, W, H], fill=rgba((58, 60, 70)))
    d.line([0, 240, W, 240], fill=rgba((110, 114, 128)))
    for gx in (30, 120):  # drain grates
        d.rectangle([gx, 262, gx + 30, 270], fill=rgba((30, 30, 36)))
        for x in range(gx + 2, gx + 30, 4):
            d.line([x, 263, x, 269], fill=rgba((90, 94, 106)))
    # soot marks on the walls
    for (sx, sy, sw) in ((24, 150, 30), (130, 120, 26), (80, 190, 40)):
        d.ellipse([sx, sy, sx + sw, sy + sw * 1.6], fill=rgba(CHAR, 60))
    return bg


def mist(img, t, x0, x1, y0, y1, n=40, seed=5, speed=90, col=MIST, alpha=110, length=4):
    d = DR(img)
    r = rng(seed)
    for i in range(n):
        x = r.uniform(x0, x1)
        ph = r.random()
        y = y0 + ((t * speed / (y1 - y0) + ph) % 1) * (y1 - y0)
        d.line([x, y, x - 1, y + length], fill=rgba(col, alpha))


# ============================================================ S1 THE BURNT FOREST (wide)
class E1:
    dur = 6.0

    def __init__(self):
        r = rng(457)
        sky = dither_grad(W, H, [(0, (18, 14, 34)), (0.35, (50, 26, 50)), (0.6, (130, 54, 40)), (0.75, (190, 90, 46)),
                                 (1, (60, 40, 44))], 12)
        d = DR(sky)
        # distant hills with a dying red glow
        pts = [(0, 200)] + [(x, 176 + r.randint(-10, 10)) for x in range(0, W + 15, 15)] + [(W, 260), (0, 260)]
        d.polygon(pts, fill=rgba((44, 28, 36)))
        self.sky = sky
        b = new(W, H)
        bd = ImageDraw.Draw(b)
        bd.rectangle([0, 250, W, H], fill=rgba(ASH))
        bd.rectangle([0, 250, W, 253], fill=rgba((96, 90, 92)))
        for i in range(40):
            x, y = r.uniform(0, W), r.uniform(256, H)
            bd.point((x, y), fill=rgba((52, 48, 52)))
        # fireproof building + water tower
        bd.rectangle([92, 170, 176, 250], fill=rgba((150, 140, 132)))
        bd.rectangle([92, 170, 104, 250], fill=rgba((120, 112, 108)))
        bd.rectangle([88, 164, 180, 172], fill=rgba((110, 104, 100)))
        for y in range(180, 250, 10):
            bd.line([104, y, 176, y], fill=rgba((136, 128, 122)))
        bd.rectangle([150, 120, 176, 150], fill=rgba((120, 70, 56)))        # water tank
        bd.rectangle([150, 120, 176, 124], fill=rgba((150, 90, 70)))
        for lx in (152, 172):
            bd.line([lx, 150, lx, 164], fill=rgba((70, 66, 70)), width=2)
        bd.line([163, 150, 163, 164], fill=rgba((70, 66, 70)))
        bd.line([100, 176, 176, 176], fill=rgba((90, 120, 170)), width=2)  # sprinkler pipe
        bd.rectangle([110, 186, 168, 198], fill=rgba((28, 24, 30)))
        b.alpha_composite(text_img("IGNIFUGÉ", (255, 196, 60)), (115, 186))
        bd.rectangle([116, 204, 160, 250], fill=rgba((60, 60, 70)))        # door frame
        # charred trees
        for (tx, th, lean) in ((6, 120, -2), (30, 90, 1), (58, 140, 2), (78, 70, -1)):
            bd.polygon([(tx, 252), (tx + 4 + lean, 252 - th), (tx + 7 + lean, 252 - th), (tx + 10, 252)], fill=rgba(CHAR))
            for k in range(3):
                yy = 252 - th * (0.4 + k * 0.18)
                side = 1 if k % 2 else -1
                bd.line([tx + 5, yy, tx + 5 + side * 12, yy - 8], fill=rgba(CHAR), width=2)
        self.front = outline(b)
        self.smoke = [(r.uniform(0, W), r.uniform(120, 240), r.uniform(18, 40), r.uniform(2, 6)) for _ in range(9)]
        self.coals = [(r.uniform(4, 90), r.uniform(254, 300)) for _ in range(9)]

    def door(self, img, k):
        d = DR(img)
        x0, x1, y0, y1 = 118, 158, 206, 250
        top = y0 + (y1 - y0) * k
        if k > 0:
            d.rectangle([x0, y0, x1, top], fill=rgba((24, 20, 28)))
        d.rectangle([x0, top, x1, y1], fill=rgba((170, 60, 50)))
        for yy in range(int(top) + 3, y1, 6):
            d.line([x0, yy, x1, yy], fill=rgba((140, 44, 40)))
        d.line([x0, top, x1, top], fill=rgba(OUT[:3]))

    def frame(self, t):
        img = self.sky.copy()
        d = DR(img)
        r = rng(3)
        for i in range(20):
            x, y = r.randrange(W), r.randrange(0, 100)
            if math.sin(t * 2 + i) > 0.2:
                d.point((x, y), fill=rgba((230, 220, 255)))
        glow(img, 40, 196, 60 + 6 * math.sin(t * 2), (255, 90, 40), 0.18)
        img.alpha_composite(self.front)
        # smoldering coals
        for i, (cx, cy) in enumerate(self.coals):
            on = 0.5 + 0.5 * math.sin(t * 3 + i * 1.3)
            d.rectangle([cx, cy, cx + 2, cy + 1], fill=rgba(mix((120, 30, 20), (255, 150, 50), on)))
        # misting nozzles on the building
        mist(img, t, 104, 176, 177, 204, n=14, seed=8, speed=40, alpha=90, length=2)
        self.door(img, ease((t - 3.4) / 0.9))
        # warning lamp
        if int(t * 2) % 2:
            glow(img, 137, 202, 6, (255, 80, 40), 0.6)
            d.point((137, 202), fill=rgba((255, 140, 80)))
        # doctor walks in
        if t < 2.8:
            x = lerp(-34, 82, ease_out(t / 2.8))
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag')
        else:
            x = 82
            cough = 3.0 < t < 3.5
            spr, _ = doctor(front='down', prop='bag', mouth='open' if cough else 'neutral', blink=cough)
        if t < 4.4:
            paste(img, spr, x, 250 - 64)
        # drifting smoke + rising embers
        for (fx, fy, fw, sp) in self.smoke:
            xx = (fx + t * sp) % (W + 60) - 30
            yy = fy - (t * sp * 0.5) % 30
            d.ellipse([xx, yy, xx + fw, yy + 8], fill=rgba((120, 110, 120), 45))
        embers(img, t, 0, 90, 260, n=16, seed=11, height=160)
        if t < 2.8:
            ti = text_img("DR PIXEL", (255, 255, 255), shadow=(22, 18, 36), scale=3)
            yk = ease_out(t / 0.6)
            ty = int(lerp(-40, 52, yk) - ease((t - 2.2) / 0.6) * 120)
            paste(img, ti, (W - ti.width) // 2, ty)
            if t > 0.6:
                st = text_img("ÉPISODE 14", FIRE[2], shadow=(22, 18, 36))
                paste(img, st, (W - st.width) // 2, ty + 44)
        caption(img, "FORÊT BRÛLÉE - ÉTÉ 2007", 3.0, t, y=24, accent=FIRE[1])
        img = iris(img, t, 0.6, opening=True)
        if t > self.dur - 0.5:
            img = iris(img, t - (self.dur - 0.5), 0.5, opening=False, cx=138, cy=226)
        return img


# ============================================================ S2 TWO AIRLOCKS (travelling, team of three)
class E2:
    dur = 7.0
    WW = 430
    FLOOR = 250
    DOORS = (160, 320)

    def __init__(self):
        bg = new(self.WW, H, rgba((40, 44, 56)))
        d = DR(bg)
        d.rectangle([0, 60, self.WW, self.FLOOR], fill=rgba((84, 94, 110)))
        for x in range(0, self.WW, 22):
            d.line([x, 60, x, self.FLOOR], fill=rgba((74, 84, 100)))
        for y in range(60, self.FLOOR, 38):
            d.line([0, y, self.WW, y], fill=rgba((74, 84, 100)))
        d.rectangle([0, 50, self.WW, 60], fill=rgba((60, 66, 80)))
        d.rectangle([0, 52, self.WW, 55], fill=rgba((90, 130, 180)))          # water pipe
        for x in range(12, self.WW, 40):
            d.rectangle([x, 55, x + 3, 60], fill=rgba((170, 176, 190)))     # mist nozzles
        d.rectangle([0, self.FLOOR, self.WW, H], fill=rgba((52, 56, 66)))
        for x in range(0, self.WW, 12):
            d.line([x, self.FLOOR + 2, x, self.FLOOR + 14], fill=rgba((40, 42, 52)))
        d.line([0, self.FLOOR, self.WW, self.FLOOR], fill=rgba((120, 126, 140)))
        # temperature panels and labels
        for i, dx in enumerate(self.DOORS):
            d.rectangle([dx - 44, 120, dx - 22, 140], fill=rgba((24, 26, 34)))
            bg.alpha_composite(text_img("20 C", (60, 255, 120)), (dx - 44, 122))
            d.rectangle([dx - 44, 132, dx - 22, 134], fill=rgba((60, 255, 120)))
            d.rectangle([dx - 18, 70, dx + 22, 80], fill=rgba((230, 180, 40)))
            bg.alpha_composite(text_img("SAS " + str(i + 1), (30, 30, 34)), (dx - 14, 69))
            d.rectangle([dx - 20, 82, dx - 14, self.FLOOR], fill=rgba((110, 116, 130)))
            d.rectangle([dx + 18, 82, dx + 24, self.FLOOR], fill=rgba((110, 116, 130)))
        # extinguisher cabinets
        for ex in (70, 250, 400):
            d.rectangle([ex, 170, ex + 12, 196], fill=rgba((200, 40, 50)))
            d.rectangle([ex + 3, 174, ex + 9, 192], fill=rgba((240, 230, 230)))
        self.bg = outline(bg)

    def frame(self, t):
        dx = lerp(10, 390, ease(t / (self.dur - 0.6)))
        cam = int(clamp(dx - 90, 0, self.WW - W))
        img = self.bg.crop((cam, 0, cam + W, H))
        d = DR(img)
        # airlock doors slide up as the team approaches, close again behind
        for doorx in self.DOORS:
            k = ease((dx + 40 - (doorx - 30)) / 30) * (1 - ease((dx - 110 - doorx) / 30))
            top = 82 + (self.FLOOR - 82) * 0.0
            bottom = self.FLOOR - (self.FLOOR - 82) * k
            x0 = doorx - 14 - cam
            d.rectangle([x0, 82, x0 + 32, bottom], fill=rgba((150, 156, 170)))
            d.rectangle([x0 + 10, max(84, bottom - 40), x0 + 22, max(84, bottom - 28)], fill=rgba((60, 80, 110)))
            for yy in range(86, int(bottom) - 2, 10):
                d.line([x0 + 2, yy, x0 + 30, yy + 3], fill=rgba((230, 180, 40)))
            d.line([x0, bottom, x0 + 32, bottom], fill=rgba(OUT[:3]))
            lamp = (60, 255, 120) if k > 0.5 else (255, 60, 60)
            d.rectangle([doorx - 18 - cam, 86, doorx - 16 - cam, 88], fill=rgba(lamp))
        # team of three: two agents behind the doctor
        walking = t < self.dur - 0.6
        for i, kind in enumerate(('shield', 'ext')):
            ax = dx - 30 - i * 26
            spr = agent(kind, phase=((t * 2.2 + i * 0.3) % 1) if walking else None, blink=(int(t * 3 + i) % 7 == 0))
            paste(img, spr, ax - cam, self.FLOOR - 58)
        spr, _ = doctor(phase=(t * 2.2) % 1 if walking else None, prop='bag', mouth='smile' if t > 5 else 'neutral')
        paste(img, spr, dx - cam, self.FLOOR - 64)
        # permanent fine mist
        mist(img, t, 0, W, 60, self.FLOOR, n=34, seed=21, speed=70, alpha=80)
        caption(img, "DEUX SAS ÉTANCHES", 0.5, t, y=24, accent=(90, 130, 180))
        caption(img, "TOUJOURS À TROIS !", 3.6, t, y=284, accent=FIRE[1])
        img = iris(img, t, 0.4, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False, cx=W / 2, cy=180)
        return img


# ============================================================ S3 THE CHAMBER: from matchstick to man of fire (wide)
class E3:
    dur = 7.0

    def __init__(self):
        room = chamber_bg()
        self.room = room
        bg = new(W, H, rgba((30, 32, 40)))
        d = DR(bg)
        d.rectangle([0, 236, W, H], fill=rgba((44, 46, 56)))
        d.line([0, 236, W, 236], fill=rgba((90, 94, 110)))
        d.rectangle([0, 30, W, 40], fill=rgba((60, 64, 78)))
        self.obs = bg

    def frame(self, t):
        # inside the chamber (rendered then shown through the blast window)
        inner = self.room.copy()
        d = DR(inner)
        # fuel hatch drops logs onto the tray
        d.rectangle([70, 236, 110, 242], fill=rgba((140, 146, 160)))
        hk = ease((t - 1.3) / 0.3) * (1 - ease((t - 2.4) / 0.3))
        d.rectangle([120, 80, 150, 92], fill=rgba((30, 30, 36)))
        d.rectangle([120, 80, 150, 80 + 12 * (1 - hk)], fill=rgba((140, 146, 160)))
        logs_k = clamp((t - 1.6) / 0.6)
        burn = ease((t - 2.4) / 2.0)
        for i in range(3):
            lx = 78 + i * 9
            ly = lerp(92, 230, ease(clamp(logs_k * 1.2 - i * 0.1))) if logs_k < 1 else 230
            if t > 1.6:
                lx2 = lerp(135, lx, ease(clamp(logs_k * 1.2 - i * 0.1)))
                col = mix((130, 80, 46), CHAR, burn)
                d.rectangle([lx2, ly, lx2 + 8, ly + 5], fill=rgba(col))
                d.point((lx2 + 1, ly + 1), fill=rgba(mix((200, 150, 100), (255, 120, 40), burn)))
        # flame: tiny on the tray, jumps to the logs and grows
        k = 0.05 + 0.95 * ease((t - 2.6) / 2.2)
        bx = 90 + (math.sin(t * 20) * 2 if 2.4 < t < 2.7 else 0)
        flame_figure(inner, bx, 234, k, t, seed=3)
        embers(inner, t, 60, 120, 230, n=int(4 + 14 * k), seed=7, height=150)
        # light in the room pulses with the fire
        if k > 0.3:
            lay = new(W, H, rgba((255, 120, 30), int(30 * k + 10 * math.sin(t * 11))))
            inner.alpha_composite(lay)
        mist(inner, t, 0, W, 36, 240, n=40, seed=4, speed=80, alpha=90)
        # compose: observation room + window
        img = self.obs.copy()
        win = inner.crop((10, 40, 170, 236))
        paste(img, win, 10, 40)
        d = DR(img)
        d.rectangle([4, 36, 175, 40], fill=rgba((90, 96, 112)))
        d.rectangle([4, 236, 175, 242], fill=rgba((90, 96, 112)))
        d.rectangle([4, 36, 10, 242], fill=rgba((90, 96, 112)))
        d.rectangle([170, 36, 175, 242], fill=rgba((90, 96, 112)))
        for bx2 in (6, 172):
            for by2 in (44, 120, 200):
                d.point((bx2, by2), fill=rgba((40, 40, 50)))
        d.polygon([(10, 40), (34, 40), (10, 76)], fill=rgba((255, 255, 255), 40))
        d.polygon([(110, 236), (150, 40), (160, 40), (120, 236)], fill=rgba((255, 255, 255), 25))
        # doctor watching, coffee in hand, then surprised
        surprised = 3.4 < t < 4.6
        spr, _ = doctor(front='point' if surprised else ('coffee' if t < 2.6 else 'clip'),
                        prop=None if surprised else ('coffee' if t < 2.6 else 'clip'),
                        mouth='open' if surprised else 'neutral', bob=-2 if 3.4 < t < 3.55 else 0,
                        blink=(1.0 < t < 1.08 or 5.6 < t < 5.68))
        paste(img, spr, 14, 300 - 64)
        if surprised:
            d.rectangle([32, 222, 34, 229], fill=rgba(P['red']))
            d.rectangle([32, 231, 34, 232], fill=rgba(P['red']))
        glow(img, 90, 240, 30 * k, (255, 140, 40), 0.15)
        caption(img, "SCP-457 - EUCLID/KETER ?", 0.5, t, y=12, accent=FIRE[1])
        caption(img, "UNE FLAMME QUI PENSE", 4.6, t, y=304, accent=FIRE[2])
        img = iris(img, t, 0.4, opening=True)
        if t > self.dur - 0.08:
            img = letterbox_flash(img, 0.7, col=(255, 220, 160))
        return img


# ============================================================ S4 IT WRITES BY BURNING (close-up x2)
class E4:
    dur = 6.6
    MSG = ("PLUS DE", "BOIS !")

    def __init__(self):
        self.room = chamber_bg()

    def frame(self, t):
        img = self.room.copy()
        d = DR(img)
        # charred letters appear on the wall, the newest still glowing
        n_total = sum(len(s) for s in self.MSG)
        n = int(clamp((t - 0.6) / 2.6) * n_total)
        used = 0
        for li, s in enumerate(self.MSG):
            m = max(0, min(len(s), n - used))
            used += len(s)
            if m <= 0:
                continue
            ti = text_img(s[:m], CHAR)
            x, y = 42, 132 + li * 14
            paste(img, ti, x, y)
            paste(img, text_img(s[:m], CHAR), x + 1, y)       # bold strokes
            if n < n_total and m < len(s) or (li == len(self.MSG) - 1 and n < n_total):
                gx = x + m * 6
                glow(img, gx - 3, y + 6, 6, (255, 140, 40), 0.6)
                d.rectangle([gx - 5, y + 4, gx - 3, y + 8], fill=rgba(FIRE[2]))
        # smoke curling from fresh letters
        r = rng(2)
        for i in range(6):
            u = (t * 0.5 + i / 6) % 1
            sx = 44 + r.uniform(0, 40) + math.sin(u * 6 + i) * 3
            d.ellipse([sx, 128 - u * 40, sx + 6, 132 - u * 40], fill=rgba((150, 140, 140), int(90 * (1 - u))))
        # the figure, arm stretched towards the wall while writing
        writing = 0.6 < t < 3.3
        flame_figure(img, 102, 238, 0.85, t, seed=5, lean=-0.6 if writing else 0.0)
        if writing:
            ax = 86
            dd = ImageDraw.Draw(img)
            dd.polygon(tongue_pts(ax, 156 + math.sin(t * 6) * 3, 5, 10, -4), fill=rgba(FIRE[1]))
        embers(img, t, 80, 125, 230, n=12, seed=9, height=120)
        mist(img, t, 0, W, 36, 240, n=30, seed=12, speed=80, alpha=80)
        # blast window frame + glass in front, then the doctor
        d.rectangle([0, 240, W, H], fill=rgba((44, 46, 56)))
        d.rectangle([0, 238, W, 244], fill=rgba((90, 96, 112)))
        d.polygon([(40, 120), (60, 120), (40, 150)], fill=rgba((255, 255, 255), 35))
        nod = (int(t * 6) % 2) if 3.8 < t < 4.6 else 0
        spr, _ = doctor(front='clip', prop='clip', mouth='smile' if t > 4.6 else 'neutral', bob=nod,
                        blink=(2.0 < t < 2.08 or 5.2 < t < 5.28))
        paste(img, spr.transpose(FLIP) if 3.8 < t < 4.6 and int(t * 6) % 2 else spr, 42, 270 - 64)
        view = img.crop((36, 112, 126, 272)).resize((W, H), Image.NEAREST)
        caption(view, "IL ÉCRIT EN BRÛLANT", 0.3, t, y=22, accent=FIRE[1])
        caption(view, "RÉPONSE : NON MERCI", 4.0, t, y=286, accent=(90, 130, 180))
        view = iris(view, t, 0.3, opening=True)
        if t > self.dur - 0.4:
            view = iris(view, t - (self.dur - 0.4), 0.4, opening=False, cx=W / 2, cy=150)
        return view


# ============================================================ S5 PORTRAIT, THEN THE SPLIT (lights out)
class E5:
    dur = 7.0

    def frame(self, t):
        cut = 2.8
        if t < cut:
            img = dither_grad(W, H, [(0, (40, 14, 20)), (0.5, (120, 40, 26)), (1, (40, 14, 20))], 8)
            fl = 0.5 + 0.5 * math.sin(t * 13) * math.sin(t * 7)
            glow(img, 150, 150, 70 + 8 * fl, (255, 140, 40), 0.3)
            embers(img, t, 0, W, 300, n=20, seed=13, height=280)
            k = ease_out(t / 0.35)
            glint = clamp((t - 0.4) / 0.45) if 0.4 < t < 0.85 else -1
            worried = t > cut * 0.5
            pt = portrait(brow='frown' if worried else 'raise', blink=(0.25 < t < 0.33),
                          mouth='open' if worried else 'neutral', glint=glint, bubble='!' if worried else '?')
            paste(img, pt, lerp(-130, 12, k), 100)
            lay = new(W, H, rgba((255, 120, 30), int(20 + 20 * fl)))
            img.alpha_composite(lay)
            d = DR(img)
            d.rectangle([0, 218, W, H], fill=rgba((22, 18, 36)))
            d.rectangle([0, 218, W, 220], fill=rgba(FIRE[1]))
            img.alpha_composite(text_img("DR PIXEL", (255, 200, 90)), (10, 228))
            caption(img, "ET PUIS... IL SE DIVISE", 0.4, t, y=252, accent=FIRE[1], box=(50, 24, 30))
        else:
            u = t - cut
            img = new(W, H, rgba((6, 4, 10)))
            d = DR(img)
            # lights cut: the room only exists in the firelight
            d.rectangle([0, 236, W, H], fill=rgba((16, 12, 18)))
            sep = ease((u - 0.4) / 1.2) * 34
            # the two halves, facing each other, crackling
            for side in (-1, 1):
                cx = 90 + side * sep
                img2 = new(W, H)
                flame_figure(img2, cx, 236, 0.72 if sep > 4 else 0.95, t + side, seed=8 + side, lean=-side * 0.25 * ease(u - 1))
                # silhouette effect: darken the core a little so they read as shadows of fire
                img.alpha_composite(img2)
            if sep > 20:
                r = rng(int(t * 12))
                for i in range(5):
                    sx = 90 + r.uniform(-8, 8)
                    sy = 180 + r.uniform(-30, 30)
                    d.line([sx, sy, sx + r.uniform(-6, 6), sy + r.uniform(-6, 6)], fill=rgba(FIRE[3]))
            # their long shadows on the floor
            d.polygon([(90 - sep, 238), (0, 250), (0, 256), (90 - sep, 240)], fill=rgba((0, 0, 0), 120))
            d.polygon([(90 + sep, 238), (W, 250), (W, 256), (90 + sep, 240)], fill=rgba((0, 0, 0), 120))
            caption(img, "DEUX FLAMMES ENNEMIES", 1.6 + cut, t, y=280, accent=P['red'])
            if u < 0.15:
                img = letterbox_flash(img, 1 - u / 0.15)
            if t > self.dur - 0.4:
                img = iris(img, t - (self.dur - 0.4), 0.4, opening=False, cx=90, cy=190)
        return img


# ============================================================ S6 BREACH DRILL: SPRINKLERS AND HOSES
class E6:
    dur = 6.6

    def __init__(self):
        self.room = chamber_bg()

    def frame(self, t):
        img = self.room.copy()
        d = DR(img)
        # rotating red alarm
        a = t * 6
        for lx in (40, 140):
            glow(img, lx, 40, 12 + 6 * abs(math.sin(a)), (255, 50, 50), 0.4)
            d.rectangle([lx - 3, 34, lx + 3, 40], fill=rgba((255, 80, 80)))
        if int(t * 3) % 2:
            img.alpha_composite(new(W, H, rgba((255, 0, 0), 22)))
        # the figure is pushed back to its corner and shrinks
        push = ease((t - 1.2) / 3.0)
        fx = lerp(110, 152, push)
        k = lerp(0.95, 0.45, push)
        flame_figure(img, fx, 240, k, t, seed=6, lean=0.4 * push)
        # steam
        r = rng(4)
        for i in range(10):
            u = (t * 0.6 + i / 10) % 1
            sx = fx - 20 + r.uniform(0, 40) + math.sin(u * 5 + i) * 6
            sy = 230 - u * 120
            sz = 6 + u * 14
            d.ellipse([sx - sz / 2, sy - sz / 3, sx + sz / 2, sy + sz / 3], fill=rgba((230, 234, 240), int(110 * (1 - u))))
        # heavy sprinkler rain
        mist(img, t, 0, W, 36, 260, n=90, seed=31, speed=260, col=(170, 200, 240), alpha=150, length=8)
        # agents: shield in front, hose spraying
        sh = agent('shield', blink=(int(t * 2) % 5 == 0))
        hs = agent('hose')
        paste(img, hs, 22, 240 - 58)
        paste(img, sh, 46, 240 - 58)
        spr, _ = doctor(front='point', mouth='open' if t < 3 else 'smile', blink=(4.2 < t < 4.3))
        paste(img, spr, -4, 240 - 64)
        jet_on = t > 0.8
        if jet_on:
            ex, ey = fx - 14, 205
            for j in range(3):
                wob = math.sin(t * 30 + j) * 1.5
                d.line([46, 200 + j, ex, ey + j * 3 + wob], fill=rgba((210, 230, 255), 200 - j * 50), width=2)
            for i in range(8):
                u = (t * 3 + i / 8) % 1
                d.point((ex + r.uniform(-6, 6) * u, ey + 10 * u + r.uniform(-4, 4)), fill=rgba((230, 240, 255)))
        # wet floor reflections
        for x in range(0, W, 26):
            d.line([x + (t * 10) % 26, 252, x + 10 + (t * 10) % 26, 252], fill=rgba((140, 160, 200), 90))
        caption(img, "BRÈCHE : ARROSAGE MAXIMAL", 0.3, t, y=24, accent=P['red'])
        caption(img, "RETOUR DANS SON COIN !", 3.6, t, y=284, accent=(90, 130, 180))
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False, cx=W / 2, cy=200)
        return img


# ============================================================ S7 DAWN ON THE ASHES, TO BE CONTINUED
class E7:
    dur = 7.4

    def __init__(self):
        r = rng(77)
        sky = dither_grad(W, H, [(0, (60, 80, 140)), (0.45, (220, 150, 140)), (0.7, (255, 210, 150)), (1, (120, 110, 110))], 12)
        d = DR(sky)
        pts = [(0, 210)] + [(x, 190 + r.randint(-12, 8)) for x in range(0, W + 15, 15)] + [(W, 260), (0, 260)]
        d.polygon(pts, fill=rgba((90, 80, 96)))
        self.sky = sky
        b = new(W, H)
        bd = ImageDraw.Draw(b)
        bd.rectangle([0, 250, W, H], fill=rgba((84, 78, 80)))
        bd.rectangle([0, 250, W, 252], fill=rgba((110, 104, 104)))
        # young green shoots among the ashes
        for i in range(14):
            x = r.uniform(4, W - 4)
            y = r.uniform(254, 300)
            bd.line([x, y, x, y - 3], fill=rgba((90, 180, 90)))
            bd.point((x - 1, y - 3), fill=rgba((130, 220, 110)))
            bd.point((x + 1, y - 2), fill=rgba((130, 220, 110)))
        # stumps
        for (tx, th) in ((14, 46), (140, 60), (164, 30)):
            bd.rectangle([tx, 252 - th, tx + 7, 252], fill=rgba(CHAR))
            bd.line([tx + 3, 252 - th * 0.6, tx + 12, 252 - th * 0.8], fill=rgba(CHAR), width=2)
        self.front = outline(b)
        self.birds = [(r.uniform(0, W), r.uniform(60, 120), r.uniform(8, 14)) for _ in range(4)]

    def frame(self, t):
        img = self.sky.copy()
        d = DR(img)
        glow(img, 120, 205, 30, (255, 230, 170), 0.5)        # rising sun
        d.ellipse([110, 195, 130, 215], fill=rgba((255, 240, 200)))
        img.alpha_composite(self.front)
        for (bx, by, sp) in self.birds:
            x = (bx + t * sp) % (W + 20) - 10
            wing = int(t * 6 + bx) % 2
            d.line([x - 3, by + wing, x, by, x + 3, by + wing], fill=rgba((40, 36, 50)))
        # doctor: thumbs up with singed coat, then walks away, a wisp of smoke on his shoulder
        if t < 4.2:
            x = 60
            spr, _ = doctor(front='thumb' if int(t * 2) % 2 else 'wave', mouth='smile', stains=True,
                            blink=(1.4 < t < 1.5))
        else:
            x = lerp(60, -44, ease((t - 4.2) / 2.0))
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag', stains=True, mouth='smile')
            spr = spr.transpose(FLIP)
        paste(img, spr, x, 250 - 64)
        for i in range(3):
            u = (t * 0.7 + i / 3) % 1
            d.ellipse([x + 20 + u * 6, 194 - u * 20, x + 24 + u * 8, 198 - u * 20], fill=rgba((110, 104, 110), int(120 * (1 - u))))
        # mystery: a forgotten ember wakes up in the ash
        if t > 5.4:
            k = ease((t - 5.4) / 1.2) * 0.2
            flame_figure(img, 150, 266, k, t, seed=12, eyes=False)
        if t > 4.6:
            ts = text_img("À SUIVRE...", (255, 255, 255), shadow=(22, 18, 36), scale=2)
            if int((t - 4.6) * 3) % 2 == 0 or t > 5.4:
                paste(img, ts, (W - ts.width) // 2, 110)
        caption(img, "PATIENT STABLE... AFFAMÉ", 0.4, t, y=22, accent=FIRE[1])
        c1 = text_img("SCP-457 : AGATHARIGHTS", (240, 236, 230))
        c2 = text_img("SCP WIKI - CC BY-SA 3.0", (240, 236, 230))
        for c, y in ((c1, 286), (c2, 298)):
            dd = DR(img)
            dd.rectangle([(W - c.width) // 2 - 2, y + 1, (W + c.width) // 2 + 1, y + 11], fill=rgba((22, 18, 36), 170))
            paste(img, c, (W - c.width) // 2, y)
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.7:
            img = iris(img, t - (self.dur - 0.7), 0.7, opening=False, cx=150, cy=258)
        return img


SCENES = [E1, E2, E3, E4, E5, E6, E7]


META = {
    "title": "Dr Pixel - Épisode 14 : Le patient de feu (SCP-457)",
    "file": "DrPixel-EP014-SCP-457.mp4",
    "voice": "Charon",
    "tiktok_title": "Dr Pixel face à SCP-457 🔥",
    "caption": ("Le docteur Pixel examine SCP-457, un être fait de flammes qui grandit avec le combustible... "
                "et qui écrit en brûlant les murs 🔥 Tu lui aurais donné du bois ? "
                "#scp #scpfoundation #scp457 #pixelart #animation "
                "· SCP-457 par agatharights, scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "Ce soir, le docteur Pixel traverse une forêt encore fumante. En 2007, une série d'incendies a mené la Fondation jusqu'à son patient.",
     "say": "Ce soir, le docteur Pixel traverse une forêt encore fumante. En deux mille sept, une série d'incendies a mené la Fondation jusqu'à son patient."},
    {"text": "Pour l'approcher, il faut franchir deux sas étanches, sous une bruine qui ne s'arrête jamais. Toujours à trois, avec boucliers et extincteurs."},
    {"text": "Voici SCP-457, classe Euclid, peut-être Keter. Un être fait de flammes. Plus on lui donne de combustible, plus il grandit, et plus il devient malin.",
     "say": "Voici S.C.P. quatre cinq sept, classe Euclide, peut-être Kéter. Un être fait de flammes. Plus on lui donne de combustible, plus il grandit, et plus il devient malin."},
    {"text": "Il sait écrire. Il grave ses messages en brûlant les murs, pour réclamer du bois ou négocier sa sortie. Le docteur ne se laisse pas embobiner."},
    {"text": "Le plus troublant ? Trop gros, il se divise en deux. Et les deux flammes se détestent, au point de vouloir s'éteindre l'une l'autre."},
    {"text": "Au moindre débordement, les arroseurs se déclenchent et les lances à eau le repoussent dans son coin. Ici, on ne joue pas avec le feu."},
    {"text": "Verdict, patient stable mais affamé. Le docteur repart la blouse un peu roussie. Abonne-toi pour la prochaine consultation du docteur Pixel."},
]
