"""YouTube Short (1080x1920, 30 fps, ~40 s): "The Lie Counter". Original story, original rig (cast_wb), our own Blender
plates, Kokoro voices, our own synthesised music/SFX.
  python3 lie_counter.py tts      -> 10_Audio/lines_v1/*.wav
  python3 lie_counter.py stills   -> $SCRATCH/lc_stills.png (one frame per shot)
  OUTV=1 python3 lie_counter.py render   -> 12_Exports/lie_counter_SHORT_v{OUTV}.mp4 (never overwritten)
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
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../wrongbody"))
import cast_wb as C  # noqa: E402
C.SWEEP_SOFT = True

PROJ = os.path.abspath(os.path.join(HERE, "../../01_PROJECTS/short_lie_counter"))
PLATES = os.path.abspath(os.path.join(HERE, "../../01_PROJECTS/wrong_body_s1e1/renders/plates"))
SCR = os.environ.get("SCRATCH", "/tmp")
W, H, FPS = 1080, 1920, 30
FONT = "/usr/share/fonts/opentype/inter/"
VOICES = {"KID": ("am_liam", 1.06), "MOM": ("af_heart", 0.98)}

# who, mode (n = inner narration, s = spoken), what the voice says, what the caption shows, pause after (s)
LINES = [
    ("KID", "n", "My mom has never told a single lie. And I can prove it.", None, 0.15),
    ("KID", "n", "Everyone has a number over their head. Every lie, plus one.", None, 0.15),
    ("KID", "n", "My best friend, Jay? Forty-seven.", "My best friend, Jay? 47.", 0.1),
    ("KID", "n", "Our principal? Eight thousand and twelve.", "Our principal? 8,012.", 0.1),
    ("KID", "n", "My little sister? Two hundred. Mostly about cookies.", "My little sister? 200. Mostly about cookies.", 0.15),
    ("KID", "n", "But Mom? Zero. Her whole life.", "But Mom? 0. Her whole life.", 0.35),
    ("KID", "n", "Until tonight.", None, 0.7),
    ("KID", "n", "She was counting coins at the kitchen table.", None, 0.2),
    ("MOM", "s", "There's one plate left, sweetie. It's yours.", None, 0.25),
    ("KID", "s", "Did you eat?", None, 0.3),
    ("MOM", "s", "Of course. I'm not even hungry.", None, 1.25),
    ("KID", "n", "Her first lie. Ever. And she told it for me.", None, 0.35),
    ("KID", "s", "Mom... I'm full. You have it.", None, 1.0),
    ("KID", "n", "Best lie I ever told.", None, 2.4),
]
LEAD = 0.12


def lpath(i):
    return os.path.join(PROJ, "10_Audio/lines_v1", f"L{i + 1:02d}_v1.wav")


def cmd_tts():
    from kokoro_onnx import Kokoro
    os.makedirs(os.path.dirname(lpath(0)), exist_ok=True)
    k = Kokoro("/home/user/kokoro/kokoro-v1.0.onnx", "/home/user/kokoro/voices-v1.0.bin")
    for i, (who, _, say, _, _) in enumerate(LINES):
        if not os.path.exists(lpath(i)):
            v, sp = VOICES[who]
            a, sr = k.create(say, voice=v, speed=sp, lang="en-us")
            sf.write(lpath(i), a, sr)
    print("tts ok")


@functools.lru_cache(None)
def timeline():
    t, out = LEAD, []
    for i, (who, mode, say, cap, pause) in enumerate(LINES):
        d = sf.info(lpath(i)).duration
        out.append(dict(i=i, who=who, mode=mode, cap=cap or say, t0=t, t1=t + d, end=t + d + pause))
        t = t + d + pause
    return out, t


# ------------------------------------------------------------------ shots
# Actor: (rig name, x centre, head-top y, figure height px, expression, flip, counter key or None)
# Counter keys resolve to a function of time below.
def shots():
    L, total = timeline()
    s = []
    def at(i, k="t0"):
        return L[i][k]
    s.append(dict(t0=0, t1=at(0, "end"), bg=("flat_couch_day", 0.5, 1.05), name="hook_mom",
                  actors=[("dana", 540, 470, 1800, "happy", False, "mom")]))
    s.append(dict(t0=at(1), t1=at(1, "end"), bg=("corridor_wide_day", 0.5, 1.0), name="rule",
                  actors=[("big", 250, 760, 1150, "smirk", False, "c_big"), ("trey", 820, 740, 1150, "neutral", True, "c_trey"),
                          ("slim", 540, 900, 1050, "worried", False, None)], title="EVERY LIE = +1"))
    s.append(dict(t0=at(2), t1=at(2, "end"), bg=("corridor_lockers_day", 0.38, 1.05), name="jay",
                  actors=[("trey", 540, 500, 1750, "smirk", False, "jay")]))
    s.append(dict(t0=at(3), t1=at(3, "end"), bg=("classroom_front_day", 0.3, 1.05), name="principal",
                  actors=[("hale", 540, 500, 1750, "neutral", False, "principal")]))
    s.append(dict(t0=at(4), t1=at(4, "end"), bg=("kids_room_bed_day", 0.62, 1.05), name="sister",
                  actors=[("mia", 540, 620, 1500, "happy", False, "sister")]))
    s.append(dict(t0=at(5), t1=at(5, "end"), bg=("flat_table_night", 0.42, 1.08), name="mom_zero",
                  actors=[("dana", 540, 500, 1750, "tired", False, "mom")]))
    s.append(dict(t0=at(6), t1=at(6, "end"), bg=("flat_table_night", 0.42, 1.08), name="until", close=True,
                  actors=[("dana", 540, 560, 2600, "tired", False, "mom")]))
    s.append(dict(t0=at(7), t1=at(7, "end"), insert="coins", name="coins"))
    s.append(dict(t0=at(8), t1=at(8, "end"), bg=("flat_table_night", 0.42, 1.08), name="mom_plate",
                  actors=[("dana", 540, 500, 1750, "happy", False, "mom")]))
    s.append(dict(t0=at(9), t1=at(9, "end"), bg=("flat_table_night", 0.62, 1.08), name="kid_ask",
                  actors=[("slim", 540, 500, 1750, "worried", False, None)]))
    s.append(dict(t0=at(10), t1=at(10, "end"), bg=("flat_table_night", 0.42, 1.08), name="the_lie",
                  actors=[("dana", 540, 500, 1750, "happy", False, "mom")]))
    s.append(dict(t0=at(11), t1=at(11, "end"), bg=("flat_table_night", 0.62, 1.08), name="kid_sees",
                  actors=[("slim", 540, 540, 2300, "cry", False, None)]))
    s.append(dict(t0=at(12), t1=at(12, "end"), bg=("flat_table_night", 0.5, 1.0), name="kid_lies",
                  actors=[("dana", 300, 640, 1750, "sad", False, "mom"), ("slim", 790, 620, 1800, "happy", True, "kid")]))
    s.append(dict(t0=at(13), t1=total, bg=("flat_table_night", 0.5, 1.0), name="end",
                  actors=[("dana", 300, 640, 1750, "happy", False, "mom"), ("slim", 790, 620, 1800, "happy", True, "kid")],
                  endcard=True))
    return s


def counter(key, t):
    """-> (text, style, pop 0..1, shake px) or None. style: 'lie' red, 'zero' gold."""
    L, _ = timeline()
    if key is None:
        return None
    def pop(t0):
        u = (t - t0) / 0.35
        return max(0.0, 1.0 - u) if u >= 0 else 0.0
    if key == "mom":
        tl = L[10]["t1"] + 0.15            # the lie lands right after "I'm not even hungry."
        if t < tl:
            return ("0", "zero", pop(0.0) if t < 1 else 0, 0)
        return ("1", "lie", pop(tl), 10 * max(0, 1 - (t - tl) / 0.5))
    if key == "kid":
        tk = L[12]["t1"] + 0.1
        if t < tk:
            return ("57", "lie", 0, 0)
        return ("58", "lie", pop(tk), 6 * max(0, 1 - (t - tk) / 0.4))
    if key in ("c_big", "c_trey"):
        t0 = L[1]["t0"]
        base = {"c_big": 311, "c_trey": 46}[key]
        k = int(max(0, (t - t0 - (0.9 if key == "c_big" else 1.7))) // 1.6) + (1 if t - t0 > (0.9 if key == "c_big" else 1.7) else 0)
        k = min(k, 3)
        tl = t0 + (0.9 if key == "c_big" else 1.7) + (k - 1) * 1.6
        return (f"{base + k}", "lie", pop(tl) if k else 0, 0)
    if key == "jay":
        t0 = L[2]["t0"]
        v = 47 if t > t0 + 1.4 else 46
        return (str(v), "lie", pop(t0 + 1.4), 0)
    if key == "principal":
        t0, t1 = L[3]["t0"] + 1.0, L[3]["t1"]
        u = min(1, max(0, (t - t0) / max(0.1, t1 - t0)))
        v = int(7650 + (8012 - 7650) * (1 - (1 - u) ** 2))
        return (f"{v:,}", "lie", 0.3 if 0 < u < 1 else pop(t1), 3 if 0 < u < 1 else 0)
    if key == "sister":
        t0 = L[4]["t0"]
        return ("200", "lie", pop(t0 + 1.2), 0)
    return None


# ------------------------------------------------------------------ drawing
@functools.lru_cache(None)
def font(name, size):
    return ImageFont.truetype(FONT + name, size)


@functools.lru_cache(maxsize=64)
def bg_base(plate, fx, z):
    im = Image.open(os.path.join(PLATES, plate + "_v1.png")).convert("RGB")
    pw, ph = im.size
    ch = ph / z
    cw = ch * 9 / 16
    x0 = min(max(fx * pw - cw / 2, 0), pw - cw)
    y0 = (ph - ch) / 2
    im = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS)
    return im.filter(ImageFilter.GaussianBlur(3.2))


@functools.lru_cache(maxsize=512)
def sprite_h(name, expr, mouth, blink, h, flip, night):
    sp = C.sprite(name, "idle", expr, mouth, blink)
    sp = sp.crop(sp.getbbox())
    s = h / sp.height
    sp = sp.resize((max(1, int(sp.width * s)), h), Image.LANCZOS)
    if flip:
        sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
    if night:
        r, g, b, a = sp.split()
        r = r.point(lambda v: int(v * 0.93)); g = g.point(lambda v: int(v * 0.9)); b = b.point(lambda v: int(v * 0.97))
        sp = Image.merge("RGBA", (r, g, b, a))
    return sp


@functools.lru_cache(maxsize=64)
def env_levels(i):
    a, sr = sf.read(lpath(i))
    if a.ndim > 1:
        a = a.mean(1)
    hop = sr // FPS
    r = np.array([np.sqrt(np.mean(a[j:j + hop] ** 2)) for j in range(0, len(a), hop)] or [0])
    ref = np.percentile(r, 90) + 1e-6
    return [0 if v < ref * 0.2 else (0.5 if v < ref * 0.55 else 1.0) for v in r]


WHO_RIG = {"KID": "slim", "MOM": "dana"}


def mouth_for(rig, t):
    L, _ = timeline()
    for ln in L:
        if ln["mode"] == "s" and WHO_RIG[ln["who"]] == rig and ln["t0"] <= t < ln["t1"]:
            lv = env_levels(ln["i"])
            return lv[min(len(lv) - 1, int((t - ln["t0"]) * FPS))]
    return 0


def draw_counter(img, cx, top, txt, style, popk, shake, t, scale=1.0):
    d = ImageDraw.Draw(img, "RGBA")
    s = scale * (1 + 0.45 * popk)
    f = font("Inter-Black.otf", max(10, int(86 * s)))
    tw = d.textlength(txt, font=f)
    pw, ph = tw + 70 * s, 118 * s
    sx = math.sin(t * 60) * shake
    x0, y0 = cx - pw / 2 + sx, top - ph
    if style == "zero":
        for k in range(6, 0, -1):          # soft gold glow
            g = k * 9 * s
            d.rounded_rectangle([x0 - g, y0 - g, x0 + pw + g, y0 + ph + g], radius=ph / 2 + g, fill=(255, 214, 110, 14))
        fill, ink, edge = (255, 248, 226, 255), (196, 140, 30, 255), (196, 140, 30, 255)
    else:
        fill, ink, edge = (229, 57, 53, 255), (255, 255, 255, 255), (120, 16, 16, 255)
    d.rounded_rectangle([x0, y0, x0 + pw, y0 + ph], radius=ph / 2, fill=fill, outline=edge, width=max(2, int(6 * s)))
    d.text((x0 + pw / 2, y0 + ph / 2 + 2 * s), txt, font=f, fill=ink, anchor="mm")
    if popk > 0 and style == "lie":        # "+1" flies up and fades as the number ticks
        f2 = font("Inter-Black.otf", int(64 * scale))
        a = int(255 * popk)
        d.text((x0 + pw + 10, y0 - 40 * (1 - popk)), "+1", font=f2, fill=(255, 235, 59, a), anchor="lm",
               stroke_width=5, stroke_fill=(0, 0, 0, a))
        if popk > 0.6:                     # flash ring
            r = (1 - popk) * 260 * scale + 60
            d.ellipse([cx - r, y0 + ph / 2 - r, cx + r, y0 + ph / 2 + r], outline=(255, 255, 255, int(200 * popk)), width=8)


def insert_coins(u):
    img = Image.new("RGB", (W, H), (58, 36, 26))
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(0, H, 6):               # wood grain
        v = int(12 * math.sin(y * 0.021) + 8 * math.sin(y * 0.07))
        d.line([(0, y), (W, y)], fill=(70 + v, 44 + v // 2, 30 + v // 3, 255), width=6)
    rng = np.random.RandomState(7)
    pts = [(rng.randint(160, 920), rng.randint(560, 1320), rng.randint(46, 78)) for _ in range(14)]
    for i, (x, y, r) in enumerate(pts):
        if i / len(pts) > 0.35 + u * 0.9:  # coins get slid into the pile over the shot
            continue
        d.ellipse([x - r + 6, y - r + 10, x + r + 6, y + r + 10], fill=(0, 0, 0, 90))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(214, 168, 66, 255), outline=(140, 100, 30, 255), width=5)
        d.ellipse([x - r * 0.68, y - r * 0.68, x + r * 0.68, y + r * 0.68], outline=(240, 200, 110, 255), width=4)
    # a hand-written tally note
    d.rounded_rectangle([590, 300, 980, 520], radius=14, fill=(250, 244, 220, 255))
    f = font("Inter-Bold.otf", 52)
    d.text((620, 330), "groceries", font=f, fill=(60, 60, 70, 255))
    d.text((620, 400), "$3.40", font=font("Inter-Black.otf", 72), fill=(200, 40, 40, 255))
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    return img


def captions(img, t):
    L, _ = timeline()
    d = ImageDraw.Draw(img, "RGBA")
    for ln in L:
        if not (ln["t0"] <= t < ln["t1"] + 0.25):
            continue
        words = ln["cap"].split()
        wts = [len(w) + 3 for w in words]
        tot = sum(wts)
        dur = (ln["t1"] - ln["t0"]) * 0.97
        starts, acc = [], 0
        for w_ in wts:
            starts.append(ln["t0"] + dur * acc / tot)
            acc += w_
        cur = max([k for k, s0 in enumerate(starts) if s0 <= t] or [0])
        f = font("Inter-Black.otf", 92)
        chunks, c = [], []
        for k, w in enumerate(words):      # up to 3 words, max 880 px wide, break after punctuation
            if c and d.textlength(" ".join(words[j].upper() for j in c + [k]), font=f) > 880:
                chunks.append(c); c = []
            c.append(k)
            if len(c) == 3 or w[-1] in ".?!,":
                chunks.append(c); c = []
        if c:
            chunks.append(c)
        ch = next(c for c in chunks if cur in c)
        txts = [words[k].upper() for k in ch]
        space = d.textlength(" ", font=f)
        widths = [d.textlength(x, font=f) for x in txts]
        total = sum(widths) + space * (len(txts) - 1)
        x = W / 2 - total / 2
        y = 1470
        for k, x_t, w_ in zip(ch, txts, widths):
            col = (255, 230, 40, 255) if k == cur else (255, 255, 255, 255)
            if ln["who"] == "MOM" and k != cur:
                col = (255, 220, 236, 255)
            d.text((x, y), x_t, font=f, fill=col, anchor="lm", stroke_width=10, stroke_fill=(0, 0, 0, 255))
            x += w_ + space
        return


def title_card(img, txt, t, t0, y=300, size=118):
    k = min(1, (t - t0) / 0.25)
    s = 0.6 + 0.4 * k + 0.08 * math.sin(min(1, k) * math.pi)
    d = ImageDraw.Draw(img, "RGBA")
    f = font("Inter-Black.otf", int(size * s))
    d.text((W / 2, y), txt, font=f, fill=(255, 255, 255, 255), anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0, 255))


def frame(n):
    t = n / FPS
    sh = next(s for s in shots() if s["t0"] <= t < s["t1"] + 1e-6) if t < timeline()[1] else shots()[-1]
    u = (t - sh["t0"]) / max(0.1, sh["t1"] - sh["t0"])
    if sh.get("insert") == "coins":
        scene = insert_coins(u)
    else:
        plate, fx, z = sh["bg"]
        night = "night" in plate
        scene = bg_base(plate, fx, z).copy()
        for (rig, x, top, h, expr, flip, ck) in sorted(sh["actors"], key=lambda a: a[3]):
            mouth = mouth_for(rig, t)
            blink = ((t + hash(rig) % 7 * 0.37) % 3.7) < 0.11 and expr not in ("cry",)
            if rig == "dana" and sh["name"] in ("the_lie", "kid_lies", "end") and t > timeline()[0][10]["t1"] + 0.15:
                expr = {"the_lie": "happy", "kid_lies": "sad", "end": "happy"}[sh["name"]]
            sp = sprite_h(rig, expr, mouth, blink, h, flip, night)
            bob = math.sin(t * 2 * math.pi / 3.1 + hash(rig) % 5) * 4
            scene.paste(sp, (int(x - sp.width / 2), int(top + bob)), sp)
            c = counter(ck, t)
            if c:
                cs = 1.3 if sh["name"] == "hook_mom" else (1.2 if h > 2000 else (1.0 if h > 1200 else 0.8))
                draw_counter(scene, x, top + bob - 30, c[0], c[1], c[2], c[3], t, scale=cs)
    # slow push-in (bigger on the close-up and the reveal)
    zk = 0.10 if sh.get("close") or sh["name"] in ("the_lie",) else 0.045
    z = 1 + zk * u
    if sh["name"] == "the_lie":
        tl = timeline()[0][10]["t1"] + 0.15
        if t > tl:                        # snap zoom on the reveal
            z += 0.12 * min(1, (t - tl) / 0.2)
    if z > 1.001:
        cw, chh = W / z, H / z
        cy = H * 0.42
        scene = scene.crop((int(W / 2 - cw / 2), int(cy - chh * 0.42), int(W / 2 + cw / 2), int(cy + chh * 0.58))).resize((W, H), Image.BILINEAR)
    if sh.get("title"):
        title_card(scene, sh["title"], t, sh["t0"])
    if sh.get("endcard") and t > timeline()[0][13]["t1"] + 0.3:
        dark = Image.new("RGBA", (W, H), (0, 0, 0, int(120 * min(1, (t - timeline()[0][13]["t1"] - 0.3) / 0.4))))
        scene = Image.alpha_composite(scene.convert("RGBA"), dark).convert("RGB")
        title_card(scene, "WHAT'S YOUR", t, timeline()[0][13]["t1"] + 0.3, y=250, size=110)
        title_card(scene, "NUMBER?", t, timeline()[0][13]["t1"] + 0.45, y=390, size=160)
    else:
        captions(scene, t)
    return scene


def cmd_stills():
    tiles = []
    for s in shots():
        tm = (s["t0"] + s["t1"]) / 2 if s["name"] != "the_lie" else s["t1"] - 0.3
        tiles.append(frame(int(tm * FPS)).resize((270, 480)))
    sheet = Image.new("RGB", (270 * 7, 480 * 2))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % 7) * 270, (i // 7) * 480))
    p = os.path.join(SCR, "lc_stills.png")
    sheet.save(p)
    print(p, timeline()[1])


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
    import audio_lc
    v = int(os.environ.get("OUTV", 1))
    out = os.path.join(PROJ, "12_Exports", f"lie_counter_SHORT_v{v}.mp4")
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
    mix = audio_lc.build(timeline()[0], timeline()[1], v)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", mix, "-map", "0:v", "-map", "1:a",
                    "-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out], check=True)
    print(out)


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "tts":
        cmd_tts()
    elif c == "stills":
        cmd_stills()
    elif c == "render":
        cmd_render()
    elif c == "timeline":
        L, tot = timeline()
        for ln in L:
            print(f"{ln['t0']:6.2f} {ln['t1']:6.2f} {ln['who']} {ln['cap']}")
        print("total", round(tot, 2))
