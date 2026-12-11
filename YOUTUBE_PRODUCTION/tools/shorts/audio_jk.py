"""Audio for the Short "She Fell From the Sky": narrator (Kokoro), original synthesised music beds (our audio_museum cue
generators), synthesised SFX synced to the visual beats in koepcke_short.py (storm, lightning, break-up, fall, jungle,
water, rescue), ducking, two-pass loudnorm -14 LUFS / TP -1.5 dBTP.
build(v) -> 10_Audio/mix/jk_mix_v{v}.wav (reused if it exists, never overwritten)."""
import json
import os
import subprocess

import numpy as np
import soundfile as sf

import audio_lc as ALC
import koepcke_short as M

A = ALC.A
SR = A.SR
MIXD = os.path.join(M.PROJ, "10_Audio/mix")
rng = np.random.default_rng(11)


def voice_line(i, trim):
    a, sr = sf.read(M.lpath(i))
    if a.ndim > 1:
        a = a.mean(1)
    a = a[int(trim * sr):]
    if sr != SR:
        x = np.arange(int(len(a) * SR / sr)) * sr / SR
        a = np.interp(x, np.arange(len(a)), a)
    return a / (np.max(np.abs(a)) + 1e-9) * 0.8


def amenv(d, rate=6.0, depth=6.0):
    """Slow random amplitude envelope (rumble, wind gusts)."""
    return np.clip(0.5 + A.lp(A.noise(d), rate) * depth, 0.05, 1.6)


def thunder(d=3.5, close=True):
    t = A.t_(d)
    n = A.noise(d)
    crack = A.bp(n, 700, 7000) * np.exp(-t * (16 if close else 7)) * (1.4 if close else 0.25)
    rumble = A.lp(n, 160) * np.exp(-t * (1.1 if close else 0.8)) * amenv(d, 5, 7) * 3.0
    return crack + rumble


def zap(d=0.5):
    t = A.t_(d)
    return A.bp(A.noise(d), 2500, 9000) * (np.sin(2 * np.pi * 90 * t) > 0) * np.exp(-t * 7) * 0.8


def rain_bed(d, density=1.0):
    x = A.bp(A.noise(d), 2500, 9000) * 0.22
    for tt in rng.uniform(0, d, int(d * 45 * density)):
        A.add(x, A.bp(A.noise(0.02), 1800, 6000) * np.exp(-A.t_(0.02) * 300) * rng.uniform(0.1, 0.45), tt)
    return x


def wind_rush(d, level=1.0):
    t = A.t_(d)
    x = A.bp(A.noise(d), 180, 1600) * amenv(d, 1.5, 5) * 0.7
    whistle = np.sin(2 * np.pi * (520 + 90 * np.sin(2 * np.pi * 0.35 * t)) * t) * 0.04
    return (x + whistle) * level


def engine_hum(d):
    t = A.t_(d)
    x = sum(np.sin(2 * np.pi * f * t * (1 + 0.002 * np.sin(2 * np.pi * 0.3 * t))) * g for f, g in ((72, 0.5), (144, 0.3), (216, 0.15)))
    return (x + A.lp(A.noise(d), 400) * 0.5) * 0.5


def chirp(f0=2600, f1=3900, d=0.09):
    t = A.t_(d)
    f = np.linspace(f0, f1, len(t))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 2


def bird_calls(d, rate=1.2):
    x = np.zeros(int(d * SR))
    for tt in rng.uniform(0, d - 0.6, max(1, int(d * rate))):
        f0 = rng.uniform(1800, 3400)
        for k in range(int(rng.integers(2, 5))):
            A.add(x, chirp(f0, f0 * rng.uniform(1.2, 1.6), rng.uniform(0.06, 0.12)) * rng.uniform(0.15, 0.35), tt + k * 0.13)
    return x


def insects(d):
    t = A.t_(d)
    return A.bp(A.noise(d), 4200, 7500) * (0.55 + 0.45 * np.sin(2 * np.pi * 31 * t)) ** 2 * 0.16


def stream(d):
    return A.bp(A.noise(d), 300, 2600) * amenv(d, 3, 3) * 0.3


def splash(d=0.5):
    t = A.t_(d)
    return A.bp(A.noise(d), 500, 5000) * np.exp(-t * 9) * 0.9 + A.bubbling(d) * 0.3


