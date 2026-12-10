"""Museum S1E1 audio: original music cues (Z1-Z9), synthesised SFX, narration placement, ducking, captions.
Everything is generated here with numpy (original work, no samples, no third-party music).

python3 audio_museum.py all      -> 10_Audio/mix/museum_{music,sfx,narration,mix}_v1.wav + 12_Exports/*.srt
"""
import json
import math
import os
import re

import numpy as np
try:
    import soundfile as sf
except ImportError:  # no soundfile installed: stdlib PCM fallback
    import wavio as sf

HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.environ.get("EP", "museum")
_CFG = {"museum": ("zombie_museum_s1e1", "museum_scenes_timed_v2.json", "museum"),
        "castle": ("zombie_castle_s1e2", "castle_scenes_timed_v1.json", "castle"),
        "mall": ("zombie_mall_s1e3", "mall_scenes_timed_v2.json", "mall"),
        "airport": ("zombie_airport_s1e4", "airport_scenes_timed_v1.json", "airport")}[EP]
PROJ = os.path.join(HERE, "../../01_PROJECTS", _CFG[0])
PFX = _CFG[2]
SR = 48000
TIMED = json.load(open(os.path.join(PROJ, _CFG[1])))
SC = {s["id"]: s for s in TIMED["scenes"]}
TOTAL = TIMED["total_s"]
rng = np.random.default_rng(7)


# ================================================================ dsp helpers
def t_(d):
    return np.arange(int(d * SR)) / SR


def env(n, a=0.01, r=0.2):
    e = np.ones(n)
    na, nr = min(n, int(a * SR)), min(n, int(r * SR))
    if na:
        e[:na] = np.linspace(0, 1, na)
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


def lp(x, cutoff):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / cutoff) ** 4)
    return np.fft.irfft(X, len(x))


def bp(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= (1 / (1 + (lo / np.maximum(f, 1)) ** 4)) * (1 / (1 + (f / hi) ** 4))
    return np.fft.irfft(X, len(x))


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def noise(d):
    return rng.standard_normal(int(d * SR))


def mx(*xs):
    """Sum signals of different lengths (zero-padded to the longest)."""
    n = max(len(x) for x in xs)
    out = np.zeros(n)
    for x in xs:
        out[:len(x)] += x
    return out


def mxg(gen):
    return mx(*list(gen))


def norm(x, peak=0.9):
    return x / (np.max(np.abs(x)) + 1e-9) * peak


def add(buf, x, t0, gain=1.0):
    i = int(t0 * SR)
    if i >= len(buf) or i + len(x) <= 0:
        return
    if i < 0:
        x, i = x[-i:], 0
    n = min(len(x), len(buf) - i)
    buf[i:i + n] += x[:n] * gain


# ================================================================ instruments
def saw(f, t, n=10):
    return sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, n + 1))


def pad(midis, d, bright=0.4, att=0.8, rel=1.0):
    t = t_(d)
    x = np.zeros_like(t)
    for m in midis:
        for det in (-0.08, 0.0, 0.07):
            x += saw(hz(m + det), t, 6) * 0.3
    x = lp(x, 400 + 2200 * bright)
    return x * env(len(t), att, rel) / max(1, len(midis))


def pluck(m, d=1.2, bright=0.6):
    f = hz(m)
    t = t_(d)
    x = sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (3 + k * (4 - 3 * bright))) / k ** (1.4 - 0.5 * bright)
            for k in range(1, 9))
    return x * env(len(t), 0.003, 0.05)


def piano(m, d=2.0):
    f = hz(m)
    t = t_(d)
    x = sum(np.sin(2 * np.pi * f * k * t * (1 + 0.0004 * k * k)) * np.exp(-t * (1.2 + k * 0.9)) / k ** 1.2
            for k in range(1, 10))
    return x * env(len(t), 0.002, 0.3)


def kick(d=0.5):
    t = t_(d)
    f = 45 + 90 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)


def snare(d=0.25):
    t = t_(d)
    return (bp(noise(d), 1200, 7000) * 0.7 + np.sin(2 * np.pi * 190 * t) * 0.5) * np.exp(-t * 18)


def hat(d=0.06):
    t = t_(d)
    return bp(noise(d), 7000, 15000) * np.exp(-t * 60)


def taiko(d=1.2):
    t = t_(d)
    f = 60 + 40 * np.exp(-t * 12)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) + lp(noise(d), 300) * 0.3 * np.exp(-t * 20)) * np.exp(-t * 3.5)


def drone(m, d, wob=0.15):
    t = t_(d)
    x = np.zeros_like(t)
    for det, a in ((0, 1.0), (0.13, 0.6), (-0.11, 0.6), (12, 0.25), (7.02, 0.2)):
        x += np.sin(2 * np.pi * hz(m + det) * t + 2 * np.sin(2 * np.pi * 0.1 * t)) * a
    x *= 0.75 + 0.25 * np.sin(2 * np.pi * wob * t)
    x += lp(noise(d), 200) * 0.15
    return x * env(len(t), 1.5, 1.5)


def stinger(d=2.5):
    """Re-hook / title hit: boom + metallic clang + dissonant string scrape."""
    t = t_(d)
    boom = taiko(d) * 1.4
    clang = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * 3) for f in (523, 739, 1109, 1567)) * 0.15
    strings = sum(np.sin(2 * np.pi * hz(m) * t * (1 + 0.004 * np.sin(2 * np.pi * 6 * t))) for m in (69, 70, 75, 76))
    strings = lp(strings, 3000) * np.exp(-t * 1.5) * 0.2
    return boom + clang + strings


def riser(d=1.5):
    t = t_(d)
    x = noise(d)
    out = np.zeros_like(t)
    for i, (lo, hi) in enumerate(((300, 900), (900, 2500), (2500, 7000))):
        seg = bp(x, lo, hi)
        w = np.clip((t / d) * 3 - i, 0, 1)
        out += seg * w
    return out * (t / d) ** 2


# ================================================================ music cues (A minor family, 1 shared motif)
MOTIF = [57, 60, 64, 62, 60, 59, 57]   # A C E D C B A


