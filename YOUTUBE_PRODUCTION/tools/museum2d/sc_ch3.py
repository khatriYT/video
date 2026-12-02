"""Day 7-12: the storage room, Priya, the vent, the lobby falls, the armour, Agincourt, the shutter, nights. S20-S36."""
import math
import random

import numpy as np

import cards
import envs
from act import actor
from anim import Cam, clamp, ease, ease_out, sprite, wobble
from episode import scene, shots_of
from gfx import Light
from props import beam, ctext, flashlight, reach_hand, rope_post, velvet_rope
from rig import person
from sc_ch1 import L_ROOM, mk
from scenes_museum import crowd_rows, zback_sprite

L_TORCH = Light(key_dir=(0.8, -0.5), key_col="#FFD08A", shadow_col="#1A2250", rim_dir=(-0.7, -0.4), rim_col="#7FB4FF",
                rim_k=1.0)
L_HALL = Light(key_dir=(-0.7, -0.6), key_col="#FFCB8A", shadow_col="#22285A", rim_dir=(0.8, -0.2), rim_col="#C9A6FF",
               rim_k=1.0)


def eg_torch():
    return envs.plate_egypt(torch=True)


def eg_door_soft():
    return envs.blurred(envs.plate_egypt(torch=True), (1300, 280, 1820, 572), 10)


def sepia(f, t, u):
    g = f.mean(axis=2, keepdims=True)
    return (g * np.array([1.08, 0.94, 0.72], np.float32) * 0.9 + 0.05) * 0.85 + f * 0.15


def zombie_front_sprite(i, k, frame):
    """Shambling zombie (front view) on a 4-drawing cycle, cached."""
    r = random.Random(i)
    top = r.choice(["#5E6A58", "#6B5A72", "#4F5F78", "#7A6248", "#5A6E6A", "#6E4E4E"])

    def draw(cv):
        actor(cv, envs.L_ZOMBIE, 160, 420, k, "zombie", frame / 4.0 / 0.8, action="shamble", outfit=top, seed=i,
              facing=r.choice((-1, 1)))
    return sprite(f"zf_{i}_{k:.2f}_{frame}", draw, 320, 440, (160, 420))


# ==================================================================== S20
@scene("S20")
def s20(sc):
    sh = shots_of("S20")

    def a1(cv, t, u):
        actor(cv, L_TORCH, 600 + t * 30, 960, 1.22, "okafor", t, action="limp", speed=0.6, expr="fear", facing=1,
              pose=dict(look=(1, 0)))
        J = actor(cv, L_TORCH, 960 + t * 40, 985, 1.25, "hero", t, action="creep", expr="fear", facing=1, sweat=True,
                  pose=dict(armR=(70, 18), look=(1, -0.3)))
        lens = flashlight(cv, L_TORCH, J["haR"], 84, 1.25)
        beam(cv, lens, (1560, 560), 200, alpha=0.22)
    s1 = mk("S20", sh[0], eg_torch, "egypt_torch", a1, envs.EGYPT_TORCH, Cam((1.0, 960, 540), (1.06, 1000, 540)),
            texts=[dict(text=sc["onscreen"][0], x=700, y=190, size=120, t0=0.1)])

    def a2(cv, t, u):
        rat = math.sin(t * 40) * 10 * (1 if (t % 0.8) < 0.4 else 0.2)
        cx, cy = 760, 600
        cv.paint([("rrect", cx - 70, cy - 220, cx + 70, cy + 220, 24)], "#B8A06A", L_TORCH, outline=7)
        cv.paint([("ellipse", cx, cy, 40, 40)], "#8A7444", L_TORCH, outline=5)
        a = math.radians(90 + rat)
        tip = (cx + math.sin(a) * 420, cy - math.cos(a) * 420)
        cv.paint([("capsule", (cx, cy), tip, 30, 26)], "#D9C08A", L_TORCH, outline=7)
        for i in range(3):
            cv.flat([("line", [(cx + 480, cy - 60 + i * 60), (cx + 540, cy - 80 + i * 60)], 7)], "#F2EAE0")
    s2 = mk("S20", sh[1], eg_door_soft, "egypt_door_soft", a2, envs.EGYPT_TORCH, Cam((1.0, 960, 540),
                                                                                     (1.05, 960, 540), shake_amp=3),
            twos=False)
    return [s1, s2]


# ==================================================================== S21 / S22
def ill_open(cv, cx, cy):
    cv.paint([("rrect", cx - 70, cy - 110, cx + 70, cy + 110, 6)], "#141018", None, outline=5, flat=True)
    cv.paint([("poly", [(cx + 70, cy - 110), (cx + 140, cy - 130), (cx + 140, cy + 130), (cx + 70, cy + 110)])],
             "#6E4A2C", cards.L_CARD, outline=5)


def ill_barricade(cv, cx, cy):
    cv.paint([("rrect", cx - 80, cy - 110, cx + 80, cy + 110, 6)], "#6E4A2C", cards.L_CARD, outline=5)
    for a in (-30, 30):
        rad = math.radians(a)
        cv.paint([("line", [(cx - math.cos(rad) * 140, cy - math.sin(rad) * 140),
                            (cx + math.cos(rad) * 140, cy + math.sin(rad) * 140)], 34)], "#C8A060", cards.L_CARD,
                 outline=5)


@scene("S21")
def s21(sc):
    sh = shots_of("S21")
    a_txt, b_txt = sc["onscreen"]

    def a1(cv, t, u):
        cards.choice_cards(cv, t, a_txt, b_txt, ill_open, ill_barricade)
        cards.clock_tick(cv, 960, 760, t, 1.2)
    s1 = mk("S21", sh[0], envs.plate_card_backdrop, "card_bg", a1, None, Cam((1.0, 960, 540), (1.03, 960, 540)))

    def a2(cv, t, u):
        cx, cy = 900 + wobble(t, 9, 1) * 18, 520 + wobble(t, 9, 2) * 18
        cv.soft([("ellipse", cx, cy, 300, 240)], "#FFE7A8", blur=50, alpha=0.5, add=True)
        cv.paint([("capsule", (760, 520), (1260, 520), 30, 26)], "#D9C08A", L_TORCH, outline=7)
        lens = flashlight(cv, L_TORCH, (200 + wobble(t, 9, 3) * 10, 980), 60, 3.0)
    s2 = mk("S21", sh[1], eg_door_soft, "egypt_door_soft", a2, envs.EGYPT_TORCH, Cam((1.0, 960, 540),
                                                                                     (1.06, 960, 560)))
    from sc_ch1 import choice_hold
    return [s1, s2, choice_hold("S21", sh[2], a_txt, b_txt, ill_open, ill_barricade)]


