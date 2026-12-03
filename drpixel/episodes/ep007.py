"""Dr Pixel - Episode 7: 'Le magasin sans fin' (SCP-3008).
SCP-3008 by Mortos, SCP Wiki, CC BY-SA 3.0."""
import math, random
from PIL import Image, ImageDraw
from lib import *
from chars import doctor, portrait, limb

EUCLID = (240, 170, 40)
SHIRT = (240, 200, 50)
SHIRT_D = (200, 158, 30)
PANTS = (52, 82, 160)
PANTS_D = (36, 58, 120)
BLANK = (226, 210, 192)
BLANK_D = (196, 178, 160)
WOOD = (226, 196, 150)
WOOD_D = (186, 152, 108)
WALL = (232, 228, 220)
FLOOR = (196, 188, 174)
EXITG = (80, 240, 130)
WARM = (255, 214, 140)


# ============================================================ characters
def staff(h=84, phase=0.0, dark=False, arms=0.0):
    """SCP-3008-2: faceless 'employee', exaggerated proportions. Facing left. Feet at bottom."""
    img = new(44, h + 6)
    d = ImageDraw.Draw(img)
    cx = 22
    feet = h + 2
    tall = h > 70
    leg = h * (0.22 if tall else 0.3)
    hip = feet - leg
    torso = h * (0.46 if tall else 0.36)
    sh = hip - torso
    head = h * (0.2 if tall else 0.26)
    sc = lambda c: (24, 22, 34) if dark else c
    s = math.sin(phase * 2 * math.pi)
    # back arm
    al = h * (0.34 if tall else 0.22)
    limb(d, cx + 4, sh + 3, 95 - s * 14 - arms * 50, al, 6, al * 0.9, 4, sc(SHIRT_D))
    # legs
    for hx, a, col in ((cx + 2, 90 + s * 18, PANTS_D), (cx - 2, 90 - s * 18, PANTS)):
        _, (fx, fy) = limb(d, hx, hip, a, leg * 0.5, 0, leg * 0.5, 5, sc(col))
        d.rectangle([fx - 4, fy - 1, fx + 1, fy + 1], fill=rgba(sc((40, 40, 46))))
    # trousers top + shirt body
    d.rectangle([cx - 6, hip - 3, cx + 6, hip + 2], fill=rgba(sc(PANTS)))
    d.rounded_rectangle([cx - 7, sh, cx + 7, hip], radius=3, fill=rgba(sc(SHIRT)))
    d.rectangle([cx + 3, sh + 2, cx + 7, hip], fill=rgba(sc(SHIRT_D)))
    # neck + blank head (no face at all)
    d.rectangle([cx - 2, sh - 3, cx + 2, sh + 1], fill=rgba(sc(BLANK_D)))
    d.ellipse([cx - 7, sh - 3 - head, cx + 7, sh - 1], fill=rgba(sc(BLANK)))
    d.ellipse([cx + 1, sh - 1 - head, cx + 7, sh - 3], fill=rgba(sc(BLANK_D)))
    # front arm (very long)
    limb(d, cx - 4, sh + 3, 85 + s * 14 + arms * 70, al, -6, al * 0.9, 4, sc(SHIRT))
    out = outline(img, rgba((60, 54, 74)) if dark else OUT)
    return out


def survivor(shirt=(90, 150, 220), hair=(70, 44, 34), wave=False, blink=False, skin=(214, 160, 120)):
    img = new(26, 44)
    d = ImageDraw.Draw(img)
    for hx in (10, 15):
        d.rectangle([hx - 2, 30, hx + 1, 41], fill=rgba((70, 70, 90)))
    d.rounded_rectangle([5, 17, 20, 32], radius=3, fill=rgba(shirt))
    if wave:
        limb(d, 19, 20, -60, 6, -30, 6, 3, shirt)
    else:
        limb(d, 19, 20, 90, 6, 0, 6, 3, shirt)
    limb(d, 6, 20, 95, 6, 0, 6, 3, shirt)
    d.rectangle([11, 14, 14, 17], fill=rgba(skin))
    d.rounded_rectangle([6, 3, 19, 15], radius=4, fill=rgba(skin))
    d.rounded_rectangle([5, 1, 19, 6], radius=3, fill=rgba(hair))
    ey = 8
    if blink:
        d.line([14, ey + 1, 15, ey + 1], fill=rgba(OUT[:3]))
    else:
        d.rectangle([15, ey, 15, ey + 1], fill=rgba(OUT[:3]))
        d.rectangle([11, ey, 11, ey + 1], fill=rgba(OUT[:3]))
    d.line([12, 12, 15, 12], fill=rgba((150, 60, 60)))
    return outline(img)


# ============================================================ furniture helpers
def bookcase(d, x, yf, w=26, h=56, seed=0, dim=1.0):
    r = rng(seed)
    f = lambda c: tuple(int(v * dim) for v in c)
    d.rectangle([x, yf - h, x + w, yf], fill=rgba(f(WOOD)))
    for sy in range(int(yf - h + 3), int(yf - 2), 12):
        d.rectangle([x + 2, sy, x + w - 2, sy + 9], fill=rgba(f((150, 120, 90))))
        bx = x + 2
        while bx < x + w - 4:
            bw = r.randint(2, 4)
            bh = r.randint(5, 9)
            col = r.choice([(200, 70, 70), (70, 120, 200), (90, 170, 110), (230, 200, 90), (180, 120, 200), (240, 240, 230)])
            d.rectangle([bx, sy + 9 - bh, bx + bw - 1, sy + 9], fill=rgba(f(col)))
            bx += bw + r.randint(0, 1)
        d.rectangle([x + 1, sy + 9, x + w - 1, sy + 11], fill=rgba(f(WOOD_D)))


