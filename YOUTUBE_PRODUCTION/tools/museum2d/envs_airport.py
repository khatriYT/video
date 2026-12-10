"""Airport environments (Visual Bible S1E4 §4): Kestrel Bay Airport (fictional, invented airline and place names).
Every plate: three depth layers, a visible light source, no featureless 240x270 cell, variation in repeats.
Vehicles and the airliner are drawn by functions so scenes can also use them as moving sprites.
"""
import math
import random

from envs import _done
from envs_mall import L_mall, floor_tiles, monitor, tally_board, trolley, _ceiling_lights
from gfx import Canvas
from props import ctext

INK = "#1E1A2A"
SKY = {"day": [(0, "#7FB4E8"), (1, "#D8E8F4")], "evening": [(0, "#3A3A6A"), (0.55, "#B86A7A"), (1, "#F0A870")],
       "night": [(0, "#070A1C"), (1, "#1C2244")], "dawn": [(0, "#5A5A9A"), (0.5, "#E8A0A8"), (1, "#FFC890")],
       "dusk": [(0, "#2A2A58"), (0.6, "#7A4A6A"), (1, "#D88060")]}
TARMAC = {"day": ("#7A7E84", "#56595F"), "evening": ("#5A5A66", "#3A3A46"), "night": ("#2A2C36", "#1A1C24"),
          "dawn": ("#6A6470", "#4A4652"), "dusk": ("#4A4654", "#2E2C38")}
LIGHTS = {"day": ("#D4D8DE", [(1500, 80, 1300, "#FFF6E0", 0.5)]),
          "evening": ("#B8A0A8", [(1500, 420, 1100, "#FFB070", 0.5)]),
          "night": ("#4A5476", [(960, 200, 900, "#9FB4FF", 0.35), (300, 380, 500, "#FFD9A0", 0.25)]),
          "dawn": ("#C8B8B8", [(1450, 460, 1200, "#FFC890", 0.6)]),
          "dusk": ("#8A7888", [(1500, 440, 1000, "#FF9A70", 0.45)])}
DEST = [("07:40", "KB 214", "PORT ELLIS", "3"), ("08:05", "KB 330", "NORTHAVEN", "6"), ("08:20", "KB 118", "CALDER CITY", "9"),
        ("08:45", "KB 402", "SAN MERIDA", "14"), ("09:10", "KB 077", "OSTRA BAY", "2"), ("09:30", "KB 251", "LINDHOLM", "11"),
        ("09:55", "KB 509", "VALE CROSS", "5"), ("10:15", "KB 623", "ASHFORD NORTH", "8")]


def night_of(sky):
    return sky in ("night", "evening", "dusk")


# ------------------------------------------------------------------ vehicles and buildings
def plane(cv, L, x, y, s=1.0, facing=1, stairs=None, lit=False, gear=True, shadow=True):
    """Side view of a Kestrel Air narrow-body. (x, y) = mid-fuselage at ground line. stairs: None / 'rear' / 'front'."""
    X = lambda dx: x + facing * dx * s          # noqa: E731
    Y = lambda dy: y + dy * s                   # noqa: E731
    P = lambda pts: [(X(a), Y(b)) for a, b in pts]   # noqa: E731
    if shadow:
        cv.soft([("ellipse", x, y + 4 * s, 520 * s, 22 * s)], "#000000", blur=12 * s, alpha=0.35)
    cv.paint([("poly", P([(-470, -235), (-560, -430), (-505, -432), (-370, -235)]))], "#1E5AA8", L, outline=4 * s)
    cv.flat([("poly", P([(-500, -380), (-470, -330), (-430, -350), (-462, -362)]))], "#FFFFFF")       # bird mark
    cv.paint([("poly", P([(-480, -175), (-560, -165), (-470, -150)]))], "#C8CCD4", L, outline=3 * s)   # stabiliser
    cv.paint([("rrect", X(-480) if facing > 0 else X(430), Y(-235), X(430) if facing > 0 else X(-480), Y(-110), 60 * s),
              ("ellipse", X(430), Y(-172), 92 * s, 62 * s),
              ("poly", P([(-470, -235), (-640, -205), (-628, -186), (-470, -112)]))], "#F2F2F0", L, outline=4.5 * s)
    cv.flat([("poly", P([(-470, -140), (430, -140), (470, -128), (440, -112), (-470, -112)]))], "#C8CCD4", alpha=0.9)
    cv.flat([("line", [(X(-560), Y(-196)), (X(480), Y(-170))], 6 * s)], "#E5533D")
    for i in range(24):                                                    # cabin windows
        wx = -400 + i * 34
        cv.flat([("rrect", min(X(wx), X(wx + 16)), Y(-214), max(X(wx), X(wx + 16)), Y(-196), 6 * s)],
                "#FFE6A0" if lit and i % 3 else "#2A3448")
    cv.flat([("poly", P([(440, -205), (500, -195), (510, -182), (448, -186)]))], "#1E2A40")              # cockpit
    for dx in (-430, 380):                                                 # doors
        cv.flat([("line", [(X(dx), Y(-222)), (X(dx), Y(-126)), (X(dx + 30), Y(-126)), (X(dx + 30), Y(-222)),
                           (X(dx), Y(-222))], 2.5 * s)], "#8A8E96")
    if gear:
        for gx, gw in ((330, 1), (-90, 2)):
            cv.flat([("line", [(X(gx), Y(-115)), (X(gx), Y(-24))], 7 * s)], "#5A5E66")
            for j in range(gw):
                cv.paint([("ellipse", X(gx + j * 30 - 15 * (gw - 1)), Y(-20), 22 * s, 22 * s)], "#2A2A30", L,
                         outline=3 * s)
    cv.paint([("poly", P([(-60, -138), (110, -138), (-300, -70), (-350, -72)]))], "#D8DCE0", L, outline=4 * s)   # wing
    cv.paint([("rrect", min(X(-120), X(80)), Y(-118), max(X(-120), X(80)), Y(-70), 24 * s)], "#C8CCD4", L,
             outline=4 * s)                                                # engine
    cv.flat([("ellipse", X(80), Y(-94), 10 * s, 22 * s)], "#2A2E36")
    cv.flat([("line", [(X(-110), Y(-110)), (X(60), Y(-110))], 3 * s)], "#E5533D")
    if stairs:
        dx = -400 if stairs == "rear" else 380
        sx0, sx1 = X(dx + 15), X(dx + 15 - 200 * (1 if stairs == "rear" else -1))
        cv.paint([("poly", [(sx0, Y(-126)), (sx1, Y(0)), (sx1 + facing * 40 * s * (1 if stairs == "rear" else -1),
                                                           Y(0)), (sx0 + facing * 34 * s, Y(-126))])],
                 "#E8E4DC", L, outline=3.5 * s)
        for j in range(8):
            fy = -126 + j * 15.7
            fx = sx0 + (sx1 - sx0) * j / 8
            cv.flat([("line", [(fx, Y(fy)), (fx + facing * 34 * s, Y(fy))], 2.5 * s)], "#8A8E96")
        cv.flat([("line", [(sx0, Y(-150)), (sx1, Y(-30))], 3 * s)], "#5A5E66")


def plane_front(cv, L, x, y, s=1.0, roll=0.0, lights=True):
    """Head-on airliner in the sky (S98): wings rotate by roll degrees."""
    a = math.radians(roll)
    ca, sa = math.cos(a), math.sin(a)
    R = lambda px, py: (x + (px * ca - py * sa) * s, y + (px * sa + py * ca) * s)   # noqa: E731
    cv.paint([("poly", [R(-430, 10), R(-40, -6), R(40, -6), R(430, 10), R(430, 22), R(40, 18), R(-40, 18),
                        R(-430, 22)])], "#D8DCE0", L, outline=3 * s)
    cv.paint([("poly", [R(-150, -30), R(150, -30), R(150, -18), R(-150, -18)])], "#C8CCD4", L, outline=2.5 * s)
    cv.paint([("poly", [R(-8, -40), R(-4, -160), R(4, -160), R(8, -40)])], "#1E5AA8", L, outline=3 * s)
    for ex in (-160, 160):
        cx, cy = R(ex, 40)
        cv.paint([("ellipse", cx, cy, 30 * s, 30 * s)], "#C8CCD4", L, outline=3 * s)
        cv.flat([("ellipse", cx, cy, 18 * s, 18 * s)], "#2A2E36")
    cv.paint([("ellipse", x, y, 52 * s, 56 * s)], "#F2F2F0", L, outline=3.5 * s)
    cv.flat([("poly", [R(-30, -16), R(30, -16), R(24, -2), R(-24, -2)])], "#1E2A40")
    if lights:
        for px in (-430, 430):
            lx, ly = R(px, 14)
            cv.soft([("ellipse", lx, ly, 14 * s, 14 * s)], "#FF4A4A" if px < 0 else "#5CFF8A", blur=10 * s, alpha=0.9,
                    add=True)
        cv.soft([("ellipse", x, y + 40 * s, 26 * s, 20 * s)], "#FFF4D0", blur=16 * s, alpha=0.9, add=True)


