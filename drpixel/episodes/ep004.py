"""Dr Pixel - Episode 4: 'Le vieil homme' (SCP-106).
SCP-106 by Dr Gears, SCP Wiki, CC BY-SA 3.0."""
import math, random
from PIL import Image, ImageDraw
from lib import *
from chars import doctor, portrait, limb

MUCK = (16, 12, 14)
MUCK_L = (52, 40, 40)
RUST = (150, 74, 34)
RUST_D = (96, 44, 24)
KETER = (230, 60, 60)
STEEL = (120, 128, 140)
LEAD = (88, 92, 104)
ARC = (120, 200, 255)


# ============================================================ helpers
def rain(dst, t, n, seed, speed=300, slant=0.25, col=(150, 170, 220), alpha=140, ln=7, ymax=H):
    r = rng(seed)
    d = DR(dst)
    for i in range(n):
        x0, y0, sp = r.uniform(-40, W + 20), r.uniform(0, H), r.uniform(0.8, 1.2)
        y = (y0 + t * speed * sp) % (H + 20) - 10
        x = x0 + (y - y0) * slant
        if y < ymax:
            d.line([x, y, x + ln * slant, y + ln], fill=rgba(col, alpha))


def stain(dst, cx, cy, k, seed=5, cracks=True):
    """Black corrosive patch with rust cracks, k = growth 0..1."""
    if k <= 0:
        return
    r = rng(seed)
    d = DR(dst)
    if cracks:
        for i in range(9):
            a = r.uniform(0, 2 * math.pi)
            L = r.uniform(14, 30) * k
            x, y = cx, cy
            for s in range(4):
                a += r.uniform(-0.6, 0.6)
                nx, ny = x + math.cos(a) * L / 4, y + math.sin(a) * L / 4
                d.line([x, y, nx, ny], fill=rgba(RUST_D))
                x, y = nx, ny
    for i in range(7):
        ox, oy = r.uniform(-10, 10) * k, r.uniform(-12, 12) * k
        rr = r.uniform(5, 10) * k
        d.ellipse([cx + ox - rr - 2, cy + oy - rr - 2, cx + ox + rr + 2, cy + oy + rr + 2], fill=rgba(RUST))
    for i in range(7):
        ox, oy = r.uniform(-10, 10) * k, r.uniform(-12, 12) * k
        rr = r.uniform(5, 10) * k
        d.ellipse([cx + ox - rr, cy + oy - rr, cx + ox + rr, cy + oy + rr], fill=rgba(MUCK))
    # drips
    for i in range(4):
        dx = cx + r.uniform(-12, 12) * k
        dl = r.uniform(6, 20) * k
        d.line([dx, cy, dx, cy + 8 * k + dl], fill=rgba(MUCK), width=2)
    d.point((cx - 3 * k, cy - 4 * k), fill=rgba(MUCK_L))


def shadow_man(alpha=255, eyes=1.0, reach=0.0):
    """SCP-106 suggested only: a hunched dark silhouette with two faint pale eyes."""
    img = new(40, 70)
    d = ImageDraw.Draw(img)
    c = rgba(MUCK, alpha)
    d.ellipse([14, 4, 28, 20], fill=c)                    # head, bowed forward
    d.polygon([(12, 18), (30, 16), (32, 44), (10, 46)], fill=c)  # hunched torso
    d.polygon([(10, 44), (32, 42), (30, 68), (24, 68), (21, 50), (18, 68), (12, 68)], fill=c)
    # long thin arm reaching
    ex = 32 + 6 * reach
    d.line([28, 20, ex + 4, 36 - 8 * reach], fill=c, width=3)
    for i in range(3):
        d.line([ex + 4, 36 - 8 * reach, ex + 7, 34 - 8 * reach + i * 3], fill=c, width=1)
    d.line([14, 22, 10, 40], fill=c, width=3)
    # dripping edges
    for x in (12, 17, 23, 29):
        d.line([x, 60, x, 69], fill=c, width=1)
    if eyes > 0:
        e = rgba((230, 230, 200), int(255 * eyes))
        d.point([(19, 11), (24, 11)], fill=e)
    return img


def floodlight(d, x, y, flip=False):
    d.rectangle([x - 6, y - 4, x + 6, y + 4], fill=rgba((60, 62, 74)))
    d.rectangle([x - 5, y - 3, x + 5, y + 3], fill=rgba((255, 252, 230)))


