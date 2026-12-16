"""YouTube Short "She Was Right" (Marilyn vos Savant and the Monty Hall problem), story_short.py format.
Every narrated or shown claim maps to 01_PROJECTS/short_montyhall/facts_v1.json.
  python3 montyhall_short.py tts | timeline | stills [t ...] | render
"""
import math
import os
import sys

import numpy as np
from PIL import ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import story_short as E  # noqa: E402

PROJ = os.path.abspath(os.path.join(HERE, "../../01_PROJECTS/short_montyhall"))
PREFIX, EXPORT = "V", "she_was_right"
W, H = E.W, E.H
font, ease, wt = E.font, E.ease, E.wt

LINES = [
    ("In 1990, a woman answered a simple puzzle in a magazine... and about ten thousand people wrote in to tell her she was wrong.",
     "In 1990, a woman answered a simple puzzle in a magazine... and about 10,000 people wrote in to tell her she was wrong.", 0.25, "F1 F4"),
    ("Her name was Marilyn vos Savant. She wrote the Ask Marilyn column in Parade magazine.", None, 0.2, "F1"),
    ("Here's the puzzle. You're on a game show, with three doors.", None, 0.2, "F2"),
    ("Behind one door is a car. Behind the other two... goats.", None, 0.3, "F2"),
    ("You pick a door. Say, door number one.", None, 0.2, "F2"),
    ("Then the host, who knows where the car is, opens another door... and shows you a goat.", None, 0.25, "F2"),
    ("Now he asks: do you want to switch?", None, 0.4, "F2"),
    ("Most people say it doesn't matter. It's fifty-fifty.", "Most people say it doesn't matter. It's 50-50.", 0.3, "F3"),
    ("Marilyn said: switch. You'll win two times out of three.", None, 0.35, "F3"),
    ("That's when the letters poured in. Around a thousand were signed by people with PhDs.",
     "That's when the letters poured in. Around 1,000 were signed by people with PhDs.", 0.3, "F4"),
    ("Even Paul Erdish, one of the most prolific mathematicians in history, wasn't convinced... until he saw a computer simulation.",
     "Even Paul Erdős, one of the most prolific mathematicians in history, wasn't convinced... until he saw a computer simulation.",
     0.3, "F5"),
    ("Because Marilyn was right.", None, 0.4, "F3 F5"),
    ("Your first pick has a one in three chance. The other two doors, together, have two in three. And the host just showed you "
     "which of those two to take.", None, 0.3, "F3"),
    ("So... would you switch?", None, 2.4, "F2"),
]
ENDCARD = (("WOULD YOU", 140), ("SWITCH?", 150))
XS, DW, DY0, DY1 = (190, 540, 890), 300, 560, 1260
DOORC = ((214, 62, 62), (56, 116, 214), (236, 170, 40))
CAR_AT = 1


# ------------------------------------------------------------------ props
def goat(d, cx, by, s=1.0):
    c, o = (236, 234, 226, 255), (90, 86, 80, 255)
    for k in (-60, -25, 25, 60):
        d.line([(cx + k * s, by - 70 * s), (cx + k * s, by)], fill=o, width=int(12 * s))
    d.ellipse([cx - 90 * s, by - 170 * s, cx + 80 * s, by - 60 * s], fill=c, outline=o, width=int(5 * s))
    hx, hy = cx + 80 * s, by - 190 * s
    d.ellipse([hx - 40 * s, hy - 40 * s, hx + 50 * s, hy + 35 * s], fill=c, outline=o, width=int(5 * s))
    d.line([(hx - 10 * s, hy - 30 * s), (hx - 40 * s, hy - 80 * s)], fill=o, width=int(9 * s))
    d.line([(hx + 15 * s, hy - 32 * s), (hx + 5 * s, hy - 84 * s)], fill=o, width=int(9 * s))
    d.polygon([(hx + 30 * s, hy + 25 * s), (hx + 44 * s, hy + 25 * s), (hx + 37 * s, hy + 60 * s)], fill=(180, 176, 168, 255))
    d.ellipse([hx + 14 * s, hy - 12 * s, hx + 26 * s, hy], fill=(30, 30, 30, 255))


