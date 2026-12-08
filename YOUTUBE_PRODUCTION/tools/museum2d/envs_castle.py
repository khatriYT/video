"""Castle episode environments (Ravenscar Castle, fictional, on a sea cliff)."""
import math
import random

from envs import L_room, _done, floor_tiles  # noqa: F401
from gfx import Canvas, Light

STONE = ["#8E8676", "#9A9282", "#847C6E", "#A39B8A"]


def stone_wall(cv, L, x0, y0, x1, y1, seed=1, bw=90, bh=46, base=None, tex=0.12, outline=2.5):
    """Coursed stone blocks with colour variation."""
    r = random.Random(seed)
    cv.paint([("rrect", x0, y0, x1, y1, 2)], base or "#6E685C", None, outline=4, flat=True)
    y = y0
    row = 0
    while y < y1:
        x = x0 - (bw / 2 if row % 2 else 0)
        while x < x1:
            w = bw * r.uniform(0.75, 1.25)
            xa, xb = max(x0, x + 2), min(x1, x + w - 2)
            if xb > xa + 6:
                cv.paint([("rrect", xa, y + 2, xb, min(y1, y + bh - 2), 5)], r.choice(STONE), L, outline=outline,
                         tex=tex, rim=0, size_hint=bh)
            x += w
        y += bh
        row += 1


def battlements(cv, L, x0, x1, y, merlon=60, gap=40, h=60, col="#9A9282"):
    x = x0
    while x < x1:
        cv.paint([("rrect", x, y - h, min(x1, x + merlon), y + 4, 4)], col, L, outline=4, tex=0.1)
        x += merlon + gap


def sky(cv, kind="overcast"):
    if kind == "overcast":
        cv.vgrad([(0, "#4A5266"), (0.5, "#7A8296"), (0.75, "#A8A8B4")], 0, 760)
    elif kind == "sunny":
        cv.vgrad([(0, "#4A8AD0"), (0.6, "#9AC8EE"), (1, "#D8ECF8")], 0, 760)
    else:   # sunset
        cv.vgrad([(0, "#3A3A6A"), (0.45, "#C86A6A"), (0.62, "#F0A060"), (0.75, "#F8D090")], 0, 760)
    r = random.Random(7)
    for i in range(7):
        x, y = r.uniform(0, 1920), r.uniform(60, 360)
        col = {"overcast": "#9098A8", "sunny": "#F4F8FC", "sunset": "#E89A80"}[kind]
        cv.soft([("ellipse", x, y, r.uniform(160, 320), r.uniform(30, 60))], col, blur=22, alpha=0.6)


# ================================================================ gatehouse from the bridge (hook, Day 19)
GATE_LIGHT = ("#8A90A4", [(960, 300, 900, "#FFE0B8", 0.35), (960, 1080, 900, "#3FD49A", 0.3)])


def gatehouse(cv, L, cx=960, top=150, base=820):
    for tx in (cx - 380, cx + 380):   # two round drum towers
        stone_wall(cv, L, tx - 170, top + 40, tx + 170, base, seed=int(tx), bw=80, bh=44)
        cv.soft([("rrect", tx - 170, top + 40, tx - 90, base, 0)], "#1E1A28", blur=20, alpha=0.35)
        cv.soft([("rrect", tx + 100, top + 40, tx + 170, base, 0)], "#FFF0D8", blur=20, alpha=0.12, add=True)
        battlements(cv, L, tx - 185, tx + 185, top + 40, 55, 35, 55)
        for sy in (360, 560):   # arrow slits
            cv.paint([("rrect", tx - 7, sy, tx + 7, sy + 90, 3)], "#141018", None, outline=2, flat=True)
    stone_wall(cv, L, cx - 210, top + 120, cx + 210, base, seed=5, bw=84, bh=44)
    battlements(cv, L, cx - 215, cx + 215, top + 120, 55, 35, 55)
    # arch, oak gate, portcullis
    cv.paint([("rrect", cx - 150, 440, cx + 150, base, 0), ("ellipse", cx, 440, 150, 120)], "#2A2228", None,
             outline=6, flat=True)
    cv.paint([("rrect", cx - 130, 450, cx + 130, base, 0), ("ellipse", cx, 450, 130, 100)], "#6E4A2C", L, outline=5,
             tex=0.15)
    for px in range(int(cx - 110), int(cx + 130), 44):
        cv.flat([("line", [(px, 360), (px, base)], 3)], "#4A3020")
    for by in (520, 640, 760):
        cv.paint([("rrect", cx - 130, by, cx + 130, by + 14, 3)], "#3A3E48", L, outline=2)
    for px in range(int(cx - 120), int(cx + 140), 34):   # portcullis (raised a little, teeth showing)
        cv.flat([("line", [(px, 420), (px, 520)], 7)], "#2A2E36")
        cv.flat([("poly", [(px - 5, 520), (px, 540), (px + 5, 520)])], "#2A2E36")
    cv.flat([("line", [(cx - 130, 470), (cx + 130, 470)], 6), ("line", [(cx - 130, 505), (cx + 130, 505)], 6)],
            "#2A2E36")
    # three murder holes shown as dark slots above the arch (outside view: machicolation)
    for mx in (-90, 0, 90):
        cv.paint([("rrect", cx + mx - 22, top + 190, cx + mx + 22, top + 214, 3)], "#141018", None, outline=2,
                 flat=True)