def tower(cv, L, x, ground, s=1.0, lit=False, dead=False, night=False):
    """Control tower: tapered concrete shaft, balcony, octagonal glass cab, antenna mast, red top light."""
    top = ground - 760 * s
    cv.paint([("poly", [(x - 60 * s, ground), (x - 42 * s, top + 170 * s), (x + 42 * s, top + 170 * s),
                        (x + 60 * s, ground)])], "#B8B4AC" if not night else "#4A4A58", L, outline=4 * s, tex=0.06)
    for j in range(8):                                                     # stair windows up the shaft
        wy = ground - 80 * s - j * 64 * s
        cv.flat([("rrect", x - 8 * s, wy - 22 * s, x + 8 * s, wy, 2 * s)], "#2A3040" if not lit else "#FFE6A0")
    cv.paint([("rrect", x - 110 * s, top + 150 * s, x + 110 * s, top + 176 * s, 4 * s)], "#8A8680", L, outline=3 * s)
    cv.paint([("poly", [(x - 130 * s, top + 60 * s), (x + 130 * s, top + 60 * s), (x + 104 * s, top + 150 * s),
                        (x - 104 * s, top + 150 * s)])], "#D8D4CC" if not night else "#3A3A48", L, outline=4 * s)
    glass = "#FFD890" if lit else ("#2A3448" if night else "#5A7A98")
    cv.flat([("poly", [(x - 118 * s, top + 70 * s), (x + 118 * s, top + 70 * s), (x + 100 * s, top + 138 * s),
                       (x - 100 * s, top + 138 * s)])], glass)
    for j in range(7):
        mx = x - 104 * s + j * 34.6 * s
        cv.flat([("line", [(mx + 8 * s, top + 70 * s), (mx + 4 * s * (1 if j < 3 else -1) + 8 * s, top + 138 * s)],
                  3 * s)], "#4A4E56")
    if dead:                                                               # silhouettes standing in the cab
        for j, dx in enumerate((-70, -20, 40, 80)):
            cv.flat([("ellipse", x + dx * s, top + 92 * s, 9 * s, 10 * s),
                     ("rrect", x + (dx - 10) * s, top + 102 * s, x + (dx + 10) * s, top + 138 * s, 4 * s)], "#141820")
            cv.soft([("ellipse", x + (dx - 3) * s, top + 90 * s, 3 * s, 2 * s), ("ellipse", x + (dx + 3) * s,
                     top + 90 * s, 3 * s, 2 * s)], "#C8FF6A", blur=4 * s, alpha=0.8, add=True)
    cv.paint([("rrect", x - 120 * s, top + 30 * s, x + 120 * s, top + 62 * s, 6 * s)], "#8A8680", L, outline=3 * s)
    cv.flat([("line", [(x, top + 30 * s), (x, top - 60 * s)], 5 * s)], "#5A5E66")
    cv.flat([("line", [(x - 30 * s, top - 20 * s), (x + 30 * s, top - 20 * s)], 3 * s)], "#5A5E66")
    cv.soft([("ellipse", x, top - 62 * s, 8 * s, 8 * s)], "#FF4A4A", blur=8 * s, alpha=0.9 if not lit else 0.4, add=True)


def fire_engine(cv, L, x, y, s=1.0, facing=1, beacons=0.0):
    """Airport crash tender: yellow body, big cab, roof monitor nozzle, 3 axles, red beacons (beacons = phase)."""
    X = lambda dx: x + facing * dx * s          # noqa: E731
    Y = lambda dy: y + dy * s                   # noqa: E731
    lo = lambda a, b: (min(X(a), X(b)), max(X(a), X(b)))   # noqa: E731
    cv.soft([("ellipse", x, y, 330 * s, 18 * s)], "#000000", blur=10 * s, alpha=0.35)
    a, b = lo(-300, 180)
    cv.paint([("rrect", a, Y(-210), b, Y(-50), 14 * s)], "#E8C430", L, outline=4.5 * s, tex=0.04)
    a, b = lo(170, 320)
    cv.paint([("rrect", a, Y(-230), b, Y(-50), 26 * s)], "#E8C430", L, outline=4.5 * s)
    a, b = lo(200, 306)
    cv.flat([("rrect", a, Y(-214), b, Y(-150), 12 * s)], "#2A3A50")
    cv.soft([("rrect", a, Y(-214), b, Y(-190), 8 * s)], "#FFFFFF", blur=6 * s, alpha=0.25, add=True)
    for dx in (-260, -150, -40, 60):                                       # locker doors
        a, b = lo(dx, dx + 96)
        cv.flat([("rrect", a, Y(-190), b, Y(-80), 6 * s)], "#D8B428")
        cv.flat([("line", [(X(dx + 48), Y(-140)), (X(dx + 70), Y(-140))], 4 * s)], "#8A7420")
    cv.flat([("line", [(X(-300), Y(-100)), (X(320), Y(-100))], 10 * s)], "#D7263D")
    cv.flat([("line", [(X(-300), Y(-100)), (X(320), Y(-100))], 3 * s)], "#FFFFFF")
    a, b = lo(120, 190)
    cv.paint([("rrect", a, Y(-260), b, Y(-228), 6 * s)], "#C8CCD4", L, outline=3 * s)   # roof monitor
    cv.flat([("line", [(X(155), Y(-248)), (X(250), Y(-272))], 9 * s)], "#C8CCD4")
    for bx in (190, 300):
        on = (math.sin(beacons * 9 + bx) > 0) if beacons else False
        cv.paint([("rrect", X(bx) - 14 * s, Y(-246), X(bx) + 14 * s, Y(-230), 4 * s)], "#D7263D", L, outline=2 * s)
        if on:
            cv.soft([("ellipse", X(bx), Y(-238), 40 * s, 26 * s)], "#FF3A3A", blur=16 * s, alpha=0.8, add=True)
    for wx in (-230, -90, 240):
        cv.paint([("ellipse", X(wx), Y(-40), 44 * s, 44 * s)], "#26262C", L, outline=4 * s)
        cv.flat([("ellipse", X(wx), Y(-40), 18 * s, 18 * s)], "#A8ACB4")


def fuel_truck(cv, L, x, y, s=1.0, facing=1):
    X = lambda dx: x + facing * dx * s          # noqa: E731
    Y = lambda dy: y + dy * s                   # noqa: E731
    lo = lambda a, b: (min(X(a), X(b)), max(X(a), X(b)))   # noqa: E731
    cv.soft([("ellipse", x, y, 360 * s, 16 * s)], "#000000", blur=10 * s, alpha=0.35)
    a, b = lo(-360, 170)
    cv.paint([("rrect", a, Y(-180), b, Y(-60), 60 * s)], "#ECECE8", L, outline=4.5 * s)
    cv.flat([("line", [(X(-340), Y(-120)), (X(150), Y(-120))], 12 * s)], "#2A6AC8")
    ctext(cv, "JET A-1", X(-100), Y(-150), int(30 * s), "#2A2E3A")
    a, b = lo(180, 330)
    cv.paint([("rrect", a, Y(-190), b, Y(-50), 20 * s)], "#2A6AC8", L, outline=4.5 * s)
    a, b = lo(220, 310)
    cv.flat([("rrect", a, Y(-176), b, Y(-120), 10 * s)], "#2A3A50")
    for wx in (-300, -200, 250):
        cv.paint([("ellipse", X(wx), Y(-40), 38 * s, 38 * s)], "#26262C", L, outline=4 * s)
        cv.flat([("ellipse", X(wx), Y(-40), 14 * s, 14 * s)], "#A8ACB4")
    cv.soft([("ellipse", X(330), Y(-200), 12 * s, 10 * s)], "#FFA030", blur=8 * s, alpha=0.8, add=True)


SUIT = ["#C8402F", "#2A6AC8", "#3A3E46", "#E8C440", "#4A8A5A", "#8A4AB4", "#E87A2A", "#5A5E66"]


def suitcase(cv, L, x, y, w, h, col, handle=True):
    cv.paint([("rrect", x - w / 2, y - h, x + w / 2, y, min(w, h) * 0.12)], col, L, outline=3)
    cv.flat([("line", [(x - w / 2 + 6, y - h * 0.5), (x + w / 2 - 6, y - h * 0.5)], 2)], "#000000", alpha=0.25)
    if handle:
        cv.flat([("line", [(x - w * 0.15, y - h - 2), (x - w * 0.15, y - h - 12), (x + w * 0.15, y - h - 12),
                           (x + w * 0.15, y - h - 2)], 3)], "#2A2A30")


def bag_cart(cv, L, x, y, s=1.0, seed=0, load=True, ang=0.0):
    r = random.Random(seed)
    cv.soft([("ellipse", x, y, 130 * s, 10 * s)], "#000000", blur=8 * s, alpha=0.3)
    if load:
        for i in range(4):
            w, h = r.uniform(50, 80) * s, r.uniform(60, 90) * s
            suitcase(cv, L, x - 85 * s + i * 56 * s, y - 34 * s - r.uniform(0, 6) * s, w, h, r.choice(SUIT), False)
    cv.paint([("rrect", x - 130 * s, y - 40 * s, x + 130 * s, y - 24 * s, 3 * s)], "#5A6070", L, outline=3 * s)
    for dx in (-130, 130):
        cv.flat([("line", [(x + dx * s, y - 24 * s), (x + dx * s, y - 110 * s)], 5 * s)], "#4A505C")
    cv.flat([("line", [(x - 130 * s, y - 110 * s), (x + 130 * s, y - 110 * s)], 4 * s)], "#4A505C")
    for dx in (-100, 100):
        cv.paint([("ellipse", x + dx * s, y - 12 * s, 13 * s, 13 * s)], "#26262C", L, outline=2.5 * s)
    cv.flat([("line", [(x + 130 * s, y - 30 * s), (x + 170 * s, y - 20 * s)], 4 * s)], "#3A3E46")


def tug(cv, L, x, y, s=1.0, facing=1):
    X = lambda dx: x + facing * dx * s          # noqa: E731
    lo = lambda a, b: (min(X(a), X(b)), max(X(a), X(b)))   # noqa: E731
    a, b = lo(-80, 90)
    cv.paint([("rrect", a, y - 70 * s, b, y - 20 * s, 10 * s)], "#E8C430", L, outline=3.5 * s)
    a, b = lo(-70, -10)
    cv.paint([("rrect", a, y - 110 * s, b, y - 70 * s, 6 * s)], "#2A2A30", L, outline=3 * s)
    cv.flat([("line", [(X(30), y - 70 * s), (X(10), y - 110 * s)], 4 * s)], "#2A2A30")
    cv.flat([("ellipse", X(10), y - 112 * s, 14 * s, 5 * s)], "#2A2A30")
    for wx in (-50, 60):
        cv.paint([("ellipse", X(wx), y - 18 * s, 20 * s, 20 * s)], "#26262C", L, outline=3 * s)
    cv.soft([("ellipse", X(-90), y - 100 * s, 10 * s, 10 * s)], "#FFA030", blur=8 * s, alpha=0.8, add=True)


