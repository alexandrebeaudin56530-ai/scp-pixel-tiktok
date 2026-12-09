"""Langage des épisodes « Dans ce monde... » et rendu image par image.

Un épisode définit :
  CAST   = {"lea": Perso(...), ...}                      personnages (stick.py)
  DECORS = {"chambre": Interieur(...), ...}               décors (decors.py)
  PLANS  = [Plan("texte lu", decor="chambre", cam="gros", acteurs=[A("lea", ...)], ...), ...]
  META   = {...}
Chaque Plan = une phrase de narration = un plan de 2 à 3 secondes (8 à 10 mots maximum).
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from core import (W, H, BW, BH, FPS, CHAR_H, place, clamp, lerp, ease, ease_out, back_out, rgba, rng, text_layer,
                  scaled, paste_c, paste_safe, shade, mix, font)

YELLOW = (255, 214, 64)


# ====================================================================== langage
class A:
    """Un acteur dans un plan.
    nom      : clé de CAST
    x, d     : position (x 0..1 gauche-droite, d profondeur 0 devant .. 1 fond)
    pose     : "debout", "choc", ... ou "debout>choc" (change au moment a, fraction du plan)
    face     : "neutre", "peur", ... ou "content>horreur"
    look     : 1 regarde à droite, -1 à gauche
    vers     : (x2, d2) se déplace pendant le plan ; marche=True anime la marche, court=True la course
    parle    : bouche animée ; tremble : 0..1 ; regard : (gx, gy) -1..1
    etiquette: texte flottant au-dessus de la tête (ex. "-1 JOUR"), couleur_etiquette
    aura     : couleur d'un halo lumineux autour du personnage
    taille   : multiplicateur de taille ; apparait / disparait : fondu (fractions du plan)
    opacite  : 0..1, ou "1>0.3" pour s'effacer (ou réapparaître) pendant le plan
    saut     : petits sauts de joie
    """

    def __init__(self, nom, x=0.5, d=0.2, pose="debout", face="neutre", look=1, vers=None, marche=False,
                 court=False, a=0.5, parle=False, tremble=0.0, regard=(0, 0), etiquette=None,
                 couleur_etiquette=YELLOW, aura=None, taille=1.0, apparait=None, disparait=None, saut=False, opacite=1.0):
        self.__dict__.update(locals())
        del self.__dict__["self"]


class Plan:
    """Un plan = une phrase lue.
    texte   : la phrase lue (mets les mots forts entre *astérisques* pour les surligner en jaune)
    decor   : clé de DECORS
    cam     : "large", "moyen", "gros", "tres_gros", "reaction", "travelling", "zoom", "recul", "plongee_lente"
    cible   : nom de l'acteur visé par la caméra (gros plans) ; par défaut le premier acteur
    acteurs : liste de A(...)
    fx      : liste parmi "pluie", "neige", "poussiere", "confettis", "tremble", "rouge", "flash_fin",
              "clignote", "noir_blanc", "sepia", "lumiere", "battement", "billets", "coeurs"
    texte_ecran : grand texte qui apparaît au centre (ex. "365 JOURS") ; texte_pos "haut" | "centre"
    compteur    : (depart, arrivee, "suffixe") nombre animé en grand
    trans       : transition d'entrée "coupe" | "flash" | "whip" | "zoom" | "noir"
    sfx         : "boum", "whoosh", "ding", "tic", "battement", "pop", "glitch" (bruitage au début du plan)
    dessin      : fonction(img, t, ctx) facultative pour dessiner un objet sur mesure (ctx.w2s, ctx.zoom)
    """

    def __init__(self, texte, decor, cam="large", acteurs=(), cible=None, fx=(), texte_ecran=None,
                 texte_pos="haut", couleur_texte=(255, 255, 255), compteur=None, trans="coupe", sfx=None,
                 dessin=None, cam2=None):
        self.__dict__.update(locals())
        del self.__dict__["self"]
        self.acteurs = list(acteurs)
        self.fx = list(fx)


# ====================================================================== caméra
class Ctx:
    def __init__(self, x0, y0, zoom):
        self.x0, self.y0, self.zoom = x0, y0, zoom

    def w2s(self, x, y):
        return (x - self.x0) * self.zoom, (y - self.y0) * self.zoom


def _split(v):
    if isinstance(v, str) and ">" in v:
        a, b = v.split(">", 1)
        return a.strip(), b.strip()
    return v, v


def actor_state(ac, k):
    """Position monde et taille d'un acteur à la fraction k du plan."""
    x, dd = ac.x, ac.d
    if ac.vers:
        e = k if (ac.marche or ac.court) else ease(k)
        x = lerp(ac.x, ac.vers[0], e)
        dd = lerp(ac.d, ac.vers[1], e)
    wx, wy, s = place(x, dd)
    return wx, wy, CHAR_H * s * ac.taille


