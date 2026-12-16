"""Shared engine for the true-story-with-a-twist Shorts (the homework_short / popsicle_short format), so each new Short
is only its script, its shot list and its 2D inserts.
A Short module defines: PROJ, PREFIX, EXPORT, LINES [(say, cap, pause, fact ids)], ENDCARD ((txt, size), (txt, size)),
shots(E) -> list of shot dicts, INSERTS {name: fn(t, u, sh)}, optional PLATES {name: fn() -> RGB image},
optional BEDS and sfx(ad, S, L, E, A, ALC) for audio_story.py.
Shot keys: i (line), name, t0 (optional), bg=(plate, fx, zoom) or insert=name, actors=[(rig, pose, x, top, h, expr, flip)],
titles=[(txt, y, size)], title_t0, tag=(title, sub), stamp=(txt, t, y, colour), q=[(txt, t, y)], punch=[t...],
props=fn(draw, t, u), after=fn(img, t, u).
  python3 <short>.py tts | timeline | stills [t ...] | render   (OUTV=n, MIXV=n; never overwrites)
"""
import functools
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import homework_short as HW  # noqa: E402  (bg plates, sprites, name tag, confetti, title cards)

W, H, FPS = 1080, 1920, 30
SCR = os.environ.get("SCRATCH", "/tmp")
font, title_card, sprite, name_tag, confetti = HW.font, HW.title_card, HW.sprite, HW.name_tag, HW.confetti
VOICE = ("am_michael", 1.06)
LEAD = 0.1
CFG = None


def use(cfg):
    global CFG
    CFG = cfg


def lpath(i):
    return os.path.join(CFG.PROJ, "10_Audio/lines_v1", f"{CFG.PREFIX}{i + 1:02d}_v1.wav")


def cmd_tts():
    from kokoro_onnx import Kokoro
    os.makedirs(os.path.dirname(lpath(0)), exist_ok=True)
    k = Kokoro("/home/user/kokoro/kokoro-v1.0.onnx", "/home/user/kokoro/voices-v1.0.bin")
    for i, ln in enumerate(CFG.LINES):
        if not os.path.exists(lpath(i)):
            a, sr = k.create(ln[0], voice=VOICE[0], speed=VOICE[1], lang="en-us")
            sf.write(lpath(i), a, sr)
    print("tts ok")


@functools.lru_cache(None)
def timeline():
    t, out = LEAD, []
    for i, (say, cap, pause, _) in enumerate(CFG.LINES):
        a, sr = sf.read(lpath(i))
        if a.ndim > 1:
            a = a.mean(1)
        nz = np.nonzero(np.abs(a) > 0.01)[0]
        d = (nz[-1] - nz[0]) / sr if len(nz) else len(a) / sr
        if i in getattr(CFG, "SKIP", ()):        # line cut from the edit (its voice file keeps its number)
            d, pause = 0.0, 0.0
        out.append(dict(i=i, cap=cap or say, t0=t, t1=t + d, end=t + d + pause, trim=(nz[0] if len(nz) else 0) / sr))
        t = t + d + pause
    return out, t


def word_t(i, k):
    ln = timeline()[0][i]
    words = ln["cap"].split()
    wts = [len(w) + 3 for w in words]
    return ln["t0"] + (ln["t1"] - ln["t0"]) * 0.97 * sum(wts[:k]) / sum(wts)


def wt(i, w, n=0):
    """Start time of the (n+1)-th occurrence of word w in line i."""
    words = [x.strip(".,?!:'\"").lower() for x in timeline()[0][i]["cap"].split()]
    idx = [k for k, x in enumerate(words) if x == w.lower()][n]
    return word_t(i, idx)


def ease(u):
    u = min(1, max(0, u))
    return 1 - (1 - u) ** 3


def grad(top, bot, h=H):
    g = np.linspace(0, 1, h)[:, None]
    arr = (np.array(top) * (1 - g) + np.array(bot) * g)[:, None, :].repeat(W, 1).reshape(h, W, 3)
    return Image.fromarray(arr.astype(np.uint8))


def stamp(img, txt, t, ts, y, col=(229, 57, 53), rot=-8, w=720, size=112):
    if t < ts:
        return
    u = min(1, (t - ts) / 0.12)
    st = Image.new("RGBA", (w, 200), (0, 0, 0, 0))
    sd = ImageDraw.Draw(st)
    sd.rounded_rectangle([8, 8, w - 8, 192], radius=22, outline=col + (255,), width=14)
    sd.text((w / 2, 100), txt, font=font("Inter-Black.otf", size), fill=col + (255,), anchor="mm")
    s = 1.6 - 0.6 * u
    st = st.resize((int(w * s), int(200 * s))).rotate(rot, expand=True, resample=Image.BICUBIC)
    img.paste(st, (int(W / 2 - st.width / 2), int(y - st.height / 2)), st)