def car(d, cx, by, s=1.0):
    body = (220, 40, 46, 255)
    d.rounded_rectangle([cx - 125 * s, by - 95 * s, cx + 125 * s, by - 35 * s], radius=22 * s, fill=body, outline=(110, 16, 20, 255),
                        width=int(5 * s))
    d.polygon([(cx - 70 * s, by - 95 * s), (cx - 40 * s, by - 150 * s), (cx + 50 * s, by - 150 * s), (cx + 85 * s, by - 95 * s)],
              fill=body, outline=(110, 16, 20, 255))
    d.polygon([(cx - 50 * s, by - 98 * s), (cx - 30 * s, by - 138 * s), (cx + 40 * s, by - 138 * s), (cx + 66 * s, by - 98 * s)],
              fill=(190, 226, 250, 255))
    for wx in (-75, 75):
        d.ellipse([cx + (wx - 30) * s, by - 65 * s, cx + (wx + 30) * s, by - 5 * s], fill=(30, 30, 34, 255))
        d.ellipse([cx + (wx - 12) * s, by - 47 * s, cx + (wx + 12) * s, by - 23 * s], fill=(200, 200, 204, 255))


def stage(t):
    img = E.grad((54, 24, 84), (18, 8, 34))
    d = ImageDraw.Draw(img, "RGBA")
    for k, x in enumerate((140, 540, 940)):
        sw = 60 * math.sin(t * 0.8 + k)
        d.polygon([(x - 40, 0), (x + 40, 0), (x + 260 + sw, 1320), (x - 260 + sw, 1320)], fill=(255, 240, 200, 26))
    d.rectangle([0, 1300, W, H], fill=(70, 34, 96, 255))
    d.rectangle([0, 1300, W, 1316], fill=(230, 190, 90, 255))
    for k in range(18):                            # marquee bulbs
        x = 30 + k * 60
        on = (int(t * 6) + k) % 3 != 0
        d.ellipse([x - 10, 470, x + 10, 490], fill=(255, 220, 120, 255 if on else 90))
    return img, d


def doors(t, opened=None, pick=None, labels=None, group=None, arrow=None):
    """opened {idx: openness 0..1}; labels {idx: (txt, colour)}; group (txt, alpha) bracket over doors 1+2; arrow (from, to, alpha)."""
    img, d = stage(t)
    opened = opened or {}
    for i, x in enumerate(XS):
        x0, x1 = x - DW / 2, x + DW / 2
        d.rectangle([x0 - 16, DY0 - 16, x1 + 16, DY1], fill=(240, 220, 160, 255))
        d.rectangle([x0, DY0, x1, DY1], fill=(28, 14, 40, 255))
        k = ease(opened.get(i, 0))
        if k > 0.02:                               # what is behind
            if i == CAR_AT:
                car(d, x, DY1 - 40, 1.0)
                for j in range(5):
                    a = t * 3 + j * 1.25
                    E.sparkle(d, x + 110 * math.cos(a), DY0 + 200 + 80 * math.sin(a), 26)
            else:
                goat(d, x - 30, DY1 - 40, 0.95)
        pw = DW * (1 - 0.86 * k)                   # door swings open on its left hinge
        col = tuple(int(c * (1 - 0.35 * k)) for c in DOORC[i])
        d.rectangle([x0, DY0, x0 + pw, DY1], fill=col + (255,), outline=(20, 10, 20, 255), width=6)
        if k < 0.5:
            d.ellipse([x0 + pw / 2 - 70, DY0 + 120, x0 + pw / 2 + 70, DY0 + 260], fill=(255, 255, 255, 255))
            d.text((x0 + pw / 2, DY0 + 190), str(i + 1), font=font("Inter-Black.otf", 110), fill=col + (255,), anchor="mm")
            d.ellipse([x0 + pw - 50, DY0 + 380, x0 + pw - 26, DY0 + 404], fill=(250, 220, 120, 255))
        if pick == i:
            d.rectangle([x0 - 22, DY0 - 22, x1 + 22, DY1 + 4], outline=(255, 230, 60, 255), width=14)
            d.text((x, DY0 - 70), "YOU", font=font("Inter-Black.otf", 72), fill=(255, 230, 60, 255), anchor="mm",
                   stroke_width=8, stroke_fill=(0, 0, 0, 255))
    for i, (txt, col) in (labels or {}).items():
        d.text((XS[i], 1345), txt, font=font("Inter-Black.otf", 96), fill=col + (255,), anchor="mm", stroke_width=10,
               stroke_fill=(0, 0, 0, 255))
    if group:
        txt, a = group
        y = DY0 - 40
        d.line([(XS[1] - DW / 2, y), (XS[1] - DW / 2, y - 50), (XS[2] + DW / 2, y - 50), (XS[2] + DW / 2, y)], fill=(80, 230, 120, a),
               width=12)
        d.text(((XS[1] + XS[2]) / 2, y - 130), txt, font=font("Inter-Black.otf", 120), fill=(80, 230, 120, a), anchor="mm",
               stroke_width=10, stroke_fill=(0, 0, 0, a))
    if arrow:
        f, to, a = arrow
        xa, xb, y = XS[f], XS[to], DY0 - 60
        pts = [(xa + (xb - xa) * k / 20, y - 160 * math.sin(math.pi * k / 20)) for k in range(21)]
        d.line(pts, fill=(255, 230, 60, a), width=14)
        d.polygon([(xb, y + 10), (xb - 40, y - 50), (xb + 30, y - 60)], fill=(255, 230, 60, a))
    return img