def plate_gate_bridge():
    cv = Canvas(seed=301)
    L = Light(key_dir=(-0.5, -0.85), key_col="#FFE8C8", shadow_col="#2A2E58", rim_dir=(0.7, -0.4), rim_col="#C8D8FF",
              rim_k=0.4)
    sky(cv, "overcast")
    for i, (x, h) in enumerate(((0, 300), (240, 220), (1680, 260))):   # distant headland trees
        cv.soft([("ellipse", x + 120, 760, 260, h)], "#4A5A4E", blur=10, alpha=0.8)
    for sx, ex in ((-40, 560), (1360, 1960)):   # curtain walls either side (behind the towers)
        stone_wall(cv, L, sx, 420, ex, 820, seed=sx + 9, bw=96, bh=48)
        battlements(cv, L, sx, ex, 420)
    gatehouse(cv, L)
    # moat (water) and the stone bridge to the gate
    cv.vgrad([(0, "#3A5A6A"), (1, "#22343E")], 820, 1080)
    for i in range(30):
        y = 840 + i * 8
        cv.flat([("line", [(0, y), (1920, y + 4)], 2)], "#5A7A8A", alpha=0.25)
    cv.paint([("poly", [(800, 820), (1120, 820), (1300, 1080), (620, 1080)])], "#8A8274", L, outline=5, tex=0.12)
    for side in (-1, 1):
        cv.paint([("poly", [(960 + side * 160, 812), (960 + side * 176, 812), (960 + side * 360, 1080),
                            (960 + side * 330, 1080)])], "#6E685C", L, outline=4)
    return _done(cv, GATE_LIGHT, bloom=None)


# ================================================================ courtyard with the well (Day 2-3, Day 21)
YARD_LIGHT = ("#B0B4C0", [(700, 200, 900, "#FFF0C8", 0.45)])


def plate_courtyard_well():
    cv = Canvas(seed=302)
    L = Light(key_dir=(-0.6, -0.75), key_col="#FFF0C8", shadow_col="#3A4270", rim_dir=(0.7, -0.4), rim_col="#C8E0FF",
              rim_k=0.4)
    sky(cv, "sunny")
    # the keep: tall square tower behind
    stone_wall(cv, L, 620, 60, 1300, 700, seed=11, bw=90, bh=46)
    battlements(cv, L, 610, 1310, 60, 70, 40, 60)
    cv.soft([("rrect", 1150, 60, 1300, 700, 0)], "#2A2E58", blur=30, alpha=0.3)
    for wx, wy in ((800, 200), (1120, 200), (960, 360)):
        cv.paint([("rrect", wx - 26, wy, wx + 26, wy + 90, 26)], "#1A1820", None, outline=3, flat=True)
    # flags + bunting from the medieval weekend
    for fx in (560, 1360):
        cv.flat([("line", [(fx, 760), (fx, 230)], 6)], "#5A3A22")
        cv.paint([("poly", [(fx, 240), (fx + 120, 260), (fx, 300)])], "#D7263D" if fx < 900 else "#E8C25A", L,
                 outline=3)
    for i in range(22):
        x = 560 + i * 37
        y = 300 + math.sin(i / 21 * math.pi) * 60
        cv.paint([("poly", [(x, y), (x + 30, y + 2), (x + 15, y + 34)])], ["#D7263D", "#2F6FD0", "#E8C25A", "#2A8A5A"][i % 4],
                 None, outline=2, flat=True)
    # curtain walls left/right with a re-enactors' tent and the tea room
    stone_wall(cv, L, -40, 360, 520, 760, seed=12)
    stone_wall(cv, L, 1400, 360, 1960, 760, seed=13)
    battlements(cv, L, -40, 520, 360)
    battlements(cv, L, 1400, 1960, 360)
    cv.paint([("poly", [(80, 760), (260, 560), (440, 760)])], "#E8DCC4", L, outline=5, tex=0.08)
    cv.flat([("poly", [(220, 760), (260, 620), (300, 760)])], "#5A4A3A")
    cv.paint([("rrect", 1500, 560, 1860, 760, 8)], "#C8B48A", L, outline=5)
    cv.paint([("poly", [(1480, 570), (1680, 470), (1880, 570)])], "#8A3A2A", L, outline=5)
    from props import ctext
    ctext(cv, "TEA ROOM", 1680, 600, 34, "#3A2414")
    # grass courtyard + cobbles
    cv.paint([("rrect", -20, 740, 1940, 1100, 0)], "#6E9A4E", L, outline=3, tex=0.12)
    r = random.Random(3)
    for i in range(90):
        x, y = r.uniform(0, 1920), r.uniform(760, 1080)
        cv.flat([("ellipse", x, y, 30, 12)], "#8A8274", alpha=0.5)
    return _done(cv, YARD_LIGHT, bloom=None)


