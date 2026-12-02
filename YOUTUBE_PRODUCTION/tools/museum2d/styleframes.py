"""Gate 1 style frames for 'Zombie Outbreak: 30 Days Locked Inside a History Museum' (S1E1).

Usage: python3 styleframes.py OUT_DIR [S02 S20 S31 S56]
HUD values, day and on-screen text are read from museum_scenes.json (never hard-coded).
"""
import json
import math
import os
import random
import sys
import time

from gfx import Canvas, Light
from hud import Overlay
from props import (beam, ctext, fire, flashlight, halberd, reach_hand, rope_post, smoke, velvet_rope, zombie_back)
from rig import person

HERE = os.path.dirname(os.path.abspath(__file__))
JSON = os.path.join(HERE, "../../01_PROJECTS/zombie_museum_s1e1/museum_scenes.json")
SCENES = {s["id"]: s for s in json.load(open(JSON))["scenes"]}


def overlay_for(sid, extra=None):
    s = SCENES[sid]
    ov = Overlay()
    if s.get("hud"):
        ov.hud(s.get("day"), s["hud"])
    if extra:
        extra(ov, s)
    return ov


# ==================================================================== S02: grand staircase
def s02():
    cv = Canvas(seed=2)
    r = random.Random(2)
    cv.vgrad([(0, "#1C1A30"), (0.55, "#3A3452"), (1, "#2A2A3A")])
    Lb = Light(key_dir=(-0.5, -0.85), key_col="#FFD39A", shadow_col="#2A2E58", rim_dir=(0.7, -0.4), rim_col="#9FE8FF",
               rim_k=0.5)
    # far layer: upper gallery arches with moonlit windows
    for i, ax in enumerate((210, 590, 960, 1330, 1710)):
        w = 150 if i != 2 else 200
        cv.paint([("rrect", ax - w - 26, 40, ax + w + 26, 640, 10), ("ellipse", ax, 150, w + 26, 150)], "#C9BFB0", Lb,
                 outline=3, tex=0.05)
        cv.paint([("rrect", ax - w, 160, ax + w, 640, 4), ("ellipse", ax, 160, w, 130)], "#22325A", None, outline=3,
                 flat=True)
        cv.soft([("rrect", ax - w + 10, 100, ax + w - 10, 640, 4)], "#5C7FB8", blur=30, alpha=0.35, add=True)
        for gx in range(-2, 3):   # window mullions
            cv.flat([("line", [(ax + gx * w / 2.5, 60), (ax + gx * w / 2.5, 640)], 4)], "#1A2340")
        for gy in (300, 440):
            cv.flat([("line", [(ax - w, gy), (ax + w, gy)], 4)], "#1A2340")
    # banners in front of windows
    for bx, col in ((210, "#B0233A"), (590, "#1F6E78"), (1330, "#1F6E78"), (1710, "#B0233A")):
        cv.paint([("poly", [(bx - 70, 150), (bx + 70, 150), (bx + 70, 520), (bx, 570), (bx - 70, 520)])], col, Lb,
                 outline=4, tex=0.08)
        cv.paint([("ellipse", bx, 300, 34, 34)], "#D9AE4A", Lb, outline=3)
        cv.flat([("poly", [(bx - 14, 300), (bx, 276), (bx + 14, 300), (bx, 324)])], "#7A2A1E")
        cv.paint([("rrect", bx - 84, 140, bx + 84, 156, 6)], "#5A3A22", Lb, outline=3)
    # columns
    for cx in (400, 775, 1145, 1520):
        cv.paint([("rrect", cx - 40, 60, cx + 40, 640, 6)], "#DCD3C4", Lb, outline=4, tex=0.06)
        for fx in (-20, 0, 20):
            cv.flat([("line", [(cx + fx, 80), (cx + fx, 620)], 3)], "#B8AE9E")
        cv.paint([("rrect", cx - 56, 40, cx + 56, 76, 6)], "#E8E0D2", Lb, outline=4)
    cv.haze("#3A3A5A", 0.28, 0, 660)
    # landing
    cv.paint([("rrect", -20, 600, 1940, 690, 0)], "#E3DACB", Lb, outline=4, tex=0.08)
    for vx in range(0, 1920, 160):
        cv.flat([("line", [(vx, 612), (vx + 90, 660), (vx + 140, 682)], 2)], "#C2B6A4")
    # staircase toward camera: steps widen, carpet runner in the middle
    y = 690
    steps = []
    for i in range(9):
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
    # balustrades on both sides of the stair
    for s in (-1, 1):
        x0, x1 = 960 + s * 620, 960 + s * 1700
        cv.paint([("poly", [(x0, 600), (x0 + s * 40, 600), (x1 + s * 40, 1080), (x1, 1080)])], "#D6CCBC", Lb, outline=4,
                 tex=0.05)
    # hero at the top, behind the rope
    Lh = Light(key_dir=(-0.55, -0.8), key_col="#FFC36A", shadow_col="#2A3470", rim_dir=(0.75, -0.3),
               rim_col="#8CF0C8", rim_k=1.0)
    person(cv, Lh, 960, 640, 1.08, "hero", expr="fear", armour="full", sweat=True,
           pose=dict(lean=-4, armL=(-24, 150), armR=(24, -150), legL=(-12, 4), legR=(10, -2), look=(0, 1)))
    # rope posts + wobbling velvet rope at the landing edge
    for px in (560, 1360):
        rope_post(cv, Lb, px, 686, 1.0)
    velvet_rope(cv, Lb, (560, 590), (1360, 590), 55, wobble=6)
    # crowd of zombies climbing (back views), small far -> large near
    Lz = Light(key_dir=(-0.4, -0.9), key_col="#BFD8C0", shadow_col="#1E2A3A", rim_dir=(0, -1), rim_col="#FFC36A",
               rim_k=0.9)
    rows = [(760, 0.42, 9, 520), (830, 0.55, 8, 680), (920, 0.72, 7, 860), (1040, 0.95, 5, 1040), (1180, 1.25, 4, 1250)]
    for ri, (ry, kk, n, spread) in enumerate(rows):
        xs = [960 - spread + (2 * spread) * (j + 0.5) / n + r.uniform(-30, 30) for j in range(n)]
        tops = ["#5E6A58", "#6B5A72", "#4F5F78", "#7A6248", "#5A6E6A", "#6E4E4E"]
        for j, zx in enumerate(xs):
            zombie_back(cv, Lz, zx, ry + r.uniform(-12, 12), kk, top=r.choice(tops), seed=ri * 10 + j)
    # two in the crowd turned toward camera (pale glowing eyes visible)
    person(cv, Lz, 330, 1000, 0.8, "zombie", outfit="#6B5A72", facing=1,
           pose=dict(lean=8, armL=(105, -10), armR=(118, 10), head=-6), shadow=False)
    person(cv, Lz, 1650, 1010, 0.82, "zombie", outfit="#4F5F78", facing=-1,
           pose=dict(lean=-8, armL=(-118, -10), armR=(-105, 10), head=6), shadow=False)
    # light: warm pool on the hero from the chandelier, cold green from the crowd
    cv.soft([("poly", [(700, 0), (1220, 0), (1300, 700), (620, 700)])], "#FFD9A0", blur=40, alpha=0.08, add=True)
    cv.particles("dust", 160, (560, 40, 1360, 700), seed=4, size=(1, 2.6), color="#FFE7B8", alpha=(0.2, 0.7))
    cv.lightmap("#7E8494", [(960, 420, 620, "#FFB866", 0.45), (960, 1080, 1100, "#3FD49A", 0.35),
                            (960, 0, 500, "#FFE0B0", 0.2)])
    cv.bloom(0.88, 26, 0.25)
    img = cv.finish(grain=0.04, vignette=0.42)

    def extra(ov, s):
        ov.text(s["onscreen"][0], 1550, 330, 190, fill=(0xFF, 0xF1, 0xD6), stroke=9)
    return overlay_for("S02", extra).onto(img)


