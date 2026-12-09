"""Moteur « Dans ce monde... » : outils de base (rendu 1080x1920, décors pseudo-3D, ombres, lumière).

Le monde est une grande image de décor BW x BH (1,5 fois l'écran). La caméra en découpe une partie
(centre cx, cy et zoom z ; z = 1 montre 1080 x 1920 pixels du décor) puis les personnages sont
dessinés par-dessus, nets, à la résolution finale.
"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920          # image finale
BW, BH = 1620, 2880        # décor (monde)
FPS = 30
HORIZON = 1250             # ligne d'horizon / point de fuite (y monde)
VPX = BW / 2               # point de fuite (x monde)
NEAR_Y, FAR_Y = 2250, 1520  # pieds au premier plan (profondeur 0) et au fond (profondeur 1)
CHAR_H = 760               # taille d'un personnage au premier plan (zoom 1)

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "fonts", "Poppins-Bold.ttf")
_fonts = {}


def font(size):
    size = int(size)
    if size not in _fonts:
        _fonts[size] = ImageFont.truetype(FONT, size)
    return _fonts[size]


# ------------------------------------------------------------------ petits outils
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def lerp(a, b, t):
    return a + (b - a) * t


def ease(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ease_in(t):
    t = clamp(t)
    return t * t * t


def back_out(t, s=1.7):
    t = clamp(t) - 1
    return t * t * ((s + 1) * t + s) + 1


def mix(c1, c2, t):
    return tuple(int(round(lerp(c1[i], c2[i], t))) for i in range(3))


def shade(c, k):
    """k < 0 assombrit, k > 0 éclaircit."""
    return mix(c, (0, 0, 0), -k) if k < 0 else mix(c, (255, 255, 255), k)


def rgba(c, a=255):
    return (int(c[0]), int(c[1]), int(c[2]), int(a))


def rng(seed):
    return random.Random(seed)


# ------------------------------------------------------------------ perspective
def depth_y(d):
    """profondeur 0 (devant) .. 1 (fond) -> y des pieds dans le monde."""
    return lerp(NEAR_Y, FAR_Y, d)


def scale_at(y):
    return (y - HORIZON) / (NEAR_Y - HORIZON)


def place(x, d):
    """x 0..1 (gauche-droite de l'écran au zoom 1), profondeur d -> (x monde, y monde, échelle)."""
    y = depth_y(d)
    s = scale_at(y)
    wx = VPX + (x - 0.5) * W * (0.55 + 0.45 * s) / 1.0
    return wx, y, s


def toward_vp(x, y, k):
    """Déplace un point vers le point de fuite (k = 0 rien, 1 au point de fuite)."""
    return x + (VPX - x) * k, y + (HORIZON - y) * k


# ------------------------------------------------------------------ dessin en tableaux numpy
def grad_v(w, h, stops):
    """Dégradé vertical lisse. stops = [(pos 0..1, (r,g,b)), ...] -> tableau h x w x 3 float."""
    ys = np.linspace(0, 1, h)
    out = np.zeros((h, 3), np.float32)
    ps = [s[0] for s in stops]
    for c in range(3):
        out[:, c] = np.interp(ys, ps, [s[1][c] for s in stops])
    return np.repeat(out[:, None, :], w, axis=1)


def radial(w, h, cx, cy, r):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    return np.clip(1 - np.hypot(xx - cx, yy - cy) / max(1, r), 0, 1)


def to_img(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def add_glow(base, cx, cy, r, col, strength=0.6):
    """Lumière additive douce (bloom) sur un tableau float h x w x 3."""
    h, w = base.shape[:2]
    x0, x1 = int(max(0, cx - r)), int(min(w, cx + r))
    y0, y1 = int(max(0, cy - r)), int(min(h, cy + r))
    if x1 <= x0 or y1 <= y0:
        return
    m = radial(x1 - x0, y1 - y0, cx - x0, cy - y0, r) ** 2.2 * strength
    base[y0:y1, x0:x1] += m[:, :, None] * np.array(col, np.float32)[None, None, :]


def multiply_light(base, cx, cy, r, col, strength=0.5):
    """Éclairage coloré (multiplication douce) autour d'un point."""
    h, w = base.shape[:2]
    m = radial(w, h, cx, cy, r) ** 1.5 * strength
    tint = np.array(col, np.float32) / 255.0
    base *= (1 - m[:, :, None]) + m[:, :, None] * (0.6 + 0.8 * tint[None, None, :])


def vignette(w, h, strength=0.45, power=2.2):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2)) / 1.414
    return 1 - strength * np.clip(d, 0, 1) ** power


def bloom(a, threshold=200, radius=40, strength=0.55):
    img = to_img(a)
    lum = np.array(img.convert("L"), np.float32)
    mask = np.clip((lum - threshold) / (255 - threshold), 0, 1)
    bright = a * mask[:, :, None]
    blur = np.array(to_img(bright).filter(ImageFilter.GaussianBlur(radius)), np.float32)
    return a + blur * strength


def grade(a, warm=0.08, contrast=1.06, sat=1.08):
    a = (a - 128) * contrast + 128
    gray = a.mean(axis=2, keepdims=True)
    a = gray + (a - gray) * sat
    a[:, :, 0] *= 1 + warm
    a[:, :, 2] *= 1 - warm * 0.8
    return a


# ------------------------------------------------------------------ formes ombrées (patchs RGBA)
_cache = {}


