"""Characters: Dr Pixel (full body + portrait), patient Leo, nurse."""
import math
from PIL import Image, ImageDraw
from lib import P, OUT, new, outline, rgba


def limb(d, x0, y0, a1, l1, a2, l2, w, col, col_d=None):
    """Two-segment limb; angles in degrees, 90 = straight down. Returns end point."""
    x1 = x0 + math.cos(math.radians(a1)) * l1
    y1 = y0 + math.sin(math.radians(a1)) * l1
    x2 = x1 + math.cos(math.radians(a1 + a2)) * l2
    y2 = y1 + math.sin(math.radians(a1 + a2)) * l2
    for (ax, ay, bx, by) in ((x0, y0, x1, y1), (x1, y1, x2, y2)):
        d.line([ax, ay, bx, by], fill=rgba(col), width=w)
        r = (w - 1) / 2
        d.ellipse([bx - r, by - r, bx + r, by + r], fill=rgba(col))
    if col_d:  # shade line along the underside
        d.line([x0 - 1, y0 + 1, x1 - 1, y1 + 1], fill=rgba(col_d), width=1)
    return (x1, y1), (x2, y2)


# ---------------------------------------------------------------- DOCTOR
ARM = {  # (shoulder angle, elbow bend) for the FRONT arm (facing right)
    'down': (95, -8), 'swing_f': (60, -30), 'swing_b': (120, 10),
    'steth': (40, -95), 'point': (-20, -5), 'cast': (35, -40), 'coffee': (70, -150),
    'wave': (-60, -40), 'thumb': (20, -110), 'clip': (75, -85), 'run_f': (30, -70), 'run_b': (140, -60),
    'stretch': (-95, 5),
}


