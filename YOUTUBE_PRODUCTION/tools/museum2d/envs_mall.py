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
