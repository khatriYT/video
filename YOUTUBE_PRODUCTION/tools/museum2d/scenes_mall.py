"""Mall episode (S1E3) scene table: a list of specs per scene, one per timed part. Run with EP=mall.
Every spec follows the scene's 'shows' line in mall_scenes_v2.json (bible §10: the picture shows what is said)."""
import math
import random

import numpy as np

import cards
import envs_mall as M
import rig_mall as R
from anim import clamp, ease, ease_out
from episode import REGISTRY, SC, shots_of
from mall_common import (FX, LD, LN, char_card, choice_spec, ladle, make_shot, note, pan, rc_car)
from props import ctext

LC = cards.L_CARD


def H(x, y, k=1.1, a="idle", e="neutral", f=0, **kw):
    kw.setdefault("bag", True)
    return ("hero", x, y, k, a, e, f, kw)


def Y(x, y, k=1.1, a="idle", e="determined", f=0, **kw):       # Maya
    return ("maya", x, y, k, a, e, f, kw)


def R_(x, y, k=1.15, a="idle", e="neutral", f=0, **kw):        # Ray
    kw.setdefault("prop", "ladle")
    return ("ray", x, y, k, a, e, f, kw)


def E(x, y, k=0.95, a="idle", e="neutral", f=0, **kw):         # Leo
    return ("leo", x, y, k, a, e, f, kw)


def Z(x, y, k=1.0, a="shamble", f=-1, **kw):
    return ("zombie", x, y, k, a, "neutral", f, kw)


def S(p, cast=(), fx=(), c=None, **kw):
    d = dict(p=p, cast=list(cast), fx=list(fx), cam=c)
    d.update(kw)
    return d


PUSH = ((1.0, 960, 540), (1.07, 960, 540))
cam = lambda a, b: (a, b)        # noqa: E731
DARK = lambda f, t, u: f * 0.6   # noqa: E731


def four(y=1000, k=1.0, e="neutral", f=0, a="idle"):
    return [Y(560, y, k * 1.05, a=a, e=e if e != "neutral" else "determined", f=f or 1), H(820, y + 10, k * 1.1, a=a, e=e,
                                                                                         f=f),
            R_(1100, y, k * 1.15, a=a, e=e, f=f or -1), E(1340, y + 10, k * 0.95, a=a, e=e, f=f or -1)]


# ---------------------------------------------------------------- custom bits
def shutters(cv, t, u):
    for i, x0 in enumerate(range(80, 1900, 300)):
        k = ease(clamp((t - i * 0.25) / 0.35))
        y1 = 120 + 640 * k
        cv.paint([("rrect", x0, 120, x0 + 260, y1, 2)], "#8A8E98", LD, outline=4)
        for yy in range(130, int(y1), 22):
            cv.flat([("line", [(x0 + 4, yy), (x0 + 256, yy)], 2)], "#4A4E58", alpha=0.6)
        if 0.95 < k and (t - i * 0.25) < 0.55:
            FX["thud"](cv, 0, 0, x0 + 130, 770, 60, 110, 1.0)


def red_button(cv, t, u):
    cv.paint([("rrect", 1180, 700, 1520, 1000, 10)], "#E8E0D0", LD, outline=5)
    ctext(cv, "i", 1350, 760, 70, "#2F6FD0")
    pressed = t > 1.0
    cv.paint([("ellipse", 1440, 690, 40, 22 if pressed else 30)], "#D7263D", LD, outline=4)


def mall_1956(cv, t, u):
    cards.panel(cv, 200, 160, 1720, 880)
    for i in range(40):                       # snow outside
        r = random.Random(i)
        cv.flat([("ellipse", r.uniform(240, 1680), (r.uniform(200, 400) + t * 40) % 300 + 200, 4, 4)], "#FFFFFF")
    cv.paint([("rrect", 360, 470, 1560, 780, 6)], "#C8B8A0", LC, outline=5)
    cv.paint([("poly", [(340, 480), (960, 330), (1580, 480)])], "#BFE0F0", LC, outline=5)    # glass roof
    for x in range(420, 1520, 110):
        cv.flat([("line", [(x, 470 - (330 - 140) * (1 - abs(x - 960) / 620) * 0 - (x < 960) * 0), (960, 330)], 2)],
                "#FFFFFF", alpha=0.5)
    for i, x in enumerate(range(420, 1520, 160)):
        cv.paint([("rrect", x, 580, x + 120, 760, 4)], ("#E8A040", "#3A7AE0", "#E84A8A", "#60B050")[i % 4], LC,
                 outline=3)
    cv.paint([("rrect", 1600, 300, 1640, 700, 20)], "#FFFFFF", LC, outline=4)    # thermometer, warm inside
    k = ease(clamp(t / 1.2))
    cv.paint([("rrect", 1608, 700 - 300 * k, 1632, 700, 10)], "#D7263D", None, outline=0, flat=True)
    cv.paint([("ellipse", 1620, 710, 34, 34)], "#D7263D", LC, outline=4)


def water_fact(cv, t, u):
    cards.panel(cv, 200, 160, 1720, 880)
    cv.paint([("poly", [(560, 280), (700, 500), (700, 600), (640, 680), (480, 680), (420, 600), (420, 500)])],
             "#3FA9F5", LC, outline=6)
    cv.soft([("ellipse", 520, 520, 30, 50)], "#FFFFFF", blur=8, alpha=0.6, add=True)
    cards.calendar(cv, 900, 360, t, 3, total=3, cell=150, cols=3)
    if t > 1.0:
        cv.soft([("ellipse", 1500, 300, 70, 70)], "#FFD24A", blur=20, alpha=0.8, add=True)
        cv.paint([("ellipse", 1500, 300, 50, 50)], "#FFC83A", LC, outline=4)


def can_fact(cv, t, u):
    cards.panel(cv, 200, 160, 1720, 880)
    cv.paint([("rrect", 640, 380, 900, 740, 20)], "#A8ACB4", LC, outline=6)
    for yy in (430, 690):
        cv.flat([("line", [(650, yy), (890, yy)], 4)], "#6A6E76")
    R.person(cv, LC, 1180, 820, 1.1, "ray", expr="determined", facing=-1, day=0,
             pose=dict(armR=(-120 + 30 * math.sin(t * 9), -30), armL=(-60, -40)))
    cv.paint([("rrect", 920, 430, 1000, 470, 6)], "#6A4A2A", LC, outline=3)          # hammer
    if t > 1.5:                                                                     # the opener, decades later
        cv.paint([("poly", [(420, 300), (560, 260), (580, 290), (440, 330)])], "#C8CCD4", LC, outline=4)


def cart_fact(cv, t, u):
    cards.panel(cv, 200, 160, 1720, 880)
    k = ease(clamp((t - 0.4) / 1.0))
    x = 760
    cv.paint([("rrect", x - 140, 420, x + 140, 460, 4)], "#B08A5A", LC, outline=4)            # seat
    cv.flat([("line", [(x - 120, 460), (x - 120 + 40 * k, 760)], 8), ("line", [(x + 120, 460), (x + 120 - 40 * k,
                                                                                         760)], 8)], "#3A3E46")
    if k > 0.3:
        cv.paint([("rrect", x - 150, 480, x + 150, 620, 6)], "#C8CCD4", LC, outline=4, alpha=k)
        for wx in (-100, 100):
            cv.paint([("ellipse", x + wx, 780, 22, 22)], "#2A2A30", LC, outline=3)
    for i, px in enumerate((1200, 1400)):
        R.person(cv, LC, px, 820, 0.9, ("maya", "leo")[i], expr="sad", facing=-1, day=0)