def cue_Z1(d):        # dread drone
    x = drone(33, d) * 0.9 + drone(40, d, 0.07) * 0.35
    t = t_(d)
    x += lp(noise(d), 900) * (0.05 + 0.05 * np.sin(2 * np.pi * 0.25 * t)) * 0.6
    for tt in np.arange(2.0, d - 1, 4.0):   # sparse low piano + metallic ticks
        add(x, piano(45 + int(rng.integers(0, 2)) * 1, 3.0) * 0.5, tt)
        add(x, pluck(81, 0.6, 0.9) * 0.08, tt + 1.3)
    return x


def cue_Z2(d):        # panic pulse, 140 bpm
    x = np.zeros(int(d * SR))
    beat = 60 / 140
    prog = [45, 45, 48, 43]
    for i, tt in enumerate(np.arange(0, d, beat / 2)):
        bar = int(tt / (beat * 4)) % 4
        add(x, pluck(prog[bar], 0.3, 0.3) * 0.7, tt)
        if i % 2 == 0:
            add(x, kick(0.4) * 0.6, tt)
        add(x, hat() * 0.25, tt + beat / 4)
        if i % 4 == 2:
            add(x, snare() * 0.35, tt)
    x += drone(33, d) * 0.25
    x += pad([57, 60, 64], d, 0.3, 1.0, 1.0) * 0.4
    return x


def cue_Z3(d):        # survival planning: plucky arpeggio 100 bpm, minor but forward
    x = np.zeros(int(d * SR))
    beat = 0.6
    chords = [[57, 60, 64], [53, 57, 60], [55, 59, 62], [52, 55, 59]]
    for i, tt in enumerate(np.arange(0, d, beat / 2)):
        ch = chords[int(tt / (beat * 4)) % 4]
        add(x, pluck(ch[i % 3] + 12, 0.8, 0.5) * 0.5, tt)
        if i % 4 == 0:
            add(x, pluck(ch[0] - 12, 1.2, 0.2) * 0.6, tt)
            add(x, kick(0.3) * 0.35, tt)
        if i % 4 == 2:
            add(x, hat(0.08) * 0.2, tt)
    return x


def cue_Z4(d):        # tense quiet: high glassy pad + sparse piano
    x = pad([69, 76, 81], d, 0.2, 2.0, 2.0) * 0.5 + drone(33, d) * 0.2
    for i, tt in enumerate(np.arange(1.0, d - 1, 2.6)):
        add(x, piano([64, 65, 60, 59][i % 4], 3.0) * 0.4, tt)
    return x


