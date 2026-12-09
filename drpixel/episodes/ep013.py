"""Dr Pixel - Episode 13: 'Le cube noir' (SCP-076, Zone de confinement 25b).
SCP-076 by Kain Pathos Crow, rewritten by DrClef, SCP Wiki, CC BY-SA 3.0."""
import math, random
from PIL import Image, ImageDraw
from lib import *
from chars import doctor, portrait, limb

KETER = (226, 50, 60)
STONE = (34, 32, 40)
STONE_L = (58, 56, 70)
STONE_S = (84, 82, 98)
CARVE = (20, 18, 26)
FROST = (190, 225, 255)
FROST_D = (120, 170, 220)
SEA = (22, 60, 80)
SEA_L = (60, 120, 140)
CONCRETE = (92, 96, 104)
CONCRETE_D = (66, 70, 80)
VOLT = (150, 220, 255)


# ============================================================ helpers
def glyphs(d, x0, y0, x1, y1, seed, col=CARVE, col2=None):
    """Deep carvings of no known civilisation: little angular symbols on a grid."""
    r = rng(seed)
    for gy in range(int(y0) + 3, int(y1) - 5, 9):
        for gx in range(int(x0) + 3, int(x1) - 5, 8):
            if r.random() < 0.18:
                continue
            k = r.randrange(6)
            if k == 0:
                d.line([gx, gy, gx + 4, gy, gx + 4, gy + 5], fill=rgba(col))
            elif k == 1:
                d.line([gx + 2, gy, gx + 2, gy + 5], fill=rgba(col)); d.line([gx, gy + 2, gx + 4, gy + 2], fill=rgba(col))
            elif k == 2:
                d.rectangle([gx, gy, gx + 4, gy + 4], outline=rgba(col)); d.point((gx + 2, gy + 2), fill=rgba(col))
            elif k == 3:
                d.line([gx, gy + 5, gx + 2, gy, gx + 4, gy + 5], fill=rgba(col))
            elif k == 4:
                d.line([gx, gy, gx + 4, gy + 5], fill=rgba(col)); d.line([gx + 4, gy, gx + 2, gy + 2], fill=rgba(col))
            else:
                d.arc([gx, gy, gx + 4, gy + 5], 0, 270, fill=rgba(col))
            if col2 is not None:
                d.point((gx + 1, gy + 1), fill=rgba(col2))


def black_cube(w, h, seed=76, door=0.0):
    """SCP-076-1: black speckled stone cube, carvings, a door with one big lock and 20 small locks.
    door: 0 closed .. 1 ajar (a dark gap shows on the right of the door)."""
    img = new(w + 2, h + 2)
    d = ImageDraw.Draw(img)
    top = int(h * 0.16)
    # top face (perspective)
    d.polygon([(1, top), (12, 1), (w - 10, 1), (w, top)], fill=rgba(STONE_L))
    d.rectangle([1, top, w, h], fill=rgba(STONE))
    r = rng(seed)
    for _ in range(w * h // 25):  # speckles
        x, y = r.randrange(2, w), r.randrange(top + 1, h)
        d.point((x, y), fill=rgba(STONE_S if r.random() < 0.5 else (46, 44, 54)))
    for _ in range(40):
        x, y = r.randrange(14, w - 10), r.randrange(2, top)
        d.point((x, y), fill=rgba(STONE_S))
    glyphs(d, 3, top + 2, w - 2, h - 2, seed + 1)
    glyphs(d, 14, 2, w - 12, top, seed + 2)
    # door panel
    dx0, dx1 = int(w * 0.3), int(w * 0.7)
    dy0 = int(top + (h - top) * 0.22)
    d.rectangle([dx0 - 2, dy0 - 2, dx1 + 2, h], fill=rgba((24, 22, 30)))
    d.rectangle([dx0, dy0, dx1, h], fill=rgba((40, 38, 48)))
    glyphs(d, dx0, dy0, dx1, h, seed + 3, col=(28, 26, 34))
    cx, cy = (dx0 + dx1) // 2, (dy0 + h) // 2
    # 20 small locks in a ring + big central lock
    for i in range(20):
        a = i / 20 * 2 * math.pi
        lx, ly = cx + math.cos(a) * 11, cy + math.sin(a) * 11
        d.rectangle([lx - 1, ly - 1, lx + 1, ly + 1], fill=rgba((96, 90, 80)))
    d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=rgba((110, 100, 84)))
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=rgba((70, 62, 54)))
    d.rectangle([cx - 1, cy - 3, cx + 1, cy + 2], fill=rgba((16, 14, 20)))
    if door > 0:
        gap = int(1 + door * (dx1 - dx0) * 0.35)
        d.rectangle([dx1 - gap, dy0, dx1, h], fill=rgba((8, 10, 20)))
        d.line([dx1 - gap, dy0, dx1 - gap, h], fill=rgba(FROST_D))
    return outline(img)


def sarcophagus(lid=0.0, frost=True):
    """Stone sarcophagus sealed by chains. lid: 0 closed .. 1 slid open a little."""
    img = new(30, 64)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([3, 4, 26, 62], radius=6, fill=rgba((70, 72, 86)))
    d.rounded_rectangle([5, 6, 24, 60], radius=5, fill=rgba((92, 96, 112)))
    glyphs(d, 6, 10, 24, 58, 707, col=(62, 64, 78))
    off = int(lid * 6)
    if off:
        d.rectangle([5, 6, 24, 6 + off], fill=rgba((6, 6, 12)))
    for cy in (16, 32, 48):  # chains
        for x in range(2, 28, 3):
            d.ellipse([x, cy - 1, x + 3, cy + 2], outline=rgba((150, 144, 126)))
    if frost:
        for x in range(5, 25, 4):
            d.point((x, 6), fill=rgba(FROST))
    return outline(img)


