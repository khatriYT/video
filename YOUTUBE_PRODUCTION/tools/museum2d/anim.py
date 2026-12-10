"""Shot animation engine.

A Shot = cached lit background plate + an animated actor layer (characters, props, fx drawn per frame on a
transparent Canvas, 'on twos' = 12 drawings/s) + per-frame camera move + overlay (HUD, text, stamps) + grain.
Frames are piped to ffmpeg. Shots render in parallel processes; a scene clip is the concat of its shots.
"""
import hashlib
import math
import os
import random
import subprocess

import numpy as np
from PIL import Image

from gfx import C, Canvas

FPS = 24
W, H = 1920, 1080
# EP=castle selects the castle episode; default is the museum episode
EPISODES = {"museum": ("zombie_museum_s1e1", "museum_scenes_timed_v2.json", "scenes_museum"),
            "castle": ("zombie_castle_s1e2", "castle_scenes_timed_v1.json", "scenes_castle"),
            "mall": ("zombie_mall_s1e3", "mall_scenes_timed_v2.json", "scenes_mall"),
            "airport": ("zombie_airport_s1e4", "airport_scenes_timed_v1.json", "scenes_airport")}
EP = os.environ.get("EP", "museum")
GRAIN_K = 0.25 if EP == "airport" else 1.0
SHOT_CRF = "20" if EP == "airport" else "14"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../01_PROJECTS", EPISODES[EP][0])
RENDERS = os.path.join(ROOT, "renders")
PLATES = os.path.join(RENDERS, "plates")
SHOTS = os.path.join(RENDERS, "shots")


# ---------------------------------------------------------------- easing / motion helpers
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def lerp(a, b, t):
    if isinstance(a, (tuple, list)):
        return tuple(lerp(x, y, t) for x, y in zip(a, b))
    return a + (b - a) * t


def pose_lerp(p0, p1, t):
    out = dict(p0)
    for k, v in p1.items():
        out[k] = lerp(p0.get(k, v), v, t) if k in p0 else v
    return out


def wobble(t, f=1.0, seed=0):
    """Smooth pseudo-noise in [-1, 1]."""
    r = random.Random(seed)
    ph = [r.uniform(0, 6.283) for _ in range(3)]
    return (math.sin(t * f * 6.283 + ph[0]) * 0.5 + math.sin(t * f * 2.7 * 6.283 + ph[1]) * 0.3 +
            math.sin(t * f * 5.3 * 6.283 + ph[2]) * 0.2)


def blink(t, seed=0):
    """Eyelid closure 0..1; blinks every 2-5 s (brief rule), 0.15 s long."""
    r = random.Random(seed * 7919 + 13)
    tt = r.uniform(0.3, 2.0)
    while tt < t + 1:
        if 0 <= t - tt < 0.15:
            return math.sin((t - tt) / 0.15 * math.pi)
        tt += r.uniform(2.0, 5.0)
    return 0.0


def breathe(pose, t, seed=0, amt=1.0):
    p = dict(pose or {})
    b = math.sin(t * 2 * math.pi / 3.2 + seed)
    p["head"] = p.get("head", 0) + b * 2.0 * amt
    for s, sg in (("armL", -1), ("armR", 1)):
        a1, a2 = p.get(s, (sg * 12, sg * 6))
        p[s] = (a1 + sg * b * 2.5 * amt, a2 + sg * b * 2 * amt)
    return p


def walk(t, speed=1.6, stride=26, lean=4, arm=22, phase=0.0, limp=0.0):
    """Walk cycle pose + vertical bob (px at k=1). limp>0: shorter, slower step on the right leg + dip."""
    ph = (t * speed + phase) * 2 * math.pi
    s = math.sin(ph)
    c = math.cos(ph)
    sR = s * (1 - limp * 0.6)
    pose = dict(lean=lean + limp * 6 * max(0, -s), legL=(stride * s, -max(0, -c) * 40 - 4),
                legR=(-stride * sR, -max(0, c) * 40 * (1 - limp * 0.5) - 4),
                armL=(-arm * s - 8, -10), armR=(arm * s + 8, 10), head=-lean * 0.4)
    bob = -abs(math.sin(ph)) * 6 + (limp * 10 * max(0, s))
    return pose, bob


