"""Audio for "The Unsolved Homework" Short: narrator (Kokoro), original synthesised music beds (our audio_museum cue
generators), SFX synced to the visual beats in homework_short.py, ducking, two-pass loudnorm -14 LUFS / TP -1.5 dBTP.
build(v) -> 10_Audio/mix/hw_mix_v{v}.wav (reused if it exists, never overwritten)."""
import json
import os
import subprocess

import numpy as np
import soundfile as sf

import audio_lc as ALC
import homework_short as M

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


def scratch(d, lo=2500, hi=7000, rate=6):
    """Chalk / pencil: band-passed noise in short strokes."""
    n = A.bp(A.noise(d), lo, hi)
    gate = (np.sin(2 * np.pi * rate * A.t_(d)) > -0.2).astype(float)
    return n * A.lp(gate, 40) * 0.3


def build(v):
    os.makedirs(MIXD, exist_ok=True)
    out = os.path.join(MIXD, f"hw_mix_v{v}.wav")
    if os.path.exists(out):
        print("reuse", out)
        return out
    L, total = M.timeline()
    S = {s["name"]: s for s in M.shots()}
    wt = lambda i, w: M.word_t(i, M.word_idx(i, w))  # noqa: E731
    N = int((total + 1.0) * SR)
    voice, music, sfx = np.zeros(N), np.zeros(N), np.zeros(N)
    for ln in L:
        A.add(voice, voice_line(ln["i"], ln["trim"]), ln["t0"])

    def bed(gen, a, b, gain, fi=0.4, fo=0.8):
        m = A.norm(gen(b - a + 0.1)[:int((b - a) * SR)], 1.0)
        A.add(music, ALC.fades(m, fi, fo), a, gain)
    bed(lambda d: A.cue_Z5(d), 0.0, L[6]["t0"] + 0.1, 0.24, fi=0.05, fo=0.6)              # curious, forward
    bed(A.cue_Z4, L[6]["t0"] - 0.2, L[9]["t0"] + 0.1, 0.26, fi=0.6, fo=0.3)                 # quiet tension: the door
    bed(A.cue_Z7, L[9]["t0"], L[13]["t0"] + 0.4, 0.24, fi=0.2, fo=0.8)                      # the reveal: bright
    bed(A.cue_Z6, L[13]["t0"] - 0.2, total + 0.8, 0.24, fi=0.8, fo=1.8)                     # warm ending

    ad = lambda x, t, g: A.add(sfx, x, t, g)  # noqa: E731
    ad(A.footsteps(S["hook_board"]["t0"], rate=6.0), 0.0, 0.45)                     # hook: running down the corridor
    ad(A.SFX["rewind whoosh"](), 0.0, 0.5)
    for name in ("hook_board", "intro", "board", "notebook", "desk", "weeks", "neyman", "shock", "binder", "phd", "legend"):
        w = ALC.whoosh()
        ad(w, S[name]["t0"] - len(w) / SR + 0.04, 0.45)
    ad(scratch(2.4, 2500, 7000, 5), S["board"]["t0"] + 0.6, 0.5)          # chalk
    ad(scratch(1.6, 2500, 7000, 5), S["hook_board"]["t0"] + 0.2, 0.4)
    ad(scratch(S["notebook"]["t1"] - S["notebook"]["t0"] - 0.3, 3000, 8000, 8), S["notebook"]["t0"] + 0.1, 0.45)  # pencil
    ad(A.SFX["crinkle"](), S["desk"]["t0"] + 0.5, 0.5)
    ad(A.SFX["crinkle"](), S["desk"]["t0"] + 1.5, 0.45)
    for k, tc in enumerate(S["solved"]["checks"]):
        ad(ALC.blip(1320 + 200 * k, 1760 + 260 * k), tc, 0.6)
    ad(A.SFX["clock tick x2"](), S["weeks"]["t0"] + 0.2, 0.6)
    ad(A.SFX["low sting"](), S["weeks"]["t0"] - 0.05, 0.6)
    t8 = L[7]["t0"]
    for tb in (t8 - 0.05, t8 + 0.3, t8 + 0.65, t8 + 1.35, t8 + 1.7):     # same beats as homework_short.bang_fx
        ad(A.knock(0.3), tb, 1.0)
        ad(A.SFX["thud"](), tb, 0.35)
    ad(A.SFX["soft shimmer"](), S["neyman"]["t0"] + 0.35, 0.7)
    ad(A.SFX["title hit"](), wt(9, "unsolved") - 0.02, 0.5)
    for k in range(2):
        ad(A.SFX["stamp"](), wt(9, "unsolved") + 0.12 * k, 0.9)
    r = A.riser(1.2)
    ad(r, S["binder"]["t0"] - len(r) / SR, 0.25)
    for k in range(2):
        ad(A.SFX["crinkle"](), S["binder"]["t0"] + (S["binder"]["t1"] - S["binder"]["t0"]) * (0.12 + 0.25 * k), 0.4)
    ad(A.SFX["heroic sting"](), S["phd"]["t0"] - 0.02, 0.7)
    ad(A.SFX["stamp"](), S["legend"]["stamp"], 0.9)
    ad(A.SFX["soft shimmer"](), L[13]["t1"] + 0.3, 1.0)

    env = np.convolve(np.abs(voice), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")
    duck = 1.0 - 0.5 * np.clip(env / 0.05, 0, 1)
    mix = voice + music * duck + sfx * 0.8
    pre = os.path.join(MIXD, f"hw_premix_v{v}.wav")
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


if __name__ == "__main__":
    import sys
    build(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
