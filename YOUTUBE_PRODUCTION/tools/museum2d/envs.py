"""Environment plates (lit backgrounds without the animated actors). Each returns a PIL RGB 1920x1080 image.
Lights are module constants so actor layers use the same light (anim.lightmap_array)."""
import math
import random

from PIL import Image, ImageFilter

from gfx import Canvas, Light
from props import ctext

# ---------------------------------------------------------------- lights shared by plates and actor layers
STAIR_LIGHT = ("#7E8494", [(960, 420, 620, "#FFB866", 0.45), (960, 1080, 1100, "#3FD49A", 0.35),
                           (960, 0, 500, "#FFE0B0", 0.2)])
L_STAIR_BG = Light(key_dir=(-0.5, -0.85), key_col="#FFD39A", shadow_col="#2A2E58", rim_dir=(0.7, -0.4),
                   rim_col="#9FE8FF", rim_k=0.5)
L_HERO_WARM = Light(key_dir=(-0.55, -0.8), key_col="#FFC36A", shadow_col="#2A3470", rim_dir=(0.75, -0.3),
                    rim_col="#8CF0C8", rim_k=1.0)
L_ZOMBIE = Light(key_dir=(-0.4, -0.9), key_col="#BFD8C0", shadow_col="#1E2A3A", rim_dir=(0, -1), rim_col="#FFC36A",
                 rim_k=0.9)


def _done(cv, light, bloom=(0.88, 26, 0.25)):
    if light:
        cv.lightmap(*light)
    if bloom:
        cv.bloom(*bloom)
    return cv.finish(grain=0.0, vignette=0.0)


# ---------------------------------------------------------------- grand staircase (front view from below)
def staircase_back(cv, Lb):
    """Upper gallery: arches with moonlit windows, banners, columns, landing. Shared by several shots."""
    cv.vgrad([(0, "#1C1A30"), (0.55, "#3A3452"), (1, "#2A2A3A")])
    for i, ax in enumerate((210, 590, 960, 1330, 1710)):
        w = 150 if i != 2 else 200
        cv.paint([("rrect", ax - w - 26, 40, ax + w + 26, 640, 10), ("ellipse", ax, 150, w + 26, 150)], "#C9BFB0", Lb,
                 outline=3, tex=0.05)
        cv.paint([("rrect", ax - w, 160, ax + w, 640, 4), ("ellipse", ax, 160, w, 130)], "#22325A", None, outline=3,
                 flat=True)
        cv.soft([("rrect", ax - w + 10, 100, ax + w - 10, 640, 4)], "#5C7FB8", blur=30, alpha=0.35, add=True)
        for gx in range(-2, 3):
            cv.flat([("line", [(ax + gx * w / 2.5, 60), (ax + gx * w / 2.5, 640)], 4)], "#1A2340")
        for gy in (300, 440):
            cv.flat([("line", [(ax - w, gy), (ax + w, gy)], 4)], "#1A2340")
    for bx, col in ((210, "#B0233A"), (590, "#1F6E78"), (1330, "#1F6E78"), (1710, "#B0233A")):
        cv.paint([("poly", [(bx - 70, 150), (bx + 70, 150), (bx + 70, 520), (bx, 570), (bx - 70, 520)])], col, Lb,
                 outline=4, tex=0.08)
        cv.paint([("ellipse", bx, 300, 34, 34)], "#D9AE4A", Lb, outline=3)
        cv.flat([("poly", [(bx - 14, 300), (bx, 276), (bx + 14, 300), (bx, 324)])], "#7A2A1E")
        cv.paint([("rrect", bx - 84, 140, bx + 84, 156, 6)], "#5A3A22", Lb, outline=3)
    for cx in (400, 775, 1145, 1520):
        cv.paint([("rrect", cx - 40, 60, cx + 40, 640, 6)], "#DCD3C4", Lb, outline=4, tex=0.06)
        for fx in (-20, 0, 20):
            cv.flat([("line", [(cx + fx, 80), (cx + fx, 620)], 3)], "#B8AE9E")
        cv.paint([("rrect", cx - 56, 40, cx + 56, 76, 6)], "#E8E0D2", Lb, outline=4)
    cv.haze("#3A3A5A", 0.28, 0, 660)
    cv.paint([("rrect", -20, 600, 1940, 690, 0)], "#E3DACB", Lb, outline=4, tex=0.08)
    for vx in range(0, 1920, 160):
        cv.flat([("line", [(vx, 612), (vx + 90, 660), (vx + 140, 682)], 2)], "#C2B6A4")


def stair_steps(cv, Lb, y=690, n=9):
    steps = []
    for i in range(n):
        hgt = 34 + i * 7
        half = 560 + i * 120
        steps.append((y, hgt, half))
        y += hgt
    for (sy, hgt, half) in steps:
        cv.paint([("poly", [(960 - half, sy), (960 + half, sy), (960 + half + 60, sy + hgt), (960 - half - 60, sy + hgt)])],
                 "#EDE5D8", Lb, outline=3, tex=0.07)
        cv.flat([("poly", [(960 - half - 30, sy + hgt * 0.55), (960 + half + 30, sy + hgt * 0.55),
                           (960 + half + 60, sy + hgt), (960 - half - 60, sy + hgt)])], "#B9AE9C")
        cw = half * 0.42
        cv.flat([("poly", [(960 - cw, sy), (960 + cw, sy), (960 + cw + 22, sy + hgt), (960 - cw - 22, sy + hgt)])],
                "#9E1C30")
        cv.flat([("poly", [(960 - cw - 11, sy + hgt * 0.55), (960 + cw + 11, sy + hgt * 0.55),
                           (960 + cw + 22, sy + hgt), (960 - cw - 22, sy + hgt)])], "#6E1222")
        for s in (-1, 1):
            cv.flat([("line", [(960 + s * cw, sy), (960 + s * (cw + 22), sy + hgt)], 3)], "#D9AE4A")
    for s in (-1, 1):
        x0, x1 = 960 + s * 620, 960 + s * 1700
        cv.paint([("poly", [(x0, 600), (x0 + s * 40, 600), (x1 + s * 40, 1080), (x1, 1080)])], "#D6CCBC", Lb, outline=4,
                 tex=0.05)
    return steps


def plate_staircase():
    cv = Canvas(seed=2)
    staircase_back(cv, L_STAIR_BG)
    stair_steps(cv, L_STAIR_BG)
    cv.soft([("poly", [(700, 0), (1220, 0), (1300, 700), (620, 700)])], "#FFD9A0", blur=40, alpha=0.08, add=True)
    return _done(cv, STAIR_LIGHT)


# ---------------------------------------------------------------- staircase seen from above (overhead)
OVER_LIGHT = ("#7A8494", [(960, -200, 900, "#FFC880", 0.35), (960, 1100, 900, "#3FD49A", 0.35)])


def plate_stairs_overhead():
    cv = Canvas(seed=3)
    L = Light(key_dir=(-0.3, -0.95), key_col="#FFE0B0", shadow_col="#2A2E58", rim_dir=(0.6, -0.6), rim_col="#9FE8FF",
              rim_k=0.4)
    cv.vgrad([(0, "#B9AE9C"), (1, "#8E8476")])
    # treads seen from above: horizontal bands with a dark nosing shadow, red runner up the middle
    for i, y in enumerate(range(-40, 1120, 92)):
        cv.paint([("rrect", 200, y, 1720, y + 84, 2)], "#E6DDCE", L, outline=2, tex=0.06, rim=0)
        cv.flat([("rrect", 200, y + 76, 1720, y + 92, 0)], "#7A7064")
        cv.flat([("rrect", 640, y, 1280, y + 92, 0)], "#9E1C30")
        cv.flat([("rrect", 640, y + 76, 1280, y + 92, 0)], "#5A0E1C")
        for x in (640, 1280):
            cv.flat([("rrect", x - 4, y + 30, x + 4, y + 46, 2)], "#D9AE4A")
    for s in (-1, 1):   # balustrade tops
        x = 960 + s * 800
        cv.paint([("rrect", x - 60, -20, x + 60, 1100, 10)], "#D6CCBC", L, outline=4, tex=0.05)
        for y in range(0, 1080, 70):
            cv.flat([("ellipse", x, y, 16, 16)], "#B8AE9E")
    return _done(cv, OVER_LIGHT, bloom=None)


# ---------------------------------------------------------------- rope close-up: soft, out-of-focus landing behind
def plate_rope_closeup():
    base = plate_staircase()
    w, h = base.size
    crop = base.crop((560, 300, 1360, 750)).resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(14))
    return crop


# ================================================================ shared helpers
def blurred(img, box, radius=12):
    """Out-of-focus crop of another plate (close-up backgrounds)."""
    w, h = img.size
    return img.crop(box).resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(radius))


def L_room(key=(-0.5, -0.8), key_col="#FFD9A0", shadow="#2A2E58", rim=(0.7, -0.4), rim_col="#9FC8FF", rim_k=0.6):
    return Light(key_dir=key, key_col=key_col, shadow_col=shadow, rim_dir=rim, rim_col=rim_col, rim_k=rim_k)


def floor_tiles(cv, y0, col="#6E6A72", line="#5E5A64", vanish=(960, 300)):
    cv.paint([("rrect", -20, y0, 1940, 1100, 0)], col, None, outline=3, flat=True)
    for i in range(-14, 30):
        cv.flat([("line", [(vanish[0] + i * 40, y0), (vanish[0] + i * 160, 1080)], 2)], line)
    y, step = y0 + 18, 22
    while y < 1080:
        cv.flat([("line", [(0, y), (1920, y)], 2)], line)
        step *= 1.35
        y += step


# ================================================================ helmet POV ceiling (S01)
CEIL_LIGHT = ("#8A8698", [(960, 540, 700, "#FFD08A", 0.5)])


