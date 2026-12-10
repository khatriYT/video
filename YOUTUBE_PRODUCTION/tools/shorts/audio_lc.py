"""Audio for the Short "The Lie Counter": Kokoro voices (inner narration gets a light room echo, spoken lines stay dry),
original synthesised music (our own cue generators from museum2d/audio_museum.py), synthesised SFX synced to the
counter events in lie_counter.py, ducking, two-pass loudnorm to -14 LUFS / TP -1.5 dBTP.
Called from lie_counter.py render: build(L, total, v) -> path of the final 48 kHz wav (never overwritten)."""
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

PROJ = os.path.abspath(os.path.join(HERE, "../../01_PROJECTS/short_lie_counter"))
SR = A.SR
MIXD = os.path.join(PROJ, "10_Audio/mix")


def load(i):
    a, sr = sf.read(os.path.join(PROJ, "10_Audio/lines_v1", f"L{i + 1:02d}_v1.wav"))
    if a.ndim > 1:
        a = a.mean(1)
    if sr != SR:
        x = np.arange(int(len(a) * SR / sr)) * sr / SR
        a = np.interp(x, np.arange(len(a)), a)
    return a.astype(np.float64)


def inner(a):
    """Inner narration: a touch darker with a short, light room echo (kept clear for phone speakers)."""
    y = A.lp(a, 8500)
    out = y.copy()
    for d, g in ((0.03, 0.13), (0.055, 0.08), (0.085, 0.04)):
        k = int(d * SR)
        out[k:] += y[:-k] * g
    return out


def fades(x, fi, fo):
    x = x.copy()
    a, b = int(fi * SR), int(fo * SR)
    if a:
        x[:a] *= np.linspace(0, 1, a)
    if b:
        x[-b:] *= np.linspace(1, 0, b)
    return x


def blip(f1=1320, f2=1760, d=0.07):
    """Counter +1: two quick bright tones with a click: reads as 'number went up' on a phone speaker."""
    t = A.t_(d)
    a = np.sin(2 * np.pi * f1 * t) * A.env(len(t), 0.002, 0.03)
    b = np.sin(2 * np.pi * f2 * t) * A.env(len(t), 0.002, 0.05)
    click = A.bp(A.noise(0.012), 2000, 8000) * 0.4
    return A.mx(click, np.concatenate([a, b]) * 0.5)


def whoosh(d=0.32):
    return A.riser(d) * 0.5


def lie_hit():
    """The mom's first lie: deep boom + glassy clang + a lower, 'wrong' counter tone."""
    t = A.t_(0.5)
    wrong = (np.sin(2 * np.pi * 622 * t) + 0.6 * np.sin(2 * np.pi * 880 * t)) * np.exp(-t * 6) * 0.35
    return A.mx(A.stinger(2.8) * 0.9, wrong)