def doctor(phase=None, run=False, front='down', back='down', blink=False, mouth='neutral',
           bob=0, prop=None, glint=0.0, stains=False):
    """Facing right. 36x66 canvas, feet bottom at y=63. Returns outlined RGBA."""
    img = new(36, 66)
    d = ImageDraw.Draw(img)
    cx = 17
    by = 2 + bob  # body vertical offset
    # --- walk/run parameters
    if phase is not None:
        s = math.sin(phase * 2 * math.pi)
        c = math.cos(phase * 2 * math.pi)
        amp = 32 if run else 20
        legA, legB = 90 - s * amp, 90 + s * amp
        kneeA = max(0, -c) * (55 if run else 30)
        kneeB = max(0, c) * (55 if run else 30)
        if run:
            front = 'run_f' if s > 0 else 'run_b'
            back = 'run_b' if s > 0 else 'run_f'
        else:
            if front == 'down':
                front = (95 - s * 28, -10 - max(0, -s) * 25)
            if back == 'down':
                back = (95 + s * 28, -10 - max(0, s) * 25)
        lift = abs(s) * (2 if run else 1)
        by -= int(round(lift))
    else:
        legA = legB = 90
        kneeA = kneeB = 0

    def armpose(a):
        return ARM[a] if isinstance(a, str) else a

    # --- back arm (behind body)
    ba = armpose(back)
    (_, _), (hx, hy) = limb(d, cx - 5, by + 24, ba[0], 9, ba[1], 8, 4, P['coat_d'])
    d.ellipse([hx - 1.5, hy - 1.5, hx + 1.5, hy + 1.5], fill=rgba(P['skin_d']))

    # --- legs
    for (hipx, la, kb, col) in ((cx - 2, legB, kneeB, P['scrub_d']), (cx + 2, legA, kneeA, P['scrub'])):
        (kx, ky), (fx, fy) = limb(d, hipx, by + 43, la, 8, -kb if la < 90 else kb * 0.3, 8, 4, col)
        d.rectangle([fx - 2, fy, fx + 3, fy + 2], fill=rgba(P['shoe']))
        d.line([fx - 1, fy, fx + 2, fy], fill=rgba(P['shoe_l']))

    # --- coat body
    sway = 0 if phase is None else int(round(math.sin(phase * 2 * math.pi) * 1.5))
    d.polygon([(cx - 7, by + 22), (cx + 7, by + 22), (cx + 9 + sway, by + 47), (cx - 9 + sway, by + 47)],
              fill=rgba(P['coat']))
    # side shading (back side)
    d.polygon([(cx - 7, by + 22), (cx - 4, by + 22), (cx - 5 + sway, by + 47), (cx - 9 + sway, by + 47)],
              fill=rgba(P['coat_d']))
    # open front: scrubs
    d.polygon([(cx + 1, by + 23), (cx + 5, by + 23), (cx + 5 + sway, by + 47), (cx + 3 + sway, by + 47),
               (cx + 2, by + 32)], fill=rgba(P['scrub']))
    d.line([(cx + 1, by + 23), (cx + 2, by + 32), (cx + 3 + sway, by + 47)], fill=rgba(P['coat_dd']))
    # lapel
    d.polygon([(cx + 5, by + 22), (cx + 7, by + 22), (cx + 6, by + 28)], fill=rgba(P['coat_d']))
    # coat bottom hem
    d.line([(cx - 9 + sway, by + 47), (cx + 9 + sway, by + 47)], fill=rgba(P['coat_dd']))
    # pocket + pen (back side)
    d.rectangle([cx - 5, by + 33, cx - 1, by + 36], outline=rgba(P['coat_dd']))
    # badge: red cross
    d.line([cx - 3, by + 25, cx - 3, by + 29], fill=rgba(P['red']))
    d.line([cx - 5, by + 27, cx - 1, by + 27], fill=rgba(P['red']))
    # stethoscope around neck
    d.line([(cx - 3, by + 22), (cx - 2, by + 27), (cx, by + 30)], fill=rgba(P['steth']))
    d.line([(cx + 4, by + 22), (cx + 3, by + 26), (cx + 1, by + 30)], fill=rgba(P['steth']))
    d.line([(cx + 1, by + 30), (cx + 1, by + 33)], fill=rgba(P['steth']))
    d.ellipse([cx - 1, by + 33, cx + 3, by + 36], fill=rgba(P['silver']))
    img.putpixel((cx, by + 34), rgba(P['silver_l']))

    if stains:
        for (sx, sy) in ((cx - 5, by + 38), (cx - 2, by + 42), (cx + 6, by + 35), (cx - 6, by + 30)):
            d.rectangle([sx, sy, sx + 2, sy + 1], fill=rgba((255, 150, 40)))
            img.putpixel((sx + 1, sy + 2), rgba((255, 150, 40)))
    # --- neck
    d.rectangle([cx - 1, by + 19, cx + 3, by + 22], fill=rgba(P['skin_d']))
    # --- head
    hx0, hy0 = cx - 7, by + 4
    d.rounded_rectangle([hx0, hy0, hx0 + 14, hy0 + 16], radius=5, fill=rgba(P['skin']))
    d.rectangle([hx0, hy0 + 9, hx0 + 3, hy0 + 14], fill=rgba(P['skin_d']))  # cheek shade back
    # nose (facing right)
    d.rectangle([hx0 + 14, hy0 + 8, hx0 + 15, hy0 + 10], fill=rgba(P['skin']))
    img.putpixel((hx0 + 15, hy0 + 10), rgba(P['skin_d']))
    # ear
    d.rectangle([hx0 + 2, hy0 + 8, hx0 + 4, hy0 + 11], fill=rgba(P['skin_d']))
    img.putpixel((hx0 + 3, hy0 + 9), rgba(P['skin']))
    # hair: top + back + sideburn, swept quiff to the front
    d.rounded_rectangle([hx0 - 1, hy0 - 2, hx0 + 13, hy0 + 4], radius=3, fill=rgba(P['hair']))
    d.polygon([(hx0 + 8, hy0 - 3), (hx0 + 15, hy0 - 1), (hx0 + 14, hy0 + 2), (hx0 + 9, hy0 + 1)],
              fill=rgba(P['hair_l']))
    d.rectangle([hx0 - 1, hy0, hx0 + 2, hy0 + 11], fill=rgba(P['hair']))
    d.line([hx0 - 1, hy0 + 2, hx0 - 1, hy0 + 11], fill=rgba(P['hair_d']))
    d.rectangle([hx0 + 5, hy0 + 4, hx0 + 6, hy0 + 8], fill=rgba(P['hair_d']))  # sideburn
    # head-mirror band + disc (iconic)
    d.line([hx0, hy0 + 4, hx0 + 14, hy0 + 4], fill=rgba(P['steth']))
    d.ellipse([hx0 + 8, hy0 - 1, hx0 + 14, hy0 + 5], fill=rgba(P['silver']))
    d.ellipse([hx0 + 10, hy0 + 1, hx0 + 12, hy0 + 3], fill=rgba(P['lens']))
    img.putpixel((hx0 + 10, hy0 + 1), rgba(P['silver_l']))
    # glasses: two light lenses, thin frame
    gy = hy0 + 7
    d.rectangle([hx0 + 6, gy, hx0 + 10, gy + 3], fill=rgba(P['frame']))
    d.rectangle([hx0 + 7, gy + 1, hx0 + 9, gy + 2], fill=rgba(P['lens']))
    d.rectangle([hx0 + 11, gy, hx0 + 15, gy + 3], fill=rgba(P['frame']))
    d.rectangle([hx0 + 12, gy + 1, hx0 + 14, gy + 2], fill=rgba(P['lens']))
    d.line([hx0 + 3, gy + 1, hx0 + 6, gy + 1], fill=rgba(P['frame']))
    if blink:
        d.line([hx0 + 7, gy + 2, hx0 + 9, gy + 2], fill=rgba(P['skin_d']))
        d.line([hx0 + 12, gy + 2, hx0 + 14, gy + 2], fill=rgba(P['skin_d']))
    else:
        img.putpixel((hx0 + 9, gy + 1), rgba(OUT[:3])); img.putpixel((hx0 + 9, gy + 2), rgba(OUT[:3]))
        img.putpixel((hx0 + 14, gy + 1), rgba(OUT[:3])); img.putpixel((hx0 + 14, gy + 2), rgba(OUT[:3]))
    if glint > 0:
        img.putpixel((hx0 + 7, gy + 1), rgba(P['silver_l']))
        img.putpixel((hx0 + 12, gy + 1), rgba(P['silver_l']))
    # eyebrows
    d.line([hx0 + 7, gy - 1, hx0 + 9, gy - 1], fill=rgba(P['hair_d']))
    d.line([hx0 + 12, gy - 1, hx0 + 14, gy - 1], fill=rgba(P['hair_d']))
    # mustache
    d.rectangle([hx0 + 10, hy0 + 11, hx0 + 14, hy0 + 12], fill=rgba(P['mous']))
    img.putpixel((hx0 + 10, hy0 + 13), rgba(P['mous']))
    img.putpixel((hx0 + 11, hy0 + 11), rgba((130, 104, 92)))
    # mouth
    my = hy0 + 14
    if mouth == 'smile':
        d.line([hx0 + 10, my, hx0 + 13, my], fill=rgba(P['red_d']))
        img.putpixel((hx0 + 14, my - 1), rgba(P['red_d']))
    elif mouth == 'open':
        d.rectangle([hx0 + 11, my - 1, hx0 + 13, my + 1], fill=rgba(P['red_d']))
    elif mouth == 'yawn':
        d.ellipse([hx0 + 10, my - 2, hx0 + 14, my + 2], fill=rgba(P['red_d']))
    else:
        d.line([hx0 + 11, my, hx0 + 13, my], fill=rgba(P['skin_d']))
    # coat collar
    d.polygon([(cx - 3, by + 20), (cx - 6, by + 22), (cx - 2, by + 25)], fill=rgba(P['coat']))
    d.polygon([(cx + 4, by + 20), (cx + 7, by + 22), (cx + 3, by + 25)], fill=rgba(P['coat']))

    # --- front arm
    fa = armpose(front)
    (ex, ey), (hx, hy) = limb(d, cx + 5, by + 24, fa[0], 9, fa[1], 8, 4, P['coat'], P['coat_d'])
    d.ellipse([hx - 1.5, hy - 1.5, hx + 1.5, hy + 1.5], fill=rgba(P['skin']))
    if prop == 'coffee':
        d.rectangle([hx - 1, hy - 5, hx + 3, hy], fill=rgba((250, 250, 250)))
        d.rectangle([hx - 1, hy - 3, hx + 3, hy - 2], fill=rgba(P['red']))
    elif prop == 'pen':
        d.line([hx, hy, hx + 4, hy - 2], fill=rgba(P['pen']))
    elif prop == 'clip':
        d.rectangle([hx - 3, hy - 7, hx + 3, hy + 1], fill=rgba((180, 130, 80)))
        d.rectangle([hx - 2, hy - 5, hx + 2, hy], fill=rgba((250, 250, 245)))
        d.line([hx - 1, hy - 7, hx + 1, hy - 7], fill=rgba(P['silver']))
    elif prop == 'bag':
        d.rectangle([hx - 4, hy + 1, hx + 5, hy + 8], fill=rgba((110, 60, 40)))
        d.rectangle([hx - 4, hy + 1, hx + 5, hy + 2], fill=rgba((140, 84, 56)))
        d.line([hx - 1, hy - 1, hx + 2, hy - 1], fill=rgba((70, 40, 30)))
        d.line([hx, hy + 4, hx + 1, hy + 4], fill=rgba(P['red']))
        d.line([hx + 0.5, hy + 3, hx + 0.5, hy + 5], fill=rgba(P['red']))
    elif prop == 'steth':
        d.ellipse([hx, hy - 2, hx + 3, hy + 1], fill=rgba(P['silver']))
    out = outline(img)
    return out, (hx, hy)