@scene("S22")
def s22(sc):
    sh = shots_of("S22")

    def a1(cv, t, u):
        x0, x1, y0, y1 = envs.DOOR
        k = ease_out(t / 0.9)
        cv.paint([("rrect", x0, y0, x1, y1, 2)], "#06060A", None, outline=4, flat=True)
        w = (x1 - x0) * (1 - k * 0.85)
        cv.paint([("poly", [(x0, y0), (x0 + w, y0 - 20 * k), (x0 + w, y1 + 20 * k), (x0, y1)])], "#6E4A2C", L_TORCH,
                 outline=5, tex=0.12)
        sx, sy = 1560 + wobble(t, 10, 4) * 40, 560 + wobble(t, 10, 5) * 40
        cv.soft([("ellipse", sx, sy, 140, 160)], "#FFE7A8", blur=30, alpha=0.35, add=True)
    s1 = mk("S22", sh[0], eg_torch, "egypt_torch", a1, envs.EGYPT_TORCH, Cam((1.6, 1560, 540), (1.75, 1560, 540)),
            twos=False)
    return [s1]


# ==================================================================== S23: Priya
@scene("S23")
def s23(sc):
    sh = shots_of("S23")

    def a1(cv, t, u):
        found = clamp((t - 1.2) / 0.5)
        sx = 300 + (940 - 300) * ease(clamp(t / 1.4))
        J = actor(cv, L_TORCH, 940, 880, 0.82, "priya", t, expr="fear" if found < 1 or t < 2.2 else "relief",
                  facing=-1, pose=dict(armR=(40, 70), armL=(-20, 10), look=(-1, 0)))
        h = J["haR"]
        cv.paint([("rrect", h[0] - 26, h[1] - 10, h[0] + 26, h[1] + 50, 6)], "#D7263D", L_TORCH, outline=4)
        ctext(cv, "FUDGE", h[0], h[1] + 22, 12, "#FFFFFF")
        cv.soft([("ellipse", sx, 640, 220, 260)], "#FFE7A8", blur=50, alpha=0.4, add=True)
    s1 = mk("S23", sh[0], envs.plate_storage, "storage", a1, envs.STORE_LIGHT, Cam((1.0, 900, 560),
                                                                                  (1.25, 940, 600)))

    def a2(cv, t, u):
        cards.char_card(cv, t, "priya", "PRIYA", ["12", "HID ON DAY 0"], L_ROOM, x0=1080, y0=230, expr="determined")
        actor(cv, L_TORCH, 520, 900, 1.25, "priya", t, expr="relief", facing=1)
    s2 = mk("S23", sh[1], lambda: envs.blurred(envs.plate_storage(), (400, 300, 1500, 920), 14), "storage_soft", a2,
            envs.STORE_LIGHT, Cam((1.0, 960, 540), (1.05, 960, 540)))

    def a3(cv, t, u):
        for i in range(6):   # school line walking left, Priya last, slips right behind the column
            x = 1400 - i * 150 - t * 90
            actor(cv, L_ROOM, x, 960, 0.9, "priya", t + i * 0.2, action="walk", facing=-1, seed=20 + i,
                  outfit=dict(top="#7A1F3D"))
        px = 1580 + 260 * ease(clamp((t - 1.2) / 1.0))
        actor(cv, L_ROOM, px, 960, 0.9, "priya", t, action="walk" if t > 1.2 else "idle", facing=1, expr="determined")
    s3 = mk("S23", sh[2], lambda: envs.plate_egypt(torch=False), "egypt_dark", a3, envs.EGYPT_DARK,
            Cam((1.0, 960, 540), (1.05, 1100, 540)), post=sepia)
    return [s1, s2, s3]


# ==================================================================== S24
@scene("S24")
def s24(sc):
    sh = shots_of("S24")

    def a1(cv, t, u):
        cards.panel(cv, 420, 220, 1500, 760)
        for i in range(3):
            k = 1.0 if i < 2 else ease_out((t - 0.3) / 0.4)
            if k > 0:
                cards.person_icon(cv, 700 + i * 260, 520, 1.6 * k + 0.01, col="#2F6FD0" if i < 2 else "#D7263D")
        w = 760 * (0.7 - 0.15 * ease(clamp((t - 0.6) / 0.8)))
        cv.paint([("rrect", 580, 620, 1340, 680, 14)], "#26222E", None, outline=5, flat=True)
        cv.paint([("rrect", 586, 626, 586 + w, 674, 10)], "#3FA9F5", None, outline=0, flat=True)
    s1 = mk("S24", sh[0], envs.plate_card_backdrop, "card_bg", a1, None, Cam((1.0, 960, 540), (1.04, 960, 520)),
            texts=[dict(text=sc["onscreen"][0], x=960, y=790, size=90, t0=0.4)])

    def a2(cv, t, u):
        up = ease(t / sh[1]["dur"])
        ph = t * 5
        actor(cv, L_ROOM, 1640, 980 - up * 520, 0.8, "priya", t, back=True,
              pose=dict(armL=(-170 + math.sin(ph) * 20, 0), armR=(170 - math.sin(ph) * 20, 0),
                        legL=(-20 + math.sin(ph) * 30, -40), legR=(20 - math.sin(ph) * 30, -40)))
    s2 = mk("S24", sh[1], envs.plate_corridor, "corridor", a2, envs.CORR_LIGHT, Cam((1.2, 1500, 520),
                                                                                    (1.3, 1560, 420)))

    def a3(cv, t, u):
        k = 0.9 - 0.55 * ease(t / sh[2]["dur"])
        y = 1020 - (0.9 - k) * 560
        actor(cv, L_ROOM, 960, y, k, "priya", t, action="walk", back=True)
    s3 = mk("S24", sh[2], envs.plate_corridor, "corridor", a3, envs.CORR_LIGHT, Cam((1.0, 960, 560),
                                                                                    (1.12, 960, 520)))
    return [s1, s2, s3]


# ==================================================================== S25: food maths
def crisp_bag(cv, x, y, col, s=1.0, ang=0):
    a = math.radians(ang)
    pts = [(-22, 0), (-24, -56), (0, -62), (24, -56), (22, 0)]
    P = [(x + (px * math.cos(a) - py * math.sin(a)) * s, y + (px * math.sin(a) + py * math.cos(a)) * s) for px, py in pts]
    cv.paint([("poly", P)], col, L_ROOM, outline=3 * s, tex=0.08)