def plate_ceiling():
    cv = Canvas(seed=11)
    L = L_room(key=(0, 1), rim_k=0.3)
    cv.vgrad([(0, "#2A2638"), (1, "#3E3850")])
    for r, col in ((900, "#C9BFB0"), (760, "#B0A694"), (620, "#C9BFB0")):
        cv.paint([("ellipse", 960, 540, r, r * 0.62)], col, L, outline=4, tex=0.06)
    for a in range(0, 360, 20):   # coffers
        for rr in (700, 560):
            x, y = 960 + math.cos(math.radians(a)) * rr, 540 + math.sin(math.radians(a)) * rr * 0.62
            cv.paint([("rrect", x - 40, y - 26, x + 40, y + 26, 6)], "#8E8476", L, outline=3)
    cv.paint([("ellipse", 960, 540, 260, 170)], "#E8D8B0", L, outline=4)
    cv.soft([("ellipse", 960, 540, 240, 150)], "#FFF0C8", blur=40, alpha=0.8, add=True)
    for i in range(12):   # chandelier
        a = math.radians(i * 30)
        cv.paint([("ellipse", 960 + math.cos(a) * 120, 540 + math.sin(a) * 70, 16, 16)], "#FFE9A8", None, outline=3,
                 flat=True)
    cv.paint([("ellipse", 960, 540, 60, 40)], "#C9A24A", L, outline=4)
    return _done(cv, CEIL_LIGHT, bloom=(0.8, 30, 0.5))


# ================================================================ basement archive (S05, S16, S60, S62)
ARCH_LIGHT = ("#8A92A8", [(960, 120, 900, "#FFF2D0", 0.55), (1500, 620, 380, "#FFC870", 0.6)])


def plate_archive():
    cv = Canvas(seed=12)
    r = random.Random(12)
    L = L_room(key=(-0.2, -0.95), key_col="#F2F6FF", rim_col="#A8C8FF")
    cv.vgrad([(0, "#3A4256"), (1, "#2C3242")])
    for x in range(0, 1920, 96):   # concrete wall panels
        cv.flat([("line", [(x, 0), (x, 640)], 2)], "#2A3040")
    cv.flat([("rrect", 0, 300, 1920, 306, 0)], "#2A3040")
    for sx in (60, 520, 1380):   # steel shelving units with archive boxes
        cv.paint([("rrect", sx, 60, sx + 420, 700, 4)], "#20242E", None, outline=4, flat=True)
        for sy in (60, 210, 360, 510, 660):
            cv.paint([("rrect", sx - 6, sy, sx + 426, sy + 14, 3)], "#7A8496", L, outline=3)
            if sy < 660:
                x = sx + 10
                while x < sx + 400:
                    bw = r.randint(60, 110)
                    bh = r.randint(90, 130)
                    col = r.choice(["#C8A878", "#B8956A", "#D8BC8C", "#A88A64", "#8A9AA8"])
                    cv.paint([("rrect", x, sy + 150 - bh, x + bw - 6, sy + 150, 4)], col, L, outline=3, tex=0.08)
                    cv.paint([("rrect", x + bw / 2 - 22, sy + 150 - bh + 20, x + bw / 2 + 16, sy + 150 - bh + 44, 2)],
                             "#F2EEE4", None, outline=2, flat=True)
                    x += bw
        for px in (sx, sx + 414):
            cv.paint([("rrect", px - 6, 40, px + 6, 720, 3)], "#8E98AA", L, outline=3)
    cv.paint([("rrect", 980, 40, 1340, 70, 10)], "#E8EEF8", None, outline=3, flat=True)   # fluorescent tube
    cv.soft([("rrect", 960, 30, 1360, 90, 10)], "#E8F0FF", blur=26, alpha=0.6, add=True)
    floor_tiles(cv, 700, col="#4A4C56", line="#3E404A")
    # worktable with desk lamp (right)
    worktable(cv, L)
    cv.paint([("poly", [(1700, 700), (1740, 700), (1730, 560), (1650, 470), (1620, 490), (1700, 560)])], "#2A6E5A", L,
             outline=3)
    cv.paint([("poly", [(1590, 470), (1690, 430), (1720, 500), (1620, 540)])], "#2A6E5A", L, outline=3)
    cv.soft([("poly", [(1600, 520), (1700, 490), (1820, 700), (1420, 700)])], "#FFE0A0", blur=24, alpha=0.3, add=True)
    return _done(cv, ARCH_LIGHT)


def worktable(cv, L):
    cv.paint([("rrect", 1180, 700, 1860, 740, 6)], "#7A5A3A", L, outline=4, tex=0.1)
    for lx in (1210, 1830):
        cv.paint([("rrect", lx - 10, 740, lx + 10, 960, 3)], "#5A3E28", L, outline=3)
    cv.paint([("rrect", 1190, 740, 1850, 770, 4)], "#5A3E28", L, outline=3)


def flint_tray(cv, L, x, y, s=1.0, n=7, seed=3):
    """Tray of flint blades with little paper labels."""
    r = random.Random(seed)
    cv.paint([("rrect", x - 170 * s, y - 20 * s, x + 170 * s, y + 20 * s, 6 * s)], "#4A3A2E", L, outline=4 * s)
    cv.paint([("rrect", x - 160 * s, y - 34 * s, x + 160 * s, y - 14 * s, 4 * s)], "#D8C8A8", L, outline=3 * s)
    for i in range(n):
        bx = x - 135 * s + i * 45 * s
        ang = r.uniform(-20, 20)
        ln = r.uniform(36, 50) * s
        a = math.radians(ang)
        tip = (bx + math.sin(a) * ln, y - 30 * s - math.cos(a) * ln)
        cv.paint([("poly", [(bx - 12 * s, y - 26 * s), tip, (bx + 12 * s, y - 26 * s), (bx, y - 20 * s)])],
                 r.choice(["#7A7068", "#8A8072", "#5E5850", "#9A8E7E"]), L, outline=3 * s)
        if i % 2 == 0:
            cv.flat([("rrect", bx - 8 * s, y - 22 * s, bx + 8 * s, y - 16 * s, 1)], "#F2EEE4")


def label_gun(cv, L, x, y, ang=0, s=1.0):
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    P = lambda px, py: (x + (px * ca - py * sa) * s, y + (px * sa + py * ca) * s)  # noqa
    cv.paint([("poly", [P(-60, -24), P(50, -24), P(60, 0), P(50, 22), P(-60, 22)])], "#E8C22A", L, outline=4 * s)
    cv.paint([("poly", [P(-30, 18), P(0, 18), P(-6, 80), P(-34, 80)])], "#2A2E36", L, outline=4 * s)
    cv.flat([("rrect", P(50, -6)[0] - 4 * s, P(50, -6)[1] - 4 * s, P(50, -6)[0] + 26 * s, P(50, -6)[1] + 4 * s, 2)],
            "#FFFFFF")


# ================================================================ lobby (S06, S07, S08, S27, S28)
LOBBY_LIGHT = ("#8A90A4", [(960, 200, 900, "#FFE8C0", 0.45), (1700, 640, 420, "#7CFFB0", 0.25)])


def lobby_back(cv, L, outside="#E89A6A", glass_tint=0.25):
    """Tall glass front with mullions (dusk outside), ticket desk, marble floor, side exit door right."""
    cv.vgrad([(0, "#2E2A3E"), (1, "#3A3448")])
    # outside seen through glass: dusk street
    cv.vgrad([(0, "#5A5E86"), (0.6, outside), (1, "#6A4E5A")], 80, 640)
    r = random.Random(4)
    x = 120
    while x < 1500:
        bw = r.randint(80, 180)
        bh = r.randint(120, 380)
        cv.flat([("rrect", x, 640 - bh, x + bw, 640, 3)], "#4A4058")
        for wy in range(640 - bh + 20, 620, 34):
            for wx in range(x + 12, x + bw - 12, 26):
                if r.random() < 0.3:
                    cv.flat([("rrect", wx, wy, wx + 10, wy + 14, 1)], "#FFD08A", alpha=0.8)
        x += bw + r.randint(10, 50)
    cv.flat([("rrect", 100, 600, 1520, 640, 0)], "#3A3444")
    cv.haze("#9AB4D8", glass_tint, 80, 640)
    for gx in range(100, 1540, 178):
        cv.paint([("rrect", gx - 8, 70, gx + 8, 650, 3)], "#2A2E3A", L, outline=3)
    for gy in (70, 330, 640):
        cv.paint([("rrect", 92, gy - 8, 1528, gy + 8, 3)], "#2A2E3A", L, outline=3)
    cv.flat([("line", [(300, 120), (520, 600)], 14)], "#FFFFFF", alpha=0.07)
    cv.flat([("line", [(980, 110), (1180, 600)], 22)], "#FFFFFF", alpha=0.05)
    # shutter housing
    cv.paint([("rrect", 80, 30, 1540, 76, 6)], "#5A606E", L, outline=4)
    # side exit door with green sign (right)
    cv.paint([("rrect", 1600, 220, 1880, 650, 6)], "#4A4E5A", L, outline=4)
    cv.paint([("rrect", 1620, 240, 1860, 650, 4)], "#6A6E7A", L, outline=4, tex=0.06)
    cv.paint([("rrect", 1630, 430, 1850, 446, 6)], "#C0C6D0", L, outline=3)
    cv.paint([("rrect", 1660, 160, 1820, 206, 6)], "#1E8A4A", None, outline=3, flat=True)
    cv.soft([("rrect", 1660, 160, 1820, 206, 6)], "#5CFF9A", blur=14, alpha=0.5, add=True)
    from props import ctext
    ctext(cv, "EXIT", 1740, 184, 30, "#E8FFF0")
    floor_tiles(cv, 650, col="#C8BEB0", line="#AEA494", vanish=(800, 300))
    # ticket desk (left foreground) and benches
    cv.paint([("rrect", -20, 700, 360, 860, 10)], "#6A3A2A", L, outline=4, tex=0.1)
    cv.paint([("rrect", -30, 684, 380, 708, 6)], "#D8CCB8", L, outline=4)
    for bx in (720, 1180):
        cv.paint([("rrect", bx - 150, 760, bx + 150, 790, 8)], "#7A5A3A", L, outline=4, tex=0.1)
        for lx in (bx - 130, bx + 130):
            cv.paint([("rrect", lx - 8, 790, lx + 8, 850, 3)], "#3A3A44", L, outline=3)


