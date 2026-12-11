"""YouTube Short (1080x1920, 30 fps, ~38 s): "She Fell From the Sky" - the TRUE story of Juliane Koepcke (LANSA 508, 1971).
Every narrated or on-screen claim maps to 01_PROJECTS/short_fell_from_sky/facts_v1.json (F1-F7); see VISUAL_BIBLE_v1.md.
High-graphics build: native vertical EEVEE plates (sets_jk.py) + lit 2D cast (cel shadow, rim, contact shadow), particles,
lightning, plane break-up, per-act grade, bloom, vignette, grain, karaoke captions.
  python3 koepcke_short.py tts | timeline | stills [t ...] | render     (OUTV=n for render; exports are never overwritten)
"""
import functools
import json
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
import soundfile as sf
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lie_counter as LC  # noqa: E402  (font helper, cast rig with SWEEP_SOFT=True)
from jk_lines import LINES, VOICE  # noqa: E402

C = LC.C
font = LC.font
PROJ = os.path.abspath(os.path.join(HERE, "../../01_PROJECTS/short_fell_from_sky"))
PL = os.path.join(PROJ, "renders/plates")
SCR = os.environ.get("SCRATCH", "/tmp")
W, H, FPS = 1080, 1920, 30
PW, PH = 1242, 2208
LEAD = 0.1
YEL = (255, 214, 64)
AFF = Image.Transform.AFFINE


def lpath(i):
    return os.path.join(PROJ, "10_Audio/lines_v1", f"J{i + 1:02d}_v1.wav")


def cmd_tts():
    from kokoro_onnx import Kokoro
    os.makedirs(os.path.dirname(lpath(0)), exist_ok=True)
    k = Kokoro("/home/user/kokoro/kokoro-v1.0.onnx", "/home/user/kokoro/voices-v1.0.bin")
    for i, ln in enumerate(LINES):
        if not os.path.exists(lpath(i)):
            a, sr = k.create(ln[0], voice=VOICE[0], speed=VOICE[1], lang="en-us")
            sf.write(lpath(i), a, sr)
    print("tts ok")


@functools.lru_cache(None)
def timeline():
    t, out = LEAD, []
    for i, (say, cap, pause, _) in enumerate(LINES):
        a, sr = sf.read(lpath(i))
        if a.ndim > 1:
            a = a.mean(1)
        nz = np.nonzero(np.abs(a) > 0.01)[0]                 # trim TTS silence at both ends
        d = (nz[-1] - nz[0]) / sr if len(nz) else len(a) / sr
        out.append(dict(i=i, cap=cap or say, t0=t, t1=t + d, end=t + d + pause, trim=(nz[0] if len(nz) else 0) / sr))
        t = t + d + pause
    return out, t


def word_t(i, k):
    """Start time of caption word k of line i (char-weighted estimate, same as the captions)."""
    ln = timeline()[0][i]
    words = ln["cap"].split()
    wts = [len(w) + 3 for w in words]
    return ln["t0"] + (ln["t1"] - ln["t0"]) * 0.97 * sum(wts[:k]) / sum(wts)


def word_idx(i, word):
    words = [w.strip(".,?!:").lower() for w in timeline()[0][i]["cap"].split()]
    return words.index(word.lower())


def wt(i, w):
    return word_t(i, word_idx(i, w))


def clamp01(x):
    return 0.0 if x < 0 else 1.0 if x > 1 else x


def ease(x):
    x = clamp01(x)
    return x * x * (3 - 2 * x)


def eout(x):
    x = clamp01(x)
    return 1 - (1 - x) ** 3


def lerp(a, b, k):
    return a + (b - a) * k


# ------------------------------------------------------------------ plates + camera
@functools.lru_cache(maxsize=40)
def plate(name):
    im = Image.open(os.path.join(PL, name + ".png")).convert("RGBA")
    if name in ("canopy_day", "station_day"):                  # deepen the flat haze sky toward blue (top of the plate)
        g = Image.linear_gradient("L").resize((PW, PH)).point(lambda v: int(255 * clamp01(1 - v / 255 / 0.22) ** 1.4))
        tint = ImageChops.multiply(im.convert("RGB"), Image.new("RGB", (PW, PH), (128, 170, 232)))
        im = Image.composite(tint, im.convert("RGB"), g).convert("RGBA")
    if name == "station_day":                                   # dappled leaf shadows so the open lawn is not flat
        import random
        rnd = random.Random(11)
        m = Image.new("L", (PW, PH), 0)
        d = ImageDraw.Draw(m)
        for _ in range(70):
            y = rnd.uniform(1560, PH)
            k = (y - 1480) / (PH - 1480)                            # nearer the camera: bigger blotches
            w = rnd.uniform(60, 200) * (0.5 + 1.6 * k)
            x = rnd.uniform(-100, PW + 100)
            d.ellipse([x - w, y - w * 0.28, x + w, y + w * 0.28], fill=int(rnd.uniform(120, 255)))
        m = m.filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * 0.5))
        rgb = im.convert("RGB")
        im = Image.composite(ImageChops.multiply(rgb, Image.new("RGB", (PW, PH), (120, 150, 125))), rgb, m).convert("RGBA")
    if name == "river_dusk":                                    # grey sky gaps in the canopy read as white holes: warm them to dusk
        rgb = im.convert("RGB")
        top = Image.linear_gradient("L").resize((PW, PH)).point(lambda v: int(255 * clamp01((0.36 - v / 255) / 0.04)))
        m = ImageChops.multiply(rgb.getchannel("B").point(lambda v: 255 if v > 60 else 0), top).filter(ImageFilter.GaussianBlur(2))
        tint = ImageChops.multiply(rgb, Image.new("RGB", (PW, PH), (250, 158, 128)))
        im = Image.composite(tint, rgb, m).convert("RGBA")
    return im


@functools.lru_cache(maxsize=40)
def marks(name):
    p = os.path.join(PL, name + ".json")
    return json.load(open(p)) if os.path.exists(p) else {}


def mk(name, key):
    m = marks(name)[key]
    return m["x"], m["y"], m["ppm"]


class Cam:
    """View of a 1242x2208 plate: centre (cx, cy) in plate px, zoom z (1 = 1:1 px), roll in degrees."""

    def __init__(self, cx=PW / 2, cy=PH / 2, z=1.0, rot=0.0):
        z = max(z, W / PW + 1e-3)
        cw, ch = W / z, H / z
        if not rot:                                   # keep the window inside the plate
            cx = min(max(cx, cw / 2), PW - cw / 2)
            cy = min(max(cy, ch / 2), PH - ch / 2)
        self.cx, self.cy, self.z, self.rot = cx, cy, z, rot

    def coeffs(self):
        s, r = 1 / self.z, math.radians(self.rot)
        a, b, d, e = s * math.cos(r), -s * math.sin(r), s * math.sin(r), s * math.cos(r)
        return (a, b, self.cx - a * W / 2 - b * H / 2, d, e, self.cy - d * W / 2 - e * H / 2)

    def shoot(self, im):
        return im.transform((W, H), AFF, self.coeffs(), resample=Image.BILINEAR)

    def pt(self, x, y):
        r = math.radians(self.rot)
        dx, dy = x - self.cx, y - self.cy
        return (W / 2 + (math.cos(r) * dx + math.sin(r) * dy) * self.z, H / 2 + (-math.sin(r) * dx + math.cos(r) * dy) * self.z)

    def par(self, base, k):
        """A nearer layer's camera: k times this camera's move away from `base` (parallax)."""
        return Cam(base.cx + (self.cx - base.cx) * k, base.cy + (self.cy - base.cy) * k, base.z + (self.z - base.z) * k,
                   self.rot * k)


def bgshot(cam, name):
    return cam.shoot(plate(name)).convert("RGB")


def layer(scene, cam, name, blur=0.0, dy=0):
    """Composite an RGBA plate layer (fg leaves, seat rows) through the camera (dy: extra drop in screen px)."""
    im = cam.shoot(plate(name))
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    scene.paste(im, (0, int(dy)), im)


# ------------------------------------------------------------------ looks (sprite light + grade)
LOOK = {
    "storm": dict(amb=(0.62, 0.68, 0.92), key=(-0.55, -0.83), sh=0.5, shc=(0.42, 0.48, 0.8), rim=(0.8, 0.88, 1.0), rk=0.6,
                  lift=(0.012, 0.018, 0.045), gain=(0.95, 1.0, 1.1), sat=0.9, bloom=0.6, thr=0.68, vig=0.62),
    "cabin": dict(amb=(1.0, 0.92, 0.8), key=(-0.3, -0.95), sh=0.38, shc=(0.62, 0.45, 0.42), rim=(1.0, 0.86, 0.62), rk=0.45,
                  lift=(0.03, 0.02, 0.015), gain=(1.04, 1.0, 0.93), sat=1.02, bloom=0.4, thr=0.78, vig=0.55),
    "dawn": dict(amb=(1.0, 0.93, 0.85), key=(-0.5, -0.86), sh=0.3, shc=(0.6, 0.5, 0.55), rim=(1.0, 0.85, 0.6), rk=0.5,
                 lift=(0.0, 0.0, 0.01), gain=(1.04, 0.99, 0.92), sat=1.12, bloom=0.45, thr=0.8, vig=0.55, con=1.28),
    "jungle": dict(amb=(0.84, 0.9, 0.74), key=(0.55, -0.83), sh=0.45, shc=(0.32, 0.48, 0.42), rim=(1.0, 0.9, 0.6), rk=0.7,
                   lift=(0.0, 0.025, 0.03), gain=(1.08, 1.04, 0.92), sat=1.08, bloom=0.5, thr=0.7, vig=0.55),
    "dusk": dict(amb=(0.74, 0.62, 0.6), key=(-0.9, -0.4), sh=0.5, shc=(0.3, 0.3, 0.52), rim=(1.0, 0.68, 0.32), rk=0.9,
                 lift=(0.02, 0.02, 0.05), gain=(1.08, 0.98, 0.9), sat=1.02, bloom=0.6, thr=0.68, vig=0.6),
    "today": dict(amb=(1.0, 1.0, 0.97), key=(0.6, -0.8), sh=0.32, shc=(0.5, 0.56, 0.72), rim=(1.0, 0.97, 0.86), rk=0.35,
                  lift=(0.0, 0.0, 0.01), gain=(1.03, 1.03, 1.0), sat=1.12, bloom=0.28, thr=0.84, vig=0.35),
}