def alpha_after(ts, dur=0.25):
    return lambda t: max(0.0, min(1.0, (t - ts) / dur))


# ------------------------------------------------------------------ inserts
def ins_doors(t, u, sh):
    m = sh["mode"]
    L, _ = E.timeline()
    if m == "closed":
        return doors(t)
    if m == "peek":
        close = alpha_after(sh["t1"] - 0.3, 0.3)(t)
        op = {1: alpha_after(wt(3, "car") - 0.35, 0.35)(t), 0: alpha_after(wt(3, "other"), 0.35)(t),
              2: alpha_after(wt(3, "other") + 0.15, 0.35)(t)}
        return doors(t, {k: v * (1 - close) for k, v in op.items()})
    if m == "pick":
        return doors(t, pick=0 if t > wt(4, "pick") else None)
    if m == "host":
        return doors(t, {2: alpha_after(wt(5, "opens") + 0.2, 0.5)(t)}, pick=0)
    if m == "switch":
        return doors(t, {2: 1}, pick=0, arrow=(0, 1, int(255 * alpha_after(wt(6, "switch") - 0.2)(t))))
    if m == "fifty":
        return doors(t, {2: 1}, pick=0, labels={0: ("50%", (255, 255, 255)), 1: ("50%", (255, 255, 255))})
    if m == "odds":
        lab = {}
        if t > wt(12, "one"):
            lab[0] = ("1/3", (255, 120, 110))
        t2, ts = wt(12, "two"), wt(12, "showed")
        tk = wt(12, "take")
        op = {2: alpha_after(ts, 0.5)(t)}
        if t > ts + 0.5:
            lab[1] = ("2/3", (80, 230, 120))
            grp = None
        else:
            grp = ("2/3", int(255 * alpha_after(t2)(t))) if t > t2 else None
        return doors(t, op, pick=0, labels=lab, group=grp)
    if m == "final":                               # the payoff: the car was behind door 2
        tr = sh["t0"] + 0.5
        img = doors(t, {2: 1, 1: alpha_after(tr, 0.5)(t)}, pick=0, arrow=(0, 1, 255),
                    labels={1: ("2/3", (80, 230, 120))})
        if t > tr + 0.3:
            E.confetti(img, t, tr + 0.3)
        return img
    raise ValueError(m)