def plate_lobby(outside="#E89A6A"):
    cv = Canvas(seed=13)
    L = L_room(key=(-0.4, -0.9), key_col="#FFE8C8", rim_col="#9FC8FF")
    lobby_back(cv, L, outside)
    return _done(cv, LOBBY_LIGHT)


def shutter(cv, L, x0, x1, y_top, y_bottom, col="#8E96A6"):
    """Roll-down steel shutter from y_top down to y_bottom (animated by changing y_bottom)."""
    if y_bottom <= y_top + 4:
        return
    cv.paint([("rrect", x0, y_top, x1, y_bottom, 2)], col, L, outline=4, tex=0.05)
    y = y_top + 22
    while y < y_bottom - 6:
        cv.flat([("line", [(x0 + 4, y), (x1 - 4, y)], 3)], "#5E6676")
        y += 24
    cv.paint([("rrect", x0 - 4, y_bottom - 16, x1 + 4, y_bottom, 4)], "#5E6676", L, outline=4)


# ================================================================ street at dusk, seen through the side door (S07)
STREET_LIGHT = ("#8A7A90", [(960, 700, 900, "#FF9A60", 0.45)])


def plate_street():
    cv = Canvas(seed=14)
    L = L_room(key=(0.7, -0.4), key_col="#FFB07A", rim_col="#FF9A60")
    cv.vgrad([(0, "#3A3456"), (0.5, "#C8705A"), (0.62, "#6A4A5A"), (1, "#2E2A36")])
    r = random.Random(14)
    for li, (base, col) in enumerate(((560, "#4A3E58"), (640, "#3A3048"))):
        x = -40
        while x < 1960:
            bw, bh = r.randint(100, 220), r.randint(160, 420)
            cv.flat([("rrect", x, base - bh, x + bw, 760, 3)], col)
            for wy in range(base - bh + 20, base - 10, 36):
                for wx in range(x + 14, x + bw - 14, 30):
                    if r.random() < 0.2:
                        cv.flat([("rrect", wx, wy, wx + 12, wy + 16, 1)], "#FFC870", alpha=0.75)
            x += bw + r.randint(10, 40)
    cv.paint([("rrect", -20, 760, 1940, 1100, 0)], "#2E2A34", None, outline=0, flat=True)
    cv.flat([("rrect", -20, 760, 1940, 790, 0)], "#5A5260")
    for x in range(0, 1920, 220):
        cv.flat([("rrect", x + 60, 900, x + 180, 914, 2)], "#C8B88A")
    cv.paint([("rrect", 1500, 380, 1560, 760, 4)], "#2A2A30", L, outline=3)   # lamppost
    cv.soft([("ellipse", 1530, 380, 90, 60)], "#FFC870", blur=30, alpha=0.6, add=True)
    cv.flat([("poly", [(300, 760), (420, 700), (560, 760)])], "#A83A2A", alpha=0.0)
    # abandoned car
    cv.paint([("rrect", 200, 700, 620, 800, 30), ("rrect", 300, 640, 520, 720, 26)], "#5A6E8A", L, outline=5, tex=0.06)
    cv.paint([("ellipse", 290, 800, 40, 40), ("ellipse", 530, 800, 40, 40)], "#1A1A20", L, outline=4)
    cv.paint([("rrect", 320, 655, 500, 705, 12)], "#9AB4D8", None, outline=3, flat=True, alpha=0.7)
    return _done(cv, STREET_LIGHT, bloom=(0.8, 30, 0.4))


def silhouette(cv, x, y, k, t, seed=0, col="#1A1420"):
    """Running figure as a dark silhouette with a jerky, wrong gait (no detail, no gore)."""
    import anim
    ph = t * 3.2 + seed
    jerk = anim.wobble(t, 4, seed) * 10
    p = dict(lean=18 + jerk, head=20 + jerk, armL=(110 + math.sin(ph * 2) * 25, -20), armR=(130 - math.sin(ph * 2) * 25, 20),
             legL=(math.sin(ph * 6.283 / 3.2 * 3) * 30, -20), legR=(-math.sin(ph * 6.283 / 3.2 * 3) * 30, -10))
    from rig import skeleton
    J = skeleton(x, y, k, p)
    pr = []
    for s in ("L", "R"):
        pr += [("capsule", J["hp" + s], J["kn" + s], 14 * k, 12 * k), ("capsule", J["kn" + s], J["ft" + s], 12 * k, 10 * k),
               ("capsule", J["sh" + s], J["el" + s], 12 * k, 10 * k), ("capsule", J["el" + s], J["ha" + s], 10 * k, 8 * k)]
    pr += [("capsule", J["hip"], J["neck"], 30 * k, 34 * k), ("ellipse", J["head"][0], J["head"][1], 44 * k, 42 * k)]
    cv.paint(pr, col, None, outline=0, flat=True)
    hx, hy = J["head"]
    cv.soft([("ellipse", hx - 14 * k, hy - 4 * k, 7 * k, 5 * k), ("ellipse", hx + 14 * k, hy - 4 * k, 7 * k, 5 * k)],
            "#D8FFE8", blur=3, alpha=0.9, add=True)


# ================================================================ café (S09, S11-S15, S17-S18, S37, S41-S42, S49)
CAFE_LIGHT = ("#9A9AAE", [(700, 260, 800, "#FFD8A0", 0.55), (1500, 400, 500, "#BFE8FF", 0.3)])


def cafe_back(cv, L, power=True):
    cv.vgrad([(0, "#5A3E3A"), (1, "#4A3432")])
    for x in range(0, 1920, 64):   # wood panel wall
        cv.flat([("line", [(x, 0), (x, 700)], 2)], "#4A322E")
    cv.paint([("rrect", -20, 380, 1940, 400, 0)], "#7A5A3A", L, outline=3)
    # menu board
    cv.paint([("rrect", 140, 90, 640, 330, 10)], "#20282A", L, outline=5)
    from props import ctext
    ctext(cv, "MUSEUM CAFÉ", 390, 132, 40, "#F2E6C8")
    r = random.Random(8)
    for i in range(4):
        cv.flat([("rrect", 190, 180 + i * 34, 190 + r.randint(160, 300), 192 + i * 34, 3)], "#C8C0A8", alpha=0.8)
        cv.flat([("rrect", 520, 180 + i * 34, 580, 192 + i * 34, 3)], "#E8C25A", alpha=0.8)
    # drinks fridges with bottles (right)
    for fx in (1180, 1420):
        cv.paint([("rrect", fx, 120, fx + 220, 700, 10)], "#D8DCE4", L, outline=5)
        cv.paint([("rrect", fx + 16, 140, fx + 204, 640, 6)], "#2A3A4A" if not power else "#8ABCD8", None, outline=3,
                 flat=True)
        if power:
            cv.soft([("rrect", fx + 16, 140, fx + 204, 640, 6)], "#BFE8FF", blur=20, alpha=0.4, add=True)
        for sy in (260, 390, 520, 636):
            cv.flat([("rrect", fx + 16, sy, fx + 204, sy + 6, 0)], "#5A6A7A")
            for bx in range(fx + 30, fx + 200, 26):
                cv.paint([("rrect", bx - 8, sy - 80, bx + 8, sy, 5), ("rrect", bx - 4, sy - 92, bx + 4, sy - 78, 2)],
                         "#9FDBFF", None, outline=2, flat=True, alpha=0.9)
                cv.flat([("rrect", bx - 8, sy - 50, bx + 8, sy - 34, 0)], "#2F6FD0")
        cv.paint([("rrect", fx + 190, 360, fx + 200, 440, 4)], "#8E96A6", L, outline=2)
    # window with radiator (left-centre)
    cv.paint([("rrect", 720, 90, 1080, 400, 6)], "#3A4E6A", L, outline=5)
    cv.flat([("rrect", 734, 104, 1066, 386, 2)], "#7484AE")
    cv.soft([("rrect", 734, 260, 1066, 386, 2)], "#E8A890", blur=30, alpha=0.6)
    for wx in (900,):
        cv.flat([("rrect", wx - 6, 90, wx + 6, 400, 0)], "#3A2E2A")
    cv.flat([("rrect", 720, 240, 1080, 252, 0)], "#3A2E2A")
    floor_tiles(cv, 700, col="#8A6E58", line="#755C48", vanish=(900, 300))
    radiator(cv, L, 900, 640)
    # counter with till (left foreground)
    cv.paint([("rrect", -20, 600, 600, 860, 8)], "#8A5A3A", L, outline=5, tex=0.12)
    cv.paint([("rrect", -30, 580, 620, 610, 6)], "#E8DCC8", L, outline=4)
    cv.paint([("rrect", 420, 500, 560, 586, 8)], "#3A3E48", L, outline=4)
    cv.paint([("rrect", 440, 510, 540, 540, 4)], "#5AC8A0" if power else "#2A3A3A", None, outline=2, flat=True)


def radiator(cv, L, cx, y_bottom, w=320, h=150):
    x0 = cx - w / 2
    cv.paint([("rrect", x0, y_bottom - h, x0 + w, y_bottom, 10)], "#7A7E88", L, outline=5, tex=0.12)
    for i in range(1, 12):
        x = x0 + i * w / 12
        cv.flat([("line", [(x, y_bottom - h + 12), (x, y_bottom - 12)], 6)], "#5A5E68")
    cv.paint([("rrect", x0 + w - 6, y_bottom - 40, x0 + w + 30, y_bottom - 24, 4)], "#8E7A5A", L, outline=3)
    cv.paint([("ellipse", x0 + w + 34, y_bottom - 32, 14, 14)], "#A8343A", L, outline=3)