def cue_Z5(d, lonely=False):   # discovery (rising arpeggio, shimmer) / lonely (slow, sparse)
    x = np.zeros(int(d * SR))
    if lonely:
        x += pad([57, 60, 64], d, 0.15, 2.0, 2.0) * 0.35
        for i, tt in enumerate(np.arange(0.5, d - 1, 1.6)):
            add(x, piano(MOTIF[i % len(MOTIF)] + 12, 2.5) * 0.45, tt)
        return x
    x += pad([60, 64, 67, 71], d, 0.5, 1.0, 1.5) * 0.35
    for i, tt in enumerate(np.arange(0, d, 0.2)):
        m = [60, 64, 67, 71, 72, 76][i % 6] + (12 if (i // 6) % 2 else 0)
        add(x, pluck(m, 0.6, 0.8) * 0.25 * min(1, tt / 2 + 0.3), tt)
    return x


def cue_Z6(d, sad=False):      # warmth: slow major (or minor-major) progression, soft melody
    chords = [[57, 61, 64], [54, 57, 61], [50, 54, 57], [52, 56, 59]] if not sad else \
        [[57, 60, 64], [53, 57, 60], [48, 52, 55], [52, 56, 59]]
    x = np.zeros(int(d * SR))
    bar = 2.4
    for i, tt in enumerate(np.arange(0, d, bar)):
        add(x, pad(chords[i % 4], bar + 1.0, 0.35, 0.6, 1.0) * 0.45, tt)
        add(x, pluck(chords[i % 4][0] - 12, 2.0, 0.2) * 0.4, tt)
    for i, tt in enumerate(np.arange(0.6, d - 1, 1.2)):
        add(x, piano((MOTIF[i % 7] + (1 if not sad and MOTIF[i % 7] % 12 == 0 else 0)) + 12, 2.2) * 0.35, tt)
    return x


def cue_Z7(d):        # relief: brighter, light pulse
    x = np.zeros(int(d * SR))
    chords = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]
    for i, tt in enumerate(np.arange(0, d, 0.5)):
        ch = chords[int(tt / 2) % 4]
        add(x, pluck(ch[i % 3] + 12, 0.7, 0.7) * 0.4, tt)
        if i % 2 == 0:
            add(x, kick(0.3) * 0.3, tt)
    for i, tt in enumerate(np.arange(0, d, 2.0)):
        add(x, pad(chords[i % 4], 2.6, 0.5, 0.3, 0.6) * 0.4, tt)
    return x


def cue_Z8(d, peak=False):     # climax: accelerating drums + rising saw (build) / full hits (peak)
    x = np.zeros(int(d * SR))
    t = 0.0
    beat = 0.5 if not peak else 60 / 150
    while t < d:
        add(x, taiko(0.8) * (0.6 + (0.4 * t / d if not peak else 0.4)), t)
        add(x, snare() * 0.3, t + beat / 2)
        t += beat * (0.97 if not peak else 1.0)
    tt = t_(d)
    rise = saw(hz(45) * (1 + (tt / d) * (0.5 if not peak else 0.0)), tt, 8)
    parts = np.array_split(rise, 8)   # stepped filter sweep (opens up as the cue builds)
    x += np.concatenate([lp(c, 600 + 2500 * i / 7) for i, c in enumerate(parts)]) * 0.25
    x += pad([57, 60, 64, 69] if not peak else [57, 61, 64, 69], d, 0.6, 0.3, 0.5) * 0.4
    return x


def cue_Z9(d, loop=False):     # cliffhanger (dark) / end-screen loop (calm theme)
    if not loop:
        return drone(33, d) * 0.6 + pad([57, 60, 63], d, 0.25, 1.0, 2.0) * 0.4
    x = pad([57, 60, 64], d, 0.3, 2.0, 3.0) * 0.35
    for i, tt in enumerate(np.arange(0.5, d - 2, 0.9)):
        add(x, piano(MOTIF[i % 7] + 12, 2.4) * 0.35, tt)
    return x


def cue(name, d):
    n = name.lower()
    if EP in ("mall", "airport"):
        n = MALL_MUSIC.get(n[:2], n).lower()
    if n.startswith("z1"):
        return cue_Z1(d) if "hit" not in n else np.concatenate([stinger(min(d, 2.5)), np.zeros(max(0, int((d - 2.5) * SR)))])
    if n.startswith("z2"):
        return cue_Z2(d)
    if n.startswith("z3"):
        return cue_Z3(d)
    if n.startswith("z4"):
        return cue_Z4(d)
    if n.startswith("z5"):
        return cue_Z5(d, "lonely" in n)
    if n.startswith("z6"):
        return cue_Z6(d, "sad" in n)
    if n.startswith("z7"):
        return cue_Z7(d)
    if n.startswith("z8"):
        return cue_Z8(d, "peak" in n)
    if n.startswith("z9"):
        return cue_Z9(d, "loop" in n)
    return np.zeros(int(d * SR))


def music_track():
    """Segments: each scene's `music` starts a cue; None continues; 'music cut' = silence.
    Rehook scenes: silence for the first beat (0.5 s) then a stinger. Choice holds: silent."""
    buf = np.zeros(int(TOTAL * SR) + SR)
    segs = []
    cur, start = None, 0.0
    for s in TIMED["scenes"]:
        m = s.get("music")
        if m is not None:
            segs.append((cur, start, s["start"]))
            name = m.split("then")[-1].strip() if "then" in m else (None if m.startswith("music cut") else m)
            cur, start = name, s["start"]
    segs.append((cur, start, TOTAL))
    for name, a, b in segs:
        if name and b - a > 0.1:
            x = cue(name, b - a + 1.0)
            x = x * env(len(x), 0.05, 1.0)
            add(buf, norm(x, 0.8), a)
    # holes: rehook first beats, choice-card holds, explicit cuts handled above
    for s in TIMED["scenes"]:
        if s["type"] == "rehook":
            i0, i1 = int(s["start"] * SR), int((s["start"] + 0.5) * SR)
            fade = np.linspace(1, 0, int(0.05 * SR))
            buf[i0 - len(fade):i0] *= fade
            buf[i0:i1] = 0
            ramp = np.linspace(0, 1, int(0.6 * SR))
            buf[i1:i1 + len(ramp)] *= ramp
            add(buf, norm(stinger(2.5), 0.9), s["start"] + 0.5)
        for sh in s["shot_list"]:
            if sh.get("hold"):
                i0, i1 = int(sh["start"] * SR), int((sh["start"] + sh["dur"]) * SR)
                buf[i0 - int(0.1 * SR):i0] *= np.linspace(1, 0, int(0.1 * SR))
                buf[i0:i1] = 0
                buf[i1:i1 + int(0.3 * SR)] *= np.linspace(0, 1, int(0.3 * SR))
    return buf


# ================================================================ SFX library (synthesised)
def formant_voice(f0, d, vowels=((700, 1220),), breath=0.1):
    """Very simple vocal sound: glottal pulse train through two formant bands (cartoon shout/groan/grunt)."""
    t = t_(d)
    f = f0 * (1 + 0.05 * np.sin(2 * np.pi * 5 * t))
    ph = np.cumsum(f) / SR
    src = (ph % 1.0 < 0.08).astype(float) + noise(d) * breath
    x = np.zeros_like(t)
    for f1, f2 in vowels:
        x += bp(src, f1 * 0.8, f1 * 1.2) + bp(src, f2 * 0.85, f2 * 1.15) * 0.6
    return x * env(len(t), 0.03, 0.2)


def metal_hit(base=300, d=0.8, n=6):
    t = t_(d)
    x = sum(np.sin(2 * np.pi * base * r * t) * np.exp(-t * (4 + i * 2)) for i, r in
            enumerate((1, 1.47, 2.09, 2.56, 3.2, 4.1)[:n]))
    return x + bp(noise(d), 2000, 8000) * np.exp(-t * 40) * 0.5


def knock(d=0.3):
    t = t_(d)
    return (np.sin(2 * np.pi * 120 * t) * 0.8 + lp(noise(d), 1200) * 0.6) * np.exp(-t * 25)


def creak(d=1.0, f0=90):
    t = t_(d)
    f = f0 * (1 + 0.6 * t / d + 0.1 * np.sin(2 * np.pi * 7 * t))
    ph = np.cumsum(f) / SR
    return bp((ph % 1 < 0.15).astype(float), 300, 2500) * env(len(t), 0.05, 0.2)


def glass(d=1.5, n=40):
    x = np.zeros(int(d * SR))
    for i in range(n):
        tt = rng.uniform(0, d * 0.6) ** 1.5
        add(x, metal_hit(rng.uniform(1800, 5000), 0.3, 3) * rng.uniform(0.1, 0.4), tt)
    return x + bp(noise(d), 3000, 12000) * np.exp(-t_(d) * 6) * 0.5


def groans(d, n=6):
    x = np.zeros(int(d * SR))
    for i in range(n):
        tt = rng.uniform(0, max(0.1, d - 1.5))
        g = formant_voice(rng.uniform(70, 110), rng.uniform(1.0, 1.8), ((rng.uniform(400, 600), 900),), 0.4)
        add(x, lp(g, 1500) * rng.uniform(0.3, 0.7), tt)
    return x


def rotor(d, fade_in=0.0):
    t = t_(d)
    x = lp(noise(d), 300) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 5.5 * t))) ** 3
    x += np.sin(2 * np.pi * 22 * t) * 0.3 * np.abs(np.sin(2 * np.pi * 5.5 * t))
    if fade_in:
        x *= np.clip(t / fade_in, 0, 1)
    return x


def tick():
    return metal_hit(2500, 0.08, 2) * 0.6