def maze_fact(cv, t, u):
    cards.panel(cv, 200, 160, 1720, 880)
    r = random.Random(3)
    for i in range(14):
        x0, y0 = r.randrange(300, 1100, 40), r.randrange(260, 760, 40)
        if r.random() < 0.5:
            cv.flat([("line", [(x0, y0), (x0 + r.randrange(80, 300, 40), y0)], 10)], "#3A3E58")
        else:
            cv.flat([("line", [(x0, y0), (x0, y0 + r.randrange(80, 240, 40))], 10)], "#3A3E58")
    cv.flat([("rrect", 280, 240, 1140, 800, 6)], "#3A3E58", alpha=0.0)
    R.person(cv, LC, 1400, 820, 1.2, "leo", expr="shock", facing=-1, day=10)
    for sx in (-14, 14):             # spiral eyes
        cx, cy = 1400 + sx * 1.2, 520
        pts = [(cx + math.cos(a / 3 + t * 6) * a * 0.6, cy + math.sin(a / 3 + t * 6) * a * 0.6) for a in range(0, 24)]
        cv.flat([("line", pts, 2.5)], "#1E1A2A")


def tm_fact(cv, t, u):
    cards.panel(cv, 200, 160, 1720, 880)
    M.escalator(cv, LC, 420, 780, 1260, 300)
    k = ease(clamp((t - 0.6) / 0.8))
    cv.paint([("ellipse", 1340 + 60 * k, 420 + 160 * k, 70, 50)], "#E8C440", LC, outline=4)
    ctext(cv, "TM", 1340 + 60 * k, 420 + 160 * k, 48, "#1E1A2A")


