"""Dr Pixel - Episode 9: 'L'escalier sans fond' (SCP-087, un campus universitaire secret).
SCP-087 by Zaeyde, SCP Wiki, CC BY-SA 3.0."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from lib import *
from chars import doctor, portrait, limb

ICE = (150, 210, 255)        # accent froid de l'épisode
WARM = (255, 214, 130)       # lumière de lampe
CONC = (104, 106, 116)       # béton
CONC_L = (140, 142, 152)
CONC_D = (70, 72, 82)
PALE = (226, 228, 236)


# ============================================================ helpers
def darkness(lit, msk, amb=0.12, tint=(4, 4, 12)):
    """Keep `lit` where msk is bright, darken it elsewhere (retro, quantised mask)."""
    m = np.array(msk).astype(np.float32) / 255.0
    m = np.round(m * 4) / 4  # 5 light levels, pixel-art banding
    a = np.array(lit).astype(np.float32)
    k = amb + (1 - amb) * m[:, :, None]
    a[:, :, :3] = a[:, :, :3] * k + np.array(tint) * (1 - k)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def cone(md, x, y, ang, spread, L, val):
    p1 = (x + math.cos(ang - spread) * L, y + math.sin(ang - spread) * L)
    p2 = (x + math.cos(ang + spread) * L, y + math.sin(ang + spread) * L)
    md.polygon([(x, y), p1, p2], fill=val)


def lamp_cone(md, x, y, ang, L, k=1.0):
    """Three nested cones = soft retro beam."""
    for spread, f, v in ((0.30, 1.0, 110), (0.21, 0.85, 180), (0.12, 0.7, 255)):
        cone(md, x, y, ang, spread, L * f * k, v)
    md.ellipse([x - 4, y - 4, x + 4, y + 4], fill=255)


def flashlight(d, hx, hy, ang):
    ex, ey = hx + math.cos(ang) * 5, hy + math.sin(ang) * 5
    d.line([hx, hy, ex, ey], fill=rgba((60, 62, 74)), width=3)
    d.point((ex, ey), fill=rgba(WARM))


def class_d(phase=None):
    """Small explorer in an orange jumpsuit, facing right, with a helmet lamp."""
    img = new(20, 34)
    d = ImageDraw.Draw(img)
    cx, by = 9, 2
    OR, OR_D = (240, 128, 40), (190, 90, 30)
    s = math.sin(phase * 2 * math.pi) if phase is not None else 0
    for hipx, ang, col in ((cx - 1, 90 + s * 22, OR_D), (cx + 1, 90 - s * 22, OR)):
        _, (fx, fy) = limb(d, hipx, by + 19, ang, 5, 0, 5, 3, col)
        d.rectangle([fx - 1, fy, fx + 2, fy + 1], fill=rgba((40, 40, 46)))
    d.rounded_rectangle([cx - 4, by + 9, cx + 4, by + 21], radius=2, fill=rgba(OR))
    d.rectangle([cx - 4, by + 9, cx - 2, by + 21], fill=rgba(OR_D))
    limb(d, cx + 2, by + 11, 80 - s * 25, 5, -20, 4, 2, OR)
    d.rounded_rectangle([cx - 4, by, cx + 4, by + 8], radius=3, fill=rgba((200, 150, 110)))
    d.rounded_rectangle([cx - 5, by - 1, cx + 4, by + 3], radius=2, fill=rgba((230, 200, 60)))
    d.rectangle([cx + 4, by + 1, cx + 6, by + 2], fill=rgba((255, 250, 200)))
    d.point((cx + 2, by + 4), fill=rgba(OUT[:3]))
    return outline(img)


# ---- side cut-away of the stairwell (13 steps, 38 degrees, semicircular landings, 180 degree turns)
XL0, XL1, XR0, XR1 = 14, 44, 136, 166   # landings
RISE = 64                                # one flight, 13 steps


def flight_pts(xa, ya, xb):
    """Zig-zag profile of 13 steps from (xa,ya) going down towards xb."""
    n = 13
    sx = (xb - xa) / n
    sy = RISE / n
    pts = [(xa, ya)]
    for i in range(n):
        x = xa + sx * (i + 1)
        y = ya + sy * i
        pts.append((x, y))
        pts.append((x, y + sy))
    return pts


def draw_stairs(img, y0, n_flights, col=CONC, col_l=CONC_L, col_d=CONC_D):
    """Draws flights starting at world y0 on the left landing; returns nothing."""
    d = DR(img)
    for k in range(n_flights):
        ya = y0 + k * RISE
        if k % 2 == 0:
            xa, xb = XL1, XR0
        else:
            xa, xb = XR0, XL1
        pts = flight_pts(xa, ya, xb)
        poly = pts + [(xb, ya + RISE + 7), (xa, ya + 7)]
        d.polygon(poly, fill=rgba(col))
        d.line(pts, fill=rgba(col_l))
        d.line([(xa, ya + 7), (xb, ya + RISE + 7)], fill=rgba(col_d))
        # hand rail
        d.line([(xa, ya - 12), (xb, ya + RISE - 12)], fill=rgba((80, 70, 64)))
        for j in range(0, 14, 3):
            px = xa + (xb - xa) * j / 13
            py = ya + RISE * j / 13
            d.line([(px, py - 12), (px, py)], fill=rgba((70, 62, 58)))
        # landing at the end of this flight (semicircle seen from the side)
        ly = ya + RISE
        lx0, lx1 = (XR0, XR1) if k % 2 == 0 else (XL0, XL1)
        d.rectangle([lx0, ly, lx1, ly + 7], fill=rgba(col))
        d.line([lx0, ly, lx1, ly], fill=rgba(col_l))
        if k % 2 == 0:
            d.pieslice([lx1 - 14, ly, lx1 + 8, ly + 14], 270, 90, fill=rgba(col_d))
        else:
            d.pieslice([lx0 - 8, ly, lx0 + 14, ly + 14], 90, 270, fill=rgba(col_d))


def explorer_pos(s, y0):
    """Position (x, feet y, facing) after s flights."""
    k = int(math.floor(s))
    f = s - k
    ya = y0 + k * RISE
    if k % 2 == 0:
        x = XL1 + (XR0 - XL1) * f
        face = 1
    else:
        x = XR0 + (XL1 - XR0) * f
        face = -1
    return x, ya + RISE * f, face


# ============================================================ S1 SNOWY CAMPUS AT NIGHT
class E1:
    dur = 6.0

    def __init__(self):
        r = rng(87)
        sky = dither_grad(W, H, [(0, (10, 12, 30)), (0.45, (30, 34, 66)), (0.75, (60, 60, 96)), (1, (80, 80, 110))], 12)
        d = DR(sky)
        # moon behind thin clouds
        d.ellipse([132, 30, 152, 50], fill=rgba((236, 236, 220)))
        d.ellipse([138, 33, 144, 38], fill=rgba((210, 210, 196)))
        self.sky = sky
        b = new(W, H)
        bd = ImageDraw.Draw(b)
        # bare trees far away
        for tx in (6, 28, 150, 172):
            bd.line([tx, 250, tx, 170], fill=rgba((30, 30, 50)), width=2)
            for j in range(4):
                yy = 180 + j * 14
                bd.line([tx, yy, tx - 10 + j * 2, yy - 12], fill=rgba((30, 30, 50)))
                bd.line([tx, yy + 5, tx + 9 - j * 2, yy - 6], fill=rgba((30, 30, 50)))
        # brick university building
        BR, BR_D = (132, 66, 54), (104, 50, 44)
        bd.rectangle([22, 140, 158, 250], fill=rgba(BR))
        for y in range(144, 250, 6):
            off = 0 if (y // 6) % 2 else 4
            for x in range(22 + off, 158, 8):
                bd.point((x, y), fill=rgba(BR_D))
        bd.rectangle([18, 134, 162, 140], fill=rgba((90, 92, 104)))
        # clock tower
        bd.rectangle([74, 84, 106, 140], fill=rgba(BR))
        bd.polygon([(70, 86), (90, 50), (110, 86)], fill=rgba((60, 70, 90)))
        bd.line([90, 50, 90, 40], fill=rgba((60, 70, 90)))
        bd.ellipse([80, 94, 100, 114], fill=rgba((236, 230, 200)))
        bd.ellipse([81, 95, 99, 113], outline=rgba((60, 50, 40)))
        # steps + entrance
        bd.rectangle([76, 214, 104, 250], fill=rgba((70, 50, 44)))
        bd.polygon([(74, 214), (90, 204), (106, 214)], fill=rgba((90, 92, 104)))
        bd.rectangle([70, 246, 110, 250], fill=rgba((110, 112, 124)))
        # ground (snow)
        bd.rectangle([0, 250, W, H], fill=rgba((214, 222, 240)))
        bd.line([0, 250, W, 250], fill=rgba((180, 190, 214)))
        for x in range(0, W, 9):
            bd.point((x + (x * 7) % 5, 258 + (x * 13) % 40), fill=rgba((190, 200, 226)))
        # snow on roofs
        bd.rectangle([18, 132, 162, 134], fill=rgba((230, 236, 250)))
        bd.polygon([(78, 79), (90, 52), (102, 79), (96, 74), (90, 62), (84, 74)], fill=rgba((230, 236, 250)))
        # lamp posts
        for lx in (12, 166):
            bd.rectangle([lx, 214, lx + 2, 250], fill=rgba((40, 40, 52)))
            bd.rectangle([lx - 2, 208, lx + 4, 214], fill=rgba((60, 60, 72)))
        self.bld = outline(b)
        # windows grid
        self.wins = [(x, y) for y in (152, 180) for x in (30, 44, 58, 112, 126, 140)] + \
                    [(x, 222) for x in (30, 44, 126, 140)]
        self.lit_seed = [r.random() for _ in self.wins]
        self.snow = [(r.uniform(0, W), r.uniform(0, H), r.uniform(8, 18), r.random()) for _ in range(70)]

    def frame(self, t):
        img = self.sky.copy()
        d = DR(img)
        img.alpha_composite(self.bld)
        # windows switching on / off one by one
        for (wx, wy), s in zip(self.wins, self.lit_seed):
            on = math.sin(t * 0.7 + s * 12) > 0.3
            d.rectangle([wx, wy, wx + 8, wy + 12], fill=rgba(WARM if on else (34, 36, 56)))
            d.line([wx + 4, wy, wx + 4, wy + 12], fill=rgba((80, 50, 44)))
            d.line([wx, wy + 6, wx + 8, wy + 6], fill=rgba((80, 50, 44)))
        # clock hands turning (time passes)
        a1 = t * 0.6 - math.pi / 2
        a2 = t * 0.05 - math.pi / 3
        d.line([90, 104, 90 + math.cos(a1) * 7, 104 + math.sin(a1) * 7], fill=rgba((40, 30, 30)))
        d.line([90, 104, 90 + math.cos(a2) * 4, 104 + math.sin(a2) * 4], fill=rgba((40, 30, 30)))
        # lamp glows
        for lx in (13, 167):
            glow(img, lx, 211, 14, WARM, 0.3)
        # entrance light opening
        k = ease((t - 3.2) / 0.6)
        if k > 0:
            d.rectangle([90 - 12 * k, 216, 90 + 12 * k, 246], fill=rgba((255, 236, 190)))
            glow(img, 90, 232, 22 * k, WARM, 0.3)
        # doctor walks in the snow, leaving footprints
        if t < 3.0:
            x = lerp(-34, 72, ease_out(t / 3.0))
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag')
        else:
            x = 72
            spr, _ = doctor(front='down', prop='bag', mouth='smile', blink=(3.3 < t < 3.4))
            fade = clamp((t - 4.0) / 0.7)
            if fade > 0:
                a = np.array(spr).astype(np.float32)
                a[:, :, :3] = a[:, :, :3] * (1 - fade) + np.array([255, 236, 190]) * fade
                a[:, :, 3] *= (1 - fade * fade)
                spr = Image.fromarray(a.astype(np.uint8))
        for fx in range(-20, int(x) + 8, 7):
            if fx > -4:
                d.rectangle([fx + 16, 252 + (fx // 7) % 2 * 2, fx + 18, 253 + (fx // 7) % 2 * 2], fill=rgba((170, 180, 210)))
        if t < 4.8:
            paste(img, spr, x, 250 - 63)
        # snowfall
        for (sx, sy, sp, p) in self.snow:
            yy = (sy + t * sp) % H
            xx = (sx + math.sin(t * 1.4 + p * 9) * 3) % W
            d.point((xx, yy), fill=rgba((240, 244, 255)))
            if p > 0.7:
                d.point((xx + 1, yy), fill=rgba((240, 244, 255)))
        # title
        if t < 2.9:
            ti = text_img("DR PIXEL", (255, 255, 255), shadow=(22, 18, 36), scale=3)
            yk = ease_out(t / 0.6)
            ty = int(lerp(H + 10, 256, yk) + ease((t - 2.3) / 0.6) * 120)
            paste(img, ti, (W - ti.width) // 2, ty)
            if t > 0.6:
                st = text_img("ÉPISODE 9", ICE, shadow=(22, 18, 36))
                paste(img, st, (W - st.width) // 2, ty + 42)
        caption(img, "UN CAMPUS TRÈS DISCRET", 3.1, t, y=286, accent=ICE)
        img = iris(img, t, 0.6, opening=True)
        if t > self.dur - 0.5:
            img = iris(img, t - (self.dur - 0.5), 0.5, opening=False, cx=90, cy=232)
        return img


# ============================================================ S2 SCHOOL CORRIDOR (travelling) -> janitor closet
WORLD = 420
DOOR_X = 352


class E2:
    dur = 7.0

    def __init__(self):
        r = rng(12)
        bg = new(WORLD, H, rgba((150, 164, 146)))
        d = DR(bg)
        d.rectangle([0, 0, WORLD, 60], fill=rgba((196, 200, 190)))      # ceiling
        d.rectangle([0, 60, WORLD, 64], fill=rgba((110, 120, 108)))
        d.rectangle([0, 180, WORLD, 250], fill=rgba((96, 120, 110)))     # wainscot
        d.line([0, 180, WORLD, 180], fill=rgba((70, 90, 80)))
        # checker floor
        for x in range(0, WORLD, 12):
            for y in range(250, H, 10):
                if ((x // 12) + (y // 10)) % 2:
                    d.rectangle([x, y, x + 11, y + 9], fill=rgba((210, 206, 190)))
                else:
                    d.rectangle([x, y, x + 11, y + 9], fill=rgba((120, 70, 64)))
        d.line([0, 250, WORLD, 250], fill=rgba((60, 60, 60)))
        # lockers
        for x in range(10, 150, 14):
            d.rectangle([x, 150, x + 12, 250], fill=rgba((70, 110, 170)))
            d.rectangle([x, 150, x + 1, 250], fill=rgba((100, 140, 200)))
            for vy in (156, 159, 162):
                d.line([x + 3, vy, x + 9, vy], fill=rgba((44, 74, 120)))
            d.rectangle([x + 9, 196, x + 10, 202], fill=rgba((200, 200, 210)))
        # windows with night outside
        self.windows = [(166, 84), (250, 84)]
        for wx, wy in self.windows:
            d.rectangle([wx - 2, wy - 2, wx + 50, wy + 60], fill=rgba((220, 220, 210)))
            d.rectangle([wx, wy, wx + 48, wy + 58], fill=rgba((24, 28, 56)))
        # bulletin board
        d.rectangle([228, 160, 244, 176], fill=rgba((170, 120, 70)))
        d.rectangle([306, 100, 340, 150], fill=rgba((170, 120, 70)))
        for i in range(5):
            px, py = 309 + (i % 3) * 10, 104 + (i // 3) * 22
            d.rectangle([px, py, px + 8, py + 12], fill=rgba(((250, 250, 240), (250, 220, 120), (180, 220, 250))[i % 3]))
            d.point((px + 4, py + 1), fill=rgba(P['red']))
        # janitor closet door
        d.rectangle([DOOR_X - 2, 158, DOOR_X + 32, 250], fill=rgba((90, 80, 70)))
        d.rectangle([DOOR_X, 160, DOOR_X + 30, 250], fill=rgba((160, 120, 80)))
        d.rectangle([DOOR_X + 4, 166, DOOR_X + 26, 196], fill=rgba((144, 106, 70)))
        d.rectangle([DOOR_X + 4, 204, DOOR_X + 26, 244], fill=rgba((144, 106, 70)))
        d.rectangle([DOOR_X + 2, 140, DOOR_X + 28, 150], fill=rgba((40, 44, 56)))
        # mop bucket
        d.rectangle([DOOR_X + 38, 236, DOOR_X + 52, 250], fill=rgba((240, 200, 40)))
        d.line([DOOR_X + 46, 250, DOOR_X + 50, 196], fill=rgba((150, 110, 70)), width=2)
        d.rectangle([DOOR_X + 44, 244, DOOR_X + 56, 250], fill=rgba((230, 230, 240)))
        self.bg = outline(bg)
        sign = text_img("ENTRETIEN", (240, 240, 240))
        self.bg.alpha_composite(new(sign.width + 4, 12, rgba((40, 44, 56))), (DOOR_X + 15 - sign.width // 2 - 2, 128))
        self.bg.alpha_composite(sign, (DOOR_X + 15 - sign.width // 2, 128))
        self.snow = [(r.uniform(0, 48), r.uniform(0, 58), r.uniform(6, 12)) for _ in range(30)]

    def frame(self, t):
        world = self.bg.copy()
        d = DR(world)
        # snow behind the windows
        for wx, wy in self.windows:
            for (sx, sy, sp) in self.snow:
                d.point((wx + sx, wy + (sy + t * sp) % 58), fill=rgba((220, 230, 255)))
            d.line([wx + 24, wy, wx + 24, wy + 58], fill=rgba((220, 220, 210)))
        # ceiling neons, one flickering
        for i, nx in enumerate(range(20, WORLD, 80)):
            on = not (i == 3 and (int(t * 9) % 5 == 0 or 2.0 < t < 2.3))
            d.rectangle([nx, 62, nx + 40, 66], fill=rgba((250, 252, 236) if on else (120, 124, 118)))
            if on:
                d.polygon([(nx, 66), (nx + 40, 66), (nx + 56, 120), (nx - 16, 120)], fill=rgba((255, 255, 230), 26))
        # doctor walks along the corridor, camera follows
        if t < 3.6:
            dx = lerp(10, DOOR_X - 34, ease(t / 3.6))
            spr, hand = doctor(phase=(t * 2.0) % 1, prop='bag')
        else:
            dx = DOOR_X - 34
            spr, hand = doctor(front='point' if t > 4.0 else 'down', prop=None if t > 4.0 else 'bag',
                               mouth='open' if 4.6 < t < 5.0 else 'neutral', blink=(5.6 < t < 5.7))
        paste(world, spr, dx, 250 - 63)
        # electro-release lock: key turned the wrong way + voltage
        lx, ly = DOOR_X + 6, 206
        ok = t > 5.2
        d.rectangle([lx - 2, ly - 4, lx + 3, ly + 6], fill=rgba((60, 62, 74)))
        d.point((lx, ly - 2), fill=rgba((60, 255, 120) if ok else (255, 60, 60)))
        if 4.4 < t < 5.2:
            r = rng(int(t * 24))
            px, py = lx, ly + 2
            for i in range(5):
                nx, ny = px + r.uniform(-5, 5), py + r.uniform(-6, 6)
                d.line([px, py, nx, ny], fill=rgba((255, 250, 120)))
                px, py = nx, ny
            glow(world, lx, ly + 2, 8, (255, 250, 160), 0.35)
            ang = -(t - 4.4) * 3      # counter-clockwise
            d.line([lx, ly + 2, lx + math.cos(ang) * 4, ly + 2 + math.sin(ang) * 4], fill=rgba((230, 200, 80)))
        cam = clamp(dx + 18 - W / 2, 0, WORLD - W)
        img = world.crop((int(cam), 0, int(cam) + W, H))
        if t > 3.9:  # cut to a close shot x2 on the door and the lock
            img = img.crop((int(DOOR_X - cam) - 60, 150, int(DOOR_X - cam) + 30, 310)).resize((W, H), Image.NEAREST)
            caption(img, "SERRURE ÉLECTRIQUE", 4.4, t, y=22, accent=(255, 230, 80))
            caption(img, "À TOURNER À L'ENVERS !", 5.4, t, y=286, accent=ICE)
        else:
            caption(img, "UN SIMPLE PLACARD ?", 0.5, t, y=22, accent=ICE)
        if 3.9 < t < 4.0:
            img = letterbox_flash(img, 0.6)
        img = iris(img, t, 0.35, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False, cx=90, cy=180)
        return img


# ============================================================ S3 THE DOOR OPENS: looking down the stairs
class E3:
    dur = 7.0

    def __init__(self):
        lit = new(W, H, rgba((40, 40, 48)))
        d = DR(lit)
        vx, vy = 96, 96
        # converging walls
        d.polygon([(0, 0), (vx - 22, vy - 16), (vx - 22, vy + 40), (0, H)], fill=rgba((84, 84, 92)))
        d.polygon([(W, 0), (vx + 22, vy - 16), (vx + 22, vy + 40), (W, H)], fill=rgba((70, 70, 80)))
        # 13 steps in perspective going down
        for i in range(13, -1, -1):
            z = 1 + i * 0.32
            y = vy + 210 / z
            hw = 86 / z
            y2 = vy + 210 / (z + 0.32)
            d.rectangle([vx - hw, y2, vx + hw, y], fill=rgba(CONC_L if i % 2 else CONC))
            d.line([vx - hw, y2, vx + hw, y2], fill=rgba((170, 172, 180)))
            # cracks / stains
            if i % 4 == 1:
                d.line([vx - hw * 0.4, y2 + 2, vx - hw * 0.2, y - 1], fill=rgba(CONC_D))
        # semicircular landing at the bottom, then the turn into the dark
        z = 1 + 14 * 0.32
        yl = vy + 210 / z
        d.pieslice([vx - 22, yl - 22, vx + 22, yl + 6], 180, 360, fill=rgba(CONC))
        d.rectangle([vx - 22, vy - 16, vx + 22, yl - 16], fill=rgba((20, 20, 26)))
        # railing on the left wall
        d.line([(4, 150), (vx - 20, vy + 8)], fill=rgba((96, 80, 70)), width=2)
        for i in range(6):
            x = 4 + i * (vx - 24) / 6
            y = 150 + i * (vy + 8 - 150) / 6
            d.line([(x, y), (x, y + 40 - i * 5)], fill=rgba((80, 66, 60)))
        # door frame (foreground)
        d.rectangle([0, 0, 14, H], fill=rgba((150, 112, 76)))
        d.rectangle([W - 14, 0, W, H], fill=rgba((150, 112, 76)))
        d.rectangle([0, 0, W, 12], fill=rgba((150, 112, 76)))
        d.line([14, 12, 14, H], fill=rgba((110, 80, 54)))
        d.line([W - 14, 12, W - 14, H], fill=rgba((110, 80, 54)))
        self.lit = outline(lit)
        self.vx, self.vy = vx, vy
        r = rng(3)
        self.dust = [(r.uniform(20, 160), r.uniform(80, 300), r.random()) for _ in range(30)]

    def frame(self, t):
        lit = self.lit.copy()
        d = DR(lit)
        # doctor on the doorstep (left foreground), flashlight towards the stairs
        spr, hand = doctor(front='point' if t > 0.8 else 'down', mouth='open' if 4.0 < t < 4.6 else 'neutral',
                           blink=(2.4 < t < 2.5))
        dxp, dyp = 4, 212
        paste(lit, spr, dxp, dyp)
        hx, hy = dxp + hand[0], dyp + hand[1]
        sweep = math.sin(t * 0.9) * 0.18
        tx, ty = self.vx + 30 * math.sin(t * 0.9), self.vy + 70
        ang = math.atan2(ty - hy, tx - hx)
        if t > 0.8:
            flashlight(d, hx, hy, ang)
        # dust in the beam
        for (mx, my, p) in self.dust:
            yy = (my - t * 4 * (0.5 + p)) % 230 + 80
            d.point((mx + math.sin(t + p * 7) * 3, yy), fill=rgba((230, 220, 190), 160))
        msk = Image.new('L', (W, H), 0)
        md = ImageDraw.Draw(msk)
        md.rectangle([0, 0, W, 14], fill=140)              # corridor light behind
        md.rectangle([0, 0, 16, H], fill=140)
        md.rectangle([W - 16, 0, W, H], fill=140)
        on = t > 0.8 and not (1.0 < t < 1.12)
        if on:
            lamp_cone(md, hx, hy, ang, 260)
        sm = Image.new('L', (W, H), 0)
        sm.paste(Image.fromarray(((np.array(spr)[:, :, 3] > 0) * 200).astype(np.uint8)), (dxp, dyp))
        msk = Image.fromarray(np.maximum(np.array(msk), np.array(sm)))
        img = darkness(lit, msk, amb=0.06)
        # far below, the dark stays dark: nothing beyond the landing
        caption(img, "SCP-087 - CLASSE : EUCLIDE", 1.2, t, y=22, accent=ICE)
        caption(img, "13 MARCHES PUIS UN PALIER", 3.8, t, y=286, accent=WARM)
        img = iris(img, t, 0.5, opening=True, cx=90, cy=180)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False, cx=60, cy=260)
        return img


# ============================================================ S4 THE LIGHT IS SWALLOWED (cut-away, close x2)
class E4:
    dur = 7.0

    def frame(self, t):
        lit = new(W, H, rgba((36, 36, 44)))
        d = DR(lit)
        for y in range(0, H, 10):  # concrete blocks on the back wall
            off = 0 if (y // 10) % 2 else 8
            for x in range(off, W, 16):
                d.rectangle([x, y, x + 15, y + 9], outline=rgba((46, 46, 56)))
        # top landing (with the padded door) then the stairs going down
        d.rectangle([0, 150, XL1, 158], fill=rgba(CONC))
        d.rectangle([0, 92, 6, 150], fill=rgba((150, 112, 76)))
        draw_stairs(lit, 150, 4)
        # doctor on the top landing
        big = 2.0 < t
        spr, hand = doctor(front='point', mouth='open' if 3.0 < t < 3.8 else ('smile' if t > 5.4 else 'neutral'),
                           blink=(1.4 < t < 1.5), glint=1 if big else 0)
        dxp, dyp = 4, 150 - 63
        paste(lit, spr, dxp, dyp)
        hx, hy = dxp + hand[0], dyp + hand[1]
        ang = math.radians(34)
        # the lamp: a small one, then a huge one whose extra light is swallowed
        if big:
            d.rectangle([hx - 1, hy - 4, hx + 8, hy + 3], fill=rgba((230, 200, 60)))
            d.rectangle([hx + 7, hy - 5, hx + 9, hy + 4], fill=rgba((255, 255, 230)))
        else:
            flashlight(d, hx, hy, ang)
        if big:
            surge = ease((t - 2.0) / 0.25) * (1 - ease((t - 2.4) / 1.2))
            k = 0.8 + 1.6 * surge
        else:
            k = 0.8
        msk = Image.new('L', (W, H), 0)
        md = ImageDraw.Draw(msk)
        lamp_cone(md, hx + 4, hy, ang, 120, k)
        sm = Image.new('L', (W, H), 0)
        sm.paste(Image.fromarray(((np.array(spr)[:, :, 3] > 0) * 210).astype(np.uint8)), (dxp, dyp))
        msk = Image.fromarray(np.maximum(np.array(msk), np.array(sm)))
        img = darkness(lit, msk, amb=0.08)
        dd = DR(img)
        # tendrils of darkness eating the beam
        if big and t > 2.3:
            r = rng(int(t * 8))
            for i in range(10):
                u = r.random()
                L = 40 + u * 70
                px = hx + 4 + math.cos(ang) * L + r.uniform(-14, 14)
                py = hy + math.sin(ang) * L + r.uniform(-14, 14)
                dd.ellipse([px - 4, py - 3, px + 4, py + 3], fill=rgba((6, 6, 14), 200))
        # watt meter
        wv = 75 if not big else int(lerp(1000, 75, ease((t - 2.4) / 1.4)))
        ti = text_img(str(wv) + " W", WARM if wv <= 75 else (255, 120, 80), shadow=(10, 8, 18))
        paste(img, ti, 52, 112)
        view = img.crop((0, 60, 90, 220)).resize((W, H), Image.NEAREST)
        caption(view, "PAS PLUS DE 75 WATTS", 0.4, t, y=22, accent=WARM)
        caption(view, "L'ESCALIER BOIT LA LUMIÈRE", 3.6, t, y=286, accent=ICE)
        view = iris(view, t, 0.3, opening=True)
        if t > self.dur - 0.4:
            view = iris(view, t - (self.dur - 0.4), 0.4, opening=False, cx=60, cy=180)
        return view


# ============================================================ S5 ENDLESS DESCENT (cut-away travelling down)
class E5:
    dur = 7.4

    def frame(self, t):
        s = 0.35 + t * 0.42           # flights walked by the explorer
        x, fy, face = explorer_pos(s, 0)
        cam = fy - 170
        lit = new(W, H, rgba((30, 30, 38)))
        d = DR(lit)
        for y in range(-int(cam) % 10 - 10, H, 10):
            off = 0 if ((y + int(cam)) // 10) % 2 else 8
            for xx in range(off, W, 16):
                d.rectangle([xx, y, xx + 15, y + 9], outline=rgba((40, 40, 50)))
        k0 = int(cam // RISE) - 2
        k0 -= k0 % 2
        layer = new(W, H)
        draw_stairs(layer, k0 * RISE - cam, 9)
        lit.alpha_composite(layer)
        spr = class_d(phase=(t * 2.4) % 1)
        if face < 0:
            spr = spr.transpose(FLIP)
        sx, sy = x - 10, fy - cam - 32
        paste(lit, spr, sx, sy)
        msk = Image.new('L', (W, H), 0)
        md = ImageDraw.Draw(msk)
        lx, ly = sx + (16 if face > 0 else 4), sy + 4
        for rr, v in ((54, 110), (36, 180), (20, 255)):
            md.ellipse([lx - rr, ly - rr, lx + rr, ly + rr], fill=v)
        img = darkness(lit, msk, amb=0.05)
        dd = DR(img)
        # the crying comes from below... always the same distance away
        for i in range(3):
            u = (t * 0.6 + i / 3) % 1
            rr = 10 + u * 40
            dd.arc([90 - rr * 2, 300 - rr * 0.6, 90 + rr * 2, 300 + rr * 0.6], 180, 360,
                   fill=rgba(ICE, int(200 * (1 - u))))
        if int(t * 2) % 2:
            sn = text_img("SNIF...", (190, 220, 255))
            paste(img, sn, 70 + math.sin(t * 3) * 4, 262)
        depth = int(s * 13 * 0.25)
        dp = text_img("-" + str(depth) + " M", (60, 255, 120), shadow=(10, 8, 18))
        paste(img, dp, W - dp.width - 6, 46)
        src = text_img("SOURCE -200 M ?", (190, 220, 255), shadow=(10, 8, 18))
        paste(img, src, 6, 46)
        caption(img, "DES PLEURS TOUT EN BAS", 0.5, t, y=22, accent=ICE)
        caption(img, "JAMAIS PLUS PROCHES...", 3.8, t, y=286, accent=P['red'])
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.08:
            img = letterbox_flash(img, 0.8, (0, 0, 0))
        return img




# ============================================================ S6 PORTRAIT: something in the dark
class E6:
    dur = 6.8

    def frame(self, t):
        yy, xx = np.mgrid[0:H, 0:W]
        rr = np.hypot(xx - 90, yy - 200)
        a = np.zeros((H, W, 4), np.uint8)
        lvl = np.clip(60 - (rr // 16) * 8, 6, 60)
        a[:, :, 0] = lvl * 0.7
        a[:, :, 1] = lvl * 0.7
        a[:, :, 2] = lvl
        a[:, :, 3] = 255
        img = Image.fromarray(a.astype(np.uint8))
        d = DR(img)
        # the flicker: lamp dies twice, the second time something is there
        flick = (2.2 < t < 2.32) or (2.5 < t < 3.15)
        face_on = 2.62 < t < 3.0
        if face_on:
            # SCP-087-1: just a pale, featureless oval far in the dark (suggested, never detailed)
            d.ellipse([22, 70, 44, 98], fill=rgba(PALE, 150))
            d.ellipse([26, 74, 40, 94], fill=rgba((236, 238, 244), 200))
        pt = portrait(brow='raise' if t > 3.0 else 'neutral', blink=(1.2 < t < 1.3),
                      mouth='open' if 3.0 < t < 4.6 else 'neutral',
                      glint=((t - 0.6) / 0.6) if 0.6 < t < 1.2 else -1,
                      bubble='!' if 3.1 < t < 4.4 else ('?' if 1.6 < t < 2.2 else None))
        paste(img, pt, 44, 320 - 112 - 36)
        # flashlight under the chin, wobbling
        glow(img, 120, 266, 30 + math.sin(t * 7) * 2, WARM, 0.25)
        if flick:
            a = np.array(img)
            a[:, :, :3] = (a[:, :, :3] * 0.08).astype(np.uint8)
            img = Image.fromarray(a)
            if face_on:
                dd = DR(img)
                dd.ellipse([26, 74, 40, 94], fill=rgba(PALE, 90))
        d = DR(img)
        d.rectangle([0, 282, W, H], fill=rgba((10, 10, 16)))
        caption(img, "SCP-087-1 : UN VISAGE ?", 3.2, t, y=22, accent=ICE)
        caption(img, "ON REMONTE. TOUT DE SUITE.", 4.4, t, y=290, accent=P['red'])
        img = iris(img, t, 0.25, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False, cx=110, cy=220)
        return img


# ============================================================ S7 PADDED DOOR, KNOCKS, TO BE CONTINUED
class E7:
    dur = 8.0

    def __init__(self):
        bg = new(W, H, rgba((40, 46, 70)))
        d = DR(bg)
        d.rectangle([0, 0, W, 40], fill=rgba((30, 34, 54)))
        d.rectangle([0, 190, W, 250], fill=rgba((34, 44, 60)))
        d.line([0, 190, W, 190], fill=rgba((26, 32, 46)))
        for x in range(0, W, 12):
            for y in range(250, H, 10):
                c = (70, 70, 84) if ((x // 12) + (y // 10)) % 2 else (46, 40, 52)
                d.rectangle([x, y, x + 11, y + 9], fill=rgba(c))
        d.line([0, 250, W, 250], fill=rgba((20, 20, 30)))
        # moonlit window on the left
        d.rectangle([8, 70, 52, 140], fill=rgba((180, 190, 210)))
        d.rectangle([10, 72, 50, 138], fill=rgba((26, 34, 70)))
        d.line([30, 72, 30, 138], fill=rgba((180, 190, 210)))
        # the closet door
        d.rectangle([98, 138, 140, 250], fill=rgba((70, 56, 46)))
        d.rectangle([100, 140, 138, 250], fill=rgba((120, 90, 62)))
        d.rectangle([104, 146, 134, 190], fill=rgba((108, 80, 56)))
        d.rectangle([104, 200, 134, 244], fill=rgba((108, 80, 56)))
        d.rectangle([132, 196, 135, 200], fill=rgba((200, 200, 210)))
        # green exit sign
        d.rectangle([140, 50, 172, 60], fill=rgba((30, 150, 80)))
        self.bg = outline(bg)
        self.bg.alpha_composite(text_img("SORTIE", (220, 255, 230)), (139, 49))
        r = rng(7)
        self.snow = [(r.uniform(0, 40), r.uniform(0, 66), r.uniform(5, 10)) for _ in range(16)]

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        for (sx, sy, sp) in self.snow:
            d.point((10 + sx, 72 + (sy + t * sp) % 66), fill=rgba((220, 230, 255)))
        d.polygon([(10, 138), (50, 138), (90, 250), (40, 250)], fill=rgba((170, 190, 255), 22))
        if int(t * 1.5) % 2:
            glow(img, 156, 55, 12, (60, 255, 120), 0.2)
        # knocking every 1 to 2 seconds until the padding is in place
        pad = ease((t - 2.8) / 0.8)
        knock_t = [0.4, 1.6, 2.7]
        shake = 0
        for kt in knock_t:
            if kt < t < kt + 0.5 and pad < 0.5:
                u = (t - kt) / 0.5
                shake = 1 if u < 0.2 else 0
                ti = text_img("TOC", (255, 230, 200), shadow=(22, 18, 36))
                al = np.array(ti)
                al[:, :, 3] = (al[:, :, 3] * (1 - u)).astype(np.uint8)
                paste(img, Image.fromarray(al), 106 + (int(kt * 10) % 3) * 6, 160 - u * 14)
        if shake:
            d.line([100, 140, 100, 250], fill=rgba((30, 24, 20)))
        # thick foam padding rolls down over the door (6 cm)
        if pad > 0:
            hgt = int(110 * pad)
            d.rectangle([100, 140, 138, 140 + hgt], fill=rgba((200, 190, 160)))
            for qy in range(144, 140 + hgt, 10):
                for qx in range(104, 136, 10):
                    d.rectangle([qx, qy, qx + 7, qy + 7], fill=rgba((220, 210, 180)))
                    d.point((qx + 8, qy + 8), fill=rgba((150, 140, 120)))
            d.rectangle([100, 140 + hgt - 2, 138, 140 + hgt], fill=rgba((160, 150, 124)))
        if t > 3.8:  # caution tape
            k = ease((t - 3.8) / 0.4)
            d.line([96, 160, 96 + 46 * k, 160 + 60 * k], fill=rgba((240, 200, 40)), width=3)
            d.line([142, 160, 142 - 46 * k, 160 + 60 * k], fill=rgba((240, 200, 40)), width=3)
        # doctor: thumbs up, then walks away into the night
        if t < 4.8:
            spr, _ = doctor(front='thumb' if t > 3.6 else 'down', mouth='smile' if t > 3.6 else 'neutral',
                            blink=(1.0 < t < 1.1 or 4.0 < t < 4.1), prop=None if t > 3.6 else 'bag')
            x = 56
        else:
            x = lerp(56, -40, ease((t - 4.8) / 1.6))
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag', mouth='smile')
            spr = spr.transpose(FLIP)
        paste(img, spr, x, 250 - 63)
        caption(img, "TOC... TOC... TOC...", 0.3, t, y=22, accent=P['red'])
        if t > 3.0:
            caption(img, "6 CM DE MOUSSE. SILENCE.", 3.0, t, y=22, accent=ICE)
        if t > 5.0:
            ts = text_img("À SUIVRE...", (255, 255, 255), shadow=(22, 18, 36), scale=2)
            if int((t - 5.0) * 3) % 2 == 0 or t > 5.8:
                paste(img, ts, (W - ts.width) // 2, 86)
        c1 = text_img("SCP-087 : ZAEYDE", (200, 204, 220))
        c2 = text_img("SCP WIKI - CC BY-SA 3.0", (200, 204, 220))
        d.rectangle([0, 282, W, H], fill=rgba((20, 18, 30)))
        paste(img, c1, (W - c1.width) // 2, 288)
        paste(img, c2, (W - c2.width) // 2, 300)
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.7:
            img = iris(img, t - (self.dur - 0.7), 0.7, opening=False, cx=120, cy=200)
        return img


SCENES = [E1, E2, E3, E4, E5, E6, E7]


META = {
    "title": "Dr Pixel - Épisode 9 : L'escalier sans fond (SCP-087)",
    "file": "DrPixel-EP009-SCP-087.mp4",
    "voice": "Charon",
    "tiktok_title": "Dr Pixel face à SCP-087",
    "caption": ("Derrière un simple placard à balais, un escalier qui descend... sans jamais finir 🔦 "
                "Toi, tu descendrais combien de marches ? "
                "#scp #scpfoundation #scp087 #pixelart #animation "
                "· SCP-087 par Zaeyde, scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "Ce soir, il neige sur un campus universitaire dont la Fondation garde le nom secret. Le docteur Pixel y a un drôle de rendez-vous."},
    {"text": "Au bout d'un couloir, une porte de placard à balais. En vrai, c'est une porte blindée, avec une serrure électrique qu'on tourne à l'envers."},
    {"text": "Derrière, voici SCP-087, un escalier de classe Euclide, sans lampe ni fenêtre. Treize marches, un palier en demi-cercle, puis treize marches encore.",
     "say": "Derrière, voici S.C.P. zéro huit sept, un escalier de classe Euclide, sans lampe ni fenêtre. Treize marches, un palier en demi-cercle, puis treize marches encore."},
    {"text": "Le docteur sort une lampe plus puissante, mais au-delà de soixante-quinze watts, l'escalier avale la lumière en trop."},
    {"text": "Tout en bas, on entend un enfant qui pleure, à environ deux cents mètres. Mais on a beau descendre, la voix ne se rapproche jamais."},
    {"text": "Et chaque explorateur a croisé dans le noir un visage pâle, sans pupilles, sans narines et sans bouche. Le docteur préfère remonter."},
    {"text": "Depuis, plus personne n'a le droit d'y descendre, et la porte est rembourrée pour étouffer les coups frappés de l'intérieur. Abonne-toi pour la prochaine consultation du docteur Pixel."},
]