def bubbling(d):
    x = np.zeros(int(d * SR))
    for tt in np.cumsum(rng.uniform(0.03, 0.12, int(d * 15))):
        if tt < d:
            tb = t_(0.05)
            f = rng.uniform(300, 900) * (1 + tb * 8)
            add(x, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tb * 60) * rng.uniform(0.2, 0.6), tt)
    return x


def crackle(d):
    x = lp(noise(d), 600) * 0.2
    for tt in rng.uniform(0, d, int(d * 25)):
        add(x, bp(noise(0.01), 1500, 6000) * rng.uniform(0.2, 1.0), tt)
    return x


def footsteps(d, rate=4.0):
    x = np.zeros(int(d * SR))
    for tt in np.arange(0, d, 1 / rate):
        add(x, knock(0.15) * 0.6, tt)
    return x


SFX = {
    "visor clank": lambda: metal_hit(220, 1.2),
    "heavy breathing": lambda: np.concatenate([lp(noise(1.6), 900) * env(int(1.6 * SR), 0.6, 0.8) * (0.4 + 0.6 * (i % 2))
                                               for i in range(4)]) * 0.5,
    "groans rising": lambda: groans(9.0, 14) * np.linspace(0.3, 1.0, int(9.0 * SR)),
    "rope post tink": lambda: metal_hit(1400, 0.6, 3) * 0.5,
    "phone buzz": lambda: bp(np.sign(np.sin(2 * np.pi * 180 * t_(0.9))), 100, 1200) * (np.sin(2 * np.pi * 3 * t_(0.9)) > 0),
    "rewind whoosh": lambda: riser(0.4)[::-1] * 1.0,
    "title hit": lambda: stinger(2.5),
    "alarm bells": lambda: (np.sign(np.sin(2 * np.pi * 900 * t_(12))) * (np.sin(2 * np.pi * 18 * t_(12)) > 0) * 0.35
                            + np.sin(2 * np.pi * 900 * t_(12)) * 0.3) * env(int(12 * SR), 0.02, 1.0),
    "label gun clatter": lambda: mx(knock(0.3), metal_hit(600, 0.5, 3) * 0.3),
    "shutter motors": lambda: (lp(noise(3.6), 400) + np.sin(2 * np.pi * 60 * t_(3.6)) * 0.4
                               + bp(noise(3.6), 2000, 4000) * (np.sin(2 * np.pi * 9 * t_(3.6)) > 0.7) * 0.3),
    "kids shouting": lambda: mxg(formant_voice(rng.uniform(260, 380), 0.5, ((rng.uniform(600, 900), 1600),), 0.2)
                                 for _ in range(3)) * 0.4,
    "door slam": lambda: mx(lp(noise(0.6), 500) * np.exp(-t_(0.6) * 10) * 1.5, metal_hit(140, 0.6, 3) * 0.4),
    "lock clicks": lambda: np.concatenate([metal_hit(3000, 0.12, 2), np.zeros(int(0.15 * SR)), metal_hit(2600, 0.15, 2)]),
    "phone buzz chorus": lambda: mxg(np.pad(SFX["phone buzz"](), (int(i * 0.14 * SR), 0))[:int(2.6 * SR)]
                                     for i in range(10)) * 0.4,
    "counter clicks": lambda: mxg(np.pad(tick(), (int(i * 0.07 * SR), 0))[:int(3.5 * SR)] for i in range(45)) * 0.4,
    "stamp": lambda: mx(lp(noise(0.4), 300) * np.exp(-t_(0.4) * 18) * 1.5, knock(0.3)),
    "low sting": lambda: drone(33, 2.5) * env(int(2.5 * SR), 0.05, 1.5) * 0.7,
    "power-down thunk": lambda: (np.sin(2 * np.pi * np.cumsum(120 * np.exp(-t_(1.2) * 2.5)) / SR) * np.exp(-t_(1.2) * 2)
                                 + lp(noise(1.2), 200) * np.exp(-t_(1.2) * 6)),
    "fridge hum": lambda: (np.sin(2 * np.pi * 50 * t_(1.0)) + np.sin(2 * np.pi * 100 * t_(1.0)) * 0.5) * 0.3,
    "metal knock": lambda: metal_hit(180, 1.2, 5),
    "clock tick x2": lambda: np.concatenate([tick(), np.zeros(int(0.92 * SR)), tick()]),
    "paper unroll": lambda: bp(noise(1.2), 800, 6000) * np.abs(np.sin(2 * np.pi * 4 * t_(1.2))) * env(int(1.2 * SR), 0.05, 0.3),
    "drawer slide": lambda: lp(noise(0.8), 900) * env(int(0.8 * SR), 0.1, 0.2),
    "bubbling": lambda: bubbling(3.0),
    "mug clink": lambda: metal_hit(1700, 0.8, 4) * 0.6,
    "knock knock knock": lambda: mxg(np.pad(knock(0.3), (int(o * SR), 0))[:int(1.4 * SR)] for o in (0.1, 0.5, 0.9)),
    "knocks": lambda: mxg(np.pad(knock(0.3), (int(o * SR), 0))[:int(1.4 * SR)] for o in (0.0, 0.4, 0.8)),
    "handle rattle": lambda: mxg(np.pad(metal_hit(900, 0.1, 3), (int(o * SR), 0))[:int(1.8 * SR)]
                                 for o in np.arange(0, 1.6, 0.05)) * 0.3,
    "creak": lambda: creak(1.3, 80),
    "relieved exhale": lambda: lp(noise(1.2), 1500) * env(int(1.2 * SR), 0.1, 0.8) * 0.5,
    "HUD recalc tone": lambda: np.concatenate([np.sin(2 * np.pi * f * t_(0.12)) * env(int(0.12 * SR), 0.005, 0.05)
                                               for f in (880, 660, 440)]) * 0.5,
    "crinkle": lambda: crackle(1.5) * 0.8,
    "vent scrape": lambda: bp(noise(2.0), 400, 3000) * (np.sin(2 * np.pi * 2 * t_(2.0)) > 0) * 0.6,
    "counter ticks": lambda: np.concatenate([tick(), np.zeros(int(0.82 * SR)), tick(), np.zeros(int(0.82 * SR)),
                                             tick()]),
    "groans": lambda: groans(3.0, 6),
    "glass creak": lambda: mx(creak(2.0, 300) * 0.6, metal_hit(3000, 0.4, 2) * 0.2),
    "glass shatter": lambda: glass(1.8),
    "crowd roar": lambda: groans(2.2, 18) * 1.3,
    "case smash": lambda: glass(1.2, 30),
    "buckle clanks": lambda: mxg(np.pad(metal_hit(500 + 80 * i, 0.3, 4), (int(i * 0.41 * SR), 0))[:int(1.7 * SR)]
                                 for i in range(4)),
    "heroic sting": lambda: mx(pad([57, 61, 64, 69], 1.6, 0.8, 0.02, 0.8), taiko(1.2) * 0.6),
    "clank steps": lambda: mxg(np.pad(mx(metal_hit(260, 0.4, 4), knock(0.2)), (int(o * SR), 0))[:int(2.4 * SR)]
                               for o in np.arange(0, 2.2, 0.56)),
    "wheezing": lambda: np.concatenate([bp(noise(0.7), 1500, 5000) * env(int(0.7 * SR), 0.2, 0.3) * (0.5 + 0.5 * (i % 2))
                                        for i in range(4)]) * 0.5,
    "shout": lambda: formant_voice(170, 0.7, ((750, 1250),), 0.25) * 1.2,
    "armour clatter": lambda: mxg(np.pad(metal_hit(rng.uniform(300, 700), 0.4, 5), (int(o * SR), 0))[:int(2.2 * SR)]
                                  for o in (0.05, 0.35, 0.55, 0.9, 1.2, 1.4)),
    "shutter slam": lambda: mx(lp(noise(1.0), 400) * np.exp(-t_(1.0) * 6) * 1.6, metal_hit(110, 1.0, 5) * 0.6),
    "exhale laugh": lambda: np.concatenate([lp(noise(0.18), 1800) * env(int(0.18 * SR), 0.02, 0.08)
                                            for _ in range(7)]) * 0.5,
    "distant shuffling": lambda: lp(footsteps(5.0, 1.6), 800) * 0.4,
    "soft groans": lambda: lp(groans(5.0, 4), 900) * 0.5,
    "lantern hiss": lambda: bp(noise(5.0), 3000, 9000) * 0.12,
    "footsteps": lambda: footsteps(2.0, 6.0),
    "low growl": lambda: lp(formant_voice(60, 1.6, ((350, 800),), 0.5), 900),
    "heavy clank": lambda: metal_hit(160, 1.4, 6) * 1.2,
    "soft shimmer": lambda: mxg(pluck(m, 1.5, 0.9) for m in (84, 88, 91, 96)) * 0.2,
    "heartbeat": lambda: np.concatenate([np.pad(kick(0.2) * 0.8, (0, 0)), np.zeros(int(0.08 * SR)), kick(0.2) * 0.5,
                                         np.zeros(int(0.4 * SR))] * 4),
    "single thud": lambda: lp(noise(0.5), 300) * np.exp(-t_(0.5) * 12) * 1.6,
    "Priya cheers": lambda: mxg(pluck(m, 0.6, 0.8) for m in (72, 76, 79)) * 0.4,
    "thud": lambda: lp(noise(0.5), 300) * np.exp(-t_(0.5) * 12) * 1.4,
    "groan": lambda: formant_voice(95, 1.0, ((500, 900),), 0.3),
    "grunt": lambda: formant_voice(110, 0.35, ((550, 1000),), 0.3),
    "stomach growl": lambda: lp(np.sin(2 * np.pi * np.cumsum(80 + 40 * np.sin(2 * np.pi * 3 * t_(1.2))) / SR)
                                * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * t_(1.2))), 400) * env(int(1.2 * SR), 0.1, 0.3),
    "cupboard creak": lambda: creak(0.9, 110),
    "spoon clinks": lambda: mxg(np.pad(metal_hit(2400, 0.25, 3) * 0.4, (int(o * SR), 0))[:int(2.0 * SR)]
                                for o in (0.2, 0.7, 1.3)),
    "scrape": lambda: bp(noise(2.6), 300, 2500) * np.abs(np.sin(2 * np.pi * 0.95 * t_(2.6))) * 0.8,
    "alarm beep": lambda: np.concatenate([np.sin(2 * np.pi * 1200 * t_(0.15)), np.zeros(int(0.18 * SR))] * 8) * 0.4,
    "wind": lambda: lp(noise(3.0), 700) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.4 * t_(3.0))) * 0.5,
    "crackle": lambda: crackle(1.6),
    "bolt rattle": lambda: mxg(np.pad(metal_hit(700, 0.08, 3), (int(o * SR), 0))[:int(2.8 * SR)]
                               for o in np.concatenate([np.arange(0, 0.35, 0.04), np.arange(0.7, 1.05, 0.04),
                                                        np.arange(1.4, 1.75, 0.04)])) * 0.4,
    "rope creak": lambda: creak(1.4, 60) * 0.7,
    "grunts": lambda: np.concatenate([formant_voice(105, 0.3, ((550, 1000),), 0.3), np.zeros(int(0.3 * SR)),
                                      formant_voice(140, 0.3, ((600, 1100),), 0.3)]),
    "hatch bangs": lambda: mxg(np.pad(mx(metal_hit(130, 0.5, 5), lp(noise(0.5), 300) * np.exp(-t_(0.5) * 14)),
                                      (int(o * SR), 0))[:int(2.6 * SR)] for o in np.arange(0, 2.4, 0.35)),
    "fire whoomp": lambda: mx(lp(noise(1.5), 500) * np.exp(-t_(1.5) * 2.5) * np.clip(t_(1.5) * 20, 0, 1) * 1.4, crackle(1.5)),
    "rotor thump fades in": lambda: rotor(2.0, 2.0),
    "rotor roar": lambda: rotor(6.3) * 1.2,
    "hatch burst": lambda: mx(metal_hit(120, 1.2, 6), lp(noise(1.0), 400) * np.exp(-t_(1.0) * 5)),
    "rotor": lambda: rotor(4.9),
    "lamp click": lambda: metal_hit(3200, 0.08, 2),
    "stinger": lambda: stinger(2.5),
}

