"""Shared building blocks for the castle episode (no museum scene modules imported: their ids would clash)."""
import math
import random

import numpy as np

import cards
import envs
import envs_castle as C
from act import actor
from anim import Cam, Shot, clamp, ease, ease_out, sprite, wobble
from episode import SC, make_overlay, shots_of
from gfx import Light
from props import (beam, ctext, fire, flashlight, reach_hand, skateboard, smoke, walking_stick, zombie_back)
from rig import person

LZ = envs.L_ZOMBIE
LW = Light(key_dir=(-0.55, -0.8), key_col="#FFD8A8", shadow_col="#2A3470", rim_dir=(0.75, -0.3), rim_col="#9FD8FF",
           rim_k=0.9)
LN = Light(key_dir=(0.4, -0.8), key_col="#FFB860", shadow_col="#1A2050", rim_dir=(-0.7, -0.4), rim_col="#7FA8FF",
           rim_k=1.0)
ZTOPS = ["#5E6A58", "#6B5A72", "#4F5F78", "#7A6248", "#5A6E6A", "#6E4E4E"]

# ---------------------------------------------------------------- plates: key -> (function, light)
PL = {
    "gate": (C.plate_gate_bridge, C.GATE_LIGHT),
    "yard": (C.plate_courtyard_well, C.YARD_LIGHT),
    "stairs": (lambda: C.plate_sea_stairs("sunset"), C.CLIFF_LIGHT),
    "stairs_grey": (lambda: C.plate_sea_stairs("overcast"), C.CLIFF_LIGHT),
    "passage": (lambda: C.plate_gate_passage(0.0), C.INT_LIGHT),
    "passage_sand": (lambda: C.plate_gate_passage(0.85), C.INT_LIGHT),
    "wall": (lambda: C.plate_wall_walk("overcast"), ("#8A90A4", [(960, 300, 900, "#FFE0B8", 0.35)])),
    "wall_sunny": (lambda: C.plate_wall_walk("sunny"), ("#B0B4C0", [(960, 300, 900, "#FFF0C8", 0.35)])),
    "wall_night": (lambda: C.plate_wall_walk("night"), ("#4A5078", [(960, 500, 700, "#FFB860", 0.5)])),
    "tower": (lambda: C.plate_tower_room(True, False), C.INT_LIGHT),
    "garderobe": (lambda: C.plate_tower_room(False, True), C.INT_LIGHT),
    "hall": (lambda: C.plate_great_hall(False), C.NIGHT_INT),
    "hall_fire": (lambda: C.plate_great_hall(True), ("#6A6880", [(960, 680, 800, "#FF9A40", 0.9)])),
    "carpark": (C.plate_car_park, ("#B0B4C0", [(960, 200, 900, "#FFF0C8", 0.4)])),
    "culvert": (C.plate_culvert, ("#5A6078", [(960, 520, 500, "#FFD890", 0.6)])),
    "corner": (lambda: C.plate_corner(False), ("#8A90A4", [(960, 300, 900, "#FFE0B8", 0.3)])),
    "corner_night": (lambda: C.plate_corner(True), ("#4A5078", [(960, 300, 900, "#9FB8FF", 0.3)])),
    "corner_fallen": (lambda: C.plate_corner(False, True), ("#8A90A4", [(960, 300, 900, "#FFE0B8", 0.3)])),
    "chapel": (C.plate_chapel, ("#7E8498", [(960, 400, 800, "#E8D8FF", 0.4)])),
    "steps": (lambda: C.plate_stairs_close(False), C.CLIFF_LIGHT),
    "steps_gap": (lambda: C.plate_stairs_close(True), C.CLIFF_LIGHT),
    "sea": (lambda: C.plate_sea(True), ("#A8A0B0", [(1500, 300, 1000, "#FFC890", 0.5)])),
    "sea_grey": (lambda: C.plate_sea(False), ("#9098A8", [(1500, 300, 1000, "#FFE0C8", 0.3)])),
    "roof": (lambda: C.plate_keep_roof(True), ("#4A5078", [(960, 800, 700, "#FFB860", 0.5)])),
    "roof_dawn": (lambda: C.plate_keep_roof(False), ("#A8A0B0", [(960, 800, 700, "#FFC890", 0.4)])),
    "card": (envs.plate_card_backdrop, None),
    "black": (None, ("#9A9AB0", [(960, 540, 900, "#FFE0B0", 0.3)])),
}


def soft_of(key, box, r=14):
    fn, light = PL[key]
    return (lambda: envs.blurred(fn(), box, r)), light


# ---------------------------------------------------------------- sprites
def zback(i, k):
    r = random.Random(i)
    top = r.choice(ZTOPS)
    return sprite(f"czb_{i}_{k:.2f}", lambda cv: zombie_back(cv, LZ, 150, 150, k, top=top, seed=i), 300, 360,
                  (150, 150))


