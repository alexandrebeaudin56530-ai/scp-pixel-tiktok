"""Fabrique un épisode « Dans ce monde... » : voix Gemini, sous-titres mot à mot, plans calés sur la voix,
musique et bruitages générés, vidéo 1080x1920 30 i/s.

Usage : python3 danscemonde/build.py danscemonde/episodes/ep001.py out/dcm-001
Sans GEMINI_API_KEY (ou avec DRY_RUN=1) : voix remplacée par du silence de durée estimée (test local).
"""
import importlib.util, json, os, re, subprocess, sys, unicodedata, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "render"))
from core import W, H, FPS  # noqa: E402
from film import render_frame, subtitle_chunks, clean_words  # noqa: E402

SR = 48000
STYLE = ("Lis ce texte en français comme le narrateur d'une courte vidéo virale qui raconte une histoire dramatique : "
         "voix d'homme claire et captivante, débit rapide et énergique, ton intrigant et plein de suspense, "
         "phrases enchaînées sans aucune pause inutile, intensité qui monte jusqu'à la révélation finale, "
         "puis question finale posée directement au spectateur.\n\n")
VOICE_FX = "highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=6:release=100"


def run(cmd):
    subprocess.run(cmd, check=True)


def load_episode(path):
    spec = importlib.util.spec_from_file_location("episode", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in s if unicodedata.category(c) != "Mn"))


def read_wav(path):
    with wave.open(path) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768.0


