"""YouTube Short (1080x1920, 30 fps, ~60 s): "The Unsolved Homework" - a TRUE story told in the true-story-with-a-twist
format (flat 2D cast on lit 3D plates). Every narrated claim maps to 01_PROJECTS/short_unsolved_homework/facts_v1.json.
  python3 homework_short.py tts | timeline | stills | render   (OUTV=n for render; never overwrites)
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
import lie_counter as LC  # noqa: E402  (font, title_card, rig with SWEEP_SOFT=True)
C = LC.C

PROJ = os.path.abspath(os.path.join(HERE, "../../01_PROJECTS/short_unsolved_homework"))
PLATES = LC.PLATES
SCR = os.environ.get("SCRATCH", "/tmp")
W, H, FPS = 1080, 1920, 30
font, title_card = LC.font, LC.title_card
VOICE = ("am_michael", 1.06)

# what the narrator says (TTS spelling), what the caption shows, pause after (s), fact ids
LINES = [
    ("In 1939, a student showed up late to class... and accidentally solved two problems nobody in the world had solved.",
     "In 1939, a student showed up late to class... and accidentally solved 2 problems nobody in the world had solved.", 0.2, "F1 F5"),
    ("His name was George Dantzig. A grad student at Berkeley.", None, 0.15, "F1"),
    ("He slipped in late. Two problems were written on the blackboard.", "He slipped in late. 2 problems were written on the blackboard.", 0.1, "F1 F2"),
    ("He figured: homework. So he copied them down.", None, 0.15, "F2"),
    ("They were way harder than normal homework.", None, 0.1, "F5"),
    ("But he kept going... solved them both... and handed them in.", None, 0.5, "F3"),
    ("Six weeks later. Sunday morning.", "6 weeks later. Sunday morning.", 0.9, "F4"),
    ("Someone was banging on his front door.", None, 0.2, "F4"),
    ("It was his professor, Jerzy Neyman. And he was excited.", None, 0.2, "F4"),
    ("Those weren't homework. They were two famous unsolved problems in statistics.",
     "Those weren't homework. They were 2 famous unsolved problems in statistics.", 0.4, "F5"),
    ("Nobody told George they were unsolved. So he just... solved them.", None, 0.5, "F5"),
    ("Later, when he needed a P H D thesis, Neyman told him to put those two problems in a binder.",
     "Later, when he needed a PhD thesis, Neyman told him to put those 2 problems in a binder.", 0.2, "F6"),
    ("That was his P H D.", "That was his PhD.", 0.6, "F6"),
    ("Sounds like an urban legend. It's not. Dantzig told this story himself.", None, 2.6, "F7"),
]
LEAD = 0.1


def lpath(i):
    return os.path.join(PROJ, "10_Audio/lines_v1", f"N{i + 1:02d}_v1.wav")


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
    """Start time of caption word k of line i (same char-weighted estimate the captions use)."""
    ln = timeline()[0][i]
    words = ln["cap"].split()
    wts = [len(w) + 3 for w in words]
    return ln["t0"] + (ln["t1"] - ln["t0"]) * 0.97 * sum(wts[:k]) / sum(wts)


def word_idx(i, word):
    words = [w.strip(".,?!:").lower() for w in timeline()[0][i]["cap"].split()]
    return words.index(word.lower())


# ------------------------------------------------------------------ plates
BOARD = (570, 348, 1552, 706)        # whiteboard on the classroom plate (2304x1296) -> painted as a chalkboard
P1, P2 = "Σ (x − μ)² / σ²  =  ?", "P( T > t )  ≤  α   ?"


def chalk(d, xy, txt, size, fill=(236, 240, 228, 235)):
    d.text(xy, txt, font=font("Inter-Bold.otf", size), fill=fill)


@functools.lru_cache(maxsize=16)
def plate(name):
    im = Image.open(os.path.join(PLATES, name + "_v1.png")).convert("RGB")
    if name.startswith("classroom"):
        d = ImageDraw.Draw(im, "RGBA")
        x0, y0, x1, y1 = BOARD
        d.rectangle([x0 - 14, y0 - 14, x1 + 14, y1 + 14], fill=(120, 84, 52, 255))
        d.rectangle([x0, y0, x1, y1], fill=(38, 64, 52, 255))
        chalk(d, (x0 + 40, y0 + 50), "1.  " + P1, 64)
        chalk(d, (x0 + 40, y0 + 190), "2.  " + P2, 64)
        d.rectangle([x0 + 30, y1 - 8, x1 - 30, y1 + 6], fill=(140, 104, 70, 255))
    return im


@functools.lru_cache(maxsize=64)
def bg(name, fx, z):
    im = plate(name)
    pw, ph = im.size
    ch = ph / z
    cw = ch * 9 / 16
    x0 = min(max(fx * pw - cw / 2, 0), pw - cw)
    y0 = (ph - ch) / 2
    im = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS)
    return im.filter(ImageFilter.GaussianBlur(2.6))


@functools.lru_cache(maxsize=512)
def sprite(name, pose, expr, blink, h, flip, tint):
    sp = C.sprite(name, pose, expr, 0, blink)
    sp = sp.crop(sp.getbbox())
    s = h / sp.height
    sp = sp.resize((max(1, int(sp.width * s)), h), Image.LANCZOS)
    if flip:
        sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
    if tint:
        k = {"night": (0.9, 0.88, 0.98), "dawn": (1.0, 0.95, 0.9), "dusk": (1.0, 0.9, 0.84)}[tint]
        r, g, b, a = sp.split()
        r, g, b = (ch.point(lambda v, m=m: int(v * m)) for ch, m in zip((r, g, b), k))
        sp = Image.merge("RGBA", (r, g, b, a))
    return sp


# ------------------------------------------------------------------ inserts (full-frame 2D close-ups)
def board_frame():
    img = Image.new("RGB", (W, H), (34, 58, 47))
    d = ImageDraw.Draw(img, "RGBA")
    rng = np.random.RandomState(3)
    for _ in range(900):                    # old chalk smudges
        x, y, r = rng.randint(0, W), rng.randint(0, H), rng.randint(20, 90)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 3))
    d.rectangle([0, 0, W, 60], fill=(120, 84, 52, 255))
    d.rectangle([0, H - 120, W, H], fill=(120, 84, 52, 255))
    return img, d


def insert_board(t, i):
    img, d = board_frame()
    stamps = i is not None
    chalk(d, (90, 430), "1.", 120)
    chalk(d, (90, 590), P1, 92)
    chalk(d, (90, 900), "2.", 120)
    chalk(d, (90, 1060), P2, 104)
    for k, (y, word) in enumerate(((640, "unsolved"), (1110, "unsolved")) if stamps else ()):
        ts = word_t(i, word_idx(i, word)) + 0.12 * k
        if t >= ts:                         # red stamp slams on each problem
            u = min(1, (t - ts) / 0.12)
            st = Image.new("RGBA", (760, 200), (0, 0, 0, 0))
            sd = ImageDraw.Draw(st)
            sd.rounded_rectangle([8, 8, 752, 192], radius=22, outline=(229, 57, 53, 255), width=14)
            sd.text((380, 100), "UNSOLVED", font=font("Inter-Black.otf", 120), fill=(229, 57, 53, 255), anchor="mm")
            s = 1.6 - 0.6 * u
            st = st.resize((int(760 * s), int(200 * s))).rotate(-9 + 4 * k, expand=True, resample=Image.BICUBIC)
            img.paste(st, (int(W / 2 - st.width / 2), int(y - st.height / 2)), st)
    return img.filter(ImageFilter.GaussianBlur(0.5))


def insert_notebook(u):
    img = Image.new("RGB", (W, H), (250, 247, 236))
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(300, H - 80, 86):
        d.line([(0, y), (W, y)], fill=(150, 180, 220, 255), width=3)
    d.line([(150, 0), (150, H)], fill=(230, 120, 120, 255), width=4)
    ink = (40, 52, 110, 255)
    rows = [("HOMEWORK", 520, "Inter-Black.otf", 120), ("1.  " + P1, 760, "Inter-Bold.otf", 68), ("2.  " + P2, 1020, "Inter-Bold.otf", 80)]
    tot = sum(len(r[0]) for r in rows)
    shown = u * 1.15 * tot
    pen = None
    for txt, y, fn, sz in rows:
        n = int(max(0, min(len(txt), shown)))
        shown -= len(txt)
        if n <= 0:
            continue
        f = font(fn, sz)
        d.text((200, y), txt[:n], font=f, fill=ink, anchor="lm")
        if txt == "HOMEWORK" and n == len(txt):
            d.line([(200, y + 75), (200 + d.textlength(txt, font=f), y + 70)], fill=ink, width=8)
        if n < len(txt):
            pen = (200 + d.textlength(txt[:n], font=f), y)
    if pen:                                 # pencil tip follows the writing
        x, y = pen
        d.polygon([(x, y + 10), (x + 40, y - 70), (x + 300, y - 330), (x + 260, y - 370), (x - 4, y - 110)], fill=(242, 193, 78, 255),
                  outline=(120, 90, 30, 255))
        d.polygon([(x, y + 10), (x + 26, y - 50), (x - 2, y - 70)], fill=(60, 50, 40, 255))
    return img


def insert_binder(u):
    img = Image.new("RGB", (W, H), (70, 46, 32))
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(0, H, 6):
        v = int(10 * math.sin(y * 0.02) + 6 * math.sin(y * 0.09))
        d.line([(0, y), (W, y)], fill=(82 + v, 54 + v // 2, 36 + v // 3, 255), width=6)
    d.rounded_rectangle([150, 470, 930, 1450], radius=26, fill=(0, 0, 0, 90))
    d.rounded_rectangle([130, 440, 910, 1420], radius=26, fill=(36, 58, 110, 255), outline=(18, 28, 60, 255), width=8)
    for y in (560, 930, 1300):              # rings
        d.ellipse([170, y - 30, 230, y + 30], outline=(200, 200, 210, 255), width=10)
    d.rounded_rectangle([300, 480, 860, 680], radius=12, fill=(246, 240, 222, 255))
    d.text((580, 545), "Ph.D. THESIS", font=font("Inter-Black.otf", 64), fill=(40, 40, 50, 255), anchor="mm")
    d.text((580, 625), "George B. Dantzig", font=font("Inter-Bold.otf", 44), fill=(60, 60, 70, 255), anchor="mm")
    for k in range(2):                      # the two solved problems slide into the binder
        v = min(1, max(0, (u - 0.1 - 0.25 * k) / 0.35))
        e = 1 - (1 - v) ** 3
        y = -700 + e * (1430 + 40 * k)
        x = 290 + 50 * k
        d.rectangle([x, y, x + 520, y + 640], fill=(250, 248, 240, 255), outline=(170, 170, 170, 255), width=3)
        d.text((x + 40, y + 60), f"{k + 1}.", font=font("Inter-Black.otf", 60), fill=(40, 52, 110, 255))
        for j in range(7):
            d.line([(x + 40, y + 160 + j * 62), (x + 470 - (j % 3) * 60, y + 160 + j * 62)], fill=(40, 52, 110, 200), width=5)
        d.text((x + 420, y + 560), "✓", font=font("Inter-Black.otf", 110), fill=(46, 160, 67, 255), anchor="mm")
    return img


# ------------------------------------------------------------------ shots
# actor: (rig, pose, x centre, head-top y, height px, expr or [(t, expr), ...], flip)
def shots():
    L, total = timeline()
    at = lambda i, k="t0": L[i][k]  # noqa: E731
    wt = lambda i, w: word_t(i, word_idx(i, w))  # noqa: E731
    s = [
        dict(i=0, name="hook", bg=("corridor_wide_day", 0.5, 1.0), run=True,
             actors=[("george", "hold", 540, None, None, "worried", False)], titles=[("HE THOUGHT IT", 250, 92), ("WAS HOMEWORK", 365, 104)]),
        dict(i=0, name="hook_board", insert="board_clean", t0=wt(0, "and"), title_t0=0.0,
             titles=[("HE THOUGHT IT", 250, 92), ("WAS HOMEWORK", 365, 104)]),
        dict(i=1, name="intro", bg=("corridor_wide_day", 0.42, 1.05),
             actors=[("george", "hold", 540, 560, 1700, "happy", False)], tag=("GEORGE DANTZIG", "grad student · UC Berkeley · 1939")),
        dict(i=2, name="board", bg=("classroom_front_day", 0.385, 1.0),
             actors=[("george", "hold", 860, 900, 1150, "worried", True)]),
        dict(i=3, name="notebook", insert="notebook"),
        dict(i=4, name="desk", bg=("owen_room_desk_night", 0.55, 1.05), balls=True,
             actors=[("george", "draw", 540, 640, 1650, "tired", False)]),
        dict(i=5, name="solved", bg=("owen_room_desk_night", 0.55, 1.12),
             actors=[("george", "draw", 540, 560, 1800, [(0, "worried"), (wt(5, "solved"), "happy")], False)],
             checks=(wt(5, "solved"), wt(5, "both"))),
        dict(i=6, name="weeks", bg=("flat_door_dawn", 0.3, 1.05), actors=[],
             titles=[("6 WEEKS LATER", 330, 118), ("SUNDAY MORNING", 470, 84)]),
        dict(i=7, name="bang", bg=("flat_door_dawn", 0.3, 1.05), bang=True,
             actors=[("george_robe", "idle", ("walk", 1250, 800), 700, 1450, "shock", True)]),
        dict(i=8, name="neyman", bg=("flat_door_dawn", 0.3, 1.05),
             actors=[("neyman", "hold", 330, 640, 1500, "happy", False), ("george_robe", "idle", 800, 660, 1450, "shock", True)],
             tag=("JERZY NEYMAN", "his professor")),
        dict(i=9, name="reveal", insert="board"),
        dict(i=10, name="shock", bg=("flat_door_dawn", 0.5, 1.1), close=True,
             actors=[("george_robe", "idle", 540, 520, 2500, "shock", False)]),
        dict(i=11, name="binder", insert="binder"),
        dict(i=12, name="phd", bg=("classroom_front_day", 0.46, 1.0), cap_on=True, confetti=True,
             actors=[("george", "hold", 540, 700, 1500, "happy", False)], titles=[("Ph.D.", 330, 170)]),
        dict(i=13, name="legend", bg=("park_bench_dusk", 0.5, 1.0), endcard=True,
             actors=[("george_old", "idle", 540, 640, 1500, "happy", False)], stamp=wt(13, "not")),
    ]
    for k, sh in enumerate(s):
        sh.setdefault("t0", 0 if k == 0 else at(sh["i"]))
    for k, sh in enumerate(s):
        sh["t1"] = total if k == len(s) - 1 else s[k + 1]["t0"]
    return s


# ------------------------------------------------------------------ overlays
def name_tag(img, title, sub, t, t0):
    k = min(1, max(0, (t - t0 - 0.3) / 0.25))
    if k <= 0:
        return
    d = ImageDraw.Draw(img, "RGBA")
    x = -500 + 560 * (1 - (1 - k) ** 3)
    d.rounded_rectangle([x, 190, x + 900, 360], radius=24, fill=(20, 22, 30, 215))
    d.rectangle([x, 190, x + 22, 360], fill=(255, 214, 64, 255))
    d.text((x + 60, 245), title, font=font("Inter-Black.otf", 74), fill=(255, 214, 64, 255), anchor="lm")
    d.text((x + 60, 318), sub, font=font("Inter-Bold.otf", 44), fill=(240, 240, 240, 255), anchor="lm")


def check_marks(img, t, times):
    d = ImageDraw.Draw(img, "RGBA")
    for k, ts in enumerate(times):
        if t < ts:
            continue
        u = min(1, (t - ts) / 0.25)
        s = 1 + 0.5 * (1 - u)
        cx, cy, r = 360 + 360 * k, 300, 110 * s
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(46, 160, 67, 255), outline=(255, 255, 255, 255), width=10)
        d.text((cx, cy + 6), "✓", font=font("Inter-Black.otf", int(170 * s)), fill=(255, 255, 255, 255), anchor="mm")


def bang_fx(img, t, t0):
    """BANG! bursts by the door; returns a shake offset."""
    d = ImageDraw.Draw(img, "RGBA")
    shake = 0
    for k, tb in enumerate((t0 - 0.05, t0 + 0.3, t0 + 0.65, t0 + 1.35, t0 + 1.7)):
        dt = t - tb
        if 0 <= dt < 0.32:
            u = dt / 0.32
            x, y = 330 + (k % 2) * 70, 560 + (k % 3) * 120
            f = font("Inter-Black.otf", int(130 * (1.25 - 0.3 * u)))
            d.text((x, y), "BANG!", font=f, fill=(255, 235, 59, int(255 * (1 - u * 0.6))), anchor="mm", stroke_width=10,
                   stroke_fill=(0, 0, 0, int(255 * (1 - u * 0.6))))
            shake = 14 * (1 - u)
    return shake


def mortarboard(img, cx, top, w):
    d = ImageDraw.Draw(img, "RGBA")
    d.polygon([(cx - w * 0.62, top + w * 0.02), (cx, top - w * 0.22), (cx + w * 0.62, top + w * 0.02), (cx, top + w * 0.26)],
              fill=(24, 24, 30, 255))
    d.rectangle([cx - w * 0.3, top + w * 0.1, cx + w * 0.3, top + w * 0.3], fill=(24, 24, 30, 255))
    d.line([(cx, top + w * 0.02), (cx + w * 0.5, top + w * 0.1), (cx + w * 0.5, top + w * 0.45)], fill=(255, 196, 40, 255), width=8)


def confetti(img, t, t0):
    d = ImageDraw.Draw(img, "RGBA")
    rng = np.random.RandomState(11)
    cols = [(255, 214, 64), (229, 57, 53), (46, 160, 67), (66, 133, 244), (255, 255, 255)]
    for k in range(90):
        x0, sp, ph = rng.randint(0, W), rng.uniform(380, 620), rng.uniform(0, 1.2)
        y = -60 + (t - t0 - ph) * sp
        if y < -60 or y > H:
            continue
        x = x0 + 40 * math.sin(t * 3 + k)
        a = (t * 4 + k) % math.pi
        dw, dh = 22 * abs(math.cos(a)) + 4, 12
        d.rectangle([x - dw, y - dh, x + dw, y + dh], fill=cols[k % 5] + (255,))


def stamp_true(img, t, ts):
    if t < ts:
        return
    u = min(1, (t - ts) / 0.14)
    st = Image.new("RGBA", (700, 190), (0, 0, 0, 0))
    sd = ImageDraw.Draw(st)
    sd.rounded_rectangle([8, 8, 692, 182], radius=22, outline=(46, 180, 80, 255), width=14)
    sd.text((350, 95), "TRUE STORY", font=font("Inter-Black.otf", 104), fill=(46, 180, 80, 255), anchor="mm")
    s = 1.6 - 0.6 * u
    st = st.resize((int(700 * s), int(190 * s))).rotate(7, expand=True, resample=Image.BICUBIC)
    img.paste(st, (int(W / 2 - st.width / 2), int(330 - st.height / 2)), st)


def captions(img, t):
    L, _ = timeline()
    d = ImageDraw.Draw(img, "RGBA")
    for ln in L:
        if not (ln["t0"] <= t < ln["t1"] + 0.25):
            continue
        words = ln["cap"].split()
        starts = [word_t(ln["i"], k) for k in range(len(words))]
        cur = max([k for k, s0 in enumerate(starts) if s0 <= t] or [0])
        f = font("Inter-Black.otf", 92)
        chunks, c = [], []
        for k, w in enumerate(words):      # up to 3 words, max 880 px wide, break after punctuation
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


def frame(n):
    t = n / FPS
    L, total = timeline()
    S = shots()
    sh = next((s for s in S if s["t0"] <= t < s["t1"]), S[-1])
    u = (t - sh["t0"]) / max(0.1, sh["t1"] - sh["t0"])
    shake = 0
    if sh.get("insert") == "board":
        scene = insert_board(t, sh["i"])
    elif sh.get("insert") == "board_clean":
        scene = insert_board(t, None)
    elif sh.get("insert") == "notebook":
        scene = insert_notebook(u)
    elif sh.get("insert") == "binder":
        scene = insert_binder(u)
    else:
        name, fx, z = sh["bg"]
        tint = next((k for k in ("night", "dawn", "dusk") if k in name), None)
        scene = bg(name, fx, z).copy()
        if sh.get("balls"):                 # crumpled attempts pile up on the floor
            d = ImageDraw.Draw(scene, "RGBA")
            rng = np.random.RandomState(5)
            for k in range(int(2 + 9 * u)):
                x, y, r = rng.randint(80, 1000), rng.randint(1560, 1800), rng.randint(34, 52)
                d.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], fill=(236, 236, 228, 255), outline=(150, 150, 150, 255), width=4)
                d.line([(x - r * 0.5, y - 5), (x + r * 0.3, y + 8)], fill=(170, 170, 170, 255), width=3)
        if sh.get("bang"):
            shake = bang_fx(scene, t, L[sh["i"]]["t0"])
        if sh.get("confetti"):
            confetti(scene, t, sh["t0"] + 0.3)
        for (rig, pose, x, top, h, expr, flip) in sh["actors"]:
            if isinstance(x, tuple):        # walks in: ("walk", x_from, x_to)
                x = x[1] + (x[2] - x[1]) * min(1, u / 0.45)
            bob = math.sin(t * 2 * math.pi / 3.1 + hash(rig) % 5) * 4
            if sh.get("run"):               # runs toward camera
                h = int(1050 + 800 * u)
                top = int(760 - 330 * u)
                bob = abs(math.sin(t * 2 * math.pi * 2.2)) * -22
            blink = ((t + hash(rig) % 7 * 0.37) % 3.7) < 0.11
            sp = sprite(rig, pose, expr_at(expr, t), blink, h, flip, tint)
            scene.paste(sp, (int(x - sp.width / 2), int(top + bob)), sp)
            if sh.get("cap_on"):
                mortarboard(scene, x, top + bob + sp.width * 0.06, sp.width * 0.6)
        if sh.get("checks"):
            check_marks(scene, t, sh["checks"])
    zk = 0.10 if sh.get("close") else (0.0 if sh.get("insert") == "notebook" else 0.045)
    z = 1 + zk * u
    if z > 1.001 or shake:
        cw, chh = W / z, H / z
        cy = H * 0.42 + math.sin(t * 70) * shake
        cx = W / 2 + math.cos(t * 55) * shake
        scene = scene.crop((int(cx - cw / 2), int(cy - chh * 0.42), int(cx + cw / 2), int(cy + chh * 0.58))).resize((W, H), Image.BILINEAR)
    for (txt, y, size) in sh.get("titles", []):
        title_card(scene, txt, t, sh.get("title_t0", sh["t0"]) + (0.15 if y > 300 else 0), y=y, size=size)
    if sh.get("tag"):
        name_tag(scene, *sh["tag"], t, sh["t0"])
    if sh.get("stamp"):
        stamp_true(scene, t, sh["stamp"])
    if sh.get("endcard") and t > L[13]["t1"] + 0.3:
        te = L[13]["t1"] + 0.3
        dark = Image.new("RGBA", (W, H), (0, 0, 0, int(130 * min(1, (t - te) / 0.4))))
        scene = Image.alpha_composite(scene.convert("RGBA"), dark).convert("RGB")
        title_card(scene, "WOULD YOU", t, te, y=760, size=130)
        title_card(scene, "HAVE TRIED?", t, te + 0.15, y=910, size=150)
    else:
        captions(scene, t)
    return scene


def cmd_stills():
    S = shots()
    tiles = []
    for s in S:
        tm = s["t0"] + (s["t1"] - s["t0"]) * 0.7
        tiles.append(frame(int(tm * FPS)).resize((270, 480)))
    tiles.append(frame(int((timeline()[1] - 0.3) * FPS)).resize((270, 480)))
    cols = 8
    sheet = Image.new("RGB", (270 * cols, 480 * ((len(tiles) + cols - 1) // cols)))
    for k, tl in enumerate(tiles):
        sheet.paste(tl, ((k % cols) * 270, (k // cols) * 480))
    p = os.path.join(SCR, "hw_stills.png")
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
    import audio_hw
    v = int(os.environ.get("OUTV", 1))
    out = os.path.join(PROJ, "12_Exports", f"unsolved_homework_SHORT_v{v}.mp4")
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
    mix = audio_hw.build(v)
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
            print(f"{ln['t0']:6.2f} {ln['t1']:6.2f} {ln['cap'][:60]}")
        print("total", round(tot, 2))
