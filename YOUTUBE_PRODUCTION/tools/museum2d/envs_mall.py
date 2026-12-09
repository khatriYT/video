"""Mall environments (Visual Bible S1E3 §5): Harbour Point Shopping Centre (fictional, invented store names).
Every plate follows §3.1: three depth layers, light sources visible, no featureless 240x270 cell, variation every
3-5 repeated elements, time props by day (§5.3).
"""
import math
import random

from envs import _done
from gfx import Canvas, Light
from props import ctext

INK = "#1E1A2A"
DAY_LIGHT = ("#C8C4C0", [(960, 60, 1100, "#FFF4DC", 0.55), (300, 600, 600, "#FFE0B0", 0.2),
                         (1600, 600, 600, "#D8E8FF", 0.2)])
NIGHT_LIGHT = ("#3A4060", [(960, 60, 900, "#9FB4FF", 0.25)])


def L_mall(night=False):
    if night:
        return Light(key_dir=(0.2, -0.95), key_col="#9FB4FF", shadow_col="#141830", rim_dir=(-0.7, -0.3),
                     rim_col="#6CF0A8", rim_k=0.5)
    return Light(key_dir=(-0.3, -0.95), key_col="#FFF4DC", shadow_col="#4A5078", rim_dir=(0.7, -0.4),
                 rim_col="#FFFFFF", rim_k=0.35)


# ------------------------------------------------------------------ building blocks
def skylight(cv, L, y0=0, y1=190, night=False):
    """Glass roof: 6x3 panes with steel ribs, sky + clouds behind, 1 cracked pane, hanging light rods."""
    sky = [(0, "#9FC8F0"), (1, "#E0EEF8")] if not night else [(0, "#0E1430"), (1, "#2A3460")]
    cv.vgrad(sky, y0, y1)
    r = random.Random(4)
    if not night:
        for i in range(7):   # clouds (3 layers)
            x, y, w = r.uniform(0, 1920), r.uniform(y0 + 30, y1 - 30), r.uniform(120, 260)
            cv.soft([("ellipse", x, y, w, w * 0.25), ("ellipse", x + w * 0.4, y - 10, w * 0.5, w * 0.22)], "#FFFFFF",
                    blur=14, alpha=0.7)
    else:
        cv.particles("dust", 140, (0, y0, 1920, y1), seed=9, size=(1, 2), color="#FFFFFF", alpha=(0.3, 0.9))
    ribs = []
    for i in range(7):
        x = i * 320
        ribs.append(("rrect", x - 9, y0, x + 9, y1, 2))
    for j in range(4):
        y = y0 + j * (y1 - y0) / 3
        ribs.append(("rrect", 0, y - 6, 1920, y + 6, 2))
    cv.paint(ribs, "#5A6270" if not night else "#2A3040", L, outline=2.5, tex=0.05)
    for i in range(6):   # glass glare diagonals per pane
        x = i * 320 + 40
        cv.flat([("line", [(x, y1 - 20), (x + 90, y0 + 20)], 6), ("line", [(x + 30, y1 - 20), (x + 110, y0 + 30)], 2)],
                "#FFFFFF", alpha=0.18 if not night else 0.06)
    cv.flat([("line", [(1370, 70), (1400, 100), (1385, 130), (1420, 160)], 2)], "#FFFFFF", alpha=0.5)   # crack
    cv.paint([("rrect", 0, y1 - 4, 1920, y1 + 22, 2)], "#E8E4DC" if not night else "#3A3E50", L, outline=3)


