"""YouTube Short "He Said No to a Million Dollars" (Grigori Perelman and the Poincaré conjecture), story_short.py format.
Every narrated or shown claim maps to 01_PROJECTS/short_perelman/facts_v1.json.
  python3 perelman_short.py tts | timeline | stills [t ...] | render
"""
import math
import os
import sys

import numpy as np
from PIL import ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import story_short as E  # noqa: E402

PROJ = os.path.abspath(os.path.join(HERE, "../../01_PROJECTS/short_perelman"))
PREFIX, EXPORT = "G", "said_no_to_a_million"
W, H = E.W, E.H
font, ease, wt = E.font, E.ease, E.wt

LINES = [
    ("This man solved one of the hardest problems in math... and then said no to a million dollars.", None, 0.3, "F2 F6"),
    ("In 1904, a French mathematician, Henri Poincaray, asked a question about shapes.",
     "In 1904, a French mathematician, Henri Poincaré, asked a question about shapes.", 0.2, "F1"),
    ("It became the Poincaray conjecture. And for nearly a hundred years... nobody could prove it.",
     "It became the Poincaré conjecture. And for nearly 100 years... nobody could prove it.", 0.3, "F1"),
    ("In 2000, it was named one of seven Millennium Prize Problems. Solve one, win a million dollars.",
     "In 2000, it was named one of 7 Millennium Prize Problems. Solve one, win $1,000,000.", 0.3, "F2"),
    ("Then, in 2002, a quiet Russian mathematician, Grigori Perelman, posted his solution online. For free.", None, 0.4, "F3"),
    ("Experts spent years checking it. And it held up.", None, 0.4, "F4"),
    ("In 2006, he was awarded the Fields Medal, often called the Nobel Prize of math.", None, 0.2, "F5"),
    ("He turned it down. The first person ever to do that.", None, 0.4, "F5"),
    ("Then, in 2010, he was awarded the first Millennium Prize ever. One million dollars.",
     "Then, in 2010, he was awarded the first Millennium Prize ever. $1,000,000.", 0.4, "F6"),
    ("And he said no. Again.", None, 0.5, "F6"),
    ("Why? He told a news agency it was unfair... because another mathematician, Richard Hamilton, deserved credit too.",
     None, 0.3, "F7"),
    ("He had already quit his research job, and he stays out of the public eye.", None, 0.3, "F8"),
    ("So the man who solved a hundred-year-old problem... walked away from the money.",
     "So the man who solved a 100-year-old problem... walked away from the money.", 2.4, "F1 F6"),
]
SKIP = (11,)   # "He had already quit his research job..." cut for length (fact F8 kept on file, not shown)
ENDCARD = (("WOULD YOU HAVE", 110), ("TAKEN THE MONEY?", 96))
GOLD = (232, 182, 60)


# ------------------------------------------------------------------ props
def cash(d, cx, by, n, s=1.0):
    """n stacks of banknotes, left to right, each 6 bundles high."""
    for k in range(n):
        x = cx + (k - (n - 1) / 2) * 150 * s
        for j in range(6):
            y = by - j * 34 * s
            d.rectangle([x - 65 * s, y - 32 * s, x + 65 * s, y], fill=(110, 170, 100, 255), outline=(50, 100, 50, 255), width=3)
            d.rectangle([x - 14 * s, y - 32 * s, x + 14 * s, y], fill=(236, 226, 190, 255))
    d.text((cx, by + 40 * s), "$", font=font("Inter-Black.otf", int(60 * s)), fill=(50, 100, 50, 255), anchor="mm")


def money_after(ts_no):
    def f(img, t, u):
        d = ImageDraw.Draw(img, "RGBA")
        cash(d, 820, 1400, 2, 0.8)
        if t > ts_no:
            E.qpop(img, "NO.", t, ts_no, 1200, 200, (229, 57, 53))
    return f


def monitor(d, t, u):
    d.rectangle([700, 960, 1000, 1170], fill=(40, 44, 52, 255), outline=(20, 20, 24, 255), width=8)
    d.rectangle([720, 980, 980, 1150], fill=(236, 240, 246, 255))
    for j in range(6):
        d.line([(740, 1005 + j * 24), (960 - (j % 2) * 60, 1005 + j * 24)], fill=(90, 96, 110, 255), width=6)
    d.rectangle([830, 1170, 870, 1185], fill=(40, 44, 52, 255))