def camera(plan, k, t, cast, shot_seed, mode=None):
    mode = mode or plan.cam
    acts = plan.acteurs
    tgt = None
    if acts:
        tgt = next((a for a in acts if a.nom == plan.cible), acts[0])
    if acts:
        pts = [actor_state(a, k) for a in acts]
        mx = sum(p[0] for p in pts) / len(pts)
        my = sum(p[1] - p[2] * 0.5 for p in pts) / len(pts)
        tx, ty, th = actor_state(tgt, k)
        head = (tx, ty - th * 0.8 * cast[tgt.nom].size)
        span = max(p[0] for p in pts) - min(p[0] for p in pts)
    else:
        mx, my, head, span, th = BW / 2, BH / 2, (BW / 2, BH / 2), 0, CHAR_H
    r = rng(shot_seed)
    drift = (r.uniform(-1, 1), r.uniform(-1, 1))
    th_ = max(200, th)
    if mode == "large":
        z = 1.0 + 0.05 * k
        cx, cy = BW / 2 + drift[0] * 40 * k, BH / 2
    elif mode == "moyen":
        z = clamp(W * 0.8 / max(260, span + th_ * 0.8), 1.2, 2.0) * (1 + 0.05 * k)
        cx, cy = mx, my + th_ * 0.05
    elif mode in ("gros", "reaction"):
        z = 1.8 * CHAR_H / th_ * (1 + (0.06 * k if mode == "gros" else 0.18 * ease_out(k / 0.35)))
        cx, cy = head[0], head[1] + H * 0.12 / z
    elif mode == "tres_gros":
        z = 3.0 * CHAR_H / th_ * (1 + 0.08 * k)
        cx, cy = head[0], head[1] + H * 0.08 / z
    elif mode == "travelling":
        z = 1.35
        cx, cy = lerp(mx - 260, mx + 260, ease(k)) if drift[0] > 0 else lerp(mx + 260, mx - 260, ease(k)), my
    elif mode == "zoom":
        z = lerp(1.0, 2.0 * CHAR_H / th_, ease(k))
        cx, cy = lerp(BW / 2, head[0], ease(k)), lerp(BH / 2, head[1] + H * 0.12 / 2, ease(k))
    elif mode == "recul":
        z = lerp(2.2 * CHAR_H / th_, 1.0, ease_out(k))
        cx, cy = lerp(head[0], BW / 2, ease_out(k)), lerp(head[1] + H * 0.1 / 2, BH / 2, ease_out(k))
    elif mode == "plongee_lente":
        z = lerp(1.25, 1.45, k)
        cx, cy = mx, lerp(my - 200, my, ease(k))
    else:
        z, cx, cy = 1.0, BW / 2, BH / 2
    z = clamp(z, 1.0, 4.5)
    vw, vh = W / z, H / z
    cx = clamp(cx, vw / 2, BW - vw / 2)
    cy = clamp(cy, vh / 2, BH - vh / 2)
    if "tremble" in plan.fx:
        cx += math.sin(t * 47) * 9 / z
        cy += math.cos(t * 39) * 9 / z
    return cx - vw / 2, cy - vh / 2, z


# ====================================================================== sous-titres
def clean_words(text):
    return [w for w in text.replace("’", "'").split() if w.strip("*")]


