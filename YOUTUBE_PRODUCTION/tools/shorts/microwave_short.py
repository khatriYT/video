"""YouTube Short "The Candy Bar That Melted" (Percy Spencer and the microwave oven), story_short.py format.
Every narrated or shown claim maps to 01_PROJECTS/short_microwave/facts_v1.json.
  python3 microwave_short.py tts | timeline | stills [t ...] | render
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import story_short as E  # noqa: E402

PROJ = os.path.abspath(os.path.join(HERE, "../../01_PROJECTS/short_microwave"))
PREFIX, EXPORT = "M", "candy_bar_melted"
W, H = E.W, E.H
font, ease, wt = E.font, E.ease, E.wt

LINES = [
    ("A candy bar melted in this man's pocket. And figuring out why... put a microwave in your kitchen.", None, 0.25, "F2 F6"),
    ("His name was Percy Spencer. And he never even finished grammar school.", None, 0.2, "F1"),
    ("But he taught himself, and became an engineer at Raytheon, working on radar.", None, 0.2, "F1"),
    ("One day, around 1945, he was standing next to a magnetron... the tube that powers radar.", None, 0.2, "F2"),
    ("And the candy bar in his pocket... started to melt.", None, 0.35, "F2"),
    ("Most people would have just wiped it off. Percy wanted to know why.",
     "Most people would've just wiped it off. Percy wanted to know why.", 0.3, "F3"),
    ("So he held some popcorn kernels near the tube.", None, 0.15, "F3"),
    ("And they started popping.", None, 0.45, "F3"),
    ("Next, he tried an egg.", None, 0.4, "F4"),
    ("It exploded... right in a coworker's face.", None, 0.5, "F4"),
    ("That same year, Raytheon filed a patent for cooking with microwaves.", None, 0.2, "F5"),
    ("The first microwave oven was called the Radarange. And you won't believe how big it was.", None, 0.3, "F6"),
    ("Over five feet tall. About seven hundred and fifty pounds.", "Over 5 feet tall. About 750 pounds.", 0.4, "F6"),
    ("Today, it fits on your kitchen counter. All because a man who never finished school... wondered why his candy bar melted.",
     None, 2.4, "F1 F2"),
]
ENDCARD = (("WHAT DO YOU", 130), ("MICROWAVE MOST?", 100))
COPPER = (184, 115, 51)


# ------------------------------------------------------------------ props
def magnetron(d, x, y, s, t, on=True):
    """Copper magnetron block (x, y = bottom centre), cooling fins, glowing core."""
    w, h = 300 * s, 360 * s
    d.rounded_rectangle([x - w / 2, y - h, x + w / 2, y], radius=24 * s, fill=COPPER + (255,), outline=(90, 52, 20, 255),
                        width=int(8 * s))
    for k in range(7):
        yy = y - h + 40 * s + k * 44 * s
        d.line([(x - w / 2 - 40 * s, yy), (x + w / 2 + 40 * s, yy)], fill=(150, 90, 40, 255), width=int(14 * s))
    g = 0.6 + 0.4 * math.sin(t * 9) if on else 0
    r = 70 * s
    d.ellipse([x - r * 1.6, y - h / 2 - r * 1.6, x + r * 1.6, y - h / 2 + r * 1.6], fill=(255, 160, 60, int(70 * g)))
    d.ellipse([x - r, y - h / 2 - r, x + r, y - h / 2 + r], fill=(60, 40, 30, 255), outline=(90, 52, 20, 255), width=int(6 * s))
    d.ellipse([x - r * 0.6, y - h / 2 - r * 0.6, x + r * 0.6, y - h / 2 + r * 0.6], fill=(255, 150 + int(80 * g), 60, 255))


def waves(d, x, y, t, n=5, spread=0.7, a=170, r0=120, step=110):
    """Invisible microwaves made visible: arcs travelling right from (x, y)."""
    for k in range(n):
        r = r0 + ((t * 260 + k * step) % (n * step))
        al = int(a * (1 - (r - r0) / (n * step)))
        d.arc([x - r, y - r, x + r, y + r], -math.degrees(spread), math.degrees(spread), fill=(255, 220, 120, max(0, al)), width=10)


def candy(d, cx, cy, s=1.0, melt=0.0):
    """Red-wrapped candy bar, open at the top; melt 0..1 sags the chocolate and drips it."""
    w, h = 300 * s, 300 * s
    choc = (92, 52, 30, 255)
    d.rectangle([cx - w / 2 + 14 * s, cy - h / 2 - 70 * s + 60 * s * melt, cx + w / 2 - 14 * s, cy], fill=choc)
    d.rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], fill=(206, 40, 46, 255), outline=(120, 20, 24, 255), width=int(8 * s))
    for k in range(5):                           # drips
        dl = melt * (120 + 70 * math.sin(k * 2.3)) * s
        x = cx - w / 2 + 30 * s + k * (w - 60 * s) / 4
        if dl > 4:
            d.rounded_rectangle([x - 12 * s, cy - h / 2 - 10 * s, x + 12 * s, cy - h / 2 + dl], radius=12 * s, fill=choc)
            d.ellipse([x - 18 * s, cy - h / 2 + dl - 18 * s, x + 18 * s, cy - h / 2 + dl + 14 * s], fill=choc)
    d.text((cx, cy + 40 * s), "CANDY", font=font("Inter-Black.otf", int(64 * s)), fill=(255, 226, 90, 255), anchor="mm",
           stroke_width=int(4 * s), stroke_fill=(120, 20, 24, 255))


def microwave_oven(d, x0, y0, x1, y1, t, on=True):
    d.rounded_rectangle([x0, y0, x1, y1], radius=26, fill=(236, 236, 232, 255), outline=(70, 70, 80, 255), width=10)
    wx1 = x0 + (x1 - x0) * 0.72
    d.rounded_rectangle([x0 + 34, y0 + 34, wx1, y1 - 34], radius=16, fill=(40, 40, 46, 255))
    if on:
        d.rounded_rectangle([x0 + 50, y0 + 50, wx1 - 16, y1 - 50], radius=12, fill=(255, 214, 110, 200))
        cx, cy = (x0 + wx1) / 2, y1 - 110
        d.ellipse([cx - 120, cy - 26, cx + 120, cy + 26], fill=(250, 250, 250, 220))
        a = t * 2
        d.ellipse([cx - 50 + 30 * math.sin(a), cy - 70, cx + 50 + 30 * math.sin(a), cy + 6], fill=(240, 160, 60, 255))
    d.rectangle([wx1 + 26, y0 + 50, x1 - 30, y0 + 130], fill=(30, 40, 34, 255))
    secs = max(0, 30 - int(t * 2) % 31)
    d.text(((wx1 + x1) / 2, y0 + 90), f"0:{secs:02d}", font=font("Inter-Black.otf", 52), fill=(120, 255, 150, 255), anchor="mm")
    for k in range(6):
        cx = wx1 + 50 + (k % 2) * 70
        cy = y0 + 190 + (k // 2) * 70
        d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=(200, 200, 204, 255), outline=(90, 90, 100, 255), width=4)


# ------------------------------------------------------------------ inserts (full-frame 2D)
def ins_pocket(t, u, sh):
    """Close-up: lab-coat pocket, candy bar inside, invisible waves, melting."""
    img = E.grad((244, 244, 240), (214, 214, 208))
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(0, H, 46):
        d.line([(0, y), (W, y + 30)], fill=(0, 0, 0, 10), width=3)
    melt = ease((t - sh["melt0"]) / sh.get("melt_d", 1.6)) if t > sh["melt0"] else 0
    candy(d, 560, 690, 1.25, melt)
    d.rectangle([170, 820, 910, 1400], fill=(226, 226, 218, 255), outline=(150, 150, 144, 255), width=8)   # pocket
    d.rectangle([178, 828, 902, 870], fill=(0, 0, 0, 30))
    for x in range(190, 900, 34):
        d.line([(x, 842), (x + 16, 842)], fill=(150, 150, 150, 255), width=4)
    if melt > 0:                                  # chocolate stain soaking through
        for k in range(7):                        # an uneven stain spreading down from the seam
            r = (50 + 150 * melt) * (0.7 + 0.3 * math.sin(k * 1.9))
            x, y = 400 + k * 52, 880 + 160 * melt * (0.5 + 0.5 * math.cos(k * 2.7))
            d.ellipse([x - r * 0.6, y - r * 0.4, x + r * 0.6, y + r], fill=(112, 64, 34, int(120 * melt)))
    waves(d, -120, 760, t, a=150)
    return img


def ins_kitchen(t, u, sh):
    img = E.grad((250, 232, 206), (236, 206, 170))
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(120, 1140, 120):               # tiles
        for x in range(0 + (60 if (y // 120) % 2 else 0), W, 120):
            d.rectangle([x, y, x + 114, y + 114], outline=(220, 196, 164, 255), width=4)
    d.rectangle([0, 1140, W, 1210], fill=(120, 90, 66, 255))
    d.rectangle([0, 1210, W, H], fill=(170, 130, 96, 255))
    microwave_oven(d, 200, 660, 880, 1140, t)
    return img


def ins_radar(t, u, sh):
    img = Image.new("RGB", (W, H), (8, 24, 16))
    d = ImageDraw.Draw(img, "RGBA")
    cx, cy, R = 540, 820, 430
    for k in range(1, 5):
        r = R * k / 4
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(60, 200, 110, 140), width=4)
    d.line([(cx - R, cy), (cx + R, cy)], fill=(60, 200, 110, 90), width=3)
    d.line([(cx, cy - R), (cx, cy + R)], fill=(60, 200, 110, 90), width=3)
    a0 = t * 2.4
    for k in range(40):                           # sweep with fading trail
        a = a0 - k * 0.025
        d.line([(cx, cy), (cx + R * math.cos(a), cy + R * math.sin(a))], fill=(90, 255, 140, int(200 * (1 - k / 40))), width=8)
    for k, (bx, by) in enumerate(((180, -120), (-220, 160), (90, 260), (-60, -300))):
        ang = math.atan2(by, bx)
        lag = (a0 - ang) % (2 * math.pi)
        al = int(255 * max(0, 1 - lag / 3))
        d.ellipse([cx + bx - 16, cy + by - 16, cx + bx + 16, cy + by + 16], fill=(150, 255, 170, al))
    return img


def bench_close(t):
    img = E.grad((70, 74, 88), (34, 36, 46))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 1250, W, 1300], fill=(110, 84, 62, 255))
    d.rectangle([0, 1300, W, H], fill=(84, 64, 48, 255))
    magnetron(d, 220, 1250, 1.0, t)
    waves(d, 330, 1070, t, a=140)
    return img, d


def ins_popcorn(t, u, sh):
    img, d = bench_close(t)
    L, _ = E.timeline()
    tp = L[7]["t0"]
    rng = np.random.RandomState(5)
    for k in range(26):
        kx, ky = 620 + rng.randint(0, 300), 1236 - rng.randint(0, 40)
        ts = tp + k * 0.06 + rng.rand() * 0.15
        if t < ts:
            d.ellipse([kx - 14, ky - 10, kx + 14, ky + 10], fill=(214, 160, 60, 255), outline=(120, 80, 20, 255), width=3)
        else:
            dt = t - ts
            vx, vy = rng.randint(-260, 260), -rng.randint(900, 1500)
            x, y = kx + vx * dt, ky + vy * dt + 1400 * dt * dt
            if y > 1240:
                y = 1240
            s = min(1, dt / 0.08)
            for j in range(5):
                a = j * 1.26 + k
                r = 30 * s
                d.ellipse([x + 22 * s * math.cos(a) - r, y + 22 * s * math.sin(a) - r, x + 22 * s * math.cos(a) + r,
                           y + 22 * s * math.sin(a) + r], fill=(255, 250, 236, 255), outline=(200, 180, 140, 255), width=3)
    return img


def ins_egg(t, u, sh):
    img, d = bench_close(t)
    kx, ky = 760, 1250
    d.rounded_rectangle([kx - 200, ky - 330, kx + 200, ky], radius=60, fill=(170, 176, 186, 255), outline=(80, 84, 94, 255), width=10)
    d.arc([kx - 120, ky - 470, kx + 120, ky - 260], 180, 360, fill=(80, 84, 94, 255), width=18)
    d.ellipse([kx - 150, ky - 280, kx + 50, ky - 60], fill=(40, 40, 48, 255))          # the hole cut in the side
    wob = math.sin(t * 40) * 10 * ease(u * 1.2)
    ex, ey = kx - 50 + wob, ky - 170
    d.ellipse([ex - 62, ey - 82, ex + 62, ey + 82], fill=(250, 244, 230, 255), outline=(170, 150, 120, 255), width=5)
    if u > 0.55:
        for k in range(4):
            a = k * 1.7
            d.line([(ex, ey - 40), (ex + 50 * math.cos(a), ey - 40 + 50 * math.sin(a))], fill=(120, 100, 80, 255), width=5)
    return img


def ins_patent(t, u, sh):
    img = Image.new("RGB", (W, H), (70, 46, 32))
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(0, H, 6):
        v = int(10 * math.sin(y * 0.02) + 6 * math.sin(y * 0.09))
        d.line([(0, y), (W, y)], fill=(82 + v, 54 + v // 2, 36 + v // 3, 255), width=6)
    oy = int(500 * (1 - ease(u * 1.8)))
    d.rectangle([150, 430 + oy, 950, 1450 + oy], fill=(0, 0, 0, 80))
    d.rectangle([130, 400 + oy, 930, 1420 + oy], fill=(246, 238, 214, 255), outline=(170, 150, 110, 255), width=4)
    d.text((530, 500 + oy), "PATENT", font=font("Inter-Black.otf", 110), fill=(40, 40, 50, 255), anchor="mm")
    d.line([(230, 580 + oy), (830, 580 + oy)], fill=(40, 40, 50, 255), width=5)
    for j in range(7):
        d.line([(210, 650 + oy + j * 52), (850 - (j % 3) * 70, 650 + oy + j * 52)], fill=(90, 90, 100, 200), width=6)
    d.rectangle([300, 1060 + oy, 760, 1360 + oy], outline=(40, 52, 110, 255), width=5)       # drawing: box + waves
    d.rectangle([360, 1130 + oy, 620, 1310 + oy], outline=(40, 52, 110, 255), width=4)
    for k in range(3):
        r = 40 + 30 * k
        d.arc([490 - r, 1220 + oy - r, 490 + r, 1220 + oy + r], -40, 40, fill=(40, 52, 110, 255), width=4)
    E.stamp(img, "FILED", t, wt(10, "patent") + 0.2, 1000, col=(46, 160, 67), rot=9, w=600)
    return img


def ins_radarange(t, u, sh):
    img = E.grad((206, 214, 224), (160, 170, 186))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 1500, W, H], fill=(120, 124, 132, 255))
    L, _ = E.timeline()
    tr = L[12]["t0"] - 0.15
    x0, x1, y0, y1 = 420, 800, 400, 1500
    d.rectangle([x0, y0, x1, y1], fill=(188, 194, 204, 255), outline=(70, 74, 84, 255), width=10)   # cabinet
    for k in range(6):
        d.line([(x0 + 40, y0 + 50 + k * 26), (x1 - 40, y0 + 50 + k * 26)], fill=(110, 114, 124, 255), width=8)
    d.rectangle([x0 + 50, y0 + 260, x1 - 50, y0 + 300], fill=(60, 64, 74, 255))
    d.text(((x0 + x1) / 2, y0 + 280), "RADARANGE", font=font("Inter-Black.otf", 40), fill=(240, 240, 240, 255), anchor="mm")
    d.rounded_rectangle([x0 + 50, y0 + 360, x1 - 50, y0 + 700], radius=14, fill=(50, 50, 58, 255), outline=(70, 74, 84, 255), width=6)
    for k in range(3):
        cx = x0 + 90 + k * 100
        d.ellipse([cx - 28, y0 + 760, cx + 28, y0 + 816], fill=(230, 230, 232, 255), outline=(80, 80, 90, 255), width=5)
    d.rectangle([x0 + 30, y0 + 880, x1 - 30, y1 - 30], outline=(120, 124, 134, 255), width=6)
    # a person for scale (plain silhouette)
    px, ptop = 240, 390
    d.ellipse([px - 62, ptop, px + 62, ptop + 140], fill=(60, 66, 80, 255))
    d.rounded_rectangle([px - 110, ptop + 150, px + 110, ptop + 640], radius=50, fill=(60, 66, 80, 255))
    d.rectangle([px - 90, ptop + 600, px - 15, 1500], fill=(60, 66, 80, 255))
    d.rectangle([px + 15, ptop + 600, px + 90, 1500], fill=(60, 66, 80, 255))
    if t < tr + 0.45:                              # covered with a sheet until the reveal
        lift = 1400 * ease((t - tr) / 0.45) if t > tr else 0
        sx0, sx1 = x0 - 50, x1 + 50
        d.polygon([(sx0 + 30, y0 - 40 - lift), (sx1 - 30, y0 - 40 - lift), (sx1 + 20, y1 - lift), (sx0 - 20, y1 - lift)],
                  fill=(90, 110, 150, 255))
        for k in range(5):
            fx = sx0 + 40 + k * (sx1 - sx0 - 80) / 4
            d.line([(fx, y0 - lift), (fx + 14 * math.sin(k), y1 - 20 - lift)], fill=(70, 88, 126, 255), width=10)
        if t < tr:
            d.text(((x0 + x1) / 2, 950), "?", font=font("Inter-Black.otf", 420), fill=(255, 214, 64, 255), anchor="mm",
                   stroke_width=14, stroke_fill=(0, 0, 0, 255))
    t5, t750 = wt(12, "5"), wt(12, "750")
    if t > t5:                                     # height ruler
        a = int(255 * min(1, (t - t5) / 0.2))
        d.line([(880, y0), (880, y1)], fill=(229, 57, 53, a), width=10)
        for yy in (y0, y1):
            d.line([(850, yy), (910, yy)], fill=(229, 57, 53, a), width=10)
        d.text((960, 900), "5+", font=font("Inter-Black.otf", 92), fill=(255, 255, 255, a), anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0, a))
        d.text((960, 990), "FT", font=font("Inter-Black.otf", 64), fill=(255, 255, 255, a), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0, a))
    if t > t750:
        E.qpop(img, "750 LB", t, t750, 230, 170, (255, 214, 64))
    return img


def ins_mag(t, u, sh):
    img, d = bench_close(t)
    E.arrow_label(d, "MAGNETRON", 640, 700, 330, 960, 255, 90)
    return img


INSERTS = {"mag": ins_mag, "pocket": ins_pocket, "kitchen": ins_kitchen, "radar": ins_radar, "popcorn": ins_popcorn, "egg": ins_egg,
           "patent": ins_patent, "radarange": ins_radarange}


def lab_props(d, t, u):
    magnetron(d, 250, 1185, 0.75, t)


def splat_after(te):
    def f(img, t, u):
        if t < te:
            return
        k = ease((t - te) / 0.12)
        d = ImageDraw.Draw(img, "RGBA")
        cx, cy = 540, 790
        rng = np.random.RandomState(3)
        for j in range(16):
            a = j * 0.39
            r = (90 + rng.randint(0, 70)) * k
            d.ellipse([cx + r * math.cos(a) - 46 * k, cy + r * math.sin(a) - 40 * k, cx + r * math.cos(a) + 46 * k,
                       cy + r * math.sin(a) + 40 * k], fill=(250, 246, 232, 235))
        d.ellipse([cx - 70 * k, cy - 55 * k, cx + 70 * k, cy + 65 * k], fill=(250, 196, 40, 255))
    return f


def candy_hands(img, t, u):
    d = ImageDraw.Draw(img, "RGBA")
    candy(d, 540, 1120, 0.48, 0.0)


# ------------------------------------------------------------------ shots
def shots(E):
    L, _ = E.timeline()
    hook_t = [("HIS CANDY BAR", 250, 100), ("MELTED...", 370, 126)]
    te = wt(9, "exploded")
    return [
        dict(i=0, name="hook", bg=("lab_radar", 0, 0), props=lab_props, title_t0=-0.3, titles=hook_t,
             actors=[("percy", "shock", 600, 640, 1400, "shock", False)], punch=[wt(0, "melted")]),
        dict(i=0, name="hook_pocket", insert="pocket", t0=wt(0, "in"), title_t0=-0.3, titles=hook_t, melt0=wt(0, "in") - 0.2,
             melt_d=1.2, q=[("WHY?", wt(0, "why"), 1100, 240)]),
        dict(i=0, name="hook_mw", insert="kitchen", t0=wt(0, "put"), q=[("?", wt(0, "microwave"), 380, 300)]),
        dict(i=1, name="intro", bg=("lab_radar", 0, 0), props=lab_props, tag=("PERCY SPENCER", "engineer · Raytheon"),
             actors=[("percy", "wave", 600, 620, 1420, "happy", False)]),
        dict(i=1, name="school", bg=("corridor_lockers_day", 0.5, 1.0), t0=wt(1, "never"),
             titles=[("NEVER FINISHED", 520, 118), ("GRAMMAR SCHOOL", 660, 104)], punch=[wt(1, "never")]),
        dict(i=2, name="radar", insert="radar", titles=[("SELF-TAUGHT", 220, 120)], q=[("RADAR", wt(2, "radar"), 1330, 170)]),
        dict(i=3, name="magnetron", bg=("lab_radar", 0, 0), props=lab_props, titles=[("AROUND 1945", 480, 110)],
             actors=[("percy", "idle", 740, 640, 1400, "neutral", True)],
             after=lambda img, t, u: E.arrow_label(ImageDraw.Draw(img, "RGBA"), "MAGNETRON", 330, 1330, 250, 1110,
                                                    int(255 * min(1, max(0, (t - wt(3, "magnetron")) / 0.2))), 80)),
        dict(i=3, name="tube", insert="mag", t0=wt(3, "the"), q=[("RADAR", wt(3, "radar"), 420, 190)]),
        dict(i=4, name="melt", insert="pocket", melt0=wt(4, "started"), melt_d=1.0, stamp=("MELTED", wt(4, "melt") + 0.1, 400)),
        dict(i=5, name="why", bg=("lab_radar", 0, 0), props=lab_props,
             actors=[("percy", "idle", 600, 640, 1400, [(0, "neutral"), (L[5]["t0"] + 1.5, "confused")], False)],
             q=[("WHY?", wt(5, "why"), 420, 260)], punch=[wt(5, "why")]),
        dict(i=6, name="popcorn", insert="popcorn", q=[("POP!", L[7]["t0"] + 0.25, 420, 220)]),
        dict(i=8, name="egg", insert="egg", titles=[("WAIT FOR IT...", 300, 110)]),
        dict(i=9, name="splat", bg=("lab_radar", 0, 0), props=lab_props, after=splat_after(te), punch=[te],
             actors=[("mw_cowork", "idle", 540, 640, 1400, [(0, "neutral"), (te, "shock")], False)],
             stamp=("SPLAT!", te + 0.05, 380, (229, 57, 53))),
        dict(i=10, name="patent", insert="patent", titles=[("1945", 230, 150)]),
        dict(i=11, name="radarange", insert="radarange", q=[("RADARANGE", wt(11, "radarange"), 230, 130)]),
        dict(i=13, name="today", insert="kitchen", titles=[("TODAY", 380, 150)]),
        dict(i=13, name="end", bg=("lab_radar", 0, 0), props=lab_props, t0=wt(13, "all"), after=candy_hands,
             actors=[("percy", "treat", 540, 660, 1400, "happy", False)]),
    ]


def beds(L, total):
    return [("Z5", 0.0, L[3]["t0"] + 0.1, 0.24, 0.05, 0.6), ("Z4", L[3]["t0"] - 0.2, L[10]["t0"] + 0.1, 0.26, 0.5, 0.3),
            ("Z7", L[10]["t0"], L[13]["t0"] + 0.3, 0.24, 0.2, 0.8), ("Z6", L[13]["t0"] - 0.2, total + 0.8, 0.24, 0.8, 1.8)]


def sfx(ad, S, L, E, A, ALC):
    SR = A.SR

    def hiss(d, lo=3000, hi=9000, g=0.25):
        return A.bp(A.noise(d), lo, hi) * g

    def hum(d):
        tt = np.arange(int(d * SR)) / SR
        return (0.3 * np.sin(2 * np.pi * 110 * tt) + 0.15 * np.sin(2 * np.pi * 220 * tt)) * np.minimum(1, tt / 0.3)

    def pop():
        n = A.bp(A.noise(0.05), 800, 4000) * np.exp(-np.arange(int(0.05 * SR)) / SR * 90)
        return n
    ad(A.SFX["low sting"](), 0.0, 0.5)
    ad(hiss(1.8), S["hook_pocket"]["t0"], 0.5)
    ad(A.SFX["title hit"](), wt(0, "why"), 0.5)
    ad(A.SFX["soft shimmer"](), wt(0, "microwave"), 0.6)
    ad(A.SFX["stamp"](), wt(1, "never"), 0.6)
    for k in range(4):
        ad(ALC.blip(1400, 1400), S["radar"]["t0"] + 0.2 + k * 2.6, 0.5)
    ad(hum(S["magnetron"]["t1"] - S["magnetron"]["t0"]), S["magnetron"]["t0"], 0.25)
    ad(hiss(S["melt"]["t1"] - S["melt"]["t0"], 2000, 8000, 0.3), S["melt"]["t0"], 0.5)
    ad(A.SFX["stamp"](), wt(4, "melt") + 0.1, 0.9)
    ad(A.SFX["title hit"](), wt(5, "why"), 0.7)
    ad(hum(S["popcorn"]["t1"] - S["popcorn"]["t0"]), S["popcorn"]["t0"], 0.18)
    rng = np.random.RandomState(7)
    for k in range(40):
        ad(pop(), L[7]["t0"] + k * 0.045 + rng.rand() * 0.25, 0.9)
    ad(A.riser(S["egg"]["t1"] - S["egg"]["t0"]), S["egg"]["t0"], 0.25)
    te = wt(9, "exploded")
    ad(A.SFX["thud"](), te, 0.9)
    ad(hiss(0.35, 300, 3000, 0.6), te, 0.9)
    ad(A.SFX["crinkle"](), S["patent"]["t0"] + 0.1, 0.5)
    ad(A.SFX["stamp"](), wt(10, "patent") + 0.2, 0.9)
    ad(A.SFX["title hit"](), wt(11, "radarange"), 0.5)
    ad(A.riser(1.0), L[12]["t0"] - 1.1, 0.25)
    ad(A.SFX["heroic sting"](), L[12]["t0"] - 0.15, 0.6)
    ad(A.SFX["title hit"](), wt(12, "5"), 0.5)
    ad(A.SFX["title hit"](), wt(12, "750"), 0.6)
    ad(A.SFX["soft shimmer"](), L[13]["t1"] + 0.3, 1.0)


if __name__ == "__main__":
    E.main(sys.modules[__name__])
