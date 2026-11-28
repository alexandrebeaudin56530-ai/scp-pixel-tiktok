"""Rend chaque épisode qui n'a pas encore de release GitHub, puis publie la vidéo en release.

Le lien public de la vidéo est ensuite :
https://github.com/<owner>/<repo>/releases/download/<tag>/<SCP-XXX>.mp4
"""
import glob, json, os, subprocess, sys

sys.path.insert(0, os.path.dirname(__file__))
from render import build

only = os.environ.get("EPISODE", "").strip()
files = sorted(glob.glob("episodes/*.json"))
if only:
    files = [f for f in files if os.path.basename(f).startswith(only)]

for f in files:
    ep = json.load(open(f, encoding="utf-8"))
    tag = "ep-" + os.path.splitext(os.path.basename(f))[0] + (f"-r{ep['rev']}" if ep.get("rev") else "")
    exists = subprocess.run(["gh", "release", "view", tag], capture_output=True).returncode == 0
    if exists and not os.environ.get("FORCE"):
        print("déjà rendu :", tag); continue
    out = f"out/{tag}"
    video = build(f, out)
    notes = os.path.join(out, "caption.txt")
    open(notes, "w", encoding="utf-8").write(ep.get("caption", ep["number"]))
    if exists:
        subprocess.run(["gh", "release", "delete", tag, "--yes", "--cleanup-tag"], check=True)
    apercus = sorted(glob.glob(os.path.join(out, "apercu_*.jpg")))
    subprocess.run(["gh", "release", "create", tag, video, *apercus, "--title", ep["number"],
                    "--notes-file", notes], check=True)
    print("publié :", tag)