def seat_row(cv, L, x0, y, n=5, s=1.0, night=False, items=None, seed=0):
    """Row of black airport seats on a steel beam; items: coats/blankets on some seats."""
    r = random.Random(seed)
    cv.paint([("rrect", x0, y - 20 * s, x0 + n * 92 * s, y - 8 * s, 3 * s)], "#8A8E96", L, outline=2.5 * s)
    for i in range(n):
        sx = x0 + i * 92 * s
        cv.paint([("rrect", sx + 4 * s, y - 150 * s, sx + 86 * s, y - 60 * s, 14 * s),
                  ("rrect", sx + 4 * s, y - 66 * s, sx + 86 * s, y - 40 * s, 8 * s)], "#2A2C34", L, outline=3 * s)
        cv.flat([("line", [(sx + 2 * s, y - 70 * s), (sx + 2 * s, y - 40 * s)], 5 * s)], "#8A8E96")
        if items and r.random() < items:
            col = r.choice(["#3E6A9A", "#9A4A3E", "#4A7A4A", "#C8A048", "#7A5AA0"])
            cv.paint([("poly", [(sx + 6 * s, y - 120 * s), (sx + 84 * s, y - 132 * s), (sx + 90 * s, y - 40 * s),
                                (sx + 2 * s, y - 36 * s)])], col, L, outline=3 * s, tex=0.08)
    for lx in (x0 + 20 * s, x0 + n * 92 * s - 20 * s):
        cv.flat([("line", [(lx, y - 8 * s), (lx, y + 30 * s)], 6 * s)], "#5A5E66")


# ------------------------------------------------------------------ outside views
def airfield(cv, L, sky, horizon=520, tower_x=1640, tower_s=0.55, tower_lit=False, tower_dead=False, terminal=True,
             runway=True, seed=1, runway_lights=False):
    """Sky + far airfield: hills, terminal block, tower, far runway with edge lights, tarmac."""
    night = night_of(sky)
    cv.vgrad(SKY[sky], 0, horizon)
    r = random.Random(seed)
    if sky in ("night",):
        for _ in range(120):
            cv.flat([("ellipse", r.uniform(0, 1920), r.uniform(0, horizon - 60), 1.4, 1.4)], "#FFFFFF",
                    alpha=r.uniform(0.3, 0.9))
    if sky == "dawn":
        cv.soft([("ellipse", 1450, horizon - 10, 260, 120)], "#FFE8B0", blur=50, alpha=0.9, add=True)
    if sky == "evening" or sky == "dusk":
        cv.soft([("ellipse", 1500, horizon, 320, 120)], "#FFB070", blur=60, alpha=0.7, add=True)
    if sky in ("day", "dawn", "evening"):
        for i in range(6):
            x, y, w = r.uniform(0, 1920), r.uniform(40, horizon - 180), r.uniform(140, 320)
            cv.soft([("ellipse", x, y, w, w * 0.2)], "#FFFFFF" if sky == "day" else "#FFD8C8", blur=16, alpha=0.55)
    hill = {"day": "#7A9A8A", "evening": "#5A4A68", "night": "#141830", "dawn": "#6A6A8A", "dusk": "#3A3050"}[sky]
    pts = [(0, horizon)] + [(i * 120, horizon - 40 - 30 * math.sin(i * 0.9 + seed) - r.uniform(0, 20))
                            for i in range(17)] + [(1920, horizon)]
    cv.flat([("poly", pts)], hill)
    tm, tm2 = TARMAC[sky]
    cv.vgrad([(0, tm), (1, tm2)], horizon, 1080)
    if terminal:
        cv.paint([("rrect", 60, horizon - 70, 700, horizon, 4)], "#C8C4BC" if not night else "#3A3A48", L, outline=3)
        cv.flat([("rrect", 70, horizon - 56, 690, horizon - 30, 0)], "#5A7A98" if not night else "#2A2E40")
        cv.paint([("poly", [(60, horizon - 70), (380, horizon - 100), (700, horizon - 70)])], "#A8A49C" if not night
                 else "#2E2E3A", L, outline=3)
    if runway:
        cv.flat([("poly", [(0, horizon + 22), (1920, horizon + 14), (1920, horizon + 40), (0, horizon + 52)])],
                "#3A3C42" if not night else "#16181E")
        for i in range(24):
            x = 40 + i * 80
            cv.flat([("line", [(x, horizon + 32 - i * 0.3), (x + 40, horizon + 32 - i * 0.3)], 2)], "#E8E8E0",
                    alpha=0.6)
            if runway_lights:
                cv.soft([("ellipse", x, horizon + 18, 4, 3), ("ellipse", x, horizon + 50, 4, 3)], "#FFE8A0", blur=5,
                        alpha=0.9, add=True)
    if tower_x is not None:
        tower(cv, L, tower_x, horizon + 30, tower_s, lit=tower_lit, dead=tower_dead, night=night)
    if night:                                                              # apron floodlight masts
        for mx in (420, 1180):
            cv.flat([("line", [(mx, horizon + 40), (mx, horizon - 150)], 4)], "#2A2E3A")
            cv.flat([("rrect", mx - 24, horizon - 162, mx + 24, horizon - 148, 2)], "#2A2E3A")
            cv.soft([("ellipse", mx, horizon - 150, 34, 14)], "#FFE6B0", blur=12, alpha=0.9, add=True)
            cv.soft([("poly", [(mx - 20, horizon - 148), (mx + 20, horizon - 148), (mx + 260, horizon + 160),
                               (mx - 260, horizon + 160)])], "#FFE6B0", blur=40, alpha=0.12, add=True)
    for i in range(10):                                                    # edge-light stubs on the grass
        cv.flat([("line", [(80 + i * 190, horizon + 70), (80 + i * 190, horizon + 60)], 3)], "#8A8E96")


def runway_27(cv, L, sky, horizon=470, blocked=False, carts_off=0.0, truck_off=0.0):
    """Low view down runway 27: perspective edges, threshold bars, the big painted 27, centreline, grass verges."""
    night = night_of(sky)
    airfield(cv, L, sky, horizon, tower_x=1700, tower_s=0.62, runway=False)
    grass = {"day": "#6A8A5A", "evening": "#4A5048", "night": "#141A18", "dawn": "#5A6A58", "dusk": "#3A4038"}[sky]
    cv.flat([("poly", [(0, horizon), (1920, horizon), (1920, 1080), (0, 1080)])], grass)
    vp = (960, horizon)
    cv.flat([("poly", [(vp[0] - 30, horizon), (vp[0] + 30, horizon), (1920 + 700, 1080), (-700, 1080)])],
            TARMAC[sky][0])
    paint = "#F4F2EA" if not night else "#8A8C94"
    for i in range(10):                                                    # threshold piano keys
        u0, u1 = -0.9 + i * 0.19, -0.9 + i * 0.19 + 0.11
        cv.flat([("poly", [(960 + u0 * 1300, 1080), (960 + u1 * 1300, 1080), (960 + u1 * 900, 990),
                           (960 + u0 * 900, 990)])], paint, alpha=0.9)
    for (ch, cx) in (("2", 800), ("7", 1120)):                             # the big 27, foreshortened
        ctext(cv, ch, cx, 870, 230, paint, alpha=0.95)
    for i in range(8):                                                     # centreline dashes into the distance
        f0, f1 = 0.62 - i * 0.075, 0.62 - i * 0.075 - 0.035
        y0, y1 = horizon + (1080 - horizon) * f0, horizon + (1080 - horizon) * f1
        w0, w1 = 10 * f0, 10 * f1
        cv.flat([("poly", [(960 - w0, y0), (960 + w0, y0), (960 + w1, y1), (960 - w1, y1)])], paint, alpha=0.8)
    for side in (-1, 1):                                                   # edge lights
        for i in range(9):
            f = 0.05 + i * 0.11
            y = horizon + (1080 - horizon) * f
            x = 960 + side * (30 + (1630 - 30) * f)
            cv.flat([("rrect", x - 4, y - 10 * f - 4, x + 4, y, 2)], "#8A8E96")
            if night:
                cv.soft([("ellipse", x, y - 10 * f - 4, 6 * f + 2, 4 * f + 2)], "#FFE8A0", blur=6, alpha=0.6, add=True)
    if blocked:
        fuel_truck(cv, L, 760 - truck_off * 900, horizon + 200, 0.55, facing=1)
        for i in range(5):
            cx = 1060 + i * 150 + carts_off * (600 + i * 60)
            bag_cart(cv, L, cx, horizon + 250 + (i % 2) * 20, 0.6, seed=i)
    # foreground grass tufts
    r = random.Random(4)
    for _ in range(60):
        gx = r.choice((r.uniform(0, 300), r.uniform(1620, 1920)))
        gy = r.uniform(900, 1080)
        cv.flat([("line", [(gx, gy), (gx + r.uniform(-8, 8), gy - r.uniform(14, 30))], 3)],
                "#4A6A3A" if not night else "#0E1410")