# ---------------------------------------------------------------- PORTRAIT
def portrait(brow='neutral', blink=False, mouth='neutral', glint=-1.0, bubble=None):
    """Big bust (100x110), 3/4 facing right. glint: 0..1 sweep position, -1 none."""
    S = 4  # design grid multiplier: drawn at 4x detail density of the sprite
    img = new(100, 112)
    d = ImageDraw.Draw(img)
    # shoulders / coat
    d.polygon([(10, 112), (18, 84), (40, 76), (66, 76), (86, 86), (94, 112)], fill=rgba(P['coat']))
    d.polygon([(10, 112), (18, 84), (30, 79), (26, 112)], fill=rgba(P['coat_d']))
    # scrubs V
    d.polygon([(46, 76), (64, 76), (58, 98)], fill=rgba(P['scrub']))
    d.polygon([(46, 76), (52, 76), (58, 98)], fill=rgba(P['scrub_d']))
    # lapels
    d.polygon([(40, 76), (48, 76), (56, 104), (48, 112), (42, 112)], fill=rgba(P['coat']))
    d.line([(48, 76), (56, 104)], fill=rgba(P['coat_dd']), width=1)
    d.polygon([(64, 76), (70, 77), (64, 100), (60, 104)], fill=rgba(P['coat_d']))
    # badge
    d.rectangle([24, 92, 34, 101], fill=rgba((255, 255, 255)), outline=rgba(P['coat_dd']))
    d.rectangle([28, 93, 30, 100], fill=rgba(P['red']))
    d.rectangle([25, 95, 33, 97], fill=rgba(P['red']))
    # neck
    d.rectangle([46, 64, 62, 80], fill=rgba(P['skin_d']))
    # stethoscope
    d.line([(40, 76), (36, 90), (42, 104)], fill=rgba(P['steth']), width=2)
    d.line([(68, 78), (72, 92), (66, 104)], fill=rgba(P['steth']), width=2)
    d.ellipse([60, 100, 70, 110], fill=rgba(P['silver']))
    d.ellipse([62, 102, 66, 105], fill=rgba(P['silver_l']))
    # head
    d.rounded_rectangle([28, 16, 76, 72], radius=18, fill=rgba(P['skin']))
    d.rounded_rectangle([28, 34, 42, 66], radius=8, fill=rgba(P['skin_d']))
    # jaw shade
    d.polygon([(40, 66), (70, 66), (62, 72), (46, 72)], fill=rgba(P['skin_d']))
    # nose
    d.polygon([(72, 40), (82, 52), (74, 54)], fill=rgba(P['skin']))
    d.line([(74, 54), (80, 53)], fill=rgba(P['skin_d']))
    # ear
    d.ellipse([30, 38, 40, 52], fill=rgba(P['skin_d']))
    d.ellipse([33, 41, 37, 49], fill=rgba(P['skin']))
    # hair
    d.rounded_rectangle([24, 6, 74, 26], radius=10, fill=rgba(P['hair']))
    d.polygon([(48, 2), (80, 10), (78, 22), (54, 18)], fill=rgba(P['hair_l']))
    d.polygon([(58, 6), (76, 12), (74, 16)], fill=rgba((180, 170, 162)))  # grey streak
    d.rectangle([24, 16, 34, 44], fill=rgba(P['hair']))
    d.line([(24, 18), (24, 44)], fill=rgba(P['hair_d']), width=2)
    d.rectangle([40, 24, 44, 40], fill=rgba(P['hair_d']))  # sideburn
    # head mirror band + disc
    d.line([(28, 24), (76, 22)], fill=rgba(P['steth']), width=2)
    d.ellipse([50, 4, 70, 24], fill=rgba(P['silver']))
    d.ellipse([54, 8, 66, 20], fill=rgba(P['lens']))
    d.ellipse([56, 9, 60, 13], fill=rgba(P['silver_l']))
    # eyebrows
    by = {'neutral': 0, 'raise': -4, 'frown': 2}[brow]
    if brow == 'frown':
        d.polygon([(48, 30), (58, 32 + 1), (58, 34), (48, 32)], fill=rgba(P['hair_d']))
        d.polygon([(62, 33), (72, 30), (72, 32), (62, 35)], fill=rgba(P['hair_d']))
    else:
        d.rectangle([48, 30 + by, 58, 32 + by], fill=rgba(P['hair_d']))
        d.rectangle([62, 29 + by, 72, 31 + by], fill=rgba(P['hair_d']))
    # glasses
    for gx in (46, 62):
        d.rounded_rectangle([gx, 35, gx + 13, 47], radius=4, fill=rgba(P['lens']), outline=rgba(P['frame']), width=2)
    d.line([(59, 39), (62, 39)], fill=rgba(P['frame']), width=2)
    d.line([(36, 39), (46, 39)], fill=rgba(P['frame']), width=2)
    # eyes
    if blink:
        d.line([(50, 42), (56, 42)], fill=rgba(OUT[:3]), width=2)
        d.line([(66, 42), (72, 42)], fill=rgba(OUT[:3]), width=2)
    else:
        d.rectangle([53, 39, 56, 44], fill=rgba(OUT[:3]))
        d.rectangle([69, 39, 72, 44], fill=rgba(OUT[:3]))
        d.rectangle([53, 39, 54, 40], fill=rgba((255, 255, 255)))
        d.rectangle([69, 39, 70, 40], fill=rgba((255, 255, 255)))
    if glint >= 0:
        for gx in (46, 62):
            x = gx + int(glint * 18) - 3
            d.line([(x, 47), (x + 6, 35)], fill=rgba((255, 255, 255)), width=2)
        # re-draw frames over glint
        for gx in (46, 62):
            d.rounded_rectangle([gx, 35, gx + 13, 47], radius=4, outline=rgba(P['frame']), width=2)
    # mustache
    d.polygon([(54, 56), (82, 55), (84, 60), (70, 61), (66, 59), (56, 62)], fill=rgba(P['mous']))
    d.line([(58, 57), (80, 56)], fill=rgba((122, 98, 88)))
    # mouth
    if mouth == 'smile':
        d.arc([62, 60, 80, 71], 20, 160, fill=rgba(P['red_d']), width=2)
    elif mouth == 'open':
        d.ellipse([64, 62, 74, 69], fill=rgba(P['red_d']))
    else:
        d.line([(64, 66), (74, 66)], fill=rgba(P['skin_d']), width=2)
    img = outline(img)
    if bubble:
        b = new(26, 26)
        bd = ImageDraw.Draw(b)
        bd.ellipse([1, 1, 22, 20], fill=rgba((255, 255, 255)))
        bd.polygon([(4, 16), (2, 24), (10, 18)], fill=rgba((255, 255, 255)))
        col = P['red'] if bubble == '!' else P['pen']
        if bubble == '!':
            bd.rectangle([10, 5, 13, 12], fill=rgba(col))
            bd.rectangle([10, 14, 13, 16], fill=rgba(col))
        else:
            bd.arc([7, 4, 16, 12], 180, 30, fill=rgba(col), width=3)
            bd.rectangle([10, 11, 12, 13], fill=rgba(col))
            bd.rectangle([10, 15, 12, 17], fill=rgba(col))
        b = outline(b)
        out = new(124, 112)
        out.alpha_composite(img, (0, 0))
        out.alpha_composite(b, (86, 0))
        return out
    return img


