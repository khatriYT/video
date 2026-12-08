"""Gate 1 style frames for the castle episode. python3 styleframes_castle.py OUT_DIR"""
import json
import math
import os
import random
import sys

import cards
import envs
import envs_castle as C
from gfx import Canvas, Light
from hud import Overlay
from PIL import Image
from props import ctext, walking_stick, skateboard, zombie_back
from rig import person

HERE = os.path.dirname(os.path.abspath(__file__))
SC = {s["id"]: s for s in json.load(open(os.path.join(HERE, "../../01_PROJECTS/zombie_castle_s1e2/castle_scenes_v5.json")))["scenes"]}


def compose(plate, draw, light, sid, texts=(), stamp=None):
    cv = Canvas(seed=5, transparent=True)
    draw(cv)
    import numpy as np
    from anim import lightmap_array
    rgb, a = cv.layer()
    if light:
        rgb = rgb * lightmap_array(*light)
    base = np.asarray(plate, np.float32) / 255
    f = base * (1 - a[..., None]) + rgb
    img = Image.fromarray((np.clip(f, 0, 1) * 255).astype("uint8"))
    ov = Overlay()
    s = SC[sid]
    if s["hud"]:
        ov.hud(s["day"], s["hud"])
    for (t, x, y, size) in texts:
        ov.text(t, x, y, size, fill=(0xFF, 0xF1, 0xD6), stroke=8)
    if stamp:
        ov.stamp(*stamp)
    return ov.onto(img)


def f_gate():
    L = Light(key_dir=(-0.4, -0.9), key_col="#BFD8C0", shadow_col="#1E2A3A", rim_dir=(0, -1), rim_col="#FFC36A",
              rim_k=0.9)
    Lh = envs.L_HERO_WARM

    def draw(cv):
        r = random.Random(4)
        rows = [(850, 0.5, 6, 220), (900, 0.62, 7, 280), (960, 0.78, 8, 360), (1040, 1.0, 8, 460), (1150, 1.25, 7, 560)]
        i = 0
        for ry, k, n, half in rows:
            for j in range(n):
                zombie_back(cv, L, 960 - half + 2 * half * (j + 0.5) / n + r.uniform(-15, 15), ry, k,
                            top=["#5E6A58", "#6B5A72", "#4F5F78", "#7A6248"][i % 4], seed=i)
                i += 1
        # hero on top of the gatehouse, peering down over the battlements
        person(cv, Lh, 960, 312, 0.62, "hero", expr="fear", sweat=True, pose=dict(lean=-10, head=14, look=(0, 1),
                                                                                  armL=(-60, -40), armR=(60, 40)))
        C.battlements(cv, envs.L_STAIR_BG, 745, 1175, 270, 55, 35, 55)
        for (dx, dy) in ((-90, 0), (0, 0), (90, 0)):   # dust shaken from the arch
            cv.particles("dust", 30, (840, 430, 1080, 560), seed=dx + 9, size=(1.5, 3), color="#D8C8A8",
                         alpha=(0.4, 0.9))
    return compose(C.plate_gate_bridge(), draw, C.GATE_LIGHT, "S01", texts=[(SC["S01"]["onscreen"][0], 1540, 300, 170)])


def f_well():
    L = Light(key_dir=(-0.6, -0.75), key_col="#FFF0C8", shadow_col="#3A4270", rim_dir=(0.7, -0.4), rim_col="#C8E0FF",
              rim_k=0.6)

    def draw(cv):
        C.well(cv, L, 960, 880, 1.0)
        J = person(cv, L, 1320, 960, 1.15, "gwen", expr="determined", facing=-1,
                   pose=dict(armR=(-40, -60), armL=(-20, 10), look=(-1, 0.6)))
        walking_stick(cv, L, J["haR"], 1.15, foot=(1150, 880))
        person(cv, L, 700, 900, 1.05, "hero", expr="shock", facing=1,
               pose=dict(lean=24, head=14, look=(1, 1), armL=(-30, 20), armR=(40, 60)))
        person(cv, L, 360, 1000, 0.95, "sam", expr="determined", facing=1, pose=dict(armL=(40, 60), armR=(60, 40)))
        skateboard(cv, L, 220, 1000, 0.9, 10)
        for i, col in enumerate(("#D7263D", "#2F6FD0", "#E8C25A")):   # pile of flags with their ropes
            cv.paint([("poly", [(420 + i * 30, 1000), (520 + i * 30, 990), (480 + i * 30, 1040)])], col, L, outline=3)
        cv.flat([("line", [(460, 1010), (600, 960), (760, 1000), (820, 930)], 4)], "#D8C49A")
    sid = next(k for k, s in SC.items() if s["narration"].startswith("Gwen taps the iron grille"))
    return compose(C.plate_courtyard_well(), draw, C.YARD_LIGHT, sid)


