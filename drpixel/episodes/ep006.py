"""Dr Pixel - Episode 6: 'Mille voix' (SCP-939).
SCP-939 by Adam Smascher and EchoFourDelta, SCP Wiki, CC BY-SA 3.0."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from lib import *
from chars import doctor, portrait, limb

KETER = (230, 60, 60)
SKIN939 = (150, 30, 40)       # translucent red skin (only ever seen as a silhouette)
TEETH = (200, 255, 220)       # luminescent teeth
MOSS = (60, 120, 80)
STEAM = (220, 236, 240)
AMN = (230, 150, 230)         # amnestic breath (pink mist)
ECG = (90, 255, 140)


# ============================================================ helpers
def beast(t, col=SKIN939, teeth=0.0, spots=0.0, step=0.0, alpha=255):
    """SCP-939 suggested only: a lean, eyeless, long-limbed silhouette facing LEFT.
    teeth: 0..1 glow of the teeth, spots: 0..1 glow of the dorsal eye-spots."""
    img = new(90, 60)
    d = ImageDraw.Draw(img)
    c = rgba(col, alpha)
    s = math.sin(step * 2 * math.pi)
    # legs (thin, three-fingered feet)
    for i, (hx, ph) in enumerate(((60, 0), (66, 0.5), (30, 0.25), (36, 0.75))):
        a = 90 + math.sin((step + ph) * 2 * math.pi) * 14
        (kx, ky), (fx, fy) = limb(d, hx, 30, a, 12, 10 if i < 2 else -10, 12, 3, col)
        for k in (-2, 0, 2):
            d.line([fx, fy, fx + k - 2, fy + 2], fill=c)
    # body
    d.ellipse([22, 18, 74, 36], fill=c)
    # neck + long eyeless head (low, forward)
    d.polygon([(28, 22), (14, 26 + s), (10, 32 + s), (26, 32)], fill=c)
    d.polygon([(2, 27 + s), (16, 24 + s), (18, 33 + s), (4, 33 + s)], fill=c)
    # tail
    d.line([72, 26, 84, 22 + s * 2, 88, 26], fill=c, width=3)
    # dorsal spines
    for x in range(30, 72, 6):
        d.polygon([(x, 20), (x + 3, 13 - (x % 12 == 0) * 2), (x + 5, 20)], fill=c)
    out = outline(img, rgba((30, 6, 10), alpha))
    od = ImageDraw.Draw(out)
    if teeth > 0:
        tc = rgba(mix((40, 40, 40), TEETH, teeth), alpha)
        for x in range(3, 17, 3):
            od.point((x, 30 + s), fill=tc)
            od.point((x + 1, 32 + s), fill=tc)
    if spots > 0:
        sc = rgba(mix((60, 20, 20), (255, 230, 120), spots), alpha)
        for x in range(32, 72, 6):
            od.point((x + 2, 21), fill=sc)
    return out


def ecg(d, x0, y0, w, t, speed, col, dead=False):
    """Scrolling heartbeat trace."""
    prev = None
    for i in range(w):
        u = ((i + t * speed) % 30)
        v = 0
        if not dead:
            if 12 <= u < 13: v = -2
            elif 13 <= u < 14: v = 6
            elif 14 <= u < 15: v = -8
            elif 15 <= u < 16: v = 3
        p = (x0 + i, y0 + v)
        if prev:
            d.line([prev, p], fill=rgba(col))
        prev = p


# ============================================================ S1 RAINY NIGHT, BIO-CONTAINMENT GREENHOUSES
class E1:
    dur = 6.0

    def __init__(self):
        r = rng(61)
        sky = dither_grad(W, H, [(0, (10, 16, 26)), (0.45, (20, 40, 50)), (0.75, (34, 64, 64)), (1, (24, 40, 40))], 12)
        d = DR(sky)
        # far jungle canopy (round crowns)
        for layer, (base, col) in enumerate(((176, (22, 46, 44)), (196, (16, 34, 32)))):
            x = -10
            while x < W + 20:
                rr = r.randint(10, 18)
                d.ellipse([x - rr, base - rr - r.randint(0, 14), x + rr, base + 30], fill=rgba(col))
                x += r.randint(10, 18)
        self.sky = sky
        b = new(W, H)
        bd = ImageDraw.Draw(b)
        # muddy ground + puddles
        bd.rectangle([0, 244, W, H], fill=rgba((30, 36, 34)))
        bd.rectangle([0, 244, W, 247], fill=rgba((50, 60, 54)))
        for (px, py, pw) in ((10, 270, 30), (120, 286, 40), (70, 300, 26)):
            bd.ellipse([px, py, px + pw, py + 6], fill=rgba((40, 60, 70)))
        # low concrete block
        bd.rectangle([20, 196, 166, 244], fill=rgba((96, 104, 104)))
        bd.rectangle([20, 196, 166, 200], fill=rgba((120, 128, 128)))
        for y in range(206, 244, 10):
            bd.line([22, y, 164, y], fill=rgba((86, 94, 94)))
        # two greenhouse domes on top (lit from inside)
        for (gx, gw) in ((28, 60), (96, 62)):
            bd.pieslice([gx, 150, gx + gw, 244], 180, 360, fill=rgba((70, 120, 100)))
            for k in range(1, 5):
                xx = gx + gw * k / 5
                bd.line([xx, 198, gx + gw / 2 + (xx - gx - gw / 2) * 0.5, 156], fill=rgba((40, 70, 60)))
            bd.arc([gx + 8, 168, gx + gw - 8, 230], 180, 360, fill=rgba((40, 70, 60)))
        # airlock door
        bd.rectangle([78, 206, 108, 244], fill=rgba((60, 66, 70)))
        # sign
        bd.rectangle([40, 226, 72, 236], fill=rgba((22, 26, 28)))
        b.alpha_composite(text_img("BIO-6", (120, 255, 170)), (42, 226))
        # big leaves in front
        for (lx, ly, fl) in ((-6, 250, 1), (150, 240, -1)):
            for k in range(4):
                a = math.radians(-60 + k * 30)
                ex, ey = lx + 20 + fl * math.cos(a) * 30, ly + math.sin(a) * 26
                bd.polygon([(lx + 20, ly + 30), (ex - 5, ey), (ex + 5, ey + 4)], fill=rgba((26, 70, 46)))
        self.block = outline(b)

    def door(self, img, k):
        d = DR(img)
        x0, x1, y0, y1 = 80, 106, 208, 244
        if k > 0:
            d.rectangle([x0, y0, x1, y1], fill=rgba((200, 255, 220)))
            glow(img, 93, 228, 26 * k, (150, 255, 190), 0.3)
        top = lerp(y0, y1, k)
        d.rectangle([x0, top, x1, y1], fill=rgba((140, 150, 150)))
        for yy in range(int(top) + 3, y1, 6):
            d.line([x0, yy, x1, yy], fill=rgba((110, 118, 118)))

    def frame(self, t):
        img = self.sky.copy()
        d = DR(img)
        # lightning flicker
        if 1.8 < t < 1.9 or 4.4 < t < 4.46:
            img = letterbox_flash(img, 0.35, (200, 230, 255))
        img.alpha_composite(self.block)
        d = DR(img)
        # greenhouse inner glow pulse
        g = 0.18 + 0.06 * math.sin(t * 2)
        glow(img, 58, 186, 22, (150, 255, 190), g)
        glow(img, 127, 186, 22, (150, 255, 190), g)
        # red beacon on the block
        if int(t * 2) % 2:
            glow(img, 160, 194, 6, (255, 60, 60), 0.6)
            d.point((160, 194), fill=rgba((255, 120, 120)))
        k = ease((t - 3.4) / 0.9)
        self.door(img, k)
        # doctor walks with bag through rain
        if t < 2.8:
            x = lerp(-34, 76, ease_out(t / 2.8))
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag', blink=(1.0 < t < 1.08))
        else:
            x = 76
            spr, _ = doctor(front='down', prop='bag', mouth='neutral', blink=(3.0 < t < 3.08))
            fade = clamp((t - 4.0) / 0.7)
            if fade > 0:
                a = np.array(spr).astype(np.float32)
                a[:, :, :3] = a[:, :, :3] * (1 - fade) + np.array([200, 255, 220]) * fade
                a[:, :, 3] *= (1 - fade * fade)
                spr = Image.fromarray(a.astype(np.uint8))
        if t < 4.7:
            paste(img, spr, x, 244 - 64)
        # rain + ripples
        d = DR(img)
        r = rng(3)
        for i in range(70):
            x0, y0, sp = r.uniform(-20, W + 20), r.uniform(0, H), r.uniform(0.8, 1.2)
            y = (y0 + t * 320 * sp) % (H + 20) - 10
            xx = x0 + (y - y0) * 0.15
            d.line([xx, y, xx + 1, y + 6], fill=rgba((150, 200, 210), 120))
        for i in range(6):
            u = (t * 1.5 + i / 6) % 1
            px, py = r.uniform(10, 170), r.uniform(268, 306)
            d.ellipse([px - u * 6, py - u * 2, px + u * 6, py + u * 2], outline=rgba((150, 200, 210), int(200 * (1 - u))))
        # title
        if t < 2.8:
            ti = text_img("DR PIXEL", (255, 255, 255), shadow=(22, 18, 36), scale=3)
            yk = ease_out(t / 0.6)
            ty = int(lerp(-40, 52, yk) - ease((t - 2.2) / 0.6) * 120)
            paste(img, ti, (W - ti.width) // 2, ty)
            if t > 0.6:
                st = text_img("ÉPISODE 6", KETER, shadow=(22, 18, 36))
                paste(img, st, (W - st.width) // 2, ty + 44)
        caption(img, "ZONE BIOLOGIQUE - NUIT", 3.1, t, y=24, accent=(120, 255, 170))
        img = iris(img, t, 0.6, opening=True)
        if t > self.dur - 0.5:
            img = iris(img, t - (self.dur - 0.5), 0.5, opening=False, cx=93, cy=226)
        return img


# ============================================================ S2 STEAMY DECON CORRIDOR (travelling) + pulse monitors
class E2:
    dur = 6.4
    WORLD = 400

    def __init__(self):
        b = new(self.WORLD, H, rgba((40, 70, 72)))
        d = DR(b)
        # wet green tiles
        for x in range(0, self.WORLD, 10):
            d.line([x, 70, x, 236], fill=rgba((34, 60, 62)))
        for y in range(70, 236, 10):
            d.line([0, y, self.WORLD, y], fill=rgba((34, 60, 62)))
        d.rectangle([0, 0, self.WORLD, 70], fill=rgba((26, 36, 40)))
        d.rectangle([0, 64, self.WORLD, 70], fill=rgba((70, 80, 86)))
        # grated floor
        d.rectangle([0, 236, self.WORLD, H], fill=rgba((30, 34, 38)))
        for x in range(0, self.WORLD, 6):
            d.line([x, 238, x, H], fill=rgba((44, 50, 56)))
        d.line([0, 236, self.WORLD, 236], fill=rgba((90, 100, 106)))
        # moss streaks + drips
        r = rng(4)
        for i in range(30):
            x = r.uniform(0, self.WORLD)
            d.line([x, 70, x, 70 + r.uniform(6, 30)], fill=rgba(MOSS))
        # thermometer/hygrometer panels
        for px in (90, 250):
            d.rectangle([px, 96, px + 60, 128], fill=rgba((20, 24, 26)))
            d.rectangle([px, 96, px + 60, 100], fill=rgba(KETER))
            b.alpha_composite(text_img("16 DEGRÉS", (120, 255, 170)), (px + 3, 104))
            b.alpha_composite(text_img("HUMIDE", (120, 255, 170)), (px + 3, 115))
        # steam vents
        for vx in range(40, self.WORLD, 80):
            d.rectangle([vx - 6, 230, vx + 6, 236], fill=rgba((70, 80, 86)))
        # end station: monitor rack
        d.rectangle([330, 120, 380, 236], fill=rgba((60, 66, 72)))
        d.rectangle([334, 126, 376, 160], fill=rgba((8, 20, 14)))
        self.bg = outline(b)
        self.puffs = [(rng(i).uniform(0, self.WORLD), rng(i + 50).random()) for i in range(24)]

    def frame(self, t):
        k = ease(clamp(t / 4.0))
        dx = lerp(0, 300, k)
        cam = clamp(dx - 60, 0, self.WORLD - W)
        img = self.bg.crop((int(cam), 0, int(cam) + W, H))
        d = DR(img)
        # ceiling lamps buzzing
        for lx in range(30, self.WORLD, 70):
            x = lx - cam
            on = not (lx == 170 and int(t * 7) % 5 == 0)
            d.rectangle([x - 10, 70, x + 10, 74], fill=rgba((230, 255, 240) if on else (60, 70, 70)))
            if on:
                d.polygon([(x - 10, 74), (x + 10, 74), (x + 22, 236), (x - 22, 236)], fill=rgba((220, 255, 240), 24))
        # rack screen with two heartbeats
        sx = 334 - cam
        ecg(d, sx + 2, 136, 38, t, 20, ECG)
        ecg(d, sx + 2, 150, 38, t + 0.4, 20, (120, 220, 255))
        walking = t < 4.0
        spr, _ = doctor(phase=(t * 2.1) % 1 if walking else None, prop='bag' if walking else 'clip',
                        front='down' if walking else 'clip', blink=(5.0 < t < 5.08))
        paste(img, spr, dx - cam, 236 - 64)
        # steam rising from vents, drifting
        for (px, ph) in self.puffs:
            u = (t * 0.35 + ph) % 1
            x = px - cam + math.sin(u * 6 + ph * 9) * 6
            y = 232 - u * 170
            rr = 4 + u * 12
            d.ellipse([x - rr, y - rr * 0.6, x + rr, y + rr * 0.6], fill=rgba(STEAM, int(70 * (1 - u))))
        # drips
        r = rng(11)
        for i in range(10):
            x = r.uniform(0, W)
            y = 74 + ((t * 90 + r.uniform(0, 160)) % 160)
            d.line([x, y, x, y + 2], fill=rgba((160, 220, 220), 180))
        # HUD: two pulse monitors (top), appear when he reaches the rack
        hk = ease_out((t - 4.0) / 0.4)
        if hk > 0:
            hy = int(lerp(-40, 44, hk))
            for i, (lab, col) in enumerate((("MONITEUR 1", ECG), ("MONITEUR 2", (120, 220, 255)))):
                bx = 10 + i * 84
                d.rectangle([bx, hy, bx + 76, hy + 30], fill=rgba((10, 14, 18)))
                d.rectangle([bx, hy, bx + 76, hy + 30], outline=rgba(col))
                img.alpha_composite(text_img(lab, col), (bx + 4, hy + 1))
                ecg(d, bx + 4, hy + 22, 68, t + i * 0.3, 26, col)
        caption(img, "AIR SATURÉ - 16 DEGRÉS", 0.5, t, y=24, accent=(120, 255, 170))
        caption(img, "2 MONITEURS CARDIAQUES", 4.2, t, y=286, accent=KETER)
        img = iris(img, t, 0.4, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False, cx=dx - cam + 18, cy=210)
        return img


# ============================================================ S3 INFRARED SURVEILLANCE ROOM (wide then close x2 on the feed)
def heat(v):
    """0..1 -> infrared palette."""
    stops = [(0, (8, 6, 40)), (0.35, (60, 20, 110)), (0.6, (200, 40, 60)), (0.8, (255, 150, 30)), (1, (255, 250, 200))]
    for i in range(len(stops) - 1):
        if stops[i][0] <= v <= stops[i + 1][0]:
            u = (v - stops[i][0]) / (stops[i + 1][0] - stops[i][0])
            return mix(stops[i][1], stops[i + 1][1], u)
    return stops[-1][1]


class E3:
    dur = 7.0

    def __init__(self):
        b = new(W, H, rgba((16, 18, 26)))
        d = DR(b)
        # big wall screen frame
        d.rectangle([10, 40, 170, 160], fill=rgba((50, 54, 66)))
        # control desk
        d.rectangle([0, 214, W, 236], fill=rgba((44, 48, 60)))
        d.rectangle([0, 210, W, 214], fill=rgba((70, 76, 92)))
        d.rectangle([0, 236, W, H], fill=rgba((26, 28, 36)))
        for i in range(10):
            d.rectangle([110 + (i % 5) * 11, 216 + (i // 5) * 8, 117 + (i % 5) * 11, 221 + (i // 5) * 8],
                        fill=rgba((90, 96, 110)))
        self.bg = outline(b)

    def feed(self, t):
        """IR camera image of cell 1163-A, 154x114."""
        fw, fh = 154, 114
        img = new(fw, fh, rgba(heat(0.12)))
        d = DR(img)
        # cool walls / floor bands
        d.rectangle([0, 84, fw, fh], fill=rgba(heat(0.2)))
        d.line([0, 84, fw, 84], fill=rgba(heat(0.3)))
        d.rectangle([8, 10, 30, 84], fill=rgba(heat(0.16)))
        # two warm silhouettes pacing (heat signature only)
        for i, (x0, sp) in enumerate(((20, 0.9), (90, -0.7))):
            x = x0 + math.sin(t * sp + i) * 22
            stp = (t * 0.8 + i * 0.5) % 1
            bimg = beast(t, col=heat(0.72 if i == 0 else 0.62), teeth=0, step=stp)
            if math.cos(t * sp + i) * sp < 0:
                bimg = bimg.transpose(FLIP)
            sc = 0.7 if i else 0.85
            bimg = bimg.resize((int(90 * sc), int(60 * sc)), Image.NEAREST)
            paste(img, bimg, x, 84 - bimg.height + 4)
            glow(img, x + bimg.width / 2, 84 - bimg.height * 0.5, 18, heat(0.55), 0.15)
        # scanlines + noise
        a = np.array(img)
        a[::2, :, :3] = (a[::2, :, :3] * 0.8).astype(np.uint8)
        r = rng(int(t * 15))
        for i in range(30):
            a[r.randrange(fh), r.randrange(fw), :3] = 255
        img = Image.fromarray(a)
        img.alpha_composite(text_img("CAM 1163-A", (255, 255, 255)), (3, 2))
        if int(t * 2) % 2:
            ImageDraw.Draw(img).ellipse([142, 4, 147, 9], fill=rgba(KETER))
        return img

    def frame(self, t):
        img = self.bg.copy()
        paste(img, self.feed(t), 13, 43)
        d = DR(img)
        glow(img, 90, 100, 70, (200, 60, 120), 0.08)
        # small side monitors with temperature
        if int(t * 3) % 2:
            d.point((20, 205), fill=rgba(ECG))
        # doctor looks at the screen, back turned a little (facing right at screen)
        spr, _ = doctor(front='point' if 1.4 < t < 3.0 else ('clip' if t > 3.0 else 'down'),
                        prop='clip' if t > 3.0 else None, mouth='open' if 1.4 < t < 2.0 else 'neutral',
                        blink=(4.0 < t < 4.08))
        paste(img, spr, 30, 236 - 64)
        if t > 3.6:  # close x2 on the IR feed
            view = img.crop((13, 12, 103, 172)).resize((W, H), Image.NEAREST)
            view = letterbox_flash(view, 0.6 * (1 - clamp((t - 3.6) / 0.15)))
            img = view
            caption(img, "CELLULE 1163-A", 3.8, t, y=286, accent=(255, 150, 30))
        else:
            caption(img, "SCP-939 - CLASSE KETER", 0.5, t, y=270, accent=KETER)
        img = iris(img, t, 0.4, opening=True)
        if t > self.dur - 0.08:
            img = letterbox_flash(img, 0.7)
        return img


# ============================================================ S4 PORTRAIT in front of the voice analyser
class E4:
    dur = 6.6

    def __init__(self):
        b = new(W, H, rgba((20, 16, 30)))
        d = DR(b)
        # acoustic foam wall (pyramids)
        for x in range(0, W, 12):
            for y in range(0, 130, 12):
                d.polygon([(x, y), (x + 12, y), (x + 6, y + 12)], fill=rgba((40, 32, 54)))
                d.polygon([(x, y + 12), (x + 12, y + 12), (x + 6, y)], fill=rgba((30, 24, 42)))
        # spectrogram screen
        d.rectangle([20, 20, 160, 100], fill=rgba((60, 64, 78)))
        d.rectangle([24, 24, 156, 96], fill=rgba((6, 10, 16)))
        d.rectangle([0, 238, W, H], fill=rgba((22, 18, 36)))
        self.bg = b

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        # two waveforms that become identical: "victim" vs "SCP-939"
        k = clamp((t - 1.5) / 2.0)
        for row, (lab, col) in enumerate((("VOIX A", (120, 220, 255)), ("VOIX B", KETER))):
            y0 = 44 + row * 30
            img.alpha_composite(text_img(lab, col), (28, y0 - 16))
            prev = None
            for x in range(64, 152):
                base = math.sin(x * 0.5 + t * 6) * math.sin(x * 0.11 + t) * 9
                if row == 1:
                    noise = math.sin(x * 1.7 + t * 11) * 7
                    v = base * k + noise * (1 - k)
                else:
                    v = base
                p = (x, y0 + v * 0.8)
                if prev:
                    d.line([prev, p], fill=rgba(col))
                prev = p
        if k >= 1 and int(t * 3) % 2:
            img.alpha_composite(text_img("IDENTIQUES", (255, 230, 120)), (60, 84))
        # portrait slides in
        kk = ease_out(t / 0.35)
        brow, bubble, mouth = 'neutral', None, 'neutral'
        if 1.4 < t < 3.6:
            brow, bubble = 'raise', '?'
        elif t >= 3.6:
            brow, bubble, mouth = 'frown', '!', 'open'
        glint = clamp((t - 0.4) / 0.45) if 0.4 < t < 0.85 else -1
        pt = portrait(brow=brow, blink=(0.25 < t < 0.33 or 2.6 < t < 2.68), mouth=mouth, glint=glint, bubble=bubble)
        paste(img, pt, lerp(-130, 14, kk), 126)
        d = DR(img)
        d.rectangle([0, 238, W, H], fill=rgba((22, 18, 36)))
        d.rectangle([0, 238, W, 240], fill=rgba(KETER))
        img.alpha_composite(text_img("DOSSIER SCP-939", (255, 200, 90)), (8, 246))
        caption(img, "SANS YEUX, DENTS LUMINEUSES", 0.5, t, y=264, accent=TEETH, box=(40, 34, 64))
        caption(img, "ILS IMITENT LES VOIX !", 3.6, t, y=290, accent=KETER, box=(40, 34, 64))
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.4:
            img = iris(img, t - (self.dur - 0.4), 0.4, opening=False)
        return img


# ============================================================ S5 BLACKOUT: a voice in the dark (close x2)
class E5:
    dur = 7.0

    def __init__(self):
        b = new(W, H, rgba((20, 24, 30)))
        d = DR(b)
        # corridor by the cell: thick glass wall to the right
        d.rectangle([0, 236, W, H], fill=rgba((30, 34, 40)))
        d.rectangle([108, 60, 176, 236], fill=rgba((10, 12, 16)))
        d.rectangle([104, 56, 180, 60], fill=rgba((70, 76, 90)))
        d.rectangle([104, 56, 108, 236], fill=rgba((70, 76, 90)))
        for y in range(70, 236, 24):
            d.line([108, y, 176, y], fill=rgba((20, 24, 30)))
        b.alpha_composite(text_img("1163-A", (200, 60, 60)), (118, 64))
        self.bg = outline(b)

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        dark = clamp((t - 1.0) / 0.1)
        flick = 1.0 if t < 0.7 else (0.0 if int(t * 12) % 3 == 0 and t < 1.0 else 1.0)
        # lit corridor before the blackout
        if t < 1.0 and flick:
            d.polygon([(30, 40), (70, 40), (96, 236), (4, 236)], fill=rgba((255, 250, 220), 40))
        # doctor
        frozen = t > 2.0
        spr, _ = doctor(front='down', mouth='neutral' if frozen else 'smile',
                        blink=(0.5 < t < 0.58), bob=0)
        paste(img, spr, 40, 236 - 64)
        if t >= 1.0:
            # blackout: darken everything, keep a red emergency light on the doctor
            a = np.array(img).astype(np.float32)
            a[:, :, :3] *= (1 - 0.7 * dark)
            img = Image.fromarray(a.astype(np.uint8))
            pulse = 0.5 + 0.5 * math.sin(t * 4)
            glow(img, 58, 40, 30 + 6 * pulse, (255, 40, 40), 0.25)
            d = DR(img)
            d.rectangle([54, 34, 62, 40], fill=rgba((255, 60, 60)))
            # the shape behind the glass: just teeth and eye-spots glowing
            tk = clamp((t - 2.4) / 0.8) * (0.6 + 0.4 * math.sin(t * 3))
            if tk > 0:
                bimg = beast(t, col=(14, 10, 14), teeth=tk, spots=tk * 0.7, step=0)
                paste(img, bimg, 104, 236 - bimg.height + 4)
            if frozen:  # sweat drop
                sy = 176 + ((t * 20) % 10)
                d.ellipse([47, sy, 49, sy + 3], fill=rgba((140, 200, 255)))
        view = img.crop((30, 76, 120, 236)).resize((W, H), Image.NEAREST) if t > 4.6 else img
        # voice bubbles from the darkness (drawn on the final view so they are never cut)
        for i, (txt, t0) in enumerate((("IL Y A QUELQU'UN ?", 1.6), ("AIDE-MOI...", 3.4))):
            if t > t0 + 0.15:
                ti = text_img(txt, (230, 230, 240), shadow=(22, 18, 36))
                paste(view, ti, W - ti.width - 6 - (i * 10), 110 + i * 26 + math.sin(t * 2 + i) * 2)
        if t > 4.6:
            caption(view, "NE RÉPONDS PAS.", 4.7, t, y=280, accent=KETER)
        else:
            caption(view, "UNE VOIX DANS LE NOIR...", 1.5, t, y=24, accent=KETER)
        view = iris(view, t, 0.3, opening=True)
        if t > self.dur - 0.08:
            view = letterbox_flash(view, 0.9)
        return view


# ============================================================ S6 PINK MIST: forgetful exit, to be continued
class E6:
    dur = 8.0

    def __init__(self):
        b = new(W, H, rgba((48, 56, 66)))
        d = DR(b)
        # exit hall with big round hatch, lockers
        d.rectangle([0, 244, W, H], fill=rgba((34, 38, 46)))
        d.line([0, 244, W, 244], fill=rgba((90, 100, 116)))
        d.ellipse([110, 140, 170, 200], fill=rgba((90, 100, 112)))
        d.ellipse([116, 146, 164, 194], fill=rgba((70, 78, 90)))
        d.line([140, 146, 140, 194], fill=rgba((110, 120, 134)), width=2)
        d.line([116, 170, 164, 170], fill=rgba((110, 120, 134)), width=2)
        d.rectangle([118, 210, 162, 244], fill=rgba((80, 88, 100)))
        b.alpha_composite(text_img("SORTIE", (120, 255, 170)), (122, 222))
        for lx in range(6, 70, 16):
            d.rectangle([lx, 150, lx + 14, 244], fill=rgba((70, 110, 120)))
            d.line([lx + 2, 158, lx + 6, 158], fill=rgba((40, 60, 70)))
        self.bg = outline(b)
        self.mist = [(rng(i).uniform(0, W), rng(i + 9).uniform(140, 250), rng(i + 3).uniform(20, 46)) for i in range(16)]

    def frame(self, t):
        img = self.bg.copy()
        d = DR(img)
        # warning light
        glow(img, 140, 126, 8 + 3 * abs(math.sin(t * 3)), (255, 200, 80), 0.4)
        d.rectangle([137, 122, 143, 128], fill=rgba((255, 210, 90)))
        # doctor: confused (? above), then waves goodbye, walks off
        if t < 3.6:
            spr, _ = doctor(front='clip' if int(t * 2) % 2 else 'down', mouth='neutral', blink=(0.9 < t < 1.2 or 2.4 < t < 2.5))
            x = 70
            paste(img, spr, x, 244 - 64)
            if 0.6 < t < 3.4:
                q = text_img("?", (255, 230, 120), shadow=(22, 18, 36), scale=2)
                paste(img, q, x + 14, 160 + math.sin(t * 5) * 2)
        elif t < 4.8:
            spr, _ = doctor(front='wave', mouth='smile')
            x = 70
            paste(img, spr, x, 244 - 64)
        else:
            x = lerp(70, 210, ease((t - 4.8) / 1.8))
            spr, _ = doctor(phase=(t * 2.2) % 1, prop='bag', mouth='smile')
            paste(img, spr, x, 244 - 64)
        # pink amnestic mist dissipating
        fade = 1 - clamp(t / 6.0) * 0.8
        for (mx, my, mw) in self.mist:
            xx = (mx + t * 6) % (W + 60) - 30
            d.ellipse([xx, my, xx + mw, my + 10], fill=rgba(AMN, int(80 * fade)))
        caption(img, "SOUFFLE QUI FAIT OUBLIER", 0.4, t, y=22, accent=AMN)
        if t > 5.0:
            ts = text_img("À SUIVRE...", (255, 255, 255), shadow=(22, 18, 36), scale=2)
            if int((t - 5.0) * 3) % 2 == 0 or t > 5.8:
                paste(img, ts, (W - ts.width) // 2, 70)
        c1 = text_img("SCP-939 : ADAM SMASCHER", (200, 204, 220))
        c2 = text_img("ET ECHOFOURDELTA", (200, 204, 220))
        c3 = text_img("SCP WIKI - CC BY-SA 3.0", (200, 204, 220))
        for i, c in enumerate((c1, c2, c3)):
            paste(img, c, (W - c.width) // 2, 274 + i * 12)
        img = iris(img, t, 0.3, opening=True)
        if t > self.dur - 0.7:
            img = iris(img, t - (self.dur - 0.7), 0.7, opening=False, cx=140, cy=170)
        return img


SCENES = [E1, E2, E3, E4, E5, E6]


META = {
    "title": "Dr Pixel - Épisode 6 : Mille voix (SCP-939)",
    "file": "DrPixel-EP006-SCP-939.mp4",
    "voice": "Charon",
    "tiktok_title": "Dr Pixel face à SCP-939",
    "caption": ("Le docteur Pixel examine SCP-939, des prédateurs sans yeux qui imitent la voix humaine... "
                "et la lumière vient de s'éteindre 🔦 Tu répondrais si on t'appelait dans le noir ? "
                "#scp #scpfoundation #scp939 #pixelart #animation "
                "· SCP-939 par Adam Smascher et EchoFourDelta, scpwiki.com, CC BY-SA 3.0"),
}

# Une entrée par scène. Pas de « … », « — » ni « : » dans le texte lu.
NARRATION = [
    {"text": "Ce soir, sous une pluie tiède, le docteur Pixel arrive dans un centre biologique de la Fondation. Une consultation très spéciale l'attend."},
    {"text": "Ici, l'air est saturé d'humidité, seize degrés pile. On lui pose deux moniteurs cardiaques. Si les deux s'éteignent, l'alerte est donnée."},
    {"text": "Son patient, c'est SCP-939, classe Keter. Des prédateurs de plus de deux mètres, à la peau rouge translucide, qu'on surveille aux caméras infrarouges.",
     "say": "Son patient, c'est S.C.P. neuf trois neuf, classe Keter. Des prédateurs de plus de deux mètres, à la peau rouge translucide, qu'on surveille aux caméras infrarouges."},
    {"text": "Le dossier est troublant. Ils n'ont pas d'yeux, mais des dents lumineuses. Et pour attirer leurs proies, ils imitent la voix de leurs anciennes victimes."},
    {"text": "Soudain, la lumière se coupe. Dans le noir, une voix humaine appelle à l'aide. Le docteur retient son souffle et ne bouge plus."},
    {"text": "Leur souffle contient un produit qui efface la mémoire pendant un moment. Le docteur ressort un peu perdu. Abonne-toi pour la prochaine consultation du docteur Pixel."},
]
