"""Castle episode environments (Ravenscar Castle, fictional, on a sea cliff)."""
import math
import random

from envs import L_room, _done, floor_tiles  # noqa: F401
from gfx import Canvas, Light
from props import ctext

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


# ================================================================ more sets (production)
def L_stone(warm=True):
    return Light(key_dir=(-0.5, -0.85), key_col="#FFD8A8" if warm else "#C8D8FF", shadow_col="#2A2E58",
                 rim_dir=(0.7, -0.4), rim_col="#9FC8FF", rim_k=0.5)


INT_LIGHT = ("#7E8498", [(960, 300, 900, "#FFD8A0", 0.5)])
NIGHT_INT = ("#4A5078", [(960, 500, 700, "#FFB860", 0.6)])


def plate_gate_passage(sand=0.0):
    """Inside the gate passage looking up the vault: three murder holes; sand level 0..1 fills it."""
    cv = Canvas(seed=310)
    L = L_stone()
    cv.vgrad([(0, "#2A2630"), (1, "#3A3440")])
    stone_wall(cv, L, -40, -40, 1960, 1120, seed=311, bw=110, bh=56, base="#4A4440")
    cv.paint([("ellipse", 960, -200, 1200, 760)], "#5A544C", L, outline=6, tex=0.1)   # barrel vault
    for i, mx in enumerate((560, 960, 1360)):
        cv.paint([("rrect", mx - 70, 180, mx + 70, 300, 6)], "#0E0C12", None, outline=5, flat=True)
        cv.soft([("rrect", mx - 50, 190, mx + 50, 290, 6)], "#FFE8B0", blur=20, alpha=0.35, add=True)
    cv.paint([("rrect", 700, 560, 1220, 1100, 0), ("ellipse", 960, 560, 260, 200)], "#6E4A2C", L, outline=6,
             tex=0.15)   # back of the gate
    if sand > 0:
        top = 1080 - 900 * sand
        cv.paint([("poly", [(-20, 1100), (-20, top + 80), (960, top), (1940, top + 80), (1940, 1100)])], "#D8B878",
                 L, outline=4, tex=0.2)
    return _done(cv, INT_LIGHT, bloom=None)


def plate_wall_walk(kind="overcast"):
    """On top of the curtain wall: walkway, battlements, the courtyard below left, the sea/land beyond."""
    cv = Canvas(seed=320)
    L = L_stone(kind != "night")
    sky(cv, "sunset" if kind == "sunset" else ("overcast" if kind != "sunny" else "sunny"))
    cv.vgrad([(0, "#5A6A88"), (1, "#3A4860")], 520, 760)   # sea / far land
    stone_wall(cv, L, -40, 600, 1960, 1100, seed=321, bw=120, bh=60)
    cv.paint([("poly", [(-40, 860), (1960, 860), (1960, 1100), (-40, 1100)])], "#8A8274", L, outline=4, tex=0.12)
    battlements(cv, L, -40, 1960, 700, 120, 80, 110)
    if kind == "night":
        cv.haze("#141830", 0.55)
    return _done(cv, ("#8A90A4" if kind != "night" else "#4A5078", [(960, 300, 900, "#FFE0B8", 0.35)]), bloom=None)


def plate_tower_room(slit=True, garderobe=False):
    cv = Canvas(seed=330)
    L = L_stone()
    stone_wall(cv, L, -40, -40, 1960, 1120, seed=331, bw=100, bh=52, base="#4A4440")
    floor_tiles(cv, 820, col="#5A544C", line="#4A443E")
    if slit:   # wide splay inside, narrow slit
        cv.paint([("poly", [(760, 220), (1160, 220), (1000, 300), (1000, 640), (1160, 720), (760, 720), (920, 640),
                            (920, 300)])], "#3A3632", L, outline=5)
        cv.paint([("rrect", 948, 280, 972, 660, 4)], "#B8C8E0", None, outline=3, flat=True)
        cv.soft([("rrect", 940, 280, 980, 660, 4)], "#E8F0FF", blur=20, alpha=0.5, add=True)
    if garderobe:   # little stone seat with a hole, in an alcove
        cv.paint([("rrect", 1300, 380, 1700, 820, 30)], "#2A2622", None, outline=5, flat=True)
        cv.paint([("rrect", 1330, 640, 1670, 720, 10)], "#8E8676", L, outline=5, tex=0.12)
        cv.paint([("ellipse", 1500, 650, 70, 20)], "#0A0A0E", None, outline=3, flat=True)
    return _done(cv, INT_LIGHT, bloom=None)


