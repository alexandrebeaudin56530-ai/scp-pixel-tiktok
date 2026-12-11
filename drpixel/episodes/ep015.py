"""Dr Pixel - Episode 15: 'L'horloge géante' (SCP-914, cellule de recherche 109-B).
SCP-914 by Dr Gears, SCP Wiki, CC BY-SA 3.0."""
import math, random
from PIL import Image, ImageDraw
from lib import *
from chars import doctor, portrait, limb

COPPER = (200, 118, 60)
COPPER_D = (140, 74, 40)
COPPER_L = (240, 170, 100)
BRASS = (214, 176, 80)
BRASS_D = (150, 118, 46)
TIN = (170, 176, 186)
TIN_D = (116, 122, 136)
WOOD = (120, 78, 50)
STEEL = (150, 160, 176)


# ============================================================ helpers
def gear(d, cx, cy, r, teeth, ang, col, col_d, hub=None):
    """Pixel gear: toothed disc with spokes."""
    pts = []
    n = teeth * 2
    for i in range(n):
        a = ang + i * math.pi / teeth
        rr = r if i % 2 == 0 else r - max(2, r * 0.18)
        a2 = a + math.pi / teeth * 0.9
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
        pts.append((cx + math.cos(a2) * rr, cy + math.sin(a2) * rr))
    d.polygon(pts, fill=rgba(col))
    ri = r * 0.62
    d.ellipse([cx - ri, cy - ri, cx + ri, cy + ri], fill=rgba(col_d))
    for k in range(4):
        a = ang + k * math.pi / 2
        d.line([cx, cy, cx + math.cos(a) * ri, cy + math.sin(a) * ri], fill=rgba(col), width=max(1, int(r / 6)))
    hr = max(1.5, r * 0.18)
    d.ellipse([cx - hr, cy - hr, cx + hr, cy + hr], fill=rgba(hub or col))


def guard(blink=False, stop=False):
    img = new(30, 62)
    d = ImageDraw.Draw(img)
    cx, by = 14, 4
    BL, BL2, GR = (52, 58, 50), (74, 84, 70), (110, 120, 100)  # olive uniform
    for hipx in (cx - 2, cx + 2):
        d.rectangle([hipx - 2, by + 36, hipx + 2, by + 52], fill=rgba(BL))
        d.rectangle([hipx - 2, by + 52, hipx + 3, by + 55], fill=rgba((24, 24, 30)))
    d.rounded_rectangle([cx - 8, by + 16, cx + 8, by + 38], radius=3, fill=rgba(BL2))
    d.rectangle([cx - 6, by + 20, cx + 6, by + 32], fill=rgba(BL))
    d.rectangle([cx - 5, by + 22, cx + 5, by + 24], fill=rgba(GR))
    d.rectangle([cx - 2, by + 27, cx + 2, by + 31], fill=rgba((240, 200, 60)))
    if stop:
        limb(d, cx + 6, by + 19, -10, 8, -5, 7, 4, BL2)
        d.rectangle([cx + 19, by + 12, cx + 22, by + 18], fill=rgba(P['skin_d']))
    else:
        limb(d, cx + 6, by + 19, 85, 8, -20, 8, 4, BL2)
    limb(d, cx - 6, by + 19, 95, 8, 10, 8, 4, BL)
    d.rectangle([cx - 1, by + 13, cx + 3, by + 16], fill=rgba(P['skin_d']))
    d.rounded_rectangle([cx - 6, by + 2, cx + 6, by + 14], radius=4, fill=rgba(P['skin']))
    d.rounded_rectangle([cx - 7, by, cx + 7, by + 6], radius=3, fill=rgba(BL))   # beret/cap
    d.rectangle([cx + 2, by + 4, cx + 9, by + 6], fill=rgba((30, 34, 30)))       # cap brim
    if blink:
        d.line([cx + 3, by + 9, cx + 5, by + 9], fill=rgba(OUT[:3]))
    else:
        d.rectangle([cx + 4, by + 8, cx + 4, by + 9], fill=rgba(OUT[:3]))
    d.line([cx + 2, by + 12, cx + 5, by + 12], fill=rgba(P['skin_d']))
    return outline(img)


