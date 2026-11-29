"""Dr Pixel - Episode 3: 'Le patient orange' (SCP-999, Site-19).
SCP-999 by ProfSnider, SCP Wiki, CC BY-SA 3.0."""
import math, random
from PIL import Image, ImageDraw
from lib import *
from chars import doctor, portrait, limb

ORANGE = (255, 150, 40)
ORANGE_D = (222, 104, 26)
ORANGE_L = (255, 204, 120)


# ============================================================ characters
def blob(t, w=40, h=28, squash=0.0, mood='happy', look=1, arm_l=0.0, arm_r=0.0, alert=False):
    """SCP-999: translucent orange slime. squash>0 flattens, <0 stretches. look=+1 right/-1 left."""
    bw = int(round(w * (1 + squash * 0.35)))
    bh = int(round(h * (1 - squash * 0.4)))
    img = new(bw + 24, bh + 14)
    d = ImageDraw.Draw(img)
    ox, oy = 12, 10
    # pseudopod arms
    for side, a in ((-1, arm_l), (1, arm_r)):
        if a > 0:
            bx = ox + (2 if side < 0 else bw - 2)
            by = oy + bh * 0.55
            ex = bx + side * (6 + 4 * a)
            ey = by - 10 * a
            d.line([bx, by, ex, ey], fill=rgba(ORANGE), width=4)
            d.ellipse([ex - 3, ey - 3, ex + 3, ey + 3], fill=rgba(ORANGE))
    # body: dome
    d.ellipse([ox, oy, ox + bw, oy + bh * 1.6], fill=rgba(ORANGE))
    d.rectangle([ox, oy + bh, ox + bw, oy + bh * 1.7], fill=(0, 0, 0, 0))
    d.rectangle([ox + 2, oy + bh - 3, ox + bw - 2, oy + bh], fill=rgba(ORANGE))
    # shading
    d.ellipse([ox + 2, oy + bh * 0.55, ox + bw - 2, oy + bh + 3], fill=rgba(ORANGE_D))
    d.ellipse([ox + 3, oy + bh * 0.3, ox + bw - 3, oy + bh - 2], fill=rgba(ORANGE))
    d.rectangle([ox + 1, oy + bh - 1, ox + bw - 1, oy + bh], fill=rgba(ORANGE_D))
    # inner bubbles (translucency)
    for i in range(4):
        u = (t * 0.6 + i * 0.27) % 1
        bx = ox + bw * (0.25 + 0.5 * ((i * 0.37) % 1))
        by = oy + bh - u * bh * 0.7
        r = 1 + (i % 2)
        d.ellipse([bx - r, by - r, bx + r, by + r], fill=rgba(ORANGE_L))
    # highlights
    d.ellipse([ox + bw * 0.18, oy + 3, ox + bw * 0.42, oy + 8], fill=rgba(ORANGE_L))
    d.rectangle([ox + bw * 0.22, oy + 4, ox + bw * 0.28, oy + 5], fill=rgba((255, 255, 240)))
    # face
    cx = ox + bw / 2 + look * bw * 0.12
    ey = oy + bh * 0.38
    for sx in (-6, 5):
        if mood == 'laugh':
            d.line([cx + sx - 2, ey + 1, cx + sx, ey - 1, cx + sx + 2, ey + 1], fill=rgba(OUT[:3]), width=1)
        else:
            d.ellipse([cx + sx - 2, ey - 3, cx + sx + 2, ey + 3], fill=rgba(OUT[:3]))
            d.point((cx + sx - 1, ey - 2), fill=rgba((255, 255, 255)))
    my = ey + 5
    if mood in ('happy', 'laugh'):
        d.chord([cx - 5, my - 3, cx + 5, my + 5], 0, 180, fill=rgba((150, 40, 40)))
        d.chord([cx - 3, my + 1, cx + 3, my + 5], 0, 180, fill=rgba((255, 110, 120)))
    elif mood == 'sad':
        d.arc([cx - 4, my + 1, cx + 4, my + 6], 200, 340, fill=rgba(OUT[:3]))
    else:
        d.ellipse([cx - 2, my, cx + 2, my + 3], fill=rgba((150, 40, 40)))
    # cheeks
    d.rectangle([cx - 11, ey + 3, cx - 9, ey + 4], fill=rgba((255, 110, 90)))
    d.rectangle([cx + 8, ey + 3, cx + 10, ey + 4], fill=rgba((255, 110, 90)))
    out = outline(img, rgba((120, 46, 14)))
    if alert:
        d2 = ImageDraw.Draw(out)
        ax = int(cx)
        d2.rectangle([ax - 1, 0, ax + 1, 5], fill=rgba(P['red']))
        d2.rectangle([ax - 1, 7, ax + 1, 8], fill=rgba(P['red']))
    return out