# where each sfx lands: (scene, sfx name) -> list of (shot index or None, offset s). Default: shot i, +0.25 s
PLACE = {
    ("S01", "visor clank"): [(0, 0.7)], ("S01", "heavy breathing"): [(0, 1.0)],
    ("S02", "groans rising"): [(0, 0.0)], ("S02", "rope post tink"): [(2, 0.3), (2, 1.4), (2, 2.4)],
    ("S04", "rewind whoosh"): [(0, 0.0)], ("S04", "title hit"): [(0, 0.35)],
    ("S05", "alarm bells"): [(1, 0.1)], ("S05", "label gun clatter"): [(2, 0.95)],
    ("S07", "door slam"): [(1, 0.05)], ("S07", "lock clicks"): [(1, 0.6)],
    ("S08", "phone buzz chorus"): [(0, 0.0)], ("S09", "counter clicks"): [(0, 0.2)],
    ("S10", "stamp"): [(0, 0.15)], ("S11", "low sting"): [(0, 0.0)],
    ("S12", "power-down thunk"): [(0, 0.8)], ("S12", "silence"): [],
    ("S13", "metal knock"): [(1, 0.0), (1, 0.45), (1, 0.9), (1, 1.36)],
    ("S14", "clock tick x2"): [("hold", 0.0)], ("S15", "stamp"): [(0, 0.15)],
    ("S16", "paper unroll"): [(1, 0.0)], ("S16", "drawer slide"): [(0, 0.6)],
    ("S17", "bubbling"): [(1, 0.0)], ("S17", "stamp"): [(2, 0.15)],
    ("S18", "mug clink"): [(0, 1.08)], ("S19", "knock knock knock"): [(2, 0.0)],
    ("S20", "knocks"): [(0, 0.2)], ("S20", "handle rattle"): [(1, 0.0)],
    ("S21", "clock tick x2"): [("hold", 0.0)], ("S22", "creak"): [(0, 0.0)],
    ("S23", "relieved exhale"): [(0, 2.2)], ("S24", "HUD recalc tone"): [(0, 0.6)],
    ("S25", "crinkle"): [(0, 0.2), (2, 0.2)], ("S25", "counter clicks"): [(1, 0.0)],
    ("S26", "vent scrape"): [(0, 0.0), (3, 0.0)], ("S26", "counter ticks"): [(2, 0.0)], ("S26", "groans"): [(1, 0.0)],
    ("S27", "glass creak"): [(1, 0.0)], ("S27", "groans"): [(0, 0.0)],
    ("S28", "glass shatter"): [(0, 0.4)], ("S28", "crowd roar"): [(1, 0.0)],
    ("S29", "case smash"): [(0, 0.7)], ("S29", "buckle clanks"): [(1, 0.0)], ("S29", "heroic sting"): [(2, 0.0)],
    ("S30", "clank steps"): [(0, 0.0), (4, 0.0)], ("S30", "stamp"): [(0, 0.1), (2, 0.0)],
    ("S31", "stamp"): [(0, 0.15)],
    ("S32", "wheezing"): [(0, 0.0)], ("S32", "shout"): [(1, 0.2)],
    ("S33", "armour clatter"): [(0, 0.0)], ("S33", "shutter slam"): [(2, 1.45)],
    ("S34", "exhale laugh"): [(0, 0.4)], ("S35", "distant shuffling"): [(1, 0.0)], ("S35", "soft groans"): [(1, 0.5)],
    ("S36", "lantern hiss"): [(0, 0.0)], ("S37", "footsteps"): [(0, 0.0)], ("S37", "low growl"): [(1, 0.3)],
    ("S38", "heavy clank"): [(0, 1.4)], ("S39", "soft shimmer"): [(1, 0.4)], ("S40", "stamp"): [(0, 0.15)],
    ("S41", "heartbeat"): [(0, 0.0)], ("S42", "single thud"): [(0, 0.95)], ("S42", "silence"): [],
    ("S42", "Priya cheers"): [(1, 0.3)], ("S43", "thud"): [(0, 0.9)], ("S43", "groan"): [(0, 1.1)],
    ("S44", "clock tick x2"): [("hold", 0.0)], ("S45", "grunt"): [(0, 0.1)], ("S45", "footsteps"): [(1, 0.0)],
    ("S46", "stomach growl"): [(2, 0.3)], ("S47", "cupboard creak"): [(1, 0.0)], ("S47", "spoon clinks"): [(2, 0.0)],
    ("S48", "scrape"): [(0, 0.0)], ("S48", "alarm beep"): [(1, 0.0)], ("S49", "wind"): [(1, 0.0)],
    ("S49", "bubbling"): [(2, 0.0)], ("S50", "phone buzz"): [(0, 0.0)], ("S52", "clock tick x2"): [("hold", 0.0)],
    ("S53", "crackle"): [(0, 0.0)], ("S54", "groans"): [(0, 0.0)], ("S54", "bolt rattle"): [(1, 0.0)],
    ("S55", "rope creak"): [(0, 0.0)], ("S55", "grunts"): [(3, 0.0)],
    ("S56", "hatch bangs"): [(0, 0.0), (1, 0.0)], ("S56", "fire whoomp"): [(2, 0.0)],
    ("S57", "rotor thump fades in"): [(1, 0.0)], ("S58", "rotor roar"): [(0, 0.0)], ("S58", "hatch burst"): [(2, 0.8)],
    ("S59", "rotor"): [(0, 0.0)], ("S60", "lamp click"): [(1, 0.8)], ("S60", "stinger"): [(1, 1.4)],
    ("S62", "title hit"): [(1, 0.0)],
}
# castle episode: names in its JSON mapped onto the generators above (or new ones)
ALIAS = {"gate thuds": "hatch bangs", "stone grinding": "glass creak", "waves": "wind", "crowd chatter": "kids shouting",
         "car crash": "glass shatter", "chains": "bolt rattle", "portcullis slam": "shutter slam",
         "tap sputter": "scrape", "echo drip": "rope post tink", "clank": "heavy clank", "rope whirr": "rope creak",
         "splash": "single thud", "cheer": "Priya cheers", "scratching": "vent scrape", "canvas flap": "paper unroll",
         "stone crack": "glass creak", "rumble": "power-down thunk", "scrapes": "scrape", "thuds": "thud",
         "sand pour": "crinkle", "key turn": "lock clicks", "gulls": "soft shimmer", "thunder": "shutter slam",
         "rain": "wind", "boat horn": "low sting", "engine roar": "rotor roar", "engine": "rotor",
         "skateboard roll": "scrape", "tins clatter": "spoon clinks", "laugh": "exhale laugh",
         "pencil scratch": "crinkle", "phone ringing": "phone buzz", "power-down chime": "HUD recalc tone",
         "match strike": "crackle", "candle flicker": "crackle", "knock": "knocks", "coughing": "grunts",
         "fire crackle": "crackle", "crank whirr": "rope creak", "static": "lantern hiss", "radio voice": "lantern hiss",
         "metal bend": "heavy clank", "bell clang": "mug clink", "rope snap": "single thud", "long fall": "riser",
         "faint splash": "single thud", "shuffling footsteps": "footsteps", "lantern rattle": "spoon clinks",
         "bolt": "lock clicks", "brush strokes": "paper unroll", "thump": "thud", "hammering": "knocks",
         "water lap": "wind", "water rising": "wind", "splashes": "single thud", "birdsong": "soft shimmer",
         "stone scratch": "crinkle", "wind fades": "wind", "collapse rumble": "power-down thunk", "slip": "grunt",
         "waves crash": "wind", "sand shifting": "crinkle", "radio static": "lantern hiss", "stopwatch click": "lamp click",
         "door slam": "door slam", "music cut": "silence", "paper rustle": "crinkle", "sizzle": "crackle",
         "trickle": "wind", "echo": "rope post tink"}
