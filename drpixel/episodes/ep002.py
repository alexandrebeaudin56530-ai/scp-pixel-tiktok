"""Dr Pixel - Episode 2 : Urgence de nuit. Six shots of 'Dr Pixel - Urgence de nuit'. Each scene: (duration, frame(t)->RGBA 180x320)."""
import math, random
from PIL import Image, ImageDraw
from lib import *
from chars import doctor, portrait, patient, nurse, limb

# ============================================================ shared props
def ambulance():
    img = new(52, 26)
    d = DR(img)
    d.rectangle([2, 4, 36, 21], fill=rgba((244, 244, 250)))           # box
    d.polygon([(36, 9), (44, 9), (50, 15), (50, 21), (36, 21)], fill=rgba((236, 236, 244)))  # cab
    d.polygon([(38, 10), (44, 10), (48, 15), (38, 15)], fill=rgba((120, 180, 230)))  # windshield
    d.rectangle([2, 15, 50, 17], fill=rgba(P['red']))                   # stripe
    d.rectangle([14, 7, 22, 13], fill=rgba((255, 255, 255)))
    d.rectangle([17, 7, 19, 13], fill=rgba(P['red']))
    d.rectangle([14, 9, 22, 11], fill=rgba(P['red']))
    d.rectangle([2, 4, 36, 5], fill=rgba((200, 204, 220)))
    d.rectangle([2, 19, 50, 21], fill=rgba((170, 176, 196)))
    for wx in (11, 41):
        d.ellipse([wx - 4, 18, wx + 4, 25], fill=rgba((40, 40, 50)))
        d.ellipse([wx - 2, 20, wx + 2, 23], fill=rgba((150, 150, 160)))
    d.rectangle([49, 17, 51, 19], fill=rgba((255, 240, 160)))  # headlight
    return outline(img)


def rain_layer(dst, t, n, seed, speed=260, slant=0.35, col=(170, 190, 255), alpha=150, length=6, ground=None):
    r = rng(seed)
    d = DR(dst)
    for i in range(n):
        x0 = r.uniform(-40, W + 40)
        ph = r.uniform(0, 1)
        sp = speed * r.uniform(0.8, 1.2)
        y = ((ph * (H + 40) + t * sp) % (H + 40)) - 20
        x = x0 - (y + 20) * slant
        a = int(alpha * r.uniform(0.6, 1))
        d.line([x, y, x + slant * length, y + length], fill=rgba(col, a))
        if ground and y > ground - 4 and r.random() < 0.5:
            d.point([(x - 1, ground), (x + 1, ground - 1)], fill=rgba(col, 200))


def ecg_value(u):
    """u in [0,1): one heartbeat trace."""
    if 0.10 < u < 0.14: return -2
    if 0.18 < u < 0.20: return 3
    if 0.20 <= u < 0.23: return -14
    if 0.23 <= u < 0.26: return 6
    if 0.40 < u < 0.50: return -3
    return 0


