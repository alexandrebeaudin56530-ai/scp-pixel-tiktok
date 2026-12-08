"""Dr Pixel - Episode 12: 'La porte de la cave' (SCP-2317, Zone 179).
SCP-2317 by DrClef, SCP Wiki, CC BY-SA 3.0."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from lib import *
from chars import doctor, portrait, limb

WOOD = (132, 84, 50)
WOOD_D = (94, 58, 36)
WOOD_L = (168, 116, 72)
IRON = (62, 60, 66)
SALT = (238, 236, 228)
SALT_D = (206, 204, 196)
MARBLE = (226, 222, 214)
MARBLE_D = (178, 172, 164)
MARBLE_DD = (138, 132, 126)
SUNLIGHT = (255, 236, 170)
KETER = (230, 60, 60)


# ============================================================ props / characters
def helm_guard(blink=False, talk=False):
    """Guard with a fully concealing black helmet (voice changer box on the jaw)."""
    img = new(30, 62)
    d = ImageDraw.Draw(img)
    cx, by = 14, 4
    UNI, UNI_D, BLK = (70, 66, 60), (52, 48, 44), (24, 24, 30)
    for hipx in (cx - 2, cx + 2):
        d.rectangle([hipx - 2, by + 36, hipx + 2, by + 52], fill=rgba(UNI_D))
        d.rectangle([hipx - 2, by + 52, hipx + 3, by + 55], fill=rgba(BLK))
    d.rounded_rectangle([cx - 8, by + 16, cx + 8, by + 38], radius=3, fill=rgba(UNI))
    d.rectangle([cx - 8, by + 30, cx + 8, by + 32], fill=rgba(BLK))            # belt
    d.rectangle([cx - 1, by + 30, cx + 1, by + 32], fill=rgba((180, 170, 120)))
    d.rectangle([cx + 2, by + 20, cx + 6, by + 24], fill=rgba(UNI_D))          # pocket
    limb(d, cx + 6, by + 19, 88, 8, -10, 8, 4, UNI)
    limb(d, cx - 6, by + 19, 92, 8, 10, 8, 4, UNI_D)
    # helmet: full face, opaque visor
    d.rectangle([cx - 2, by + 13, cx + 3, by + 16], fill=rgba(BLK))
    d.rounded_rectangle([cx - 7, by - 1, cx + 8, by + 15], radius=6, fill=rgba(BLK))
    d.rectangle([cx - 3, by + 5, cx + 8, by + 9], fill=rgba((40, 44, 56)))
    d.line([cx - 2, by + 6, cx + 6, by + 6], fill=rgba((90, 96, 120) if not blink else (60, 64, 80)))
    # voice changer grille
    d.rectangle([cx + 2, by + 11, cx + 7, by + 14], fill=rgba((60, 60, 66)))
    for gx in range(cx + 3, cx + 7, 2):
        d.point((gx, by + 12), fill=rgba((255, 80, 80) if talk else (110, 110, 120)))
    return outline(img)


def wood_door(k=0.0, glow_gap=True):
    """Old wooden basement door in its frame (34x60). k: opening 0..1 (reveals light)."""
    img = new(34, 60)
    d = ImageDraw.Draw(img)
    # frame
    d.rectangle([0, 0, 33, 59], fill=rgba(WOOD_D))
    d.rectangle([3, 3, 30, 59], fill=rgba((20, 16, 14)))
    # light behind (salt world)
    if k > 0:
        d.rectangle([3, 3, 30, 59], fill=rgba(SUNLIGHT))
        d.rectangle([3, 40, 30, 59], fill=rgba(SALT))
    # leaf (hinged on the left, shrinks as it swings toward us)
    lw = int(round(27 * (1 - k * 0.8)))
    if lw > 0:
        d.rectangle([3, 3, 3 + lw, 59], fill=rgba(WOOD))
        for px in range(3, 3 + lw, 6):
            d.line([px, 3, px, 59], fill=rgba(WOOD_D))
        d.line([3, 3, 3 + lw, 3], fill=rgba(WOOD_L))
        if lw > 10:
            d.line([4, 16, 3 + lw - 1, 26], fill=rgba(WOOD_D))         # Z brace
            d.rectangle([4, 14, 3 + lw - 1, 16], fill=rgba(WOOD_D))
            d.rectangle([4, 44, 3 + lw - 1, 46], fill=rgba(WOOD_D))
            d.rectangle([4, 10, 9, 12], fill=rgba(IRON))               # hinges
            d.rectangle([4, 48, 9, 50], fill=rgba(IRON))
            d.ellipse([3 + lw - 6, 30, 3 + lw - 2, 34], fill=rgba((200, 170, 90)))  # knob
            d.point((3 + lw - 5, 31), fill=rgba((255, 240, 180)))
    if glow_gap and k == 0:
        d.line([3, 59, 30, 59], fill=rgba(SUNLIGHT))
    return outline(img)


def pillar(h=70, w=12, seed=0, lit=0.0):
    """Marble pillar with unknown engravings."""
    img = new(w + 2, h + 2)
    d = ImageDraw.Draw(img)
    d.rectangle([1, 4, w, h], fill=rgba(MARBLE))
    d.rectangle([1, 4, 3, h], fill=rgba(MARBLE_D))
    d.rectangle([w - 1, 4, w, h], fill=rgba((244, 242, 236)))
    d.rectangle([0, 0, w + 1, 4], fill=rgba(MARBLE_D))
    d.rectangle([0, h - 3, w + 1, h + 1], fill=rgba(MARBLE_D))
    r = rng(seed)
    col = mix(MARBLE_DD, (255, 120, 90), lit)
    for y in range(8, h - 6, 5):
        for x in range(4, w - 1, 3):
            if r.random() < 0.55:
                d.point((x, y), fill=rgba(col))
                if r.random() < 0.5:
                    d.point((x, y + 1), fill=rgba(col))
                if r.random() < 0.3:
                    d.point((x + 1, y), fill=rgba(col))
    return outline(img, rgba((90, 84, 80)))


def snow(img, t, seed=5, n=70, speed=18, area=(0, 0, W, H)):
    d = DR(img)
    r = rng(seed)
    x0, y0, x1, y1 = area
    for i in range(n):
        bx, sp, ph = r.uniform(x0, x1), r.uniform(0.6, 1.4), r.random()
        y = (r.uniform(0, y1 - y0) + t * speed * sp) % (y1 - y0) + y0
        x = bx + math.sin(t * 1.3 + ph * 9) * 4
        c = (255, 255, 255) if sp > 1 else (200, 210, 230)
        d.point((x, y), fill=rgba(c))
        if sp > 1.2:
            d.point((x + 1, y), fill=rgba(c))


# ============================================================ S1 ZONE 179 under the snow
class E1:
    dur = 6.2

    def __init__(self):
        r = rng(179)
        sky = dither_grad(W, H, [(0, (10, 12, 30)), (0.45, (32, 40, 74)), (0.75, (70, 80, 112)), (1, (90, 96, 120))], 12)
        d = DR(sky)
        # snowy hills
        pts = [(0, 190)] + [(x, 150 + int(18 * math.sin(x * 0.04)) + r.randint(-6, 6)) for x in range(0, W + 12, 12)] + [(W, 260), (0, 260)]
        d.polygon(pts, fill=rgba((150, 160, 186)))
        pts = [(0, 210)] + [(x, 178 + int(10 * math.sin(x * 0.07 + 1)) + r.randint(-4, 4)) for x in range(0, W + 10, 10)] + [(W, 260), (0, 260)]
        d.polygon(pts, fill=rgba((196, 204, 224)))
        # bare dark trees
        for tx in (8, 22, 150, 170):
            d.line([tx, 200, tx, 160], fill=rgba((40, 40, 56)), width=2)
            d.line([tx, 176, tx - 6, 166], fill=rgba((40, 40, 56)))
            d.line([tx, 170, tx + 5, 160], fill=rgba((40, 40, 56)))
        self.sky = sky
        b = new(W, H)
        bd = ImageDraw.Draw(b)
        bd.rectangle([0, 246, W, H], fill=rgba((214, 220, 236)))
        bd.rectangle([0, 246, W, 248], fill=rgba((240, 244, 252)))
        for x in range(0, W, 14):
            bd.line([x, 256 + (x % 3), x + 6, 256 + (x % 3)], fill=rgba((190, 198, 220)))
        # squat concrete building
        bd.rectangle([36, 186, 160, 246], fill=rgba((112, 110, 108)))
        bd.rectangle([36, 186, 50, 246], fill=rgba((92, 90, 90)))
        bd.rectangle([32, 180, 164, 188], fill=rgba((236, 240, 250)))       # snow on roof
        for y in range(196, 246, 10):
            bd.line([50, y, 160, y], fill=rgba((100, 98, 98)))
        # chimney
        bd.rectangle([138, 164, 146, 182], fill=rgba((92, 90, 90)))
        bd.rectangle([136, 162, 148, 165], fill=rgba((236, 240, 250)))
        # door + sign
        bd.rectangle([86, 210, 110, 246], fill=rgba((54, 56, 62)))
        bd.line([98, 210, 98, 246], fill=rgba((40, 40, 46)))
        bd.rectangle([74, 194, 122, 205], fill=rgba((24, 26, 34)))
        b.alpha_composite(text_img("ZONE-179", (240, 240, 245)), (75, 194))
        # windows (shuttered)
        for wx in (60, 126):
            bd.rectangle([wx, 214, wx + 14, 222], fill=rgba((40, 40, 50)))
        self.bld = outline(b)

    def frame(self, t):
        img = self.sky.copy()
        d = DR(img)
        r = rng(3)
        for i in range(30):
            x, y = r.randrange(W), r.randrange(0, 110)
            if math.sin(t * 2.3 + i * 1.7) > -0.2:
                d.point((x, y), fill=rgba((220, 224, 255)))
        # moon
        d.ellipse([132, 40, 150, 58], fill=rgba((236, 236, 220)))
        d.ellipse([137, 44, 141, 48], fill=rgba((210, 210, 196)))
        img.alpha_composite(self.bld)
        # chimney smoke
        for i in range(5):
            u = (t * 0.35 + i / 5) % 1
            sx = 142 + math.sin(u * 6 + i) * 4 + u * 10
            sy = 160 - u * 60
            rr = 2 + u * 5
            d.ellipse([sx - rr, sy - rr, sx + rr, sy + rr], fill=rgba((170, 176, 196), int(150 * (1 - u))))
        # lamp over door, buzzing
        on = not (2.1 < t < 2.2 or 2.3 < t < 2.35)
        d.rectangle([94, 206, 102, 208], fill=rgba((60, 60, 66)))
        if on:
            glow(img, 98, 212, 26, (255, 220, 150), 0.25)
            d.polygon([(94, 208), (102, 208), (114, 246), (82, 246)], fill=rgba((255, 230, 160), 40))
        # windows warm flicker
        for wx in (60, 126):
            if math.sin(t * 3 + wx) > -0.5:
                d.line([wx + 2, 218, wx + 12, 218], fill=rgba((255, 210, 120)))
        # guard beside the door
        g = helm_guard(blink=(1.5 < t < 1.6))
        paste(img, g.transpose(FLIP), 126, 246 - 59)
        # doctor arrives
        if t < 3.0:
            x = lerp(-34, 40, ease_out(t / 3.0))
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag')
        else:
            x = 40
            spr, _ = doctor(front='wave' if 3.4 < t < 4.4 else 'down', prop=None if 3.4 < t < 4.4 else 'bag',
                            mouth='smile', blink=(4.8 < t < 4.9))
        paste(img, spr, x, 246 - 64)
        # footprints
        for fx in range(0, int(x) + 10, 9):
            d.rectangle([fx, 250, fx + 2, 251], fill=rgba((176, 184, 208)))
        snow(img, t)
        # title
        if t < 3.0:
            ti = text_img("DR PIXEL", (255, 255, 255), shadow=(22, 18, 36), scale=3)
            yk = ease_out(t / 0.6)
            ty = int(lerp(-40, 56, yk) - ease((t - 2.4) / 0.6) * 130)
            paste(img, ti, (W - ti.width) // 2, ty)
            if t > 0.6:
                st = text_img("ÉPISODE 12", SUNLIGHT, shadow=(22, 18, 36))
                paste(img, st, (W - st.width) // 2, ty + 44)
        caption(img, "ZONE DE CONFINEMENT 179", 3.2, t, y=24, accent=(120, 170, 255))
        img = iris(img, t, 0.6, opening=True)
        if t > self.dur - 0.5:
            img = iris(img, t - (self.dur - 0.5), 0.5, opening=False, cx=98, cy=228)
        return img


# ============================================================ S2 CORRIDOR TRAVELLING (helmeted guards)
class E2:
    dur = 6.0
    WW = 420

    def __init__(self):
        bg = new(self.WW, H, rgba((74, 76, 82)))
        d = DR(bg)
        d.rectangle([0, 0, self.WW, 70], fill=rgba((44, 46, 52)))
        d.rectangle([0, 70, self.WW, 76], fill=rgba((96, 98, 104)))
        for x in range(0, self.WW, 22):                  # wall panels
            d.line([x, 76, x, 236], fill=rgba((64, 66, 72)))
        d.rectangle([0, 150, self.WW, 154], fill=rgba((230, 180, 40)))   # yellow guide line
        d.rectangle([0, 236, self.WW, H], fill=rgba((54, 56, 60)))
        for x in range(0, self.WW, 16):
            d.line([x, 236, x - 20, H], fill=rgba((46, 48, 52)))
        d.line([0, 236, self.WW, 236], fill=rgba((110, 112, 120)))
        # pipes on ceiling
        d.rectangle([0, 58, self.WW, 62], fill=rgba((110, 80, 60)))
        d.rectangle([0, 64, self.WW, 66], fill=rgba((90, 96, 110)))
        # numbered doors
        for i, dx in enumerate((70, 190, 310)):
            d.rectangle([dx, 168, dx + 26, 236], fill=rgba((50, 52, 58)))
            d.rectangle([dx + 2, 170, dx + 24, 236], fill=rgba((96, 100, 110)))
            d.rectangle([dx + 8, 178, dx + 18, 186], fill=rgba((30, 34, 44)))
            bg.alpha_composite(text_img("17" + str(7 + i), (240, 240, 245)), (dx + 4, 156))
        # big sign near the end
        d.rectangle([360, 96, 414, 110], fill=rgba((24, 26, 34)))
        bg.alpha_composite(text_img("SCP-2317", KETER), (363, 97))
        self.bg = outline(bg)
        self.lamps = list(range(20, self.WW, 60))

    def frame(self, t):
        dx = lerp(-30, 300, ease(t / (self.dur - 0.6)))
        cam = clamp(dx - 60, 0, self.WW - W)
        world = self.bg.copy()
        d = DR(world)
        for i, lx in enumerate(self.lamps):
            flick = (i == 3 and int(t * 9) % 4 == 0)
            d.rectangle([lx - 6, 76, lx + 6, 79], fill=rgba((60, 60, 66) if flick else (250, 250, 230)))
            if not flick:
                d.polygon([(lx - 6, 79), (lx + 6, 79), (lx + 22, 236), (lx - 22, 236)], fill=rgba((255, 255, 230), 22))
        # guards
        for gx, ph in ((120, 0.0), (250, 1.3)):
            talk = abs(dx - gx) < 30
            g = helm_guard(blink=(math.sin(t * 2 + ph) > 0.97), talk=talk and int(t * 6) % 2 == 0)
            paste(world, g.transpose(FLIP) if gx > dx else g, gx, 236 - 59)
            if talk:
                bub = text_img("BZZT", (255, 255, 255), shadow=(22, 18, 36))
                paste(world, bub, gx + 2 + (int(t * 12) % 2), 160)
        spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag', mouth='neutral', blink=(2.5 < t < 2.6))
        paste(world, spr, dx, 236 - 64)
        img = world.crop((int(cam), 0, int(cam) + W, H))
        caption(img, "CASQUES + VOIX MODIFIÉES", 0.8, t, y=24, accent=(255, 80, 80))
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False)
        return img


# ============================================================ S3 THE CHAMBER: an old wooden door
class E3:
    dur = 7.0

    def __init__(self):
        bg = new(W, H, rgba((58, 60, 66)))
        d = DR(bg)
        # riveted steel panels
        for x in range(0, W, 30):
            for y in range(40, 240, 30):
                d.rectangle([x + 1, y + 1, x + 29, y + 29], fill=rgba((70, 72, 80)))
                for (px, py) in ((x + 3, y + 3), (x + 26, y + 3), (x + 3, y + 26), (x + 26, y + 26)):
                    d.point((px, py), fill=rgba((120, 122, 132)))
        d.rectangle([0, 0, W, 40], fill=rgba((34, 36, 42)))
        d.rectangle([0, 236, W, H], fill=rgba((46, 48, 54)))
        for x in range(0, W, 20):
            d.line([x, 236, x, H], fill=rgba((40, 42, 48)))
        d.line([0, 236, W, 236], fill=rgba((96, 98, 108)))
        # hazard plinth for the door
        d.rectangle([62, 230, 130, 238], fill=rgba((230, 180, 40)))
        for sx in range(62, 130, 8):
            d.polygon([(sx, 230), (sx + 4, 230), (sx + 1, 238), (sx - 3, 238)], fill=rgba((30, 30, 34)))
        # "3M x 3M x 3M" plate
        d.rectangle([8, 56, 64, 68], fill=rgba((24, 26, 34)))
        bg.alpha_composite(text_img("3X3X3 M", (200, 204, 220)), (13, 56))
        self.bg = outline(bg)

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        # rotating red alarm on ceiling
        a = t * 4
        d.rectangle([140, 40, 150, 46], fill=rgba((40, 40, 46)))
        glow(img, 145, 50, 10 + 5 * abs(math.sin(a)), KETER, 0.35)
        d.rectangle([142, 46, 148, 50], fill=rgba((255, 90, 90)))
        # door opening
        k = ease((t - 4.4) / 1.2)
        door = wood_door(k)
        door = door.resize((door.width * 2, door.height * 2), Image.NEAREST) if False else door
        dxp, dyp = 79, 230 - 60
        # warm light leaking under / around door
        if k == 0:
            d.polygon([(82, 230), (110, 230), (124, 240), (68, 240)], fill=rgba(SUNLIGHT, 60))
            glow(img, 96, 231, 14, SUNLIGHT, 0.2)
        paste(img, door, dxp, dyp)
        if k > 0:
            glow(img, 96, 200, 30 + 60 * k, SUNLIGHT, 0.25 + 0.3 * k)
            d.polygon([(82, 175), (110, 175), (170, H), (20, H)], fill=rgba(SUNLIGHT, int(70 * k)))
        # dust motes in the light
        r = rng(12)
        for i in range(14):
            px = 70 + r.uniform(0, 60) + math.sin(t + i) * 4
            py = 160 + ((r.uniform(0, 80) - t * 6) % 80)
            if math.sin(t * 3 + i) > 0:
                d.point((px, py), fill=rgba((255, 240, 200)))
        # doctor enters, looks, points
        x = lerp(-34, 34, ease_out(clamp(t / 1.6)))
        if t < 1.6:
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag')
        else:
            surprised = t > 4.6
            spr, _ = doctor(front='point' if 2.4 < t < 4.4 else ('down' if not surprised else 'cast'),
                            prop=None if 2.4 < t else 'bag', mouth='open' if surprised else 'neutral',
                            blink=(3.0 < t < 3.08), glint=1.0 if surprised else 0)
        paste(img, spr, x, 236 - 64)
        caption(img, "SCP-2317 - CLASSE : KETER", 0.8, t, y=24, accent=KETER)
        caption(img, "UNE VIEILLE PORTE DE CAVE", 2.6, t, y=280, accent=WOOD_L)
        img = iris(img, t, 0.4, opening=True)
        if t > self.dur - 0.6:
            img = letterbox_flash(img, (t - (self.dur - 0.6)) / 0.6, SUNLIGHT)
        return img


# ============================================================ S4 THE SALT PAN (wide)
PILLAR_POS = []
for i in range(7):
    a = math.pi / 2 + i * 2 * math.pi / 7
    PILLAR_POS.append((100 + math.cos(a) * 54, 196 + math.sin(a) * 20))


class E4:
    dur = 7.0

    def __init__(self):
        sky = dither_grad(W, H, [(0, (150, 196, 236)), (0.35, (206, 226, 240)), (0.52, (246, 240, 226)), (1, (246, 240, 226))], 12)
        d = DR(sky)
        d.rectangle([0, 166, W, H], fill=rgba(SALT))
        # far horizon haze
        d.rectangle([0, 164, W, 167], fill=rgba((226, 224, 214)))
        # hexagonal salt cracks in perspective
        r = rng(23)
        for row in range(14):
            y = 170 + row * row * 0.9 + row * 3
            step = 8 + row * 4
            off = (row % 2) * step / 2
            x = -off
            while x < W + step:
                d.line([x, y, x + step * 0.5, y + 2 + row * 0.6], fill=rgba(SALT_D))
                d.line([x + step * 0.5, y + 2 + row * 0.6, x + step, y], fill=rgba(SALT_D))
                x += step
        self.sky = sky
        self.pillars = [pillar(h=int(52 + (p[1] - 176) * 0.9), w=10, seed=i) for i, p in enumerate(PILLAR_POS)]

    def frame(self, t):
        img = self.sky.copy()
        d = DR(img)
        # blazing sun
        glow(img, 46, 48, 26, (255, 250, 220), 0.5)
        d.ellipse([38, 40, 54, 56], fill=rgba((255, 252, 236)))
        # heat shimmer lines on horizon
        for i in range(6):
            y = 168 + i * 3
            x = (t * 20 + i * 37) % (W + 40) - 20
            d.line([x, y, x + 16, y], fill=rgba((255, 255, 255), 120))
        # pillars, sorted back to front
        order = sorted(range(7), key=lambda i: PILLAR_POS[i][1])
        for i in order:
            px, py = PILLAR_POS[i]
            p = self.pillars[i]
            d.ellipse([px - 6, py - 1, px + 8, py + 3], fill=rgba((200, 198, 190)))     # shadow
            paste(img, p, px - p.width / 2, py - p.height + 2)
        # the door, standing alone in the salt, foreground left
        door = wood_door(1.0)
        paste(img, door, 6, 270 - 60)
        # interior of the chamber visible through the doorway
        d.rectangle([15, 213, 36, 270], fill=rgba((58, 60, 66)))
        d.rectangle([15, 262, 36, 270], fill=rgba((46, 48, 54)))
        d.line([16, 238, 35, 238], fill=rgba((230, 180, 40)))
        # doctor walks out toward the circle
        if t < 3.4:
            k = ease(t / 3.4)
            x, y = lerp(10, 60, k), lerp(270, 262, k)
            spr, _ = doctor(phase=(t * 2.0) % 1, prop='bag')
        else:
            x, y = 60, 262
            spr, _ = doctor(front='clip', prop='clip', mouth='neutral' if t < 5 else 'open', blink=(4.6 < t < 4.7))
        paste(img, spr, x, y - 64)
        # salt grains blown by wind
        r = rng(77)
        for i in range(22):
            sx = (r.uniform(0, W) + t * r.uniform(30, 60)) % W
            sy = r.uniform(170, 310) + math.sin(t * 3 + i) * 2
            d.point((sx, sy), fill=rgba((255, 255, 255)))
        caption(img, "UN DÉSERT DE SEL INFINI", 0.6, t, y=22, accent=SUNLIGHT)
        caption(img, "7 PILIERS DE MARBRE", 3.6, t, y=290, accent=MARBLE_DD)
        img = letterbox_flash(img, 1 - t / 0.5, SUNLIGHT) if t < 0.5 else img
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False, cx=80, cy=200)
        return img


# ============================================================ S5 CLOSE-UP x2: listening to the pillar
class E5:
    dur = 6.6

    def __init__(self):
        sky = dither_grad(W, H, [(0, (170, 206, 238)), (0.5, (240, 238, 228)), (1, (240, 238, 228))], 10)
        d = DR(sky)
        d.rectangle([0, 220, W, H], fill=rgba(SALT))
        for x in range(0, W, 18):
            d.line([x, 226, x + 9, 230], fill=rgba(SALT_D))
            d.line([x + 9, 230, x + 18, 226], fill=rgba(SALT_D))
        self.sky = sky

    def frame(self, t):
        img = self.sky.copy()
        d = DR(img)
        quake = t > 3.2
        sh = int(math.sin(t * 40) * 1.5) if quake else 0
        # big pillar
        lit = 0.0 if not quake else 0.5 + 0.5 * math.sin(t * 6)
        p = pillar(h=190, w=22, seed=4, lit=lit)
        paste(img, p, 104 + sh, 222 - p.height + 2)
        # distant pillars
        for i, px in enumerate((20, 156)):
            q = pillar(h=60, w=8, seed=10 + i)
            paste(img, q, px, 214 - q.height)
        # doctor listens with the stethoscope
        if t < 0.8:
            spr, _ = doctor(front='down', prop=None, mouth='neutral')
        else:
            spr, _ = doctor(front='steth', prop='steth', mouth='open' if quake else 'neutral',
                            blink=(1.8 < t < 1.9), bob=sh)
        paste(img, spr, 82, 222 - 64)
        if quake:
            # warning mark above doctor
            if int(t * 4) % 2:
                d.rectangle([99, 150, 101, 157], fill=rgba(P['red']))
                d.rectangle([99, 159, 101, 160], fill=rgba(P['red']))
            # salt grains hopping
            r = rng(int(t * 12))
            for i in range(14):
                gx, gy = r.uniform(60, 150), 222 - r.uniform(0, 6)
                d.point((gx, gy), fill=rgba((255, 255, 255)))
            # thumping sound words
            u = (t * 1.5) % 1
            ti = text_img("BOUM", (90, 40, 40), shadow=(255, 255, 255))
            paste(img, ti, 52 + math.sin(t * 20) * 2, 246 - u * 8)
        view = img.crop((45, 120, 135, 280)).resize((W, H), Image.NEAREST)
        caption(view, "AUSCULTATION DU PILIER", 0.3, t, y=22, accent=P['scrub'])
        caption(view, "200 M SOUS LE SEL...", 3.4, t, y=286, accent=KETER)
        view = iris(view, t, 0.3, opening=True)
        if t > self.dur - 0.1:
            view = letterbox_flash(view, 0.8)
        return view


# ============================================================ S6 CROSS-SECTION: what lies beneath
class E6:
    dur = 8.0
    WH = 600

    def __init__(self):
        w = dither_grad(W, self.WH, [(0, (200, 224, 240)), (0.07, (240, 236, 224)), (0.09, (200, 180, 150)),
                                     (0.3, (110, 84, 64)), (0.5, (44, 32, 30)), (1, (14, 10, 14))], 14)
        d = DR(w)
        d.rectangle([0, 50, W, 56], fill=rgba(SALT))
        # rock strata lines
        r = rng(8)
        for y in range(70, self.WH, 18):
            pts = [(x, y + r.randint(-3, 3)) for x in range(0, W + 15, 15)]
            d.line(pts, fill=rgba((0, 0, 0), 50))
        # the great stone sphere
        cx, cy, R = 90, 400, 150
        d.ellipse([cx - R - 6, cy - R - 6, cx + R + 6, cy + R + 6], fill=rgba((90, 84, 78)))
        d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=rgba((44, 34, 42)))
        self.world = w
        # tiny surface: pillars and doctor
        self.tops = [(30 + i * 20, pillar(h=18, w=4, seed=30 + i)) for i in range(7)]
        # pillar shafts reaching into the sphere ceiling
        self.cx, self.cy, self.R = cx, cy, R

    def entity(self, t, cam_light):
        """Silhouette only: dark mass with branch-like horns. Never fully lit."""
        lay = new(W, self.WH)
        d = ImageDraw.Draw(lay)
        cx, cy = self.cx, self.cy + 40
        br = math.sin(t * 1.2) * 2                       # slow heave
        body = (10, 6, 12)
        d.ellipse([cx - 95, cy - 60 - br, cx + 95, cy + 90], fill=rgba(body))
        d.ellipse([cx - 40, cy - 100 - br, cx + 40, cy - 30], fill=rgba(body))   # head
        # branch horns
        for side in (-1, 1):
            x0, y0 = cx + side * 26, cy - 92 - br
            pts = [(x0, y0), (x0 + side * 14, y0 - 22), (x0 + side * 30, y0 - 30)]
            d.line(pts, fill=rgba(body), width=5)
            d.line([(x0 + side * 14, y0 - 22), (x0 + side * 12, y0 - 40)], fill=rgba(body), width=3)
            d.line([(x0 + side * 30, y0 - 30), (x0 + side * 44, y0 - 26)], fill=rgba(body), width=3)
            d.line([(x0 + side * 30, y0 - 30), (x0 + side * 34, y0 - 46)], fill=rgba(body), width=2)
        # dim red rim light on scales (suggestion only)
        rim = (150, 40, 50)
        for i in range(40):
            a = math.pi * (1.05 + i / 40 * 0.9)
            x = cx + math.cos(a) * 94
            y = cy + 15 + math.sin(a) * 75 - br
            if (i + int(t * 4)) % 3 == 0:
                d.point((x, y), fill=rgba(rim))
        # two faint eyes that open slowly then blink
        eo = ease((t - 3.5) / 1.0)
        if eo > 0 and not (6.0 < t < 6.15):
            for side in (-1, 1):
                ex = cx + side * 14
                ey = cy - 72 - br
                d.rectangle([ex - 3, ey, ex + 3, ey + max(0, int(eo * 2))], fill=rgba((255, 200, 90)))
        return lay

    def frame(self, t):
        cam = lerp(0, self.WH - H, ease((t - 0.8) / 3.2))
        img = self.world.copy()
        d = DR(img)
        # surface details
        for (px, p) in self.tops:
            paste(img, p, px, 52 - p.height + 2)
        spr, _ = doctor(front='steth', prop='steth')
        small = spr.resize((spr.width // 3, spr.height // 3), Image.NEAREST)
        paste(img, small, 150, 52 - small.height + 2)
        # pillar shafts going down to the sphere
        for i in range(7):
            px = 30 + i * 20 + 2
            d.rectangle([px, 56, px + 3, self.cy - self.R + 18], fill=rgba((150, 140, 132)))
        # creature silhouette
        img.alpha_composite(self.entity(t, 0))
        # seven chains: 6 broken (dangling), 1 intact (glowing)
        hook_y = self.cy - 10
        for i in range(7):
            px = 30 + i * 20 + 3
            top = self.cy - self.R + 18
            hx = self.cx - 60 + i * 20
            if i == 3:
                sway = math.sin(t * 2) * 1.5
                pts = [(px + sway * k / 10, lerp(top, hook_y, k / 10)) for k in range(11)]
                for k, (x, y) in enumerate(pts):
                    if k % 2 == 0:
                        d.ellipse([x - 2, y - 2, x + 2, y + 2], outline=rgba((200, 200, 210)))
                glow(img, px, (top + hook_y) / 2, 16 + 3 * math.sin(t * 5), (255, 240, 200), 0.25)
            else:
                L = 18 + (i * 7) % 15
                sway = math.sin(t * 1.6 + i) * 3
                for k in range(0, L, 5):
                    d.ellipse([px + sway * k / L - 2, top + k - 2, px + sway * k / L + 2, top + k + 2],
                              outline=rgba((110, 106, 112)))
                # broken stub on the back
                d.line([hx, hook_y, hx + 3, hook_y - 8], fill=rgba((90, 86, 92)), width=2)
        # rising dust in the dark sphere
        r = rng(41)
        for i in range(20):
            x = r.uniform(self.cx - 130, self.cx + 130)
            y = self.cy + 120 - ((r.uniform(0, 240) + t * 8) % 240)
            if math.sin(t * 2 + i) > 0.3:
                d.point((x, y), fill=rgba((120, 100, 110)))
        view = img.crop((0, int(cam), W, int(cam) + H))
        # power cuts: the light drops out for an instant
        cut = (5.1 < t < 5.25) or (5.4 < t < 5.5) or (7.0 < t < 7.12)
        if cut:
            a = np.array(view).astype(np.int32)
            a[:, :, :3] = a[:, :, :3] // 5
            view = Image.fromarray(a.astype(np.uint8))
        caption(view, "CE QUI ATTEND EN DESSOUS", 0.4, t, y=22, accent=KETER)
        caption(view, "6 CHAÎNES BRISÉES SUR 7", 4.4, t, y=286, accent=(255, 240, 200))
        view = iris(view, t, 0.3, opening=True)
        if t > self.dur - 0.4:
            view = iris(view, t - (self.dur - 0.4), 0.4, opening=False, cx=90, cy=200)
        return view


# ============================================================ S7 PORTRAIT: the ritual at noon
class E7:
    dur = 6.4

    def frame(self, t):
        img = dither_grad(W, H, [(0, (160, 200, 236)), (0.6, (240, 236, 222)), (1, (226, 222, 210))], 10)
        d = DR(img)
        # sun climbing to its zenith (noon)
        k = ease(t / 3.0)
        sx, sy = lerp(20, 90, k), lerp(120, 40, k)
        glow(img, sx, sy, 22, (255, 250, 210), 0.5)
        d.ellipse([sx - 8, sy - 8, sx + 8, sy + 8], fill=rgba((255, 252, 236)))
        # rays turning
        for i in range(8):
            a = t * 0.8 + i * math.pi / 4
            d.line([sx + math.cos(a) * 11, sy + math.sin(a) * 11, sx + math.cos(a) * 15, sy + math.sin(a) * 15],
                   fill=rgba((255, 236, 150)))
        # pocket watch at 12:00
        wx, wy = 150, 76
        d.ellipse([wx - 16, wy - 16, wx + 16, wy + 16], fill=rgba((200, 170, 90)))
        d.ellipse([wx - 13, wy - 13, wx + 13, wy + 13], fill=rgba((250, 248, 236)))
        for i in range(12):
            a = i * math.pi / 6
            d.point((wx + math.cos(a) * 11, wy + math.sin(a) * 11), fill=rgba(OUT[:3]))
        hand = -math.pi / 2 + (1 - k) * 1.6
        d.line([wx, wy, wx + math.cos(hand) * 10, wy + math.sin(hand) * 10], fill=rgba(OUT[:3]), width=1)
        d.line([wx, wy, wx, wy - 7], fill=rgba(KETER))
        d.rectangle([wx - 2, wy - 20, wx + 2, wy - 16], fill=rgba((200, 170, 90)))
        img = outline(img)
        # salt dunes at bottom
        d.rectangle([0, 268, W, H], fill=rgba(SALT))
        # portrait
        worried = t > 2.4
        pr = portrait(brow='frown' if worried else 'raise', mouth='open' if worried else 'neutral',
                      blink=(1.4 < t < 1.5), glint=((t * 0.6) % 1) if t < 2.4 else -1,
                      bubble='!' if t > 3.4 else None)
        paste(img, pr, 30, 268 - pr.height + 2)
        # sweat drop
        if worried:
            u = ((t - 2.4) * 0.8) % 1
            dy = 268 - 112 + 30 + u * 20
            d.ellipse([33 + 74, dy, 33 + 78, dy + 5], fill=rgba((150, 210, 255)))
            d.point((35 + 74, dy - 1), fill=rgba((150, 210, 255)))
        caption(img, "UN RITUEL CHAQUE MIDI", 0.5, t, y=24, accent=SUNLIGHT)
        caption(img, "SURTOUT, PAS DE RETARD !", 3.6, t, y=286, accent=KETER)
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False, cx=90, cy=200)
        return img


# ============================================================ S8 CLOSING THE DOOR + credits
class E8:
    dur = 8.0

    def __init__(self):
        self.bg = E3().bg

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        # door: open, doctor steps out, door closes with a thud
        k = 1 - ease((t - 1.6) / 0.5)
        thud = 2.1 < t < 2.5
        sh = int(math.sin(t * 50) * 1.5) if thud else 0
        # a single knock from the other side, later (suggestion)
        knock = 4.6 < t < 4.8
        door = wood_door(k, glow_gap=True)
        paste(img, door, 79 + (1 if knock and int(t * 30) % 2 else 0) + sh, 230 - 60)
        if k > 0:
            glow(img, 96, 200, 20 + 40 * k, SUNLIGHT, 0.3 * k)
        if knock:
            ti = text_img("CRIC", (255, 255, 255), shadow=(22, 18, 36))
            paste(img, ti, 104, 160)
        # dust falling from ceiling on the thud
        if t > 2.1:
            r = rng(5)
            for i in range(16):
                u = clamp((t - 2.1) * 0.9 - r.random() * 0.3)
                if 0 < u < 1:
                    d.point((r.uniform(40, 150), 40 + u * 190), fill=rgba((160, 160, 170)))
        # doctor
        if t < 1.5:
            x = lerp(84, 40, ease(t / 1.5))
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag', mouth='open')
            spr = spr.transpose(FLIP)
        elif t < 4.4:
            x = 40
            spr, _ = doctor(front='cast' if t < 2.2 else 'thumb', mouth='open' if t < 2.6 else 'smile',
                            blink=(3.2 < t < 3.3))
        elif t < 5.4:
            x = 40
            spr, _ = doctor(front='down', mouth='open', glint=1.0)
        else:
            x = lerp(40, -40, ease((t - 5.4) / 1.6))
            spr, _ = doctor(phase=(t * 2.6) % 1, prop='bag', mouth='open')
            spr = spr.transpose(FLIP)
        paste(img, spr, x + sh, 236 - 64)
        # red alarm
        glow(img, 145, 50, 10 + 5 * abs(math.sin(t * 4)), KETER, 0.35)
        d.rectangle([142, 46, 148, 50], fill=rgba((255, 90, 90)))
        caption(img, "PORTE VERROUILLÉE", 0.4, t, y=22, accent=(60, 255, 120))
        if t > 5.4:
            ts = text_img("À SUIVRE...", (255, 255, 255), shadow=(22, 18, 36), scale=2)
            if int((t - 5.4) * 3) % 2 == 0 or t > 6.2:
                paste(img, ts, (W - ts.width) // 2, 110)
        c1 = text_img("SCP-2317 : DRCLEF", (200, 204, 220))
        c2 = text_img("SCP WIKI - CC BY-SA 3.0", (200, 204, 220))
        paste(img, c1, (W - c1.width) // 2, 286)
        paste(img, c2, (W - c2.width) // 2, 298)
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.7:
            img = iris(img, t - (self.dur - 0.7), 0.7, opening=False, cx=96, cy=200)
        return img


SCENES = [E1, E2, E3, E4, E5, E6, E7, E8]


META = {
    "title": "Dr Pixel - Épisode 12 : La porte de la cave (SCP-2317)",
    "file": "DrPixel-EP012-SCP-2317.mp4",
    "voice": "Charon",
    "tiktok_title": "Dr Pixel ouvre SCP-2317",
    "caption": ("Le docteur Pixel franchit SCP-2317, une vieille porte de cave qui mène à un désert de sel... "
                "et à ce qui attend en dessous ⛓️ Toi, tu l'ouvrirais ? "
                "#scp #scpfoundation #scp2317 #pixelart #animation "
                "· SCP-2317 par DrClef, scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "Ce soir, sous la neige, le docteur Pixel arrive à la Zone 179, un bâtiment discret où la Fondation SCP garde une simple porte.",
     "say": "Ce soir, sous la neige, le docteur Pixel arrive à la zone cent soixante-dix-neuf, un bâtiment discret où la Fondation S.C.P. garde une simple porte."},
    {"text": "Ici, les gardes portent des casques qui cachent leur visage et transforment leur voix. Ambiance."},
    {"text": "Le patient du jour, c'est SCP-2317, classe Keter. Une vieille porte de cave en bois, venue d'une maison du Massachusetts. Et quand on la franchit, on change de monde.",
     "say": "Le patient du jour, c'est S.C.P. deux trois un sept, classe Keter. Une vieille porte de cave en bois, venue d'une maison du Massachusetts. Et quand on la franchit, on change de monde."},
    {"text": "De l'autre côté, un immense désert de sel, et sept piliers de marbre couverts de gravures qu'aucune civilisation connue n'a sculptées."},
    {"text": "Le docteur ausculte un pilier. Car ces colonnes s'enfoncent à deux cents mètres sous le sel."},
    {"text": "En dessous, dans une gigantesque sphère de pierre, une créature colossale aux cornes en forme de branches est retenue par sept chaînes. Six sont déjà brisées."},
    {"text": "Pour la retenir, la Fondation accomplit chaque jour à midi un mystérieux rituel. Mieux vaut ne jamais être en retard."},
    {"text": "Le docteur referme la porte, très doucement. Abonne-toi pour la prochaine consultation du docteur Pixel."},
]