def guard2(blink=False, aim=False):
    """Death-corridor guard: grey armour, gas-mask helmet, rifle."""
    img = new(30, 62)
    d = ImageDraw.Draw(img)
    cx, by = 14, 4
    A, A2, M = (70, 74, 70), (96, 102, 96), (40, 42, 44)
    for hipx in (cx - 2, cx + 2):
        d.rectangle([hipx - 2, by + 36, hipx + 2, by + 52], fill=rgba(A))
        d.rectangle([hipx - 2, by + 52, hipx + 3, by + 55], fill=rgba((24, 24, 28)))
    d.rounded_rectangle([cx - 8, by + 16, cx + 8, by + 38], radius=3, fill=rgba(A2))
    d.rectangle([cx - 6, by + 21, cx + 6, by + 33], fill=rgba(A))
    d.rectangle([cx - 4, by + 24, cx + 4, by + 26], fill=rgba((200, 180, 60)))
    # rifle
    d.rectangle([cx - 2, by + 24 if aim else by + 28, cx + 14, by + 26 if aim else by + 30], fill=rgba(M))
    limb(d, cx + 6, by + 19, 40 if aim else 70, 7, -40, 6, 4, A2)
    # helmet + mask
    d.rectangle([cx - 1, by + 13, cx + 3, by + 16], fill=rgba(M))
    d.rounded_rectangle([cx - 7, by, cx + 7, by + 14], radius=5, fill=rgba(A))
    d.ellipse([cx + 1, by + 5, cx + 5, by + 9], fill=rgba((200, 60, 60) if not blink else (120, 40, 40)))
    d.rectangle([cx + 3, by + 10, cx + 7, by + 13], fill=rgba(M))
    return outline(img)


def frost_breath(img, x, y, t, period=1.2):
    """Little puffs of icy breath."""
    d = DR(img)
    u = (t % period) / period
    if u < 0.7:
        k = u / 0.7
        rr = 1 + k * 4
        d.ellipse([x + k * 8 - rr, y - k * 5 - rr, x + k * 8 + rr, y - k * 5 + rr], fill=rgba((230, 245, 255), int(170 * (1 - k))))


def snow_particles(img, t, seed, n=30, col=FROST, y0=0, y1=H, speed=8, drift=3):
    d = DR(img)
    r = rng(seed)
    for i in range(n):
        x0, yy0, p = r.uniform(0, W), r.uniform(y0, y1), r.random()
        y = (yy0 + t * speed * (0.6 + p)) % (y1 - y0) + y0
        x = x0 + math.sin(t * 1.3 + p * 9) * drift
        d.point((x, y), fill=rgba(col, 120 + int(120 * p)))