def plate_cafe(power=True):
    cv = Canvas(seed=15)
    L = L_room(key=(-0.6, -0.7), key_col="#FFD8A0", rim_col="#BFE8FF")
    cafe_back(cv, L, power)
    light = CAFE_LIGHT if power else CAFE_DARK
    return _done(cv, light)


CAFE_DARK = ("#5A6278", [(700, 260, 600, "#FF9A7A", 0.25), (1500, 300, 500, "#5A8AC8", 0.15)])


# ================================================================ gift shop (S09, S25, S52)
SHOP_LIGHT = ("#9A98A8", [(960, 200, 900, "#FFE8C8", 0.5)])


def plate_giftshop():
    cv = Canvas(seed=16)
    r = random.Random(16)
    L = L_room(key=(-0.4, -0.9), key_col="#FFF0D8", rim_col="#FFC8E0")
    cv.vgrad([(0, "#2E4A5A"), (1, "#264050")])
    from props import ctext
    cv.paint([("rrect", 640, 40, 1280, 120, 12)], "#D7263D", L, outline=5)
    ctext(cv, "GIFT SHOP", 960, 82, 54, "#FFF2D8")
    for sx in (60, 700, 1340):
        cv.paint([("rrect", sx, 150, sx + 520, 760, 6)], "#E8DCC4", L, outline=5, tex=0.06)
        for sy in (290, 430, 570, 710):
            cv.paint([("rrect", sx + 10, sy, sx + 510, sy + 16, 4)], "#B89A70", L, outline=3)
            x = sx + 24
            while x < sx + 490:
                col = r.choice(["#E8402A", "#F2C230", "#3FA9F5", "#5AC85A", "#9A5AD0", "#FF8A2A"])
                bw = 44
                if sx == 700 and sy == 430:   # fudge boxes
                    col = "#7A4A2A"
                    cv.paint([("rrect", x, sy - 70, x + 70, sy, 4)], col, L, outline=3)
                    cv.flat([("rrect", x + 8, sy - 50, x + 62, sy - 30, 3)], "#F2E6C8")
                    x += 78
                    continue
                cv.paint([("poly", [(x, sy), (x + 2, sy - 96), (x + bw / 2, sy - 104), (x + bw - 2, sy - 96),
                                    (x + bw, sy)])], col, L, outline=3, tex=0.08)
                cv.flat([("ellipse", x + bw / 2, sy - 56, 12, 12)], "#FFFFFF", alpha=0.6)
                x += bw + 4
    floor_tiles(cv, 760, col="#5A6E7A", line="#4A5E6A")
    return _done(cv, SHOP_LIGHT)


# ================================================================ card backdrop (fact cards, choice cards, calendar)
CARD_LIGHT = ("#C8C4D0", [(960, 400, 900, "#FFF0D8", 0.25)])


def plate_card_backdrop(col="#2A2236"):
    cv = Canvas(seed=17)
    cv.vgrad([(0, col), (1, "#1A1622")])
    r = random.Random(3)
    for i in range(40):   # faint museum-blueprint grid / pattern
        x = r.uniform(0, 1920)
        cv.flat([("line", [(x, 0), (x + 200, 1080)], 2)], "#3A3048", alpha=0.5)
    cv.soft([("ellipse", 960, 500, 800, 420)], "#5A4A6A", blur=80, alpha=0.5, add=True)
    return _done(cv, None, bloom=None)


# ================================================================ Egyptian gallery + storage door (S19-S22), from the approved style frame
EGYPT_DARK = ("#4E5A88", [(420, 480, 520, "#4A7AD0", 0.3), (960, 30, 700, "#6A8AE0", 0.25), (1560, 500, 380, "#8AA0E0", 0.15)])
EGYPT_TORCH = ("#5E6C9C", [(1560, 560, 460, "#FFC98A", 0.55), (420, 480, 520, "#4A7AD0", 0.3), (960, 30, 700, "#6A8AE0", 0.25)])
DOOR = (1400, 1720, 300, 790)


def egypt_back():
    cv = Canvas(seed=20)
    r = random.Random(20)
    cv.vgrad([(0, "#0E1426"), (0.6, "#1C2440"), (1, "#141A2C")])
    Lb = Light(key_dir=(0.7, -0.6), key_col="#FFD9A0", shadow_col="#141A3A", rim_dir=(-0.6, -0.5), rim_col="#6FA8FF",
               rim_k=0.5)
    # sandstone wall with hieroglyph bands
    cv.paint([("rrect", -20, 60, 1940, 760, 0)], "#A88A62", Lb, outline=0, tex=0.12)
    cv.paint([("rrect", -20, -20, 1940, 64, 0)], "#1F3A7A", Lb, outline=4, tex=0.08)
    for i in range(40):
        sx, sy = r.uniform(0, 1920), r.uniform(8, 52)
        cv.flat([("poly", [(sx, sy - 7), (sx + 2, sy - 2), (sx + 7, sy), (sx + 2, sy + 2), (sx, sy + 7), (sx - 2, sy + 2),
                           (sx - 7, sy), (sx - 2, sy - 2)])], "#E8C25A")
    for by in (120, 250, 380):
        cv.flat([("rrect", 0, by, 1920, by + 6, 0)], "#5A4A3A")
        for gx in range(20, 1920, 46):
            kind = r.randint(0, 5)
            gy = by + 40
            c = ("#3A2A1E", "#1F4E8A", "#8A2A1E")[r.randint(0, 2)] if r.random() < 0.4 else "#4A3826"
            if kind == 0:   # ankh
                cv.flat([("ellipse", gx, gy - 18, 8, 10), ("ellipse", gx, gy - 18, 4, 6, "sub")], c)
                cv.flat([("line", [(gx, gy - 8), (gx, gy + 26)], 4), ("line", [(gx - 12, gy - 2), (gx + 12, gy - 2)], 4)], c)
            elif kind == 1:  # eye
                cv.flat([("ellipse", gx, gy, 16, 7), ("ellipse", gx, gy, 5, 5)], c)
                cv.flat([("line", [(gx - 4, gy + 6), (gx - 8, gy + 22)], 3)], c)
            elif kind == 2:  # bird
                cv.flat([("ellipse", gx, gy + 4, 10, 14), ("ellipse", gx + 6, gy - 12, 6, 6),
                         ("poly", [(gx + 10, gy - 12), (gx + 18, gy - 8), (gx + 10, gy - 8)])], c)
            elif kind == 3:  # wavy water
                cv.flat([("line", [(gx - 14 + j * 7, gy + (4 if j % 2 else -4)) for j in range(5)], 3)], c)
            elif kind == 4:  # reed
                cv.flat([("line", [(gx, gy + 24), (gx, gy - 20)], 3), ("ellipse", gx + 4, gy - 18, 6, 10)], c)
            else:
                cv.flat([("rrect", gx - 10, gy - 10, gx + 10, gy + 10, 3)], c)
    # lotus columns
    for cx in (140, 1180):
        cv.paint([("rrect", cx - 55, 60, cx + 55, 780, 8)], "#9A8466", Lb, outline=4, tex=0.08)
        for by in (200, 210, 600, 610):
            cv.flat([("rrect", cx - 55, by, cx + 55, by + 4, 0)], "#3E6F8A")
        cv.paint([("poly", [(cx - 55, 60), (cx - 95, 10), (cx + 95, 10), (cx + 55, 60)])], "#3E6F8A", Lb, outline=4)
    # floor
    cv.paint([("rrect", -20, 760, 1940, 1100, 0)], "#4A3E46", Lb, outline=3, tex=0.06)
    for i in range(-10, 22):
        cv.flat([("line", [(960 + i * 40, 760), (960 + i * 150, 1080)], 2)], "#24202A")
    for yy in (800, 860, 950, 1060):
        cv.flat([("line", [(0, yy), (1920, yy)], 2)], "#24202A")
    # glass case with golden sarcophagus (left)
    cv.paint([("rrect", 260, 700, 700, 800, 6)], "#2A2430", Lb, outline=4)
    cv.paint([("rrect", 330, 330, 470, 700, 70), ("ellipse", 400, 370, 70, 60)], "#C9962E", Lb, outline=4, tex=0.05)
    cv.paint([("ellipse", 400, 380, 44, 52)], "#E8C46A", Lb, outline=3)
    cv.flat([("rrect", 360, 330, 440, 352, 6)], "#1F4E8A")
    for yy in range(450, 690, 34):
        cv.flat([("rrect", 344, yy, 456, yy + 12, 4)], "#1F4E8A")
    cv.flat([("ellipse", 386, 376, 6, 4), ("ellipse", 414, 376, 6, 4)], "#1B1420")
    cv.paint([("rrect", 270, 290, 690, 702, 4), ("rrect", 276, 296, 684, 696, 4, "sub")], "#CFE8FF", None, outline=2,
             alpha=0.6, flat=True)
    cv.paint([("rrect", 270, 290, 690, 702, 4)], "#9FD0FF", None, outline=0, alpha=0.10, flat=True)
    cv.flat([("line", [(300, 310), (380, 690)], 6)], "#FFFFFF", alpha=0.08)
    cv.flat([("line", [(560, 300), (640, 690)], 10)], "#FFFFFF", alpha=0.06)
    # storage door (right): wood, sign, bulging under knocks
    dx0, dx1, dy0, dy1 = 1400, 1720, 300, 790
    cv.paint([("rrect", dx0 - 40, dy0 - 40, dx1 + 40, dy1, 6)], "#5C4A3A", Lb, outline=4)
    cv.paint([("poly", [(dx0, dy0), (dx1, dy0), (dx1 + 8, (dy0 + dy1) / 2), (dx1, dy1), (dx0, dy1),
                        (dx0 - 8, (dy0 + dy1) / 2)])], "#6E4A2C", Lb, outline=4, tex=0.14)
    for px in (dx0 + 80, dx0 + 160, dx0 + 240):
        cv.flat([("line", [(px, dy0 + 10), (px, dy1 - 10)], 3)], "#4A3020")
    cv.paint([("rrect", dx0 + 40, dy0 + 70, dx1 - 40, dy0 + 160, 8)], "#E8E2D2", Lb, outline=3)
    ctext(cv, "STORAGE", (dx0 + dx1) / 2, dy0 + 100, 34, "#B3122A")
    ctext(cv, "STAFF ONLY", (dx0 + dx1) / 2, dy0 + 136, 24, "#1B1420", kind="xbold")
    hx_, hy_ = dx0 + 40, 560
    cv.paint([("rrect", hx_ - 14, hy_ - 34, hx_ + 14, hy_ + 34, 6)], "#B8A06A", Lb, outline=3)
    cv.paint([("rrect", hx_ - 6, hy_ - 10, hx_ + 52, hy_ + 6, 6)], "#D9C08A", Lb, outline=3)
    return cv