def zfront(i, k, frame):
    r = random.Random(i)
    top = r.choice(ZTOPS)

    def draw(cv):
        actor(cv, LZ, 160, 420, k, "zombie", frame / 4.0 / 0.8, action="shamble", outfit=top, seed=i,
              facing=r.choice((-1, 1)))
    return sprite(f"czf_{i}_{k:.2f}_{frame}", draw, 320, 440, (160, 420))


# ---------------------------------------------------------------- effects (name -> fn(cv, t, u, **kw))
def fx_crowd_back(cv, t, u, y0=850, rows=5, half=500, cx=960, n0=6, k0=0.5, dk=0.18, push=8):
    r = random.Random(4)
    i = 0
    for ri in range(rows):
        k = k0 + ri * dk
        n = n0 + ri
        y = y0 + ri * (60 + ri * 18)
        h = half * (0.5 + ri * 0.15)
        for j in range(n):
            x = cx - h + 2 * h * (j + 0.5) / n + r.uniform(-15, 15)
            ph = i * 1.3
            cv.blit(zback(i, round(k, 2)), x + math.sin(t * 2 + ph) * 6 * k, y - t * push * k
                    - abs(math.sin(t * 3 + ph)) * 6 * k)
            i += 1


def fx_crowd_front(cv, t, u, n=8, y=900, x0=200, x1=1700, k=0.9, drift=-40, seed=1):
    r = random.Random(seed)
    for i in range(n):
        kk = round(k * r.uniform(0.85, 1.1), 1)
        x = x0 + (x1 - x0) * (i + 0.5) / n + r.uniform(-30, 30) + drift * t
        cv.blit(zfront((i + seed * 7) % 12, kk, int(t * 4 + i) % 4), x, y + (kk - k) * 120)


def fx_wading(cv, t, u, n=7, y=980):
    r = random.Random(3)
    for i in range(n):
        x = 200 + i * 230 + r.uniform(-30, 30)
        sw = math.sin(t * 1.5 + i) * 8
        cv.blit(zfront(i % 12, 0.9, int(t * 2 + i) % 4), x + sw, y)
    cv.paint([("rrect", -20, y - 150, 1940, 1100, 0)], "#3A5A6A", None, outline=0, flat=True, alpha=0.85)
    for i in range(12):
        cv.flat([("line", [(i * 170 + (t * 30) % 170, y - 150), (i * 170 + 90 + (t * 30) % 170, y - 148)], 3)],
                "#8AB0C0", alpha=0.6)


def fx_rain(cv, t, u, n=260):
    cv.particles("streak", n, (0, 0, 1920, 1080), seed=int(t * 12), size=(3, 7), color="#C8D0DA", alpha=(0.2, 0.5),
                 blur=0.3)


def fx_dust(cv, t, u, box=(0, 0, 1920, 1080), n=60, col="#FFE0B0"):
    cv.particles("dust", n, box, seed=int(t * 6), size=(1, 3), color=col, alpha=(0.3, 0.8))


def fx_lantern(cv, t, u, x=960, y=800, s=1.0):
    cv.soft([("ellipse", x, y - 40 * s, 200 * s, 170 * s)], "#FFC870", blur=40, alpha=0.5 + 0.1 * math.sin(t * 11),
            add=True)
    cv.paint([("rrect", x - 30 * s, y - 90 * s, x + 30 * s, y, 8)], "#3A3E48", LN, outline=4)
    cv.paint([("rrect", x - 22 * s, y - 80 * s, x + 22 * s, y - 10 * s, 6)], "#FFE8A0", None, outline=2, flat=True)


def fx_thud_lines(cv, t, u, x=960, y=540, r0=200, r1=280, period=0.6, n=6):
    if (t % period) < 0.15:
        for i in range(n):
            a = math.radians(i * 360 / n)
            cv.flat([("line", [(x + math.cos(a) * r0, y + math.sin(a) * r0), (x + math.cos(a) * r1,
                                                                             y + math.sin(a) * r1)], 7)], "#F2EAE0")


def fx_phone(cv, t, u, lines=("",), x=960, y=560, s=1.3):
    cards.phone(cv, x + wobble(t, 2, 1) * 5, y, s, list(lines), t=t)


def fx_flags(cv, t, u, x=560, y=1000):
    for i, col in enumerate(("#D7263D", "#2F6FD0", "#E8C25A", "#2A8A5A")):
        cv.paint([("poly", [(x + i * 40, y), (x + 100 + i * 40, y - 10), (x + 60 + i * 40, y + 40)])], col, LW,
                 outline=3)


def fx_counter(cv, t, u, txt="", x=1500, y=300):
    pass   # numbers are drawn by the overlay texts


def fx_sandfall(cv, t, u, xs=(560, 960, 1360)):
    for x in xs:
        for i in range(12):
            ph = (t * 2 + i / 12) % 1
            cv.paint([("ellipse", x + math.sin(i) * 20, 300 + ph * 700, 10, 18)], "#D8B878", None, outline=0,
                     flat=True)
        cv.soft([("rrect", x - 40, 300, x + 40, 1000, 10)], "#D8B878", blur=14, alpha=0.5)