def shopfront(cv, L, x0, y0, x1, y1, name, sign_col, goods, seed=0, night=False, shutter=0.0, lit=True):
    """Store: backlit sign box, glass with 2 glare bands + reflection, goods inside, door + handle, floor mat.
    shutter 0..1 = roll-down metal shutter (closed later in the story)."""
    r = random.Random(seed)
    w = x1 - x0
    # interior (darker, warm), back shelves
    cv.paint([("rrect", x0, y0 + 70, x1, y1, 0)], "#3A3440" if night else "#F0E6D8", None, outline=0, flat=True)
    cv.flat([("rrect", x0, y0 + 70, x1, y1, 0)], sign_col, alpha=0.08 if not night else 0.05)   # store-colour tint
    if not night:
        cv.soft([("ellipse", (x0 + x1) / 2, y0 + 120, w * 0.45, 60)], "#FFF8E0", blur=30, alpha=0.6, add=True)
    nsh = max(1, min(3, int((y1 - y0 - 110) // 70)))
    for i in range(nsh):   # shelves (as many as fit)
        yy = y0 + 140 + i * 70 if nsh == 3 else y0 + 120 + i * 60
        cv.paint([("rrect", x0 + 20, yy, x1 - 20, yy + 10, 2)], "#B89A78" if not night else "#4A4040", L, outline=2)
        n = int(w / 34)
        for j in range(n):   # goods on each shelf: boxes/bottles in the store colour family
            gx = x0 + 30 + j * (w - 60) / n
            gw, gh = r.uniform(12, 22), r.uniform(20, 44)
            col = r.choice(goods)
            if r.random() < 0.15:
                continue    # gaps (variation rule)
            cv.paint([("rrect", gx, yy - gh, gx + gw, yy, 2)], col, None, outline=1.6, flat=True)
            cv.flat([("rrect", gx + 2, yy - gh * 0.6, gx + gw - 2, yy - gh * 0.45, 0)], "#FFFFFF", alpha=0.5)
    # glass + frame
    cv.flat([("rrect", x0, y0 + 70, x1, y1, 0)], "#BFD8E0", alpha=0.22 if not night else 0.08)
    for (o, wd, a) in ((0.15, 26, 0.22), (0.32, 8, 0.25), (0.7, 18, 0.15)):
        gx = x0 + w * o
        cv.flat([("poly", [(gx, y1), (gx + wd, y1), (gx + wd + 120, y0 + 70), (gx + 120, y0 + 70)])], "#FFFFFF",
                alpha=a * (0.4 if night else 1))
    # door in the middle third + handle + floor mat
    dx0, dx1 = x0 + w * 0.36, x0 + w * 0.64
    cv.paint([("rrect", dx0, y0 + 110, dx1, y1, 0)], "#BFD8E0", None, outline=3, alpha=0.25, flat=True)
    cv.paint([("rrect", dx1 - 22, y0 + 260, dx1 - 14, y0 + 330, 3)], "#C8CCD4", L, outline=2)
    cv.paint([("rrect", dx0 - 20, y1 + 6, dx1 + 20, y1 + 22, 4)], "#4A4E5A", None, outline=2, flat=True)
    frame = [("rrect", x0, y0 + 64, x1, y0 + 76, 0), ("rrect", x0, y0 + 64, x0 + 10, y1, 0), ("rrect", x1 - 10, y0 + 64, x1, y1, 0),
             ("rrect", dx0 - 4, y0 + 106, dx0 + 4, y1, 0), ("rrect", dx1 - 4, y0 + 106, dx1 + 4, y1, 0)]
    cv.paint(frame, "#6A7080", L, outline=2)
    if shutter > 0:
        sy = y0 + 70 + (y1 - y0 - 70) * shutter
        cv.paint([("rrect", x0 + 6, y0 + 70, x1 - 6, sy, 0)], "#8A8E96", L, outline=3, tex=0.06)
        for yy in range(int(y0 + 82), int(sy), 14):
            cv.flat([("line", [(x0 + 8, yy), (x1 - 8, yy)], 2)], "#5A5E66", alpha=0.8)
    # sign box (backlit), letters with inner glow
    cv.paint([("rrect", x0 - 6, y0, x1 + 6, y0 + 64, 6)], "#2A2A34", L, outline=3)
    cv.paint([("rrect", x0 + 8, y0 + 8, x1 - 8, y0 + 56, 4)], sign_col, None, outline=0, flat=True)
    if lit:
        cv.soft([("rrect", x0 + 8, y0 + 8, x1 - 8, y0 + 56, 4)], sign_col, blur=18, alpha=0.5, add=True)
    ctext(cv, name, (x0 + x1) / 2, y0 + 33, 34, "#FFFFFF" if lit else "#BBBBBB")


def floor_tiles(cv, y0=800, y1=1080, vp=(960, 420), night=False, seed=1):
    """Polished tiles in perspective, grout lines, every 5th tile varied, light-reflection streaks."""
    base = "#E8E2D8" if not night else "#2A2E40"
    cv.vgrad([(0, base), (1, "#D0C8BC" if not night else "#1E2232")], y0, y1)
    r = random.Random(seed)
    rows = [y0 + (y1 - y0) * (t ** 1.6) for t in [i / 7 for i in range(1, 8)]]
    for y in rows:
        cv.flat([("line", [(0, y), (1920, y)], 2)], "#000000", alpha=0.12)
    for i in range(-12, 13):
        xb = vp[0] + i * 200
        x0 = vp[0] + (xb - vp[0]) * (y0 - vp[1]) / (y1 - vp[1])
        cv.flat([("line", [(x0, y0), (xb, y1)], 2)], "#000000", alpha=0.12)
    for _ in range(14):     # varied tiles
        x, y = r.uniform(0, 1920), r.uniform(y0 + 20, y1)
        cv.flat([("ellipse", x, y, r.uniform(40, 90), r.uniform(8, 16))], "#000000" if r.random() < .5 else "#FFFFFF",
                alpha=0.04)
    for x in (320, 960, 1600):   # reflections of the skylight/lights
        cv.soft([("rrect", x - 22, y0 + 4, x + 22, y1, 20)], "#FFFFFF", blur=24, alpha=0.18 if not night else 0.06,
                add=True)


def balcony(cv, L, y, night=False):
    """Upper-floor edge: slab, 40 px glass panels with posts, black handrail."""
    cv.paint([("rrect", 0, y, 1920, y + 40, 0)], "#E0DAD0" if not night else "#3A3E50", L, outline=3, tex=0.04)
    cv.flat([("rrect", 0, y + 40, 1920, y + 52, 0)], "#000000", alpha=0.25)
    posts = []
    for i in range(0, 1960, 120):
        posts.append(("rrect", i - 4, y - 70, i + 4, y, 1))
    cv.flat([("rrect", 0, y - 70, 1920, y, 0)], "#BFD8E0", alpha=0.18)
    for i in range(0, 1920, 120):
        cv.flat([("line", [(i + 20, y - 6), (i + 60, y - 64)], 4)], "#FFFFFF", alpha=0.15)
    cv.paint(posts, "#8A8E96", L, outline=2)
    cv.paint([("rrect", 0, y - 78, 1920, y - 68, 4)], "#2A2A30", L, outline=2)


def escalator(cv, L, x0, y0, x1, y1, night=False):
    """Diagonal escalator from floor (x0,y0) up to the balcony (x1,y1): steps, glass side, rubber handrail."""
    wdt = 90
    body = [("poly", [(x0, y0), (x0 + wdt, y0), (x1 + wdt, y1), (x1, y1)])]
    cv.paint(body, "#6A707C" if not night else "#2A2E3A", L, outline=3)
    n = 22
    for i in range(1, n):
        t = i / n
        ax, ay = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        cv.flat([("line", [(ax + 6, ay), (ax + wdt - 6, ay)], 3)], "#3A3E48", alpha=0.9)
    side = [("poly", [(x0 - 10, y0 - 70), (x0 + 10, y0), (x1 + 10, y1), (x1 - 10, y1 - 70)])]
    cv.paint(side, "#BFD8E0", None, outline=2.5, alpha=0.35, flat=True)
    cv.flat([("line", [(x0 - 10, y0 - 74), (x1 - 10, y1 - 74)], 9)], "#1E1E24")
    cv.flat([("line", [(x0 + 20, y0 - 40), (x1 + 20, y1 - 40)], 3)], "#FFFFFF", alpha=0.25)
    cv.paint([("rrect", x0 - 20, y0 - 6, x0 + wdt + 20, y0 + 10, 3)], "#A8ACB4", L, outline=2)


def planter(cv, L, x, y, s=1.0, seed=0):
    """Square planter, 3-tone leaves (bible: planters with 3-tone leaves)."""
    r = random.Random(seed)
    for i in range(14):
        a = math.radians(r.uniform(-160, -20))
        ln = r.uniform(60, 120) * s
        tip = (x + math.cos(a) * ln, y - 60 * s + math.sin(a) * ln)
        col = r.choice(["#3E7A4A", "#4F8F5A", "#2E5E3A"])
        cv.paint([("poly", [(x - 6 * s, y - 60 * s), tip, (x + 6 * s, y - 60 * s)])], col, L, outline=2.2 * s)
        cv.flat([("line", [(x, y - 60 * s), ((x + tip[0]) / 2, (y - 60 * s + tip[1]) / 2)], 1.4 * s)], "#8ACB8A",
                alpha=0.6)
    cv.paint([("rrect", x - 50 * s, y - 70 * s, x + 50 * s, y, 6 * s)], "#7A6A5A", L, outline=3.5 * s, tex=0.08)
    cv.flat([("rrect", x - 50 * s, y - 70 * s, x + 50 * s, y - 60 * s, 0)], "#000000", alpha=0.2)


def bench(cv, L, x, y, s=1.0):
    cv.paint([("rrect", x - 110 * s, y - 52 * s, x + 110 * s, y - 40 * s, 4 * s),
              ("rrect", x - 110 * s, y - 84 * s, x + 110 * s, y - 72 * s, 4 * s)], "#B07A4A", L, outline=3 * s,
             tex=0.12)
    cv.paint([("rrect", x - 96 * s, y - 52 * s, x - 86 * s, y, 2 * s), ("rrect", x + 86 * s, y - 52 * s, x + 96 * s, y,
                                                                         2 * s)], "#3A3A40", L, outline=2.5 * s)


def banner(cv, L, x, y, txt, col, w=140, h=260, size=38):
    cv.flat([("line", [(x + 10, y - 60), (x + 10, y)], 2), ("line", [(x + w - 10, y - 60), (x + w - 10, y)], 2)],
            "#3A3A40")
    cv.paint([("poly", [(x, y), (x + w, y), (x + w, y + h), (x + w / 2, y + h - 30), (x, y + h)])], col, L,
             outline=3, tex=0.05)
    for i, ch in enumerate(txt):
        ctext(cv, ch, x + w / 2, y + size + i * size * 1.15, size, "#FFFFFF")


def directory(cv, L, x, y):
    """Mall directory board: map blocks (store colours), 'YOU ARE HERE' red dot."""
    cv.paint([("rrect", x - 70, y - 300, x + 70, y, 8)], "#2A2E3A", L, outline=3)
    cv.paint([("rrect", x - 58, y - 286, x + 58, y - 90, 4)], "#E8E8E0", None, outline=0, flat=True)
    r = random.Random(3)
    for i in range(12):
        bx, by = x - 54 + (i % 3) * 38, y - 280 + (i // 3) * 46
        cv.flat([("rrect", bx, by, bx + 32, by + 38, 0)], r.choice(["#E8A0A0", "#A0C8E8", "#E8D8A0", "#A8E0B8",
                                                               "#D0B8E8"]))
    cv.flat([("ellipse", x + 10, y - 150, 6, 6)], "#D7263D")
    ctext(cv, "MAP", x, y - 60, 28, "#FFFFFF")


def fountain(cv, L, x, y, night=False):
    cv.paint([("ellipse", x, y, 260, 60)], "#C8C0B4", L, outline=4, tex=0.06)
    cv.paint([("ellipse", x, y - 6, 230, 46)], "#5A8AA8" if not night else "#1E2E40", None, outline=3, flat=True)
    r = random.Random(5)
    for i in range(16):   # coin glints
        cv.flat([("ellipse", x + r.uniform(-200, 200), y - 6 + r.uniform(-30, 30), 3, 2)], "#E8C870", alpha=0.9)
    cv.paint([("rrect", x - 18, y - 120, x + 18, y - 10, 6)], "#C8C0B4", L, outline=3)
    if not night:
        cv.soft([("ellipse", x, y - 150, 40, 50)], "#E0F4FF", blur=10, alpha=0.6)
        for sx in (-1, 1):
            cv.flat([("line", [(x, y - 130), (x + sx * 50, y - 170), (x + sx * 100, y - 40)], 3)], "#E0F4FF",
                    alpha=0.7)


# ------------------------------------------------------------------ plates
def plate_atrium(day=0, night=False):
    """Main hall, front view. Background: skylight, upper floor + balcony, lower shopfronts.
    Midground: escalator, fountain, directory, planters, bench. Foreground: planter leaves cropped bottom-left."""
    cv = Canvas(seed=501)
    L = L_mall(night)
    skylight(cv, L, 0, 190, night)
    # upper floor: wall + small shopfronts
    cv.vgrad([(0, "#E8E2D8" if not night else "#2E3244"), (1, "#D8D0C4" if not night else "#262A3A")], 212, 420)
    up = [("SportZone", "#2F8F5A", ["#E05A3A", "#3A6AD0", "#F0F0F0", "#E8C440"]),
          ("BookNook", "#7A4A2A", ["#C84A3A", "#3A5A8A", "#E8D8A8", "#4A7A4A"]),
          ("Glow Pharmacy", "#2FA8A0", ["#F0F0F0", "#E8A0C0", "#A0D0F0", "#F0E0A0"]),
          ("Cinema 6", "#5A2A7A", ["#E8C440", "#E05A3A", "#F0F0F0", "#2A2A2A"])]
    for i, (nm, col, g) in enumerate(up):
        x0 = 40 + i * 470
        shopfront(cv, L, x0, 220, x0 + 400, 420, nm, col, g, seed=i + 10, night=night,
                  shutter=0.0 if day < 12 else 0.6, lit=not night)
    balcony(cv, L, 440, night)
    # lower floor wall + big shopfronts
    cv.vgrad([(0, "#EDE7DD" if not night else "#2A2E40"), (1, "#E0D8CC" if not night else "#22263A")], 492, 800)
    low = [("PhoneFix", "#2F6FD0", ["#2A2A2A", "#E8E8E8", "#3A7AE0", "#E05A3A"]),
           ("Toy Planet", "#E8862F", ["#E84A8A", "#3AB0E0", "#F0D040", "#60C060", "#A060E0"]),
           ("Bun & Bao", "#C8402F", ["#F0E0C0", "#E8A040", "#F0F0F0"]),
           ("Fresh Market", "#3A9A4A", ["#E05A3A", "#F0C040", "#60B050", "#F0F0F0"])]
    for i, (nm, col, g) in enumerate(low):
        x0 = 30 + i * 480
        shopfront(cv, L, x0, 520, x0 + 420, 800, nm, col, g, seed=i + 20, night=night,
                  shutter=0.0 if day < 8 else 1.0 if i in (1, 3) else 0.0, lit=not night)
    # hanging banners from the skylight
    banner(cv, L, 444, 236, "SALE", "#E84A8A", w=62, h=190, size=26)          # in the gaps between stores
    banner(cv, L, 1384, 236, "OPEN", "#2FA8A0", w=62, h=190, size=26)
    floor_tiles(cv, 800, 1080, night=night)
    escalator(cv, L, 1240, 830, 1560, 440, night)
    directory(cv, L, 220, 900)
    fountain(cv, L, 860, 960, night)
    bench(cv, L, 1700, 980)
    planter(cv, L, 520, 900, 1.0, seed=2)
    planter(cv, L, 1880, 1000, 1.2, seed=7)
    # foreground (depth layer 1): big dark leaves cropped bottom-left
    r = random.Random(11)
    for i in range(9):
        a = math.radians(r.uniform(-120, -40))
        ln = r.uniform(180, 300)
        bx, by = r.uniform(-60, 120), 1100
        tip = (bx + math.cos(a) * ln, by + math.sin(a) * ln)
        cv.paint([("poly", [(bx - 24, by), tip, (bx + 24, by)])], "#1E3A26", None, outline=3, flat=True)
    light = NIGHT_LIGHT if night else DAY_LIGHT
    return _done(cv, light, bloom=(0.9, 24, 0.2))


# ------------------------------------------------------------------ time props (bible §5.3) and props (§7)
def trolley(cv, L, x, y, s=1.0, flip=1, tilt=0):
    """Shopping trolley side view: wire basket grid, red handle (#E5533D, not scarf red), 2 visible wheels."""
    def P(px, py):
        a = math.radians(tilt)
        dx, dy = px * flip, py
        return (x + (dx * math.cos(a) - dy * math.sin(a)) * s, y + (dx * math.sin(a) + dy * math.cos(a)) * s)
    basket = [P(-70, -150), P(80, -150), P(60, -60), P(-60, -60)]
    cv.flat([("poly", basket)], "#8A8E98", alpha=0.45)
    for i in range(8):
        t = i / 7
        a, b = P(-70 + 150 * t, -150), P(-60 + 120 * t, -60)
        cv.flat([("line", [a, b], 2.4 * s)], "#C8CCD4")
    for j in range(5):
        t = j / 4
        a, b = P(-70 + 10 * t, -150 + 90 * t), P(80 - 20 * t, -150 + 90 * t)
        cv.flat([("line", [a, b], 2.4 * s)], "#C8CCD4")
    cv.flat([("line", basket + [basket[0]], 4 * s)], "#5A5E66")
    cv.flat([("line", [P(-60, -60), P(-54, -10), P(60, -10), P(60, -60)], 4 * s)], "#5A5E66")
    cv.paint([("capsule", P(-90, -170), P(-70, -150), 6 * s, 6 * s)], "#E5533D", L, outline=2.5 * s)
    for wx in (-50, 50):
        c = P(wx, -4)
        cv.paint([("ellipse", c[0], c[1], 9 * s, 9 * s)], "#2A2A30", L, outline=2 * s)
        cv.flat([("ellipse", c[0], c[1], 3 * s, 3 * s)], "#9A9AA0")


def mannequin(cv, L, x, y, s=1.0, ang=0):
    """Shop mannequin (used as decoys / barricade): smooth head, no face, stand pole."""
    a = math.radians(ang)
    def P(px, py):
        return (x + (px * math.cos(a) - py * math.sin(a)) * s, y + (px * math.sin(a) + py * math.cos(a)) * s)
    cv.paint([("capsule", P(0, -10), P(0, -80), 4 * s, 4 * s)], "#6A6E76", L, outline=2 * s)
    cv.paint([("poly", [P(-36, -250), P(36, -250), P(26, -110), P(-26, -110)]), ("ellipse", *P(0, -100), 28 * s, 18 * s)],
             "#E8E0D4", L, outline=3 * s)
    cv.paint([("ellipse", *P(0, -290), 26 * s, 32 * s)], "#E8E0D4", L, outline=3 * s)
    cv.paint([("poly", [P(-30, -10), P(30, -10), P(30, 0), P(-30, 0)])], "#4A4E56", L, outline=2 * s)


def tally_board(cv, L, x, y, days, s=1.0):
    """Whiteboard on an easel: tally marks, one per day, crossed every 5."""
    cv.paint([("rrect", x - 130 * s, y - 220 * s, x + 130 * s, y - 60 * s, 6 * s)], "#F4F4F0", L, outline=4 * s)
    for sx in (-1, 1):
        cv.flat([("line", [(x + sx * 100 * s, y - 60 * s), (x + sx * 120 * s, y)], 5 * s)], "#5A5E66")
    r = random.Random(days)
    for d in range(days):
        g, i = d // 5, d % 5
        gx, gy = x - 110 * s + (g % 4) * 60 * s, y - 200 * s + (g // 4) * 60 * s
        if i < 4:
            cv.flat([("line", [(gx + i * 10 * s, gy), (gx + i * 10 * s + r.uniform(-2, 2) * s, gy + 40 * s)], 3 * s)],
                    "#2A3A8A")
        else:
            cv.flat([("line", [(gx - 4 * s, gy + 34 * s), (gx + 38 * s, gy + 6 * s)], 3 * s)], "#C83A3A")


def barricade(cv, L, x0, x1, y, level=1, seed=0):
    """Trolleys roped together + tables + mannequins; level 1..3 grows with days (§5.3)."""
    r = random.Random(seed)
    n = int((x1 - x0) / 120)
    for i in range(n):
        trolley(cv, L, x0 + 60 + i * 120, y, 1.0, flip=r.choice((-1, 1)), tilt=r.uniform(-6, 6))
    for i in range(n - 1):   # rope (yellow) tying the handles
        cv.flat([("line", [(x0 + 70 + i * 120, y - 150), (x0 + 120 + i * 120, y - 130), (x0 + 180 + i * 120, y - 150)],
                  3)], "#E8C440")
    if level >= 2:      # food-court tables turned on their side as shields, legs pointing at the camera
        for i in range(max(1, n // 3)):
            tx = x0 + 180 + i * 360
            cv.paint([("rrect", tx - 110, y - 260, tx + 110, y - 40, 10)], "#E8862F", L, outline=4, tex=0.08)
            cv.flat([("rrect", tx - 96, y - 246, tx + 96, y - 230, 4)], "#FFFFFF", alpha=0.25)
            cv.paint([("ellipse", tx, y - 150, 30, 30)], "#5A5E66", L, outline=3)
    if level >= 3:
        for i in range(3):
            mannequin(cv, L, x0 + 120 + i * (x1 - x0 - 240) / 2, y - 30, 0.9, ang=r.uniform(-8, 8))


def torch_prop(cv, L, x, y, ang, s=1.0, on=True, length=700):
    """Flashlight (§7): 3-tone body, 4 grip rings, lens + highlight, soft beam cone with dust."""
    a = math.radians(ang)
    dx, dy = math.cos(a), math.sin(a)
    tail, head = (x - dx * 34 * s, y - dy * 34 * s), (x + dx * 34 * s, y + dy * 34 * s)
    if on:
        tip = (head[0] + dx * length, head[1] + dy * length)
        nx, ny = -dy, dx
        cone = [("poly", [head, (tip[0] + nx * length * 0.32, tip[1] + ny * length * 0.32),
                          (tip[0] - nx * length * 0.32, tip[1] - ny * length * 0.32)])]
        cv.soft(cone, "#FFE6A8", blur=26, alpha=0.22, add=True)
        core = [("poly", [head, (tip[0] + nx * length * 0.12, tip[1] + ny * length * 0.12),
                          (tip[0] - nx * length * 0.12, tip[1] - ny * length * 0.12)])]
        cv.soft(core, "#FFF4D0", blur=14, alpha=0.3, add=True)
        r = random.Random(3)
        for _ in range(40):
            t = r.uniform(0.1, 0.9)
            w = r.uniform(-0.25, 0.25) * t * length
            px, py = head[0] + dx * length * t + nx * w, head[1] + dy * length * t + ny * w
            cv.flat([("ellipse", px, py, 1.6, 1.6)], "#FFFFFF", alpha=r.uniform(0.3, 0.8))
    cv.paint([("capsule", tail, head, 9 * s, 11 * s)], "#3A3E46", L, outline=2.5 * s)
    for i in range(4):
        t = 0.15 + i * 0.12
        gx, gy = tail[0] + (head[0] - tail[0]) * t, tail[1] + (head[1] - tail[1]) * t
        cv.flat([("line", [(gx - dy * 9 * s, gy + dx * 9 * s), (gx + dy * 9 * s, gy - dx * 9 * s)], 2 * s)], "#1E2026")
    cv.paint([("ellipse", head[0], head[1], 13 * s, 13 * s)], "#5A5E66", L, outline=2.5 * s)
    cv.flat([("ellipse", head[0] + dx * 2, head[1] + dy * 2, 9 * s, 9 * s)], "#FFF8E0" if on else "#8A8E96")


# ------------------------------------------------------------------ more plates
def plate_foodcourt(day=0, night=False):
    """Food court, medium-wide: 4 counters with menus, tables + chairs, drink fridge, kitchen pass with ladles,
    tray stack, napkin dispensers. Foreground: table edge + tray cropped bottom-right."""
    cv = Canvas(seed=502)
    L = L_mall(night)
    cv.vgrad([(0, "#3A3A44" if not night else "#14161E"), (1, "#5A5A66" if not night else "#20222E")], 0, 120)
    for i in range(0, 1920, 160):    # ceiling: tiles + light panels (one dead from day 12)
        cv.flat([("line", [(i, 0), (i, 120)], 2)], "#000000", alpha=0.2)
        on = not night and not (day >= 12 and i == 960)
        cv.paint([("rrect", i + 30, 40, i + 130, 70, 3)], "#FFF8E8" if on else "#4A4E5A", None, outline=2, flat=True)
        if on:
            cv.soft([("rrect", i + 30, 40, i + 130, 70, 3)], "#FFF4DC", blur=20, alpha=0.5, add=True)
    cv.vgrad([(0, "#E8DED0" if not night else "#2A2C3A"), (1, "#D8CCBC" if not night else "#22242E")], 120, 700)
    counters = [("Bun & Bao", "#C8402F"), ("Pizza Piazza", "#2F8F5A"), ("Noodle Bar", "#E8862F"),
                ("Taco Town", "#8A3A9A")]
    r = random.Random(8)
    for i, (nm, col) in enumerate(counters):
        x0 = 40 + i * 470
        x1 = x0 + 420
        # menu board: 4 lines of fake text bars + prices
        cv.paint([("rrect", x0, 150, x1, 330, 6)], "#22222A", L, outline=3)
        cv.paint([("rrect", x0 + 10, 160, x1 - 10, 210, 4)], col, None, outline=0, flat=True)
        if not night:
            cv.soft([("rrect", x0 + 10, 160, x1 - 10, 210, 4)], col, blur=16, alpha=0.4, add=True)
        ctext(cv, nm, (x0 + x1) / 2, 186, 30, "#FFFFFF")
        for j in range(4):
            yy = 228 + j * 24
            cv.flat([("rrect", x0 + 24, yy, x0 + 24 + r.uniform(140, 240), yy + 8, 3)], "#E8E0D0", alpha=0.8)
            ctext(cv, f"{r.choice([3, 4, 5, 6, 7])}.{r.choice(['00', '50', '95'])}", x1 - 50, yy + 4, 18, "#E8C440",
                  kind="bold")
        # counter with kitchen pass + hanging ladles + till
        cv.paint([("rrect", x0, 340, x1, 470, 4)], "#9AA0AA" if not night else "#3A3E4A", L, outline=3, tex=0.04)
        for j in range(4):
            lx = x0 + 60 + j * 90
            cv.flat([("line", [(lx, 350), (lx, 400)], 2.5)], "#C8CCD4")
            cv.paint([("ellipse", lx, 408, 11, 8)], "#C8CCD4", L, outline=2)
        cv.paint([("rrect", x0, 470, x1, 640, 4)], col, L, outline=3.5, tex=0.06)
        cv.flat([("rrect", x0, 470, x1, 490, 0)], "#000000", alpha=0.2)
        cv.paint([("rrect", x1 - 110, 430, x1 - 40, 470, 4)], "#2A2A30", L, outline=2.5)
        cv.paint([("rrect", x0 + 30, 440, x0 + 64, 470, 3)], "#D8D8DC", L, outline=2)     # napkins
    # drink fridge at the far right edge (bottles in rows, cap colours)
    cv.paint([("rrect", 1800, 140, 1940, 660, 6)], "#2A2E36", L, outline=4)
    cv.flat([("rrect", 1812, 152, 1940, 648, 4)], "#BFE0F0" if not night else "#20283A", alpha=0.85)
    for row in range(5):
        for c in range(4):
            bx, by = 1826 + c * 30, 190 + row * 95
            if day >= 15 and (row + c) % 2 == 0:
                continue       # emptied as days pass
            cv.paint([("rrect", bx, by, bx + 18, by + 60, 5)], r.choice(["#E05A3A", "#3A7AE0", "#60C060", "#F0C040"]),
                     None, outline=1.6, flat=True)
            cv.flat([("rrect", bx + 4, by - 8, bx + 14, by, 2)], "#F0F0F0")
    floor_tiles(cv, 640, 1080, vp=(960, 300), night=night, seed=3)
    # tables + chairs (midground), tray stack
    for i, (tx, ty) in enumerate(((330, 830), (960, 880), (1560, 830))):
        for sx in (-1, 1):
            cv.paint([("rrect", tx + sx * 120 - 30, ty - 120, tx + sx * 120 + 30, ty - 30, 6),
                      ("rrect", tx + sx * 120 - 28, ty - 30, tx + sx * 120 - 22, ty + 40, 1),
                      ("rrect", tx + sx * 120 + 22, ty - 30, tx + sx * 120 + 28, ty + 40, 1)], "#E8862F", L, outline=3)
        cv.paint([("ellipse", tx, ty - 40, 110, 22)], "#F0EAE0" if not night else "#3A3C48", L, outline=3.5)
        cv.paint([("rrect", tx - 8, ty - 40, tx + 8, ty + 50, 2)], "#5A5E66", L, outline=2.5)
        cv.paint([("ellipse", tx, ty + 52, 40, 8)], "#5A5E66", L, outline=2)
        if day >= 15:     # empty cans pyramid on the middle table (§5.3)
            if i == 1:
                for row, nn in enumerate((3, 2, 1)):
                    for c in range(nn):
                        cx = tx - (nn - 1) * 16 + c * 32
                        cy = ty - 66 - row * 40
                        cv.paint([("rrect", cx - 14, cy - 18, cx + 14, cy + 18, 3)], "#C8CCD4", L, outline=2)
                        cv.flat([("rrect", cx - 14, cy - 6, cx + 14, cy + 6, 0)], "#C8402F")
    # foreground: tray + table edge cropped bottom-right (depth layer 1)
    cv.paint([("ellipse", 1820, 1120, 420, 90)], "#3A2E2A", None, outline=4, flat=True)
    cv.paint([("rrect", 1580, 1010, 1900, 1090, 8)], "#C8402F", None, outline=3, flat=True)
    cv.paint([("rrect", 1640, 1020, 1700, 1060, 4), ("ellipse", 1790, 1036, 40, 20)], "#F0E8D8", None, outline=2.5,
             flat=True)
    light = ("#3A4060", [(960, 400, 700, "#FFB860", 0.5)]) if night else \
        ("#C8C0B8", [(960, 60, 1100, "#FFF4DC", 0.45), (1870, 400, 400, "#BFE0F0", 0.25)])
    return _done(cv, light, bloom=(0.9, 24, 0.2))


def plate_entrance(day=10, night=True, zombies=0):
    """Main entrance from inside: 3 pairs of glass doors (outside: car park lamps, night sky, rain),
    barricade grows with day, tally board left, sleeping bags right (§5.3)."""
    cv = Canvas(seed=503)
    L = L_mall(night)
    cv.vgrad([(0, "#2A2E40" if night else "#E8E2D8"), (1, "#22263A" if night else "#DCD4C8")], 0, 860)
    for i in range(0, 1920, 200):    # ceiling bulkhead + emergency strip lights
        cv.paint([("rrect", i + 20, 30, i + 180, 46, 3)], "#FFD9A0" if night else "#FFF8E8", None, outline=2, flat=True)
        cv.soft([("rrect", i + 20, 30, i + 180, 46, 3)], "#FFD9A0", blur=18, alpha=0.35, add=True)
    cv.paint([("rrect", 0, 60, 1920, 130, 0)], "#3A3E50" if night else "#C8C0B4", L, outline=3, tex=0.04)
    ctext(cv, "HARBOUR POINT", 960, 96, 44, "#E8C440" if not night else "#8A7A50")
    # doors: outside view through glass
    for d in range(3):
        x0 = 250 + d * 500
        x1 = x0 + 420
        cv.vgrad([(0, "#0A0E22" if night else "#9FC8F0"), (1, "#1E2440" if night else "#D8E8F0")], 160, 840)
        # (vgrad is full width; repaint walls after)
    cv.paint([("rrect", 0, 140, 250, 860, 0), ("rrect", 670, 140, 750, 860, 0), ("rrect", 1170, 140, 1250, 860, 0),
              ("rrect", 1670, 140, 1920, 860, 0)], "#2E3244" if night else "#E0D8CC", L, outline=3, tex=0.04)
    r = random.Random(6)
    for (x0, x1) in ((250, 670), (750, 1170), (1250, 1670)):
        # outside: car park lamp posts + parked car shapes + rain
        for lx in (x0 + 100, x1 - 60):
            cv.flat([("line", [(lx, 300), (lx, 700)], 5)], "#141824")
            cv.soft([("ellipse", lx, 300, 40, 26)], "#FFE0A0", blur=14, alpha=0.6, add=True)
        car = r.choice(["#4A5A8A", "#8A4A4A", "#5A7A5A"])
        cv.paint([("rrect", x0 + 40, 680, x0 + 250, 760, 18), ("rrect", x0 + 85, 636, x0 + 200, 690, 16)], car, None,
                 outline=2.5, flat=True)
        cv.flat([("rrect", x0 + 100, 646, x0 + 186, 676, 8)], "#9FB4FF", alpha=0.35)
        cv.flat([("line", [(x0 + 60, 700), (x0 + 230, 700)], 3)], "#FFFFFF", alpha=0.35)
        for wx in (x0 + 85, x0 + 205):
            cv.flat([("ellipse", wx, 764, 20, 20)], "#0A0A10")
        for _ in range(60):
            rx, ry = r.uniform(x0, x1), r.uniform(160, 820)
            cv.flat([("line", [(rx, ry), (rx - 4, ry + 18)], 1.2)], "#9FB4FF", alpha=0.35)
        # skyline (town beyond the car park): blocks with lit windows, moon
        for bi in range(5):
            bx0 = x0 + bi * (x1 - x0) / 5 + r.uniform(-10, 10)
            bh = r.uniform(120, 260)
            cv.flat([("rrect", bx0, 560 - bh, bx0 + (x1 - x0) / 5 - 6, 600, 0)], "#141A30")
            for wy in range(int(580 - bh), 590, 22):
                for wx in range(int(bx0 + 8), int(bx0 + (x1 - x0) / 5 - 14), 18):
                    if r.random() < 0.25:
                        cv.flat([("rrect", wx, wy, wx + 8, wy + 10, 0)], "#FFD88A", alpha=0.8)
        cv.flat([("rrect", x0, 600, x1, 840, 0)], "#1A1E2E")      # car park tarmac
        for px in range(int(x0) + 30, int(x1), 120):              # bay lines + puddles
            cv.flat([("line", [(px, 760), (px - 30, 840)], 3)], "#C8C8A0", alpha=0.5)
        cv.soft([("ellipse", (x0 + x1) / 2 + 60, 800, 90, 10)], "#FFE0A0", blur=6, alpha=0.3, add=True)
        if zombies:      # the dead outside, pressed to the glass (drawn behind the glass and the planks)
            import rig_mall
            Lz = L_mall(True)
            heads = []
            for zi in range(zombies):
                zx = x0 + 40 + (zi + 0.5) * (x1 - x0 - 80) / zombies + r.uniform(-20, 20)
                Jz = rig_mall.person(cv, Lz, zx, 980 + r.uniform(-10, 10), r.uniform(1.45, 1.6), "zombie", facing=0,
                                     seed=int(x0) + zi, shadow=False,
                                     pose=dict(lean=r.uniform(-4, 4), head=r.uniform(-8, 8), armL=(-160, -15),
                                               armR=(160, 15)))
                heads.append((Jz["head"], Jz["haL"], Jz["haR"]))
            cv.flat([("rrect", x0, 160, x1, 840, 0)], "#0A0E1E", alpha=0.5)      # outside darkness over them
            for (hx_, hy_), pl, pr in heads:    # eyes still glow through the dark; palms flat on the glass
                for ex_ in (-28, 28):
                    cv.soft([("ellipse", hx_ + ex_, hy_ - 6, 13, 11)], "#C8FFE0", blur=5, alpha=0.75, add=True)
                for (px_, py_) in (pl, pr):
                    cv.soft([("ellipse", px_, py_, 22, 24)], "#B8D8B8", blur=3, alpha=0.35)
        # glass panes, frames, push bars, door gap
        cv.flat([("rrect", x0, 160, x1, 840, 0)], "#BFD8E0", alpha=0.1)
        for (o, wd) in ((0.2, 20), (0.6, 8)):
            gx = x0 + (x1 - x0) * o
            cv.flat([("poly", [(gx, 840), (gx + wd, 840), (gx + wd + 160, 160), (gx + 160, 160)])], "#FFFFFF",
                    alpha=0.07)
        mid = (x0 + x1) / 2
        cv.paint([("rrect", x0, 150, x1, 164, 0), ("rrect", x0, 150, x0 + 12, 850, 0), ("rrect", x1 - 12, 150, x1, 850, 0),
                  ("rrect", mid - 5, 150, mid + 5, 850, 0)], "#5A5E6A", L, outline=2.5)
        for sx in (-1, 1):
            cv.paint([("rrect", mid + sx * 30 - 60, 470, mid + sx * 30 + 60, 484, 6)], "#A8ACB4", L, outline=2)
        if day >= 4:     # tape X on each pane + a handwritten note
            for cx_ in (x0 + (x1 - x0) * 0.25, x0 + (x1 - x0) * 0.75):
                for sgn in (-1, 1):
                    cv.paint([("line", [(cx_ - 70, 300 + sgn * 0), (cx_ + 70, 300 + sgn * 0)], 1)], "#E8C440", None,
                             outline=0, flat=True)
                cv.flat([("line", [(cx_ - 80, 220), (cx_ + 80, 380)], 12), ("line", [(cx_ + 80, 220), (cx_ - 80, 380)],
                                                                           12)], "#E8D890", alpha=0.85)
        if day >= 8:     # planks across the door pair
            for (ya, yb) in ((640, 720), (720, 640)):
                cv.paint([("poly", [(x0 + 10, ya), (x1 - 10, yb), (x1 - 10, yb + 26), (x0 + 10, ya + 26)])], "#9A6A3A",
                         L, outline=3, tex=0.15)
                for nx in (x0 + 30, x1 - 30):
                    cv.flat([("ellipse", nx, ya + 13 if nx < mid else yb + 13, 4, 4)], "#3A3A3A")
        cv.flat([("ellipse", mid, 700, 120, 10)], "#9FB4FF", alpha=0.08)    # outside light spill on glass
    # wall props: fire extinguisher, exit sign
    cv.paint([("rrect", 120, 600, 150, 690, 10)], "#C8402F", L, outline=3)
    cv.paint([("rrect", 1780, 220, 1880, 270, 4)], "#2FA860", None, outline=2.5, flat=True)
    cv.soft([("rrect", 1780, 220, 1880, 270, 4)], "#2FA860", blur=12, alpha=0.5, add=True)
    ctext(cv, "EXIT", 1830, 245, 26, "#FFFFFF")
    floor_tiles(cv, 860, 1080, vp=(960, 500), night=night, seed=5)
    if day >= 8:
        barricade(cv, L, 260, 1660, 960, level=1 if day < 15 else 2 if day < 20 else 3, seed=day)
    if day >= 5:
        tally_board(cv, L, 160, 1070, min(day, 30), 1.15)
    if day >= 3:     # sleeping bags right (depth layer 1, cropped)
        cv.paint([("rrect", 1680, 980, 2000, 1060, 30)], "#3E6A9A", L, outline=4, tex=0.08)
        cv.paint([("rrect", 1700, 990, 1780, 1040, 20)], "#E8E0D0", L, outline=3)
        cv.flat([("line", [(1790, 1000), (1990, 1000)], 3)], "#2A4A6A")
    light = ("#5A6084", [(960, 40, 1000, "#FFD9A0", 0.45), (960, 500, 900, "#9FB4FF", 0.22),
                         (200, 900, 500, "#FFC070", 0.3)]) if night else DAY_LIGHT
    return _done(cv, light, bloom=(0.85, 24, 0.3))


# ================================================================== remaining locations (bible §5.2)
def _wall(cv, y0, y1, night, col_day="#E0D8CC", col_night="#2A2E40"):
    cv.vgrad([(0, col_night if night else col_day), (1, "#1E2232" if night else "#D0C6B8")], y0, y1)


def _ceiling_lights(cv, y, night, dead=(), step=240, w=150):
    for i, x in enumerate(range(40, 1920, step)):
        on = not night and i not in dead
        cv.paint([("rrect", x, y, x + w, y + 16, 3)], "#FFF8E8" if on else "#4A4E5A", None, outline=2, flat=True)
        if on:
            cv.soft([("rrect", x, y, x + w, y + 16, 3)], "#FFF4DC", blur=18, alpha=0.45, add=True)


def monitor(cv, L, x, y, w, h, scene="crowd", seed=0, night=False):
    """CCTV screen: bezel, scanlines, a tiny live image (crowd / empty corridor / cinema), timestamp bar."""
    r = random.Random(seed)
    cv.paint([("rrect", x - 6, y - 6, x + w + 6, y + h + 6, 4)], "#1E1E24", L, outline=2.5)
    bg = {"crowd": "#3A4A44", "empty": "#4A4E5A", "cinema": "#2A2230", "black": "#0A0A0E"}[scene]
    cv.flat([("rrect", x, y, x + w, y + h, 0)], bg)
    if scene == "crowd":
        for _ in range(16):
            px, py = r.uniform(x + 6, x + w - 6), r.uniform(y + h * 0.35, y + h - 6)
            cv.flat([("ellipse", px, py - 8, 4, 4), ("rrect", px - 4, py - 4, px + 4, py + 8, 2)], "#9DB59A", alpha=0.8)
    elif scene == "empty":
        cv.flat([("poly", [(x, y + h), (x + w * 0.4, y + h * 0.4), (x + w * 0.6, y + h * 0.4), (x + w, y + h)])],
                "#6A6E7A")
    elif scene == "cinema":
        cv.flat([("rrect", x + w * 0.2, y + 6, x + w * 0.8, y + h * 0.45, 0)], "#D8D0F0", alpha=0.7)
        for row in range(3):
            cv.flat([("rrect", x + 6, y + h * 0.6 + row * 10, x + w - 6, y + h * 0.6 + row * 10 + 5, 1)], "#8A2A3A")
    for yy in range(int(y), int(y + h), 4):
        cv.flat([("line", [(x, yy), (x + w, yy)], 1)], "#000000", alpha=0.18)
    cv.flat([("rrect", x + 4, y + h - 12, x + 50, y + h - 4, 1)], "#FFFFFF", alpha=0.6)
    cv.soft([("rrect", x, y, x + w, y + h, 2)], bg, blur=14, alpha=0.4, add=True)


def plate_security(day=4, night=False):
    """Security office: wall of 12 CCTV monitors, desk with logbook + radio charger, key cabinet, map pinned,
    whiteboard tally (day>=4), sleeping bags (day>=4), steel door with push bar. Foreground: desk chair back."""
    cv = Canvas(seed=504)
    L = L_mall(night)
    _wall(cv, 0, 760, night, "#C8CCD0", "#262A38")
    _ceiling_lights(cv, 20, night or day >= 12, step=320)
    scenes = ["crowd"] * 9 + ["empty", "empty", "cinema"]
    if day >= 12:
        scenes = ["crowd"] * 6 + ["black"] * 3 + ["empty", "cinema", "crowd"]
    for i, sc in enumerate(scenes):
        mx, my = 560 + (i % 4) * 210, 110 + (i // 4) * 140
        monitor(cv, L, mx, my, 190, 120, sc, seed=i, night=night)
    cv.paint([("rrect", 540, 520, 1400, 560, 4)], "#3A3E48", L, outline=3)       # monitor shelf
    # map pinned left, with the roof circled (from day 1)
    cv.paint([("rrect", 90, 120, 470, 420, 4)], "#F0ECE0", L, outline=3)
    rr = random.Random(2)
    for i in range(24):
        bx, by = 110 + (i % 6) * 58, 140 + (i // 6) * 66
        cv.flat([("rrect", bx, by, bx + 50, by + 56, 2)], rr.choice(["#E8A0A0", "#A0C8E8", "#E8D8A0", "#A8E0B8",
                                                                   "#D0B8E8"]))
    if day >= 1:
        cv.flat([("ellipse", 280, 270, 120, 70)], "#D7263D", alpha=0.0)
        cv.flat([("line", [(170, 250), (200, 210), (280, 196), (370, 214), (396, 260), (370, 310), (280, 330),
                            (190, 312), (166, 262)], 5)], "#D7263D")
        ctext(cv, "ROOF", 280, 268, 30, "#D7263D")
    if day >= 25:       # escape route in red marker
        cv.flat([("line", [(120, 400), (200, 360), (260, 300), (330, 240)], 6)], "#D7263D")
    for px, py in ((96, 126), (464, 126), (96, 414), (464, 414)):
        cv.flat([("ellipse", px, py, 6, 6)], "#C8402F")
    # whiteboard tally right
    if day >= 4:
        tally_board(cv, L, 1640, 520, min(day, 30), 1.1)
    # key cabinet + steel door far right
    cv.paint([("rrect", 1480, 140, 1560, 300, 4)], "#5A5E66", L, outline=3)
    for i in range(6):
        cv.flat([("line", [(1494 + i * 11, 170), (1494 + i * 11, 200)], 2)], "#E8C440")
    cv.paint([("rrect", 1760, 100, 1920, 760, 0)], "#6A707C", L, outline=4, tex=0.05)
    cv.paint([("rrect", 1770, 400, 1910, 420, 6)], "#A8ACB4", L, outline=2)
    floor_tiles(cv, 760, 1080, vp=(960, 400), night=night, seed=9)
    # desk + logbook + radio charger + mug
    cv.paint([("rrect", 420, 640, 1500, 700, 6)], "#8A6A4A", L, outline=4, tex=0.1)
    cv.paint([("rrect", 470, 700, 500, 860, 2), ("rrect", 1420, 700, 1450, 860, 2)], "#4A4E56", L, outline=3)
    cv.paint([("rrect", 700, 610, 860, 640, 3)], "#2A4A8A", L, outline=2.5)
    cv.flat([("line", [(780, 612), (780, 638)], 2)], "#E8E0D0")
    cv.paint([("rrect", 1100, 590, 1160, 640, 4)], "#2A2A30", L, outline=2.5)
    cv.flat([("ellipse", 1116, 600, 3, 3)], "#3AE060")
    cv.paint([("rrect", 1240, 596, 1280, 640, 6)], "#E8E0D0", L, outline=2.5)
    if day >= 4:        # sleeping bags on the floor
        for i, (bx, col) in enumerate(((120, "#3E6A9A"), (430, "#9A4A3E"), (1500, "#4A7A4A"))):
            cv.paint([("rrect", bx, 930, bx + 320, 1010, 34)], col, L, outline=4, tex=0.08)
            cv.paint([("rrect", bx + 16, 940, bx + 96, 996, 22)], "#E8E0D0", L, outline=3)
    # foreground: office chair back cropped bottom-left
    cv.paint([("rrect", -40, 860, 260, 1120, 40)], "#1E2026", None, outline=4, flat=True)
    light = ("#4A5070", [(960, 300, 700, "#9FC8FF", 0.45), (960, 640, 600, "#FFD9A0", 0.3)]) if (night or day >= 12) \
        else ("#C0C4CC", [(960, 40, 900, "#FFF4DC", 0.4), (960, 300, 700, "#9FC8FF", 0.25)])
    return _done(cv, light, bloom=(0.85, 22, 0.3))


def plate_corridor(night=False, day=0, arrows=False, glow=False, upper=True):
    """Upper-floor corridor, one-point perspective: shopfronts both sides, ceiling lights, benches, bins;
    red floor arrows (day>=10), glow sticks (day>=12)."""
    cv = Canvas(seed=505)
    L = L_mall(night)
    vp = (960, 470)
    cv.vgrad([(0, "#1E2232" if night else "#E8E2D8"), (1, "#2A2E40" if night else "#D8D0C4")], 0, 1080)
    # ceiling converging
    cv.flat([("poly", [(0, 0), (1920, 0), (1220, 360), (700, 360)])], "#2A2E3A" if night else "#F0ECE4")
    for i in range(6):
        t = i / 6
        y = 360 * (1 - (1 - t) ** 2)
        xl, xr = 0 + 700 * y / 360, 1920 - 700 * y / 360
        if not night:
            cv.soft([("rrect", xl + (xr - xl) * 0.35, y, xl + (xr - xl) * 0.65, y + 10 * (1 - t) + 4, 3)], "#FFF4DC",
                    blur=6, alpha=0.35, add=True)
        cv.flat([("line", [(xl, y), (xr, y)], 2)], "#000000", alpha=0.15)
    # side shopfronts: trapezoids with signs
    names = [("Shoe Hub", "#3A6AD0"), ("Kitchen Co", "#C8402F"), ("Gift Box", "#E84A8A"), ("Outdoor Gear", "#2F8F5A"),
             ("Phone Cases", "#E8862F"), ("Hats & Co", "#8A3A9A")]
    for side in (-1, 1):
        for j in range(3):
            t0, t1 = j / 3, (j + 0.85) / 3
            def X(t):
                return 960 + side * (960 - 260 * t * 1.0) * (1 - t * 0.0) if False else (side * (960 - 700 * t) + 960)
            xa, xb = X(t0 * 0.9), X(t1 * 0.9)
            top_a, top_b = 360 * t0 * 0.9 + 40, 360 * t1 * 0.9 + 40
            bot_a, bot_b = 1080 - 560 * t0 * 0.9, 1080 - 560 * t1 * 0.9
            nm, col = names[(j * 2 + (side > 0)) % len(names)]
            glass = [("poly", [(xa, top_a + 50), (xb, top_b + 46), (xb, bot_b - 140), (xa, bot_a - 160)])]
            cv.paint(glass, "#3A3440" if night else "#E8DED0", None, outline=3, flat=True)
            cv.flat(glass, col, alpha=0.1)
            cv.paint([("poly", [(xa, top_a), (xb, top_b), (xb, top_b + 46), (xa, top_a + 50)])], col, L, outline=3)
            if not night:
                cv.soft([("poly", [(xa, top_a), (xb, top_b), (xb, top_b + 46), (xa, top_a + 50)])], col, blur=12,
                        alpha=0.35, add=True)
            rr = random.Random(j * 7 + side)
            for g in range(10):    # goods inside, in perspective
                tt = rr.random()
                gx = xa + (xb - xa) * tt
                gy = (bot_a - 160) + ((bot_b - 140) - (bot_a - 160)) * tt - 30
                hh = 30 * (1 - j * 0.25)
                cv.flat([("rrect", gx - 6, gy - hh, gx + 6, gy, 2)], rr.choice(["#E05A3A", "#3A7AE0", "#F0C040",
                                                                                   "#60C060", "#F0F0F0"]),
                        alpha=0.4 if night else 0.9)
            if day >= 12 or night:      # shutters half down
                cv.flat([("poly", [(xa, top_a + 50), (xb, top_b + 46), (xb, top_b + 46 + (bot_b - top_b) * 0.4),
                                   (xa, top_a + 50 + (bot_a - top_a) * 0.4)])], "#6A6E78", alpha=0.85)
    # floor in perspective
    cv.flat([("poly", [(0, 1080), (1920, 1080), (1220, 520), (700, 520)])], "#2A2E40" if night else "#E4DCD0")
    for i in range(-8, 9):
        cv.flat([("line", [(960 + i * 40, 520), (960 + i * 300, 1080)], 2)], "#000000", alpha=0.1)
    for i in range(1, 8):
        y = 520 + 560 * (i / 8) ** 1.7
        xl, xr = 700 - 700 * (y - 520) / 560, 1220 + 700 * (y - 520) / 560
        cv.flat([("line", [(xl, y), (xr, y)], 2)], "#000000", alpha=0.1)
    if not night:
        cv.soft([("poly", [(900, 1080), (1020, 1080), (980, 520), (940, 520)])], "#FFFFFF", blur=20, alpha=0.2,
                add=True)
    # bench + bin midground
    bench(cv, L, 520, 900, 0.9)
    cv.paint([("rrect", 1440, 800, 1500, 900, 10)], "#4A4E56", L, outline=3)
    if arrows or day >= 10:     # hand-drawn red arrows pointing home (down the corridor)
        for i, (ax, ay, s) in enumerate(((960, 1000, 1.0), (960, 820, 0.7), (960, 700, 0.5), (960, 620, 0.35))):
            cv.flat([("poly", [(ax - 40 * s, ay), (ax + 40 * s, ay), (ax + 40 * s, ay - 40 * s), (ax + 80 * s, ay - 40 * s),
                               (ax, ay - 100 * s), (ax - 80 * s, ay - 40 * s), (ax - 40 * s, ay - 40 * s)])], "#D7263D",
                    alpha=0.85)
            if glow or day >= 12:
                cv.soft([("ellipse", ax + 90 * s, ay - 40 * s, 30 * s, 30 * s)], "#7CFF9A", blur=10 * s, alpha=0.8,
                        add=True)
                cv.flat([("capsule", (ax + 80 * s, ay - 52 * s), (ax + 100 * s, ay - 28 * s), 4 * s, 4 * s)], "#C8FFD0")
    light = ("#5A6084", [(960, 600, 700, "#9FB4FF", 0.35), (960, 900, 300, "#7CFF9A", 0.2 if (glow or day >= 12) else 0)]) \
        if night else ("#C0BCB8", [(960, 300, 900, "#FFF4DC", 0.25)])
    return _done(cv, light, bloom=(0.92, 18, 0.15))


def plate_market(day=5, night=False):
    """Fresh Market aisle, one-point: 5-level shelves both sides with tins, price tags, freezer at the end,
    trolley mid-aisle; shelves empty out with days."""
    cv = Canvas(seed=506)
    L = L_mall(night)
    cv.vgrad([(0, "#2A2E3A" if night else "#F4F0E8"), (1, "#22263A" if night else "#E0D8CC")], 0, 1080)
    for i, x in enumerate(range(200, 1800, 220)):     # fluorescent tubes
        on = not night and not (day >= 12)
        cv.paint([("rrect", x, 30, x + 160, 44, 4)], "#FFFFFF" if on else "#4A4E5A", None, outline=2, flat=True)
        if on:
            cv.soft([("rrect", x, 30, x + 160, 44, 4)], "#F0FFF8", blur=16, alpha=0.5, add=True)
    cv.paint([("rrect", 720, 300, 1200, 640, 6)], "#C8E0F0" if not night else "#28303E", L, outline=4)   # freezer end
    for i in range(4):
        cv.flat([("rrect", 740 + i * 115, 320, 840 + i * 115, 620, 4)], "#E8F4FF", alpha=0.35 if not night else 0.1)
    ctext(cv, "FROZEN", 960, 280, 34, "#2F6FD0")
    r = random.Random(day)
    for side in (-1, 1):
        x_out, x_in = (0, 700) if side < 0 else (1920, 1220)
        for lvl in range(5):
            y_out, y_in = 160 + lvl * 170, 300 + lvl * 72
            cv.paint([("poly", [(x_out, y_out + 150), (x_in, y_in + 64), (x_in, y_in + 70), (x_out, y_out + 162)])],
                     "#B8BCC4", L, outline=2.5)
            n = 14
            for j in range(n):
                t = (j + 0.5) / n
                gx = x_out + (x_in - x_out) * t
                gy = (y_out + 150) + ((y_in + 64) - (y_out + 150)) * t
                hh = 110 * (1 - t * 0.6)
                ww = 26 * (1 - t * 0.6)
                empty_p = 0.1 if day < 10 else 0.45 if day < 16 else 0.8
                if r.random() < empty_p:
                    continue
                col = r.choice(["#C8402F", "#E8A040", "#3A7AE0", "#60B050", "#E8D040", "#F0F0F0"])
                cv.paint([("rrect", gx - ww / 2, gy - hh, gx + ww / 2, gy, 3)], col, None, outline=1.6, flat=True)
                cv.flat([("rrect", gx - ww / 2, gy - hh * 0.65, gx + ww / 2, gy - hh * 0.4, 0)], "#FFFFFF", alpha=0.45)
                cv.flat([("ellipse", gx, gy - hh, ww / 2, ww / 6)], "#D0D4DC")
            for j in range(4):     # price tags
                t = (j + 0.5) / 4
                gx = x_out + (x_in - x_out) * t
                gy = (y_out + 156) + ((y_in + 67) - (y_out + 156)) * t
                cv.flat([("rrect", gx - 14 * (1 - t * .6), gy, gx + 14 * (1 - t * .6), gy + 12 * (1 - t * .6), 1)],
                        "#F8E848")
    cv.flat([("poly", [(700, 640), (1220, 640), (1920, 1080), (0, 1080)])], "#D8D2C6" if not night else "#20242E")
    for i in range(-6, 7):
        cv.flat([("line", [(960 + i * 43, 640), (960 + i * 320, 1080)], 2)], "#000000", alpha=0.08)
    trolley(cv, L, 1320, 960, 1.1, flip=-1)
    if day >= 16:          # torn boxes on the floor
        for (bx, by) in ((560, 1000), (1500, 1040)):
            cv.paint([("poly", [(bx - 60, by), (bx + 50, by - 10), (bx + 60, by - 60), (bx - 40, by - 70)])], "#C8A070",
                     L, outline=3)
    light = ("#4A5070", [(960, 500, 600, "#FFE6A8", 0.35)]) if night or day >= 12 else \
        ("#D0D4D0", [(960, 40, 1000, "#F0FFF8", 0.45)])
    return _done(cv, light, bloom=(0.88, 22, 0.25))


def plate_service(night=True, cars=False):
    """Back-of-house: service corridor with pipes, cable trays, fire door with push bar, one flickering tube,
    pallets, roll-up shutter at the end to the loading dock."""
    cv = Canvas(seed=507)
    L = L_mall(night)
    cv.vgrad([(0, "#2A2E36" if night else "#9AA0A8"), (1, "#1E2228" if night else "#7A8088")], 0, 1080)
    cv.flat([("poly", [(0, 0), (1920, 0), (1160, 380), (760, 380)])], "#202428" if night else "#8A9098")
    for i, (y, col, w) in enumerate(((60, "#8A6A4A", 22), (110, "#4A6A8A", 14), (150, "#C8C8C8", 10))):   # pipes
        cv.paint([("capsule", (0, y + 60), (760, 380 - 90 + i * 20), w, w * 0.4)], col, L, outline=3)
        cv.paint([("capsule", (1920, y + 60), (1160, 380 - 90 + i * 20), w, w * 0.4)], col, L, outline=3)
    cv.paint([("rrect", 760, 380, 1160, 700, 0)], "#6A707C" if not night else "#3A3E48", L, outline=4)   # shutter
    for yy in range(392, 700, 16):
        cv.flat([("line", [(764, yy), (1156, yy)], 2)], "#2A2E36", alpha=0.7)
    ctext(cv, "LOADING DOCK", 960, 360, 26, "#E8C440")
    cv.flat([("poly", [(0, 1080), (1920, 1080), (1160, 700), (760, 700)])], "#3A3E46" if night else "#8A8E96")
    cv.flat([("line", [(960, 700), (960, 1080)], 6)], "#E8C440", alpha=0.6)
    for (x0, y0, x1, y1) in ((80, 300, 360, 900), (1560, 300, 1840, 900)):        # fire doors
        cv.paint([("rrect", x0, y0, x1, y1, 0)], "#8A3A3A" if not night else "#4A2A2E", L, outline=4, tex=0.05)
        cv.paint([("rrect", x0 + 20, (y0 + y1) / 2, x1 - 20, (y0 + y1) / 2 + 20, 6)], "#C8CCD4", L, outline=2.5)
        cv.paint([("rrect", (x0 + x1) / 2 - 70, y0 + 40, (x0 + x1) / 2 + 70, y0 + 80, 3)], "#2FA860", None,
                 outline=2, flat=True)
        ctext(cv, "FIRE EXIT", (x0 + x1) / 2, y0 + 60, 20, "#FFFFFF")
    for (px, py) in ((480, 900), (1380, 920)):    # pallets
        for k_ in range(3):
            cv.paint([("rrect", px - 110, py - 18 - k_ * 22, px + 110, py - k_ * 22, 2)], "#B08A5A", L, outline=2.5,
                     tex=0.12)
    tube_on = not night
    cv.paint([("rrect", 860, 200, 1060, 214, 4)], "#F0FFF8" if True else "#4A4E5A", None, outline=2, flat=True)
    cv.soft([("rrect", 860, 200, 1060, 214, 4)], "#F0FFF8", blur=20, alpha=0.5 if tube_on else 0.25, add=True)
    light = ("#4A5060", [(960, 260, 600, "#E8F8FF", 0.4)]) if night else ("#A8ACB4", [(960, 260, 800, "#F0FFF8", 0.4)])
    return _done(cv, light, bloom=(0.85, 22, 0.3))


def plate_ramp(dawn=False, cars=True):
    """Car-park ramp up to the roof: concrete, railings, painted arrows, abandoned cars, sky at the top."""
    cv = Canvas(seed=508)
    L = L_mall(not dawn)
    sky = [(0, "#FFB070"), (0.6, "#E8A0A8"), (1, "#7A6A9A")] if dawn else [(0, "#0E1430"), (1, "#2A3460")]
    cv.vgrad(sky, 0, 420)
    if dawn:
        cv.soft([("ellipse", 1500, 360, 90, 90)], "#FFE0A0", blur=30, alpha=0.6, add=True)
    cv.flat([("rrect", 0, 380, 1920, 1080, 0)], "#6A6470" if dawn else "#22242E")
    rr = random.Random(8)
    for i in range(30):
        x0 = i * 66
        h = rr.uniform(30, 120)
        cv.flat([("rrect", x0, 420 - h, x0 + 60, 430, 0)], "#7A6A88" if dawn else "#1A1E34")
    cv.flat([("poly", [(0, 1080), (1920, 1080), (1300, 420), (620, 420)])], "#8A8A88" if dawn else "#3A3C44")
    for i in range(1, 9):
        y = 420 + 660 * (i / 9) ** 1.5
        xl, xr = 620 - 620 * (y - 420) / 660, 1300 + 620 * (y - 420) / 660
        cv.flat([("line", [(xl, y), (xr, y)], 2)], "#000000", alpha=0.1)
    for side in (-1, 1):
        x_top, x_bot = (620, 0) if side < 0 else (1300, 1920)
        cv.paint([("poly", [(x_top, 420), (x_top + side * 4, 380), (x_bot + side * 20, 780), (x_bot, 1080)])],
                 "#A8A8A4" if dawn else "#4A4C54", L, outline=3)
        for i in range(10):
            t = i / 9
            px, py = x_top + (x_bot - x_top) * t, 400 + 500 * t
            cv.flat([("line", [(px, py), (px, py - 60 - 80 * t)], 3)], "#5A5E66")
    for (ax, ay, s) in ((960, 980, 1.0), (960, 700, 0.55)):
        cv.flat([("poly", [(ax - 30 * s, ay), (ax + 30 * s, ay), (ax + 30 * s, ay - 60 * s), (ax + 60 * s, ay - 60 * s),
                           (ax, ay - 120 * s), (ax - 60 * s, ay - 60 * s), (ax - 30 * s, ay - 60 * s)])], "#F0F0E0",
                alpha=0.7)
    if cars:
        for (cx, cy, s, col) in ((430, 760, 1.2, "#4A5A8A"), (1440, 640, 0.8, "#8A4A4A"), (720, 540, 0.55, "#C8C8C0")):
            cv.paint([("rrect", cx - 150 * s, cy - 70 * s, cx + 150 * s, cy, 20 * s),
                      ("rrect", cx - 90 * s, cy - 120 * s, cx + 80 * s, cy - 60 * s, 18 * s)], col, L, outline=3.5 * s)
            cv.flat([("rrect", cx - 80 * s, cy - 112 * s, cx + 70 * s, cy - 70 * s, 10 * s)], "#9FC8F0", alpha=0.55)
            for wx in (-95, 95):
                cv.paint([("ellipse", cx + wx * s, cy, 30 * s, 30 * s)], "#141418", L, outline=3 * s)
                cv.flat([("ellipse", cx + wx * s, cy, 12 * s, 12 * s)], "#8A8E96")
            cv.flat([("rrect", cx + 120 * s, cy - 50 * s, cx + 150 * s, cy - 36 * s, 4 * s)], "#FFE0A0", alpha=0.6)
    light = ("#C8B8B0", [(1500, 380, 1100, "#FFC890", 0.35)]) if dawn else ("#3A4060", [(960, 300, 900, "#9FB4FF", 0.25)])
    return _done(cv, light, bloom=(0.85, 24, 0.3))


def plate_roof(kind="day", buckets=False, h_mark=False, heli=False):
    """Roof car park: bay lines, parked cars, gutters + outlets, maintenance hatch, AC units, town skyline,
    sky (day / rain / night / dawn); buckets under gutters; painted yellow H; helicopter on the H."""
    cv = Canvas(seed=509)
    night = kind == "night"
    L = L_mall(night)
    sky = {"day": [(0, "#7FB4E8"), (1, "#D8E8F4")], "rain": [(0, "#5A6070"), (1, "#9AA0AC")],
           "night": [(0, "#0A0E24"), (1, "#22284A")], "dawn": [(0, "#5A5A9A"), (0.5, "#E8A0A8"), (1, "#FFC890")]}[kind]
    cv.vgrad(sky, 0, 520)
    if kind == "dawn":
        cv.soft([("ellipse", 1450, 500, 200, 120)], "#FFE8B0", blur=40, alpha=0.9, add=True)
    if kind in ("day", "dawn"):
        r0 = random.Random(1)
        for i in range(6):
            x, y, w = r0.uniform(0, 1920), r0.uniform(60, 300), r0.uniform(140, 300)
            cv.soft([("ellipse", x, y, w, w * 0.22)], "#FFFFFF" if kind == "day" else "#FFD8C8", blur=16, alpha=0.6)
    r = random.Random(3)
    for i in range(26):      # town skyline
        x0 = i * 76 + r.uniform(-10, 10)
        h = r.uniform(60, 200)
        col = "#5A6478" if kind == "day" else "#2A2E48" if night else "#6A5A78" if kind == "dawn" else "#6A707C"
        cv.flat([("rrect", x0, 520 - h, x0 + 70, 520, 0)], col)
        for wy in range(int(530 - h), 510, 18):
            for wx in range(int(x0 + 6), int(x0 + 64), 14):
                if r.random() < (0.3 if night else 0.08):
                    cv.flat([("rrect", wx, wy, wx + 6, wy + 8, 0)], "#FFD88A" if night else "#C8D8E8", alpha=0.8)
    cv.paint([("rrect", 0, 520, 1920, 560, 0)], "#8A8C90" if not night else "#3A3C48", L, outline=3)     # parapet
    cv.vgrad([(0, "#9A9C9E" if not night else "#34363E"), (1, "#7A7C80" if not night else "#24262E")], 560, 1080)
    for i in range(-6, 7):     # bay lines in perspective
        cv.flat([("line", [(960 + i * 150, 580), (960 + i * 420, 1080)], 4)], "#F0F0E0", alpha=0.5)
    for (gx, gy) in ((240, 600), (1680, 600)):      # gutter outlets + AC units
        cv.paint([("rrect", gx - 70, gy - 40, gx + 70, gy + 30, 6)], "#A8ACB4", L, outline=3)
        for j in range(5):
            cv.flat([("line", [(gx - 56 + j * 28, gy - 34), (gx - 56 + j * 28, gy + 24)], 2)], "#5A5E66")
    cv.paint([("rrect", 300, 640, 420, 700, 4)], "#6A6E76", L, outline=3)      # maintenance hatch
    cv.paint([("rrect", 310, 610, 410, 640, 4)], "#8A8E96", L, outline=2.5)
    for (cx, cy, s, col) in ((1560, 700, 0.7, "#4A5A8A"), (1780, 760, 0.9, "#C8C8C0")):
        cv.paint([("rrect", cx - 150 * s, cy - 70 * s, cx + 150 * s, cy, 20 * s),
                  ("rrect", cx - 90 * s, cy - 120 * s, cx + 80 * s, cy - 60 * s, 18 * s)], col, L, outline=3.5 * s)
        cv.flat([("rrect", cx - 80 * s, cy - 112 * s, cx + 70 * s, cy - 70 * s, 10 * s)], "#9FC8F0", alpha=0.55)
    if buckets:
        for i in range(9):
            bx, by = 160 + i * 70 + (i // 3) * 30, 760 + (i % 3) * 40
            col = r.choice(["#3A7AE0", "#E05A3A", "#F0C040", "#60C060"])
            cv.paint([("poly", [(bx - 26, by - 50), (bx + 26, by - 50), (bx + 20, by), (bx - 20, by)])], col, L,
                     outline=3)
            cv.flat([("ellipse", bx, by - 50, 26, 7)], "#9FD0F0" if kind != "night" else "#3A5070")
        cv.paint([("ellipse", 560, 940, 130, 34)], "#5AB0E0", L, outline=3.5)     # paddling pool
        cv.flat([("ellipse", 560, 934, 112, 24)], "#A8E0F8")
    if h_mark:
        cv.flat([("poly", [(760, 760), (1160, 760), (1260, 1000), (660, 1000)])], "#E8C440", alpha=0.0)
        for (x0, x1) in ((740, 820), (1100, 1180)):
            cv.flat([("poly", [(x0, 760), (x1, 760), (x1 + 40, 1020), (x0 - 40, 1020)])], "#E8C440", alpha=0.9)
        cv.flat([("poly", [(800, 860), (1120, 860), (1130, 900), (790, 900)])], "#E8C440", alpha=0.9)
        cv.flat([("ellipse", 960, 890, 330, 150)], "#FFFFFF", alpha=0.0)
    if heli:
        hx, hy = 960, 860
        cv.soft([("ellipse", hx, hy + 60, 300, 40)], "#000000", blur=12, alpha=0.4)
        cv.paint([("ellipse", hx - 40, hy - 60, 170, 90), ("capsule", (hx + 100, hy - 70), (hx + 380, hy - 110), 26, 12)],
                 "#E8E4DC", L, outline=4.5)
        cv.paint([("rrect", hx + 360, hy - 160, hx + 390, hy - 90, 6)], "#D7262D" if False else "#E5533D", L,
                 outline=3)
        cv.flat([("ellipse", hx - 110, hy - 80, 70, 50)], "#7FB4E8", alpha=0.8)
        cv.flat([("line", [(hx - 180, hy - 30), (hx + 120, hy - 30)], 10)], "#E5533D")
        cv.paint([("rrect", hx - 170, hy + 20, hx + 90, hy + 30, 4)], "#3A3E46", L, outline=2.5)
        for sx in (-120, 50):
            cv.flat([("line", [(hx + sx, hy + 20), (hx + sx - 10, hy - 20)], 5)], "#3A3E46")
        cv.flat([("line", [(hx - 40, hy - 150), (hx - 40, hy - 190)], 8)], "#3A3E46")
        cv.soft([("ellipse", hx - 40, hy - 196, 380, 18)], "#C8CCD4", blur=6, alpha=0.6)
    if kind == "rain":
        for _ in range(500):
            rx, ry = r.uniform(0, 1920), r.uniform(0, 1080)
            cv.flat([("line", [(rx, ry), (rx - 6, ry + 26)], 1.5)], "#D8E4F0", alpha=0.45)
    light = {"day": ("#D0D4DC", [(1500, 100, 1300, "#FFF4DC", 0.5)]), "rain": ("#A0A4B0", [(960, 200, 1000, "#E0E8F0", 0.3)]),
             "night": ("#3A4060", [(960, 300, 900, "#9FB4FF", 0.25)]),
             "dawn": ("#C8B8B8", [(1450, 500, 1200, "#FFC890", 0.6)])}[kind]
    return _done(cv, light, bloom=(0.85, 24, 0.3))


def plate_cinema(inside=False, night=True):
    """Cinema 6. Lobby: popcorn machine (kernels), posters with invented titles, diamond carpet, ticket desk.
    Inside screen 3: tiered red seats, aisle lights, blank screen, projector window with beam + dust."""
    cv = Canvas(seed=510)
    L = L_mall(True)
    if not inside:
        cv.vgrad([(0, "#2A1E36"), (1, "#1E1626")], 0, 760)
        for i, (t, col) in enumerate((("STAR HARBOR", "#2F6FD0"), ("THE LONG LUNCH", "#E8862F"),
                                      ("ROBO PUP 3", "#2FA860"), ("NIGHT TRAIN", "#8A3A9A"))):
            x0 = 80 + i * 290
            cv.paint([("rrect", x0, 150, x0 + 220, 470, 6)], "#C8A040", L, outline=4)
            cv.paint([("rrect", x0 + 14, 164, x0 + 206, 456, 3)], col, None, outline=0, flat=True)
            cv.soft([("ellipse", x0 + 110, 280, 70, 70)], "#FFFFFF", blur=20, alpha=0.25, add=True)
            ctext(cv, t, x0 + 110, 420, 22, "#FFFFFF")
        cv.paint([("rrect", 1400, 260, 1700, 700, 10)], "#C8402F", L, outline=4)            # popcorn machine
        cv.flat([("rrect", 1420, 280, 1680, 520, 6)], "#FFF0C0", alpha=0.85)
        rr = random.Random(4)
        for _ in range(160):
            cv.flat([("ellipse", rr.uniform(1430, 1670), rr.uniform(380, 515), 4, 4)], "#FFF8E0")
        ctext(cv, "POPCORN", 1550, 240, 34, "#E8C440")
        cv.paint([("rrect", 1260, 560, 1820, 760, 6)], "#3A1E2A", L, outline=4)
        cv.vgrad([(0, "#5A1E2E"), (1, "#3A121E")], 760, 1080)
        for i in range(0, 1960, 80):          # diamond carpet
            for j in range(780, 1080, 80):
                cv.flat([("poly", [(i, j), (i + 40, j + 40), (i, j + 80), (i - 40, j + 40)])], "#E8C440", alpha=0.08)
        cv.paint([("rrect", 1260, 150, 1380, 560, 0)], "#0A0810", None, outline=4, flat=True)   # dark doorway
        ctext(cv, "SCREEN 3", 1320, 130, 26, "#E8C440")
        light = ("#5A4A70", [(1550, 400, 500, "#FFE0A0", 0.5), (960, 300, 900, "#C8A0FF", 0.2)])
    else:
        cv.vgrad([(0, "#14101C"), (1, "#0A0810")], 0, 1080)
        cv.paint([("rrect", 260, 80, 1660, 520, 4)], "#2A2836", None, outline=4, flat=True)     # blank screen
        cv.soft([("rrect", 260, 80, 1660, 520, 4)], "#5A5A78", blur=30, alpha=0.25, add=True)
        for row in range(6):
            y = 600 + row * 80
            w = 700 + row * 120
            for sx in range(-int(w / 60), int(w / 60)):
                if abs(sx) < 1:
                    continue     # centre aisle
                cx = 960 + sx * 60 * (1 + row * 0.1)
                cv.paint([("rrect", cx - 24 - row * 2, y - 40 - row * 4, cx + 24 + row * 2, y, 8)], "#8A1E30", L,
                         outline=2.5)
        for row in range(6):     # aisle lights
            cv.soft([("ellipse", 960 + 30, 610 + row * 80, 6, 4)], "#FFD8A0", blur=3, alpha=0.9, add=True)
        cv.soft([("poly", [(960, 0), (300, 520), (1620, 520)])], "#C8D0FF", blur=30, alpha=0.06, add=True)
        light = ("#3A3450", [(960, 300, 800, "#8A90C8", 0.3)])
    return _done(cv, light, bloom=(0.85, 22, 0.3))


def plate_toystore(night=False):
    """Toy Planet: tall shelves of boxed toys (window cut-outs), plush rack, bikes, RC cars wall, giant teddy."""
    cv = Canvas(seed=511)
    L = L_mall(night)
    cv.vgrad([(0, "#F8E8C8" if not night else "#2A2638"), (1, "#F0D8B0" if not night else "#201E2E")], 0, 820)
    _ceiling_lights(cv, 24, night, step=260)
    r = random.Random(12)
    for b in range(4):
        x0 = 40 + b * 470
        cv.paint([("rrect", x0, 120, x0 + 420, 780, 4)], "#E8862F", L, outline=4)
        for lvl in range(5):
            yy = 240 + lvl * 120
            cv.paint([("rrect", x0 + 10, yy, x0 + 410, yy + 10, 2)], "#FFFFFF", L, outline=2)
            x = x0 + 18
            while x < x0 + 390:
                w = r.uniform(40, 80)
                h = r.uniform(60, 100)
                col = r.choice(["#E84A8A", "#3AB0E0", "#F0D040", "#60C060", "#A060E0", "#E05A3A"])
                if b == 2 and lvl in (1, 2):     # RC cars wall
                    cv.paint([("rrect", x, yy - 56, x + 70, yy, 6)], col, L, outline=2.5)
                    for wx in (x + 14, x + 56):
                        cv.flat([("ellipse", wx, yy - 4, 9, 9)], "#1E1E24")
                    x += 80
                    continue
                cv.paint([("rrect", x, yy - h, x + w, yy, 3)], col, L, outline=2.2)
                cv.flat([("rrect", x + 8, yy - h + 14, x + w - 8, yy - h * 0.35, 3)], "#DFF4FF", alpha=0.6)
                x += w + 6
    ctext(cv, "TOY PLANET", 960, 80, 48, "#E84A8A")
    floor_tiles(cv, 800, 1080, vp=(960, 400), night=night, seed=12)
    # giant teddy (story prop) right
    tx, ty = 1720, 1000
    cv.paint([("ellipse", tx, ty - 150, 150, 170), ("ellipse", tx - 120, ty - 30, 60, 50), ("ellipse", tx + 120, ty - 30,
                                                                                               60, 50)], "#B07A4A", L,
             outline=5, tex=0.15)
    cv.paint([("ellipse", tx, ty - 380, 110, 100), ("ellipse", tx - 90, ty - 460, 40, 40), ("ellipse", tx + 90, ty - 460,
                                                                                               40, 40)], "#B07A4A", L,
             outline=5, tex=0.15)
    cv.paint([("ellipse", tx, ty - 350, 44, 32)], "#E8D0A8", L, outline=3)
    for sx in (-38, 38):
        cv.flat([("ellipse", tx + sx, ty - 400, 10, 10)], "#1E1A2A")
    cv.flat([("ellipse", tx, ty - 360, 12, 8)], "#1E1A2A")
    cv.paint([("poly", [(tx - 60, ty - 290), (tx + 60, ty - 290), (tx, ty - 260)])], "#D7263D" if False else "#E84A8A",
             L, outline=3)
    # bikes on the floor left
    for bx in (220, 460):
        for wx in (-50, 50):
            cv.paint([("ellipse", bx + wx, 960, 40, 40)], "#1E1E24", L, outline=3)
            cv.flat([("ellipse", bx + wx, 960, 30, 30)], "#F0D8B0" if not night else "#201E2E")
        cv.flat([("line", [(bx - 50, 960), (bx, 900), (bx + 50, 960), (bx - 10, 960), (bx - 50, 960)], 5)], "#3AB0E0")
    light = ("#4A4868", [(960, 300, 900, "#9FB4FF", 0.25)]) if night else ("#D8D0C0", [(960, 40, 1000, "#FFF4DC", 0.45)])
    return _done(cv, light, bloom=(0.88, 22, 0.25))


def plate_washroom():
    """Close: tiled wall, mirror with reflection, sink + tap (story: tap coughs and stops), soap, hand dryer."""
    cv = Canvas(seed=512)
    L = L_mall(False)
    cv.vgrad([(0, "#D8E4E8"), (1, "#C8D4D8")], 0, 1080)
    for x in range(0, 1920, 80):
        cv.flat([("line", [(x, 0), (x, 1080)], 2)], "#FFFFFF", alpha=0.6)
    for y in range(0, 1080, 80):
        cv.flat([("line", [(0, y), (1920, y)], 2)], "#FFFFFF", alpha=0.6)
    cv.paint([("rrect", 560, 80, 1360, 560, 8)], "#B8C8D0", L, outline=5)
    cv.flat([("poly", [(620, 520), (760, 120), (820, 120), (680, 520)])], "#FFFFFF", alpha=0.25)
    cv.paint([("rrect", 420, 640, 1500, 720, 10)], "#F0F0F0", L, outline=4)
    cv.paint([("ellipse", 960, 700, 300, 60)], "#E0E4E8", L, outline=4)
    cv.flat([("ellipse", 960, 712, 16, 8)], "#5A5E66")
    cv.paint([("rrect", 930, 560, 990, 600, 8), ("capsule", (960, 580), (960, 660), 14, 12)], "#C8CCD4", L, outline=3)
    cv.paint([("rrect", 1180, 600, 1240, 650, 10)], "#E8A0C0", L, outline=3)
    cv.paint([("rrect", 1560, 300, 1760, 480, 16)], "#E8E8EC", L, outline=4)
    cv.flat([("rrect", 1600, 450, 1720, 470, 6)], "#3A3E46")
    cv.flat([("rrect", 0, 720, 1920, 1080, 0)], "#9AA8B0")
    return _done(cv, ("#D0D8DC", [(960, 100, 900, "#FFFFFF", 0.35)]), bloom=None)


def plate_heli():
    """Helicopter cabin looking back: seats, belts, round window showing the town below at sunrise, headsets."""
    cv = Canvas(seed=513)
    L = L_mall(False)
    cv.vgrad([(0, "#3A3E48"), (1, "#2A2E36")], 0, 1080)
    cv.paint([("ellipse", 1560, 380, 260, 230)], "#1E2026", None, outline=6, flat=True)
    cv.flat([("ellipse", 1560, 380, 240, 210)], "#F0A890")
    cv.flat([("ellipse", 1560, 300, 220, 120)], "#FFB878", alpha=0.8)
    cv.soft([("ellipse", 1640, 380, 60, 40)], "#FFE8B0", blur=20, alpha=0.8, add=True)
    cv.flat([("poly", [(1330, 420), (1790, 420), (1740, 540), (1640, 585), (1480, 585), (1380, 540)])], "#7A6A80")
    r = random.Random(5)
    for i in range(30):      # the town far below through the window
        bx, by = r.uniform(1400, 1700), r.uniform(430, 560)
        cv.flat([("rrect", bx, by, bx + r.uniform(10, 30), by + r.uniform(6, 20), 0)], "#6A5A70")
    cv.flat([("rrect", 1500, 500, 1540, 520, 0)], "#E8C440")       # the yellow H, small
    cv.paint([("ellipse", 1560, 380, 250, 220)], "#9FB4FF", None, outline=8, alpha=0.08, flat=True)
    for sx in (160, 560, 960):      # seats with belts
        cv.paint([("rrect", sx, 360, sx + 300, 900, 30)], "#4A5A6A", L, outline=4, tex=0.06)
        cv.flat([("line", [(sx + 40, 380), (sx + 260, 860)], 12), ("line", [(sx + 260, 380), (sx + 40, 860)], 12)],
                "#E8862F", alpha=0.9)
        cv.paint([("ellipse", sx + 150, 620, 30, 30)], "#C8CCD4", L, outline=3)
    for hx in (300, 700):     # headsets on hooks
        cv.paint([("ellipse", hx, 200, 50, 50)], "#1E1E24", L, outline=4)
        cv.paint([("ellipse", hx - 46, 230, 18, 26), ("ellipse", hx + 46, 230, 18, 26)], "#2FA860", L, outline=3)
    return _done(cv, ("#9A9098", [(1560, 380, 700, "#FFC890", 0.6)]), bloom=(0.85, 24, 0.3))
