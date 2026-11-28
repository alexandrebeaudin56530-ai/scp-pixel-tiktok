"""Rendu d'un épisode SCP en pixel art animé (format TikTok 1080x1920, 30 i/s).

Usage : python render/render.py episodes/096.json out/
DRY_RUN=1 : test sans réseau (voix muette).
"""
import asyncio, json, math, os, random, re, subprocess, sys, time, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine as E

W, H, FPS = 1080, 1920, 30
PX = 8
GW, GH = E.GW, E.GH
SR = 44100
DRY = os.environ.get("DRY_RUN") == "1"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _font(paths, size):
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


PIXEL_FONT = os.path.join(ROOT, "fonts", "PressStart2P.ttf")
SANS_BOLD = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
MONO_BOLD = ["/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"]


def pfont(size):
    return _font([PIXEL_FONT] + MONO_BOLD, size)


def run(cmd):
    subprocess.run(cmd, check=True)


def duration_of(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                capture_output=True, text=True, check=True).stdout.strip())


def read_wav(path):
    with wave.open(path) as w:
        n, ch, sw = w.getnframes(), w.getnchannels(), w.getsampwidth()
        a = np.frombuffer(w.readframes(n), np.int16).astype(np.float32) / 32768
    return a.reshape(-1, ch).mean(1) if ch > 1 else a


def write_wav(path, a):
    a = np.clip(a, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((a * 32000).astype(np.int16).tobytes())


def bandpass(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(x))


def reverb(x, secs=2.4, wet=0.35, seed=3):
    rng = np.random.default_rng(seed)
    n = int(secs * SR); tt = np.arange(n) / SR
    ir = rng.standard_normal(n) * np.exp(-tt * 3.2 / secs * 2.3)
    ir[:int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))
    ir /= np.sqrt((ir ** 2).sum())
    N = 1 << int(np.ceil(np.log2(len(x) + n)))
    y = np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N)[:len(x)]
    return x * (1 - wet) + y * wet * 3


# =================================================================== VOIX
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


# voix de chercheur : naturelle et posée, légère acoustique de pièce
VOICE_FX = ("highpass=f=70,equalizer=f=180:t=q:w=1:g=2,equalizer=f=3500:t=q:w=1:g=1.5,"
            "acompressor=threshold=-20dB:ratio=2.5:attack=5:release=90,aecho=0.8:0.35:22|41:0.07|0.035")


# voix chaude et proche : bas-médiums renforcés, aigus adoucis, compression douce, pas d'écho
WARM_FX = ("highpass=f=65,equalizer=f=140:t=q:w=1.2:g=3,equalizer=f=320:t=q:w=1:g=1.5,"
           "equalizer=f=6500:t=q:w=1:g=-2,acompressor=threshold=-21dB:ratio=2.5:attack=6:release=110")


def speak(text, ep, wav, whisper=False):
    if DRY:
        d = max(1.5, len(text) / 15)
        write_wav(wav, np.zeros(int(d * SR)))
        return d, []
    mp3 = wav[:-4] + ".mp3"
    for attempt in range(5):
        try:
            words = asyncio.run(_tts(text, ep.get("voice", "fr-FR-HenriNeural"), ep.get("rate", "-4%"),
                                     ep.get("pitch", "+0Hz"), mp3))
            break
        except Exception as e:
            print("TTS erreur, nouvel essai :", e); time.sleep(5 * (attempt + 1))
    else:
        raise RuntimeError("Edge TTS indisponible")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-af", VOICE_FX.format(sr=SR), "-ar", str(SR), "-ac", "1", wav])
    if whisper:
        v = read_wav(wav)
        env = np.convolve(np.abs(v), np.ones(int(0.02 * SR)) / int(0.02 * SR), "same")
        noise = bandpass(np.random.default_rng(1).standard_normal(len(v)), 1200, 7000)
        noise /= np.abs(noise).max() + 1e-9
        out = 0.45 * bandpass(v, 500, 9000) + 2.2 * noise * env
        write_wav(wav, reverb(out / (np.abs(out).max() + 1e-9) * 0.8, 1.6, 0.3))
    return duration_of(wav), words


# =================================================================== MUSIQUE ET BRUITAGES
def make_music(total, hits, seed=7):
    """Musique originale : ambiance sombre et mystérieuse, nappes électroniques, notes graves discrètes,
    tension progressive. Rien de joyeux, d'épique ni d'agressif."""
    n = int(total * SR); t = np.arange(n) / SR
    rng = np.random.default_rng(seed)
    prog = np.clip(t / total, 0, 1)                      # tension qui monte doucement
    out = 0.10 * np.sin(2 * np.pi * 41.2 * t) * (0.7 + 0.3 * np.sin(2 * np.pi * t / 11))
    chords = [(110, 130.8, 164.8), (87.3, 110, 130.8), (73.4, 87.3, 110), (82.4, 103.8, 123.5)]  # Am F Dm E
    seglen = 8.0
    for ci in range(int(total / seglen) + 2):
        ch = chords[ci % len(chords)]
        c0 = ci * seglen - 2; c1 = c0 + seglen + 4
        w = np.clip(np.minimum((t - c0) / 2, (c1 - t) / 2), 0, 1)
        idx = np.nonzero(w)[0]
        if not len(idx): continue
        tt = t[idx]; pad = np.zeros(len(idx))
        for f in ch:
            for det in (-0.5, 0.4):
                for h in (1, 2, 3, 4):
                    pad += np.sin(2 * np.pi * (f + det) * h * tt + rng.uniform(0, 6)) / (h * h)
        out[idx] += 0.012 * pad * w[idx] * (0.6 + 0.6 * prog[idx]) * (0.8 + 0.2 * np.sin(2 * np.pi * tt / 5))
    notes = [110, 82.4, 87.3, 130.8, 98, 73.4]           # notes graves discrètes, façon piano feutré
    k = 2.0
    while k < total - 2:
        f = notes[rng.integers(len(notes))]; s = int(k * SR); m = min(int(3.5 * SR), n - s)
        tt = np.arange(m) / SR
        tone = np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * 2 * f * tt) + 0.12 * np.sin(2 * np.pi * 3.01 * f * tt)
        out[s:s + m] += 0.05 * tone * np.exp(-tt * 1.3) * np.clip(tt / 0.01, 0, 1)
        k += rng.uniform(3.0, 5.5) * (1.1 - 0.4 * k / total)
    shimmer = np.clip((prog - 0.45) / 0.3, 0, 1)         # voile aigu dans la deuxième moitié
    out += 0.006 * shimmer * (np.sin(2 * np.pi * 1318.5 * t) + np.sin(2 * np.pi * 1396.9 * t)) * (0.5 + 0.5 * np.sin(2 * np.pi * t / 7))
    for kk in np.arange(total * 0.5, total - 2, 1.2):    # pulsation grave très douce
        s = int(kk * SR); m = int(0.25 * SR)
        if s + m >= n: continue
        tt = np.arange(m) / SR
        out[s:s + m] += 0.08 * prog[s] * np.sin(2 * np.pi * (52 - 30 * tt) * tt) * np.exp(-tt * 14)
    for h in hits:                                        # montée douce + impact feutré
        s0 = int(max(0, h - 1.6) * SR); s1 = int(h * SR)
        if s1 > s0:
            tt = np.arange(s1 - s0) / SR
            out[s0:s1] += 0.03 * bandpass(rng.standard_normal(s1 - s0), 300, 3500) * (tt / tt[-1]) ** 2
        m = int(2.0 * SR)
        if s1 + m < n:
            tt = np.arange(m) / SR
            out[s1:s1 + m] += 0.25 * np.sin(2 * np.pi * (46 - 10 * tt) * tt) * np.exp(-tt * 2.4)
    out *= np.clip((total - t) / 2.5, 0, 1) * np.clip(t / 1.5, 0, 1)
    return reverb(out, 3.2, 0.42)


