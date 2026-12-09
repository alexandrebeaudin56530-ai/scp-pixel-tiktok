"""Planche de contrôle rapide : une image au milieu de chaque plan (sans voix ni vidéo).
Usage : python3 danscemonde/planche.py danscemonde/episodes/epNNN.py /tmp/planche.jpg"""
import os, sys, time
os.environ["DRY_RUN"] = "1"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from build import load_episode, narrate, plain
from film import render_frame, subtitle_chunks

ep = load_episode(sys.argv[1])
voice, segs, words = narrate(ep, "/tmp")
chunks = subtitle_chunks(words)
thumbs = []
t0 = time.time()
for i, (pl, (a, b)) in enumerate(zip(ep.PLANS, segs)):
    t = (b - a) * 0.6
    img = render_frame(ep, pl, i, t, b - a, chunks, a + t, None)
    thumbs.append(img.resize((270, 480)))
print(f"{len(thumbs)} plans, {time.time() - t0:.1f} s")
cols = 6
rows = (len(thumbs) + cols - 1) // cols
sheet = Image.new("RGB", (270 * cols, 480 * rows), (20, 20, 20))
for i, im in enumerate(thumbs):
    sheet.paste(im, ((i % cols) * 270, (i // cols) * 480))
sheet.save(sys.argv[2], quality=88)