# ------------------------------------------------------------------ inserts
def ins_shapes(t, u, sh):
    """A loop on a ball can shrink to a point; on a donut it can get stuck."""
    img = E.grad((26, 34, 60), (12, 16, 30))
    d = ImageDraw.Draw(img, "RGBA")
    k = (math.sin(t * 2.2) + 1) / 2
    cx, cy, r = 540, 640, 260                     # ball
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(90, 140, 220, 255))
    d.ellipse([cx - r * 0.6, cy - r * 0.75, cx - r * 0.05, cy - r * 0.3], fill=(160, 200, 250, 160))
    lr = r * (0.9 - 0.85 * k)
    d.ellipse([cx - lr, cy - lr * 0.35 + 60, cx + lr, cy + lr * 0.35 + 60], outline=(255, 214, 64, 255), width=10)
    tx, ty = 540, 1180                            # donut
    d.ellipse([tx - 330, ty - 170, tx + 330, ty + 170], fill=(220, 120, 80, 255))
    d.ellipse([tx - 120, ty - 50, tx + 120, ty + 50], fill=(12, 16, 30, 255))
    d.ellipse([tx - 250, ty - 120, tx - 60, ty + 120], outline=(255, 214, 64, 255), width=10)
    return img


def ins_years(t, u, sh):
    img = E.calendar(t, u, 1904, 2000)
    E.stamp(img, "UNSOLVED", t, wt(2, "nobody"), 430, rot=-8, w=680)
    return img


def ins_prizes(t, u, sh):
    img = E.grad((30, 26, 44), (14, 12, 22))
    d = ImageDraw.Draw(img, "RGBA")
    for k in range(7):
        r, c = divmod(k, 3) if k < 6 else (2, 1)
        x, y = 210 + c * 330, 470 + r * 300
        ts = sh["t0"] + 0.2 + k * 0.18
        if t < ts:
            continue
        hi = k == 0 and t > wt(3, "one", 0)
        d.rounded_rectangle([x - 130, y - 110, x + 130, y + 110], radius=24, fill=(60, 54, 80, 255) if not hi else (90, 70, 30, 255),
                            outline=GOLD + (255,) if hi else (120, 110, 150, 255), width=10 if hi else 5)
        d.text((x, y - 30), "?", font=font("Inter-Black.otf", 110), fill=(255, 255, 255, 255), anchor="mm")
        d.text((x, y + 70), "$1M", font=font("Inter-Black.otf", 52), fill=GOLD + (255,), anchor="mm")
    return img


def ins_check(t, u, sh):
    img = E.grad((236, 230, 216), (206, 196, 178))
    d = ImageDraw.Draw(img, "RGBA")
    for k in range(3):
        x0, y0 = 170 + k * 40, 380 + k * 40
        d.rectangle([x0, y0, x0 + 700, y0 + 900], fill=(252, 250, 244, 255), outline=(150, 140, 120, 255), width=4)
    x0, y0 = 250, 460
    for j in range(13):
        y = y0 + 60 + j * 60
        d.line([(x0 + 40, y), (x0 + 560 - (j % 4) * 70, y)], fill=(90, 90, 100, 255), width=7)
        if t > sh["t0"] + 0.3 + j * 0.18:
            d.line([(x0 + 590, y), (x0 + 610, y + 18), (x0 + 650, y - 22)], fill=(46, 160, 67, 255), width=9)
    E.stamp(img, "IT HELD UP", t, wt(5, "held"), 1270, col=(46, 160, 67), rot=7, w=700, size=100)
    return img


def medal(d, cx, cy, s, t, name):
    d.polygon([(cx - 90 * s, cy - 420 * s), (cx - 10 * s, cy - 420 * s), (cx + 40 * s, cy - 120 * s), (cx - 40 * s, cy - 120 * s)],
              fill=(40, 90, 170, 255))
    d.polygon([(cx + 90 * s, cy - 420 * s), (cx + 10 * s, cy - 420 * s), (cx - 40 * s, cy - 120 * s), (cx + 40 * s, cy - 120 * s)],
              fill=(200, 50, 50, 255))
    r = 200 * s
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD + (255,), outline=(150, 110, 30, 255), width=int(12 * s))
    d.ellipse([cx - r * 0.75, cy - r * 0.75, cx + r * 0.75, cy + r * 0.75], outline=(250, 220, 120, 255), width=int(6 * s))
    d.text((cx, cy), name, font=font("Inter-Black.otf", int(64 * s)), fill=(120, 80, 20, 255), anchor="mm")
    a = t * 2
    E.sparkle(d, cx + r * 0.9 * math.cos(a), cy + r * 0.9 * math.sin(a), 34, (255, 255, 255, 230))


