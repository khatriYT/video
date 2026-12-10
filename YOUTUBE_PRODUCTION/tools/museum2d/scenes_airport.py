"""Airport episode (S1E4) scene table: one spec per timed part, run with EP=airport.
Every spec follows the scene's 'shows' line in airport_scenes_v1.json (bible §1: the picture shows what is said)."""
import math
import random

import airport_common as AC
import cards
import envs_airport as A
import rig_mall as R
from anim import clamp, ease, ease_out
from episode import REGISTRY, SC, shots_of
from mall_common import FX, LD, LN, char_card, choice_spec, make_shot, pan
from mall_common import actor, zfront
from props import ctext, reach_hand

LC = cards.L_CARD


def H(x, y, k=1.1, a="idle", e="neutral", f=0, **kw):
    kw.setdefault("bag", True)
    return ("hero", x, y, k, a, e, f, kw)


def I(x, y, k=1.12, a="idle", e="determined", f=0, **kw):      # noqa: E743  Captain Ines Duarte
    return ("ines", x, y, k, a, e, f, kw)


def O(x, y, k=1.15, a="idle", e="neutral", f=0, **kw):         # Omar
    return ("omar", x, y, k, a, e, f, kw)


def Zo(x, y, k=0.86, a="idle", e="neutral", f=0, **kw):        # Zoe (11)
    return ("zoe", x, y, k, a, e, f, kw)


def Z(x, y, k=1.0, a="shamble", f=-1, **kw):
    return ("zombie", x, y, k, a, "neutral", f, kw)


def S(p, cast=(), fx=(), c=None, **kw):
    d = dict(p=p, cast=list(cast), fx=list(fx), cam=c)
    d.update(kw)
    return d


PUSH = ((1.0, 960, 540), (1.07, 960, 540))
cam = lambda a, b: (a, b)        # noqa: E731


def four(y=1030, k=1.0, e="neutral", f=0, a="idle", back=False, x0=560, dx=260):
    kw = dict(back=True) if back else {}
    return [I(x0, y, k * 1.12, a=a, e=e if e != "neutral" else "determined", f=f or 1, **kw),
            H(x0 + dx, y + 10, k * 1.1, a=a, e=e, f=f, **kw),
            O(x0 + 2 * dx, y, k * 1.15, a=a, e=e, f=f or -1, **kw),
            Zo(x0 + 3 * dx, y + 10, k * 0.86, a=a, e=e, f=f or -1, **kw)]


# ---------------------------------------------------------------- custom bits
def dead_at_glass(n=7, k=1.2, y=700, drift=0, seed=4, y1=712):
    """The dead on the apron pressed against the gate window, seen from inside: crowd, then glass + mullions."""
    def f(cv, t, u):
        r = random.Random(seed)
        for row in range(2):
            kk = k * (0.8 if row == 0 else 1.0)
            for i in range(n + (1 if row == 0 else 0)):
                x = -60 + (2040 / n) * (i + 0.5 * row) + r.uniform(-30, 30) + math.sin(t * 1.6 + i) * 8
                yy = y - (40 if row == 0 else 0) + r.uniform(-10, 10) + math.sin(t * 2.1 + i) * 4
                cv.blit(zfront((i + row * 3) % 8, round(kk, 2), int(t * 4 + i) % 4, (-1) ** i), x, yy)
        cv.flat([("rrect", -20, 40, 1940, y1, 0)], "#2A4A5A", alpha=0.22)
        for x in range(0, 1960, 320):
            cv.paint([("rrect", x - 10, 30, x + 10, y1, 3)], "#20242E", LN, outline=3)
        cv.paint([("rrect", -20, y1 - 16, 1940, y1 + 8, 2)], "#262A34", LN, outline=3)
    return f


def wander_glass(n=6, y=600, k=0.42, seed=3):
    def f(cv, t, u):
        FX["wander"](cv, t, u, n=n, y=y, k=k, seed=seed)
        cv.flat([("rrect", -20, 40, 1940, 700, 0)], "#BFE0F8", alpha=0.1)
        for x in range(0, 1960, 320):
            cv.paint([("rrect", x - 10, 30, x + 10, 712, 3)], "#5A606A", LN, outline=3)
    return f


def runners(n=6, y=1010, k=0.95, speed=260, seed=5, chase=True):
    def f(cv, t, u):
        r = random.Random(seed)
        for i in range(n):
            x = 1500 + r.uniform(-500, 400) - speed * t
            who = r.choice(("maya", "ray", "leo"))
            actor(cv, LD, x, y + r.uniform(-30, 20), k * r.uniform(0.85, 1.05), who, t + i, action="run", facing=-1,
                  seed=200 + i, bag=r.random() < 0.4, expr="fear")
        if chase:
            FX["crowd_front"](cv, t, u, n=4, y=y - 20, x0=1500, x1=2100, k=k, drift=-110, seed=2)
    return f


def bars_hands(cv, t, u):
    cv.vgrad([(0, "#1C2230"), (1, "#10141C")], 0, 1080)
    for i in range(3):
        cv.blit(zfront(i + 3, 1.6, int(t * 4 + i) % 4, (-1) ** i), 520 + i * 460, 1280)
    for i in range(9):
        bx = 120 + i * 210
        cv.paint([("rrect", bx - 16, -20, bx + 16, 1100, 6)], "#8A9098", LN, outline=3)
    for i, (hx, hy, ang) in enumerate(((400, 520, -20), (840, 420, 10), (1280, 560, -5), (1600, 480, 15))):
        sway = math.sin(t * 5 + i) * 10
        reach_hand(cv, LN, (hx - 160, hy + 60), ang + sway, 1.8)
    tx = 960 + 30 * math.sin(t * 9)
    A.bag_cart(cv, LN, tx, 1080, 1.6, seed=9, load=False)


def tally_live(cv, t, u):
    k = clamp((t - 0.2) / 2.5)
    n = int(9 * k) + 0 if k < 1 else 9
    for d in range(n):
        g, j = d // 5, d % 5
        bx = 1420 + g * 74
        if j < 4:
            cv.flat([("line", [(bx + j * 12, 80), (bx + j * 12 - 3, 140)], 5)], "#F4F4F0", alpha=0.9)
        else:
            cv.flat([("line", [(bx - 8, 130), (bx + 50, 88)], 5)], "#F4F4F0", alpha=0.9)


def tug_ride(cv, t, u):
    x = 1800 - 300 * t
    A.bag_cart(cv, LD, x + 330, 1000, 0.9, seed=2)
    A.bag_cart(cv, LD, x + 620, 1000, 0.9, seed=6)
    A.tug(cv, LD, x, 1000, 1.3, facing=-1)
    actor(cv, LD, x + 10, 900, 0.8, "zoe", t, action="sit", expr="happy", facing=-1)
    actor(cv, LD, x - 40 + 30 * math.sin(t * 2), 1050, 1.1, "omar", t, action="run", expr="happy", facing=-1)


def chute_case(cv, t, u):
    k = ease(clamp((t - 0.6) / 2.0))
    x, y = 1000 + 380 * k, 740 - 190 * k
    A.suitcase(cv, LD, x, y, 90, 110, "#C8402F")
    if int(t * 3) % 2 == 0:
        cv.soft([("ellipse", x, y - 60, 20, 20)], "#9FD8FF", blur=10, alpha=0.9, add=True)


def beeping_case(cv, t, u):
    x = 1500 + 60 * t
    A.suitcase(cv, LD, x, 960, 90, 110, "#C8402F")
    if int(t * 3) % 2 == 0:
        cv.soft([("ellipse", x, 900, 24, 24)], "#9FD8FF", blur=12, alpha=0.9, add=True)
    FX["crowd_front"](cv, t, u, n=5, y=990, x0=200, x1=1200, k=0.9, drift=90, seed=4, facing=1)