# ==================================================================== S20: Egyptian gallery, storage door
def s20():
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
    for (ax, ay, a, ln) in ((dx1 + 50, 420, 70, 40), (dx1 + 56, 470, 95, 46), (dx1 + 50, 520, 120, 40),
                            (dx0 - 40, 430, -70, 30), (dx0 - 46, 470, -95, 36)):
        rad = math.radians(a)
        cv.flat([("line", [(ax, ay), (ax + math.sin(rad) * ln, ay - math.cos(rad) * ln)], 5)], "#E8E2D2")
    cv.particles("dust", 70, (dx0 - 20, dy0 - 30, dx1 + 20, dy0 + 160), seed=9, size=(1.2, 3), color="#D8C8A8",
                 alpha=(0.4, 0.9), blur=0.4)
    # hero creeping with torch, Okafor behind (bad knee: weight off his right leg, hand on knee)
    Lh = Light(key_dir=(0.8, -0.5), key_col="#FFD08A", shadow_col="#1A2250", rim_dir=(-0.7, -0.4), rim_col="#7FB4FF",
               rim_k=1.0)
    person(cv, Lh, 600, 960, 1.22, "okafor", expr="fear", facing=1,
           pose=dict(lean=12, head=-4, armL=(30, 40), armR=(60, -20), legL=(-14, 10), legR=(24, -38), look=(1, 0)))
    J = person(cv, Lh, 960, 985, 1.25, "hero", expr="fear", facing=1, sweat=True,
               pose=dict(lean=14, head=-6, armL=(-30, 60), armR=(70, 18), legL=(-22, 14), legR=(20, -10), look=(1, -0.3)))
    lens = flashlight(cv, Lh, J["haR"], 84, 1.25)
    beam(cv, lens, (1560, 560), 200, alpha=0.22)
    cv.lightmap("#5E6C9C", [(1560, 560, 460, "#FFC98A", 0.55), (lens[0], lens[1], 300, "#FFE2A8", 0.35),
                            (420, 480, 520, "#4A7AD0", 0.3), (960, 30, 700, "#6A8AE0", 0.25)], flicker=0.04)
    cv.bloom(0.9, 30, 0.25)
    img = cv.finish(grain=0.05, vignette=0.5)

    def extra(ov, s):
        ov.text(s["onscreen"][0], 700, 190, 120, fill=(0xFF, 0xF1, 0xD6), stroke=8)
    return overlay_for("S20", extra).onto(img)