SFX["riser"] = lambda: riser(1.5)
# mall episode: its sound names mapped onto the generators above (applied only with EP=mall)
MALL_ALIAS = {"birds": "soft shimmer", "button": "lamp click", "can clink": "mug clink", "car alarm": "alarm beep",
              "car creak": "creak", "clock tick": "clock tick x2", "computer hum": "fridge hum", "door bang": "door slam",
              "door creak": "creak", "door thuds": "knocks", "drip": "rope post tink", "escalator hum": "fridge hum",
              "fabric rip": "scrape", "fluorescent buzz": "lantern hiss", "glass crack": "glass creak",
              "glass smash": "glass shatter", "hammer tink": "metal knock", "hatch creak": "cupboard creak",
              "helicopter far": "rotor thump fades in", "helicopter loud": "rotor roar", "laughter": "exhale laugh",
              "lock clunk": "lock clicks", "mall chatter": "kids shouting", "marker squeak": "crinkle",
              "metal scrape": "scrape", "music stop": "silence", "paint roller": "paper unroll", "pan bang": "heavy clank",
              "phone alert": "phone buzz", "phone beep": "alarm beep", "plastic clatter": "label gun clatter",
              "power down": "power-down thunk", "quiet singing": "soft shimmer", "rope": "rope creak",
              "rustle": "crinkle", "shutters": "shutter slam", "skateboard": "scrape", "snap": "single thud",
              "spoon clink": "spoon clinks", "stopwatch": "lamp click", "toy beep": "HUD recalc tone",
              "toy tune": "soft shimmer", "trolley crash": "case smash", "trolley rattle": "bolt rattle",
              "whoosh": "rewind whoosh", "zip": "drawer slide"}