@scene("S25")
def s25(sc):
    sh = shots_of("S25")
    cols = ["#E8402A", "#F2C230", "#3FA9F5", "#5AC85A", "#9A5AD0", "#FF8A2A"]

    def a1(cv, t, u):
        r = random.Random(25)
        for p, px in enumerate((560, 960, 1360)):
            n = int(24 * ease(clamp(t / (sh[0]["dur"] * 0.8))))
            for i in range(n):
                row = int((-1 + math.sqrt(1 + 8 * i)) / 2)
                col = i - row * (row + 1) // 2
                x = px - row * 22 + col * 44
                y = 980 - (6 - row) * 0 - (7 - row) * 30 + row * 0
                crisp_bag(cv, x, 790 + row * 30, r.choice(cols), 1.2, r.uniform(-15, 15))
    s1 = mk("S25", sh[0], envs.plate_giftshop, "giftshop", a1, envs.SHOP_LIGHT, Cam((1.1, 960, 700), (1.2, 960, 720)))

    def a2(cv, t, u):
        cards.panel(cv, 300, 170, 1620, 640)
        cards.calendar(cv, 350, 220, t * 2.2, lit=30, total=30, cell=112, cols=10, lit_col="#E8902A",
                       text="3 BAGS/DAY", stagger=0.02)
    s2 = mk("S25", sh[1], envs.plate_card_backdrop, "card_bg", a2, None, Cam((1.0, 960, 500), (1.05, 960, 480)),
            texts=[dict(text=sc["onscreen"][1], x=960, y=720, size=100, t0=0.6)])

    def a3(cv, t, u):
        J = actor(cv, L_ROOM, 960, 1500, 2.6, "priya", t, expr="exhausted", pose=dict(armR=(160, -60), look=(0, 0.5)))
        h = J["haR"]
        crisp_bag(cv, 1360, 1080, "#F2C230", 3.0)
        cv.paint([("ellipse", h[0] - 10, h[1] - 30 - 20 * abs(math.sin(t * 2)), 26, 18)], "#F2D27A", L_ROOM, outline=4)
    s3 = mk("S25", sh[2], lambda: envs.blurred(envs.plate_giftshop(), (400, 100, 1500, 720), 16), "giftshop_soft", a3,
            envs.SHOP_LIGHT, Cam((1.0, 960, 540), (1.06, 960, 560)))

    def a4(cv, t, u):
        cv.paint([("poly", [(720, 120), (1200, 100), (1240, 980), (760, 1000)])], "#F6F4EE", cards.L_CARD, outline=5,
                 tex=0.05)
        ctext(cv, "MUSEUM GIFT SHOP", 980, 190, 34, cards.INK)
        lines = ["CRISPS  x300", "300 ÷ 3 PEOPLE", "÷ 30 DAYS", "≈ 3 BAGS / DAY"]
        for i, ln in enumerate(lines):
            if t > 0.3 + i * 0.45:
                ctext(cv, ln, 980, 330 + i * 120, 52 if i < 3 else 60, cards.INK if i < 3 else "#D7263D")
        px = 1100 + math.sin(t * 9) * 30
        cv.paint([("capsule", (px + 300, 1100), (px, 400 + min(3, int(t / 0.45)) * 120), 16, 8)], "#2F6FD0", L_ROOM,
                 outline=4)
    s4 = mk("S25", sh[3], lambda: envs.blurred(envs.plate_giftshop(), (200, 500, 1700, 1080), 18), "giftshop_floor_soft",
            a4, envs.SHOP_LIGHT, Cam((1.0, 960, 540), (1.08, 980, 520)))
    return [s1, s2, s3, s4]


# ==================================================================== S26: the vent, the count
def crawl(cv, L, x, y, k, t, who="priya", expr="determined", back=False):
    ph = t * 4
    p = dict(lean=78, head=-70, armL=(math.sin(ph) * 20, -10), armR=(-math.sin(ph) * 20, 10),
             legL=(-80 + math.sin(ph) * 15, -70), legR=(-80 - math.sin(ph) * 15, -70))
    return person(cv, L, x, y, k, who, pose=p, expr=expr, facing=1, shadow=False, back=back)


@scene("S26")
def s26(sc):
    sh = shots_of("S26")

    def a1(cv, t, u):
        J = crawl(cv, L_ROOM, 760 + t * 40, 760, 0.9, t)
        hx, hy = J["head"]
        lens = flashlight(cv, L_ROOM, (hx + 40, hy + 22), 90, 0.6)
        beam(cv, lens, (1500, 560), 160, alpha=0.35)
    s1 = mk("S26", sh[0], envs.plate_vent, "vent", a1, envs.VENT_LIGHT, Cam((1.05, 960, 560), (1.12, 1000, 560)))

    def glass_crowd(cv, t, n):
        r = random.Random(26)
        for i in range(n):
            x = 160 + r.uniform(0, 1360)
            k = r.uniform(0.55, 0.8)
            cv.blit(zombie_front_sprite(i % 12, round(k, 1), int(t * 4 + i) % 4), x, 660 + (k - 0.55) * 120)

    def grille(cv):
        for x in range(-40, 1960, 170):
            cv.paint([("rrect", x, -20, x + 30, 1100, 4)], "#5A6272", L_ROOM, outline=5, size_hint=30)
        cv.paint([("rrect", -20, -20, 1940, 1100, 0), ("rrect", 40, 40, 1880, 1040, 30, "sub")], "#3A4050", L_ROOM,
                 outline=6, size_hint=80)

    def a2(cv, t, u):
        glass_crowd(cv, t, 15)
        grille(cv)
    s2 = mk("S26", sh[1], lambda: envs.plate_lobby("#4A3A5A"), "lobby_dusk", a2, envs.LOBBY_LIGHT,
            Cam((1.15, 820, 520), (1.2, 840, 520)))

    def a3(cv, t, u):
        stage = 0 if t < 0.9 else (1 if t < 1.8 else 2)
        glass_crowd(cv, t, (6, 15, 40)[stage])
        grille(cv)
    nums = ["6", "15", "40"]

    def extra(ov, t, u):
        stage = 0 if t < 0.9 else (1 if t < 1.8 else 2)
        txt = " → ".join(nums[:stage + 1])
        ov.text(txt, 960, 300, 150, fill=(0xFF, 0xF1, 0xD6), stroke=10)
    s3 = mk("S26", sh[2], lambda: envs.plate_lobby("#4A3A5A"), "lobby_dusk", a3, envs.LOBBY_LIGHT,
            Cam((1.15, 820, 520), (1.25, 820, 540)), extra=extra)
    s3.ov_key = lambda t: 0 if t < 0.9 else (1 if t < 1.8 else 2)

    def a4(cv, t, u):
        k = 2.6 - 0.9 * ease(t / sh[3]["dur"])
        actor(cv, L_ROOM, 960, 540 + 540 * k / 2.6 + 200, k, "priya", t, expr="shock", pose=dict(lean=0))
    s4 = mk("S26", sh[3], envs.plate_vent, "vent", a4, envs.VENT_LIGHT, Cam((1.0, 960, 540), (1.05, 960, 540)))
    return [s1, s2, s3, s4]