# ============================================================ S1 STORMY COAST + HATCH
class E1:
    dur = 6.4
    GROUND = 196
    HX = 112

    def __init__(self):
        r = rng(13)
        sky = dither_grad(W, H, [(0, (10, 14, 28)), (0.35, (28, 36, 60)), (0.6, (46, 58, 84)), (1, (30, 40, 60))], 12)
        d = DR(sky)
        # heavy clouds
        for i in range(14):
            cx, cy, rw = r.uniform(-20, W + 20), r.uniform(10, 90), r.uniform(18, 40)
            d.ellipse([cx - rw, cy - 8, cx + rw, cy + 10], fill=rgba((36, 42, 64)))
            d.ellipse([cx - rw * 0.7, cy - 12, cx + rw * 0.5, cy + 2], fill=rgba((48, 56, 80)))
        self.sky = sky
        b = new(W, H)
        bd = ImageDraw.Draw(b)
        # cliff
        pts = [(0, self.GROUND), (150, self.GROUND), (156, 206), (164, 214), (170, 236), (176, 262), (180, 280),
               (180, H), (0, H)]
        bd.polygon(pts, fill=rgba((52, 50, 58)))
        for _ in range(60):
            x, y = r.randrange(0, 170), r.randrange(self.GROUND + 4, H)
            bd.line([x, y, x + r.randint(3, 8), y + r.randint(-1, 1)], fill=rgba((40, 38, 46)))
        bd.rectangle([0, self.GROUND, 152, self.GROUND + 2], fill=rgba((80, 92, 70)))  # grass edge
        # concrete pad with hatch
        bd.rectangle([self.HX - 24, self.GROUND - 3, self.HX + 24, self.GROUND + 3], fill=rgba(CONCRETE))
        bd.rectangle([self.HX - 24, self.GROUND + 1, self.HX + 24, self.GROUND + 3], fill=rgba(CONCRETE_D))
        # warning post with sign
        bd.rectangle([28, self.GROUND - 34, 30, self.GROUND], fill=rgba((70, 70, 78)))
        bd.rectangle([4, self.GROUND - 46, 56, self.GROUND - 34], fill=rgba((236, 196, 50)))
        b.alpha_composite(text_img("ZONE 25B", (30, 28, 30)), (7, self.GROUND - 46))
        # antenna mast
        bd.line([150, self.GROUND, 150, self.GROUND - 70], fill=rgba((80, 82, 94)))
        for k in range(0, 70, 10):
            bd.line([146, self.GROUND - k, 154, self.GROUND - k - 10], fill=rgba((70, 72, 84)))
        self.cliff = outline(b)

    def sea(self, img, t):
        d = DR(img)
        d.rectangle([0, 222, W, H], fill=rgba(SEA))
        for row in range(10):
            y = 226 + row * 10
            ph = t * (1.2 + row * 0.1) + row
            for x in range(-10, W + 10, 14):
                xx = x + math.sin(ph + x * 0.05) * 4
                d.line([xx, y, xx + 6, y - 2, xx + 10, y], fill=rgba(SEA_L))
        # crashing foam against the cliff
        k = (math.sin(t * 1.6) + 1) / 2
        for i in range(8):
            fx = 160 + i * 3 - k * 10
            fy = 250 - k * 30 * (1 - i / 10) + (i % 3) * 3
            d.ellipse([fx - 3, fy - 3, fx + 3, fy + 3], fill=rgba((230, 240, 245), int(200 * k)))

    def hatch(self, img, k):
        d = DR(img)
        x, y = self.HX, self.GROUND - 2
        d.ellipse([x - 14, y - 4, x + 14, y + 4], fill=rgba((20, 22, 26)))
        if k > 0:
            glow(img, x, y - 2, 12 * k, (255, 220, 150), 0.35)
            d.ellipse([x - 12, y - 3, x + 12, y + 3], fill=rgba((255, 220, 150)))
        # lid hinged on the left: rises up
        ang = k * math.pi / 2
        lw = 28 * math.cos(ang)
        lh = 6 + 22 * math.sin(ang)
        d.ellipse([x - 14, y - lh + 3, x - 14 + max(3, lw), y + 4], fill=rgba((100, 104, 112)))
        d.ellipse([x - 14, y - lh + 3, x - 14 + max(3, lw), y + 4], outline=rgba(OUT[:3]))
        wx = x - 14 + max(3, lw) / 2
        wy = y - lh / 2 + 3
        d.ellipse([wx - 4, wy - 3, wx + 4, wy + 3], outline=rgba((190, 60, 50)))

    def frame(self, t):
        img = self.sky.copy()
        d = DR(img)
        # lightning flash
        lf = (5.0 < t < 5.12) or (1.9 < t < 1.98) or (self.dur - 2.6 < t < self.dur - 2.48)
        if lf:
            img.alpha_composite(new(W, H, rgba((200, 210, 255), 110)))
            d.line([40, 0, 52, 30, 44, 34, 60, 80], fill=rgba((255, 255, 255)), width=2)
        self.sea(img, t)
        img.alpha_composite(self.cliff)
        # blinking mast light
        if int(t * 2) % 2:
            glow(img, 150, self.GROUND - 72, 6, KETER, 0.6)
            d.point((150, self.GROUND - 72), fill=rgba((255, 120, 120)))
        k = ease((t - 2.8) / 0.8)
        self.hatch(img, k)
        # doctor: walks in, stops, hatch opens, he climbs down
        if t < 2.6:
            x = lerp(-34, 80, ease_out(t / 2.6))
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag')
            sink = 0
        elif t < 3.8:
            x = 80
            spr, _ = doctor(front='point' if 2.9 < t < 3.5 else 'down', prop=None if 2.9 < t < 3.5 else 'bag',
                            blink=(3.6 < t < 3.7))
            sink = 0
        else:
            x = lerp(80, self.HX - 17, ease((t - 3.8) / 0.4))
            spr, _ = doctor(front='down', prop='bag', mouth='neutral')
            sink = ease((t - 4.3) / 1.0) * 70
        if sink < 68:
            lay = new(W, H)
            paste(lay, spr, x, self.GROUND - 64 + sink)
            if sink > 0:
                ld = ImageDraw.Draw(lay)
                ld.rectangle([0, self.GROUND - 1, W, H], fill=(0, 0, 0, 0))
            img.alpha_composite(lay)
        # rain
        r = rng(int(t * 24))
        for i in range(70):
            rx, ry = r.uniform(0, W + 30), r.uniform(0, H)
            d.line([rx, ry, rx - 3, ry + 8], fill=rgba((160, 180, 220), 110))
        # title
        if t < 2.8:
            ti = text_img("DR PIXEL", (255, 255, 255), shadow=(22, 18, 36), scale=3)
            yk = ease_out(t / 0.6)
            ty = int(lerp(-40, 52, yk) - ease((t - 2.2) / 0.6) * 120)
            paste(img, ti, (W - ti.width) // 2, ty)
            if t > 0.6:
                st = text_img("ÉPISODE 13", FROST, shadow=(22, 18, 36))
                paste(img, st, (W - st.width) // 2, ty + 44)
        caption(img, "ZONE 25B - SOUS LA MER", 3.0, t, y=24, accent=SEA_L)
        img = iris(img, t, 0.6, opening=True)
        if t > self.dur - 0.5:
            img = iris(img, t - (self.dur - 0.5), 0.5, opening=False, cx=self.HX, cy=self.GROUND)
        return img


# ============================================================ S2 FLOODED SHAFT DESCENT (travelling)
class E2:
    dur = 6.4
    BAND = 150

    def scroll(self, t):
        # analytic: accel 0..0.8 s, cruise, decel at the end of the scene
        v = 70.0
        a, b = 0.8, max(1.6, self.dur - 1.0)
        s = 0.0
        n = 60
        for i in range(n):
            tt = t * (i + 0.5) / n
            s += v * ease(tt / a) * (1 - ease((tt - b) / 0.8)) * t / n
        return s

    def frame(self, t):
        img = new(W, H, rgba((14, 40, 56)))
        d = DR(img)
        s = self.scroll(t)
        total = self.scroll(self.dur)
        depth = int(min(200, s / max(1.0, total) * 200))
        # water outside the tube: drifting particles and rising bubbles
        r = rng(5)
        for i in range(60):
            x, y0, p = r.uniform(0, W), r.uniform(0, H), r.random()
            yy = (y0 - s * (0.4 + p * 0.3)) % H
            d.point((x, yy), fill=rgba((70, 120, 140)))
        for i in range(16):
            bx = (i * 37) % 44 if i % 2 else 140 + (i * 23) % 38
            u = (t * 0.5 + i * 0.13) % 1
            by = H - ((u * H * 1.4 + s * 1.2) % (H + 20))
            rr = 1 + (i % 3 == 0)
            d.ellipse([bx - rr, by - rr, bx + rr, by + rr], outline=rgba((150, 210, 230)))
        # shaft rock walls with rivets (scroll)
        for x0, x1 in ((0, 8), (172, W)):
            d.rectangle([x0, 0, x1, H], fill=rgba((40, 44, 52)))
            for y in range(0, H + 30, 30):
                yy = (y - s) % (H + 30) - 15
                d.rectangle([x0 + 2, yy, x0 + 5, yy + 2], fill=rgba((70, 76, 88)))
        # glass tube
        d.rectangle([44, 0, 136, H], fill=rgba((40, 70, 86)))
        d.rectangle([48, 0, 132, H], fill=rgba((62, 74, 88)))
        for y in range(0, H + 24, 24):
            yy = (y - s) % (H + 24) - 12
            d.line([48, yy, 132, yy], fill=rgba((54, 66, 80)))
        # blast doors every 50 m: approach from below, open, close again above
        for y in range(0, H + 2 * self.BAND, self.BAND):
            yy = (y - s) % (H + self.BAND) - self.BAND / 2 + 60
            k = ease((330 - yy) / 60) * ease((yy - 0) / 50)
            gap = k * 46
            for side in (-1, 1):
                if side < 0:
                    a, b = 44, 90 - gap
                else:
                    a, b = 90 + gap, 136
                if b - a < 1:
                    continue
                d.rectangle([a, yy, b, yy + 10], fill=rgba((120, 124, 132)))
                for sx in range(int(a), int(b), 8):
                    d.polygon([(sx, yy), (sx + 4, yy), (sx + 1, yy + 10), (sx - 3, yy + 10)], fill=rgba((230, 180, 40)))
                d.rectangle([a, yy, b, yy + 10], outline=rgba(OUT[:3]))
        # platform + doctor (fixed on screen)
        py = 230
        glow(img, 90, py - 70, 30, (255, 240, 200), 0.25)
        d.rectangle([52, py, 128, py + 6], fill=rgba((90, 94, 106)))
        d.rectangle([52, py + 6, 128, py + 8], fill=rgba((60, 62, 74)))
        d.line([56, py, 56, py - 80], fill=rgba((90, 94, 106)))
        d.line([124, py, 124, py - 80], fill=rgba((90, 94, 106)))
        d.line([56, py - 80, 124, py - 80], fill=rgba((90, 94, 106)))
        d.rectangle([84, py - 84, 96, py - 80], fill=rgba((255, 245, 210)))
        vib = 1 if (0.8 < t < self.dur - 1.2 and int(t * 18) % 2) else 0
        spr, _ = doctor(front='clip' if 2.4 < t < 4.4 else 'down', prop='clip' if 2.4 < t < 4.4 else 'bag',
                        blink=(1.2 < t < 1.3 or 4.8 < t < 4.9), mouth='neutral', bob=vib)
        paste(img, spr, 70, py - 64)
        # depth display
        d.rectangle([104, py - 56, 124, py - 40], fill=rgba((22, 24, 30)))
        d.rectangle([106, py - 54, 122, py - 44], fill=rgba((8, 20, 14)))
        dt = text_img(str(depth), (60, 255, 120))
        paste(img, dt, 123 - dt.width, py - 55)
        caption(img, "PUITS INONDÉ - 200 M", 0.5, t, y=24, accent=SEA_L)
        caption(img, "PORTE BLINDÉE TOUS LES 50 M", 2.6, t, y=282, accent=(230, 180, 40))
        if self.dur - 0.6 < t < self.dur - 0.45:
            img = letterbox_flash(img, 0.5)
        img = iris(img, t, 0.4, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False, cx=88, cy=200)
        return img


# ============================================================ S3 DEATH CORRIDOR (travelling)
class Corridor:
    WW = 420
    FLOOR = 244

    def __init__(self):
        b = new(self.WW, H, rgba((30, 32, 38)))
        d = DR(b)
        r = rng(3)
        # ceiling
        d.rectangle([0, 0, self.WW, 70], fill=rgba((20, 22, 26)))
        d.rectangle([0, 70, self.WW, 74], fill=rgba((50, 54, 62)))
        # wall plates
        for x in range(0, self.WW, 30):
            d.rectangle([x + 1, 76, x + 29, 200], fill=rgba((44, 48, 56)))
            d.point((x + 3, 78), fill=rgba((70, 74, 84))); d.point((x + 27, 78), fill=rgba((70, 74, 84)))
            d.point((x + 3, 198), fill=rgba((70, 74, 84))); d.point((x + 27, 198), fill=rgba((70, 74, 84)))
        # electrified rails (two copper bars along the wall)
        for y in (120, 170):
            d.rectangle([0, y, self.WW, y + 3], fill=rgba((180, 110, 60)))
            d.line([0, y, self.WW, y], fill=rgba((230, 160, 100)))
            for x in range(10, self.WW, 40):
                d.rectangle([x, y - 2, x + 3, y + 5], fill=rgba((230, 230, 220)))
        # hazard skirting + floor
        d.rectangle([0, 200, self.WW, self.FLOOR], fill=rgba((36, 38, 44)))
        for x in range(0, self.WW, 10):
            d.polygon([(x, 200), (x + 5, 200), (x + 1, 206), (x - 4, 206)], fill=rgba((230, 180, 40)))
        d.rectangle([0, self.FLOOR, self.WW, H], fill=rgba((26, 28, 32)))
        for x in range(0, self.WW, 16):
            d.line([x, self.FLOOR, x - 20, H], fill=rgba((34, 36, 42)))
        d.line([0, self.FLOOR, self.WW, self.FLOOR], fill=rgba((70, 74, 84)))
        # signs
        for sx in (150, 300):
            d.rectangle([sx - 2, 130, sx + 38, 160], fill=rgba((236, 196, 50)))
            d.polygon([(sx + 18, 134), (sx + 25, 146), (sx + 11, 146)], fill=rgba((30, 30, 30)))
            d.line([sx + 19, 137, sx + 17, 141, sx + 20, 141, sx + 17, 145], fill=rgba((236, 196, 50)))
            b.alpha_composite(text_img("20000V", (30, 28, 30)), (sx + 1, 148))
        d.rectangle([228, 84, 290, 98], fill=rgba((20, 20, 24)))
        b.alpha_composite(text_img("150 M", (226, 60, 70)), (244, 85))
        self.bg = None
        p = new(self.WW, H)
        d = DR(p)
        # guard post at the start: shield + fixed machine gun (drawn in front of the guards)
        d.rectangle([14, 216, 64, self.FLOOR], fill=rgba((76, 80, 72)))
        d.rectangle([14, 216, 64, 220], fill=rgba((100, 106, 96)))
        d.rectangle([22, 202, 56, 216], fill=rgba((120, 150, 160), 110))  # protective screen
        d.rectangle([36, 210, 70, 214], fill=rgba((40, 42, 44)))
        d.rectangle([66, 209, 72, 215], fill=rgba((30, 30, 34)))
        self.post = outline(p)
        d = DR(b)
        # far end: heavy door
        d.rectangle([386, 100, 420, self.FLOOR], fill=rgba((80, 84, 92)))
        d.rectangle([392, 106, 420, self.FLOOR], fill=rgba((110, 114, 124)))
        for y in range(110, self.FLOOR, 10):
            d.line([392, y, 420, y + 5], fill=rgba((230, 180, 40)))
        self.bg = outline(b)

    def lights(self, img, cam, t, on=1.0):
        d = DR(img)
        for lx in range(40, self.WW, 70):
            x = lx - cam
            if -20 < x < W + 20:
                d.rectangle([x - 8, 70, x + 8, 74], fill=rgba((255, 250, 220) if on > 0.5 else (60, 60, 60)))
                if on > 0.5:
                    d.polygon([(x - 8, 74), (x + 8, 74), (x + 24, self.FLOOR), (x - 24, self.FLOOR)],
                              fill=rgba((255, 250, 220), 22))

    def arcs(self, img, cam, t):
        d = DR(img)
        r = rng(int(t * 14))
        for i in range(3):
            ax = r.uniform(0, self.WW) - cam
            y = r.choice((120, 170))
            pts = [(ax, y)]
            for k in range(5):
                pts.append((ax + (k + 1) * 4, y + r.uniform(-6, 6)))
            d.line(pts, fill=rgba(VOLT), width=1)
            glow(img, ax + 10, y, 8, VOLT, 0.25)


class E3:
    dur = 6.6

    def __init__(self):
        self.c = Corridor()

    def frame(self, t):
        # doctor walks from the guard post to the far door; camera follows
        dx = lerp(70, 340, clamp((t - 0.8) / max(1.0, self.dur - 1.6)))
        walking = 0.8 < t < self.dur - 0.8
        cam = int(clamp(dx - 70, 0, self.c.WW - W))
        img = self.c.bg.crop((cam, 0, cam + W, H))
        self.c.lights(img, cam, t)
        self.c.arcs(img, cam, t)
        # three guards at the post
        for i, gx in enumerate((14, 28, 42)):
            g = guard2(blink=(int(t * 2 + i) % 5 == 0), aim=(i == 1))
            paste(img, g, gx - cam, self.c.FLOOR - 58 - (2 if i == 1 else 0))
        img.alpha_composite(self.c.post.crop((cam, 0, cam + W, H)))
        if walking:
            spr, _ = doctor(phase=(t * 2.0) % 1, prop='bag', mouth='neutral', blink=(2.0 < t < 2.1))
        elif t <= 0.8:
            spr, _ = doctor(front='wave', mouth='smile')
        else:
            spr, _ = doctor(front='down', prop='bag', mouth='open')
        paste(img, spr, dx - cam, self.c.FLOOR - 64)
        # nervous sweat drop
        if walking and int(t * 3) % 3 == 0:
            d = DR(img)
            d.point((dx - cam + 12, self.c.FLOOR - 56), fill=rgba((150, 210, 255)))
        caption(img, "COULOIR DE LA MORT : 150 M", 0.6, t, y=24, accent=KETER)
        caption(img, "20 000 VOLTS. RASSURANT.", 3.2, t, y=282, accent=VOLT)
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False, cx=dx - cam + 18, cy=210)
        return img


# ============================================================ S4 THE FROZEN CONTAINMENT CUBE
class Vault:
    FLOOR = 240

    def __init__(self):
        b = new(W, H, rgba((24, 30, 42)))
        d = DR(b)
        # reinforced chamber walls with ribs
        for x in range(0, W, 22):
            d.rectangle([x, 40, x + 4, self.FLOOR], fill=rgba((34, 42, 56)))
        d.rectangle([0, 0, W, 40], fill=rgba((16, 20, 28)))
        d.rectangle([0, 40, W, 44], fill=rgba((48, 58, 74)))
        # flood vents near the ceiling
        for vx in (20, 140):
            d.rectangle([vx, 52, vx + 22, 64], fill=rgba((14, 18, 24)))
            for k in range(4):
                d.line([vx + 2, 54 + k * 3, vx + 20, 54 + k * 3], fill=rgba((60, 70, 86)))
        # floor drain grid, frosted
        d.rectangle([0, self.FLOOR, W, H], fill=rgba((40, 48, 62)))
        for x in range(0, W, 12):
            d.line([x, self.FLOOR, x, H], fill=rgba((52, 62, 78)))
        for y in range(self.FLOOR, H, 12):
            d.line([0, y, W, y], fill=rgba((52, 62, 78)))
        d.line([0, self.FLOOR, W, self.FLOOR], fill=rgba(FROST_D))
        # frost on the walls
        r = rng(41)
        for _ in range(140):
            x, y = r.randrange(0, W), r.randrange(44, self.FLOOR)
            if r.random() < (y - 44) / 200:
                d.point((x, y), fill=rgba(FROST_D))
        self.bg = outline(b)
        self.cube = black_cube(104, 104, door=0.0)
        self.cube_ajar = [black_cube(104, 104, door=k / 6) for k in range(7)]


class E4:
    dur = 6.8

    def __init__(self):
        self.v = Vault()

    def frame(self, t):
        img = self.v.bg.copy()
        d = DR(img)
        # spotlights from the ceiling onto the cube
        sw = math.sin(t * 0.7) * 6
        d.polygon([(100, 44), (110, 44), (160 + sw, Vault.FLOOR), (60 + sw, Vault.FLOOR)], fill=rgba((200, 230, 255), 26))
        # the cube
        cx0 = 66
        paste(img, self.v.cube, cx0, Vault.FLOOR - 104)
        # carvings faintly glow, a pulse travelling down
        pulse = (t * 0.5) % 1
        py = Vault.FLOOR - 104 + int(pulse * 104)
        d.line([cx0 + 2, py, cx0 + 104, py], fill=rgba((120, 150, 200), 40))
        # cold mist rolling on the floor
        for i in range(10):
            mx = (i * 23 + t * (6 + i)) % (W + 40) - 20
            d.ellipse([mx - 16, Vault.FLOOR - 4 + (i % 3) * 3, mx + 16, Vault.FLOOR + 6 + (i % 3) * 3],
                      fill=rgba((200, 225, 255), 50))
        # doctor enters, shivers, breathes frost
        if t < 1.6:
            x = lerp(-34, 18, ease_out(t / 1.6))
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag')
            sh = 0
        else:
            x = 18
            sh = (int(t * 20) % 2) if 2.2 < t < 3.4 else 0
            pose = 'point' if 3.6 < t < 5.4 else 'down'
            spr, _ = doctor(front=pose, prop=None if pose == 'point' else 'bag',
                            mouth='open' if 2.2 < t < 3.4 else 'neutral', blink=(4.2 < t < 4.3))
        paste(img, spr, x + sh, Vault.FLOOR - 64)
        if t > 1.6:
            frost_breath(img, x + 34, Vault.FLOOR - 50, t)
        snow_particles(img, t, 4, n=26, speed=6)
        caption(img, "SCP-076 - CLASSE : KETER", 0.5, t, y=24, accent=KETER)
        caption(img, "UN CUBE DE 10 000 ANS", 3.4, t, y=282, accent=FROST_D)
        img = iris(img, t, 0.4, opening=True)
        if t > self.dur - 0.08:
            img = letterbox_flash(img, 0.7)
        return img


# ============================================================ S5 CLOSE-UP x2: AUSCULTATING THE CUBE
class E5:
    dur = 6.6

    def __init__(self):
        self.v = Vault()

    def frame(self, t):
        img = self.v.bg.copy()
        d = DR(img)
        cx0 = 66
        cy0 = Vault.FLOOR - 104
        ajar = ease((t - 2.6) / 1.4)
        cube = self.v.cube_ajar[int(round(ajar * 6))]
        paste(img, cube, cx0, cy0)
        # inside the gap: the chained sarcophagus, in icy blue light
        if ajar > 0.05:
            dx1 = cx0 + int(104 * 0.7)
            gap = int(1 + (ajar) * (104 * 0.4) * 0.35)
            glow(img, dx1 - gap / 2, cy0 + 70, 10 + 6 * ajar, FROST, 0.3)
            # icy mist escaping
            for i in range(6):
                u = (t * 0.6 + i / 6) % 1
                mx = dx1 + u * 30
                my = cy0 + 60 + i * 6 - u * 10
                d.ellipse([mx - 3, my - 2, mx + 5, my + 3], fill=rgba((220, 240, 255), int(140 * (1 - u) * ajar)))
        # frost creeping on the stone
        fr = ease((t - 1.0) / 4.0)
        r = rng(8)
        for _ in range(int(80 * fr)):
            x = r.uniform(cx0 + 2, cx0 + 60)
            y = r.uniform(cy0 + 40, cy0 + 104)
            d.point((x, y), fill=rgba(FROST))
        # doctor with stethoscope against the cube
        if t < 2.4:
            spr, _ = doctor(front='steth', prop='steth', mouth='neutral', blink=(1.0 < t < 1.08))
        elif t < 3.0:
            spr, _ = doctor(front='down', mouth='open', bob=-2)
        else:
            spr, _ = doctor(front='clip', prop='clip', mouth='neutral', blink=(4.6 < t < 4.68))
        sh = (int(t * 22) % 2) if t > 2.4 else 0
        paste(img, spr, 34 + sh, Vault.FLOOR - 64)
        frost_breath(img, 34 + 34, Vault.FLOOR - 50, t, period=1.0)
        snow_particles(img, t, 6, n=20, speed=5)
        # thermometer readout floating
        if t > 0.6:
            temp = -180 if t > 2.0 else int(lerp(-20, -180, ease((t - 0.6) / 1.4)))
            ti = text_img(str(temp), FROST)
            paste(img, ti, 44, Vault.FLOOR - 82 + math.sin(t * 3))
        view = img.crop((24, 134, 114, 294)).resize((W, H), Image.NEAREST)
        caption(view, "-180 DEGRÉS À L'INTÉRIEUR", 0.3, t, y=22, accent=FROST_D)
        caption(view, "UN SARCOPHAGE ENCHAÎNÉ", 3.4, t, y=286, accent=(150, 144, 126))
        view = iris(view, t, 0.3, opening=True)
        if t > self.dur - 0.3:
            view = iris(view, t - (self.dur - 0.3), 0.3, opening=False, cx=150, cy=200)
        return view


# ============================================================ S6 PORTRAIT, THEN THE LIGHTS GO OUT
class E6:
    dur = 6.8

    def frame(self, t):
        D = self.dur
        cut = D * 0.42  # lights out
        if t < cut:
            img = dither_grad(W, H, [(0, (20, 30, 50)), (1, (40, 56, 80))], 8)
            d = DR(img)
            # frost crystals in the background
            snow_particles(img, t, 9, n=40, speed=4)
            # flickering ceiling tube
            on = not (cut - 0.6 < t and int(t * 14) % 3 == 0)
            d.rectangle([40, 20, 140, 24], fill=rgba((230, 240, 255) if on else (60, 66, 80)))
            if not on:
                img.alpha_composite(new(W, H, rgba((6, 6, 14), 120)))
            k = ease_out(t / 0.35)
            glint = clamp((t - 0.4) / 0.45) if 0.4 < t < 0.85 else -1
            worried = t > cut * 0.5
            pt = portrait(brow='frown' if worried else 'raise', blink=(0.25 < t < 0.33),
                          mouth='open' if worried else 'neutral', glint=glint, bubble='!' if worried else '?')
            paste(img, pt, lerp(-130, 12, k), 100)
            d = DR(img)
            d.rectangle([0, 218, W, H], fill=rgba((22, 18, 36)))
            d.rectangle([0, 218, W, 220], fill=rgba(FROST_D))
            img.alpha_composite(text_img("DR PIXEL", (255, 200, 90)), (10, 228))
            caption(img, "HMM... TECHNIQUEMENT MORT", 0.4, t, y=252, accent=FROST_D, box=(40, 34, 64))
        else:
            u = t - cut
            img = new(W, H, rgba((4, 4, 10)))
            d = DR(img)
            # red emergency rotating light
            a = u * 5
            rl = abs(math.sin(a))
            if rl > 0.3:
                img.alpha_composite(new(W, H, rgba(KETER, int(50 * rl))))
            glow(img, 90, 30, 10 + 6 * rl, KETER, 0.5)
            d.rectangle([86, 26, 94, 32], fill=rgba((255, 90, 90)))
            # silhouette of the sarcophagus, lid sliding
            s = sarcophagus(lid=ease(u / 1.2), frost=False)
            sil = s.copy()
            arr = np.array(sil)
            arr[:, :, :3] = (arr[:, :, :3] * 0.25).astype(np.uint8)
            sil = Image.fromarray(arr)
            sil = sil.resize((sil.width * 2, sil.height * 2), Image.NEAREST)
            paste(img, sil, 60, 150)
            # chains snapping sparks
            if 0.6 < u < 1.4:
                r = rng(int(u * 20))
                for i in range(5):
                    sx, sy = 60 + r.uniform(0, 60), 180 + r.uniform(0, 70)
                    d.point((sx, sy), fill=rgba((255, 220, 140)))
            # two grey eyes open in the dark, above the sarcophagus
            ek = ease((u - 1.3) / 0.4)
            if ek > 0:
                for ex in (82, 96):
                    h2 = max(1, int(3 * ek))
                    d.rectangle([ex, 128 - h2 // 2, ex + 4, 128 + h2 // 2], fill=rgba((200, 204, 210)))
                    d.point((ex + 2, 128), fill=rgba((20, 20, 24)))
                glow(img, 91, 128, 14, (180, 190, 200), 0.15 * ek)
            # a tall shadow against the wall
            if u > 1.6:
                sh = new(W, H)
                sd = ImageDraw.Draw(sh)
                sd.ellipse([78, 112, 104, 140], fill=(0, 0, 0, 160))
                sd.polygon([(70, 140), (112, 140), (118, 260), (64, 260)], fill=(0, 0, 0, 160))
                img.alpha_composite(sh)
                # redraw eyes on top
                for ex in (82, 96):
                    d.rectangle([ex, 127, ex + 4, 129], fill=rgba((200, 204, 210)))
            caption(img, "SCP-076-2 : ABLE", 0.3, u, y=24, accent=KETER)
            caption(img, "IL SE RÉVEILLE PARFOIS...", 1.8, u, y=282, accent=(200, 204, 210))
            if u < 0.12:
                img = letterbox_flash(img, 0.9)
        img = iris(img, t, 0.3, opening=True)
        if t > D - 0.4:
            img = iris(img, t - (D - 0.4), 0.4, opening=False, cx=91, cy=128)
        return img


# ============================================================ S7 DAWN ON THE CLIFF: ESCAPE + CREDITS
class E7:
    dur = 7.4

    def __init__(self):
        self.e1 = E1()
        sky = dither_grad(W, H, [(0, (40, 50, 90)), (0.4, (140, 110, 150)), (0.62, (250, 170, 120)), (1, (250, 200, 150))], 12)
        self.sky = sky

    def frame(self, t):
        D = self.dur
        img = self.sky.copy()
        d = DR(img)
        # rising sun over the sea
        sy = 226 - ease(t / D) * 20
        glow(img, 120, sy, 30, (255, 220, 150), 0.4)
        d.ellipse([106, sy - 14, 134, sy + 14], fill=rgba((255, 230, 160)))
        self.e1.sea(img, t)
        d.rectangle([0, 222, W, 226], fill=rgba((250, 190, 140), 90))
        img.alpha_composite(self.e1.cliff)
        # seagulls
        for i in range(3):
            gx = (i * 60 + t * 14) % (W + 40) - 20
            gy = 70 + i * 18 + math.sin(t * 2 + i) * 4
            wing = 2 if int(t * 4 + i) % 2 else -1
            d.line([gx - 4, gy + wing, gx, gy, gx + 4, gy + wing], fill=rgba((40, 36, 50)))
        # hatch: open, doctor pops out, slams it shut
        G = E1.GROUND
        open_k = 1 - ease((t - 1.8) / 0.3)
        self.e1.hatch(img, open_k)
        if t < 1.2:
            rise = ease(t / 1.2) * 64
            spr, _ = doctor(front='down', prop='bag', mouth='open')
            lay = new(W, H)
            paste(lay, spr, E1.HX - 17, G - rise)
            ImageDraw.Draw(lay).rectangle([0, G - 1, W, H], fill=(0, 0, 0, 0))
            img.alpha_composite(lay)
            x = E1.HX - 17
        elif t < 2.2:
            x = lerp(E1.HX - 17, 70, ease((t - 1.2) / 0.5))
            spr, _ = doctor(phase=(t * 3) % 1, run=True, prop='bag', mouth='open')
            spr = spr.transpose(FLIP)
            paste(img, spr, x, G - 64)
        else:
            x = 70
            pose = 'thumb' if t > 3.4 else 'down'
            spr, _ = doctor(front=pose, mouth='smile' if t > 3.0 else 'open', blink=(2.6 < t < 2.7))
            paste(img, spr, x, G - 64 + (1 if 2.2 < t < 3.0 and int(t * 10) % 2 else 0))
        if 1.95 < t < 2.3:  # BANG
            bi = text_img("CLANG !", (255, 255, 255), shadow=(22, 18, 36))
            paste(img, bi, E1.HX - bi.width // 2, G - 30)
        caption(img, "PATIENT À NE PAS RÉVEILLER", 2.6, t, y=22, accent=KETER)
        ts_t = 4.0
        if t > ts_t:
            ts = text_img("À SUIVRE...", (255, 255, 255), shadow=(22, 18, 36), scale=2)
            if int((t - ts_t) * 3) % 2 == 0 or t > ts_t + 0.8:
                paste(img, ts, (W - ts.width) // 2, 110)
        # credits (CC BY-SA attribution)
        d.rectangle([0, 266, W, H], fill=rgba((22, 18, 36), 200))
        for i, s in enumerate(("SCP-076 : KAIN PATHOS CROW", "ET DRCLEF", "SCP WIKI - CC BY-SA 3.0")):
            c = text_img(s, (220, 224, 236))
            paste(img, c, (W - c.width) // 2, 272 + i * 12)
        img = iris(img, t, 0.4, opening=True)
        if t > D - 0.7:
            img = iris(img, t - (D - 0.7), 0.7, opening=False, cx=x + 18, cy=G - 40)
        return img


SCENES = [E1, E2, E3, E4, E5, E6, E7]


META = {
    "title": "Dr Pixel - Épisode 13 : Le cube noir (SCP-076)",
    "file": "DrPixel-EP013-SCP-076.mp4",
    "voice": "Charon",
    "tiktok_title": "Dr Pixel face à SCP-076",
    "caption": ("Le docteur Pixel descend 200 mètres sous la mer pour ausculter SCP-076, un cube de pierre noire "
                "de 10 000 ans... et son occupant, Able 🧊 Tu serais entré dans le couloir ? "
                "#scp #scpfoundation #scp076 #pixelart #animation "
                "· SCP-076 par Kain Pathos Crow et DrClef, scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "Ce soir, sous l'orage, le docteur Pixel arrive sur une falaise. Ici, la Fondation SCP a creusé la zone 25 B, deux cents mètres sous la mer.",
     "say": "Ce soir, sous l'orage, le docteur Pixel arrive sur une falaise. Ici, la Fondation S.C.P. a creusé la zone vingt-cinq B, deux cents mètres sous la mer."},
    {"text": "Pour descendre, un seul puits, coupé par une porte blindée tous les cinquante mètres, et inondé d'eau de mer quand personne ne l'utilise."},
    {"text": "En bas, un couloir électrifié de cent cinquante mètres, gardé jour et nuit. On l'appelle le couloir de la mort. Rassurant."},
    {"text": "Le patient du jour, c'est SCP-076, classe Keter. Un cube de pierre noire vieux de dix mille ans, couvert de gravures inconnues.",
     "say": "Le patient du jour, c'est S.C.P. zéro sept six, classe Keter. Un cube de pierre noire vieux de dix mille ans, couvert de gravures inconnues."},
    {"text": "À l'intérieur, il fait moins cent quatre-vingts degrés. Au centre, un sarcophage, scellé par des chaînes d'origine inconnue."},
    {"text": "Son occupant s'appelle Able. Il est techniquement mort. Mais parfois, il se réveille, et mieux vaut alors être très loin."},
    {"text": "Le docteur remonte au pas de course. Diagnostic, patient à ne surtout pas réveiller. Abonne-toi pour la prochaine consultation du docteur Pixel."},
]
