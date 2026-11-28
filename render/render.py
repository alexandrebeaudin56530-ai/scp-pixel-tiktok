"""Rendu d'un épisode SCP en pixel art (format TikTok 1080x1920).

Usage : python render/render.py episodes/096.json out/
Variables : DRY_RUN=1 pour tester sans réseau (voix muette, images de secours).
"""
import asyncio, json, math, os, random, re, subprocess, sys, time, urllib.parse, urllib.request
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
PX = 8                      # taille d'un "pixel" à l'écran
GW, GH = W // PX, H // PX   # grille basse résolution : 135 x 240
SR = 44100
DRY = os.environ.get("DRY_RUN") == "1"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ------------------------------------------------------------------ polices
def _font(paths, size):
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

PIXEL_FONT = os.path.join(ROOT, "fonts", "PressStart2P.ttf")
SANS_BOLD = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
MONO_BOLD = ["/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"]

def pfont(size):  # police pixel, dessinée sur la grille basse résolution
    return _font([PIXEL_FONT] + MONO_BOLD, size)

def run(cmd):
    subprocess.run(cmd, check=True)

def duration_of(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True, check=True).stdout.strip()
    return float(out)

# ------------------------------------------------------------------ voix (Edge TTS)
async def _tts(text, voice, rate, pitch, mp3):
    import edge_tts
    words = []
    try:
        comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary")
    except TypeError:
        comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
    with open(mp3, "wb") as f:
        async for ch in comm.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append((ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7, ch["text"]))
    return words

def speak(text, ep, wav, tmp):
    if DRY:
        d = max(1.5, len(text) / 15)
        run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", str(d), wav])
        return d, []
    mp3 = wav[:-4] + ".mp3"
    for attempt in range(4):
        try:
            words = asyncio.run(_tts(text, ep.get("voice", "fr-FR-HenriNeural"), ep.get("rate", "-6%"),
                                     ep.get("pitch", "-4Hz"), mp3))
            break
        except Exception as e:
            print("TTS erreur, nouvel essai :", e); time.sleep(5 * (attempt + 1))
    else:
        raise RuntimeError("Edge TTS indisponible")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-ar", str(SR), "-ac", "1", wav])
    return duration_of(wav), words

# ------------------------------------------------------------------ images (IA -> pixel art)
STYLE = ("retro 16-bit video game style, chunky pixels, limited 16 color palette, flat shading, "
         "dark horror atmosphere, dramatic lighting, vertical composition, no text, no letters, no watermark, "
         "the creature is a monster, not a woman, not a real person, no nudity, non-sexual")

def fetch_image(prompt, seed, path):
    if DRY:
        return False
    q = urllib.parse.quote(f"pixel art of {prompt}, {STYLE}")
    url = f"https://image.pollinations.ai/prompt/{q}?width=768&height=1344&seed={seed}&nologo=true&model=flux"
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 scp-pixel-bot"})
            with urllib.request.urlopen(req, timeout=180) as r:
                data = r.read()
            if len(data) > 5000:
                open(path, "wb").write(data)
                Image.open(path).verify()
                return True
        except Exception as e:
            print("Image erreur, nouvel essai :", e)
        time.sleep(20 * (attempt + 1))
    return False

def pixelate(path, colors=16):
    from PIL import ImageEnhance
    im = Image.open(path).convert("RGB")
    im = ImageEnhance.Contrast(im).enhance(1.25)
    # garde une marge pour les panoramiques : grille 150 x 262
    im = im.resize((150, 262), Image.BOX)
    im = im.quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    return im

def fallback_bg(seed, tint):
    """Décor de secours dessiné par le programme : couloir de confinement."""
    r = random.Random(seed)
    im = Image.new("RGB", (150, 262), (18, 22, 26))
    d = ImageDraw.Draw(im)
    for y in range(0, 170, 14):
        d.rectangle((0, y, 149, y + 12), fill=(32, 38, 44)); d.line((0, y + 13, 149, y + 13), fill=(14, 16, 20))
        for x in range(4, 150, 24):
            d.point((x, y + 3), fill=(60, 66, 72))
    d.rectangle((0, 170, 149, 261), fill=(22, 24, 28))
    for x in range(0, 150, 10):
        d.line((x, 170, x - 40 + r.randint(0, 3), 261), fill=(28, 30, 34))
    d.rectangle((50, 80, 100, 172), fill=(10, 12, 14), outline=(70, 76, 80))
    for i in range(0, 50, 8):
        d.rectangle((50 + i, 74, 54 + i, 78), fill=(200, 170, 40))
    d.rectangle((66, 115, 84, 170), fill=(200, 200, 200))  # silhouette pâle
    d.ellipse((66, 100, 84, 120), fill=(210, 210, 210))
    return im