def plate_apron(sky="day", view="gate2", blocked=True, dead_tower=False):
    """view gate2: Kestrel Air jet at Gate 2 with stairs; runway: low view of 27; tower: tower from below;
    roof: from the ops roof over the apron; wide: night airfield from the terminal (hook)."""
    cv = Canvas(seed=611)
    night = night_of(sky)
    L = L_mall(night)
    if view == "runway":
        runway_27(cv, L, sky, blocked=blocked)
        return _done(cv, LIGHTS[sky], bloom=(0.85, 24, 0.3))
    if view == "tower":
        cv.vgrad(SKY[sky], 0, 1080)
        if sky == "dusk":
            cv.soft([("ellipse", 400, 900, 500, 260)], "#FF9A70", blur=80, alpha=0.6, add=True)
        tower(cv, L, 1100, 1220, 1.35, lit=False, dead=dead_tower, night=night)
        cv.flat([("rrect", 0, 940, 1920, 1080, 0)], "#2E2C38" if night else "#5A5A66")
        cv.paint([("rrect", 0, 900, 700, 1080, 0)], "#3A3A48" if night else "#8A8680", L, outline=3)
        for i in range(6):
            cv.flat([("rrect", 40 + i * 110, 930, 120 + i * 110, 990, 2)], "#2A2E40" if night else "#5A7A98")
        return _done(cv, LIGHTS[sky], bloom=(0.82, 26, 0.35))
    horizon = 430 if view in ("gate2", "wide") else 470
    airfield(cv, L, sky, horizon, tower_x=1660 if view != "roof" else 1500, tower_s=0.6, runway=True,
             runway_lights=False, terminal=view != "gate2")
    if view in ("gate2", "wide"):
        for i in range(-5, 6):                                             # yellow lead-in lines
            cv.flat([("line", [(960 + i * 120, horizon + 60), (960 + i * 400, 1080)], 4)], "#E8C440",
                    alpha=0.5 if not night else 0.25)
        cv.flat([("line", [(0, 860), (1920, 820)], 5)], "#F4F2EA", alpha=0.6)
    if view == "gate2":
        cv.paint([("rrect", -40, 240, 300, 760, 0)], "#C8C4BC" if not night else "#3A3A48", L, outline=4, tex=0.05)
        for j in range(4):                                                 # terminal wall + gate number
            cv.flat([("rrect", 10, 280 + j * 110, 260, 360 + j * 110, 2)], "#5A7A98" if not night else "#2A2E40")
        cv.paint([("rrect", 180, 200, 300, 300, 8)], "#1E5AA8", L, outline=3)
        ctext(cv, "2", 240, 252, 70, "#FFFFFF")
        plane(cv, L, 1000, 860, 1.05, facing=1, stairs="rear", lit=False)
        cv.paint([("rrect", 1500, 790, 1640, 860, 8)], "#E8C430", L, outline=3)       # belt loader
        cv.flat([("line", [(1500, 790), (1380, 700)], 10)], "#3A3E46")
        for (cx, cy) in ((260, 950), (1700, 980)):
            cv.paint([("ellipse", cx, cy, 24, 12)], "#F2782A", L, outline=2.5)
            cv.paint([("poly", [(cx - 14, cy - 4), (cx, cy - 56), (cx + 14, cy - 4)])], "#F2782A", L, outline=2.5)
            cv.flat([("line", [(cx - 9, cy - 26), (cx + 9, cy - 26)], 5)], "#FFFFFF")
    if view == "roof":
        bag_cart(cv, L, 600, horizon + 150, 0.5, seed=3)
        tug(cv, L, 450, horizon + 150, 0.5)
        cv.paint([("rrect", -20, 880, 1940, 1100, 0)], "#7A7670" if not night else "#2E2E36", L, outline=4, tex=0.06)
        cv.paint([("rrect", -20, 860, 1940, 900, 4)], "#9A968E" if not night else "#3A3A44", L, outline=3)
        for x in (300, 1500):                                              # roof vents
            cv.paint([("rrect", x, 930, x + 140, 1010, 8)], "#A8ACB4", L, outline=3)
    if view == "wide":
        cv.paint([("rrect", -20, 700, 1940, 1100, 0)], "#14161E", L, outline=4)
        for x in range(0, 1920, 320):
            cv.paint([("rrect", x - 14, -20, x + 14, 720, 3)], "#20242E", L, outline=3)
        cv.flat([("rrect", -20, -20, 1940, 700, 0)], "#3A6A7A", alpha=0.12)
    return _done(cv, LIGHTS[sky], bloom=(0.85, 24, 0.3))


# ------------------------------------------------------------------ inside the terminal
def board(cv, L, x0, y0, x1, y1, status, night=False):
    """Departures board: header, 8 rows (time, flight, destination, gate, status)."""
    cv.paint([("rrect", x0 - 12, y0 - 12, x1 + 12, y1 + 12, 10)], "#2A2E3A", L, outline=4)
    cv.flat([("rrect", x0, y0, x1, y1, 4)], "#101830" if not night else "#0A0E1A")
    ctext(cv, "DEPARTURES", x0 + 30, y0 + 30, 34, "#FFD24A", anchor="lm")
    ctext(cv, "KESTREL BAY", x1 - 30, y0 + 30, 26, "#9FC8F0", anchor="rm")
    rh = (y1 - y0 - 60) / 8
    for i, (tm, fl, dst, gt) in enumerate(DEST):
        ry = y0 + 60 + i * rh + rh / 2
        if i % 2 == 0:
            cv.flat([("rrect", x0 + 6, ry - rh / 2, x1 - 6, ry + rh / 2, 0)], "#16203C")
        for txt, fx, col in ((tm, 0.03, "#FFE6A0"), (fl, 0.13, "#FFE6A0"), (dst, 0.26, "#FFFFFF"), (gt, 0.62, "#FFE6A0")):
            ctext(cv, txt, x0 + (x1 - x0) * fx, ry, int(rh * 0.48), col, anchor="lm", kind="xbold")
        st = status[i] if i < len(status) else "ON TIME"
        col = {"ON TIME": "#6CF08A", "DELAYED": "#FFC040", "CANCELLED": "#FF4A4A", "BOARDING": "#6CC8FF"}[st]
        ctext(cv, st, x0 + (x1 - x0) * 0.72, ry, int(rh * 0.48), col, anchor="lm", kind="xbold")
    cv.soft([("rrect", x0, y0, x1, y1, 4)], "#3A5AA8", blur=30, alpha=0.25, add=True)


def skylight_strips(cv, night=False, y=0, h=90):
    cv.flat([("rrect", -20, y, 1940, y + h, 0)], "#E8ECF0" if not night else "#1A1E2C")
    for i in range(6):
        x = 40 + i * 330
        cv.flat([("rrect", x, y + 14, x + 250, y + h - 14, 4)], "#BFE0F8" if not night else "#0E1430")
        if not night:
            cv.soft([("rrect", x, y + 14, x + 250, y + h - 14, 4)], "#FFFFFF", blur=20, alpha=0.5, add=True)
    for i in range(13):                                                    # white steel trusses
        x = i * 160
        cv.flat([("line", [(x, y + h), (x + 80, y + 4), (x + 160, y + h)], 4)], "#F4F4F0" if not night else "#3A3E50")


def plate_departures(night=False, status=None):
    """Departures hall: skylight strips and trusses, back glass wall onto the apron (plane tail), the board,
    6 check-in desks with belts and screens, rope queues, trolleys, tiled floor."""
    cv = Canvas(seed=601)
    L = L_mall(night)
    sky = "night" if night else "day"
    cv.vgrad(SKY[sky], 90, 560)
    cv.flat([("rrect", -20, 420, 1940, 560, 0)], TARMAC[sky][0])
    tower(cv, L, 1780, 560, 0.4, night=night)
    for (tx, s) in ((300, 0.5), (1250, 0.42)):                             # plane tails beyond the glass
        cv.paint([("poly", [(tx, 470), (tx + 60 * s, 270), (tx + 110 * s, 270), (tx + 90 * s, 470)])], "#1E5AA8", L,
                 outline=3)
    for x in range(0, 1960, 240):                                          # glass wall mullions
        cv.paint([("rrect", x - 8, 90, x + 8, 560, 2)], "#9AA0AA" if not night else "#2A2E3A", L, outline=2)
    cv.flat([("rrect", -20, 90, 1940, 560, 0)], "#BFE0F8" if not night else "#1A2A40", alpha=0.18)
    skylight_strips(cv, night)
    board(cv, L, 560, 140, 1360, 440, status or ["ON TIME"] * 8, night)
    cv.flat([("line", [(620, 90), (620, 128)], 5), ("line", [(1300, 90), (1300, 128)], 5)], "#5A5E66")
    cv.flat([("rrect", -20, 560, 1940, 700, 0)], "#D8D4CC" if not night else "#262A38")
    for i in range(6):                                                     # check-in desks
        dx = 60 + i * 310
        cv.paint([("rrect", dx, 600, dx + 220, 720, 6)], "#E8E4DC" if not night else "#3A3E4A", L, outline=3.5)
        cv.flat([("rrect", dx, 600, dx + 220, 624, 4)], "#1E5AA8")
        ctext(cv, str(11 + i), dx + 110, 612, 22, "#FFFFFF")
        cv.paint([("rrect", dx + 140, 556, dx + 210, 600, 4)], "#2A2E3A", L, outline=2.5)
        cv.flat([("rrect", dx + 146, 562, dx + 204, 594, 2)], "#6CC8FF" if not night else "#1A2A40")
        cv.paint([("rrect", dx + 220, 676, dx + 300, 720, 3)], "#4A4E56", L, outline=2.5)   # bag belt
    floor_tiles(cv, 720, 1080, vp=(960, 360), night=night, seed=21)
    for i in range(7):                                                     # rope queue posts
        px = 160 + i * 260
        cv.paint([("rrect", px - 6, 790, px + 6, 880, 3), ("ellipse", px, 884, 22, 7)], "#C8CCD4", L, outline=2.5)
        if i < 6:
            cv.flat([("line", [(px, 798), (px + 130, 812), (px + 260, 798)], 5)], "#1E5AA8")
    trolley(cv, L, 1700, 1000, 0.9, flip=-1) if True else None
    return _done(cv, ("#3A4262", [(960, 300, 900, "#9FB4FF", 0.3)]) if night else
                 ("#D4D8DE", [(960, 40, 1100, "#FFF6E0", 0.5), (960, 290, 500, "#9FC8FF", 0.25)]), bloom=(0.85, 24, 0.3))


