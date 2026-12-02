"""Day 3-6, the radiator and the cistern: S12-S19."""
import math
import random

import numpy as np

import cards
import envs
from act import actor
from anim import Cam, clamp, ease, ease_out, wobble
from episode import scene, shots_of
from props import beam, ctext, flashlight
from sc_ch1 import L_ROOM, bottle_spr, mk

CAFE_DARK = envs.CAFE_DARK


def cafe_dark():
    return envs.plate_cafe(power=False)


def sandwich(cv, x, y, s=1.0, bite=0.0):
    pts = [(x - 60 * s, y), (x + 60 * s, y), (x, y - 70 * s)]
    cv.paint([("poly", pts)], "#F2D8A0", L_ROOM, outline=4 * s, tex=0.1)
    cv.flat([("poly", [(x - 52 * s, y - 4 * s), (x + 52 * s, y - 4 * s), (x + 46 * s, y - 14 * s),
                       (x - 46 * s, y - 14 * s)])], "#5AB04A")
    if bite > 0:
        cv.paint([("ellipse", x, y - 70 * s, 26 * s * bite, 22 * s * bite)], "#4A3432", None, outline=0, flat=True)


def bucket(cv, L, x, y, s=1.0, water="#6A6A4A", level=0.7):
    cv.paint([("poly", [(x - 60 * s, y - 110 * s), (x + 60 * s, y - 110 * s), (x + 46 * s, y), (x - 46 * s, y)])],
             "#9AA4B2", L, outline=5 * s, tex=0.06)
    cv.paint([("ellipse", x, y - 110 * s, 60 * s, 14 * s)], water, None, outline=4 * s, flat=True)
    cv.flat([("line", [(x - 60 * s, y - 112 * s), (x - 40 * s, y - 170 * s), (x + 40 * s, y - 170 * s),
                       (x + 60 * s, y - 112 * s)], 4 * s)], "#5A5E68")


# ==================================================================== S12
@scene("S12")
def s12(sc):
    sh = shots_of("S12")

    def blackout(t0):
        def post(f, t, u):
            if t < t0:
                return f
            dt = t - t0
            flick = 1.0 if dt > 0.5 else (0.3 if int(dt * 20) % 3 == 0 else 1.0)
            dark = 0.32 + 0.68 * (1 - clamp(dt * 3)) * (1 - flick * 0.6)
            emer = np.array([0.55, 1.0, 0.7], np.float32)   # green emergency glow
            return f * dark * (0.75 + 0.25 * emer)
        return post

    def a1(cv, t, u):
        actor(cv, L_ROOM, 1040, 900, 1.1, "hero", t, expr="shock" if t > 1.0 else "neutral",
              pose=dict(look=(0, -1), head=-8))
    s1 = mk("S12", sh[0], envs.plate_cafe, "cafe", a1, envs.CAFE_LIGHT, Cam((1.0, 960, 540), (1.06, 960, 520)),
            post=blackout(0.8), twos=False)

    def a2(cv, t, u):
        pass

    def fridge_post(f, t, u):
        k = clamp((t - 1.0) / 0.4)
        flick = 0.4 if 0.9 < t < 1.2 and int(t * 30) % 2 else 1.0
        return f * (1 - 0.6 * k) * flick
    s2 = mk("S12", sh[1], envs.plate_cafe, "cafe", a2, envs.CAFE_LIGHT, Cam((1.9, 1420, 400), (2.0, 1420, 420)),
            post=fridge_post, twos=False)

    beats = [("neutral", "BREAKFAST"), ("deadpan", "LUNCH"), ("wince", "DINNER")]

    def a3(cv, t, u):
        b = min(2, int(t / (sh[2]["dur"] / 3)))
        tt = t - b * sh[2]["dur"] / 3
        expr = beats[b][0]
        chew = abs(math.sin(tt * 9))
        cv.paint([("rrect", 380, 760, 1540, 800, 8)], "#6A4A32", L_ROOM, outline=5)
        for i, (who, x, f) in enumerate((("hero", 700, 1), ("okafor", 1220, -1))):
            J = actor(cv, L_ROOM, x, 1080, 1.45, who, t + i, expr=expr if who == "hero" else ["neutral", "deadpan",
                                                                                               "exhausted"][b],
                      facing=f, pose=dict(armR=(150, -40) if f > 0 else (40, 60), armL=(-40, -60) if f > 0 else
                                          (-150, 40)))
            hand = J["haR"] if f > 0 else J["haL"]
            sandwich(cv, hand[0], hand[1] + 10, 1.0, bite=chew * 0.6)
    s3 = mk("S12", sh[2], cafe_dark, "cafe_dark", a3, CAFE_DARK, Cam((1.1, 960, 640), (1.18, 960, 640)))
    s3.cam = Cam((1.1, 960, 640), (1.18, 960, 640))
    return [s1, s2, s3]