def fx_bigcard(cv, t, u, title="", lines=()):
    cards.panel(cv, 300, 200, 1620, 820)
    for i, ln in enumerate(lines):
        if t > 0.2 + i * 0.3:
            ctext(cv, ln, 960, 340 + i * 110, 70 if i == 0 else 56, cards.INK if i else "#7A2A1E")


FX = {k[3:]: v for k, v in globals().items() if k.startswith("fx_")}


# ---------------------------------------------------------------- generic shot from a compact spec
def make_shot(sid, sh, spec, idx, nshots):
    """spec = dict(p=plate, cam=((z,x,y),(z,x,y)) or None, cast=[(who,x,y,k,action,expr,facing,{pose..})],
    fx=[(name,{kw})], custom=fn(cv,t,u), soft=(box) for blurred plate, twos, post, shake)."""
    s = SC[sid]
    pkey = spec.get("p", "card")
    if spec.get("soft"):
        plate, light = soft_of(pkey, spec["soft"])
        key = f"{pkey}_soft_{'_'.join(str(v) for v in spec['soft'])}"
    else:
        plate, light = PL[pkey]
        key = pkey
    cast = spec.get("cast", [])
    fxs = spec.get("fx", [])
    custom = spec.get("custom")

    def actors(cv, t, u):
        for (nm, kw) in fxs:
            if kw.get("_before", True):
                FX[nm](cv, t, u, **{k: v for k, v in kw.items() if not k.startswith("_")})
        for c in cast:
            who, x, y, k, action, expr, facing = c[:7]
            extra = dict(c[7]) if len(c) > 7 else {}
            prop = extra.pop("prop", None)
            dx = extra.pop("dx", 0.0)
            back = extra.pop("back", False)
            arm = extra.pop("armour", False)
            pose = extra
            J = actor(cv, LN if pkey in ("roof", "hall", "wall_night", "corner_night", "culvert") else LW, x, y, k, who,
                      t, action=action, expr=expr, facing=facing, pose=pose or None, dx=dx, back=back, armour=arm,
                      sweat=expr in ("fear", "exhausted", "shock"))
            if prop == "stick":
                walking_stick(cv, LW, J["haR"], k)
            elif prop == "board":
                skateboard(cv, LW, J["haL"][0], J["haL"][1] + 10 * k, k * 0.9, 70)
            elif prop == "lantern":
                fx_lantern(cv, t, u, J["haR"][0], J["haR"][1] + 90 * k, k)
            elif prop == "torch":
                lens = flashlight(cv, LW, J["haR"], 90, k)
                beam(cv, lens, (lens[0] + 500, lens[1] - 60), 140, alpha=0.3)
        if custom:
            custom(cv, t, u)
    # automatic on-screen texts from the scene's onscreen list
    on = [o for o in s["onscreen"] if o != "REAL" and not o.startswith(("A: ", "B: "))]
    texts = []
    for i, o in enumerate(on):
        if (min(i, nshots - 1) == idx) and o not in spec.get("no_text", ()):
            texts.append(dict(text=o, x=960, y=spec.get("text_y", 150) + 0 * i, size=110 if len(o) < 12 else 84,
                              t0=0.15))
    if spec.get("texts") is not None:
        texts = spec["texts"]
    stamp = None
    if s["type"] == "fact" and idx == 0 and not spec.get("no_stamp"):
        stamp = dict(x=spec.get("stamp_x", 1600), y=spec.get("stamp_y", 690), t0=0.15, angle=-12, scale=0.85)
    ov, ok = make_overlay(sid, sh["start"], texts=texts, stamp=stamp, extra=spec.get("extra"))
    cam = Cam(*(spec.get("cam") or ((1.0, 960, 540), (1.06, 960, 540))), shake_amp=spec.get("shake", 0))
    shot = Shot(sh["id"], sh["dur"], plate=plate, plate_key=key, actors=actors if (cast or fxs or custom) else None,
                light=light, cam=cam, overlay=ov, ov_key=ok, post=spec.get("post"), twos=spec.get("twos", True))
    shot.meta = dict(stamp=bool(stamp), texts=[x["text"] for x in texts])
    return shot


def choice_spec(sid, ill_a=None, ill_b=None):
    a_txt, b_txt = SC[sid]["onscreen"][:2]

    def cust(cv, t, u, off=0.0):
        cards.choice_cards(cv, t + off, a_txt, b_txt, ill_a, ill_b)
        cards.clock_tick(cv, 960, 760, t + off, 1.2)
    return dict(p="card", custom=cust, no_text=(a_txt, b_txt)), dict(p="card", custom=lambda cv, t, u: cust(cv, t, u, 5.0),
                                                                     cam=((1.03, 960, 540), (1.07, 960, 540)))