def _shift(a, sx, sy):
    out = np.zeros_like(a)
    h, w = a.shape
    out[max(0, sy):h + min(0, sy), max(0, sx):w + min(0, sx)] = a[max(0, -sy):h - max(0, sy), max(0, -sx):w - max(0, sx)]
    return out


def _blur(m, r):
    if r < 0.5:
        return m
    im = Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))
    return np.asarray(im).astype(np.float32) / 255


@functools.lru_cache(maxsize=700)
def actor(name, pose, expr, blink, h, flip, look, crop=1.0):
    """Cast sprite scaled to height h (px), lit for `look` (ambient tint, cel shadow away from the key, rim toward it).
    crop < 1 keeps only the top part (seated, wading, swimming)."""
    sp = C.sprite(name, pose, expr, 0, blink)
    sp = sp.crop(sp.getbbox())
    s = h / sp.height
    sp = sp.resize((max(1, int(sp.width * s)), h), Image.LANCZOS)
    if flip:
        sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
    L = LOOK[look]
    a = np.asarray(sp).astype(np.float32) / 255
    al = a[..., 3]
    kx, ky = L["key"]
    d = max(3, int(sp.width * 0.09))
    far = _blur(np.clip(al - _shift(al, int(kx * d), int(ky * d)), 0, 1), d * 0.3)
    rd = max(2, int(sp.width * 0.022))
    rim = _blur(np.clip(al - _shift(al, -int(round(kx * rd)), -int(round(ky * rd))), 0, 1), 1.2)
    rgb = a[..., :3] * np.array(L["amb"], np.float32)
    rgb = rgb * (1 - (far * L["sh"])[..., None] * (1 - np.array(L["shc"], np.float32)))
    rgb = rgb + (rim * L["rk"])[..., None] * np.array(L["rim"], np.float32)
    out = Image.fromarray((np.dstack([np.clip(rgb, 0, 1), al]) * 255).astype(np.uint8), "RGBA")
    if crop < 1:
        out = out.crop((0, 0, out.width, max(1, int(out.height * crop))))
    return out


@functools.lru_cache(maxsize=64)
def _cshadow(w):
    im = Image.new("L", (int(w * 1.4), int(w * 0.5)), 0)
    ImageDraw.Draw(im).ellipse([w * 0.2, w * 0.18, w * 1.2, w * 0.32], fill=165)
    return im.filter(ImageFilter.GaussianBlur(max(1, w * 0.045)))


def blinking(name, t):
    return ((t + (sum(map(ord, name)) % 7) * 0.37) % 3.7) < 0.11