def ins_medal(t, u, sh):
    img = E.grad((40, 36, 60), (16, 14, 26))
    d = ImageDraw.Draw(img, "RGBA")
    medal(d, 540, 900, 1.3, t, "FIELDS")
    if sh.get("no"):
        E.stamp(img, "DECLINED", t, wt(7, "down"), 900, rot=-10, w=760)
    return img


def ins_money(t, u, sh):
    img = E.grad((30, 50, 36), (12, 22, 16))
    d = ImageDraw.Draw(img, "RGBA")
    n = min(5, 1 + int(u * 8))
    cash(d, 540, 1250, n, 1.2)
    d.text((540, 760), "$1,000,000", font=font("Inter-Black.otf", 150), fill=(140, 230, 140, 255), anchor="mm", stroke_width=12,
           stroke_fill=(0, 0, 0, 255))
    if sh.get("no"):
        E.stamp(img, "NO.", t, wt(9, "no") , 980, rot=-8, w=520, size=150)
        if t > wt(9, "again"):
            E.qpop(img, "AGAIN", t, wt(9, "again"), 1260, 170, (229, 57, 53))
    return img


def ins_scale(t, u, sh):
    img = E.grad((214, 206, 192), (176, 166, 150))
    d = ImageDraw.Draw(img, "RGBA")
    k = ease((t - wt(10, "hamilton")) / 0.6) if t > wt(10, "hamilton") else 0
    tilt = 0.25 * (1 - k)
    cx, cy = 540, 700
    d.polygon([(cx - 60, 1300), (cx + 60, 1300), (cx + 16, cy), (cx - 16, cy)], fill=(120, 100, 70, 255))
    x1, y1 = cx - 380 * math.cos(tilt), cy - 380 * math.sin(tilt) * -1
    x2, y2 = cx + 380 * math.cos(tilt), cy - 380 * math.sin(tilt)
    d.line([(x1, y1), (x2, y2)], fill=(120, 100, 70, 255), width=18)
    for (x, y, name, show) in ((x1, y1, "PERELMAN", True), (x2, y2, "HAMILTON", t > wt(10, "hamilton") - 0.2)):
        d.line([(x, y), (x - 110, y + 260), (x + 110, y + 260), (x, y)], fill=(90, 80, 60, 255), width=5)
        d.arc([x - 140, y + 200, x + 140, y + 330], 0, 180, fill=(90, 80, 60, 255), width=12)
        if show:
            d.text((x, y + 230), name, font=font("Inter-Black.otf", 54), fill=(30, 30, 40, 255), anchor="mm")
    return img


INSERTS = {"shapes": ins_shapes, "years": ins_years, "prizes": ins_prizes, "check": ins_check, "medal": ins_medal,
           "money": ins_money, "scale": ins_scale}