def plate_checkpoint(night=False, wedge=False):
    """Security checkpoint: glass partition with a steel sliding gate in the middle, x-ray machine and belt,
    walk-through arch, grey tray stacks, ALL GATES sign; trolley wedged in the gate (wedge)."""
    cv = Canvas(seed=602)
    L = L_mall(night)
    cv.vgrad([(0, "#C8CCD0" if not night else "#20242E"), (1, "#B0B4BA" if not night else "#181C26")], 0, 720)
    _ceiling_lights(cv, 30, night, step=300)
    cv.paint([("rrect", 640, 70, 1280, 150, 10)], "#1E5AA8", L, outline=3)
    ctext(cv, "ALL GATES  1-20  >", 960, 110, 46, "#FFFFFF")
    for x0 in (0, 1240):                                                  # glass partition panels
        cv.flat([("rrect", x0, 180, x0 + 680, 760, 0)], "#BFE0F8" if not night else "#1A2A40", alpha=0.35)
        for x in range(x0, x0 + 700, 170):
            cv.paint([("rrect", x - 7, 180, x + 7, 760, 2)], "#8A9098", L, outline=2)
        cv.flat([("line", [(x0 + 80, 200), (x0 + 20, 740)], 10), ("line", [(x0 + 380, 200), (x0 + 330, 740)], 6)],
                "#FFFFFF", alpha=0.18)
    cv.paint([("rrect", 680, 170, 1240, 200, 4)], "#5A606A", L, outline=3)
    for i in range(12):                                                    # steel gate bars
        bx = 700 + i * 46
        cv.paint([("rrect", bx - 6, 200, bx + 6, 760, 3)], "#8A9098", L, outline=2)
    for yy in (330, 560):
        cv.paint([("rrect", 690, yy, 1230, yy + 16, 3)], "#6A707A", L, outline=2)
    floor_tiles(cv, 760, 1080, vp=(960, 380), night=night, seed=23)
    cv.paint([("rrect", 150, 640, 520, 860, 10)], "#D8DCE0" if not night else "#3A3E4A", L, outline=4)   # x-ray
    cv.flat([("rrect", 260, 700, 410, 800, 6)], "#1E222A")
    for i in range(5):
        cv.flat([("line", [(270 + i * 30, 700), (270 + i * 30, 800)], 3)], "#2A2E36")
    cv.paint([("rrect", 20, 820, 650, 860, 4)], "#4A4E56", L, outline=3)
    for i in range(4):
        cv.paint([("rrect", 1480, 900 - i * 18, 1620, 920 - i * 18, 3)], "#8A8E96", L, outline=2)
    cv.paint([("rrect", 1680, 560, 1720, 900, 4), ("rrect", 1860, 560, 1900, 900, 4), ("rrect", 1680, 540, 1900, 580, 6)],
             "#D8DCE0" if not night else "#4A4E5A", L, outline=3)
    if wedge:
        trolley(cv, L, 960, 790, 1.15, flip=1, tilt=-12)
    light = ("#4A5476", [(960, 200, 900, "#9FB4FF", 0.4), (960, 500, 600, "#FF6A4A", 0.18)]) if night else \
        ("#D0D4DA", [(960, 60, 1000, "#FFF6E0", 0.45)])
    return _done(cv, light, bloom=(0.85, 22, 0.3))


GATE_SKY = {"day": "day", "evening": "evening", "night": "night", "dawn": "dawn", "dark": "night"}


def plate_gate(day=1, sky="day", dark=False, crack=False, broken=False):
    """Gate 14 lounge (main camp): full-width window onto the apron (plane nose at the bridge, far runway, tower),
    gate desk 14 with screen, seat rows; camp props by day: coats (1+), barricade (9+), tally on glass (9+),
    crack (19+, drawn by fx so it can grow), smashed panes (broken)."""
    cv = Canvas(seed=614)
    night = sky in ("night", "evening") or dark
    L = L_mall(night)
    airfield(cv, L, sky, 470, tower_x=1640, tower_s=0.62, runway_lights=False)
    plane(cv, L, 360, 700, 0.62, facing=1, lit=False)                     # parked jet at the bridge (nose right)
    cv.paint([("poly", [(700, 380), (1000, 360), (1000, 470), (700, 500)])], "#B8B4AC" if not night else "#3A3A48",
             L, outline=3)                                                 # jet bridge
    for i in range(4):
        cv.flat([("line", [(760 + i * 60, 376 - i * 4), (760 + i * 60, 494 - i * 7)], 2)], "#8A8680")
    cv.flat([("rrect", -20, 40, 1940, 700, 0)], "#BFE0F8" if not night else "#1A2A40", alpha=0.14)
    for (x0, w, a) in ((240, 90, 0.10), (380, 30, 0.12), (1200, 120, 0.07)):
        cv.flat([("poly", [(x0, 40), (x0 + w, 40), (x0 + w - 300, 700), (x0 - 300, 700)])], "#FFFFFF", alpha=a)
    if broken:                                                             # panes 2-4 gone: dark holes + jagged edges
        for (a0, a1) in ((330, 640), (650, 960)):
            cv.flat([("poly", [(a0, 60), (a0 + 60, 140), (a0 + 20, 260), (a0 + 70, 400), (a0 + 10, 700), (a1, 700),
                               (a1 - 50, 520), (a1, 380), (a1 - 40, 200), (a1, 60)])], "#000000", alpha=0.25)
    for x in range(0, 1960, 320):                                          # mullions
        cv.paint([("rrect", x - 10, 30, x + 10, 712, 3)], "#5A606A" if not night else "#20242E", L, outline=3)
    cv.paint([("rrect", -20, 20, 1940, 44, 2), ("rrect", -20, 696, 1940, 720, 2)], "#6A707A" if not night else "#262A34",
             L, outline=3)
    if day >= 9:                                                           # tally on the glass, top right
        for d in range(min(day, 29)):
            g, j = d // 5, d % 5
            bx = 1420 + g * 74
            if j < 4:
                cv.flat([("line", [(bx + j * 12, 80), (bx + j * 12 - 3, 140)], 5)], "#F4F4F0", alpha=0.9)
            else:
                cv.flat([("line", [(bx - 8, 130), (bx + 50, 88)], 5)], "#F4F4F0", alpha=0.9)
    floor = "#8A8478" if not night else "#2A2C36"
    cv.vgrad([(0, floor), (1, "#6A645A" if not night else "#1A1C24")], 712, 1080)
    for i in range(12):
        cv.flat([("line", [(i * 180 - 100, 1080), (960 + (i - 6) * 60, 712)], 2)], "#000000", alpha=0.08)
    cv.paint([("rrect", 60, 740, 420, 900, 8)], "#E8E4DC" if not night else "#3A3E4A", L, outline=4)   # gate desk
    cv.flat([("rrect", 60, 740, 420, 768, 6)], "#1E5AA8")
    cv.paint([("rrect", 150, 590, 330, 700, 6)], "#1E5AA8", L, outline=4)
    ctext(cv, "14", 240, 645, 86, "#FFFFFF")
    cv.paint([("rrect", 260, 700, 380, 740, 4)], "#2A2E3A", L, outline=2.5)
    cv.flat([("rrect", 266, 706, 374, 734, 2)], "#FFC040" if not (night or day >= 12) else "#141820")
    if not (night or day >= 12):
        ctext(cv, "DELAYED", 320, 720, 18, "#1E1A2A")
    seat_row(cv, L, 520, 880, 6, 1.0, night, items=0.5 if day >= 1 else 0, seed=day)
    seat_row(cv, L, 1240, 900, 6, 1.0, night, items=0.4 if day >= 1 else 0, seed=day + 3)
    if day >= 1:                                                           # blankets and bags on the floor
        for (bx, col) in ((520, "#3E6A9A"), (1300, "#9A4A3E")):
            cv.paint([("rrect", bx, 960, bx + 300, 1030, 30)], col, L, outline=4, tex=0.08)
        suitcase(cv, L, 1720, 1020, 90, 120, "#C8402F")
        suitcase(cv, L, 1820, 1030, 70, 90, "#2A6AC8")
    if day >= 9:                                                           # barricade of seats + cases on the left
        for i in range(5):
            suitcase(cv, L, 470 + i * 40, 1060 - (i % 2) * 30, 80, 100, SUIT[i % 8])
    if day >= 12 and not dark:
        cv.paint([("rrect", 900, 1000, 1000, 1030, 6)], "#3A5A3A", L, outline=3)   # camping stove
    if dark:
        cv.flat([("rrect", -20, -20, 1940, 1100, 0)], "#000010", alpha=0.35)
    light = LIGHTS[GATE_SKY[sky]] if not dark else ("#343C5E", [(960, 300, 900, "#9FB4FF", 0.3)])
    return _done(cv, light, bloom=(0.85, 24, 0.3))


def plate_baggage(lit=True):
    """Baggage hall / arrivals: two carousels with rubber slats, a diagonal conveyor from flap curtains, suitcases,
    a tug with carts, cable trays and pipes overhead, yellow/black hazard paint. Dark = torchlight."""
    cv = Canvas(seed=603)
    night = not lit
    L = L_mall(night)
    cv.vgrad([(0, "#B8B4AC" if lit else "#1C1E28"), (1, "#9A968E" if lit else "#14161E")], 0, 760)
    _ceiling_lights(cv, 24, night, step=280)
    for yy in (80, 112):                                                   # cable trays / pipes
        cv.paint([("rrect", -20, yy, 1940, yy + 16, 4)], "#7A7E86" if lit else "#2A2E38", L, outline=2.5)
    cv.paint([("rrect", 1320, 220, 1700, 560, 6)], "#3A3E46", L, outline=4)            # flap curtain hole
    for i in range(10):
        cv.flat([("rrect", 1330 + i * 37, 230, 1362 + i * 37, 556, 3)], "#1E2026")
    cv.paint([("poly", [(1320, 540), (1700, 540), (1160, 760), (860, 760)])], "#4A4E56", L, outline=3)   # chute belt
    if lit:
        cv.paint([("rrect", 120, 200, 620, 300, 10)], "#1E5AA8", L, outline=3)
        ctext(cv, "ARRIVALS  BELT 3", 370, 250, 40, "#FFFFFF")
    cv.vgrad([(0, "#8A8680" if lit else "#22242C"), (1, "#6A6660" if lit else "#14161C")], 776, 1080)
    for (cx, cy, rw) in ((620, 850, 520), (1500, 930, 360)):              # carousels
        cv.paint([("ellipse", cx, cy, rw, 90)], "#5A5E66", L, outline=4)
        cv.paint([("ellipse", cx, cy - 10, rw - 40, 64)], "#2A2C32", L, outline=3)
        for j in range(24):
            a = j / 24 * 2 * math.pi
            cv.flat([("line", [(cx + (rw - 40) * math.cos(a), cy - 10 + 64 * math.sin(a)),
                               (cx + rw * math.cos(a), cy + 90 * math.sin(a))], 2)], "#1A1C20")
        cv.paint([("ellipse", cx, cy - 16, rw - 140, 30)], "#8A8E96", L, outline=3)
    r = random.Random(7)
    for j in range(9):                                                     # suitcases on the belt
        a = r.uniform(0.2, 2.9)
        suitcase(cv, L, 620 + 470 * math.cos(a), 850 + 74 * math.sin(a), r.uniform(60, 90), r.uniform(70, 100),
                 r.choice(SUIT))
    for x in range(0, 1920, 80):                                           # hazard stripe floor edge
        cv.flat([("poly", [(x, 760), (x + 40, 760), (x + 20, 776), (x - 20, 776)])], "#E8C440")
    tug(cv, L, 1640, 1060, 1.0, facing=-1)
    bag_cart(cv, L, 1840, 1060, 0.9, seed=4)
    light = ("#D0CCC4", [(960, 40, 1000, "#FFF6E0", 0.45)]) if lit else ("#2A3048", [(800, 600, 700, "#FFE6A8", 0.4)])
    return _done(cv, light, bloom=(0.85, 22, 0.3))