# ==================================================================== S27 / S28: the lobby falls
def pressed_faces(cv, t, n=9, seed=27):
    r = random.Random(seed)
    for i in range(n):
        x = 200 + i * 150 + r.uniform(-30, 30)
        y = 520 + r.uniform(-60, 40)
        k = r.uniform(0.9, 1.2)
        sq = 1 + 0.05 * math.sin(t * 3 + i)
        cv.paint([("ellipse", x, y, 46 * k * sq, 44 * k)], "#8FA88A", envs.L_ZOMBIE, outline=5)
        cv.soft([("ellipse", x - 16 * k, y - 4 * k, 8 * k, 6 * k), ("ellipse", x + 16 * k, y - 4 * k, 8 * k, 6 * k)],
                "#D8FFE8", blur=3, alpha=1.0, add=True)
        cv.flat([("ellipse", x - 16 * k, y - 4 * k, 6 * k, 5 * k), ("ellipse", x + 16 * k, y - 4 * k, 6 * k, 5 * k)],
                "#E8FFF0")
        for s in (-1, 1):
            hx, hy = x + s * 70 * k, y + 30 * k + math.sin(t * 4 + i + s) * 6
            cv.paint([("ellipse", hx, hy, 18 * k, 20 * k)] + [("capsule", (hx, hy), (hx + dx * k, hy - 30 * k), 5 * k,
                                                                 4 * k) for dx in (-14, -5, 5, 14)],
                     "#9AB496", envs.L_ZOMBIE, outline=3)


def crack(cv, cx, cy, k, seed=1):
    r = random.Random(seed)
    for i in range(9):
        a = i / 9 * 2 * math.pi + r.uniform(-0.2, 0.2)
        pts = [(cx, cy)]
        x, y = cx, cy
        ln = r.uniform(200, 520) * k
        steps = 5
        for j in range(steps):
            a += r.uniform(-0.4, 0.4)
            x += math.cos(a) * ln / steps
            y += math.sin(a) * ln / steps
            pts.append((x, y))
        cv.flat([("line", pts, 4)], "#F2F8FF")
        cv.flat([("line", pts, 1.5)], "#7A9AB8")


@scene("S27")
def s27(sc):
    sh = shots_of("S27")

    def a1(cv, t, u):
        pressed_faces(cv, t)
        for x0, x1 in ((92, 380), (560, 900), (1100, 1528)):   # shutter panels with gaps
            envs.shutter(cv, L_ROOM, x0, x1, 76, 470)
    s1 = mk("S27", sh[0], lambda: envs.plate_lobby("#4A3A5A"), "lobby_dusk", a1, envs.LOBBY_LIGHT,
            Cam((1.1, 820, 470), (1.18, 820, 480)), texts=[dict(text=sc["onscreen"][1], x=1200, y=720, size=80,
                                                                t0=0.5)])

    def a2(cv, t, u):
        pressed_faces(cv, t, n=6, seed=3)
        crack(cv, 960, 560, ease(t / sh[1]["dur"]) * 1.4, seed=2)
    s2 = mk("S27", sh[1], lambda: envs.blurred(envs.plate_lobby("#4A3A5A"), (300, 80, 1300, 642), 10),
            "lobby_glass_soft", a2, envs.LOBBY_LIGHT, Cam((1.0, 960, 540), (1.08, 960, 540), shake_amp=2))
    return [s1, s2]


@scene("S28")
def s28(sc):
    sh = shots_of("S28")

    def a1(cv, t, u):
        burst = clamp((t - 0.4) / 0.5)
        if burst <= 0:
            pressed_faces(cv, t, n=6, seed=3)
            crack(cv, 960, 560, 1.4, seed=2)
        else:
            r = random.Random(28)
            for i in range(40):   # shards fly toward camera
                a = r.uniform(0, 2 * math.pi)
                d = burst * r.uniform(300, 1300)
                x, y = 960 + math.cos(a) * d, 560 + math.sin(a) * d * 0.7
                s = 10 + burst * r.uniform(20, 60)
                cv.paint([("poly", [(x, y - s), (x + s * 0.6, y + s * 0.3), (x - s * 0.5, y + s * 0.5)])], "#D8ECFF",
                         None, outline=2, flat=True, alpha=0.8)
            if burst < 0.3:
                cv.soft([("rrect", 0, 0, 1920, 1080, 0)], "#FFFFFF", blur=1, alpha=0.6 * (1 - burst / 0.3), add=True)
    s1 = mk("S28", sh[0], lambda: envs.blurred(envs.plate_lobby("#4A3A5A"), (300, 80, 1300, 642), 10),
            "lobby_glass_soft", a1, envs.LOBBY_LIGHT, Cam((1.0, 960, 540), (1.04, 960, 540), shake_amp=6),
            twos=False)

    def a2(cv, t, u):
        r = random.Random(281)
        for i in range(18):
            k = r.uniform(0.6, 1.0)
            x = 1700 - r.uniform(0, 600) - t * r.uniform(150, 260)
            y = 680 + (k - 0.6) * 500
            cv.blit(zombie_front_sprite(i % 12, round(k, 1), int(t * 4 + i) % 4), x, y)
    s2 = mk("S28", sh[1], lambda: envs.plate_lobby("#4A3A5A"), "lobby_dusk", a2, envs.LOBBY_LIGHT,
            Cam((1.0, 960, 540), (1.08, 900, 560)))

    def a3(cv, t, u):
        cv.paint([("rrect", 780, 120, 1140, 200, 10)], "#1F3A6E", envs.L_STAIR_BG, outline=5)
        ctext(cv, "MEDIEVAL HALL", 960, 160, 40, "#F2E6C8")
        k = 1.1 - 0.4 * ease(t / sh[2]["dur"])
        actor(cv, envs.L_HERO_WARM, 960, 1000 - 330 * ease(t / sh[2]["dur"]), k, "hero", t, action="run", back=True)
    s3 = mk("S28", sh[2], envs.plate_staircase, "stair_front", a3, envs.STAIR_LIGHT, Cam((1.0, 960, 540),
                                                                                         (1.08, 960, 500)))

    def a4(cv, t, u):
        x = 700 + 260 * ease(t / sh[3]["dur"])
        actor(cv, envs.L_HERO_WARM, x + 160, 760, 0.85, "priya", t, action="run", facing=1, expr="fear")
        actor(cv, envs.L_HERO_WARM, x, 820, 1.05, "okafor", t, action="limp", speed=1.4, facing=1, expr="determined",
              pose=dict(armR=(110, -10)))
    s4 = mk("S28", sh[3], envs.plate_staircase, "stair_front", a4, envs.STAIR_LIGHT, Cam((1.4, 900, 700),
                                                                                         (1.45, 1000, 680)))
    return [s1, s2, s3, s4]


# ==================================================================== S29: the armour
def display_case(cv, L, cx, y, broken=0.0):
    cv.paint([("rrect", cx - 170, y - 40, cx + 170, y + 120, 6)], "#3A2E36", L, outline=5)
    if broken < 1:
        cv.paint([("rrect", cx - 160, y - 520, cx + 160, y - 40, 4), ("rrect", cx - 152, y - 512, cx + 152, y - 48, 4,
                                                                      "sub")], "#CFE8FF", None, outline=0, flat=True,
                 alpha=0.6 * (1 - broken))


