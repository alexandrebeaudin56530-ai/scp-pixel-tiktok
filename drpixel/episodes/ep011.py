"""Dr Pixel - Episode 11: 'Le patient qu'on oublie' (SCP-055, Site-19).
SCP-055 by qntm and CptBellman, SCP Wiki, CC BY-SA 3.0."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from lib import *
from chars import doctor, portrait, limb

COPPER = (196, 116, 62)
COPPER_D = (138, 76, 40)
CEM = (150, 150, 146)
CEM_D = (116, 116, 114)
CEM_L = (178, 178, 172)
GLITCH = (120, 230, 210)
FLOOR_Y = 250


# ============================================================ the anomaly (never shown clearly)
def _shape(kind, cx, cy, r, rot):
    """Polygon points for one of the 'not round' silhouettes."""
    if kind == 0:      # square
        n, rr = 4, [r * 1.15] * 4
    elif kind == 1:    # triangle
        n, rr = 3, [r * 1.3] * 3
    elif kind == 2:    # star
        n, rr = 10, [r * 1.3 if i % 2 == 0 else r * 0.55 for i in range(10)]
    else:              # hexagon
        n, rr = 6, [r * 1.1] * 6
    return [(cx + math.cos(rot + i * 2 * math.pi / n) * rr[i],
             cy + math.sin(rot + i * 2 * math.pi / n) * rr[i]) for i in range(n)]


def anomaly(t, size=30, fade=0.0, seed=0):
    """SCP-055 as a flickering block of TV static whose outline keeps changing.
    fade 0..1 makes it dissolve (forgotten)."""
    s = size
    m = Image.new('L', (s, s), 0)
    md = ImageDraw.Draw(m)
    kind = int(t * 1.6 + seed) % 4
    rot = t * 0.7 + seed
    md.polygon(_shape(kind, s / 2, s / 2, s * 0.36, rot), fill=255)
    mask = np.array(m) > 0
    rr = np.random.RandomState(int(t * 24) + seed * 977)
    noise = rr.randint(40, 230, (s, s))
    a = np.zeros((s, s, 4), np.uint8)
    a[:, :, 0] = noise * 0.85
    a[:, :, 1] = noise
    a[:, :, 2] = noise * 0.95
    # horizontal tear lines
    for y in range(0, s, 5):
        if rr.rand() < 0.35:
            a[y, :, :3] = (GLITCH[0], GLITCH[1], GLITCH[2])
    keep = mask & (rr.rand(s, s) > fade)
    a[:, :, 3] = np.where(keep, 255, 0)
    img = Image.fromarray(a)
    # chromatic offsets
    out = new(s + 4, s)
    sh = np.zeros((s, s, 4), np.uint8)
    sh[:, :, :3] = (220, 60, 120)
    sh[:, :, 3] = np.where(keep, 150, 0)
    out.alpha_composite(Image.fromarray(sh), (0, 0))
    sh[:, :, :3] = (60, 200, 255)
    out.alpha_composite(Image.fromarray(sh), (4, 0))
    out.alpha_composite(img, (2, 0))
    return out


def concrete_wall(d, x0, y0, x1, y1, seed):
    r = rng(seed)
    d.rectangle([x0, y0, x1, y1], fill=rgba(CEM))
    for y in range(y0, y1, 14):
        d.line([x0, y, x1, y], fill=rgba(CEM_D))
    for _ in range((x1 - x0) * (y1 - y0) // 60):
        x, y = r.randint(x0, x1), r.randint(y0, y1)
        d.point((x, y), fill=rgba(CEM_D if r.random() < 0.6 else CEM_L))


def mesh(d, x0, y0, x1, y1, step=6, col=COPPER, a=255):
    for x in range(x0, x1 + 1, step):
        d.line([x, y0, x, y1], fill=rgba(col, a))
    for y in range(y0, y1 + 1, step):
        d.line([x0, y, x1, y], fill=rgba(col, a))


def heavy_door(d, x, y, w, h, k):
    """Heavy grey door; k = 0 closed .. 1 open (slides to the left)."""
    d.rectangle([x - 3, y - 3, x + w + 3, y + h], fill=rgba((60, 62, 70)))
    d.rectangle([x, y, x + w, y + h], fill=rgba((14, 14, 18)))
    off = int(k * (w - 3))
    dx = x - off
    d.rectangle([dx, y, dx + w, y + h], fill=rgba((104, 108, 118)))
    d.rectangle([dx + 2, y + 2, dx + w - 2, y + h - 2], outline=rgba((84, 88, 98)))
    for yy in range(y + 6, y + h - 4, 9):
        d.line([dx + 3, yy, dx + w - 3, yy + 3], fill=rgba((230, 180, 40)))
    d.rectangle([dx + w - 6, y + h // 2 - 4, dx + w - 3, y + h // 2 + 4], fill=rgba((200, 204, 214)))


def crow(d, x, y, flap):
    c = rgba((26, 24, 32))
    d.rectangle([x - 2, y - 1, x + 2, y + 1], fill=c)
    d.point((x + 3, y - 1), fill=c)
    if flap:
        d.line([x - 3, y - 4, x, y - 1, x + 3, y - 4], fill=c)
    else:
        d.line([x - 3, y + 2, x, y, x + 3, y + 2], fill=c)


# ============================================================ S1 MISTY FIELD: the isolated cement block
class E1:
    dur = 6.2

    def __init__(self):
        r = rng(55)
        sky = dither_grad(W, H, [(0, (150, 170, 190)), (0.45, (200, 206, 210)), (0.7, (214, 210, 196)), (1, (190, 186, 160))], 12)
        d = DR(sky)
        # far hills and poplars
        pts = [(0, 170)] + [(x, 150 + r.randint(-8, 8)) for x in range(0, W + 20, 20)] + [(W, 200), (0, 200)]
        d.polygon(pts, fill=rgba((150, 164, 160)))
        for px in range(4, W, 23):
            hh = r.randint(20, 34)
            d.ellipse([px, 162 - hh, px + 7, 166], fill=rgba((120, 138, 128)))
        self.sky = sky
        b = new(W, H)
        bd = ImageDraw.Draw(b)
        # field of tall grass
        bd.rectangle([0, 196, W, H], fill=rgba((150, 160, 104)))
        for y in range(198, H, 6):
            for x in range((y * 7) % 5, W, 5):
                bd.line([x, y, x + 1, y - 3], fill=rgba((126, 138, 86)))
        # dirt path toward the block
        bd.polygon([(70, H), (110, H), (98, 232), (90, 232)], fill=rgba((170, 150, 112)))
        # the cement cube
        concrete_wall(bd, 52, 150, 128, 232, 3)
        bd.polygon([(128, 150), (146, 140), (146, 222), (128, 232)], fill=rgba(CEM_D))
        bd.polygon([(52, 150), (70, 140), (146, 140), (128, 150)], fill=rgba(CEM_L))
        # copper Faraday mesh around it
        for x in range(46, 136, 6):
            bd.line([x, 144, x, 236], fill=rgba(COPPER))
        for y in range(144, 237, 8):
            bd.line([46, y, 134, y], fill=rgba(COPPER))
        bd.line([134, 144, 152, 134], fill=rgba(COPPER_D))
        for y in range(144, 237, 8):
            bd.line([134, y, 152, y - 10], fill=rgba(COPPER_D))
        bd.rectangle([46, 144, 134, 146], fill=rgba(COPPER_D))
        # 50 m distance posts
        for (px, py) in ((12, 236), (162, 238)):
            bd.rectangle([px, py - 22, px + 2, py], fill=rgba((80, 70, 60)))
            bd.rectangle([px - 6, py - 24, px + 8, py - 16], fill=rgba((240, 200, 40)))
            b.alpha_composite(text_img("50M", (30, 30, 30)), (px - 6, py - 26))
        self.fg = outline(b)
        self.fog = [(r.uniform(0, W), r.uniform(150, 260), r.uniform(30, 70), r.uniform(2, 6)) for _ in range(12)]
        self.crows = [(56 + i * 14 + r.randint(-2, 2), 0.3 * i) for i in range(5)]

    def frame(self, t):
        img = self.sky.copy()
        img.alpha_composite(self.fg)
        d = DR(img)
        # crows on the top of the mesh, they fly off when the doctor arrives
        for i, (cx, ph) in enumerate(self.crows):
            k = clamp((t - 2.4 - i * 0.15) / 2.0)
            x = cx + k * 90 * (1 if i % 2 else 0.6)
            y = 142 - k * 120 - math.sin(k * 9) * 3
            crow(d, x, y, flap=(k > 0 and int(t * 10 + i) % 2 == 0))
        # doctor walks along the path
        if t < 3.2:
            x = lerp(-34, 74, ease_out(t / 3.2))
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag')
        else:
            x = 74
            spr, _ = doctor(front='point' if 3.6 < t < 5.0 else 'down', prop=None if 3.6 < t < 5.0 else 'bag',
                            mouth='open' if 3.8 < t < 4.4 else 'smile', blink=(4.8 < t < 4.9))
        paste(img, spr, x, 268 - 64)
        # drifting fog banks
        d = DR(img)
        for (fx, fy, fw, sp) in self.fog:
            xx = (fx + t * sp) % (W + 80) - 40
            d.ellipse([xx, fy, xx + fw, fy + 8], fill=rgba((236, 238, 240), 70))
        # title
        if t < 3.0:
            ti = text_img("DR PIXEL", (255, 255, 255), shadow=(22, 18, 36), scale=3)
            yk = ease_out(t / 0.6)
            ty = int(lerp(-40, 40, yk) - ease((t - 2.4) / 0.6) * 120)
            paste(img, ti, (W - ti.width) // 2, ty)
            if t > 0.6:
                st = text_img("ÉPISODE 11", GLITCH, shadow=(22, 18, 36))
                paste(img, st, (W - st.width) // 2, ty + 44)
        caption(img, "SITE-19 - BLOC ISOLÉ", 3.2, t, y=24, accent=COPPER)
        caption(img, "RESTEZ À 50 MÈTRES", 4.2, t, y=294, accent=(240, 200, 40))
        img = iris(img, t, 0.6, opening=True)
        if t > self.dur - 0.5:
            img = iris(img, t - (self.dur - 0.5), 0.5, opening=False, cx=92, cy=236)
        return img


# ============================================================ S2 BETWEEN CEMENT AND COPPER (travelling)
class E2:
    dur = 6.4
    WW = 400

    def __init__(self):
        WW = self.WW
        bg = new(WW, H, rgba((40, 38, 36)))
        d = DR(bg)
        concrete_wall(d, 0, 60, WW, 250, 8)
        d.rectangle([0, 0, WW, 60], fill=rgba((30, 30, 32)))
        d.rectangle([0, 250, WW, H], fill=rgba((70, 66, 60)))
        for x in range(0, WW, 20):
            d.line([x, 250, x - 10, H], fill=rgba((60, 56, 52)))
        d.line([0, 250, WW, 250], fill=rgba((110, 104, 96)))
        # poster: a crossed-out circle
        for px in (120, 270):
            d.rectangle([px, 120, px + 26, 154], fill=rgba((236, 232, 214)))
            d.ellipse([px + 5, 126, px + 21, 142], outline=rgba((40, 40, 50)), width=2)
            d.line([px + 4, 143, px + 22, 125], fill=rgba(P['red']), width=2)
            d.rectangle([px + 4, 146, px + 22, 147], fill=rgba((120, 120, 130)))
            d.rectangle([px + 4, 149, px + 16, 150], fill=rgba((120, 120, 130)))
        # empty guard post: desk + chair
        d.rectangle([196, 214, 236, 218], fill=rgba((110, 76, 50)))
        d.rectangle([198, 218, 200, 250], fill=rgba((90, 60, 40)))
        d.rectangle([232, 218, 234, 250], fill=rgba((90, 60, 40)))
        d.rectangle([242, 226, 256, 230], fill=rgba((60, 60, 70)))
        d.rectangle([254, 206, 257, 230], fill=rgba((60, 60, 70)))
        d.line([244, 230, 244, 250], fill=rgba((60, 60, 70)))
        d.line([254, 230, 254, 250], fill=rgba((60, 60, 70)))
        d.rectangle([206, 206, 222, 214], fill=rgba((40, 44, 52)))  # switched-off monitor
        # heavy door at the end of the corridor
        self.door_x = 340
        self.bg = outline(bg)
        self.r = rng(4)

    def frame(self, t):
        WW = self.WW
        world = self.bg.copy()
        d = DR(world)
        # swinging ceiling lamps
        for i, lx in enumerate(range(40, WW, 90)):
            sw = math.sin(t * 2 + i) * 4
            d.line([lx, 60, lx + sw, 78], fill=rgba((20, 20, 24)))
            on = not (i == 2 and int(t * 7) % 5 == 0)
            d.rectangle([lx + sw - 5, 78, lx + sw + 5, 82], fill=rgba((60, 60, 64)))
            if on:
                d.polygon([(lx + sw - 5, 82), (lx + sw + 5, 82), (lx + sw + 22, 250), (lx + sw - 22, 250)],
                          fill=rgba((255, 240, 190), 26))
                d.rectangle([lx + sw - 3, 82, lx + sw + 3, 83], fill=rgba((255, 246, 210)))
        heavy_door(d, self.door_x, 170, 40, 80, 0.0)
        # doctor walks right
        walk = clamp(t / 5.0)
        x = lerp(10, 290, ease(walk))
        if walk < 1:
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag', blink=(2.0 < t < 2.1))
        else:
            spr, _ = doctor(front='point', mouth='smile')
        paste(world, spr, x, 250 - 64)
        # copper mesh in the foreground (parallax)
        cam = clamp(x - 70, 0, WW - W)
        img = world.crop((int(cam), 0, int(cam) + W, H))
        d = DR(img)
        off = int(cam * 1.4) % 8
        for xx in range(-off, W, 8):
            d.line([xx, 40, xx, 300], fill=rgba(COPPER, 110))
        for yy in range(40, 301, 8):
            d.line([0, yy, W, yy], fill=rgba(COPPER, 70))
        d.rectangle([0, 300, W, H], fill=rgba((26, 24, 24)))
        # dust in the lamp light
        for i in range(14):
            u = (t * 0.2 + i * 0.07) % 1
            dx = (i * 37 + t * 6) % W
            d.point((dx, 90 + u * 150), fill=rgba((255, 240, 200), 140))
        caption(img, "AUCUN GARDE À LA PORTE", 0.6, t, y=20, accent=COPPER)
        img = iris(img, t, 0.4, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False, cx=150, cy=210)
        return img


# ============================================================ S3 INSIDE THE 5 x 5 ROOM (wide, then close x2)
class E3:
    dur = 7.0

    def __init__(self):
        bg = new(W, H, rgba((70, 70, 70)))
        d = DR(bg)
        # back wall + ceiling in perspective
        concrete_wall(d, 30, 90, 150, 236, 21)
        d.polygon([(0, 40), (30, 90), (150, 90), (180, 40)], fill=rgba((96, 96, 94)))
        d.polygon([(0, 40), (30, 90), (30, 236), (0, 280)], fill=rgba(CEM_D))
        d.polygon([(180, 40), (150, 90), (150, 236), (180, 280)], fill=rgba(CEM_D))
        d.polygon([(0, 280), (30, 236), (150, 236), (180, 280)], fill=rgba((124, 122, 118)))
        d.rectangle([0, 280, W, H], fill=rgba((124, 122, 118)))
        for i in range(6):
            x = 30 + i * 24
            d.line([x, 236, lerp(0, 180, i / 5), 280], fill=rgba((110, 108, 104)))
        # copper glints at the edges (the cage behind the walls)
        mesh(d, 0, 0, W, 38, 8, COPPER_D)
        self.bg = outline(bg)

    def frame(self, t):
        D = self.dur
        img = self.bg.copy()
        d = DR(img)
        # bare bulb
        fl = 1.0 if int(t * 9) % 17 else 0.5
        d.line([90, 40, 90, 70], fill=rgba((20, 20, 24)))
        glow(img, 90, 74, 30 * fl, (255, 240, 200), 0.18)
        d.rectangle([87, 70, 93, 76], fill=rgba((255, 246, 210)))
        # the anomaly, center of the room
        a = anomaly(t, 34, seed=3)
        bob = math.sin(t * 2) * 2
        paste(img, a, 90 - a.width / 2, 204 - a.height + bob)
        d = DR(img)
        d.ellipse([74, 232, 106, 238], fill=rgba((40, 40, 44), 120))
        # the heavy door on the left wall keeps closing by itself
        open_k = ease(t / 0.8)
        if t > 2.0:
            open_k = 1 - 0.45 * ease((t - 2.0) / 0.8)   # it starts closing...
        if t > 3.0:
            open_k = 0.55                                 # ...stopped by the bag
        dx0 = 4
        d.rectangle([dx0, 150, dx0 + 20, 270], fill=rgba((14, 14, 18)))
        dh = int(120 * (1 - open_k))
        d.rectangle([dx0, 150, dx0 + 20, 150 + dh], fill=rgba((104, 108, 118)))
        for yy in range(152, 150 + dh, 9):
            d.line([dx0 + 2, yy, dx0 + 18, yy + 3], fill=rgba((230, 180, 40)))
        if t > 2.9:  # the doctor's bag wedged under the door
            d.rectangle([dx0 + 2, 150 + dh, dx0 + 14, 150 + dh + 8], fill=rgba((110, 60, 40)))
            d.line([dx0 + 7, 150 + dh + 3, dx0 + 9, 150 + dh + 3], fill=rgba(P['red']))
        # doctor
        if t < 1.2:
            x = lerp(-10, 34, ease_out(t / 1.2))
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag')
        elif t < 2.9:
            x = 34
            worried = t > 2.1
            spr, _ = doctor(front='point' if not worried else 'down', back='down',
                            prop=None if not worried else 'bag', mouth='open' if worried else 'neutral')
            if worried:
                spr = spr.transpose(FLIP)
        else:
            x = 40
            spr, _ = doctor(front='clip', prop='clip', mouth='smile', blink=(4.2 < t < 4.3))
        paste(img, spr, x, 276 - 64)
        # close x2 on the doctor and the anomaly
        if t > 3.6:
            view = img.crop((30, 150, 120, 310)).resize((W, H), Image.NEAREST)
            caption(view, "IMPOSSIBLE À DÉCRIRE", 3.7, t, y=280, accent=GLITCH)
            img = view
        caption(img, "SCP-055 - CLASSE : KETER", 0.4, t, y=22, accent=P['red'])
        if 2.0 < t < 3.6:
            caption(img, "LA PORTE SE VERROUILLE SEULE", 2.0, t, y=290, accent=(230, 180, 40))
        img = iris(img, t, 0.3, opening=True)
        if 3.6 <= t < 3.68:
            img = letterbox_flash(img, 0.6)
        if t > D - 0.1:
            img = letterbox_flash(img, 0.8)
        return img


# ============================================================ S4 PORTRAIT: the memory dissolves
class E4:
    dur = 6.6

    def frame(self, t):
        D = self.dur
        yy, xx = np.mgrid[0:H, 0:W]
        rr = np.hypot(xx - 90, yy - 150)
        lvl = np.clip(92 - (rr // 16) * 8, 20, 92)
        a = np.zeros((H, W, 4), np.uint8)
        a[:, :, 0] = lvl; a[:, :, 1] = lvl; a[:, :, 2] = lvl * 0.96
        a[:, :, 3] = 255
        img = Image.fromarray(a.astype(np.uint8))
        d = DR(img)
        for y in range(40, 300, 14):
            d.line([0, y, W, y], fill=rgba((70, 70, 70)))
        # the anomaly floating behind the doctor, dissolving
        fade = ease((t - D * 0.35) / (D * 0.3))
        if fade < 1:
            an = anomaly(t, 46, fade=fade, seed=7)
            paste(img, an, 116, 82)
        # white erasure stripes sweeping the screen at the moment it is forgotten
        k = (t - D * 0.35) / (D * 0.3)
        if 0 < k < 1:
            for i in range(6):
                y = (k * 360 + i * 53) % 340 - 20
                d.rectangle([0, y, W, y + 3], fill=rgba((240, 250, 250), 110))
        forgot = t > D * 0.6
        pt = portrait(brow='raise' if t < D * 0.35 else ('frown' if not forgot else 'raise'),
                      blink=(1.2 < t < 1.3 or (D * 0.62 < t < D * 0.66)),
                      mouth='open' if t < D * 0.35 else ('neutral' if not forgot else 'neutral'),
                      glint=((t - 0.4) / 0.6) if 0.4 < t < 1.0 else -1,
                      bubble='?' if forgot else None)
        paste(img, pt, 10, 320 - 112 - 40)
        d = DR(img)
        d.rectangle([0, 292, W, H], fill=rgba((10, 10, 14)))
        caption(img, "UN ANTI-MÈME", 0.4, t, y=12, accent=GLITCH)
        caption(img, "UN SECRET QUI SE GARDE SEUL", 1.4, t, y=30, accent=GLITCH)
        if forgot:
            caption(img, "QU'EST-CE QUE JE REGARDAIS ?", D * 0.6, t, y=298, accent=P['pen'])
        img = iris(img, t, 0.2, opening=True)
        if t > D - 0.4:
            img = iris(img, t - (D - 0.4), 0.4, opening=False, cx=60, cy=210)
        return img


# ============================================================ S5 OBSERVATION BOOTH: the notes erase themselves
class E5:
    dur = 7.6

    def __init__(self):
        bg = new(W, H, rgba((34, 40, 52)))
        d = DR(bg)
        # wooden panelled wall + window onto nothing (dark glass)
        for x in range(0, W, 12):
            d.rectangle([x, 40, x + 11, 220], fill=rgba((92, 70, 54)))
            d.line([x, 40, x, 220], fill=rgba((70, 52, 40)))
        d.rectangle([20, 60, 160, 140], fill=rgba((40, 44, 56)))
        d.rectangle([24, 64, 156, 136], fill=rgba((16, 20, 28)))
        d.line([90, 64, 90, 136], fill=rgba((40, 44, 56)), width=2)
        d.polygon([(24, 64), (44, 64), (24, 90)], fill=rgba((255, 255, 255), 30))
        # desk
        d.rectangle([0, 220, W, 236], fill=rgba((120, 84, 56)))
        d.rectangle([0, 236, W, H], fill=rgba((52, 40, 34)))
        d.line([0, 220, W, 220], fill=rgba((150, 110, 76)))
        # desk lamp
        d.rectangle([150, 212, 166, 220], fill=rgba((40, 70, 60)))
        d.line([158, 212, 150, 186], fill=rgba((40, 70, 60)), width=2)
        d.polygon([(140, 182), (158, 182), (152, 192), (144, 192)], fill=rgba((40, 110, 90)))
        self.bg = outline(bg)

    def notebook(self, img, t, D):
        d = DR(img)
        x0, y0, x1, y1 = 74, 196, 132, 222
        d.rectangle([x0 - 1, y0 - 1, x1 + 1, y1 + 1], fill=rgba((30, 30, 40)))
        d.rectangle([x0, y0, x1, y1], fill=rgba((244, 240, 222)))
        d.line([(x0 + x1) // 2, y0, (x0 + x1) // 2, y1], fill=rgba((200, 194, 170)))
        lines = [(x0 + 3, y0 + 4 + i * 4) for i in range(5)] + [(104, y0 + 4 + i * 4) for i in range(5)]
        for i, (lx, ly) in enumerate(lines):
            written = clamp((t - 0.4 - i * 0.22) / 0.2)
            if written <= 0:
                continue
            ln = int(24 * written)
            erased = t > D * 0.42 + i * 0.12
            if erased:   # self-classifying: becomes a black bar
                d.rectangle([lx, ly, lx + 24, ly + 2], fill=rgba((20, 20, 24)))
            else:
                for k in range(0, ln, 2):
                    d.point((lx + k, ly + (k // 2) % 2), fill=rgba(P['pen']))
                    d.point((lx + k + 1, ly + 1), fill=rgba(P['pen']))
        # the one thing that stays: a crossed-out circle
        k = clamp((t - D * 0.7) / 0.5)
        if k > 0:
            cx, cy = 103, 218
            d.arc([cx - 4, cy - 4, cx + 4, cy + 4], 0, 360 * k, fill=rgba(P['red']))
            if k >= 1:
                d.line([cx - 6, cy + 5, cx + 6, cy - 5], fill=rgba(P['red']), width=1)

    def frame(self, t):
        D = self.dur
        img = self.bg.copy()
        d = DR(img)
        # lamp light pool
        d.polygon([(144, 192), (152, 192), (180, 236), (60, 236)], fill=rgba((255, 236, 170), 40))
        # glitchy flicker in the dark window
        r = rng(int(t * 6))
        for i in range(5):
            gx, gy = r.uniform(26, 150), r.uniform(66, 132)
            d.rectangle([gx, gy, gx + r.uniform(4, 14), gy + 1], fill=rgba(GLITCH, 70))
        self.notebook(img, t, D)
        writing = t < D * 0.42
        spr, hand = doctor(front='clip' if writing else ('point' if t > D * 0.7 else 'down'),
                           prop='pen' if writing else None,
                           mouth='neutral' if writing else ('smile' if t > D * 0.75 else 'open'),
                           blink=(1.6 < t < 1.7), bob=0)
        paste(img, spr, 40, 236 - 64)
        # cut: x2 on the notebook + doctor
        view = img.crop((44, 124, 134, 284)).resize((W, H), Image.NEAREST)
        caption(view, "NOTES DE CONSULTATION", 0.3, t, y=16, accent=P['pen'])
        if D * 0.42 < t < D * 0.7:
            caption(view, "LES NOTES S'EFFACENT", D * 0.42, t, y=290, accent=P['red'])
        if t > D * 0.7:
            caption(view, "IL N'EST PAS ROND !", D * 0.7, t, y=290, accent=(60, 255, 120))
        view = iris(view, t, 0.3, opening=True)
        if t > D - 0.3:
            view = iris(view, t - (D - 0.3), 0.3, opening=False, cx=134, cy=190)
        return view


# ============================================================ S6 STAFF BOARD: faces that nobody remembers
class E6:
    dur = 6.6

    def __init__(self):
        bg = new(W, H, rgba((40, 44, 50)))
        d = DR(bg)
        for y in range(0, 250, 10):
            d.line([0, y, W, y], fill=rgba((46, 50, 58)))
        d.rectangle([0, 250, W, H], fill=rgba((28, 30, 36)))
        d.line([0, 250, W, 250], fill=rgba((70, 74, 84)))
        # cork board
        d.rectangle([20, 70, 160, 170], fill=rgba((90, 64, 40)))
        d.rectangle([24, 74, 156, 166], fill=rgba((176, 132, 84)))
        bg.alpha_composite(text_img("PERSONNEL", (250, 244, 230)), (63, 58))
        self.bg = outline(bg)
        r = rng(77)
        self.faces = [(r.choice([(214, 160, 120), (236, 184, 140), (160, 110, 80), (120, 80, 60)]),
                       r.choice([(60, 40, 30), (200, 160, 60), (30, 30, 30), (160, 60, 40), (140, 140, 140)]))
                      for _ in range(8)]

    def frame(self, t):
        D = self.dur
        img = self.bg.copy()
        d = DR(img)
        for i, (sk, hr) in enumerate(self.faces):
            cx = 30 + (i % 4) * 32
            cy = 80 + (i // 4) * 42
            d.rectangle([cx, cy, cx + 24, cy + 32], fill=rgba((244, 244, 240)))
            d.rectangle([cx + 10, cy - 2, cx + 13, cy + 1], fill=rgba(P['red']))  # pin
            gone = t > 1.4 + [3, 0, 6, 1, 5, 2, 7, 4][i] * 0.35
            if gone:  # the photo is now blank: who was this?
                d.rectangle([cx + 3, cy + 3, cx + 21, cy + 24], fill=rgba((206, 206, 210)))
                img.alpha_composite(text_img("?", (150, 150, 160)), (cx + 9, cy + 7))
            else:
                d.rectangle([cx + 3, cy + 3, cx + 21, cy + 24], fill=rgba((120, 150, 180)))
                d.rectangle([cx + 6, cy + 18, cx + 18, cy + 24], fill=rgba((244, 246, 250)))
                d.ellipse([cx + 7, cy + 6, cx + 17, cy + 18], fill=rgba(sk))
                d.rectangle([cx + 7, cy + 5, cx + 17, cy + 9], fill=rgba(hr))
                d.point((cx + 10, cy + 12), fill=rgba((30, 30, 30)))
                d.point((cx + 14, cy + 12), fill=rgba((30, 30, 30)))
            d.rectangle([cx + 4, cy + 27, cx + 20, cy + 28], fill=rgba((130, 130, 140)))
        # doctor in front of the board, then a power cut
        spr, _ = doctor(front='point' if t < D * 0.5 else 'down', mouth='open' if t > D * 0.45 else 'neutral',
                        blink=(1.0 < t < 1.1))
        paste(img, spr, 120, 250 - 64)
        # flickering tube light
        cut = (D * 0.55 < t < D * 0.62) or (D * 0.68 < t < D * 0.9) or (int(t * 11) % 13 == 0)
        d = DR(img)
        d.rectangle([60, 30, 120, 34], fill=rgba((255, 255, 240) if not cut else (60, 60, 64)))
        if cut:
            dark = new(W, H, (6, 6, 12, 225))
            img.alpha_composite(dark)
            d = DR(img)
            # only the glitch shimmer remains somewhere in the dark
            if t > D * 0.7:
                r = rng(int(t * 12))
                for i in range(6):
                    gx, gy = 20 + r.uniform(0, 30), 190 + r.uniform(0, 40)
                    d.rectangle([gx, gy, gx + r.uniform(3, 10), gy + 1], fill=rgba(GLITCH, 160))
        caption(img, "COMBIEN ONT DISPARU ?", 0.5, t, y=20, accent=P['red'])
        caption(img, "PERSONNE NE S'EN SOUVIENT", 2.4, t, y=290, accent=GLITCH)
        img = iris(img, t, 0.3, opening=True)
        if t > D - 0.4:
            img = iris(img, t - (D - 0.4), 0.4, opening=False, cx=138, cy=210)
        return img


# ============================================================ S7 SUNSET OVER THE FIELD, to be continued
class E7:
    dur = 8.4

    def __init__(self):
        r = rng(91)
        sky = dither_grad(W, H, [(0, (64, 50, 110)), (0.35, (200, 100, 110)), (0.6, (250, 170, 100)), (1, (250, 200, 130))], 12)
        d = DR(sky)
        d.ellipse([110, 120, 150, 160], fill=rgba((255, 230, 160)))
        pts = [(0, 176)] + [(x, 160 + r.randint(-8, 8)) for x in range(0, W + 20, 20)] + [(W, 210), (0, 210)]
        d.polygon(pts, fill=rgba((110, 70, 90)))
        d.rectangle([0, 196, W, H], fill=rgba((120, 100, 70)))
        for y in range(198, H, 6):
            for x in range((y * 3) % 5, W, 5):
                d.line([x, y, x + 1, y - 3], fill=rgba((96, 78, 56)))
        # the block, small in the distance, now a silhouette
        d.rectangle([18, 166, 52, 200], fill=rgba((70, 54, 70)))
        mesh(d, 15, 162, 55, 202, 4, (150, 90, 70))
        self.bg = sky

    def frame(self, t):
        D = self.dur
        img = self.bg.copy()
        d = DR(img)
        # birds coming back
        for i in range(4):
            k = (t * 0.12 + i * 0.25) % 1
            crow(d, 180 - k * 200, 80 + i * 12 + math.sin(t * 2 + i) * 3, int(t * 8 + i) % 2 == 0)
        # tiny glitch flicker on the far block
        if int(t * 5) % 3 == 0:
            d.rectangle([30, 180, 38, 181], fill=rgba(GLITCH, 180))
        # doctor: thumbs up, then scratches head, walks away
        if t < 2.2:
            spr, _ = doctor(front='thumb', prop=None, mouth='smile', blink=(1.0 < t < 1.1))
            x = 86
        elif t < 3.6:
            spr, _ = doctor(front='wave', mouth='open', blink=(2.8 < t < 2.9))
            x = 86
        else:
            x = lerp(86, 200, ease((t - 3.6) / 3.0))
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag', mouth='smile')
        paste(img, spr, x, 262 - 64)
        if 2.2 < t < 3.6:
            d = DR(img)
            img.alpha_composite(text_img("?", (255, 255, 255), shadow=(22, 18, 36)), (int(x) + 22, 186))
        caption(img, "RAPPEL : IL N'EST PAS ROND", 0.4, t, y=22, accent=GLITCH)
        if t > 4.0:
            ts = text_img("À SUIVRE...", (255, 255, 255), shadow=(22, 18, 36), scale=2)
            if int((t - 4.0) * 3) % 2 == 0 or t > 4.8:
                paste(img, ts, (W - ts.width) // 2, 96)
        d = DR(img)
        d.rectangle([0, 280, W, H], fill=rgba((24, 18, 30), 200))
        c1 = text_img("SCP-055 : QNTM ET CPTBELLMAN", (220, 210, 230))
        c2 = text_img("SCP WIKI - CC BY-SA 3.0", (220, 210, 230))
        paste(img, c1, (W - c1.width) // 2, 286)
        paste(img, c2, (W - c2.width) // 2, 298)
        img = iris(img, t, 0.3, opening=True)
        if t > D - 0.7:
            img = iris(img, t - (D - 0.7), 0.7, opening=False, cx=34, cy=184)
        return img


SCENES = [E1, E2, E3, E4, E5, E6, E7]


META = {
    "title": "Dr Pixel - Épisode 11 : Le patient qu'on oublie (SCP-055)",
    "file": "DrPixel-EP011-SCP-055.mp4",
    "voice": "Charon",
    "tiktok_title": "Dr Pixel face à SCP-055",
    "caption": ("Le docteur Pixel examine SCP-055, un patient impossible à retenir : dès qu'on détourne les yeux, "
                "on oublie tout... sauf qu'il n'est pas rond 🌀 Et toi, tu t'en souviendras ? "
                "#scp #scpfoundation #scp055 #pixelart #animation "
                "· SCP-055 par qntm et CptBellman, scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "Ce matin, le docteur Pixel est appelé au Site 19, devant un petit bloc de béton entouré d'une cage de Faraday. Ici, mieux vaut rester à cinquante mètres.",
     "say": "Ce matin, le docteur Pixel est appelé au site dix-neuf, devant un petit bloc de béton entouré d'une cage de Faraday. Ici, mieux vaut rester à cinquante mètres."},
    {"text": "Étrange, personne ne garde la porte. Et c'est parfaitement voulu."},
    {"text": "À l'intérieur se trouve SCP-055, classe Keter. Sa lourde porte se verrouille toute seule si on ne la retient pas, et derrière, un patient qu'on peut voir, filmer et décrire.",
     "say": "À l'intérieur se trouve S.C.P. zéro cinq cinq, classe Keter. Sa lourde porte se verrouille toute seule si on ne la retient pas, et derrière, un patient qu'on peut voir, filmer et décrire."},
    {"text": "Mais quelques instants plus tard, tout s'efface de ta mémoire. C'est un anti-mème, un secret qui se garde tout seul."},
    {"text": "Les notes s'accumulent, mais personne n'arrive à les étudier. Alors l'équipe a trouvé une astuce, se souvenir de ce qu'il n'est pas. Et une chose est sûre, il n'est pas rond."},
    {"text": "Le plus inquiétant, c'est qu'il pourrait avoir fait de nombreuses victimes, sans que personne ne s'en souvienne."},
    {"text": "Le docteur repart en se répétant qu'il n'est pas rond. Mais au fait, de quoi on parlait ? Abonne-toi pour la prochaine consultation du docteur Pixel."},
]