def airport_map(cv, L, x0, y0, x1, y1, route=False, circles=()):
    """Pinned airfield map: runway with 27/09, taxiways, terminal, gates, tower, fire station. route = red line."""
    cv.paint([("rrect", x0, y0, x1, y1, 4)], "#F0ECE0", L, outline=3)
    w, h = x1 - x0, y1 - y0
    P = lambda u, v: (x0 + u * w, y0 + v * h)   # noqa: E731
    cv.flat([("poly", [P(0.06, 0.22), P(0.94, 0.22), P(0.94, 0.34), P(0.06, 0.34)])], "#5A5E66")
    ctext(cv, "27", *P(0.88, 0.28), int(h * 0.07), "#FFFFFF")
    ctext(cv, "09", *P(0.12, 0.28), int(h * 0.07), "#FFFFFF")
    for u in (0.3, 0.6):
        cv.flat([("line", [P(u, 0.34), P(u, 0.62)], max(3, w * 0.012))], "#8A8E96")
    cv.flat([("rrect", *P(0.1, 0.62), *P(0.7, 0.78), 3)], "#A8C8E8")
    for i in range(6):
        cv.flat([("rrect", *P(0.13 + i * 0.09, 0.78), *P(0.17 + i * 0.09, 0.86), 2)], "#A8C8E8")
    ctext(cv, "TERMINAL", *P(0.4, 0.7), int(h * 0.05), "#2A2E3A")
    cv.flat([("ellipse", *P(0.82, 0.68), w * 0.035, w * 0.035)], "#2A2E3A")
    ctext(cv, "TWR", *P(0.82, 0.78), int(h * 0.05), "#2A2E3A")
    cv.flat([("rrect", *P(0.74, 0.42), *P(0.9, 0.52), 3)], "#E05A3A")
    ctext(cv, "FIRE", *P(0.82, 0.47), int(h * 0.045), "#FFFFFF")
    ctext(cv, "OPS", *P(0.6, 0.86), int(h * 0.04), "#2A2E3A")
    for c in circles:
        cx, cy = P(*c)
        cv.flat([("line", [(cx + w * 0.07 * math.cos(a / 10 * 6.4), cy + h * 0.06 * math.sin(a / 10 * 6.4))
                           for a in range(11)], 4)], "#D7263D")
    if route:
        cv.flat([("line", [P(0.6, 0.84), P(0.72, 0.74), P(0.82, 0.68)], 6)], "#D7263D")
        cv.flat([("line", [P(0.82, 0.47), P(0.86, 0.36), P(0.5, 0.28), P(0.2, 0.28)], 6)], "#D7263D")
        sx, sy = P(0.94, 0.1)
        cv.flat([("ellipse", sx, sy, w * 0.03, w * 0.03)], "#FFC83A")
        for a in range(8):
            cv.flat([("line", [(sx + w * 0.04 * math.cos(a * 0.785), sy + w * 0.04 * math.sin(a * 0.785)),
                               (sx + w * 0.055 * math.cos(a * 0.785), sy + w * 0.055 * math.sin(a * 0.785))], 3)],
                    "#FFC83A")
    for px, py in ((x0 + 6, y0 + 6), (x1 - 6, y0 + 6), (x0 + 6, y1 - 6), (x1 - 6, y1 - 6)):
        cv.flat([("ellipse", px, py, 6, 6)], "#C8402F")