def machine_layer():
    """Static body of SCP-914 (full frame 180x320, wide shot), drawn once."""
    b = new(W, H)
    d = ImageDraw.Draw(b)
    # main clockwork body (behind)
    d.rectangle([18, 60, 162, 196], fill=rgba((96, 64, 46)))
    d.rectangle([22, 64, 158, 192], fill=rgba((70, 46, 36)))
    # copper tubes to the booths
    for x in (40, 140):
        d.rectangle([x - 4, 150, x + 4, 200], fill=rgba(COPPER))
        d.line([x - 2, 150, x - 2, 200], fill=rgba(COPPER_L))
        for y in (160, 180):
            d.rectangle([x - 5, y, x + 5, y + 2], fill=rgba(COPPER_D))
    # booths
    for bx, label in ((6, "INTAKE"), (124, "OUTPUT")):
        d.rectangle([bx, 196, bx + 50, 258], fill=rgba(TIN))
        d.rectangle([bx, 196, bx + 4, 258], fill=rgba(TIN_D))
        d.rectangle([bx + 2, 190, bx + 48, 197], fill=rgba(COPPER_D))
        d.rectangle([bx + 8, 204, bx + 44, 256], fill=rgba((60, 62, 72)))     # door opening (dark)
        for rx in range(bx + 6, bx + 48, 6):
            d.point((rx, 199), fill=rgba(TIN_D))
        lab = text_img(label, (250, 236, 200))
        d.rectangle([bx + 25 - lab.width // 2 - 2, 182, bx + 25 + lab.width // 2 + 1, 191], fill=rgba((40, 30, 26)))
        b.alpha_composite(lab, (bx + 25 - lab.width // 2, 180))
    # copper control panel in the middle
    d.rectangle([66, 200, 114, 258], fill=rgba(COPPER))
    d.rectangle([66, 200, 70, 258], fill=rgba(COPPER_D))
    d.rectangle([64, 196, 116, 201], fill=rgba(COPPER_D))
    d.ellipse([78, 208, 102, 232], fill=rgba(BRASS_D))
    d.ellipse([81, 211, 99, 229], fill=rgba(BRASS))
    # rivets
    for (rx, ry) in ((70, 204), (110, 204), (70, 252), (110, 252)):
        d.point((rx, ry), fill=rgba(COPPER_L))
    # floor
    d.rectangle([0, 258, W, H], fill=rgba((58, 52, 50)))
    for x in range(0, W, 20):
        d.line([x, 258, x - 12, H], fill=rgba((70, 64, 60)))
    d.line([0, 258, W, 258], fill=rgba((96, 88, 82)))
    return b


def draw_gears(img, t, speed=1.0):
    d = DR(img)
    gs = ((52, 92, 24, 12, 1), (92, 76, 16, 9, -1.5), (124, 104, 26, 13, 0.9), (80, 132, 14, 8, -1.7),
          (140, 150, 12, 7, 2.0), (34, 140, 13, 8, -1.8), (106, 150, 10, 6, 2.4), (62, 168, 9, 6, -2.6))
    for i, (x, y, r, n, sp) in enumerate(gs):
        col = (BRASS, COPPER, TIN)[i % 3]
        cold = (BRASS_D, COPPER_D, TIN_D)[i % 3]
        gear(d, x, y, r, n, t * sp * speed * 0.8, col, cold)
    # belt + pulleys
    d.line([30, 72, 150, 72], fill=rgba((40, 30, 24)), width=2)
    off = (t * 30 * speed) % 8
    for x in range(30, 150, 8):
        d.point((x + off, 72), fill=rgba((120, 100, 80)))
    for x in (30, 150):
        d.ellipse([x - 5, 67, x + 5, 77], fill=rgba(TIN_D))
        d.point((x + math.cos(t * 4 * speed) * 3, 72 + math.sin(t * 4 * speed) * 3), fill=rgba((240, 240, 240)))
    # springs
    for i, sx in enumerate((152, 28)):
        k = math.sin(t * 3 * speed + i) * 2
        for j in range(5):
            y = 112 + j * (5 + k * 0.4)
            d.line([sx - 4, y, sx + 4, y + 2], fill=rgba(STEEL))


def knob(d, cx, cy, setting, r=9):
    """setting: -2..2 (Rough..Very Fine) as float."""
    a = math.radians(-90 + setting * 40)
    d.line([cx, cy, cx + math.cos(a) * r, cy + math.sin(a) * r], fill=rgba((60, 30, 20)), width=2)
    d.point((cx + math.cos(a) * (r + 1), cy + math.sin(a) * (r + 1)), fill=rgba((255, 60, 50)))


def screws(d, x, y, n, seed, kind='screw'):
    r = rng(seed)
    for i in range(n):
        sx = x + r.uniform(-10, 10)
        sy = y - r.uniform(0, 6) * (1 - abs(sx - x) / 12)
        if kind == 'screw':
            d.line([sx, sy, sx + 3, sy - 1], fill=rgba(STEEL))
            d.point((sx, sy - 1), fill=rgba((220, 226, 236)))
        else:
            d.point((sx, sy), fill=rgba((220, 226, 236)))
            d.point((sx, sy + 1), fill=rgba(STEEL))


# ============================================================ S1 SNOWY FACTORY EXTERIOR
class E1:
    dur = 5.8

    def __init__(self):
        r = rng(915)
        sky = dither_grad(W, H, [(0, (14, 16, 34)), (0.45, (40, 44, 78)), (0.75, (84, 80, 110)), (1, (110, 104, 128))], 12)
        d = DR(sky)
        # distant snowy hills
        pts = [(0, 200)] + [(x, 176 + r.randint(-10, 12)) for x in range(0, W + 15, 15)] + [(W, 260), (0, 260)]
        d.polygon(pts, fill=rgba((150, 156, 184)))
        pts = [(0, 215)] + [(x, 200 + r.randint(-8, 8)) for x in range(0, W + 12, 12)] + [(W, 260), (0, 260)]
        d.polygon(pts, fill=rgba((176, 182, 206)))
        self.sky = sky
        b = new(W, H)
        bd = ImageDraw.Draw(b)
        # brick factory with sawtooth roof
        bd.rectangle([22, 150, 160, 252], fill=rgba((128, 62, 48)))
        for y in range(152, 252, 5):
            off = 0 if (y // 5) % 2 else 5
            for x in range(22 + off, 160, 10):
                bd.line([x, y, x, y + 4], fill=rgba((104, 48, 38)))
            bd.line([22, y, 160, y], fill=rgba((104, 48, 38)))
        for i in range(4):
            x0 = 22 + i * 35
            bd.polygon([(x0, 150), (x0 + 35, 150), (x0 + 35, 128)], fill=rgba((70, 72, 86)))
            bd.line([x0 + 35, 128, x0 + 35, 150], fill=rgba((40, 42, 52)))
            # snow on roof
            bd.polygon([(x0 + 2, 150), (x0 + 33, 131), (x0 + 35, 132), (x0 + 6, 150)], fill=rgba((236, 240, 250)))
        # chimneys
        for cx in (44, 132):
            bd.rectangle([cx, 94, cx + 10, 150], fill=rgba((110, 52, 42)))
            bd.rectangle([cx - 1, 92, cx + 11, 96], fill=rgba((80, 40, 32)))
            bd.rectangle([cx - 1, 91, cx + 11, 92], fill=rgba((236, 240, 250)))
        # big clock face on the gable (hint of the patient)
        bd.ellipse([74, 156, 108, 190], fill=rgba((230, 220, 190)))
        bd.ellipse([77, 159, 105, 187], fill=rgba((246, 238, 212)))
        for k in range(12):
            a = k * math.pi / 6
            bd.point((91 + math.cos(a) * 11, 173 + math.sin(a) * 11), fill=rgba((60, 40, 30)))
        # windows (warm)
        for wx in (30, 54, 116, 140):
            bd.rectangle([wx, 200, wx + 12, 220], fill=rgba((255, 200, 110)))
            bd.line([wx + 6, 200, wx + 6, 220], fill=rgba((100, 60, 40)))
            bd.line([wx, 210, wx + 12, 210], fill=rgba((100, 60, 40)))
        # door
        bd.rectangle([80, 214, 102, 252], fill=rgba((60, 44, 36)))
        bd.rectangle([82, 216, 100, 252], fill=rgba((84, 60, 44)))
        # snow ground
        bd.rectangle([0, 250, W, H], fill=rgba((226, 232, 246)))
        bd.line([0, 250, W, 250], fill=rgba((250, 252, 255)))
        for x in range(0, W, 7):
            bd.point((x, 262 + (x * 7) % 30), fill=rgba((190, 198, 224)))
        # lamp post
        bd.rectangle([168, 196, 170, 252], fill=rgba((40, 40, 50)))
        bd.rectangle([164, 190, 174, 197], fill=rgba((40, 40, 50)))
        self.fac = outline(b)
        self.snow = [(r.uniform(0, W), r.uniform(0, H), r.uniform(10, 22), r.random()) for _ in range(70)]
        self.smoke = [(r.random(), i % 2) for i in range(10)]

    def frame(self, t):
        img = self.sky.copy()
        d = DR(img)
        r = rng(4)
        for i in range(30):
            x, y = r.randrange(W), r.randrange(0, 110)
            if math.sin(t * 2.4 + i * 1.7) > -0.2:
                d.point((x, y), fill=rgba((220, 224, 255)))
        # smoke puffs from chimneys
        for (p, ch) in self.smoke:
            u = (t * 0.25 + p) % 1
            cx = (49, 137)[ch] + u * 30 + math.sin(u * 6 + p * 9) * 4
            cy = 88 - u * 70
            rr = 3 + u * 8
            d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=rgba((170, 170, 190), int(150 * (1 - u))))
        img.alpha_composite(self.fac)
        # clock hands turning (fast, playful)
        a1 = t * 1.2
        a2 = t * 0.12
        d.line([91, 173, 91 + math.cos(a1) * 10, 173 + math.sin(a1) * 10], fill=rgba((60, 40, 30)))
        d.line([91, 173, 91 + math.cos(a2) * 6, 173 + math.sin(a2) * 6], fill=rgba((60, 40, 30)), width=2)
        # lamp glow flicker
        fl = 0.35 + 0.08 * math.sin(t * 13) * (1 if int(t * 3) % 4 else 0)
        glow(img, 169, 200, 18, (255, 220, 150), fl)
        # door opening
        k = ease((t - 3.3) / 0.8)
        if k > 0:
            d.rectangle([82, 216, 82 + 18 * k, 252], fill=rgba((255, 226, 170)))
            glow(img, 91, 236, 18 * k, (255, 210, 140), 0.3)
        # doctor walks in the snow, leaving footprints
        if t < 2.8:
            x = lerp(-34, 74, ease_out(t / 2.8))
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag')
        else:
            x = 74
            spr, _ = doctor(front='wave' if 2.9 < t < 3.4 else 'down', prop=None if 2.9 < t < 3.4 else 'bag',
                            mouth='smile', blink=(3.6 < t < 3.7))
        for fx in range(-20, int(x) + 10, 9):
            d.rectangle([fx, 253 + (fx // 9) % 2 * 2, fx + 2, 254 + (fx // 9) % 2 * 2], fill=rgba((180, 188, 214)))
        if t < 4.4:
            if t > 3.8:
                fade = clamp((t - 3.8) / 0.6)
                a = np.array(spr).astype(np.float32)
                a[:, :, 3] *= (1 - fade)
                spr = Image.fromarray(a.astype(np.uint8))
            paste(img, spr, x, 252 - 64)
        # falling snow
        for (sx, sy, sp, p) in self.snow:
            yy = (sy + t * sp) % (H + 10) - 5
            xx = (sx + math.sin(t * 1.4 + p * 8) * 5) % W
            d.point((xx, yy), fill=rgba((255, 255, 255)))
            if p > 0.7:
                d.point((xx + 1, yy), fill=rgba((230, 236, 255)))
        # title
        if t < 2.9:
            ti = text_img("DR PIXEL", (255, 255, 255), shadow=(22, 18, 36), scale=3)
            yk = ease_out(t / 0.6)
            ty = int(lerp(-40, 40, yk) - ease((t - 2.3) / 0.6) * 120)
            paste(img, ti, (W - ti.width) // 2, ty)
            if t > 0.6:
                st = text_img("ÉPISODE 15", BRASS, shadow=(22, 18, 36))
                paste(img, st, (W - st.width) // 2, ty + 44)
        caption(img, "UNE USINE SOUS LA NEIGE", 3.0, t, y=24, accent=BRASS)
        img = iris(img, t, 0.6, opening=True)
        if t > self.dur - 0.5:
            img = iris(img, t - (self.dur - 0.5), 0.5, opening=False, cx=91, cy=232)
        return img


# ============================================================ S2 COPPER CORRIDOR (tracking shot)
class E2:
    dur = 6.0
    WORLD = 420

    def __init__(self):
        r = rng(109)
        wd = new(self.WORLD, H, rgba((44, 40, 44)))
        d = ImageDraw.Draw(wd)
        # riveted iron walls
        for x in range(0, self.WORLD, 40):
            d.rectangle([x, 60, x + 38, 236], fill=rgba((62, 58, 62)))
            d.rectangle([x, 60, x + 38, 63], fill=rgba((80, 76, 80)))
            for y in (66, 230):
                for rx in range(x + 4, x + 38, 8):
                    d.point((rx, y), fill=rgba((100, 96, 100)))
        # thick copper pipes along the wall
        for y, wdt in ((84, 6), (98, 4), (214, 5)):
            d.rectangle([0, y, self.WORLD, y + wdt], fill=rgba(COPPER))
            d.line([0, y + 1, self.WORLD, y + 1], fill=rgba(COPPER_L))
            for x in range(10, self.WORLD, 50):
                d.rectangle([x, y - 1, x + 3, y + wdt + 1], fill=rgba(COPPER_D))
        # pressure gauges
        self.gauges = []
        for x in range(30, self.WORLD, 90):
            d.ellipse([x - 7, 120, x + 7, 134], fill=rgba(BRASS_D))
            d.ellipse([x - 5, 122, x + 5, 132], fill=rgba((240, 236, 220)))
            self.gauges.append((x, 127))
        # doors with plates
        for x, lab in ((150, "109-A"), (330, "109-B")):
            d.rectangle([x, 150, x + 34, 236], fill=rgba((92, 86, 80)))
            d.rectangle([x + 3, 153, x + 31, 236], fill=rgba((110, 104, 96)))
            d.ellipse([x + 11, 180, x + 23, 192], fill=rgba(BRASS_D))
            d.rectangle([x + 2, 138, x + 32, 148], fill=rgba((30, 28, 30)))
            wd.alpha_composite(text_img(lab, (255, 210, 120)), (x + 3, 137))
        # floor grating
        d.rectangle([0, 236, self.WORLD, H], fill=rgba((36, 34, 38)))
        for x in range(0, self.WORLD, 6):
            d.line([x, 236, x, 252], fill=rgba((54, 52, 58)))
        d.line([0, 236, self.WORLD, 236], fill=rgba((90, 86, 92)))
        d.rectangle([0, 252, self.WORLD, H], fill=rgba((28, 26, 30)))
        # ceiling lamps
        d.rectangle([0, 0, self.WORLD, 60], fill=rgba((30, 28, 32)))
        self.lamps = list(range(40, self.WORLD, 80))
        self.world = outline(wd)
        self.vents = [(x, r.random()) for x in range(70, self.WORLD, 110)]

    def frame(self, t):
        k = ease(clamp((t - 0.3) / 4.4))
        docx = lerp(20, 300, k)
        cam = clamp(docx - 70, 0, self.WORLD - W)
        img = new(W, H)
        img.alpha_composite(self.world.crop((int(cam), 0, int(cam) + W, H)))
        d = DR(img)
        # lamps (one flickers)
        for i, lx in enumerate(self.lamps):
            x = lx - cam
            on = not (i == 2 and int(t * 7) % 5 == 0)
            d.rectangle([x - 6, 58, x + 6, 62], fill=rgba((255, 236, 180) if on else (80, 70, 60)))
            if on:
                d.polygon([(x - 6, 62), (x + 6, 62), (x + 20, 236), (x - 20, 236)], fill=rgba((255, 230, 170), 22))
        # gauge needles wobble
        for i, (gx, gy) in enumerate(self.gauges):
            a = math.radians(-150 + 60 * math.sin(t * 2 + i) + i * 20)
            d.line([gx - cam, gy, gx - cam + math.cos(a) * 4, gy + math.sin(a) * 4], fill=rgba(P['red']))
        # steam vents puffing
        for (vx, p) in self.vents:
            u = (t * 0.9 + p) % 1
            if u < 0.6:
                for j in range(3):
                    sy = 210 - u * 40 - j * 6
                    rr = 2 + u * 8 + j
                    d.ellipse([vx - cam - rr + j * 3, sy - rr, vx - cam + rr + j * 3, sy + rr],
                              fill=rgba((230, 230, 240), int(120 * (1 - u / 0.6))))
        # guard leads, doctor follows
        walking = 0.3 < t < 4.7
        gx = docx + 34
        g = guard(blink=(2.2 < t < 2.3))
        if walking:
            gb = int(abs(math.sin(t * 7)) * 1.5)
        else:
            gb = 0
        paste(img, g.transpose(FLIP) if t < 4.9 else g, gx - cam, 236 - 59 - gb)
        if walking:
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag', mouth='neutral')
        else:
            spr, _ = doctor(front='down', prop='bag', mouth='smile' if t > 4.9 else 'neutral', blink=(5.2 < t < 5.3))
        paste(img, spr, docx - cam, 236 - 64)
        caption(img, "CELLULE DE RECHERCHE 109-B", 0.5, t, y=24, accent=COPPER_L)
        caption(img, "ENTRÉE SUR AUTORISATION", 3.0, t, y=282, accent=P['red'])
        img = iris(img, t, 0.4, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False, cx=docx - cam + 18, cy=200)
        return img


# ============================================================ S3 MEET SCP-914 (wide)
class E3:
    dur = 6.8

    def __init__(self):
        bg = new(W, H, rgba((40, 34, 36)))
        d = ImageDraw.Draw(bg)
        # tall hall with wooden beams
        for x in range(0, W, 30):
            d.rectangle([x, 0, x + 4, 258], fill=rgba((54, 44, 40)))
        d.rectangle([0, 30, W, 36], fill=rgba(WOOD))
        d.rectangle([0, 36, W, 38], fill=rgba((80, 52, 34)))
        self.bg = bg
        self.mach = outline(machine_layer())
        r = rng(914)
        self.dust = [(r.uniform(0, W), r.uniform(40, 250), r.random()) for _ in range(30)]

    def frame(self, t):
        img = self.bg.copy()
        # camera: slow pull-back reveal (zoomed at start)
        z = lerp(1.5, 1.0, ease(t / 3.0))
        lay = new(W, H)
        draw_gears(lay, t, speed=1.0)
        img.alpha_composite(self.mach)
        img.alpha_composite(lay)
        # re-draw the front parts over gears: panel area untouched since gears are above y<175
        d = DR(img)
        knob(d, 90, 220, 0)
        d.rectangle([86, 236, 94, 250], fill=rgba(BRASS_D))      # key
        d.rectangle([84, 238 + int(math.sin(t * 2) * 1), 96, 241 + int(math.sin(t * 2) * 1)], fill=rgba(BRASS))
        # hanging lamps swinging
        for i, lx in enumerate((50, 130)):
            sw = math.sin(t * 1.4 + i * 2) * 4
            d.line([lx, 38, lx + sw, 52], fill=rgba((30, 30, 30)))
            d.polygon([(lx + sw - 6, 56), (lx + sw + 6, 56), (lx + sw + 3, 50), (lx + sw - 3, 50)], fill=rgba((60, 70, 60)))
            glow(img, lx + sw, 58, 14, (255, 230, 160), 0.25)
        # dust motes
        for (x, y, p) in self.dust:
            yy = y + math.sin(t + p * 6) * 4
            xx = (x + t * 3 * (p - 0.5)) % W
            if math.sin(t * 3 + p * 20) > 0:
                d.point((xx, yy), fill=rgba((255, 230, 180), 160))
        # doctor enters from left, gazes up
        x = lerp(-34, 44, ease_out(clamp((t - 2.6) / 1.4)))
        if t < 4.0:
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag')
        else:
            spr, _ = doctor(front='point' if t < 5.2 else 'clip', prop=None if t < 5.2 else 'clip',
                            mouth='open' if t < 4.8 else 'smile', blink=(5.6 < t < 5.7))
        if t > 2.6:
            paste(img, spr, x, 258 - 64 + 6)
        # guard on the right, standing watch
        g = guard(blink=(3.0 < t < 3.1)).transpose(FLIP)
        paste(img, g, 150, 258 - 59 + 6)
        if z > 1.001:
            cw, ch = int(W / z), int(H / z)
            x0 = int((W - cw) / 2); y0 = int(60)
            img = img.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.NEAREST)
        caption(img, "SCP-914 - CLASSE : SÛR", 0.6, t, y=10, accent=BRASS)
        caption(img, "8 MILLIONS DE PIÈCES", 4.2, t, y=296, accent=COPPER_L)
        img = iris(img, t, 0.4, opening=True)
        if t > self.dur - 0.08:
            img = letterbox_flash(img, 0.7)
        return img


# ============================================================ S4 THE TEST: steel -> screws -> tacks (close-up x2)
class E4:
    dur = 7.6

    def __init__(self):
        e = E3()
        self.bg = e.bg
        self.mach = e.mach

    def frame(self, t):
        img = self.bg.copy()
        lay = new(W, H)
        working = (1.8 < t < 3.2) or (4.6 < t < 6.0)
        draw_gears(lay, t, speed=3.0 if working else 0.4)
        img.alpha_composite(self.mach)
        img.alpha_composite(lay)
        d = DR(img)
        # knob: 1:1 first, then Fine
        st = 0 if t < 4.0 else lerp(0, 1, ease((t - 4.0) / 0.4))
        knob(d, 90, 220, st)
        # key winds (rotates) during working phases
        kr = (t * 8) if working else 0
        kw = abs(math.cos(kr)) * 6 + 1
        d.rectangle([86, 236, 94, 250], fill=rgba(BRASS_D))
        d.rectangle([90 - kw, 238, 90 + kw, 241], fill=rgba(BRASS))
        # steam from tubes while working
        if working:
            for j in range(4):
                u = (t * 1.5 + j / 4) % 1
                for tx in (40, 140):
                    d.ellipse([tx - 3 + u * 6, 150 - u * 20, tx + 3 + u * 10, 156 - u * 20], fill=rgba((230, 230, 240), int(140 * (1 - u))))
        # intake: steel cube placed, then disappears when door shuts (bell)
        cube_in = (t < 1.8) or (3.6 < t < 4.6)
        if cube_in:
            d.rectangle([24, 244, 34, 256], fill=rgba(STEEL))
            d.rectangle([24, 244, 34, 246], fill=rgba((200, 208, 220)))
            d.line([24, 244, 24, 256], fill=rgba(TIN_D))
        # intake door shut while working
        for bx, shut in ((6, working), (124, working)):
            if shut:
                d.rectangle([bx + 8, 204, bx + 44, 256], fill=rgba(TIN_D))
                d.line([bx + 26, 204, bx + 26, 256], fill=rgba((80, 84, 96)))
        # bell ding at start of each run
        for t0 in (1.8, 4.6):
            if t0 < t < t0 + 0.5:
                d.ellipse([60, 196, 66, 202], fill=rgba(BRASS))
                ti = text_img("DING!", (255, 240, 160), shadow=(22, 18, 36))
                paste(img, ti, 44, 186 - (t - t0) * 10)
        # output results
        if 3.2 <= t:
            screws(d, 146, 255, 26, 7, 'screw')
        if 6.0 <= t:
            screws(d, 160, 255, 40, 8, 'tack')
        # doctor: places the cube (clip), then points, then writes
        if t < 1.6:
            spr, _ = doctor(front='cast', mouth='neutral')
        elif t < 3.4:
            spr, _ = doctor(front='down', mouth='neutral', blink=(2.4 < t < 2.5))
        elif t < 4.4:
            spr, _ = doctor(front='point', mouth='open')
        else:
            spr, _ = doctor(front='clip', prop='clip', mouth='smile', blink=(6.6 < t < 6.7))
        paste(img, spr, 42, 258 - 64 + 6)
        view = img.crop((0, 150, 180, 310)).resize((W, H), Image.NEAREST)
        caption(view, "1 KG D'ACIER", 0.3, t, y=16, accent=STEEL)
        caption(view, "RÉGLAGE 1:1 - DES VIS", 3.2, t, y=270, accent=BRASS)
        caption(view, "RÉGLAGE FIN - DES PUNAISES", 6.0, t, y=290, accent=COPPER_L)
        view = iris(view, t, 0.3, opening=True)
        return view


# ============================================================ S5 THE WATCH (portrait close-up + gears burst)
class E5:
    dur = 6.4

    def frame(self, t):
        # radiating copper backdrop with spinning gear silhouettes
        img = dither_grad(W, H, [(0, (70, 40, 30)), (0.5, (120, 70, 40)), (1, (60, 34, 28))], 8)
        d = DR(img)
        for i, (x, y, r) in enumerate(((20, 60, 40), (170, 120, 50), (30, 250, 36), (160, 290, 30))):
            gear(d, x, y, r, 10, t * (0.6 if i % 2 else -0.6), (90, 54, 34), (80, 46, 30))
        if t < 3.2:
            # watch going into the booth (medium): doctor hands a pocket watch
            spr, (hx, hy) = doctor(front='cast', mouth='smile', blink=(1.0 < t < 1.1))
            big = spr.resize((spr.width * 2, spr.height * 2), Image.NEAREST)
            paste(img, big, 30, 150)
            # wristwatch in hand
            wx, wy = 30 + hx * 2 + 2, 150 + hy * 2 - 4
            k = ease((t - 1.4) / 0.8)
            wx = lerp(wx, 190, k)
            d.ellipse([wx - 6, wy - 6, wx + 6, wy + 6], fill=rgba(BRASS))
            d.ellipse([wx - 4, wy - 4, wx + 4, wy + 4], fill=rgba((250, 246, 230)))
            d.line([wx, wy, wx, wy - 3], fill=rgba(OUT[:3]))
            d.line([wx, wy, wx + 2, wy], fill=rgba(OUT[:3]))
            d.rectangle([wx - 2, wy - 12, wx + 2, wy - 6], fill=rgba((80, 50, 34)))
            d.rectangle([wx - 2, wy + 6, wx + 2, wy + 12], fill=rgba((80, 50, 34)))
            caption(img, "SA MONTRE, EN MODE GROSSIER", 0.4, t, y=24, accent=BRASS)
            # knob turning to Coarse icon
            d.ellipse([130, 70, 166, 106], fill=rgba(BRASS_D))
            d.ellipse([133, 73, 163, 103], fill=rgba(BRASS))
            knob(d, 148, 88, lerp(0, -1, ease((t - 0.8) / 0.6)), r=13)
        else:
            u = t - 3.2
            # pieces of the watch rain down
            r = rng(77)
            for i in range(26):
                x0 = r.uniform(10, 170)
                sp = r.uniform(30, 70)
                y = -10 + (u * sp + r.uniform(0, 120)) % 340
                kind = i % 4
                if kind == 0:
                    gear(d, x0, y, 4, 6, u * 3 + i, BRASS, BRASS_D)
                elif kind == 1:
                    d.line([x0, y, x0 + 5, y + 2], fill=rgba(STEEL))
                elif kind == 2:
                    for j in range(4):
                        d.point((x0 + j, y + (j % 2)), fill=rgba((220, 226, 236)))
                else:
                    d.rectangle([x0, y, x0 + 2, y + 2], fill=rgba((255, 120, 120)))
            p = portrait(brow='raise' if u < 1.4 else 'frown', blink=(1.9 < u < 2.0),
                         mouth='open' if u < 1.6 else 'neutral', glint=clamp((u - 0.2) / 0.8) if u < 1.0 else -1,
                         bubble='!' if u < 1.6 else '?')
            shake = (int(u * 18) % 2) * 2 - 1 if u < 0.6 else 0
            paste(img, p, (W - p.width) // 2 + 6 + shake, 120)
            caption(img, "ENTIÈREMENT DÉMONTÉE !", 0.2 + 3.2, t, y=24, accent=P['red'])
            caption(img, "OUPS...", 1.6 + 3.2, t, y=270, accent=BRASS)
        if 3.1 < t < 3.25:
            img = letterbox_flash(img, 0.8)
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False)
        return img


# ============================================================ S6 FORBIDDEN: living subjects (suggest, don't show)
class E6:
    dur = 6.8

    def __init__(self):
        e = E3()
        self.bg = e.bg
        self.mach = e.mach

    def frame(self, t):
        img = self.bg.copy()
        lay = new(W, H)
        draw_gears(lay, t, speed=0.3)
        img.alpha_composite(self.mach)
        img.alpha_composite(lay)
        d = DR(img)
        knob(d, 90, 220, 0)
        # doctor drifts toward the intake booth, curious
        k = ease(clamp((t - 0.4) / 1.6))
        x = lerp(46, 20, k)
        if t < 2.0:
            spr, _ = doctor(phase=(t * 2.2) % 1, mouth='neutral')
            spr = spr.transpose(FLIP)
        elif t < 3.0:
            spr, _ = doctor(front='point', mouth='smile')
            spr = spr.transpose(FLIP)
        else:
            spr, _ = doctor(front='down', mouth='open', bob=-2 if t < 3.2 else 0, blink=(4.6 < t < 4.7))
        # guard steps in: stop!
        gk = ease(clamp((t - 2.6) / 0.6))
        gx = lerp(150, 60, gk)
        alarm = t > 2.8
        # light cut: room goes dark, red alarm lamp rotating
        if alarm:
            dark = new(W, H, rgba((10, 6, 14), 150))
            img.alpha_composite(dark)
            a = t * 6
            for i, lx in enumerate((14, 166)):
                c = abs(math.sin(a + i))
                glow(img, lx, 46, 10 + 14 * c, (255, 40, 40), 0.25 + 0.3 * c)
                d.rectangle([lx - 3, 42, lx + 3, 48], fill=rgba((255, 70, 70)))
            # a vague silhouette shadow behind the intake glass (never shown)
            if int(t * 5) % 3 == 0:
                d.rectangle([14, 204, 50, 256], fill=rgba((0, 0, 0), 120))
        paste(img, spr, x, 258 - 64 + 6)
        g = guard(stop=t > 3.0).transpose(FLIP)
        paste(img, g, gx, 258 - 59 + 6)
        if 3.0 < t < 3.8:
            d.rectangle([gx + 10, 182, gx + 12, 189], fill=rgba(P['red']))
            d.rectangle([gx + 10, 191, gx + 12, 192], fill=rgba(P['red']))
        caption(img, "ET UN PATIENT VIVANT ?", 0.4, t, y=24, accent=COPPER_L)
        caption(img, "TESTS BIOLOGIQUES : STOP !", 3.2, t, y=270, accent=P['red'])
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.5:
            img = iris(img, t - (self.dur - 0.5), 0.5, opening=False, cx=x + 18, cy=230)
        return img


# ============================================================ S7 GOODBYE: in the snow, box of pieces
class E7:
    dur = 7.4

    def __init__(self):
        r = rng(7)
        bg = dither_grad(W, H, [(0, (10, 12, 28)), (0.6, (34, 36, 66)), (1, (60, 58, 90))], 10)
        d = ImageDraw.Draw(bg)
        for i in range(40):
            d.point((r.randrange(W), r.randrange(0, 150)), fill=rgba((210, 214, 255)))
        # moon as a clock face
        d.ellipse([118, 34, 154, 70], fill=rgba((240, 234, 206)))
        for k in range(12):
            a = k * math.pi / 6
            d.point((136 + math.cos(a) * 14, 52 + math.sin(a) * 14), fill=rgba((170, 160, 130)))
        # factory silhouette with lit window
        d.rectangle([0, 150, 120, 250], fill=rgba((26, 22, 34)))
        for i in range(3):
            d.polygon([(i * 40, 150), (i * 40 + 40, 150), (i * 40 + 40, 132)], fill=rgba((26, 22, 34)))
        d.rectangle([30, 120, 38, 150], fill=rgba((26, 22, 34)))
        d.rectangle([0, 250, W, H], fill=rgba((206, 212, 232)))
        d.line([0, 250, W, 250], fill=rgba((240, 244, 255)))
        self.bg = bg
        self.snow = [(r.uniform(0, W), r.uniform(0, H), r.uniform(8, 18), r.random()) for _ in range(60)]

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        # moon clock hands tick
        a = math.floor(t * 2) * math.pi / 15 - math.pi / 2
        d.line([136, 52, 136 + math.cos(a) * 11, 52 + math.sin(a) * 11], fill=rgba((90, 80, 60)))
        d.line([136, 52, 136, 44], fill=rgba((90, 80, 60)))
        # lit window with turning gear silhouette inside
        d.rectangle([60, 190, 90, 218], fill=rgba((255, 196, 110)))
        gear(d, 75, 204, 10, 8, t * 1.5, (120, 70, 40), (150, 90, 50))
        d.line([75, 190, 75, 218], fill=rgba((26, 22, 34)))
        d.line([60, 204, 90, 204], fill=rgba((26, 22, 34)))
        glow(img, 75, 204, 22, (255, 200, 120), 0.2)
        # doctor walks away right, carrying box of screws (clip prop used as box), waves
        if t < 3.0:
            spr, _ = doctor(front='thumb' if int(t * 2.5) % 2 else 'wave', mouth='smile', blink=(1.4 < t < 1.5))
            x = 100
            spr = spr.transpose(FLIP)
        else:
            x = lerp(100, 200, ease((t - 3.0) / 2.4))
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag', mouth='smile')
        paste(img, spr, x, 250 - 64)
        # snow
        for (sx, sy, sp, p) in self.snow:
            yy = (sy + t * sp) % (H + 10) - 5
            xx = (sx + math.sin(t * 1.2 + p * 8) * 4) % W
            d.point((xx, yy), fill=rgba((255, 255, 255)))
        caption(img, "SCP-914 : EN PARFAIT ÉTAT", 0.4, t, y=22, accent=(60, 255, 120))
        if t > 4.4:
            ts = text_img("À SUIVRE...", (255, 255, 255), shadow=(22, 18, 36), scale=2)
            if int((t - 4.4) * 3) % 2 == 0 or t > 5.2:
                paste(img, ts, (W - ts.width) // 2, 96)
        c1 = text_img("SCP-914 : DR GEARS", (60, 56, 80))
        c2 = text_img("SCP WIKI - CC BY-SA 3.0", (60, 56, 80))
        paste(img, c1, (W - c1.width) // 2, 286)
        paste(img, c2, (W - c2.width) // 2, 298)
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.7:
            img = iris(img, t - (self.dur - 0.7), 0.7, opening=False, cx=136, cy=52)
        return img


SCENES = [E1, E2, E3, E4, E5, E6, E7]


META = {
    "title": "Dr Pixel - Épisode 15 : L'horloge géante (SCP-914)",
    "file": "DrPixel-EP015-SCP-914.mp4",
    "voice": "Charon",
    "tiktok_title": "Dr Pixel examine SCP-914",
    "caption": ("Le docteur Pixel ausculte SCP-914, une machine à engrenages qui transforme tout ce qu'on y met... "
                "même sa montre ⚙️ Et toi, tu mettrais quoi dedans ? "
                "#scp #scpfoundation #scp914 #pixelart #animation "
                "· SCP-914 par Dr Gears, scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "Ce soir, sous la neige, le docteur Pixel est appelé dans une drôle d'usine de la Fondation SCP.",
     "say": "Ce soir, sous la neige, le docteur Pixel est appelé dans une drôle d'usine de la Fondation S.C.P."},
    {"text": "Un garde l'escorte jusqu'à la cellule de recherche 109-B. Ici, personne n'entre sans autorisation.",
     "say": "Un garde l'escorte jusqu'à la cellule de recherche cent neuf B. Ici, personne n'entre sans autorisation."},
    {"text": "Son patient du jour, c'est SCP-914, une horloge géante de plusieurs tonnes, classe Sûr, avec plus de huit millions de pièces mobiles.",
     "say": "Son patient du jour, c'est S.C.P. neuf un quatre, une horloge géante de plusieurs tonnes, classe Sûr, avec plus de huit millions de pièces mobiles."},
    {"text": "On pose un objet dans la cabine d'entrée, on choisit un réglage, on remonte la clé, et ding. Un kilo d'acier en réglage un pour un devient des vis. En réglage fin, des punaises."},
    {"text": "Le docteur tente sa chance avec sa montre, en réglage grossier. Elle ressort entièrement démontée. Oups."},
    {"text": "Et un patient vivant dans la cabine ? Strictement interdit. Les archives sont formelles, et personne ne veut savoir ce qui en ressortirait."},
    {"text": "Verdict, machine en parfait état, docteur un peu moins. Abonne-toi pour la prochaine consultation du docteur Pixel."},
]
