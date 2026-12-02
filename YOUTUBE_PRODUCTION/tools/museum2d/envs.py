"""Environment plates (lit backgrounds without the animated actors). Each returns a PIL RGB 1920x1080 image.
Lights are module constants so actor layers use the same light (anim.lightmap_array)."""
import math
import random

from PIL import Image, ImageFilter

from gfx import Canvas, Light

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