def plate_egypt(torch=False):
    cv = egypt_back()
    return _done(cv, EGYPT_TORCH if torch else EGYPT_DARK, bloom=(0.9, 30, 0.25))


# ================================================================ archive at night, plan chest (S16)
ARCH_DARK = ("#3A4260", [(960, 560, 520, "#FFD890", 0.7)])


def plate_plan_chest():
    cv = Canvas(seed=18)
    L = L_room(key=(0.3, -0.9), key_col="#FFE0A0", rim_col="#6A8AD0")
    cv.vgrad([(0, "#262C3C"), (1, "#1E2230")])
    for sx in (40, 1460):   # dark shelving at the sides
        cv.paint([("rrect", sx, 40, sx + 420, 700, 4)], "#1A1E28", None, outline=4, flat=True)
        for sy in (60, 210, 360, 510):
            cv.paint([("rrect", sx - 6, sy + 136, sx + 426, sy + 150, 3)], "#4A5266", L, outline=3)
            for bx in range(sx + 10, sx + 400, 84):
                cv.paint([("rrect", bx, sy + 40, bx + 78, sy + 136, 4)], "#6A5E4E", L, outline=3)
    # plan chest: wide, shallow drawers with brass handles and label holders
    cv.paint([("rrect", 520, 300, 1400, 880, 10)], "#5A3E28", L, outline=6, tex=0.12)
    for i in range(8):
        y = 330 + i * 66
        cv.paint([("rrect", 548, y, 1372, y + 58, 6)], "#7A5636", L, outline=4, tex=0.1)
        cv.paint([("rrect", 900, y + 18, 1020, y + 40, 4)], "#C9A24A", L, outline=3)
        cv.paint([("rrect", 1180, y + 16, 1260, y + 42, 2)], "#EDE4CC", None, outline=2, flat=True)
    floor_tiles(cv, 880, col="#2E303A", line="#262830")
    return _done(cv, ARCH_DARK, bloom=None)


# ================================================================ courtyard cistern hatch (S17, S48)
YARD_LIGHT = ("#8A90A8", [(960, 420, 700, "#FFE0B0", 0.4)])