def qpop(img, txt, t, ts, y=760, size=230, col=(255, 214, 64)):
    """Curiosity punch: a big wobbling word ('WHY?', '???') that pops in and stays for the shot."""
    if t < ts:
        return
    k = ease((t - ts) / 0.22)
    s = 0.5 + 0.5 * k + 0.12 * math.sin(min(1, (t - ts) / 0.3) * math.pi)
    lay = Image.new("RGBA", (W, 520), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.text((W / 2, 260), txt, font=font("Inter-Black.otf", int(size * s)), fill=col + (255,), anchor="mm",
           stroke_width=14, stroke_fill=(0, 0, 0, 255))
    lay = lay.rotate(4 * math.sin((t - ts) * 5), resample=Image.BICUBIC)
    img.paste(lay, (0, int(y - 260)), lay)


def sparkle(d, x, y, r, fill=(255, 240, 160, 230)):
    """Four-point star (the Inter font has no star glyph)."""
    d.polygon([(x, y - r), (x + r * 0.28, y - r * 0.28), (x + r, y), (x + r * 0.28, y + r * 0.28), (x, y + r),
               (x - r * 0.28, y + r * 0.28), (x - r, y), (x - r * 0.28, y - r * 0.28)], fill=fill)


def arrow_label(d, txt, x, y, tx, ty, a=255, size=56):
    """Label with an arrow pointing at (tx, ty)."""
    f = font("Inter-Black.otf", size)
    d.line([(x, y), (tx, ty)], fill=(255, 255, 255, a), width=10)
    ang = math.atan2(ty - y, tx - x)
    for s in (-0.5, 0.5):
        d.line([(tx, ty), (tx - 44 * math.cos(ang + s), ty - 44 * math.sin(ang + s))], fill=(255, 255, 255, a), width=10)
    d.text((x, y), txt, font=f, fill=(255, 214, 64, a), anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0, a))


def calendar(t, u, y_a, y_b, label=None):
    """Calendar page flipping from year y_a to y_b over the shot (u 0..1)."""
    img = grad((214, 206, 192), (176, 166, 150))
    d = ImageDraw.Draw(img, "RGBA")
    n = y_b - y_a
    yr = min(y_b, y_a + int(ease(u * 1.15) * (n + 0.999)))
    flip = (u * 14) % 1
    x0, x1, y0, y1 = 220, 860, 520, 1300
    d.rectangle([x0 + 16, y0 + 16, x1 + 16, y1 + 16], fill=(0, 0, 0, 60))
    d.rectangle([x0, y0, x1, y1], fill=(250, 248, 240, 255), outline=(120, 110, 100, 255), width=6)
    d.rectangle([x0, y0, x1, y0 + 160], fill=(200, 52, 48, 255))
    d.text(((x0 + x1) / 2, y0 + 80), str(yr), font=font("Inter-Black.otf", 120), fill=(255, 255, 255, 255), anchor="mm")
    for r in range(5):
        for c in range(7):
            d.rectangle([x0 + 30 + c * 84, y0 + 200 + r * 96, x0 + 100 + c * 84, y0 + 270 + r * 96], outline=(200, 194, 184, 255), width=3)
    if yr < y_b and flip < 0.5:
        k = flip / 0.5
        d.polygon([(x0, y0), (x1, y0), (x1 - 200 * k, y1 - 700 * k), (x0 + 60 * k, y1 - 760 * k)], fill=(246, 244, 236, int(255 * (1 - k))))
    return img