# ------------------------------------------------------------------ éléments pixel
def scp_logo(d, cx, cy, col=(200, 200, 200), arrow=(220, 60, 50)):
    R = 20
    d.ellipse((cx - R - 6, cy - R - 6, cx + R + 6, cy + R + 6), outline=col, width=2)
    d.rectangle((cx - 9, cy - R - 12, cx + 9, cy - R - 5), outline=col, width=2)
    d.ellipse((cx - R + 4, cy - R + 4, cx + R - 4, cy + R - 4), outline=col, width=2)
    for ang in (-90, 30, 150):
        a = math.radians(ang)
        x1, y1 = cx + math.cos(a) * 3, cy + math.sin(a) * 3
        x2, y2 = cx + math.cos(a) * 13, cy + math.sin(a) * 13
        d.line((x1, y1, x2, y2), fill=arrow, width=2)
        for s in (-1, 1):
            b = a + math.pi + s * 0.6
            d.line((x2, y2, x2 + math.cos(b) * 5, y2 + math.sin(b) * 5), fill=arrow, width=2)

def ptext(d, xy, text, size, fill, shadow=(0, 0, 0), anchor="mm"):
    f = pfont(size)
    x, y = xy
    if shadow:
        d.text((x + 1, y + 1), text, font=f, fill=shadow, anchor=anchor)
    d.text((x, y), text, font=f, fill=fill, anchor=anchor)