def make_sfx(total, events, seed=11):
    n = int(total * SR); out = np.zeros(n); rng = np.random.default_rng(seed)
    for kind, st, du in events:
        s = int(st * SR); m = min(int(du * SR), n - s)
        if m <= 0: continue
        tt = np.arange(m) / SR
        if kind == "alarm":
            f = np.where((tt % 1.0) < 0.5, 620, 820)
            out[s:s + m] += 0.05 * np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.clip(tt / .2, 0, 1)
        elif kind == "scream":
            f = 520 + 160 * np.sin(2 * np.pi * 3.3 * tt) + 80 * rng.standard_normal(m).cumsum() / np.sqrt(m)
            sig = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5 + 0.5 * bandpass(rng.standard_normal(m), 900, 4000)
            out[s:s + m] += 0.07 * sig * np.sin(np.pi * np.clip(tt / du, 0, 1))
        elif kind == "steps":
            for k in np.arange(0, du, 0.18):
                a = int((st + k) * SR); b = a + int(0.05 * SR)
                if b < n: out[a:b] += 0.18 * np.exp(-np.arange(b - a) / SR * 80) * np.sin(2 * np.pi * 90 * np.arange(b - a) / SR)
        elif kind == "scrape":
            out[s:s + m] += 0.08 * bandpass(rng.standard_normal(m), 150, 1600) * np.sin(np.pi * tt / du)
        elif kind == "off":
            mm = min(int(0.3 * SR), n - s); t2 = np.arange(mm) / SR
            out[s:s + mm] += 0.3 * np.sin(2 * np.pi * 60 * t2) * np.exp(-t2 * 12) + 0.08 * rng.standard_normal(mm) * np.exp(-t2 * 30)
        elif kind == "buzz":
            out[s:s + m] += 0.012 * np.sign(np.sin(2 * np.pi * 100 * tt)) * (rng.random(m) > 0.3)
        elif kind == "step":
            mm = min(int(0.06 * SR), n - s); t2 = np.arange(mm) / SR
            out[s:s + mm] += du * (0.5 * np.sin(2 * np.pi * 110 * t2) * np.exp(-t2 * 70) + 0.4 * rng.standard_normal(mm) * np.exp(-t2 * 120))
        elif kind == "door":
            mm = min(int(1.2 * SR), n - s); t2 = np.arange(mm) / SR
            out[s:s + mm] += 0.35 * np.sin(2 * np.pi * (70 - 20 * t2) * t2) * np.exp(-t2 * 5) + 0.1 * bandpass(rng.standard_normal(mm), 200, 2500) * np.exp(-t2 * 9)
        elif kind == "static":
            out[s:s + m] += 0.012 * bandpass(rng.standard_normal(m), 2000, 9000) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.7 * tt))
        elif kind == "typing":
            for k in np.arange(0, du, 0.11):
                if rng.random() < 0.3: continue
                a = int((st + k + rng.uniform(0, .05)) * SR); b = a + int(0.02 * SR)
                if b < n: out[a:b] += 0.08 * rng.standard_normal(b - a) * np.exp(-np.arange(b - a) / SR * 200)
        elif kind == "hum":
            out[s:s + m] += 0.02 * (np.sin(2 * np.pi * 120 * tt) + 0.5 * np.sin(2 * np.pi * 240 * tt)) * np.clip(tt / .5, 0, 1)
        elif kind == "wind":
            out[s:s + m] += 0.05 * bandpass(rng.standard_normal(m), 200, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.2 * tt))
        elif kind == "tick":
            for k in np.arange(0, du, 1.0):
                a = int((st + k) * SR); b = a + int(0.015 * SR)
                if b < n: out[a:b] += 0.12 * np.sin(2 * np.pi * 3000 * np.arange(b - a) / SR) * np.exp(-np.arange(b - a) / SR * 300)
        elif kind == "tape":
            mm = min(int(0.25 * SR), n - s); t2 = np.arange(mm) / SR
            out[s:s + mm] += 0.25 * rng.standard_normal(mm) * np.exp(-t2 * 60) + 0.15 * np.sin(2 * np.pi * 900 * t2) * (t2 < .08)
        elif kind == "glitch":
            out[s:s + m] += 0.06 * np.sign(rng.standard_normal(m)) * (np.sin(2 * np.pi * 7 * tt) > 0)
    return reverb(out, 1.4, 0.25)