@scene("S29")
def s29(sc):
    sh = shots_of("S29")

    def a1(cv, t, u):
        hit = clamp((t - 0.7) / 0.15)
        display_case(cv, L_HALL, 1300, 860, broken=hit)
        Js = person(cv, L_HALL, 1300, 820, 1.0, "hero", armour="full", scarf=False, expr="neutral", shadow=False,
                    pose=dict(armL=(-10, 0), armR=(10, 0)))   # the empty suit on its stand, visor down
        hx, hy = Js["head"]
        cv.paint([("ellipse", hx, hy + 6, 46, 44)], "#9AA4B2", L_HALL, outline=4)
        cv.flat([("rrect", hx - 30, hy - 6, hx + 34, hy + 2, 3)], "#1B1420")
        swing = ease(clamp(t / 0.7))
        J = actor(cv, L_HALL, 820, 960, 1.2, "hero", t, expr="determined", facing=1,
                  pose=dict(armR=(-160 + 250 * swing, -20), armL=(-140 + 230 * swing, 20), lean=6))
        ha = J["haR"]
        cv.paint([("rrect", ha[0] - 26, ha[1] - 70, ha[0] + 26, ha[1] + 40, 14)], "#D7263D", L_HALL, outline=5)
        if hit > 0:
            r = random.Random(29)
            for i in range(30):
                a = r.uniform(-2.5, 0.6)
                d = (t - 0.7) * r.uniform(300, 900)
                x, y = 1150 + math.cos(a) * d, 600 + math.sin(a) * d + (t - 0.7) ** 2 * 600
                cv.paint([("poly", [(x, y - 14), (x + 10, y + 6), (x - 8, y + 10)])], "#D8ECFF", None, outline=2,
                         flat=True, alpha=0.8)
    s1 = mk("S29", sh[0], envs.plate_medieval, "medieval", a1, envs.HALL_LIGHT, Cam((1.1, 1060, 560),
                                                                                    (1.15, 1100, 560), shake_amp=0),
            twos=False)

    def a2(cv, t, u):
        stage = min(3, int(t / (sh[1]["dur"] / 4)))
        arm = [False, True, True, "full"][stage]
        J = actor(cv, L_HALL, 960, 980, 1.35, "hero", t, armour=arm, expr=["neutral", "wince", "determined",
                                                                            "determined"][stage],
                  pose=dict(armL=(-40, -60), armR=(40, 60)))
        if (t % (sh[1]["dur"] / 4)) < 0.15:
            for i in range(6):
                a = math.radians(i * 60)
                cv.flat([("line", [(960 + math.cos(a) * 200, 640 + math.sin(a) * 200),
                                   (960 + math.cos(a) * 280, 640 + math.sin(a) * 280)], 8)], "#FFE8A0")
    s2 = mk("S29", sh[1], envs.plate_medieval, "medieval", a2, envs.HALL_LIGHT, Cam((1.2, 960, 600),
                                                                                    (1.3, 960, 600)), twos=False)

    def a3(cv, t, u):
        actor(cv, L_HALL, 960, 1000, 1.5, "hero", t, armour="full", expr="determined",
              pose=dict(armL=(-40, 110), armR=(40, -110), legL=(-16, 2), legR=(16, -2)))
        cv.soft([("ellipse", 960, 500, 400, 500)], "#FFD8A0", blur=60, alpha=0.15, add=True)
    s3 = mk("S29", sh[2], envs.plate_medieval, "medieval", a3, envs.HALL_LIGHT, Cam((1.35, 960, 720),
                                                                                    (1.25, 960, 620)))
    return [s1, s2, s3]


# ==================================================================== S30: armour weight + energy (fact)
def wheeze(cv, x, y, t, s=1.0):
    for i in range(3):
        ph = (t * 1.6 + i / 3) % 1
        cv.soft([("ellipse", x + ph * 120 * s, y - ph * 60 * s, (20 + ph * 40) * s, (16 + ph * 30) * s)], "#E8F0FF",
                blur=8, alpha=0.6 * (1 - ph))