def radial_bg(c_in, c_out):
    yy, xx = np.mgrid[0:GH, 0:GW]
    r = np.sqrt(((xx - GW / 2) / GW) ** 2 + ((yy - GH * 0.42) / GH) ** 2) * 2.2
    r = np.clip(r, 0, 1)[..., None]
    a = np.array(c_in) * (1 - r) + np.array(c_out) * r
    a = (a // 6) * 6   # bandes de couleur façon rétro
    return Image.fromarray(a.astype(np.uint8))

def cctv(im):
    a = np.asarray(im).astype(np.float32)
    lum = a @ np.array([0.3, 0.59, 0.11])
    lv = np.clip((lum / 255) ** 0.8 * 5, 0, 4.99).astype(int)
    pal = np.array([[6, 22, 12], [18, 60, 32], [40, 110, 60], [90, 170, 110], [190, 240, 200]])
    return Image.fromarray(pal[lv].astype(np.uint8))

def tinted(im, tint):
    if tint == "cctv":
        return cctv(im)
    a = np.asarray(im).astype(np.float32)
    if tint == "red":
        a = a * np.array([1.15, 0.55, 0.5])
    elif tint == "night":
        a = a * np.array([0.6, 0.7, 1.1])
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

# ------------------------------------------------------------------ musique (chiptune sombre générée)
def make_music(total, hits, path, seed=7):
    t = np.arange(int(total * SR)) / SR
    rng = np.random.default_rng(seed)
    def sq(f, tt, duty=0.5):
        return np.where((tt * f) % 1 < duty, 1.0, -1.0)
    out = np.zeros_like(t)
    # drone grave
    out += 0.05 * sq(55, t, 0.3) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.08 * t))
    out += 0.03 * sq(55 * 1.5, t, 0.25) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.05 * t + 1))
    # arpège mineur lent
    notes = [220, 261.6, 329.6, 349.2, 329.6, 261.6, 220, 207.7]
    step = 0.42
    for i in range(int(total / step)):
        s = int(i * step * SR); n = int(0.35 * SR)
        if s + n >= len(t): break
        f = notes[i % len(notes)] * (0.5 if (i // 16) % 2 else 1)
        tt = np.arange(n) / SR
        env = np.exp(-tt * 7)
        out[s:s + n] += 0.022 * sq(f, tt, 0.125) * env
    # battement de coeur
    for k in np.arange(0.6, total, 1.15):
        for off, amp in ((0, 0.25), (0.22, 0.16)):
            s = int((k + off) * SR); n = int(0.18 * SR)
            if s + n >= len(t): continue
            tt = np.arange(n) / SR
            out[s:s + n] += amp * np.sin(2 * np.pi * (60 - 80 * tt) * tt) * np.exp(-tt * 22)
    # impacts aux moments forts
    for h in hits:
        s = int(h * SR); n = int(0.9 * SR)
        if s + n >= len(t): continue
        tt = np.arange(n) / SR
        out[s:s + n] += 0.35 * np.sin(2 * np.pi * 42 * tt) * np.exp(-tt * 4)
        out[s:s + n] += 0.12 * rng.uniform(-1, 1, n) * np.exp(-tt * 12)
    fade = np.clip((total - t) / 2.0, 0, 1) * np.clip(t / 1.0, 0, 1)
    out *= fade
    out = np.clip(out, -1, 1)
    import wave
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((out * 32000).astype(np.int16).tobytes())

# ------------------------------------------------------------------ sous-titres
def chunks_for(text, dur, words, start):
    """Découpe la narration en morceaux courts, minutés sur la voix."""
    parts = re.findall(r"[^,.;:!?…]+[,.;:!?…]*", text)
    pieces = []
    for p in parts:
        p = p.strip()
        if not p: continue
        ws = p.split()
        while len(" ".join(ws)) > 42:
            cut = max(1, len(ws) // 2)
            pieces.append(" ".join(ws[:cut])); ws = ws[cut:]
        pieces.append(" ".join(ws))
    total_chars = sum(len(p) for p in pieces) or 1
    norm = lambda w: re.sub(r"[^\w]", "", w.lower())
    out, t, wi = [], 0.0, 0
    for p in pieces:
        s = t; e = t + dur * len(p) / total_chars
        first = norm(p.split()[0]) if p.split() else ""
        for j in range(wi, min(wi + 12, len(words))):   # cale le début sur la voix
            wt = norm(words[j][2])
            if first and wt and (wt == first or first.startswith(wt) or wt.startswith(first)):
                s = words[j][0]; wi = j + 1; break
        if out: s = max(s, out[-1][0] - start + 0.3)
        t = max(e, s + 0.3)
        out.append((start + s, start + t, p))
    for i in range(len(out) - 1):  # pas de trou entre deux morceaux
        out[i] = (out[i][0], out[i + 1][0], out[i][2])
    if out:
        out[-1] = (out[-1][0], start + dur + 0.2, out[-1][2])
    return out

SUB_FONT = _font(SANS_BOLD, 62)
def draw_sub(img, text):
    d = ImageDraw.Draw(img)
    words, lines, cur = text.split(), [], ""
    for w in words:
        tt = (cur + " " + w).strip()
        if d.textlength(tt, font=SUB_FONT) <= W - 150: cur = tt
        else: lines.append(cur); cur = w
    lines.append(cur)
    y = 300
    for ln in lines:
        x = (W - d.textlength(ln, font=SUB_FONT)) / 2
        d.text((x, y), ln, font=SUB_FONT, fill=(255, 255, 255), stroke_width=6, stroke_fill=(10, 10, 10))
        y += 78

# ------------------------------------------------------------------ rendu
def ease(x):
    x = min(max(x, 0), 1); return x * x * (3 - 2 * x)

class Scene:
    def __init__(self, cfg, start, dur, base):
        self.c, self.start, self.dur, self.base = cfg, start, dur, base

    def lowres(self, t, fi):
        c = self.c; kind = c.get("type", "image")
        p = (t - self.start) / self.dur
        if kind == "title":
            im = radial_bg((90, 16, 14), (12, 4, 4))
            d = ImageDraw.Draw(im)
            k = ease(p * 4)
            scp_logo(d, GW // 2, 96)
            lab = f"CLASSE {c.get('class', '').upper()}"
            f = pfont(7); tw = d.textlength(lab, font=f)
            d.rectangle((GW / 2 - tw / 2 - 4, 58, GW / 2 + tw / 2 + 3, 70), fill=(20, 8, 8), outline=(200, 50, 40))
            d.text((GW / 2, 64), lab, font=f, fill=(235, 235, 235), anchor="mm")
            ptext(d, (GW // 2, int(140 + (1 - k) * 20)), c["number"], 14, (240, 70, 50), shadow=(40, 0, 0))
            if c.get("nickname"):
                ptext(d, (GW // 2, 160), c["nickname"].upper(), 6, (200, 200, 200))
            return im
        if kind == "outro":
            im = radial_bg((40, 12, 12), (6, 2, 2))
            d = ImageDraw.Draw(im)
            scp_logo(d, GW // 2, 78)
            ptext(d, (GW // 2, 128), "ABONNE-TOI", 10, (240, 70, 50), shadow=(40, 0, 0))
            ptext(d, (GW // 2, 146), "1 SCP CHAQUE SOIR", 6, (230, 230, 230))
            ptext(d, (GW // 2, 158), "A 19H30", 8, (230, 230, 230))
            return im
        # --- scène image avec mouvement de caméra au pixel près
        base = self.base
        mx, my = base.width - GW, base.height - GH
        cam = c.get("camera", "up")
        e = ease(p)
        x, y = mx / 2, my / 2
        if cam == "up": y = my * (1 - e)
        elif cam == "down": y = my * e
        elif cam == "left": x = mx * (1 - e)
        elif cam == "right": x = mx * e
        sh = 0
        if cam == "shake" or (c.get("hit") and p < 0.15):
            sh = 2
        r = random.Random(fi)
        x = int(round(min(max(x + r.randint(-sh, sh), 0), mx)))
        y = int(round(min(max(y + r.randint(-sh, sh), 0), my)))
        im = base.crop((x, y, x + GW, y + GH))
        d = ImageDraw.Draw(im)
        # poussière qui flotte
        rr = random.Random(int(self.start * 100))
        for i in range(14):
            px = (rr.randint(0, GW) + int(t * 3 * (1 + i % 3))) % GW
            py = (rr.randint(0, GH) - int(t * 2 * (1 + i % 2))) % GH
            d.point((px, py), fill=(150, 150, 140) if c.get("tint") != "cctv" else (120, 200, 140))
        if c.get("tint") == "cctv":
            red = (220, 40, 40)
            for (ax, ay, dx, dy) in ((3, 3, 1, 1), (GW - 4, 3, -1, 1), (3, GH - 4, 1, -1), (GW - 4, GH - 4, -1, -1)):
                d.line((ax, ay, ax + 8 * dx, ay), fill=(120, 220, 150)); d.line((ax, ay, ax, ay + 8 * dy), fill=(120, 220, 150))
            if int(t * 2) % 2 == 0:
                d.rectangle((8, 8, 11, 11), fill=red)
        if c.get("big"):
            k = ease((t - self.start) / 0.35)
            ptext(d, (GW // 2, int(80 + (1 - k) * 8)), c["big"], 13, (240, 70, 50), shadow=(30, 0, 0))
        if c.get("ruler"):
            top, bot = 92, 200
            hh = int((bot - top) * ease((t - self.start) / 0.8))
            d.line((118, bot - hh, 118, bot), fill=(230, 60, 50))
            d.line((114, bot, 122, bot), fill=(230, 60, 50))
            if hh > 2: d.line((114, bot - hh, 122, bot - hh), fill=(230, 60, 50))
        if c.get("label"):
            f = pfont(6); lab = c["label"].upper(); tw = d.textlength(lab, font=f)
            d.rectangle((GW / 2 - tw / 2 - 3, 205, GW / 2 + tw / 2 + 2, 215), fill=(10, 10, 10), outline=(220, 60, 50))
            d.text((GW / 2, 210), lab, font=f, fill=(240, 240, 240), anchor="mm")
        return im

def build(ep_path, outdir):
    ep = json.load(open(ep_path, encoding="utf-8"))
    os.makedirs(outdir, exist_ok=True)
    tmp = os.path.join(outdir, "tmp"); os.makedirs(tmp, exist_ok=True)
    scenes_cfg = list(ep["scenes"])
    # 1) voix, scène par scène
    timeline, subs, t, voice_parts = [], [], 0.6, []
    for i, sc in enumerate(scenes_cfg):
        wav = os.path.join(tmp, f"v{i:02d}.wav")
        if sc.get("text"):
            d, words = speak(sc.get("say", sc["text"]), ep, wav, tmp)
            if sc.get("say"): words = []
        else:
            d, words = sc.get("hold", 1.5), []
        if not sc.get("text"):
            run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", str(d), wav])
        gap = sc.get("pause", 0.35)
        timeline.append((t, d + gap, sc))
        if sc.get("text"):
            subs += chunks_for(sc["text"], d, words, t)
        voice_parts.append((wav, t))
        t += d + gap
    total = t + 0.8
    # 2) images
    bases, last_fetch = [], 0
    for i, (st, du, sc) in enumerate(timeline):
        if sc.get("type", "image") != "image":
            bases.append(None); continue
        path = os.path.join(tmp, f"img{i:02d}.jpg")
        wait = 16 - (time.time() - last_fetch)
        if not DRY and wait > 0: time.sleep(wait)
        ok = fetch_image(sc["image"], sc.get("seed", 1000 + i), path)
        last_fetch = time.time()
        base = pixelate(path) if ok else fallback_bg(i, sc.get("tint"))
        bases.append(tinted(base, sc.get("tint")))
    scenes = [Scene(sc, st, du, b) for (st, du, sc), b in zip(timeline, bases)]
    # 3) audio : voix + musique + impacts
    hits = [st for st, du, sc in timeline if sc.get("hit") or sc.get("type") == "title"]
    music = os.path.join(tmp, "music.wav"); make_music(total, hits, music)
    inputs, filt = [], []
    for k, (wav, st) in enumerate(voice_parts):
        inputs += ["-i", wav]
        ms = int(st * 1000)
        filt.append(f"[{k}:a]adelay={ms}|{ms}[d{k}]")
    n = len(voice_parts)
    inputs += ["-i", music]
    filt.append("".join(f"[d{k}]" for k in range(n)) + f"amix=inputs={n}:normalize=0,apad=whole_dur={total},"
                f"loudnorm=I=-15:TP=-1.5:LRA=11,asplit=2[v][vk]")
    filt.append(f"[{n}:a]volume=0.9[m]")
    filt.append("[m][vk]sidechaincompress=threshold=0.04:ratio=5:attack=15:release=350[md]")
    filt.append(f"[v][md]amix=inputs=2:normalize=0:duration=first,atrim=0:{total},alimiter=limit=0.95[a]")
    audio = os.path.join(tmp, "audio.m4a")
    run(["ffmpeg", "-y", "-loglevel", "error"] + inputs + ["-filter_complex", ";".join(filt), "-map", "[a]",
         "-ac", "2", "-ar", str(SR), "-c:a", "aac", "-b:a", "192k", audio])
    # 4) vidéo image par image
    scan = np.ones((H, 1, 1), np.float32); scan[PX - 1::PX] = 0.86
    yy, xx = np.mgrid[0:H, 0:W]
    vign = np.clip(1.3 - np.sqrt(((xx - W / 2) / (W * .6)) ** 2 + ((yy - H / 2) / (H * .6)) ** 2) * 0.8, 0.25, 1)[..., None].astype(np.float32)
    shade = (scan * vign)
    vid = os.path.join(tmp, "video.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                          "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
    N = int(total * FPS)
    si = 0
    for fi in range(N):
        tt = fi / FPS
        while si + 1 < len(scenes) and tt >= scenes[si + 1].start: si += 1
        sc = scenes[si] if tt >= scenes[0].start else scenes[0]
        low = sc.lowres(max(tt, sc.start), fi)
        img = low.resize((W, H), Image.NEAREST)
        a = np.asarray(img).astype(np.float32) * shade
        flick = 0.94 + 0.06 * random.Random(fi * 13).random()
        a *= flick
        since = tt - sc.start
        if since < 0.12 and si > 0:   # flash de transition
            a = a * 0.4 + 255 * 0.6 * (1 - since / 0.12)
        if tt < 0.4: a *= tt / 0.4
        if tt > total - 1.0: a *= max(0, (total - tt) / 1.0)
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        for s0, s1, txt in subs:
            if s0 <= tt < s1:
                draw_sub(img, txt); break
        p.stdin.write(img.tobytes())
        if fi in (int(N * f) for f in (0.1, 0.3, 0.5, 0.7, 0.9)):
            img.resize((360, 640)).save(os.path.join(outdir, f"apercu_{fi:05d}.jpg"), quality=80)
    p.stdin.close(); assert p.wait() == 0
    final = os.path.join(outdir, f"{ep['number']}.mp4")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", audio, "-map", "0:v", "-map", "1:a",
         "-c", "copy", "-shortest", "-movflags", "+faststart", final])
    print(f"OK {final} ({total:.1f}s)")
    return final

if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
