"""Episode driver: timed scene list, shared overlay (HUD + day counter + on-screen text), scene registry, render CLI.

python3 episode.py render S02 [S03 ...] [--preview]   -> renders/shots/<shot>_v1.mp4 and renders/S##_v1.mp4
python3 episode.py list
"""
import json
import math
import os
import sys
import time

from anim import RENDERS, ROOT, SHOTS, concat, ease_out, render_shot

from anim import EP, EPISODES
TIMED = json.load(open(os.path.join(ROOT, EPISODES[EP][1])))
SC = {s["id"]: s for s in TIMED["scenes"]}
ORDER = [s["id"] for s in TIMED["scenes"]]
REGISTRY = {}
# scenes re-cut after their first render get a new version; earlier files are kept, never overwritten
VERSIONS = {"S14": 2, "S21": 2}
if EP == "airport":   # S02 shot 1a was rendered before the low-grain switch
    VERSIONS.update({"S02": 2, "S12": 2})   # S12: phone alert text overflowed (watch pass 1)
if EP == "mall":   # mall watch pass 1 re-cuts (VISUAL_BIBLE_v4)
    VERSIONS.update({"S22": 2, "S23": 2, "S50": 2, "S63": 2, "S77": 2, "S87": 2, "S97": 2, "S01": 2, "S02": 2})


def ver(sid):
    return VERSIONS.get(sid, 1)


def scene(sid):
    def deco(fn):
        REGISTRY[sid] = fn
        return fn
    return deco


def prev_scene(sid):
    i = ORDER.index(sid)
    return SC[ORDER[i - 1]] if i > 0 else None


def shots_of(sid):
    return SC[sid]["shot_list"]


# ---------------------------------------------------------------- overlay
HUD_ANIM = 0.6


def make_overlay(sid, shot_start, texts=None, stamp=None, extra=None):
    """Overlay for a shot that starts at shot_start (s, absolute). texts: list of dicts
    {text, x, y, size, t0, t1, anchor, fill} (t relative to shot). stamp: dict(x, y, t0, angle, scale).
    HUD values ease from the previous scene's values over 0.6 s at the start of the scene."""
    s = SC[sid]
    p = prev_scene(sid)
    hud_to = s.get("hud")
    hud_from = (p.get("hud") if p else None) or hud_to
    t_scene0 = s["start"]

    def ov_fn(ov, t, u):
        ta = shot_start + t - t_scene0
        if hud_to:
            k = ease_out(ta / HUD_ANIM) if hud_from != hud_to else 1.0
            vals = {key: int(round(hud_from.get(key, v) + (v - hud_from.get(key, v)) * k)) for key, v in hud_to.items()}
            pulse = 0.35 + 0.65 * abs(math.sin(ta * math.pi * 1.3))   # ~78 bpm
            ov.hud(s.get("day"), vals, pulse=pulse)
        for tx in texts or []:
            if tx.get("t0", 0) <= t < tx.get("t1", 1e9):
                pop = ease_out((t - tx.get("t0", 0)) / 0.18)
                ov.text(tx["text"], tx.get("x", 960), tx.get("y", 150), tx.get("size", 110) * (0.85 + 0.15 * pop),
                        fill=tx.get("fill", (0xFF, 0xF1, 0xD6)), stroke=tx.get("stroke", 8), anchor=tx.get("anchor", "mt"))
        if stamp and t >= stamp.get("t0", 0.0):
            k = (t - stamp.get("t0", 0)) / 0.22
            sc = 1.6 - 0.6 * ease_out(k) + (0.06 * math.sin(min(1, k) * math.pi) if k < 1.5 else 0)
            ov.stamp(stamp["x"], stamp["y"], angle=stamp.get("angle", -12), scale=stamp.get("scale", 0.85) * sc)
        if extra:
            extra(ov, t, u)

    def key(t):
        ta = shot_start + t - t_scene0
        k = [round(ta * 24) if (hud_to and hud_from != hud_to and ta < HUD_ANIM + 0.05) else -1]
        if hud_to and any(v < 10 for v in hud_to.values()):
            k.append(round(ta * 12))
        for tx in texts or []:
            k.append(tx.get("t0", 0) <= t < tx.get("t1", 1e9))
            if 0 <= t - tx.get("t0", 0) < 0.2:
                k.append(round(t * 24))
        if stamp:
            k.append(t >= stamp.get("t0", 0))
            if 0 <= t - stamp.get("t0", 0) < 0.5:
                k.append(round(t * 24))
        if extra:
            k.append(round(t * 24))
        return tuple(k)
    return ov_fn, key


