"""YouTube Short "The Mold Nobody Asked For" (Fleming, Florey, Chain and the first penicillin patient), story_short.py format.
Every narrated or shown claim maps to 01_PROJECTS/short_penicillin/facts_v1.json.
  python3 penicillin_short.py tts | timeline | stills [t ...] | render
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import story_short as E  # noqa: E402

PROJ = os.path.abspath(os.path.join(HERE, "../../01_PROJECTS/short_penicillin"))
PREFIX, EXPORT = "N", "mold_nobody_asked_for"
W, H = E.W, E.H
font, ease, wt = E.font, E.ease, E.wt

LINES = [
    ("In 1928, a scientist went on holiday and left his experiments out. When he came back... something was killing his germs.",
     None, 0.25, "F1 F3"),
    ("His name was Alexander Fleming. He studied a germ called staff.", "His name was Alexander Fleming. He studied a germ called staph.",
     0.2, "F1"),
    ("One dish of it had been left out... and a mold had grown in it.", None, 0.2, "F2"),
    ("But here's the weird part.", None, 0.4, "F3"),
    ("All around the mold... the germs were gone.", None, 0.35, "F3"),
    ("The mold was killing them. He called it penicillin.", None, 0.4, "F4"),
    ("And then... almost nobody cared. For about ten years.", "And then... almost nobody cared. For about 10 years.", 0.4, "F5"),
    ("Until two scientists at Oxford, Howard Florey and Ernst Chain, picked it back up.", None, 0.2, "F6"),
    ("In 1941, they tried it on their first patient... a policeman named Albert Alexander.", None, 0.3, "F7"),
    ("Within a day, he started getting better.", None, 0.3, "F7"),
    ("But there wasn't enough. They even pulled penicillin back out of his urine to use again.", None, 0.35, "F8"),
    ("It still ran out... and he didn't survive.", None, 0.6, "F8"),
    ("But it had shown penicillin could work. And in 1945, Fleming, Florey and Chain shared the Nobel Prize.", None, 0.3, "F7 F9"),
    ("All because a dish got left out... and a mold nobody asked for moved in.", None, 2.4, "F2"),
]
ENDCARD = (("WOULD YOU HAVE", 104), ("NOTICED IT?", 120))
GOLD = (232, 182, 60)


# ------------------------------------------------------------------ the dish
def dish(d, cx, cy, R, t, mold=1.0, clear=0.0, seed=2):
    """Top-down petri dish: agar, golden staph colonies, blue-green mold; colonies inside the clear zone fade away."""
    d.ellipse([cx - R - 18, cy - R - 18, cx + R + 18, cy + R + 18], fill=(255, 255, 255, 60), outline=(255, 255, 255, 220), width=8)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(236, 212, 150, 255))
    mx, my = cx - 0.22 * R, cy - 0.2 * R
    zr = 0.3 * R * mold + 0.36 * R * clear
    if clear > 0:
        d.ellipse([mx - zr, my - zr, mx + zr, my + zr], fill=(246, 230, 186, 255))
    rng = np.random.RandomState(seed)
    for k in range(150):
        a, r = rng.rand() * 2 * math.pi, math.sqrt(rng.rand()) * (R - 30)
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        cr = rng.randint(7, 17)
        dz = math.hypot(x - mx, y - my)
        al = 255
        if clear > 0 and dz < zr + 20:
            al = int(255 * max(0, (dz - zr) / 20))
        if mold > 0 and dz < 0.3 * R * mold:
            continue
        if al > 0:
            d.ellipse([x - cr, y - cr, x + cr, y + cr], fill=GOLD + (al,), outline=(170, 120, 30, al), width=3)
    if mold > 0:                                 # fuzzy mold colony
        mr = 0.3 * R * mold
        for k in range(26):
            a = k * 0.73
            rr = mr * (0.55 + 0.25 * math.sin(k * 1.7 + t * 0.8))
            x, y = mx + 0.45 * mr * math.cos(a), my + 0.45 * mr * math.sin(a)
            d.ellipse([x - rr * 0.6, y - rr * 0.6, x + rr * 0.6, y + rr * 0.6], fill=(70 + k % 3 * 15, 140, 120, 230))
        d.ellipse([mx - mr, my - mr, mx + mr, my + mr], outline=(245, 245, 240, 230), width=max(2, int(14 * mold)))
        d.ellipse([mx - mr * 0.35, my - mr * 0.35, mx + mr * 0.35, my + mr * 0.35], fill=(40, 100, 110, 255))
    return mx, my, zr


def ins_dish(t, u, sh):
    img = E.grad((44, 56, 80), (24, 30, 44))
    d = ImageDraw.Draw(img, "RGBA")
    st = sh["stage"]
    L, _ = E.timeline()
    if st == "grow":
        mold, clear = ease(u * 1.15), 0.0
    elif st == "ring":
        mold, clear = 1.0, ease((t - sh["t0"] - 0.2) / 2.0)
    elif st == "hook":
        mold, clear = 1.0, ease(u * 1.3)
    else:
        mold, clear = 1.0, 1.0
    mx, my, zr = dish(d, 540, 820, 400, t, mold, clear)
    if sh.get("label") and t > sh["label"]:
        a = int(255 * min(1, (t - sh["label"]) / 0.2))
        E.arrow_label(d, "NO GERMS", 760, 1330, mx + zr * 0.6, my + zr * 0.75, a, 80)
    if sh.get("mold_label") and t > sh["mold_label"]:
        a = int(255 * min(1, (t - sh["mold_label"]) / 0.2))
        E.arrow_label(d, "MOLD", 300, 1330, mx - 30, my + 60, a, 80)
    return img


def ins_micro(t, u, sh):
    img = Image.new("RGB", (W, H), (14, 14, 20))
    d = ImageDraw.Draw(img, "RGBA")
    cx, cy, R = 540, 840, 450
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(226, 214, 236, 255))
    rng = np.random.RandomState(4)
    for c in range(7):                            # grape-like clusters
        ccx, ccy = cx + rng.randint(-280, 280), cy + rng.randint(-280, 280)
        for k in range(9):
            x = ccx + rng.randint(-60, 60) + 6 * math.sin(t * 3 + k + c)
            y = ccy + rng.randint(-60, 60) + 6 * math.cos(t * 2.6 + k)
            r = 26
            if math.hypot(x - cx, y - cy) < R - r:
                d.ellipse([x - r, y - r, x + r, y + r], fill=(130, 70, 170, 255), outline=(80, 40, 110, 255), width=4)
                d.ellipse([x - r * 0.5, y - r * 0.6, x - r * 0.1, y - r * 0.2], fill=(200, 160, 230, 200))
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=(60, 60, 70, 255), width=30)
    return img


def ins_calendar(t, u, sh):
    img = E.grad((214, 206, 192), (176, 166, 150))
    d = ImageDraw.Draw(img, "RGBA")
    yr = min(1938, 1929 + int(u * 11))
    flip = (u * 11) % 1
    x0, x1, y0, y1 = 220, 860, 520, 1300
    d.rectangle([x0 + 16, y0 + 16, x1 + 16, y1 + 16], fill=(0, 0, 0, 60))
    d.rectangle([x0, y0, x1, y1], fill=(250, 248, 240, 255), outline=(120, 110, 100, 255), width=6)
    d.rectangle([x0, y0, x1, y0 + 160], fill=(200, 52, 48, 255))
    d.text(((x0 + x1) / 2, y0 + 80), str(yr), font=font("Inter-Black.otf", 120), fill=(255, 255, 255, 255), anchor="mm")
    for r in range(5):
        for c in range(7):
            d.rectangle([x0 + 30 + c * 84, y0 + 200 + r * 96, x0 + 100 + c * 84, y0 + 270 + r * 96], outline=(200, 194, 184, 255), width=3)
    if flip < 0.5:                                # the page flying off
        k = flip / 0.5
        d.polygon([(x0, y0), (x1, y0), (x1 - 200 * k, y1 - 700 * k), (x0 + 60 * k, y1 - 760 * k)], fill=(246, 244, 236, int(255 * (1 - k))))
    for k in range(40):                           # dust settling
        x = (k * 97) % W
        y = (k * 211 + t * 40) % H
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 255, 255, 60))
    return img


def bed_scene(t, expr, iv, dim=0.0):
    img = E.grad((214, 228, 216), (188, 206, 192))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 1400, W, H], fill=(160, 170, 160, 255))
    d.rectangle([80, 960, 1000, 1180], fill=(170, 176, 186, 255), outline=(90, 94, 104, 255), width=10)     # bed frame
    d.rectangle([70, 760, 110, 1400], fill=(120, 124, 134, 255))
    d.rectangle([990, 860, 1030, 1400], fill=(120, 124, 134, 255))
    d.rounded_rectangle([100, 900, 990, 1000], radius=30, fill=(250, 250, 246, 255))                       # mattress
    d.rounded_rectangle([120, 800, 380, 940], radius=50, fill=(255, 255, 255, 255), outline=(200, 200, 200, 255), width=4)
    sp = E.sprite("albert", "idle", expr, ((t % 3.7) < 0.11), 820, False, None).rotate(90, expand=True)
    img.paste(sp, (150, int(960 - sp.height * 0.62)), sp)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([310, 800, 1000, 1050], radius=50, fill=(150, 182, 214, 255), outline=(100, 130, 164, 255), width=6)  # blanket
    d.line([(880, 300), (880, 1400)], fill=(120, 124, 134, 255), width=12)                                  # IV stand
    d.line([(820, 300), (940, 300)], fill=(120, 124, 134, 255), width=10)
    d.rounded_rectangle([830, 320, 930, 520], radius=24, fill=(240, 248, 255, 200), outline=(140, 150, 160, 255), width=5)
    if iv > 0:
        d.rounded_rectangle([838, 520 - 190 * iv, 922, 512], radius=18, fill=(240, 214, 90, 230))
    d.line([(880, 520), (760, 880)], fill=(200, 210, 220, 255), width=6)
    if dim > 0:
        img = Image.alpha_composite(img.convert("RGBA"), Image.new("RGBA", (W, H), (10, 16, 30, int(150 * dim)))).convert("RGB")
    return img


def ins_bed(t, u, sh):
    st = sh["stage"]
    if st == "sick":
        return bed_scene(t, "pain", 1.0)
    if st == "dark":
        return bed_scene(t, "tired", 0.0, ease(u * 1.5))
    img = bed_scene(t, [(0, "tired"), (sh["t0"] + 1.0, "neutral")][0 if t < sh["t0"] + 1.0 else 1][1], 0.8)
    d = ImageDraw.Draw(img, "RGBA")                # temperature chart going down
    x0, y0, x1, y1 = 150, 240, 700, 700
    d.rectangle([x0, y0, x1, y1], fill=(255, 255, 250, 245), outline=(90, 90, 100, 255), width=6)
    d.text(((x0 + x1) / 2, y0 + 50), "FEVER", font=font("Inter-Black.otf", 60), fill=(200, 52, 48, 255), anchor="mm")
    pts = [(x0 + 50 + k * 75, y0 + 130 + 230 * (k / 6) ** 0.8 + 18 * math.sin(k * 2)) for k in range(7)]
    n = max(2, int(2 + 5 * ease(u * 1.4)))
    d.line(pts[:n], fill=(46, 160, 67, 255), width=12)
    for p in pts[:n]:
        d.ellipse([p[0] - 12, p[1] - 12, p[0] + 12, p[1] + 12], fill=(46, 160, 67, 255))
    return img


def ins_vials(t, u, sh):
    img = E.grad((40, 70, 78), (22, 38, 44))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 1260, W, H], fill=(84, 64, 48, 255))
    tu = wt(10, "urine")
    for k in range(6):
        x = 150 + k * 156
        lvl = max(0.0, min(1.0, 1 - (u * 9 - k * 1.1)))
        d.rounded_rectangle([x - 50, 700, x + 50, 1250], radius=40, fill=(240, 248, 255, 70), outline=(220, 230, 240, 255), width=6)
        if lvl > 0:
            d.rounded_rectangle([x - 40, 1240 - 520 * lvl, x + 40, 1240], radius=32, fill=(240, 210, 80, 230))
        d.rectangle([x - 34, 660, x + 34, 704], fill=(180, 60, 60, 255))
    if t > tu:                                    # recycle arrows
        k = ease((t - tu) / 0.3)
        cx, cy, r = 540, 420, 150 * k
        d.arc([cx - r, cy - r, cx + r, cy + r], 200, 520 - 40 * (1 - k), fill=(120, 230, 140, 255), width=22)
        a = math.radians(520 - 40 * (1 - k))
        tx, ty = cx + r * math.cos(a), cy + r * math.sin(a)
        d.polygon([(tx + 34 * math.cos(a + 1.57), ty + 34 * math.sin(a + 1.57)), (tx - 34 * math.cos(a + 1.57), ty - 34 * math.sin(a + 1.57)),
                   (tx + 46 * math.cos(a + 3.14 + 1.57 - 1.57), ty + 46 * math.sin(a))], fill=(120, 230, 140, 255))
    return img


def ins_portrait(t, u, sh):
    img = E.grad((196, 206, 226), (140, 152, 184))
    d = ImageDraw.Draw(img, "RGBA")
    for k in range(12):
        a = k * math.pi / 6 + t * 0.1
        d.polygon([(540, 900), (540 + 1600 * math.cos(a), 900 + 1600 * math.sin(a)),
                   (540 + 1600 * math.cos(a + 0.18), 900 + 1600 * math.sin(a + 0.18))], fill=(255, 255, 255, 30))
    E.draw_actors(img, dict(actors=[("albert", "idle", 540, 560, 1460, "neutral", False)]), t, u)
    return img


INSERTS = {"dish": ins_dish, "micro": ins_micro, "calendar": ins_calendar, "bed": ins_bed, "vials": ins_vials,
           "portrait": ins_portrait}


def suitcase(d, t, u):
    d.rounded_rectangle([830, 1180, 1030, 1420], radius=20, fill=(140, 90, 50, 255), outline=(80, 50, 26, 255), width=8)
    d.arc([890, 1120, 970, 1210], 180, 360, fill=(80, 50, 26, 255), width=14)
    d.line([(830, 1300), (1030, 1300)], fill=(80, 50, 26, 255), width=6)


def dish_hands(img, t, u):
    d = ImageDraw.Draw(img, "RGBA")
    dish(d, 540, 1090, 70, t, 1.0, 1.0, seed=5)


# ------------------------------------------------------------------ shots
def shots(E):
    L, _ = E.timeline()
    hook_t = [("HE WENT ON", 250, 110), ("HOLIDAY...", 370, 126)]
    return [
        dict(i=0, name="hook", bg=("lab_bio", 0, 0), props=suitcase, title_t0=-0.3, titles=hook_t,
             actors=[("fleming", "wave", 520, 640, 1400, "happy", False)]),
        dict(i=0, name="hook_dish", insert="dish", stage="hook", t0=wt(0, "when"), title_t0=-0.3,
             titles=[("HE CAME BACK", 250, 104), ("TO THIS...", 370, 126)], q=[("???", wt(0, "killing"), 1330, 200)], punch=[wt(0, "killing")]),
        dict(i=1, name="intro", bg=("lab_bio", 0, 0), tag=("ALEXANDER FLEMING", "bacteriologist · London · 1928"),
             actors=[("fleming", "idle", 560, 620, 1420, "neutral", False)]),
        dict(i=1, name="staph", insert="micro", t0=wt(1, "he"), q=[("STAPH", wt(1, "staph"), 300, 200)]),
        dict(i=2, name="grow", insert="dish", stage="grow", mold_label=wt(2, "mold")),
        dict(i=3, name="weird", bg=("lab_bio", 0, 0), punch=[wt(3, "weird")],
             titles=[("HERE'S THE", 470, 110), ("WEIRD PART", 610, 140)],
             actors=[("fleming", "idle", 560, 700, 1400, "confused", True)]),
        dict(i=4, name="ring", insert="dish", stage="ring", label=wt(4, "gone")),
        dict(i=5, name="named", insert="dish", stage="full", q=[("PENICILLIN", wt(5, "penicillin"), 230, 150)],
             stamp=("KILLED", wt(5, "killing") + 0.1, 1330)),
        dict(i=6, name="years", insert="calendar", q=[("10 YEARS", wt(6, "10"), 300, 170)]),
        dict(i=7, name="oxford", bg=("lab_oxford", 0, 0), tag=("FLOREY & CHAIN", "University of Oxford"),
             actors=[("florey", "point", 330, 600, 1460, "happy", False), ("chain", "hold", 780, 680, 1380, "happy", True)]),
        dict(i=8, name="first", insert="bed", stage="sick", titles=[("1941", 330, 170)]),
        dict(i=8, name="albert", insert="portrait", t0=wt(8, "policeman"),
             tag=("ALBERT ALEXANDER", "police constable · the first patient")),
        dict(i=9, name="better", insert="bed", stage="better", titles=[("WITHIN A DAY", 1290, 100)]),
        dict(i=10, name="vials", insert="vials", titles=[("NOT ENOUGH", 220, 120)], q=[("RECYCLED", wt(10, "urine") + 0.1, 760, 150)]),
        dict(i=11, name="ranout", insert="bed", stage="dark"),
        dict(i=12, name="proof", insert="dish", stage="full", titles=[("IT COULD WORK", 300, 120)]),
        dict(i=12, name="nobel", bg=("lab_oxford", 0, 0), t0=wt(12, "and"),
             titles=[("NOBEL PRIZE", 420, 130), ("1945", 560, 120)],
             actors=[("florey", "idle", 200, 700, 1320, "happy", False), ("fleming", "wave", 540, 740, 1260, "happy", False),
                     ("chain", "idle", 880, 740, 1260, "happy", True)],
             after=lambda img, t, u: E.confetti(img, t, wt(12, "nobel"))),
        dict(i=13, name="end_dish", insert="dish", stage="full"),
        dict(i=13, name="end", bg=("lab_bio", 0, 0), t0=wt(13, "and"), after=dish_hands,
             actors=[("fleming", "treat", 540, 660, 1400, "happy", False)]),
    ]


def beds(L, total):
    return [("Z5", 0.0, L[3]["t0"] + 0.1, 0.24, 0.05, 0.6), ("Z4", L[3]["t0"] - 0.2, L[7]["t0"] + 0.1, 0.26, 0.5, 0.3),
            ("Z5", L[7]["t0"] - 0.1, L[10]["t0"] + 0.1, 0.22, 0.3, 0.4), ("Z4", L[10]["t0"] - 0.1, L[12]["t0"] + 0.1, 0.26, 0.3, 0.4),
            ("Z7", L[12]["t0"], L[13]["t0"] + 0.3, 0.24, 0.3, 0.8), ("Z6", L[13]["t0"] - 0.2, total + 0.8, 0.24, 0.8, 1.8)]


def sfx(ad, S, L, E, A, ALC):
    ad(A.SFX["low sting"](), 0.0, 0.5)
    ad(A.footsteps(1.4, rate=3.0), 0.6, 0.3)
    ad(A.SFX["soft shimmer"](), S["hook_dish"]["t0"] + 0.1, 0.6)
    ad(A.SFX["title hit"](), wt(0, "killing"), 0.6)
    ad(A.SFX["title hit"](), wt(1, "staph"), 0.5)
    ad(A.SFX["soft shimmer"](), wt(2, "mold"), 0.6)
    ad(A.riser(S["weird"]["t1"] - S["weird"]["t0"]), S["weird"]["t0"], 0.25)
    ad(A.SFX["title hit"](), wt(3, "weird"), 0.7)
    ad(A.SFX["soft shimmer"](), wt(4, "gone"), 0.8)
    ad(A.SFX["stamp"](), wt(5, "killing") + 0.1, 0.9)
    ad(A.SFX["title hit"](), wt(5, "penicillin"), 0.6)
    sy = S["years"]
    for k in range(10):
        ad(A.SFX["crinkle"](), sy["t0"] + (sy["t1"] - sy["t0"]) * k / 11, 0.25)
    ad(A.SFX["clock tick x2"](), sy["t0"] + 0.2, 0.4)
    ad(A.SFX["title hit"](), wt(6, "10"), 0.6)
    ad(A.SFX["title hit"](), S["first"]["t0"] + 0.05, 0.5)
    ad(ALC.blip(880, 1320), wt(9, "better"), 0.6)
    sv = S["vials"]
    for k in range(6):
        ad(ALC.blip(2400, 2200), sv["t0"] + (sv["t1"] - sv["t0"]) * (k * 1.1 + 0.6) / 9, 0.35)
    ad(A.SFX["title hit"](), wt(10, "urine") + 0.1, 0.6)
    ad(A.SFX["low sting"](), L[11]["t0"] + 0.6, 0.6)
    ad(A.SFX["heroic sting"](), wt(12, "nobel") - 0.05, 0.7)
    ad(A.SFX["soft shimmer"](), wt(12, "nobel") + 0.3, 0.6)
    ad(A.SFX["soft shimmer"](), L[13]["t1"] + 0.3, 1.0)


if __name__ == "__main__":
    E.main(sys.modules[__name__])