def put_actor(scene, name, expr, fx, fy, h, look, t, pose="idle", flip=False, crop=1.0, shadow=True, blink=True):
    """Feet at (fx, fy) for a full-height h sprite (also when cropped: the cut part is simply not drawn)."""
    hq = max(8, int(h) // 4 * 4)
    sp = actor(name, pose, expr, blink and blinking(name, t), hq, flip, look, crop)
    if shadow:
        m = _cshadow(max(8, int(sp.width * 0.8) // 4 * 4))
        scene.paste((8, 10, 14), (int(fx - m.width / 2), int(fy - m.height / 2)), m)
    scene.paste(sp, (int(fx - sp.width / 2), int(fy - hq)), sp)
    return sp


# ------------------------------------------------------------------ light + particles
@functools.lru_cache(maxsize=16)
def glow(r, col):
    im = Image.new("RGB", (r * 2, r * 2), 0)
    d = ImageDraw.Draw(im)
    for k in range(16, 0, -1):
        rr = r * k / 16
        d.ellipse([r - rr, r - rr, r + rr, r + rr], fill=tuple(int(v * (1 - k / 16) ** 1.8) for v in col))
    return im.filter(ImageFilter.GaussianBlur(r * 0.06))


def screen_at(scene, sp, cx, cy, k=1.0):
    """Additive-looking (screen) blend of a small RGB light sprite centred at (cx, cy)."""
    x0, y0 = int(cx - sp.width / 2), int(cy - sp.height / 2)
    box = (max(0, x0), max(0, y0), min(W, x0 + sp.width), min(H, y0 + sp.height))
    if box[0] >= box[2] or box[1] >= box[3] or k <= 0.01:
        return
    g = sp.crop((box[0] - x0, box[1] - y0, box[2] - x0, box[3] - y0))
    if k < 0.999:
        g = g.point(lambda v, k=k: int(v * k))
    scene.paste(ImageChops.screen(scene.crop(box), g), box)


@functools.lru_cache(maxsize=4)
def solid(col):
    return Image.new("RGB", (W, H), col)


def flash_screen(scene, k, col=(190, 210, 255)):
    if k <= 0.01:
        return scene
    return ImageChops.screen(scene, solid(tuple(int(c * min(1, k)) for c in col)))


def flicker(t, t0, double=True):
    """Lightning flicker envelope (a short hit, a gap, a longer second hit), photosensitivity-safe: few, spaced events."""
    dt = t - t0
    if dt < 0:
        return 0.0
    v = math.exp(-dt / 0.05) if dt < 0.09 else 0.0
    if double and dt >= 0.13:
        v = max(v, 0.8 * math.exp(-(dt - 0.13) / 0.12))
    return v


def rain(scene, t, n=200, vy=2400, vx=-260, ln=(70, 150), alpha=(45, 110), seed=1, col=(200, 215, 255), up=False):
    d = ImageDraw.Draw(scene, "RGBA")
    rng = np.random.RandomState(seed)
    xs, ys, sp = rng.uniform(0, W + 200, n), rng.uniform(0, H + 200, n), rng.uniform(0.7, 1.3, n)
    ls, al = rng.uniform(*ln, n), rng.uniform(*alpha, n)
    vyy = -vy if up else vy
    norm = math.hypot(vx, vyy)
    for k in range(n):
        x = (xs[k] + vx * sp[k] * t) % (W + 200) - 100
        y = (ys[k] + vyy * sp[k] * t) % (H + 200) - 100
        L = ls[k] * sp[k]
        d.line([(x, y), (x - vx / norm * L, y - vyy / norm * L)], fill=col + (int(al[k]),), width=2 if sp[k] > 1.1 else 1)


@functools.lru_cache(maxsize=16)
def puff(r, seed):
    rng = np.random.RandomState(seed)
    im = Image.new("L", (int(r * 3), int(r * 2.2)), 0)
    d = ImageDraw.Draw(im)
    for _ in range(9):
        cx, cy = r * 1.5 + rng.uniform(-0.85, 0.85) * r, r * 1.1 + rng.uniform(-0.35, 0.35) * r
        rr = r * rng.uniform(0.45, 0.8)
        d.ellipse([cx - rr, cy - rr * 0.8, cx + rr, cy + rr * 0.8], fill=255)
    return im.filter(ImageFilter.GaussianBlur(r * 0.22))


def puffs(scene, t, n, seed, speed, size, alpha, col=(150, 165, 205), up=True):
    rng = np.random.RandomState(seed)
    for k in range(n):
        r = int(size * rng.uniform(0.6, 1.4)) // 20 * 20 + 20
        m = puff(r, k % 4)
        a = alpha * rng.uniform(0.5, 1.0)
        span = H + 2 * m.height
        y0 = rng.uniform(0, span)
        y = ((y0 - speed * rng.uniform(0.8, 1.2) * t) if up else (y0 + speed * t)) % span - m.height * 1.5
        x = rng.uniform(-0.25, 0.95) * W
        scene.paste(col, (int(x), int(y)), m.point(lambda v, a=a: int(v * a)))


def birds(scene, t, n, seed, area, size, col=(28, 26, 30), speed=70):
    d = ImageDraw.Draw(scene, "RGBA")
    rng = np.random.RandomState(seed)
    for k in range(n):
        span = area[2] - area[0]
        x = area[0] + (rng.uniform(0, 1) * span + speed * rng.uniform(0.7, 1.3) * t) % span
        y = area[1] + rng.uniform(0, 1) * (area[3] - area[1]) + 6 * math.sin(t * 2 + k)
        s = size * rng.uniform(0.6, 1.2)
        fl = math.sin(t * rng.uniform(7, 10) + k * 2)
        d.line([(x - s, y - s * 0.55 * fl), (x - s * 0.3, y - s * 0.15), (x, y), (x + s * 0.3, y - s * 0.15), (x + s, y - s * 0.55 * fl)],
               fill=col + (230,), width=max(2, int(s * 0.16)), joint="curve")


def motes(scene, t, n, seed, area, col=(255, 240, 200)):
    d = ImageDraw.Draw(scene, "RGBA")
    rng = np.random.RandomState(seed)
    for k in range(n):
        ph, sp = rng.uniform(0, 6.28), rng.uniform(0.5, 1.5)
        x = area[0] + rng.uniform(0, 1) * (area[2] - area[0]) + 30 * math.sin(t * 0.4 * sp + ph)
        y = area[1] + (rng.uniform(0, 1) * (area[3] - area[1]) - 18 * t * sp) % (area[3] - area[1])
        b = 0.4 + 0.6 * max(0, math.sin(t * 1.3 * sp + ph))
        r = rng.uniform(1.5, 3.8)
        d.ellipse([x - r * 2.5, y - r * 2.5, x + r * 2.5, y + r * 2.5], fill=col + (int(28 * b),))
        d.ellipse([x - r, y - r, x + r, y + r], fill=col + (int(170 * b),))


def fireflies(scene, t, n, seed, area):
    d = ImageDraw.Draw(scene, "RGBA")
    rng = np.random.RandomState(seed)
    for k in range(n):
        ph, sp = rng.uniform(0, 6.28), rng.uniform(0.6, 1.4)
        x = area[0] + rng.uniform(0, 1) * (area[2] - area[0]) + 40 * math.sin(t * 0.7 * sp + ph)
        y = area[1] + rng.uniform(0, 1) * (area[3] - area[1]) + 30 * math.sin(t * 0.9 * sp + ph * 2)
        b = max(0.0, math.sin(t * 2.2 * sp + ph)) ** 2
        if b < 0.05:
            continue
        r = 4 + 3 * b
        d.ellipse([x - r * 3.2, y - r * 3.2, x + r * 3.2, y + r * 3.2], fill=(200, 255, 120, int(45 * b)))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(236, 255, 170, int(235 * b)))


def butterflies(scene, t, centers, size):
    d = ImageDraw.Draw(scene, "RGBA")
    for k, (cx, cy) in enumerate(centers):
        x = cx + 120 * math.sin(t * 0.9 + k * 2.1) + 40 * math.sin(t * 2.3 + k)
        y = cy + 70 * math.sin(t * 1.3 + k) + 25 * math.sin(t * 3.1 + k)
        w = size * (0.25 + 0.75 * abs(math.sin(t * 11 + k * 1.7)))
        for s in (-1, 1):
            d.ellipse([x + min(0, s * w), y - size * 0.75, x + max(0, s * w), y + size * 0.1], fill=(46, 125, 255, 255),
                      outline=(15, 30, 60, 255), width=3)
            d.ellipse([x + min(0, s * w * 0.7), y, x + max(0, s * w * 0.7), y + size * 0.5], fill=(28, 88, 210, 255),
                      outline=(15, 30, 60, 255), width=3)
        d.line([(x, y - size * 0.6), (x, y + size * 0.45)], fill=(20, 20, 25, 255), width=5)


def ripples(scene, cx, cy, w, t, n=3):
    d = ImageDraw.Draw(scene, "RGBA")
    d.ellipse([cx - w * 0.62, cy - w * 0.1, cx + w * 0.62, cy + w * 0.1], fill=(170, 210, 215, 90))
    for j in range(n):
        ph = (t * 0.9 + j / n) % 1
        rw = w * (0.55 + 0.9 * ph)
        d.ellipse([cx - rw, cy - rw * 0.17, cx + rw, cy + rw * 0.17], outline=(232, 246, 255, int(180 * (1 - ph))), width=4)


def splash(scene, cx, cy, w, t, seed=0):
    d = ImageDraw.Draw(scene, "RGBA")
    rng = np.random.RandomState(seed)
    for k in range(14):
        ph = (t * 1.6 + rng.uniform(0, 1)) % 1
        a = rng.uniform(-2.6, -0.5)
        v = w * rng.uniform(0.5, 1.0)
        x = cx + math.cos(a) * v * ph
        y = cy + math.sin(a) * v * ph + 0.9 * w * ph * ph
        r = rng.uniform(3, 7) * (1 - ph * 0.5)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(235, 248, 255, int(220 * (1 - ph))))


# ------------------------------------------------------------------ lightning
def _bolt_pts(x0, y0, x1, y1, rng, disp, depth=7):
    pts = [(x0, y0), (x1, y1)]
    for _ in range(depth):
        new = [pts[0]]
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            L = math.hypot(bx - ax, by - ay) + 1e-6
            o = rng.uniform(-1, 1) * L * disp
            new += [((ax + bx) / 2 - (by - ay) / L * o, (ay + by) / 2 + (bx - ax) / L * o), (bx, by)]
        pts = new
    return pts


@functools.lru_cache(maxsize=8)
def bolt_layer(x0, y0, x1, y1, seed):
    rng = np.random.RandomState(seed)
    main = _bolt_pts(x0, y0, x1, y1, rng, 0.2)
    br = []
    for _ in range(5):
        i = rng.randint(len(main) // 6, len(main) * 3 // 4)
        bx, by = main[i]
        ang = math.atan2(y1 - y0, x1 - x0) + rng.uniform(-1.0, 1.0)
        L = rng.uniform(140, 420)
        br.append(_bolt_pts(bx, by, bx + math.cos(ang) * L, by + math.sin(ang) * L, rng, 0.25, 5))
    gl = Image.new("RGB", (W, H), 0)
    d = ImageDraw.Draw(gl)
    for pts, wd in [(main, 34)] + [(b, 16) for b in br]:
        d.line(pts, fill=(80, 120, 255), width=wd, joint="curve")
    gl = gl.filter(ImageFilter.GaussianBlur(24))
    core = Image.new("RGB", (W, H), 0)
    d = ImageDraw.Draw(core)
    for pts, wd in [(main, 8)] + [(b, 3) for b in br]:
        d.line(pts, fill=(240, 246, 255), width=wd, joint="curve")
    core = core.filter(ImageFilter.GaussianBlur(1.0))
    return ImageChops.add(ImageChops.add(gl, gl), core)


def sparks(scene, t, t0, cx, cy, n=26, seed=4, speed=520, life=0.6, col=(255, 210, 120)):
    dt = t - t0
    if dt < 0 or dt > life + 0.4:
        return
    d = ImageDraw.Draw(scene, "RGBA")
    rng = np.random.RandomState(seed)
    for k in range(n):
        a = rng.uniform(0, 6.28)
        v = speed * rng.uniform(0.4, 1.2)
        lf = life * rng.uniform(0.5, 1.0)
        if dt > lf:
            continue
        x, y = cx + math.cos(a) * v * dt, cy + math.sin(a) * v * dt + 420 * dt * dt
        tx, ty = x - math.cos(a) * v * 0.035, y - (math.sin(a) * v + 840 * dt) * 0.035
        al = int(255 * (1 - dt / lf))
        d.line([(tx, ty), (x, y)], fill=col + (al,), width=3)


# ------------------------------------------------------------------ the falling seat row (bg seats, Juliane, fg seats)
HAIR, SKIN = "#C49A5C", None


@functools.lru_cache(maxsize=32)
def seat_stack(lit, expr, blink, ph):
    sb, sfg = plate("seat_lit_bg" if lit else "seat_bg"), plate("seat_lit_fg" if lit else "seat_fg")
    x, y, ppm = mk("seat_bg", "hip1")
    b = C.CAST["juliane"]
    canvas = sb.copy()
    h = int(b["H"] * ppm) // 4 * 4
    sp = actor("juliane", "idle", expr, blink, h, False, "storm", 0.66)
    fx, fy = x, y + 0.40 * h + 0.04 * ppm                     # hips sink a little into the cushion
    top = fy - h
    canvas.alpha_composite(sp, (int(fx - sp.width / 2), int(top)))
    canvas.alpha_composite(sfg)
    d = ImageDraw.Draw(canvas)
    skin = tuple(int(v * 0.72) for v in (int(b["skin"][i:i + 2], 16) for i in (1, 3, 5)))
    dress = tuple(int(v * 0.74) for v in (int(b["top"][i:i + 2], 16) for i in (1, 3, 5)))
    shoe = tuple(int(v * 0.8) for v in (int(b["shoes"][i:i + 2], 16) for i in (1, 3, 5)))
    ky = y + 0.1 * ppm                                         # knees at the cushion edge, shins dangling
    sw = math.sin(ph * 1.05) * 0.03 * ppm
    for s in (-1, 1):
        kx = fx + s * 0.085 * ppm
        d.line([(kx, ky), (kx + sw * s, ky + 0.42 * ppm)], fill=(30, 26, 30), width=int(0.085 * ppm))
        d.line([(kx, ky), (kx + sw * s, ky + 0.42 * ppm)], fill=skin, width=int(0.062 * ppm))
        d.rounded_rectangle([kx + sw * s - 0.06 * ppm, ky + 0.4 * ppm, kx + sw * s + 0.06 * ppm, ky + 0.47 * ppm],
                            radius=int(0.02 * ppm), fill=shoe, outline=(30, 26, 30), width=4)
    d.rounded_rectangle([fx - 0.2 * ppm, ky - 0.07 * ppm, fx + 0.2 * ppm, ky + 0.05 * ppm], radius=int(0.04 * ppm), fill=dress,
                        outline=(30, 26, 30), width=5)
    by = fy - 0.44 * h                                         # lap belt + buckle
    d.rounded_rectangle([fx - 0.21 * ppm, by - 0.025 * ppm, fx + 0.21 * ppm, by + 0.025 * ppm], radius=6, fill=(70, 84, 104),
                        outline=(20, 24, 30), width=4)
    d.rounded_rectangle([fx - 0.04 * ppm, by - 0.032 * ppm, fx + 0.04 * ppm, by + 0.032 * ppm], radius=5, fill=(196, 202, 212),
                        outline=(40, 44, 52), width=4)
    bb = canvas.getbbox()
    return canvas.crop((bb[0] - 40, bb[1] - 40, bb[2] + 40, bb[3] + 40))


# ------------------------------------------------------------------ plane pieces (split at the middle, jagged)
@functools.lru_cache(maxsize=2)
def plane_pieces(var):
    im = plate(f"plane_{var}")
    nx, ny, _ = mk(f"plane_{var}", "nose")
    tx, ty, _ = mk(f"plane_{var}", "tail")
    mx, my, _ = mk(f"plane_{var}", "mid")
    ax, ay = nx - tx, ny - ty
    L = math.hypot(ax, ay)
    ax, ay = ax / L, ay / L
    yy, xx = np.mgrid[0:PH, 0:PW].astype(np.float32)
    along = (xx - mx) * ax + (yy - my) * ay
    across = -(xx - mx) * ay + (yy - my) * ax
    side = along + 16 * np.sin(across / 9.0) + 9 * np.sin(across / 3.7 + 1)
    a = np.asarray(im)
    f, r = a.copy(), a.copy()
    f[..., 3] = np.where(side > 0, a[..., 3], 0)
    r[..., 3] = np.where(side <= 0, a[..., 3], 0)
    return Image.fromarray(f, "RGBA"), Image.fromarray(r, "RGBA"), (mx, my), (ax, ay)


@functools.lru_cache(maxsize=2)
def plane_glow(var):
    al = plate(f"plane_{var}").getchannel("A").filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(16))
    return Image.merge("RGBA", (Image.new("L", al.size, 110), Image.new("L", al.size, 170), Image.new("L", al.size, 255), al))


# ------------------------------------------------------------------ UI: titles, tags, cards, HUD, captions
def text_pop(img, txt, cx, cy, size, t, t0, col=(255, 255, 255), fnt="Inter-Black.otf", stroke=12, track=0, fade=False, dur=0.25):
    k = clamp01((t - t0) / dur)
    if k <= 0:
        return
    s = 1.0 if fade else 0.6 + 0.4 * k + 0.08 * math.sin(k * math.pi)
    a = int(255 * (k if fade else 1))
    d = ImageDraw.Draw(img, "RGBA")
    f = font(fnt, max(8, int(size * s)))
    if not track:
        d.text((cx, cy), txt, font=f, fill=col + (a,), anchor="mm", stroke_width=stroke, stroke_fill=(0, 0, 0, a))
        return
    ws = [d.textlength(c, font=f) for c in txt]
    x = cx - (sum(ws) + track * s * (len(txt) - 1)) / 2
    for c, w_ in zip(txt, ws):
        d.text((x + w_ / 2, cy), c, font=f, fill=col + (a,), anchor="mm", stroke_width=stroke, stroke_fill=(0, 0, 0, a))
        x += w_ + track * s


def glass(img, box, r=26, alpha=150, blur=14, accent=None):
    x0, y0, x1, y1 = [int(v) for v in box]
    x0c, y0c, x1c, y1c = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x1c - x0c < 4 or y1c - y0c < 4:
        return
    reg = img.crop((x0c, y0c, x1c, y1c)).filter(ImageFilter.GaussianBlur(blur))
    m = Image.new("L", (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, x1 - x0 - 1, y1 - y0 - 1], radius=r, fill=255)
    img.paste(reg, (x0c, y0c), m.crop((x0c - x0, y0c - y0, x1c - x0, y1c - y0)))
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=(12, 16, 26, alpha), outline=(255, 255, 255, 70), width=2)
    if accent:
        d.rounded_rectangle([x0, y0, x0 + 18, y1], radius=8, fill=accent + (255,))