# ---------------------------------------------------------------- render
def _render_one(args):
    sid, idx, preview = args
    shot = build_scene(sid)[idx]
    out = os.path.join(SHOTS, f"{shot.name}_v{ver(sid)}.mp4")
    if os.path.exists(out) and not preview:
        return out, 0.0
    t = time.time()
    prev_dir = os.environ.get("SCRATCH", "/tmp") + "/previews"
    render_shot(shot, out if not preview else os.path.join(prev_dir, f"{shot.name}_preview.mp4"),
                preview_every=12 if preview else 0, scale=0.5 if preview else 1.0)
    return out, time.time() - t


def build_scene(sid):
    import importlib
    importlib.import_module(EPISODES[EP][2])  # registers scene builders
    return REGISTRY[sid](SC[sid])


def render_scenes(sids, preview=False, procs=4):
    import multiprocessing as mp
    jobs = []
    for sid in sids:
        jobs += [(sid, i, preview) for i in range(len(build_scene(sid)))]
    with mp.get_context("fork").Pool(procs) as pool:
        for out, dt in pool.imap_unordered(_render_one, jobs):
            print("shot", os.path.basename(out), round(dt, 1), "s", flush=True)
    if preview or EP == "airport":     # airport: lean disk mode, no scene copies (assemble reads the shots directly)
        return
    for sid in sids:
        paths = [os.path.join(SHOTS, f"{sh.name}_v{ver(sid)}.mp4") for sh in build_scene(sid)]
        out = os.path.join(RENDERS, f"{sid}_v{ver(sid)}.mp4")
        if not os.path.exists(out):
            concat(paths, out)
        print("scene", out, flush=True)


def main():
    cmd = sys.argv[1]
    if cmd == "render":
        ids = [a for a in sys.argv[2:] if not a.startswith("--")]
        render_scenes(ids, preview="--preview" in sys.argv)
    elif cmd == "stills":
        # contact sheet: one frame per shot at 60% of its duration
        from PIL import Image, ImageDraw
        from anim import render_still
        ids = [a for a in sys.argv[2:] if not a.startswith("--")]
        shots = [s for sid in ids for s in build_scene(sid)]
        tw = int(os.environ.get("STILL_W", "640"))
        th = tw * 9 // 16
        cols = 3 if tw >= 640 else 8
        rows = (len(shots) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * tw, rows * (th + 20)), (16, 14, 22))
        d = ImageDraw.Draw(sheet)
        for i, sh in enumerate(shots):
            im = render_still(sh, sh.dur * 0.6).resize((tw, th))
            sheet.paste(im, ((i % cols) * tw, (i // cols) * (th + 20)))
            d.text(((i % cols) * tw + 4, (i // cols) * (th + 20) + th + 2), sh.name, fill=(240, 230, 200))
        out = os.environ.get("SCRATCH", "/tmp") + "/stills_" + "_".join(ids[:3]) + ".png"
        sheet.save(out)
        print(out)
    elif cmd == "list":
        import importlib
        importlib.import_module(EPISODES[EP][2])
        for sid in ORDER:
            print(sid, "done" if sid in REGISTRY else "-", SC[sid]["dur"])


if __name__ == "__main__":
    import episode
    episode.main()