# ---------------------------------------------------------------- PATIENT (Leo)
def patient(pose='stand', phase=None, arm='hold', face='pain', blink=False, cast=0.0, bob=0):
    """Facing LEFT natively drawn facing right then mirrored by caller as needed.
    pose: stand | sit. cast: 0..1 portion of forearm covered by cast."""
    img = new(34, 60)
    d = ImageDraw.Draw(img)
    cx = 16
    by = 6 + bob
    if pose == 'stand':
        if phase is not None:
            s = math.sin(phase * 2 * math.pi)
            la, lb = 90 - s * 22, 90 + s * 22
        else:
            la = lb = 90
        for (hipx, ang, col) in ((cx - 2, lb, P['jean_d']), (cx + 2, la, P['jean'])):
            _, (fx, fy) = limb(d, hipx, by + 34, ang, 8, 0, 8, 5, col)
            d.rectangle([fx - 2, fy - 1, fx + 4, fy + 2], fill=rgba(P['snk']))
            d.line([fx - 2, fy + 2, fx + 4, fy + 2], fill=rgba((200, 60, 60)))
    else:  # sitting, legs forward/down
        for (hipx, col, dy) in ((cx - 1, P['jean_d'], 0), (cx + 2, P['jean'], 1)):
            d.line([hipx, by + 34, hipx + 8, by + 34 + dy], fill=rgba(col), width=5)
            d.line([hipx + 8, by + 34 + dy, hipx + 8, by + 46], fill=rgba(col), width=5)
            d.rectangle([hipx + 6, by + 46, hipx + 12, by + 49], fill=rgba(P['snk']))
    # back arm
    limb(d, cx - 4, by + 21, 100, 7, -10, 7, 4, P['hood_d'])
    # hoodie body
    d.rounded_rectangle([cx - 7, by + 18, cx + 7, by + 36], radius=3, fill=rgba(P['hood']))
    d.rectangle([cx - 7, by + 18, cx - 4, by + 36], fill=rgba(P['hood_d']))
    d.rectangle([cx - 2, by + 28, cx + 5, by + 32], fill=rgba(P['hood_d']))  # pocket
    d.line([cx + 1, by + 19, cx + 1, by + 25], fill=rgba((255, 230, 200)))  # string
    d.line([cx + 3, by + 19, cx + 3, by + 24], fill=rgba((255, 230, 200)))
    # head
    hx0, hy0 = cx - 6, by + 4
    d.rectangle([cx - 1, by + 15, cx + 3, by + 18], fill=rgba(P['skin_d']))
    d.rounded_rectangle([hx0, hy0, hx0 + 12, hy0 + 13], radius=4, fill=rgba(P['skin_l']))
    d.rectangle([hx0 + 12, hy0 + 6, hx0 + 13, hy0 + 8], fill=rgba(P['skin_l']))
    d.rectangle([hx0 + 2, hy0 + 6, hx0 + 3, hy0 + 8], fill=rgba(P['skin']))
    # hair + backwards cap
    d.rectangle([hx0 - 1, hy0 + 2, hx0 + 3, hy0 + 8], fill=rgba(P['hair2']))
    d.rounded_rectangle([hx0 - 1, hy0 - 3, hx0 + 12, hy0 + 3], radius=3, fill=rgba(P['cap']))
    d.rectangle([hx0 - 4, hy0 + 1, hx0, hy0 + 3], fill=rgba(P['cap_d']))  # visor backwards
    d.line([hx0 + 2, hy0 - 2, hx0 + 9, hy0 - 2], fill=rgba((110, 130, 220)))
    # eyes
    ey = hy0 + 6
    if blink or face == 'pain':
        d.line([hx0 + 7, ey + 1, hx0 + 8, ey + 1], fill=rgba(OUT[:3]))
        d.line([hx0 + 10, ey + 1, hx0 + 11, ey + 1], fill=rgba(OUT[:3]))
        if face == 'pain':
            img.putpixel((hx0 + 7, ey), rgba(OUT[:3]))
            img.putpixel((hx0 + 11, ey), rgba(OUT[:3]))
    else:
        d.rectangle([hx0 + 8, ey, hx0 + 8, ey + 1], fill=rgba(OUT[:3]))
        d.rectangle([hx0 + 11, ey, hx0 + 11, ey + 1], fill=rgba(OUT[:3]))
    # mouth
    my = hy0 + 10
    if face == 'pain':
        d.line([hx0 + 8, my + 1, hx0 + 11, my], fill=rgba(P['red_d']))
    elif face == 'happy':
        d.rectangle([hx0 + 8, my, hx0 + 11, my + 1], fill=rgba(P['red_d']))
        img.putpixel((hx0 + 7, my - 1), rgba(P['red_d']))
    else:
        d.line([hx0 + 9, my, hx0 + 11, my], fill=rgba(P['skin_d']))
    # blush
    img.putpixel((hx0 + 6, hy0 + 8), rgba((240, 150, 140)))
    # front arm (injured right arm, toward viewer side)
    arms = {'hold': (60, -80), 'out': (20, -10), 'wave': (-45, -25), 'sling': (75, -110), 'down': (95, -5)}
    a = arms[arm]
    (ex, ey2), (hx, hy) = limb(d, cx + 4, by + 21, a[0], 7, a[1], 7, 4, P['hood'])
    # forearm: cast overlay
    if cast > 0:
        k = min(1.0, cast)
        fx = ex + (hx - ex) * k
        fy = ey2 + (hy - ey2) * k
        d.line([ex, ey2, fx, fy], fill=rgba(P['cast']), width=5)
    d.ellipse([hx - 1.5, hy - 1.5, hx + 1.5, hy + 1.5], fill=rgba(P['skin_l']))
    if arm == 'sling':
        d.line([(cx + 5, by + 18), (hx + 1, hy + 1)], fill=rgba((90, 160, 230)), width=2)
    return outline(img), (hx, hy), (ex, ey2)