def guard(blink=False, wave=False):
    img = new(30, 62)
    d = ImageDraw.Draw(img)
    cx, by = 14, 4
    BL, BL2, GR = (46, 50, 62), (64, 70, 86), (90, 96, 112)
    for hipx in (cx - 2, cx + 2):
        d.rectangle([hipx - 2, by + 36, hipx + 2, by + 52], fill=rgba(BL))
        d.rectangle([hipx - 2, by + 52, hipx + 3, by + 55], fill=rgba((24, 24, 30)))
    d.rounded_rectangle([cx - 8, by + 16, cx + 8, by + 38], radius=3, fill=rgba(BL2))
    d.rectangle([cx - 6, by + 20, cx + 6, by + 32], fill=rgba(BL))     # vest
    d.rectangle([cx - 5, by + 22, cx - 1, by + 25], fill=rgba(GR))
    d.rectangle([cx + 1, by + 22, cx + 5, by + 25], fill=rgba(GR))
    d.rectangle([cx - 2, by + 27, cx + 2, by + 31], fill=rgba((230, 230, 240)))
    d.point((cx, by + 29), fill=rgba(BL))
    # arms
    if wave:
        limb(d, cx + 6, by + 19, -50, 7, -30, 7, 4, BL2)
    else:
        limb(d, cx + 6, by + 19, 85, 8, -20, 8, 4, BL2)
    limb(d, cx - 6, by + 19, 95, 8, 10, 8, 4, BL)
    # helmet with visor
    d.rectangle([cx - 1, by + 13, cx + 3, by + 16], fill=rgba(P['skin_d']))
    d.rounded_rectangle([cx - 7, by, cx + 7, by + 14], radius=5, fill=rgba(BL))
    d.rectangle([cx - 4, by + 6, cx + 8, by + 10], fill=rgba((60, 200, 220) if not blink else (40, 120, 140)))
    d.line([cx - 3, by + 7, cx + 6, by + 7], fill=rgba((180, 250, 255)))
    return outline(img)


def scientist():
    img = new(26, 40)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([3, 18, 23, 40], radius=4, fill=rgba(P['coat']))
    d.rectangle([3, 18, 7, 40], fill=rgba(P['coat_d']))
    d.rectangle([11, 14, 15, 18], fill=rgba((214, 160, 120)))
    d.rounded_rectangle([6, 2, 20, 16], radius=5, fill=rgba((214, 160, 120)))
    d.rounded_rectangle([5, 0, 21, 6], radius=3, fill=rgba((200, 160, 60)))
    d.rectangle([9, 8, 17, 10], fill=rgba(P['frame']))
    d.rectangle([10, 8, 11, 9], fill=rgba(P['lens'])); d.rectangle([15, 8, 16, 9], fill=rgba(P['lens']))
    d.rectangle([16, 22, 22, 30], fill=rgba((180, 130, 80)))
    d.rectangle([17, 23, 21, 29], fill=rgba((250, 250, 245)))
    return outline(img)


