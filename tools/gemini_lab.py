import os, subprocess, sys, time
sys.path.insert(0, "render")
from gemini_tts import synth
TEXT = ("Un seul regard sur son visage, même pendant une seconde, et il se mettra à te chercher. "
        "Peu importe la distance, peu importe où tu te caches. Voici S.C.P. zéro neuf six, "
        "un objet de classe Euclide que la Fondation surnomme le Timide.")
VOICES = ["Charon", "Enceladus", "Algenib", "Algieba", "Iapetus"]
os.makedirs("lab", exist_ok=True); files = []
for i, v in enumerate(VOICES):
    w = f"lab/{i+1}_{v}.wav"
    try:
        synth(TEXT, v, w)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", w, "-b:a", "160k", w[:-4] + ".mp3"], check=True)
        files.append(w[:-4] + ".mp3")
    except Exception as e:
        print("échec", v, e)
    time.sleep(25)
subprocess.run(["gh", "release", "delete", "gemini-lab", "--yes", "--cleanup-tag"], capture_output=True)
if files:
    subprocess.run(["gh", "release", "create", "gemini-lab", *files, "--title", "Gemini lab", "--notes", TEXT], check=True)
else:
    sys.exit("aucune voix générée")
