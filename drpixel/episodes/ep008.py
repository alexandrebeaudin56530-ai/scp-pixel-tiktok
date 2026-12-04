"""Dr Pixel - Episode 8: 'Le masque qui sourit' (SCP-035, aile des artefacts).
SCP-035 by Kain Pathos Crow, SCP Wiki, CC BY-SA 3.0."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from lib import *
from chars import doctor, portrait, limb

PORC = (242, 240, 232)
PORC_D = (196, 196, 206)
PORC_L = (255, 255, 255)
GOO = (58, 36, 30)
GOO_L = (120, 84, 56)
GLASS = (150, 210, 230)
PURPLE = (170, 110, 230)
GOLD = (236, 196, 90)


# ============================================================ characters
def mask(kind='comedy'):
    """SCP-035: white porcelain theatre mask, 24x28. kind: comedy | tragedy."""
    img = new(24, 28)
    d = ImageDraw.Draw(img)
    d.ellipse([1, 0, 22, 27], fill=rgba(PORC))
    d.chord([1, 0, 22, 27], -70, 70, fill=rgba(PORC_D))
    d.ellipse([3, 1, 19, 25], fill=rgba(PORC))
    d.rectangle([6, 2, 9, 3], fill=rgba(PORC_L))
    K = rgba(OUT[:3])
    if kind == 'comedy':
        d.line([4, 7, 7, 5, 10, 7], fill=rgba(PORC_D))
        d.line([13, 7, 16, 5, 19, 7], fill=rgba(PORC_D))
        d.polygon([(4, 12), (7, 8), (10, 12), (7, 10)], fill=K)
        d.polygon([(13, 12), (16, 8), (19, 12), (16, 10)], fill=K)
        d.chord([5, 12, 18, 23], 0, 180, fill=K)
        d.rectangle([3, 14, 4, 15], fill=rgba((236, 170, 170)))
        d.rectangle([19, 14, 20, 15], fill=rgba((236, 170, 170)))
    else:
        d.line([4, 6, 10, 8], fill=rgba(PORC_D))
        d.line([13, 8, 19, 6], fill=rgba(PORC_D))
        d.polygon([(4, 10), (10, 11), (9, 14), (5, 13)], fill=K)
        d.polygon([(19, 10), (13, 11), (14, 14), (18, 13)], fill=K)
        d.arc([5, 18, 18, 30], 205, 335, fill=K, width=3)
    return outline(img, rgba((70, 66, 84)))


def drips(dst, mx, my, t, kind='comedy', strength=1.0, floor=None):
    """Viscous corrosive liquid seeping from eyes and mouth. (mx, my) = mask top-left."""
    d = DR(dst)
    srcs = ((7, 12), (16, 12), (11, 22)) if kind == 'comedy' else ((7, 14), (16, 14), (11, 23))
    for i, (sx, sy) in enumerate(srcs):
        x, y = mx + sx, my + sy
        L = 3 + 2 * math.sin(t * 1.3 + i * 2)
        d.line([x, y, x, y + L], fill=rgba(GOO), width=2)
        d.point((x, y + 1), fill=rgba(GOO_L))
        u = (t * 0.7 + i * 0.37) % 1
        fall_to = (floor if floor is not None else y + 30)
        dy = y + L + u * u * (fall_to - y - L)
        if strength > 0:
            d.rectangle([x, dy, x + 1, dy + 2], fill=rgba(GOO))


def guard2(blink=False, look=1):
    """Heavy-armoured site guard (olive), holding a rifle across the chest."""
    img = new(30, 64)
    d = ImageDraw.Draw(img)
    cx, by = 14, 2
    OL, OL2, OLD = (74, 84, 56), (98, 110, 72), (50, 58, 40)
    for hipx in (cx - 3, cx + 3):
        d.rectangle([hipx - 2, by + 38, hipx + 2, by + 55], fill=rgba(OLD))
        d.rectangle([hipx - 3, by + 55, hipx + 3, by + 59], fill=rgba((30, 28, 26)))
    d.rounded_rectangle([cx - 9, by + 15, cx + 9, by + 40], radius=3, fill=rgba(OL))
    d.rectangle([cx - 7, by + 18, cx + 7, by + 32], fill=rgba(OL2))
    for py in (20, 25):
        d.rectangle([cx - 6, by + py, cx - 2, by + py + 3], fill=rgba(OLD))
        d.rectangle([cx + 2, by + py, cx + 6, by + py + 3], fill=rgba(OLD))
    d.rectangle([cx - 9, by + 36, cx + 9, by + 38], fill=rgba((40, 36, 30)))
    # rifle across chest
    d.line([cx - 10, by + 33, cx + 11, by + 20], fill=rgba((36, 36, 42)), width=3)
    d.line([cx + 6, by + 23, cx + 7, by + 28], fill=rgba((36, 36, 42)), width=2)
    limb(d, cx - 7, by + 18, 70, 8, -60, 8, 4, OL)
    limb(d, cx + 7, by + 18, 110, 7, -70, 7, 4, OL)
    # helmet + gas-mask visor
    d.rectangle([cx - 2, by + 12, cx + 2, by + 15], fill=rgba(OLD))
    d.rounded_rectangle([cx - 8, by, cx + 8, by + 14], radius=6, fill=rgba(OL))
    d.rectangle([cx - 8, by + 3, cx + 8, by + 4], fill=rgba(OLD))
    vx = cx - 4 + look * 2
    vc = (230, 120, 60) if not blink else (140, 70, 40)
    d.rectangle([vx, by + 6, vx + 8, by + 9], fill=rgba(vc))
    d.point((vx + 1, by + 6), fill=rgba((255, 220, 180)))
    d.rectangle([cx - 2, by + 10, cx + 2, by + 13], fill=rgba((40, 40, 44)))
    out = outline(img)
    return out if look > 0 else out.transpose(FLIP)


def psy(pen=0.0, blink=False):
    """The on-site psychologist, sitting in her armchair, facing left (towards the doctor)."""
    img = new(40, 56)
    d = ImageDraw.Draw(img)
    # armchair
    d.rounded_rectangle([12, 14, 38, 50], radius=6, fill=rgba((150, 60, 60)))
    d.rounded_rectangle([4, 32, 38, 46], radius=4, fill=rgba((176, 76, 72)))
    d.rectangle([6, 46, 9, 55], fill=rgba((90, 54, 40)))
    d.rectangle([32, 46, 35, 55], fill=rgba((90, 54, 40)))
    # legs (crossed)
    d.line([20, 36, 8, 38], fill=rgba((60, 60, 90)), width=5)
    d.line([8, 38, 8, 48], fill=rgba((60, 60, 90)), width=4)
    d.rectangle([4, 48, 10, 50], fill=rgba((40, 30, 30)))
    # body (cardigan)
    d.rounded_rectangle([16, 16, 30, 36], radius=4, fill=rgba((130, 90, 170)))
    d.rectangle([16, 16, 19, 36], fill=rgba((104, 70, 140)))
    d.line([22, 18, 22, 34], fill=rgba((240, 230, 210)))
    # head
    d.rectangle([21, 12, 25, 16], fill=rgba((200, 146, 110)))
    d.rounded_rectangle([15, 0, 29, 14], radius=5, fill=rgba((214, 160, 120)))
    d.rounded_rectangle([17, -2, 31, 6], radius=3, fill=rgba((170, 170, 176)))
    d.ellipse([27, 0, 33, 7], fill=rgba((170, 170, 176)))            # bun
    d.rectangle([28, 4, 31, 10], fill=rgba((170, 170, 176)))
    d.rectangle([15, 6, 23, 8], fill=rgba(P['frame']))
    d.rectangle([16, 6, 17, 7], fill=rgba(P['lens'])); d.rectangle([20, 6, 21, 7], fill=rgba(P['lens']))
    if blink:
        d.line([16, 7, 21, 7], fill=rgba((170, 120, 90)))
    d.line([16, 11, 18, 11], fill=rgba(P['red_d']))
    # notebook + pen
    d.rectangle([8, 26, 16, 33], fill=rgba((250, 250, 245)))
    d.line([9, 28, 15, 28], fill=rgba((170, 170, 190)))
    d.line([9, 30, 14, 30], fill=rgba((170, 170, 190)))
    px = 10 + 4 * pen
    d.line([px, 30, px + 3, 25], fill=rgba(P['pen']))
    limb(d, 20, 20, 150, 6, -30, 6, 4, (130, 90, 170))
    return outline(img)


def mannequin(turn=0.0):
    """Featureless shop mannequin (only ever shown as a dim silhouette)."""
    img = new(22, 62)
    d = ImageDraw.Draw(img)
    c = (40, 36, 54)
    hx = 11 + int(round(turn * 2))
    d.ellipse([hx - 5, 1, hx + 5, 13], fill=rgba(c))
    d.rectangle([9, 12, 13, 15], fill=rgba(c))
    d.polygon([(4, 15), (18, 15), (16, 36), (6, 36)], fill=rgba(c))
    d.line([4, 16, 2, 34], fill=rgba(c), width=3)
    d.line([18, 16, 20, 34], fill=rgba(c), width=3)
    d.line([8, 36, 8, 58], fill=rgba(c), width=3)
    d.line([14, 36, 14, 58], fill=rgba(c), width=3)
    d.rectangle([5, 58, 17, 60], fill=rgba((30, 28, 40)))
    return img


# ============================================================ S1 GOTHIC ARTEFACT WING, FULL MOON, AUTUMN
class E1:
    dur = 6.0

    def __init__(self):
        r = rng(35)
        sky = dither_grad(W, H, [(0, (14, 12, 34)), (0.45, (40, 30, 70)), (0.75, (84, 58, 96)), (1, (60, 44, 70))], 12)
        d = DR(sky)
        for i in range(40):
            d.point((r.randrange(W), r.randrange(0, 150)), fill=rgba((230, 220, 255)))
        # full moon
        d.ellipse([118, 30, 158, 70], fill=rgba((250, 240, 210)))
        d.ellipse([128, 40, 136, 48], fill=rgba((226, 214, 186)))
        d.ellipse([142, 52, 148, 58], fill=rgba((226, 214, 186)))
        self.sky = sky
        b = new(W, H)
        bd = ImageDraw.Draw(b)
        # cobbled courtyard
        bd.rectangle([0, 250, W, H], fill=rgba((58, 54, 66)))
        for y in range(252, H, 6):
            off = 0 if (y // 6) % 2 else 5
            for x in range(-5 + off, W, 10):
                bd.rectangle([x + 1, y + 1, x + 8, y + 4], fill=rgba((72, 68, 82)))
        # brick building with pointed gables
        bd.rectangle([14, 120, 166, 250], fill=rgba((110, 60, 56)))
        for y in range(122, 250, 5):
            off = 0 if (y // 5) % 2 else 4
            for x in range(14 + off, 166, 8):
                bd.line([x, y, x, y + 4], fill=rgba((92, 48, 46)))
            bd.line([14, y, 166, y], fill=rgba((92, 48, 46)))
        bd.polygon([(10, 122), (90, 70), (170, 122)], fill=rgba((70, 50, 64)))
        bd.polygon([(16, 120), (90, 76), (164, 120)], fill=rgba((96, 70, 84)))
        # clock-less rose window
        bd.ellipse([78, 88, 102, 112], fill=rgba((40, 30, 40)))
        bd.ellipse([81, 91, 99, 109], fill=rgba((200, 150, 70)))
        for a in range(0, 360, 45):
            bd.line([90, 100, 90 + math.cos(math.radians(a)) * 9, 100 + math.sin(math.radians(a)) * 9],
                    fill=rgba((40, 30, 40)))
        # arched windows
        for wx in (26, 52, 116, 142):
            bd.rectangle([wx, 140, wx + 14, 172], fill=rgba((40, 30, 40)))
            bd.ellipse([wx, 133, wx + 14, 147], fill=rgba((40, 30, 40)))
            bd.line([wx + 7, 136, wx + 7, 172], fill=rgba((70, 50, 60)))
        # big arched door
        bd.rectangle([72, 186, 108, 250], fill=rgba((60, 40, 40)))
        bd.ellipse([72, 170, 108, 206], fill=rgba((60, 40, 40)))
        # plaque
        bd.rectangle([56, 124, 124, 134], fill=rgba((30, 26, 34)))
        b.alpha_composite(text_img("ARTEFACTS", GOLD), (63, 124))
        # stone steps
        bd.rectangle([66, 248, 114, 252], fill=rgba((120, 116, 126)))
        # gas lamps
        for lx in (40, 140):
            bd.rectangle([lx, 196, lx + 2, 250], fill=rgba((30, 30, 36)))
            bd.rectangle([lx - 3, 188, lx + 5, 196], fill=rgba((30, 30, 36)))
        self.house = outline(b)
        self.leaves = [(r.uniform(0, W), r.uniform(-40, H), r.uniform(8, 18), r.random()) for _ in range(16)]
        self.clouds = [(r.uniform(0, W), r.uniform(20, 100), r.uniform(30, 60)) for _ in range(5)]

    def frame(self, t):
        img = self.sky.copy()
        d = DR(img)
        for (cx, cy, cw) in self.clouds:
            x = (cx + t * 4) % (W + 80) - 40
            d.ellipse([x, cy, x + cw, cy + 9], fill=rgba((30, 24, 50), 170))
        img.alpha_composite(self.house)
        # windows: one lit window flickers (candle)
        if math.sin(t * 9) + math.sin(t * 3.1) > -0.6:
            d.rectangle([143, 141, 155, 171], fill=rgba((240, 190, 90), 140))
        # lamps flicker
        for i, lx in enumerate((40, 140)):
            k = 0.55 + 0.15 * math.sin(t * 13 + i * 3) * math.sin(t * 5 + i)
            glow(img, lx + 1, 192, 16, (255, 200, 110), k)
            d.rectangle([lx - 2, 189, lx + 4, 195], fill=rgba((255, 226, 150)))
        # door opens: warm light spilling out
        k = ease((t - 3.6) / 0.9)
        if k > 0:
            d.rectangle([90 - 16 * k, 186, 90 + 16 * k, 250], fill=rgba((255, 220, 160)))
            glow(img, 90, 220, 34 * k, (255, 210, 140), 0.3)
        # doctor walks to the door
        if t < 3.4:
            x = lerp(-34, 72, ease_out(t / 3.4))
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag')
        else:
            x = 72
            spr, _ = doctor(front='down', prop='bag', mouth='neutral' if t < 4 else 'smile',
                            blink=(4.2 < t < 4.3))
        fade = clamp((t - (self.dur - 1.6)) / 0.8)
        if fade > 0:
            a = np.array(spr).astype(np.float32)
            a[:, :, :3] = a[:, :, :3] * (1 - fade) + np.array([255, 220, 160]) * fade
            a[:, :, 3] *= (1 - fade * fade)
            spr = Image.fromarray(a.astype(np.uint8))
        if fade < 1:
            paste(img, spr, x, 250 - 64)
        # falling leaves
        for (lx, ly, sp, p) in self.leaves:
            yy = (ly + t * sp) % (H + 40) - 20
            xx = lx + math.sin(t * 1.5 + p * 9) * 8
            c = (210, 110, 50) if p > 0.5 else (230, 170, 60)
            d.rectangle([xx, yy, xx + 1, yy + 1], fill=rgba(c))
            d.point((xx + 2, yy + (1 if math.sin(t * 4 + p * 6) > 0 else 0)), fill=rgba(c))
        # title
        if t < 3.0:
            ti = text_img("DR PIXEL", (255, 255, 255), shadow=(22, 18, 36), scale=3)
            yk = ease_out(t / 0.6)
            ty = int(lerp(-40, 150, yk) - ease((t - 2.4) / 0.6) * 220)
            paste(img, ti, (W - ti.width) // 2, ty)
            if t > 0.6:
                st = text_img("ÉPISODE 8", PURPLE, shadow=(22, 18, 36))
                paste(img, st, (W - st.width) // 2, ty + 44)
        caption(img, "AILE DES ARTEFACTS", 3.2, t, y=24, accent=GOLD)
        img = iris(img, t, 0.6, opening=True)
        if t > self.dur - 0.5:
            img = iris(img, t - (self.dur - 0.5), 0.5, opening=False, cx=90, cy=220)
        return img


# ============================================================ S2 LEAD-SHIELDED CORRIDOR (travelling) + triple lock
class E2:
    dur = 7.0
    WW = 440

    def __init__(self):
        r = rng(8)
        w = new(self.WW, H, rgba((52, 56, 64)))
        d = DR(w)
        d.rectangle([0, 0, self.WW, 60], fill=rgba((34, 36, 44)))
        # lead plates with rivets
        for x in range(0, self.WW, 34):
            for y in (66, 132, 198):
                d.rectangle([x + 2, y, x + 32, y + 62], fill=rgba((92, 96, 108)))
                d.rectangle([x + 2, y, x + 32, y + 2], fill=rgba((120, 124, 136)))
                for (rx, ry) in ((5, 4), (29, 4), (5, 58), (29, 58)):
                    d.point((x + rx, y + ry), fill=rgba((60, 62, 72)))
        # "Pb" plaques
        for x in range(30, 320, 102):
            d.rectangle([x, 96, x + 20, 110], fill=rgba((40, 44, 52)))
            w.alpha_composite(text_img("PB", (200, 204, 220)), (x + 4, 97))
        # floor
        d.rectangle([0, 262, self.WW, H], fill=rgba((40, 42, 50)))
        d.rectangle([0, 262, self.WW, 265], fill=rgba((230, 180, 40)))
        for sx in range(0, self.WW, 10):
            d.polygon([(sx, 262), (sx + 5, 262), (sx + 2, 265), (sx - 3, 265)], fill=rgba((30, 30, 34)))
        # vault door at the end
        d.rectangle([334, 120, 414, 262], fill=rgba((70, 74, 84)))
        d.rectangle([340, 128, 408, 262], fill=rgba((126, 130, 142)))
        d.rectangle([372, 128, 376, 262], fill=rgba((80, 84, 96)))
        d.rectangle([336, 104, 412, 118], fill=rgba((24, 26, 34)))
        w.alpha_composite(text_img("SCP-035", PURPLE), (353, 105))
        self.world = outline(w)
        self.steam = [(r.uniform(0, self.WW), r.random()) for _ in range(4)]

    def frame(self, t):
        # doctor walks right, camera follows
        walk = clamp(t / 4.0)
        dx = lerp(10, 292, ease(walk))
        cam = clamp(dx - 32, 0, self.WW - W)
        img = self.world.copy()
        d = DR(img)
        # ceiling lights, one flickering
        for i, lx in enumerate(range(20, self.WW, 60)):
            on = not (i == 3 and math.sin(t * 17) > 0.3)
            d.rectangle([lx, 58, lx + 24, 62], fill=rgba((255, 250, 220) if on else (90, 90, 90)))
            if on:
                d.polygon([(lx, 62), (lx + 24, 62), (lx + 40, 262), (lx - 16, 262)], fill=rgba((255, 250, 220), 18))
        # steam vents
        for (sx, p) in self.steam:
            for j in range(3):
                u = (t * 0.6 + p + j / 3) % 1
                d.ellipse([sx - 3 - u * 6, 250 - u * 50, sx + 3 + u * 6, 256 - u * 50],
                          fill=rgba((200, 206, 220), int(90 * (1 - u))))
        # three locks
        for i in range(3):
            ly = 150 + i * 34
            open_t = 4.6 + i * 0.6
            ok = t > open_t
            rot = (t * 3 if not ok else open_t * 3)
            d.ellipse([366, ly - 8, 382, ly + 8], fill=rgba((60, 64, 74)))
            ax = 374 + math.cos(rot) * 6
            ay = ly + math.sin(rot) * 6
            d.line([374, ly, ax, ay], fill=rgba((220, 224, 236)), width=2)
            c = (60, 255, 120) if ok else (255, 70, 70)
            d.rectangle([386, ly - 2, 390, ly + 2], fill=rgba(c))
            if ok:
                glow(img, 388, ly, 6, c, 0.5)
        # guards on each side of the door
        g1 = guard2(blink=(2.0 < t < 2.1), look=1)
        g2 = guard2(blink=(3.1 < t < 3.2), look=-1)
        paste(img, g2, 318, 262 - 61)
        paste(img, g1, 408, 262 - 61)
        # doctor
        if t < 4.0:
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag')
        else:
            spr, _ = doctor(front='clip' if t < 6.4 else 'down', prop='clip' if t < 6.4 else 'bag',
                            blink=(5.3 < t < 5.4), mouth='neutral')
        paste(img, spr, dx, 262 - 64)
        view = img.crop((int(cam), 0, int(cam) + W, H))
        caption(view, "BLINDAGE AU PLOMB", 0.5, t, y=22, accent=(200, 204, 220))
        caption(view, "TRIPLE VERROU", 4.6, t, y=286, accent=(60, 255, 120))
        view = iris(view, t, 0.4, opening=True)
        if t > self.dur - 0.5:
            view = iris(view, t - (self.dur - 0.5), 0.5, opening=False, cx=W / 2, cy=190)
        return view


# ============================================================ helpers: the containment room
CASE_X0, CASE_X1, CASE_Y0, CASE_Y1 = 100, 136, 140, 206
MASK_X, MASK_Y = 106, 158


class Room:
    def __init__(self):
        bg = new(W, H, rgba((30, 30, 40)))
        d = DR(bg)
        # riveted steel walls
        for x in range(0, W, 30):
            d.rectangle([x + 1, 40, x + 29, 238], fill=rgba((44, 46, 58)))
            d.line([x + 1, 40, x + 1, 238], fill=rgba((58, 60, 74)))
            for y in range(46, 238, 18):
                d.point((x + 4, y), fill=rgba((70, 72, 88)))
                d.point((x + 26, y), fill=rgba((70, 72, 88)))
        d.rectangle([0, 0, W, 40], fill=rgba((20, 20, 28)))
        # floor grid
        d.rectangle([0, 238, W, H], fill=rgba((36, 38, 48)))
        for x in range(-40, W + 40, 14):
            d.line([x, 238, x + (x - 90) * 0.6, H], fill=rgba((48, 50, 62)))
        for y in (246, 258, 274, 296):
            d.line([0, y, W, y], fill=rgba((48, 50, 62)))
        d.line([0, 238, W, 238], fill=rgba((70, 72, 88)))
        # warning sign
        d.rectangle([14, 70, 58, 98], fill=rgba((230, 180, 40)))
        d.rectangle([16, 72, 56, 96], fill=rgba((30, 30, 34)))
        bg.alpha_composite(text_img("NE PAS", (230, 180, 40)), (19, 73))
        bg.alpha_composite(text_img("TOUCHER", (230, 180, 40)), (16, 84))
        # pedestal
        d.rectangle([CASE_X0 - 4, CASE_Y1, CASE_X1 + 4, 238], fill=rgba((80, 84, 98)))
        d.rectangle([CASE_X0 - 6, CASE_Y1, CASE_X1 + 6, CASE_Y1 + 4], fill=rgba((110, 114, 128)))
        d.rectangle([CASE_X0 - 4, 232, CASE_X1 + 4, 238], fill=rgba((60, 62, 74)))
        # ceiling spot fixture
        d.rectangle([110, 40, 126, 46], fill=rgba((60, 62, 74)))
        self.bg = outline(bg)

    def draw(self, img, t, kind='comedy', spot=True):
        d = DR(img)
        if spot:
            d.polygon([(112, 46), (124, 46), (CASE_X1 + 14, 236), (CASE_X0 - 14, 236)], fill=rgba((255, 250, 230), 26))
        # pool of goo on the case floor + corrosion smoke
        d.rectangle([110, CASE_Y1 - 3, 128, CASE_Y1 - 1], fill=rgba(GOO))
        for j in range(3):
            u = (t * 0.5 + j / 3) % 1
            sx = 114 + j * 5 + math.sin(t * 2 + j) * 2
            d.rectangle([sx, CASE_Y1 - 5 - u * 18, sx + 1, CASE_Y1 - 4 - u * 18], fill=rgba((180, 200, 140), int(150 * (1 - u))))
        m = mask(kind)
        bobm = int(round(math.sin(t * 1.2) * 1))
        paste(img, m, MASK_X, MASK_Y + bobm)
        drips(img, MASK_X, MASK_Y + bobm, t, kind, floor=CASE_Y1 - 3)
        # glass case (10 cm thick)
        d.rectangle([CASE_X0, CASE_Y0, CASE_X1, CASE_Y1], fill=rgba(GLASS, 46))
        d.rectangle([CASE_X0, CASE_Y0, CASE_X0 + 2, CASE_Y1], fill=rgba(GLASS, 120))
        d.rectangle([CASE_X1 - 2, CASE_Y0, CASE_X1, CASE_Y1], fill=rgba(GLASS, 120))
        d.rectangle([CASE_X0, CASE_Y0, CASE_X1, CASE_Y0 + 2], fill=rgba(GLASS, 150))
        sh = (t * 18) % 80 - 20
        d.polygon([(CASE_X0 + 4 + sh * 0.3, CASE_Y0 + 4), (CASE_X0 + 9 + sh * 0.3, CASE_Y0 + 4),
                   (CASE_X0 + 4 + sh * 0.3, CASE_Y0 + 20)], fill=rgba((255, 255, 255), 90))
        d.rectangle([CASE_X0 - 1, CASE_Y0 - 1, CASE_X1 + 1, CASE_Y1 + 1], outline=rgba((22, 30, 40)))


ROOM = None


def room():
    global ROOM
    if ROOM is None:
        ROOM = Room()
    return ROOM


# ============================================================ S3 THE MASK IN ITS CASE (wide, then close x2)
class E3:
    dur = 7.0

    def frame(self, t):
        R = room()
        img = R.bg.copy()
        d = DR(img)
        # red lamp
        if int(t * 2) % 2:
            glow(img, 160, 52, 8, (255, 60, 60), 0.5)
            d.rectangle([158, 50, 162, 54], fill=rgba((255, 90, 90)))
        glitch = 4.8 < t < 5.0 or 6.4 < t < 6.55
        kind = 'tragedy' if (5.0 < t < 6.4) else 'comedy'
        R.draw(img, t, kind)
        # doctor enters and stops at a safe distance
        if t < 2.2:
            x = lerp(-34, 34, ease_out(t / 2.2))
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag')
        else:
            startled = 5.0 < t < 5.8
            spr, _ = doctor(front='point' if startled else 'down', prop=None if startled else 'bag',
                            mouth='open' if startled else 'neutral', blink=(3.0 < t < 3.1), bob=-2 if 5.0 < t < 5.15 else 0)
            x = 34
        paste(img, spr, x, 238 - 64)
        if t < 3.6:
            view = img
            caption(view, "SCP-035 - CLASSE : KETER", 0.6, t, y=24, accent=PURPLE)
        else:
            view = img.crop((73, 100, 163, 260)).resize((W, H), Image.NEAREST)
            if glitch:
                a = np.array(view)
                for y in range(0, H, 4):
                    a[y:y + 2] = np.roll(a[y:y + 2], (y * 7) % 9 - 4, axis=1)
                a[:, :, :3] = np.clip(a[:, :, :3].astype(int) + 60, 0, 255)
                view = Image.fromarray(a.astype(np.uint8))
            caption(view, "COMÉDIE... OU TRAGÉDIE ?", 4.4, t, y=286, accent=PURPLE)
            if t < 3.75:
                view = letterbox_flash(view, 1 - (t - 3.6) / 0.15)
        view = iris(view, t, 0.4, opening=True)
        if t > self.dur - 0.4:
            view = iris(view, t - (self.dur - 0.4), 0.4, opening=False, cx=W / 2, cy=150)
        return view


# ============================================================ S4 CORROSIVE LIQUID (close x2, doctor + case)
class E4:
    dur = 6.6

    def frame(self, t):
        R = room()
        img = R.bg.copy()
        d = DR(img)
        R.draw(img, t * 1.4, 'comedy')
        # tiny etch cracks growing on the glass bottom
        k = clamp(t / 5)
        for i, (cx, ln) in enumerate(((108, 8), (122, 6), (130, 9))):
            L = ln * k
            d.line([cx, CASE_Y1 - 1, cx + L * 0.5, CASE_Y1 - 1 - L], fill=rgba((230, 250, 255), 200))
        # wall calendar counting the days before the case swap
        d.rectangle([140, 116, 168, 140], fill=rgba((240, 240, 236)))
        d.rectangle([140, 116, 168, 121], fill=rgba(P['red']))
        day = 1 + int(clamp(t / 4) * 13)
        img.alpha_composite(text_img(f"J{day}", OUT[:3]), (144, 125))
        # doctor taking notes (keeps his distance)
        spr, _ = doctor(front='clip', prop='clip', blink=(1.4 < t < 1.5 or 4.6 < t < 4.7),
                        mouth='open' if 2.0 < t < 2.6 else 'neutral')
        paste(img, spr, 50, 238 - 64)
        # pen scribbles
        if int(t * 6) % 2:
            d.point((80, 197), fill=rgba(P['pen']))
        view = img.crop((46, 110, 136, 270)).resize((W, H), Image.NEAREST)
        caption(view, "LIQUIDE CORROSIF", 0.4, t, y=22, accent=GOO_L)
        caption(view, "VERRE CHANGÉ TOUS LES 14 J", 3.6, t, y=286, accent=GLASS)
        view = iris(view, t, 0.3, opening=True)
        if t > self.dur - 0.08:
            view = letterbox_flash(view, 0.8, (20, 12, 30))
        return view


# ============================================================ S5 PORTRAIT: the call of the mask
class E5:
    dur = 6.6

    def __init__(self):
        r = rng(5)
        self.motes = [(r.uniform(0, W), r.uniform(0, H), r.random()) for _ in range(24)]

    def frame(self, t):
        # deep purple vignette swirl
        yy, xx = np.mgrid[0:H, 0:W]
        rr = np.hypot(xx - 90, yy - 110)
        band = ((rr - t * 18) // 14).astype(int) % 2
        a = np.zeros((H, W, 4), np.uint8)
        a[:, :, 0] = np.where(band, 34, 26)
        a[:, :, 1] = np.where(band, 20, 14)
        a[:, :, 2] = np.where(band, 56, 42)
        a[:, :, 3] = 255
        img = Image.fromarray(a)
        d = DR(img)
        # huge ghostly mask hovering behind the doctor
        pulse = 0.5 + 0.5 * math.sin(t * 2.2)
        m = mask('comedy').resize((72, 84), Image.NEAREST)
        ma = np.array(m)
        ma[:, :, 3] = (ma[:, :, 3] * (0.25 + 0.2 * pulse)).astype(np.uint8)
        paste(img, Image.fromarray(ma), 54, 40 + math.sin(t) * 3)
        for (mx, my, p) in self.motes:
            yy2 = (my - t * 10 * (0.5 + p)) % H
            if math.sin(t * 3 + p * 20) > -0.2:
                d.point((mx + math.sin(t + p * 9) * 4, yy2), fill=rgba(PURPLE))
        # whispers
        words = ["PORTE-MOI...", "APPROCHE...", "PORTE-MOI..."]
        for i, w in enumerate(words):
            ph = (t * 0.45 + i / 3) % 1
            if t > 0.8 + i * 0.5:
                ti = text_img(w, (200, 160, 255))
                al = np.array(ti)
                al[:, :, 3] = (al[:, :, 3] * math.sin(ph * math.pi)).astype(np.uint8)
                paste(img, Image.fromarray(al), 10 + (i % 2) * 70 + math.sin(t + i) * 6, 30 + ph * 110)
        # the doctor resists: frowns, then shuts his eyes firmly
        resist = t > 3.2
        pt = portrait(brow='frown' if t > 1.4 else 'raise', blink=resist,
                      mouth='open' if 1.4 < t < 2.2 else ('neutral' if not resist else 'smile'),
                      glint=((t - 4.4) / 0.6) if 4.4 < t < 5.0 else -1,
                      bubble='!' if 1.4 < t < 2.6 else None)
        paste(img, pt, 30, 320 - 112 - 34)
        d.rectangle([0, 286, W, H], fill=rgba((20, 14, 30)))
        caption(img, "DISTANCE DE SÉCURITÉ : 2 M", 0.5, t, y=22, accent=PURPLE)
        caption(img, "SURTOUT, NE LE PORTE PAS !", 3.4, t, y=292, accent=P['red'])
        img = iris(img, t, 0.25, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False, cx=90, cy=190)
        return img


# ============================================================ S6 BLACKOUT: flashlight, silhouettes (wide)
class E6:
    dur = 7.0

    def frame(self, t):
        R = room()
        lit = R.bg.copy()
        # mannequins in the back, only "there" during the blackout
        phase2 = t > 3.4
        for i, mx in enumerate((140, 158) if not phase2 else (146, 164)):
            m = mannequin(turn=(-1 if (phase2 and i == 0) else 0))
            paste(lit, m, mx, 238 - 61)
        R.draw(lit, t, 'comedy', spot=False)
        hand_pose = 'point' if t > 1.3 else 'down'
        spr, hand = doctor(front=hand_pose, prop=None, mouth='open' if 1.0 < t < 1.6 else 'neutral',
                           blink=(5.0 < t < 5.1))
        dxp = 30
        paste(lit, spr, dxp, 238 - 64)
        lights_on = t < 1.0 or (1.15 < t < 1.25)
        emergency = t > 5.2
        if lights_on:
            img = lit
        else:
            dark = np.array(lit).astype(np.float32)
            dark[:, :, :3] = dark[:, :, :3] * 0.18 + np.array([4, 2, 10])
            if emergency and int(t * 3) % 2:
                dark[:, :, 0] += 46
            dark = Image.fromarray(np.clip(dark, 0, 255).astype(np.uint8))
            msk = Image.new('L', (W, H), 0)
            md = ImageDraw.Draw(msk)
            if t > 1.4:
                hx, hy = dxp + hand[0], 238 - 64 + hand[1]
                ang = math.radians(-6 + math.sin((t - 1.4) * 1.1) * 20)
                L = 200
                p1 = (hx + math.cos(ang - 0.2) * L, hy + math.sin(ang - 0.2) * L)
                p2 = (hx + math.cos(ang + 0.2) * L, hy + math.sin(ang + 0.2) * L)
                md.polygon([(hx, hy), p1, p2], fill=200)
                md.ellipse([hx - 2, hy - 2, hx + 2, hy + 2], fill=255)
            # the doctor stays faintly visible
            md2 = Image.new('L', (W, H), 0)
            md2.paste(Image.fromarray(((np.array(spr)[:, :, 3] > 0) * 90).astype(np.uint8)), (dxp, 238 - 64))
            msk = Image.fromarray(np.maximum(np.array(msk), np.array(md2)))
            img = Image.composite(lit, dark, msk)
            d = DR(img)
            # dim purple rim on the silhouettes standing in the dark
            for i, mx in enumerate((140, 158) if not phase2 else (146, 164)):
                rim = outline(mannequin(turn=(-1 if (phase2 and i == 0) else 0)), rgba((96, 70, 140)))
                ra = np.array(rim)
                ra[:, :, 3] = np.where(ra[:, :, :3].sum(axis=2) > 200, 200, 0)
                paste(img, Image.fromarray(ra), mx - 0, 238 - 61)
            # the mask's eyes keep a faint glow in the dark
            glow(img, MASK_X + 12, MASK_Y + 10, 10, PURPLE, 0.25)
            for ex in (MASK_X + 7, MASK_X + 16):
                d.point((ex, MASK_Y + 10), fill=rgba((220, 190, 255)))
        caption(img, "COUPURE DE COURANT !", 1.2, t, y=24, accent=P['red'])
        caption(img, "PSY DE GARDE 24H/24", 5.4, t, y=286, accent=PURPLE)
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.5:
            img = iris(img, t - (self.dur - 0.5), 0.5, opening=False, cx=48, cy=200)
        return img


# ============================================================ S7 PSYCHOLOGIST'S OFFICE AT DAWN, to be continued
class E7:
    dur = 7.6

    def __init__(self):
        bg = new(W, H, rgba((236, 220, 190)))
        d = DR(bg)
        # wallpaper stripes
        for x in range(0, W, 12):
            d.rectangle([x, 0, x + 5, 240], fill=rgba((228, 210, 178)))
        d.rectangle([0, 230, W, 240], fill=rgba((150, 100, 70)))
        # wooden floor + rug
        d.rectangle([0, 240, W, H], fill=rgba((168, 116, 76)))
        for y in range(244, H, 8):
            d.line([0, y, W, y], fill=rgba((146, 98, 62)))
        d.ellipse([20, 250, 170, 290], fill=rgba((120, 70, 110)))
        d.ellipse([30, 254, 160, 286], fill=rgba((150, 96, 136)))
        # window (dawn)
        d.rectangle([18, 56, 78, 130], fill=rgba((110, 80, 60)))
        win = dither_grad(54, 68, [(0, (90, 110, 190)), (0.6, (250, 170, 140)), (1, (255, 220, 150))], 8)
        bg.alpha_composite(win, (21, 59))
        d.ellipse([40, 104, 58, 122], fill=rgba((255, 236, 170)))
        d.rectangle([21, 112, 74, 127], fill=rgba((80, 90, 120)))
        d.line([48, 59, 48, 127], fill=rgba((110, 80, 60)), width=2)
        d.line([21, 92, 75, 92], fill=rgba((110, 80, 60)), width=2)
        # bookshelf
        d.rectangle([108, 60, 168, 150], fill=rgba((120, 78, 50)))
        cols = [(200, 70, 70), (70, 120, 200), (90, 170, 100), (230, 190, 80), (150, 100, 180)]
        r = rng(3)
        for sy in (64, 94, 124):
            x = 112
            while x < 164:
                bw = r.randint(3, 6)
                d.rectangle([x, sy + r.randint(2, 6), x + bw - 1, sy + 25], fill=rgba(r.choice(cols)))
                x += bw + 1
            d.rectangle([108, sy + 25, 168, sy + 28], fill=rgba((96, 60, 40)))
        # couch
        d.rounded_rectangle([10, 196, 92, 242], radius=6, fill=rgba((60, 110, 120)))
        d.rounded_rectangle([14, 212, 88, 238], radius=4, fill=rgba((80, 140, 150)))
        d.rounded_rectangle([4, 204, 18, 242], radius=4, fill=rgba((60, 110, 120)))
        d.rectangle([16, 240, 20, 248], fill=rgba((90, 54, 40)))
        d.rectangle([82, 240, 86, 248], fill=rgba((90, 54, 40)))
        # small side table
        d.rectangle([96, 214, 112, 218], fill=rgba((120, 78, 50)))
        d.rectangle([102, 218, 106, 246], fill=rgba((96, 60, 40)))
        self.bg = outline(bg)

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        # sunbeam + dust
        d.polygon([(21, 59), (75, 59), (140, 250), (60, 250)], fill=rgba((255, 230, 170), 30))
        r = rng(12)
        for i in range(14):
            px = 40 + r.uniform(0, 80) + math.sin(t + i) * 4
            py = 80 + (r.uniform(0, 160) - t * 5 * (1 + i % 3)) % 170
            d.point((px, py), fill=rgba((255, 250, 220)))
        # plant swaying
        sw = math.sin(t * 1.6) * 2
        d.rectangle([158, 222, 172, 240], fill=rgba((190, 100, 60)))
        for i, (lx, ly) in enumerate(((-6, -16), (0, -22), (6, -15), (-3, -10), (4, -9))):
            d.ellipse([165 + lx + sw - 3, 222 + ly - 3, 165 + lx + sw + 3, 222 + ly + 5], fill=rgba((80, 160, 90)))
        # pendulum clock
        d.rectangle([84, 60, 100, 104], fill=rgba((110, 70, 40)))
        d.ellipse([86, 62, 98, 74], fill=rgba((250, 246, 230)))
        d.line([92, 68, 92, 64], fill=rgba(OUT[:3]))
        d.line([92, 68, 95, 68], fill=rgba(OUT[:3]))
        pa = math.sin(t * 3) * 0.35
        d.line([92, 78, 92 + math.sin(pa) * 16, 78 + math.cos(pa) * 16], fill=rgba(GOLD))
        d.ellipse([92 + math.sin(pa) * 16 - 2, 78 + math.cos(pa) * 16 - 2, 92 + math.sin(pa) * 16 + 2,
                   78 + math.cos(pa) * 16 + 2], fill=rgba(GOLD))
        # coffee steam on side table
        d.rectangle([101, 208, 107, 214], fill=rgba((250, 250, 250)))
        d.rectangle([101, 210, 107, 211], fill=rgba(P['red']))
        for j in range(3):
            u = (t * 0.8 + j / 3) % 1
            d.point((104 + math.sin(u * 6 + j) * 2, 206 - u * 14), fill=rgba((255, 255, 255), int(200 * (1 - u))))
        # psychologist (right) and the doctor (left), sitting-up on the couch side
        ps = psy(pen=(math.sin(t * 6) + 1) / 2 if t < 4.6 else 0.5, blink=(2.3 < t < 2.4))
        paste(img, ps, 122, 246 - 56)
        pose = 'thumb' if 2.6 < t < 4.4 else ('wave' if t > 5.4 and int(t * 3) % 2 else 'down')
        spr, _ = doctor(front=pose, mouth='smile' if t > 2.4 else 'neutral', blink=(1.2 < t < 1.3 or 6.2 < t < 6.3))
        paste(img, spr, 50, 246 - 64)
        caption(img, "BILAN PSY : TOUT VA BIEN", 0.6, t, y=22, accent=(60, 200, 120))
        if t > 4.6:
            ts = text_img("À SUIVRE...", (255, 255, 255), shadow=(22, 18, 36), scale=2)
            if int((t - 4.6) * 3) % 2 == 0 or t > 5.4:
                paste(img, ts, (W - ts.width) // 2, 140)
        d.rectangle([0, 292, W, H], fill=rgba((22, 18, 36), 200))
        c1 = text_img("SCP-035 : KAIN PATHOS CROW", (220, 220, 236))
        c2 = text_img("SCP WIKI - CC BY-SA 3.0", (220, 220, 236))
        paste(img, c1, (W - c1.width) // 2, 293)
        paste(img, c2, (W - c2.width) // 2, 305)
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.7:
            img = iris(img, t - (self.dur - 0.7), 0.7, opening=False, cx=68, cy=210)
        return img


SCENES = [E1, E2, E3, E4, E5, E6, E7]


META = {
    "title": "Dr Pixel - Épisode 8 : Le masque qui sourit (SCP-035)",
    "file": "DrPixel-EP008-SCP-035.mp4",
    "voice": "Charon",
    "tiktok_title": "Dr Pixel face à SCP-035",
    "caption": ("Le docteur Pixel examine un masque de porcelaine qui sourit... et qui veut qu'on le porte 🎭 "
                "Tu aurais résisté, toi ? "
                "#scp #scpfoundation #scp035 #pixelart #animation "
                "· SCP-035 par Kain Pathos Crow, scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "Cette nuit, le docteur Pixel est attendu dans l'aile des artefacts, là où la Fondation garde les objets qu'il ne faut jamais toucher."},
    {"text": "Deux gardes armés surveillent la porte sans jamais entrer. Trois verrous plus tard, la salle blindée de plomb s'ouvre."},
    {"text": "Voici SCP-035, classe Keter. Un masque de porcelaine qui sourit, mais qui parfois se met à pleurer. Et toutes ses photos changent avec lui.",
     "say": "Voici S.C.P. zéro trois cinq, classe Keter. Un masque de porcelaine qui sourit, mais qui parfois se met à pleurer. Et toutes ses photos changent avec lui."},
    {"text": "De ses yeux et de sa bouche coule un liquide qui ronge tout. Même sa vitrine en verre épais doit être changée toutes les deux semaines."},
    {"text": "Surtout, ne t'approche pas. De près, on ressent une terrible envie de le porter. Et celui qui l'enfile, c'est le masque qui prend sa place."},
    {"text": "Coupure de courant. Ce masque peut aussi animer des mannequins, et sa voix est si charmeuse qu'un psychologue reste toujours sur place."},
    {"text": "Le docteur ressort sans l'avoir touché, direction le divan pour un petit bilan. Abonne-toi pour la prochaine consultation du docteur Pixel."},
]
