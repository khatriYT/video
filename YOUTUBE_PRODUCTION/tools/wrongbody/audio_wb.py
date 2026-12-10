"""Audio for Wrong Body S1E1: character voices (thoughts get a soft room echo), original synthesised music beds
(reusing our own cue generators from museum2d/audio_museum.py), synthesised SFX, ducking, loudness normalisation."""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../museum2d"))
os.environ.setdefault("EP", "airport")          # audio_museum needs an episode config at import; only its generators are used
import audio_museum as A                       # noqa: E402

PROJ = os.path.abspath(os.path.join(HERE, "../../01_PROJECTS/wrong_body_s1e1"))
SR = A.SR
MIXD = os.path.join(PROJ, "10_Audio/mix")
MOOD = {"tense": lambda d: A.cue_Z4(d), "warm": lambda d: A.cue_Z6(d), "sad": lambda d: A.cue_Z6(d, sad=True),
        "school": lambda d: A.cue_Z3(d), "rise": lambda d: A.cue_Z7(d)}


def _sizzle():
    n = A.noise(2.0)
    return A.bp(n, 3000, 9000) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 7 * A.t_(2.0)))) * 0.35


def _coin():
    return A.mx(A.metal_hit(2600, 0.4, 3), np.pad(A.metal_hit(3100, 0.4, 3), (int(0.12 * SR), 0))[:int(0.4 * SR)]) * 0.6


def _pencil():
    n = A.noise(1.4)
    return A.bp(n, 2500, 6000) * (np.sin(2 * np.pi * 5 * A.t_(1.4)) > 0) * 0.25


SFX = {"groan": lambda: A.SFX["groan"]() * 0.5, "sting": lambda: A.SFX["low sting"](), "boom": lambda: A.stinger(2.5) * 0.8,
       "footsteps": lambda: A.footsteps(2.0) * 0.6, "buzz": lambda: A.SFX["phone buzz"]() * 0.5,
       "paper": lambda: A.SFX["crinkle"]() * 0.6, "sizzle": _sizzle, "door": lambda: A.SFX["door slam"]() * 0.35,
       "knock": lambda: A.SFX["knock knock knock"]() * 0.7, "cute": lambda: A.SFX["soft shimmer"]() * 0.5,
       "school": lambda: A.SFX["kids shouting"]() * 0.25, "bell": lambda: A.SFX["announcement chime"]() * 0.4,
       "cash": _coin, "click": lambda: A.SFX["lamp click"](), "pencil": _pencil}


def load_voice(lid):
    a, sr = sf.read(os.path.join(PROJ, f"10_Audio/lines_v1/{lid}_v1.wav"))
    if a.ndim > 1:
        a = a.mean(1)
    if sr != SR:
        x = np.arange(int(len(a) * SR / sr)) * sr / SR
        a = np.interp(x, np.arange(len(a)), a)
    return a.astype(np.float64)


def thought(a):
    """Inner voice: slightly darker, with a short soft room echo."""
    y = A.lp(a, 7000) * 0.95
    for d, g in ((0.035, 0.22), (0.062, 0.15), (0.095, 0.09)):
        k = int(d * SR)
        y[k:] += a[:-k] * g
    return y


def build(s):
    N = int((s["total"] + 1) * SR)
    voice, music, sfx = np.zeros(N), np.zeros(N), np.zeros(N)
    for sc in s["scenes"]:
        for ln in sc["lines"]:
            a = load_voice(ln["id"])
            a = a / (np.max(np.abs(a)) + 1e-9) * 0.8
            if ln["mode"] == "t":
                a = thought(a) * 0.95
            A.add(voice, a, ln["t0"])
            if ln.get("sfx") in SFX:
                A.add(sfx, SFX[ln["sfx"]](), max(0, ln["t0"] - 0.15))
    # music segments: a scene with a mood starts a bed that runs to the next mood change
    segs, cur = [], None
    for sc in s["scenes"]:
        if sc.get("music"):
            if cur:
                cur[2] = sc["t0"]
                segs.append(cur)
            cur = [sc["music"], sc["t0"], None]
    cur[2] = s["total"]
    segs.append(cur)
    for mood, a, b in segs:
        d = b - a + 1.5
        m = MOOD[mood](d)
        m = m / (np.max(np.abs(m)) + 1e-9)
        fade = int(1.5 * SR)
        m[:fade] *= np.linspace(0, 1, fade)
        m[-fade:] *= np.linspace(1, 0, fade)
        A.add(music, m * 0.22, a)
    # duck music under voice (smoothed envelope)
    env = np.abs(voice)
    k = int(0.25 * SR)
    env = np.convolve(env, np.ones(k) / k, mode="same")
    duck = 1.0 - 0.55 * np.clip(env / 0.05, 0, 1)
    mix = voice + music * duck + sfx * 0.8
    os.makedirs(MIXD, exist_ok=True)
    pre = os.path.join(MIXD, "wb_premix_v1.wav")
    if not os.path.exists(pre):
        sf.write(pre, (mix / (np.max(np.abs(mix)) + 1e-9) * 0.89).astype(np.float32), SR, subtype="PCM_16")
    out = os.path.join(MIXD, "wb_mix_v2.wav")      # v2: compressor + limiter ahead of loudnorm (v1 stayed at -15.5 LUFS)
    pc = "acompressor=threshold=0.08:ratio=3:attack=5:release=150:makeup=2,alimiter=limit=0.7:level=false,"
    if not os.path.exists(out):
        p = subprocess.run(["ffmpeg", "-hide_banner", "-i", pre, "-af", pc + "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                            "-f", "null", "-"], capture_output=True, text=True)
        m = json.loads(p.stderr[p.stderr.rindex("{"):])
        af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
              f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", pre, "-af", pc + af + ",aresample=48000",
                        "-ar", "48000", out], check=True)
    print(out)
    return out


def final(s, v):
    import ep_wb
    lst = os.path.join(PROJ, "renders", f"wb_shots_v{v}.txt")
    with open(lst, "w") as f:
        for sc in s["scenes"]:
            for sh in sc["shots"]:
                f.write(f"file '{ep_wb.shot_path(sh)}'\n")
    mix = build(s)
    out = os.path.join(PROJ, "12_Exports", f"wrong_body_s1e1_UPLOAD_1080p_v{v}.mp4")
    if os.path.exists(out):
        raise SystemExit(f"{out} exists (never overwritten)")
    trim = os.environ.get("ATRIM", "-0.4")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", mix,
                    "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-crf", "19",
                    "-maxrate", "6500k", "-bufsize", "13M", "-g", "48", "-pix_fmt", "yuv420p", "-r", "24",
                    "-af", f"volume={trim}dB", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest",
                    "-movflags", "+faststart", out], check=True)
    print(out)