# ==================================================================== S31: Agincourt inset (fact)
def agincourt_inset(w, h):
    cv = Canvas(W=w, H=h, seed=31)
    cv.vgrad([(0, "#6E7480"), (0.45, "#A8A49A"), (0.46, "#5A4632"), (1, "#3E2E20")])
    L = Light(key_dir=(-0.3, -0.95), key_col="#E8E0C8", shadow_col="#2E2A3A", rim_dir=(0.8, -0.2), rim_col="#F0E6C8",
              rim_k=0.5)
    # distant English line with longbows (right), silhouettes
    for i in range(9):
        x = w - 260 + i * 26
        y = h * 0.47
        cv.flat([("ellipse", x, y - 34, 7, 7), ("rrect", x - 5, y - 28, x + 5, y, 3)], "#3A3630")
        cv.flat([("line", [(x - 10, y - 50), (x - 18, y - 30), (x - 10, y - 8)], 2)], "#3A3630")
    for bx in (w - 230, w - 90):   # English banners: red cross on white
        cv.flat([("line", [(bx, h * 0.47), (bx, h * 0.47 - 110)], 3)], "#3A3630")
        cv.paint([("rrect", bx, h * 0.47 - 110, bx + 50, h * 0.47 - 76, 2)], "#EDE6DA", None, outline=2, flat=True)
        cv.flat([("rrect", bx + 21, h * 0.47 - 110, bx + 29, h * 0.47 - 76, 0), ("rrect", bx, h * 0.47 - 97, bx + 50,
                                                                                    h * 0.47 - 89, 0)], "#C0392B")
    for i in range(16):   # arrow volley
        x = 160 + i * 40
        y = 40 + (i % 4) * 20
        cv.flat([("line", [(x, y), (x - 26, y + 12)], 2)], "#2A2620")
    # mud furrows and puddles
    for i in range(12):
        y = h * 0.5 + i * 22
        cv.flat([("line", [(0, y), (w * 0.3, y + 10), (w * 0.6, y - 4), (w, y + 6)], 3)], "#4A3826")
    for (px, py, pr) in ((180, h - 80, 90), (520, h - 50, 120), (760, h * 0.62, 60)):
        cv.paint([("ellipse", px, py, pr, pr * 0.22)], "#7C8794", None, outline=2, flat=True)
    # exhausted knights trudging, sunk in the mud
    for (x, kk, ex) in ((150, 0.62, "exhausted"), (330, 0.7, "exhausted"), (520, 0.58, "wince"), (660, 0.5, "exhausted")):
        y = h * 0.92 - (0.7 - kk) * 120
        Jk = person(cv, L, x, y, kk, "hero", expr=ex, armour="full", scarf=False, facing=1, shadow=False,
                    pose=dict(lean=22, head=12, armL=(-20, 30), armR=(30, 20), legL=(-20, 20), legR=(14, 6)))
        hx, hy = Jk["head"]   # visor down: the knights stay anonymous, only a breathing slit
        cv.paint([("ellipse", hx, hy + 6 * kk, 46 * kk, 44 * kk)], "#9AA4B2", L, outline=4 * kk)
        cv.flat([("rrect", hx - 30 * kk, hy - 6 * kk, hx + 34 * kk, hy + 2 * kk, 3 * kk)], "#1B1420")
        for dy in (14, 24, 34):
            cv.flat([("line", [(hx + 6 * kk, hy + dy * kk), (hx + 26 * kk, hy + dy * kk)], 2.5 * kk)], "#3A3E48")
        top = (x + 40 * kk, y - 330 * kk)   # pennant
        cv.paint([("capsule", (x + 40 * kk, y - 80 * kk), top, 4 * kk, 4 * kk)], "#6A4A2A", L, outline=2.5)
        cv.paint([("poly", [top, (top[0] + 90 * kk, top[1] + 18 * kk), (top[0], top[1] + 40 * kk)])], "#2A5EA0", L,
                 outline=3)
        cv.flat([("ellipse", top[0] + 26 * kk, top[1] + 18 * kk, 7 * kk, 7 * kk)], "#E8C25A")
        cv.paint([("ellipse", x, y - 14 * kk, 120 * kk, 26 * kk)], "#4A3624", L, outline=0, tex=0.25, rim=0)
        for sx in (-1, 1):
            cv.flat([("ellipse", x + sx * 70 * kk, y - 30 * kk, 9 * kk, 6 * kk)], "#4A3624")
    cv.particles("streak", 220, (0, 0, w, h), seed=5, size=(2, 5), color="#C8D0DA", alpha=(0.2, 0.5), blur=0.3)
    cv.lightmap("#C8C0B0", [(w * 0.5, 0, w * 0.8, "#FFF0D0", 0.3)])
    return cv.img