# ------------------------------------------------------------------ drawn plates (flat 2D sets)
@functools.lru_cache(None)
def lab_plate(style="bio"):
    """Flat 2D lab: back wall, window, shelves, bench. style bio (glassware, warm) | radar (equipment racks, cool) |
    oxford (glassware, green-grey)."""
    pal = {"bio": ((232, 222, 200), (206, 192, 166)), "radar": ((178, 192, 204), (140, 156, 170)),
           "oxford": ((206, 216, 200), (170, 184, 166)), "office": ((238, 226, 206), (214, 198, 172)),
           "study": ((196, 194, 186), (156, 152, 144))}[style]
    img = grad(*pal)
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([60, 260, 400, 860], fill=(250, 248, 236, 255), outline=(120, 100, 80, 255), width=14)       # window
    d.line([(230, 260), (230, 860)], fill=(120, 100, 80, 255), width=10)
    d.line([(60, 560), (400, 560)], fill=(120, 100, 80, 255), width=10)
    d.polygon([(60, 860), (400, 860), (700, 1500), (260, 1500)], fill=(255, 255, 230, 40))
    rng = np.random.RandomState({"bio": 1, "radar": 2, "oxford": 3, "office": 4, "study": 5}[style])
    for sy in (520, 860):
        d.rectangle([470, sy, 1040, sy + 22], fill=(110, 82, 58, 255))
        x = 490
        while x < 1000:
            if style == "radar":
                w = rng.randint(90, 150)
                d.rectangle([x, sy - 200, x + w, sy], fill=(70, 78, 90, 255), outline=(40, 44, 52, 255), width=5)
                d.rectangle([x + 14, sy - 180, x + w - 14, sy - 110], fill=(40, 90, 60, 255))
                for k in range(3):
                    cx = x + 24 + k * (w - 48) / 2
                    d.ellipse([cx - 12, sy - 80, cx + 12, sy - 56], fill=(220, 220, 220, 255))
                x += w + 14
            else:
                kind = 2 if style in ("office", "study") else rng.randint(3)
                col = [(120, 180, 210), (230, 150, 90), (150, 200, 120), (200, 120, 160)][rng.randint(4)]
                if kind == 0:   # conical flask
                    d.polygon([(x + 25, sy - 150), (x + 45, sy - 150), (x + 75, sy), (x - 5, sy)], fill=(240, 248, 255, 150),
                              outline=(90, 110, 130, 255))
                    d.polygon([(x + 12, sy - 60), (x + 58, sy - 60), (x + 75, sy), (x - 5, sy)], fill=col + (220,))
                    x += 100
                elif kind == 1:  # bottle
                    d.rounded_rectangle([x, sy - 130, x + 60, sy], radius=10, fill=(150, 100, 60, 230), outline=(80, 50, 30, 255))
                    d.rectangle([x + 18, sy - 160, x + 42, sy - 130], fill=(60, 50, 40, 255))
                    d.rectangle([x + 8, sy - 100, x + 52, sy - 60], fill=(246, 240, 220, 255))
                    x += 85
                else:            # books
                    for k in range(rng.randint(3, 6)):
                        hh = rng.randint(110, 170)
                        d.rectangle([x, sy - hh, x + 30, sy], fill=tuple(int(c * 0.7) for c in col) + (255,))
                        x += 32
                    x += 20
    d.rectangle([0, 1180, W, 1230], fill=(96, 74, 56, 255))         # bench top
    d.rectangle([0, 1230, W, 1600], fill=(140, 110, 84, 255))
    for x in range(0, W, 270):
        d.rectangle([x + 20, 1260, x + 250, 1570], outline=(110, 84, 62, 255), width=6)
    d.rectangle([0, 1600, W, H], fill=(110, 104, 98, 255))           # floor
    return img.filter(ImageFilter.GaussianBlur(2.5))


def plate(name, fx, z):
    custom = getattr(CFG, "PLATES", {})
    if name in custom:
        return custom[name]()
    if name.startswith("lab_"):
        return lab_plate(name[4:])
    return HW.bg(name, fx, z)


# ------------------------------------------------------------------ captions + frame
def captions(img, t):
    L, _ = timeline()
    d = ImageDraw.Draw(img, "RGBA")
    for ln in L:
        if ln["t1"] <= ln["t0"] or not (ln["t0"] <= t < ln["t1"] + 0.25):
            continue
        words = ln["cap"].split()
        starts = [word_t(ln["i"], k) for k in range(len(words))]
        cur = max([k for k, s0 in enumerate(starts) if s0 <= t] or [0])
        f = font("Inter-Black.otf", 92)
        chunks, c = [], []
        for k, w in enumerate(words):
            if c and d.textlength(" ".join(words[j].upper() for j in c + [k]), font=f) > 880:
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
        space = d.textlength(" ", font=f)
        widths = [d.textlength(x, font=f) for x in txts]
        x = W / 2 - (sum(widths) + space * (len(txts) - 1)) / 2
        for k, x_t, w_ in zip(ch, txts, widths):
            col = (255, 230, 40, 255) if k == cur else (255, 255, 255, 255)
            d.text((x, 1470), x_t, font=f, fill=col, anchor="lm", stroke_width=10, stroke_fill=(0, 0, 0, 255))
            x += w_ + space
        return


def expr_at(e, t):
    if isinstance(e, str):
        return e
    return [x for (ts, x) in e if t >= ts][-1]


@functools.lru_cache(None)
def shots():
    L, total = timeline()
    s = CFG.shots(sys.modules[__name__])
    for k, sh in enumerate(s):
        sh.setdefault("t0", 0 if k == 0 else L[sh["i"]]["t0"])
    for k, sh in enumerate(s):
        sh["t1"] = total if k == len(s) - 1 else s[k + 1]["t0"]
    return s


def shot(name):
    return next(s for s in shots() if s["name"] == name)


