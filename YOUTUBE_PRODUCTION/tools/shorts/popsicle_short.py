"""YouTube Short (1080x1920, 30 fps, ~50 s): "The Boy Who Forgot His Drink" - a TRUE story in the same true-story-with-a-twist
format as homework_short.py (flat 2D cast on lit 3D plates + full-frame 2D inserts, karaoke captions).
Every narrated or shown claim maps to 01_PROJECTS/short_popsicle/facts_v1.json.
  python3 popsicle_short.py tts | timeline | stills [t ...] | render   (OUTV=n for render; never overwrites)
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
LC, C = HW.LC, HW.C

PROJ = os.path.abspath(os.path.join(HERE, "../../01_PROJECTS/short_popsicle"))
SCR = os.environ.get("SCRATCH", "/tmp")
W, H, FPS = 1080, 1920, 30
font, title_card, bg, sprite, name_tag, confetti = HW.font, HW.title_card, HW.bg, HW.sprite, HW.name_tag, HW.confetti
VOICE = ("am_michael", 1.06)

# what the narrator says (TTS spelling), what the caption shows, pause after (s), fact ids
LINES = [
    ("In 1905, an eleven-year-old left his drink outside overnight... and accidentally invented something you've probably eaten.",
     "In 1905, an 11-year-old left his drink outside overnight... and accidentally invented something you've probably eaten.", 0.25, "F1 F6"),
    ("His name was Frank Epperson. He lived in the San Francisco Bay Area.", None, 0.15, "F1"),
    ("He mixed soda powder into water, and stirred it with a stick.", None, 0.15, "F1"),
    ("Then, as the story goes, he forgot it outside. All night.", None, 0.3, "F1"),
    ("By morning, it had frozen... with the stick still stuck in it.", None, 0.2, "F2"),
    ("So he pulled it out by the stick, like a handle.", None, 0.4, "F2"),
    ("He called it the Ep-sicle. Epperson, plus icicle.", "He called it the Epsicle. Epperson + icicle.", 0.5, "F3"),
    ("Years later, in 1923, he started selling them at an amusement park.", None, 0.15, "F4"),
    ("And he got a patent.", None, 0.35, "F5"),
    ("But his kids, the story goes, had their own name for it.", None, 0.3, "F6"),
    ("Pop's sicle.", "Pop's 'sicle.", 0.35, "F6"),
    ("Popsicle.", None, 0.7, "F6"),
    ("In 1925, he sold the rights to the Joe Lowe Company.", None, 0.4, "F7"),
    ("So next time you eat a Popsicle... thank an eleven-year-old who forgot his drink outside.",
     "So next time you eat a Popsicle... thank an 11-year-old who forgot his drink outside.", 2.4, "F1 F6"),
]
LEAD = 0.1
ORANGE, ORANGE_D = (245, 130, 40), (200, 86, 20)


def lpath(i):
    return os.path.join(PROJ, "10_Audio/lines_v1", f"P{i + 1:02d}_v1.wav")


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
        nz = np.nonzero(np.abs(a) > 0.01)[0]
        d = (nz[-1] - nz[0]) / sr if len(nz) else len(a) / sr
        out.append(dict(i=i, cap=cap or say, t0=t, t1=t + d, end=t + d + pause, trim=(nz[0] if len(nz) else 0) / sr))
        t = t + d + pause
    return out, t


def word_t(i, k):
    ln = timeline()[0][i]
    words = ln["cap"].split()
    wts = [len(w) + 3 for w in words]
    return ln["t0"] + (ln["t1"] - ln["t0"]) * 0.97 * sum(wts[:k]) / sum(wts)


def word_idx(i, word):
    words = [w.strip(".,?!:'").lower() for w in timeline()[0][i]["cap"].split()]
    return words.index(word.lower())


def wt(i, w):
    return word_t(i, word_idx(i, w))


def ease(u):
    u = min(1, max(0, u))
    return 1 - (1 - u) ** 3


# ------------------------------------------------------------------ props
def draw_pop(d, cx, top, w, h, bite=False, col=ORANGE):
    """An ice pop: rounded body, gloss stripe, wooden stick below."""
    sw = w * 0.22
    d.rounded_rectangle([cx - sw / 2, top + h * 0.78, cx + sw / 2, top + h * 1.22], radius=sw / 2, fill=(222, 186, 130, 255),
                        outline=(150, 112, 62, 255), width=max(2, int(w * 0.03)))
    d.rounded_rectangle([cx - w / 2, top, cx + w / 2, top + h * 0.86], radius=w * 0.45, fill=col + (255,),
                        outline=(120, 50, 10, 255), width=max(3, int(w * 0.05)))
    d.rounded_rectangle([cx - w * 0.3, top + h * 0.1, cx - w * 0.14, top + h * 0.62], radius=w * 0.08, fill=(255, 230, 190, 170))
    if bite:
        d.ellipse([cx + w * 0.1, top - w * 0.25, cx + w * 0.75, top + w * 0.35], fill=(0, 0, 0, 0))


def cup_scene(t, u, mode):
    """Full-frame close-up of the cup. mode: stir | night | frozen | pull."""
    night = mode == "night"
    top_c, bot_c = ((18, 26, 58), (40, 52, 96)) if night else (((255, 214, 170), (250, 180, 140)) if mode != "stir" else
                                                                ((246, 232, 206), (226, 206, 172)))
    img = Image.new("RGB", (W, H))
    g = np.linspace(0, 1, H)[:, None]
    arr = (np.array(top_c) * (1 - g) + np.array(bot_c) * g)[:, None, :].repeat(W, 1).reshape(H, W, 3)
    img = Image.fromarray(arr.astype(np.uint8))
    d = ImageDraw.Draw(img, "RGBA")
    if night:                                   # moon + stars
        rng = np.random.RandomState(4)
        for _ in range(70):
            x, y = rng.randint(0, W), rng.randint(0, 900)
            r = rng.choice([2, 2, 3, 4])
            a = int(140 + 110 * math.sin(t * 3 + x))
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, a))
        d.ellipse([760, 420, 920, 580], fill=(250, 246, 220, 255))
        d.ellipse([724, 402, 884, 562], fill=top_c + (255,))
    else:                                       # warm light from the window
        d.polygon([(0, 0), (520, 0), (1080, 900), (1080, 1300)], fill=(255, 255, 255, 40))
    # porch rail / table top
    d.rectangle([0, 1280, W, 1340], fill=(120, 84, 52, 255) if not night else (52, 44, 62, 255))
    d.rectangle([0, 1340, W, H], fill=(150, 108, 70, 255) if not night else (40, 36, 52, 255))
    for x in range(-40, W, 180):
        d.line([(x, 1340), (x + 60, H)], fill=(0, 0, 0, 40), width=4)
    cx, y0, y1, wt0, wb = 540, 640, 1300, 300, 230   # glass: top width 2*wt0, bottom width 2*wb
    lift = 0
    if mode == "pull":
        lift = 520 * ease(u * 1.4)
    # liquid / ice
    frost = {"stir": 0, "night": u, "frozen": 1, "pull": 1}[mode]
    ly = y0 + 160
    liq = [(cx - wt0 + 22 + (ly - y0) * (wt0 - wb) / (y1 - y0), ly), (cx + wt0 - 22 - (ly - y0) * (wt0 - wb) / (y1 - y0), ly),
           (cx + wb - 22, y1 - 24), (cx - wb + 22, y1 - 24)]
    if mode != "pull":
        icec = tuple(int(ORANGE[k] * (1 - 0.35 * frost) + 255 * 0.35 * frost) for k in range(3))
        d.polygon(liq, fill=icec + (235,))
        if mode == "stir":                      # swirl lines
            for k in range(5):
                a0 = t * 6 + k * 1.3
                rx = 140 + 26 * k
                d.arc([cx - rx, ly - 20 + 70 * k, cx + rx, ly + 40 + 70 * k], start=math.degrees(a0) % 360,
                      end=(math.degrees(a0) + 140) % 360, fill=(255, 210, 150, 200), width=8)
            for k in range(14):                 # dissolving powder specks
                ph = (t * 0.7 + k * 0.13) % 1
                x = cx + 220 * math.sin(k * 2.1 + t * 2)
                y = ly - 10 + ph * 500
                d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(255, 238, 200, int(220 * (1 - ph))))
    # stick (and the pop when pulling)
    if mode == "stir":
        ang = math.sin(t * 6) * 0.35
        sx0, sy0 = cx + math.sin(ang) * 220, 360
        sx1, sy1 = cx - math.sin(ang) * 120, y1 - 70
        d.line([(sx0, sy0), (sx1, sy1)], fill=(150, 112, 62, 255), width=40)
        d.line([(sx0, sy0), (sx1, sy1)], fill=(222, 186, 130, 255), width=30)
    elif mode == "pull":
        pw, ph = 2 * (wt0 - 30), (y1 - ly)
        draw_pop(d, cx, ly - lift, pw, ph)
        for k in range(6):                      # frost sparkle on the pop
            x = cx - pw / 2 + 50 + (k * 97) % (pw - 100)
            y = ly - lift + 60 + (k * 131) % (ph - 120)
            d.text((x, y), "✦", font=font("Inter-Black.otf", 40), fill=(255, 255, 255, 200), anchor="mm")
    else:
        d.rectangle([cx - 20, 400, cx + 20, ly + 40], fill=(222, 186, 130, 255), outline=(150, 112, 62, 255), width=6)
    # glass
    glass = [(cx - wt0, y0), (cx + wt0, y0), (cx + wb, y1), (cx - wb, y1)]
    d.polygon(glass, fill=(255, 255, 255, 40 + int(90 * frost)), outline=(255, 255, 255, 230))
    d.line([glass[0], glass[3]], fill=(255, 255, 255, 230), width=8)
    d.line([glass[1], glass[2]], fill=(255, 255, 255, 230), width=8)
    d.line([(cx - wt0 + 40, y0 + 40), (cx - wb + 30, y1 - 60)], fill=(255, 255, 255, 120), width=18)
    d.ellipse([cx - wt0, y0 - 30, cx + wt0, y0 + 30], outline=(255, 255, 255, 230), width=8)
    if frost > 0:                               # frost creeping over the glass
        rng = np.random.RandomState(9)
        for k in range(int(260 * frost)):
            fy = y1 - rng.rand() * (y1 - y0) * min(1, frost * 1.3)
            half = wb + (wt0 - wb) * (y1 - fy) / (y1 - y0)
            fx = cx + (rng.rand() * 2 - 1) * (half - 10)
            r = rng.randint(3, 9)
            d.ellipse([fx - r, fy - r, fx + r, fy + r], fill=(235, 245, 255, 170))
        for k in range(int(26 * frost)):        # crystal needles
            fx, fy = cx + rng.randint(-200, 200), rng.randint(y0 + 40, y1 - 40)
            a = rng.rand() * math.pi
            L = rng.randint(20, 60)
            for j in range(3):
                aa = a + j * math.pi / 3
                d.line([(fx - L * math.cos(aa), fy - L * math.sin(aa)), (fx + L * math.cos(aa), fy + L * math.sin(aa))],
                       fill=(255, 255, 255, 200), width=3)
    if mode == "night":                         # clock in the corner, hands racing through the night
        ccx, ccy, r = 190, 640, 110
        d.ellipse([ccx - r, ccy - r, ccx + r, ccy + r], fill=(250, 246, 236, 255), outline=(30, 30, 40, 255), width=10)
        for k in range(12):
            a = k * math.pi / 6
            d.line([(ccx + 0.8 * r * math.sin(a), ccy - 0.8 * r * math.cos(a)), (ccx + 0.92 * r * math.sin(a), ccy - 0.92 * r * math.cos(a))],
                   fill=(30, 30, 40, 255), width=5)
        am = u * 2 * math.pi * 8
        d.line([(ccx, ccy), (ccx + 0.75 * r * math.sin(am), ccy - 0.75 * r * math.cos(am))], fill=(30, 30, 40, 255), width=7)
        ah = u * 2 * math.pi * 8 / 12
        d.line([(ccx, ccy), (ccx + 0.5 * r * math.sin(ah), ccy - 0.5 * r * math.cos(ah))], fill=(30, 30, 40, 255), width=11)
    return img


def stamp(img, txt, t, ts, y, col=(229, 57, 53), rot=-8, w=720):
    if t < ts:
        return
    u = min(1, (t - ts) / 0.12)
    st = Image.new("RGBA", (w, 200), (0, 0, 0, 0))
    sd = ImageDraw.Draw(st)
    sd.rounded_rectangle([8, 8, w - 8, 192], radius=22, outline=col + (255,), width=14)
    sd.text((w / 2, 100), txt, font=font("Inter-Black.otf", 112), fill=col + (255,), anchor="mm")
    s = 1.6 - 0.6 * u
    st = st.resize((int(w * s), int(200 * s))).rotate(rot, expand=True, resample=Image.BICUBIC)
    img.paste(st, (int(W / 2 - st.width / 2), int(y - st.height / 2)), st)


def insert_word(t, u):
    """EPPERSON + ICICLE = EPSICLE: the letters that drop out fade, the rest slide together."""
    img = Image.new("RGB", (W, H), (36, 92, 150))
    d = ImageDraw.Draw(img, "RGBA")
    for k in range(9):
        d.ellipse([-200 + 160 * k, 1500 + 40 * math.sin(k), 200 + 160 * k, 1900], fill=(255, 255, 255, 18))
    f = font("Inter-Black.otf", 120)
    i = 6
    t_e, t_ep, t_ic = wt(i, "epsicle"), wt(i, "epperson"), wt(i, "icicle")
    k0 = ease((t - t_e + 0.1) / 0.3)
    a1 = int(255 * min(1, max(0, (t - t_ep + 0.1) / 0.2)))
    a2 = int(255 * min(1, max(0, (t - t_ic + 0.1) / 0.2)))
    if k0 > 0:                                  # the name pops first...
        d.text((540, 470), "EPSICLE", font=font("Inter-Black.otf", int(170 * (0.75 + 0.25 * k0))), fill=(255, 214, 64, 255),
               anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0, 255))
    # ...then where it comes from: EP(PERSON) + (I)CICLE
    for word, y, a, keep in (("EPPERSON", 800, a1, 2), ("ICICLE", 1100, a2, -5)):
        if a <= 0:
            continue
        tw = d.textlength(word, font=f)
        x = 540 - tw / 2
        for j, ch in enumerate(word):
            on = j < keep if keep > 0 else j >= len(word) + keep
            col = (255, 214, 64, a) if on else (255, 255, 255, int(a * 0.55))
            d.text((x, y), ch, font=f, fill=col, anchor="lm", stroke_width=8, stroke_fill=(0, 0, 0, a))
            x += d.textlength(ch, font=f)
    if min(a1, a2) > 0:
        d.text((540, 950), "+", font=f, fill=(255, 255, 255, min(a1, a2)), anchor="mm")
    return img


def insert_patent(t, u):
    img = Image.new("RGB", (W, H), (70, 46, 32))
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(0, H, 6):
        v = int(10 * math.sin(y * 0.02) + 6 * math.sin(y * 0.09))
        d.line([(0, y), (W, y)], fill=(82 + v, 54 + v // 2, 36 + v // 3, 255), width=6)
    e = ease(u * 1.6)
    oy = int(500 * (1 - e))
    d.rectangle([150, 330 + oy, 950, 1450 + oy], fill=(0, 0, 0, 80))
    d.rectangle([130, 300 + oy, 930, 1420 + oy], fill=(246, 238, 214, 255), outline=(170, 150, 110, 255), width=4)
    d.text((530, 420 + oy), "PATENT", font=font("Inter-Black.otf", 110), fill=(40, 40, 50, 255), anchor="mm")
    d.line([(230, 500 + oy), (830, 500 + oy)], fill=(40, 40, 50, 255), width=5)
    for j in range(9):
        d.line([(210, 580 + oy + j * 52), (850 - (j % 3) * 70, 580 + oy + j * 52)], fill=(90, 90, 100, 200), width=6)
    # a small technical drawing of the pop
    d.rectangle([330, 1080 + oy, 730, 1360 + oy], outline=(90, 90, 110, 255), width=3)
    d.rounded_rectangle([475, 1105 + oy, 585, 1290 + oy], radius=50, outline=(40, 52, 110, 255), width=5)
    d.line([(530, 1290 + oy), (530, 1345 + oy)], fill=(40, 52, 110, 255), width=12)
    d.ellipse([740, 1220 + oy, 880, 1360 + oy], fill=(200, 40, 40, 255))
    stamp(img, "PATENTED", t, timeline()[0][8]["t0"] + 0.55, 980, col=(46, 160, 67), rot=9, w=760)
    return img


def insert_name(t, i):
    """Pop's 'sicle  ->  POPSICLE."""
    img = Image.new("RGB", (W, H), (250, 236, 210))
    d = ImageDraw.Draw(img, "RGBA")
    for k in range(14):                         # sunburst
        a = k * math.pi / 7 + t * 0.15
        d.polygon([(540, 820), (540 + 1600 * math.cos(a), 820 + 1600 * math.sin(a)),
                   (540 + 1600 * math.cos(a + 0.2), 820 + 1600 * math.sin(a + 0.2))], fill=(255, 200, 120, 90))
    L, _ = timeline()
    if i == 10:
        k = ease((t - L[10]["t0"] + 0.1) / 0.3)
        d.text((540, 760), "POP'S", font=font("Inter-Black.otf", int(170 * (0.7 + 0.3 * k))), fill=(200, 60, 40, 255), anchor="mm",
               stroke_width=10, stroke_fill=(255, 255, 255, 255))
        d.text((540, 960), "'SICLE", font=font("Inter-Black.otf", int(170 * (0.7 + 0.3 * k))), fill=(200, 60, 40, 255), anchor="mm",
               stroke_width=10, stroke_fill=(255, 255, 255, 255))
    else:
        k = ease((t - L[11]["t0"] + 0.05) / 0.35)
        s = 1.35 - 0.35 * k
        d.text((540, 860), "POPSICLE", font=font("Inter-Black.otf", int(190 * s)), fill=(229, 57, 53, 255), anchor="mm",
               stroke_width=14, stroke_fill=(255, 255, 255, 255))
        for j, col in enumerate((ORANGE, (229, 57, 53), (120, 70, 200))):
            draw_pop(d, 300 + 240 * j, 1080 - 40 * (j == 1), 140, 300, col=col)
        confetti(img, t, L[11]["t0"])
    return img


# ------------------------------------------------------------------ shots
# actor: (rig, pose, x centre, head-top y, height px, expr or [(t, expr), ...], flip)
def shots():
    L, total = timeline()
    at = lambda i, k="t0": L[i][k]  # noqa: E731
    s = [
        dict(i=0, name="hook", bg=("flat_door_night", 0.5, 1.0), pop_hand=False,
             actors=[("frank", "treat", 540, 760, 1100, "worried", False)], titles=[("HE FORGOT HIS DRINK", 250, 88), ("OUTSIDE...", 365, 110)]),
        dict(i=0, name="hook_cup", insert=("night", 0, 1), t0=wt(0, "and"), title_t0=0.0,
             titles=[("HE FORGOT HIS DRINK", 250, 88), ("OUTSIDE...", 365, 110)]),
        dict(i=1, name="intro", bg=("kids_room_bed_day", 0.5, 1.05),
             actors=[("frank", "wave", 540, 640, 1300, "happy", False)], tag=("FRANK EPPERSON", "age 11 · San Francisco Bay Area · 1905")),
        dict(i=2, name="stir", insert=("stir",)),
        dict(i=3, name="forgot", bg=("flat_door_night", 0.5, 1.02), cup=(300, 1390),
             actors=[("frank", "idle", ("walk", 560, 1350), 720, 1120, "happy", True)]),
        dict(i=3, name="night", insert=("night",), t0=wt(3, "all"), titles=[("ALL NIGHT", 1180, 120)]),
        dict(i=4, name="frozen", insert=("frozen",), stamp=("FROZEN", wt(4, "frozen"))),
        dict(i=5, name="pull", insert=("pull",)),
        dict(i=5, name="grin", bg=("flat_door_dawn", 0.3, 1.05), t0=wt(5, "like"), pop_hand=True,
             actors=[("frank", "treat", 540, 620, 1350, "happy", False)]),
        dict(i=6, name="epsicle", insert=("word",)),
        dict(i=7, name="park", bg=("shop_counter_day", 0.5, 1.0), pop_row=True,
             actors=[("frank_adult", "wave", 540, 600, 1460, "happy", False)], titles=[("1923", 500, 170)],
             tag=("NEPTUNE BEACH", "amusement park · Alameda, California")),
        dict(i=8, name="patent", insert=("patent",)),
        dict(i=9, name="kids", bg=("flat_couch_day", 0.5, 1.0),
             actors=[("frank_adult", "idle", 290, 580, 1450, "happy", False), ("pop_boy", "point", 640, 1000, 840, "happy", True),
                     ("pop_girl", "wave", 885, 1050, 780, "happy", True)]),
        dict(i=10, name="popsname", insert=("name", 10)),
        dict(i=11, name="reveal", insert=("name", 11)),
        dict(i=12, name="sold", bg=("shop_counter_day", 0.5, 1.0),
             actors=[("frank_adult", "hold", 330, 600, 1450, "happy", False), ("buyer", "point", 780, 580, 1480, "happy", True)],
             titles=[("1925", 500, 170)], tag=("JOE LOWE COMPANY", "bought the rights")),
        dict(i=13, name="end", bg=("park_bench_dusk", 0.5, 1.0), pop_hand=True, endcard=True,
             actors=[("frank", "treat", 540, 700, 1300, "happy", False)]),
    ]
    for k, sh in enumerate(s):
        sh.setdefault("t0", 0 if k == 0 else at(sh["i"]))
    for k, sh in enumerate(s):
        sh["t1"] = total if k == len(s) - 1 else s[k + 1]["t0"]
    return s


def shot_at(name):
    return next(s for s in shots() if s["name"] == name)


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


def frame(n):
    t = n / FPS
    L, total = timeline()
    S = shots()
    sh = next((s for s in S if s["t0"] <= t < s["t1"]), S[-1])
    u = (t - sh["t0"]) / max(0.1, sh["t1"] - sh["t0"])
    ins = sh.get("insert")
    if ins:
        kind = ins[0]
        if kind in ("stir", "night", "frozen", "pull"):
            uu = u if len(ins) == 1 else ins[1] + (ins[2] - ins[1]) * u
            scene = cup_scene(t, uu if kind != "night" or len(ins) > 1 else u, kind)
        elif kind == "word":
            scene = insert_word(t, u)
        elif kind == "patent":
            scene = insert_patent(t, u)
        else:
            scene = insert_name(t, ins[1])
    else:
        name, fx, z = sh["bg"]
        tint = next((k for k in ("night", "dawn", "dusk") if k in name), None)
        scene = bg(name, fx, z).copy()
        d = ImageDraw.Draw(scene, "RGBA")
        if sh.get("cup"):                        # the forgotten cup on the porch
            cx, cy = sh["cup"]
            d.polygon([(cx - 60, cy - 150), (cx + 60, cy - 150), (cx + 45, cy), (cx - 45, cy)], fill=(255, 255, 255, 70),
                      outline=(255, 255, 255, 220))
            d.polygon([(cx - 55, cy - 110), (cx + 55, cy - 110), (cx + 44, cy - 6), (cx - 44, cy - 6)], fill=ORANGE + (220,))
            d.rectangle([cx - 6, cy - 230, cx + 6, cy - 100], fill=(222, 186, 130, 255))
        if sh.get("pop_row"):                    # a tray of pops on the counter
            for k in range(5):
                draw_pop(d, 170 + 185 * k, 1250, 70, 150, col=(ORANGE, (229, 57, 53), (120, 70, 200), ORANGE, (229, 57, 53))[k])
        for (rig, pose, x, top, h, expr, flip) in sh["actors"]:
            if isinstance(x, tuple):
                x = x[1] + (x[2] - x[1]) * min(1, u / 0.7)
            bob = math.sin(t * 2 * math.pi / 3.1 + hash(rig) % 5) * 4
            blink = ((t + hash(rig) % 7 * 0.37) % 3.7) < 0.11
            sp = sprite(rig, pose, expr_at(expr, t), blink, h, flip, tint)
            scene.paste(sp, (int(x - sp.width / 2), int(top + bob)), sp)
            if sh.get("pop_hand") and rig == "frank" and pose == "treat":
                d = ImageDraw.Draw(scene, "RGBA")
                draw_pop(d, x, top + bob + h * 0.33, h * 0.075, h * 0.15)
    zk = 0.045 if not ins else 0.03
    z = 1 + zk * u
    if z > 1.001:
        cw, chh = W / z, H / z
        scene = scene.crop((int(W / 2 - cw / 2), int(H * 0.42 - chh * 0.42), int(W / 2 + cw / 2), int(H * 0.42 + chh * 0.58))).resize(
            (W, H), Image.BILINEAR)
    for (txt, y, size) in sh.get("titles", []):
        title_card(scene, txt, t, sh.get("title_t0", sh["t0"]) + (0.15 if y > 300 else 0), y=y, size=size)
    if sh.get("tag"):
        name_tag(scene, *sh["tag"], t, sh["t0"])
    if sh.get("stamp"):
        stamp(scene, sh["stamp"][0], t, sh["stamp"][1], 380)
    if sh.get("endcard") and t > L[13]["t1"] + 0.3:
        te = L[13]["t1"] + 0.3
        dark = Image.new("RGBA", (W, H), (0, 0, 0, int(130 * min(1, (t - te) / 0.4))))
        scene = Image.alpha_composite(scene.convert("RGBA"), dark).convert("RGB")
        title_card(scene, "WHAT'S YOUR", t, te, y=760, size=130)
        title_card(scene, "FAVORITE FLAVOR?", t, te + 0.15, y=900, size=96)
    else:
        captions(scene, t)
    return scene


def cmd_stills(args):
    S = shots()
    ts = [float(a) for a in args] or [s["t0"] + (s["t1"] - s["t0"]) * 0.7 for s in S] + [timeline()[1] - 0.3]
    tiles = [frame(int(tm * FPS)).resize((270, 480)) for tm in ts]
    cols = 9
    sheet = Image.new("RGB", (270 * cols, 480 * ((len(tiles) + cols - 1) // cols)))
    for k, tl in enumerate(tiles):
        sheet.paste(tl, ((k % cols) * 270, (k // cols) * 480))
    p = os.path.join(SCR, "pop_stills.png")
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
    import audio_pop
    v = int(os.environ.get("OUTV", 1))
    out = os.path.join(PROJ, "12_Exports", f"forgot_his_drink_SHORT_v{v}.mp4")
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
    mix = audio_pop.build(int(os.environ.get("MIXV", v)))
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
        print("total", round(tot, 2))