def plate_great_hall(fire=False):
    cv = Canvas(seed=340)
    L = L_stone()
    stone_wall(cv, L, -40, -40, 1960, 1120, seed=341, bw=110, bh=56, base="#4A4440")
    for x in (300, 1620):   # tall windows
        cv.paint([("rrect", x - 70, 120, x + 70, 520, 70)], "#3A4A6A", L, outline=5)
        cv.soft([("rrect", x - 60, 130, x + 60, 510, 60)], "#9AB8E8", blur=24, alpha=0.4, add=True)
    cv.paint([("rrect", 700, 260, 1220, 760, 10)], "#6E685C", L, outline=6, tex=0.1)   # fireplace
    cv.paint([("rrect", 780, 420, 1140, 760, 20)], "#141012", None, outline=5, flat=True)
    cv.paint([("rrect", 680, 240, 1240, 290, 6)], "#8E8676", L, outline=5)
    floor_tiles(cv, 760, col="#6A5A48", line="#5A4A3A")
    for bx in (260, 1660):   # long oak tables / benches
        cv.paint([("rrect", bx - 200, 820, bx + 200, 860, 8)], "#6A4426", L, outline=5, tex=0.12)
    light = NIGHT_INT
    if fire:
        light = ("#6A6880", [(960, 680, 800, "#FF9A40", 0.9)])
    return _done(cv, light, bloom=None)


def plate_car_park():
    """Outside the walls: car park, ticket hut, gift shop hut, the castle wall behind."""
    cv = Canvas(seed=350)
    L = L_stone()
    sky(cv, "sunny")
    stone_wall(cv, L, -40, 260, 1960, 640, seed=351, bw=100, bh=50)
    battlements(cv, L, -40, 1960, 260)
    cv.paint([("rrect", -20, 640, 1940, 1100, 0)], "#4A4A52", L, outline=4, tex=0.05)
    for x in range(80, 1920, 220):
        cv.flat([("rrect", x, 820, x + 8, 1000, 2)], "#E8E8E8")
    cv.paint([("rrect", 1260, 440, 1720, 700, 8)], "#8A6A4A", L, outline=5, tex=0.1)   # gift shop hut
    cv.paint([("poly", [(1230, 450), (1490, 330), (1750, 450)])], "#2A5A8A", L, outline=5)
    ctext(cv, "GIFT SHOP", 1490, 480, 40, "#F2E6C8")
    cv.paint([("rrect", 1340, 520, 1460, 640, 4)], "#9FC8E0", None, outline=4, flat=True)
    cv.paint([("rrect", 200, 520, 420, 700, 6)], "#C8A060", L, outline=5)   # ticket hut
    ctext(cv, "TICKETS", 310, 560, 30, "#3A2414")
    return _done(cv, ("#B0B4C0", [(960, 200, 900, "#FFF0C8", 0.4)]), bloom=None)


def plate_culvert():
    cv = Canvas(seed=360)
    L = L_stone()
    cv.vgrad([(0, "#1E1E26"), (1, "#14141A")])
    for k, col in ((1.0, "#6E685C"), (0.72, "#5E584E"), (0.5, "#4E4842"), (0.34, "#3E3A36")):
        w, h = 1000 * k, 620 * k
        cv.paint([("ellipse", 960, 540 - h * 0.1, w, h), ("ellipse", 960, 540 - h * 0.1, w * 0.9, h * 0.86, "sub")],
                 col, L, outline=4, tex=0.1, rim=0)
    cv.paint([("ellipse", 960, 900, 900, 160)], "#3A5A6A", None, outline=3, flat=True)
    cv.soft([("ellipse", 960, 500, 120, 90)], "#9AB8D8", blur=30, alpha=0.5, add=True)
    return _done(cv, ("#5A6078", [(960, 520, 500, "#FFD890", 0.6)]), bloom=None)


def plate_corner(night=False, collapsed=False):
    """The ruined corner tower from the wall walk: rubble slope, the barricade gap."""
    cv = Canvas(seed=370)
    L = L_stone(not night)
    sky(cv, "overcast")
    cv.vgrad([(0, "#6A7A5E"), (1, "#4E5E44")], 640, 1080)   # fields outside
    stone_wall(cv, L, -40, 300, 760, 900, seed=371, bw=96, bh=48)
    battlements(cv, L, -40, 760, 300)
    stone_wall(cv, L, 1160, 300, 1960, 900, seed=372, bw=96, bh=48)
    battlements(cv, L, 1160, 1960, 300)
    cv.paint([("poly", [(760, 300), (860, 420), (900, 560), (1060, 520), (1160, 300), (1160, 900), (760, 900)])],
             "#7E7668", L, outline=5, tex=0.15)   # broken tower stump
    if collapsed:
        cv.paint([("poly", [(700, 900), (900, 600), (1040, 620), (1220, 900)])], "#8E8676", L, outline=5, tex=0.2)
    cv.paint([("rrect", -20, 900, 1940, 1100, 0)], "#5A6E44", L, outline=3, tex=0.1)
    if night:
        cv.haze("#141830", 0.55)
    return _done(cv, ("#8A90A4" if not night else "#4A5078", [(960, 300, 900, "#FFE0B8", 0.3)]), bloom=None)