# =================================================================== NARRATION ET MUSIQUE EXTERNES (ElevenLabs)
def download(url, path):
    import urllib.request
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=120) as r: open(path, "wb").write(r.read())
            return path
        except Exception as e:
            print("Téléchargement erreur, nouvel essai :", e); time.sleep(5 * (attempt + 1))
    raise RuntimeError("téléchargement impossible : " + url[:80])


def _norm(w):
    import unicodedata
    w = unicodedata.normalize("NFD", w.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in w if unicodedata.category(c) != "Mn"))


def align_scenes(scenes, words):
    """Renvoie, pour chaque scène, l'indice du premier mot de la transcription qui lui correspond."""
    import difflib
    toks, owner = [], []
    for i, sc in enumerate(scenes):
        for w in sc.get("say", sc.get("text", "")).split():
            if _norm(w): toks.append(_norm(w)); owner.append(i)
    wt = [_norm(w[0]) for w in words]
    sm = difflib.SequenceMatcher(a=toks, b=wt, autojunk=False)
    amap = {}
    for a, b, n in sm.get_matching_blocks():
        for k in range(n): amap[a + k] = b + k
    firsts = []
    for i in range(len(scenes)):
        idx = [k for k, o in enumerate(owner) if o == i]
        hit = next((amap[k] for k in idx if k in amap), None)
        firsts.append(hit)
    # interpolation pour les scènes sans correspondance
    for i in range(len(firsts)):
        if firsts[i] is None:
            prev = next((firsts[j] for j in range(i - 1, -1, -1) if firsts[j] is not None), 0)
            firsts[i] = min(prev + 1, len(words) - 1)
    for i in range(1, len(firsts)): firsts[i] = max(firsts[i], firsts[i - 1] + 1)
    return firsts