def envelope(d, x, y, s, a, col=(250, 248, 240)):
    c, sn = math.cos(a), math.sin(a)
    def P(px, py):
        return (x + px * s * c - py * s * sn, y + px * s * sn + py * s * c)
    d.polygon([P(-60, -40), P(60, -40), P(60, 40), P(-60, 40)], fill=col + (255,), outline=(150, 140, 120, 255))
    d.line([P(-60, -40), P(0, 8), P(60, -40)], fill=(150, 140, 120, 255), width=3)


def ins_letters(t, u, sh):
    img = E.lab_plate("office").copy()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 0, W, H], fill=(20, 16, 30, 120))
    rng = np.random.RandomState(8)
    tt = t - sh["t0"]
    for k in range(90):                            # a growing pile
        if k / 90 > ease(u * 1.3):
            break
        x, y = rng.randint(80, 1000), 1400 - rng.randint(0, 300) * (k / 90)
        envelope(d, x, y, 1.0, rng.rand() - 0.5)
    for k in range(30):                            # and more falling in
        ph = (tt * 0.9 + k / 30) % 1
        envelope(d, (k * 137) % W, -100 + ph * 1500, 0.9, math.sin(tt * 3 + k))
    n = int(10000 * ease(u * 1.2))
    d.text((540, 780), f"{n:,}", font=font("Inter-Black.otf", 190), fill=(255, 214, 64, 255), anchor="mm", stroke_width=14,
           stroke_fill=(0, 0, 0, 255))
    d.text((540, 920), "LETTERS", font=font("Inter-Black.otf", 90), fill=(255, 255, 255, 255), anchor="mm", stroke_width=10,
           stroke_fill=(0, 0, 0, 255))
    E.stamp(img, "WRONG!", t, sh["t0"] + 0.5, 1130, rot=-10, w=620)
    return img


def letters_rain(img, t, u):
    d = ImageDraw.Draw(img, "RGBA")
    for k in range(18):
        ph = (t * 0.7 + k / 18) % 1
        envelope(d, (k * 173 + 60) % W, -100 + ph * 1600, 0.8, math.sin(t * 2.5 + k))


def ins_magazine(t, u, sh):
    img = E.grad((84, 70, 60), (52, 42, 36))
    d = ImageDraw.Draw(img, "RGBA")
    oy = int(400 * (1 - ease(u * 2.5)))
    d.rectangle([150, 330 + oy, 950, 1430 + oy], fill=(0, 0, 0, 90))
    d.rectangle([130, 300 + oy, 930, 1400 + oy], fill=(250, 246, 236, 255))
    d.rectangle([130, 300 + oy, 930, 470 + oy], fill=(122, 62, 142, 255))
    d.text((530, 385 + oy), "ASK MARILYN", font=font("Inter-Black.otf", 96), fill=(255, 255, 255, 255), anchor="mm")
    for j in range(6):
        d.line([(190, 540 + oy + j * 50), (870 - (j % 3) * 90, 540 + oy + j * 50)], fill=(110, 104, 96, 255), width=8)
    for i in range(3):                             # three little doors
        x = 290 + i * 240
        d.rectangle([x - 70, 900 + oy, x + 70, 1180 + oy], fill=DOORC[i] + (255,), outline=(40, 30, 30, 255), width=5)
        d.text((x, 980 + oy), str(i + 1), font=font("Inter-Black.otf", 80), fill=(255, 255, 255, 255), anchor="mm")
    d.text((530, 1290 + oy), "?", font=font("Inter-Black.otf", 120), fill=(122, 62, 142, 255), anchor="mm")
    return img


def ins_host(t, u, sh):
    img = doors(t)
    dim = ImageDraw.Draw(img, "RGBA")
    dim.rectangle([0, 0, W, H], fill=(10, 5, 20, 120))
    E.draw_actors(img, dict(actors=[("host", "point", 470, 560, 1460, "smirk", False)]), t, u)
    return img