# mall music labels -> the shared original cues (mood, not number, decides)
MALL_MUSIC = {"z1": "Z1", "z2": "Z7", "z3": "Z1 hit", "z4": "Z4", "z5": "Z5", "z6": "Z9", "z7": "Z1", "z8": "Z6 sad",
              "z9": "Z8"}
if EP in ("mall", "airport"):
    ALIAS.update(MALL_ALIAS)
SFX_GAIN = {"alarm bells": 0.35, "rotor roar": 0.5, "rotor": 0.45, "groans rising": 0.6, "heroic sting": 0.5,
            "title hit": 0.8, "stinger": 0.7, "heavy breathing": 0.4, "lantern hiss": 0.4, "wind": 0.5}

# airport episode: three new original generators
def _chime():
    t = np.arange(int(1.6 * SR)) / SR
    out = np.zeros_like(t)
    for st, f in ((0.0, 784.0), (0.45, 622.3)):
        tt = np.clip(t - st, 0, None)
        env = (t >= st) * np.exp(-tt * 2.6)
        out += env * (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * 2 * f * tt) + 0.12 * np.sin(2 * np.pi * 3 * f * tt))
    return out * 0.5


def _jet(d, loud):
    n = int(d * SR)
    rng = np.random.default_rng(14 if loud else 27)
    w = rng.normal(0, 1, n)
    k = 24 if loud else 60                     # moving-average low-pass: far = duller
    lo = np.convolve(w, np.ones(k) / k, mode="same")
    t = np.arange(n) / SR
    whine = 0.08 * np.sin(2 * np.pi * (1800 + 400 * t / d) * t) if loud else 0
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** (1.2 if loud else 2.0)
    return (lo * 6 + whine) * env


SFX["announcement chime"] = _chime
SFX["jet far"] = lambda: _jet(5.0, False)
SFX["jet loud"] = lambda: _jet(4.0, True)
SFX_GAIN.update({"jet far": 0.35, "jet loud": 0.55, "announcement chime": 0.5})


