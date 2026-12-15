"""Audio for "The Boy Who Forgot His Drink" Short (Popsicle origin): Kokoro narrator, original synthesised beds
(audio_museum cue generators), SFX synced to popsicle_short.py beats, ducking, two-pass loudnorm -14 LUFS.
TP target -3.0 in the WAV so the AAC in the MP4 stays under -1.5 dBTP.
build(v) -> 10_Audio/mix/pop_mix_v{v}.wav (reused if it exists, never overwritten)."""
import json
import os
import subprocess

import numpy as np
import soundfile as sf

import audio_lc as ALC
import popsicle_short as M
from audio_hw import scratch

A = ALC.A
SR = A.SR
MIXD = os.path.join(M.PROJ, "10_Audio/mix")


def voice_line(i, trim):
    a, sr = sf.read(M.lpath(i))
    if a.ndim > 1:
        a = a.mean(1)
    a = a[int(trim * sr):]
    if sr != SR:
        x = np.arange(int(len(a) * SR / sr)) * sr / SR
        a = np.interp(x, np.arange(len(a)), a)
    return a / (np.max(np.abs(a)) + 1e-9) * 0.8


def build(v):
    os.makedirs(MIXD, exist_ok=True)
    out = os.path.join(MIXD, f"pop_mix_v{v}.wav")
    if os.path.exists(out):
        print("reuse", out)
        return out
    L, total = M.timeline()
    S = {s["name"]: s for s in M.shots()}
    wt = M.wt
    N = int((total + 1.0) * SR)
    voice, music, sfx = np.zeros(N), np.zeros(N), np.zeros(N)
    for ln in L:
        A.add(voice, voice_line(ln["i"], ln["trim"]), ln["t0"])

    def bed(gen, a, b, gain, fi=0.4, fo=0.8):
        m = A.norm(gen(b - a + 0.1)[:int((b - a) * SR)], 1.0)
        A.add(music, ALC.fades(m, fi, fo), a, gain)
    bed(A.cue_Z5, 0.0, L[3]["t0"] + 0.1, 0.24, fi=0.05, fo=0.6)                 # curious
    bed(A.cue_Z4, L[3]["t0"] - 0.2, L[6]["t0"] + 0.1, 0.26, fi=0.5, fo=0.3)     # the cold night
    bed(A.cue_Z7, L[6]["t0"], L[12]["t1"] + 0.3, 0.24, fi=0.2, fo=0.8)          # bright: name, park, reveal
    bed(A.cue_Z6, L[12]["t1"] - 0.2, total + 0.8, 0.24, fi=0.8, fo=1.8)         # warm ending

    ad = lambda x, t, g: A.add(sfx, x, t, g)  # noqa: E731
    ad(A.SFX["rewind whoosh"](), 0.0, 0.45)
    for name in ("hook_cup", "intro", "stir", "forgot", "night", "frozen", "pull", "grin", "epsicle", "park",
                 "patent", "kids", "popsname", "sold", "end"):
        w = ALC.whoosh()
        ad(w, S[name]["t0"] - len(w) / SR + 0.04, 0.4)
    st = S["stir"]
    ad(scratch(st["t1"] - st["t0"] - 0.4, 900, 3500, 3), st["t0"] + 0.2, 0.35)    # spoon / stick swirl
    ad(A.footsteps(1.6, rate=3.0), S["forgot"]["t0"] + 0.6, 0.35)
    for k in range(3):
        ad(A.SFX["clock tick x2"](), S["night"]["t0"] + 0.1 + 0.9 * k, 0.5)
    ad(A.SFX["clock tick x2"](), 1.4, 0.35)                                        # hook night insert
    ad(A.SFX["soft shimmer"](), S["frozen"]["t0"] + 0.2, 0.7)
    ad(A.SFX["stamp"](), wt(4, "frozen"), 0.9)
    r = A.riser(0.8)
    ad(r, S["pull"]["t0"] + 0.1, 0.25)
    ad(ALC.blip(880, 1320), wt(6, "epsicle"), 0.55)
    ad(ALC.blip(1100, 1500), wt(6, "epperson"), 0.45)
    ad(ALC.blip(1320, 1760), wt(6, "icicle"), 0.45)
    ad(A.SFX["title hit"](), S["park"]["t0"] + 0.05, 0.5)
    ad(A.SFX["crinkle"](), S["patent"]["t0"] + 0.1, 0.5)
    ad(A.SFX["stamp"](), L[8]["t0"] + 0.55, 0.9)
    for k in range(3):
        ad(ALC.blip(1320 + 220 * k, 1760 + 260 * k), L[11]["t0"] + 0.15 * k, 0.5)
    ad(A.SFX["heroic sting"](), L[11]["t0"] - 0.02, 0.7)
    ad(A.SFX["soft shimmer"](), L[11]["t0"] + 0.3, 0.6)
    ad(A.SFX["title hit"](), S["sold"]["t0"] + 0.05, 0.5)
    ad(A.SFX["soft shimmer"](), L[13]["t1"] + 0.3, 1.0)

    env = np.convolve(np.abs(voice), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")
    duck = 1.0 - 0.5 * np.clip(env / 0.05, 0, 1)
    mix = voice + music * duck + sfx * 0.8
    pre = os.path.join(MIXD, f"pop_premix_v{v}.wav")
    if not os.path.exists(pre):
        sf.write(pre, (mix / (np.max(np.abs(mix)) + 1e-9) * 0.89).astype(np.float32), SR, subtype="PCM_16")
    pc = "acompressor=threshold=0.08:ratio=3:attack=5:release=150:makeup=2,alimiter=limit=" + os.environ.get("POP_LIM", "0.6") + ":level=false,"
    tgt = "loudnorm=I=-14:TP=-3.0:LRA=11"
    p = subprocess.run(["ffmpeg", "-hide_banner", "-i", pre, "-af", pc + tgt + ":print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True)
    m = json.loads(p.stderr[p.stderr.rindex("{"):])
    af = (f"{tgt}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
          f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=" + os.environ.get("POP_LIN", "true"))
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", pre, "-af", pc + af + ",aresample=48000",
                    "-ar", "48000", out], check=True)
    print(out)
    return out


if __name__ == "__main__":
    import sys
    build(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