# ==================================================================== S13
@scene("S13")
def s13(sc):
    sh = shots_of("S13")

    def a1(cv, t, u):
        cv.paint([("rrect", 160, 700, 1760, 760, 8)], "#7A5A3A", L_ROOM, outline=5, tex=0.1)
        for i in range(12):
            if t > 0.1 + i * 0.08:
                cv.blit(bottle_spr(1.6), 260 + i * 128, 704)
    s1 = mk("S13", sh[0], lambda: envs.blurred(envs.plate_cafe(power=False), (200, 200, 1400, 875), 14),
            "cafe_dark_soft", a1, CAFE_DARK, Cam((1.0, 960, 560), (1.1, 960, 600)),
            texts=[dict(text=sc["onscreen"][1], x=960, y=230, size=110, t0=0.4)])

    def a2(cv, t, u):
        knock = (t * 2.2) % 1
        hit = knock < 0.25
        J = actor(cv, L_ROOM, 1180, 900, 1.1, "okafor", t, expr="determined", facing=-1,
                  pose=dict(armL=(-120, -50 if hit else -10), look=(-1, 0.5), lean=-8))
        if hit:
            for i in range(4):
                a = math.radians(-60 + i * 40)
                x0, y0 = 1070, 560
                cv.flat([("line", [(x0 + math.cos(a) * 40, y0 + math.sin(a) * 40),
                                   (x0 + math.cos(a) * 80, y0 + math.sin(a) * 80)], 5)], "#F2EAE0")
    s2 = mk("S13", sh[1], cafe_dark, "cafe_dark", a2, CAFE_DARK, Cam((1.45, 1000, 560), (1.5, 1000, 580)))

    def a3(cv, t, u):
        actor(cv, L_ROOM, 960, 1500, 3.0, "hero", t, expr="neutral", facing=-1,
              pose=dict(look=(-1, 0.6), head=-6))
        if t > 0.8:   # thought bubble with a water drop
            k = ease_out((t - 0.8) / 0.3)
            for i, (x, y, r) in enumerate(((620, 400, 18), (560, 330, 28))):
                cv.paint([("ellipse", x, y, r * k, r * k)], "#F2F2F2", None, outline=4, flat=True)
            cv.paint([("ellipse", 420, 200, 150 * k, 110 * k)], "#F2F2F2", None, outline=5, flat=True)
            cv.paint([("ellipse", 420, 220, 34 * k, 40 * k), ("poly", [(392, 210), (420, 140 + (1 - k) * 60),
                                                                       (448, 210)])], "#3FA9F5", None, outline=4,
                     flat=True)
    s3 = mk("S13", sh[2], lambda: envs.blurred(envs.plate_cafe(power=False), (500, 200, 1400, 706), 16),
            "cafe_dark_soft2", a3, CAFE_DARK, Cam((1.0, 960, 540), (1.06, 960, 560)))
    return [s1, s2, s3]


# ==================================================================== S14: choice
def ill_radiator(cv, cx, cy):
    envs.radiator(cv, cards.L_CARD, cx, cy + 50, w=220, h=100)
    cv.paint([("ellipse", cx + 140, cy + 70, 8, 11)], "#A8643A", None, outline=2, flat=True)


def ill_torch(cv, cx, cy):
    flashlight(cv, cards.L_CARD, (cx - 40, cy), 100, 1.6)
    cv.soft([("poly", [(cx + 20, cy), (cx + 260, cy - 80), (cx + 260, cy + 80)])], "#FFE7A8", blur=10, alpha=0.6,
            add=True)


