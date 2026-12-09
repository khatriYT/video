"""Code-drawn thumbnails for the castle episode (same renderer and plates as the video).
python3 thumbs_castle.py A B C   -> 01_PROJECTS/zombie_castle_s1e2/13_Thumbnails/thumb_{K}_{name}_v1.png (1280x720)
Words come only from the episode: 200 dead at the gate (S01), the 124 m well (fact F1), the sea-stairs escape (Day 30).
"""
import os
import random
import sys

import numpy as np
from PIL import Image

import envs
import envs_castle as C
from gfx import Canvas, Light
from props import zombie_back
from rig import person
from thumbs_museum import badge, text_block

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../01_PROJECTS/zombie_castle_s1e2/13_Thumbnails")
ZTOPS = ["#5E6A58", "#6B5A72", "#4F5F78", "#7A6248", "#5A6E6A", "#6E4E4E"]
WARM = Light(key_dir=(-0.55, -0.8), key_col="#FFC36A", shadow_col="#2A3470", rim_dir=(0.75, -0.3), rim_col="#8CF0C8",
             rim_k=1.1)


def on_plate(plate, seed):
    """Canvas whose background is a finished plate (PIL 1080p), ready for actors on top."""
    cv = Canvas(seed=seed)
    big = plate.resize((cv.W * cv.S, cv.H * cv.S), Image.LANCZOS)
    cv.img[...] = np.asarray(big, np.float32)[..., :3] / 255.0
    return cv


def crowd(cv, rows, cx, seed=0):
    r = random.Random(seed)
    i = 0
    for ry, k, n, spread in rows:
        for j in range(n):
            x = cx - spread / 2 + spread * (j + 0.5) / n + r.uniform(-12, 12)
            zombie_back(cv, envs.L_ZOMBIE, x, ry + (j % 2) * 12, k, top=ZTOPS[i % len(ZTOPS)], seed=seed + i)
            i += 1


def thumb_A():
    """200 at the gate: crowd pressing the gate, hero above on the wall, scared."""
    cv = on_plate(C.plate_gate_bridge(), 401)
    crowd(cv, [(830, 0.42, 9, 520), (880, 0.52, 9, 640), (940, 0.66, 8, 760), (1010, 0.82, 8, 900),
               (1090, 1.0, 7, 1040)], 960, seed=3)
    cv.soft([("ellipse", 330, 250, 300, 300)], "#FFC870", blur=70, alpha=0.3, add=True)
    person(cv, WARM, 330, 425, 1.25, "hero", expr="fear", sweat=True, facing=1,
           pose=dict(lean=10, head=-6, armL=(-40, 30), armR=(20, -50), look=(0.7, 0.6)))
    cv.lightmap("#8A90A4", [(330, 250, 600, "#FFB866", 0.45), (960, 1080, 900, "#3FD49A", 0.45)])
    cv.bloom(0.86, 26, 0.3)
    img = cv.finish(grain=0.025, vignette=0.45)
    return text_block(img, ["200", "OUTSIDE"], 1860, 60, 220, "200")


def thumb_B():
    """The 124 m well: hero leaning over the open well, looking down into the dark."""
    cv = on_plate(C.plate_courtyard_well(), 402)
    C.well(cv, C.L_stone(), 1000, 900, s=1.5, grille=False, open_k=1.0)
    person(cv, WARM, 620, 1000, 1.9, "hero", expr="fear", sweat=True, facing=1,
           pose=dict(lean=28, head=14, armL=(-20, 70), armR=(10, 75), look=(0.5, 1.0)))
    cv.lightmap("#9AA0B0", [(560, 500, 700, "#FFE0B0", 0.45), (1000, 880, 300, "#2A3470", -0.2)])
    cv.bloom(0.86, 26, 0.25)
    img = cv.finish(grain=0.025, vignette=0.5)
    return text_block(img, ["124 m", "DEEP"], 1860, 60, 220, "124 m")


def thumb_C():
    """The escape: hero on the sea stairs at sunset, the dead above him."""
    cv = on_plate(C.plate_sea_stairs("sunset"), 403)
    crowd(cv, [(300, 0.5, 6, 460), (370, 0.62, 5, 520)], 560, seed=9)
    person(cv, WARM, 700, 980, 1.9, "hero", expr="fear", sweat=True, facing=1,
           pose=dict(lean=18, head=-10, armL=(-60, 20), armR=(40, -30), legL=(-20, 10), legR=(24, -6),
                     look=(-0.6, -0.6)))
    cv.lightmap("#A8A0B0", [(1500, 300, 1000, "#FFC890", 0.55), (700, 700, 500, "#FFB070", 0.3)])
    cv.bloom(0.86, 26, 0.3)
    img = cv.finish(grain=0.025, vignette=0.45)
    return text_block(img, ["LAST", "WAY OUT"], 1860, 60, 220, "WAY OUT")


THUMBS = {"A": (thumb_A, "200_outside"), "B": (thumb_B, "124m_deep"), "C": (thumb_C, "last_way_out")}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for k in sys.argv[1:]:
        fn, name = THUMBS[k]
        p = os.path.join(OUT, f"thumb_{k}_{name}_v1.png")
        assert not os.path.exists(p), f"{p} exists (versioned files are never overwritten)"
        img = badge(fn())
        img.resize((1280, 720), Image.LANCZOS).save(p)
        print(p)