def s31():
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
    # hero bent over, wheezing in full armour
    Lh = Light(key_dir=(-0.7, -0.6), key_col="#FFCB8A", shadow_col="#22285A", rim_dir=(0.8, -0.2), rim_col="#C9A6FF",
               rim_k=1.0)
    person(cv, Lh, 420, 940, 1.22, "hero", expr="exhausted", armour="full", sweat=True, facing=1,
           pose=dict(lean=34, head=-18, armL=(20, -40), armR=(40, -50), legL=(-14, 6), legR=(16, 4), look=(0.5, 0.6)))
    for i, (bx, by, br) in enumerate(((600, 470, 26), (650, 440, 20), (690, 418, 14))):
        cv.soft([("ellipse", bx, by, br, br * 0.8)], "#E8F0FF", blur=6, alpha=0.55 - i * 0.1)
    # inset card (parchment frame) with the illustration
    ix0, iy0, iw, ih = 860, 260, 940, 540
    cv.soft([("rrect", ix0 + 18, iy0 + 26, ix0 + iw + 18, iy0 + ih + 26, 16)], "#000000", blur=18, alpha=0.6)
    cv.paint([("rrect", ix0 - 22, iy0 - 22, ix0 + iw + 22, iy0 + ih + 22, 18)], "#E9D9B4", Lb, outline=5, tex=0.12,
             rim=0)
    S = cv.S
    cv.img[iy0 * S:(iy0 + ih) * S, ix0 * S:(ix0 + iw) * S] = agincourt_inset(iw, ih)
    cv.flat([("rrect", ix0 - 2, iy0 - 2, ix0 + iw + 2, iy0 + 2, 0), ("rrect", ix0 - 2, iy0 + ih - 2, ix0 + iw + 2,
                                                                         iy0 + ih + 2, 0)], "#1B1420")
    cv.flat([("rrect", ix0 - 2, iy0, ix0 + 2, iy0 + ih, 0), ("rrect", ix0 + iw - 2, iy0, ix0 + iw + 2, iy0 + ih, 0)],
            "#1B1420")
    cv.lightmap("#8A8AA8", [(420, 500, 640, "#FFB870", 0.6), (1300, 500, 800, "#FFF2D8", 0.35)])
    cv.bloom(0.82, 24, 0.3)
    img = cv.finish(grain=0.045, vignette=0.4)

    def extra(ov, s):
        ov.text(s["onscreen"][0], ix0 - 20, 158, 64, fill=(0xFF, 0xF1, 0xD6), stroke=8, anchor="lt")
        ov.stamp(ix0 + iw - 120, iy0 + ih - 70, angle=-12, scale=0.85)
    return overlay_for("S31", extra).onto(img)