def sofa(d, x, yf, w=46, col=(120, 150, 110), dim=1.0):
    f = lambda c: tuple(int(v * dim) for v in c)
    dk = tuple(int(c * 0.75) for c in col)
    d.rounded_rectangle([x, yf - 26, x + w, yf - 10], radius=4, fill=rgba(f(dk)))
    d.rectangle([x + 2, yf - 14, x + w - 2, yf - 4], fill=rgba(f(col)))
    d.rounded_rectangle([x - 3, yf - 18, x + 5, yf - 3], radius=2, fill=rgba(f(dk)))
    d.rounded_rectangle([x + w - 5, yf - 18, x + w + 3, yf - 3], radius=2, fill=rgba(f(dk)))
    d.line([x + w // 2, yf - 14, x + w // 2, yf - 5], fill=rgba(f(dk)))
    for lx in (x + 1, x + w - 3):
        d.rectangle([lx, yf - 3, lx + 2, yf], fill=rgba(f((60, 50, 40))))


def floorlamp(d, x, yf, h=52, dim=1.0, col=(250, 240, 210)):
    f = lambda c: tuple(int(v * dim) for v in c)
    d.rectangle([x - 4, yf - 2, x + 4, yf], fill=rgba(f((60, 60, 70))))
    d.line([x, yf - 2, x, yf - h + 8], fill=rgba(f((80, 80, 90))))
    d.polygon([(x - 5, yf - h), (x + 5, yf - h), (x + 8, yf - h + 10), (x - 8, yf - h + 10)], fill=rgba(f(col)))


def bed(d, x, yf, w=52, col=(140, 170, 220), dim=1.0):
    f = lambda c: tuple(int(v * dim) for v in c)
    d.rectangle([x, yf - 30, x + 6, yf], fill=rgba(f(WOOD_D)))
    d.rectangle([x + 6, yf - 14, x + w, yf - 4], fill=rgba(f(WOOD)))
    d.rectangle([x + 6, yf - 18, x + w, yf - 13], fill=rgba(f((248, 248, 244))))
    d.rectangle([x + 18, yf - 19, x + w, yf - 11], fill=rgba(f(col)))
    d.rounded_rectangle([x + 7, yf - 22, x + 17, yf - 16], radius=2, fill=rgba(f((255, 255, 255))))
    d.rectangle([x + w - 2, yf - 6, x + w, yf], fill=rgba(f(WOOD_D)))


def table(d, x, yf, w=34, dim=1.0):
    f = lambda c: tuple(int(v * dim) for v in c)
    d.rectangle([x, yf - 18, x + w, yf - 15], fill=rgba(f(WOOD)))
    for lx in (x + 2, x + w - 4):
        d.rectangle([lx, yf - 15, lx + 2, yf], fill=rgba(f(WOOD_D)))
    for cx2 in (x - 8, x + w + 3):  # chairs
        d.rectangle([cx2, yf - 11, cx2 + 6, yf - 9], fill=rgba(f(WOOD)))
        d.line([cx2 + (0 if cx2 < x else 6), yf - 24, cx2 + (0 if cx2 < x else 6), yf], fill=rgba(f(WOOD_D)), width=2)
        d.line([cx2 + (6 if cx2 < x else 0), yf - 9, cx2 + (6 if cx2 < x else 0), yf], fill=rgba(f(WOOD_D)))
    d.ellipse([x + 12, yf - 24, x + 20, yf - 18], fill=rgba(f((240, 120, 100))))


def wardrobe(d, x, yf, w=30, h=66, dim=1.0):
    f = lambda c: tuple(int(v * dim) for v in c)
    d.rectangle([x, yf - h, x + w, yf], fill=rgba(f((244, 244, 240))))
    d.line([x + w // 2, yf - h + 2, x + w // 2, yf - 2], fill=rgba(f((190, 190, 196))))
    d.rectangle([x + w // 2 - 3, yf - h // 2 - 3, x + w // 2 - 2, yf - h // 2 + 3], fill=rgba(f((150, 150, 160))))
    d.rectangle([x + w // 2 + 2, yf - h // 2 - 3, x + w // 2 + 3, yf - h // 2 + 3], fill=rgba(f((150, 150, 160))))


def tag(d, x, y):
    d.rectangle([x, y, x + 8, y + 5], fill=rgba((255, 255, 255)))
    d.rectangle([x + 1, y + 1, x + 7, y + 2], fill=rgba((226, 58, 70)))


def furniture_row(d, x0, x1, yf, seed, dim=1.0):
    r = rng(seed)
    x = x0
    i = 0
    while x < x1:
        k = r.choice(['book', 'sofa', 'lamp', 'bed', 'table', 'ward', 'book'])
        if k == 'book':
            bookcase(d, x, yf, seed=seed * 31 + i, dim=dim); x += 30
        elif k == 'sofa':
            sofa(d, x + 4, yf, col=r.choice([(120, 150, 110), (190, 110, 100), (110, 130, 170)]), dim=dim); x += 56
            if dim == 1.0:
                tag(d, x - 34, yf - 34)
        elif k == 'lamp':
            floorlamp(d, x + 8, yf, dim=dim); x += 20
        elif k == 'bed':
            bed(d, x, yf, col=r.choice([(140, 170, 220), (230, 160, 170), (170, 210, 160)]), dim=dim); x += 60
        elif k == 'table':
            table(d, x + 10, yf, dim=dim); x += 56
        else:
            wardrobe(d, x, yf, dim=dim); x += 34
        i += 1


def hanging_sign(img, x, y, txt, t, col=(40, 40, 50), bg=(250, 250, 246), sway=1.0):
    ti = text_img(txt, col)
    w = ti.width + 8
    dx = math.sin(t * 1.3 + x * 0.05) * sway
    d = DR(img)
    d.line([x + 4, 0, x + 4 + dx, y], fill=rgba((70, 70, 80)))
    d.line([x + w - 4, 0, x + w - 4 + dx, y], fill=rgba((70, 70, 80)))
    d.rectangle([x + dx - 1, y - 1, x + w + dx, y + 12], fill=rgba(OUT[:3]))
    d.rectangle([x + dx, y, x + w - 1 + dx, y + 11], fill=rgba(bg))
    paste(img, ti, x + 4 + dx, y - 1)


def ceiling(d, x0, x1, t, on=1.0, seed=0, flick=True):
    d.rectangle([x0, 0, x1, 40], fill=rgba((86, 88, 98)))
    for x in range(int(x0), int(x1), 12):
        d.line([x, 0, x, 40], fill=rgba((78, 80, 90)))
    d.rectangle([x0, 36, x1, 40], fill=rgba((110, 112, 124)))


# ============================================================ S1 RETAIL PARK AT DUSK (wide)
class E1:
    dur = 7.0

    def __init__(self):
        r = rng(70)
        sky = dither_grad(W, H, [(0, (40, 34, 80)), (0.3, (120, 80, 120)), (0.55, (240, 140, 100)), (0.75, (250, 190, 130)), (1, (250, 200, 150))], 12)
        d = DR(sky)
        # distant hills + city
        pts = [(0, 140)] + [(x, 118 + r.randint(-8, 8)) for x in range(0, W + 15, 15)] + [(W, 160), (0, 160)]
        d.polygon(pts, fill=rgba((90, 70, 110)))
        self.sky = sky
        b = new(W, H)
        bd = ImageDraw.Draw(b)
        # big box store
        bd.rectangle([8, 128, 172, 250], fill=rgba((196, 188, 172)))
        bd.rectangle([8, 128, 172, 134], fill=rgba((150, 142, 130)))
        for x in range(14, 172, 10):
            bd.line([x, 136, x, 248], fill=rgba((184, 176, 160)))
        bd.rectangle([8, 236, 172, 250], fill=rgba((150, 142, 130)))
        # sign panel
        bd.rectangle([42, 140, 138, 166], fill=rgba((44, 42, 54)))
        b.alpha_composite(text_img("MEUBLES", (250, 230, 200), scale=2), (49, 143))
        # entrance canopy + glass doors frame
        bd.rectangle([62, 192, 118, 198], fill=rgba((120, 114, 104)))
        bd.rectangle([66, 198, 114, 250], fill=rgba((60, 60, 70)))
        # foundation guard booth + barrier
        bd.rectangle([138, 222, 160, 250], fill=rgba((90, 96, 112)))
        bd.rectangle([141, 226, 157, 236], fill=rgba((255, 230, 170)))
        bd.rectangle([136, 218, 162, 222], fill=rgba((60, 64, 78)))
        # roadwork sign
        bd.rectangle([18, 216, 50, 230], fill=rgba((240, 140, 40)))
        b.alpha_composite(text_img("DÉVIÉ", (30, 30, 30)), (20, 217))
        bd.rectangle([32, 230, 35, 250], fill=rgba((90, 90, 100)))
        self.store = outline(b)
        # parking lot
        p = new(W, H)
        pd = ImageDraw.Draw(p)
        pd.rectangle([0, 250, W, H], fill=rgba((70, 70, 82)))
        for x in range(-10, W + 20, 26):
            pd.line([x, 266, x + 14, 316], fill=rgba((200, 200, 210)))
        pd.line([0, 262, W, 262], fill=rgba((200, 200, 210)))
        self.lot = p
        self.leaves = [(r.uniform(0, W), r.uniform(250, 320), r.random()) for _ in range(10)]

    def frame(self, t):
        img = self.sky.copy()
        d = DR(img)
        r = rng(4)
        for i in range(18):
            x, y = r.randrange(W), r.randrange(0, 80)
            if math.sin(t * 2.4 + i * 1.7) > 0.2:
                d.point((x, y), fill=rgba((255, 240, 255)))
        img.alpha_composite(self.lot)
        img.alpha_composite(self.store)
        d = DR(img)
        # glowing interior through glass doors
        k = ease((t - 3.0) / 0.8)
        gap = 12 * k
        d.rectangle([68, 200, 112, 250], fill=rgba((255, 236, 190)))
        glow(img, 90, 226, 18 + 16 * k, WARM, 0.3)
        for side in (-1, 1):
            x0 = 90 + side * gap
            x1 = 90 + side * (gap + 22)
            a, b2 = min(x0, x1), max(x0, x1)
            d.rectangle([a, 200, b2, 250], fill=rgba((170, 210, 230), 170))
            d.line([b2 if side < 0 else a, 200, b2 if side < 0 else a, 250], fill=rgba((80, 90, 110)))
        # sign flicker
        if 1.0 < t % 4.0 < 1.1:
            d.rectangle([42, 140, 138, 166], fill=rgba((20, 20, 28), 140))
        # lamp posts glowing
        for lx in (4, 176):
            d.rectangle([lx - 1, 200, lx + 1, 290], fill=rgba((60, 60, 70)))
            glow(img, lx, 200, 12 + math.sin(t * 6 + lx) * 1.5, (255, 220, 150), 0.35)
            d.rectangle([lx - 3, 198, lx + 3, 201], fill=rgba((255, 240, 200)))
        # booth light blink
        if int(t * 2) % 2:
            glow(img, 149, 216, 5, (255, 70, 70), 0.6)
            d.point((149, 216), fill=rgba((255, 100, 100)))
        # shopping cart rolling in the wind
        cx = (20 + t * 9) % (W + 40) - 20
        cy = 300
        d.rectangle([cx, cy - 12, cx + 16, cy - 4], outline=rgba((200, 200, 210)))
        for gx in range(int(cx) + 4, int(cx) + 16, 4):
            d.line([gx, cy - 12, gx, cy - 4], fill=rgba((170, 170, 180)))
        d.line([cx + 16, cy - 12, cx + 20, cy - 16], fill=rgba((200, 200, 210)))
        d.ellipse([cx + 1, cy - 3, cx + 4, cy], fill=rgba((30, 30, 30)))
        d.ellipse([cx + 12, cy - 3, cx + 15, cy], fill=rgba((30, 30, 30)))
        # doctor walks to the doors, then into the light
        if t < 3.0:
            x = lerp(-34, 72, ease_out(t / 3.0))
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag')
        else:
            x = 72
            spr, _ = doctor(front='down', prop='bag', mouth='smile', blink=(3.2 < t < 3.3))
            fade = clamp((t - 3.9) / 0.7)
            if fade > 0:
                a = np.array(spr).astype(np.float32)
                a[:, :, :3] = a[:, :, :3] * (1 - fade) + np.array(WARM) * fade
                a[:, :, 3] *= (1 - fade * fade)
                spr = Image.fromarray(a.astype(np.uint8))
        if t < 4.6:
            paste(img, spr, x, 250 - 64)
        # leaves blowing
        for (fx, fy, p) in self.leaves:
            xx = (fx + t * 18 + p * 30) % (W + 10) - 5
            yy = fy + math.sin(t * 3 + p * 9) * 3
            d.rectangle([xx, yy, xx + 1, yy], fill=rgba((200, 120, 60)))
        # title
        if t < 2.8:
            ti = text_img("DR PIXEL", (255, 255, 255), shadow=(22, 18, 36), scale=3)
            yk = ease_out(t / 0.6)
            ty = int(lerp(-40, 52, yk) - ease((t - 2.2) / 0.6) * 120)
            paste(img, ti, (W - ti.width) // 2, ty)
            if t > 0.6:
                st = text_img("ÉPISODE 7", EUCLID, shadow=(22, 18, 36))
                paste(img, st, (W - st.width) // 2, ty + 44)
        caption(img, "SITE-## - ACCÈS CONTRÔLÉ", 3.0, t, y=24, accent=EUCLID)
        img = iris(img, t, 0.6, opening=True)
        if t > self.dur - 0.5:
            img = iris(img, t - (self.dur - 0.5), 0.5, opening=False, cx=90, cy=222)
        return img


# ============================================================ S2 SHOWROOM TRAVELLING
class E2:
    dur = 8.0
    WW = 660

    def __init__(self):
        w = new(self.WW, H, rgba(WALL))
        d = DR(w)
        for x in range(0, self.WW, 22):
            d.line([x, 40, x, 250], fill=rgba((222, 218, 210)))
        d.rectangle([0, 250, self.WW, H], fill=rgba(FLOOR))
        for x in range(0, self.WW, 16):
            d.line([x, 250, x - 10, H], fill=rgba((184, 176, 162)))
        d.line([0, 250, self.WW, 250], fill=rgba((150, 142, 130)))
        # painted path arrows on the floor
        for x in range(30, self.WW, 70):
            d.polygon([(x, 282), (x + 14, 282), (x + 14, 278), (x + 22, 285), (x + 14, 292), (x + 14, 288), (x, 288)],
                      fill=rgba((250, 250, 250)))
        f = new(self.WW, H)
        fd = ImageDraw.Draw(f)
        furniture_row(fd, 10, self.WW - 20, 250, seed=7)
        self.world = w
        self.world.alpha_composite(outline(f))
        ImageDraw.Draw(self.world).rectangle([0, 0, self.WW, 40], fill=(86, 88, 98, 255))
        self.signs = [(40, "SALONS"), (200, "CHAMBRES"), (370, "CUISINES"), (530, "RANGEMENT")]
        r = rng(3)
        self.motes = [(r.uniform(0, W), r.uniform(40, 250), r.random()) for _ in range(16)]

    def frame(self, t):
        mv = max(0.5, self.dur - 2.4)
        k = ease(min(t / mv, 1))
        cam = lerp(0, self.WW - W, k)
        img = self.world.crop((int(cam), 0, int(cam) + W, H))
        d = DR(img)
        # fluorescent tubes (parallax with world)
        for x in range(0, self.WW, 40):
            sx = x - cam
            if -20 < sx < W + 20:
                on = not (x == 120 and int(t * 7) % 5 == 0)
                d.rectangle([sx, 30, sx + 22, 33], fill=rgba((255, 255, 240) if on else (150, 150, 150)))
                if on:
                    d.polygon([(sx, 34), (sx + 22, 34), (sx + 30, 60), (sx - 8, 60)], fill=rgba((255, 255, 230), 22))
        for (x, txt) in self.signs:
            sx = x - cam
            if -80 < sx < W + 10:
                hanging_sign(img, sx, 58, txt, t)
        d = DR(img)
        for (mx, my, p) in self.motes:
            xx = (mx + math.sin(t + p * 7) * 6) % W
            yy = (my + t * 4 + p * 30) % 210 + 40
            d.point((xx, yy), fill=rgba((255, 255, 255), 150))
        moving = k < 0.995
        if moving:
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag', mouth='smile' if t < 3 else 'neutral')
            paste(img, spr, 66, 250 - 64)
        else:
            tt = t - mv
            spr, _ = doctor(front='down', prop='bag', mouth='open', blink=(0.6 < tt < 0.7))
            if tt > 0.3:
                spr = spr.transpose(FLIP)  # looks back: the way in is gone
            paste(img, spr, 66, 250 - 64)
            if tt > 0.5:
                q = text_img("?", (255, 255, 255), shadow=(22, 18, 36), scale=2)
                paste(img, q, 76, 160 - int(abs(math.sin(t * 5)) * 3))
        caption(img, "SCP-3008 - CLASSE : EUCLIDE", 0.5, t, y=96, accent=EUCLID)
        caption(img, "LA SORTIE A DISPARU !", mv + 0.4, t, y=292, accent=(226, 58, 70))
        img = iris(img, t, 0.4, opening=True)
        if t > self.dur - 0.08:
            img = letterbox_flash(img, 0.7)
        return img


# ============================================================ S3 ON TOP OF A STOCK RACK: endless store (wide)
class E3:
    dur = 7.6
    YH = 112

    def __init__(self):
        bg = dither_grad(W, H, [(0, (70, 72, 84)), (0.34, (150, 150, 156)), (0.35, (206, 200, 190)), (1, (176, 168, 154))], 12)
        d = DR(bg)
        yh = self.YH
        haze = (206, 200, 190)
        # ceiling light rows converging
        for lx in (-3.0, -1.0, 1.0, 3.0):
            for dd in range(2, 40, 2):
                z = 1.0 / dd
                x = 90 + lx * 140 * z
                y = yh - 90 * z
                wl = max(1, 10 * z)
                d.rectangle([x - wl, y, x + wl, y + max(1, 2 * z)], fill=rgba(mix((255, 255, 235), (160, 160, 160), 1 - z)))
        # shelving islands receding to the horizon
        items = []
        r = rng(11)
        for dd10 in range(14, 400, 9):
            dd = dd10 / 10
            for lx in (-5.2, -3.4, -1.6, 1.6, 3.4, 5.2):
                items.append((dd, lx + r.uniform(-0.2, 0.2), r.random()))
        items.sort(key=lambda a: -a[0])
        for dd, lx, p in items:
            z = 1.0 / dd
            yb = yh + 140 * z
            hh = (60 + 30 * p) * z
            ww = 70 * z
            x = 90 + lx * 140 * z - ww / 2
            if x > W or x + ww < 0:
                continue
            fog = clamp(1 - z * 2.6) * 0.75
            col = mix(WOOD if p < 0.6 else (244, 244, 240), haze, fog)
            d.rectangle([x, yb - hh, x + ww, yb], fill=rgba(col))
            if hh > 6:
                for sy in range(int(yb - hh + 2), int(yb), max(2, int(14 * z))):
                    d.line([x + 1, sy, x + ww - 1, sy], fill=rgba(mix((150, 120, 90), haze, fog)))
            if ww > 4:
                for j in range(int(ww // 3)):
                    if r.random() < 0.5:
                        c = r.choice([(200, 70, 70), (70, 120, 200), (90, 170, 110), (230, 200, 90)])
                        d.point((x + 1 + j * 3, yb - hh * r.random()), fill=rgba(mix(c, haze, fog)))
        self.bg = bg
        # foreground pallet rack + ladder
        f = new(W, H)
        fd = ImageDraw.Draw(f)
        for ux in (0, 44):
            fd.rectangle([ux, 112, ux + 5, H], fill=rgba((70, 110, 180)))
        for by in (112, 176, 240, 304):
            fd.rectangle([0, by, 49, by + 5], fill=rgba((240, 130, 40)))
        for i, by in enumerate((176, 240, 304)):
            for bx in range(6, 42, 13):
                fd.rectangle([bx, by - 26, bx + 11, by - 1], fill=rgba((190, 160, 110)))
                fd.line([bx, by - 14, bx + 11, by - 14], fill=rgba((150, 120, 80)))
        # ladder
        for lx in (52, 62):
            fd.rectangle([lx, 104, lx + 2, H], fill=rgba((200, 200, 210)))
        for ly in range(110, H, 10):
            fd.rectangle([52, ly, 64, ly + 1], fill=rgba((170, 170, 184)))
        self.rack = outline(f)

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        yh = self.YH
        # tiny faceless staff wandering far away
        for i, (dd, sp, ph) in enumerate(((7.0, 5, 0.0), (12.0, -3, 0.5))):
            z = 1 / dd
            x = (110 + i * 30 + t * sp) % 140 + 30
            yb = yh + 140 * z
            hh = 30 * z
            d.rectangle([x, yb - hh * 0.5, x + 3 * z * 4, yb - hh * 0.2], fill=rgba(mix(SHIRT, (206, 200, 190), 0.3)))
            d.rectangle([x, yb - hh * 0.2, x + 3 * z * 4, yb], fill=rgba(mix(PANTS, (206, 200, 190), 0.3)))
            d.rectangle([x, yb - hh * 0.75, x + 3 * z * 4, yb - hh * 0.5], fill=rgba(mix(BLANK, (206, 200, 190), 0.3)))
        # flickering far lights
        if int(t * 5) % 7 == 0:
            d.rectangle([120, 100, 124, 101], fill=rgba((255, 255, 240)))
        img.alpha_composite(self.rack)
        d = DR(img)
        # doctor climbs the ladder then stands on top of the rack
        if t < 2.4:
            k = ease(t / 2.4)
            fy = lerp(330, 112, k)
            step = int(t * 4) % 2
            spr, _ = doctor(front='stretch' if step else 'cast', back='stretch' if not step else 'down', prop=None)
            paste(img, spr, 44, fy - 64)
        else:
            x = lerp(44, 16, ease((t - 2.4) / 0.6))
            if t < 3.0:
                spr, _ = doctor(phase=(t * 2.2) % 1)
                spr = spr.transpose(FLIP)
                paste(img, spr, x - 2, 112 - 64)
            else:
                spr, _ = doctor(front='point' if t > 3.6 else 'down', mouth='open' if t > 3.6 else 'neutral',
                                blink=(4.8 < t < 4.9))
                paste(img, spr, 16, 112 - 64)
        # dust in the light
        r = rng(5)
        for i in range(14):
            x = (r.uniform(0, W) + t * 3) % W
            y = (r.uniform(40, 300) + math.sin(t + i) * 4)
            d.point((x, y), fill=rgba((255, 255, 240), 120))
        caption(img, "PLUS DE 10 KM CARRÉS", 3.2, t, y=24, accent=EUCLID)
        caption(img, "ET PEUT-ÊTRE INFINI...", 4.8, t, y=286, accent=(170, 200, 255))
        img = iris(img, t, 0.4, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False, cx=34, cy=80)
        return img


# ============================================================ S4 THE STAFF (wide, then close x2)
class E4:
    dur = 8.0

    def __init__(self):
        bg = new(W, H, rgba((226, 230, 222)))
        d = DR(bg)
        # kitchen display: tiles + counters
        for x in range(0, W, 10):
            for y in range(120, 200, 10):
                d.rectangle([x + 1, y + 1, x + 9, y + 9], fill=rgba((240, 244, 238)))
        d.rectangle([0, 200, W, 236], fill=rgba((250, 250, 246)))
        for x in range(0, W, 30):
            d.rectangle([x + 2, 204, x + 28, 232], fill=rgba((214, 222, 214)))
            d.rectangle([x + 13, 210, x + 17, 212], fill=rgba((150, 150, 160)))
        d.rectangle([0, 196, W, 200], fill=rgba(WOOD))
        d.rectangle([100, 70, 160, 112], fill=rgba((240, 240, 236)))  # cabinets
        d.line([130, 70, 130, 112], fill=rgba((200, 200, 200)))
        d.rectangle([0, 236, W, H], fill=rgba(FLOOR))
        d.line([0, 236, W, 236], fill=rgba((150, 142, 130)))
        d.rectangle([0, 0, W, 40], fill=rgba((86, 88, 98)))
        self.bg = outline(bg)
        sf = new(W, H)
        sofa(ImageDraw.Draw(sf), 26, 258, w=50, col=(190, 110, 100))
        self.sofa = outline(sf)

    def scene(self, t):
        img = self.bg.copy()
        d = DR(img)
        for x in (20, 80, 140):
            d.rectangle([x, 32, x + 22, 35], fill=rgba((255, 255, 240)))
        hanging_sign(img, 104, 50, "CUISINES", t)
        # tall staff walks right -> left (ignores everything)
        tx = lerp(200, -50, clamp((t - 0.4) / 6.6))
        s1 = staff(84, phase=(t * 0.9) % 1)
        paste(img, s1, tx - 22, 238 - s1.height + 3)
        # short staff follows later
        sx = lerp(220, -40, clamp((t - 3.6) / 5.0))
        s2 = staff(44, phase=(t * 1.4) % 1)
        paste(img, s2, sx - 22, 238 - s2.height + 3)
        # doctor hides behind the sofa, peeks, waves
        if t < 2.6:
            spr, _ = doctor(front='down', mouth='neutral', bob=6, blink=(1.0 < t < 1.1))
        elif t < 4.6:
            spr, _ = doctor(front='wave', mouth='smile', bob=0)
        else:
            spr, _ = doctor(front='clip', prop='clip', mouth='neutral', bob=2, blink=(5.6 < t < 5.7))
        paste(img, spr, 34, 254 - 64)
        img.alpha_composite(self.sofa)
        if 2.6 < t < 4.6 and int(t * 3) % 2:
            hi = text_img("BONJOUR ?", (40, 40, 60), shadow=(255, 255, 255))
            paste(img, hi, 54, 168)
        return img

    def frame(self, t):
        img = self.scene(t)
        if t < 2.4:
            caption(img, "SCP-3008-2 : LE PERSONNEL", 0.5, t, y=24, accent=SHIRT)
            out = img
        else:
            out = img.crop((10, 130, 100, 290)).resize((W, H), Image.NEAREST)
            caption(out, "AUCUN VISAGE", 2.6, t, y=24, accent=SHIRT)
            caption(out, "LE JOUR, ILS T'IGNORENT", 4.4, t, y=288, accent=PANTS)
            if 2.4 < t < 2.5:
                out = letterbox_flash(out, 0.6)
        out = iris(out, t, 0.4, opening=True)
        if t > self.dur - 0.4:
            out = iris(out, t - (self.dur - 0.4), 0.4, opening=False, cx=90, cy=150)
        return out


# ============================================================ S5 PORTRAIT: 22:00, lights out
class E5:
    dur = 6.6

    def __init__(self):
        b = new(W, H, rgba(WALL))
        d = DR(b)
        for x in range(0, W, 22):
            d.line([x, 40, x, 218], fill=rgba((222, 218, 210)))
        bookcase(d, 128, 218, w=40, h=110, seed=4)
        d.rectangle([0, 0, W, 40], fill=rgba((86, 88, 98)))
        self.bg = outline(b)

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        # wall clock
        d.rectangle([20, 52, 76, 72], fill=rgba((30, 32, 40)))
        tm = "22:00" if t > 2.2 else "21:59"
        col = (255, 90, 80) if t > 2.2 else (120, 255, 150)
        if t < 2.2 or int(t * 4) % 2:
            img.alpha_composite(text_img(tm, col), (33, 56))
        # three tube lights that go out one by one
        outs = [2.5, 2.75, 3.0]
        for i, x in enumerate((14, 80, 146)):
            on = t < outs[i]
            d.rectangle([x, 30, x + 22, 33], fill=rgba((255, 255, 240) if on else (70, 70, 80)))
        k = ease_out(t / 0.35)
        brow, bubble, mouth = 'neutral', None, 'neutral'
        if 1.2 < t < 2.5:
            brow, bubble = 'raise', '?'
        elif t >= 2.5:
            brow, bubble, mouth = 'frown', '!', 'open'
        glint = clamp((t - 0.4) / 0.45) if 0.4 < t < 0.85 else -1
        pt = portrait(brow=brow, blink=(0.25 < t < 0.33 or 1.9 < t < 1.98), mouth=mouth, glint=glint, bubble=bubble)
        shake = (int(t * 30) % 2) * 2 - 1 if 2.5 < t < 2.8 else 0
        px = lerp(-130, 12, k) + shake
        paste(img, pt, px, 106)
        # darkness falls
        dark = 0.32 * (t > 2.5) + 0.3 * (t > 2.75) + 0.28 * (t > 3.0)
        if dark > 0:
            lay = new(W, 218, rgba((6, 6, 14), int(255 * dark)))
            img.alpha_composite(lay)
            d = DR(img)
            if t > 3.0:
                # only the glasses still catch a little light
                for gx in (46, 62):
                    d.rectangle([px + gx + 3, 106 + 38, px + gx + 5, 106 + 39], fill=rgba((200, 230, 255)))
                # something pale is standing in the dark, far away
                fa = int(90 * clamp((t - 3.6) / 1.2))
                if fa > 0:
                    for (ox, oy, s) in ((150, 120, 1.0), (128, 140, 0.7)):
                        d.ellipse([ox - 5 * s, oy - 7 * s, ox + 5 * s, oy + 7 * s], fill=rgba(BLANK, fa))
        if 2.5 < t < 3.3:
            sfx = text_img("CLONC !", (255, 255, 255), shadow=(22, 18, 36), scale=2)
            paste(img, sfx, 92, 80 + int((t - 2.5) * 10))
        d = DR(img)
        d.rectangle([0, 218, W, H], fill=rgba((22, 18, 36)))
        d.rectangle([0, 218, W, 220], fill=rgba(EUCLID))
        img.alpha_composite(text_img("DR PIXEL", (255, 200, 90)), (10, 228))
        caption(img, "22H00 : FERMETURE", 0.6, t, y=252, accent=EUCLID, box=(40, 34, 64))
        caption(img, "LES LUMIÈRES S'ÉTEIGNENT", 2.6, t, y=280, accent=(226, 58, 70), box=(40, 34, 64))
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False, cx=60, cy=150)
        return img


# ============================================================ S6 NIGHT CHASE to the survivors' town (travelling)
class E6:
    dur = 8.6
    WW = 520

    def __init__(self):
        w = new(self.WW, H, rgba((18, 20, 34)))
        d = DR(w)
        for x in range(0, self.WW, 22):
            d.line([x, 40, x, 250], fill=rgba((24, 26, 42)))
        d.rectangle([0, 250, self.WW, H], fill=rgba((30, 30, 44)))
        d.line([0, 250, self.WW, 250], fill=rgba((44, 44, 62)))
        f = new(self.WW, H)
        furniture_row(ImageDraw.Draw(f), 0, 420, 250, seed=19, dim=0.28)
        w.alpha_composite(outline(f, rgba((8, 8, 16))))
        # the town: wall made of stacked furniture
        t2 = new(self.WW, H)
        td = ImageDraw.Draw(t2)
        r = rng(8)
        x = 428
        while x < self.WW:
            if 466 <= x < 504:
                x = 504
                continue
            for y in range(250, 150, -20):
                ww = min(r.randint(14, 24), (466 - x) if x < 466 else 999)
                col = r.choice([WOOD, (244, 244, 240), (140, 170, 220), (190, 110, 100), WOOD_D])
                td.rectangle([x, y - 19, x + ww - 1, y], fill=rgba(col))
                td.line([x + 1, y - 10, x + ww - 2, y - 10], fill=rgba(tuple(int(c * 0.8) for c in col)))
            x += 18
        # posts for gate
        td.rectangle([462, 140, 467, 250], fill=rgba(WOOD_D))
        td.rectangle([503, 140, 508, 250], fill=rgba(WOOD_D))
        w.alpha_composite(outline(t2))
        self.world = w

    def frame(self, t):
        tc = 0.55 * self.dur
        cam = lerp(0, self.WW - W, ease(min(t / tc, 1)))
        img = self.world.crop((int(cam), 0, int(cam) + W, H))
        d = DR(img)
        # town lights: floodlights + sign
        for fx in (436, 532 - 20):
            sx = fx - cam
            glow(img, sx, 140, 18 + math.sin(t * 7 + fx) * 2, WARM, 0.35)
            d.rectangle([sx - 3, 136, sx + 3, 141], fill=rgba((255, 250, 220)))
        hanging_sign(img, 392 - cam, 82, "ÉCHANGES ET RETOURS", t, col=(60, 40, 20), bg=(255, 230, 160), sway=0.5)
        glow(img, 456 - cam, 88, 40, WARM, 0.18)
        # doctor position in world
        if t < tc:
            dwx = cam + 62
        else:
            dwx = lerp(cam + 62, 485, ease((t - tc) / 1.0))
        inside = t > tc + 1.0
        # gate opens while he arrives, closes behind him
        gk = ease((t - (tc - 1.2)) / 0.6) * (1 - ease((t - (tc + 1.1)) / 0.3))
        gx0 = 468 - cam
        gw = 34 * (1 - gk)
        # warm light through the gate
        if gk > 0.05:
            d.rectangle([gx0, 160, gx0 + 34, 250], fill=rgba(WARM, int(200 * gk)))
        # survivors waving on top of the wall
        for i, (sxw, shirt) in enumerate(((474, (90, 150, 220)), (492, (120, 190, 120)))):
            if t > tc - 1.4:
                sv = survivor(shirt=shirt, wave=int(t * 4 + i) % 2 == 0)
                paste(img, sv, sxw - cam - 13, 152 - 44 + 10)
        # staff silhouettes chasing
        for i, (lag, hh) in enumerate(((44, 84), (70, 60))):
            swx = min(dwx - lag, 444 - i * 12) if t > tc else dwx - lag
            if t > tc + 1.6:
                swx = 444 - i * 12 - ease((t - (tc + 1.6)) / 2.0) * 10
            sp = staff(hh, phase=(t * 2.4 + i * 0.3) % 1, dark=True, arms=0.6).transpose(FLIP)
            paste(img, sp, swx - cam - 22, 252 - sp.height + 3)
            if int(t * 2 + i) % 3 != 0 and t < tc + 2.4:
                ti = text_img("LE MAGASIN EST FERMÉ", (210, 200, 180))
                if i == 0:
                    paste(img, ti, clamp(swx - cam - 50, 2, W - ti.width - 2), 252 - hh - 22)
        # doctor runs, head-mirror light cone ahead
        if not inside:
            sx = dwx - cam
            spr, _ = doctor(phase=(t * 3.2) % 1, run=True, mouth='open', prop=None)
            d.polygon([(sx + 26, 196), (sx + 90, 170), (sx + 90, 240)], fill=rgba((255, 250, 210), 40))
            paste(img, spr, sx - 10, 252 - 64)
        # gate doors drawn over the doctor
        d = DR(img)
        if gw > 0.5:
            d.rectangle([gx0, 150, gx0 + gw / 2, 250], fill=rgba((150, 110, 70)))
            d.rectangle([gx0 + 34 - gw / 2, 150, gx0 + 34, 250], fill=rgba((150, 110, 70)))
            for yy in range(156, 250, 12):
                d.line([gx0, yy, gx0 + gw / 2, yy], fill=rgba((110, 80, 50)))
                d.line([gx0 + 34 - gw / 2, yy, gx0 + 34, yy], fill=rgba((110, 80, 50)))
        # BAM on the closed gate
        if tc + 1.5 < t < tc + 1.65:
            img = letterbox_flash(img, 0.5)
        if tc + 1.5 < t < tc + 2.3:
            bam = text_img("BAM !", (255, 255, 255), shadow=(22, 18, 36), scale=2)
            paste(img, bam, gx0 - 30, 150)
        caption(img, "LA NUIT, ILS ATTAQUENT", 0.4, t, y=24, accent=(226, 58, 70))
        caption(img, "UN VILLAGE DE SURVIVANTS", tc + 0.2, t, y=288, accent=WARM)
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.5:
            img = iris(img, t - (self.dur - 0.5), 0.5, opening=False, cx=140, cy=200)
        return img


# ============================================================ S7 MORNING IN THE TOWN, the exit, to be continued
class E7:
    dur = 9.0

    def __init__(self):
        b = new(W, H, rgba(WALL))
        d = DR(b)
        d.rectangle([0, 0, W, 40], fill=rgba((86, 88, 98)))
        # shelf wall background
        for x in range(0, W, 30):
            bookcase(d, x, 236, w=28, h=120, seed=40 + x)
        # tents made of tablecloths over bed frames
        for (x, col) in ((6, (230, 110, 110)), (110, (110, 170, 230))):
            d.polygon([(x, 236), (x + 30, 196), (x + 60, 236)], fill=rgba(col))
            d.polygon([(x + 30, 196), (x + 60, 236), (x + 44, 236)], fill=rgba(tuple(int(c * 0.8) for c in col)))
            d.polygon([(x + 22, 236), (x + 30, 214), (x + 38, 236)], fill=rgba((40, 30, 40)))
        d.rectangle([0, 236, W, H], fill=rgba(FLOOR))
        d.line([0, 236, W, 236], fill=rgba((150, 142, 130)))
        self.bg = outline(b)

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        # morning: lights back on (9h)
        for x in (10, 70, 130):
            d.rectangle([x, 32, x + 22, 35], fill=rgba((255, 255, 240)))
        # string lights
        for i in range(16):
            x = 4 + i * 11
            y = 52 + math.sin(i * 0.8) * 4
            c = [(255, 90, 90), (255, 220, 90), (120, 220, 255)][i % 3]
            if (int(t * 3) + i) % 4:
                d.point((x, y), fill=rgba(c))
                d.point((x, y + 1), fill=rgba(c))
        d.line([0, 50, W, 50], fill=rgba((60, 60, 70)))
        hanging_sign(img, 33, 62, "ÉCHANGES ET RETOURS", t, col=(60, 40, 20), bg=(255, 230, 160), sway=0.4)
        d = DR(img)
        # cooking pot of meatballs with steam
        d.rectangle([76, 226, 96, 236], fill=rgba((70, 70, 80)))
        d.ellipse([78, 222, 94, 228], fill=rgba((150, 90, 60)))
        for i in range(3):
            u = (t * 0.6 + i / 3) % 1
            d.ellipse([82 + i * 4 + math.sin(u * 6) * 2, 218 - u * 30, 86 + i * 4 + math.sin(u * 6) * 2, 222 - u * 30],
                      fill=rgba((255, 255, 255), int(160 * (1 - u))))
        # survivors
        sv1 = survivor(shirt=(90, 150, 220), wave=(t > 2.0 and int(t * 4) % 2 == 0), blink=(1.0 < t < 1.1))
        paste(img, sv1, 52, 236 - 43)
        sv2 = survivor(shirt=(120, 190, 120), hair=(200, 160, 60), skin=(236, 190, 150), wave=(t > 2.2 and int(t * 4 + 1) % 2 == 0))
        paste(img, sv2.transpose(FLIP), 100, 236 - 43)
        # the exit: appears, jumps around, then stays
        if t < 2.4:
            ex = 140 if int(t * 2) % 2 == 0 else -100
        else:
            ex = 140
        if ex > 0 and t > 0.8:
            d.rectangle([ex, 186, ex + 26, 236], fill=rgba((40, 40, 50)))
            d.rectangle([ex + 2, 188, ex + 24, 236], fill=rgba((200, 255, 210)))
            glow(img, ex + 13, 210, 22, EXITG, 0.3)
            d = DR(img)
            d.rectangle([ex - 4, 162, ex + 30, 172], fill=rgba((20, 80, 40)))
            paste(img, text_img("SORTIE", (220, 255, 220)), ex - 2, 161)
        # doctor waves goodbye, then walks to the exit and vanishes
        if t < 3.0:
            spr, _ = doctor(front='wave' if t > 1.6 else 'down', prop=None if t > 1.6 else 'bag', mouth='smile',
                            blink=(0.6 < t < 0.7))
            spr = spr.transpose(FLIP)
            x = 120
        elif t < 4.4:
            x = lerp(120, 144, ease((t - 3.0) / 1.4))
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag', mouth='smile')
        else:
            x = 144
            spr, _ = doctor(front='thumb', prop=None, mouth='smile')
        if t < 4.9:
            paste(img, spr, x, 236 - 64)
        if 4.9 < t < 5.15:
            img = letterbox_flash(img, 0.8)
        d = DR(img)
        caption(img, "LES SORTIES BOUGENT !", 0.6, t, y=86, accent=EXITG)
        if t > 5.2:
            ts = text_img("À SUIVRE...", (255, 255, 255), shadow=(22, 18, 36), scale=2)
            if int((t - 5.2) * 3) % 2 == 0 or t > 6.0:
                paste(img, ts, (W - ts.width) // 2, 122)
        # credits (CC BY-SA attribution)
        d.rectangle([0, 280, W, H], fill=rgba((22, 18, 36)))
        d.rectangle([0, 280, W, 281], fill=rgba(EUCLID))
        c1 = text_img("SCP-3008 : MORTOS", (220, 224, 236))
        c2 = text_img("SCP WIKI - CC BY-SA 3.0", (220, 224, 236))
        paste(img, c1, (W - c1.width) // 2, 286)
        paste(img, c2, (W - c2.width) // 2, 300)
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.7:
            img = iris(img, t - (self.dur - 0.7), 0.7, opening=False, cx=159, cy=210)
        return img


SCENES = [E1, E2, E3, E4, E5, E6, E7]


META = {
    "title": "Dr Pixel - Épisode 7 : Le magasin sans fin (SCP-3008)",
    "file": "DrPixel-EP007-SCP-3008.mp4",
    "voice": "Charon",
    "tiktok_title": "Dr Pixel perdu dans SCP-3008",
    "caption": ("Le docteur Pixel entre dans un magasin de meubles... et ne trouve plus la sortie 🛋️ "
                "Tu survivrais combien de nuits dans SCP-3008 ? "
                "#scp #scpfoundation #scp3008 #pixelart #animation "
                "· SCP-3008 par Mortos, scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "Ce soir, le docteur Pixel est appelé dans une zone commerciale rachetée par la Fondation. L'entrée y est surveillée jour et nuit."},
    {"text": "Ici se cache SCP-3008, classe Euclide, un magasin de meubles normal en apparence. Mais dès que tu perds l'entrée de vue, tu es transporté ailleurs.",
     "say": "Ici se cache S.C.P. trois zéro zéro huit, classe Euclide, un magasin de meubles normal en apparence. Mais dès que tu perds l'entrée de vue, tu es transporté ailleurs."},
    {"text": "Du haut d'une échelle, le docteur découvre plus de dix kilomètres carrés de lits et d'étagères. L'endroit est peut-être infini."},
    {"text": "Ici travaille un drôle de personnel. Trop grands ou trop petits, sans visage, en uniforme jaune et bleu. Le jour, ils errent au hasard et t'ignorent."},
    {"text": "Mais à l'heure de la fermeture, les lumières s'éteignent d'un coup sec. Et la nuit, tout change."},
    {"text": "Le personnel devient violent et répète poliment que le magasin est fermé. Le docteur fuit vers un village de survivants, protégé par un mur de meubles."},
    {"text": "Au matin, il trouve enfin une sortie, qui change sans cesse de place. Dehors, la Fondation lui donnera un amnésique. Abonne-toi pour la prochaine consultation du docteur Pixel."},
]