def _ball(rx, ry, col, light=(-0.45, -0.55), rim=None, gloss=0.55, key=None):
    """Ellipse pleine avec ombrage 3D (lumière en haut à gauche, reflet, liseré) -> Image RGBA."""
    rx, ry = max(2, int(rx)), max(2, int(ry))
    ck = ("ball", rx, ry, col, light, rim, gloss) if key is None else key
    if ck in _cache:
        return _cache[ck]
    ss = 2
    w, h = 2 * rx * ss + 4, 2 * ry * ss + 4
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx - w / 2) / (rx * ss)
    ny = (yy - h / 2) / (ry * ss)
    r2 = nx * nx + ny * ny
    inside = r2 <= 1
    nz = np.sqrt(np.clip(1 - r2, 0, 1))
    lx, ly = light
    lz = math.sqrt(max(0.05, 1 - lx * lx - ly * ly))
    diff = np.clip(nx * lx + ny * ly + nz * lz, 0, 1)
    base = np.array(col, np.float32)
    c = base[None, None, :] * (0.55 + 0.55 * diff[:, :, None])
    spec = np.clip(nx * lx + ny * ly + nz * lz, 0, 1) ** 28 * gloss
    c += spec[:, :, None] * 255
    if rim is not None:
        edge = np.clip((np.sqrt(r2) - 0.72) / 0.28, 0, 1) * np.clip(nx * -lx + ny * -ly, 0, 1)
        c += edge[:, :, None] * np.array(rim, np.float32)[None, None, :] * 0.7
    alpha = np.clip((1 - np.sqrt(r2)) * rx * ss * 0.7, 0, 1) * 255
    out = np.dstack([np.clip(c, 0, 255), alpha]).astype(np.uint8)
    img = Image.fromarray(out, "RGBA").resize((w // ss, h // ss), Image.LANCZOS)
    if len(_cache) > 400:
        _cache.clear()
    _cache[ck] = img
    return img


def ball(rx, ry, col, light=(-0.45, -0.55), rim=None, gloss=0.55, key=None):
    """Comme _ball, mais les grandes tailles sont calculées à des tailles arrondies puis redimensionnées."""
    if max(rx, ry) < 24:
        return _ball(rx, ry, col, light, rim, gloss, key)
    step = max(rx, ry) * 0.04
    qx, qy = max(2, round(rx / step) * step), max(2, round(ry / step) * step)
    b = _ball(int(qx), int(qy), col, light, rim, tuple(gloss) if isinstance(gloss, list) else gloss)
    w, h = int(round(b.width * rx / int(qx))), int(round(b.height * ry / int(qy)))
    if (w, h) == b.size:
        return b
    return b.resize((max(2, w), max(2, h)), Image.BILINEAR)


def soft_shadow(rx, ry, alpha=110):
    q = max(1.0, rx * 0.06)
    rx, ry = round(rx / q) * q, max(1, round(ry / q) * q)
    ck = ("sh", int(rx), int(ry), alpha)
    if ck in _cache:
        return _cache[ck]
    w, h = int(rx * 2.6) + 4, int(ry * 2.6) + 4
    m = radial(w, h, w / 2, h / 2, 1.0)  # placeholder shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.hypot((xx - w / 2) / (rx * 1.3), (yy - h / 2) / (ry * 1.3))
    m = np.clip(1 - d, 0, 1) ** 1.6
    out = np.zeros((h, w, 4), np.uint8)
    out[:, :, :3] = (20, 12, 26)
    out[:, :, 3] = (m * alpha).astype(np.uint8)
    img = Image.fromarray(out, "RGBA")
    _cache[ck] = img
    return img


def paste_c(dst, src, cx, cy):
    """Colle une image RGBA centrée sur (cx, cy)."""
    dst.alpha_composite(src, (int(round(cx - src.width / 2)), int(round(cy - src.height / 2))))


def paste_safe(dst, src, x, y):
    x, y = int(round(x)), int(round(y))
    if x >= dst.width or y >= dst.height or x + src.width <= 0 or y + src.height <= 0:
        return
    sx0, sy0 = max(0, -x), max(0, -y)
    sx1, sy1 = min(src.width, dst.width - x), min(src.height, dst.height - y)
    dst.alpha_composite(src.crop((sx0, sy0, sx1, sy1)), (x + sx0, y + sy0))


# ------------------------------------------------------------------ texte
def text_layer(s, size, fill=(255, 255, 255), stroke=(18, 12, 24), sw=None, shadow=True, max_w=None):
    f = font(size)
    sw = int(size * 0.09) if sw is None else sw
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    box = d.textbbox((0, 0), s, font=f, stroke_width=sw)
    tw, th = box[2] - box[0], box[3] - box[1]
    if max_w and tw > max_w:
        return text_layer(s, size * max_w / tw, fill, stroke, None, shadow)
    pad = sw + 14
    img = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if shadow:
        d.text((pad - box[0] + size * 0.04, pad - box[1] + size * 0.07), s, font=f, fill=(0, 0, 0, 150),
               stroke_width=sw, stroke_fill=(0, 0, 0, 150))
    d.text((pad - box[0], pad - box[1]), s, font=f, fill=rgba(fill), stroke_width=sw, stroke_fill=rgba(stroke))
    return img


def scaled(img, k):
    if abs(k - 1) < 0.01:
        return img
    return img.resize((max(1, int(img.width * k)), max(1, int(img.height * k))), Image.BILINEAR)