@scene("S30")
def s30(sc):
    sh = shots_of("S30")
    on = sc["onscreen"]   # ['REAL', '30-50 KG', '2x ENERGY']

    def a1(cv, t, u):
        stop = t > 1.3
        J = actor(cv, L_HALL, 700 + min(t, 1.3) * 80, 1000, 1.3, "hero", t, action="idle" if stop else "walk",
                  speed=0.5, armour="full", expr="exhausted" if stop else "determined", sweat=stop, facing=1,
                  pose=dict(lean=24, head=-14) if stop else None)
        if stop:
            hx, hy = J["head"]
            wheeze(cv, hx + 50, hy + 20, t)
    s1 = mk("S30", sh[0], envs.plate_medieval, "medieval", a1, envs.HALL_LIGHT, Cam((1.2, 900, 620),
                                                                                    (1.25, 960, 640)),
            stamp=dict(x=1600, y=300, t0=0.1, angle=-12, scale=0.8))

    def a2(cv, t, u):
        cards.panel(cv, 260, 160, 1660, 860)
        # treadmill
        belt = (t * 300) % 60
        cv.paint([("rrect", 420, 720, 1040, 780, 30)], "#3A3E48", cards.L_CARD, outline=6)
        for i in range(11):
            x = 440 + ((i * 60 + belt) % 600)
            cv.flat([("line", [(x, 726), (x, 774)], 4)], "#5A5E68")
        cv.paint([("rrect", 960, 520, 990, 720, 6), ("rrect", 900, 500, 1040, 530, 8)], "#8E96A6", cards.L_CARD,
                 outline=5)
        J = person(cv, cards.L_CARD, 720, 726, 1.0, "hero", armour="full", scarf=False, expr="exhausted",
                   pose=dict(lean=8, legL=(math.sin(t * 6) * 24, -10), legR=(-math.sin(t * 6) * 24, -10),
                             armL=(-30, -20), armR=(30, 20)), shadow=False)
        hx, hy = J["head"]
        cv.paint([("ellipse", hx + 8, hy + 18, 26, 20)], "#4A4E58", cards.L_CARD, outline=4)   # breathing mask
        cv.flat([("line", [(hx + 20, hy + 30), (hx + 120, hy + 120), (980, 500)], 6)], "#2A2E36")
        # energy bars: walking vs walking in armour (doubles)
        for i, (lab, frac, col) in enumerate((("NO ARMOUR", 0.4, "#5AC85A"), ("ARMOUR", 0.4 * (1 + ease(clamp(
                (t - 0.4) / 1.0))) * 1.08, "#D7263D"))):
            y = 380 + i * 150
            ctext(cv, lab, 1200, y - 34, 28, cards.INK, anchor="lm")
            cv.paint([("rrect", 1200, y, 1580, y + 50, 12)], "#2A2430", None, outline=4, flat=True)
            cv.paint([("rrect", 1205, y + 5, 1205 + 370 * min(1, frac), y + 45, 9)], col, None, outline=0, flat=True)
    s2 = mk("S30", sh[1], envs.plate_card_backdrop, "card_bg", a2, None, Cam((1.0, 960, 540), (1.04, 960, 540)),
            texts=[dict(text=on[2], x=1390, y=720, size=80, t0=1.2)])

    def a3(cv, t, u):
        cards.panel(cv, 460, 200, 1460, 780)
        y = 640 + 20 * ease_out(clamp((t - 0.2) / 0.3))
        cv.paint([("poly", [(760, 700), (1160, 700), (1100, 520), (820, 520)])], "#3A3E48", cards.L_CARD, outline=6)
        cv.paint([("ellipse", 960, 480, 60, 50), ("ellipse", 960, 480, 30, 24, "sub")], "#3A3E48", cards.L_CARD,
                 outline=6)
        person(cv, cards.L_CARD, 960, y - 40, 0.42, "hero", armour="full", scarf=False, shadow=False)
    s3 = mk("S30", sh[2], envs.plate_card_backdrop, "card_bg", a3, None, Cam((1.0, 960, 540), (1.05, 960, 520)),
            texts=[dict(text=on[1], x=960, y=280, size=130, t0=0.25)],
            stamp=dict(x=1420, y=720, t0=-1, angle=-12, scale=0.7))

    def a4(cv, t, u):
        actor(cv, L_HALL, 960, 1980, 4.4, "hero", t, armour="full", expr="exhausted", sweat=True)
        cv.soft([("ellipse", 960, 760, 360, 180)], "#E8F0FF", blur=60, alpha=0.35 + 0.15 * math.sin(t * 3))
    s4 = mk("S30", sh[3], lambda: envs.blurred(envs.plate_medieval(), (300, 200, 1300, 762), 16), "medieval_soft", a4,
            envs.HALL_LIGHT, Cam((1.0, 960, 540), (1.05, 960, 560)))

    def a5(cv, t, u):
        step = (t * 0.9) % 1
        for s, ph in ((-1, 0), (1, 0.5)):
            lift = max(0, math.sin((step + ph) * 2 * math.pi)) * 80
            x = 960 + s * 220
            cv.paint([("capsule", (x, 200), (x, 820 - lift), 70, 60)], "#AEB8C6", L_HALL, outline=7)
            cv.paint([("ellipse", x + s * 30, 860 - lift, 120, 50)], "#7E8A9A", L_HALL, outline=7)
            cv.paint([("ellipse", x, 560 - lift * 0.5, 80, 60)], "#C9A24A", L_HALL, outline=6)
            if lift < 4:
                for i in range(4):
                    a = math.radians(200 + i * 45)
                    cv.flat([("line", [(x + math.cos(a) * 150, 880 + math.sin(a) * 50),
                                       (x + math.cos(a) * 200, 880 + math.sin(a) * 80)], 7)], "#FFE8A0")
    s5 = mk("S30", sh[4], envs.plate_medieval, "medieval", a5, envs.HALL_LIGHT, Cam((1.0, 960, 540),
                                                                                    (1.04, 960, 560)))
    return [s1, s2, s3, s4, s5]


# ==================================================================== S31: Agincourt (fact)
def hero_wheezing(cv, t, x=420, y=940, k=1.22):
    J = actor(cv, L_HALL, x, y, k, "hero", t, armour="full", expr="exhausted", sweat=True, facing=1,
              pose=dict(lean=34 + math.sin(t * 5) * 3, head=-18, armL=(20, -40), armR=(40, -50), legL=(-14, 6),
                        legR=(16, 4), look=(0.5, 0.6)))
    hx, hy = J["head"]
    wheeze(cv, hx + 60, hy + 10, t)


@scene("S31")
def s31(sc):
    sh = shots_of("S31")

    def a1(cv, t, u):
        hero_wheezing(cv, t)
        cv.particles("streak", 60, (860, 260, 1800, 800), seed=int(t * 12), size=(2, 5), color="#C8D0DA",
                     alpha=(0.2, 0.4), blur=0.3)
    s1 = mk("S31", sh[0], envs.plate_medieval_inset, "medieval_inset", a1, envs.HALL_LIGHT,
            Cam((1.0, 960, 540), (1.05, 1100, 540)),
            texts=[dict(text=sc["onscreen"][0], x=840, y=158, size=64, t0=0.1, anchor="lt")],
            stamp=dict(x=1680, y=730, t0=0.15, angle=-12, scale=0.85))

    def a2(cv, t, u):
        cv.particles("streak", 260, (0, 0, 1920, 1080), seed=int(t * 12), size=(3, 7), color="#C8D0DA",
                     alpha=(0.2, 0.5), blur=0.3)
        for i in range(8):   # arrows crossing the sky
            x = (i * 260 + t * 700) % 2200 - 140
            y = 80 + (i % 3) * 50 + ((i * 260 + t * 700) % 2200) * 0.06
            cv.flat([("line", [(x, y), (x - 44, y - 18)], 4)], "#2A2620")
    s2 = mk("S31", sh[1], envs.plate_battlefield, "battlefield", a2, None, Cam((1.1, 760, 560), (1.15, 1100, 520)),
            texts=[dict(text=sc["onscreen"][0], x=960, y=120, size=80, t0=0.0)],
            stamp=dict(x=1700, y=780, t0=-1, angle=-12, scale=0.7))

    def a3(cv, t, u):
        hero_wheezing(cv, t, 960, 1000, 1.45)
    s3 = mk("S31", sh[2], envs.plate_medieval, "medieval", a3, envs.HALL_LIGHT, Cam((1.1, 960, 600),
                                                                                    (1.18, 960, 620)))
    return [s1, s2, s3]


# ==================================================================== S32-S34: the stairs, the shutter
@scene("S32")
def s32(sc):
    sh = shots_of("S32")

    def a1(cv, t, u):
        J = actor(cv, envs.L_HERO_WARM, 960, 640, 1.08, "hero", t, armour="full", expr="exhausted", sweat=True,
                  pose=dict(lean=40, head=-25, armL=(20, -40), armR=(40, -50), legL=(-14, 6), legR=(16, 4)))
        hx, hy = J["head"]
        wheeze(cv, hx + 40, hy + 10, t, 0.8)
    s1 = mk("S32", sh[0], envs.plate_staircase, "stair_front", a1, envs.STAIR_LIGHT, Cam((1.7, 960, 480),
                                                                                         (1.6, 960, 470)))

    def a2(cv, t, u):
        shout = (t % 0.9) < 0.6
        J = actor(cv, envs.L_HERO_WARM, 760, 1160, 1.9, "okafor", t, expr="shock" if shout else "determined",
                  facing=1, pose=dict(armL=(-150, 120), armR=(150, -120), head=-10, look=(0.4, -1)))
        hx, hy = J["head"]
        if shout:
            for i in range(4):
                a = math.radians(-60 + i * 22)
                cv.flat([("line", [(hx + math.cos(a) * 140, hy + math.sin(a) * 140),
                                   (hx + math.cos(a) * 220, hy + math.sin(a) * 220)], 8)], "#F2EAE0")
    s2 = mk("S32", sh[1], envs.plate_staircase, "stair_front", a2, envs.STAIR_LIGHT, Cam((1.3, 900, 700),
                                                                                         (1.36, 920, 690)))
    return [s1, s2]