def plate_ops(day=1, night=False, route=False, torch=False):
    """Airport operations room: 9 CCTV monitors, airfield map (red route from day 21), window onto the tower,
    tally whiteboard (4+), desk with radio and logbook, bunk mats (4+). torch: lights out, one torch on the desk."""
    cv = Canvas(seed=604)
    L = L_mall(night)
    cv.vgrad([(0, "#C4C8CC" if not night else "#20242E"), (1, "#B0B4B8" if not night else "#181C26")], 0, 760)
    _ceiling_lights(cv, 20, night, step=320)
    cv.vgrad(SKY["night" if night else "day"], 90, 420)                   # window onto the tower
    cv.flat([("rrect", 1300, 330, 1900, 420, 0)], TARMAC["night" if night else "day"][0])
    tower(cv, L, 1640, 470, 0.42, night=night)
    for x in (1300, 1500, 1700, 1900):
        cv.paint([("rrect", x - 8, 90, x + 8, 420, 2)], "#5A606A", L, outline=2)
    cv.flat([("rrect", 0, 90, 1290, 420, 0)], "#C4C8CC" if not night else "#20242E")
    cv.paint([("rrect", 1290, 80, 1910, 96, 2), ("rrect", 1290, 414, 1910, 430, 2)], "#6A707A", L, outline=2)
    scenes = ["crowd", "crowd", "empty", "crowd", "empty", "crowd", "crowd", "crowd", "empty"]
    for i, scn in enumerate(scenes):
        mx, my = 60 + (i % 3) * 200, 110 + (i // 3) * 130
        monitor(cv, L, mx, my, 180, 110, "black" if torch else scn, seed=i + 20, night=night)
    airport_map(cv, L, 700, 110, 1230, 470, route=route or day >= 21)
    if day >= 4:
        tally_board(cv, L, 1600, 560, min(day, 30), 0.8)
    cv.paint([("rrect", 1300, 470, 1420, 740, 4)], "#6A707C", L, outline=4, tex=0.05)     # door
    cv.paint([("rrect", 1310, 600, 1410, 614, 5)], "#A8ACB4", L, outline=2)
    floor_tiles(cv, 760, 1080, vp=(960, 400), night=night, seed=31)
    cv.paint([("rrect", 120, 620, 1200, 680, 6)], "#8A6A4A", L, outline=4, tex=0.1)      # desk
    cv.paint([("rrect", 170, 680, 200, 840, 2), ("rrect", 1120, 680, 1150, 840, 2)], "#4A4E56", L, outline=3)
    cv.paint([("rrect", 400, 572, 470, 620, 4)], "#2A2A30", L, outline=2.5)               # radio
    cv.flat([("line", [(450, 572), (460, 530)], 3)], "#2A2A30")
    cv.flat([("ellipse", 416, 584, 3, 3)], "#3AE060" if not torch else "#5A2A2A")
    cv.paint([("rrect", 700, 596, 860, 620, 3)], "#2A4A8A", L, outline=2.5)               # logbook
    if day >= 4:
        for (bx, col) in ((100, "#3E6A9A"), (560, "#9A4A3E"), (1460, "#4A7A4A")):
            cv.paint([("rrect", bx, 940, bx + 320, 1010, 34)], col, L, outline=4, tex=0.08)
    if torch:
        cv.flat([("rrect", -20, -20, 1940, 1100, 0)], "#000010", alpha=0.3)
    light = ("#3A4262", [(960, 300, 700, "#9FC8FF", 0.4), (600, 640, 600, "#FFD9A0", 0.3)]) if night else \
        ("#C4C8CE", [(960, 40, 900, "#FFF4DC", 0.4), (1600, 250, 600, "#D8E8FF", 0.3)])
    if torch:
        light = ("#2A3048", [(700, 620, 600, "#FFE6A8", 0.45), (1600, 250, 500, "#9FB4FF", 0.25)])
    return _done(cv, light, bloom=(0.85, 22, 0.3))


def plate_tower(kind="night"):
    """Tower cab: glass on all sides (airfield below, runway and apron), consoles with radar scopes, chairs,
    the signal lamp on its hook (pistol grip, big lens), binoculars, strip board."""
    cv = Canvas(seed=605)
    night = kind == "night"
    L = L_mall(night)
    sky = "night" if night else "dawn"
    cv.vgrad(SKY[sky], 0, 560)
    if not night:
        cv.soft([("ellipse", 1450, 540, 300, 120)], "#FFE8B0", blur=50, alpha=0.9, add=True)
    tm = TARMAC[sky][0]
    cv.flat([("rrect", -20, 470, 1940, 640, 0)], tm)
    cv.flat([("poly", [(0, 520), (1920, 500), (1920, 540), (0, 566)])], "#3A3C42" if not night else "#16181E")
    for i in range(20):
        cv.flat([("line", [(40 + i * 96, 542 - i), (80 + i * 96, 542 - i)], 3)], "#E8E8E0", alpha=0.5)
    ctext(cv, "27", 1780, 528, 30, "#F4F2EA" if not night else "#6A6C74")
    for x in range(0, 1960, 300):                                          # slanted cab mullions
        cv.paint([("poly", [(x - 12, 40), (x + 12, 40), (x + 30, 640), (x + 6, 640)])], "#2A2E36", L, outline=3)
    cv.paint([("rrect", -20, 0, 1940, 44, 0), ("rrect", -20, 636, 1940, 660, 0)], "#3A3E48", L, outline=3)
    cv.flat([("rrect", -20, 40, 1940, 640, 0)], "#3A6A7A", alpha=0.12)
    cv.paint([("poly", [(-20, 660), (1940, 660), (1940, 820), (-20, 820)])], "#4A4E58" if not night else "#262A34", L,
             outline=4)                                                    # console
    for i, cx in enumerate((260, 760, 1260)):
        cv.paint([("rrect", cx - 150, 680, cx + 150, 790, 8)], "#1E2026", L, outline=3)
        cv.flat([("ellipse", cx, 735, 46, 46)], "#0A2A18" if night else "#2A3A30")
        for rr in (16, 32, 46):
            cv.flat([("line", [(cx + rr * math.cos(a / 16 * 6.283), 735 + rr * math.sin(a / 16 * 6.283))
                               for a in range(17)], 1.5)], "#3AE060", alpha=0.5)
        if not night or i == 1:
            cv.soft([("ellipse", cx, 735, 50, 50)], "#3AE060", blur=14, alpha=0.25, add=True)
        for j in range(5):
            cv.flat([("rrect", cx + 70, 694 + j * 18, cx + 136, 704 + j * 18, 2)], "#5A5E66")
    cv.vgrad([(0, "#3A3E48" if not night else "#1C1E26"), (1, "#24262E" if not night else "#101218")], 820, 1080)
    for cx in (520, 1060):                                                 # chair backs
        cv.paint([("rrect", cx - 90, 840, cx + 90, 1000, 30)], "#2A2C34", L, outline=4)
    cv.paint([("rrect", 1600, 690, 1760, 720, 6)], "#5A5E66", L, outline=3)      # lamp hook
    signal_lamp(cv, L, 1680, 790, 1.0, 0)
    light = ("#424A6A", [(960, 300, 900, "#9FB4FF", 0.3), (760, 735, 400, "#3AE060", 0.25)]) if night else \
        ("#C0B0B4", [(1450, 520, 1200, "#FFC890", 0.6)])
    return _done(cv, light, bloom=(0.85, 24, 0.3))


def signal_lamp(cv, L, x, y, s=1.0, ang=0.0, col=None):
    """Aldis-style signal lamp: barrel with big lens, pistol grip with trigger, colour slider. ang = aim (deg)."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    R = lambda px, py: (x + (px * ca - py * sa) * s, y + (px * sa + py * ca) * s)   # noqa: E731
    cv.paint([("poly", [R(-90, -40), R(70, -50), R(70, 50), R(-90, 40)])], "#3A3E46", L, outline=4 * s)
    cv.paint([("poly", [R(-40, 30), R(-10, 30), R(-20, 110), R(-56, 110)])], "#2A2A30", L, outline=3.5 * s)
    cv.paint([("ellipse", *R(78, 0), 26 * s, 56 * s)], "#C8CCD4", L, outline=4 * s)
    cv.flat([("ellipse", *R(82, 0), 18 * s, 46 * s)], col or "#E8F0F4")
    cv.flat([("poly", [R(-30, -50), R(20, -54), R(20, -66), R(-30, -62)])], "#D7263D")
    if col:
        cv.soft([("ellipse", *R(86, 0), 40 * s, 70 * s)], col, blur=20 * s, alpha=0.9, add=True)


def plate_stairwell():
    """Tower stairwell at night: zig-zag concrete flights, handrails, green glow sticks on each landing."""
    cv = Canvas(seed=606)
    L = L_mall(True)
    cv.vgrad([(0, "#1A1E28"), (1, "#0E1016")], 0, 1080)
    for i in range(5):
        y = 1080 - i * 230
        d = 1 if i % 2 == 0 else -1
        xa, xb = (300, 1500) if d > 0 else (1500, 300)
        cv.paint([("poly", [(xa, y), (xb, y - 220), (xb, y - 190), (xa, y + 30)])], "#4A4C56", L, outline=4)
        for j in range(12):
            sx = xa + (xb - xa) * j / 12
            cv.flat([("line", [(sx, y - 220 * j / 12), (sx, y - 220 * j / 12 + 20)], 3)], "#2A2C34")
        cv.flat([("line", [(xa, y - 100), (xb, y - 320)], 5)], "#8A8E96")
        cv.paint([("rrect", min(xa, xb) - 200 if d < 0 else max(xa, xb), y - 250, (min(xa, xb) if d < 0 else
                  max(xa, xb) + 200), y - 190, 3)], "#3A3C46", L, outline=3)
        gx = xb + (100 if d > 0 else -100)
        cv.paint([("capsule", (gx - 20, y - 196), (gx + 20, y - 204), 5, 5)], "#7CFF9A", None, outline=2, flat=True)
        cv.soft([("ellipse", gx, y - 200, 110, 70)], "#5CFF8A", blur=40, alpha=0.5, add=True)
    return _done(cv, ("#4A5A64", [(960, 540, 900, "#5CFF8A", 0.3)]), bloom=(0.8, 26, 0.4))


def plate_cockpit(lit=True):
    """Cockpit from behind the seats: windscreen onto the apron and terminal, glareshield, 6 screens, overhead
    panel full of switches, two yokes, two seat backs, coffee cup on the side."""
    cv = Canvas(seed=607)
    L = L_mall(False)
    cv.vgrad(SKY["dawn"], 0, 560)
    cv.flat([("rrect", -20, 460, 1940, 600, 0)], TARMAC["dawn"][0])
    cv.paint([("rrect", 1200, 380, 1900, 480, 4)], "#C8C4BC", L, outline=3)
    tower(cv, L, 1560, 480, 0.3)
    cv.flat([("poly", [(-20, -20), (1940, -20), (1940, 160), (1500, 120), (1100, 320), (820, 320), (420, 120),
                       (-20, 160)])], "#2A2E38")                           # overhead + frame
    for i in range(48):                                                    # overhead switches
        sx, sy = 520 + (i % 16) * 56, 20 + (i // 16) * 34
        cv.flat([("rrect", sx, sy, sx + 30, sy + 18, 3)], "#4A4E58")
        cv.flat([("ellipse", sx + 15, sy + 9, 4, 4)], "#E8E4DC" if i % 5 else "#FFC040")
    cv.paint([("poly", [(940, 320), (980, 320), (990, 560), (930, 560)])], "#2A2E38", L, outline=3)   # centre post
    cv.paint([("rrect", -20, 540, 1940, 600, 20)], "#1E2026", L, outline=4)                           # glareshield
    cv.paint([("rrect", -20, 590, 1940, 1080, 0)], "#3A3E48", L, outline=4, tex=0.05)
    for i, sx in enumerate((120, 400, 680, 1040, 1320, 1600)):              # screens
        cv.paint([("rrect", sx, 630, sx + 220, 800, 8)], "#121418", L, outline=3)
        if lit:
            if i in (0, 4):
                cv.flat([("rrect", sx + 10, 640, sx + 210, 715, 4)], "#2A6AC8")
                cv.flat([("rrect", sx + 10, 715, sx + 210, 790, 4)], "#8A5A2A")
                cv.flat([("line", [(sx + 30, 715), (sx + 190, 715)], 3)], "#FFFFFF")
            else:
                cv.flat([("ellipse", sx + 110, 715, 60, 60)], "#0A1A10")
                cv.flat([("line", [(sx + 110, 715), (sx + 150, 680)], 3)], "#3AE060")
            cv.soft([("rrect", sx, 630, sx + 220, 800, 8)], "#6CC8FF", blur=14, alpha=0.25, add=True)
    cv.paint([("rrect", 860, 820, 1060, 1080, 10)], "#2A2E38", L, outline=4)                         # pedestal
    for j in range(2):
        cv.paint([("rrect", 900 + j * 70, 840, 940 + j * 70, 940, 8)], "#5A5E66", L, outline=3)       # throttles
    cv.paint([("rrect", 960, 960, 1040, 1010, 4)], "#1E2026", L, outline=2.5)                         # radio panel
    cv.flat([("line", [(980, 990), (1020, 990)], 3)], "#FFC040")
    for cx in (420, 1500):                                                 # yokes + seats
        cv.flat([("line", [(cx, 1080), (cx, 900)], 16)], "#1E2026")
        cv.paint([("poly", [(cx - 110, 880), (cx + 110, 880), (cx + 90, 940), (cx - 90, 940)])], "#2A2C34", L,
                 outline=4)
        cv.paint([("rrect", cx - 230, 930, cx + 230, 1160, 60)], "#4A3A30", L, outline=5, tex=0.06)
    cv.paint([("rrect", 120, 840, 190, 920, 8)], "#F4F4F0", L, outline=3)                             # coffee cup
    cv.soft([("ellipse", 155, 820, 20, 30)], "#FFFFFF", blur=10, alpha=0.3, add=True)
    return _done(cv, ("#B0A8B0", [(960, 300, 1100, "#FFC890", 0.45), (960, 720, 900, "#6CC8FF", 0.2)]),
                 bloom=(0.85, 24, 0.3))


def plate_catering(dark=False):
    """Catering freezer: steel walls with frost, rack trolleys of foil trays, strip-curtain door, frost breath."""
    cv = Canvas(seed=608)
    L = L_mall(dark)
    cv.vgrad([(0, "#C8D8E0" if not dark else "#1A2028"), (1, "#A8B8C0" if not dark else "#10141A")], 0, 1080)
    for x in range(0, 1920, 160):
        cv.flat([("line", [(x, 0), (x, 760)], 2)], "#FFFFFF" if not dark else "#2A3038", alpha=0.4)
    cv.paint([("rrect", 760, 120, 1160, 760, 6)], "#4A5A68", L, outline=4)                  # strip door
    for i in range(10):
        cv.flat([("rrect", 770 + i * 39, 130, 804 + i * 39, 756, 4)], "#9AC8E0" if not dark else "#2A3A48", alpha=0.6)
    for (x0, n) in ((60, 3), (1240, 3)):                                   # tray racks
        for i in range(n):
            rx = x0 + i * 210
            cv.paint([("rrect", rx, 200, rx + 190, 820, 6)], "#A8B0B8" if not dark else "#3A4048", L, outline=3)
            for j in range(16):
                ty = 220 + j * 36
                cv.paint([("rrect", rx + 10, ty, rx + 180, ty + 26, 4)], "#D8DCE0" if not dark else "#5A6068", L,
                         outline=2)
                cv.flat([("line", [(rx + 20, ty + 13), (rx + 170, ty + 13)], 2)], "#FFFFFF", alpha=0.5)
            for wx in (rx + 20, rx + 170):
                cv.paint([("ellipse", wx, 834, 12, 12)], "#2A2A30", L, outline=2)
    cv.vgrad([(0, "#8A9AA4" if not dark else "#1A1E24"), (1, "#6A7880" if not dark else "#0E1014")], 840, 1080)
    r = random.Random(3)
    for _ in range(40):                                                    # frost crystals
        x, y = r.uniform(0, 1920), r.uniform(0, 200)
        cv.flat([("ellipse", x, y, r.uniform(4, 14), r.uniform(2, 6))], "#FFFFFF", alpha=0.5)
    light = ("#C8D8E4", [(960, 40, 900, "#E8F8FF", 0.45)]) if not dark else ("#24303C", [(960, 500, 500, "#FFE6A8",
                                                                                           0.35)])
    return _done(cv, light, bloom=(0.85, 22, 0.3))


def plate_firestation():
    """Airport fire station: two yellow crash tenders in open bays, key board, hose reels, lockers, the open
    doors framing the apron and runway beyond."""
    cv = Canvas(seed=609)
    L = L_mall(False)
    cv.vgrad([(0, "#B8BCC0"), (1, "#9A9EA4")], 0, 800)
    for bx in (160, 1000):                                                 # open bays onto the airfield
        cv.vgrad(SKY["day"], 140, 620) if False else None
        cv.flat([("rrect", bx, 140, bx + 760, 760, 0)], "#9FC8F0")
        cv.flat([("rrect", bx, 560, bx + 760, 760, 0)], "#7A7E84")
        cv.flat([("rrect", bx, 600, bx + 760, 630, 0)], "#3A3C42")
        cv.paint([("rrect", bx - 20, 110, bx + 780, 140, 4)], "#D7263D", L, outline=3)
        for j in range(6):
            cv.flat([("rrect", bx + 20, 120 + j * 0, bx + 740, 124, 0)], "#FFFFFF", alpha=0.0)
        cv.paint([("rrect", bx, 120, bx + 760, 170, 2)], "#8A8E96", L, outline=2.5)       # rolled-up door
    for x in (140, 940, 1780):
        cv.paint([("rrect", x, 100, x + 40, 800, 4)], "#C8C4BC", L, outline=3)
    fire_engine(cv, L, 540, 840, 1.0, facing=1)
    fire_engine(cv, L, 1380, 840, 1.0, facing=1)
    cv.vgrad([(0, "#7A7E86"), (1, "#5A5E66")], 840, 1080)
    cv.flat([("rrect", -20, 840, 1940, 852, 0)], "#E8C440")
    cv.paint([("rrect", 1820, 300, 1910, 470, 6)], "#5A5E66", L, outline=3)               # key board
    for j in range(6):
        cv.flat([("line", [(1834 + j * 12, 330), (1834 + j * 12, 370)], 2)], "#E8C440")
        cv.flat([("ellipse", 1834 + j * 12, 374, 5, 5)], "#D7263D")
    for hx in (40, 1840):
        cv.paint([("ellipse", hx + 40, 620, 50, 50)], "#D7263D", L, outline=3)
        cv.flat([("ellipse", hx + 40, 620, 20, 20)], "#8A2A2A")
    return _done(cv, ("#C8CCD0", [(560, 400, 800, "#FFF6E0", 0.4), (1400, 400, 800, "#FFF6E0", 0.4)]),
                 bloom=(0.85, 22, 0.3))


def plate_dutyfree(day=3):
    """Duty free: bright lit shelves of bottles, perfume, a big chocolate wall (half empty from day 16),
    a SALE sign, glossy floor, a shopping basket."""
    cv = Canvas(seed=610)
    L = L_mall(False)
    cv.vgrad([(0, "#F4F0E8"), (1, "#E0D8CC")], 0, 800)
    cv.paint([("rrect", 640, 40, 1280, 130, 10)], "#2A2E3A", L, outline=3)
    ctext(cv, "KESTREL DUTY FREE", 960, 86, 50, "#FFD24A")
    r = random.Random(5)
    for (x0, kind) in ((40, "bottle"), (500, "choc"), (1380, "perfume")):
        w = 460 if kind != "choc" else 860
        cv.paint([("rrect", x0, 170, x0 + w, 800, 6)], "#C8B89A", L, outline=4)
        for j in range(5):
            sy = 260 + j * 120
            cv.paint([("rrect", x0 + 10, sy, x0 + w - 10, sy + 12, 2)], "#F4F4F0", L, outline=2)
            cv.soft([("rrect", x0 + 10, sy - 90, x0 + w - 10, sy, 2)], "#FFF8E0", blur=16, alpha=0.3, add=True)
            n = int((w - 40) / 40)
            for i in range(n):
                ix = x0 + 30 + i * 40
                if kind == "choc" and day >= 16 and (i + j * 3) % 5 < 3:
                    continue
                if kind == "bottle":
                    col = r.choice(["#4A8A5A", "#8A5A2A", "#C8E0F0", "#6A2A3A"])
                    cv.paint([("rrect", ix - 12, sy - 80, ix + 12, sy, 6), ("rrect", ix - 5, sy - 104, ix + 5, sy - 78, 2)],
                             col, L, outline=2)
                elif kind == "choc":
                    col = r.choice(["#7A3A1E", "#D7263D", "#2A6AC8", "#E8C440", "#5A2A6A"])
                    cv.paint([("rrect", ix - 16, sy - 60, ix + 16, sy, 3)], col, L, outline=2)
                    cv.flat([("rrect", ix - 12, sy - 46, ix + 12, sy - 34, 1)], "#F4E8C8")
                else:
                    col = r.choice(["#F0A8C8", "#C8A8F0", "#F0E0A8", "#A8E0F0"])
                    cv.paint([("ellipse", ix, sy - 30, 14, 28)], col, L, outline=2)
                    cv.flat([("rrect", ix - 4, sy - 70, ix + 4, sy - 56, 1)], "#C8A048")
    cv.vgrad([(0, "#E8E0D4"), (1, "#C8C0B4")], 800, 1080)
    cv.soft([("ellipse", 960, 900, 800, 60)], "#FFFFFF", blur=40, alpha=0.3, add=True)
    cv.paint([("rrect", 1600, 900, 1760, 990, 8)], "#D7263D", L, outline=3)               # basket
    cv.flat([("line", [(1610, 900), (1680, 850), (1750, 900)], 5)], "#2A2A30")
    return _done(cv, ("#E0DCD4", [(960, 40, 1100, "#FFF8E0", 0.5)]), bloom=(0.82, 24, 0.35))


def plate_cabin(sun=True):
    """Airliner cabin looking aft-to-front: blue seats with white headrests, overhead bins, oval windows with
    sunrise light, aisle carpet."""
    cv = Canvas(seed=612)
    L = L_mall(False)
    cv.vgrad([(0, "#E8E4DC"), (1, "#D0CCC4")], 0, 1080)
    cv.paint([("poly", [(-20, -20), (1940, -20), (1940, 120), (1320, 300), (600, 300), (-20, 120)])], "#F2F0EA", L,
             outline=4)                                                    # bins
    cv.flat([("line", [(-20, 120), (600, 300), (1320, 300), (1940, 120)], 4)], "#B8B4AC")
    for i in range(5):                                                     # windows left wall
        wx, wy, sc = 200 - i * 0 + i * 90, 300 + i * 20, 1 - i * 0.15
        cv.paint([("ellipse", wx, wy + 60, 36 * sc, 54 * sc)], "#C8C4BC", L, outline=3)
        cv.flat([("ellipse", wx, wy + 60, 26 * sc, 42 * sc)], "#FFC890" if sun else "#9FC8F0")
        if sun:
            cv.soft([("ellipse", wx + 80, wy + 200, 120 * sc, 60 * sc)], "#FFC890", blur=30, alpha=0.35, add=True)
    cv.flat([("poly", [(760, 1080), (1160, 1080), (1010, 360), (910, 360)])], "#3A4A7A")        # aisle
    for row in range(4, -1, -1):                                           # seats both sides, far rows first
        sc = 1 - row * 0.17
        y = 1080 - row * 150
        for side in (-1, 1):
            for j in range(2):
                cx = 960 + side * (260 + j * 230) * sc
                cv.paint([("rrect", cx - 100 * sc, y - 320 * sc, cx + 100 * sc, y, 26 * sc)], "#2A4A9A", L,
                         outline=4 * sc)
                cv.flat([("rrect", cx - 70 * sc, y - 310 * sc, cx + 70 * sc, y - 250 * sc, 12 * sc)], "#F4F4F0")
    return _done(cv, ("#D8D0C8", [(300, 400, 900, "#FFC890", 0.45), (960, 100, 900, "#FFF6E0", 0.3)]),
                 bloom=(0.85, 24, 0.3))


def plate_galley():
    """Aircraft galley: stacked steel carts, oven doors, water taps, coffee pots, small door window."""
    cv = Canvas(seed=613)
    L = L_mall(False)
    cv.vgrad([(0, "#D8D8D4"), (1, "#BCBCB8")], 0, 1080)
    for i in range(4):
        x = 200 + i * 300
        cv.paint([("rrect", x, 120, x + 260, 380, 8)], "#C8CCD4", L, outline=3.5)          # ovens/lockers
        cv.flat([("rrect", x + 20, 140, x + 240, 360, 4)], "#A8ACB4")
        cv.paint([("rrect", x + 100, 240, x + 160, 256, 6)], "#5A5E66", L, outline=2)
    cv.paint([("rrect", 160, 400, 1460, 440, 4)], "#8A8E96", L, outline=3)                 # worktop
    for i in range(4):
        x = 200 + i * 300
        cv.paint([("rrect", x, 460, x + 260, 900, 8)], "#B8BCC4", L, outline=4)            # carts
        cv.paint([("rrect", x + 100, 480, x + 160, 496, 6)], "#D7263D", L, outline=2)
        cv.flat([("line", [(x + 20, 520), (x + 240, 520)], 3)], "#8A8E96")
    for (x, y) in ((320, 400), (420, 400)):
        cv.paint([("rrect", x - 30, y - 80, x + 30, y, 10)], "#C8CCD4", L, outline=3)
        cv.flat([("line", [(x + 30, y - 60), (x + 50, y - 50)], 5)], "#2A2A30")
    cv.paint([("rrect", 1520, 80, 1880, 900, 10)], "#E8E4DC", L, outline=4)                # door + window
    cv.paint([("ellipse", 1700, 300, 70, 90)], "#C8C4BC", L, outline=3)
    cv.flat([("ellipse", 1700, 300, 54, 74)], "#9FC8F0")
    cv.paint([("rrect", 1560, 500, 1600, 540, 8)], "#5A5E66", L, outline=2.5)
    cv.vgrad([(0, "#5A5E66"), (1, "#3A3E46")], 900, 1080)
    return _done(cv, ("#D8D8D4", [(960, 60, 1000, "#FFF6E0", 0.45)]), bloom=(0.85, 22, 0.3))
