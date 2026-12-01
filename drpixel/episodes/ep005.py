"""Dr Pixel - Episode 5: 'Le bain d'acide' (SCP-682).
SCP-682 by Dr Gears and Epic Phail Spy, SCP Wiki, CC BY-SA 3.0."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from lib import *
from chars import doctor, portrait, limb

ACID = (126, 232, 84)
ACID_D = (52, 140, 60)
ACID_DD = (24, 70, 40)
ACID_L = (200, 255, 160)
KETER = (230, 50, 60)
STEEL = (92, 98, 112)
STEEL_D = (60, 64, 78)
STEEL_L = (140, 148, 164)
EYE = (255, 196, 40)


# ============================================================ helpers
def beast(w=110, h=46, eye=0.0, glow_eye=True, col=(14, 34, 24)):
    """SCP-682 suggested only as a dark reptilian silhouette (curled, submerged). eye: 0 closed .. 1 open."""
    img = new(w + 10, h + 10)
    d = ImageDraw.Draw(img)
    ox, oy = 5, 5
    # long body + tail curled
    d.ellipse([ox + 20, oy + 14, ox + w - 18, oy + h], fill=rgba(col))
    d.polygon([(ox + 24, oy + 30), (ox, oy + h - 4), (ox + 6, oy + h), (ox + 34, oy + h - 6)], fill=rgba(col))
    # head with long jaw pointing right
    d.polygon([(ox + w - 34, oy + 16), (ox + w - 6, oy + 20), (ox + w, oy + 28), (ox + w - 8, oy + 32),
               (ox + w - 36, oy + 36)], fill=rgba(col))
    d.line([ox + w - 30, oy + 28, ox + w - 4, oy + 28], fill=rgba((6, 16, 12)))
    # dorsal spines
    for i in range(8):
        sx = ox + 28 + i * 8
        sy = oy + 15 + abs(i - 4) * 1.2
        d.polygon([(sx, sy + 2), (sx + 3, sy - 6), (sx + 6, sy + 2)], fill=rgba(col))
    # limbs (claws hinted)
    for lx in (ox + 36, ox + w - 46):
        d.polygon([(lx, oy + h - 4), (lx - 4, oy + h + 3), (lx + 8, oy + h + 3), (lx + 6, oy + h - 4)], fill=rgba(col))
    # eye
    ex, ey = ox + w - 22, oy + 21
    if eye > 0.05:
        hh = max(1, int(round(3 * eye)))
        d.ellipse([ex - 3, ey - hh, ex + 3, ey + hh], fill=rgba(EYE))
        d.line([ex, ey - hh + 1, ex, ey + hh - 1], fill=rgba((20, 10, 0)))
    out = outline(img, rgba((8, 20, 14)))
    if eye > 0.05 and glow_eye:
        glow(out, ex, ey, 7 * eye, EYE, 0.35)
    return out


def bubbles(d, t, x0, x1, y0, y1, n=14, seed=1, col=ACID_L, speed=24):
    r = rng(seed)
    for i in range(n):
        bx = r.uniform(x0, x1)
        sp = r.uniform(0.6, 1.4) * speed
        ph = r.random()
        y = y1 - ((t * sp + ph * (y1 - y0)) % (y1 - y0))
        bx += math.sin(t * 3 + i) * 1.2
        s = 1 if i % 3 else 2
        bx, y = int(bx), int(y)
        d.rectangle([bx, y, bx + s, y + s - 1], fill=rgba(col))


def agent(phase=None, facing=-1, col=(40, 44, 62)):
    """Response-team agent in dark armour (simple silhouette, visor glow)."""
    img = new(26, 50)
    d = ImageDraw.Draw(img)
    cx, by = 12, 3
    s = math.sin(phase * 2 * math.pi) if phase is not None else 0
    for hipx, ang in ((cx - 2, 90 + s * 30), (cx + 2, 90 - s * 30)):
        _, (fx, fy) = limb(d, hipx, by + 30, ang, 7, 0, 8, 4, (34, 36, 48))
        d.rectangle([fx - 2, fy, fx + 3, fy + 2], fill=rgba((16, 16, 22)))
    d.rounded_rectangle([cx - 6, by + 13, cx + 6, by + 31], radius=2, fill=rgba(col))
    d.rectangle([cx - 4, by + 16, cx + 4, by + 24], fill=rgba((54, 60, 82)))
    d.rectangle([cx - 1, by + 18, cx + 1, by + 20], fill=rgba(KETER))
    limb(d, cx + 4, by + 16, 30 + s * 20, 6, -60, 6, 4, col)
    d.rounded_rectangle([cx - 6, by + 1, cx + 6, by + 13], radius=5, fill=rgba(col))
    d.rectangle([cx - 1, by + 5, cx + 7, by + 8], fill=rgba((255, 90, 90)))
    img = outline(img)
    return img if facing > 0 else img.transpose(FLIP)


def snow(d, t, seed, n=60, wind=10, col=(240, 244, 255)):
    r = rng(seed)
    for i in range(n):
        x0, y0, sp = r.uniform(0, W), r.uniform(0, H), r.uniform(16, 34)
        y = (y0 + t * sp) % H
        x = (x0 + t * wind + math.sin(t * 1.5 + i) * 3) % W
        d.point((x, y), fill=rgba(col))
        if i % 5 == 0:
            d.point((x + 1, y), fill=rgba(col))


# ============================================================ S1 SNOWY MOUNTAIN PLANT (wide)
class E1:
    dur = 6.0

    def __init__(self):
        r = rng(682)
        sky = dither_grad(W, H, [(0, (10, 14, 36)), (0.45, (34, 46, 84)), (0.8, (70, 86, 124)), (1, (90, 104, 140))], 12)
        d = DR(sky)
        # snowy peaks
        for (base, amp, col, cap) in ((150, 60, (58, 70, 108), (210, 220, 240)), (190, 40, (44, 54, 88), (180, 194, 224))):
            pts = [(0, H)]
            xs = list(range(-10, W + 30, 30))
            tops = []
            for x in xs:
                y = base - r.randint(0, amp)
                pts.append((x, y)); tops.append((x, y))
            pts.append((W, H))
            d.polygon(pts, fill=rgba(col))
            for (x, y) in tops:
                d.polygon([(x - 7, y + 10), (x, y), (x + 7, y + 10), (x + 3, y + 8), (x, y + 12), (x - 3, y + 8)],
                          fill=rgba(cap))
        self.sky = sky
        b = new(W, H)
        bd = ImageDraw.Draw(b)
        # snowy ground
        bd.rectangle([0, 246, W, H], fill=rgba((226, 232, 246)))
        bd.rectangle([0, 246, W, 249], fill=rgba((250, 252, 255)))
        for x in range(0, W, 23):
            bd.line([x, 262 + (x % 7), x + 10, 262 + (x % 7)], fill=rgba((196, 206, 230)))
        # plant: main block
        bd.rectangle([46, 170, 172, 246], fill=rgba((112, 116, 128)))
        bd.rectangle([46, 170, 58, 246], fill=rgba((88, 92, 106)))
        bd.rectangle([42, 164, 176, 170], fill=rgba((236, 240, 250)))  # snow on roof
        for y in range(182, 246, 14):
            bd.line([58, y, 172, y], fill=rgba((100, 104, 116)))
        # three acid tanks (cylinders) with green gauge windows
        for i, tx in enumerate((64, 98, 132)):
            bd.rectangle([tx, 122, tx + 26, 170], fill=rgba(STEEL))
            bd.rectangle([tx, 122, tx + 5, 170], fill=rgba(STEEL_D))
            bd.ellipse([tx, 116, tx + 26, 128], fill=rgba((236, 240, 250)))
            bd.rectangle([tx + 11, 130, tx + 15, 164], fill=rgba(ACID_DD))
            for yy in range(132, 168, 12):
                bd.line([tx + 1, yy, tx + 25, yy], fill=rgba(STEEL_D))
        # chimney
        bd.rectangle([156, 92, 164, 164], fill=rgba((84, 88, 100)))
        bd.rectangle([155, 100, 165, 103], fill=rgba(KETER))
        # door
        bd.rectangle([102, 204, 130, 246], fill=rgba((54, 58, 70)))
        # hazard sign
        bd.rectangle([70, 196, 88, 214], fill=rgba((240, 200, 40)))
        bd.polygon([(79, 199), (86, 211), (72, 211)], fill=rgba((30, 30, 30)))
        bd.rectangle([78, 203, 79, 207], fill=rgba((240, 200, 40)))
        # pine trees in snow
        for px in (6, 22, 176):
            bd.polygon([(px, 248), (px + 8, 206), (px + 16, 248)], fill=rgba((26, 52, 54)))
            bd.polygon([(px + 4, 230), (px + 8, 214), (px + 12, 230)], fill=rgba((230, 236, 250)))
        self.plant = outline(b)

    def frame(self, t):
        img = self.sky.copy()
        d = DR(img)
        r = rng(5)
        for i in range(30):
            x, y = r.randrange(W), r.randrange(0, 100)
            if math.sin(t * 2.5 + i * 1.7) > -0.2:
                d.point((x, y), fill=rgba((220, 226, 255)))
        img.alpha_composite(self.plant)
        d = DR(img)
        # bubbling gauges in tanks
        for i, tx in enumerate((64, 98, 132)):
            lvl = 136 + math.sin(t * 2 + i) * 3
            d.rectangle([tx + 12, lvl, tx + 14, 163], fill=rgba(ACID))
            if int(t * 4 + i) % 3 == 0:
                d.point((tx + 13, lvl + 4), fill=rgba(ACID_L))
        glow(img, 111, 150, 34, ACID, 0.12)
        # chimney steam
        for i in range(6):
            u = (t * 0.35 + i / 6) % 1
            sx = 160 + u * 18 + math.sin(u * 6 + i) * 3
            sy = 90 - u * 60
            rr = 3 + u * 7
            d.ellipse([sx - rr, sy - rr, sx + rr, sy + rr], fill=rgba((220, 226, 240), int(150 * (1 - u))))
        # warning beacon on chimney
        if int(t * 2) % 2:
            glow(img, 160, 90, 7, KETER, 0.6)
            d.rectangle([159, 89, 161, 91], fill=rgba((255, 110, 110)))
        # door opens (yellow light)
        k = ease((t - 3.6) / 0.8)
        if k > 0:
            d.rectangle([116 - 13 * k, 205, 116 + 13 * k, 246], fill=rgba((255, 236, 180)))
            glow(img, 116, 230, 22 * k, (255, 230, 160), 0.3)
        # doctor walks through the snow with his bag, footprints behind
        x = lerp(-34, 96, ease_out(clamp(t / 3.2)))
        for fx in range(-20, int(x) + 8, 7):
            d.rectangle([fx, 248 + (fx // 7) % 2 * 2, fx + 2, 249 + (fx // 7) % 2 * 2], fill=rgba((180, 192, 222)))
        if t < 3.2:
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag', mouth='neutral')
        else:
            spr, _ = doctor(front='down', back=(80, -60) if 3.4 < t < 4.4 else 'down', prop='bag',
                            mouth='smile' if t > 4.4 else 'neutral', blink=(3.9 < t < 4.0))
        if t < 4.9:
            paste(img, spr, x, 248 - 64)
        else:
            fade = clamp((t - 4.9) / 0.5)
            a = np.array(spr).astype(np.float32)
            a[:, :, 3] *= (1 - fade)
            paste(img, Image.fromarray(a.astype(np.uint8)), x, 248 - 64)
        # breath puffs in the cold
        if t < 3.2 and int(t * 3) % 2:
            d.ellipse([x + 33, 190, x + 37, 193], fill=rgba((240, 244, 255), 160))
        snow(d, t, 11, n=70, wind=-8)
        # title
        if t < 2.9:
            ti = text_img("DR PIXEL", (255, 255, 255), shadow=(22, 18, 36), scale=3)
            yk = ease_out(t / 0.6)
            ty = int(lerp(-40, 40, yk) - ease((t - 2.3) / 0.6) * 120)
            paste(img, ti, (W - ti.width) // 2, ty)
            if t > 0.6:
                st = text_img("ÉPISODE 5", ACID, shadow=(22, 18, 36))
                paste(img, st, (W - st.width) // 2, ty + 44)
        caption(img, "ZONE DE HAUTE SÉCURITÉ", 3.2, t, y=24, accent=KETER)
        img = iris(img, t, 0.6, opening=True)
        if t > self.dur - 0.5:
            img = iris(img, t - (self.dur - 0.5), 0.5, opening=False, cx=116, cy=226)
        return img


# ============================================================ S2 CATWALK OVER ACID PIPES (travelling)
class E2:
    dur = 6.4
    WW = 400

    def __init__(self):
        WW = self.WW
        bg = new(WW, H, rgba((30, 34, 46)))
        d = DR(bg)
        # riveted wall panels
        for x in range(0, WW, 40):
            d.rectangle([x + 1, 30, x + 39, 206], fill=rgba((40, 44, 58)))
            for y in (34, 200):
                d.point((x + 4, y), fill=rgba((70, 76, 92))); d.point((x + 36, y), fill=rgba((70, 76, 92)))
        # big horizontal pipes with glass sections
        for py in (60, 100):
            d.rectangle([0, py, WW, py + 12], fill=rgba(STEEL))
            d.line([0, py + 2, WW, py + 2], fill=rgba(STEEL_L))
            d.line([0, py + 11, WW, py + 11], fill=rgba(STEEL_D))
            for gx in range(30, WW, 90):
                d.rectangle([gx, py + 2, gx + 30, py + 10], fill=rgba(ACID_D))
                d.rectangle([gx - 3, py - 1, gx, py + 13], fill=rgba(STEEL_D))
                d.rectangle([gx + 30, py - 1, gx + 33, py + 13], fill=rgba(STEEL_D))
        # vertical pipes
        for vx in (12, 150, 270, 380):
            d.rectangle([vx, 0, vx + 6, 210], fill=rgba((70, 76, 92)))
            d.line([vx + 1, 0, vx + 1, 210], fill=rgba((104, 110, 128)))
        # warning signs: silence
        for sx in (70, 220, 330):
            d.rectangle([sx - 2, 132, sx + 46, 152], fill=rgba((240, 200, 40)))
            d.rectangle([sx, 134, sx + 44, 150], fill=rgba((30, 30, 34)))
            bg.alpha_composite(text_img("SILENCE", (240, 200, 40)), (sx + 2, 136))
        # catwalk railing + grating
        d.rectangle([0, 246, WW, 252], fill=rgba((80, 86, 100)))
        for gx in range(0, WW, 4):
            d.line([gx, 247, gx, 251], fill=rgba((56, 60, 74)))
        d.line([0, 222, WW, 222], fill=rgba((150, 156, 170)))
        for px in range(0, WW, 24):
            d.line([px, 222, px, 246], fill=rgba((120, 126, 140)))
        # deep acid pit below
        d.rectangle([0, 253, WW, H], fill=rgba(ACID_DD))
        self.bg = outline(bg)

    def frame(self, t):
        WW = self.WW
        world = self.bg.copy()
        d = DR(world)
        # flowing liquid in glass sections
        for py in (60, 100):
            for gx in range(30, WW, 90):
                off = int(t * 30 + gx) % 8
                for k in range(gx + off - 8, gx + 30, 8):
                    if gx <= k < gx + 28:
                        d.rectangle([k, py + 4, k + 2, py + 7], fill=rgba(ACID))
        # acid pit glow + bubbles
        for x in range(0, WW, 6):
            yy = 256 + math.sin(t * 3 + x * 0.2) * 2
            d.rectangle([x, yy, x + 5, yy + 2], fill=rgba(ACID_D))
        bubbles(d, t, 0, WW, 258, H, n=30, seed=3, col=ACID, speed=12)
        # steam vents
        for vx in (150, 270):
            for i in range(4):
                u = (t * 0.8 + i / 4) % 1
                rr = 2 + u * 6
                d.ellipse([vx + 3 - rr + u * 6, 210 - u * 30 - rr, vx + 3 + rr + u * 6, 210 - u * 30 + rr],
                          fill=rgba((200, 230, 200), int(110 * (1 - u))))
        # blinking red lights
        for lx in (50, 190, 310):
            on = int(t * 2 + lx) % 2
            d.rectangle([lx, 40, lx + 4, 44], fill=rgba(KETER if on else (90, 40, 40)))
            if on:
                glow(world, lx + 2, 42, 6, KETER, 0.4)
        # doctor walks along
        stop = 2.4 < t < 3.6
        te = t if t <= 2.4 else (2.4 if stop else t - 1.2)
        x = lerp(10, 330, ease(clamp(te / (self.dur - 1.8))))
        if stop:
            spr, _ = doctor(front='point', prop=None, mouth='open', blink=(2.9 < t < 3.0))
        else:
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag')
        paste(world, spr, x, 246 - 64)
        cam = clamp(x - 72, 0, WW - W)
        img = world.crop((int(cam), 0, int(cam) + W, H))
        caption(img, "INTERDIT DE LUI PARLER", 0.6, t, y=24, accent=(240, 200, 40))
        caption(img, "ÇA LE MET EN RAGE", 3.0, t, y=288, accent=KETER)
        img = iris(img, t, 0.4, opening=True)
        if t > self.dur - 0.08:
            img = letterbox_flash(img, 0.6)
        return img


# ============================================================ S3 THE ACID CUBE (wide then close x2)
class E3:
    dur = 6.8

    def __init__(self):
        bg = new(W, H, rgba((24, 26, 36)))
        d = DR(bg)
        # gallery back wall with hexagon tiles
        for y in range(0, 230, 12):
            for x in range(-6 + (y // 12 % 2) * 6, W, 12):
                d.rectangle([x + 1, y + 1, x + 10, y + 10], fill=rgba((32, 36, 48)))
        # the cube: 25 cm steel frame
        d.rectangle([28, 70, 156, 214], fill=rgba(STEEL_D))
        d.rectangle([32, 74, 152, 210], fill=rgba(STEEL))
        d.rectangle([40, 82, 144, 202], fill=rgba((20, 30, 26)))
        for (rx, ry) in ((34, 76), (148, 76), (34, 206), (148, 206)):
            d.rectangle([rx, ry, rx + 2, ry + 2], fill=rgba(STEEL_L))
        # dimension marker 5 M
        d.line([40, 62, 144, 62], fill=rgba((240, 200, 40)))
        d.line([40, 58, 40, 66], fill=rgba((240, 200, 40)))
        d.line([144, 58, 144, 66], fill=rgba((240, 200, 40)))
        bg.alpha_composite(text_img("5 M", (240, 200, 40)), (56, 52))
        # floor gallery
        d.rectangle([0, 230, W, H], fill=rgba((44, 48, 60)))
        d.line([0, 230, W, 230], fill=rgba((96, 102, 118)))
        for x in range(0, W, 20):
            d.line([x, 230, x - 12, H], fill=rgba((38, 42, 54)))
        # plaque
        d.rectangle([60, 18, 124, 32], fill=rgba((20, 20, 26)))
        bg.alpha_composite(text_img("SCP-682", KETER), (71, 19))
        # pipes feeding acid on top
        d.rectangle([86, 32, 96, 74], fill=rgba(STEEL_D))
        d.rectangle([88, 32, 90, 74], fill=rgba(STEEL_L))
        self.bg = outline(bg)

    def tank(self, img, t):
        d = DR(img)
        # acid fill
        top = 88 + math.sin(t * 2) * 1.5
        d.rectangle([40, top, 144, 202], fill=rgba(ACID_D))
        for x in range(40, 144, 4):
            yy = top + math.sin(t * 4 + x * 0.3)
            d.rectangle([x, yy - 1, x + 3, yy], fill=rgba(ACID))
        # submerged silhouette drifting slowly
        bx = 34 + math.sin(t * 0.6) * 4
        by = 132 + math.sin(t * 0.9) * 3
        b = beast(96, 44, eye=0.0)
        a = np.array(b).astype(np.float32)
        a[:, :, 3] *= 0.75
        paste(img, Image.fromarray(a.astype(np.uint8)), bx, by)
        bubbles(d, t, 42, 142, top + 2, 200, n=18, seed=7, col=ACID_L, speed=20)
        # glass reflections
        d.polygon([(40, 82), (56, 82), (40, 104)], fill=rgba((255, 255, 255), 50))
        d.polygon([(110, 202), (138, 82), (144, 82), (118, 202)], fill=rgba((255, 255, 255), 26))
        glow(img, 92, 150, 70, ACID, 0.08)

    def frame(self, t):
        img = self.bg.copy()
        self.tank(img, t)
        d = DR(img)
        # warning light rotating
        a = t * 4
        glow(img, 166, 40, 8 + 3 * abs(math.sin(a)), (255, 160, 40), 0.4)
        d.rectangle([163, 37, 169, 43], fill=rgba((255, 180, 60)))
        # doctor on the gallery, looking up
        if t < 1.2:
            x = lerp(-30, 6, ease_out(t / 1.2))
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag')
        else:
            x = 6
            spr, _ = doctor(front='clip' if t > 2.0 else 'down', prop='clip' if t > 2.0 else 'bag',
                            mouth='open' if 1.4 < t < 2.0 else 'neutral', blink=(2.6 < t < 2.68))
        paste(img, spr, x, 230 - 64)
        if t < 3.2:
            caption(img, "SCP-682 - CLASSE : KETER", 0.6, t, y=238 + 50, accent=KETER)
            out = img
        else:
            out = img.crop((24, 14, 24 + 132, 14 + 235)).resize((W, H), Image.NEAREST)
            caption(out, "CUVE DE 5 M DE CÔTÉ", 3.3, t, y=24, accent=(240, 200, 40))
            caption(out, "BAIN D'ACIDE CHLORHYDRIQUE", 4.3, t, y=282, accent=ACID)
            if t < 3.32:
                out = letterbox_flash(out, 0.7)
        out = iris(out, t, 0.35, opening=True)
        if t > self.dur - 0.4:
            out = iris(out, t - (self.dur - 0.4), 0.4, opening=False, cx=90, cy=160)
        return out


# ============================================================ S4 PORTRAIT in the monitoring room
class E4:
    dur = 6.6

    def __init__(self):
        b = new(W, H, rgba((18, 24, 30)))
        d = DR(b)
        # wall of monitors
        for (mx, my) in ((8, 26), (64, 26), (120, 26), (8, 74), (120, 74)):
            d.rectangle([mx, my, mx + 52, my + 40], fill=rgba((50, 54, 66)))
            d.rectangle([mx + 3, my + 3, mx + 49, my + 37], fill=rgba((8, 22, 14)))
        # big central monitor
        d.rectangle([64, 74, 116, 114], fill=rgba((50, 54, 66)))
        d.rectangle([67, 77, 113, 111], fill=rgba((8, 22, 14)))
        # desk
        d.rectangle([0, 210, W, H], fill=rgba((40, 44, 56)))
        self.bg = b

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        # monitors: waveforms, scans, readouts
        for j, (mx, my) in enumerate(((8, 26), (64, 26), (120, 26), (8, 74), (120, 74))):
            for x in range(mx + 4, mx + 48):
                v = math.sin(x * 0.4 + t * (3 + j)) * (6 if j % 2 else 3)
                if j == 1:
                    v = (-10 if (x + int(t * 30)) % 22 == 0 else 0)
                d.point((x, my + 20 + v), fill=rgba(ACID))
            if int(t * 3 + j) % 4 == 0:
                d.rectangle([mx + 5, my + 5, mx + 10, my + 7], fill=rgba(KETER))
        # central monitor: regeneration bar filling up
        k = clamp((t - 0.8) / 3.0)
        d.rectangle([70, 100, 110, 106], fill=rgba((30, 40, 30)))
        d.rectangle([70, 100, 70 + 40 * k, 106], fill=rgba(ACID))
        sil = beast(96, 44, eye=0.0, col=(40, 120, 60)).resize((44, 22), Image.NEAREST)
        paste(img, sil, 68, 78)
        img.alpha_composite(text_img(str(int(k * 100)), (200, 255, 160)), (80, 86 + 0 if k < 1 else 86))
        # portrait slides in
        kk = ease_out(t / 0.35)
        brow, bubble, mouth = 'neutral', None, 'neutral'
        if 1.6 < t < 3.6:
            brow, bubble = 'raise', '?'
        elif t >= 3.6:
            brow, bubble, mouth = 'frown', '!', 'open'
        glint = clamp((t - 0.4) / 0.45) if 0.4 < t < 0.85 else -1
        pt = portrait(brow=brow, blink=(0.25 < t < 0.33 or 2.6 < t < 2.68), mouth=mouth, glint=glint, bubble=bubble)
        paste(img, pt, lerp(-130, 14, kk), 126)
        d = DR(img)
        d.rectangle([0, 238, W, H], fill=rgba((22, 18, 36)))
        d.rectangle([0, 238, W, 240], fill=rgba(ACID))
        img.alpha_composite(text_img("DOSSIER SCP-682", (255, 200, 90)), (8, 246))
        caption(img, "IL SE RÉGÉNÈRE DE TOUT", 0.5, t, y=264, accent=ACID, box=(40, 34, 64))
        caption(img, "MÊME DANS L'ACIDE !", 3.6, t, y=290, accent=KETER, box=(40, 34, 64))
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.08:
            img = letterbox_flash(img, 0.7)
        return img


# ============================================================ S5 THE EYE OPENS (close x2 at the glass)
class E5:
    dur = 6.6

    def frame(self, t):
        img = E3_BG.copy()
        d = DR(img)
        top = 88
        d.rectangle([40, top, 144, 202], fill=rgba(ACID_D))
        for x in range(40, 144, 4):
            yy = top + math.sin(t * 4 + x * 0.3)
            d.rectangle([x, yy - 1, x + 3, yy], fill=rgba(ACID))
        # lights flicker after the eye opens
        dark = 2.6 < t and (int(t * 9) % 5 == 0)
        eye = ease((t - 1.6) / 0.8)
        b = beast(96, 44, eye=eye).transpose(FLIP)
        paste(img, b, 44, 134 - ease((t - 2.4) / 1.5) * 8)
        bubbles(d, t, 42, 142, top + 2, 200, n=22, seed=9, col=ACID_L, speed=26 + eye * 30)
        d.polygon([(40, 82), (56, 82), (40, 104)], fill=rgba((255, 255, 255), 50))
        # doctor presses stethoscope on the glass, then jumps back
        if t < 2.4:
            spr, _ = doctor(front='steth', prop='steth', mouth='neutral', blink=(1.0 < t < 1.08))
            x = 14
        else:
            k = ease_out((t - 2.4) / 0.4)
            spr, _ = doctor(front='point' if t < 4.0 else 'down', mouth='open', bob=-3 if t < 2.6 else 0)
            x = lerp(14, 2, k) + ((int(t * 30) % 2) * 2 - 1 if t < 3.0 else 0)
        paste(img, spr, x, 230 - 64)
        if t > 2.4:
            d.rectangle([x + 16, 150, x + 18, 157], fill=rgba(KETER))
            d.rectangle([x + 16, 159, x + 18, 160], fill=rgba(KETER))
        out = img.crop((0, 70, 120, 283)).resize((W, H), Image.NEAREST)
        if dark:
            out = letterbox_flash(out, 0.75, (6, 6, 12))
        if 2.6 < t:
            lay = new(W, H, rgba(KETER, int(24 + 18 * math.sin(t * 8))))
            out.alpha_composite(lay)
        caption(out, "IL DÉTESTE TOUTE VIE", 2.6, t, y=24, accent=KETER)
        caption(out, "ET IL EST TRÈS MALIN", 4.0, t, y=282, accent=EYE)
        out = iris(out, t, 0.3, opening=True)
        if t > self.dur - 0.08:
            out = letterbox_flash(out, 0.8)
        return out


E3_BG = None


# ============================================================ S6 ALARM: response team (wide)
class E6:
    dur = 6.6

    def __init__(self):
        bg = new(W, H, rgba((44, 40, 48)))
        d = DR(bg)
        # concrete corridor with blast door at the right
        for y in range(40, 236, 16):
            d.line([0, y, W, y], fill=rgba((52, 48, 56)))
        d.rectangle([0, 236, W, H], fill=rgba((34, 32, 38)))
        d.line([0, 236, W, 236], fill=rgba((90, 86, 96)))
        d.rectangle([0, 230, W, 236], fill=rgba((230, 180, 40)))
        for sx in range(0, W, 10):
            d.polygon([(sx, 230), (sx + 5, 230), (sx + 1, 236), (sx - 4, 236)], fill=rgba((30, 30, 34)))
        # breach board
        d.rectangle([20, 60, 160, 108], fill=rgba((20, 20, 26)))
        d.rectangle([22, 62, 158, 106], fill=rgba((10, 14, 12)))
        bg.alpha_composite(text_img("TENTATIVES : 17", (255, 200, 90)), (36, 68))
        bg.alpha_composite(text_img("RÉUSSIES : 6", KETER), (36, 88))
        d.rectangle([0, 0, W, 30], fill=rgba((28, 26, 32)))
        self.bg = outline(bg)

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        # rotating red beacons
        for i, bx in enumerate((30, 90, 150)):
            a = t * 6 + i
            glow(img, bx, 30, 14 + 6 * abs(math.sin(a)), KETER, 0.45)
            d.rectangle([bx - 3, 28, bx + 3, 33], fill=rgba((255, 90, 90)))
            ang = math.sin(a) * 0.9
            d.polygon([(bx, 30), (bx + math.sin(ang - 0.2) * 120, 30 + math.cos(ang - 0.2) * 200),
                       (bx + math.sin(ang + 0.2) * 120, 30 + math.cos(ang + 0.2) * 200)], fill=rgba(KETER, 34))
        # board blinks
        if int(t * 3) % 2:
            d.rectangle([24, 64, 30, 70], fill=rgba(KETER))
        # seven agents run in from the right in formation
        for i in range(7):
            st = 0.6 + i * 0.25
            if t > st:
                ax = lerp(W + 10, 30 + i * 20, ease_out(clamp((t - st) / 1.4)))
                moving = t - st < 1.4
                ag = agent(phase=((t * 3 + i * 0.3) % 1) if moving else None, facing=-1)
                paste(img, ag, ax, 236 - 50 + (i % 2) * 2)
        # doctor runs out to the left
        if t < 2.2:
            x = lerp(80, -40, ease(clamp(t / 2.2)))
            spr, _ = doctor(phase=(t * 3.2) % 1, run=True, mouth='open')
            paste(img, spr.transpose(FLIP), x, 236 - 64)
        shake = (int(t * 24) % 2) if t < 3 else 0
        if shake:
            img = img.transform(img.size, Image.AFFINE, (1, 0, 1, 0, 1, 0))
        caption(img, "ALERTE CONFINEMENT", 0.3, t, y=24 + 100 - 100, accent=KETER)
        caption(img, "ÉQUIPE DE 7 AU MINIMUM", 3.0, t, y=282, accent=(240, 200, 40))
        img = iris(img, t, 0.2, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False, cx=90, cy=200)
        return img


# ============================================================ S7 DAWN ON THE RIDGE, to be continued
class E7:
    dur = 7.4

    def __init__(self):
        r = rng(77)
        sky = dither_grad(W, H, [(0, (40, 50, 100)), (0.35, (150, 110, 150)), (0.6, (250, 170, 130)), (1, (255, 214, 160))], 12)
        d = DR(sky)
        pts = [(0, 200)] + [(x, 150 + r.randint(-25, 10)) for x in range(0, W + 20, 20)] + [(W, 260), (0, 260)]
        d.polygon(pts, fill=rgba((110, 100, 140)))
        self.sky = sky
        b = new(W, H)
        bd = ImageDraw.Draw(b)
        # valley with the tiny plant
        bd.polygon([(0, 210), (60, 190), (120, 196), (W, 186), (W, 240), (0, 240)], fill=rgba((200, 206, 230)))
        bd.rectangle([110, 178, 150, 196], fill=rgba((96, 100, 116)))
        for tx in (114, 126, 138):
            bd.rectangle([tx, 168, tx + 8, 178], fill=rgba(STEEL))
            bd.rectangle([tx + 3, 170, tx + 4, 177], fill=rgba(ACID_D))
        bd.rectangle([146, 160, 149, 178], fill=rgba((84, 88, 100)))
        # ridge road in the foreground
        bd.rectangle([0, 250, W, H], fill=rgba((236, 238, 248)))
        bd.rectangle([0, 250, W, 252], fill=rgba((255, 255, 255)))
        for px in (150, 164):
            bd.polygon([(px, 252), (px + 7, 216), (px + 14, 252)], fill=rgba((30, 58, 60)))
            bd.polygon([(px + 3, 236), (px + 7, 222), (px + 11, 236)], fill=rgba((240, 244, 255)))
        self.land = outline(b)

    def frame(self, t):
        img = self.sky.copy()
        d = DR(img)
        # rising sun
        sy = 172 - ease(t / 6) * 20
        glow(img, 40, sy, 26, (255, 230, 170), 0.5)
        d.ellipse([30, sy - 10, 50, sy + 10], fill=rgba((255, 240, 200)))
        img.alpha_composite(self.land)
        d = DR(img)
        # plant steam + one ominous green pulse
        for i in range(4):
            u = (t * 0.4 + i / 4) % 1
            d.ellipse([147 + u * 8 - 2 - u * 3, 156 - u * 30 - 2 - u * 3, 147 + u * 8 + 2 + u * 3, 156 - u * 30 + 2 + u * 3],
                      fill=rgba((240, 240, 250), int(140 * (1 - u))))
        pulse = max(0.0, math.sin((t - 2.0) * 2.0)) if 2.0 < t < 3.6 else 0
        if pulse > 0:
            glow(img, 130, 176, 14 * pulse, ACID, 0.5)
        # doctor walks away to the right holding a coffee, glances back
        x = lerp(-30, 70, ease_out(clamp(t / 2.6)))
        if t < 2.6:
            spr, _ = doctor(phase=(t * 2.2) % 1, front='coffee', prop='coffee', mouth='neutral')
        elif t < 4.0:
            spr, _ = doctor(front='coffee', prop='coffee', mouth='open', blink=False)
            spr = spr.transpose(FLIP) if 2.9 < t < 3.7 else spr
        else:
            spr, _ = doctor(front='thumb', mouth='smile', blink=(5.2 < t < 5.28))
        paste(img, spr, x, 252 - 64)
        if 2.9 < t < 3.7:
            d.rectangle([x + 18, 176, x + 20, 182], fill=rgba(KETER))
            d.rectangle([x + 18, 184, x + 20, 185], fill=rgba(KETER))
        snow(d, t, 21, n=30, wind=4)
        caption(img, "SCP-682 : TOUJOURS CONFINÉ", 0.4, t, y=22, accent=ACID)
        if t > 4.4:
            ts = text_img("À SUIVRE...", (255, 255, 255), shadow=(22, 18, 36), scale=2)
            if int((t - 4.4) * 3) % 2 == 0 or t > 5.2:
                paste(img, ts, (W - ts.width) // 2, 92)
        d.rectangle([0, 276, W, 312], fill=rgba((22, 18, 36), 150))
        c0 = text_img("SCP-682 PAR", (230, 232, 244))
        c1 = text_img("DR GEARS ET EPIC PHAIL SPY", (230, 232, 244))
        c2 = text_img("SCP WIKI - CC BY-SA 3.0", (200, 204, 220))
        paste(img, c0, (W - c0.width) // 2, 276)
        paste(img, c1, (W - c1.width) // 2, 287)
        paste(img, c2, (W - c2.width) // 2, 298)
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.7:
            img = iris(img, t - (self.dur - 0.7), 0.7, opening=False, cx=x + 18, cy=220)
        return img


class E5S(E5):
    def __init__(self):
        global E3_BG
        if E3_BG is None:
            E3_BG = E3().bg


SCENES = [E1, E2, E3, E4, E5S, E6, E7]


META = {
    "title": "Dr Pixel - Épisode 5 : Le bain d'acide (SCP-682)",
    "file": "DrPixel-EP005-SCP-682.mp4",
    "voice": "Charon",
    "tiktok_title": "Dr Pixel face à SCP-682",
    "caption": ("Le docteur Pixel doit examiner SCP-682, le reptile indestructible de la Fondation, "
                "plongé dans un bain d'acide... et il vient d'ouvrir un œil 👁️ Tu oserais t'approcher de la cuve ? "
                "#scp #scpfoundation #scp682 #pixelart #animation "
                "· SCP-682 par Dr Gears et Epic Phail Spy, scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "Ce soir, le docteur Pixel traverse une tempête de neige jusqu'à une usine perdue dans la montagne. Ici, rien n'est normal."},
    {"text": "Sur les passerelles, une règle est affichée partout. Interdit de parler au patient, sous aucun prétexte, car ça le met en rage."},
    {"text": "Son patient, c'est SCP-682, classe Keter. Une immense créature reptilienne, plongée dans une cuve d'acide chlorhydrique.",
     "say": "Son patient, c'est S.C.P. six huit deux, classe Keter. Une immense créature reptilienne, plongée dans une cuve d'acide chlorhydrique."},
    {"text": "Le dossier est formel. Il tire de l'énergie de tout ce qu'il avale, et ses branchies filtrent même l'acide pour se régénérer."},
    {"text": "Soudain, un œil s'ouvre dans la cuve. Très intelligent, SCP-682 semble haïr toute forme de vie. Et là, il fixe le docteur.",
     "say": "Soudain, un œil s'ouvre dans la cuve. Très intelligent, S.C.P. six huit deux semble haïr toute forme de vie. Et là, il fixe le docteur."},
    {"text": "Alarme ! Dix-sept tentatives d'évasion, dont six réussies. Seules des équipes d'au moins sept agents ont le droit de l'affronter."},
    {"text": "Personne n'a encore réussi à le détruire. Le docteur repart sans trop se retourner. Abonne-toi pour la prochaine consultation du docteur Pixel."},
]
