"""Dr Pixel - Episode 10: 'L'appli qui envoie des photos' (SCP-1471 'MalO', Research Site-45).
SCP-1471 by LurkD, SCP Wiki, CC BY-SA 3.0."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from lib import *
from chars import doctor, portrait, limb

MALO = (120, 230, 170)      # sickly green of the app
MALO_D = (40, 120, 90)
NIGHT = (14, 16, 30)
RAIN = (150, 170, 210)
PALE = (206, 200, 186)
INK = (8, 8, 12)


# ============================================================ helpers
def rain(img, t, n=60, seed=1, col=RAIN, alpha=150, box=(0, 0, W, H), speed=220, slant=3):
    d = DR(img)
    r = rng(seed)
    x0, y0, x1, y1 = box
    hh = y1 - y0
    for i in range(n):
        x = r.uniform(x0, x1)
        ph = r.random()
        y = y0 + ((ph * hh + t * speed * (0.8 + 0.4 * r.random())) % hh)
        d.line([x, y, x - slant, y + 6], fill=rgba(col, alpha))


def shade(h=60, skull=0.6, arm=0.0):
    """SCP-1471-A suggested only: tall black figure, shaggy hair, faint pale canid skull."""
    w = int(h * 0.62)
    img = new(w + 10, h + 6)
    d = ImageDraw.Draw(img)
    cx = (w + 10) / 2
    hs = h * 0.15                       # head size
    top = 2
    # legs
    d.rectangle([cx - h * 0.09, h * 0.6, cx - h * 0.03, h], fill=INK + (255,))
    d.rectangle([cx + h * 0.03, h * 0.6, cx + h * 0.09, h], fill=INK + (255,))
    # torso
    d.polygon([(cx - h * 0.17, top + hs * 1.6), (cx + h * 0.17, top + hs * 1.6),
               (cx + h * 0.11, h * 0.64), (cx - h * 0.11, h * 0.64)], fill=INK + (255,))
    # long arms
    lw = max(2, int(h * 0.05))
    d.line([cx - h * 0.16, top + hs * 1.8, cx - h * 0.2, h * 0.78], fill=INK + (255,), width=lw)
    if arm > 0:
        ex = cx + h * 0.2 + h * 0.06 * arm
        ey = lerp(h * 0.78, top + hs * 0.2, arm)
        d.line([cx + h * 0.16, top + hs * 1.8, ex, ey], fill=INK + (255,), width=lw)
    else:
        d.line([cx + h * 0.16, top + hs * 1.8, cx + h * 0.2, h * 0.78], fill=INK + (255,), width=lw)
    # head + shaggy black hair falling on the shoulders
    d.ellipse([cx - hs * 0.8, top, cx + hs * 0.8, top + hs * 1.7], fill=INK + (255,))
    r = rng(int(h))
    for i in range(int(6 + h / 6)):
        hx = cx + r.uniform(-hs * 1.1, hs * 1.1)
        d.line([hx, top + hs * 0.6, hx + r.uniform(-2, 2), top + hs * (1.6 + r.random() * 1.4)],
               fill=INK + (255,), width=max(1, int(h / 40)))
    # faint pale skull: long muzzle pointing down, two dark sockets
    if skull > 0:
        a = int(255 * clamp(skull))
        sk = new(img.width, img.height)
        sd = ImageDraw.Draw(sk)
        sd.ellipse([cx - hs * 0.55, top + hs * 0.15, cx + hs * 0.55, top + hs * 1.0], fill=PALE + (a,))
        sd.polygon([(cx - hs * 0.35, top + hs * 0.8), (cx + hs * 0.35, top + hs * 0.8),
                    (cx + hs * 0.18, top + hs * 1.75), (cx - hs * 0.18, top + hs * 1.75)], fill=PALE + (a,))
        es = max(1, hs * 0.16)
        for sx in (-1, 1):
            ex = cx + sx * hs * 0.24
            sd.ellipse([ex - es, top + hs * 0.5 - es, ex + es, top + hs * 0.5 + es], fill=INK + (255,))
        img.alpha_composite(sk)
    return img


def fade_alpha(img, k):
    a = np.array(img).astype(np.float32)
    a[:, :, 3] *= clamp(k)
    return Image.fromarray(a.astype(np.uint8))


def phone_body(d, x0, y0, x1, y1, col=(34, 36, 46)):
    d.rounded_rectangle([x0, y0, x1, y1], radius=5, fill=rgba(col))
    d.rounded_rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], radius=4, outline=rgba((70, 74, 90)))
    d.rectangle([(x0 + x1) // 2 - 4, y0 + 3, (x0 + x1) // 2 + 4, y0 + 4], fill=rgba((14, 14, 20)))
    return (x0 + 3, y0 + 8, x1 - 3, y1 - 8)


# ---------------- photos received from the app (120x84)
def photo_park(t):
    img = dither_grad(120, 84, [(0, (150, 190, 230)), (0.6, (200, 220, 236)), (1, (210, 226, 236))], 8)
    d = DR(img)
    d.rectangle([0, 56, 120, 84], fill=rgba((96, 150, 80)))
    d.line([0, 56, 120, 56], fill=rgba((70, 120, 60)))
    d.rectangle([0, 66, 120, 70], fill=rgba((200, 186, 150)))   # path
    # trees
    for tx, s in ((14, 1.0), (96, 0.8)):
        d.rectangle([tx - 2, 40, tx + 2, 60], fill=rgba((100, 70, 50)))
        d.ellipse([tx - 13 * s, 16, tx + 13 * s, 46], fill=rgba((60, 120, 60)))
        d.ellipse([tx - 8 * s, 20, tx + 4 * s, 36], fill=rgba((90, 150, 80)))
    # bench
    d.rectangle([44, 58, 76, 61], fill=rgba((140, 90, 60)))
    d.rectangle([44, 52, 76, 54], fill=rgba((140, 90, 60)))
    d.line([47, 61, 47, 66], fill=rgba((60, 60, 70))); d.line([73, 61, 73, 66], fill=rgba((60, 60, 70)))
    # tiny figure, far behind the tree
    sh = shade(20, 0.5)
    img.alpha_composite(sh, (100, 38))
    return outline(img) if False else img


def photo_street(t):
    img = new(120, 84, rgba((20, 22, 40)))
    d = DR(img)
    d.rectangle([0, 0, 120, 30], fill=rgba((30, 30, 56)))
    # shop front with warm window
    d.rectangle([6, 14, 70, 62], fill=rgba((70, 54, 60)))
    d.rectangle([12, 30, 64, 58], fill=rgba((250, 200, 120)))
    for x in range(14, 64, 10):
        d.rectangle([x, 50, x + 6, 58], fill=rgba((200, 140, 90)))
    d.rectangle([10, 18, 66, 26], fill=rgba((140, 40, 60)))
    img.alpha_composite(text_img("CAFÉ", (255, 230, 200)), (26, 15))
    d.rectangle([0, 62, 120, 84], fill=rgba((40, 40, 54)))
    d.line([0, 62, 120, 62], fill=rgba((80, 80, 96)))
    # street lamp
    d.rectangle([92, 16, 94, 62], fill=rgba((60, 60, 70)))
    d.rectangle([88, 12, 98, 16], fill=rgba((80, 80, 90)))
    d.polygon([(89, 16), (97, 16), (110, 62), (76, 62)], fill=rgba((255, 230, 160), 40))
    # figure half hidden behind the lamp post
    sh = shade(46, 0.55)
    img.alpha_composite(sh, (90, 18))
    d.rectangle([92, 16, 94, 62], fill=rgba((60, 60, 70)))
    return img


def photo_live(t):
    img = new(120, 84, rgba((44, 52, 70)))
    d = DR(img)
    d.rectangle([0, 60, 120, 84], fill=rgba((60, 50, 46)))
    d.line([0, 60, 120, 60], fill=rgba((30, 26, 30)))
    # desk + lamp
    d.rectangle([56, 46, 118, 50], fill=rgba((120, 84, 56)))
    d.rectangle([60, 50, 63, 64], fill=rgba((90, 60, 40))); d.rectangle([112, 50, 115, 64], fill=rgba((90, 60, 40)))
    d.rectangle([100, 36, 102, 46], fill=rgba((60, 60, 70)))
    d.rectangle([96, 32, 106, 36], fill=rgba((230, 210, 120)))
    # the tall figure stands in the dark behind
    sh = shade(70, 0.45)
    img.alpha_composite(fade_alpha(sh, 0.9), (2, 2))
    # the doctor himself, seen from a little behind
    spr, _ = doctor(front='clip', prop='clip')
    img.alpha_composite(spr, (40, 6))
    # live red dot
    if int(t * 2) % 2:
        d.ellipse([4, 4, 9, 9], fill=rgba((255, 50, 60)))
    img.alpha_composite(text_img("DIRECT", (255, 255, 255)), (11, 1))
    return img


# ============================================================ S1 RESEARCH SITE-45 IN THE RAIN
class E1:
    dur = 6.0

    def __init__(self):
        r = rng(45)
        sky = dither_grad(W, H, [(0, (10, 10, 26)), (0.45, (30, 26, 60)), (0.75, (64, 44, 80)), (1, (40, 30, 50))], 12)
        d = DR(sky)
        # distant city towers with windows
        self.wins = []
        x = -4
        while x < W:
            bw, bh = r.randint(14, 26), r.randint(60, 150)
            d.rectangle([x, 200 - bh, x + bw, 210], fill=rgba((26, 24, 46)))
            for wy in range(200 - bh + 6, 200, 8):
                for wx in range(x + 3, x + bw - 3, 5):
                    if r.random() < 0.35:
                        self.wins.append((wx, wy, r.random()))
            x += bw + r.randint(0, 4)
        self.sky = sky
        b = new(W, H)
        bd = ImageDraw.Draw(b)
        # wet asphalt
        bd.rectangle([0, 246, W, H], fill=rgba((30, 30, 42)))
        bd.rectangle([0, 246, W, 249], fill=rgba((58, 58, 74)))
        # concrete warehouse of Site-45
        bd.rectangle([20, 150, 176, 246], fill=rgba((92, 96, 104)))
        bd.rectangle([20, 150, 34, 246], fill=rgba((72, 76, 84)))
        bd.rectangle([16, 142, 180, 150], fill=rgba((76, 80, 88)))
        for y in range(160, 246, 14):
            bd.line([34, y, 176, y], fill=rgba((84, 88, 96)))
        # rolling shutter frame
        bd.rectangle([76, 184, 140, 246], fill=rgba((40, 42, 50)))
        # sign
        bd.rectangle([78, 160, 138, 174], fill=rgba((18, 20, 26)))
        b.alpha_composite(text_img("SITE-45", MALO), (87, 162))
        # small barred windows
        for wx in (44, 154):
            bd.rectangle([wx, 172, wx + 12, 184], fill=rgba((30, 34, 44)))
            for k in range(3):
                bd.line([wx + 2 + k * 4, 172, wx + 2 + k * 4, 184], fill=rgba((90, 94, 104)))
        self.bld = outline(b)
        self.puddles = [(r.uniform(0, W - 30), r.uniform(256, 310), r.uniform(18, 34)) for _ in range(6)]

    def frame(self, t):
        img = self.sky.copy()
        d = DR(img)
        for (wx, wy, p) in self.wins:
            on = math.sin(t * 0.7 + p * 40) > -0.6
            d.rectangle([wx, wy, wx + 1, wy + 2], fill=rgba((250, 210, 120) if on else (60, 50, 70)))
        # lightning flash far away
        if 1.6 < t < 1.7 or 1.78 < t < 1.84:
            img.alpha_composite(new(W, H, (200, 200, 255, 70)))
        img.alpha_composite(self.bld)
        d = DR(img)
        # puddles reflecting with ripples
        for (px, py, pw) in self.puddles:
            d.ellipse([px, py, px + pw, py + 5], fill=rgba((60, 62, 96)))
            k = (t * 1.5 + px) % 1
            d.ellipse([px + pw / 2 - 8 * k, py + 2 - 2 * k, px + pw / 2 + 8 * k, py + 2 + 2 * k],
                      outline=rgba((150, 160, 200), int(160 * (1 - k))))
        # lamp with cone over the door
        d.rectangle([104, 176, 112, 179], fill=rgba((200, 200, 180)))
        d.polygon([(104, 179), (112, 179), (130, 246), (86, 246)], fill=rgba((255, 236, 170), 34))
        # rolling shutter rises
        k = ease((t - 3.0) / 1.0)
        top = 186 + k * 58
        if k > 0:
            d.rectangle([78, 186, 138, top], fill=rgba((40, 42, 50)))
            d.rectangle([78, top, 138, 246], fill=rgba((230, 250, 236)))
            glow(img, 108, 230, 26 * k, MALO, 0.25)
        d = DR(img)
        for yy in range(int(top), 246, 4):
            d.line([78, yy, 138, yy], fill=rgba((110, 116, 128)))
        d.rectangle([78, 186, 138, 186 + (top - 186) * 0], fill=rgba((40, 42, 50)))
        if top < 246:
            for yy in range(int(top), 246, 4):
                d.rectangle([78, yy, 138, yy + 2], fill=rgba((120, 126, 138)))
        # doctor arrives in the rain, waits, goes in
        if t < 2.8:
            x = lerp(-34, 90, ease_out(t / 2.8))
            spr, _ = doctor(phase=(t * 2.2) % 1, front='down', prop='bag')
        else:
            x = 90
            spr, _ = doctor(front='down', prop='bag', mouth='smile' if t > 3.8 else 'neutral', blink=(3.2 < t < 3.3))
            fade = clamp((t - 4.4) / 0.6)
            if fade > 0:
                spr = fade_alpha(spr, 1 - fade)
        if t < 5.2:
            paste(img, spr, x, 246 - 64)
        rain(img, t, 90, 3)
        # title
        if t < 2.9:
            ti = text_img("DR PIXEL", (255, 255, 255), shadow=(22, 18, 36), scale=3)
            yk = ease_out(t / 0.6)
            ty = int(lerp(-40, 50, yk) - ease((t - 2.3) / 0.6) * 120)
            paste(img, ti, (W - ti.width) // 2, ty)
            if t > 0.6:
                st = text_img("ÉPISODE 10", MALO, shadow=(22, 18, 36))
                paste(img, st, (W - st.width) // 2, ty + 44)
        caption(img, "SITE-45 - CONSULTATION", 3.1, t, y=24, accent=MALO)
        img = iris(img, t, 0.6, opening=True)
        if t > self.dur - 0.5:
            img = iris(img, t - (self.dur - 0.5), 0.5, opening=False, cx=108, cy=220)
        return img


# ============================================================ S2 STORAGE UNIT-91 (travelling)
WORLD2 = 380


class E2:
    dur = 6.4

    def __init__(self):
        r = rng(91)
        bg = new(WORLD2, H, rgba((70, 82, 78)))
        d = DR(bg)
        d.rectangle([0, 0, WORLD2, 50], fill=rgba((44, 52, 52)))
        d.rectangle([0, 250, WORLD2, H], fill=rgba((52, 56, 60)))
        for x in range(0, WORLD2, 20):
            d.line([x, 250, x - 10, H], fill=rgba((60, 64, 70)))
        d.line([0, 250, WORLD2, 250], fill=rgba((100, 108, 110)))
        # metal shelving units full of sealed bags with phones
        for sx in range(14, WORLD2 - 40, 96):
            d.rectangle([sx, 90, sx + 4, 250], fill=rgba((120, 126, 134)))
            d.rectangle([sx + 74, 90, sx + 78, 250], fill=rgba((120, 126, 134)))
            for sy in (118, 160, 202, 244):
                d.rectangle([sx, sy, sx + 78, sy + 3], fill=rgba((150, 156, 164)))
                bx = sx + 7
                while bx < sx + 66:
                    # zip bag + phone + tag
                    d.rectangle([bx, sy - 22, bx + 10, sy - 1], fill=rgba((200, 214, 220)))
                    d.rectangle([bx + 2, sy - 18, bx + 8, sy - 4], fill=rgba((30, 32, 40)))
                    d.line([bx, sy - 22, bx + 10, sy - 22], fill=rgba((220, 80, 80)))
                    if r.random() < 0.5:
                        d.rectangle([bx + 6, sy - 6, bx + 11, sy - 2], fill=rgba((240, 220, 140)))
                    bx += 13
        # big sign
        d.rectangle([150, 58, 250, 74], fill=rgba((24, 26, 30)))
        bg.alpha_composite(text_img("UNITÉ 91", MALO), (176, 60))
        # hazard stripe on the floor
        for x in range(0, WORLD2, 12):
            d.polygon([(x, 252), (x + 6, 252), (x + 2, 256), (x - 4, 256)], fill=rgba((230, 190, 40)))
        # the box with the label we zoom on
        self.LBL = 300
        d.rectangle([self.LBL - 4, 220, self.LBL + 44, 244], fill=rgba((150, 120, 80)))
        d.rectangle([self.LBL - 4, 220, self.LBL + 44, 223], fill=rgba((170, 140, 96)))
        self.bg = outline(bg)
        lab = text_img("SCP-1471", (30, 30, 30))
        self.bg.alpha_composite(new(lab.width + 2, 10, rgba((240, 240, 230))), (self.LBL - 1, 228))
        self.bg.alpha_composite(lab, (self.LBL, 226))
        self.dust = [(r.uniform(0, WORLD2), r.uniform(60, 250), r.random()) for _ in range(40)]

    def frame(self, t):
        world = self.bg.copy()
        d = DR(world)
        # ceiling neons, one flickers
        for i, nx in enumerate(range(20, WORLD2, 90)):
            on = not (i == 2 and (int(t * 11) % 6 == 0 or 2.4 < t < 2.6))
            d.rectangle([nx, 50, nx + 40, 54], fill=rgba((236, 250, 240) if on else (90, 100, 96)))
            if on:
                d.polygon([(nx, 54), (nx + 40, 54), (nx + 60, 130), (nx - 20, 130)], fill=rgba((230, 255, 240), 22))
        for (dx0, dy0, p) in self.dust:
            xx = dx0 + math.sin(t * 0.8 + p * 9) * 4
            yy = dy0 + math.sin(t * 0.5 + p * 5) * 6
            if math.sin(t * 2 + p * 30) > 0.2:
                d.point((xx, yy), fill=rgba((230, 240, 220), 140))
        if t < 3.6:
            dx = lerp(4, self.LBL - 50, ease(t / 3.6))
            spr, _ = doctor(phase=(t * 2.0) % 1, prop='bag')
        else:
            dx = self.LBL - 50
            spr, _ = doctor(front='point' if t > 3.9 else 'down', prop=None if t > 3.9 else 'bag',
                            mouth='neutral', blink=(5.0 < t < 5.1))
        paste(world, spr, dx, 250 - 63)
        cam = clamp(dx + 18 - W / 2, 0, WORLD2 - W)
        img = world.crop((int(cam), 0, int(cam) + W, H))
        if t > 4.0:
            lx = int(self.LBL - cam)
            img = img.crop((lx - 36, 150, lx + 54, 310)).resize((W, H), Image.NEAREST)
            caption(img, "BATTERIES RETIRÉES", 4.3, t, y=22, accent=MALO)
        else:
            caption(img, "DES CENTAINES DE TÉLÉPHONES", 0.6, t, y=22, accent=MALO)
        if 4.0 < t < 4.1:
            img = letterbox_flash(img, 0.6)
        img = iris(img, t, 0.35, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False)
        return img


# ============================================================ S3 THE APP ON A TEST PHONE (wide then x2)
class E3:
    dur = 6.6

    def __init__(self):
        bg = new(W, H, rgba((36, 58, 64)))
        d = DR(bg)
        for y in range(0, 236, 16):
            d.line([0, y, W, y], fill=rgba((40, 64, 70)))
        d.rectangle([0, 236, W, H], fill=rgba((46, 40, 40)))
        # lab desk
        d.rectangle([60, 236, W, 244], fill=rgba((150, 156, 166)))
        d.rectangle([66, 244, 70, H], fill=rgba((100, 106, 116))); d.rectangle([170, 244, 174, H], fill=rgba((100, 106, 116)))
        # monitor with waveform
        d.rectangle([150, 196, 178, 222], fill=rgba((30, 32, 40)))
        d.rectangle([162, 222, 166, 236], fill=rgba((60, 62, 70)))
        # phone stand
        d.polygon([(110, 236), (136, 236), (128, 226), (118, 226)], fill=rgba((80, 84, 96)))
        # poster
        d.rectangle([14, 70, 50, 110], fill=rgba((230, 230, 220)))
        d.ellipse([22, 76, 42, 96], outline=rgba((40, 40, 50)), width=2)
        d.line([32, 80, 32, 92], fill=rgba((40, 40, 50)), width=2)
        bg.alpha_composite(text_img("SCP", (40, 40, 50)), (23, 97))
        self.bg = outline(bg)

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        # wall clock spinning fast: hours go by
        cx, cy = 120, 80
        d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=rgba((240, 240, 230)), outline=rgba(OUT[:3]))
        a = t * 4
        d.line([cx, cy, cx + math.cos(a) * 9, cy + math.sin(a) * 9], fill=rgba(OUT[:3]))
        d.line([cx, cy, cx + math.cos(a / 12) * 6, cy + math.sin(a / 12) * 6], fill=rgba(P['red']), width=2)
        # monitor scanline
        for i in range(24):
            yy = 209 + math.sin(t * 6 + i * 0.6) * 5
            d.point((152 + i, yy), fill=rgba(MALO))
        # the phone
        sx0, sy0, sx1, sy1 = phone_body(d, 96, 140, 150, 228)
        glow(img, 123, 184, 34, MALO, 0.12)
        d = DR(img)
        d.rectangle([sx0, sy0, sx1, sy1], fill=rgba((240, 244, 246)))
        installed = t > 3.8
        if not installed:
            d.rectangle([sx0 + 2, sy0 + 2, sx0 + 14, sy0 + 14], fill=rgba(MALO_D))
            img.alpha_composite(text_img("M", (255, 255, 255)), (sx0 + 5, sy0 + 1))
            img.alpha_composite(text_img("MALO", (20, 20, 30)), (sx0 + 17, sy0 + 2))
            img.alpha_composite(text_img("V1.0.0", (90, 90, 100)), (sx0 + 2, sy0 + 17))
            img.alpha_composite(text_img("GRATUIT", MALO_D), (sx0 + 2, sy0 + 29))
            img.alpha_composite(text_img("AVIS (0)", (90, 90, 100)), (sx0 + 2, sy0 + 41))
            img.alpha_composite(text_img("9,8 MO", (90, 90, 100)), (sx0 + 2, sy0 + 53))
            # install bar
            k = clamp((t - 2.2) / 1.4)
            d.rectangle([sx0 + 2, sy0 + 66, sx1 - 2, sy0 + 70], fill=rgba((200, 206, 210)))
            d.rectangle([sx0 + 2, sy0 + 66, sx0 + 2 + (sx1 - sx0 - 4) * k, sy0 + 70], fill=rgba(MALO_D))
        else:
            # home screen: a grid of icons, one empty slot blinking
            cols = [(240, 100, 90), (90, 160, 240), (250, 200, 60), (120, 200, 120), (190, 120, 220),
                    (250, 150, 60), (80, 200, 210), (240, 120, 180), (160, 160, 170), None, (100, 120, 240)]
            for i, c in enumerate(cols):
                gx = sx0 + 3 + (i % 3) * 16
                gy = sy0 + 4 + (i // 3) * 16
                if c is None:
                    if int(t * 3) % 2:
                        d.rectangle([gx, gy, gx + 11, gy + 11], outline=rgba((200, 60, 70)))
                        img.alpha_composite(text_img("?", (200, 60, 70)), (gx + 3, gy - 1))
                else:
                    d.rounded_rectangle([gx, gy, gx + 11, gy + 11], radius=3, fill=rgba(c))
        # doctor at the desk
        if t < 2.0:
            spr, _ = doctor(front='down', mouth='neutral', blink=(0.8 < t < 0.9))
        else:
            spr, _ = doctor(front='point', mouth='open' if installed and t < 4.6 else 'neutral', blink=(5.2 < t < 5.3))
        paste(img, spr, 58, 236 - 64)
        if t < 1.6:
            view = img
            caption(view, "LE PATIENT ? UNE APPLI !", 0.4, t, y=24, accent=MALO)
        else:
            view = img.crop((78, 120, 168, 280)).resize((W, H), Image.NEAREST)
            caption(view, "SCP-1471 - CLASSE EUCLIDE", 1.8, t, y=22, accent=MALO)
            if installed:
                caption(view, "INSTALLÉE... SANS ICÔNE", 4.0, t, y=286, accent=P['red'])
            else:
                caption(view, "AUCUN DÉVELOPPEUR", 2.6, t, y=286, accent=(250, 200, 60))
        if 1.6 < t < 1.7:
            view = letterbox_flash(view, 0.6)
        view = iris(view, t, 0.35, opening=True)
        if t > self.dur - 0.4:
            view = iris(view, t - (self.dur - 0.4), 0.4, opening=False)
        return view


# ============================================================ S4 THE PHOTOS: 24 H / 48 H / 72 H
class E4:
    dur = 9.0

    def __init__(self):
        bg = dither_grad(W, H, [(0, (20, 16, 22)), (0.5, (54, 36, 30)), (1, (30, 22, 20))], 10)
        d = DR(bg)
        for y in range(0, H, 9):        # wooden desk grain
            d.line([0, y, W, y + 2], fill=rgba((70, 48, 38), 90))
        self.bg = bg

    def frame(self, t):
        img = self.bg.copy()
        D = self.dur
        times = (0.3, D * 0.36, D * 0.66)
        stage = sum(1 for s in times if t >= s) - 1
        since = t - times[max(0, stage)]
        buzz = since < 0.45
        ox = (int(t * 40) % 3 - 1) * 2 if buzz else 0
        lay = new(W, H)
        d = DR(lay)
        sx0, sy0, sx1, sy1 = phone_body(d, 20 + ox, 34, 160 + ox, 296)
        d.rectangle([sx0, sy0, sx1, sy1], fill=rgba((16, 18, 26)))
        # header
        d.rectangle([sx0, sy0, sx1, sy0 + 14], fill=rgba((30, 34, 44)))
        lay.alpha_composite(text_img("MALO", MALO), (sx0 + 4, sy0 + 1))
        hrs = ("H+24", "H+48", "H+72")[max(0, stage)]
        lay.alpha_composite(text_img(hrs, (200, 200, 210)), (sx1 - 28, sy0 + 1))
        # message bubbles stack: newest at bottom
        photos = (photo_park, photo_street, photo_live)
        y = sy1 - 92
        for k in range(stage, -1, -1):
            slide = ease_out((t - times[k]) / 0.4) if k == stage else 1
            yy = y + (1 - slide) * 40
            if yy < sy0 + 16:
                break
            pimg = photos[k](t)
            d.rounded_rectangle([sx0 + 2, yy - 2, sx0 + 125, yy + 86], radius=3, fill=rgba((44, 50, 62)))
            lay.alpha_composite(fade_alpha(pimg, slide), (int(sx0 + 4), int(yy)))
            y -= 96
        # buzz marks
        if buzz:
            for s in (-1, 1):
                bx = 90 + s * 80 + ox
                d.line([bx, 140, bx + s * 4, 150], fill=rgba((255, 255, 255)))
                d.line([bx, 156, bx + s * 4, 166], fill=rgba((255, 255, 255)))
        img.alpha_composite(outline(lay))
        glow(img, 90, 160, 70, (180, 210, 255), 0.06)
        labels = ("24 H - TES LIEUX HABITUELS", "48 H - LIEUX RÉCENTS", "72 H - EN DIRECT !")
        accents = (MALO, (250, 200, 60), P['red'])
        for k in range(stage + 1):
            if k == stage:
                caption(img, labels[k], times[k] + 0.2, t, y=10, accent=accents[k])
        if stage == 2 and t > times[2] + 1.6:
            caption(img, "TOUJOURS CETTE SILHOUETTE", times[2] + 1.6, t, y=300, accent=P['red'])
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.08:
            img = letterbox_flash(img, 0.8, col=(0, 0, 0))
        return img


# ============================================================ S5 AFTER 90 HOURS: REFLECTIONS
class E5:
    dur = 7.0

    def __init__(self):
        bg = new(W, H, rgba((30, 34, 58)))
        d = DR(bg)
        d.rectangle([0, 246, W, H], fill=rgba((40, 36, 44)))
        d.line([0, 246, W, 246], fill=rgba((20, 18, 26)))
        for x in range(0, W, 30):
            d.line([x, 0, x, 246], fill=rgba((34, 38, 64)))
        # big window frame
        d.rectangle([92, 50, 176, 226], fill=rgba((60, 56, 70)))
        d.rectangle([96, 54, 172, 222], fill=rgba((12, 14, 30)))
        self.bg = bg
        # city lights behind the glass
        r = rng(5)
        self.lights = [(r.uniform(98, 170), r.uniform(120, 220), r.choice([(250, 210, 120), (120, 200, 255), (255, 120, 140)]),
                        r.random()) for _ in range(26)]
        # coat rack prop
        self.events = None

    def frame(self, t):
        D = self.dur
        e1 = (D * 0.34, D * 0.34 + 0.22)
        e2 = (D * 0.58, D * 0.58 + 0.5)
        dark = e1[0] < t < e1[1] or e2[0] < t < e2[1]
        img = self.bg.copy()
        d = DR(img)
        for (lx, ly, c, p) in self.lights:
            if math.sin(t * 1.5 + p * 20) > -0.7:
                d.rectangle([lx, ly, lx + 1, ly + 1], fill=rgba(c))
        rain(img, t, 40, 8, alpha=110, box=(96, 54, 172, 222), speed=160, slant=1)
        d = DR(img)
        # droplets running down the glass
        for i in range(6):
            dx = 100 + i * 12
            dy = 54 + ((t * 18 + i * 37) % 168)
            d.rectangle([dx, dy, dx, dy + 2], fill=rgba((190, 210, 240), 160))
        # doctor's faint reflection in the glass (mirrored)
        spr_ref, _ = doctor(front='down', mouth='neutral')
        refl = fade_alpha(spr_ref.transpose(FLIP), 0.25)
        paste(img, refl, 120, 150)
        # the figure: only in the reflection, only when the light dies
        if dark:
            sh = shade(84, 0.35, arm=0.0)
            paste(img, fade_alpha(sh, 0.85), 110, 138)
        d.rectangle([132, 54, 136, 222], fill=rgba((60, 56, 70)))   # mullion
        d.polygon([(96, 54), (112, 54), (96, 80)], fill=rgba((255, 255, 255), 30))
        # desk lamp flickers
        if not dark:
            glow(img, 30, 196, 40, (255, 220, 150), 0.22)
        d = DR(img)
        d.rectangle([10, 226, 66, 232], fill=rgba((110, 76, 54)))
        d.rectangle([14, 232, 18, 246], fill=rgba((80, 56, 40))); d.rectangle([58, 232, 62, 246], fill=rgba((80, 56, 40)))
        d.rectangle([26, 214, 34, 226], fill=rgba((70, 70, 80)))
        d.polygon([(22, 206), (38, 206), (34, 196), (26, 196)], fill=rgba((230, 200, 110) if not dark else (60, 56, 50)))
        # doctor looks at the window, then turns around at the second event
        turned = e2[1] < t < e2[1] + 1.4
        spr, _ = doctor(front='down' if not turned else 'point', mouth='open' if turned else 'neutral',
                        blink=(1.0 < t < 1.1))
        if turned:
            spr = spr.transpose(FLIP)
        paste(img, spr, 70, 246 - 64)
        if turned:
            d.rectangle([84, 168, 86, 174], fill=rgba(P['red']))
            d.rectangle([84, 176, 86, 177], fill=rgba(P['red']))
        if dark:
            a = np.array(img)
            a[:, :, :3] = (a[:, :, :3] * 0.35).astype(np.uint8)
            img = Image.fromarray(a)
            if True:
                sh = shade(84, 0.4)
                paste(img, fade_alpha(sh, 0.9), 110, 138)
        # close shot x2 after the first event
        if t > e1[0] - 0.05:
            img = img.crop((66, 100, 156, 260)).resize((W, H), Image.NEAREST)
            caption(img, "DANS LES REFLETS...", e1[1] + 0.2, t, y=286, accent=P['red'])
        caption(img, "APRÈS 90 HEURES", 0.4, t, y=22, accent=MALO)
        if turned:
            caption(img, "... PERSONNE ?", e2[1] + 0.1, t, y=50, accent=(250, 200, 60))
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False)
        return img


# ============================================================ S6 PORTRAIT: THE ONLY CURE
class E6:
    dur = 7.0

    def frame(self, t):
        D = self.dur
        yy, xx = np.mgrid[0:H, 0:W]
        rr = np.hypot(xx - 136, yy - 230)
        a = np.zeros((H, W, 4), np.uint8)
        lvl = np.clip(70 - (rr // 14) * 7, 8, 70)
        pulled = clamp((t - D * 0.55) / 0.6)
        on = pulled < 0.5
        a[:, :, 0] = lvl * (0.4 if on else 0.6)
        a[:, :, 1] = lvl * (0.9 if on else 0.6)
        a[:, :, 2] = lvl * (0.7 if on else 0.8)
        a[:, :, 3] = 255
        img = Image.fromarray(a.astype(np.uint8))
        d = DR(img)
        # rain streaks on a dark window behind
        d.rectangle([6, 40, 70, 120], fill=rgba((16, 18, 34)))
        rain(img, t, 18, 4, alpha=120, box=(6, 40, 70, 120), speed=120, slant=1)
        d = DR(img)
        d.rectangle([4, 38, 72, 40], fill=rgba((50, 46, 60))); d.rectangle([37, 40, 39, 120], fill=rgba((50, 46, 60)))
        pt = portrait(brow='frown' if t < D * 0.5 else 'neutral', blink=(1.4 < t < 1.5),
                      mouth='open' if D * 0.5 < t < D * 0.6 else ('smile' if t > D * 0.7 else 'neutral'),
                      glint=((t - 0.5) / 0.6) if 0.5 < t < 1.1 else -1,
                      bubble='!' if D * 0.3 < t < D * 0.5 else None)
        paste(img, pt, 8, 320 - 112 - 44)
        # phone in hand, battery slides out
        lay = new(W, H)
        ld = DR(lay)
        sx0, sy0, sx1, sy1 = phone_body(ld, 124, 190, 166, 262)
        if on:
            ld.rectangle([sx0, sy0, sx1, sy1], fill=rgba(MALO_D))
            if int(t * 3) % 2:
                ld.rectangle([sx0 + 3, sy0 + 4, sx1 - 3, sy0 + 14], fill=rgba((240, 244, 246)))
                lay.alpha_composite(text_img("MALO", MALO_D), (sx0 + 6, sy0 + 3))
            glow(lay, 145, 226, 24, MALO, 0.2)
        else:
            ld.rectangle([sx0, sy0, sx1, sy1], fill=rgba((10, 10, 14)))
        by = 262 + pulled * 22
        if pulled > 0:
            ld.rectangle([130, by - 18, 160, by], fill=rgba((60, 60, 70)))
            ld.rectangle([132, by - 16, 158, by - 2], fill=rgba((230, 200, 60)))
            lay.alpha_composite(text_img("+", (30, 30, 30)), (134, int(by - 15)))
            lay.alpha_composite(text_img("-", (30, 30, 30)), (150, int(by - 15)))
        img.alpha_composite(outline(lay))
        d = DR(img)
        d.rectangle([0, 290, W, H], fill=rgba((10, 10, 16)))
        caption(img, "SEUL REMÈDE CONNU", 0.4, t, y=10, accent=MALO)
        caption(img, "NE PLUS REGARDER LES IMAGES", 1.6, t, y=294, accent=(250, 200, 60))
        if t > D * 0.6:
            caption(img, "BATTERIE RETIRÉE !", D * 0.6, t, y=30, accent=P['red'])
        if D * 0.55 < t < D * 0.55 + 0.1:
            img = letterbox_flash(img, 0.5)
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False, cx=145, cy=230)
        return img


# ============================================================ S7 SEALED, A WAVE FROM THE RAIN, TO BE CONTINUED
class E7:
    dur = 8.0

    def __init__(self):
        bg = new(W, H, rgba((48, 52, 60)))
        d = DR(bg)
        d.rectangle([0, 250, W, H], fill=rgba((36, 38, 46)))
        d.line([0, 250, W, 250], fill=rgba((80, 84, 96)))
        # wall of numbered steel drawers
        for gx in range(96, 176, 26):
            for gy in range(70, 250, 30):
                d.rectangle([gx, gy, gx + 24, gy + 28], fill=rgba((130, 136, 146)))
                d.rectangle([gx + 8, gy + 12, gx + 16, gy + 14], fill=rgba((70, 74, 84)))
        # window on the left onto the rainy yard
        d.rectangle([8, 70, 84, 170], fill=rgba((70, 74, 84)))
        d.rectangle([12, 74, 80, 166], fill=rgba((12, 14, 28)))
        self.bg = outline(bg)

    def frame(self, t):
        D = self.dur
        img = self.bg.copy()
        d = DR(img)
        # outside: a streetlamp, and the figure slowly raising a hand (trying to communicate)
        glow(img, 60, 96, 16, (255, 230, 160), 0.25)
        d = DR(img)
        d.rectangle([58, 92, 62, 96], fill=rgba((255, 236, 180)))
        d.rectangle([59, 96, 61, 166], fill=rgba((40, 40, 50)))
        vis = clamp((t - 1.6) / 1.0) * (1 - clamp((t - (D - 2.6)) / 0.8))
        if vis > 0:
            arm = ease((t - 2.6) / 0.8) * (1 - ease((t - (D - 3.2)) / 0.6)) * (0.8 + 0.2 * math.sin(t * 5))
            sh = shade(56, 0.4, arm=arm)
            paste(img, fade_alpha(sh, 0.8 * vis), 18, 108)
        rain(img, t, 30, 11, alpha=120, box=(12, 74, 80, 166), speed=150, slant=2)
        d = DR(img)
        d.rectangle([45, 74, 47, 166], fill=rgba((70, 74, 84)))
        # the drawer "SCP-1471" slides shut
        k = ease((t - 0.8) / 0.8)
        gx, gy = 122, 190
        d.rectangle([gx, gy, gx + 24 + (1 - k) * 16, gy + 28], fill=rgba((150, 156, 166)))
        d.rectangle([gx + 2, gy + 2, gx + 22, gy + 10], fill=rgba((240, 240, 230)))
        img.alpha_composite(text_img("1471", (30, 30, 30)), (gx + 1, gy))
        if t > 1.7:
            d.rectangle([gx + 18, gy + 20, gx + 22, gy + 24], fill=rgba((60, 255, 120)))
        # doctor: closes drawer, notices the window, waves back, then leaves
        if t < 1.6:
            spr, _ = doctor(front='cast', mouth='neutral')
            x = 84
            flip = False
        elif t < D - 2.4:
            spr, _ = doctor(front='wave' if t > 3.0 else 'down', mouth='smile' if t > 3.0 else 'open',
                            blink=(2.2 < t < 2.3))
            x, flip = 84, True
        else:
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag', mouth='smile')
            x = lerp(84, -40, ease((t - (D - 2.4)) / 1.6))
            flip = True
        if flip:
            spr = spr.transpose(FLIP)
        paste(img, spr, x, 250 - 64)
        caption(img, "SCP-1471 : CONFINÉ", 0.5, t, y=22, accent=(60, 255, 120))
        if t > D - 3.0:
            ts = text_img("À SUIVRE...", (255, 255, 255), shadow=(22, 18, 36), scale=2)
            if int((t - (D - 3.0)) * 3) % 2 == 0 or t > D - 2.2:
                paste(img, ts, (W - ts.width) // 2, 40)
        c1 = text_img("SCP-1471 : LURKD", (200, 204, 220))
        c2 = text_img("SCP WIKI - CC BY-SA 3.0", (200, 204, 220))
        paste(img, c1, (W - c1.width) // 2, 286)
        paste(img, c2, (W - c2.width) // 2, 298)
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.7:
            img = iris(img, t - (self.dur - 0.7), 0.7, opening=False, cx=46, cy=130)
        return img


SCENES = [E1, E2, E3, E4, E5, E6, E7]


META = {
    "title": "Dr Pixel - Épisode 10 : L'appli qui t'observe (SCP-1471)",
    "file": "DrPixel-EP010-SCP-1471.mp4",
    "voice": "Charon",
    "tiktok_title": "Dr Pixel face à SCP-1471",
    "caption": ("Une appli gratuite qui t'envoie des photos... avec toujours la même silhouette dedans 📱 "
                "Le docteur Pixel enquête sur SCP-1471. Tu l'aurais installée ? "
                "#scp #scpfoundation #scp1471 #pixelart #animation "
                "· SCP-1471 par LurkD, scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "Ce soir, sous une pluie battante, le docteur Pixel est appelé au Site 45 pour une consultation vraiment pas comme les autres.",
     "say": "Ce soir, sous une pluie battante, le docteur Pixel est appelé au site quarante-cinq pour une consultation vraiment pas comme les autres."},
    {"text": "Dans l'unité de stockage 91 dorment des centaines de téléphones confisqués, tous privés de leur batterie.",
     "say": "Dans l'unité de stockage quatre-vingt-onze dorment des centaines de téléphones confisqués, tous privés de leur batterie."},
    {"text": "Le patient, c'est SCP-1471, une appli gratuite appelée MalO. Aucun développeur, aucune icône, et impossible à désinstaller.",
     "say": "Le patient, c'est S.C.P. un quatre sept un, une appli gratuite appelée Malo. Aucun développeur, aucune icône, et impossible à désinstaller."},
    {"text": "Toutes les quelques heures, elle t'envoie une photo. D'abord tes lieux habituels, puis ceux où tu viens de passer, puis toi, en direct. Et toujours, quelque part, une grande silhouette noire au crâne de chien.",
     "say": "Toutes les quelques heures, elle t'envoie une photo. D'abord tes lieux habituels, puis ceux où tu viens de passer, puis toi, en direct. Et toujours, quelque part, une grande silhouette noire au crâne de chien."},
    {"text": "Après quatre-vingt-dix heures, on commence à l'apercevoir pour de vrai, du coin de l'œil ou dans les reflets."},
    {"text": "Le seul remède connu, c'est d'arrêter de regarder ces images avant ce délai. Alors le docteur retire la batterie, sans hésiter."},
    {"text": "Bonne nouvelle, aucune activité hostile n'a été signalée. La silhouette semble même essayer de communiquer. Abonne-toi pour la prochaine consultation du docteur Pixel."},
]