def run(t, speed=2.6, phase=0.0):
    p, bob = walk(t, speed, stride=40, lean=14, arm=48, phase=phase)
    p["armL"] = (p["armL"][0], -70)
    p["armR"] = (p["armR"][0], 70)
    return p, bob * 2


def shake(t, amp, seed=0, f=11.0):
    return (wobble(t, f, seed) * amp, wobble(t, f, seed + 5) * amp)


# ---------------------------------------------------------------- lighting helpers for actor layers
def lightmap_array(ambient, lights):
    """Same model as Canvas.lightmap, evaluated once at 1080p for multiplying actor layers."""
    yy, xx = np.mgrid[0:H:2, 0:W:2].astype(np.float32)
    lm = np.ones((yy.shape[0], yy.shape[1], 3), np.float32) * C(ambient)
    for (x, y, r, col, k) in lights:
        d = np.sqrt((xx - x) ** 2 + (yy - y) ** 2) / r
        lm += (np.clip(1 - d, 0, 1) ** 1.6 * k)[..., None] * C(col)
    im = Image.fromarray(np.clip(lm / 2 * 255, 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
    return np.asarray(im, np.float32) / 255 * 2


# ---------------------------------------------------------------- camera
class Cam:
    """zoom z (1 = full frame), centre (cx, cy) in frame px; animated from a to b with easing; optional shake."""

    def __init__(self, a=(1.0, 960, 540), b=None, shake_amp=0.0, curve=ease):
        self.a, self.b = a, b or a
        self.shake, self.curve = shake_amp, curve

    def at(self, u, t):
        z, cx, cy = lerp(self.a, self.b, self.curve(u))
        if self.shake:
            dx, dy = shake(t, self.shake, 3)
            cx, cy = cx + dx, cy + dy
        hw, hh = W / 2 / z, H / 2 / z
        cx = clamp(cx, hw, W - hw)
        cy = clamp(cy, hh, H - hh)
        return (cx - hw, cy - hh, cx + hw, cy + hh)


# ---------------------------------------------------------------- shot
class Shot:
    def __init__(self, name, dur, plate=None, plate_key=None, actors=None, light=None, cam=None, overlay=None,
                 grain=0.045, vignette=0.38, twos=True, post=None, ov_key=None):
        """plate(): returns PIL RGB 1920x1080 (lit, no grain); cached by plate_key.
        actors(cv, t, u): draw on a transparent Canvas at time t (s), u = t/dur.
        light: (ambient, lights) multiplied onto the actor layer.  overlay(ov, t, u): HUD/text on an Overlay.
        post(img_float, t, u): optional full-frame effect after composite (colour drain, flashes)."""
        self.name, self.dur = name, dur
        self.plate_fn, self.plate_key = plate, plate_key or name
        self.actors, self.light, self.cam = actors, light, cam or Cam()
        self.overlay, self.grain, self.vignette, self.twos, self.post = overlay, grain, vignette, twos, post
        self.ov_key = ov_key or (lambda t: 0)   # overlay is re-drawn only when this key changes

    def nframes(self):
        return max(1, int(round(self.dur * FPS)))


def plate_image(shot):
    os.makedirs(PLATES, exist_ok=True)
    here = os.path.dirname(os.path.abspath(__file__))
    src = b"".join(open(os.path.join(here, f), "rb").read() for f in ("envs.py", "envs_castle.py", "envs_mall.py", "envs_airport.py",
                                                                         "rig.py", "rig_mall.py")
                   if os.path.exists(os.path.join(here, f)))
    ver = hashlib.md5(src).hexdigest()[:6]     # any change to the plate code gives fresh plates; old ones are left alone
    p = os.path.join(PLATES, f"{shot.plate_key}_{ver}.png")
    if not os.path.exists(p):
        img = shot.plate_fn() if shot.plate_fn else Image.new("RGB", (W, H), (0, 0, 0))
        img.save(p)
    return np.asarray(Image.open(p).convert("RGB"), np.float32) / 255


_VIG = None


def vignette_mask(k):
    global _VIG
    if _VIG is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        _VIG = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    return (1 - k * np.clip(_VIG - 0.45, 0, 1) ** 1.5)[..., None]


def render_shot(shot, out_path, preview_every=0, scale=1.0):
    """Render a shot to an mp4 (intermediate: CRF 14). scale<1 renders a quick low-res preview."""
    from hud import Overlay
    plate = plate_image(shot)
    lm = lightmap_array(*shot.light) if shot.light else None
    n = shot.nframes()
    ow, oh = int(W * scale) // 2 * 2, int(H * scale) // 2 * 2
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    tmp = out_path + ".part.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                           f"{ow}x{oh}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf",
                           SHOT_CRF, "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    cache_key, cache = None, None
    ov_cache = [object(), None]
    rng = np.random.default_rng(int(hashlib.md5(shot.name.encode()).hexdigest()[:8], 16))
    for f in range(n):
        t = f / FPS
        u = f / max(1, n - 1)
        ta = math.floor(t * 12) / 12 if shot.twos else t
        frame = plate.copy()
        if shot.actors:
            if ta != cache_key:
                cv = Canvas(seed=1, transparent=True)
                shot.actors(cv, ta, ta / shot.dur)
                rgb, a = cv.layer()
                if lm is not None:
                    rgb = rgb * lm
                cache_key, cache = ta, (rgb, a)
            rgb, a = cache
            frame = frame * (1 - a[..., None]) + rgb
        if shot.post:
            frame = shot.post(frame, t, u)
        x0, y0, x1, y1 = shot.cam.at(u, t)
        im = Image.fromarray((np.clip(frame, 0, 1) * 255).astype(np.uint8))
        if (x0, y0, x1, y1) != (0, 0, W, H):
            im = im.resize((W, H), Image.BICUBIC, box=(x0, y0, x1, y1))
        if shot.overlay:
            k = shot.ov_key(t)
            if k != ov_cache[0]:
                ov = Overlay()
                shot.overlay(ov, t, u)
                ov_cache[:] = [k, ov.im.resize((W, H), Image.LANCZOS)]
            im = im.convert("RGBA")
            im.alpha_composite(ov_cache[1])
            im = im.convert("RGB")
        a = np.asarray(im, np.float32) / 255
        a = a * vignette_mask(shot.vignette)
        g = rng.normal(0, shot.grain * GRAIN_K, (H // 2, W // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1)
        a = np.clip(a + g * (0.6 + 0.4 * a), 0, 1)
        out = Image.fromarray((a * 255).astype(np.uint8))
        if scale != 1.0:
            out = out.resize((ow, oh), Image.BILINEAR)
        ff.stdin.write(out.tobytes())
        if preview_every and f % preview_every == 0:
            out.save(out_path.replace(".mp4", f"_f{f:04d}.png"))
    ff.stdin.close()
    ff.wait()
    os.replace(tmp, out_path)
    return out_path


def concat(paths, out_path):
    lst = out_path + ".txt"
    with open(lst, "w") as fh:
        for p in paths:
            fh.write(f"file '{os.path.abspath(p)}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                    out_path], check=True)
    os.remove(lst)
    return out_path


# ---------------------------------------------------------------- sprites (crowds, repeated props)
_SPRITES = {}


def sprite(key, draw, w, h, anchor):
    """Render draw(cv) once on a w x h transparent canvas; anchor = (x, y) in that canvas (frame px).
    Returned sprite blits with Canvas.blit at any position. Cached per process."""
    if key not in _SPRITES:
        cv = Canvas(W=w, H=h, seed=1, transparent=True)
        draw(cv)
        _SPRITES[key] = (cv.img, cv.alpha, (anchor[0] * cv.S, anchor[1] * cv.S))
    return _SPRITES[key]


def render_still(shot, t):
    """One composited frame at time t (for contact sheets / QC), without grain."""
    from hud import Overlay
    plate = plate_image(shot)
    frame = plate.copy()
    u = t / shot.dur
    if shot.actors:
        cv = Canvas(seed=1, transparent=True)
        shot.actors(cv, t, u)
        rgb, a = cv.layer()
        if shot.light:
            rgb = rgb * lightmap_array(*shot.light)
        frame = frame * (1 - a[..., None]) + rgb
    if shot.post:
        frame = shot.post(frame, t, u)
    x0, y0, x1, y1 = shot.cam.at(u, t)
    im = Image.fromarray((np.clip(frame, 0, 1) * 255).astype(np.uint8))
    if (x0, y0, x1, y1) != (0, 0, W, H):
        im = im.resize((W, H), Image.BICUBIC, box=(x0, y0, x1, y1))
    if shot.overlay:
        ov = Overlay()
        shot.overlay(ov, t, u)
        im = ov.onto(im)
    return im