@scene("S33")
def s33(sc):
    sh = shots_of("S33")

    def a1(cv, t, u):
        for i, (x0, ph) in enumerate(((800, 0.0), (1100, 0.3))):
            tt = max(0, t - ph)
            y = -100 + tt * 420
            bounce = abs(math.sin(tt * 5)) * 30
            a = tt * 400 + i * 90
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            p0 = (x0 + ca * 90, y - bounce + sa * 90)
            p1 = (x0 - ca * 90, y - bounce - sa * 90)
            cv.paint([("capsule", p0, p1, 38, 30)], "#AEB8C6", envs.L_ZOMBIE, outline=6)
            if bounce < 6:
                cv.flat([("line", [(x0 - 120, y + 60), (x0 - 170, y + 80)], 6), ("line", [(x0 + 120, y + 60),
                                                                                         (x0 + 170, y + 80)], 6)],
                        "#FFE8A0")
    s1 = mk("S33", sh[0], envs.plate_stairs_overhead, "stair_overhead", a1, envs.OVER_LIGHT,
            Cam((1.05, 960, 540), (1.12, 960, 600)), twos=False,
            texts=[dict(text=sc["onscreen"][0], x=960, y=150, size=90, t0=0.4)])

    def a2(cv, t, u):
        push = math.sin(t * 5) * 30
        actor(cv, envs.L_HERO_WARM, 960 + push * 0.3, 1100, 1.8, "hero", t, armour=True, expr="determined",
              pose=dict(armL=(-120, -60 + push), armR=(120, 60 - push), lean=-6))
        for i, (bx, a) in enumerate(((560, 160), (760, 175), (1200, 190), (1380, 200))):
            reach_hand(cv, envs.L_ZOMBIE, (bx + math.sin(t * 4 + i) * 20, 1200), a, 1.7)
    s2 = mk("S33", sh[1], envs.plate_staircase, "stair_front", a2, envs.STAIR_LIGHT, Cam((1.6, 960, 600),
                                                                                         (1.65, 960, 600),
                                                                                         shake_amp=3))

    def a3(cv, t, u):
        if t < 1.1:   # Priya slams the red button
            cv.paint([("rrect", 640, 240, 1280, 840, 20)], "#C8C2B4", L_ROOM, outline=7)
            press = ease(clamp((t - 0.5) / 0.15))
            cv.paint([("ellipse", 960, 540, 170, 170)], "#E8E2D2", L_ROOM, outline=7)
            cv.paint([("ellipse", 960, 540 + press * 10, 130 - press * 8, 130 - press * 8)], "#E0242C", L_ROOM,
                     outline=7)
            ctext(cv, "FIRE SHUTTER", 960, 760, 54, "#2A1E1A")
            hx = 1500 - 520 * ease(clamp(t / 0.6))
            cv.paint([("capsule", (1980, 760), (hx, 560), 70, 60)], "#7A1F3D", L_ROOM, outline=7)
            cv.paint([("ellipse", hx - 20, 560, 70, 64)], "#C98E62", L_ROOM, outline=6)
        else:
            tt = t - 1.1
            for (x, y, k, i) in crowd_rows():
                cv.blit(zback_sprite(i, k), x, y - tt * 6 * k)
            yb = 76 + 610 * ease_out(clamp(tt / 0.35))
            envs.shutter(cv, envs.L_STAIR_BG, 120, 1800, -40, yb)
    s3 = mk("S33", sh[2], envs.plate_staircase, "stair_front", a3, envs.STAIR_LIGHT, Cam((1.0, 960, 540),
                                                                                         (1.04, 960, 520),
                                                                                         shake_amp=2), twos=False)
    return [s1, s2, s3]


@scene("S34")
def s34(sc):
    sh = shots_of("S34")

    def a1(cv, t, u):
        envs.shutter(cv, envs.L_STAIR_BG, 120, 1800, -40, 686)
        for px, ang in ((560, 70), (1360, -80)):
            cv.paint([("capsule", (px, 740), (px + (90 if ang > 0 else -90), 760), 6, 5)], "#D9AE4A", envs.L_STAIR_BG,
                     outline=3)
        velvet_rope(cv, envs.L_STAIR_BG, (650, 760), (1270, 770), 10)
        laugh = abs(math.sin(t * 9)) * 6
        actor(cv, envs.L_HERO_WARM, 960, 700 - laugh, 1.1, "hero", t, action="sit", armour=True, expr="relief",
              sweat=True, pose=dict(head=-6 + laugh))
    s1 = mk("S34", sh[0], envs.plate_staircase, "stair_front", a1, envs.STAIR_LIGHT, Cam((1.5, 960, 560),
                                                                                         (1.62, 960, 580)))
    return [s1]