def name_tag(img, title, sub, t, t0, y=200):
    k = eout((t - t0) / 0.35)
    if k <= 0:
        return
    x = lerp(-900, 70, k)
    glass(img, (x, y, x + 940, y + 176), accent=YEL)
    d = ImageDraw.Draw(img, "RGBA")
    d.text((x + 52, y + 60), title, font=font("Inter-Black.otf", 66), fill=YEL + (255,), anchor="lm")
    d.text((x + 52, y + 128), sub, font=font("Inter-SemiBold.otf", 40), fill=(240, 240, 240, 255), anchor="lm")


def pill(img, txt, cx, cy, t, t0, size=46, col=(255, 255, 255)):
    k = eout((t - t0) / 0.3)
    if k <= 0:
        return
    d = ImageDraw.Draw(img, "RGBA")
    f = font("Inter-Black.otf", size)
    w = d.textlength(txt, font=f) + 56
    y = cy + 30 * (1 - k)
    glass(img, (cx - w / 2, y - size * 0.85, cx + w / 2, y + size * 0.85), r=int(size * 0.85), alpha=int(170 * k))
    d.text((cx, y), txt, font=f, fill=col + (int(255 * k),), anchor="mm")
    d.polygon([(cx - 16, y + size * 0.85), (cx + 16, y + size * 0.85), (cx, y + size * 0.85 + 22)], fill=(12, 16, 26, int(170 * k)))


def altimeter(img, alt):
    d = ImageDraw.Draw(img, "RGBA")
    x0, y0, x1, y1 = 938, 600, 1052, 1240
    glass(img, (x0, y0, x1, y1), r=20, alpha=120, blur=8)
    cy, pxf = (y0 + y1) / 2, 0.26
    f = font("Inter-Bold.otf", 24)
    base = int(alt // 100) * 100
    for k in range(-14, 15):
        a = base + k * 100
        y = cy - (a - alt) * pxf
        if a < 0 or y < y0 + 14 or y > y1 - 14:
            continue
        big = a % 500 == 0
        d.line([(x1 - (38 if big else 22), y), (x1 - 8, y)], fill=(255, 255, 255, 200 if big else 120), width=3 if big else 2)
        if a % 1000 == 0:
            d.text((x1 - 46, y), f"{a // 1000}k", font=f, fill=(255, 255, 255, 200), anchor="rm")
    d.rounded_rectangle([x0 - 150, cy - 40, x1 - 4, cy + 40], radius=14, fill=(10, 12, 18, 220), outline=YEL + (255,), width=3)
    s = f"{int(alt):,}"
    fb = font("Inter-Black.otf", 44)
    x, prev = x1 - 60, None
    for ch in reversed(s):                                   # fixed slots: digits do not jitter
        wch = 27 if ch.isdigit() else 12
        if prev is not None:
            x -= (wch + prev) / 2
        d.text((x, cy + 2), ch, font=fb, fill=(255, 255, 255, 255), anchor="mm")
        prev = wch
    d.text((x1 - 26, cy + 4), "FT", font=font("Inter-Bold.otf", 22), fill=YEL + (255,), anchor="mm")
    d.text(((x0 + x1) / 2, y0 - 26), "ALTITUDE", font=font("Inter-Black.otf", 24), fill=(255, 255, 255, 210), anchor="mm")


def plane_icon(d, x, y, s, col):
    d.polygon([(x + s, y), (x + 0.2 * s, y - 0.12 * s), (x - 0.15 * s, y - 0.75 * s), (x - 0.38 * s, y - 0.75 * s),
               (x - 0.15 * s, y - 0.12 * s), (x - 0.7 * s, y - 0.1 * s), (x - 0.9 * s, y - 0.38 * s), (x - 1.02 * s, y - 0.38 * s),
               (x - 0.9 * s, y), (x - 1.02 * s, y + 0.38 * s), (x - 0.9 * s, y + 0.38 * s), (x - 0.7 * s, y + 0.1 * s),
               (x - 0.15 * s, y + 0.12 * s), (x - 0.38 * s, y + 0.75 * s), (x - 0.15 * s, y + 0.75 * s), (x + 0.2 * s, y + 0.12 * s)],
              fill=col)


def route_card(img, t, t0, u):
    k = eout((t - t0) / 0.4)
    if k <= 0:
        return
    y = lerp(-420, 170, k)
    glass(img, (60, y, 1020, y + 400), r=34, alpha=150)
    d = ImageDraw.Draw(img, "RGBA")
    d.text((540, y + 86), "24 DEC 1971", font=font("Inter-Black.otf", 92), fill=(255, 255, 255, 255), anchor="mm")
    d.text((540, y + 168), "CHRISTMAS EVE", font=font("Inter-Bold.otf", 44), fill=YEL + (255,), anchor="mm")
    xa, xb, yy = 190, 890, y + 285
    for x in range(xa, xb, 34):
        d.line([(x, yy), (x + 16, yy)], fill=(255, 255, 255, 150), width=5)
    for x in (xa, xb):
        d.ellipse([x - 14, yy - 14, x + 14, yy + 14], fill=YEL + (255,), outline=(20, 20, 20, 255), width=3)
    d.text((xa, yy + 52), "LIMA", font=font("Inter-Black.otf", 40), fill=(255, 255, 255, 255), anchor="mm")
    d.text((xb, yy + 52), "PUCALLPA", font=font("Inter-Black.otf", 40), fill=(255, 255, 255, 255), anchor="mm")
    plane_icon(d, lerp(xa + 40, xb - 160, ease(u * 1.1)), yy, 34, (255, 255, 255, 255))


def memory_inset(img, t, t0, cx, cy, r):
    k = eout((t - t0) / 0.35)
    if k <= 0:
        return
    rr = int(r * (0.7 + 0.3 * k))
    bgc = Image.new("RGB", (2 * rr, 2 * rr), (0, 0, 0))
    d = ImageDraw.Draw(bgc)
    for j in range(20, 0, -1):
        q = j / 20
        d.ellipse([rr - rr * q * 1.2, rr * 0.8 - rr * q * 1.2, rr + rr * q * 1.2, rr * 0.8 + rr * q * 1.2],
                  fill=(int(lerp(236, 118, q)), int(lerp(206, 86, q)), int(lerp(150, 56, q))))
    sp = actor("hans", "idle", "happy", blinking("hans", t), int(rr * 3.3) // 4 * 4, False, "today")
    g = ImageOps.colorize(sp.convert("L"), black=(40, 26, 14), white=(255, 238, 205)).convert("RGB")
    bgc.paste(g, (int(rr - sp.width / 2), int(rr * 0.42)), sp.getchannel("A"))
    m = Image.new("L", (2 * rr, 2 * rr), 0)
    ImageDraw.Draw(m).ellipse([0, 0, 2 * rr - 1, 2 * rr - 1], fill=int(255 * k))
    dd = ImageDraw.Draw(img, "RGBA")
    dd.ellipse([cx - rr + 10, cy - rr + 16, cx + rr + 10, cy + rr + 16], fill=(0, 0, 0, int(90 * k)))
    img.paste(bgc, (int(cx - rr), int(cy - rr)), m)
    dd.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(255, 248, 230, int(255 * k)), width=10)
    glass(img, (cx - 150, cy + rr - 34, cx + 150, cy + rr + 34), r=30, alpha=int(200 * k), blur=6)
    dd.text((cx, cy + rr), "HER FATHER", font=font("Inter-Black.otf", 36), fill=YEL + (int(255 * k),), anchor="mm")


def dotted_path(img, pts, p, w0=20, w1=5):
    """Yellow dashed arrow drawn along screen points pts up to fraction p of its length."""
    if p <= 0 or len(pts) < 2:
        return
    seg = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]
    total, lim = sum(seg), sum(seg) * p
    d = ImageDraw.Draw(img, "RGBA")
    s, acc, tip, ang = 0.0, 0.0, pts[0], 0.0
    dashes = []
    for (a, b), L in zip(zip(pts, pts[1:]), seg):
        while s < acc + L and s < lim:
            e = min(s + 30 * (1 - 0.6 * s / total), acc + L, lim)
            fa, fb = (s - acc) / L, (e - acc) / L
            dashes.append(((a[0] + (b[0] - a[0]) * fa, a[1] + (b[1] - a[1]) * fa), (a[0] + (b[0] - a[0]) * fb, a[1] + (b[1] - a[1]) * fb), s / total))
            tip, ang = dashes[-1][1], math.atan2(b[1] - a[1], b[0] - a[0])
            s = e + 20 * (1 - 0.6 * s / total)
        acc += L
    for a, b, q in dashes:
        d.line([a, b], fill=(20, 18, 10, 230), width=int(lerp(w0, w1, q)) + 8)
    for a, b, q in dashes:
        d.line([a, b], fill=YEL + (255,), width=int(lerp(w0, w1, q)))
    hs = lerp(w0, w1, p) * 2.6
    tri = [(tip[0] + math.cos(ang) * hs, tip[1] + math.sin(ang) * hs), (tip[0] + math.cos(ang + 2.4) * hs, tip[1] + math.sin(ang + 2.4) * hs),
           (tip[0] + math.cos(ang - 2.4) * hs, tip[1] + math.sin(ang - 2.4) * hs)]
    d.polygon(tri, fill=YEL + (255,), outline=(20, 18, 10, 255), width=4)