def draw_actors(scene, sh, t, u, tint=None):
    for (rig, pose, x, top, h, expr, flip) in sh.get("actors", []):
        if isinstance(x, tuple):
            x = x[1] + (x[2] - x[1]) * min(1, u / 0.7)
        bob = math.sin(t * 2 * math.pi / 3.1 + hash(rig) % 5) * 4
        blink = ((t + hash(rig) % 7 * 0.37) % 3.7) < 0.11
        sp = sprite(rig, pose, expr_at(expr, t), blink, h, flip, tint)
        scene.paste(sp, (int(x - sp.width / 2), int(top + bob)), sp)


def frame(n):
    t = n / FPS
    L, total = timeline()
    S = shots()
    sh = next((s for s in S if s["t0"] <= t < s["t1"]), S[-1])
    u = (t - sh["t0"]) / max(0.1, sh["t1"] - sh["t0"])
    if sh.get("insert"):
        scene = CFG.INSERTS[sh["insert"]](t, u, sh)
    else:
        name, fx, z = sh["bg"]
        tint = next((k for k in ("night", "dawn", "dusk") if k in name), None)
        scene = plate(name, fx, z).copy()
        if sh.get("props"):
            sh["props"](ImageDraw.Draw(scene, "RGBA"), t, u)
        draw_actors(scene, sh, t, u, tint)
    if sh.get("after"):
        sh["after"](scene, t, u)
    zk = sh.get("zoom", 0.045 if not sh.get("insert") else 0.03)
    z = 1 + zk * u
    for tp in sh.get("punch", []):               # zoom kick on a key word
        if t >= tp:
            z += 0.07 * math.exp(-(t - tp) * 2.5)
    if z > 1.001:
        cw, chh = W / z, H / z
        scene = scene.crop((int(W / 2 - cw / 2), int(H * 0.42 - chh * 0.42), int(W / 2 + cw / 2), int(H * 0.42 + chh * 0.58))).resize(
            (W, H), Image.BILINEAR)
    for (txt, y, size) in sh.get("titles", []):
        title_card(scene, txt, t, sh.get("title_t0", sh["t0"]) + (0.15 if y > 300 else 0), y=y, size=size)
    if sh.get("tag"):
        name_tag(scene, *sh["tag"], t, sh["t0"])
    if sh.get("stamp"):
        st = tuple(sh["stamp"])
        txt, ts, y, col = st + ((380, (229, 57, 53))[len(st) - 2:])
        stamp(scene, txt, t, ts, y, col=col)
    for q in sh.get("q", []):
        qpop(scene, q[0], t, q[1], *q[2:])
    te = L[-1]["t1"] + 0.3
    if sh is S[-1] and t > te:
        dark = Image.new("RGBA", (W, H), (0, 0, 0, int(130 * min(1, (t - te) / 0.4))))
        scene = Image.alpha_composite(scene.convert("RGBA"), dark).convert("RGB")
        (a, sa), (b, sb) = CFG.ENDCARD
        title_card(scene, a, t, te, y=760, size=sa)
        title_card(scene, b, t, te + 0.15, y=900, size=sb)
    else:
        captions(scene, t)
    return scene


# ------------------------------------------------------------------ commands
def cmd_stills(args):
    S = shots()
    ts = [float(a) for a in args] or [s["t0"] + (s["t1"] - s["t0"]) * 0.7 for s in S] + [timeline()[1] - 0.3]
    tiles = [frame(int(tm * FPS)).resize((270, 480)) for tm in ts]
    cols = 9
    sheet = Image.new("RGB", (270 * cols, 480 * ((len(tiles) + cols - 1) // cols)))
    for k, tl in enumerate(tiles):
        sheet.paste(tl, ((k % cols) * 270, (k // cols) * 480))
    p = os.path.join(SCR, f"{CFG.PREFIX}_stills.png")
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
    import audio_story
    v = int(os.environ.get("OUTV", 1))
    out = os.path.join(CFG.PROJ, "12_Exports", f"{CFG.EXPORT}_SHORT_v{v}.mp4")
    if os.path.exists(out):
        raise SystemExit(f"{out} exists (never overwritten)")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tmpd = os.path.join(CFG.PROJ, "renders", f"v{v}")
    os.makedirs(tmpd, exist_ok=True)
    nf = int(math.ceil(timeline()[1] * FPS))
    k = 8
    parts = [(i * nf // k, (i + 1) * nf // k, os.path.join(tmpd, f"part{i}.mp4")) for i in range(k)]
    with Pool(int(os.environ.get("JOBS", 4))) as pool:
        done = pool.map(render_chunk, parts)
    lst = os.path.join(tmpd, "parts.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in done))
    mix = audio_story.build(CFG, int(os.environ.get("MIXV", v)))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", mix, "-map", "0:v", "-map", "1:a",
                    "-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out], check=True)
    print(out)


def main(cfg):
    use(cfg)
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
            print(f"{ln['t0']:6.2f} {ln['t1']:6.2f} {ln['cap'][:70]}")
        print("total", round(tot, 2))