def f_stairs():
    L = Light(key_dir=(0.7, -0.6), key_col="#FFC890", shadow_col="#3A2E58", rim_dir=(0.8, -0.3), rim_col="#FFB080",
              rim_k=1.0)
    sid = next(k for k, s in SC.items() if s["narration"].startswith("Day twenty-three. Gwen unlocks"))

    def draw(cv):
        J = person(cv, L, 560, 400, 0.42, "gwen", facing=1, expr="relief", pose=dict(armR=(80, -20)))
        person(cv, L, 610, 404, 0.42, "hero", facing=1, expr="shock", pose=dict(look=(1, 1)))
        person(cv, L, 650, 408, 0.36, "sam", facing=1, expr="relief")
        cv.particles("dust", 50, (700, 500, 1900, 1000), seed=3, size=(1, 2.5), color="#FFE0B0", alpha=(0.3, 0.7))
    return compose(C.plate_sea_stairs("sunset"), draw, C.CLIFF_LIGHT, sid,
                   texts=[(SC[sid]["onscreen"][0], 1400, 150, 110)])


def f_rochester():
    sid = next(k for k, s in SC.items() if "ROCHESTER, 1215" in s["onscreen"])

    def draw(cv):
        L = cards.L_CARD
        cards.panel(cv, 200, 150, 1720, 880)
        cv.paint([("rrect", 260, 600, 1660, 840, 10)], "#8A6E4E", L, outline=5, tex=0.15)   # earth
        C.stone_wall(cv, L, 760, 230, 1260, 600, seed=31, bw=60, bh=34)                       # the great tower
        C.battlements(cv, L, 760, 1260, 230, 44, 30, 44)
        cv.paint([("rrect", 640, 640, 1240, 760, 30)], "#2A1E1A", None, outline=5, flat=True)  # the tunnel
        for px in range(700, 1240, 90):                                                        # wooden props
            cv.paint([("rrect", px - 9, 640, px + 9, 760, 3)], "#B8864A", L, outline=3)
        for i in range(7):                                                                      # flames
            x = 700 + i * 80
            cv.paint([("poly", [(x - 30, 760), (x, 660), (x + 30, 760)])], "#FF8A1E", None, outline=0, flat=True)
            cv.paint([("poly", [(x - 15, 760), (x, 700), (x + 15, 760)])], "#FFE08A", None, outline=0, flat=True)
        for i in range(5):                                                                      # pig icons
            x, y = 340 + (i % 3) * 110, 680 + (i // 3) * 80
            cv.paint([("ellipse", x, y, 48, 30), ("ellipse", x + 44, y - 4, 20, 18)], "#F2A8B0", L, outline=4)
            cv.flat([("ellipse", x + 58, y - 2, 6, 5)], "#C86878")
        ctext(cv, "x40", 330, 860 - 60, 64, "#7A2A1E")
        cv.paint([("poly", [(1180, 600), (1260, 600), (1260, 260), (1200, 380)])], "#2A1E1A", None, outline=4,
                 flat=True)                                                                     # the falling corner
    return compose(envs.plate_card_backdrop(), draw, None, sid,
                   texts=[(SC[sid]["onscreen"][1], 960, 40 + 0, 80)], stamp=(1520, 280, "REAL"))


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name, fn in (("gate", f_gate), ("well", f_well), ("seastairs", f_stairs), ("rochester", f_rochester)):
        p = os.path.join(out, f"castle_styleframe_{name}_v2.png")
        if not os.path.exists(p):
            fn().save(p)
            print(p)