@scene("S14")
def s14(sc):
    sh = shots_of("S14")
    a, b = sc["onscreen"]

    def a1(cv, t, u):
        cards.choice_cards(cv, t, a, b, ill_radiator, ill_torch)
        cards.clock_tick(cv, 960, 760, t, 1.2)
    s1 = mk("S14", sh[0], envs.plate_card_backdrop, "card_bg", a1, None, Cam((1.0, 960, 540), (1.03, 960, 540)))

    def a2(cv, t, u):
        envs.radiator(cv, L_ROOM, 760, 900, w=1200, h=560)
        cv.paint([("rrect", 1350, 560, 1560, 620, 10)], "#8E7A5A", L_ROOM, outline=6)
        cv.paint([("ellipse", 1600, 590, 70, 70)], "#A8343A", L_ROOM, outline=6)
        ph = (t * 0.9) % 1
        cv.paint([("ellipse", 1440, 640 + ph * 300, 14, 20)], "#A8643A", None, outline=3, flat=True)
        cv.paint([("ellipse", 1440, 640, 12 * (1 - ph), 10 * (1 - ph))], "#A8643A", None, outline=2, flat=True)
    s2 = mk("S14", sh[1], lambda: envs.blurred(envs.plate_cafe(power=False), (500, 380, 1300, 830), 16),
            "cafe_dark_soft3", a2, CAFE_DARK, Cam((1.0, 960, 540), (1.08, 1100, 560)))
    from sc_ch1 import choice_hold
    return [s1, s2, choice_hold("S14", sh[2], a, b, ill_radiator, ill_torch)]


# ==================================================================== S15: fact, radiator water
@scene("S15")
def s15(sc):
    sh = shots_of("S15")

    def a1(cv, t, u):
        cards.panel(cv, 360, 200, 1560, 820)
        envs.radiator(cv, cards.L_CARD, 960, 700, w=560, h=280)
        cards.red_x(cv, 960, 560, 1.6, k=clamp((t - 0.5) / 0.5))
    s1 = mk("S15", sh[0], envs.plate_card_backdrop, "card_bg", a1, None, Cam((1.0, 960, 540), (1.05, 960, 540)),
            stamp=dict(x=1380, y=320, t0=0.15, angle=-12, scale=0.85))

    def a2(cv, t, u):
        push = ease(clamp((t - 0.6) / 0.8))
        bucket(cv, L_ROOM, 900 + push * 260, 900, 1.6, water="#8A6A3A")
        actor(cv, L_ROOM, 560, 1080, 1.4, "hero", t, expr="wince", facing=1,
              pose=dict(armR=(80 + push * 10, 0), look=(1, 0.6), lean=6))
    s2 = mk("S15", sh[1], cafe_dark, "cafe_dark", a2, CAFE_DARK, Cam((1.2, 860, 640), (1.25, 900, 660)))
    return [s1, s2]


# ==================================================================== S16: archive plans, the 1889 cistern
@scene("S16")
def s16(sc):
    sh = shots_of("S16")

    def a1(cv, t, u):
        J = actor(cv, L_ROOM, 380, 1040, 1.3, "hero", t, action="creep", expr="determined", facing=1,
                  pose=dict(armR=(80, 10)), dx=30)
        lens = flashlight(cv, L_ROOM, J["haR"], 100, 1.3)
        tx = 820 + 440 * ease(t / sh[0]["dur"])
        beam(cv, lens, (tx, 560), 140, alpha=0.4)
    s1 = mk("S16", sh[0], envs.plate_plan_chest, "plan_chest", a1, envs.ARCH_DARK,
            Cam((1.0, 960, 540), (1.08, 1000, 520)))

    def a2(cv, t, u):
        k = ease_out(t / 0.6)
        x0, x1 = 960 - 760 * k, 960 + 760 * k
        cv.paint([("rrect", x0, 180, x1, 860, 6)], "#2F5FA8", cards.L_CARD, outline=6, tex=0.08, rim=0)
        if k > 0.95:
            for gx in range(240, 1700, 60):
                cv.flat([("line", [(gx, 190), (gx, 850)], 1)], "#5A8AD0", alpha=0.6)
            for gy in range(200, 850, 60):
                cv.flat([("line", [(210, gy), (1710, gy)], 1)], "#5A8AD0", alpha=0.6)
            cv.paint([("rrect", 420, 280, 1500, 760, 4), ("rrect", 426, 286, 1494, 754, 4, "sub")], "#E8F0FF", None,
                     outline=0, flat=True)
            ctext(cv, "COURTYARD", 960, 330, 36, "#E8F0FF")
            draw = clamp((t - 0.7) / 0.8)
            cv.paint([("ellipse", 960, 540, 220 * draw + 1, 150 * draw + 1), ("ellipse", 960, 540, 214 * draw,
                                                                                144 * draw, "sub")], "#FFFFFF",
                     None, outline=0, flat=True)
            if t > 1.4:
                ctext(cv, "RAINWATER CISTERN, 1889", 960, 730, 44, "#FFFFFF")
    s2 = mk("S16", sh[1], envs.plate_card_backdrop, "card_bg", a2, None, Cam((1.0, 960, 540), (1.06, 960, 520)),
            texts=[dict(text=sc["onscreen"][0], x=1560, y=120, size=110, t0=1.5)])

    def a3(cv, t, u):
        actor(cv, envs.L_room(key=(0, 1), key_col="#FFE0A0", rim_col="#4A6AD0"), 960, 1560, 3.2,
              "hero", t, expr="relief", facing=0, pose=dict(look=(0, 0.3)))
    s3 = mk("S16", sh[2], lambda: envs.blurred(envs.plate_plan_chest(), (500, 200, 1400, 706), 18),
            "plan_chest_soft", a3, ("#6A6A90", [(960, 1080, 700, "#FFC870", 0.7)]),
            Cam((1.0, 960, 540), (1.07, 960, 560)))
    return [s1, s2, s3]