def fire_roar(d):
    return A.lp(A.noise(d), 500) * amenv(d, 4, 4) * 0.7 + A.crackle(d) * 0.6


def build(v):
    os.makedirs(MIXD, exist_ok=True)
    out = os.path.join(MIXD, f"jk_mix_v{v}.wav")
    if os.path.exists(out):
        print("reuse", out)
        return out
    L, total = M.timeline()
    S = {s["name"]: s for s in M.shots()}
    N = int((total + 1.0) * SR)
    voice, music, sfx = np.zeros(N), np.zeros(N), np.zeros(N)
    for ln in L:
        A.add(voice, voice_line(ln["i"], ln["trim"]), ln["t0"])

    def bed(gen, a, b, gain, fi=0.4, fo=0.8):
        m = A.norm(gen(b - a + 0.1)[:int((b - a) * SR)], 1.0)
        A.add(music, ALC.fades(m, fi, fo), a, gain)

    def ad(x, t, g):
        A.add(sfx, x, t, g)

    def span(name):
        return S[name]["t0"], S[name]["t1"]

    # ---- music
    bed(A.cue_Z1, 0.0, S["date"]["t0"] + 0.3, 0.30, fi=0.02, fo=0.4)                            # dread under the fall
    bed(A.cue_Z4, S["date"]["t0"] - 0.1, S["strike"]["t0"] + 0.2, 0.24, fi=0.5, fo=0.3)          # calm, uneasy flight
    bed(lambda d: A.cue_Z8(d), S["strike"]["t0"], S["landing"]["t0"] + 0.2, 0.30, fi=0.05, fo=0.4)   # storm / break-up / fall
    bed(lambda d: A.cue_Z5(d, lonely=True), S["landing"]["t0"], S["father"]["t0"] + 0.3, 0.30, fi=0.3, fo=0.5)
    bed(A.cue_Z3, S["father"]["t0"], S["rescue"]["t0"] + 0.2, 0.24, fi=0.5, fo=0.4)               # she keeps going
    bed(A.cue_Z7, S["rescue"]["t0"], S["survivor"]["t0"] + 0.3, 0.24, fi=0.2, fo=0.5)
    bed(lambda d: A.cue_Z6(d, sad=True), S["survivor"]["t0"], S["protect"]["t0"] + 0.2, 0.26, fi=0.2, fo=0.4)
    bed(A.cue_Z6, S["protect"]["t0"] - 0.1, total + 0.8, 0.26, fi=0.6, fo=1.6)

    # ---- the falls: wind rush + rain, distant thunder on the flickers
    for name in ("hook_fall", "fall"):
        a, b = span(name)
        ad(ALC.fades(wind_rush(b - a + 0.3), 0.05, 0.3), a, 0.9)
        ad(ALC.fades(rain_bed(b - a + 0.3, 1.4), 0.05, 0.3), a, 0.5)
        for tf in S[name]["flashes"]:
            ad(thunder(3.0, close=False), tf + 0.15, 0.8)
    ad(A.SFX["title hit"](), 0.08, 0.55)
    ad(A.SFX["title hit"](), M.wt(0, "survived") - 0.05, 0.4)
    # ---- flight + cabin
    a, b = S["date"]["t0"], S["strike"]["t0"]
    ad(ALC.fades(engine_hum(b - a + 0.2), 0.3, 0.2), a, 0.55)
    ad(ALC.fades(rain_bed(b - a, 0.5), 0.3, 0.3), a, 0.3)
    ad(ALC.whoosh(), S["date"]["t0"] - 0.25, 0.45)
    ad(ALC.whoosh(), S["cabin"]["t0"] - 0.25, 0.35)
    ad(A.SFX["soft shimmer"](), S["cabin"]["t0"] + 0.1, 0.5)
    ad(thunder(2.5, close=False), L[2]["t0"] - 0.35, 0.7)                                      # the window flicker
    # ---- strike + break-up
    tb = M.bolt_time()
    ad(thunder(4.0, close=True), tb, 1.0)
    ad(zap(0.6), tb, 0.6)
    ad(A.SFX["stinger"](), tb, 0.5)
    ad(thunder(3.0, close=False), tb + 0.6, 0.5)
    a, b = span("breakup")
    ts = M.wt(3, "broke") - 0.1
    ad(A.metal_hit(140, 1.6, 6) * 0.9, ts, 0.9)
    ad(A.creak(1.2, 70), ts + 0.05, 0.6)
    ad(A.glass(1.4, 30), ts + 0.1, 0.4)
    ad(ALC.fades(fire_roar(b - ts + 0.3), 0.05, 0.3), ts, 0.5)
    ad(ALC.fades(wind_rush(b - a + 0.2, 0.7), 0.1, 0.2), a, 0.6)
    # ---- landing (foliage crash), jungle beds
    a, b = span("landing")
    ad(A.crackle(1.2) * 1.2, a + 0.15, 0.7)
    ad(A.SFX["thud"](), a + 0.35, 0.8)
    ad(ALC.fades(bird_calls(b - a + 0.3, 2.0), 0.3, 0.3), a + 0.2, 0.45)
    jung_a, jung_b = S["alone"]["t0"], S["rescue"]["t0"]
    ad(ALC.fades(insects(jung_b - jung_a), 0.6, 0.5), jung_a, 0.5)
    ad(ALC.fades(bird_calls(jung_b - jung_a, 0.8), 0.4, 0.4), jung_a, 0.45)
    ad(ALC.fades(stream(jung_b - S["father"]["t0"]), 0.6, 0.4), S["father"]["t0"], 0.6)
    ad(A.SFX["soft shimmer"](), S["father"]["t0"] + 0.05, 0.7)                                  # memory inset
    ad(ALC.blip(880, 1320), M.wt(6, "follow"), 0.35)
    # ---- montage
    a, b = span("walk")
    ad(A.footsteps(b - a, rate=3.8) * 0.5 + A.crackle(b - a) * 0.4, a, 0.6)
    for name in ("wade", "swim"):
        a, b = span(name)
        for k in range(3):
            ad(splash(0.5), a + k * (b - a) / 3, 0.55)
    for name in ("walk", "wade", "swim", "days"):
        ad(ALC.whoosh(), S[name]["t0"] - 0.22, 0.35)
    prev = 1
    for k in range(int((S["days"]["t1"] - S["walk"]["t0"]) * FPS_A)):
        t = S["walk"]["t0"] + k / FPS_A
        d = int(M.day_value(t))
        if d != prev:
            ad(A.tick(), t, 0.7)
            prev = d
    ad(A.SFX["title hit"](), M.wt(7, "11") - 0.03, 0.45)
    # ---- rescue, survivor card
    a, b = span("rescue")
    ad(ALC.fades(A.SFX["lantern hiss"]()[:int((b - a) * SR)], 0.3, 0.3), a, 0.5)
    ad(ALC.fades(insects(b - a) * 0.7, 0.3, 0.3), a, 0.5)
    ad(A.footsteps(1.0, rate=3.0), M.wt(8, "rescued") - 0.3, 0.45)
    ad(A.SFX["soft shimmer"](), M.wt(8, "rescued"), 0.6)
    ad(A.SFX["low sting"](), S["survivor"]["t0"], 0.6)
    # ---- today
    ad(ALC.whoosh(), S["protect"]["t0"] - 0.25, 0.5)
    ad(ALC.fades(bird_calls(total - S["protect"]["t0"], 1.5), 0.4, 0.8), S["protect"]["t0"], 0.4)
    ad(A.SFX["title hit"](), M.wt(9, "today") - 0.05, 0.4)
    ad(ALC.blip(1320, 1760), M.wt(9, "protects"), 0.5)
    ad(ALC.whoosh(), S["station"]["t0"] - 0.25, 0.4)
    ad(A.SFX["soft shimmer"](), L[10]["t1"] + 0.3, 1.0)

    env = np.convolve(np.abs(voice), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")
    duck = 1.0 - 0.5 * np.clip(env / 0.05, 0, 1)
    mix = voice + music * duck + sfx * 0.8 * (1.0 - 0.25 * np.clip(env / 0.05, 0, 1))
    pre = os.path.join(MIXD, f"jk_premix_v{v}.wav")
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


FPS_A = 30

if __name__ == "__main__":
    import sys
    build(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