# ==================================================================== S56: glass-dome roof at dawn
def s56():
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
    # bonfire pile (left) being lit by Priya: chairs, frames, banners
    px, py = 330, 900
    for (a, b, col) in (((200, 900), (420, 820), "#7A4E2C"), ((240, 820), (470, 900), "#8A5A34"),
                        ((260, 870), (380, 760), "#6A4024"), ((300, 760), (450, 880), "#5A3A22")):
        cv.paint([("capsule", a, b, 12, 12)], col, L, outline=3.5, tex=0.12)
    cv.paint([("poly", [(220, 880), (300, 800), (380, 860), (330, 905)])], "#9E1C30", L, outline=3.5, tex=0.1)
    cv.paint([("rrect", 380, 800, 470, 870, 4)], "#C9A24A", L, outline=3.5)
    cv.flat([("rrect", 392, 812, 458, 858, 2)], "#4A6E8A")
    smoke(cv, 320, 760, (-220, -760), n=20, seed=3, scale=1.2)
    fire(cv, 330, 900, 190, 210, seed=2, flicker=0.1)
    cv.particles("ember", 90, (150, 380, 560, 880), seed=8, size=(1.5, 3.5), color="#FFB040", alpha=(0.5, 1.0),
                 blur=0.5)
    Lf = Light(key_dir=(-0.8, -0.3), key_col="#FFB060", shadow_col="#2A2E58", rim_dir=(0.8, -0.4), rim_col="#FFB0A0",
               rim_k=0.9)
    Jp = person(cv, Lf, 560, 960, 0.78, "priya", expr="determined", facing=-1,
                pose=dict(lean=-22, head=6, armL=(-80, -20), armR=(-60, -40), legL=(-30, 50), legR=(20, -30),
                          look=(-1, 0.3)))
    cv.soft([("ellipse", Jp["haL"][0] - 18, Jp["haL"][1] - 6, 10, 14)], "#FFE08A", blur=6, alpha=0.9, add=True)
    # hatch with zombie hands through the gap
    hx, hy = 960, 930
    cv.paint([("poly", [(hx - 190, hy + 40), (hx + 190, hy + 40), (hx + 160, hy - 50), (hx - 160, hy - 50)])],
             "#1A161C", None, outline=4, flat=True)
    Lz = Light(key_dir=(0.5, -0.8), key_col="#FFD0A0", shadow_col="#1E2A3A", rim_dir=(0, -1), rim_col="#FFB0A0")
    for (bx, a) in ((hx - 120, 205), (hx - 40, 170), (hx + 90, 150), (hx + 150, 190)):
        reach_hand(cv, Lz, (bx, hy - 30), a, 0.85)
    cv.paint([("poly", [(hx - 200, hy + 20), (hx + 200, hy + 20), (hx + 172, hy - 66), (hx - 172, hy - 66)])],
             "#7A7E88", L, outline=5, tex=0.1)
    for t in (0.25, 0.5, 0.75):
        cv.flat([("line", [(hx - 200 + 400 * t, hy + 20), (hx - 172 + 344 * t, hy - 66)], 4)], "#5A5E68")
    cv.paint([("ellipse", hx + 150, hy - 20, 14, 10)], "#4A4E58", L, outline=3)
    for (sx, sy, a) in ((hx - 220, hy - 70, -40), (hx + 220, hy - 70, 40), (hx - 230, hy, -80), (hx + 235, hy, 80)):
        rad = math.radians(a)
        cv.flat([("line", [(sx, sy), (sx + math.sin(rad) * 36, sy - math.cos(rad) * 36)], 5)], "#F2EAE0")
    # hero sitting on the hatch, pushing down
    person(cv, L, hx - 10, hy + 70, 0.95, "hero", expr="determined", sweat=True, facing=-1,
           pose=dict(lean=-6, head=-4, armL=(-28, 10), armR=(30, -10), legL=(-80, 80), legR=(78, -76), look=(-1, 0)))
    # Okafor bracing with the halberd (right), weight on his good leg
    Jo = person(cv, L, 1360, 990, 1.0, "okafor", expr="determined", facing=-1,
                pose=dict(lean=-18, head=4, armL=(-120, -20), armR=(-100, -30), legL=(-30, 10), legR=(26, -6)))
    halberd(cv, L, (Jo["haR"][0] + 40, Jo["haR"][1] - 40), (hx + 150, hy - 50), 1.0)
    cv.lightmap("#A4A8BE", [(330, 820, 620, "#FF9A40", 1.0), (1500, 560, 800, "#FFC8A0", 0.3),
                            (hx, hy, 300, "#FFC890", 0.2)], flicker=0.05)
    cv.bloom(0.78, 30, 0.45)
    img = cv.finish(grain=0.045, vignette=0.38)

    def extra(ov, s):
        ov.text(s["onscreen"][1], 960, 140, 110, fill=(0xFF, 0xF1, 0xD6), stroke=8)
    return overlay_for("S56", extra).onto(img)


FRAMES = {"S02": s02, "S20": s20, "S31": s31, "S56": s56}

if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for sid in (sys.argv[2:] or FRAMES):
        t = time.time()
        p = os.path.join(out, f"museum_styleframe_{sid}_v1.png")
        FRAMES[sid]().save(p)
        print(sid, p, round(time.time() - t, 1), "s", flush=True)