def write_wav(path, a):
    a = np.clip(a, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((a * 32767).astype(np.int16).tobytes())


def plain(t):
    return t.replace("*", "")


# ---------------------------------------------------------------- voix + minutage
def narrate(ep, tmp):
    """-> (voix @SR, bornes [(début, fin)] par plan, mots [(début, fin, mot affiché, accent)])"""
    texts = [plain(getattr(p, "lu", None) or p.texte) for p in ep.PLANS]
    shown = [clean_words(p.texte) for p in ep.PLANS]
    if os.environ.get("DRY_RUN") or not os.environ.get("GEMINI_API_KEY"):
        segs, t = [], 0.0
        for tx in texts:
            d = max(1.0, len(tx) / 21.0)
            segs.append((t, t + d)); t += d + 0.08
        voice = np.zeros(int(t * SR), np.float32)
        wordtimes = None
    else:
        from gemini_tts import synth
        gw = os.path.join(tmp, "gemini.wav"); nar = os.path.join(tmp, "nar.wav"); n16 = os.path.join(tmp, "nar16.wav")
        synth(" ".join(texts), ep.META.get("voice", "Orus"), gw, style=ep.META.get("style", STYLE))
        with wave.open(gw) as w_:
            raw_dur = w_.getnframes() / w_.getframerate()
        fx = VOICE_FX
        if raw_dur > 57.0:   # la voix Gemini varie d'un jour à l'autre : on resserre un peu si elle dépasse
            tempo = min(1.18, raw_dur / 55.5)
            fx = f"atempo={tempo:.3f}," + fx
            print(f"voix {raw_dur:.1f} s -> accélérée x{tempo:.2f}")
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", gw, "-af", fx, "-ar", str(SR), "-ac", "1", nar])
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", nar, "-ar", "16000", "-ac", "1", n16])
        from faster_whisper import WhisperModel
        wm = WhisperModel("small", device="cpu", compute_type="int8")
        s16, _ = wm.transcribe(read_wav(n16), language="fr", word_timestamps=True, vad_filter=False)
        words = [(float(w.start), float(w.end), norm(w.word)) for s in s16 for w in s.words if norm(w.word)]
        voice = read_wav(nar)
        vend = len(voice) / SR
        lens = [len(norm(t)) for t in texts]
        total_txt = sum(lens)
        wl = [len(w[2]) for w in words]
        cum = np.cumsum([0] + wl) / max(1, sum(wl))
        bounds = [0.0]
        acc = 0
        idx = [0]
        prev = 0
        for i in range(len(texts) - 1):
            acc += lens[i]
            f = acc / total_txt
            k = int(np.searchsorted(cum, f))
            lo = prev + 1                                  # au moins un mot par plan
            hi = len(words) - (len(texts) - 1 - i)         # laisser un mot à chaque plan suivant
            best, bestscore = None, -1e9
            for j in range(max(lo, k - 3), min(hi, k + 4) + 1):
                if j < 1 or j >= len(words):
                    continue
                gap = words[j][0] - words[j - 1][1]
                score = gap * 4 - abs(cum[j] - f) * 20
                if score > bestscore:
                    best, bestscore = j, score
            j = best if best is not None else min(max(lo, k), hi)
            j = max(1, min(j, len(words) - 1))
            prev = j
            idx.append(j)
            bounds.append(float((words[j - 1][1] + words[j][0]) / 2))
        bounds.append(vend)
        idx.append(len(words))
        segs = [(bounds[i], bounds[i + 1]) for i in range(len(texts))]
        wordtimes = [words[idx[i]:idx[i + 1]] for i in range(len(texts))]
        durs = [b - a for a, b in segs]
        if min(durs) < 0.4 or max(durs) > 7.0 or len(words) < 0.6 * sum(len(w) for w in shown):
            # alignement douteux : découpage proportionnel à la longueur du texte
            print("alignement douteux, découpage proportionnel :", [round(d, 2) for d in durs])
            c = np.cumsum([0] + lens) / total_txt * vend
            segs = [(float(c[i]), float(c[i + 1])) for i in range(len(texts))]
            wordtimes = None
        print("minutage des plans :", [round(b, 2) for b in bounds])
    # mots affichés : ceux du texte écrit, posés sur les instants des mots reconnus
    out = []
    for i, ws in enumerate(shown):
        a, b = segs[i]
        n = len(ws)
        ref = wordtimes[i] if wordtimes else []
        for j, w in enumerate(ws):
            if ref:
                r0 = ref[min(len(ref) - 1, int(j * len(ref) / n))]
                r1 = ref[min(len(ref) - 1, int((j + 1) * len(ref) / n) - 1 if n > 1 else len(ref) - 1)]
                s, e = r0[0], max(r0[1], r1[1])
            else:
                s = a + (b - a) * j / n
                e = a + (b - a) * (j + 1) / n
            acc = w.startswith("*") or w.rstrip(".,!?;:").endswith("*")
            out.append((max(a, s), min(b, e), w.replace("*", ""), acc))
    return voice, segs, out


# ---------------------------------------------------------------- musique et bruitages
def synth_music(total, mood, seed=1):
    r = np.random.default_rng(seed)
    n = int(total * SR)
    t = np.arange(n) / SR
    roots = {"tension": [55.0, 51.91, 49.0, 51.91], "triste": [55.0, 43.65, 48.99, 41.2],
             "mystere": [46.25, 49.0, 43.65, 49.0], "espoir": [65.41, 49.0, 55.0, 43.65]}
    prog = roots.get(mood, roots["tension"])
    minor = mood != "espoir"
    out = np.zeros(n, np.float32)
    bar = 4.0
    for b in range(int(total / bar) + 1):
        f0 = prog[b % len(prog)]
        s, e = int(b * bar * SR), min(n, int((b + 1) * bar * SR + SR * 0.5))
        if s >= n:
            break
        tt = t[s:e] - b * bar
        env = np.clip(tt / 0.8, 0, 1) * np.clip((bar + 0.5 - tt) / 0.8, 0, 1)
        chord = [1, 1.189 if minor else 1.26, 1.498, 2.0]
        for k, m in enumerate(chord):
            for det in (-0.6, 0.6):
                ph = r.uniform(0, 6.28)
                out[s:e] += (0.05 / (k + 1)) * np.sin(2 * np.pi * (f0 * 2 * m + det) * tt + ph) * env
        out[s:e] += 0.09 * np.sin(2 * np.pi * f0 * tt) * env
    # pulsation (tic-tac grave) qui fait monter la tension
    bpm = 100
    for k in range(int(total * bpm / 60)):
        p = int(k * 60 / bpm * SR)
        L = int(0.09 * SR)
        if p + L >= n:
            break
        tt = np.arange(L) / SR
        out[p:p + L] += 0.12 * np.sin(2 * np.pi * (70 - 30 * tt / 0.09) * tt) * np.exp(-tt * 40) * (0.4 + 0.6 * k / (total * bpm / 60))
    return out


def sfx(kind, rng):
    L = int(0.9 * SR)
    t = np.arange(L) / SR
    if kind == "boum":
        y = np.sin(2 * np.pi * (60 * np.exp(-t * 3) + 30) * t) * np.exp(-t * 4.5) * 0.9
        y += rng.standard_normal(L) * np.exp(-t * 18) * 0.25
    elif kind == "whoosh":
        nz = rng.standard_normal(L)
        env = np.sin(np.pi * np.clip(t / 0.45, 0, 1)) ** 2
        y = np.convolve(nz, np.ones(18) / 18, "same") * env * 0.6
    elif kind == "ding":
        y = (np.sin(2 * np.pi * 1318 * t) + 0.5 * np.sin(2 * np.pi * 2637 * t)) * np.exp(-t * 5) * 0.35
    elif kind == "pop":
        y = np.sin(2 * np.pi * (500 + 900 * t) * t) * np.exp(-t * 30) * 0.5
    elif kind == "tic":
        y = np.zeros(L)
        for k in range(3):
            p = int(k * 0.3 * SR)
            y[p:p + 800] += np.sin(2 * np.pi * 2200 * t[:800]) * np.exp(-t[:800] * 120) * 0.4
    elif kind == "battement":
        y = np.zeros(L)
        for p0 in (0.0, 0.22):
            p = int(p0 * SR)
            tt = t[:int(0.2 * SR)]
            y[p:p + len(tt)] += np.sin(2 * np.pi * 52 * tt) * np.exp(-tt * 22) * 0.9
    elif kind == "glitch":
        y = np.sign(np.sin(2 * np.pi * 180 * t)) * (rng.random(L) > 0.4) * np.exp(-t * 6) * 0.25
    else:
        return np.zeros(1, np.float32)
    return y.astype(np.float32)


# ---------------------------------------------------------------- construction
def build(ep_path, outdir):
    ep = load_episode(ep_path)
    os.makedirs(outdir, exist_ok=True)
    tmp = os.path.join(outdir, "tmp"); os.makedirs(tmp, exist_ok=True)
    plans = ep.PLANS
    voice, segs, words = narrate(ep, tmp)
    lead = 0.15
    starts = [0.0] + [lead + segs[i][1] for i in range(len(plans) - 1)]
    total = lead + len(voice) / SR + 1.3
    total = round(total * FPS) / FPS
    durs = [(starts[i + 1] if i + 1 < len(plans) else total) - starts[i] for i in range(len(plans))]
    chunks = subtitle_chunks([(s + lead, e + lead, w, a) for (s, e, w, a) in words])
    print("durées des plans :", [round(d, 2) for d in durs], "total", round(total, 1))
    # audio
    n = int(total * SR) + SR
    vtrack = np.zeros(n, np.float32)
    p = int(lead * SR)
    vtrack[p:p + len(voice)] += voice
    music = synth_music(total + 1, ep.META.get("musique", "tension"), seed=len(ep_path))[:n]
    music = np.pad(music, (0, n - len(music)))
    env = np.convolve(np.abs(vtrack), np.ones(4800) / 4800, "same")
    duck = 1 - np.clip(env * 8, 0, 0.55)
    mix_ = vtrack + music * duck * 0.55
    rng = np.random.default_rng(3)
    for i, pl in enumerate(plans):
        if pl.sfx:
            s = sfx(pl.sfx, rng)
            q = int(starts[i] * SR)
            mix_[q:q + len(s)] += s[:max(0, n - q)] * 0.6
    fade = int(0.8 * SR)
    end = int(total * SR)
    mix_[end - fade:end] *= np.linspace(1, 0, fade)
    awav = os.path.join(tmp, "audio.wav")
    write_wav(awav, mix_[:end] * 0.9)
    # images
    silent = os.path.join(tmp, "video.mp4")
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                             "-pix_fmt", "yuv420p", "-an", silent], stdin=subprocess.PIPE)
    nframes = int(round(total * FPS))
    cur = 0
    for f in range(nframes):
        T = f / FPS
        while cur + 1 < len(plans) and T >= starts[cur + 1]:
            cur += 1
        img = render_frame(ep, plans[cur], cur, T - starts[cur], durs[cur], chunks, T, None)
        proc.stdin.write(img.tobytes())
        if f % 150 == 0:
            print(f"image {f}/{nframes}", flush=True)
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("rendu vidéo échoué")
    name = ep.META.get("file", "DansCeMonde.mp4")
    out = os.path.join(outdir, name)
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", awav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
         "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-shortest",
         "-movflags", "+faststart", out])
    # 6 aperçus répartis sur la vidéo
    for i in range(6):
        tt = total * (0.04 + 0.92 * i / 5)
        run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{tt:.2f}", "-i", out, "-frames:v", "1",
             "-vf", "scale=540:960", "-q:v", "3", os.path.join(outdir, f"apercu_{i + 1}.jpg")])
    open(os.path.join(outdir, "caption.txt"), "w", encoding="utf-8").write(ep.META["caption"])
    json.dump({"total": total, "plans": durs}, open(os.path.join(outdir, "timing.json"), "w"))
    print(f"vidéo : {out} ({total:.1f} s)")
    return out


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