# ============================================================ S1 STORMY EXTERIOR: the Keter block
class E1:
    dur = 6.0

    def __init__(self):
        r = rng(41)
        self.sky = dither_grad(W, H, [(0, (10, 14, 26)), (0.45, (28, 40, 56)), (0.75, (52, 66, 80)), (1, (40, 48, 58))], 12)
        b = new(W, H)
        d = DR(b)
        # rocky plain + cliff line
        pts = [(0, 214)] + [(x, 206 + r.randint(-6, 6)) for x in range(0, W + 12, 12)] + [(W, H), (0, H)]
        d.polygon(pts, fill=rgba((34, 38, 46)))
        for i in range(30):
            x, y = r.uniform(0, W), r.uniform(220, 300)
            d.rectangle([x, y, x + r.randint(2, 6), y + 2], fill=rgba((46, 50, 60)))
        # road
        d.polygon([(80, 214), (100, 214), (130, H), (40, H)], fill=rgba((26, 28, 34)))
        for y in range(222, H, 16):
            k = (y - 214) / (H - 214)
            d.rectangle([89 + 2 * k, y, 91 + 2 * k, y + 5], fill=rgba((200, 180, 70)))
        # windowless concrete monolith
        d.rectangle([42, 92, 138, 214], fill=rgba((96, 98, 104)))
        d.rectangle([42, 92, 58, 214], fill=rgba((74, 76, 84)))
        for y in range(104, 214, 18):
            d.line([58, y, 138, y], fill=rgba((86, 88, 96)))
        for x in range(74, 138, 20):
            d.line([x, 92, x, 214], fill=rgba((86, 88, 96)))
        d.rectangle([40, 86, 140, 92], fill=rgba((70, 72, 80)))
        # heavy gate
        d.rectangle([76, 176, 112, 214], fill=rgba((52, 54, 62)))
        for y in range(180, 214, 6):
            d.line([78, y, 110, y], fill=rgba((66, 68, 78)))
        # keter plate
        d.rectangle([70, 158, 118, 170], fill=rgba((24, 20, 26)))
        b.alpha_composite(text_img("KETER", KETER), (80, 158))
        # floodlight masts
        for mx in (16, 164):
            d.rectangle([mx - 1, 120, mx + 1, 214], fill=rgba((60, 62, 72)))
            for yy in range(130, 214, 10):
                d.line([mx - 3, yy, mx + 3, yy + 6], fill=rgba((60, 62, 72)))
        self.bg = outline(b)

    def frame(self, t):
        img = self.sky.copy()
        d = DR(img)
        # lightning flash
        flash = (1.7 < t < 1.8) or (4.3 < t < 4.38)
        if flash:
            img = letterbox_flash(img, 0.5, (200, 210, 255))
            d = DR(img)
            d.line([140, 0, 132, 30, 146, 52, 136, 80], fill=rgba((255, 255, 255)), width=2)
        # rolling clouds
        for i in range(6):
            cx = (i * 47 + t * (6 + i)) % (W + 80) - 40
            d.ellipse([cx, 20 + i * 9, cx + 70, 44 + i * 9], fill=rgba((20, 26, 38), 160))
        img.alpha_composite(self.bg)
        d = DR(img)
        # floodlight beams onto the monolith (strong lighting)
        for mx, side in ((16, 1), (164, -1)):
            d.polygon([(mx, 118), (90 - side * 50, 100), (90 + side * 40, 214)], fill=rgba((255, 250, 220), 45))
            floodlight(d, mx, 118)
        # rotating red beacon on the roof
        if int(t * 3) % 2:
            glow(img, 90, 82, 9, (255, 50, 50), 0.6)
        d.rectangle([88, 80, 92, 86], fill=rgba((255, 80, 80)))
        # doctor walks in on the road, stops before the gate
        if t < 3.0:
            x = lerp(-36, 76, ease_out(t / 3.0))
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag')
        else:
            x = 76
            spr, _ = doctor(front='down', prop='bag', blink=(3.6 < t < 3.7),
                            mouth='open' if flash else 'neutral')
        paste(img, spr, x, 250 - 64)
        # puddle reflections
        for i in range(5):
            px = 30 + i * 30
            w = 8 + 2 * math.sin(t * 3 + i)
            d.ellipse([px - w, 284 + (i % 2) * 10, px + w, 287 + (i % 2) * 10], fill=rgba((90, 110, 140), 120))
        rain(img, t, 70, 3)
        # title
        if t < 2.8:
            ti = text_img("DR PIXEL", (255, 255, 255), shadow=(22, 18, 36), scale=3)
            yk = ease_out(t / 0.6)
            ty = int(lerp(-40, 30, yk) - ease((t - 2.2) / 0.6) * 120)
            paste(img, ti, (W - ti.width) // 2, ty)
            if t > 0.6:
                st = text_img("ÉPISODE 4", KETER, shadow=(22, 18, 36))
                paste(img, st, (W - st.width) // 2, ty + 44)
        caption(img, "SECTEUR KETER - NUIT", 3.0, t, y=24, accent=KETER)
        img = iris(img, t, 0.6, opening=True)
        if t > self.dur - 0.5:
            img = iris(img, t - (self.dur - 0.5), 0.5, opening=False, cx=94, cy=200)
        return img


# ============================================================ S2 BRIGHT CORRIDOR travelling
class Corridor:
    WORLD = 420

    def __init__(self):
        b = new(self.WORLD, H, rgba((222, 226, 230)))
        d = DR(b)
        # tiled walls
        for x in range(0, self.WORLD, 14):
            d.line([x, 60, x, 230], fill=rgba((204, 208, 214)))
        for y in range(60, 230, 14):
            d.line([0, y, self.WORLD, y], fill=rgba((204, 208, 214)))
        # ceiling
        d.rectangle([0, 0, self.WORLD, 60], fill=rgba((176, 180, 190)))
        d.rectangle([0, 56, self.WORLD, 60], fill=rgba((150, 154, 166)))
        # floor with yellow guide lines
        d.rectangle([0, 230, self.WORLD, H], fill=rgba((96, 102, 112)))
        d.rectangle([0, 230, self.WORLD, 233], fill=rgba((70, 74, 84)))
        d.rectangle([0, 262, self.WORLD, 264], fill=rgba((230, 190, 50)))
        for x in range(0, self.WORLD, 24):
            d.line([x, 234, x - 20, H], fill=rgba((88, 94, 104)))
        # hazard band along the wall
        d.rectangle([0, 212, self.WORLD, 218], fill=rgba((230, 190, 50)))
        for sx in range(0, self.WORLD, 10):
            d.polygon([(sx, 212), (sx + 5, 212), (sx + 1, 218), (sx - 4, 218)], fill=rgba((30, 30, 34)))
        # posters
        for px, txt in ((70, "ROUILLE ?"), (230, "SIGNALEZ-LA"), (350, "LUMIÈRE 24H")):
            tw = len(txt) * 6 + 8
            d.rectangle([px, 110, px + tw, 140], fill=rgba((250, 250, 245)))
            d.rectangle([px, 110, px + tw, 116], fill=rgba(KETER))
            b.alpha_composite(text_img(txt, (40, 40, 50)), (px + 4, 122))
        # vault doors
        for vx in (150, 300):
            d.rectangle([vx, 140, vx + 34, 230], fill=rgba((140, 146, 158)))
            d.rectangle([vx + 3, 143, vx + 31, 230], fill=rgba((164, 170, 182)))
            d.ellipse([vx + 10, 172, vx + 24, 186], fill=rgba((120, 126, 138)))
        self.bg = outline(b)

    def lights(self, img, cam, t, on=1.0):
        d = DR(img)
        for lx in range(20, self.WORLD, 50):
            x = lx - cam
            if -30 < x < W + 30:
                d.rectangle([x - 12, 50, x + 12, 56], fill=rgba((255, 255, 240) if on > 0.5 else (70, 70, 74)))
                if on > 0.5:
                    d.polygon([(x - 12, 56), (x + 12, 56), (x + 26, 230), (x - 26, 230)], fill=rgba((255, 255, 230), 34))

    def cameras(self, img, cam, t):
        d = DR(img)
        for i, cx in enumerate((110, 260, 390)):
            x = cx - cam
            a = math.sin(t * 1.4 + i) * 0.5
            d.rectangle([x - 1, 60, x + 1, 66], fill=rgba((60, 62, 70)))
            d.polygon([(x - 6, 66), (x + 6, 66 + a * 4), (x + 6, 72 + a * 4), (x - 6, 72)], fill=rgba((60, 62, 70)))
            if int(t * 2 + i) % 2:
                d.point((x + 4, 68 + a * 3), fill=rgba((255, 50, 50)))


class E2:
    dur = 6.0

    def __init__(self):
        self.c = Corridor()

    def frame(self, t):
        k = clamp(t / 5.2)
        dx = lerp(10, 330, k)
        cam = clamp(dx - 70, 0, Corridor.WORLD - W)
        img = self.c.bg.crop((int(cam), 0, int(cam) + W, H))
        self.c.lights(img, cam, t)
        self.c.cameras(img, cam, t)
        spr, _ = doctor(phase=(t * 2.0) % 1, prop='bag', blink=(2.4 < t < 2.5))
        paste(img, spr, dx - cam, 250 - 64)
        # dust motes in the light
        d = DR(img)
        r = rng(8)
        for i in range(18):
            x = (r.uniform(0, W) + t * 4) % W
            y = r.uniform(70, 220) + math.sin(t + i) * 4
            d.point((x, y), fill=rgba((255, 255, 255), 160))
        caption(img, "SURVEILLANCE 24H/24", 0.5, t, y=24, accent=(230, 190, 50))
        img = iris(img, t, 0.4, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False, cx=dx - cam + 18, cy=220)
        return img


# ============================================================ S3 THE SUSPENDED CONTAINER (wide, then close x2)
class E3:
    dur = 6.8

    def __init__(self):
        b = new(W, H, rgba((20, 24, 32)))
        d = DR(b)
        # spherical cell
        d.ellipse([20, 70, 160, 210], fill=rgba((34, 40, 52)))
        d.ellipse([26, 76, 154, 204], fill=rgba((44, 52, 66)))
        for a in range(0, 360, 30):
            x = 90 + math.cos(math.radians(a)) * 64
            y = 140 + math.sin(math.radians(a)) * 64
            d.line([90, 140, x, y], fill=rgba((52, 60, 76)))
        d.ellipse([40, 90, 140, 190], outline=rgba((60, 70, 88)))
        # catwalk
        d.rectangle([0, 236, W, 242], fill=rgba((80, 86, 98)))
        for x in range(0, W, 10):
            d.line([x, 222, x, 236], fill=rgba((80, 86, 98)))
        d.line([0, 222, W, 222], fill=rgba((96, 102, 116)), width=2)
        d.rectangle([0, 242, W, H], fill=rgba((14, 16, 22)))
        # magnets: top, bottom, left, right
        for (x0, y0, x1, y1) in ((80, 88, 100, 100), (80, 180, 100, 192), (38, 130, 50, 150), (130, 130, 142, 150)):
            d.rectangle([x0, y0, x1, y1], fill=rgba((180, 60, 50)))
            d.rectangle([x0 + 2, y0 + 2, x1 - 2, y1 - 2], fill=rgba((210, 90, 70)))
        self.bg = outline(b)

    def box(self, img, t):
        d = DR(img)
        bob = math.sin(t * 1.6) * 1.5
        x0, y0 = 70, 120 + bob
        d.rectangle([x0, y0, x0 + 40, y0 + 40], fill=rgba(LEAD))
        d.rectangle([x0 + 3, y0 + 3, x0 + 37, y0 + 37], fill=rgba(STEEL))
        for k in (12, 24):
            d.line([x0 + 3, y0 + 3 + k, x0 + 37, y0 + 3 + k], fill=rgba(LEAD))
        for (bx, by) in ((x0 + 5, y0 + 5), (x0 + 35, y0 + 5), (x0 + 5, y0 + 35), (x0 + 35, y0 + 35)):
            d.point((bx, by), fill=rgba((200, 206, 216)))
        d.rectangle([x0 + 14, y0 + 16, x0 + 26, y0 + 24], fill=rgba((230, 200, 60)))
        d.polygon([(x0 + 20, y0 + 17), (x0 + 25, y0 + 23), (x0 + 15, y0 + 23)], fill=rgba((30, 30, 30)))
        # electric arcs between magnets and box
        r = rng(int(t * 14))
        for (ax, ay, bx, by) in ((90, 100, 90, y0), (90, 180, 90, y0 + 40), (50, 140, x0, 140), (130, 140, x0 + 40, 140)):
            pts = [(ax, ay)]
            for i in range(1, 4):
                u = i / 4
                pts.append((lerp(ax, bx, u) + r.uniform(-3, 3), lerp(ay, by, u) + r.uniform(-3, 3)))
            pts.append((bx, by))
            d.line(pts, fill=rgba(ARC), width=1)
        glow(img, 90, 140, 34, ARC, 0.18)

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        self.box(img, t)
        # strong rotating floodlights from the corners
        for i, (fx, fy) in enumerate(((4, 40), (176, 40))):
            a = math.radians(70 + 40 * math.sin(t * 0.7 + i * 2)) if i == 0 else math.radians(110 - 40 * math.sin(t * 0.7))
            L = 260
            d.polygon([(fx, fy), (fx + math.cos(a - 0.12) * L, fy + math.sin(a - 0.12) * L),
                       (fx + math.cos(a + 0.12) * L, fy + math.sin(a + 0.12) * L)], fill=rgba((255, 250, 220), 30))
            floodlight(d, fx, fy)
        # doctor with clipboard on the catwalk
        spr, _ = doctor(front='clip', prop='clip', blink=(1.2 < t < 1.3 or 4.5 < t < 4.6),
                        mouth='neutral' if t < 2.5 else 'open' if t < 2.9 else 'neutral')
        paste(img, spr, 14, 236 - 64)
        if t < 3.4:
            caption(img, "SCP-106 - CLASSE : KETER", 0.6, t, y=24, accent=KETER)
            out = img
        else:
            out = img.crop((45, 80, 135, 240)).resize((W, H), Image.NEAREST)
            caption(out, "ACIER DOUBLÉ DE PLOMB", 3.5, t, y=24, accent=ARC)
            caption(out, "SUSPENDU PAR AIMANTS", 4.6, t, y=280, accent=(210, 90, 70))
        if 3.4 <= t < 3.5:
            out = letterbox_flash(out, 0.6)
        out = iris(out, t, 0.4, opening=True)
        if t > self.dur - 0.4:
            out = iris(out, t - (self.dur - 0.4), 0.4, opening=False)
        return out


# ============================================================ S4 PORTRAIT: the black stain
class E4:
    dur = 6.4

    def __init__(self):
        b = new(W, H, rgba((200, 204, 210)))
        d = DR(b)
        for x in range(0, W, 14):
            d.line([x, 0, x, 218], fill=rgba((186, 190, 198)))
        for y in range(0, 218, 14):
            d.line([0, y, W, y], fill=rgba((186, 190, 198)))
        self.bg = b

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        # stain creeping on the wall behind
        sk = ease((t - 0.8) / 4.0)
        stain(img, 150, 70, 0.35 + 0.9 * sk, seed=12)
        # light flicker
        if 3.0 < t < 3.1 or 3.3 < t < 3.36:
            img = letterbox_flash(img, 0.6, (10, 8, 18))
            d = DR(img)
        k = ease_out(t / 0.35)
        brow, bubble, mouth = 'neutral', None, 'neutral'
        if 1.4 < t < 3.0:
            brow, bubble = 'raise', '?'
        elif t >= 3.0:
            brow, bubble, mouth = 'frown', '!', 'open'
        glint = clamp((t - 0.4) / 0.45) if 0.4 < t < 0.85 else -1
        pt = portrait(brow=brow, blink=(0.25 < t < 0.33 or 2.2 < t < 2.28), mouth=mouth, glint=glint, bubble=bubble)
        shake = (int(t * 30) % 2) * 2 - 1 if 3.0 < t < 3.3 else 0
        paste(img, pt, lerp(-130, 12, k) + shake, 106)
        # bottom panel
        d = DR(img)
        d.rectangle([0, 218, W, H], fill=rgba((22, 18, 36)))
        d.rectangle([0, 218, W, 220], fill=rgba(RUST))
        img.alpha_composite(text_img("DR PIXEL", (255, 200, 90)), (10, 228))
        if t < 3.0:
            caption(img, "HMM... DE LA ROUILLE ?", 0.5, t, y=252, accent=RUST, box=(40, 34, 64))
        else:
            caption(img, "UNE BOUE NOIRE !", 3.0, t, y=252, accent=KETER, box=(40, 34, 64))
        caption(img, "TOUT CE QU'IL TOUCHE POURRIT", 3.8, t, y=280, accent=RUST, box=(40, 34, 64))
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False, cx=150, cy=70)
        return img


# ============================================================ S5 BLACKOUT: it comes through the wall
class E5:
    dur = 6.6
    CAM = 120

    def __init__(self):
        self.c = Corridor()

    def frame(self, t):
        cam = self.CAM
        img = self.c.bg.crop((cam, 0, cam + W, H))
        # lights: flicker 0.6-1.6, off after 1.6
        on = 1.0 if t < 0.6 else (1.0 if (t < 1.6 and int(t * 12) % 3) else 0.0)
        self.c.lights(img, cam, t, on)
        if on < 0.5:
            dark = new(W, H, rgba((6, 6, 14), 205))
            img.alpha_composite(dark)
        # red emergency light sweeping
        if t > 1.6:
            d = DR(img)
            a = t * 4
            gx = 90 + math.cos(a) * 60
            glow(img, gx, 120, 70, (255, 30, 30), 0.22)
            d.rectangle([86, 56, 94, 62], fill=rgba((255, 70, 70)))
        # stain spreading on the right wall, then silhouette emerges from it
        sk = ease((t - 1.0) / 1.6)
        stain(img, 140, 160, sk * 1.4, seed=21)
        if t > 2.6:
            e = ease((t - 2.6) / 1.4)
            sm = shadow_man(alpha=int(255 * e), eyes=e if int(t * 5) % 7 else 0.0, reach=ease((t - 3.6) / 0.8))
            sm = sm.transpose(FLIP)
            paste(img, sm, lerp(128, 108, e), 236 - 68)
        # floor puddle
        d = DR(img)
        pw = 10 + 26 * sk
        d.ellipse([140 - pw, 226, 140 + pw, 236], fill=rgba(MUCK))
        # doctor: freezes, then runs away to the left
        if t < 3.6:
            spr, _ = doctor(front='point' if t > 2.6 else 'down', prop='bag' if t < 2.6 else None,
                            mouth='open' if t > 2.6 else 'neutral', blink=(1.7 < t < 1.8))
            x = 40
            paste(img, spr, x, 250 - 64)
            if t > 2.6:
                d.rectangle([x + 16, 174, x + 18, 181], fill=rgba(P['red']))
                d.rectangle([x + 16, 183, x + 18, 184], fill=rgba(P['red']))
        else:
            x = lerp(40, -50, ease((t - 3.6) / 1.0))
            spr, _ = doctor(phase=(t * 3.5) % 1, run=True, mouth='open')
            paste(img, spr.transpose(FLIP), x, 250 - 64)
        caption(img, "COUPURE DE COURANT", 1.6, t, y=24, accent=KETER)
        caption(img, "IL TRAVERSE LES MURS !", 3.0, t, y=280, accent=RUST)
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.12:
            img = letterbox_flash(img, 0.9, (0, 0, 0))
        return img


# ============================================================ S6 POCKET DIMENSION chase (travelling)
class E6:
    dur = 6.6
    WORLD = 520

    def __init__(self):
        r = rng(66)
        b = new(self.WORLD, H, rgba((30, 44, 38)))
        d = DR(b)
        # warped grid of corridors
        for x in range(0, self.WORLD, 26):
            off = math.sin(x * 0.05) * 14
            d.line([x, 0, x + off, H], fill=rgba((44, 62, 54)))
        for y in range(10, 240, 22):
            pts = [(x, y + math.sin(x * 0.04 + y) * 6) for x in range(0, self.WORLD + 10, 10)]
            d.line(pts, fill=rgba((44, 62, 54)))
        # floating doors at odd angles, upside-down stairs
        for i in range(9):
            dx, dy = 30 + i * 56 + r.randint(-8, 8), r.randint(60, 170)
            door = new(18, 30)
            dd = ImageDraw.Draw(door)
            dd.rectangle([0, 0, 17, 29], fill=rgba((70, 56, 46)))
            dd.rectangle([2, 2, 15, 29], fill=rgba((24, 20, 22)))
            door = outline(door.rotate(r.choice([-25, 15, 180, 90, 0, -60]), expand=True))
            b.alpha_composite(door, (dx, dy))
        for i in range(3):
            sx, sy = 80 + i * 170, 30
            for s in range(6):
                d.rectangle([sx + s * 6, sy + s * 5, sx + s * 6 + 8, sy + s * 5 + 3], fill=rgba((58, 72, 64)))
        # warped floor
        pts = [(0, 236)] + [(x, 236 + math.sin(x * 0.03) * 6) for x in range(0, self.WORLD + 10, 10)] + [(self.WORLD, H), (0, H)]
        d.polygon(pts, fill=rgba((20, 28, 24)))
        for i in range(14):
            stain(b, r.uniform(0, self.WORLD), r.uniform(250, 300), 0.5, seed=i, cracks=False)
        self.bg = outline(b)

    def frame(self, t):
        k = clamp(t / (self.dur - 1.2))
        dx = lerp(10, 440, ease(k) * 0.3 + k * 0.7)
        cam = clamp(dx - 50, 0, self.WORLD - W)
        img = self.bg.crop((int(cam), 0, int(cam) + W, H))
        d = DR(img)
        # breathing tint
        pul = 0.5 + 0.5 * math.sin(t * 3)
        img.alpha_composite(new(W, H, rgba((40, 90, 60), int(25 + 30 * pul))))
        # exit door: bright, at the end of the world
        ex = 480 - cam
        if ex < W + 20:
            glow(img, ex + 10, 210, 30 + 4 * pul, (255, 255, 230), 0.4)
            d.rectangle([ex, 186, ex + 20, 236], fill=rgba((255, 255, 236)))
        # creeping darkness from the left with two faint eyes
        fog = new(W, H)
        fd = ImageDraw.Draw(fog)
        edge = 30 + 14 * math.sin(t * 2)
        for y in range(0, H, 8):
            fd.rectangle([0, y, edge + 10 * math.sin(y * 0.2 + t * 4), y + 8], fill=rgba(MUCK, 230))
        img.alpha_composite(fog)
        if int(t * 4) % 5:
            d.point([(edge - 10, 190), (edge - 5, 190)], fill=rgba((230, 230, 200)))
        # doctor running
        if dx < 470:
            spr, _ = doctor(phase=(t * 3.5) % 1, run=True, mouth='open')
            paste(img, spr, dx - cam, 236 - 64 + math.sin(dx * 0.03) * 3)
        # floating particles
        r = rng(3)
        for i in range(20):
            x = (r.uniform(0, W) - t * 10 * (1 + i % 3)) % W
            y = (r.uniform(0, H) - t * 6) % H
            d.point((x, y), fill=rgba((140, 220, 170), 140))
        caption(img, "SA DIMENSION DE POCHE", 0.5, t, y=24, accent=(90, 200, 140))
        caption(img, "VITE, LA SORTIE !", self.dur * 0.5, t, y=280, accent=(255, 255, 230))
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 1.0:
            img = letterbox_flash(img, ease((t - (self.dur - 1.0)) / 0.5))
        return img


# ============================================================ S7 CONTROL ROOM: lights on, to be continued
class E7:
    dur = 7.6

    def __init__(self):
        b = new(W, H, rgba((48, 52, 66)))
        d = DR(b)
        for x in range(0, W, 20):
            d.line([x, 0, x, 236], fill=rgba((54, 58, 74)))
        d.rectangle([0, 236, W, H], fill=rgba((34, 36, 46)))
        d.line([0, 236, W, 236], fill=rgba((80, 86, 104)))
        # console desk
        d.rectangle([70, 200, 176, 236], fill=rgba((70, 74, 90)))
        d.rectangle([70, 200, 176, 204], fill=rgba((96, 102, 120)))
        # monitor wall frames
        for (mx, my) in ((76, 70), (128, 70), (76, 124), (128, 124)):
            d.rectangle([mx, my, mx + 46, my + 46], fill=rgba((20, 22, 28)))
        self.bg = outline(b)
        self.lamps = [(90, 210), (110, 212), (150, 210), (162, 214)]

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        # ceiling lights at full power
        for lx in (30, 90, 150):
            d.rectangle([lx - 14, 20, lx + 14, 26], fill=rgba((255, 255, 240)))
            d.polygon([(lx - 14, 26), (lx + 14, 26), (lx + 30, 236), (lx - 30, 236)], fill=rgba((255, 255, 230), 22))
        # monitors: suspended box, magnets, scanlines
        for i, (mx, my) in enumerate(((76, 70), (128, 70), (76, 124), (128, 124))):
            d.rectangle([mx + 2, my + 2, mx + 44, my + 44], fill=rgba((16, 40, 26)))
            bob = math.sin(t * 1.6 + i) * 1
            if i in (0, 3):
                d.rectangle([mx + 16, my + 16 + bob, mx + 30, my + 30 + bob], fill=rgba((80, 200, 120)))
                d.rectangle([mx + 20, my + 6, mx + 26, my + 10], fill=rgba((60, 160, 90)))
                d.rectangle([mx + 20, my + 36, mx + 26, my + 40], fill=rgba((60, 160, 90)))
            elif i == 1:
                img.alpha_composite(text_img("106", (80, 200, 120)), (mx + 12, my + 10))
                img.alpha_composite(text_img("OK", (80, 200, 120)), (mx + 16, my + 24))
            else:
                for k in range(5):
                    hgt = 6 + 10 * abs(math.sin(t * 2 + k))
                    d.rectangle([mx + 6 + k * 7, my + 40 - hgt, mx + 10 + k * 7, my + 40], fill=rgba((80, 200, 120)))
            sy = my + 2 + int((t * 30 + i * 11) % 42)
            d.line([mx + 2, sy, mx + 44, sy], fill=rgba((140, 255, 180), 90))
        for i, (lx, ly) in enumerate(self.lamps):
            if int(t * 3 + i) % 2:
                d.point((lx, ly), fill=rgba((255, 200, 60) if i % 2 else (90, 255, 120)))
        # doctor: coffee, sigh of relief, then waves
        if t < 3.8:
            spr, _ = doctor(front='coffee', prop='coffee', mouth='neutral' if t < 2.0 else 'smile', blink=(1.0 < t < 1.1))
        else:
            spr, _ = doctor(front='wave' if int(t * 3) % 2 else 'thumb', mouth='smile', blink=(5.6 < t < 5.7))
        paste(img, spr, 22, 236 - 64)
        # sweat drop
        if t < 2.0:
            sy = 182 + (t * 10) % 8
            d.rectangle([52, sy, 53, sy + 2], fill=rgba((150, 200, 255)))
        caption(img, "SCP-106 : RECONFINÉ", 0.5, t, y=24, accent=(90, 255, 120))
        if t > 4.6:
            ts = text_img("À SUIVRE...", (255, 255, 255), shadow=(22, 18, 36), scale=2)
            if int((t - 4.6) * 3) % 2 == 0 or t > 5.4:
                paste(img, ts, (W - ts.width) // 2, 44)
        c1 = text_img("SCP-106 : DR GEARS", (200, 204, 220))
        c2 = text_img("SCP WIKI - CC BY-SA 3.0", (200, 204, 220))
        paste(img, c1, (W - c1.width) // 2, 286)
        paste(img, c2, (W - c2.width) // 2, 298)
        img = iris(img, t, 0.4, opening=True)
        if t > self.dur - 0.7:
            img = iris(img, t - (self.dur - 0.7), 0.7, opening=False, cx=40, cy=190)
        return img


SCENES = [E1, E2, E3, E4, E5, E6, E7]


META = {
    "title": "Dr Pixel - Épisode 4 : Le vieil homme (SCP-106)",
    "file": "DrPixel-EP004-SCP-106.mp4",
    "voice": "Charon",
    "tiktok_title": "Dr Pixel face à SCP-106",
    "caption": ("Le docteur Pixel visite SCP-106, le vieil homme qui traverse les murs... "
                "et tout ce qu'il touche se met à pourrir 🖤 Tu aurais osé entrer dans sa cellule ? "
                "#scp #scpfoundation #scp106 #pixelart #animation "
                "· SCP-106 par Dr Gears, scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "Ce soir, sous l'orage, le docteur Pixel arrive devant un bloc de béton sans fenêtres. Ici, la Fondation garde un patient classé Keter."},
    {"text": "Dans les couloirs, la lumière ne s'éteint jamais, les caméras filment jour et nuit, et la moindre trace de rouille doit être signalée."},
    {"text": "Son patient, c'est SCP-106. On l'enferme dans un conteneur d'acier doublé de plomb, suspendu dans le vide par des électroaimants.",
     "say": "Son patient, c'est S.C.P. un zéro six. On l'enferme dans un conteneur d'acier doublé de plomb, suspendu dans le vide par des électroaimants."},
    {"text": "On le surnomme le vieil homme, car il ressemble à un vieillard en décomposition. Tout ce qu'il touche rouille, craque et se couvre d'une boue noire."},
    {"text": "Et soudain, coupure de courant. Une tache noire grandit sur le mur, car SCP-106 traverse la matière solide comme si de rien n'était.",
     "say": "Et soudain, coupure de courant. Une tache noire grandit sur le mur, car S.C.P. un zéro six traverse la matière solide comme si de rien n'était."},
    {"text": "Derrière le mur, il y a sa dimension de poche, un labyrinthe où il contrôle le temps et l'espace. Le docteur court vers la lumière."},
    {"text": "Ouf, le vieil homme est de retour dans sa cellule. Mais cette nuit, le docteur dormira lumière allumée. Abonne-toi pour la prochaine consultation du docteur Pixel."},
]