def subtitle_chunks(words):
    """words = [(debut, fin, mot, accent)] -> groupes de 1 ou 2 mots [(debut, fin, texte, accent)]."""
    out, i = [], 0
    while i < len(words):
        s, e, w, acc = words[i]
        if i + 1 < len(words):
            s2, e2, w2, acc2 = words[i + 1]
            if len(w) + len(w2) <= 11 and not acc and not acc2 and not w.endswith((".", "!", "?", ",")):
                out.append((s, e2, w + " " + w2, False))
                i += 2
                continue
        out.append((s, e, w, acc))
        i += 1
    for j in range(len(out) - 1):  # chaque groupe reste affiché jusqu'au suivant (pas de trou)
        s, e, w, acc = out[j]
        nxt = out[j + 1][0]
        out[j] = (s, nxt if nxt - e < 0.6 else e + 0.25, w, acc)
    return out


_sub_cache = {}


def draw_subtitle(img, chunks, t):
    for (s, e, w, acc) in chunks:
        if s <= t < e:
            txt = w.strip(",;:").upper()
            key = (txt, acc)
            if key not in _sub_cache:
                _sub_cache[key] = text_layer(txt, 118, fill=YELLOW if acc else (255, 255, 255), max_w=W - 120)
            lay = _sub_cache[key]
            k = back_out((t - s) / 0.13) if t - s < 0.13 else 1.0
            lay = scaled(lay, 0.6 + 0.4 * k)
            _paste_rgb(img, lay, W / 2, H * 0.69)
            return


# ====================================================================== effets
def particles(img, kind, t, seed):
    d = ImageDraw.Draw(img, "RGBA")
    r = rng(seed)
    if kind == "pluie":
        for _ in range(140):
            x0, y0, sp = r.uniform(0, W + 300), r.uniform(0, H), r.uniform(1800, 2600)
            y = (y0 + t * sp) % (H + 100) - 50
            x = (x0 - (y0 + t * sp) * 0.18) % (W + 300) - 150
            d.line([(x, y), (x + 9, y - 46)], fill=(200, 220, 255, 140), width=3)
    elif kind == "neige":
        for _ in range(110):
            x0, y0, sp, rr = r.uniform(0, W), r.uniform(0, H), r.uniform(60, 160), r.uniform(4, 11)
            y = (y0 + t * sp) % (H + 40) - 20
            x = x0 + math.sin(t * 1.3 + y0) * 30
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 255, 255, 210))
    elif kind == "poussiere":
        for _ in range(60):
            x0, y0, rr = r.uniform(0, W), r.uniform(0, H), r.uniform(2, 6)
            x = x0 + math.sin(t * 0.7 + y0) * 40
            y = (y0 - t * r.uniform(10, 40)) % H
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 240, 200, int(90 + 90 * math.sin(t * 2 + x0))))
    elif kind in ("confettis", "billets", "coeurs"):
        cols = [(255, 90, 90), (255, 210, 70), (90, 200, 255), (140, 230, 120), (240, 130, 230)]
        for _ in range(70):
            x0, y0, sp = r.uniform(0, W), r.uniform(-H, 0), r.uniform(300, 600)
            y = (y0 + t * sp) % (H + 200) - 100
            x = x0 + math.sin(t * 2 + x0) * 50
            ang = t * r.uniform(2, 6) + x0
            if kind == "billets":
                cw, ch = 60 * abs(math.cos(ang)) + 6, 30
                d.rectangle([x - cw / 2, y - ch / 2, x + cw / 2, y + ch / 2], fill=(110, 200, 120, 240), outline=(40, 120, 60, 255), width=3)
            elif kind == "coeurs":
                s = 22
                d.ellipse([x - s, y - s * 0.6, x, y + s * 0.4], fill=(255, 90, 120, 230))
                d.ellipse([x, y - s * 0.6, x + s, y + s * 0.4], fill=(255, 90, 120, 230))
                d.polygon([(x - s, y), (x + s, y), (x, y + s * 1.2)], fill=(255, 90, 120, 230))
            else:
                c = cols[r.randrange(len(cols))]
                cw = 22 * abs(math.cos(ang)) + 4
                d.rectangle([x - cw / 2, y - 7, x + cw / 2, y + 7], fill=c + (240,))


