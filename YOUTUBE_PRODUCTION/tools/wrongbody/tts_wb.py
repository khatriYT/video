"""One wav per script line, one Kokoro voice per character. Skips existing files (never overwritten).
-> 01_PROJECTS/wrong_body_s1e1/10_Audio/lines_v1/L###_v1.wav + durations_v1.json"""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.join(HERE, "../../01_PROJECTS/wrong_body_s1e1")
VOICES = {"OWEN": ("am_michael", 1.0), "COLE": ("am_eric", 1.0), "MIA": ("af_sky", 0.92), "DANA": ("af_sarah", 0.95),
          "TREY": ("am_puck", 1.05), "HALE": ("bm_george", 0.95), "OSEI": ("am_onyx", 0.95), "RUTH": ("af_heart", 0.95)}
PITCH = {"MIA": 1.16}          # child voice: raise pitch, keep tempo
RESPELL = {"Osei": "Oh-say", "Panelly": "Panel-ee", "Ram--": "Ram.", "a.m.": "A M"}
out_dir = os.path.join(PROJ, "10_Audio/lines_v1")
os.makedirs(out_dir, exist_ok=True)
durf = os.path.join(out_dir, "durations_v1.json")
durs = json.load(open(durf)) if os.path.exists(durf) else {}
k = Kokoro("/home/user/kokoro/kokoro-v1.0.onnx", "/home/user/kokoro/voices-v1.0.bin")
script = json.load(open(os.path.join(PROJ, "wb_script_v1.json")))
n = 0
for sc in script["scenes"]:
    for ln in sc["lines"]:
        n += 1
        lid = f"L{n:03d}"
        out = os.path.join(out_dir, f"{lid}_v1.wav")
        if not os.path.exists(out):
            text = ln["text"]
            for a, b in RESPELL.items():
                text = text.replace(a, b)
            if not text.strip(" .?!"):
                sf.write(out, np.zeros(int(24000 * 1.2), np.float32), 24000)      # a silent beat ("...")
            else:
                voice, speed = VOICES[ln["who"]]
                audio, sr = k.create(text, voice=voice, speed=speed, lang="en-us")
                if ln["who"] in PITCH:
                    tmp = out + ".raw.wav"
                    sf.write(tmp, audio, sr)
                    p = PITCH[ln["who"]]
                    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-af",
                                    f"asetrate={sr}*{p},aresample={sr},atempo={1 / p:.4f}", out], check=True)
                    os.remove(tmp)
                else:
                    sf.write(out, audio, sr)
        info = sf.info(out)
        durs[lid] = round(info.frames / info.samplerate, 3)
        if n % 20 == 0:
            print(lid, flush=True)
            json.dump(durs, open(durf, "w"), indent=1)
json.dump(durs, open(durf, "w"), indent=1)
print("LINES", len(durs), "TOTAL", round(sum(durs.values()), 1))