# ==================================================================== S17: haul, boil, fact
@scene("S17")
def s17(sc):
    sh = shots_of("S17")

    def a1(cv, t, u):
        up = ease(t / sh[0]["dur"])
        by = 760 - up * 260
        cv.flat([("line", [(960, 120), (960, by - 160)], 6)], "#C8B48A")
        bucket(cv, L_ROOM, 960, by, 1.3, water="#7A7A52")
        for i in range(3):
            ph = (t * 1.5 + i / 3) % 1
            cv.paint([("ellipse", 930 + i * 30, by + ph * 200, 6, 9)], "#7A7A52", None, outline=2, flat=True)
        cv.paint([("rrect", 700, 690, 1220, 760, 0)], "#0E0E14", None, outline=0, flat=True, alpha=0.0)
    s1 = mk("S17", sh[0], envs.plate_courtyard, "courtyard", a1, envs.YARD_LIGHT, Cam((1.1, 960, 520),
                                                                                      (1.16, 960, 480)))

    def a2(cv, t, u):
        for i in range(10):   # blue gas flame ring
            a = i / 10 * 2 * math.pi
            fx = 960 + math.cos(a) * 150
            h = 40 + wobble(t, 8, i) * 10
            cv.paint([("poly", [(fx - 14, 800), (fx, 800 - h), (fx + 14, 800)])], "#4A8AFF", None, outline=0,
                     flat=True)
        cv.soft([("ellipse", 960, 790, 220, 40)], "#6AA8FF", blur=20, alpha=0.6, add=True)
        cv.paint([("rrect", 720, 520, 1200, 780, 30), ("rrect", 1200, 580, 1340, 610, 8)], "#AEB8C6", L_ROOM,
                 outline=6, tex=0.06)
        cv.paint([("ellipse", 960, 520, 240, 40)], "#8A8A5A", None, outline=5, flat=True)
        for i in range(8):   # rolling boil bubbles
            ph = (t * 3 + i * 0.37) % 1
            cv.paint([("ellipse", 760 + i * 58, 520 - ph * 10, 10 + ph * 10, 8 + ph * 6)], "#C8C8A0", None,
                     outline=2, flat=True)
        for i in range(4):
            ph = (t * 0.8 + i / 4) % 1
            cv.soft([("ellipse", 860 + i * 70 + math.sin(t * 2 + i) * 30, 460 - ph * 300, 40 + ph * 60, 30 + ph * 40)],
                    "#F2F2F2", blur=18, alpha=0.4 * (1 - ph))
        secs = max(0, 60 - int(t * 20))   # timer counts down 1:00 (sped up)
        cards.panel(cv, 1380, 200, 1760, 380, col="#22252C", shadow=True)
        ctext(cv, f"{secs // 60}:{secs % 60:02d}", 1570, 290, 96, "#FF5A3A")
    s2 = mk("S17", sh[1], envs.plate_hob, "hob", a2, envs.HOB_LIGHT, Cam((1.0, 960, 540), (1.06, 960, 560)),
            twos=False)

    def a3(cv, t, u):
        cards.panel(cv, 360, 180, 1560, 740)
        ctext(cv, "1 MINUTE", 960, 380, 120, cards.INK)
        ctext(cv, "ROLLING BOIL", 960, 520, 100, "#2F6FD0")
        for i in range(6):
            ph = (t * 2 + i * 0.3) % 1
            cv.paint([("ellipse", 620 + i * 130, 650 - ph * 30, 18 + ph * 10, 14 + ph * 8)], "#9FDBFF", None,
                     outline=3, flat=True)
    s3 = mk("S17", sh[2], envs.plate_card_backdrop, "card_bg", a3, None, Cam((1.0, 960, 540), (1.04, 960, 540)),
            stamp=dict(x=1420, y=300, t0=0.15, angle=-12, scale=0.8),
            texts=[dict(text=sc["onscreen"][1], x=960, y=790, size=70, t0=0.5)])
    return [s1, s2, s3]