def tape_crack(cv, t, u):
    FX["crack"](cv, t, u, x=900, y=320, grow=1.0, s=1.4)
    k = clamp(t / 2.0)
    cv.paint([("line", [(760, 240), (760 + 300 * k, 420)], 22)], "#C9B48A", LD, outline=2, flat=True, alpha=0.95)
    if t > 1.5:
        cv.paint([("line", [(1040, 220), (780, 430)], 22)], "#C9B48A", LD, outline=2, flat=True, alpha=0.95)


def tunnels_map(cv, t, u):
    cv.vgrad([(0, "#8A6A4A"), (1, "#6A4A30")], 0, 1080)
    cv.paint([("rrect", 260, 120, 1660, 960, 6)], "#F0ECE0", LD, outline=5)
    cv.flat([("rrect", 330, 620, 1580, 760, 4)], "#A8C8E8")
    ctext(cv, "TERMINAL", 960, 690, 60, "#2A2E3A")
    k = clamp((t - 0.2) / 2.4)
    pts = [(420, 560), (700, 500), (900, 420), (1200, 400), (1460, 300)]
    n = max(2, int(len(pts) * k) + 1)
    for i in range(min(n, len(pts)) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        for j in range(6):
            a, b = j / 6, (j + 0.5) / 6
            cv.flat([("line", [(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)], 10)],
                    "#1E2A6A")
    for (px, lbl) in ((420, "GATE 14"), (1460, "OPS")):
        cv.flat([("ellipse", px, 560 if px < 900 else 300, 18, 18)], "#D7263D")
    mx, my = pts[min(n - 1, len(pts) - 1)]
    if k < 1:
        cv.paint([("capsule", (mx, my), (mx + 160, my + 340), 20, 26)], "#1E1A2A", LD, outline=4)
        cv.paint([("capsule", (mx + 120, my + 280), (mx + 500, my + 600), 46, 60)], R.SKIN["omar"][0], LD, outline=5)


def sandwiches(cv, t, u):
    for i in range(5):
        x = 360 + i * 170
        cv.paint([("poly", [(x, 720), (x + 120, 720), (x + 60, 640)])], "#E8D8A8", LD, outline=3)
        cv.soft([("ellipse", x + 60, 690, 50, 26)], "#8AC060", blur=10, alpha=0.6)
    cv.flat([("rrect", 330, 600, 1240, 740, 6)], "#BFE0F8", alpha=0.2)


def end_card(cv, t, u):
    cards.panel(cv, 260, 220, 1100, 760)
    cv.paint([("rrect", 300, 260, 1060, 690, 16)], "#2A2E40", None, outline=4, flat=True)
    A.tower(cv, LD, 680, 690, 0.5, lit=True)
    cv.paint([("rrect", 1240, 420, 1700, 560, 40)], "#D7263D", LD, outline=5)
    ctext(cv, "SUBSCRIBE", 1470, 490, 64, "#FFFFFF")


# ---------------------------------------------------------------- fact cards (sources F1-F6 in the script)
def nasseri_fact(cv, t, u):          # F1: CDG Terminal 1, 1988-2006, about 18 years
    cards.panel(cv, 200, 160, 1720, 880)
    cv.paint([("rrect", 330, 600, 830, 640, 8)], "#C8402F", LC, outline=5)      # red bench
    for lx in (360, 800):
        cv.flat([("line", [(lx, 640), (lx, 720)], 8)], "#5A5E66")
    cards.person_icon(cv, 560, 520, 2.2, "#3A3E52")                              # anonymous silhouette
    for i, (w, h, col) in enumerate(((90, 120, "#2A6AC8"), (70, 90, "#3A3E46"), (110, 80, "#8A4AB4"))):
        A.suitcase(cv, LC, 880 + i * 100, 720, w, h, col)
    y = 1988 + int(18 * clamp((t - 0.3) / 2.2))
    cv.paint([("rrect", 1180, 300, 1560, 640, 16)], "#FFFFFF", LC, outline=5)
    cv.flat([("rrect", 1180, 300, 1560, 380, 16)], "#D7263D")
    ctext(cv, "TERMINAL 1", 1370, 340, 40, "#FFFFFF")
    ctext(cv, str(y), 1370, 520, 130, cards.INK)


def runway_fact(cv, t, u):           # F2: runway numbers = magnetic heading / 10
    cards.panel(cv, 200, 160, 1720, 880)
    cv.paint([("rrect", 420, 470, 1500, 610, 10)], "#4A4C52", LC, outline=5)
    for i in range(10):
        cv.flat([("line", [(560 + i * 90, 540), (610 + i * 90, 540)], 6)], "#F4F2EA")
    ctext(cv, "27", 490, 540, 64, "#F4F2EA")
    if t > 1.6:
        ctext(cv, "9", 1440, 540, 64, "#F4F2EA")
    cx, cy = 960, 330
    cv.paint([("ellipse", cx, cy, 110, 110)], "#F4F0E0", LC, outline=4)
    for lbl, a in (("N", -90), ("E", 0), ("S", 90), ("W", 180)):
        ctext(cv, lbl, cx + 80 * math.cos(math.radians(a)), cy + 80 * math.sin(math.radians(a)), 36, cards.INK)
    k = ease(clamp((t - 0.3) / 1.0))
    cv.flat([("line", [(cx, cy), (cx - 70 * k, cy)], 8)], "#D7263D")
    ctext(cv, "270°", 380, 700, 54, "#D7263D")
    if t > 1.6:
        cv.flat([("line", [(cx, cy), (cx + 70, cy)], 8)], "#2A6AC8")
        ctext(cv, "090°", 1540, 700, 54, "#2A6AC8")


def recorder_fact(cv, t, u):         # F4: flight recorders are painted bright orange
    cards.panel(cv, 200, 160, 1720, 880)
    cv.flat([("rrect", 260, 560, 1660, 840, 14)], "#5A8A4A")
    r = random.Random(2)
    for _ in range(140):
        gx, gy = r.uniform(270, 1650), r.uniform(560, 830)
        cv.flat([("line", [(gx, gy), (gx + r.uniform(-6, 6), gy - r.uniform(16, 34))], 3)], "#3A6A2A")
    k = 1 + 0.06 * math.sin(t * 5)
    cv.paint([("rrect", 820, 520, 1100, 700, 16)], "#F2782A", LC, outline=6)
    for yy in (570, 640):
        cv.flat([("line", [(840, yy), (1080, yy)], 8)], "#FFFFFF")
    cv.soft([("ellipse", 960, 610, 220 * k, 160 * k)], "#FFA040", blur=40, alpha=0.4, add=True)
    for i in range(6):
        gx = 800 + i * 60
        cv.flat([("line", [(gx, 700), (gx + 10, 650)], 6)], "#3A6A2A")


def orchard_fact(cv, t, u):          # F5: ORD from Orchard Field, renamed 1949
    cards.panel(cv, 200, 160, 1720, 880)
    for i in range(6):
        tx = 300 + i * 120
        cv.flat([("line", [(tx, 760), (tx, 640)], 12)], "#6A4A2A")
        cv.paint([("ellipse", tx, 600, 60, 50)], "#5A9A4A", LC, outline=4)
        for j in range(3):
            cv.flat([("ellipse", tx - 30 + j * 30, 590 + (j % 2) * 20, 9, 9)], "#D7263D")
    cv.paint([("rrect", 1000, 300, 1640, 460, 10)], "#F4F0E0", LC, outline=5)
    word = "ORCHARD"
    for i, ch in enumerate(word):
        hi = t > 1.0 and i in (0, 1, 6)
        ctext(cv, ch, 1050 + i * 86, 380, 96, "#D7263D" if hi else cards.INK)
    cv.flat([("line", [(1100, 460), (1100, 760)], 10), ("line", [(1540, 460), (1540, 760)], 10)], "#6A4A2A")
    if t > 1.8:
        cv.paint([("rrect", 1180, 560, 1460, 700, 14)], "#1E5AA8", LC, outline=4)
        ctext(cv, "1949", 1320, 630, 72, "#FFFFFF")


def fire_fact(cv, t, u):             # F6: EASA response time 3 min to any point, objective 2 min
    cards.panel(cv, 200, 160, 1720, 880)
    cv.paint([("rrect", 260, 600, 1660, 700, 8)], "#4A4C52", LC, outline=4)
    for i in range(14):
        cv.flat([("line", [(300 + i * 100, 650), (350 + i * 100, 650)], 5)], "#F4F2EA")
    k = ease(clamp(t / 3.0))
    A.fire_engine(cv, LC, 380 + 1000 * k, 660, 0.55, facing=1, beacons=t + 0.01)
    cx, cy = 960, 380
    cv.paint([("ellipse", cx, cy, 130, 130)], "#FFFFFF", LC, outline=6)
    cv.paint([("rrect", cx - 20, cy - 170, cx + 20, cy - 132, 6)], "#5A5E66", LC, outline=3)
    a = math.radians(-90 + 360 * k * 0.999)
    cv.flat([("line", [(cx, cy), (cx + 100 * math.cos(a), cy + 100 * math.sin(a))], 8)], "#D7263D")
    ctext(cv, "%d:%02d" % (int(180 * k) // 60, int(180 * k) % 60), cx + 300, cy, 90, cards.INK)
    if t > 3.2:
        cv.paint([("rrect", 1300, 440, 1640, 540, 12)], "#2A8A4A", LC, outline=4)
        ctext(cv, "AIM 2:00", 1470, 490, 56, "#FFFFFF")


def lamp_fact(cv, t, u):             # F3: light gun - steady green = cleared to land; flashing red = do not land
    cards.panel(cv, 200, 160, 1720, 880)
    A.tower(cv, LC, 420, 840, 0.75)
    green = t < 2.4
    A.plane_front(cv, LC, 1380, 360, 0.55, roll=0, lights=False)
    if green or int(t * 3) % 2 == 0:
        col = "#2ACF5A" if green else "#E83A3A"
        AC.beam(cv, (470, 330), (1330, 370), 70, col, 0.75)
    lbl, col = ("GREEN = LAND", "#1E8A3A") if green else ("FLASHING RED = DON'T LAND", "#C8302A")
    cv.paint([("rrect", 520, 660, 1640, 780, 14)], "#FFFFFF", LC, outline=4)
    ctext(cv, lbl, 1080, 720, 60 if green else 50, col)


def ill_shop(cv, cx, cy):
    cv.paint([("rrect", cx - 80, cy - 40, cx + 80, cy + 60, 10)], "#D7263D", LC, outline=4)
    cv.flat([("line", [(cx - 60, cy - 40), (cx, cy - 100), (cx + 60, cy - 40)], 6)], "#2A2A30")
    for i in range(3):
        cv.paint([("rrect", cx - 50 + i * 36, cy - 76, cx - 30 + i * 36, cy - 30, 4)], "#9FD8F8", LC, outline=2)


def ill_plane(cv, cx, cy):
    A.plane(cv, LC, cx + 20, cy + 70, 0.26, facing=1, stairs="rear", shadow=False)


def ill_choc(cv, cx, cy):
    cv.paint([("rrect", cx - 90, cy - 50, cx + 90, cy + 50, 8)], "#7A3A1E", LC, outline=4)
    for i in range(3):
        for j in range(2):
            cv.flat([("rrect", cx - 80 + i * 56, cy - 40 + j * 46, cx - 32 + i * 56, cy - 4 + j * 46, 4)], "#5A2A12")
    cv.flat([("rrect", cx - 90, cy - 10, cx + 30, cy + 50, 0)], "#D7263D")


def ill_kitchen(cv, cx, cy):
    pan(cv, LC, (cx - 40, cy + 20), 1.6)
    cv.paint([("rrect", cx + 20, cy - 60, cx + 110, cy + 60, 10)], "#D8DCE0", LC, outline=4)


def ill_night(cv, cx, cy):
    cv.flat([("ellipse", cx + 40, cy - 60, 40, 40)], "#F4F0C8")
    cv.flat([("ellipse", cx + 58, cy - 72, 34, 34)], "#2A2E4A")
    for j in range(5):
        cv.flat([("line", [(cx - 90 + j * 36, cy + 80 - j * 30), (cx - 54 + j * 36, cy + 80 - j * 30)], 8)], "#2A2E3A")


def ill_dawn(cv, cx, cy):
    cv.soft([("ellipse", cx, cy + 40, 90, 60)], "#FFC83A", blur=20, alpha=0.8, add=True)
    cv.paint([("ellipse", cx, cy + 40, 60, 60)], "#FFC83A", LC, outline=4)
    cv.flat([("rrect", cx - 120, cy + 40, cx + 120, cy + 120, 0)], "#F2E6C8")
    cv.flat([("line", [(cx - 110, cy + 40), (cx + 110, cy + 40)], 5)], "#2A2E3A")


ILL = {"S25": (ill_shop, ill_plane), "S53": (ill_choc, ill_kitchen), "S91": (ill_night, ill_dawn),
       "S105": (ill_night, ill_dawn)}

# ---------------------------------------------------------------- the table
T = {}
GLASS = lambda **kw: (lambda cv, t, u: FX["glass_wall"](cv, t, u, tape=False, **kw))   # noqa: E731
T["S01"] = [S("black", custom=GLASS(), c=cam((1.0, 960, 540), (1.07, 960, 520))),
            S("g29n", custom=dead_at_glass(7, 1.25, 700), cast=four(1045, 1.2, "fear", back=True, x0=520, dx=290),
              c=cam((1.0, 960, 560), (1.05, 960, 540)))]
T["S02"] = [S("ap_run_n", c=cam((1.0, 960, 540), (1.12, 1500, 420))),
            S("black", custom=lambda cv, t, u: FX["radio"](cv, t, u, off=True), c=PUSH)]
T["S03"] = [S("ops29t", cast=[H(900, 1040, 1.2, f=1, back=True, e="fear"), I(1120, 1030, 1.2, f=1, back=True),
                              O(700, 1045, 1.25, f=1, back=True), Zo(1320, 1040, 0.95, f=1, back=True)],
              fx=[("torch", dict(x=700, y=700, ang=-30, length=600, s=0.8))], c=cam((1.0, 960, 540), (1.08, 1300, 480))),
            S("ap_twr_dusk", c=cam((1.0, 1100, 600), (1.25, 1100, 420)), shake=1)]
T["S04"] = [S("dep", fx=[("shoppers", dict(n=8, y=1010, k=0.78))],
              cast=[H(260, 1020, 1.15, a="walk", f=1, dx=110, e="happy")], c=cam((1.0, 960, 540), (1.06, 900, 560)))]
T["S05"] = [S("dep", custom=lambda cv, t, u: FX["board_flip"](cv, t, u), c=cam((1.5, 960, 300), (1.6, 960, 300)), twos=False),
            S("dep", custom=lambda cv, t, u: FX["board_flip"](cv, t, u, t0=-9),
              cast=[H(960, 1050, 1.45, e="shock", f=1, bag=True)], c=cam((1.0, 960, 560), (1.08, 960, 600)))]
T["S06"] = [S("bag_lit", cast=[("maya", 1100, 1000, 1.05, "idle", "neutral", -1, dict(seed=131, bag=True)),
                               Z(700, 1000, 1.05, a="shamble", f=1, head=-14)], c=PUSH),
            S("bag_lit", cast=[("maya", 1150, 1010, 1.15, "idle", "fear", -1, dict(seed=131, bag=True)),
                               Z(880, 1010, 1.15, a="shamble", f=1, armL=(80, 20), armR=(95, 10))],
              c=cam((1.2, 1000, 640), (1.3, 1000, 640)), shake=2),
            S("bag_lit", cast=[H(400, 1050, 1.5, e="shock", f=1)], c=cam((1.0, 700, 560), (1.06, 700, 560)))]
T["S07"] = [S("bag_lit", custom=runners(7), c=PUSH),
            S("dep", custom=runners(6, 1020, 1.0, 320, 8), cast=[H(1300, 1030, 1.2, a="run", f=-1, dx=-260, e="fear")],
              shake=2)]
T["S08"] = [S("chk_d", cast=[I(1300, 1030, 1.2, a="run", f=-1, dx=-180, armR=(-100, -20), e="determined"),
                             H(1100, 1040, 1.2, f=1, e="shock")], c=PUSH),
            S("chk_d", cast=[I(1100, 1030, 1.15, a="run", f=-1, dx=-300, back=False),
                             H(1320, 1040, 1.15, a="run", f=-1, dx=-300, e="fear")])]
T["S09"] = [S("chk_dw", cast=[I(700, 1050, 1.25, e="determined", f=1), H(1250, 1050, 1.25, e="fear", f=-1)], shake=4,
              c=cam((1.05, 960, 540), (1.0, 960, 540))),
            S("chk_dw", custom=lambda cv, t, u: FX["crowd_front"](cv, t, u, n=6, y=760, x0=700, x1=1250, k=0.75, drift=0,
                                                                   seed=3),
              c=cam((1.3, 960, 450), (1.36, 960, 450)), shake=2),
            S("chk_dw", cast=[I(820, 1040, 1.2, e="determined", f=1), H(1100, 1045, 1.2, e="exhausted", f=-1)], c=PUSH)]
T["S10"] = [S("g0e", soft=(400, 200, 1500, 820), custom=char_card("ines", "", ["CAPTAIN", "26 YEARS FLYING"]),
              cast=[I(520, 970, 1.5, f=1)])] * 2
T["S11"] = [S("g0e", cast=[O(700, 1040, 1.2, a="sit", f=1, e="fear"), Zo(1000, 1040, 0.9, a="sit", f=-1, e="fear"),
                           H(1350, 1040, 1.2, f=-1, e="shock")], c=PUSH, texts=[]),
            S("g0e", soft=(400, 200, 1500, 820), custom=char_card("omar", "", ["BAGGAGE HANDLER"]),
              cast=[O(520, 970, 1.5, f=1, e="happy")], texts=[dict(text="OMAR", x=960, y=150, size=110, t0=0.15)]),
            S("g0e", soft=(400, 200, 1500, 820), custom=char_card("zoe", "", ["AGE 11", "FLYING ALONE"]),
              cast=[Zo(520, 970, 1.25, f=1)], texts=[dict(text="ZOE", x=960, y=150, size=110, t0=0.15)]),
            S("g0e", cast=four(1040, 1.05), c=PUSH, texts=[])]
T["S12"] = [S("g0e", soft=(0, 0, 1920, 1080),
              custom=lambda cv, t, u: cards.phone(cv, 960, 560, 1.2, ["STAY WHERE", "YOU ARE.", "RESCUE FLIGHTS", "START DAY 30"], t, size=21, step=0.12, gap=40),
              c=cam((1.0, 960, 540), (1.05, 960, 540))),
            S("g0e", cast=four(1040, 1.05, "shock"), fx=[("phone", dict(lines=("",), x=1500, y=700, s=0.4))], c=PUSH)]
T["S13"] = [S("g0e", custom=wander_glass(7, 600, 0.42), c=PUSH),
            S("g0e", custom=wander_glass(7, 600, 0.42, seed=5), c=cam((1.5, 1000, 520), (1.6, 1000, 520))),
            S("g0e", custom=wander_glass(6, 600, 0.42), cast=four(1045, 1.1, "fear", back=True), c=PUSH)]
T["S14"] = [S("g1", cast=[O(700, 1040, 1.15, a="walk", f=1, dx=60, armL=(80, 10), armR=(90, 0)),
                          H(1100, 1045, 1.1, f=-1, e="determined"), I(1450, 1035, 1.1, f=-1), Zo(300, 1040, 0.86, f=1)]),
            S("g1", c=cam((1.35, 700, 470), (1.45, 720, 470))),
            S("g1", cast=[Zo(760, 1000, 0.9, a="sit", f=1, e="sad"), H(1100, 1040, 1.15, f=-1)], c=PUSH)]
T["S15"] = [S("g1", cast=[O(260, 1030, 1.2, f=1, prop="marker", armR=(60, -20)), four(1040, 1.0)[0],
                          four(1040, 1.0)[1]], c=PUSH),
            S("black", custom=tunnels_map, c=PUSH),
            S("g1", cast=[O(500, 1040, 1.2, f=1, e="happy", armR=(120, -20)), H(820, 1045, 1.1, f=-1, e="happy")])]
T["S16"] = [S("ops1", cast=[I(640, 1030, 1.15, f=1)], c=PUSH),
            S("ops1", cast=[I(640, 1030, 1.15, f=1), H(1000, 1040, 1.1, f=-1, a="walk", dx=-60), O(1250, 1035, 1.15, f=-1),
                            Zo(1500, 1040, 0.86, f=-1)])]
T["S17"] = [S("black", custom=lambda cv, t, u: FX["monitor"](cv, t, u, scene="kitchen"), c=PUSH),
            S("black", custom=lambda cv, t, u: FX["monitor"](cv, t, u, scene="plane"), c=PUSH),
            S("ops1", cast=[I(640, 1030, 1.2, f=1, back=True), H(900, 1040, 1.15, f=1, back=True)],
              c=cam((1.2, 600, 400), (1.3, 400, 380)))]
T["S18"] = [S("g1n", cast=[Zo(900, 900, 0.86, a="lie", e="exhausted"), O(1260, 1040, 1.15, f=-1, armL=(-80, -20),
                                                                         armR=(-70, -30))], c=PUSH),
            S("g1n", cast=[Zo(900, 900, 0.86, a="lie", e="exhausted"), H(400, 1040, 1.1, f=1, e="sad")],
              c=cam((1.3, 900, 760), (1.36, 900, 760)))]
T["S19"] = [S("g2", cast=[I(500, 1035, 1.1, f=1), O(900, 1040, 1.15, a="walk", f=1, dx=80), Zo(1300, 1000, 0.86,
                                                                                             a="sit", f=-1)], c=PUSH),
            S("g2", cast=[H(960, 1045, 1.25, f=1, e="neutral")], c=cam((1.1, 960, 560), (1.15, 960, 560)))]
T["S20"] = [S("card", custom=nasseri_fact, stamp_x=480, stamp_y=280)] * 4
T["S21"] = [S("g2", cast=[I(260, 1030, 1.2, f=1, prop="marker", armR=(130, -20)), H(700, 1040, 1.1, f=-1),
                          O(950, 1035, 1.15, f=-1), Zo(1180, 1040, 0.86, f=-1)], c=PUSH),
            S("g2", cast=[O(800, 1040, 1.2, f=-1, e="happy", head=10), Zo(1050, 1040, 0.9, f=-1, e="happy")]),
            S("g2", cast=four(1040, 1.05, "happy"), c=PUSH)]
T["S22"] = [S("wash", cast=[H(960, 1040, 1.3, f=-1, e="sad")], c=PUSH)]
T["S23"] = [S("duty3", cast=[I(700, 1040, 1.2, f=1, prop="bottle", armR=(110, -10))], c=PUSH),
            S("duty3", cast=[I(700, 1040, 1.2, f=1, prop="bottle"), H(1100, 1045, 1.15, f=-1, e="determined")],
              c=cam((1.1, 900, 560), (1.16, 900, 560)))]
T["S24"] = [S("g3", cast=[O(700, 1040, 1.2, f=1, armR=(115, -25), e="determined"), H(1000, 1045, 1.1, f=1, back=True)],
              c=PUSH),
            S("g3", c=cam((1.6, 420, 470), (1.7, 400, 470)))]
T["S26"] = [S("bag_dark", cast=[H(500, 1040, 1.1, a="creep", f=1, dx=60, prop="torch"), I(760, 1030, 1.1, a="creep", f=1,
                                                                                            dx=60),
                                O(1000, 1040, 1.15, a="creep", f=1, dx=60, prop="torch"), Zo(1220, 1040, 0.86, a="creep",
                                                                                           f=1, dx=60)], c=PUSH),
            S("bag_dark", cast=[O(900, 1040, 1.3, f=1, prop="torch", e="fear")], c=cam((1.2, 900, 600), (1.28, 900, 600)))]
T["S27"] = [S("ap_g2", fx=[("wander", dict(n=6, y=880, k=0.62, x0=250, x1=900, seed=2))], c=PUSH),
            S("ap_g2", fx=[("wander", dict(n=6, y=880, k=0.62, x0=250, x1=900, seed=2))],
              c=cam((1.5, 560, 760), (1.6, 560, 760)))]
T["S28"] = [S("ap_g2", fx=[("can_throw", dict(x0=1700, y0=820, x1=1300, y1=980)),
                           ("wander", dict(n=6, y=880, k=0.62, x0=250, x1=900, seed=2, drift=40))],
              cast=[Zo(1780, 1050, 1.1, f=-1, armR=(-160, -30), e="determined")], c=PUSH),
            S("ap_g2", fx=[("wander", dict(n=6, y=900, k=0.62, x0=900, x1=1500, seed=2, drift=60))],
              cast=[I(200, 1050, 1.1, a="run", f=1, dx=200), H(60, 1060, 1.1, a="run", f=1, dx=200)])]
T["S29"] = [S("galley", cast=[O(600, 1040, 1.2, f=1, prop="bottle", armR=(80, -10), e="happy")], c=PUSH),
            S("galley", cast=four(1040, 1.0, "happy"), c=PUSH)]
T["S30"] = [S("food_6", custom=sandwiches, cast=[H(1400, 1040, 1.2, f=-1, e="sad")], c=PUSH),
            S("food_6", custom=sandwiches, c=cam((1.5, 780, 680), (1.6, 780, 680)))]
T["S31"] = [S("cat", cast=[I(560, 1040, 1.1, f=1, e="happy"), H(800, 1045, 1.1, f=1, back=True), O(1500, 1040, 1.15,
                                                                                                  f=-1, e="happy"),
                           Zo(1300, 1045, 0.86, f=-1, e="happy")], c=PUSH),
            S("cat", c=cam((1.4, 300, 500), (1.5, 300, 520))),
            S("cat", cast=[O(960, 1040, 1.3, f=-1, e="happy", prop="tray")], c=PUSH)]
T["S32"] = [S("g5", cast=[I(560, 1000, 1.1, a="sit", f=1, prop="tray"), H(820, 1005, 1.1, a="sit", f=1, prop="tray"),
                          O(1100, 1000, 1.15, a="sit", f=-1, prop="tray"), Zo(1360, 1010, 0.86, a="sit", f=-1, e="happy",
                                                                            prop="tray")], c=PUSH)]
T["S33"] = [S("black", custom=lambda cv, t, u: FX["monitor"](cv, t, u, scene="stairs"), c=PUSH),
            S("ops7", cast=[I(640, 1030, 1.2, f=1, back=True), O(900, 1040, 1.2, f=1, e="fear")], c=PUSH)]
T["S34"] = [S("cor_10", cast=[O(700, 1040, 1.15, f=1, a="walk", dx=80, e="determined"),
                              Zo(1000, 1045, 0.86, f=1, a="walk", dx=80)], c=PUSH),
            S("ap_run_clr", custom=FX["hatch"], cast=[Zo(960, 1120, 1.3, f=1, back=True)], c=PUSH),
            S("ap_run_clr", custom=FX["hatch"], c=cam((1.3, 960, 760), (1.4, 960, 800)))]
T["S35"] = [S("card", custom=runway_fact, stamp_x=1600, stamp_y=300)] * 4
T["S36"] = [S("black", custom=lambda cv, t, u: FX["hand27"](cv, t, u), c=cam((1.0, 960, 600), (1.04, 960, 620))),
            S("cor_10", cast=[Zo(900, 1040, 1.1, f=1, e="happy", armR=(110, -40)), O(1200, 1040, 1.15, f=-1)], c=PUSH)]
T["S37"] = [S("chk_nw", custom=lambda cv, t, u: FX["crowd_front"](cv, t, u, n=6, y=760, x0=700, x1=1250, k=0.75, drift=0,
                                                                   seed=3), shake=5, c=PUSH),
            S("chk_nw", c=cam((1.5, 960, 700), (1.6, 960, 720)), shake=4)]
T["S38"] = [S("black", custom=bars_hands, shake=3, c=PUSH)] * 2
T["S39"] = [S("g9n", cast=[H(700, 1045, 1.15, f=1, armL=(70, 10), armR=(80, 0), e="determined"),
                           O(1000, 1040, 1.2, f=-1, armL=(-70, -10), armR=(-80, 0), e="determined")],
              fx=[("thud", dict(x=860, y=880, r0=60, r1=120))], c=PUSH),
            S("g9n", cast=[H(1400, 1045, 1.15, f=-1, e="exhausted"), O(1650, 1040, 1.2, f=-1, e="exhausted")],
              c=cam((1.1, 700, 600), (1.15, 700, 600)))]
T["S40"] = [S("g9n", custom=tally_live, cast=[I(1560, 1030, 1.2, f=1, back=True, armR=(165, -25), prop="marker")],
              c=cam((1.2, 1500, 420), (1.26, 1500, 420))),
            S("g9n", cast=four(1040, 1.05, "sad"), c=PUSH)]
T["S41"] = [S("g9n", custom=FX["lights_off"], cast=[I(560, 1000, 1.05, a="sit", f=1), H(820, 1005, 1.05, a="sit", f=1),
                                                     O(1100, 1000, 1.1, a="sit", f=-1), Zo(1360, 1010, 0.86, a="sit", f=-1)],
              twos=False),
            S("g12d", cast=four(1040, 1.05, "fear"), fx=[("torch", dict(x=900, y=760, ang=-40, length=700, s=0.9))])]
T["S42"] = [S("cat_dark", cast=[H(600, 1040, 1.2, f=1, prop="torch", e="determined")], c=PUSH),
            S("cat_dark", fx=[("torch", dict(x=200, y=800, ang=-15, length=1200, s=1.2, sweep=0.4))],
              c=cam((1.2, 400, 500), (1.28, 400, 500)))]
T["S43"] = [S("g12d", cast=[I(560, 1000, 1.05, a="sit", f=1, prop="tray"), H(820, 1005, 1.05, a="sit", f=1, prop="tray"),
                            O(1100, 1000, 1.1, a="sit", f=-1, e="sad", prop="tray"),
                            Zo(1360, 1010, 0.86, a="sit", f=-1, e="happy")],
              fx=[("torch", dict(x=960, y=940, ang=-90, length=500, s=1.0))], c=PUSH),
            S("g12d", cast=[O(860, 1000, 1.3, a="sit", f=1, e="sad", prop="tray"), Zo(1160, 1010, 1.0, a="sit", f=-1,
                                                                                     e="happy")],
              c=cam((1.15, 1000, 700), (1.2, 1000, 700)))]
T["S44"] = [S("ap_g2_dawn", cast=[I(300, 1050, 1.25, f=1, armR=(125, -25)), H(120, 1060, 1.2, f=1)], c=PUSH),
            S("ap_g2_dawn", c=cam((1.6, 1430, 660), (1.7, 1450, 650)))]
T["S45"] = [S("cockpit", c=PUSH),
            S("cockpit", cast=[I(700, 1110, 1.35, f=1, back=True), Zo(1220, 1110, 1.1, f=1, back=True)],
              c=cam((1.0, 960, 540), (1.05, 960, 520)))]
T["S46"] = [S("galley", cast=[Zo(800, 1040, 1.05, f=1, prop="recorder", armR=(150, -20), e="happy"),
                              I(1150, 1035, 1.2, f=-1, e="happy")], c=PUSH),
            S("galley", cast=[Zo(900, 1040, 1.3, f=1, prop="recorder", armR=(150, -20), e="happy")],
              c=cam((1.15, 900, 600), (1.2, 900, 600)))]
T["S47"] = [S("card", custom=recorder_fact, stamp_x=1600, stamp_y=300)] * 2
T["S48"] = [S("cockpit", cast=[I(440, 1110, 1.35, f=1, back=True, prop="mic", armR=(150, -40))], c=PUSH),
            S("black", custom=lambda cv, t, u: FX["radio"](cv, t, u), c=PUSH)]
T["S49"] = [S("black", custom=lambda cv, t, u: FX["radio"](cv, t, u), c=cam((1.0, 960, 540), (1.1, 1250, 560)))]
T["S50"] = [S("g15", cast=[Zo(1200, 1000, 0.95, a="sit", f=1, e="sad", back=True)], c=PUSH),
            S("g15", cast=[Zo(960, 1000, 1.2, a="sit", f=-1, e="sad")], fx=[("phone", dict(lines=("",), x=760, y=960,
                                                                                               s=0.2))],
              c=cam((1.2, 960, 700), (1.26, 960, 700)))]
T["S51"] = [S("bag_lit", custom=tug_ride, c=PUSH), S("bag_lit", custom=tug_ride, c=cam((1.2, 1100, 700), (1.25, 900, 700)))]
T["S52"] = [S("duty16", cast=[H(1300, 1040, 1.2, f=-1, e="sad")], c=PUSH),
            S("black", custom=lambda cv, t, u: FX["monitor"](cv, t, u, scene="kitchen"), c=PUSH)]
T["S54"] = [S("bag_dark", custom=chute_case, cast=[Zo(800, 1040, 1.0, f=1, armR=(90, 0), armL=(80, 10),
                                                        e="determined")], c=PUSH),
            S("bag_dark", custom=chute_case, c=cam((1.3, 1200, 600), (1.36, 1250, 560)))]
T["S55"] = [S("bag_dark", custom=beeping_case, c=PUSH),
            S("svc", cast=[I(960, 1040, 1.25, f=1, armR=(100, 0), e="determined")], shake=4, c=PUSH)]
T["S56"] = [S("g16", custom=lambda cv, t, u: FX["stove"](cv, t, u, x=960, y=1000, s=1.2),
              cast=[O(1180, 1040, 1.2, f=-1, e="happy", armR=(-90, -20))], c=PUSH),
            S("g16", custom=lambda cv, t, u: FX["stove"](cv, t, u, x=960, y=1000, s=1.0),
              cast=[I(560, 1000, 1.05, a="sit", f=1, e="happy"), H(760, 1005, 1.05, a="sit", f=1, e="happy"),
                    Zo(1380, 1010, 0.86, a="sit", f=-1, e="happy"), O(1180, 1000, 1.1, a="sit", f=-1, e="happy")]),
            S("g16", custom=lambda cv, t, u: FX["stove"](cv, t, u, x=960, y=1000, s=1.0), c=cam((1.3, 960, 820),
                                                                                              (1.36, 960, 820)))]
T["S57"] = [S("black", custom=lambda cv, t, u: FX["tag"](cv, t, u), c=PUSH),
            S("g18", cast=[Zo(800, 1040, 1.05, f=1, prop="tag", armR=(120, -20), e="happy"), H(1100, 1045, 1.15, f=-1)],
              c=PUSH)]
T["S58"] = [S("g18", cast=[Zo(800, 1040, 1.05, f=1, prop="tag", e="sad"),
                           O(1100, 1040, 1.15, f=-1, armL=(-60, 40), armR=(60, 40), e="neutral")], c=PUSH)]
T["S59"] = [S("card", custom=orchard_fact, stamp_x=520, stamp_y=300)] * 3
T["S60"] = [S("g18", cast=[Zo(800, 1040, 1.1, f=1, prop="tag", armR=(150, -20), e="happy"),
                           I(1100, 1035, 1.15, f=-1, e="happy")], c=PUSH),
            S("g18", cast=[Zo(960, 1040, 1.35, f=1, prop="tag", armR=(150, -20), e="happy")],
              c=cam((1.15, 960, 600), (1.2, 960, 600)))]
T["S61"] = [S("g19", custom=dead_at_glass(8, 1.15, 700), cast=four(1045, 1.15, "fear", back=True, x0=520, dx=290)),
            S("g19", custom=dead_at_glass(8, 1.15, 700), c=cam((1.3, 960, 420), (1.38, 960, 420)), shake=1)]
T["S62"] = [S("black", custom=GLASS(crack=(960, 420, -1, 1.6), sway=1.4), shake=2, c=PUSH)] * 2
T["S63"] = [S("g19", custom=tape_crack, cast=[O(820, 1040, 1.2, f=1, back=True, armR=(160, -20), armL=(150, 10)),
                                             I(1300, 1035, 1.15, f=-1, prop="marker", e="determined")], c=PUSH),
            S("g19", custom=lambda cv, t, u: FX["crack"](cv, t, u, x=900, y=320, grow=1.0, s=1.9),
              c=cam((1.4, 900, 380), (1.5, 900, 380)))]
T["S64"] = [S("cockpit", cast=[I(440, 1110, 1.35, f=1, back=True, prop="mic", armR=(150, -40))], c=PUSH),
            S("galley", cast=[I(960, 1040, 1.45, f=1, e="shock", prop="mic", armR=(160, -40))],
              c=cam((1.2, 960, 560), (1.26, 960, 560)))]
T["S65"] = [S("black", custom=lambda cv, t, u: FX["radio"](cv, t, u, live=True), c=PUSH),
            S("cockpit", cast=[I(440, 1110, 1.35, f=1, back=True, prop="mic"), H(900, 1130, 1.3, f=1, back=True),
                               O(1250, 1120, 1.35, f=1, back=True), Zo(1550, 1140, 1.0, f=1, back=True)], c=PUSH)]
T["S66"] = [S("cockpit_off", custom=FX["lights_off"], cast=[I(440, 1110, 1.35, f=1, back=True)], twos=False)]
T["S67"] = [S("ap_run_blk", fx=[("wander", dict(n=7, y=720, k=0.42, x0=300, x1=1600, seed=6))], c=PUSH),
            S("ap_run_blk", fx=[("wander", dict(n=5, y=720, k=0.42, x0=600, x1=1500, seed=7))],
              c=cam((1.4, 960, 640), (1.5, 960, 640)))]
T["S68"] = [S("black", custom=lambda cv, t, u: FX["map"](cv, t, u, "route"), c=PUSH),
            S("ops21", cast=[I(960, 1030, 1.25, f=1, back=True, armR=(165, -20), prop="marker"),
                             Zo(1300, 1040, 0.9, f=-1)], c=PUSH)]
T["S69"] = [S("black", custom=lambda cv, t, u: FX["map"](cv, t, u, "fire"), c=PUSH),
            S("ops21", cast=[O(1300, 1035, 1.25, f=-1, armR=(-130, -20), e="happy"), I(700, 1030, 1.15, f=1)], c=PUSH)]
T["S70"] = [S("card", custom=fire_fact, stamp_x=520, stamp_y=300)] * 3
T["S71"] = [S("black", custom=lambda cv, t, u: FX["map"](cv, t, u, "push"), c=PUSH)] * 2
T["S72"] = [S("g22b", custom=lambda cv, t, u: FX["shatter"](cv, t, u),
              fx=[("crowd_front", dict(n=5, y=900, x0=300, x1=1000, k=1.0, drift=60, seed=5, facing=1))], shake=6),
            S("g22b", fx=[("crowd_front", dict(n=6, y=960, x0=200, x1=1100, k=1.1, drift=120, seed=6, facing=1))],
              cast=[H(1350, 1050, 1.15, a="run", f=1, dx=300, e="fear"), Zo(1550, 1050, 0.86, a="run", f=1, dx=300,
                                                                            e="fear")], shake=2)]
T["S73"] = [S("cor_n23", cast=[H(1000, 1040, 1.15, a="run", f=-1, dx=-260, prop="torch", e="fear"),
                               I(1250, 1030, 1.1, a="run", f=-1, dx=-260), O(1480, 1040, 1.15, a="run", f=-1, dx=-260,
                                                                             prop="torch"),
                               Zo(800, 1040, 0.86, a="run", f=-1, dx=-260, e="fear")], shake=2),
            S("cor_n23", fx=[("crowd_front", dict(n=5, y=1000, x0=1000, x1=2000, k=1.05, drift=-130, seed=3))],
              cast=[O(500, 1040, 1.2, a="run", f=-1, dx=-260, prop="torch", e="fear")], shake=2),
            S("cor_n23", cast=four(1040, 1.1, "fear", a="run", f=-1), shake=2)]
T["S74"] = [S("ops22t", cast=[O(1360, 1040, 1.25, f=-1, e="exhausted", armL=(-30, 10), armR=(30, -10))], shake=5,
              c=cam((1.1, 1300, 600), (1.15, 1300, 600))),
            S("ops22t", cast=[O(1360, 1040, 1.3, f=-1, e="exhausted")], fx=[("thud", dict(x=1360, y=600, r0=200, r1=300))],
              c=cam((1.3, 1300, 620), (1.36, 1300, 620)))]
T["S75"] = [S("ops22t", cast=four(1040, 1.05, "exhausted"), fx=[("torch", dict(x=900, y=760, ang=-60, length=600,
                                                                                     s=0.8))], c=PUSH),
            S("ops22t", cast=[I(1100, 1030, 1.2, f=1, back=True)], c=cam((1.3, 1500, 360), (1.4, 1600, 330)))]
T["S76"] = [S("ops24n", cast=[Zo(800, 930, 0.86, a="lie", e="exhausted"), I(1100, 1040, 1.15, f=-1, e="happy",
                                                                            armR=(-60, 20))], c=PUSH),
            S("ops24n", cast=[I(960, 1040, 1.35, f=-1, e="happy", armR=(-80, 20))], c=cam((1.15, 900, 620),
                                                                                          (1.2, 900, 620)))]
T["S77"] = [S("svc", cast=[H(700, 1050, 1.1, a="creep", f=1, dx=80, prop="torch", e="fear"),
                           O(1000, 1050, 1.15, a="creep", f=1, dx=80, prop="torch")], c=PUSH),
            S("svc", cast=[O(960, 1060, 1.35, a="creep", f=1, prop="torch", e="determined")],
              c=cam((1.15, 960, 640), (1.2, 960, 640)))]
T["S78"] = [S("fire", c=PUSH),
            S("fire", cast=[O(1700, 1060, 1.2, f=1, armR=(140, -30), e="happy"), H(1400, 1065, 1.15, f=1)],
              c=cam((1.1, 1300, 560), (1.15, 1350, 560)))]
T["S79"] = [S("fire", custom=lambda cv, t, u: FX["smoke"](cv, t, u, x=300, y=760),
              c=cam((1.6, 700, 700), (1.7, 720, 700)), shake=3),
            S("ap_run_clr", fx=[("wander", dict(n=7, y=720, k=0.42, x0=300, x1=1600, seed=6, drift=-20)),
                                ("engine", dict(x0=-300, x1=300, y=900, s=0.8, dur=4.0))], c=PUSH)]
T["S80"] = [S("ap_run_clr", custom=lambda cv, t, u: FX["carts"](cv, t, u, x0=1060, y=720, dx=800),
              fx=[("engine", dict(x0=500, x1=1100, y=760, s=0.65, dur=3.5))], c=PUSH),
            S("ap_run_clr", custom=lambda cv, t, u: FX["carts"](cv, t, u, x0=1500, y=720, dx=500, t0=0.0),
              fx=[("engine", dict(x0=1150, x1=1500, y=760, s=0.65, dur=3.5))], c=cam((1.2, 960, 760), (1.26, 1000, 760)))]
T["S81"] = [S("ap_run_clr", custom=lambda cv, t, u: FX["truck"](cv, t, u, x=760, y=670, s=0.55, dx=-700),
              fx=[("engine", dict(x0=1250, x1=600, y=720, s=0.6, facing=-1, dur=3.8))], c=PUSH),
            S("ap_run_clr", custom=lambda cv, t, u: FX["truck"](cv, t, u, x=200, y=700, s=0.55, dx=-500, t0=0.0),
              fx=[("engine", dict(x0=650, x1=350, y=720, s=0.6, facing=-1, dur=3.8))], c=cam((1.2, 600, 700),
                                                                                             (1.26, 560, 700)))]
T["S82"] = [S("ap_run_clr", fx=[("engine", dict(x0=960, x1=960, y=780, s=0.7, dur=1.0, shake=False)),
                                ("crowd_front", dict(n=8, y=820, x0=200, x1=1800, k=0.55, drift=25, seed=7, facing=1))],
              c=PUSH),
            S("ap_run_clr", fx=[("engine", dict(x0=960, x1=960, y=780, s=0.7, dur=1.0, shake=False)),
                                ("crowd_front", dict(n=10, y=860, x0=100, x1=1900, k=0.7, drift=35, seed=8))],
              c=cam((1.2, 960, 700), (1.28, 960, 700)))]
T["S83"] = [S("ap_roof", custom=FX["pans"], cast=[I(800, 1040, 1.25, f=1, prop="pan", armR=(170, -20), e="determined"),
                                                  Zo(1100, 1045, 1.0, f=-1, prop="pan", armR=(-170, 20), e="determined")],
              c=PUSH),
            S("ap_run_clr", fx=[("crowd_front", dict(n=8, y=820, x0=200, x1=1800, k=0.55, drift=-60, seed=7, facing=-1)),
                                ("engine", dict(x0=1300, x1=1300, y=780, s=0.7, dur=1.0, shake=False))], c=PUSH),
            S("ap_run_clr", custom=lambda cv, t, u: FX["smoke"](cv, t, u, x=1400, y=700),
              fx=[("engine", dict(x0=1300, x1=1900, y=780, s=0.7, dur=4.0, facing=1))], shake=2,
              c=cam((1.2, 1300, 700), (1.25, 1400, 700)))]
T["S84"] = [S("ap_roof_dawn", cast=four(1050, 1.1, back=True, x0=520, dx=300), c=PUSH),
            S("ap_roof_dawn", c=cam((1.5, 1500, 380), (1.6, 1500, 360)))]
T["S85"] = [S("black", custom=lambda cv, t, u: FX["map"](cv, t, u, "lamp"), c=PUSH),
            S("ops27", cast=[I(960, 1030, 1.25, f=1, prop="marker", armR=(150, -20)), H(1300, 1040, 1.1, f=-1)], c=PUSH)]
T["S86"] = [S("card", custom=lamp_fact, stamp_x=1600, stamp_y=250)] * 4
T["S87"] = [S("ap_twr_dusk", c=cam((1.0, 1100, 700), (1.08, 1100, 640))),
            S("ap_twr_dusk", c=cam((1.9, 1100, 330), (2.05, 1100, 320)))]
T["S88"] = [S("black", custom=lambda cv, t, u: FX["map"](cv, t, u, "stairs"), c=PUSH),
            S("ops27", cast=four(1040, 1.05, "determined", back=True), c=PUSH)]
T["S89"] = [S("cor_n23", cast=[H(700, 1040, 1.15, a="creep", f=1, dx=60, prop="torch"), O(1000, 1040, 1.15, a="creep",
                                                                                          f=1, dx=60, prop="torch"),
                               I(400, 1030, 1.1, a="creep", f=1, dx=60)], c=PUSH),
            S("black", custom=lambda cv, t, u: FX["hand27"](cv, t, u), c=PUSH)]
T["S90"] = [S("black", custom=GLASS(crack=(980, 400, 1.0, 1.7), sway=1.6), shake=2, c=cam((1.0, 960, 540), (1.06, 960, 520))),
            S("g29n", custom=dead_at_glass(8, 1.25, 700), cast=four(1045, 1.2, "fear", back=True, x0=520, dx=290))]
T["S92"] = [S("stairs", cast=[O(560, 1000, 0.95, a="creep", f=1, dx=60), H(780, 960, 0.9, a="creep", f=1, dx=60),
                              I(1000, 920, 0.9, a="creep", f=1, dx=60), Zo(1200, 890, 0.75, a="creep", f=1, dx=60)], c=PUSH),
            S("stairs", cast=[H(900, 1060, 1.3, a="creep", f=1, dx=40, e="fear")], c=cam((1.1, 900, 640), (1.15, 900, 600)))]
T["S93"] = [S("tower_n", cast=[Z(300, 1000, 1.15, a="idle", f=1), Z(700, 1010, 1.2, a="idle", f=-1, seed=3),
                               Z(1150, 1000, 1.15, a="idle", f=1, seed=5), Z(1500, 1010, 1.2, a="idle", f=-1, seed=6),
                               Z(1800, 1000, 1.1, a="idle", f=-1, seed=2)], c=PUSH),
            S("stairs", cast=[H(800, 1060, 1.3, e="fear", f=1), I(1100, 1050, 1.25, e="fear", f=1)],
              c=cam((1.1, 960, 640), (1.15, 960, 640)))]
T["S94"] = [S("stairs", cast=[O(900, 1060, 1.3, f=-1, armR=(-150, -40), e="determined")],
              fx=[("can_throw", dict(x0=760, y0=760, x1=200, y1=1080))], c=PUSH),
            S("stairs", fx=[("crowd_front", dict(n=5, y=1060, x0=900, x1=1700, k=1.1, drift=-180, seed=4))], c=PUSH),
            S("tower_n", cast=[I(1500, 1040, 1.3, f=1, prop="lamp", armR=(100, -10), e="determined"),
                               H(1150, 1050, 1.2, f=1)], c=cam((1.1, 1400, 600), (1.16, 1450, 600)))]
T["S95"] = [S("tower_dawn", fx=[("dot_light", dict(x=1500, y=300))], cast=four(1060, 1.1, back=True, x0=480, dx=300),
              c=PUSH),
            S("tower_dawn", fx=[("dot_light", dict(x=1500, y=300))], c=cam((1.6, 1450, 330), (1.7, 1480, 320)))]
T["S96"] = [S("black", custom=lambda cv, t, u: FX["hand27"](cv, t, u, write=False, glow=True), c=PUSH),
            S("tower_dawn", fx=[("plane", dict(x0=1900, y0=470, x1=1300, y1=490, s0=0.08, s1=0.12, dur=4.0, facing=-1,
                                               gear=False))],
              cast=[Zo(700, 1060, 1.1, f=1, back=True)], c=PUSH)]
T["S97"] = [S("tower_dawn", cast=[I(800, 1060, 1.4, f=1, prop="lamp_on", armR=(105, -10), e="determined")],
              c=cam((1.0, 960, 560), (1.06, 1000, 540))),
            S("ap_run_dawn", fx=[("beam", dict(x0=1700, y0=230, x1=200, y1=200, spread=180, t0=0.2))],
              c=cam((1.0, 960, 540), (1.05, 900, 520)))]
T["S98"] = [S("ap_run_dawn", fx=[("plane_rock", dict(x=760, y=260, s=0.55, dx=20))], c=PUSH),
            S("ap_run_dawn", fx=[("plane_rock", dict(x=960, y=300, s=1.0))], c=cam((1.1, 960, 300), (1.16, 960, 320)))]
T["S99"] = [S("ap_run_dawn", fx=[("plane", dict(x0=2300, y0=260, x1=900, y1=640, s0=0.35, s1=0.7, dur=4.2, facing=-1))],
              c=PUSH),
            S("ap_run_dawn", custom=lambda cv, t, u: FX["smoke"](cv, t, u, x=1400, y=700),
              fx=[("plane", dict(x0=1200, y0=700, x1=700, y1=700, s0=0.75, s1=0.75, dur=4.0, facing=-1))], shake=2)]
T["S100"] = [S("ap_run_dawn", fx=[("plane", dict(x0=1500, y0=640, x1=1500, y1=640, s0=0.5, s1=0.5, dur=1, facing=-1)),
                                  ("crowd_front", dict(n=5, y=1000, x0=-300, x1=400, k=0.95, drift=110, seed=9, facing=1))],
               cast=[H(700, 1040, 1.1, a="run", f=1, dx=240, e="fear"), I(900, 1030, 1.05, a="run", f=1, dx=240),
                     O(500, 1040, 1.1, a="run", f=1, dx=240), Zo(1100, 1040, 0.86, a="run", f=1, dx=240)], shake=2),
             S("ap_run_dawn", fx=[("plane", dict(x0=1500, y0=640, x1=1500, y1=640, s0=0.5, s1=0.5, dur=1, facing=-1))],
               cast=[Zo(800, 1050, 1.0, a="run", f=1, dx=300, e="determined", back=False),
                     O(600, 1050, 1.25, a="run", f=1, dx=300)], c=cam((1.15, 900, 640), (1.2, 1000, 640)))]
T["S101"] = [S("ap_g2_dawn", cast=[O(330, 1010, 1.2, f=1, armL=(160, 10), armR=(170, -10), e="determined"),
                                   Zo(430, 820, 0.86, f=1, e="happy"), I(560, 760, 1.0, f=-1, armR=(-120, -40)),
                                   H(200, 1030, 1.15, f=1, armR=(150, -20), e="fear")], c=cam((1.25, 450, 760),
                                                                                             (1.3, 450, 740))),
             S("ap_g2_dawn", cast=[I(560, 760, 1.0, f=-1, armR=(-150, -20)), H(470, 850, 1.0, f=1, armR=(150, -20))],
               fx=[("crowd_front", dict(n=4, y=960, x0=-300, x1=200, k=0.9, drift=60, seed=9, facing=1))],
               c=cam((1.3, 500, 720), (1.36, 520, 700)))]
T["S102"] = [S("black", custom=FX["porthole"], twos=False)] * 3
T["S103"] = [S("cabin", cast=[I(520, 1060, 1.1, a="sit", f=1, e="exhausted"), H(820, 1060, 1.1, a="sit", f=1,
                                                                                e="happy"),
                              O(1140, 1060, 1.15, a="sit", f=-1, e="happy"), Zo(1420, 1060, 0.86, a="sit", f=-1,
                                                                                e="happy")], c=PUSH),
             S("cabin", cast=[H(960, 1060, 1.35, a="sit", f=1, e="exhausted")], c=cam((1.1, 960, 640), (1.15, 960, 640))),
             S("cabin", cast=four(1060, 1.05, "happy", a="sit"), c=PUSH)]
T["S104"] = [S("cabin", cast=[Zo(900, 1060, 1.3, a="sit", f=-1, e="exhausted", prop="tag", head=18, lean=8)],
               c=cam((1.1, 900, 640), (1.16, 900, 640))),
             S("black", custom=lambda cv, t, u: FX["tag"](cv, t, u, point=False), c=PUSH)]
T["S105"] = [S("card", custom=lambda cv, t, u: cards.choice_cards(cv, t, "A: CLIMB TONIGHT", "B: WAIT FOR LIGHT",
                                                                    ill_night, ill_dawn)),
             S("cabin", cast=four(1060, 1.05, "happy", a="sit"), c=PUSH)]
T["S106"] = [S("card", custom=end_card, texts=[dict(text="NEXT EPISODE", x=680, y=160, size=84, t0=0.15)])] * 3


def build(sid):
    s = SC[sid]
    entries = shots_of(sid)
    specs = list(T.get(sid, []))
    if s["type"] == "choice":
        a, b = ILL.get(sid, (None, None))
        specs = [choice_spec(sid, a, b)[0]] + specs
    out = []
    for i, e in enumerate(entries):
        if e.get("hold"):
            a, b = ILL.get(sid, (None, None))
            spec = choice_spec(sid, a, b)[1]
        elif specs:
            spec = dict(specs[min(i, len(specs) - 1)])
            if i >= len(specs) and s["type"] == "choice":   # never crop the choice cards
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