def ins_phd(t, u, sh):
    img = E.grad((30, 40, 64), (14, 18, 30))
    d = ImageDraw.Draw(img, "RGBA")
    shown = int(100 * ease(u * 1.3))
    for k in range(100):
        r, c = divmod(k, 10)
        x, y = 135 + c * 90, 420 + r * 82
        a = 255 if k < shown else 40
        d.polygon([(x - 34, y), (x, y - 16), (x + 34, y), (x, y + 16)], fill=(250, 250, 250, a))
        d.rectangle([x - 18, y + 6, x + 18, y + 26], fill=(250, 250, 250, a))
        d.line([(x + 20, y + 2), (x + 26, y + 30)], fill=(255, 214, 64, a), width=4)
    d.text((540, 1290), f"~{shown * 10:,} PhDs", font=font("Inter-Black.otf", 120), fill=(255, 214, 64, 255), anchor="mm",
           stroke_width=12, stroke_fill=(0, 0, 0, 255))
    return img


def ins_sim(t, u, sh):
    img = E.grad((40, 44, 52), (20, 22, 28))
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([90, 420, 990, 1300], radius=40, fill=(60, 64, 74, 255), outline=(30, 30, 36, 255), width=10)
    d.rectangle([140, 470, 940, 1180], fill=(8, 22, 14, 255))
    n = int(3000 * ease(u * 1.1))
    rng = np.random.RandomState(1)
    sw = int(n * 2 / 3 + (rng.rand() - 0.5) * math.sqrt(max(1, n)) * 0.8) if n else 0
    st = n - sw
    f = font("Inter-Black.otf", 64)
    d.text((540, 540), f"GAMES PLAYED: {n:,}", font=f, fill=(120, 255, 150, 255), anchor="mm")
    for k, (lab, v, col) in enumerate((("STAY", st, (110, 160, 255)), ("SWITCH", sw, (80, 230, 120)))):
        y = 720 + k * 220
        d.text((180, y), lab, font=f, fill=col + (255,), anchor="lm")
        frac = v / max(1, n)
        d.rectangle([180, y + 50, 180 + 680 * frac, y + 130], fill=col + (255,))
        d.text((880, y), f"{round(100 * frac)}%", font=f, fill=(255, 255, 255, 255), anchor="rm")
    return img


INSERTS = {"doors": ins_doors, "letters": ins_letters, "magazine": ins_magazine, "host": ins_host, "phd": ins_phd, "sim": ins_sim}


# ------------------------------------------------------------------ shots
def shots(E):
    L, _ = E.timeline()
    hook_t = [("10,000 PEOPLE", 250, 120), ("SAID SHE WAS WRONG", 370, 84)]
    return [
        dict(i=0, name="hook", bg=("lab_office", 0, 0), title_t0=-0.3, titles=hook_t, after=letters_rain,
             actors=[("marilyn", "idle", 540, 640, 1400, "smirk", False)], punch=[wt(0, "wrong")]),
        dict(i=0, name="hook_letters", insert="letters", t0=wt(0, "and"), title_t0=-0.3, titles=hook_t),
        dict(i=1, name="intro", bg=("lab_office", 0, 0), tag=("MARILYN VOS SAVANT", "'Ask Marilyn' column · Parade magazine"),
             actors=[("marilyn", "wave", 540, 620, 1420, "happy", False)]),
        dict(i=1, name="column", insert="magazine", t0=wt(1, "she")),
        dict(i=2, name="puzzle", insert="doors", mode="closed", titles=[("THE PUZZLE", 300, 120)]),
        dict(i=3, name="peek", insert="doors", mode="peek"),
        dict(i=4, name="pick", insert="doors", mode="pick"),
        dict(i=5, name="host", insert="host", tag=("THE HOST", "knows where the car is")),
        dict(i=5, name="hostopen", insert="doors", mode="host", t0=wt(5, "opens")),
        dict(i=6, name="switch", insert="doors", mode="switch", q=[("SWITCH?", wt(6, "switch"), 300, 160)]),
        dict(i=7, name="fifty", insert="doors", mode="fifty", q=[("50/50?", wt(7, "50-50"), 300, 170)]),
        dict(i=8, name="marilyn", bg=("lab_office", 0, 0), punch=[wt(8, "switch")],
             actors=[("marilyn", "point", 470, 640, 1400, "happy", False)],
             q=[("SWITCH!", wt(8, "switch"), 380, 170), ("2 OUT OF 3", wt(8, "two"), 1120, 120)]),
        dict(i=9, name="pile", insert="letters", titles=[("THE LETTERS", 250, 110)]),
        dict(i=9, name="phd", insert="phd", t0=wt(9, "around")),
        dict(i=10, name="erdos", bg=("lab_office", 0, 0), tag=("PAUL ERDŐS", "prolific mathematician"),
             actors=[("erdos", "idle", 540, 640, 1400, [(0, "neutral"), (wt(10, "wasn't"), "confused")], False)]),
        dict(i=10, name="sim", insert="sim", t0=wt(10, "until"), titles=[("COMPUTER SIMULATION", 260, 80)]),
        dict(i=11, name="right", bg=("lab_office", 0, 0), stamp=("SHE WAS RIGHT", wt(11, "right"), 420, (46, 160, 67)),
             actors=[("marilyn", "wave", 540, 640, 1400, "happy", False)], after=lambda img, t, u: E.confetti(img, t, wt(11, "right"))),
        dict(i=12, name="odds", insert="doors", mode="odds"),
        dict(i=13, name="end", insert="doors", mode="final"),
    ]