# ==================================================================== S18
@scene("S18")
def s18(sc):
    sh = shots_of("S18")

    def mug(cv, x, y):
        cv.paint([("rrect", x - 44, y - 90, x + 44, y, 10), ("ellipse", x + 52, y - 46, 22, 30),
                  ("ellipse", x + 52, y - 46, 12, 20, "sub")], "#8EA0B4", L_ROOM, outline=5)
        cv.flat([("ellipse", x, y - 90, 44, 10)], "#C8E8F8")

    def a1(cv, t, u):
        k = ease(clamp((t - 0.6) / 0.5)) - ease(clamp((t - 1.3) / 0.4)) * 0.3
        for who, x, f in (("hero", 560, 1), ("okafor", 1360, -1)):
            J = actor(cv, L_ROOM, x, 1180, 1.6, who, t, expr="relief", facing=f,
                      pose=dict(armR=(150 - 30 * k, -40) if f > 0 else (40, 60),
                                armL=(-40, -60) if f > 0 else (-150 + 30 * k, 40)))
            hand = J["haR"] if f > 0 else J["haL"]
            mug(cv, hand[0], hand[1] + 30)
            for i in range(3):
                ph = (t * 0.7 + i / 3) % 1
                cv.soft([("ellipse", hand[0] + math.sin(t * 2 + i) * 14, hand[1] - 90 - ph * 160, 18 + ph * 26,
                          14 + ph * 20)], "#F2F2F2", blur=10, alpha=0.5 * (1 - ph))
        if 1.05 < t < 1.3:
            for i in range(5):
                a = math.radians(-90 + (i - 2) * 30)
                cv.flat([("line", [(960 + math.cos(a) * 60, 520 + math.sin(a) * 60),
                                   (960 + math.cos(a) * 110, 520 + math.sin(a) * 110)], 6)], "#FFE8A0")
    s1 = mk("S18", sh[0], cafe_dark, "cafe_dark", a1, CAFE_DARK, Cam((1.1, 960, 560), (1.16, 960, 560)),
            texts=[dict(text=sc["onscreen"][0], x=960, y=150, size=100, t0=0.1)])
    return [s1]


# ==================================================================== S19: rehook, the knocking
@scene("S19")
def s19(sc):
    sh = shots_of("S19")

    def eg_dark():
        return envs.plate_egypt(torch=False)

    s1 = mk("S19", sh[0], eg_dark, "egypt_dark", None, None, Cam((1.0, 700, 540), (1.12, 760, 520)))
    s2 = mk("S19", sh[1], eg_dark, "egypt_dark", None, None, Cam((1.5, 1560, 520), (1.65, 1560, 520)))

    def a3(cv, t, u):
        knock = [0.1, 0.5, 0.9]
        for k0 in knock:
            if 0 <= t - k0 < 0.15:
                x0, x1, y0, y1 = envs.DOOR
                for i in range(6):
                    a = math.radians(-80 + i * 32)
                    cv.flat([("line", [(1560 + math.cos(a) * 180, 545 + math.sin(a) * 300),
                                       (1560 + math.cos(a) * 230, 545 + math.sin(a) * 360)], 5)], "#E8E2D2")
        cv.particles("dust", int(20 + 60 * clamp(t / 1.2)), (1380, 260 + t * 120, 1740, 300 + t * 300), seed=int(t * 12),
                     size=(1.2, 3), color="#D8C8A8", alpha=(0.4, 0.9), blur=0.4)

    def shake_cam():
        return Cam((1.8, 1560, 500), (1.85, 1560, 500), shake_amp=3)
    s3 = mk("S19", sh[2], eg_dark, "egypt_dark", a3, envs.EGYPT_DARK, shake_cam(), twos=False)
    return [s1, s2, s3]