def plate_chapel():
    cv = Canvas(seed=380)
    L = L_stone()
    stone_wall(cv, L, -40, -40, 1960, 1120, seed=381, bw=90, bh=46, base="#4A4440")
    cv.paint([("poly", [(860, 760), (860, 260), (960, 120), (1060, 260), (1060, 760)])], "#2A3048", L, outline=5)
    cv.soft([("rrect", 880, 200, 1040, 740, 40)], "#C8B0FF", blur=30, alpha=0.4, add=True)
    cv.flat([("line", [(1500, -20), (1500, 700)], 10)], "#C8A060")   # bell rope
    cv.paint([("ellipse", 1500, 720, 22, 40)], "#D8B47A", L, outline=3)
    r = random.Random(4)
    for i in range(14):   # old graffiti
        x, y = r.uniform(200, 760), r.uniform(380, 700)
        ctext(cv, r.choice(["J.H. 1642", "W·T", "1811", "M R", "AB 1704", "+", "E.L.", "1599"]), x, y, 22, "#3A3430",
              alpha=0.7)
    floor_tiles(cv, 820, col="#5A544C", line="#4A443E")
    return _done(cv, ("#7E8498", [(960, 400, 800, "#E8D8FF", 0.4)]), bloom=None)


def plate_stairs_close(gap=False, night=False):
    cv = Canvas(seed=390)
    L = Light(key_dir=(0.7, -0.6), key_col="#FFE0C0", shadow_col="#3A2E58", rim_dir=(0.8, -0.3), rim_col="#FFB080",
              rim_k=0.6)
    sky(cv, "overcast")
    cv.vgrad([(0, "#4A5A8A"), (1, "#2A3458")], 420, 1080)
    cv.paint([("poly", [(-20, 0), (700, 0), (900, 1100), (-20, 1100)])], "#6A5E52", L, outline=6, tex=0.18)
    for i in range(14):   # steps descending toward bottom right
        x, y = 260 + i * 90, 200 + i * 62
        if gap and 6 <= i <= 8:
            continue
        cv.paint([("rrect", x, y, x + 200, y + 40, 6)], "#B8AE9C", L, outline=4, tex=0.12)
    for i in range(20):
        cv.soft([("ellipse", 1100 + i * 40, 1050, 60, 18)], "#F4F8FC", blur=6, alpha=0.6)
    if night:
        cv.haze("#141830", 0.5)
    return _done(cv, CLIFF_LIGHT, bloom=None)


def plate_sea(dawn=True):
    cv = Canvas(seed=400)
    sky(cv, "sunset" if dawn else "overcast")
    cv.vgrad([(0, "#5A6A9A"), (1, "#2A3458")], 520, 1080)
    r = random.Random(5)
    for i in range(80):
        x, y = r.uniform(0, 1920), r.uniform(530, 1070)
        cv.flat([("line", [(x, y), (x + r.uniform(30, 90), y)], 2)], "#F0C0A0", alpha=0.4)
    L = L_stone()
    stone_wall(cv, L, 60, 300, 480, 520, seed=401, bw=50, bh=26)   # the castle far away on its cliff
    battlements(cv, L, 60, 480, 300, 30, 20, 30)
    cv.paint([("poly", [(0, 520), (560, 520), (620, 600), (0, 640)])], "#5A4E46", L, outline=4)
    return _done(cv, ("#A8A0B0", [(1500, 300, 1000, "#FFC890", 0.5)]), bloom=(0.85, 30, 0.3))


def plate_keep_roof(night=True):
    cv = Canvas(seed=410)
    L = L_stone(not night)
    sky(cv, "overcast")
    cv.vgrad([(0, "#3A4858"), (1, "#2A3442")], 560, 800)
    cv.paint([("rrect", -20, 760, 1940, 1100, 0)], "#7E7668", L, outline=4, tex=0.12)
    battlements(cv, L, -40, 1960, 800, 110, 70, 110)
    if night:
        cv.haze("#101428", 0.6)
    return _done(cv, ("#4A5078" if night else "#A8A0B0", [(960, 800, 700, "#FFB860", 0.5)]), bloom=None)