def shield(img, cx, cy, s, t, t0):
    k = eout((t - t0) / 0.3)
    if k <= 0:
        return
    s = s * (0.6 + 0.4 * k + 0.1 * math.sin(k * math.pi))
    d = ImageDraw.Draw(img, "RGBA")
    pts = [(cx - s, cy - s * 0.95), (cx, cy - s * 1.15), (cx + s, cy - s * 0.95), (cx + s * 0.92, cy + s * 0.15), (cx, cy + s * 1.15),
           (cx - s * 0.92, cy + s * 0.15)]
    d.polygon(pts, fill=(46, 160, 67, 255), outline=(255, 255, 255, 255), width=10)
    d.ellipse([cx - s * 0.42, cy - s * 0.55, cx + s * 0.42, cy + s * 0.55], fill=(190, 240, 150, 255))   # leaf
    d.line([(cx, cy - s * 0.5), (cx, cy + s * 0.75)], fill=(30, 110, 50, 255), width=max(4, int(s * 0.08)))


def day_counter(img, t, v, big=False, t_big=0.0):
    d = ImageDraw.Draw(img, "RGBA")
    n = max(1, min(11, int(v)))
    if not big:
        glass(img, (60, 196, 400, 316), r=60, alpha=160)
        d.text((112, 256), "DAY", font=font("Inter-Black.otf", 52), fill=(255, 255, 255, 255), anchor="lm")
        d.text((330, 256), str(n), font=font("Inter-Black.otf", 74), fill=YEL + (255,), anchor="mm")
        return
    k = eout((t - t_big) / 0.3)
    text_pop(img, "DAY", 540, 600, 120, t, t_big - 0.3)
    s = 1 + 0.25 * (1 - k)
    d.text((540, 820), str(n), font=font("Inter-Black.otf", int(330 * s)), fill=YEL + (255,), anchor="mm", stroke_width=16,
           stroke_fill=(0, 0, 0, 255))


def captions(img, t):
    L, _ = timeline()
    d = ImageDraw.Draw(img, "RGBA")
    for ln in L:
        if not (ln["t0"] <= t < ln["t1"] + 0.25):
            continue
        words = ln["cap"].split()
        starts = [word_t(ln["i"], k) for k in range(len(words))]
        cur = max([k for k, s0 in enumerate(starts) if s0 <= t] or [0])
        f = font("Inter-Black.otf", 88)
        chunks, c = [], []
        for k, w in enumerate(words):            # up to 3 words, max 860 px wide, break after punctuation
            if c and d.textlength(" ".join(words[j].upper() for j in c + [k]), font=f) > 860:
                chunks.append(c)
                c = []
            c.append(k)
            if len(c) == 3 or w[-1] in ".?!,:":
                chunks.append(c)
                c = []
        if c:
            chunks.append(c)
        ch = next(c for c in chunks if cur in c)
        txts = [words[k].upper() for k in ch]
        space = d.textlength(" ", font=f) + 10
        widths = [d.textlength(x, font=f) for x in txts]
        x = W / 2 - (sum(widths) + space * (len(txts) - 1)) / 2
        y = 1470
        for k, x_t, w_ in zip(ch, txts, widths):
            if k == cur:                         # karaoke box behind the spoken word
                pop = 1 + 0.06 * max(0, 1 - (t - starts[k]) / 0.12)
                d.rounded_rectangle([x - 16 * pop, y - 58 * pop, x + w_ + 16 * pop, y + 56 * pop], radius=18, fill=YEL + (255,),
                                    outline=(0, 0, 0, 255), width=6)
                d.text((x, y), x_t, font=f, fill=(18, 18, 22, 255), anchor="lm")
            else:
                d.text((x, y), x_t, font=f, fill=(255, 255, 255, 255), anchor="lm", stroke_width=10, stroke_fill=(0, 0, 0, 255))
            x += w_ + space
        return


# ------------------------------------------------------------------ finish (grade, bloom, vignette, grain)
_R = {}


def _vig_r():
    if "r" not in _R:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        _R["r"] = np.sqrt(((xx - W / 2) / (W * 0.6)) ** 2 + ((yy - H * 0.46) / (H * 0.6)) ** 2)
        _R["g"] = np.random.RandomState(5).normal(0, 1, (H + 64, W + 64)).astype(np.float32)
    return _R["r"], _R["g"]