def build(L, total, v):
    os.makedirs(MIXD, exist_ok=True)
    out = os.path.join(MIXD, f"lc_mix_v{v}.wav")
    if os.path.exists(out):
        print("reuse", out)
        return out
    N = int((total + 1.0) * SR)
    voice, music, sfx = np.zeros(N), np.zeros(N), np.zeros(N)
    for ln in L:
        a = load(ln["i"])
        a = a / (np.max(np.abs(a)) + 1e-9) * 0.8
        if ln["mode"] == "n":
            a = inner(a)
        A.add(voice, a, ln["t0"])

    tl = L[10]["t1"] + 0.15          # mom's counter 0 -> 1 (same constant as lie_counter.counter)
    tk = L[12]["t1"] + 0.1           # kid's counter 57 -> 58

    # ---- music: forward pluck bed for the montage, sad warmth in the kitchen, silence before the lie, warm after
    def bed(gen, a, b, gain, fi=0.4, fo=0.8):
        d = b - a
        m = A.norm(gen(d + 0.1)[:int(d * SR)], 1.0)
        A.add(music, fades(m, fi, fo), a, gain)
    bed(A.cue_Z3, 0.0, L[6]["t0"] + 0.15, 0.24, fi=0.05, fo=0.7)
    bed(lambda d: A.cue_Z6(d, sad=True), L[7]["t0"] - 0.4, L[10]["t0"] + 0.6, 0.26, fi=1.2, fo=1.2)
    bed(A.cue_Z6, tl + 1.0, total + 0.8, 0.26, fi=1.6, fo=1.8)

    # ---- SFX
    A.add(sfx, A.SFX["soft shimmer"](), 0.0, 1.4)                  # gold "0" pops in with the first word
    for i in (1, 2, 3, 4, 5):                                        # montage cuts
        w = whoosh()
        A.add(sfx, w, L[i]["t0"] - len(w) / SR + 0.04, 0.5)
    t0 = L[1]["t0"]                                                  # rule shot: counters tick up
    for base in (0.9, 1.7):
        for k in range(3):
            te = t0 + base + k * 1.6
            if te < L[1]["end"]:
                A.add(sfx, blip(1320 if base < 1 else 1175, 1760 if base < 1 else 1568), te, 0.45)
    A.add(sfx, blip(), L[2]["t0"] + 1.4, 0.6)                        # Jay 46 -> 47
    a, b = L[3]["t0"] + 1.0, L[3]["t1"]                              # principal: counter spins
    for k, te in enumerate(np.arange(a, b, 1 / 14)):
        A.add(sfx, A.tick(), te, 0.35 * (0.6 + 0.4 * k / max(1, (b - a) * 14)))
    A.add(sfx, blip(1568, 2093), b, 0.6)
    A.add(sfx, blip(), L[4]["t0"] + 1.2, 0.6)                        # sister 200
    A.add(sfx, A.SFX["soft shimmer"](), L[5]["t0"] + 0.9, 0.9)       # "But Mom? Zero."
    A.add(sfx, A.SFX["low sting"](), L[6]["t0"] - 0.05, 0.9)         # "Until tonight."
    w = whoosh()
    A.add(sfx, w, L[7]["t0"] - len(w) / SR + 0.04, 0.4)               # cut to the coins insert
    A.add(sfx, A.SFX["mug clink"]() if "mug clink" in A.SFX else A.metal_hit(2600, 0.3, 3), L[7]["t0"] + 0.3, 0.4)
    r = A.riser(1.1)                                                 # the lie
    A.add(sfx, r, tl - len(r) / SR, 0.35)
    A.add(sfx, lie_hit(), tl, 0.9)
    A.add(sfx, A.SFX["heartbeat"](), tl + 0.6, 0.5)
    A.add(sfx, blip(1175, 1568), tk, 0.55)                           # kid 57 -> 58
    A.add(sfx, A.SFX["soft shimmer"](), L[13]["t1"] + 0.3, 1.0)      # end card

    # ---- duck music under voice, sum, loudness
    env = np.convolve(np.abs(voice), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")
    duck = 1.0 - 0.5 * np.clip(env / 0.05, 0, 1)
    mix = voice + music * duck + sfx * 0.8
    pre = os.path.join(MIXD, f"lc_premix_v{v}.wav")
    if not os.path.exists(pre):
        sf.write(pre, (mix / (np.max(np.abs(mix)) + 1e-9) * 0.89).astype(np.float32), SR, subtype="PCM_16")
    pc = "acompressor=threshold=0.08:ratio=3:attack=5:release=150:makeup=2,alimiter=limit=0.7:level=false,"
    p = subprocess.run(["ffmpeg", "-hide_banner", "-i", pre, "-af", pc + "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True)
    m = json.loads(p.stderr[p.stderr.rindex("{"):])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", pre, "-af", pc + af + ",aresample=48000",
                    "-ar", "48000", out], check=True)
    print(out)
    return out


if __name__ == "__main__":          # audio only (preview): python3 audio_lc.py <v>
    sys.path.insert(0, HERE)
    import lie_counter as LC
    Ls, tot = LC.timeline()
    build(Ls, tot, int(sys.argv[1]) if len(sys.argv) > 1 else 1)