# ============================================================ S1 NIGHT CITY
class S1:
    dur = 5.6

    def __init__(self):
        self.WH = 430
        r = rng(1)
        sky = dither_grad(W, self.WH, [(0, (14, 14, 40)), (0.45, (42, 30, 86)), (0.78, (120, 50, 110)), (1, (150, 70, 110))], 12)
        d = DR(sky)
        self.stars = [(r.randrange(W), r.randrange(0, 230), r.random()) for _ in range(70)]
        # moon
        d.ellipse([124, 34, 152, 62], fill=rgba((250, 240, 210)))
        d.ellipse([132, 30, 160, 58], fill=rgba((30, 24, 66)))  # crescent cut... keep subtle
        d.ellipse([124, 34, 152, 62], outline=rgba((250, 240, 210)))
        # far skyline
        self.far_windows = []
        x = 0
        while x < W:
            bw = r.randint(14, 28); bh = r.randint(60, 130)
            top = 395 - bh
            d.rectangle([x, top, x + bw, 400], fill=rgba((34, 24, 64)))
            for wy in range(top + 6, 390, 7):
                for wx in range(x + 3, x + bw - 2, 5):
                    if r.random() < 0.35:
                        self.far_windows.append((wx, wy, r.random()))
            x += bw + r.randint(0, 4)
        self.sky = sky
        # hospital building (foreground of skyline)
        b = new(W, self.WH)
        bd = DR(b)
        bx0, bx1, by0 = 34, 146, 236
        bd.rectangle([bx0, by0, bx1, 392], fill=rgba((92, 104, 150)))
        bd.rectangle([bx0, by0, bx0 + 8, 392], fill=rgba((70, 80, 124)))
        bd.rectangle([bx0 - 3, by0 - 4, bx1 + 3, by0], fill=rgba((60, 66, 110)))
        self.hwin = []
        for wy in range(by0 + 10, 326, 14):
            for wx in range(bx0 + 14, bx1 - 6, 13):
                bd.rectangle([wx, wy, wx + 7, wy + 8], fill=rgba((40, 44, 80)))
                self.hwin.append((wx, wy, r.random()))
        # facade sign
        sign = text_img("HÔPITAL", (255, 255, 255))
        bd.rectangle([62, 338, 118, 352], fill=rgba((30, 34, 70)))
        b.alpha_composite(sign, (69, 339))
        # entrance
        bd.rectangle([74, 368, 106, 392], fill=rgba((255, 214, 140)))
        bd.rectangle([74, 368, 106, 370], fill=rgba((60, 66, 110)))
        bd.line([90, 370, 90, 392], fill=rgba((200, 150, 90)))
        bd.polygon([(68, 366), (112, 366), (116, 360), (64, 360)], fill=rgba((200, 60, 70)))
        # roof cross sign pole
        bd.rectangle([88, 206, 92, 232], fill=rgba((50, 50, 80)))
        self.building = outline(b)
        # street
        st = new(W, self.WH)
        sd = DR(st)
        sd.rectangle([0, 392, W, 396], fill=rgba((70, 70, 96)))
        sd.rectangle([0, 396, W, self.WH], fill=rgba((26, 24, 44)))
        for x in range(0, W, 24):
            sd.rectangle([x, 414, x + 12, 415], fill=rgba((220, 200, 120)))
        # street lamps
        for lx in (12, 168):
            sd.rectangle([lx, 330, lx + 1, 394], fill=rgba((40, 40, 60)))
            sd.rectangle([lx - 3, 328, lx + 4, 331], fill=rgba((40, 40, 60)))
        self.street = st
        self.amb = ambulance()

    def frame(self, t):
        img = self.sky.copy()
        d = DR(img)
        for (x, y, p) in self.stars:
            k = 0.5 + 0.5 * math.sin(t * 3 + p * 20)
            if k > 0.3:
                c = int(150 + 105 * k)
                d.point((x, y), fill=(c, c, 255, 255))
                if k > 0.92:
                    d.point([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], fill=(180, 180, 255, 255))
        for (x, y, p) in self.far_windows:
            on = math.sin(t * 0.7 + p * 30) > -0.6
            if on:
                d.rectangle([x, y, x + 1, y + 2], fill=rgba((255, 200, 110) if p > 0.3 else (140, 200, 255)))
        img.alpha_composite(self.building)
        for (x, y, p) in self.hwin:
            on = p > 0.25 or (math.sin(t * 2 + p * 50) > 0.5)
            if on:
                c = (255, 224, 140) if p > 0.5 else (170, 230, 255)
                d.rectangle([x, y, x + 7, y + 8], fill=rgba(c))
                d.line([x + 3, y, x + 3, y + 8], fill=rgba(mix(c, (90, 90, 120), 0.5)))
        # red cross sign with flicker
        fl = 1.0 if (int(t * 10) % 23) not in (3, 5) else 0.25
        glow(img, 90, 200, 26, (255, 70, 90), 0.35 * fl)
        d.rectangle([84, 186, 96, 214], fill=rgba(mix((90, 20, 30), (255, 70, 90), fl)))
        d.rectangle([76, 194, 104, 206], fill=rgba(mix((90, 20, 30), (255, 70, 90), fl)))
        d.rectangle([87, 189, 93, 211], fill=rgba(mix((120, 40, 50), (255, 190, 200), fl)))
        d.rectangle([79, 197, 101, 203], fill=rgba(mix((120, 40, 50), (255, 190, 200), fl)))
        img.alpha_composite(self.street)
        # lamp glows
        for lx in (12, 168):
            glow(img, lx + 1, 334, 14, (255, 220, 150), 0.3)
        # reflections in wet street (cross + windows)
        d.rectangle([87, 400, 93, 412], fill=rgba((255, 70, 90), int(40 * fl)))
        d.rectangle([82, 403, 98, 405], fill=rgba((255, 70, 90), int(34 * fl)))
        d.rectangle([74, 398, 106, 400], fill=rgba((255, 214, 140), 90))
        # ambulance arrival
        k = ease_out((t - 2.2) / 2.4)
        ax = lerp(-70, 98, k)
        ay = 393 - 4 + (1 if int(t * 12) % 2 and k < 1 else 0)
        if t > 2.0:
            if k < 1:  # headlight beam
                d.polygon([(ax + 51, ay + 17), (ax + 90, ay + 10), (ax + 90, ay + 28)], fill=(255, 240, 170, 50))
            img.alpha_composite(self.amb, (int(ax), int(ay)))
            blink = int(t * 8) % 2
            c1 = (255, 60, 70) if blink else (60, 120, 255)
            d.rectangle([int(ax) + 6, int(ay) + 1, int(ax) + 12, int(ay) + 3], fill=rgba(c1))
            d.rectangle([int(ax) + 26, int(ay) + 1, int(ax) + 32, int(ay) + 3], fill=rgba((60, 120, 255) if blink else (255, 60, 70)))
            glow(img, ax + 9, ay + 2, 16, c1, 0.4)
            # reflection
            d.rectangle([int(ax) + 4, 416, int(ax) + 48, 419], fill=rgba(c1, 70))
        # camera
        cy = lerp(0, self.WH - H, ease((t - 1.6) / 2.6))
        view = img.crop((0, int(cy), W, int(cy) + H))
        rain_layer(view, t, 90, 7, ground=None)
        # title (screen space)
        if t < 3.0:
            ti = text_img("DR PIXEL", (255, 255, 255), shadow=(22, 18, 36), scale=3)
            yk = ease_out(t / 0.6)
            out_k = ease((t - 2.2) / 0.6)
            ty = int(lerp(-40, 70, yk) - out_k * 120)
            # 2-frame wobble
            paste(view, ti, (W - ti.width) // 2, ty)
            if t > 0.7:
                st = text_img("ÉPISODE 2", (255, 200, 90), shadow=(22, 18, 36), scale=1)
                paste(view, st, (W - st.width) // 2, ty + 44)
            # red cross icon above title
            dd = DR(view)
            cx0 = W // 2
            dd.rectangle([cx0 - 3, ty - 16, cx0 + 3, ty - 2], fill=rgba(P['red']))
            dd.rectangle([cx0 - 7, ty - 12, cx0 + 7, ty - 6], fill=rgba(P['red']))
        caption(view, "URGENCE DE NUIT", 3.2, t, y=24, accent=P['red'])
        view = iris(view, t, 0.6, opening=True)
        if t > self.dur - 0.5:
            view = iris(view, t - (self.dur - 0.5), 0.5, opening=False, cx=W / 2, cy=H - 20)
        return view


# ============================================================ S2 CORRIDOR (tracking shot)
class S2:
    dur = 6.0

    def __init__(self):
        self.WW = 560
        r = rng(2)
        bg = new(self.WW, H, rgba((230, 222, 198)))
        d = DR(bg)
        d.rectangle([0, 0, self.WW, 44], fill=rgba((70, 76, 104)))            # ceiling
        d.rectangle([0, 44, self.WW, 48], fill=rgba((110, 116, 146)))
        d.rectangle([0, 190, self.WW, 252], fill=rgba((150, 198, 190)))       # wainscot
        d.rectangle([0, 188, self.WW, 191], fill=rgba((94, 150, 146)))
        d.rectangle([0, 252, self.WW, H], fill=rgba((176, 184, 206)))          # floor
        for x in range(0, self.WW, 16):
            for y in range(252, H, 10):
                if ((x // 16) + (y // 10)) % 2:
                    d.rectangle([x, y, x + 15, y + 9], fill=rgba((150, 158, 186)))
        d.line([0, 252, self.WW, 252], fill=rgba((90, 100, 130)))
        self.windows = []
        self.lamps = list(range(40, self.WW, 90))
        for i, x in enumerate(range(20, self.WW, 140)):
            # door
            dx = x + 70
            d.rectangle([dx, 128, dx + 34, 252], fill=rgba((96, 140, 170)))
            d.rectangle([dx + 3, 132, dx + 31, 252], fill=rgba((120, 170, 200)))
            d.rectangle([dx + 8, 140, dx + 26, 164], fill=rgba((190, 230, 240)))
            d.rectangle([dx + 26, 196, dx + 29, 199], fill=rgba((230, 200, 90)))
            num = text_img(str(10 + i * 2), (40, 40, 60))
            bg.alpha_composite(num, (dx + 10, 118))
            # window (rainy night)
            d.rectangle([x, 92, x + 46, 160], fill=rgba((70, 76, 104)))
            d.rectangle([x + 3, 95, x + 43, 157], fill=rgba((24, 26, 60)))
            self.windows.append((x + 3, 95, 41, 63))
        # wall clock
        d.ellipse([200, 60, 222, 82], fill=rgba((250, 250, 250)), outline=rgba((40, 40, 60)), width=2)
        # urgences sign hanging
        d.rectangle([300, 48, 302, 56], fill=rgba((40, 40, 60)))
        d.rectangle([340, 48, 342, 56], fill=rgba((40, 40, 60)))
        d.rectangle([284, 56, 360, 70], fill=rgba((200, 50, 60)))
        bg.alpha_composite(text_img("URGENCES", (255, 255, 255)), (292, 57))
        d.polygon([(348, 59), (354, 63), (348, 67)], fill=rgba((255, 255, 255)))
        # props: wheelchair, IV stand, bench+plant, gurney
        props = new(self.WW, H)
        pd = DR(props)
        # wheelchair at 150
        pd.ellipse([140, 226, 164, 250], outline=rgba((60, 64, 90)), width=2)
        pd.ellipse([164, 240, 172, 250], fill=rgba((60, 64, 90)))
        pd.rectangle([146, 214, 166, 220], fill=rgba((60, 110, 190)))
        pd.rectangle([144, 196, 148, 220], fill=rgba((60, 110, 190)))
        pd.line([148, 196, 140, 196], fill=rgba((60, 64, 90)), width=2)
        # IV stand at 260
        pd.line([262, 176, 262, 248], fill=rgba((140, 146, 170)), width=2)
        pd.line([254, 176, 270, 176], fill=rgba((140, 146, 170)), width=2)
        pd.rounded_rectangle([264, 178, 272, 192], radius=2, fill=rgba((200, 230, 250)))
        pd.line([256, 248, 268, 248], fill=rgba((90, 96, 120)), width=2)
        # bench + plant at 400
        pd.rectangle([392, 222, 440, 228], fill=rgba((170, 120, 80)))
        pd.rectangle([396, 228, 399, 250], fill=rgba((110, 76, 52)))
        pd.rectangle([434, 228, 437, 250], fill=rgba((110, 76, 52)))
        pd.rectangle([450, 232, 462, 250], fill=rgba((200, 110, 70)))
        for k in range(7):
            a = -math.pi / 2 + (k - 3) * 0.35
            pd.line([456, 232, 456 + math.cos(a) * 14, 232 + math.sin(a) * 18], fill=rgba((70, 160, 90)), width=3)
        # gurney at 510
        pd.rectangle([500, 220, 552, 226], fill=rgba((240, 240, 250)))
        pd.rectangle([504, 226, 548, 230], fill=rgba((150, 156, 180)))
        pd.line([508, 230, 508, 246], fill=rgba((120, 126, 150)), width=2)
        pd.line([544, 230, 544, 246], fill=rgba((120, 126, 150)), width=2)
        for wx in (508, 544):
            pd.ellipse([wx - 3, 245, wx + 3, 251], fill=rgba((50, 50, 60)))
        self.props = outline(props)
        self.bg = bg
        self.drops = [(r.uniform(0, 41), r.uniform(0, 1), r.uniform(0.6, 1.2)) for _ in range(30)]

    def doc_x(self, t):
        return lerp(-10, 520, clamp((t - 0.2) / 5.4))

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        light = 1.0
        flash = 1.0 if 3.1 < t < 3.18 or 3.26 < t < 3.32 else 0.0
        # windows: rain inside the panes
        for (wx, wy, ww, wh) in self.windows:
            if flash:
                d.rectangle([wx, wy, wx + ww - 1, wy + wh - 1], fill=rgba((220, 220, 255)))
            for (rx, ph, sp) in self.drops:
                yy = wy + ((ph * wh + t * 90 * sp) % wh)
                xx = wx + (rx + yy * 0.3) % ww
                d.line([xx, yy, xx + 1, yy + 3], fill=rgba((120, 140, 210)))
            d.line([wx + ww // 2, wy, wx + ww // 2, wy + wh], fill=rgba((70, 76, 104)))
            d.line([wx, wy + wh // 2, wx + ww, wy + wh // 2], fill=rgba((70, 76, 104)))
        # clock hands 23:47
        cx, cy = 211, 71
        am = -math.pi / 2 + (47 / 60) * 2 * math.pi + t * 0.05
        ah = -math.pi / 2 + (11.78 / 12) * 2 * math.pi
        d.line([cx, cy, cx + math.cos(am) * 8, cy + math.sin(am) * 8], fill=rgba((40, 40, 60)))
        d.line([cx, cy, cx + math.cos(ah) * 5, cy + math.sin(ah) * 5], fill=rgba((40, 40, 60)), width=2)
        img.alpha_composite(self.props)
        # nurse walking left in the background
        nx = lerp(430, 300, clamp(t / 6))
        paste(img, nurse((t * 1.8) % 1, facing=-1), nx, 196)
        # lamps + cones
        lay = new(self.WW, H)
        ld = DR(lay)
        for i, lx in enumerate(self.lamps):
            on = 1.0
            if i == 3 and (int(t * 14) % 9) in (1, 2, 5):
                on = 0.0
            col = (255, 250, 220)
            ld.rectangle([lx - 12, 44, lx + 12, 48], fill=rgba(col if on else (120, 120, 120)))
            if on:
                ld.polygon([(lx - 12, 48), (lx + 12, 48), (lx + 32, 252), (lx - 32, 252)], fill=rgba(col, 34))
                ld.ellipse([lx - 30, 252, lx + 30, 262], fill=rgba(col, 60))  # floor reflection
        img.alpha_composite(lay)
        # doctor run
        x = self.doc_x(t)
        ph = (t * 2.6) % 1
        spr, _ = doctor(phase=ph, run=True, mouth='open', bob=0)
        # speed lines
        for k in range(4):
            yy = 210 + k * 9 + (int(t * 20 + k) % 3)
            d2 = DR(img)
            d2.line([x - 6 - k * 3 - 14, yy, x - 6 - k * 3, yy], fill=rgba((255, 255, 255), 160))
        paste(img, spr, x, 252 - 64)
        # reflection on floor (faint)
        refl = spr.transpose(Image.FLIP_TOP_BOTTOM)
        a = np.array(refl); a[:, :, 3] = (a[:, :, 3] * 0.18).astype(np.uint8)
        paste(img, Image.fromarray(a)
              .crop((0, 0, refl.width, 20)), x, 252)
        # camera
        camx = clamp(x - 60, 0, self.WW - W)
        view = img.crop((int(camx), 0, int(camx) + W, H))
        # foreground pillars (parallax 1.35)
        vd = DR(view)
        for px0 in range(150, 900, 380):
            sx = px0 - camx * 1.35
            if -30 < sx < W + 30:
                vd.rectangle([sx, 0, sx + 9, H], fill=rgba((40, 44, 68)))
                vd.rectangle([sx + 2, 0, sx + 3, H], fill=rgba((64, 70, 100)))
        if flash:
            view = letterbox_flash(view, 0.25)
        caption(view, "23:47 - UN PATIENT ARRIVE !", 0.4, t, y=280, accent=P['scrub'])
        view = iris(view, t, 0.45, opening=True)
        if t > self.dur - 0.4:
            view = iris(view, t - (self.dur - 0.4), 0.4, opening=False, cx=W - 20, cy=220)
        return view


# ============================================================ S3 EXAM ROOM + PORTRAIT
class S3:
    dur = 8.2
    CUT = 4.8

    def __init__(self):
        r = rng(3)
        bg = new(W, H, rgba((196, 220, 232)))
        d = DR(bg)
        d.rectangle([0, 0, W, 30], fill=rgba((150, 176, 196)))
        d.rectangle([0, 236, W, H], fill=rgba((120, 140, 170)))
        for x in range(0, W, 20):
            d.line([x, 236, x - 30, H], fill=rgba((108, 128, 160)))
        d.line([0, 236, W, 236], fill=rgba((80, 96, 130)))
        # window
        d.rectangle([118, 60, 170, 128], fill=rgba((90, 110, 140)))
        d.rectangle([121, 63, 167, 125], fill=rgba((20, 24, 56)))
        self.win = (121, 63, 46, 62)
        # poster skeleton
        d.rectangle([14, 56, 50, 108], fill=rgba((250, 246, 230)))
        d.rectangle([14, 56, 50, 108], outline=rgba((120, 120, 140)))
        d.ellipse([27, 60, 37, 70], fill=rgba((90, 100, 130)))
        d.line([32, 70, 32, 92], fill=rgba((90, 100, 130)), width=2)
        for yy in (74, 78, 82):
            d.line([26, yy, 38, yy], fill=rgba((90, 100, 130)))
        d.line([32, 74, 22, 86], fill=rgba((90, 100, 130)))
        d.line([32, 74, 42, 86], fill=rgba((90, 100, 130)))
        d.line([32, 92, 26, 104], fill=rgba((90, 100, 130)))
        d.line([32, 92, 38, 104], fill=rgba((90, 100, 130)))
        # cabinet
        d.rectangle([60, 150, 96, 236], fill=rgba((236, 240, 246)))
        d.rectangle([60, 150, 96, 236], outline=rgba((120, 130, 160)))
        d.line([60, 180, 96, 180], fill=rgba((120, 130, 160)))
        d.rectangle([64, 154, 92, 176], fill=rgba((200, 226, 240)))
        for i, c in enumerate([(230, 90, 90), (90, 170, 230), (240, 200, 80), (120, 200, 120)]):
            d.rectangle([66 + i * 7, 166, 70 + i * 7, 175], fill=rgba(c))
        # bed
        d.rectangle([96, 206, 176, 214], fill=rgba((250, 250, 255)))
        d.rectangle([96, 214, 176, 220], fill=rgba((90, 160, 200)))
        d.line([100, 220, 100, 236], fill=rgba((110, 120, 150)), width=2)
        d.line([172, 220, 172, 236], fill=rgba((110, 120, 150)), width=2)
        d.rectangle([158, 198, 176, 206], fill=rgba((255, 255, 255)))
        self.bg = outline(bg)
        self.drops = [(r.uniform(0, 46), r.uniform(0, 1)) for _ in range(20)]

    def monitor(self, img, t, bpm):
        d = DR(img)
        x0, y0 = 128, 140
        d.rectangle([x0 + 18, y0 + 34, x0 + 21, y0 + 66], fill=rgba((90, 96, 120)))
        d.rectangle([x0 - 1, y0 - 1, x0 + 40, y0 + 34], fill=rgba(OUT[:3]))
        d.rectangle([x0, y0, x0 + 39, y0 + 33], fill=rgba((80, 86, 110)))
        d.rectangle([x0 + 2, y0 + 2, x0 + 37, y0 + 25], fill=rgba((10, 30, 24)))
        beat = bpm / 60.0
        for i in range(34):
            u = ((t * beat) - (33 - i) / 34 * 1.2) % 1
            v = ecg_value(u)
            age = (33 - i) / 34
            c = mix((60, 255, 140), (20, 90, 60), age)
            img.putpixel((x0 + 3 + i, y0 + 15 + v // 2), rgba(c))
        # heart icon pulse
        hp = ((t * beat) % 1) < 0.18
        hc = P['red'] if hp else P['red_d']
        d.rectangle([x0 + 3, y0 + 27, x0 + 5, y0 + 29], fill=rgba(hc))
        d.rectangle([x0 + 7, y0 + 27, x0 + 9, y0 + 29], fill=rgba(hc))
        d.rectangle([x0 + 4, y0 + 29, x0 + 8, y0 + 30], fill=rgba(hc))
        img.alpha_composite(text_img(str(int(bpm)), (60, 255, 140)), (x0 + 22, y0 + 23))

    def frame(self, t):
        if t < self.CUT:
            return self.wide(t)
        return self.close(t - self.CUT)

    def wide(self, t):
        img = self.bg.copy()
        d = DR(img)
        wx, wy, ww, wh = self.win
        for (rx, ph) in self.drops:
            yy = wy + ((ph * wh + t * 80) % wh)
            d.line([wx + rx, yy, wx + rx + 1, yy + 3], fill=rgba((110, 130, 200)))
        d.line([wx + ww // 2, wy, wx + ww // 2, wy + wh], fill=rgba((90, 110, 140)))
        self.monitor(img, t, 92 if t < 3 else 84)
        # curtain swaying (left)
        sw = math.sin(t * 1.4) * 2
        for i in range(5):
            x = 2 + i * 5 + sw * (i / 4)
            d.rectangle([x, 30, x + 4, 200 + i * 2], fill=rgba((120, 190, 180) if i % 2 else (100, 170, 160)))
        d.rectangle([0, 28, 34, 31], fill=rgba((90, 96, 120)))
        # patient sitting on bed, holding wrist, facing left
        sp, (hx, hy), _ = patient(pose='sit', arm='hold', face='pain', blink=False)
        sp = sp.transpose(FLIP)
        px, py = 118, 158 + (1 if int(t * 2) % 2 else 0)
        paste(img, sp, px, py)
        # pain marks pulsing near wrist
        if int(t * 4) % 2 == 0:
            wx2 = px + (sp.width - hx) - 4
            wy2 = py + hy
            d.line([wx2 - 5, wy2 - 6, wx2 - 3, wy2 - 9], fill=rgba(P['red']))
            d.line([wx2 - 1, wy2 - 8, wx2, wy2 - 11], fill=rgba(P['red']))
            d.line([wx2 + 3, wy2 - 6, wx2 + 5, wy2 - 9], fill=rgba(P['red']))
        # doctor walks in, then auscultates
        k = clamp((t - 0.2) / 1.6)
        x = lerp(-34, 74, ease_out(k))
        if k < 1:
            spr, _ = doctor(phase=(t * 2.2) % 1, mouth='neutral')
        else:
            tt = t - 1.8
            pose = 'steth' if tt > 0.4 else 'down'
            spr, _ = doctor(front=pose, back='down', prop='steth' if pose == 'steth' else None,
                            blink=(int(t * 10) % 31 == 0), mouth='neutral', bob=0)
        paste(img, spr, x, 236 - 64)
        # floating little hearts when listening
        if t > 2.4:
            for i in range(3):
                u = ((t - 2.4) * 0.8 + i / 3) % 1
                hx2 = 112 + math.sin(u * 6 + i) * 3
                hy2 = 175 - u * 30
                if u < 0.85:
                    c = P['red']
                    d.point([(hx2, hy2), (hx2 + 2, hy2), (hx2 - 1, hy2 + 1), (hx2 + 1, hy2 + 1), (hx2 + 3, hy2 + 1),
                             (hx2, hy2 + 2), (hx2 + 1, hy2 + 2), (hx2 + 2, hy2 + 2), (hx2 + 1, hy2 + 3)], fill=rgba(c))
        caption(img, "LE DOCTEUR EXAMINE LÉO", 0.6, t, y=278, accent=P['scrub'])
        img = iris(img, t, 0.4, opening=True)
        # comic cut: quick white flash at the end
        if t > self.CUT - 0.08:
            img = letterbox_flash(img, 0.8)
        return img

    def close(self, t):
        # retro diagonal stripes background
        bg = np.zeros((H, W, 4), np.uint8)
        yy, xx = np.mgrid[0:H, 0:W]
        band = ((xx + yy + int(t * 30)) // 14) % 2
        c1, c2 = np.array([46, 168, 160, 255]), np.array([36, 140, 136, 255])
        bg[:] = np.where(band[:, :, None] == 1, c1, c2)
        img = Image.fromarray(bg.astype(np.uint8))
        d = DR(img)
        # radial speed rays for the "!" moment
        if t > 2.0:
            for i in range(16):
                a = i / 16 * 2 * math.pi + t * 0.5
                d.polygon([(90, 160), (90 + math.cos(a) * 220, 160 + math.sin(a) * 220),
                           (90 + math.cos(a + 0.12) * 220, 160 + math.sin(a + 0.12) * 220)],
                          fill=rgba((255, 255, 255), 40))
        # portrait slides in
        k = ease_out(t / 0.35)
        brow = 'neutral'
        bubble = None
        mouth = 'neutral'
        if 1.0 < t < 2.0:
            brow, bubble = 'raise', '?'
        elif t >= 2.0:
            brow, bubble, mouth = 'frown', '!', 'open'
        glint = clamp((t - 0.4) / 0.45) if 0.4 < t < 0.85 else -1
        blink = 0.25 < t < 0.33
        pt = portrait(brow=brow, blink=blink, mouth=mouth, glint=glint, bubble=bubble)
        pt = pt.resize((pt.width * 2 // 2, pt.height * 2 // 2), Image.NEAREST)
        shake = (int(t * 30) % 2) * 2 - 1 if 2.0 < t < 2.25 else 0
        x = lerp(-130, 22, k) + shake
        y = 96
        paste(img, pt, x, y)
        # bottom panel with name plate
        d.rectangle([0, 218, W, H], fill=rgba((22, 18, 36)))
        d.rectangle([0, 218, W, 220], fill=rgba((255, 200, 90)))
        name = text_img("DR PIXEL", (255, 200, 90))
        img.alpha_composite(name, (10, 228))
        line = "HMM... UNE RADIO S'IMPOSE !" if t > 2.0 else "HMM..."
        caption(img, line, 0.5 if t <= 2.0 else 2.0, t, y=250, accent=P['red'], box=(40, 34, 64))
        if t > 3.4 - 0.4 + 0.0 and t > self.dur - self.CUT - 0.4:
            img = iris(img, t - (self.dur - self.CUT - 0.4), 0.4, opening=False, cx=60, cy=150)
        return img


# ============================================================ S4 X-RAY ROOM
class S4:
    dur = 6.2

    def __init__(self):
        r = rng(4)
        bg = new(W, H, rgba((16, 20, 40)))
        d = DR(bg)
        d.rectangle([0, 250, W, H], fill=rgba((12, 14, 30)))
        d.line([0, 250, W, 250], fill=rgba((40, 46, 80)))
        # wall panel lines
        for x in range(0, W, 30):
            d.line([x, 0, x, 250], fill=rgba((22, 26, 50)))
        # lightbox frame
        d.rectangle([28, 58, 152, 176], fill=rgba((60, 66, 96)))
        self.bg = bg
        self.film = self.make_film()
        self.dust = [(r.uniform(28, 152), r.uniform(40, 300), r.uniform(0, 1)) for _ in range(40)]

    def make_film(self):
        f = new(116, 110, rgba((20, 34, 70)))
        d = DR(f)
        bone, bone_d = (236, 244, 255), (170, 190, 230)
        # forearm: radius & ulna (vertical), wrist, hand
        d.polygon([(40, 110), (50, 110), (52, 52), (44, 52)], fill=rgba(bone_d))  # ulna
        d.polygon([(54, 110), (66, 110), (68, 50), (58, 50)], fill=rgba(bone))     # radius
        # carpals
        for (x, y) in [(46, 42), (54, 40), (62, 42), (50, 34), (58, 34)]:
            d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=rgba(bone))
        # metacarpals + fingers
        for i, x in enumerate([40, 48, 56, 64]):
            d.line([x + 4, 30, x + 2 - (i - 1.5) * 3, 14], fill=rgba(bone), width=4)
            d.line([x + 2 - (i - 1.5) * 3, 12, x + 1 - (i - 1.5) * 4, 2], fill=rgba(bone_d), width=3)
        d.line([70, 38, 82, 24], fill=rgba(bone), width=4)  # thumb
        d.line([82, 22, 88, 14], fill=rgba(bone_d), width=3)
        # soft tissue halo
        d.rounded_rectangle([30, 0, 92, 110], radius=20, outline=rgba((60, 80, 130)), width=2)
        # text
        f.alpha_composite(text_img("R", (170, 190, 230)), (4, 4))
        return f

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        # flicker on
        on = 0.0
        if t > 0.5:
            seq = [1, 0, 1, 1, 0, 1, 1, 1]
            i = int((t - 0.5) * 14)
            on = 1.0 if i >= len(seq) else float(seq[i])
        x0, y0 = 32, 62
        if on:
            glow(img, 90, 117, 95, (150, 200, 255), 0.25)
            d.rectangle([x0, y0, x0 + 115, y0 + 109], fill=rgba((200, 230, 255)))
            img.alpha_composite(self.film, (x0, y0))
            # crack
            crack = [(58, 72), (62, 70), (60, 68), (65, 66), (63, 64), (68, 63)]
            cpts = [(x0 + a - 4, y0 + b - 4) for a, b in crack]
            pulse = 0.5 + 0.5 * math.sin(t * 8)
            if t > 2.6:
                cc = mix((255, 255, 255), (255, 50, 70), pulse)
                d.line(cpts, fill=rgba(cc), width=1)
                # drawn circle highlight
                k = clamp((t - 2.6) / 0.6)
                cxx, cyy = x0 + 60, y0 + 64
                d.arc([cxx - 15, cyy - 13, cxx + 15, cyy + 13], -90, -90 + 360 * k, fill=rgba(P['red']), width=2)
            else:
                d.line(cpts, fill=rgba((120, 140, 180)), width=1)
            # floor light spill
            d.polygon([(32, 176), (148, 176), (178, 250), (2, 250)], fill=rgba((150, 200, 255), 26))
        else:
            d.rectangle([x0, y0, x0 + 115, y0 + 109], fill=rgba((30, 36, 60)))
        # dust in beam
        for (x, y, p) in self.dust:
            yy = (y - t * 6 + p * 40) % 260 + 20
            xx = x + math.sin(t + p * 9) * 3
            if on:
                d.point((xx, yy), fill=rgba((220, 235, 255), 150 if p > 0.5 else 80))
        # doctor in front, pointing with pen (seen from behind lightbox side)
        tx = 14
        pose = 'point' if t > 1.9 else 'down'
        spr, _ = doctor(front=pose, prop='pen' if pose == 'point' else None, mouth='neutral',
                        blink=(1.4 < t < 1.5))
        # lit by lightbox: blue rim tint
        a = np.array(spr).astype(np.int32)
        if on:
            m = a[:, :, 3] > 0
            a[:, :, 0][m] = (a[:, :, 0][m] * 0.80 + 30).clip(0, 255)
            a[:, :, 1][m] = (a[:, :, 1][m] * 0.85 + 30).clip(0, 255)
            a[:, :, 2][m] = (a[:, :, 2][m] * 0.95 + 40).clip(0, 255)
        else:
            m = a[:, :, 3] > 0
            a[:, :, :3][m] = (a[:, :, :3][m] * 0.35).astype(np.int32)
        spr = Image.fromarray(a.astype(np.uint8))
        spr2 = spr.resize((spr.width * 2, spr.height * 2), Image.NEAREST)  # closer to camera
        paste(img, spr2, tx, 320 - spr2.height + 6)
        caption(img, "RADIO : FRACTURE DU POIGNET", 2.8, t, y=24, accent=P['red'])
        img = iris(img, t, 0.4, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False, cx=92, cy=126)
        return img


# ============================================================ S5 CAST ROOM
class S5:
    dur = 6.4

    def __init__(self):
        bg = new(W, H, rgba((214, 236, 214)))
        d = DR(bg)
        for x in range(0, W, 12):  # tiles
            d.line([x, 40, x, 240], fill=rgba((190, 216, 192)))
        for y in range(40, 240, 12):
            d.line([0, y, W, y], fill=rgba((190, 216, 192)))
        d.rectangle([0, 0, W, 40], fill=rgba((240, 220, 180)))
        d.rectangle([0, 240, W, H], fill=rgba((176, 150, 120)))
        for x in range(0, W, 26):
            d.line([x, 240, x, H], fill=rgba((158, 132, 104)))
        d.line([0, 240, W, 240], fill=rgba((120, 96, 72)))
        # warm lamp
        d.rectangle([84, 0, 96, 14], fill=rgba((90, 80, 70)))
        d.polygon([(76, 14), (104, 14), (98, 22), (82, 22)], fill=rgba((230, 120, 60)))
        # sink + tap
        d.rectangle([128, 150, 172, 160], fill=rgba((236, 240, 246)))
        d.rectangle([132, 160, 168, 176], fill=rgba((200, 206, 220)))
        d.rectangle([148, 134, 152, 150], fill=rgba((180, 186, 200)))
        d.rectangle([148, 134, 160, 138], fill=rgba((180, 186, 200)))
        # shelf with bandage rolls
        d.rectangle([10, 100, 64, 104], fill=rgba((150, 110, 80)))
        for i in range(4):
            d.ellipse([12 + i * 13, 88, 23 + i * 13, 100], fill=rgba((252, 252, 246)))
            d.ellipse([16 + i * 13, 92, 19 + i * 13, 96], fill=rgba((210, 210, 200)))
        # stool + table
        d.rectangle([108, 214, 140, 220], fill=rgba((90, 130, 180)))
        d.line([112, 220, 112, 240], fill=rgba((70, 80, 110)), width=2)
        d.line([136, 220, 136, 240], fill=rgba((70, 80, 110)), width=2)
        self.bg = outline(bg)

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        glow(img, 90, 26, 40, (255, 210, 140), 0.22)
        # dripping tap
        u = (t * 1.3) % 1
        d.rectangle([158, 139 + int(u * 22), 159, 141 + int(u * 22)], fill=rgba((120, 180, 240)))
        # patient on stool, facing left, arm out
        cast = clamp((t - 1.0) / 2.6)
        face = 'pain' if t < 1.6 else ('neutral' if t < 4.0 else 'happy')
        sp, (hx, hy), (ex, ey) = patient(pose='sit', arm='out', face=face, cast=cast,
                                         blink=(3.0 < t < 3.08))
        sp = sp.transpose(FLIP)
        px, py = 104, 166
        paste(img, sp, px, py)
        # doctor left, wrapping motion
        wrap = math.sin(t * 9) if 1.0 < t < 3.6 else 0
        if t < 4.0:
            fa = (30 + wrap * 18, -50 - wrap * 25)
            spr, (dhx, dhy) = doctor(front=fa, back=(80, -60), mouth='neutral', blink=(2.2 < t < 2.28))
        else:
            spr, (dhx, dhy) = doctor(front='thumb', back='down', mouth='smile', bob=-1 if 4.0 < t < 4.15 else 0)
        dx = 58
        paste(img, spr, dx, 240 - 64)
        # sparkle at cast tip while wrapping, burst at end
        if 1.0 < t < 3.6:
            tipx = px + (sp.width - (ex + (hx - ex) * cast)) - 1
            tipy = py + ey + (hy - ey) * cast
            s = 2 + int(t * 12) % 2
            d.line([tipx - s, tipy, tipx + s, tipy], fill=rgba((255, 250, 200)))
            d.line([tipx, tipy - s, tipx, tipy + s], fill=rgba((255, 250, 200)))
        if 3.6 < t < 5.0:
            k = (t - 3.6) / 1.4
            for i in range(10):
                a = i / 10 * 2 * math.pi
                rr = 6 + k * 26
                sx = 118 + math.cos(a) * rr
                sy = 200 + math.sin(a) * rr * 0.8
                c = (255, 230, 120) if i % 2 else (255, 255, 255)
                if k < 0.9:
                    d.point([(sx, sy), (sx - 1, sy), (sx + 1, sy), (sx, sy - 1), (sx, sy + 1)], fill=rgba(c))
        # medium shot: camera zoom x2 on the action
        img = img.crop((50, 122, 140, 282)).resize((W, H), Image.NEAREST)
        caption(img, "POSE DU PLÂTRE", 0.4, t, y=24, accent=P['scrub'])
        caption(img, "6 SEMAINES DE REPOS !", 4.2, t, y=286, accent=(255, 200, 90))
        img = iris(img, t, 0.4, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False, cx=136, cy=156)
        return img


# ============================================================ S6 DAWN
class S6:
    dur = 7.4

    def __init__(self):
        r = rng(6)
        self.WW = 220
        sky = dither_grad(self.WW, H, [(0, (40, 50, 110)), (0.35, (150, 90, 150)), (0.62, (250, 150, 110)), (0.8, (255, 200, 120)), (1, (255, 220, 150))], 12)
        self.sky = sky
        sk = new(self.WW, H)
        sd = DR(sk)
        x = 0
        self.wins = []
        while x < self.WW:
            bw = r.randint(14, 26); bh = r.randint(50, 120)
            top = 236 - bh
            sd.rectangle([x, top, x + bw, 240], fill=rgba((120, 70, 120)))
            for wy in range(top + 6, 232, 7):
                for wx in range(x + 3, x + bw - 2, 5):
                    if r.random() < 0.3:
                        self.wins.append((wx, wy, r.random()))
            x += bw + r.randint(0, 5)
        self.skyline = sk
        fg = new(self.WW, H)
        fd = DR(fg)
        # hospital entrance (left)
        fd.rectangle([0, 120, 70, 256], fill=rgba((214, 196, 200)))
        fd.rectangle([0, 120, 70, 126], fill=rgba((170, 140, 160)))
        for wy in range(134, 200, 16):
            for wx in (8, 30, 52):
                fd.rectangle([wx, wy, wx + 12, wy + 10], fill=rgba((250, 210, 170)))
                fd.line([wx, wy, wx + 12, wy + 10], fill=rgba((255, 240, 220)))
        fd.rectangle([18, 206, 52, 256], fill=rgba((255, 226, 170)))
        fd.line([35, 206, 35, 256], fill=rgba((210, 170, 120)))
        fd.polygon([(10, 204), (60, 204), (66, 196), (4, 196)], fill=rgba((200, 60, 70)))
        fd.rectangle([30, 182, 40, 192], fill=rgba((255, 255, 255)))
        fd.rectangle([33, 183, 37, 191], fill=rgba(P['red']))
        fd.rectangle([31, 185, 39, 189], fill=rgba(P['red']))
        # ground
        fd.rectangle([0, 256, self.WW, H], fill=rgba((110, 90, 110)))
        fd.rectangle([0, 256, self.WW, 260], fill=rgba((150, 120, 130)))
        for (px0, pw) in ((90, 40), (160, 30)):
            fd.ellipse([px0, 280, px0 + pw, 288], fill=rgba((255, 190, 140)))  # puddles
        # tree / bench
        fd.rectangle([186, 200, 190, 256], fill=rgba((90, 60, 60)))
        fd.ellipse([170, 170, 206, 210], fill=rgba((90, 130, 90)))
        fd.ellipse([176, 176, 196, 196], fill=rgba((120, 160, 100)))
        self.fg = outline(fg)
        self.clouds = [(r.uniform(0, 220), r.uniform(30, 120), r.uniform(18, 34), r.uniform(2, 5)) for _ in range(6)]

    def frame(self, t):
        img = self.sky.copy()
        d = DR(img)
        # sun rising
        sy = lerp(250, 196, ease(t / self.dur))
        glow(img, 150, sy, 46, (255, 230, 150), 0.35)
        d.ellipse([136, sy - 14, 164, sy + 14], fill=rgba((255, 236, 170)))
        # clouds drifting
        for (cx, cy, cw, sp) in self.clouds:
            x = (cx + t * sp) % (self.WW + 60) - 40
            d.rounded_rectangle([x, cy, x + cw, cy + 6], radius=3, fill=rgba((255, 200, 190), 200))
            d.rounded_rectangle([x + 5, cy - 4, x + cw - 6, cy + 2], radius=3, fill=rgba((255, 220, 210), 200))
        img.alpha_composite(self.skyline)
        for (x, y, p) in self.wins:
            if p > t / self.dur:  # windows switch off as day comes
                d.rectangle([x, y, x + 1, y + 2], fill=rgba((255, 220, 140)))
        # birds
        for i in range(4):
            bx = (t * 22 + i * 30) % (self.WW + 40) - 20
            by = 70 + i * 9 + math.sin(t * 2 + i) * 4
            up = int(t * 6 + i) % 2
            if up:
                d.line([bx - 3, by - 2, bx, by, bx + 3, by - 2], fill=rgba((60, 40, 70)))
            else:
                d.line([bx - 3, by + 1, bx, by, bx + 3, by + 1], fill=rgba((60, 40, 70)))
        img.alpha_composite(self.fg)
        # puddle shimmer
        for (px0, pw) in ((90, 40), (160, 30)):
            sx = px0 + 4 + int((t * 10) % (pw - 8))
            d.line([sx, 284, sx + 4, 284], fill=rgba((255, 250, 220)))
        # patient walks out, then turns and waves
        k = clamp((t - 0.4) / 2.4)
        px = lerp(40, 128, k)
        if k < 1:
            sp, _, _ = patient(arm='sling', phase=(t * 2.2) % 1, face='happy')
        else:
            sp, _, _ = patient(arm='wave' if int(t * 4) % 2 else 'sling', face='happy',
                               blink=(4.6 < t < 4.7))
            sp = sp.transpose(FLIP)
        paste(img, sp, px, 256 - 56)
        # doctor at the door with coffee; yawns then smiles
        mouth = 'neutral'
        if 2.6 < t < 3.6:
            mouth = 'yawn'
        elif t > 3.6:
            mouth = 'smile'
        if 4.0 < t < 5.0:
            spr, (hx, hy) = doctor(front='wave', back='down', mouth='smile', blink=False)
        else:
            spr, (hx, hy) = doctor(front='coffee', prop='coffee', back='down', mouth=mouth,
                                   blink=(2.6 < t < 3.6) or (6.0 < t < 6.1))
        dx = 30
        paste(img, spr, dx, 256 - 64)
        # coffee steam
        if not (4.0 < t < 5.0):
            for i in range(3):
                u = (t * 0.7 + i / 3) % 1
                sx = dx + hx + 1 + math.sin(u * 8 + i) * 2
                sy = 256 - 64 + hy - 7 - u * 14
                d.point((sx, sy), fill=rgba((255, 255, 255), int(200 * (1 - u))))
        # "zzz" while yawning
        if 2.6 < t < 3.6:
            zt = text_img("Z", (255, 255, 255))
            paste(img, zt, dx + 26, 256 - 72 - int((t - 2.6) * 10))
        camx = lerp(0, 20, ease(t / self.dur))
        view = img.crop((int(camx), 0, int(camx) + W, H))
        caption(view, "06:12 - FIN DE GARDE", 1.0, t, y=24, accent=(255, 200, 90))
        if t > 5.4:
            ts = text_img("À SUIVRE...", (255, 255, 255), shadow=(22, 18, 36), scale=2)
            if int((t - 5.4) * 3) % 2 == 0 or t > 6.2:
                paste(view, ts, (W - ts.width) // 2, 140)
        view = iris(view, t, 0.5, opening=True)
        if t > self.dur - 0.7:
            view = iris(view, t - (self.dur - 0.7), 0.7, opening=False, cx=dx + 17 - camx, cy=256 - 50)
        return view


SCENES = [S1, S2, S3, S4, S5, S6]