def color_fx(arr, fx, t, k, dur):
    a = arr.astype(np.float32)
    if "noir_blanc" in fx:
        g = a.mean(axis=2, keepdims=True)
        a = g * np.array([1.02, 1.0, 0.96])
    if "sepia" in fx:
        g = a.mean(axis=2, keepdims=True)
        a = g * np.array([1.12, 0.96, 0.75])
    if "rouge" in fx:
        p = 0.5 + 0.5 * math.sin(t * 6)
        yy = np.linspace(-1, 1, H)[:, None]
        xx = np.linspace(-1, 1, W)[None, :]
        m = np.clip(np.hypot(xx, yy) - 0.55, 0, 1)[:, :, None] * (0.45 + 0.35 * p)
        a = a * (1 - m) + np.array([200, 20, 30]) * m
    if "clignote" in fx:
        f = 0.55 if (int(t * 9) % 5 == 0 or int(t * 13) % 7 == 0) else 1.0
        a = a * f
    if "lumiere" in fx:
        a = a * 1.0 + 30 * (0.5 + 0.5 * math.sin(t * 2))
    if "flash_fin" in fx and k > 0.85:
        f = (k - 0.85) / 0.15
        a = a * (1 - f) + 255 * f
    return np.clip(a, 0, 255).astype(np.uint8)


def transition(arr, kind, t):
    if kind == "flash" and t < 0.18:
        f = 1 - t / 0.18
        return np.clip(arr.astype(np.float32) * (1 - f) + 255 * f, 0, 255).astype(np.uint8)
    if kind == "noir" and t < 0.3:
        return (arr.astype(np.float32) * (t / 0.3)).astype(np.uint8)
    if kind == "whip" and t < 0.2:
        k = 1 - ease_out(t / 0.2)
        shift = int(k * W * 0.6)
        im = Image.fromarray(arr)
        im = im.filter(ImageFilter.BoxBlur(int(k * 30) + 1)) if k > 0.05 else im
        out = Image.new("RGB", (W, H))
        out.paste(im, (shift, 0))
        out.paste(im, (shift - W, 0))
        return np.array(out)
    if kind == "zoom" and t < 0.25:
        k = 1 + 0.18 * (1 - ease_out(t / 0.25))
        im = Image.fromarray(arr)
        cw, ch = W / k, H / k
        return np.array(im.resize((W, H), Image.BILINEAR, box=(W / 2 - cw / 2, H / 2 - ch / 2, W / 2 + cw / 2, H / 2 + ch / 2)))
    return arr


_big_cache = {}


def big_text(img, s, t, pos="haut", col=(255, 255, 255), size=150):
    key = (s, pos, col, size)
    if key not in _big_cache:
        _big_cache[key] = text_layer(s, size, fill=col, max_w=W - 100)
    lay = _big_cache[key]
    k = back_out(t / 0.22) if t < 0.22 else 1.0
    y = H * (0.2 if pos == "haut" else 0.42)
    lay = scaled(lay, 0.3 + 0.7 * k)
    paste_c(img, lay, W / 2, y + math.sin(t * 3) * 6)