def fluidify(src_wav, words, out_wav, tmp, max_comma=0.2, max_sentence=0.42, scp_speed=1.45):
    """Raccourcit les silences trop longs et accélère le mot « SCP ». Renvoie les nouveaux temps des mots."""
    a = read_wav(src_wav); n = len(a)
    pieces = []          # (début, fin, vitesse) en secondes dans l'audio d'origine
    cur = 0.0
    for i, (txt, s, e) in enumerate(words):
        nxt = words[i + 1][1] if i + 1 < len(words) else n / SR
        fast = re.match(r"^s\.?c\.?p\.?$", _norm(txt) and txt.lower().strip(",.") or "")
        if fast and scp_speed != 1.0:
            if s > cur: pieces.append((cur, s, 1.0))
            pieces.append((s, e, scp_speed)); cur = e
        gap = nxt - e
        maxgap = max_sentence if re.search(r"[.…:?!]$", txt) else max_comma
        if gap > maxgap:
            keep1 = e + maxgap * 0.5; keep2 = nxt - maxgap * 0.5
            pieces.append((cur, keep1, 1.0)); cur = keep2
    pieces.append((cur, n / SR, 1.0))
    out, tmap, t_out = [], [], 0.0
    for k, (s, e, rate) in enumerate(pieces):
        if e <= s: continue
        seg = a[int(s * SR):int(e * SR)]
        if rate != 1.0:
            pin, pout = os.path.join(tmp, f"seg{k}.wav"), os.path.join(tmp, f"seg{k}f.wav")
            write_wav(pin, seg)
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", pin, "-af", f"atempo={rate}", pout])
            seg = read_wav(pout)
        f = min(int(0.025 * SR), len(seg) // 2)          # fondus doux pour éviter les clics
        if f > 0:
            seg = seg.copy(); seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
        tmap.append((s, e, t_out, t_out + len(seg) / SR)); out.append(seg); t_out += len(seg) / SR
    write_wav(out_wav, np.concatenate(out))
    def remap(x):
        for s, e, o0, o1 in tmap:
            if s <= x <= e: return o0 + (x - s) / max(e - s, 1e-6) * (o1 - o0)
        best = min(tmap, key=lambda m: min(abs(x - m[0]), abs(x - m[1])))
        return best[2] if x < best[0] else best[3]
    return [(w, remap(s), remap(e)) for w, s, e in words]

def music_bed(path, total, hits):
    m = read_wav(path); n = int(total * SR)
    if len(m) < n: m = np.tile(m, int(np.ceil(n / len(m))) + 1)
    m = m[:n]; t = np.arange(n) / SR
    g = np.full(n, 0.8)
    for h in hits:     # légère montée aux moments forts, sans à-coups
        g += 0.35 * np.exp(-((t - h - 0.6) / 1.4) ** 2)
    g *= np.clip(t / 1.5, 0, 1) * np.clip((total - t) / 2.5, 0, 1)
    rng = np.random.default_rng(5); out = m * g
    for h in hits:     # impact grave discret synchronisé
        s = int(h * SR); k = int(1.8 * SR)
        if s + k < n:
            tt = np.arange(k) / SR
            out[s:s + k] += 0.22 * np.sin(2 * np.pi * (46 - 12 * tt) * tt) * np.exp(-tt * 2.6)
            s0 = max(0, s - int(1.2 * SR)); rr = s - s0
            if rr > 0: out[s0:s] += 0.03 * bandpass(rng.standard_normal(rr), 300, 4000) * (np.arange(rr) / rr) ** 2
    return out

# =================================================================== SOUS-TITRES
def chunks_for(text, dur, words, start):
    parts = re.findall(r"[^,.;:!?…]+[,.;:!?…]*", text)
    pieces = []
    for p in parts:
        p = p.strip()
        if not p: continue
        ws = p.split()
        SMALL = {"à", "a", "de", "d'", "le", "la", "les", "un", "une", "et", "en", "du", "des", "que", "qui", "se",
                 "sa", "son", "ses", "ce", "il", "elle", "ne", "sur", "dans", "pour", "par", "au", "aux", "plus", "te", "tu"}
        while len(" ".join(ws)) > 20 and len(ws) > 1:
            cut = max(1, len(ws) // 2)
            while cut < len(ws) - 1 and ws[cut - 1].lower().strip(",.") in SMALL: cut += 1
            pieces.append(" ".join(ws[:cut])); ws = ws[cut:]
        pieces.append(" ".join(ws))
    total_chars = sum(len(p) for p in pieces) or 1
    norm = lambda w: re.sub(r"[^\w]", "", w.lower())
    out, t, wi = [], 0.0, 0
    for p in pieces:
        s = t; e = t + dur * len(p) / total_chars
        first = norm(p.split()[0]) if p.split() else ""
        for j in range(wi, min(wi + 12, len(words))):
            wt = norm(words[j][2])
            if first and wt and (wt == first or first.startswith(wt) or wt.startswith(first)):
                s = words[j][0]; wi = j + 1; break
        if out: s = max(s, out[-1][0] - start + 0.3)
        t = max(e, s + 0.3)
        out.append((start + s, start + t, p))
    for i in range(len(out) - 1):
        out[i] = (out[i][0], out[i + 1][0], out[i][2])
    if out: out[-1] = (out[-1][0], start + dur + 0.2, out[-1][2])
    return out


CAPTION_FONT = os.path.join(ROOT, "fonts", "Anton.ttf")
SUB_FONT = _font([CAPTION_FONT] + SANS_BOLD, 92)
SUB_COLORS = [(235, 40, 40), (250, 214, 40)]


def draw_sub(img, text, idx=0):
    """Gros sous-titre centré en bas ; le dernier mot est coloré (rouge ou jaune en alternance)."""
    d = ImageDraw.Draw(img)
    words = text.split()
    lines, cur = [], []
    for w in words:
        if d.textlength(" ".join(cur + [w]), font=SUB_FONT) <= W - 120: cur.append(w)
        else: lines.append(cur); cur = [w]
    lines.append(cur)
    y = 1320 - (len(lines) - 1) * 110
    for li, ln in enumerate(lines):
        x = (W - d.textlength(" ".join(ln), font=SUB_FONT)) / 2
        for wi, w in enumerate(ln):
            last = li == len(lines) - 1 and wi == len(ln) - 1
            col = SUB_COLORS[idx % 2] if last and len(_norm(w)) >= 4 else (255, 255, 255)
            d.text((x, y), w, font=SUB_FONT, fill=col, stroke_width=7, stroke_fill=(0, 0, 0))
            x += d.textlength(w + " ", font=SUB_FONT)
        y += 110


def _old_draw_sub(img, text):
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


# =================================================================== ÉLÉMENTS D'INTERFACE PIXEL
def scp_logo(d, cx, cy, col=(200, 200, 200), arrow=(220, 60, 50), rot=0.0):
    R = 20
    d.ellipse((cx - R - 6, cy - R - 6, cx + R + 6, cy + R + 6), outline=col, width=2)
    d.rectangle((cx - 9, cy - R - 12, cx + 9, cy - R - 5), outline=col, width=2)
    d.ellipse((cx - R + 4, cy - R + 4, cx + R - 4, cy + R - 4), outline=col, width=2)
    for ang in (-90, 30, 150):
        a = math.radians(ang) + rot
        x1, y1 = cx + math.cos(a) * 3, cy + math.sin(a) * 3
        x2, y2 = cx + math.cos(a) * 13, cy + math.sin(a) * 13
        d.line((x1, y1, x2, y2), fill=arrow, width=2)
        for s in (-1, 1):
            b = a + math.pi + s * 0.6
            d.line((x2, y2, x2 + math.cos(b) * 5, y2 + math.sin(b) * 5), fill=arrow, width=2)


def ptext(d, xy, text, size, fill, shadow=(0, 0, 0), anchor="mm"):
    f = pfont(size); x, y = xy
    if shadow: d.text((x + 1, y + 1), text, font=f, fill=shadow, anchor=anchor)
    d.text((x, y), text, font=f, fill=fill, anchor=anchor)


def radial_bg(c_in, c_out, pulse=0.0):
    yy, xx = np.mgrid[0:GH, 0:GW]
    r = np.sqrt(((xx - GW / 2) / GW) ** 2 + ((yy - GH * 0.42) / GH) ** 2) * (2.2 - pulse)
    r = np.clip(r, 0, 1)[..., None]
    a = np.array(c_in) * (1 - r) + np.array(c_out) * r
    return Image.fromarray(((a // 6) * 6).astype(np.uint8))


def ease(x):
    x = min(max(x, 0), 1); return x * x * (3 - 2 * x)


def mixc(a, b, k):
    return tuple(int(a[i] * (1 - k) + b[i] * k) for i in range(3))


# =================================================================== SCÈNES
class Scene:
    def __init__(self, cfg, start, dur, ep, creature):
        self.c, self.start, self.dur, self.ep, self.cr = cfg, start, dur, ep, creature
        self.kind = cfg.get("type", "scene")
        if self.kind == "scene":
            self.ww = int(cfg.get("world", GW))
            fn = E.PLACES.get(cfg.get("place", "corridor"), E.bg_corridor)
            self.bg, self.lights = fn(self.ww, int(start * 10) + 3, cfg)
            if cfg.get("lights") == "off": self.lights = []

    # --- position de la caméra (bord gauche, en pixels du monde)
    def cam_x(self, p, actors_x):
        c = self.c.get("camera", {})
        if isinstance(c, str): c = {}
        maxx = self.ww - GW
        if "pan" in c:
            a, b = c["pan"]; return min(max(a + (b - a) * ease(p), 0), maxx)
        if "follow" in c and actors_x:
            return min(max(actors_x[c["follow"]] - GW / 2, 0), maxx)
        return maxx / 2

    def actor_state(self, a, p, t, nblack):
        x0 = a.get("x", 60); to = a.get("to", x0)
        delay = a.get("delay", 0.0); until = a.get("until", 1.0)
        q = min(max((p - delay) / max(until - delay, 1e-3), 0), 1)
        x = x0 + (to - x0) * q
        action = a.get("action", "idle")
        if "positions" in a:
            x = a["positions"][min(nblack, len(a["positions"]) - 1)]
        if "actions" in a:
            action = a["actions"][min(nblack, len(a["actions"]) - 1)]
        moving = to != x0 and 0 < q < 1
        if action in ("walk", "run", "flee", "crawl") and to != x0 and q >= 1:
            action = a.get("end", "idle")
        facing = a.get("facing", 1 if to >= x0 else -1)
        speed = {"walk": 9, "run": 17, "flee": 17, "crawl": 10}.get(action, 3)
        return x, action, t * speed, facing

    def lowres(self, t, fi):
        """Renvoie (image du monde basse résolution RGB, décalage caméra en pixels écran, calque UI RGBA)."""
        c = self.c; p = min(max((t - self.start) / self.dur, 0), 0.999); lt = t - self.start
        ui = Image.new("RGBA", (GW, GH), (0, 0, 0, 0)); ud = ImageDraw.Draw(ui)
        if self.kind == "radar":
            im = Image.new("RGB", (GW, GH), (6, 10, 8)); d = ImageDraw.Draw(im)
            cx, cy, R = GW // 2, 118, 52
            g1, g2 = (30, 110, 60), (16, 60, 34)
            d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(8, 22, 14), outline=g1, width=2)
            for rr in (R * 2 // 3, R // 3): d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=g2)
            d.line((cx - R, cy, cx + R, cy), fill=g2); d.line((cx, cy - R, cx, cy + R), fill=g2)
            ang = lt * 2.4
            for k in range(14):
                a = ang - k * 0.05; col = mixc((40, 200, 100), (8, 22, 14), k / 14)
                d.line((cx, cy, cx + math.cos(a) * R, cy + math.sin(a) * R), fill=col)
            ba = math.radians(c.get("blip_angle", -125)); bd = R * (0.85 - 0.55 * ease(p))
            bx, by = cx + math.cos(ba) * bd, cy + math.sin(ba) * bd
            if int(lt * 4) % 2 == 0 or p > 0.6: d.ellipse((bx - 2, by - 2, bx + 2, by + 2), fill=(230, 50, 50))
            ptext(d, (int(bx) + 3, int(by) - 5), c.get("number", ""), 5, (230, 60, 60), shadow=None, anchor="lm")
            d.ellipse((cx - 1, cy - 1, cx + 1, cy + 1), fill=(230, 230, 230))
            ptext(d, (cx, cy + 8), "TOI", 5, (230, 230, 230), shadow=None)
            if lt > 0.6: ptext(d, (GW // 2, 182), c.get("caption", "DISTANCE : SANS IMPORTANCE"), 5, (235, 235, 235), shadow=None)
            return im, 0, ui, []
        if self.kind == "title":
            im = radial_bg((96, 16, 14), (12, 4, 4), 0.15 * math.sin(lt * 4))
            d = ImageDraw.Draw(im)
            scp_logo(d, GW // 2, 100, rot=0.05 * math.sin(lt * 3))
            lab = f"CLASSE {c.get('class', '').upper()}"
            f = pfont(7); tw = d.textlength(lab, font=f)
            if lt > 0.3:
                d.rectangle((GW / 2 - tw / 2 - 4, 62, GW / 2 + tw / 2 + 3, 74), fill=(20, 8, 8), outline=(200, 50, 40))
                d.text((GW / 2, 68), lab, font=f, fill=(235, 235, 235), anchor="mm")
            num = c["number"]; shown = num[:max(0, int((lt - 0.5) * 12))]
            if c.get("glitch", True):
                rg = random.Random(int(lt * 15)); j = 3 if (lt < 1.2 or rg.random() < 0.15) else 1
                ptext(d, (GW // 2 - j, 146), shown, 14, (40, 120, 255), shadow=None)
                ptext(d, (GW // 2 + j, 146 + (j > 1)), shown, 14, (255, 220, 40), shadow=None)
            ptext(d, (GW // 2, 146), shown, 14, (240, 70, 50), shadow=(40, 0, 0))
            if c.get("header"): ptext(d, (GW // 2, 46), c["header"], 5, (210, 210, 210), shadow=None)
            if c.get("nickname") and lt > 1.2:
                ptext(d, (GW // 2, 166), c["nickname"].upper(), 6, (200, 200, 200))
            return im, 0, ui, []
        if self.kind == "outro":
            im = radial_bg((44, 12, 12), (6, 2, 2), 0.1 * math.sin(lt * 3))
            d = ImageDraw.Draw(im)
            scp_logo(d, GW // 2, 80, rot=lt * 0.6)
            ptext(d, (GW // 2, 130), "ABONNE-TOI", 10, (240, 70, 50), shadow=(40, 0, 0))
            ptext(d, (GW // 2, 148), "1 SCP CHAQUE SOIR", 6, (230, 230, 230))
            ptext(d, (GW // 2, 160), "A 19H30", 8, (230, 230, 230))
            return im, 0, ui, []
        if self.kind == "closeup":
            fn = E.PLACES.get(c.get("place", "void"), E.bg_void)
            im, _ = fn(GW, 5, c)
            d = ImageDraw.Draw(im); glow = []
            size = c.get("size", 46) * (1 + 0.15 * ease(p))
            self.cr.closeup(d, GW // 2, 128, size, c.get("action", "idle"), t, glow)
            arr = np.asarray(im).astype(np.float32)
            arr = E.lighting(arr, [(GW // 2, 70, 120, 0.9, False)] + glow, c.get("ambient", 0.45), t, fi)
            arr = E.tint(arr, c.get("tint"), t)
            self.overlay_ui(ud, lt, p)
            return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), 0, ui, []
        # --- scène animée
        blacks = c.get("blackouts", [])
        nblack = sum(1 for b in blacks if p >= b + 0.03)
        in_black = any(b <= p < b + 0.03 + 0.25 / self.dur for b in blacks)
        world = self.bg.copy(); d = ImageDraw.Draw(world)
        layer = Image.new("RGBA", (self.ww, GH), (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
        glow, xs = [], []
        self.cr_scale = 1
        for pr in c.get("props", []):
            E.draw_prop(ld, pr["kind"], pr.get("x", 60), pr.get("y", E.FLOOR), t, glow)
        for a in c.get("actors", []):
            x, action, ph, facing = self.actor_state(a, p, lt, nblack)
            xs.append(x)
            fy = a.get("y", E.FLOOR)
            if a.get("who", "scp") == "scp":
                self.cr.draw(ld, int(x), fy, action, ph, facing, lt, glow)
            else:
                glow += E.draw_human(ld, int(x), fy, a["who"], action, ph, facing, lt)
        world.paste(layer, (0, 0), E.outline(layer))
        world.paste(layer, (0, 0), layer)
        arr = np.asarray(world).astype(np.float32)
        lights = list(self.lights) + glow
        if c.get("lasers"):
            sweep = 100 + 40 * math.sin(lt * 1.3)
            for k in range(5):
                y = int(sweep + k * 14 - 20)
                arr[y:y + 1, :] = arr[y:y + 1, :] * 0.3 + np.array([255, 30, 30]) * 0.7
        ambient = c.get("ambient", 0.55)
        if c.get("lights") == "off": ambient = c.get("ambient", 0.38)
        arr = E.lighting(arr, lights, ambient, lt, fi, flicker=c.get("lights") != "steady")
        if c.get("alarm"):
            pulse = (math.sin(lt * 6) + 1) / 2
            arr = arr * np.array([1, 0.55 + 0.3 * (1 - pulse), 0.5 + 0.3 * (1 - pulse)], np.float32)
        arr = E.tint(arr, c.get("tint"), lt)
        if in_black: arr *= 0.04
        cam = self.cam_x(p, xs)
        self.overlay_ui(ud, lt, p, xs, cam)
        cc = c.get("camera", {})
        if c.get("focus"): fx = c["focus"][0]
        elif isinstance(cc, dict) and ("follow" in cc or "pan" in cc): fx = cam + GW / 2
        elif xs: fx = sum(xs) / len(xs)
        else: fx = self.ww / 2
        return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), int(round(cam * PX)), ui, (xs, fx)

    def overlay_ui(self, d, lt, p, xs=None, cam=0):
        c = self.c
        if c.get("header"):
            shown = c["header"][:max(0, int(lt * 26))]
            hs = 6 if len(c["header"]) * 6 <= GW - 8 else 5
            ptext(d, (GW // 2, 66), shown, hs, (225, 40, 40), shadow=None)
        if c.get("censor") and xs:
            a0 = (c.get("actors") or [{}])[0]; fc = a0.get("facing", 1)
            lean = int(self.cr.H * .12) if self.cr.P.get("posture") == "hunched" else 0
            hx = xs[0] - cam + fc * (lean + int(self.cr.head * .2)); top = E.FLOOR - self.cr.H - int(self.cr.head * .15)
            s = max(6, int(self.cr.head * 0.9))
            d.rectangle((hx - s // 2 - 1, top - 1, hx + s // 2 + 2, top + s + 1), fill=(0, 0, 0, 255))
        if c.get("tint") == "cctv":
            g = (120, 220, 150)
            for (ax, ay, dx, dy) in ((3, 64, 1, 1), (GW - 4, 64, -1, 1), (3, GH - 30, 1, -1), (GW - 4, GH - 30, -1, -1)):
                d.line((ax, ay, ax + 8 * dx, ay), fill=g); d.line((ax, ay, ax, ay + 8 * dy), fill=g)
            if int(lt * 2) % 2 == 0: d.rectangle((8, 69, 11, 72), fill=(220, 40, 40))
            ptext(d, (GW - 8, 70), f"CAM-0{1 + int(self.start) % 7}", 5, g, shadow=None, anchor="rm")
        if c.get("big"):
            k = ease(lt / 0.35)
            ptext(d, (GW // 2, int(80 + (1 - k) * 8)), c["big"], 13, (240, 70, 50), shadow=(30, 0, 0))
        if False:
            top, bot = E.FLOOR - self.cr.H, E.FLOOR
            rx = int(xs[0] - cam + self.cr.H * 0.3 + 8)
            hh = int((bot - top) * ease(lt / 0.8))
            col = (230, 60, 50, 255)
            d.line((rx, bot - hh, rx, bot), fill=col); d.line((rx - 3, bot, rx + 3, bot), fill=col)
            if hh > 2: d.line((rx - 3, bot - hh, rx + 3, bot - hh), fill=col)
        if c.get("label"):
            f = pfont(6); lab = c["label"].upper(); tw = d.textlength(lab, font=f)
            d.rectangle((GW / 2 - tw / 2 - 3, 200, GW / 2 + tw / 2 + 2, 210), fill=(10, 10, 10, 255), outline=(220, 60, 50, 255))
            d.text((GW / 2, 205), lab, font=f, fill=(240, 240, 240, 255), anchor="mm")


# =================================================================== CONSTRUCTION
def build(ep_path, outdir):
    ep = json.load(open(ep_path, encoding="utf-8"))
    os.makedirs(outdir, exist_ok=True)
    tmp = os.path.join(outdir, "tmp"); os.makedirs(tmp, exist_ok=True)
    creature = E.Creature(ep.get("creature", {}))
    timeline, subs, t, voice_parts = [], [], 0.6, []
    if ep.get("narration_url") or ep.get("tts") in ("edge_full", "gemini_full"):
        speed = ep.get("speed", 1.15 if ep.get("narration_url") else 1.0)
        nar0 = os.path.join(tmp, "narration0.wav"); nar1 = os.path.join(tmp, "narration1.wav")
        nar = os.path.join(tmp, "narration.wav")
        wl = ep.get("words")
        if ep.get("tts") == "gemini_full":
            # Gemini : toute la narration d'un seul bloc, puis minutage des mots par reconnaissance vocale
            from gemini_tts import synth
            full = " ".join(sc.get("say", sc.get("text", "")) for sc in ep["scenes"] if sc.get("text"))
            gw = os.path.join(tmp, "gemini.wav")
            synth(full, ep.get("voice", "Charon"), gw)
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", gw, "-af", ep.get("voice_fx", "highpass=f=60,acompressor=threshold=-22dB:ratio=2:attack=8:release=120"),
                 "-ar", str(SR), "-ac", "1", nar0])
            from faster_whisper import WhisperModel
            wm = WhisperModel(ep.get("whisper_model", "small"), device="cpu", compute_type="int8")
            w16 = os.path.join(tmp, "nar16k.wav")
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", nar0, "-ar", "16000", "-ac", "1", w16])
            audio16 = read_wav(w16).astype(np.float32)
            segs, _ = wm.transcribe(audio16, language="fr", word_timestamps=True, vad_filter=False)
            wl = [[w.word.strip(), w.start, w.end] for s in segs for w in s.words if _norm(w.word)]
            print(f"{len(wl)} mots minutés")
        elif ep.get("tts") == "edge_full":
            # toute la narration d'un seul bloc : intonation continue, aucune coupure entre les scènes
            full = " ".join(sc.get("say", sc.get("text", "")) for sc in ep["scenes"] if sc.get("text"))
            mp3 = os.path.join(tmp, "narration.mp3")
            for attempt in range(5):
                try:
                    wl = asyncio.run(_tts(full, ep.get("voice", "fr-FR-RemyMultilingualNeural"), ep.get("rate", "+0%"),
                                          ep.get("pitch", "-3Hz"), mp3)); break
                except Exception as e:
                    print("TTS erreur, nouvel essai :", e); time.sleep(5 * (attempt + 1))
            else:
                raise RuntimeError("Edge TTS indisponible")
            wl = [[w, a, b] for a, b, w in wl if _norm(w)]
            if not wl: raise RuntimeError("pas de minutage des mots (mettre edge-tts à jour)")
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-af", WARM_FX, "-ar", str(SR), "-ac", "1", nar0])
        else:
            raw = download(ep["narration_url"], os.path.join(tmp, "narration.mp3"))
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-ar", str(SR), "-ac", "1", nar0])
        if not wl and ep.get("words_url"):
            wl = json.load(open(download(ep["words_url"], os.path.join(tmp, "words.json")), encoding="utf-8"))
            if isinstance(wl, dict): wl = wl.get("words", wl.get("transcripts", [{}])[0].get("words", []))
            wl = [[w["text"], w["start"], w["end"]] for w in wl
                  if w.get("type", "word") == "word" and not w["text"].startswith("[") and _norm(w["text"])]
        if ep.get("fluidify", bool(ep.get("narration_url")) or ep.get("tts") == "gemini_full"):
            pa = ep.get("pauses", [0.32, 0.55])
            words0 = fluidify(nar0, [(w[0], w[1], w[2]) for w in wl], nar1, tmp, pa[0], pa[1],
                              ep.get("scp_speed", 1.45 if ep.get("narration_url") else 1.0))
        else:
            words0 = [(w[0], w[1], w[2]) for w in wl]; nar1 = nar0
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", nar1, "-af",
             f"atempo={speed},highpass=f=60,acompressor=threshold=-22dB:ratio=2:attack=8:release=120",
             "-ar", str(SR), "-ac", "1", nar])
        words = [(w[0], w[1] / speed, w[2] / speed) for w in words0]
        firsts = align_scenes(ep["scenes"], words)
        t0 = 0.6; vend = duration_of(nar)
        starts = [0.0] + [t0 + words[f][1] - 0.12 for f in firsts[1:]]
        ends = starts[1:] + [t0 + vend + 1.2]
        for i, sc in enumerate(ep["scenes"]):
            st, en = starts[i], ends[i]
            timeline.append((st, en - st, sc))
            w0 = firsts[i]; w1 = firsts[i + 1] if i + 1 < len(firsts) else len(words)
            sw = [(a - words[w0][1], b - words[w0][1], x) for x, a, b in words[w0:w1]]
            sp_end = words[w1 - 1][2] - words[w0][1]
            subs += chunks_for(sc.get("text", ""), sp_end, sw, t0 + words[w0][1])
        voice_parts.append((nar, t0))
        t = ends[-1] - 0.8
    else:
      for i, sc in enumerate(ep["scenes"]):
        wav = os.path.join(tmp, f"v{i:02d}.wav")
        if sc.get("text"):
            d, words = speak(sc.get("say", sc["text"]), ep, wav, sc.get("whisper", False))
            if sc.get("say") or sc.get("whisper"): words = []
        else:
            d, words = sc.get("hold", 1.5), []
            write_wav(wav, np.zeros(int(d * SR)))
        dur = d + sc.get("pause", 0.4)
        timeline.append((t, dur, sc))
        if sc.get("text"): subs += chunks_for(sc["text"], d, words, t)
        voice_parts.append((wav, t))
        t += dur
    total = t + 0.8
    scenes = [Scene(sc, st, du, ep, creature) for st, du, sc in timeline]
    # ---- audio
    hits, ev = [], []
    ev.append(("tape", 0.1, 0.3)); ev.append(("tape", total - 1.2, 0.3))
    for st, du, sc in timeline:
        if sc.get("hit") or sc.get("type") == "title": hits.append(st)
        for s in sc.get("sfx", []): ev.append((s, st, du))
        if sc.get("alarm"): ev.append(("alarm", st, du))
        for b in sc.get("blackouts", []): ev.append(("off", st + b * du, 0.3))
        kind = sc.get("type", "scene")
        if sc.get("lights") != "steady" and kind == "scene": ev.append(("buzz", st, du))
        if sc.get("tint") == "cctv": ev.append(("static", st, du))
        place = sc.get("place")
        if kind == "scene":
            if place == "cell": ev.append(("door", st + 0.1, 1.2))
            if place == "lab": ev.append(("typing", st, du))
            if place == "lasers": ev.append(("hum", st, du))
            if place == "forest": ev.append(("wind", st, du))
            if place == "bedroom": ev.append(("tick", st, du))
            for a in sc.get("actors", []):           # pas synchronisés avec la marche
                act = a.get("action", "idle")
                if act in ("walk", "run", "flee", "crawl") and a.get("to", a.get("x")) != a.get("x"):
                    speed = {"walk": 9, "run": 17, "flee": 17, "crawl": 10}[act]
                    t0 = st + a.get("delay", 0) * du; t1 = st + a.get("until", 1) * du
                    vol = 0.5 if a.get("who", "scp") == "scp" else 0.3
                    for k in np.arange(t0, t1, math.pi / speed): ev.append(("step", k, vol))
    if ep.get("music_url"):
        mraw = download(ep["music_url"], os.path.join(tmp, "music_src.mp3"))
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", mraw, "-ar", str(SR), "-ac", "1", os.path.join(tmp, "music_src.wav")])
        write_wav(os.path.join(tmp, "music.wav"), music_bed(os.path.join(tmp, "music_src.wav"), total, hits))
    else:
        write_wav(os.path.join(tmp, "music.wav"), make_music(total, hits) * 0.9)
    write_wav(os.path.join(tmp, "sfx.wav"), make_sfx(total, ev))
    voice = np.zeros(int(total * SR) + SR)
    for wav, st in voice_parts:
        v = read_wav(wav); s = int(st * SR); voice[s:s + len(v)] += v[:len(voice) - s]
    write_wav(os.path.join(tmp, "voice.wav"), voice[:int(total * SR)])
    audio = os.path.join(tmp, "audio.m4a")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(tmp, "voice.wav"), "-i", os.path.join(tmp, "music.wav"),
         "-i", os.path.join(tmp, "sfx.wav"), "-filter_complex",
         "[0:a]loudnorm=I=-15:TP=-1.5:LRA=11,asplit=2[v][vk];"
         "[1:a]volume=0.5[m];[m][vk]sidechaincompress=threshold=0.05:ratio=3:attack=60:release=700:knee=6[md];"
         "[2:a]volume=0.8[s];[v][md][s]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.95[a]",
         "-map", "[a]", "-ac", "2", "-ar", str(SR), "-c:a", "aac", "-b:a", "192k", audio])
    # ---- vidéo
    scan = np.ones((H, 1, 1), np.float32); scan[PX - 1::PX] = 0.88
    yy, xx = np.mgrid[0:H, 0:W]
    vign = np.clip(1.3 - np.sqrt(((xx - W / 2) / (W * .6)) ** 2 + ((yy - H / 2) / (H * .6)) ** 2) * 0.8, 0.3, 1)[..., None].astype(np.float32)
    shade = scan * vign
    vid = os.path.join(tmp, "video.mp4")
    pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                           "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
    N = int(total * FPS); si = 0
    marks = {int(N * f) for f in (0.08, 0.25, 0.42, 0.58, 0.75, 0.92)}
    for fi in range(N):
        tt = fi / FPS
        while si + 1 < len(scenes) and tt >= scenes[si + 1].start: si += 1
        sc = scenes[si]
        low, camx, ui, info = sc.lowres(max(tt, sc.start), fi)
        c = sc.c
        zoom = c.get("zoom", 1) if sc.kind == "scene" else 1
        big = low.resize((low.width * PX * zoom, GH * PX * zoom), Image.NEAREST)
        xs = info[0] if info else []
        if zoom > 1:
            fx = info[1] if info else low.width / 2
            fy = (c.get("focus") or [0, E.FLOOR - 30])[1]
            ox = int(min(max(fx * PX * zoom - W / 2, 0), big.width - W)); oy = int(min(max(fy * PX * zoom - H / 2, 0), big.height - H))
        else:
            ox, oy = min(camx, big.width - W), 0
        lt = tt - sc.start
        if c.get("shake") or (c.get("hit") and lt < 0.4):
            r = random.Random(fi); amp = 14 if c.get("shake") else int(20 * (1 - lt / 0.4))
            ox = min(max(ox + r.randint(-amp, amp), 0), big.width - W); oy = min(max(oy + r.randint(-amp, amp), 0), big.height - H)
        img = big.crop((ox, oy, ox + W, oy + H))
        uib = ui.resize((W, H), Image.NEAREST); img.paste(uib, (0, 0), uib)
        if c.get("ruler") and xs:
            dr = ImageDraw.Draw(img); s_ = PX * zoom; hh = ease(lt / 0.8)
            rx = (xs[0] + sc.cr.H * 0.45 + 6) * s_ - ox
            bot = E.FLOOR * s_ - oy; top = bot - sc.cr.H * s_ * hh
            dr.rectangle((rx - 3, top, rx + 3, bot), fill=(230, 60, 50))
            dr.rectangle((rx - 24, bot - 6, rx + 24, bot), fill=(230, 60, 50))
            if hh > .05: dr.rectangle((rx - 24, top, rx + 24, top + 6), fill=(230, 60, 50))
        a = np.asarray(img).astype(np.float32) * shade
        a *= 0.95 + 0.05 * random.Random(fi * 13).random()
        if c.get("hit") and lt < 0.08: a = a * 0.5 + 127
        if lt < 0.1 and si > 0 and not c.get("hit"):      # coupure glitch
            r = random.Random(fi)
            for _ in range(6):
                y0 = r.randint(0, H - 40); a[y0:y0 + 30] = np.roll(a[y0:y0 + 30], r.randint(-60, 60), axis=1)
        if tt < 0.4: a *= tt / 0.4
        if tt > total - 1.0: a *= max(0, (total - tt) / 1.0)
        for b in c.get("blinks", []):                      # paupières
            bt = sc.start + b * sc.dur
            if bt - 0.15 <= tt < bt + 0.35:
                k = ease((tt - bt + 0.15) / 0.15) if tt < bt else (1 if tt < bt + 0.15 else 1 - ease((tt - bt - 0.15) / 0.2))
                hh = int(H / 2 * k); a[:hh] = 0; a[H - hh:] = 0
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        for k_, (s0, s1, txt) in enumerate(subs):
            if s0 <= tt < s1: draw_sub(img, txt, k_); break
        pr.stdin.write(img.tobytes())
        if fi in marks: img.resize((360, 640)).save(os.path.join(outdir, f"apercu_{fi:05d}.jpg"), quality=82)
    pr.stdin.close(); assert pr.wait() == 0
    final = os.path.join(outdir, f"{ep['number']}.mp4")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", audio, "-map", "0:v", "-map", "1:a",
         "-c", "copy", "-shortest", "-movflags", "+faststart", final])
    print(f"OK {final} ({total:.1f}s)")
    return final


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