# ============================================================ S1 SITE-19 EXTERIOR (dusk, forest)
class E1:
    dur = 5.8

    def __init__(self):
        r = rng(31)
        sky = dither_grad(W, H, [(0, (24, 30, 60)), (0.4, (60, 70, 110)), (0.7, (130, 110, 140)), (1, (150, 130, 140))], 12)
        d = DR(sky)
        # mountains
        pts = [(0, 170)]
        for x in range(0, W + 20, 20):
            pts.append((x, 120 + r.randint(-20, 25)))
        pts += [(W, 230), (0, 230)]
        d.polygon(pts, fill=rgba((54, 60, 96)))
        pts = [(0, 190)] + [(x, 160 + r.randint(-15, 15)) for x in range(0, W + 15, 15)] + [(W, 240), (0, 240)]
        d.polygon(pts, fill=rgba((40, 48, 80)))
        # pine forest silhouettes (two layers)
        for layer, (base, col, hgt) in enumerate(((205, (30, 40, 62), 30), (225, (20, 28, 46), 40))):
            x = -5
            while x < W + 10:
                hh = hgt + r.randint(-8, 10)
                d.polygon([(x, base), (x + 7, base - hh), (x + 14, base)], fill=rgba(col))
                x += r.randint(6, 11)
        self.sky = sky
        b = new(W, H)
        bd = ImageDraw.Draw(b)
        # ground
        bd.rectangle([0, 248, W, H], fill=rgba((44, 46, 58)))
        bd.rectangle([0, 248, W, 251], fill=rgba((70, 74, 90)))
        # bunker
        bd.polygon([(30, 248), (40, 168), (150, 168), (164, 248)], fill=rgba((120, 124, 132)))
        bd.polygon([(30, 248), (40, 168), (54, 168), (46, 248)], fill=rgba((94, 98, 108)))
        bd.rectangle([36, 160, 156, 168], fill=rgba((100, 104, 114)))
        for y in range(178, 248, 12):
            bd.line([44, y, 154, y], fill=rgba((108, 112, 122)))
        # blast door frame
        bd.rectangle([66, 196, 124, 248], fill=rgba((70, 72, 82)))
        # sign
        bd.rectangle([70, 176, 120, 188], fill=rgba((24, 26, 34)))
        b.alpha_composite(text_img("SITE-19", (240, 240, 245)), (75, 177))
        # warning panels
        for wx in (48, 132):
            bd.rectangle([wx, 202, wx + 12, 214], fill=rgba((240, 200, 40)))
            bd.polygon([(wx + 6, 204), (wx + 10, 212), (wx + 2, 212)], fill=rgba((30, 30, 30)))
            bd.rectangle([wx + 5, 207, wx + 6, 209], fill=rgba((240, 200, 40)))
        # towers
        for tx in (8, 166):
            bd.rectangle([tx, 150, tx + 3, 248], fill=rgba((60, 62, 74)))
            bd.rectangle([tx - 4, 144, tx + 7, 150], fill=rgba((80, 84, 96)))
        # fence
        for fx in range(0, W, 8):
            bd.line([fx, 236, fx, 252], fill=rgba((90, 94, 110)))
        bd.line([0, 238, 28, 238], fill=rgba((90, 94, 110)))
        bd.line([166, 238, W, 238], fill=rgba((90, 94, 110)))
        self.bunker = outline(b)
        self.fog = [(r.uniform(0, W), r.uniform(220, 300), r.uniform(20, 50), r.uniform(3, 8)) for _ in range(10)]
        self.flies = [(r.uniform(0, W), r.uniform(200, 300), r.random()) for _ in range(14)]

    def door(self, img, k):
        d = DR(img)
        x0, x1, y0, y1 = 68, 122, 198, 248
        mid = (x0 + x1) / 2
        gap = k * 28
        if gap > 0:
            d.rectangle([mid - gap, y0, mid + gap, y1], fill=rgba((255, 240, 200)))
            glow(img, mid, 224, 30 * k, (255, 230, 170), 0.35)
        for side in (-1, 1):
            if side < 0:
                a, b2 = x0, mid - gap
            else:
                a, b2 = mid + gap, x1
            if b2 - a < 1:
                continue
            d.rectangle([a, y0, b2, y1], fill=rgba((160, 164, 172)))
            for yy in range(y0 + 4, y1, 8):  # hazard stripes
                d.line([a, yy, b2, yy + 4], fill=rgba((230, 180, 40)))
            d.line([b2 if side < 0 else a, y0, b2 if side < 0 else a, y1], fill=rgba(OUT[:3]))

    def frame(self, t):
        img = self.sky.copy()
        d = DR(img)
        # first stars
        r = rng(9)
        for i in range(25):
            x, y = r.randrange(W), r.randrange(0, 90)
            if math.sin(t * 2 + i) > 0:
                d.point((x, y), fill=rgba((220, 220, 255)))
        img.alpha_composite(self.bunker)
        # searchlights sweeping
        for i, tx in enumerate((10, 168)):
            a = math.radians(-90 + math.sin(t * 0.8 + i * 2.2) * 40)
            L = 260
            p1 = (tx + 2 + math.cos(a - 0.09) * L, 146 + math.sin(a - 0.09) * L)
            p2 = (tx + 2 + math.cos(a + 0.09) * L, 146 + math.sin(a + 0.09) * L)
            d.polygon([(tx + 2, 146), p1, p2], fill=rgba((255, 250, 220), 40))
            d.rectangle([tx - 2, 143, tx + 5, 147], fill=rgba((255, 250, 220)))
        # blinking red tower lights
        if int(t * 2) % 2:
            for tx in (9, 167):
                glow(img, tx + 1, 141, 6, (255, 60, 60), 0.6)
                d.point((tx + 1, 141), fill=rgba((255, 90, 90)))
        # door
        k = ease((t - 3.4) / 1.0)
        self.door(img, k)
        # scanner light
        sc = (60, 255, 120) if t > 3.1 else (255, 60, 60)
        d.rectangle([126, 214, 130, 220], fill=rgba((40, 40, 50)))
        d.rectangle([127, 215, 129, 217], fill=rgba(sc))
        # doctor walks in with bag, stops at scanner, then enters
        if t < 2.6:
            x = lerp(-34, 88, ease_out(t / 2.6))
            spr, _ = doctor(phase=(t * 2.2) % 1, front='down', prop='bag')
        elif t < 3.6:
            x = 88
            spr, _ = doctor(front=(-10, -10) if 2.7 < t < 3.2 else 'down', back='down', prop=None if 2.7 < t < 3.2 else 'bag',
                            blink=(3.3 < t < 3.4))
        else:
            x = 88
            spr, _ = doctor(front='down', prop='bag', mouth='smile')
            fade = clamp((t - 3.9) / 0.7)
            if fade > 0:  # dissolves into the light of the open door
                a = np.array(spr).astype(np.float32)
                a[:, :, :3] = a[:, :, :3] * (1 - fade) + np.array([255, 240, 200]) * fade
                a[:, :, 3] *= (1 - fade * fade)
                spr = Image.fromarray(a.astype(np.uint8))
        if t < 4.6:
            paste(img, spr, x, 248 - 64)
        # fog + fireflies
        for (fx, fy, fw, sp) in self.fog:
            xx = (fx + t * sp) % (W + 60) - 30
            d.ellipse([xx, fy, xx + fw, fy + 6], fill=rgba((180, 190, 220), 40))
        for (fx, fy, p) in self.flies:
            xx = fx + math.sin(t * 1.3 + p * 9) * 6
            yy = fy + math.cos(t * 1.1 + p * 7) * 4
            if math.sin(t * 4 + p * 20) > 0:
                d.point((xx, yy), fill=rgba((230, 255, 140)))
        # title
        if t < 2.8:
            ti = text_img("DR PIXEL", (255, 255, 255), shadow=(22, 18, 36), scale=3)
            yk = ease_out(t / 0.6)
            ty = int(lerp(-40, 52, yk) - ease((t - 2.2) / 0.6) * 120)
            paste(img, ti, (W - ti.width) // 2, ty)
            if t > 0.6:
                st = text_img("ÉPISODE 3", ORANGE, shadow=(22, 18, 36))
                paste(img, st, (W - st.width) // 2, ty + 44)
        caption(img, "SITE-19 - ACCÈS AUTORISÉ", 3.1, t, y=24, accent=(60, 255, 120))
        img = iris(img, t, 0.6, opening=True)
        if t > self.dur - 0.5:
            img = iris(img, t - (self.dur - 0.5), 0.5, opening=False, cx=95, cy=222)
        return img


# ============================================================ S2 ELEVATOR DESCENT
class E2:
    dur = 6.0

    def frame(self, t):
        img = new(W, H, rgba((30, 32, 40)))
        d = DR(img)
        speed = 70 * ease(t / 0.8) * (1 - ease((t - 4.8) / 0.8))
        scroll = 0
        # integrate scroll analytically approx (sample)
        n = 40
        for i in range(n):
            tt = t * i / n
            sp = 70 * ease(tt / 0.8) * (1 - ease((tt - 4.8) / 0.8))
            scroll += sp * t / n
        # shaft walls (scroll upward = going down)
        for y in range(-40, H + 40, 40):
            yy = (y - scroll) % (H + 40) - 20
            d.rectangle([0, yy, W, yy + 2], fill=rgba((48, 52, 64)))
        for x in (8, 26, 154, 168):  # pipes
            d.rectangle([x, 0, x + 5, H], fill=rgba((70, 76, 92)))
            d.line([x + 1, 0, x + 1, H], fill=rgba((100, 108, 126)))
            for y in range(0, H + 60, 60):
                yy = (y - scroll * 1.0) % (H + 60) - 30
                d.rectangle([x - 1, yy, x + 6, yy + 3], fill=rgba((54, 58, 72)))
        # passing level lights + hazard bands
        for y in range(0, H + 160, 160):
            yy = (y - scroll) % (H + 160) - 80
            d.rectangle([34, yy, 146, yy + 6], fill=rgba((230, 180, 40)))
            for sx in range(34, 146, 8):
                d.polygon([(sx, yy), (sx + 4, yy), (sx + 1, yy + 6), (sx - 3, yy + 6)], fill=rgba((30, 30, 34)))
            glow(img, 40, yy + 20, 10, (255, 80, 60), 0.4)
            d.rectangle([38, yy + 18, 42, yy + 22], fill=rgba((255, 90, 70)))
        # elevator cage
        cy0 = 108
        d.rectangle([36, cy0, 144, cy0 + 132], fill=rgba((58, 62, 76)))
        d.rectangle([40, cy0 + 4, 140, cy0 + 128], fill=rgba((84, 90, 108)))
        glow(img, 90, cy0 + 10, 40, (255, 240, 200), 0.25)
        d.rectangle([80, cy0 + 4, 100, cy0 + 7], fill=rgba((255, 245, 210)))
        # panel with floor counter
        level = min(9, 1 + int(scroll / 34))
        d.rectangle([118, cy0 + 40, 136, cy0 + 70], fill=rgba((30, 32, 40)))
        d.rectangle([120, cy0 + 42, 134, cy0 + 52], fill=rgba((10, 20, 14)))
        img.alpha_composite(text_img("-" + str(level), (60, 255, 120)), (120, cy0 + 41))
        for i in range(3):
            d.rectangle([122 + i * 4, cy0 + 58, 124 + i * 4, cy0 + 60], fill=rgba((200, 60, 60) if i == level % 3 else (90, 90, 100)))
        # floor
        d.rectangle([40, cy0 + 120, 140, cy0 + 128], fill=rgba((46, 50, 62)))
        shake = 1 if speed > 30 and int(t * 20) % 2 else 0
        # characters
        g = guard(blink=(2.0 < t < 2.1))
        paste(img, g, 92, cy0 + 120 - 59 + shake)
        spr, _ = doctor(front='down', prop='bag', blink=(1.2 < t < 1.3 or 4.0 < t < 4.1),
                        mouth='neutral' if t < 3.6 else 'smile', bob=shake)
        paste(img, spr, 52, cy0 + 120 - 64)
        # bars of the cage door (front)
        for bx in range(40, 141, 10):
            d.line([bx, cy0 + 4, bx, cy0 + 128], fill=rgba((40, 42, 52), 190))
        d.rectangle([36, cy0, 144, cy0 + 4], fill=rgba((58, 62, 76)))
        d.rectangle([36, cy0 + 128, 144, cy0 + 132], fill=rgba((58, 62, 76)))
        # speed streaks
        if speed > 40:
            r = rng(int(t * 30))
            for i in range(6):
                x = r.choice([r.uniform(0, 34), r.uniform(146, W)])
                y = r.uniform(0, H)
                d.line([x, y, x, y + 14], fill=rgba((200, 210, 230), 90))
        caption(img, "NIVEAU -9 : CONFINEMENT", 0.6, t, y=270, accent=(230, 180, 40))
        # arrival flash
        if 5.2 < t < 5.35:
            img = letterbox_flash(img, 0.3)
        img = iris(img, t, 0.4, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False, cx=70, cy=200)
        return img


# ============================================================ S3 CONTAINMENT ROOM: meet SCP-999
class E3:
    dur = 6.6

    def __init__(self):
        bg = new(W, H, rgba((236, 214, 226)))
        d = DR(bg)
        # padded wall panels
        for x in range(0, W, 30):
            for y in range(40, 236, 32):
                d.rounded_rectangle([x + 2, y + 2, x + 28, y + 30], radius=5, fill=rgba((246, 228, 238)))
                d.point((x + 15, y + 16), fill=rgba((210, 180, 200)))
        d.rectangle([0, 0, W, 40], fill=rgba((90, 94, 112)))
        d.rectangle([0, 236, W, H], fill=rgba((200, 220, 240)))
        for x in range(0, W, 18):
            d.line([x, 236, x, H], fill=rgba((184, 206, 230)))
        d.line([0, 236, W, 236], fill=rgba((150, 170, 200)))
        # observation window
        d.rectangle([104, 52, 172, 96], fill=rgba((70, 74, 90)))
        d.rectangle([107, 55, 169, 93], fill=rgba((40, 60, 90)))
        bg.alpha_composite(scientist(), (126, 56))
        d.polygon([(107, 55), (120, 55), (107, 70)], fill=rgba((255, 255, 255), 60))
        # sign SCP-999
        d.rectangle([14, 52, 82, 66], fill=rgba((40, 40, 50)))
        bg.alpha_composite(text_img("SCP-999", ORANGE), (27, 53))
        # toys: rubber duck, blocks, plush bear
        d.rectangle([150, 222, 160, 236], fill=rgba((90, 160, 240)))
        d.rectangle([160, 226, 170, 236], fill=rgba((240, 90, 110)))
        d.rectangle([155, 212, 165, 222], fill=rgba((120, 210, 120)))
        d.ellipse([12, 222, 26, 236], fill=rgba((180, 130, 80)))
        d.ellipse([15, 212, 25, 224], fill=rgba((180, 130, 80)))
        d.ellipse([14, 210, 18, 214], fill=rgba((180, 130, 80)))
        d.ellipse([22, 210, 26, 214], fill=rgba((180, 130, 80)))
        # ceiling camera
        d.rectangle([84, 40, 96, 46], fill=rgba((40, 40, 50)))
        self.bg = outline(bg)

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        if int(t * 2) % 2:
            d.point((93, 43), fill=rgba((255, 60, 60)))
        # rolling ball
        bx = 60 + math.sin(t * 1.2) * 20
        d.ellipse([bx - 5, 226, bx + 5, 236], fill=rgba((255, 220, 60)))
        d.line([bx - 5, 231, bx + 5, 231], fill=rgba((240, 90, 110)))
        # sliding door on the left
        dk = ease(t / 0.6) * (1 - ease((t - 1.4) / 0.5))
        d.rectangle([0, 130, 6 + 20 * (1 - dk), 236], fill=rgba((150, 156, 170)))
        # doctor enters
        x = lerp(-30, 30, ease_out(clamp((t - 0.2) / 1.2)))
        startled = 2.6 < t < 3.4
        if t < 1.4:
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag')
        else:
            spr, _ = doctor(front='wave' if 4.6 < t else ('point' if startled else 'down'),
                            prop=None if (4.6 < t or startled) else 'bag',
                            mouth='open' if startled else ('smile' if t > 3.4 else 'neutral'),
                            bob=-3 if 2.6 < t < 2.8 else 0, blink=(2.0 < t < 2.08))
        paste(img, spr, x, 236 - 64)
        if startled:
            d.rectangle([x + 16, 158, x + 18, 165], fill=rgba(P['red']))
            d.rectangle([x + 16, 167, x + 18, 168], fill=rgba(P['red']))
        # SCP-999: idle bounce, notices, hops to doctor, hugs
        if t < 2.4:
            hop = abs(math.sin(t * 4)) * 4
            sq = 0.4 if hop < 0.6 else -0.1
            bxp, byp = 122, 236
            look = 1
            alert = t > 1.8
        elif t < 3.6:
            k = (t - 2.4) / 1.2
            # three hops toward the doctor
            hk = (k * 3) % 1
            hop = math.sin(hk * math.pi) * 16
            sq = 0.5 if hk < 0.12 or hk > 0.9 else -0.25
            bxp = lerp(122, 62, k)
            byp = 236
            look = -1
            alert = False
        else:
            hop = abs(math.sin(t * 6)) * 2
            sq = 0.15
            bxp, byp, look, alert = 62, 236, -1, False
        arms = ease((t - 3.7) / 0.4)
        b = blob(t, 36, 26, squash=sq, mood='happy', look=look, arm_l=arms, arm_r=arms * 0.6, alert=alert)
        paste(img, b, bxp - b.width / 2 + 18, byp - b.height + 4 - hop)
        # hearts when hugging
        if t > 3.8:
            for i in range(4):
                u = ((t - 3.8) * 0.7 + i / 4) % 1
                hx = 70 + math.sin(u * 7 + i) * 10 + i * 6
                hy = 196 - u * 50
                c = (255, 110, 140)
                d.point([(hx, hy), (hx + 2, hy), (hx - 1, hy + 1), (hx + 1, hy + 1), (hx + 3, hy + 1),
                         (hx, hy + 2), (hx + 1, hy + 2), (hx + 2, hy + 2), (hx + 1, hy + 3)], fill=rgba(c))
        caption(img, "SCP-999 - CLASSE : SÛR", 0.6, t, y=24, accent=ORANGE)
        caption(img, "LE PATIENT DU JOUR !", 4.0, t, y=280, accent=P['scrub'])
        img = iris(img, t, 0.4, opening=True)
        if t > self.dur - 0.08:
            img = letterbox_flash(img, 0.7)
        return img


# ============================================================ S4 CHECK-UP (medium shot x2)
class E4:
    dur = 6.6

    def __init__(self):
        self.base = E3().bg

    def frame(self, t):
        img = self.base.copy()
        d = DR(img)
        # scale platform
        d.rectangle([84, 230, 132, 236], fill=rgba((180, 186, 200)))
        d.rectangle([84, 236, 132, 238], fill=rgba((120, 126, 146)))
        # display
        d.line([132, 230, 132, 190], fill=rgba((120, 126, 146)))
        d.rectangle([108, 178, 138, 190], fill=rgba((30, 32, 40)))
        val = 54 if t > 3.2 else int((t * 97) % 99)
        img.alpha_composite(text_img(str(val), (60, 255, 120)), (110, 177))
        if t > 3.2:
            img.alpha_composite(text_img("KG", (60, 255, 120)), (123, 177))
        # blob on scale, giggling jiggle when stethoscope touches
        touching = 1.2 < t < 3.0 or 4.0 < t
        jig = math.sin(t * 22) * 0.12 if touching else math.sin(t * 3) * 0.05
        mood = 'laugh' if touching else 'happy'
        b = blob(t, 36, 26, squash=jig, mood=mood, look=-1, arm_l=0.3 if touching else 0, arm_r=0.5 if touching else 0)
        paste(img, b, 108 - b.width / 2, 232 - b.height + 4)
        # doctor: stethoscope on blob, then thermometer (clipboard) notes
        if t < 3.4:
            pose = 'steth' if t > 0.8 else 'down'
            spr, _ = doctor(front=pose, prop='steth' if pose == 'steth' else None, mouth='neutral' if t < 2.0 else 'smile',
                            blink=(0.5 < t < 0.58))
        else:
            spr, _ = doctor(front='clip', prop='clip', mouth='smile', blink=(5.0 < t < 5.08))
        paste(img, spr, 62, 236 - 64)
        # giggles
        if touching:
            for i, word in enumerate(("HI", "HI")):
                u = ((t * 0.9) + i * 0.5) % 1
                ti = text_img(word, ORANGE_D)
                paste(img, ti, 99 + i * 17 + math.sin(u * 6) * 2, 197 - u * 6)
        # tick marks appearing on clipboard result
        view = img.crop((46, 130, 166, 343 - 130 + 130)) if False else img.crop((50, 150, 140, 310))
        view = view.resize((W, H), Image.NEAREST)
        caption(view, "BILAN DE SANTÉ", 0.3, t, y=22, accent=P['scrub'])
        if t > 4.0:
            caption(view, "54 KG - TOUT EST PARFAIT !", 4.0, t, y=286, accent=(60, 255, 120))
        view = iris(view, t, 0.3, opening=True)
        return view


# ============================================================ S5 TICKLE ATTACK (euphoria)
class E5:
    dur = 6.0

    def frame(self, t):
        # euphoric pastel stripes cycling
        yy, xx = np.mgrid[0:H, 0:W]
        band = ((xx * 0.6 + yy + t * 40) // 18).astype(int) % 5
        pal = np.array([[255, 196, 120], [255, 170, 190], [190, 210, 255], [200, 250, 200], [255, 236, 150]], np.uint8)
        a = np.zeros((H, W, 4), np.uint8)
        a[:, :, :3] = pal[band]
        a[:, :, 3] = 255
        img = Image.fromarray(a)
        d = DR(img)
        # floor
        d.rectangle([0, 236, W, H], fill=rgba((200, 220, 240)))
        d.line([0, 236, W, 236], fill=rgba((150, 170, 200)))
        # pounce 0..1.0, envelop 1.0+
        if t < 1.0:
            spr, _ = doctor(front='point', mouth='open', bob=0)
            paste(img, spr, 60, 236 - 64)
            k = t / 1.0
            bx = lerp(140, 78, k)
            by = 236 - math.sin(k * math.pi) * 60
            b = blob(t, 36, 26, squash=-0.3, mood='happy', look=-1, arm_l=1, arm_r=1)
            paste(img, b, bx - b.width / 2, by - b.height + 4)
        else:
            shake = (int(t * 16) % 2) * 2 - 1
            laugh = int(t * 8) % 2
            spr, _ = doctor(front='down', mouth='open' if laugh else 'smile', blink=True, bob=-laugh)
            paste(img, spr, 60 + shake, 236 - 64)
            # blob wraps the doctor up to the neck
            wob = math.sin(t * 14) * 2
            k = ease((t - 1.0) / 0.4)
            top = lerp(222, 192, k)
            lay = new(W, H)
            ld = ImageDraw.Draw(lay)
            ld.rounded_rectangle([60 + 4 - wob, top + wob, 60 + 34 + wob, 238], radius=10, fill=rgba(ORANGE))
            ld.rounded_rectangle([60 + 7 - wob, top + 4 + wob, 60 + 31 + wob, 236], radius=8, fill=rgba(ORANGE_L))
            ld.rounded_rectangle([60 + 9 - wob, top + 8 + wob, 60 + 29 + wob, 236], radius=6, fill=rgba(ORANGE))
            # pseudopods tickling
            for i in range(3):
                ang = t * 10 + i * 2
                px = 64 + 30 * (i / 2) + math.cos(ang) * 3
                py = top + 10 + i * 10 + math.sin(ang) * 3
                ld.ellipse([px - 3, py - 3, px + 3, py + 3], fill=rgba(ORANGE))
            # blob face on its front
            fx, fy = 75 + wob, min(top + 18, 222)
            ld.ellipse([fx - 7, fy - 3, fx - 3, fy + 3], fill=rgba(OUT[:3]))
            ld.ellipse([fx + 3, fy - 3, fx + 7, fy + 3], fill=rgba(OUT[:3]))
            ld.chord([fx - 5, fy + 2, fx + 5, fy + 10], 0, 180, fill=rgba((150, 40, 40)))
            lay = outline(lay, rgba((120, 46, 14)))
            img.alpha_composite(lay)
            # bubbles of laughter
            words = ["HA", "HA", "HA", "HI"]
            for i, w in enumerate(words):
                u = ((t - 1.0) * 0.8 + i * 0.25) % 1
                ti = text_img(w, (120, 40, 90), shadow=(255, 255, 255))
                paste(img, ti, 104 + math.sin(u * 8 + i) * 8 + (i % 2) * 22, 200 - u * 120)
            # sparkles
            r = rng(int(t * 10))
            for i in range(8):
                sx, sy = r.uniform(20, 170), r.uniform(60, 230)
                d.line([sx - 2, sy, sx + 2, sy], fill=rgba((255, 255, 255)))
                d.line([sx, sy - 2, sx, sy + 2], fill=rgba((255, 255, 255)))
        caption(img, "ATTENTION : CHATOUILLES !", 0.8, t, y=24, accent=(255, 110, 140))
        caption(img, "EFFET : FOU RIRE GARANTI", 3.2, t, y=280, accent=ORANGE)
        img = iris(img, t, 0.2, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False, cx=78, cy=200)
        return img


# ============================================================ S6 GOODBYE THROUGH THE WINDOW
class E6:
    dur = 7.2

    def __init__(self):
        bg = new(W, H, rgba((60, 64, 80)))
        d = DR(bg)
        for x in range(0, W, 24):
            d.line([x, 0, x, 250], fill=rgba((52, 56, 70)))
        d.rectangle([0, 250, W, H], fill=rgba((40, 42, 54)))
        d.line([0, 250, W, 250], fill=rgba((90, 96, 116)))
        # big window into the containment room
        d.rectangle([56, 70, 176, 200], fill=rgba((30, 32, 40)))
        d.rectangle([60, 74, 172, 196], fill=rgba((236, 214, 226)))
        for x in range(60, 172, 28):
            for y in range(74, 196, 30):
                d.rounded_rectangle([x + 2, y + 2, x + 26, y + 28], radius=5, fill=rgba((246, 228, 238)))
        d.rectangle([60, 180, 172, 196], fill=rgba((200, 220, 240)))
        # pipes + hazard stripe
        d.rectangle([0, 230, W, 236], fill=rgba((230, 180, 40)))
        for sx in range(0, W, 10):
            d.polygon([(sx, 230), (sx + 5, 230), (sx + 1, 236), (sx - 4, 236)], fill=rgba((30, 30, 34)))
        d.rectangle([0, 40, W, 46], fill=rgba((90, 96, 116)))
        self.bg = outline(bg)

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        # blob behind glass: waves, then presses face to glass
        squish = ease((t - 2.4) / 0.4) * (1 - ease((t - 4.0) / 0.4))
        b = blob(t, 40, 30, squash=0.1 + squish * 0.6, mood='happy', look=-1,
                 arm_l=0.6 + 0.4 * math.sin(t * 8), arm_r=0.3)
        paste(img, b, 116 - b.width / 2, 194 - b.height + 4)
        # glass reflections
        d.polygon([(60, 74), (80, 74), (60, 100)], fill=rgba((255, 255, 255), 50))
        d.polygon([(110, 196), (150, 74), (160, 74), (120, 196)], fill=rgba((255, 255, 255), 30))
        # red light rotating
        a = t * 5
        glow(img, 30, 52, 12 + 4 * abs(math.sin(a)), (255, 60, 60), 0.35)
        d.rectangle([27, 46, 33, 52], fill=rgba((255, 80, 80)))
        # doctor outside, stains on coat, waves goodbye then walks off
        if t < 4.4:
            spr, _ = doctor(front='wave' if int(t * 3) % 2 else 'thumb', mouth='smile', stains=True,
                            blink=(1.6 < t < 1.7))
            x = 18
        else:
            x = lerp(18, -40, ease((t - 4.4) / 1.6))
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag', stains=True, mouth='smile')
            spr = spr.transpose(FLIP)
        paste(img, spr, x, 250 - 64)
        caption(img, "SCP-999 : EN PLEINE FORME", 0.5, t, y=22, accent=(60, 255, 120))
        if t > 4.8:
            ts = text_img("À SUIVRE...", (255, 255, 255), shadow=(22, 18, 36), scale=2)
            if int((t - 4.8) * 3) % 2 == 0 or t > 5.6:
                paste(img, ts, (W - ts.width) // 2, 116)
        # credits (CC BY-SA attribution)
        c1 = text_img("SCP-999 : PROFSNIDER", (200, 204, 220))
        c2 = text_img("SCP WIKI - CC BY-SA 3.0", (200, 204, 220))
        paste(img, c1, (W - c1.width) // 2, 286)
        paste(img, c2, (W - c2.width) // 2, 298)
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.7:
            img = iris(img, t - (self.dur - 0.7), 0.7, opening=False, cx=116, cy=170)
        return img


SCENES = [E1, E2, E3, E4, E5, E6]


META = {
    "title": "Dr Pixel - Épisode 3 : Le patient orange (SCP-999)",
    "file": "DrPixel-EP003-SCP-999.mp4",
    "voice": "Charon",
    "tiktok_title": "Dr Pixel soigne SCP-999",
    "caption": ("Le docteur Pixel doit examiner SCP-999, la créature la plus gentille de la Fondation... "
                "mais elle adore les chatouilles 🧡 Tu voudrais la rencontrer ? "
                "#scp #scpfoundation #scp999 #pixelart #animation "
                "· SCP-999 par ProfSnider, scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "Ce soir, le docteur Pixel est convoqué au Site 19, une base secrète de la Fondation SCP, cachée au fond de la forêt.",
     "say": "Ce soir, le docteur Pixel est convoqué au site dix-neuf, une base secrète de la Fondation S.C.P., cachée au fond de la forêt."},
    {"text": "Escorté par un garde, il descend jusqu'au niveau moins neuf, là où la Fondation garde ses créatures les plus étranges."},
    {"text": "Son patient du jour, c'est SCP-999, une grosse masse de gelée orange de classe Sûr, joueuse comme un chiot, qui adore les câlins.",
     "say": "Son patient du jour, c'est S.C.P. neuf neuf neuf, une grosse masse de gelée orange de classe Sûr, joueuse comme un chiot, qui adore les câlins."},
    {"text": "Le bilan commence, cinquante-quatre kilos sur la balance, et à chaque coup de stéthoscope, la créature pouffe de rire."},
    {"text": "Mais attention, SCP-999 adore les chatouilles, et son simple contact rend tellement heureux qu'il devient impossible de garder son sérieux.",
     "say": "Mais attention, S.C.P. neuf neuf neuf adore les chatouilles, et son simple contact rend tellement heureux qu'il devient impossible de garder son sérieux."},
    {"text": "Verdict, patient en pleine forme. Le docteur repart couvert de gelée, avec le sourire. Abonne-toi pour la prochaine consultation du docteur Pixel."},
]
