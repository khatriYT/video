"""Narration, one wav per scene (Kokoro ONNX, voice am_fenrir). Skips existing files (versioned, never overwritten).
Writes 10_Audio/narration/S##_v1.wav and narration_durations_v1.json."""
import json
import os
import sys

import soundfile as sf
from kokoro_onnx import Kokoro

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.join(HERE, "../../01_PROJECTS/zombie_airport_s1e4")
VOICE, SPEED = "am_fenrir", 0.88
RESPELL = {"Mehran Karimi Nasseri": "Meh-ran Kah-ree-mee Nah-seh-ree", "Ines": "Ee-ness", "Duarte": "Doo-ar-tay", "ORcharD": "orchard", "Zoe": "Zo-ee"}
k = Kokoro("/home/user/kokoro/kokoro-v1.0.onnx", "/home/user/kokoro/voices-v1.0.bin")
out_dir = os.path.join(PROJ, "10_Audio/narration_v1")
durf = os.path.join(out_dir, "narration_durations_v1.json")
durs = json.load(open(durf)) if os.path.exists(durf) else {}
only = set(sys.argv[1:])
for s in json.load(open(os.path.join(PROJ, "airport_scenes_v1.json")))["scenes"]:
    if only and s["id"] not in only:
        continue
    out = os.path.join(out_dir, f"{s['id']}_v1.wav")
    if not os.path.exists(out):
        text = s["narration"]
        for a, b in RESPELL.items():
            text = text.replace(a, b)
        audio, sr = k.create(text, voice=VOICE, speed=SPEED, lang="en-us")
        sf.write(out, audio, sr)
    info = sf.info(out)
    durs[s["id"]] = round(info.frames / info.samplerate, 3)
    print(s["id"], durs[s["id"]], flush=True)
    json.dump(durs, open(durf, "w"), indent=1)
print("TOTAL", round(sum(durs.values()), 1))
