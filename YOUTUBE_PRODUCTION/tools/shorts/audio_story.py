"""Audio for story_short.py Shorts: Kokoro narrator, original synthesised beds (audio_museum cue generators), SFX from the
Short's sfx() hook, ducking, two-pass loudnorm -14 LUFS with TP -3.0 in the WAV (the AAC in the MP4 then stays under
-1.5 dBTP). build(cfg, v) -> <PROJ>/10_Audio/mix/<PREFIX>_mix_v{v}.wav (reused if it exists, never overwritten).
cfg.BEDS: [(cue, start, end, gain, fade_in, fade_out)] with cue one of Z4 (tension) Z5 (curious) Z6 (warm) Z7 (bright)."""
import json
import os
import subprocess

import numpy as np
import soundfile as sf

import audio_lc as ALC
import story_short as E

A = ALC.A
SR = A.SR


def voice_line(i, trim):
    a, sr = sf.read(E.lpath(i))
    if a.ndim > 1:
        a = a.mean(1)
    a = a[int(trim * sr):]
    if sr != SR:
        x = np.arange(int(len(a) * SR / sr)) * sr / SR
        a = np.interp(x, np.arange(len(a)), a)
    return a / (np.max(np.abs(a)) + 1e-9) * 0.8


def build(cfg, v):
    E.use(cfg)
    mixd = os.path.join(cfg.PROJ, "10_Audio/mix")
    os.makedirs(mixd, exist_ok=True)
    out = os.path.join(mixd, f"{cfg.PREFIX}_mix_v{v}.wav")
    if os.path.exists(out):
        print("reuse", out)
        return out
    L, total = E.timeline()
    S = {s["name"]: s for s in E.shots()}
    N = int((total + 1.0) * SR)
    voice, music, sfx = np.zeros(N), np.zeros(N), np.zeros(N)
    for ln in L:
        if ln["i"] not in getattr(cfg, "SKIP", ()):
            A.add(voice, voice_line(ln["i"], ln["trim"]), ln["t0"])
    for cue, a, b, gain, fi, fo in cfg.beds(L, total):
        gen = getattr(A, f"cue_{cue}")
        m = A.norm(gen(b - a + 0.1)[:int((b - a) * SR)], 1.0)
        A.add(music, ALC.fades(m, fi, fo), a, gain)

    def ad(x, t, g):
        A.add(sfx, x, max(0.0, t), g)
    for name in list(S)[1:]:                     # a whoosh into every cut
        w = ALC.whoosh()
        ad(w, S[name]["t0"] - len(w) / SR + 0.04, 0.35)
    cfg.sfx(ad, S, L, E, A, ALC)

    env = np.convolve(np.abs(voice), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")
    duck = 1.0 - 0.5 * np.clip(env / 0.05, 0, 1)
    mix = voice + music * duck + sfx * 0.8
    pre = os.path.join(mixd, f"{cfg.PREFIX}_premix_v{v}.wav")
    if not os.path.exists(pre):
        sf.write(pre, (mix / (np.max(np.abs(mix)) + 1e-9) * 0.89).astype(np.float32), SR, subtype="PCM_16")
    pc = "acompressor=threshold=0.08:ratio=3:attack=5:release=150:makeup=2,alimiter=limit=0.4:level=false,"
    tgt = "loudnorm=I=-14:TP=-3.0:LRA=11"
    p = subprocess.run(["ffmpeg", "-hide_banner", "-i", pre, "-af", pc + tgt + ":print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = json.loads(p.stderr[p.stderr.rindex("{"):])
    af = (f"{tgt}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
          f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", pre, "-af", pc + af + ",aresample=48000",
                    "-ar", "48000", out], check=True)
    print(out)
    return out