# ====================================================================== rendu d'un plan
def render_frame(ep, plan, idx, t, dur, chunks, total_t, decor_cache):
    k = clamp(t / max(dur, 1e-3))
    decor = ep.DECORS[plan.decor]
    bg = decor.render()
    mode = plan.cam
    if plan.cam2 and k >= 0.5:      # deuxième angle pour les plans longs
        mode = plan.cam2
        k2 = (k - 0.5) * 2
    else:
        k2 = k if not plan.cam2 else k * 2
    x0, y0, z = camera(plan, k2, t, ep.CAST, idx * 7 + (1 if mode != plan.cam else 0), mode)
    src = decor._blur if z >= 1.75 else bg
    im = Image.fromarray(src).resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + W / z, y0 + H / z)).convert("RGBA")
    ctx = Ctx(x0, y0, z)
    # acteurs du fond vers l'avant
    order = sorted(plan.acteurs, key=lambda a: actor_state(a, k)[1])
    for ac in order:
        per = ep.CAST[ac.nom]
        wx, wy, h = actor_state(ac, k)
        sx, sy = ctx.w2s(wx, wy)
        hh = float(h * z)
        if sx < -hh or sx > W + hh or sy - hh * 1.2 > H or sy < -hh * 0.2:
            continue
        p1, p2 = _split(ac.pose)
        f1, f2 = _split(ac.face)
        if ac.marche or ac.court:
            from stick import walk_pose
            pose = walk_pose(t * (2.2 if ac.court else 1.4), run=ac.court)
        else:
            from stick import blend_pose
            pk = ease((k - ac.a) / 0.12 + 0.5) if p1 != p2 else 0
            pose = blend_pose(p1, p2, pk)
        face = f2 if (f1 != f2 and k >= ac.a) else f1
        o1, o2 = _split(ac.opacite)
        alpha = int(255 * lerp(float(o1), float(o2), ease(k)))
        if ac.apparait is not None:
            alpha = int(255 * clamp((k - ac.apparait) / 0.12))
        if ac.disparait is not None:
            alpha = int(alpha * (1 - clamp((k - ac.disparait) / 0.12)))
        if alpha <= 0:
            continue
        if ac.saut:
            sy -= abs(math.sin(t * 7)) * hh * 0.12
        if ac.aura:
            from core import ball as _b
            glow = _b(hh * 0.42, hh * 0.62, ac.aura, gloss=0.0, light=(0, 0))
            ga = np.array(glow)
            ga[:, :, 3] = (ga[:, :, 3] * (0.35 + 0.1 * math.sin(t * 4))).astype(np.uint8)
            gl = Image.fromarray(ga).filter(ImageFilter.GaussianBlur(float(max(2, hh * 0.04))))
            paste_c(im, gl, sx, sy - hh * 0.5)
        head = per.draw(im, sx, sy, hh, pose=pose, face=face, t=t, look=ac.look, gaze=ac.regard, talk=ac.parle,
                        light=decor.light, tremble=ac.tremble, blink_seed=hash(ac.nom) % 7, alpha=alpha)
        if ac.etiquette and head:
            hx, hy, R = head
            lay = _big_cache.get(("et", ac.etiquette, ac.couleur_etiquette))
            if lay is None:
                lay = text_layer(ac.etiquette, 90, fill=ac.couleur_etiquette)
                _big_cache[("et", ac.etiquette, ac.couleur_etiquette)] = lay
            sc = clamp(R * 1.6 / max(1, lay.width) * 2.2, 0.35, 1.0)
            kk = back_out(min(1, t / 0.2))
            paste_c(im, scaled(lay, sc * kk), hx, hy - R * 1.9 + math.sin(t * 3) * 6)
    if plan.dessin:
        plan.dessin(im, t, ctx)
    for kind in ("pluie", "neige", "poussiere", "confettis", "billets", "coeurs"):
        if kind in plan.fx:
            particles(im, kind, t, idx * 13)
    if plan.texte_ecran:
        big_text(im, plan.texte_ecran, t, plan.texte_pos, plan.couleur_texte)
    if plan.compteur:
        a, b, suf = plan.compteur
        v = int(round(lerp(a, b, ease(k * 1.15))))
        big_text(im, f"{v:,}".replace(",", " ") + suf, 0.5, plan.texte_pos, plan.couleur_texte)
    arr = np.array(im.convert("RGB"))
    arr = color_fx(arr, plan.fx, t, k, dur)
    arr = transition(arr, plan.trans, t)
    out = Image.fromarray(arr)
    draw_subtitle(out, chunks, total_t)
    if idx == 0 and t < 3.2:     # marque de la série pendant l'accroche
        lay = _big_cache.get("brand")
        if lay is None:
            lay = text_layer("DANS CE MONDE...", 64, fill=(255, 255, 255), stroke=(30, 20, 40))
            _big_cache["brand"] = lay
        _paste_rgb(out, lay, W / 2, 170)
    return out


def _paste_rgb(out, lay, cx, cy):
    out.paste(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)), lay)