def beds(L, total):
    return [("Z5", 0.0, L[2]["t0"] + 0.1, 0.24, 0.05, 0.6), ("Z7", L[2]["t0"] - 0.1, L[6]["t1"] + 0.3, 0.22, 0.3, 0.4),
            ("Z4", L[7]["t0"] - 0.2, L[11]["t0"] + 0.1, 0.26, 0.3, 0.3), ("Z7", L[11]["t0"] - 0.1, L[13]["t0"] + 0.3, 0.24, 0.2, 0.6),
            ("Z6", L[13]["t0"] - 0.2, total + 0.8, 0.24, 0.6, 1.8)]


def sfx(ad, S, L, E, A, ALC):
    ad(A.SFX["low sting"](), 0.0, 0.5)
    for k in range(10):
        ad(A.SFX["crinkle"](), 0.3 + k * 0.55, 0.22)
    ad(A.SFX["stamp"](), S["hook_letters"]["t0"] + 0.5, 0.9)
    ad(A.SFX["crinkle"](), S["column"]["t0"] + 0.1, 0.5)
    ad(A.SFX["title hit"](), S["puzzle"]["t0"] + 0.1, 0.5)
    for w, g in (("car", 0.7), ("goats", 0.5)):
        ad(A.SFX["soft shimmer"] () if w == "car" else A.SFX["thud"](), wt(3, w), g)
    ad(ALC.blip(1320, 1760), wt(4, "pick"), 0.6)
    ad(A.SFX["thud"](), wt(5, "opens") + 0.25, 0.6)
    ad(A.SFX["title hit"](), wt(6, "switch"), 0.6)
    ad(A.SFX["title hit"](), wt(7, "50-50"), 0.5)
    ad(A.SFX["heroic sting"](), wt(8, "switch") - 0.05, 0.6)
    for k in range(12):
        ad(A.SFX["crinkle"](), S["pile"]["t0"] + k * 0.3, 0.22)
    for k in range(8):
        ad(ALC.blip(1600, 1600), S["phd"]["t0"] + 0.2 + k * 0.3, 0.3)
    ad(A.SFX["low sting"](), wt(10, "wasn't"), 0.5)
    for k in range(10):
        ad(ALC.blip(2000, 2000), S["sim"]["t0"] + k * 0.25, 0.25)
    ad(A.SFX["stamp"](), wt(11, "right"), 0.9)
    ad(A.SFX["heroic sting"](), wt(11, "right"), 0.6)
    ad(A.SFX["title hit"](), wt(12, "one"), 0.4)
    ad(A.SFX["title hit"](), wt(12, "two"), 0.4)
    ad(A.SFX["thud"](), wt(12, "showed"), 0.5)
    ad(A.SFX["heroic sting"](), S["end"]["t0"] + 0.5, 0.6)
    ad(A.SFX["soft shimmer"](), L[13]["t1"] + 0.3, 1.0)


if __name__ == "__main__":
    E.main(sys.modules[__name__])