def well(cv, L, cx=960, cy=860, s=1.0, grille=True, open_k=0.0):
    """Round stone well (front view) with an iron grille that can swing open."""
    cv.paint([("ellipse", cx, cy, 230 * s, 70 * s)], "#8E8676", L, outline=6, tex=0.1)
    cv.paint([("rrect", cx - 230 * s, cy, cx + 230 * s, cy + 150 * s, 10)], "#9A9282", L, outline=6, tex=0.12)
    for i in range(-2, 3):
        cv.flat([("line", [(cx + i * 92 * s, cy + 10 * s), (cx + i * 92 * s, cy + 150 * s)], 3)], "#6E685C")
    cv.flat([("line", [(cx - 230 * s, cy + 75 * s), (cx + 230 * s, cy + 75 * s)], 3)], "#6E685C")
    cv.paint([("ellipse", cx, cy, 190 * s, 52 * s)], "#0A0A10", None, outline=4, flat=True)
    if grille:
        k = 1 - open_k
        for gx in range(-170, 171, 34):
            cv.flat([("line", [(cx + gx * s, cy - 50 * s * k), (cx + gx * s, cy + 50 * s)], 6 * s)], "#2A2E36")
        cv.flat([("line", [(cx - 190 * s, cy), (cx + 190 * s, cy)], 6 * s)], "#2A2E36")
        cv.paint([("rrect", cx + 150 * s, cy - 10 * s, cx + 196 * s, cy + 40 * s, 6)], "#C9A24A", L, outline=4)


# ================================================================ sea stairs from the cliff top (Day 23-30)
CLIFF_LIGHT = ("#A8A0B0", [(1500, 300, 1000, "#FFC890", 0.55)])


def plate_sea_stairs(kind="sunset"):
    cv = Canvas(seed=303)
    L = Light(key_dir=(0.7, -0.6), key_col="#FFC890", shadow_col="#3A2E58", rim_dir=(0.8, -0.3), rim_col="#FFB080",
              rim_k=0.8)
    sky(cv, kind)
    cv.soft([("ellipse", 1500, 520, 240, 70)], "#FFE0A0", blur=50, alpha=0.7, add=True)
    cv.vgrad([(0, "#4A5A8A"), (1, "#2A3458")], 560, 1080)   # sea
    r = random.Random(9)
    for i in range(60):
        x, y = r.uniform(600, 1920), r.uniform(570, 1060)
        cv.flat([("line", [(x, y), (x + r.uniform(30, 90), y)], 2)], "#F0B080", alpha=0.5)
    # cliff (left), the castle on top, stairs zigzagging down
    cv.paint([("poly", [(-20, 380), (420, 330), (700, 420), (820, 640), (760, 900), (900, 1100), (-20, 1100)])],
             "#6A5E52", L, outline=6, tex=0.18)
    cv.paint([("poly", [(-20, 380), (420, 330), (700, 420), (640, 440), (380, 380), (-20, 420)])], "#5E8A4A", L,
             outline=4, tex=0.12)
    stone_wall(cv, L, 40, 120, 520, 380, seed=21, bw=60, bh=32)
    battlements(cv, L, 40, 520, 120, 40, 26, 40)
    stone_wall(cv, L, 300, 20, 480, 120, seed=22, bw=50, bh=28)
    battlements(cv, L, 296, 484, 20, 34, 22, 34)
    cv.paint([("rrect", 470, 300, 530, 380, 30)], "#2A2E36", L, outline=4)   # the iron sea door
    pts = [(500, 380), (700, 470), (560, 560), (760, 660), (620, 760), (820, 860), (700, 960), (880, 1040)]
    for a, b in zip(pts, pts[1:]):   # stairs as stepped bands
        cv.paint([("line", [a, b], 34)], "#B8AE9C", L, outline=4)
        n = 7
        for j in range(n):
            t = j / n
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            cv.flat([("line", [(x - 12, y - 6), (x + 12, y + 6)], 3)], "#8A8274")
    cv.paint([("rrect", 820, 1030, 980, 1060, 4)], "#8A8274", L, outline=4)   # landing
    for i in range(14):   # surf on the rocks
        x = 760 + i * 50
        cv.soft([("ellipse", x, 1060 + (i % 3) * 8, 50, 16)], "#F4F8FC", blur=6, alpha=0.7)
    return _done(cv, CLIFF_LIGHT, bloom=(0.85, 30, 0.35))