def stadium_fact(cv, t, u):
    cards.panel(cv, 200, 160, 1720, 880)
    cv.paint([("rrect", 330, 260, 1590, 800, 40)], "#E8E0D0", LC, outline=6)
    for i in range(7):
        if t > 0.3 + i * 0.25:
            cx, cy = 480 + (i % 4) * 320, 400 + (i // 4) * 260
            cv.paint([("ellipse", cx, cy, 130, 90)], "#60B050", LC, outline=4)
            cv.flat([("poly", [(cx, cy - 30), (cx + 30, cy), (cx, cy + 30), (cx - 30, cy)])], "#C8A070")


def ill_fridge(cv, cx, cy):
    cv.paint([("rrect", cx - 70, cy - 110, cx + 70, cy + 110, 10)], "#D8E8F0", LC, outline=4)
    for i in range(3):
        for j in range(4):
            cv.flat([("rrect", cx - 56 + j * 30, cy - 90 + i * 66, cx - 36 + j * 30, cy - 34 + i * 66, 4)], "#3FA9F5")


def ill_bucket(cv, cx, cy):
    cv.paint([("poly", [(cx - 70, cy - 40), (cx + 70, cy - 40), (cx + 54, cy + 90), (cx - 54, cy + 90)])], "#3A7AE0",
             LC, outline=4)
    for i in range(5):
        cv.flat([("line", [(cx - 60 + i * 30, cy - 140), (cx - 66 + i * 30, cy - 90)], 4)], "#7FB4E8")


def ill_split(cv, cx, cy):
    for sx in (-60, 60):
        cv.flat([("poly", [(cx + sx, cy - 80), (cx + sx + 40 * (1 if sx > 0 else -1), cy - 20), (cx + sx, cy + 40)])],
                "#D7263D")


def ill_rc(cv, cx, cy):
    rc_car(cv, LC, cx, cy + 40, 1.6)
    note(cv, cx + 70, cy - 60, 1.2, "#2A2E3A")


def ill_run(cv, cx, cy):
    R.person(cv, LC, cx, cy + 120, 0.55, "hero", expr="determined", facing=1, day=29,
             pose=dict(armL=(60, 70), armR=(-60, -70), legL=(40, 10), legR=(-40, 10), lean=-15))


def ill_hold(cv, cx, cy):
    cv.paint([("rrect", cx - 90, cy - 100, cx + 90, cy + 100, 6)], "#6A707C", LC, outline=4)
    cv.paint([("rrect", cx - 110, cy + 10, cx + 110, cy + 60, 6)], "#8A6A4A", LC, outline=4)


ILL = {"S23": (ill_fridge, ill_bucket), "S63": (ill_split, ill_rc), "S97": (ill_run, ill_hold)}


def candle_cake(cv, t, u):
    cv.paint([("rrect", 840, 760, 1080, 840, 20)], "#E8C890", LD, outline=4)
    for i in range(6):
        cv.flat([("line", [(850 + i * 40, 770), (870 + i * 40, 830)], 4)], "#C89A4A")
    cv.paint([("rrect", 954, 700, 966, 760, 3)], "#F0F0F0", LD, outline=2)
    fl = 1 + 0.15 * math.sin(t * 17)
    cv.soft([("ellipse", 960, 690, 40, 50)], "#FFC870", blur=16, alpha=0.6, add=True)
    cv.paint([("ellipse", 960, 688, 8 * fl, 14 * fl)], "#FFD86A", None, outline=0, flat=True)


def bowls(n=4, last_small=True, tin=False):
    def f(cv, t, u):
        for i in range(n):
            x = 720 + i * 160
            s = 0.6 if (last_small and i == 2) else 1.0
            cv.paint([("ellipse", x, 800, 60, 24)], "#E8E0D0", LD, outline=4)
            cv.flat([("ellipse", x, 794, 46 * s, 14 * s)], "#E8B050")
        if tin:
            cv.paint([("rrect", 1360, 700, 1440, 800, 8)], "#E8A040", LD, outline=4)
            cv.flat([("rrect", 1360, 730, 1440, 770, 0)], "#FFFFFF", alpha=0.6)
    return f


def can_pyramid(cv, t, u):
    for row, n in enumerate((3, 2, 1)):
        for i in range(n):
            x = 900 + i * 70 + row * 35
            y = 830 - row * 70
            cv.paint([("rrect", x, y - 64, x + 60, y, 8)], "#C8402F", LD, outline=3)
            cv.flat([("rrect", x, y - 44, x + 60, y - 22, 0)], "#FFFFFF", alpha=0.6)


def map_board(circles=0, route=False):
    def f(cv, t, u):
        cards.panel(cv, 300, 160, 1620, 880, col="#F0ECE0")
        r = random.Random(2)
        for i in range(30):
            bx, by = 360 + (i % 6) * 200, 220 + (i // 6) * 125
            cv.flat([("rrect", bx, by, bx + 180, by + 110, 6)], r.choice(["#E8A0A0", "#A0C8E8", "#E8D8A0", "#A8E0B8",
                                                                         "#D0B8E8"]))
        ctext(cv, "ROOF", 1460, 240, 40, "#D7263D") if route else None
        for i in range(circles):
            x, y = ((560, 420), (1060, 600), (1300, 340))[i]
            k = ease(clamp((t - 0.3 - i * 0.4) / 0.4))
            pts = [(x + math.cos(a / 20 * 6.4) * 90, y + math.sin(a / 20 * 6.4) * 60) for a in range(int(21 * k))]
            if len(pts) > 1:
                cv.flat([("line", pts, 8)], "#D7263D")
            if k > 0.5:
                FX["crowd_front"](cv, t, u, n=3, y=y + 60, x0=x - 80, x1=x + 80, k=0.25, drift=0, seed=i)
        if route:
            k = ease(clamp(t / 1.6))
            pts = [(420, 820), (700, 700), (900, 720), (1150, 520), (1460, 280)]
            n = max(2, int(len(pts) * k + 0.999))
            cv.flat([("line", pts[:n], 12)], "#D7263D")
    return f


def ray_count(cv, t, u):
    for i in range(4):
        for j in range(8):
            cv.paint([("rrect", 1180 + j * 70, 300 + i * 150, 1220 + j * 70, 420 + i * 150, 10)], "#9FD0F0", LD,
                     outline=2.5)
    cv.paint([("rrect", 1150, 260, 1760, 900, 10)], "#D8E8F0", LD, outline=6, alpha=0.25)


def skylight_rain(cv, t, u):
    for i in range(20):
        x = (i * 97 + t * 160) % 1920
        cv.flat([("line", [(x, 100 + (i * 41) % 400), (x - 20, 160 + (i * 41) % 400)], 4)], "#D8E8F8", alpha=0.5)
    FX["rain"](cv, t, u)


def lights_off(cv, t, u):
    n = 8
    for i in range(n):
        x = 120 + i * 240
        on = t < 0.4 + i * 0.3
        if on:
            cv.soft([("ellipse", x, 120, 160, 120)], "#FFF4DC", blur=30, alpha=0.5, add=True)
    k = clamp((t - 0.4) / (0.3 * n))
    cv.flat([("rrect", -20, -20, 120 + k * 1940, 1100, 0)], "#0A0C18", alpha=0.55)


def torch_circle(cv, t, u):
    """Blackout: a torch beam sweeps a shop shutter that rattles; a tap drips in the dark (watch fix 30)."""
    cv.flat([("rrect", -20, -20, 1940, 1100, 0)], "#06070C")
    x = 400 + (t / 2.5) * 1100
    rattle = 4 * math.sin(t * 38) if 1.2 < t < 2.2 else 0.0
    for yy in range(180, 920, 24):          # shutter slats, lit only near the beam centre
        for xx in range(int(x - 300), int(x + 300), 30):
            d = abs(xx + 15 - x) / 300 + abs(yy - 540) / 520
            a = max(0.0, 1.0 - d) ** 1.4
            if a > 0.03:
                cv.flat([("line", [(xx, yy + rattle), (xx + 30, yy + rattle)], 6)], "#B8BCC6", alpha=a)
    cv.soft([("ellipse", x, 540, 240, 240)], "#FFE6A8", blur=40, alpha=0.45, add=True)
    k = (t * 0.8) % 1.0                     # drip from the dark tap at the left
    cv.flat([("rrect", 200, 160, 260, 190, 6)], "#3A3E48")
    cv.soft([("ellipse", 230, 200 + k * 680, 8, 12)], "#8AB4E8", blur=4, alpha=0.8, add=True)
    beat = max(0.0, math.sin(t * 7.5)) ** 8  # heartbeat: the frame edges pulse red
    if beat > 0.05:
        cv.soft([("rrect", -100, -100, 2020, 60, 0), ("rrect", -100, 1020, 2020, 1180, 0)], "#7A1010",
                blur=60, alpha=0.35 * beat)


def laces(cv, t, u):
    for (x0, x1) in ((660, 940), (980, 1260)):
        cv.paint([("rrect", x0, 160, x1, 1000, 4)], "#5A1E2E", LN, outline=5)
        cv.paint([("rrect", (x0 + x1) / 2 - 10 if x0 < 900 else x0 + 20, 520, ((x0 + x1) / 2 + 10) if x0 < 900 else
                   x0 + 40, 640, 6)], "#C8A040", LN, outline=3)
    k = ease(clamp(t / 1.6))
    pts = [(920, 560), (960, 540 + 30 * math.sin(t * 6)), (1000, 560)]
    cv.flat([("line", pts, 6)], "#F0F0F0")
    if k > 0.6:
        cv.flat([("ellipse", 960, 590, 18, 14)], "#F0F0F0")


def drips(cv, t, u):
    for i, x in enumerate((880, 960, 1040)):
        ph = (t * 1.1 + i * 0.37) % 1
        cv.paint([("ellipse", x, 200 + ph * 640, 7, 11)], "#BFE0FF", None, outline=0, flat=True, alpha=0.9)
        if ph > 0.9:
            cv.flat([("ellipse", x, 860, 40 * (ph - 0.9) * 10, 8)], "#BFE0FF", alpha=0.6)


def dead_phone(cv, t, u):
    a = math.sin(clamp(t / 1.5) * math.pi) * 0.6
    cx, cy = 960, 600
    w, h = 220 * math.cos(a) + 10, 420
    cv.paint([("rrect", cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 30)], "#1E1E24", LN, outline=6)
    cv.flat([("rrect", cx - w / 2 + 14, cy - h / 2 + 30, cx + w / 2 - 14, cy + h / 2 - 30, 14)], "#0A0A0E")
    cv.paint([("ellipse", cx + 20, cy + 260, 150, 80)], "#E8B894", LN, outline=5)       # hand under the phone


def sink(cv, t, u):
    if t < 1.2:      # water spluttering, then nothing
        for i in range(int(6 + 6 * math.sin(t * 20))):
            cv.paint([("ellipse", 960 + math.sin(i * 3 + t * 30) * 6, 670 + i * 6, 5, 7)], "#BFE0FF", None,
                     outline=0, flat=True)
    elif t < 1.6:
        cv.paint([("ellipse", 960, 680, 6, 9)], "#BFE0FF", None, outline=0, flat=True)


def scarf_close(cv, t, u):
    cv.flat([("rrect", -20, -20, 1940, 1100, 0)], "#2A2E40")
    cv.paint([("rrect", 300, 380, 1620, 700, 40)], "#D7263D", LN, outline=7, tex=0.18)
    for i in range(14):
        x = 1560 + (i % 2) * 20
        cv.flat([("line", [(x, 420 + i * 20), (x + 60 + 20 * math.sin(i), 410 + i * 20)], 4)], "#D7263D")
    k = ease(clamp(t / 1.5))
    for sx in (-1, 1):
        cv.paint([("ellipse", 960 + sx * (260 - 120 * k), 560, 120, 140)], "#C89A74", LN, outline=6)
    cv.paint([("ellipse", 960, 540, 70 * k + 1, 70 * k + 1)], "#B81E30", LN, outline=5)


def glass_burst(cv, t, u):
    k = ease_out(clamp(t / 0.6))
    r = random.Random(5)
    for i in range(70):
        a = r.uniform(-math.pi, 0)
        d = r.uniform(100, 900) * k
        x, y = 960 + math.cos(a) * d, 520 + math.sin(a) * d * 0.5 + k * k * 300
        s = r.uniform(8, 26)
        cv.flat([("poly", [(x, y - s), (x + s, y), (x, y + s * 0.6)])], "#DFF4FF", alpha=0.8)


def aerial(cv, t, u):
    k = 1 - 0.35 * ease(clamp(t / 4))
    cv.vgrad([(0, "#E8A0A8"), (1, "#FFC890")], 0, 1080)
    r = random.Random(9)
    for i in range(120):
        x, y = 960 + (r.uniform(-1, 1) * 1100) * k, 540 + (r.uniform(-1, 1) * 600) * k
        cv.flat([("rrect", x, y, x + 40 * k, y + 30 * k, 0)], r.choice(["#8A7A90", "#7A6A80", "#9A8A98"]))
    cv.paint([("rrect", 960 - 320 * k, 540 - 200 * k, 960 + 320 * k, 540 + 200 * k, 8)], "#A8A0A8", LD, outline=4)
    for (x0, x1) in ((-90, -50), (50, 90)):
        cv.flat([("rrect", 960 + x0 * k, 540 - 70 * k, 960 + x1 * k, 540 + 70 * k, 0)], "#E8C440")
    cv.flat([("rrect", 960 - 50 * k, 530 - 10 * k, 960 + 50 * k, 550 + 10 * k, 0)], "#E8C440")


def end_card(cv, t, u):
    cards.panel(cv, 260, 220, 1100, 760)
    cv.paint([("rrect", 300, 260, 1060, 690, 16)], "#2A2E40", None, outline=4, flat=True)
    cv.paint([("rrect", 1240, 420, 1700, 560, 40)], "#D7263D", LD, outline=5)


def title_post(f, t, u):
    k = ease(t / 0.6)
    g = f.mean(axis=2, keepdims=True)
    return (f * (1 - k) + (g * 0.8 + np.array([0.06, 0.05, 0.08], np.float32)) * k) * (1 - 0.35 * k)


def mirror_flash(cv, t, u):
    cv.paint([("rrect", 1250, 700, 1400, 900, 10)], "#C8E0F0", LD, outline=5)
    if int(t * 3) % 2 == 0:
        cv.soft([("ellipse", 1325, 760, 70, 70)], "#FFFFFF", blur=16, alpha=0.8, add=True)
        cv.flat([("line", [(1325, 760), (1800, 80)], 14)], "#FFFFF0", alpha=0.5)


def h_paint(cv, t, u):
    cv.flat([("line", [(860, 1000), (860, 1000 - 200 * ease(clamp(t / 2)))], 30)], "#E8C440")


def push_car(cv, t, u):
    x = 1100 + t * 60
    s = 1.2
    cv.paint([("rrect", x - 150 * s, 880 - 70 * s, x + 150 * s, 880, 20 * s),
              ("rrect", x - 90 * s, 880 - 120 * s, x + 80 * s, 880 - 60 * s, 18 * s)], "#6A7A5A", LN, outline=4)
    for wx in (-95, 95):
        cv.paint([("ellipse", x + wx * s, 880, 30 * s, 30 * s)], "#141418", LN, outline=3)


def car_flash(cv, t, u):
    push_car(cv, 2.0, u)
    if int(t * 4) % 2 == 0:
        for sx in (-1, 1):
            cv.soft([("ellipse", 1220 + sx * 170, 830, 80, 50)], "#FFB040", blur=18, alpha=0.9, add=True)


def bucket_brim(cv, t, u):
    for i in range(int(t * 4) % 3 + 1):
        cv.flat([("ellipse", 560 + i * 40, 930, 30 + i * 20, 8)], "#FFFFFF", alpha=0.4)


# ---------------------------------------------------------------- the table
G0 = [FX["shoppers"]]
T = {}
def glass_over(cv, t, u):
    """Reverse shot through the cracked entrance glass: tint, full crack, dark palms on the glass (hook v2)."""
    cv.flat([("rrect", -20, -20, 1940, 1100, 0)], "#2A4A5A", alpha=0.18)
    FX["crack"](cv, t, u, 900, 380, 1.0, 1.9)
    for (x, y, a) in ((150, 260, -0.3), (320, 180, 0.2), (1690, 440, 0.25), (1830, 600, -0.2), (90, 620, 0.1)):
        col = "#22302A"
        prims = [("ellipse", x, y, 60, 72)] + [("capsule", (x + (f - 1.5) * 26, y - 50),
                                                       (x + (f - 1.5) * 34 + a * 40, y - 125), 11, 9) for f in range(4)]
        cv.paint(prims, col, None, outline=4, flat=True, alpha=0.92, outline_col="#8AAA9A")
        cv.soft([("ellipse", x, y, 80, 90)], "#C8D8D0", blur=14, alpha=0.08)


T["S01"] = [S("black", custom=lambda cv, t, u: FX["glass_wall"](cv, t, u), c=cam((1.0, 960, 540), (1.07, 960, 520))),
            S("entr_n22", cast=[Y(380, 1080, 1.55, back=True, prop="torch"), H(760, 1090, 1.7, back=True),
                                R_(1180, 1080, 1.65, back=True), E(1540, 1090, 1.4, back=True)],
              c=cam((1.12, 960, 560), (1.0, 960, 540)))]
T["S02"] = [S("black", custom=lambda cv, t, u: FX["glass_wall"](cv, t, u, crack=(980, 400, -1, 1.7), sway=1.6),
              twos=False, shake=2, c=cam((1.08, 980, 460), (1.16, 980, 440))),
            S("atrium_n22", cast=[Y(500, 1060, 1.45, e="fear", f=1, prop="torch"), H(820, 1075, 1.6, e="fear"),
                                  R_(1160, 1060, 1.55, e="fear", f=-1), E(1460, 1075, 1.25, e="fear", f=-1)],
              late=glass_over, c=cam((1.0, 960, 560), (1.07, 960, 580)))]
T["S03"] = [S("entr_n22", cast=[Y(560, 1010, 1.15, e="fear", f=1, prop="torch"), H(820, 1020, 1.25, e="fear", f=1),
                                R_(1120, 1010, 1.25, e="fear", f=1), E(1360, 1020, 1.0, e="fear", f=-1)],
              c=cam((1.0, 960, 540), (1.08, 960, 560))),
            S("entr_n22", cast=[H(960, 1040, 1.6, e="determined", f=1)], c=cam((1.15, 960, 600), (1.22, 960, 600)))]
T["S04"] = [S("atrium_0", fx=[("shoppers", dict(n=8))], cast=[H(300, 1010, 1.15, a="walk", f=1, dx=90, e="happy")],
              c=cam((1.0, 900, 540), (1.06, 1100, 540)))]
T["S05"] = [S("atrium_0", cast=[H(820, 1010, 1.2, e="neutral", f=1), E(560, 1010, 0.95, f=1), R_(1060, 1010, 1.1,
                                                                                                   f=1, prop=None)],
              c=PUSH),
            S("atrium_0", cast=[H(820, 1010, 1.25, e="neutral", f=1, look=(1, -1))], c=cam((1.15, 900, 600),
                                                                                           (1.2, 900, 600))),
            S("atrium_0", cast=[Z(1300, 920, 0.9, a="idle", lean=-30, head=-25), H(500, 1010, 1.2, e="shock", f=1)],
              c=cam((1.05, 1100, 540), (1.12, 1200, 540)), shake=3)]
T["S06"] = [S("atrium_0", cast=[Z(1100, 980, 1.2, a="shamble", f=-1, head=18), H(420, 1010, 1.2, e="fear", f=1)],
              c=cam((1.05, 900, 560), (1.12, 950, 560))),
            S("atrium_0", cast=[Z(960, 1000, 1.5, a="shamble", f=-1, head=22)], c=cam((1.2, 960, 600), (1.3, 960, 640)))]
T["S07"] = [S("atrium_0", cast=[Y(400, 1010, 1.15, a="run", f=1, dx=260, e="determined")], custom=red_button,
              c=cam((1.0, 800, 540), (1.08, 1000, 560))),
            S("atrium_0", custom=red_button, cast=[Y(1240, 1010, 1.3, f=1, armR=(140, -30), e="determined")],
              c=cam((1.25, 1300, 760), (1.32, 1330, 760)))]
T["S08"] = [S("atrium_0", custom=shutters, twos=False, shake=3),
            S("entr_d0", cast=[H(820, 1010, 1.2, e="shock", f=1), Y(560, 1010, 1.1, f=1)], custom=None, shake=2)]
T["S09"] = [S("food_6", soft=(400, 200, 1500, 820), custom=char_card("ray", "", []), cast=[R_(520, 960, 1.5, f=1)]),
            S("food_6", soft=(400, 200, 1500, 820), custom=char_card("leo", "", []),
              cast=[E(520, 960, 1.35, f=1, prop="board")])]
T["S10"] = [S("entr_d0", fx=[("crowd_front", dict(n=7, y=760, k=0.55, drift=-20, x0=300, x1=1600))], c=PUSH),
            S("entr_d0", fx=[("crowd_front", dict(n=8, y=780, k=0.65, drift=-30, x0=200, x1=1700))],
              cast=[H(800, 1020, 1.25, e="fear", f=1, back=True)], c=cam((1.05, 960, 600), (1.12, 960, 600)))]
T["S11"] = [S("atrium_n0", fx=[("phone", dict(lines=("", ), x=960, y=860, s=0.7))], c=cam((1.2, 960, 800), (1.3, 960, 800)),
              no_text=("DAY 30",)),
            S("card", fx=[("phone", dict(lines=("EMERGENCY ALERT", "DAY 30", "ROOFTOPS"), s=1.4))], no_text=("DAY 30",))]
T["S12"] = [S("card", custom=mall_1956, stamp_x=520, stamp_y=330)] * 2 + \
           [S("card", custom=mall_1956, c=cam((1.1, 960, 560), (1.16, 960, 560)))] * 2
T["S13"] = [S("atrium_n0", c=PUSH), S("entr_n0", cast=four(1010, 1.05, "fear"), c=PUSH)]
T["S14"] = [S("sec_1", cast=[Y(700, 1010, 1.15, a="sit", f=1, e="determined"), H(1200, 1010, 1.2, f=-1)], c=PUSH),
            S("sec_1", cast=[Y(900, 1010, 1.25, a="sit", f=1, look=(1, -1))], c=cam((1.15, 960, 400), (1.22, 960, 380)))]
T["S15"] = [S("sec_1", c=cam((1.45, 980, 300), (1.55, 980, 300))),
            S("sec_1", c=cam((1.6, 760, 260), (1.7, 760, 260)), texts=[])]
T["S16"] = [S("sec_1", c=cam((1.6, 1180, 400), (1.7, 1180, 400))), S("sec_1", c=cam((1.6, 1380, 400), (1.7, 1380, 400)))]
T["S17"] = [S("sec_1", cast=[Y(520, 1010, 1.3, f=1, armR=(150, 40), e="determined")], c=cam((1.15, 400, 420),
                                                                                           (1.2, 380, 420)),
              no_text=("ROOF",)),
            S("sec_1", c=cam((1.6, 280, 280), (1.7, 280, 280)), no_text=("ROOF",))]
T["S18"] = [S("atrium_n1", cast=[E(900, 960, 0.95, a="sit", e="sad", f=1)], c=PUSH),
            S("atrium_n1", cast=[E(900, 960, 1.0, a="sit", e="lonely", f=1), R_(1180, 1010, 1.2, f=-1, e="happy",
                                                                                   armL=(-110, -20))]),
            S("atrium_n1", cast=[E(900, 960, 1.1, a="sit", e="happy", f=1)], c=cam((1.2, 900, 700), (1.26, 900, 700)))]
T["S19"] = [S("wash", custom=sink, c=cam((1.3, 960, 620), (1.36, 960, 640))),
            S("wash", cast=[H(960, 1100, 1.7, e="fear", f=0, back=True)])]
T["S20"] = [S("card", custom=water_fact)] * 3
T["S21"] = [S("food_6", custom=ray_count, cast=[R_(900, 1010, 1.25, f=1, prop=None, e="determined")], no_text=()),
            S("food_6", custom=ray_count, c=cam((1.25, 1400, 560), (1.3, 1400, 560)))]
T["S22"] = [S("atrium_n1", custom=skylight_rain, c=cam((1.3, 960, 200), (1.38, 960, 160))),
            S("roof_rain", cast=[E(1100, 1010, 1.25, f=-1, e="determined", armR=(165, -35))], c=PUSH)]
T["S24"] = [S("roof_day", cast=[H(360, 1010, 1.2, e="happy", f=1), Y(160, 1010, 1.15, f=1)], c=cam((1.0, 960, 540),
                                                                                                 (1.06, 1000, 540))),
            S("roof_day", c=cam((1.0, 960, 450), (1.05, 960, 430)))]
T["S25"] = [S("roof_buckets", cast=[R_(900, 1010, 1.2, f=-1, prop=None), H(1200, 1010, 1.2, f=-1)], c=PUSH),
            S("roof_rain", c=cam((1.2, 500, 800), (1.26, 520, 800)))]
T["S26"] = [S("roof_dawn_b", custom=bucket_brim, c=cam((1.25, 560, 860), (1.3, 560, 860))),
            S("roof_dawn_b", cast=[H(1000, 1010, 1.4, e="happy", f=-1)], c=PUSH)]
T["S27"] = [S("roof_day", c=cam((1.25, 960, 420), (1.35, 960, 420)),
              fx=[("crowd_front", dict(n=14, y=500, k=0.15, drift=-4, x0=60, x1=1860))]),
            S("roof_day", cast=[H(960, 1050, 1.5, back=True, e="fear")], c=cam((1.0, 960, 540), (1.05, 960, 540)))]
T["S28"] = [S("sec_4", c=PUSH), S("sec_4", cast=[E(1500, 980, 0.95, a="lie", e="happy", f=1)]),
            S("sec_4", cast=four(1010, 1.0, "happy"))]
T["S29"] = [S("sec_4", cast=[Y(1500, 1010, 1.2, f=1, armR=(140, 20))], c=cam((1.15, 1500, 560), (1.2, 1500, 560)),
              no_text=("IIII",)),
            S("sec_4", soft=(0, 0, 1920, 1080), late=lambda cv, t, u: M.tally_board(cv, LD, 960, 980, 4, 3.0),
              c=cam((1.0, 960, 540), (1.05, 960, 520)), no_text=("IIII",))]
T["S30"] = [S("mkt_5", cast=[H(820, 1010, 1.25, e="happy", f=1), R_(1100, 1010, 1.3, f=-1, prop=None)], c=PUSH),
            S("mkt_5", c=cam((1.2, 400, 500), (1.26, 380, 500)))]
T["S31"] = [S("cor_d5", fx=[("crowd_front", dict(n=3, y=640, k=0.45, drift=-6, x0=180, x1=420, facing=1))], c=PUSH),
            S("cor_d5", fx=[("crowd_front", dict(n=3, y=640, k=0.45, drift=-6, x0=180, x1=420, facing=1))],
              cast=[H(1100, 1020, 1.3, e="fear", f=-1)], c=cam((1.05, 800, 560), (1.1, 760, 560))),
            S("cor_d5", cast=[H(1100, 1020, 1.4, e="fear", f=1, a="creep", dx=60)])]
T["S32"] = [S("card", custom=can_fact)] * 2 + [S("card", custom=can_fact, c=cam((1.1, 760, 560), (1.16, 760, 560)))] * 2
T["S33"] = [S("food_6", cast=[R_(900, 1010, 1.3, f=1, prop=None, e="determined", armR=(120, -30))],
              custom=lambda cv, t, u: cv.paint([("rrect", 1020, 820, 1100, 920, 8)], "#E8A040", LD, outline=4)),
            S("food_6", cast=[R_(900, 1010, 1.3, f=1, prop=None, e="shock")],
              custom=lambda cv, t, u: (cv.paint([("rrect", 1020, 820, 1100, 920, 8)], "#E8A040", LD, outline=4),
                                       [cv.paint([("ellipse", 1060 + i * 30 * t, 800 - i * 50 * t + 80 * t * t, 9, 9)],
                                                 "#FFC060", None, outline=0, flat=True) for i in range(6)]),
              c=cam((1.2, 980, 700), (1.25, 980, 700))),
            S("food_6", cast=[R_(900, 1010, 1.3, f=1, prop=None, e="happy"), H(1200, 1010, 1.2, f=-1, e="happy")])]
T["S34"] = [S("food_6", cast=[R_(700, 1010, 1.25, f=1, e="happy"), E(1100, 960, 0.95, a="sit", f=-1),
                              H(1320, 960, 1.15, a="sit", f=-1)], fx=[("dust", dict(box=(600, 600, 900, 900), col="#FFFFFF"))]),
            S("food_6", cast=[R_(900, 1010, 1.4, f=1, e="happy")], c=cam((1.2, 900, 640), (1.26, 900, 640)))]
T["S35"] = [S("food_6", cast=four(1000, 1.0, "happy"), c=PUSH),
            S("food_6", cast=four(1000, 1.0, "happy"), c=cam((1.15, 960, 640), (1.2, 960, 640)))]
T["S36"] = [S("entr_n7", fx=[("thud", dict(x=960, y=500, period=0.8))], shake=3),
            S("entr_n7", cast=[H(820, 1020, 1.25, e="fear", f=1, back=True), Y(560, 1010, 1.15, f=1, back=True)])]
T["S37"] = [S("mkt_5", cast=[E(900, 1010, 1.0, e="happy", f=1)], c=cam((1.1, 1300, 760), (1.18, 1300, 760))),
            S("mkt_5", cast=[H(700, 1010, 1.2, e="determined", f=1)], c=PUSH)]
T["S38"] = [S("card", custom=cart_fact)] * 3
T["S39"] = [S("entr_n8", cast=[H(700, 1020, 1.2, e="determined", f=1), Y(1100, 1010, 1.15, f=-1)], c=PUSH),
            S("entr_n8", c=cam((1.2, 960, 800), (1.26, 960, 800)))]
T["S40"] = [S("entr_n8", cast=[E(400, 1020, 1.0, a="walk", f=1, dx=120, e="happy")],
              late=lambda cv, t, u: M.mannequin(cv, LN, 440 + 120 * t, 980, 0.9, 30)),
            S("entr_n8", late=lambda cv, t, u: M.mannequin(cv, LN, 960, 980, 1.0, 0), cast=[E(1200, 1020, 1.0, f=-1,
                                                                                               e="happy")])]
T["S41"] = [S("entr_n9", fx=[("thud", dict(x=960, y=500, period=0.9))], cast=four(1010, 1.0, "fear", f=1), c=PUSH)]
T["S42"] = [S("sec_9", cast=[Y(800, 1010, 1.3, f=1, armR=(140, -40))], c=PUSH),
            S("sec_9", c=cam((1.3, 1660, 520), (1.36, 1660, 520))),
            S("sec_9", cast=four(1010, 1.0, "determined"))]
T["S43"] = [S("sec_10", c=cam((1.2, 600, 900), (1.26, 600, 900))),
            S("sec_10", cast=[H(960, 1010, 1.3, e="fear", f=0)], c=PUSH)]
T["S44"] = [S("cor_10", cast=[E(960, 1000, 1.1, a="walk", e="fear", f=0)], c=PUSH),
            S("cor_10", cast=[E(960, 1000, 1.3, e="fear", f=1, head=20)], c=cam((1.1, 960, 600), (1.16, 960, 600)))]
T["S45"] = [S("card", custom=maze_fact)] * 2 + [S("card", custom=maze_fact, c=cam((1.1, 1300, 540), (1.16, 1300, 540)))] * 2
T["S46"] = [S("cor_10", cast=[H(600, 1010, 1.2, a="walk", f=1, dx=40, e="happy"), E(400, 1000, 1.0, a="walk", f=1, dx=40)],
              c=PUSH), S("cor_10", c=cam((1.3, 960, 900), (1.36, 960, 880)))]
T["S47"] = [S("sec_10", c=cam((1.6, 1380, 400), (1.75, 1380, 400))), S("cinema3", cast=[Z(960, 760, 0.6, a="idle", back=True)],
                                                                        c=cam((1.2, 960, 600), (1.3, 960, 640)))]
T["S48"] = [S("atrium_n12", custom=lights_off, twos=False), S("atrium_n12", cast=four(1010, 1.0, "fear"))]
T["S49"] = [S("atrium_n12", c=cam((1.2, 1300, 540), (1.28, 1300, 520))),
            S("atrium_n12", cast=[H(960, 1020, 1.3, e="fear", f=1, prop="torch")])]
T["S50"] = [S("black", custom=torch_circle, twos=False), S("black", custom=torch_circle, c=cam((1.1, 960, 540), (1.2, 960, 540)))]
T["S51"] = [S("card", custom=tm_fact)] * 3
T["S52"] = [S("cor_n12", cast=[H(800, 1010, 1.2, a="walk", f=1, prop="torch"), Y(1100, 1010, 1.15, a="walk", f=1)]),
            S("cor_n12", c=cam((1.3, 960, 820), (1.36, 960, 800))),
            S("cor_n12", cast=[E(960, 1010, 1.1, e="happy", f=0)])]
T["S53"] = [S("cinema", cast=[H(600, 1010, 1.2, e="fear", f=1, prop="torch", a="creep", dx=40)], c=PUSH)]
T["S54"] = [S("cinema3", cast=[Z(960, 760, 0.6, a="idle", back=True)], c=cam((1.0, 960, 540), (1.06, 960, 560))),
            S("cinema3", cast=[Z(960, 760, 0.7, a="idle", back=True)], c=cam((1.3, 960, 600), (1.4, 960, 620))),
            S("cinema3", cast=[H(700, 1060, 1.4, e="fear", f=1, prop="torch")], c=PUSH)]
T["S55"] = [S("cinema", cast=[H(1180, 1010, 1.3, e="fear", f=1, armR=(150, -10), armL=(140, 10))], c=PUSH),
            S("black", custom=laces, c=cam((1.15, 960, 560), (1.2, 960, 560)))]
T["S56"] = [S("atrium_n14", custom=drips, c=PUSH), S("atrium_n14", custom=drips, c=cam((1.3, 960, 700), (1.36, 960, 700)))]
T["S57"] = [S("atrium_n14", cast=[R_(900, 960, 1.15, a="sit", e="sad", f=1)], custom=drips),
            S("atrium_n14", cast=[R_(900, 960, 1.25, a="sit", e="sad", f=1)], c=cam((1.2, 900, 700), (1.26, 900, 700))),
            S("atrium_n14", cast=[R_(900, 960, 1.15, a="sit", e="sad", f=1), H(1200, 1010, 1.2, f=-1, e="sad")])]
T["S58"] = [S("sec_15", cast=[H(960, 1010, 1.3, a="sit", e="sad", f=0, back=True)], c=PUSH),
            S("sec_15", cast=[H(960, 1010, 1.4, a="sit", e="lonely", f=-1)], c=cam((1.2, 960, 700), (1.26, 960, 700)))]
T["S59"] = [S("black", custom=dead_phone, c=cam((1.1, 960, 560), (1.16, 960, 560)))]
T["S60"] = [S("food_16", custom=can_pyramid, cast=[R_(640, 1010, 1.25, e="sad", f=1, prop=None),
                                                  H(1300, 1010, 1.2, e="determined", f=-1, armL=(-120, -10))]),
            S("food_16", custom=can_pyramid, c=cam((1.3, 960, 760), (1.36, 960, 760)))]
T["S61"] = [S("card", custom=map_board(3)), S("card", custom=map_board(3), c=cam((1.1, 960, 540), (1.16, 960, 540)))]
T["S62"] = [S("toy", cast=[E(800, 1010, 1.15, e="happy", f=1, prop="rc", armR=(140, -40))], c=PUSH),
            S("toy", c=cam((1.3, 1200, 460), (1.36, 1200, 460)))]
T["S64"] = [S("svc", late=lambda cv, t, u: [rc_car(cv, LN, 600 + 260 * t + i * 160, 1000 - i * 60, 1.2 - i * 0.25,
                                                   ("#E84A4A", "#3AB0E0", "#F0D040")[i]) or
                                            note(cv, 640 + 260 * t + i * 160, 900 - i * 60 - 20 * math.sin(t * 6))
                                            for i in range(3)]),
            S("svc", late=lambda cv, t, u: [rc_car(cv, LN, 960 + 100 * t, 820, 0.6), note(cv, 1000 + 100 * t, 760)],
              c=cam((1.2, 960, 700), (1.26, 960, 700)))]
T["S65"] = [S("svc", fx=[("crowd_front", dict(n=5, y=960, k=0.8, drift=60, facing=1, x0=200, x1=1100))]),
            S("svc", cast=[H(220, 900, 1.0, a="creep", f=-1, e="fear"), Y(380, 900, 1.0, a="creep", f=-1, e="fear")],
              c=cam((1.15, 400, 640), (1.2, 380, 640)))]
T["S66"] = [S("mkt_17", cast=[H(960, 1010, 1.3, e="happy", f=1, bag=True)], no_text=()),
            S("mkt_17", c=cam((1.2, 600, 520), (1.26, 600, 520)), texts=[])]
T["S67"] = [S("atrium_n17", late=lambda cv, t, u: rc_car(cv, LN, 900, 1000, 1.0)),
            S("atrium_n17", fx=[("crowd_front", dict(n=6, y=940, k=0.85, drift=-20, x0=900, x1=1800))],
              cast=[H(400, 1010, 1.25, e="fear", f=1)], shake=2),
            S("atrium_n17", cast=[H(700, 1010, 1.4, e="shock", f=1)], c=cam((1.2, 700, 640), (1.28, 700, 640)))]
T["S68"] = [S("atrium_n17", cast=[E(500, 980, 1.0, a="run", e="determined", f=1, dx=300, prop="pan")],
              fx=[("crowd_front", dict(n=6, y=960, k=0.8, drift=200, facing=1, x0=-400, x1=500))]),
            S("atrium_n17", cast=[E(960, 980, 1.1, a="run", e="happy", f=1, prop="pan")], c=cam((1.15, 960, 640),
                                                                                                 (1.2, 960, 640))),
            S("atrium_n17", fx=[("crowd_front", dict(n=8, y=960, k=0.7, drift=160, facing=1, x0=0, x1=1200))])]
T["S69"] = [S("food_18", custom=candle_cake, cast=four(1010, 1.0, "happy"), c=PUSH),
            S("food_18", custom=candle_cake, c=cam((1.4, 960, 720), (1.46, 960, 720)))]
T["S70"] = [S("food_18", custom=candle_cake, cast=[E(960, 1010, 1.3, e="shock", f=0)], c=PUSH),
            S("food_18", custom=candle_cake, cast=four(1010, 1.0, "happy"),
              late=lambda cv, t, u: [note(cv, 600 + i * 260, 500 - 20 * math.sin(t * 4 + i)) for i in range(4)])]
T["S71"] = [S("entr_n19", fx=[("crack", dict(x=960, y=440, grow=-1))], c=PUSH)]
T["S72"] = [S("entr_n19", fx=[("crack", dict(x=960, y=440, grow=1.0)), ("torch", dict(x=600, y=900, ang=-40,
                                                                                    sweep=6))]),
            S("entr_n19", fx=[("crack", dict(x=960, y=440, grow=1.0))], c=cam((1.25, 960, 460), (1.32, 960, 460)))]
T["S73"] = [S("black", custom=lambda cv, t, u: FX["crack"](cv, t, u, 960, 540, -1, 2.6), twos=False),
            S("black", custom=lambda cv, t, u: FX["crack"](cv, t, u, 960, 540, 1.0, 3.0), shake=2)]
T["S74"] = [S("entr_n20", cast=[H(600, 1020, 1.2, a="walk", f=1, dx=50, e="exhausted", armL=(90, -20), armR=(90, 20)),
                                Y(900, 1010, 1.15, a="walk", f=1, dx=50, e="determined", armL=(90, -20), armR=(90, 20))],
              late=lambda cv, t, u: cv.paint([("rrect", 640 + 50 * t, 820, 880 + 50 * t, 900, 4)], "#9AA0AA", LN,
                                             outline=4))]
T["S75"] = [S("entr_n20", late=lambda cv, t, u: M.mannequin(cv, LN, 1600, 980, 1.0)),
            S("entr_n20", cast=[E(1200, 1020, 1.0, e="happy", f=-1)])]
T["S76"] = [S("roof_h", cast=[Y(760, 1000, 1.15, f=1, e="determined", armR=(170, 60))], custom=h_paint),
            S("roof_h", c=cam((1.0, 960, 540), (1.08, 960, 600))),
            S("roof_h", cast=[Y(1100, 1000, 1.2, f=-1, e="happy")])]
T["S77"] = [S("roof_h", cast=[E(1180, 1000, 1.1, f=1, e="determined", armR=(160, -40), armL=(160, 30))],
              late=mirror_flash),
            S("roof_h", cast=[E(1500, 1010, 1.25, f=0, back=True, armR=(170, 40))],
              late=lambda cv, t, u: (int(t * 3) % 2 == 0) and cv.soft([("ellipse", 1580, 640, 60, 60)], "#FFFFFF",
                                                                    blur=16, alpha=0.8, add=True),
              c=cam((1.1, 1300, 520), (1.16, 1300, 500)))]
T["S78"] = [S("entr_n22", fx=[("glass_faces", {}), ("crack", dict(x=980, y=420, grow=0.7))]),
            S("entr_n22", fx=[("glass_faces", dict(y=560, k=1.1)), ("crack", dict(x=980, y=420, grow=0.8))],
              c=cam((1.1, 960, 520), (1.16, 960, 520)))]
T["S79"] = [S("entr_n22", cast=[Y(960, 1060, 1.7, e="determined", f=1, prop="torch")]),
            S("sec_24", cast=[E(800, 1060, 1.5, e="determined", f=1), R_(1200, 1060, 1.6, e="sad", f=-1)])]
T["S80"] = [S("entr_d22", fx=[("crack", dict(x=980, y=420, grow=0.85))], c=PUSH),
            S("entr_d22", cast=four(1010, 1.0, "exhausted"), fx=[("crack", dict(x=980, y=420, grow=0.85))])]
T["S81"] = [S("cor_n23", cast=[H(800, 1010, 1.2, e="determined", f=1), Y(1100, 1010, 1.15, f=-1)],
              late=lambda cv, t, u: (cards.panel(cv, 880, 600, 1060, 760, col="#F0ECE0"))),
            S("card", custom=map_board(0, True))]
T["S82"] = [S("card", custom=stadium_fact)] * 2
T["S83"] = [S("cor_n23", fx=[("torch", dict(x=960, y=820, ang=-90, length=300, s=0.5, sweep=10))],
              c=cam((1.0, 960, 540), (1.04, 960, 540))),
            S("cor_n23", cast=[H(960, 900, 0.6, a="walk", f=0, prop="torch")])]
T["S84"] = [S("food_24", custom=bowls(4, True), cast=[R_(1420, 1010, 1.3, f=-1, e="sad")], c=PUSH),
            S("food_24", custom=bowls(4, True), c=cam((1.3, 960, 800), (1.36, 960, 800)))]
T["S85"] = [S("sec_24", cast=[E(960, 980, 1.2, a="lie", e="happy", f=1)],
              late=lambda cv, t, u: M.torch_prop(cv, LN, 1000, 940, -30, 1.0, True, 300), c=PUSH),
            S("sec_24", cast=[E(960, 980, 1.4, a="lie", e="happy", f=1)], c=cam((1.25, 960, 860), (1.3, 960, 860)))]
T["S86"] = [S("card", custom=map_board(0, True)), S("card", custom=map_board(0, True), c=cam((1.1, 960, 540), (1.16, 960, 540)))]
T["S87"] = [S("ramp_n", cast=[H(560, 1030, 1.0, f=1, e="fear", prop="torch"), E(380, 1030, 0.9, f=1, e="fear")],
              c=PUSH), S("ramp_n", cast=[H(960, 1020, 1.3, e="fear", f=0, back=True, prop="torch")])]
T["S88"] = [S("ramp_n", custom=push_car, cast=[H(800, 1020, 1.2, a="walk", f=1, e="exhausted", lean=-20, armL=(90, -10),
                                                 armR=(90, 10)), E(620, 1020, 1.0, a="walk", f=1, lean=-20)]),
            S("ramp_n", custom=push_car, c=cam((1.15, 1100, 760), (1.2, 1150, 760)))]
T["S89"] = [S("ramp_n", custom=car_flash, shake=2),
            S("ramp_n", custom=car_flash, cast=[H(700, 1040, 1.2, a="lie", e="fear", f=1), E(460, 1040, 1.0, a="lie",
                                                                                            e="fear", f=1)]),
            S("ramp_n", custom=car_flash, fx=[("crowd_front", dict(n=4, y=960, k=0.7, drift=40, facing=1, x0=900,
                                                                    x1=1600))])]
T["S90"] = [S("black", custom=scarf_close), S("black", custom=scarf_close, c=cam((1.15, 960, 540), (1.2, 960, 540)))]
T["S91"] = [S("cor_n23", cast=[H(700, 1010, 1.2, a="run", f=1, dx=120, e="determined"), Y(460, 1010, 1.15, a="run", f=1,
                                                                                         dx=120),
                               E(950, 1010, 1.0, a="run", f=1, dx=120), R_(250, 1010, 1.2, a="run", f=1, dx=100,
                                                                         prop=None)],
              late=lambda cv, t, u: FX["hud_timer"](cv, t, u, ("6:00", "4:10")), texts=[]),
            S("cor_n23", cast=four(1010, 1.0, "happy"), late=lambda cv, t, u: FX["hud_timer"](cv, 5, u, ("3:05",)),
              no_text=("3:05",))]
T["S92"] = [S("cor_n23", cast=[E(800, 1010, 1.05, e="determined", f=1, armR=(120, 20)),
                               R_(1100, 1010, 1.25, e="exhausted", f=-1, prop=None, bag=True)]),
            S("cor_n23", cast=[R_(1000, 1010, 1.4, e="happy", f=-1, prop=None)], c=cam((1.15, 1000, 640),
                                                                                         (1.2, 1000, 640)))]
T["S93"] = [S("entr_n29", c=PUSH), S("entr_n29", fx=[("thud", dict(x=960, y=500, period=0.6))], shake=3)]
T["S94"] = [S("food_n29", custom=bowls(4, False, True), cast=four(1010, 1.0, "sad")),
            S("food_n29", custom=bowls(4, False, True), c=cam((1.3, 1200, 780), (1.36, 1200, 780)))]
T["S95"] = [S("entr_n29", custom=glass_burst, twos=False, shake=8)]
T["S96"] = [S("atrium_n29", fx=[("crowd_front", dict(n=8, y=960, k=0.85, drift=-30, x0=700, x1=1900))], shake=2),
            S("atrium_n29", fx=[("crowd_front", dict(n=6, y=980, k=1.0, drift=-40, x0=900, x1=1900))],
              cast=[H(400, 1020, 1.3, e="fear", f=1)])]
T["S98"] = [S("sec_30", cast=four(1010, 1.0, "fear"),
              late=lambda cv, t, u: FX["thud"](cv, t, u, 1840, 500, 80, 140, 0.7)),
            S("sec_30", cast=[Y(700, 1060, 1.6, e="fear", f=1, prop="torch"), H(1100, 1060, 1.6, e="fear", f=-1)])]
T["S99"] = [S("sec_30", cast=[H(960, 1150, 2.2, e="determined", f=0, look=(0, -1))], c=cam((1.0, 960, 500), (1.06, 960, 480))),
            S("sec_30", cast=[H(960, 1150, 2.4, e="determined", f=0, look=(0, -1))],
              fx=[("thud", dict(x=960, y=120, r0=60, r1=120, period=0.9))])]
T["S100"] = [S("atrium_n30", cast=[E(500, 980, 1.0, a="run", f=1, dx=300, e="determined", prop="pan")],
               fx=[("crowd_front", dict(n=6, y=960, k=0.8, drift=220, facing=1, x0=-500, x1=500))]),
             S("cor_n23", cast=[H(700, 1010, 1.2, a="run", f=-1, dx=-150), Y(950, 1010, 1.15, a="run", f=-1, dx=-150),
                                R_(1200, 1010, 1.2, a="run", f=-1, dx=-140, prop=None)]),
             S("cor_n23", cast=[H(960, 1010, 1.4, a="run", f=-1, e="determined")], c=cam((1.15, 960, 640), (1.2, 960, 640)))]
T["S101"] = [S("ramp_dawn", cast=[H(820, 1030, 1.2, a="run", f=0, back=True), Y(1060, 1020, 1.15, a="run", f=0, back=True),
                                  R_(620, 1040, 1.25, a="run", f=0, back=True, prop=None)]),
             S("ramp_dawn", c=cam((1.2, 1500, 400), (1.3, 1500, 380)))]
T["S102"] = [S("roof_heli", cast=[H(400, 1030, 1.3, a="run", f=1, dx=80, e="happy"), Y(220, 1030, 1.2, a="run", f=1, dx=80)]),
             S("roof_heli", cast=[H(700, 1040, 1.5, e="fear", f=-1, head=20)], c=cam((1.15, 700, 640), (1.2, 700, 640)))]
T["S103"] = [S("roof_heli", cast=[E(160, 1030, 1.1, a="run", f=1, dx=400, e="happy", prop="board")]),
             S("roof_heli", cast=four(1030, 1.05, "happy"))]
T["S104"] = [S("black", custom=aerial, twos=False), S("black", custom=aerial, c=cam((1.1, 960, 540), (1.2, 960, 540)))]
T["S105"] = [S("heli", cast=[H(310, 700, 1.3, a="sit", e="exhausted", f=1), Y(710, 700, 1.3, a="sit", f=1),
                             R_(1110, 700, 1.35, a="sit", f=-1, e="happy", prop=None)], c=PUSH),
             S("heli", cast=[E(1110, 700, 1.3, a="sit", e="happy", f=-1), H(710, 700, 1.3, a="sit", e="happy", f=1)],
               c=cam((1.1, 900, 640), (1.16, 900, 640)))]
T["S106"] = [S("heli", soft=(200, 140, 1720, 900), custom=lambda cv, t, u: cards.choice_cards(
    cv, t, "A: RUN NOW", "B: HOLD TILL DAWN", ill_run, ill_hold), no_text=()),
             S("heli", cast=four(980, 1.0, "happy"), c=PUSH)]
T["S107"] = [S("card", custom=end_card, texts=[dict(text="NEXT EPISODE", x=680, y=160, size=84, t0=0.15)])] * 3


def build(sid):
    s = SC[sid]
    entries = shots_of(sid)
    specs = list(T.get(sid, []))
    if s["type"] == "choice":
        a, b = ILL.get(sid, (None, None))
        cards_spec, hold_spec = choice_spec(sid, a, b)
        specs = [cards_spec] + specs
    out = []
    for i, e in enumerate(entries):
        if e.get("hold"):
            a, b = ILL.get(sid, (None, None))
            spec = choice_spec(sid, a, b)[1]
        elif specs:
            spec = dict(specs[min(i, len(specs) - 1)])
            if i >= len(specs) and s["type"] == "choice":   # never crop the choice cards (watch fix 31)
                a, b = ILL.get(sid, (None, None))
                spec = choice_spec(sid, a, b)[1]
            elif i >= len(specs):      # extra timed part: tighter camera on the last set-up
                a_, b_ = spec.get("cam") or PUSH
                spec["cam"] = ((b_[0] + 0.1, b_[1], b_[2]), (b_[0] + 0.16, b_[1], b_[2]))
        else:
            spec = dict(p="card")
        out.append(make_shot(sid, e, spec, i, len(entries)))
    return out


for _sid in SC:
    REGISTRY[_sid] = (lambda sid: (lambda sc: build(sid)))(_sid)