def finish(img, look, n):
    L = LOOK[look]
    a = np.asarray(img.convert("RGB")).astype(np.float32) * (1 / 255)
    a = a * np.array(L["gain"], np.float32) + np.array(L["lift"], np.float32) * (1 - a)
    if L.get("con", 1.0) != 1.0:
        a = (a - 0.45) * L["con"] + 0.45
    lum = a @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    a = lum[..., None] + (a - lum[..., None]) * L["sat"]
    m = np.clip((lum - L["thr"]) / (1 - L["thr"]), 0, 1)[..., None]
    hi = Image.fromarray((np.clip(a * m, 0, 1) * 255).astype(np.uint8)).resize((W // 6, H // 6), Image.BILINEAR)
    hi = hi.filter(ImageFilter.GaussianBlur(7)).resize((W, H), Image.BILINEAR)
    a = a + np.asarray(hi).astype(np.float32) * (L["bloom"] / 255)
    r, g = _vig_r()
    v = 1 - L["vig"] * np.clip((r - 0.5) / 0.8, 0, 1) ** 1.5
    a = a * v[..., None]
    ox, oy = (n * 37) % 64, (n * 23) % 64
    a = a + g[oy:oy + H, ox:ox + W][..., None] * 0.011
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


# ------------------------------------------------------------------ shots
def shots():
    L, total = timeline()
    S = [
        dict(name="hook_fall", kind="fall", t0=0.0, alt=(10000, 8600), flashes=(0.55, 2.25)),
        dict(name="date", kind="date", t0=L[1]["t0"]),
        dict(name="cabin", kind="cabin", t0=wt(1, "juliane")),
        dict(name="strike", kind="strike", t0=L[2]["t0"]),
        dict(name="breakup", kind="breakup", t0=L[3]["t0"]),
        dict(name="fall", kind="fall", t0=L[4]["t0"], alt=(6800, 0), flashes=(L[4]["t0"] + 0.7,), close=True),
        dict(name="landing", kind="landing", t0=L[5]["t0"]),
        dict(name="alone", kind="alone", t0=wt(5, "alone") - 0.08),
        dict(name="father", kind="father", t0=L[6]["t0"]),
        dict(name="walk", kind="walk", t0=L[7]["t0"]),
        dict(name="wade", kind="wade", t0=wt(7, "waded") - 0.05),
        dict(name="swim", kind="swim", t0=wt(7, "swam") - 0.05),
        dict(name="days", kind="days", t0=wt(7, "for") - 0.05),
        dict(name="rescue", kind="rescue", t0=L[8]["t0"]),
        dict(name="survivor", kind="survivor", t0=wt(8, "only") - 0.1),
        dict(name="protect", kind="protect", t0=L[9]["t0"]),
        dict(name="station", kind="station", t0=L[10]["t0"]),
    ]
    for k, sh in enumerate(S):
        sh["t1"] = total if k == len(S) - 1 else S[k + 1]["t0"]
    return S


def shot_at(name):
    return next(s for s in shots() if s["name"] == name)


def bolt_time():
    return wt(2, "lightning") - 0.04


def r_fall(sh, t, u):
    close = sh.get("close", False)
    f = min(1.0, sum(flicker(t, tf) for tf in sh["flashes"]))
    cam = Cam(PW / 2, PH / 2 - 70 * u, lerp(1.0, 1.2, u) if not close else lerp(1.12, 1.32, u), rot=3 * math.sin(t * 1.3))
    scene = bgshot(cam, "storm_dark")
    if f > 0.01:
        scene = Image.blend(scene, bgshot(cam, "storm_lit"), f)
    puffs(scene, t, 6, seed=3, speed=700, size=240, alpha=0.32, col=(130, 146, 190))
    rain(scene, t, n=150, vy=1300, vx=110, up=True, seed=2, alpha=(35, 85))
    st = seat_stack(f > 0.45, "shock", blinking("juliane", t) and not close, int(t * 12) % 6)
    ang = (-13 + 15 * math.sin(t * 1.05 + 0.4)) if not close else (-28 + 38 * math.sin((t - sh["t0"]) * 0.9))
    sc = (W * 0.84 / st.width) * (1.0 if not close else 1.32) * (1 + 0.05 * u)
    s2 = st.resize((int(st.width * sc), int(st.height * sc)), Image.BILINEAR).rotate(ang, Image.BICUBIC, expand=True)
    cx, cy = W / 2 + 30 * math.sin(t * 1.7), H * 0.5 + 26 * math.sin(t * 2.3)
    scene.paste(s2, (int(cx - s2.width / 2), int(cy - s2.height / 2)), s2)
    puffs(scene, t, 3, seed=9, speed=2300, size=430, alpha=0.42, col=(140, 156, 200))
    rain(scene, t, n=55, vy=2700, vx=200, up=True, seed=5, ln=(170, 280), alpha=(60, 130), col=(220, 230, 255))
    scene = flash_screen(scene, f * 0.28)
    alt = lerp(sh["alt"][0], sh["alt"][1], u if close else u)

    def ui(img):
        altimeter(img, alt)
        if sh["name"] == "hook_fall":
            text_pop(img, "SHE FELL", W / 2, 250, 112, t, -0.3)          # fully on screen from frame 0 (cover frame)
            text_pop(img, "10,000 FT", W / 2, 400, 196, t, -0.3, col=YEL, stroke=14)
    return scene, "storm", [ui]


def r_date(sh, t, u):
    cam = Cam(PW / 2, PH / 2 + 40, lerp(0.95, 1.05, u))
    scene = bgshot(cam, "storm_dark")
    pc = Cam(cam.cx - lerp(-110, 70, u), cam.cy - 260 - 12 * math.sin(t * 1.3), cam.z * 0.82, rot=-4)
    pl = pc.shoot(plate("plane_dark"))
    scene.paste(pl, (0, 0), pl)
    rain(scene, t, n=120, vy=1700, vx=-220, seed=7, alpha=(30, 70))
    return scene, "storm", [lambda img: route_card(img, t, sh["t0"], u)]


def r_cabin(sh, t, u):
    ax, ay, appm = mk("cabin_bg", "seatA")
    bx, by_, bppm = mk("cabin_bg", "seatB")
    base = Cam((ax + bx) / 2, ay - 0.62 * appm, 1.0)
    shake = 1.3 * math.sin(t * 61) if u > 0 else 0
    cam = Cam((ax + bx) / 2 + lerp(0, 40, u), ay - 0.62 * appm + shake, lerp(1.0, 1.14, ease(u)))
    tf = timeline()[0][2]["t0"] - 0.5
    fl = flicker(t, tf) * 0.85
    scene = bgshot(cam, "cabin_bg")
    if fl > 0.01:
        scene = Image.blend(scene, bgshot(cam, "cabin_flash_bg"), fl)
    worried = t >= tf
    tops = {}
    for name, (x, y, ppm), ex in (("maria", (bx, by_, bppm), "worried" if worried else "happy"),
                                   ("juliane", (ax, ay, appm), "worried" if worried else "happy")):
        h = C.CAST[name]["H"] * ppm * cam.z
        sx, sy = cam.pt(x, y)
        fy = sy + 0.40 * h - 0.06 * ppm * cam.z
        put_actor(scene, name, ex, sx, fy, h, "cabin", t, shadow=False, crop=0.72)
        tops[name] = (sx, fy - h)
    layer(scene, cam.par(base, 1.5), "cabin_fg", blur=2.2, dy=130)
    mx_, my_ = tops["maria"]

    def ui(img):
        name_tag(img, "JULIANE KOEPCKE", "17 · flying to her father for Christmas", t, sh["t0"] + 0.05)
        pill(img, "HER MOTHER", mx_, my_ - 70, t, wt(1, "mother") - 0.05)
    return scene, "cabin", [ui]


def r_strike(sh, t, u):
    tb = bolt_time()
    f = min(1.0, flicker(t, tb) + 0.6 * flicker(t, tb + 0.55, False))
    cam = Cam(PW / 2, PH / 2, 1.08)
    scene = bgshot(cam, "storm_dark")
    if f > 0.01:
        scene = Image.blend(scene, bgshot(cam, "storm_lit"), f)
    lit = f > 0.35
    pc = Cam(PW / 2 - 40, PH / 2 - 150, 0.98, rot=-4)
    pl = pc.shoot(plate("plane_lit" if lit else "plane_dark"))
    scene.paste(pl, (0, 0), pl)
    wx, wy, _ = mk("plane_dark", "wing")
    hx, hy = pc.pt(wx, wy)
    if f > 0.05:
        g = pc.shoot(plane_glow("dark"))
        scene.paste(g, (0, 0), g.getchannel("A").point(lambda v, f=f: int(v * f)))
        bk = 1.0 if (0 <= t - tb < 0.09 or 0.13 <= t - tb < 0.42) else 0.0
        if bk:
            scene = ImageChops.screen(scene, bolt_layer(int(W * 0.18), -60, int(hx), int(hy), 11).point(
                lambda v, q=max(0.35, 1 - (t - tb) / 0.5): int(v * q)))
    sparks(scene, t, tb, hx, hy, n=30, seed=4)
    rain(scene, t, n=120, vy=1800, vx=-240, seed=8, alpha=(30, 80))
    scene = flash_screen(scene, f * 0.55)
    sk = 16 * max(0.0, 1 - (t - tb) / 0.6) if t >= tb else 0
    if sk:
        scene = ImageChops.offset(scene, int(sk * math.sin(t * 90)), int(sk * math.cos(t * 77)))
    return scene, "storm", []


def r_breakup(sh, t, u):
    ts = wt(3, "broke") - 0.1
    f = min(1.0, 0.45 * flicker(t, sh["t0"] + 0.95, False))
    cam = Cam(PW / 2, PH / 2, lerp(1.08, 1.16, u))
    scene = bgshot(cam, "storm_dark")
    if f > 0.01:
        scene = Image.blend(scene, bgshot(cam, "storm_lit"), f)
    F, R_, (mx, my), (ax, ay) = plane_pieces("dark")
    q = max(0.0, t - ts)
    s = 150 * q + 70 * q * q
    canvas = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    ends = []
    for piece, sgn, rot, drop in ((F, 1, -18, 110), (R_, -1, 24, 160)):
        dx, dy = sgn * ax * s, sgn * ay * s + drop * q * q
        canvas.alpha_composite(piece.rotate(rot * q, Image.BICUBIC, center=(mx, my), translate=(dx, dy)))
        ends.append((mx + dx, my + dy))
    pc = Cam(PW / 2 - 40, PH / 2 - 150, 0.98, rot=-4)
    pl = pc.shoot(canvas)
    if q > 0:                                                   # smoke trails behind each broken end
        for k in range(10):
            qq = max(0.0, q - k * 0.07)
            ss = 150 * qq + 70 * qq * qq
            for sgn, drop in ((1, 110), (-1, 160)):
                px, py = pc.pt(mx + sgn * ax * ss, my + sgn * ay * ss + drop * qq * qq)
                m = puff(60 + k * 8, k % 4)
                scene.paste((60, 62, 70), (int(px - m.width / 2), int(py - m.height / 2)), m.point(lambda v, a=0.55 * (1 - k / 10): int(v * a)))
    scene.paste(pl, (0, 0), pl)
    for (ex, ey) in ends:                                       # fire at the broken ends
        sx, sy = pc.pt(ex, ey)
        if q > 0:
            screen_at(scene, glow(150, (255, 140, 40)), sx, sy, min(1, q * 4) * (0.85 + 0.15 * math.sin(t * 40)))
            screen_at(scene, glow(60, (255, 230, 160)), sx, sy, min(1, q * 4))
    mxs, mys = pc.pt(mx, my)
    sparks(scene, t, ts, mxs, mys, n=40, seed=6, speed=650, life=0.9)
    d = ImageDraw.Draw(scene, "RGBA")
    rng = np.random.RandomState(12)
    for k in range(34):                                         # debris
        a, v = rng.uniform(0, 6.28), rng.uniform(150, 520)
        if q <= 0:
            break
        x, y = mxs + math.cos(a) * v * q, mys + math.sin(a) * v * q + 500 * q * q
        sz, sp = rng.uniform(5, 16), rng.uniform(-9, 9)
        pts = [(x + sz * math.cos(sp * t + j * 2.1), y + sz * 0.6 * math.sin(sp * t + j * 2.1)) for j in range(3)]
        d.polygon(pts, fill=(28, 30, 40, 255))
    rain(scene, t, n=120, vy=1800, vx=-240, seed=8, alpha=(30, 80))
    scene = flash_screen(scene, f * 0.4)
    sk = 9 * max(0.0, 1 - q / 0.5) if q > 0 else 0
    if sk:
        scene = ImageChops.offset(scene, int(sk * math.sin(t * 90)), int(sk * math.cos(t * 77)))
    return scene, "storm", []


@functools.lru_cache(maxsize=2)
def dof_plate(name, sharp_to=0.5, blur=7):
    im = plate(name).convert("RGB")
    bl = im.filter(ImageFilter.GaussianBlur(blur))
    m = Image.linear_gradient("L").resize((PW, PH))
    m = m.point(lambda v: int(255 * clamp01((v / 255 - sharp_to) / (1 - sharp_to)) ** 1.2))
    return Image.composite(bl, im, m).convert("RGBA")


@functools.lru_cache(maxsize=2)
def mist_tex(seed):
    n = Image.effect_noise((180, 320), 90).filter(ImageFilter.GaussianBlur(14))
    n = ImageOps.autocontrast(n)
    return Image.merge("RGB", [n.point(lambda v, c=c: int(v * c / 255)) for c in (255, 236, 214)]).resize((W * 2, H), Image.BILINEAR)


def r_landing(sh, t, u):
    sx, sy, _ = mk("canopy_dawn", "seats")
    cam = Cam(lerp(PW / 2, sx, 0.6 * ease(u)), lerp(PH / 2, sy, 0.5 * ease(u)), lerp(0.9, 1.3, ease(u)))
    scene = cam.shoot(dof_plate("canopy_dawn", 0.55, 8)).convert("RGB")
    for k, sp in ((0, 22), (1, -14)):
        mt = mist_tex(k)
        ox = int((t * sp + k * 300) % W)
        layer_ = mt.crop((ox, 0, ox + W, H))
        scene = ImageChops.screen(scene, layer_.point(lambda v: int(v * 0.09)))
    birds(scene, t, 5, 21, (0, 380, W, 620), 16, speed=60)
    sxs, sys_ = cam.pt(sx, sy)
    screen_at(scene, glow(260, (255, 220, 170)), 200, 210, 0.75)
    for k, (fr, rad, col) in enumerate(((0.35, 40, (120, 90, 60)), (0.7, 70, (60, 80, 110)), (1.25, 26, (110, 120, 70)))):
        fx, fy = 200 + (W / 2 - 200) * fr * 2, 210 + (H * 0.45 - 210) * fr * 2
        screen_at(scene, glow(rad, col), fx, fy, 0.6)
    return scene, "dawn", []


def jungle_actor_h(name, ppm, z):
    return C.CAST[name]["H"] * ppm * z


def r_alone(sh, t, u):
    jx, jy, ppm = mk("jungle_bank_bg", "juliane")
    base = Cam(PW / 2, PH / 2 + 60, 0.95)
    cam = Cam(lerp(PW / 2, jx, 0.35 * u), PH / 2 + 60 + 20 * u, lerp(0.95, 1.06, ease(u)))
    scene = bgshot(cam, "jungle_bank_bg")
    motes(scene, t, 50, 3, (0, 300, W, 1500))
    x, y = cam.pt(jx, jy)
    put_actor(scene, "juliane", "sad", x, y, jungle_actor_h("juliane", ppm, cam.z), "jungle", t)
    layer(scene, cam.par(base, 2.6), "jungle_bank_fg", blur=3.5)
    return scene, "jungle", [lambda img: text_pop(img, "ALONE", W / 2, 470, 150, t, wt(5, "alone"), track=40, fade=True, dur=0.5)]


def r_father(sh, t, u):
    jx, jy, ppm = mk("jungle_mid", "juliane")
    cam = Cam(PW / 2, PH / 2, lerp(0.95, 1.05, ease(u)))
    scene = bgshot(cam, "jungle_mid")
    motes(scene, t, 40, 5, (0, 300, W, 1400))
    x, y = cam.pt(jx, jy)
    h = jungle_actor_h("juliane", ppm, cam.z)
    put_actor(scene, "juliane", "worried", x - 220, y, h, "jungle", t, crop=0.86, shadow=False)
    ripples(scene, x - 220, y - 0.14 * h, h * 0.2, t)
    pts = [cam.pt(*mk("jungle_mid", f"s{k}")[:2]) for k in range(9)]
    pts = [p for p in pts if 0 <= p[1] <= H]
    tf = wt(6, "follow")

    def ui(img):
        dotted_path(img, pts, ease((t - tf) / 1.4))
        memory_inset(img, t, sh["t0"] + 0.05, 770, 470, 230)
        text_pop(img, "FOLLOW THE WATER.", W / 2, 830, 80, t, tf - 0.05)
        text_pop(img, "IT LEADS TO PEOPLE.", W / 2, 935, 80, t, wt(6, "leads") - 0.05, col=YEL)
    return scene, "jungle", [ui]


def day_value(t):
    a, b = shot_at("walk")["t0"], wt(7, "11")
    return 1 + 10 * clamp01((t - a) / (b - a))


def r_walk(sh, t, u):
    lx, ly, ppm = mk("jungle_bank_bg", "walkL")
    jx, jy, _ = mk("jungle_bank_bg", "juliane")
    base = Cam(lx, PH / 2 + 60, 1.05)
    px = lerp(lx + (jx - lx) * 0.3, jx, u)
    cam = Cam(px, PH / 2 + 60, 1.05)
    scene = bgshot(cam, "jungle_bank_bg")
    motes(scene, t, 40, 3, (0, 300, W, 1500))
    x, y = cam.pt(px, jy)
    bob = abs(math.sin(t * 2 * math.pi * 1.9)) * -10
    put_actor(scene, "juliane", "tired", x, y + bob, jungle_actor_h("juliane", ppm, cam.z), "jungle", t)
    layer(scene, cam.par(base, 2.4), "jungle_bank_fg", blur=3.5)
    return scene, "jungle", [lambda img: day_counter(img, t, day_value(t))]


def water_pt(px, py):
    """A point on the jungle_mid stream surface; its scale (ppm) is linear in y on a ground plane, fitted to two stream marks."""
    _, y0, p0 = mk("jungle_mid", "juliane")
    _, y1, p1 = mk("jungle_mid", "s0")
    return px, py, p0 + (py - y0) * (p1 - p0) / (y1 - y0)


def r_wade(sh, t, u):
    jx, jy, ppm = water_pt(930, 1450)                          # nearer + left of the bank mark: bigger, off the frame edge
    cam = Cam(lerp(700, 760, u), PH / 2 + 80, lerp(1.08, 1.16, u))
    scene = bgshot(cam, "jungle_mid")
    x, y = cam.pt(jx, jy)
    h = jungle_actor_h("juliane", ppm, cam.z) * 1.15
    x += lerp(-40, 40, u)
    wl = y + 4 * math.sin(t * 9)                                # waterline = stream surface at the mark
    put_actor(scene, "juliane", "tired", x, wl + 0.3 * h, h, "jungle", t, crop=0.7, shadow=False)
    ripples(scene, x, wl, h * 0.24, t)
    splash(scene, x, wl, h * 0.25, t, seed=2)
    return scene, "jungle", [lambda img: day_counter(img, t, day_value(t))]


def r_swim(sh, t, u):
    jx, jy, ppm = water_pt(980, 1380)
    cam = Cam(jx, jy - 0.6 * ppm, lerp(1.25, 1.35, u))
    scene = bgshot(cam, "jungle_mid")
    x, y = cam.pt(jx, jy)
    h = jungle_actor_h("juliane", ppm, cam.z) * 1.3
    wl = y + 6 * math.sin(t * 6)                                # waterline = stream surface at the mark
    x += lerp(-40, 40, u)
    put_actor(scene, "juliane", "worried", x, wl + 0.78 * h, h, "jungle", t, crop=0.24, shadow=False)
    d = ImageDraw.Draw(scene, "RGBA")
    a = t * 7
    for s in (-1, 1):                                           # arm strokes
        ph = math.sin(a + (0 if s > 0 else math.pi))
        if ph > 0:
            cx, cy = x + s * h * 0.2, wl - ph * h * 0.12
            arm = [(x + s * h * 0.08, wl), (cx, cy), (cx + s * h * 0.08, wl - ph * 0.04 * h)]
            aw = int(h * 0.04)
            d.line(arm, fill=(40, 30, 26, 255), width=aw + 6, joint="curve")          # ink outline like the cast
            d.line(arm, fill=(214, 168, 132, 255), width=aw, joint="curve")
            hx, hy = arm[-1]
            d.ellipse([hx - aw * 0.8 - 3, hy - aw * 0.8 - 3, hx + aw * 0.8 + 3, hy + aw * 0.8 + 3], fill=(40, 30, 26, 255))
            d.ellipse([hx - aw * 0.8, hy - aw * 0.8, hx + aw * 0.8, hy + aw * 0.8], fill=(214, 168, 132, 255))
    ripples(scene, x, wl, h * 0.3, t, 4)
    splash(scene, x + 50, wl, h * 0.3, t, seed=7)
    return scene, "jungle", [lambda img: day_counter(img, t, day_value(t))]


def r_days(sh, t, u):
    cam = Cam(PW / 2, PH / 2, lerp(1.0, 1.12, ease(u)), rot=lerp(-2, 1, u))
    scene = bgshot(cam, "canopy_day")
    birds(scene, t, 6, 31, (0, 500, W, 800), 14, col=(245, 245, 240), speed=90)
    scene = ImageChops.multiply(scene, solid((200, 205, 215)))
    return scene, "today", [lambda img: day_counter(img, t, day_value(t), big=True, t_big=wt(7, "11"))]


@functools.lru_cache(maxsize=1)
def lantern_xy():
    rgb = np.asarray(plate("river_dusk").convert("RGB")).astype(np.float32)
    a = rgb.sum(2) * (rgb[..., 0] > rgb[..., 2] * 1.4)             # brightest warm spot = the lantern
    a[: int(PH * 0.35)] = 0
    a[int(PH * 0.8):] = 0
    i = int(np.argmax(a))
    return float(i % PW), float(i // PW)


def r_rescue(sh, t, u):
    jx, jy, ppm = mk("river_dusk", "juliane")
    mx_, my_, mppm = mk("river_dusk", "men")
    cam = Cam(lerp(PW / 2 + 20, 560, ease(u)), PH / 2 + 40, lerp(0.98, 1.1, ease(u)))   # pans left with the arrivals
    scene = bgshot(cam, "river_dusk")
    lx, ly = cam.pt(*lantern_xy())
    screen_at(scene, glow(190, (255, 170, 70)), lx, ly, 0.55 + 0.1 * math.sin(t * 13) + 0.05 * math.sin(t * 31))
    fireflies(scene, t, 26, 4, (0, 700, W, 1500))
    x, y = cam.pt(jx, jy)
    tr = wt(8, "rescued") - 0.3
    put_actor(scene, "juliane", "happy" if t > tr + 0.4 else "tired", x, y, C.CAST["juliane"]["H"] * ppm * cam.z, "dusk", t)
    k = ease((t - tr) / 1.0)
    if k > 0:                                                   # two figures arrive (generic silhouettes)
        for j, name in enumerate(("osei", "hale")):
            ex, ey = cam.pt(mx_ - (0.5 - 0.8 * j) * mppm, my_)      # both stop left of her, clear of her face
            sx = lerp(-200 - 140 * j, ex, k)
            ey -= abs(math.sin(t * 2 * math.pi * 1.8 + j)) * 10 * (1 - k)   # walking bob until they stop
            hh = C.CAST[name]["H"] * mppm * cam.z
            sp = actor(name, "idle", "neutral", False, int(hh) // 4 * 4, j == 1, "dusk")
            a = sp.getchannel("A")
            sil = Image.new("RGBA", sp.size, (20, 16, 20, 255))       # solid silhouette: no faces (who found her is not shown)
            sil.putalpha(a)
            rim_a = ImageChops.subtract(a, ImageChops.offset(a, -5, 0)).point(lambda v: int(v * 0.85))
            rim = Image.new("RGBA", sp.size, (255, 166, 84, 255))       # warm lantern rim on the side facing the light
            rim.putalpha(rim_a)
            pos = (int(sx - sp.width / 2), int(ey - sp.height))
            scene.paste(sil, pos, sil)
            scene.paste(rim, pos, rim)
    return scene, "dusk", []


@functools.lru_cache(maxsize=1)
def survivor_bg():
    return plate("river_dusk").convert("RGB").filter(ImageFilter.GaussianBlur(10)).convert("RGBA")


def r_survivor(sh, t, u):
    cam = Cam(PW / 2, PH / 2, lerp(1.0, 1.08, u))
    scene = cam.shoot(survivor_bg()).convert("RGB")
    scene = ImageChops.multiply(scene, solid((110, 100, 110)))
    fireflies(scene, t, 14, 9, (0, 400, W, 1500))

    def ui(img):
        text_pop(img, "THE ONLY", W / 2, 720, 104, t, sh["t0"] + 0.05)
        text_pop(img, "SURVIVOR", W / 2, 880, 176, t, sh["t0"] + 0.2, col=YEL, stroke=14)
        text_pop(img, "Her mother did not survive.", W / 2, 1050, 54, t, sh["t0"] + 0.6, fnt="Inter-SemiBold.otf", stroke=6, fade=True,
                 dur=0.4)
    return scene, "dusk", [ui]


def r_protect(sh, t, u):
    cam = Cam(PW / 2, lerp(PH / 2 + 60, PH / 2 - 40, u), lerp(0.94, 1.16, ease(u)), rot=lerp(-2.5, 1.5, u))
    scene = bgshot(cam, "canopy_day")
    birds(scene, t, 7, 41, (0, 520, W, 900), 15, col=(250, 250, 246), speed=80)

    def ui(img):
        text_pop(img, "TODAY", W / 2, 420, 150, t, wt(9, "today") - 0.05, col=YEL, stroke=14)
        shield(img, W / 2, 700, 120, t, wt(9, "protects") - 0.05)
    return scene, "today", [ui]


def r_station(sh, t, u):
    jx, jy, ppm = mk("station_day", "juliane")
    cam = Cam(lerp(PW / 2, jx, 0.4 * u), PH / 2 + 80, lerp(0.98, 1.1, ease(u)))
    scene = bgshot(cam, "station_day")
    x, y = cam.pt(jx, jy)
    put_actor(scene, "juliane_old", "happy", x, y, C.CAST["juliane_old"]["H"] * ppm * cam.z, "today", t)
    butterflies(scene, t, [(x + 260, y - 700), (x - 300, y - 420)], 34)
    L, total = timeline()
    te = L[10]["t1"] + 0.3

    def ui(img):
        name_tag(img, "JULIANE KOEPCKE", "now Diller · biologist · runs Panguana station", t, sh["t0"] + 0.05)
        if t >= te:
            k = clamp01((t - te) / 0.4)
            img.paste(ImageChops.multiply(img, solid((90, 90, 96))), (0, 0), Image.new("L", (W, H), int(255 * k)))
            text_pop(img, "COULD YOU SURVIVE", W / 2, 770, 84, t, te)            # 84 px: fits 1080 with the pop overshoot
            text_pop(img, "11 DAYS?", W / 2, 930, 200, t, te + 0.15, col=YEL, stroke=14)
    return scene, "today", [ui]


RENDER = dict(fall=r_fall, date=r_date, cabin=r_cabin, strike=r_strike, breakup=r_breakup, landing=r_landing, alone=r_alone,
              father=r_father, walk=r_walk, wade=r_wade, swim=r_swim, days=r_days, rescue=r_rescue, survivor=r_survivor,
              protect=r_protect, station=r_station)


def frame(n):
    t = n / FPS
    S = shots()
    sh = next((s for s in S if s["t0"] <= t < s["t1"]), S[-1])
    u = clamp01((t - sh["t0"]) / max(0.1, sh["t1"] - sh["t0"]))
    scene, look, uis = RENDER[sh["kind"]](sh, t, u)
    img = finish(scene, look, n)
    for f in uis:
        f(img)
    L, total = timeline()
    if not (sh["name"] == "station" and t >= L[10]["t1"] + 0.3):
        captions(img, t)
    return img


def cmd_stills(args):
    S = shots()
    ts = [float(a) for a in args] or [s["t0"] + (s["t1"] - s["t0"]) * 0.65 for s in S] + [timeline()[1] - 0.3]
    tiles = [frame(int(tm * FPS)) for tm in ts]
    for tm, im in zip(ts, tiles):
        if args:
            im.save(os.path.join(SCR, f"jk_t{tm:05.2f}.png"))
    cols = min(9, len(tiles))
    sheet = Image.new("RGB", (240 * cols, 427 * ((len(tiles) + cols - 1) // cols)))
    for k, tl in enumerate(tiles):
        sheet.paste(tl.resize((240, 427)), ((k % cols) * 240, (k // cols) * 427))
    p = os.path.join(SCR, "jk_stills.png")
    sheet.save(p)
    print(p, round(timeline()[1], 2))


def render_chunk(args):
    a, b, path = args
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for n in range(a, b):
        p.stdin.write(frame(n).tobytes())
    p.stdin.close()
    p.wait()
    return path


def cmd_render():
    import audio_jk
    v = int(os.environ.get("OUTV", 1))
    out = os.path.join(PROJ, "12_Exports", f"she_fell_from_the_sky_SHORT_v{v}.mp4")
    if os.path.exists(out):
        raise SystemExit(f"{out} exists (never overwritten)")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tmpd = os.path.join(PROJ, "renders", f"v{v}")
    os.makedirs(tmpd, exist_ok=True)
    nf = int(math.ceil(timeline()[1] * FPS))
    k = 8
    parts = [(i * nf // k, (i + 1) * nf // k, os.path.join(tmpd, f"part{i}.mp4")) for i in range(k)]
    with Pool(int(os.environ.get("JOBS", 4))) as pool:
        done = pool.map(render_chunk, parts)
    lst = os.path.join(tmpd, "parts.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in done))
    mix = audio_jk.build(v)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", mix, "-map", "0:v", "-map", "1:a",
                    "-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out], check=True)
    print(out)


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "tts":
        cmd_tts()
    elif c == "stills":
        cmd_stills(sys.argv[2:])
    elif c == "render":
        cmd_render()
    elif c == "timeline":
        L, tot = timeline()
        for ln in L:
            print(f"{ln['t0']:6.2f} {ln['t1']:6.2f} {ln['cap'][:60]}")
        for s in shots():
            print(f"  {s['name']:10s} {s['t0']:6.2f} -> {s['t1']:6.2f}")
        print("total", round(tot, 2))