def plate_courtyard():
    cv = Canvas(seed=19)
    r = random.Random(19)
    L = L_room(key=(-0.3, -0.9), key_col="#E8ECF8", rim_col="#A8C8FF")
    cv.vgrad([(0, "#5A6278"), (1, "#4A5064")])
    for y in range(0, 1080, 90):   # flagstones seen from above at an angle
        off = (y // 90 % 2) * 70
        for x in range(-off, 1920, 140):
            c = r.choice(["#8E8A86", "#9A968E", "#86827C", "#A09A90"])
            cv.paint([("rrect", x + 4, y + 4, x + 136, y + 86, 8)], c, L, outline=3, tex=0.1, rim=0)
    # open hatch with iron frame
    cv.paint([("rrect", 700, 380, 1220, 760, 10)], "#4A4E58", L, outline=6)
    cv.paint([("rrect", 730, 410, 1190, 730, 6)], "#0E0E14", None, outline=0, flat=True)
    cv.soft([("rrect", 760, 600, 1160, 730, 6)], "#2A4A5A", blur=20, alpha=0.6, add=True)   # water glint deep down
    cv.paint([("poly", [(700, 380), (1220, 380), (1180, 190), (740, 190)])], "#5A5E68", L, outline=6, tex=0.1)  # lid
    cv.paint([("rrect", 920, 210, 1000, 236, 6)], "#8E96A6", L, outline=3)
    from props import ctext as _ct
    _ct(cv, "1889", 960, 300, 44, "#3A3E48")
    return _done(cv, YARD_LIGHT, bloom=None)


# ================================================================ gas hob close-up (S17, S49)
HOB_LIGHT = ("#8A8AA0", [(960, 700, 600, "#6AA8FF", 0.5), (960, 300, 700, "#FFD8A0", 0.3)])


def plate_hob():
    cv = Canvas(seed=20)
    L = L_room(key=(-0.5, -0.8), key_col="#FFE0B8", rim_col="#8AC8FF")
    cv.vgrad([(0, "#E8E4DA"), (1, "#C8C2B4")], 0, 700)
    for x in range(0, 1920, 120):   # tiled backsplash
        for y in range(0, 700, 120):
            cv.paint([("rrect", x + 4, y + 4, x + 116, y + 116, 6)], "#DCE8EE", L, outline=2, tex=0.04, rim=0)
    cv.paint([("rrect", -20, 700, 1940, 1100, 0)], "#3A3E48", L, outline=5, tex=0.06)   # hob top
    for bx in (420, 1500):
        cv.paint([("ellipse", bx, 820, 170, 50)], "#22252C", L, outline=4)
    return _done(cv, HOB_LIGHT, bloom=None)


# ================================================================ Medieval Hall (S29-S32), from the approved style frame
HALL_LIGHT = ("#8A8AA8", [(420, 500, 640, "#FFB870", 0.6), (1300, 500, 800, "#FFF2D8", 0.35)])


def medieval_back():
    cv = Canvas(seed=31)
    cv.vgrad([(0, "#1A1C2C"), (0.7, "#2E3046"), (1, "#22222E")])
    Lb = Light(key_dir=(-0.6, -0.7), key_col="#FFD9A0", shadow_col="#1E2246", rim_dir=(0.7, -0.4), rim_col="#B08CFF",
               rim_k=0.5)
    # medieval hall: stone blocks, gothic window with coloured glass, banners, armour stand
    for row in range(0, 760, 56):
        off = 0 if (row // 56) % 2 else 60
        for bx in range(-off, 1920, 120):
            cv.paint([("rrect", bx + 3, row + 3, bx + 117, row + 53, 6)], "#4A4C5E", Lb, outline=2, tex=0.12, rim=0)
    gx = 420
    cv.paint([("poly", [(gx - 150, 700), (gx - 150, 260), (gx, 90), (gx + 150, 260), (gx + 150, 700)])], "#2A2236", Lb,
             outline=5)
    cols = ["#C0392B", "#2E86C1", "#F1C40F", "#27AE60", "#8E44AD"]
    for iy, yy in enumerate(range(260, 690, 70)):
        for ix, xx in enumerate(range(gx - 130, gx + 130, 52)):
            cv.flat([("rrect", xx + 3, yy + 3, xx + 49, yy + 67, 3)], cols[(ix + iy) % 5], alpha=0.85)
    cv.soft([("poly", [(gx - 150, 300), (gx + 150, 300), (gx + 520, 1080), (gx - 120, 1080)])], "#B89CFF", blur=50,
            alpha=0.16, add=True)
    for bx, col in ((1500, "#9E1C30"), (1760, "#1F4E8A")):
        cv.paint([("poly", [(bx - 70, 60), (bx + 70, 60), (bx + 70, 470), (bx, 520), (bx - 70, 470)])], col, Lb,
                 outline=4, tex=0.1)
        cv.paint([("poly", [(bx, 180), (bx + 40, 230), (bx, 330), (bx - 40, 230)])], "#D9AE4A", Lb, outline=3)
    cv.haze("#2A2C40", 0.25, 0, 760)
    cv.paint([("rrect", -20, 760, 1940, 1100, 0)], "#3A3436", Lb, outline=3, tex=0.08)
    for yy in (800, 870, 960, 1070):
        cv.flat([("line", [(0, yy), (1920, yy)], 2)], "#2A2628")
    # empty armour stand (where the suit came from)
    cv.paint([("rrect", 1700, 840, 1860, 870, 6)], "#5A3A22", Lb, outline=3)
    cv.paint([("capsule", (1780, 840), (1780, 600), 6, 6), ("capsule", (1720, 620), (1840, 620), 5, 5)], "#5A3A22", Lb,
             outline=3)
    return cv


def plate_medieval():
    return _done(medieval_back(), HALL_LIGHT, bloom=(0.82, 24, 0.3))


def plate_medieval_inset():
    """Hall with the framed Agincourt picture (no hero; the hero animates on the actor layer)."""
    import styleframes
    cv = medieval_back()
    ix0, iy0, iw, ih = 860, 260, 940, 540
    cv.soft([("rrect", ix0 + 18, iy0 + 26, ix0 + iw + 18, iy0 + ih + 26, 16)], "#000000", blur=18, alpha=0.6)
    cv.paint([("rrect", ix0 - 22, iy0 - 22, ix0 + iw + 22, iy0 + ih + 22, 18)], "#E9D9B4", None, outline=5, flat=True)
    S = cv.S
    cv.img[iy0 * S:(iy0 + ih) * S, ix0 * S:(ix0 + iw) * S] = styleframes.agincourt_inset(iw, ih)
    return _done(cv, HALL_LIGHT, bloom=(0.82, 24, 0.3))


def plate_battlefield():
    """Wide muddy field: heavy knights trudging (left), English archers in light kit with longbows (right)."""
    from rig import person
    cv = Canvas(seed=33)
    r = random.Random(33)
    L = Light(key_dir=(-0.3, -0.95), key_col="#E8E0C8", shadow_col="#2E2A3A", rim_dir=(0.8, -0.2), rim_col="#F0E6C8",
              rim_k=0.5)
    cv.vgrad([(0, "#5E6470"), (0.42, "#A8A49A"), (0.43, "#5A4632"), (1, "#3A2A1C")])
    for i in range(30):   # arrow volley in the sky
        x, y = 300 + i * 48 + r.uniform(-20, 20), 60 + (i % 5) * 40
        cv.flat([("line", [(x, y), (x - 40, y + 18)], 3)], "#2A2620")
    for i in range(18):   # furrows
        y = 470 + i * 34
        cv.flat([("line", [(0, y), (640, y + 14), (1280, y - 6), (1920, y + 10)], 4)], "#4A3826")
    for (px, py, pr) in ((300, 980, 220), (900, 860, 180), (1500, 940, 260), (700, 600, 120)):
        cv.paint([("ellipse", px, py, pr, pr * 0.2)], "#7C8794", None, outline=3, flat=True)
    # archers: line on the right, light kit, longbows, red-cross banners
    for i in range(14):
        x = 1240 + i * 48
        y = 520 + (i % 2) * 14
        person(cv, L, x, y, 0.32, "hero", scarf=False, outfit=dict(top="#8A7A5A", legs="#5A4A3A"), facing=-1,
               pose=dict(armL=(-90, 0), armR=(-80, 20)), shadow=False)
        cv.flat([("line", [(x - 40, y - 140), (x - 52, y - 100), (x - 40, y - 60)], 3)], "#3A2614")
    for bx in (1300, 1700):
        cv.flat([("line", [(bx, 520), (bx, 330)], 5)], "#3A3630")
        cv.paint([("rrect", bx, 330, bx + 90, 390, 3)], "#EDE6DA", None, outline=3, flat=True)
        cv.flat([("rrect", bx + 39, 330, bx + 51, 390, 0), ("rrect", bx, 354, bx + 90, 366, 0)], "#C0392B")
    # heavy knights, visors down, sinking in mud
    for (x, kk) in sorted(((180, 0.95), (420, 1.1), (660, 0.9), (880, 1.0), (330, 0.7), (560, 0.65)), key=lambda p: p[1]):
        y = 980 - (1.1 - kk) * 420
        J = person(cv, L, x, y, kk, "hero", expr="exhausted", armour="full", scarf=False, facing=1, shadow=False,
                   pose=dict(lean=22, head=12, armL=(-20, 30), armR=(30, 20), legL=(-20, 20), legR=(14, 6)))
        hx, hy = J["head"]
        cv.paint([("ellipse", hx, hy + 6 * kk, 46 * kk, 44 * kk)], "#9AA4B2", L, outline=4 * kk)
        cv.flat([("rrect", hx - 30 * kk, hy - 6 * kk, hx + 34 * kk, hy + 2 * kk, 3 * kk)], "#1B1420")
        top = (x + 40 * kk, y - 330 * kk)
        cv.paint([("capsule", (x + 40 * kk, y - 80 * kk), top, 4 * kk, 4 * kk)], "#6A4A2A", L, outline=2.5)
        cv.paint([("poly", [top, (top[0] + 90 * kk, top[1] + 18 * kk), (top[0], top[1] + 40 * kk)])], "#2A5EA0", L,
                 outline=3)
        cv.paint([("ellipse", x, y - 14 * kk, 130 * kk, 28 * kk)], "#4A3624", L, outline=0, tex=0.25, rim=0)
    cv.lightmap("#C8C0B0", [(960, 0, 1500, "#FFF0D0", 0.3)])
    return cv.finish(grain=0.0, vignette=0.0)


# ================================================================ storage room with coffin crates (S22-S23)
STORE_LIGHT = ("#3A4268", [(900, 560, 520, "#FFD79A", 0.9)])


def plate_storage():
    cv = Canvas(seed=21)
    r = random.Random(21)
    L = L_room(key=(-0.8, -0.3), key_col="#FFD8A0", rim_col="#5A7AD0")
    cv.vgrad([(0, "#1E2030"), (1, "#16182A")])
    for x in range(0, 1920, 120):
        cv.flat([("line", [(x, 0), (x, 760)], 2)], "#262838")
    for sx in (40, 1500):   # stacked crates in the dark
        for i in range(3):
            for j in range(2):
                x, y = sx + j * 190, 760 - (i + 1) * 150
                cv.paint([("rrect", x, y, x + 180, y + 146, 4)], r.choice(["#5A4A36", "#4E4030", "#665440"]), L,
                         outline=4, tex=0.15)
                cv.flat([("line", [(x + 8, y + 8), (x + 172, y + 138)], 4), ("line", [(x + 172, y + 8), (x + 8, y + 138)],
                                                                                  4)], "#3A2E22")
    floor_tiles(cv, 760, col="#2A2A34", line="#222230")
    for cx in (620, 1260):   # two wooden coffin crates (anthropoid shape), lids leaning
        cv.paint([("poly", [(cx - 110, 900), (cx - 140, 560), (cx - 90, 420), (cx + 90, 420), (cx + 140, 560),
                            (cx + 110, 900)])], "#7A5A36", L, outline=5, tex=0.15)
        cv.paint([("rrect", cx - 120, 600, cx + 120, 630, 4)], "#5A3E24", L, outline=3)
        cv.paint([("rrect", cx - 80, 450, cx + 80, 474, 4)], "#C8A060", L, outline=3)
        ctext(cv, "FRAGILE", cx, 760, 30, "#3A2414")
    return _done(cv, STORE_LIGHT, bloom=None)


# ================================================================ staff corridor with bookcase (S24, S47)
CORR_LIGHT = ("#6A7090", [(700, 300, 700, "#FFE0B0", 0.45)])


def plate_corridor(dark_end=True):
    cv = Canvas(seed=22)
    r = random.Random(22)
    L = L_room(key=(-0.6, -0.7), key_col="#FFE0B8", rim_col="#8AA8E0")
    cv.vgrad([(0, "#4A4A5E"), (1, "#3A3A4C")])
    # one-point corridor: walls converge to a dark doorway at the end
    cv.paint([("poly", [(0, 0), (760, 330), (760, 720), (0, 1080)])], "#6A6478", L, outline=4, tex=0.06)
    cv.paint([("poly", [(1920, 0), (1160, 330), (1160, 720), (1920, 1080)])], "#5E5A6C", L, outline=4, tex=0.06)
    cv.paint([("poly", [(0, 0), (1920, 0), (1160, 330), (760, 330)])], "#3A3848", None, outline=3, flat=True)
    cv.paint([("poly", [(0, 1080), (1920, 1080), (1160, 720), (760, 720)])], "#5A4E46", L, outline=3, tex=0.06)
    cv.paint([("rrect", 760, 330, 1160, 720, 0)], "#0A0A12" if dark_end else "#3A3A4A", None, outline=4, flat=True)
    for i in range(1, 6):   # ceiling lights receding
        t = i / 6
        x0, x1 = 760 * t, 1920 - 760 * t
        y = 330 * t
        cv.paint([("rrect", 960 - (x1 - x0) * 0.08, y - 6, 960 + (x1 - x0) * 0.08, y + 6, 4)], "#F2F0E8", None,
                 outline=2, flat=True)
    # tall bookcase on the right wall (perspective)
    cv.paint([("poly", [(1500, 140), (1880, 20), (1880, 1000), (1500, 860)])], "#6A4A2C", L, outline=5, tex=0.1)
    for i in range(6):
        ya, yb = 140 + i * 120, 20 + i * 165
        cv.flat([("line", [(1500, ya), (1880, yb)], 6)], "#4A321E")
        for j in range(6):
            fx = 1520 + j * 58
            fy = ya + (yb - ya) * (fx - 1500) / 380
            cv.paint([("rrect", fx, fy - 90 + j * 2, fx + 44, fy - 4, 3)], r.choice(["#B8956A", "#8A9AA8", "#C8A878",
                                                                                     "#A06A4A"]), L, outline=2)
    return _done(cv, CORR_LIGHT, bloom=None)


# ================================================================ inside the air vent (S26)
VENT_LIGHT = ("#3A3E50", [(960, 560, 500, "#FFE0A0", 0.8)])


def plate_vent():
    cv = Canvas(seed=23)
    L = L_room(key=(0, -1), key_col="#E8ECF4", rim_col="#8AA8E0")
    cv.vgrad([(0, "#2A2E3A"), (1, "#20242E")])
    for k, col in ((1.0, "#8E96A6"), (0.72, "#7A8292"), (0.5, "#6A7282"), (0.34, "#5A6272"), (0.22, "#4A5262")):
        w, h = 1000 * k, 620 * k
        cv.paint([("rrect", 960 - w, 540 - h, 960 + w, 540 + h, 10 * k), ("rrect", 960 - w * 0.9, 540 - h * 0.86,
                                                                          960 + w * 0.9, 540 + h * 0.86, 8 * k, "sub")],
                 col, L, outline=4, tex=0.06, rim=0)
    cv.paint([("rrect", 960 - 200, 540 - 120, 960 + 200, 540 + 120, 4)], "#0A0C12", None, outline=3, flat=True)
    return _done(cv, VENT_LIGHT, bloom=None)


# ================================================================ galleries at night (S35, S36, S51)
NIGHT_LIGHT = ("#4A5480", [(400, 300, 500, "#6A8AE0", 0.4), (1500, 300, 500, "#6A8AE0", 0.3)])


def plate_gallery_night(upper=False):
    cv = Canvas(seed=24)
    r = random.Random(24)
    L = L_room(key=(-0.3, -0.9), key_col="#C8D8FF", rim_col="#6A8AE0")
    cv.vgrad([(0, "#1E2236"), (1, "#262A40")])
    for x in range(160, 1920, 420):   # tall windows with moonlight
        cv.paint([("rrect", x, 80, x + 180, 520, 80)], "#2A3A64", L, outline=4)
        cv.soft([("rrect", x + 10, 90, x + 170, 510, 70)], "#6A8AD0", blur=24, alpha=0.4, add=True)
    floor_tiles(cv, 700, col="#3A3A4E", line="#30304A")
    # glass cases: dinosaur skull, amphora, Roman coins
    for i, (cx, kind) in enumerate(((330, "skull"), (960, "amphora"), (1580, "coins"))):
        cv.paint([("rrect", cx - 160, 640, cx + 160, 760, 6)], "#2E2A36", L, outline=4)
        if kind == "skull":
            cv.paint([("poly", [(cx - 120, 600), (cx - 60, 480), (cx + 80, 470), (cx + 130, 560), (cx + 60, 620),
                                (cx - 110, 630)])], "#C8BCA0", L, outline=4, tex=0.1)
            for tx in range(-90, 60, 22):
                cv.flat([("poly", [(cx + tx, 612), (cx + tx + 8, 640), (cx + tx + 16, 612)])], "#E8E0CC")
            cv.flat([("ellipse", cx + 30, 520, 22, 16)], "#2A2430")
        elif kind == "amphora":
            cv.paint([("ellipse", cx, 540, 70, 100), ("rrect", cx - 24, 410, cx + 24, 460, 6)], "#B8643A", L, outline=4,
                     tex=0.1)
            cv.flat([("line", [(cx - 60, 530), (cx + 60, 530)], 6)], "#2A1E1A")
        else:
            for j in range(12):
                cv.paint([("ellipse", cx - 110 + (j % 6) * 44, 580 + (j // 6) * 44, 16, 16)], "#C9A24A", L, outline=2)
        cv.paint([("rrect", cx - 170, 380, cx + 170, 640, 4), ("rrect", cx - 164, 386, cx + 164, 634, 4, "sub")],
                 "#CFE8FF", None, outline=0, flat=True, alpha=0.5)
        cv.flat([("rrect", cx - 170, 380, cx + 170, 640, 4)], "#9FD0FF", alpha=0.08)
    return _done(cv, NIGHT_LIGHT, bloom=None)


# ================================================================ glass-dome roof at dawn (S53-S59), from the approved style frame
ROOF_LIGHT = ("#A4A8BE", [(1500, 560, 800, "#FFC8A0", 0.3)])
ROOF_FIRE = ("#A4A8BE", [(330, 820, 620, "#FF9A40", 1.0), (1500, 560, 800, "#FFC8A0", 0.3)])
L_ROOF = Light(key_dir=(0.6, -0.5), key_col="#FFC49A", shadow_col="#2A2E58", rim_dir=(0.8, -0.4), rim_col="#FFB0A0",
               rim_k=0.8)


def roof_back():
    cv = Canvas(seed=56)
    r = random.Random(56)
    cv.vgrad([(0, "#3E4660"), (0.35, "#7A7C92"), (0.5, "#C89A9A"), (0.56, "#F0B48A"), (0.62, "#8A7C8C")], 0, 700)
    cv.soft([("ellipse", 1500, 600, 300, 60)], "#FFD9A0", blur=60, alpha=0.6, add=True)
    # distant city, 3 layers of haze
    for li, (base, col, hz) in enumerate(((520, "#6A6478", 0.5), (575, "#4E4A5E", 0.3), (630, "#36344A", 0.1))):
        x = -40
        while x < 1960:
            bw = r.randint(60, 160)
            bh = r.randint(40, 170) * (1 + li * 0.3)
            cv.flat([("rrect", x, base - bh, x + bw, 720, 3)], col)
            if li == 2:
                for wy in range(int(base - bh + 14), 700, 26):
                    for wx in range(x + 10, x + bw - 10, 22):
                        if r.random() < 0.15:
                            cv.flat([("rrect", wx, wy, wx + 8, wy + 12, 1)], "#FFC87A", alpha=0.7)
            x += bw + r.randint(4, 30)
        cv.haze("#9A8AA0", hz * 0.4, 0, 700)
    L = Light(key_dir=(0.6, -0.5), key_col="#FFC49A", shadow_col="#2A2E58", rim_dir=(0.8, -0.4), rim_col="#FFB0A0",
              rim_k=0.8)
    # glass dome on a drum (right)
    dx, dy, dr = 1430, 560, 360
    cv.paint([("rrect", dx - dr - 30, dy, dx + dr + 30, 720, 6)], "#C8BEB0", L, outline=4, tex=0.06)
    for i in range(-5, 6):
        cv.flat([("rrect", dx + i * 64 - 10, dy + 20, dx + i * 64 + 10, 710, 4)], "#A8A090")
    cv.paint([("ellipse", dx, dy, dr, dr * 0.92), ("rrect", dx - dr - 10, dy, dx + dr + 10, dy + 400, 0, "sub")],
             "#6E8AA8", L, outline=5, alpha=0.95)
    cv.soft([("ellipse", dx - 120, dy - 200, 130, 80)], "#FFE2C8", blur=30, alpha=0.4, add=True)
    for a in range(-80, 81, 16):
        rad = math.radians(a)
        pts = [(dx + math.sin(rad) * dr * math.sin(math.radians(t)), dy - dr * 0.92 * math.cos(math.radians(t)) * 1)
               for t in range(0, 91, 5)]
        pts = [(dx + math.sin(rad) * dr * math.sin(math.radians(t)), dy - dr * 0.92 * math.cos(math.radians(t)))
               for t in range(0, 91, 5)]
        cv.flat([("line", pts, 4)], "#2A3040")
    for t in (20, 40, 60, 75):
        yy = dy - dr * 0.92 * math.cos(math.radians(t))
        hw = dr * math.sin(math.radians(t))
        cv.flat([("line", [(dx - hw + 4, yy), (dx + hw - 4, yy)], 4)], "#2A3040")
    cv.paint([("ellipse", dx, dy - dr * 0.92, 30, 18)], "#3A3E50", L, outline=4)
    # roof deck + parapet
    cv.paint([("rrect", -20, 700, 1940, 760, 0)], "#B8AEA6", L, outline=4, tex=0.08)
    for x in range(0, 1920, 64):
        cv.flat([("rrect", x + 6, 712, x + 34, 750, 4)], "#9A908A")
    cv.paint([("poly", [(-20, 760), (1940, 760), (1940, 1100), (-20, 1100)])], "#6E6A72", L, outline=3, tex=0.1)
    for i in range(-12, 26):
        cv.flat([("line", [(960 + i * 60, 760), (960 + i * 200, 1080)], 2)], "#5E5A64")
    return cv


def plate_roof(fire=False):
    return _done(roof_back(), ROOF_FIRE if fire else ROOF_LIGHT, bloom=(0.85, 30, 0.3))


# ================================================================ Aztec gallery (S39-S41)
AZTEC_LIGHT = ("#4E5480", [(960, 520, 520, "#FFD08A", 0.7)])


def plate_aztec():
    cv = Canvas(seed=25)
    r = random.Random(25)
    L = L_room(key=(0.3, -0.9), key_col="#FFE0A8", rim_col="#5A8AD0")
    cv.vgrad([(0, "#3A2A2E"), (1, "#2E2226")])
    for y in range(40, 700, 110):   # stepped-fret frieze bands in terracotta / turquoise
        cv.flat([("rrect", 0, y, 1920, y + 18, 0)], "#7A3A2A")
        for x in range(0, 1920, 120):
            cv.flat([("line", [(x, y + 18), (x, y + 60), (x + 60, y + 60), (x + 60, y + 36), (x + 30, y + 36)], 8)],
                    "#2A8A8A" if (x // 120) % 2 else "#B8643A")
    cv.paint([("ellipse", 300, 360, 200, 200)], "#8E8476", L, outline=6, tex=0.12)   # sun-stone style disc
    for rr in (160, 110, 60):
        cv.flat([("ellipse", 300, 360, rr, rr), ("ellipse", 300, 360, rr - 10, rr - 10, "sub")], "#5E5850")
    for i in range(16):
        a = i / 16 * 2 * math.pi
        cv.flat([("poly", [(300 + math.cos(a) * 170, 360 + math.sin(a) * 170), (300 + math.cos(a + 0.12) * 196,
                                                                              360 + math.sin(a + 0.12) * 196),
                           (300 + math.cos(a - 0.12) * 196, 360 + math.sin(a - 0.12) * 196)])], "#5E5850")
    floor_tiles(cv, 760, col="#3A2E30", line="#30262A")
    # plinth + glass case for the blade (centre) and a wall label
    cv.paint([("rrect", 780, 640, 1140, 900, 8)], "#2A2228", L, outline=5)
    cv.paint([("rrect", 790, 380, 1130, 640, 4), ("rrect", 796, 386, 1124, 634, 4, "sub")], "#CFE8FF", None,
             outline=0, flat=True, alpha=0.55)
    cv.flat([("rrect", 790, 380, 1130, 640, 4)], "#9FD0FF", alpha=0.08)
    cv.paint([("rrect", 1300, 420, 1560, 560, 6)], "#E8E0CC", L, outline=4)
    for i in range(4):
        cv.flat([("rrect", 1326, 450 + i * 26, 1326 + r.randint(120, 200), 460 + i * 26, 3)], "#6A5E50")
    return _done(cv, AZTEC_LIGHT, bloom=None)


def obsidian_blade(cv, L, x, y, s=1.0, glint=0.0):
    """Leaf-shaped obsidian blade on a small stand, point to the right."""
    cv.paint([("rrect", x - 70 * s, y + 10 * s, x + 70 * s, y + 30 * s, 6 * s)], "#5A4A3A", L, outline=4 * s)
    cv.paint([("poly", [(x - 110 * s, y), (x - 40 * s, y - 34 * s), (x + 90 * s, y - 20 * s), (x + 150 * s, y - 6 * s),
                        (x + 90 * s, y + 6 * s), (x - 40 * s, y + 10 * s)])], "#14121C", L, outline=4 * s)
    cv.paint([("rrect", x - 170 * s, y - 14 * s, x - 100 * s, y + 8 * s, 6 * s)], "#7A5A3A", L, outline=4 * s)
    cv.flat([("line", [(x - 30 * s, y - 24 * s), (x + 120 * s, y - 10 * s)], 3 * s)], "#6A7AA8", alpha=0.7)
    if glint > 0:
        gx = x - 40 * s + 170 * s * glint
        cv.soft([("ellipse", gx, y - 16 * s, 30 * s, 8 * s)], "#FFFFFF", blur=6 * s, alpha=0.9, add=True)


# ================================================================ staff kitchen (S47)
KITCHEN_LIGHT = ("#6A7090", [(960, 300, 800, "#FFE8C0", 0.45)])


def plate_kitchen():
    cv = Canvas(seed=26)
    L = L_room(key=(-0.5, -0.8), key_col="#FFE8C8", rim_col="#8AA8E0")
    cv.vgrad([(0, "#5A6A6E"), (1, "#4A585C")])
    for x in range(0, 1920, 100):
        for y in range(300, 700, 100):
            cv.paint([("rrect", x + 3, y + 3, x + 97, y + 97, 4)], "#D8E2DC", L, outline=2, tex=0.03, rim=0)
    cv.paint([("rrect", 120, 60, 1100, 300, 8)], "#7A8E8A", L, outline=5, tex=0.06)   # wall cupboards
    for x in (120, 450, 780):
        cv.paint([("rrect", x + 10, 70, x + 320, 290, 6)], "#8AA09C", L, outline=4)
        cv.paint([("rrect", x + 290, 160, x + 302, 210, 4)], "#C0C6D0", L, outline=2)
    cv.paint([("rrect", 0, 680, 1920, 720, 4)], "#B8AEA0", L, outline=5)   # worktop
    cv.paint([("rrect", 0, 720, 1920, 1080, 0)], "#6A7E7A", L, outline=4, tex=0.05)
    for x in range(0, 1920, 320):
        cv.paint([("rrect", x + 10, 740, x + 310, 1070, 6)], "#7A8E8A", L, outline=4)
    cv.paint([("rrect", 1400, 120, 1700, 560, 8)], "#4A4E58", L, outline=5)   # kitchen door with porthole
    cv.paint([("ellipse", 1550, 280, 80, 80)], "#26324E", None, outline=5, flat=True)
    return _done(cv, KITCHEN_LIGHT, bloom=None)


def jar(cv, L, x, y, s=1.0, label="#D7263D"):
    cv.paint([("rrect", x - 40 * s, y - 120 * s, x + 40 * s, y, 14 * s)], "#B8783A", L, outline=4 * s)
    cv.paint([("rrect", x - 44 * s, y - 140 * s, x + 44 * s, y - 114 * s, 6 * s)], label, L, outline=4 * s)
    cv.flat([("rrect", x - 40 * s, y - 84 * s, x + 40 * s, y - 40 * s, 0)], "#F2E6C8")


# ================================================================ staff stairwell (S54)
WELL_LIGHT = ("#5A6080", [(960, 200, 700, "#C8D8FF", 0.4)])


def plate_stairwell():
    cv = Canvas(seed=27)
    L = L_room(key=(0, -1), key_col="#E0E8FF", rim_col="#8AA8E0")
    cv.vgrad([(0, "#3A3E50"), (1, "#22242E")])
    for i in range(7):   # switchback flights receding downward, seen from above
        y = 140 + i * 130
        w = 1500 - i * 140
        x0 = 960 - w / 2
        cv.paint([("rrect", x0, y, x0 + w, y + 110, 6)], "#8E8A86" if i % 2 else "#7E7A76", L, outline=4, tex=0.06)
        for j in range(8):
            cv.flat([("line", [(x0 + j * w / 8, y), (x0 + j * w / 8, y + 110)], 3)], "#5E5A56")
        cv.paint([("rrect", x0 - 20, y - 14, x0 + w + 20, y, 4)], "#C0392B", L, outline=3)   # handrail
    cv.haze("#1A1C26", 0.25, 600, 1080)
    return _done(cv, WELL_LIGHT, bloom=None)


# ================================================================ aerial: city at dawn, smoke column far away (S57, S59, S60)
AIR_LIGHT = ("#B0B0C4", [(1500, 700, 900, "#FFC8A0", 0.35)])


def museum_far(cv, L):
    # the museum with its glass dome, centre
    cv.paint([("rrect", 760, 700, 1160, 900, 4)], "#C8BEB0", L, outline=4, tex=0.06)
    for i in range(8):
        cv.flat([("rrect", 780 + i * 48, 730, 800 + i * 48, 890, 2)], "#A8A090")
    cv.paint([("ellipse", 960, 700, 150, 120), ("rrect", 790, 700, 1130, 830, 0, "sub")], "#6E8AA8", L, outline=4)
    for a in range(-80, 81, 20):
        rad = math.radians(a)
        cv.flat([("line", [(960 + math.sin(rad) * 150 * math.sin(math.radians(t)), 700 - 120 * math.cos(math.radians(t)))
                           for t in range(0, 91, 10)], 2)], "#2A3040")


def plate_aerial():
    cv = Canvas(seed=28)
    r = random.Random(28)
    L = L_room(key=(0.6, -0.5), key_col="#FFC49A", rim_col="#FFB0A0")
    cv.vgrad([(0, "#4A5270"), (0.4, "#8A88A0"), (0.55, "#E0A890"), (0.6, "#7A7088"), (1, "#3A3446")])
    for li, (base, col, n) in enumerate(((620, "#7A7488", 40), (720, "#5E5A70", 30), (980, "#46425A", 22))):
        x = -60
        while x < 1980:
            bw, bh = r.randint(60, 140) * (1 + li * 0.4), r.randint(60, 220) * (1 + li * 0.5)
            cv.flat([("rrect", x, base - bh, x + bw, 1100, 3)], col)
            x += bw + r.randint(4, 30)
        cv.haze("#9A8AA0", 0.12, 0, 1080)
        if li == 1:
            museum_far(cv, L)
    return _done(cv, AIR_LIGHT, bloom=(0.85, 30, 0.3))


# ================================================================ helicopter interior (S58, S59, S61)
HELI_LIGHT = ("#9098B0", [(1400, 300, 900, "#FFD8B0", 0.45)])


def plate_heli_interior():
    cv = Canvas(seed=29)
    L = L_room(key=(0.6, -0.6), key_col="#FFD8B0", rim_col="#8AA8E0")
    cv.vgrad([(0, "#3A4048"), (1, "#2A2E36")])
    cv.paint([("rrect", 1100, 120, 1800, 640, 120)], "#1A1E26", L, outline=8)   # big side window
    cv.vgrad([(0, "#7A88A8"), (0.6, "#E8B090"), (1, "#6A6478")], 140, 620)
    cv.paint([("rrect", -40, -40, 1960, 1120, 0), ("rrect", 1120, 140, 1780, 620, 110, "sub")], "#4A525E", L,
             outline=8, tex=0.06, size_hint=300)
    for x in range(80, 1000, 160):   # quilted wall + seats
        cv.flat([("line", [(x, 0), (x, 700)], 3)], "#3A424E")
    cv.paint([("rrect", 60, 640, 1060, 760, 20)], "#6A2A2A", L, outline=6, tex=0.1)
    cv.paint([("rrect", 60, 420, 1060, 650, 20)], "#7A3434", L, outline=6, tex=0.1)
    cv.paint([("rrect", -20, 760, 1940, 1100, 0)], "#2A2E34", L, outline=5)
    return _done(cv, HELI_LIGHT, bloom=None)


def helicopter(cv, L, x, y, s=1.0, t=0.0, col="#C0392B"):
    """Side-view rescue helicopter, nose right; rotor blur animated by t."""
    cv.paint([("capsule", (x - 260 * s, y - 30 * s), (x - 60 * s, y - 20 * s), 22 * s, 30 * s)], col, L,
             outline=5 * s)   # tail boom
    cv.paint([("poly", [(x - 300 * s, y - 90 * s), (x - 250 * s, y - 30 * s), (x - 280 * s, y - 30 * s)])], col, L,
             outline=5 * s)
    cv.paint([("ellipse", x + 40 * s, y, 140 * s, 80 * s)], col, L, outline=6 * s)
    cv.paint([("ellipse", x + 110 * s, y - 20 * s, 60 * s, 44 * s)], "#9FD0FF", L, outline=4 * s)
    cv.paint([("rrect", x - 40 * s, y - 40 * s, x + 30 * s, y + 30 * s, 8 * s)], "#26324E", None, outline=4 * s,
             flat=True)
    cv.flat([("line", [(x - 60 * s, y + 96 * s), (x + 140 * s, y + 96 * s)], 8 * s),
             ("line", [(x - 20 * s, y + 70 * s), (x - 30 * s, y + 96 * s)], 6 * s),
             ("line", [(x + 100 * s, y + 70 * s), (x + 110 * s, y + 96 * s)], 6 * s)], "#2A2E36")
    cv.paint([("rrect", x + 20 * s, y - 100 * s, x + 60 * s, y - 76 * s, 6 * s)], "#3A3E48", L, outline=4 * s)
    w = 300 * s * (0.6 + 0.4 * abs(math.sin(t * 40)))
    cv.soft([("ellipse", x + 40 * s, y - 104 * s, w, 10 * s)], "#2A2E36", blur=4 * s, alpha=0.8)
    cv.soft([("ellipse", x - 280 * s, y - 50 * s, 40 * s, 40 * s)], "#2A2E36", blur=6 * s, alpha=0.6)
