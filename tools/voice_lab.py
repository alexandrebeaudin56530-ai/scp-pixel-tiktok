"""Génère la même phrase avec chaque voix française masculine d'Edge (et quelques variantes de hauteur),
pour comparer à une voix de référence. Les échantillons sont publiés en release « voice-lab »."""
import asyncio, os, subprocess, edge_tts

TEXT = ("Un seul regard sur son visage, même pendant une seconde, et il se mettra à ta recherche. "
        "Peu importe la distance. Peu importe où tu te caches.")
VOICES = ["fr-FR-RemyMultilingualNeural", "fr-FR-HenriNeural", "fr-CA-AntoineNeural", "fr-CA-ThierryNeural",
          "fr-CA-JeanNeural", "fr-BE-GerardNeural", "fr-CH-FabriceNeural"]
PITCHES = ["+0Hz", "-8Hz"]
os.makedirs("lab", exist_ok=True)

async def one(v, p):
    out = f"lab/{v}_{p.replace('+', 'p').replace('-', 'm')}.mp3"
    try:
        await edge_tts.Communicate(TEXT, v, rate="-4%", pitch=p).save(out); print("ok", out)
    except Exception as e:
        print("échec", v, p, e)

async def main():
    for v in VOICES:
        for p in PITCHES:
            await one(v, p)

asyncio.run(main())
files = sorted(f"lab/{f}" for f in os.listdir("lab"))
subprocess.run(["gh", "release", "delete", "voice-lab", "--yes", "--cleanup-tag"], capture_output=True)
subprocess.run(["gh", "release", "create", "voice-lab", *files, "--title", "Voice lab", "--notes", TEXT], check=True)