# ------------------------------------------------------------------ shots
def shots(E):
    L, _ = E.timeline()
    hook_t = [("HE SAID NO TO", 250, 110), ("$1,000,000", 380, 140)]
    return [
        dict(i=0, name="hook", bg=("lab_study", 0, 0), title_t0=-0.3, titles=hook_t, after=money_after(wt(0, "no")),
             actors=[("perelman", "idle", 460, 640, 1400, "neutral", False)], punch=[wt(0, "no")]),
        dict(i=1, name="poincare", bg=("lab_office", 0, 0), tag=("HENRI POINCARÉ", "French mathematician"),
             titles=[("1904", 500, 170)], actors=[("poincare", "point", 540, 640, 1400, "neutral", False)]),
        dict(i=1, name="shapes", insert="shapes", t0=wt(1, "asked"), q=[("?", wt(1, "shapes"), 960, 260)]),
        dict(i=2, name="years", insert="years", titles=[("POINCARÉ CONJECTURE", 250, 80)]),
        dict(i=3, name="prizes", insert="prizes", titles=[("MILLENNIUM PRIZE", 210, 92)],
             q=[("$1,000,000", wt(3, "win"), 1340, 130)]),
        dict(i=4, name="perelman", bg=("lab_study", 0, 0), props=monitor, tag=("GRIGORI PERELMAN", "mathematician · Russia"),
             actors=[("perelman", "idle", 420, 640, 1400, "neutral", False)], q=[("FREE", wt(4, "free"), 520, 200)],
             punch=[wt(4, "free")]),
        dict(i=5, name="check", insert="check", titles=[("YEARS OF CHECKING", 250, 86)]),
        dict(i=6, name="medal", insert="medal", titles=[("2006", 250, 150)], q=[("FIELDS MEDAL", wt(6, "fields"), 1240, 100)]),
        dict(i=7, name="declined", insert="medal", no=True, q=[("FIRST EVER", wt(7, "first"), 1240, 120)]),
        dict(i=8, name="million", insert="money", titles=[("2010", 300, 150)]),
        dict(i=9, name="no", insert="money", no=True, punch=[wt(9, "no")]),
        dict(i=10, name="why", bg=("lab_study", 0, 0), q=[("WHY?", L[10]["t0"], 420, 260)],
             actors=[("perelman", "idle", 540, 700, 1360, "neutral", False)]),
        dict(i=10, name="scale", insert="scale", t0=wt(10, "unfair"), titles=[("\"UNFAIR\"", 300, 140)]),
        dict(i=12, name="end", bg=("lab_study", 0, 0), after=money_after(1e9), zoom=0.03,
             actors=[("perelman", "idle", ("walk", 520, 200), 700, 1360, "neutral", False)]),
    ]


def beds(L, total):
    return [("Z4", 0.0, L[1]["t0"] + 0.1, 0.24, 0.05, 0.4), ("Z5", L[1]["t0"] - 0.1, L[6]["t0"] + 0.1, 0.24, 0.3, 0.4),
            ("Z7", L[6]["t0"] - 0.1, L[10]["t0"] + 0.1, 0.22, 0.3, 0.4), ("Z4", L[10]["t0"] - 0.1, L[12]["t0"] + 0.1, 0.24, 0.3, 0.4),
            ("Z6", L[12]["t0"] - 0.2, total + 0.8, 0.24, 0.6, 1.8)]


def sfx(ad, S, L, E, A, ALC):
    ad(A.SFX["low sting"](), 0.0, 0.5)
    ad(A.SFX["stamp"](), wt(0, "no"), 0.8)
    ad(A.SFX["title hit"](), S["poincare"]["t0"] + 0.1, 0.5)
    ad(A.SFX["soft shimmer"](), wt(1, "shapes"), 0.6)
    sy = S["years"]
    for k in range(12):
        ad(A.SFX["crinkle"](), sy["t0"] + (sy["t1"] - sy["t0"]) * k / 13, 0.22)
    ad(A.SFX["stamp"](), wt(2, "nobody"), 0.9)
    for k in range(7):
        ad(ALC.blip(1100 + 80 * k, 1100 + 80 * k), S["prizes"]["t0"] + 0.2 + k * 0.18, 0.4)
    ad(A.SFX["title hit"](), wt(3, "win"), 0.6)
    ad(A.SFX["title hit"](), wt(4, "free"), 0.6)
    for k in range(13):
        ad(ALC.blip(1760, 2100), S["check"]["t0"] + 0.3 + k * 0.18, 0.3)
    ad(A.SFX["stamp"](), wt(5, "held"), 0.9)
    ad(A.SFX["heroic sting"](), S["medal"]["t0"], 0.6)
    ad(A.SFX["stamp"](), wt(7, "down"), 0.9)
    ad(A.SFX["title hit"](), wt(7, "first"), 0.5)
    ad(A.SFX["soft shimmer"](), S["million"]["t0"] + 0.2, 0.6)
    ad(A.SFX["stamp"](), wt(9, "no"), 1.0)
    ad(A.SFX["title hit"](), wt(9, "again"), 0.7)
    ad(A.SFX["low sting"](), L[10]["t0"], 0.5)
    ad(A.SFX["thud"](), wt(10, "hamilton"), 0.5)
    ad(A.footsteps(2.0, rate=2.5), S["end"]["t0"] + 0.3, 0.3)
    ad(A.SFX["soft shimmer"](), L[12]["t1"] + 0.3, 1.0)


if __name__ == "__main__":
    E.main(sys.modules[__name__])