def nurse(phase=None, facing=1):
    img = new(30, 58)
    d = ImageDraw.Draw(img)
    cx, by = 14, 4
    if phase is not None:
        s = math.sin(phase * 2 * math.pi)
        la, lb = 90 - s * 20, 90 + s * 20
    else:
        la = lb = 90
    for hipx, ang, col in ((cx - 2, lb, P['pink_d']), (cx + 2, la, P['pink'])):
        _, (fx, fy) = limb(d, hipx, by + 34, ang, 8, 0, 9, 4, col)
        d.rectangle([fx - 2, fy, fx + 3, fy + 2], fill=rgba((250, 250, 250)))
    limb(d, cx - 4, by + 20, 100, 7, -10, 8, 4, P['pink_d'])
    d.rounded_rectangle([cx - 6, by + 17, cx + 6, by + 36], radius=2, fill=rgba(P['pink']))
    d.rectangle([cx - 6, by + 17, cx - 3, by + 36], fill=rgba(P['pink_d']))
    d.rectangle([cx - 1, by + 14, cx + 2, by + 17], fill=rgba(P['skin_d']))
    d.rounded_rectangle([cx - 6, by + 3, cx + 6, by + 15], radius=4, fill=rgba((214, 160, 120)))
    d.rounded_rectangle([cx - 7, by + 1, cx + 5, by + 7], radius=3, fill=rgba(P['hair3']))
    d.ellipse([cx - 10, by + 3, cx - 5, by + 9], fill=rgba(P['hair3']))  # bun
    d.rectangle([cx + 3, by + 8, cx + 3, by + 9], fill=rgba(OUT[:3]))
    d.rectangle([cx - 1, by + 8, cx - 1, by + 9], fill=rgba(OUT[:3]))
    limb(d, cx + 4, by + 20, 80, 7, -30, 7, 4, P['pink'])
    img = outline(img)
    return img if facing > 0 else img.transpose(Image.FLIP_LEFT_RIGHT)