# ==================================================================== S35 / S36: nights upstairs
@scene("S35")
def s35(sc):
    sh = shots_of("S35")

    def a1(cv, t, u):
        cards.panel(cv, 360, 140, 1560, 860, col="#1E2A40")
        floors = [(220, "#2F6FD0"), (420, "#2F6FD0"), (620, "#C0392B")]
        for i, (y, col) in enumerate(floors):
            k = ease_out((t - i * 0.25) / 0.3)
            cv.paint([("rrect", 460, y, 460 + 1000 * k, y + 170, 8)], col, cards.L_CARD, outline=5, alpha=0.9)
        cv.paint([("poly", [(440, 220), (960, 150), (1480, 220)])], "#5A6A8A", cards.L_CARD, outline=5)
        r = random.Random(35)
        for i in range(14):   # dots drifting on the ground floor
            x = 500 + (r.uniform(0, 900) + t * r.uniform(-60, 60)) % 920
            cv.paint([("ellipse", x, 740 + r.uniform(-40, 40), 12, 12)], "#8FA88A", None, outline=3, flat=True)
        for x in (700, 1050):   # three people icons upstairs
            cards.person_icon(cv, x, 380, 0.6, col="#F2E6C8")
    s1 = mk("S35", sh[0], envs.plate_card_backdrop, "card_bg", a1, None, Cam((1.0, 960, 520), (1.05, 960, 520)))

    def a2(cv, t, u):
        for i in range(5):
            x = 2000 - ((i * 420 + t * 120) % 2400)
            cv.blit(zombie_front_sprite(i, 0.9, int(t * 4 + i) % 4), x, 860)
    s2 = mk("S35", sh[1], envs.plate_gallery_night, "gallery_night", a2, envs.NIGHT_LIGHT, Cam((1.0, 960, 540),
                                                                                               (1.06, 960, 540)))

    def a3(cv, t, u):
        cv.paint([("rrect", 560, 780, 1360, 816, 8), ("rrect", 600, 816, 630, 900, 3), ("rrect", 1290, 816, 1320, 900,
                                                                                      3)],
                 "#5A3E28", L_ROOM, outline=5, tex=0.1)
        actor(cv, L_ROOM, 960, 780, 1.1, "hero", t, action="lie", expr="neutral", pose=dict(look=(0, -1)))
    s3 = mk("S35", sh[2], lambda: envs.plate_gallery_night(), "gallery_night", a3, envs.NIGHT_LIGHT,
            Cam((1.3, 960, 700), (1.4, 960, 700)))

    def a4(cv, t, u):
        cv.paint([("rrect", 260, 260, 1660, 900, 10)], "#3A2E36", L_ROOM, outline=6)
        for j in range(15):
            cx, cy = 460 + (j % 5) * 250, 400 + (j // 5) * 170
            cv.paint([("ellipse", cx, cy, 70, 70)], "#C9A24A", L_ROOM, outline=5)
            cv.paint([("ellipse", cx, cy, 44, 44), ("ellipse", cx, cy, 38, 38, "sub")], "#8A6A2A", None, outline=0,
                     flat=True)
        sx = -400 + t * 1100
        cv.soft([("ellipse", sx, 560, 420, 340)], "#000000", blur=60, alpha=0.7)
    s4 = mk("S35", sh[3], None, "black", a4, ("#6A74A0", [(960, 560, 900, "#8AA8E0", 0.4)]),
            Cam((1.0, 960, 560), (1.06, 960, 560)))
    return [s1, s2, s3, s4]


LANTERN = ("#4A5480", [(820, 760, 600, "#FFB860", 0.9)])


def lantern(cv, x, y, t):
    cv.soft([("ellipse", x, y - 40, 180, 160)], "#FFC870", blur=40, alpha=0.5 + 0.1 * math.sin(t * 11), add=True)
    cv.paint([("rrect", x - 30, y - 90, x + 30, y, 8)], "#3A3E48", L_ROOM, outline=4)
    cv.paint([("rrect", x - 22, y - 80, x + 22, y - 10, 6)], "#FFE8A0", None, outline=2, flat=True)


@scene("S36")
def s36(sc):
    sh = shots_of("S36")

    def a1(cv, t, u):
        lantern(cv, 820, 900, t)
        rub = math.sin(t * 5) * 10
        actor(cv, L_ROOM, 1080, 880, 1.25, "okafor", t, action="sit", expr="wince", facing=-1,
              pose=dict(armL=(-40 + rub, 40), armR=(30 - rub, -50), head=10))
    s1 = mk("S36", sh[0], envs.plate_gallery_night, "gallery_night", a1, LANTERN, Cam((1.4, 960, 700),
                                                                                      (1.45, 980, 700)))

    def a2(cv, t, u):
        L = L_ROOM
        cv.paint([("ellipse", 420, 520, 160, 160)], "#7A4A2A", L, outline=6, tex=0.12)   # round shield
        cv.paint([("ellipse", 420, 520, 40, 40)], "#C9A24A", L, outline=5)
        cv.paint([("capsule", (880, 900), (880, 220), 10, 10)], "#6A4A2A", L, outline=4)   # spear
        cv.paint([("poly", [(880, 140), (910, 230), (850, 230)])], "#AEB8C6", L, outline=4)
        cv.paint([("rrect", 1260, 300, 1520, 900, 120), ("ellipse", 1390, 360, 130, 110)], "#C9962E", L, outline=6)
        cv.paint([("ellipse", 1390, 380, 80, 90)], "#E8C46A", L, outline=4)
        for yy in range(500, 860, 50):
            cv.flat([("rrect", 1280, yy, 1500, yy + 18, 6)], "#1F4E8A")

    def spot(f, t, u):
        sx = 300 + 1200 * ease(u)
        sy = 520 + math.sin(t * 2) * 40
        yy, xx = np.mgrid[0:1080, 0:1920].astype(np.float32)
        m = np.clip(1 - np.sqrt((xx - sx) ** 2 + (yy - sy) ** 2) / 330, 0, 1) ** 0.8
        return f * (0.12 + 0.95 * m[..., None])
    s2 = mk("S36", sh[1], envs.plate_gallery_night, "gallery_night", a2, envs.NIGHT_LIGHT, Cam((1.0, 960, 540),
                                                                                               (1.04, 960, 540)),
            post=spot, twos=False)

    def a3(cv, t, u):
        lantern(cv, 1500, 900, t)
        cv.paint([("rrect", 600, 820, 1380, 880, 20)], "#22304F", L_ROOM, outline=5, tex=0.1)   # his coat
        person(cv, L_ROOM, 1000, 830 + 122 * 0.85 - 28 * 0.85, 0.85, "priya", blink=1.0, shadow=False,
                   pose=dict(lean=90, head=0, legL=(88, 0), legR=(92, 0), armL=(70, 0), armR=(80, 0)))
        ph = (t * 0.6) % 1
        ctext(cv, "z", 760 + ph * 60, 640 - ph * 120, 40 + ph * 20, "#C8D8FF", alpha=1 - ph)
    s3 = mk("S36", sh[2], envs.plate_gallery_night, "gallery_night", a3, ("#4A5480", [(1500, 760, 700, "#FFB860", 0.8)]),
            Cam((1.4, 1000, 760), (1.45, 1000, 760)))

    def a4(cv, t, u):
        lantern(cv, 400, 900, t)
        rise = ease(clamp(t / 1.2))
        cv.paint([("rrect", 760, 780, 1460, 816, 8)], "#5A3E28", L_ROOM, outline=5, tex=0.1)
        if rise < 0.5:
            actor(cv, L_ROOM, 1110, 780, 1.1, "hero", t, action="lie", expr="neutral")
        else:
            actor(cv, L_ROOM, 1110, 780, 1.1, "hero", t, action="sit", expr="neutral", facing=-1,
                  pose=dict(look=(-1, 0)))
    s4 = mk("S36", sh[3], envs.plate_gallery_night, "gallery_night", a4, ("#4A5480", [(400, 760, 700, "#FFB860", 0.7)]),
            Cam((1.35, 1000, 700), (1.4, 1000, 700)))
    return [s1, s2, s3, s4]