def sfx_track():
    buf = np.zeros(int(TOTAL * SR) + 2 * SR)
    log = []
    for s in TIMED["scenes"]:
        shots = s["shot_list"]
        for i, name in enumerate(s["sfx"]):
            places = PLACE.get((s["id"], name)) if EP == "museum" else None
            name = ALIAS.get(name, name)
            if places is None:
                places = [(min(i, len(shots) - 1), 0.25)]
            if name == "silence":
                log.append(f"{s['id']}: silence (intentional, no sound)")
                continue
            if name not in SFX:
                log.append(f"{s['id']}: no generator for '{name}' (skipped)")
                continue
            for (si, off) in places:
                sh = [x for x in shots if x.get("hold")][0] if si == "hold" else shots[min(si, len(shots) - 1)]
                x = norm(SFX[name](), 0.9) * SFX_GAIN.get(name, 0.6)
                add(buf, x, sh["start"] + off)
                log.append(f"{s['id']} {name} @ {sh['start'] + off:.2f}")
    if EP != "museum":
        return buf, log
    # fridge hum under S12 shot 2 until the power dies there
    sh = SC["S12"]["shot_list"][1]
    hum = SFX["fridge hum"]()
    add(buf, np.tile(hum, 2)[:int(1.0 * SR)] * 0.25, sh["start"])
    return buf, log


# ================================================================ narration + captions
def narration_track():
    buf = np.zeros(int(TOTAL * SR) + 2 * SR)
    for s in TIMED["scenes"]:
        x, sr = sf.read(os.path.join(PROJ, s["audio"]))
        if x.ndim > 1:
            x = x.mean(axis=1)
        if sr != SR:
            idx = np.arange(0, len(x), sr / SR)
            x = np.interp(idx, np.arange(len(x)), x)
        add(buf, x, s["start"] + s["narration_offset"])
    return buf


def srt_time(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def captions(max_chars=42):
    """Cues of at most 2 lines x 42 chars (word-wrapped), preferring sentence breaks, timed by character share
    within each scene's narration audio."""
    import textwrap
    out = []
    for s in TIMED["scenes"]:
        words = s["narration"].strip().split()
        chunks, cur = [], []
        for w in words:
            trial = " ".join(cur + [w])
            if cur and (len(textwrap.wrap(trial, max_chars)) > 2 or
                        (re.search(r"[.?!]$", cur[-1]) and len(" ".join(cur)) > 20)):
                chunks.append(" ".join(cur))
                cur = [w]
            else:
                cur.append(w)
        if cur:
            chunks.append(" ".join(cur))
        total = sum(len(c) for c in chunks)
        t = s["start"] + s["narration_offset"]
        for c in chunks:
            d = s["narration_s"] * len(c) / total
            out.append((t, t + d - 0.05, "\n".join(textwrap.wrap(c, max_chars))))
            t += d
    lines = []
    for i, (a, b, c) in enumerate(out, 1):
        lines += [str(i), f"{srt_time(a)} --> {srt_time(b)}", c, ""]
    return "\n".join(lines)


# ================================================================ mix
def duck_gain(narr, depth_db=11.0):
    """Sidechain: music gain drops by depth_db while narration is present (30 ms attack, 300 ms release)."""
    hop = int(0.01 * SR)
    n = len(narr) // hop
    rms = np.sqrt(np.mean(narr[:n * hop].reshape(n, hop) ** 2, axis=1))
    on = (rms > 0.01).astype(float)
    hold = 40   # keep ducked 400 ms after each word so the music does not pump between words
    on = np.array([on[max(0, i - hold):i + 1].max() for i in range(n)])
    g = np.zeros(n)
    a_att, a_rel = 1 - math.exp(-1 / 3), 1 - math.exp(-1 / 30)
    acc = 0.0
    for i in range(n):
        a = a_att if on[i] > acc else a_rel
        acc += a * (on[i] - acc)
        g[i] = acc
    gain = 10 ** (-depth_db * g / 20)
    return np.interp(np.arange(len(narr)), np.arange(n) * hop, gain)


def next_version(folder, pattern):
    """First N such that pattern.format(N) does not exist in folder (files are never overwritten)."""
    n = 1
    while os.path.exists(os.path.join(folder, pattern.format(n))):
        n += 1
    return n


def build_all():
    out = os.path.join(PROJ, "10_Audio", "mix")
    os.makedirs(out, exist_ok=True)
    v = max(next_version(out, PFX + "_premix_v{}.wav"), next_version(out, "sfx_placement_v{}.txt"))
    narr = narration_track()
    music = music_track()
    sfx, log = sfx_track()
    L = min(len(narr), len(music), len(sfx))
    narr, music, sfx = narr[:L], music[:L], sfx[:L]
    narr = narr / (np.sqrt(np.mean(narr[narr != 0] ** 2)) + 1e-9) * 0.12      # ~ -18 dBFS RMS speech
    music = music / (np.sqrt(np.mean(music ** 2)) + 1e-9) * 0.042 * duck_gain(narr, 11.5)
    sfx = sfx * 0.55
    # stereo: narration centre, music widened with a short Haas delay, sfx centre
    d = int(0.012 * SR)
    musL, musR = music, np.concatenate([np.zeros(d), music[:-d]])
    mixL = narr + musL + sfx
    mixR = narr + musR + sfx
    mix = np.stack([mixL, mixR], axis=1)
    mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.89
    lean = EP == "airport"      # low disk: no stems, 16-bit premix (peak is 0.89, so no clipping)
    for name, x in (() if lean else (("narration", narr), ("music", music), ("sfx", sfx))):
        sf.write(os.path.join(out, f"{PFX}_{name}_v{v}.wav"), norm(x, 0.89).astype(np.float32), SR)
    sf.write(os.path.join(out, f"{PFX}_premix_v{v}.wav"), mix.astype(np.float32), SR,
             subtype="PCM_16" if lean else None)
    ex = os.path.join(PROJ, "12_Exports")
    os.makedirs(ex, exist_ok=True)
    cap = {"museum": "museum_s1e1", "castle": "castle_s1e2", "mall": "mall_s1e3", "airport": "airport_s1e4"}[EP]
    cv_ = next_version(ex, cap + "_captions_v{}.srt")
    open(os.path.join(ex, f"{cap}_captions_v{cv_}.srt"), "w").write(captions())
    open(os.path.join(out, f"sfx_placement_v{v}.txt"), "w").write("\n".join(log))
    print("audio version", v, "captions version", cv_)
    print("premix", round(L / SR, 1), "s;", sum(1 for l in log if "skipped" in l), "sfx skipped")


if __name__ == "__main__":
    build_all()
