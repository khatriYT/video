"""Day 14-30 and the ending: S37-S62."""
import math
import random

import numpy as np

import cards
import envs
from act import actor
from anim import Cam, clamp, ease, ease_out, wobble
from episode import scene, shots_of
from props import beam, ctext, fire, flashlight, halberd, reach_hand, smoke
from rig import person
from sc_ch1 import L_ROOM, bottle_spr, mk
from sc_ch2 import CAFE_DARK, bucket, cafe_dark
from sc_ch3 import L_HALL, L_TORCH, crisp_bag, zombie_front_sprite

LR = envs.L_ROOF


def porthole_door(cv, L, cx, cy, s=1.0, open_k=0.0):
    w, h = 300 * s, 620 * s
    cv.paint([("rrect", cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 10 * s)], "#6A6E7A", L, outline=6 * s,
             tex=0.06)
    cv.paint([("ellipse", cx, cy - 120 * s, 80 * s, 80 * s)], "#1E2636", None, outline=7 * s, flat=True)
    cv.paint([("rrect", cx - w / 2 + 20 * s, cy + 80 * s, cx + w / 2 - 20 * s, cy + 110 * s, 8 * s)], "#AEB8C6", L,
             outline=4 * s)


# ==================================================================== S37-S42: the black knife
@scene("S37")
def s37(sc):
    sh = shots_of("S37")

    def a1(cv, t, u):
        x = -200 + 1100 * ease_out(clamp(t / 1.2))
        actor(cv, L_ROOM, x, 980, 1.3, "priya", t, action="run" if t < 1.2 else "idle", facing=1, expr="shock",
              outfit=dict(top="#7A1F3D"))
        actor(cv, L_ROOM, 1400, 980, 1.3, "hero", t, expr="fear", facing=-1, pose=dict(look=(-1, 0)))
        if t > 1.2:
            cv.paint([("ellipse", x, 980 - 1.3 * 260, 70, 70)], "#E8F0E8", None, outline=0, flat=True, alpha=0.0)

    def pale(f, t, u):
        return f
    s1 = mk("S37", sh[0], envs.plate_gallery_night, "gallery_night", a1, envs.NIGHT_LIGHT,
            Cam((1.1, 960, 640), (1.15, 1000, 640)), texts=[dict(text=sc["onscreen"][0], x=960, y=150, size=100,
                                                                 t0=0.1)], post=pale)

    def a2(cv, t, u):
        for i in range(4):
            cv.paint([("rrect", 1100 + i * 90, 640, 1170 + i * 90, 760, 10)], "#AEB8C6", L_ROOM, outline=4)
        x = 1050 + math.sin(t * 0.8) * 120
        cv.blit(zombie_front_sprite(3, 1.2, int(t * 4) % 4), x, 900)

    def porthole(f, t, u):
        yy, xx = np.mgrid[0:1080, 0:1920].astype(np.float32)
        d = np.sqrt((xx - 960) ** 2 + (yy - 540) ** 2)
        m = (d < 420).astype(np.float32)
        ring = ((d >= 420) & (d < 470)).astype(np.float32)
        door = np.array([0.36, 0.38, 0.42], np.float32)
        return f * m[..., None] + door * (1 - m[..., None]) * 0.8 + ring[..., None] * 0.1
    s2 = mk("S37", sh[1], cafe_dark, "cafe_dark", a2, CAFE_DARK, Cam((1.5, 1180, 620), (1.55, 1200, 620)),
            post=porthole)
    return [s1, s2]


@scene("S38")
def s38(sc):
    sh = shots_of("S38")

    def a1(cv, t, u):
        lift = ease(clamp(t / 1.0)) * (1 - ease(clamp((t - 1.2) / 0.3)))
        J = actor(cv, L_HALL, 900, 1000, 1.35, "hero", t, expr="wince" if lift > 0.3 else "shock", sweat=True,
                  pose=dict(armL=(-140 * lift - 20, -20), armR=(140 * lift + 20, 20), lean=-4 * lift))
        hl, hr = J["haL"], J["haR"]
        mx, my = (hl[0] + hr[0]) / 2, (hl[1] + hr[1]) / 2
        tip = (mx + 420, my - 380 * lift + 200 * (1 - lift))
        cv.paint([("capsule", (mx, my), tip, 16, 6)], "#C8D0DA", L_HALL, outline=5)
        cv.paint([("capsule", (mx - 60, my + 40), (mx + 60, my - 40), 10, 10)], "#C9A24A", L_HALL, outline=4)
        if t > 1.4:
            for i in range(5):
                a = math.radians(200 + i * 35)
                cv.flat([("line", [(tip[0] + math.cos(a) * 60, tip[1] + math.sin(a) * 30),
                                   (tip[0] + math.cos(a) * 120, tip[1] + math.sin(a) * 60)], 8)], "#FFE8A0")
    s1 = mk("S38", sh[0], envs.plate_medieval, "medieval", a1, envs.HALL_LIGHT, Cam((1.15, 1000, 620),
                                                                                    (1.2, 1000, 640)), twos=False)

    def a2(cv, t, u):
        actor(cv, L_HALL, 960, 1700, 3.2, "hero", t, expr="wince", pose=dict(armR=(170, -150), look=(0.3, 0)))
    s2 = mk("S38", sh[1], lambda: envs.blurred(envs.plate_medieval(), (500, 200, 1400, 706), 16), "medieval_soft2",
            a2, envs.HALL_LIGHT, Cam((1.0, 960, 540), (1.05, 960, 540)))
    return [s1, s2]


@scene("S39")
def s39(sc):
    sh = shots_of("S39")

    def a1(cv, t, u):
        J = actor(cv, L_TORCH, 420, 980, 1.2, "priya", t, expr="determined", facing=1,
                  pose=dict(armR=(110, -10), look=(1, -0.2)))
        lens = flashlight(cv, L_TORCH, J["haL"], 70, 1.0)
        beam(cv, lens, (960, 520), 200, alpha=0.35)
        envs.obsidian_blade(cv, L_TORCH, 960, 520, 0.9)
    s1 = mk("S39", sh[0], envs.plate_aztec, "aztec", a1, envs.AZTEC_LIGHT, Cam((1.05, 760, 580), (1.12, 820, 560)))

    def a2(cv, t, u):
        envs.obsidian_blade(cv, L_TORCH, 900, 560, 3.6, glint=ease(clamp((t - 0.4) / 1.2)))
    s2 = mk("S39", sh[1], lambda: envs.blurred(envs.plate_aztec(), (700, 300, 1300, 638), 14), "aztec_soft", a2,
            envs.AZTEC_LIGHT, Cam((1.0, 960, 540), (1.08, 960, 540)))
    return [s1, s2]


@scene("S40")
def s40(sc):
    sh = shots_of("S40")
    label = sc["onscreen"][1]   # '~3 nm EDGE'

    def a1(cv, t, u):
        cards.panel(cv, 200, 160, 1720, 860)
        for i, (cx, name, jag) in enumerate(((580, "STEEL", True), (1340, "OBSIDIAN", False))):
            k = ease_out((t - 0.2 - i * 0.4) / 0.4)
            if k <= 0:
                continue
            cv.paint([("ellipse", cx, 500, 300 * k, 300 * k)], "#E8F0F4", cards.L_CARD, outline=8)
            pts = [(cx - 260 * k, 400)]
            r = random.Random(4)
            for j in range(26):
                x = cx - 260 * k + j * 20 * k
                pts.append((x, 560 + (r.uniform(-28, 28) if jag else 0) * k))
            pts += [(cx + 260 * k, 400)]
            cv.paint([("poly", pts)], "#8E96A6" if jag else "#14121C", cards.L_CARD, outline=4)
            ctext(cv, name, cx, 840 - 20, 50, cards.INK)
    s1 = mk("S40", sh[0], envs.plate_card_backdrop, "card_bg", a1, None, Cam((1.0, 960, 540), (1.04, 960, 540)),
            stamp=dict(x=1560, y=240, t0=0.15, angle=-12, scale=0.8))

    def a2(cv, t, u):
        cards.panel(cv, 360, 200, 1560, 760)
        k = ease_out((t - 0.2) / 0.5)
        cv.paint([("poly", [(500, 600), (1300 * k + 500 * (1 - k), 600), (1420 * k + 500 * (1 - k), 560),
                            (1300 * k + 500 * (1 - k), 520), (500, 520)])], "#14121C", cards.L_CARD, outline=5)
        cv.flat([("line", [(1380, 470), (1430, 540)], 4), ("line", [(1380, 650), (1430, 580)], 4)], "#D7263D")
    s2 = mk("S40", sh[1], envs.plate_card_backdrop, "card_bg", a2, None, Cam((1.0, 960, 540), (1.06, 1100, 540)),
            texts=[dict(text=label, x=960, y=280, size=110, t0=0.3), dict(text="~3 NANOMETRES", x=960, y=800,
                                                                          size=60, t0=0.9)])

    def a3(cv, t, u):
        envs.obsidian_blade(cv, L_TORCH, 960, 520, 0.9, glint=(t * 0.4) % 1)
        cv.soft([("ellipse", 1430 + math.sin(t) * 40, 490, 220, 160)], "#FFE7A8", blur=40, alpha=0.45, add=True)
    s3 = mk("S40", sh[2], envs.plate_aztec, "aztec", a3, envs.AZTEC_LIGHT, Cam((1.5, 1200, 500), (1.6, 1300, 500)))
    return [s1, s2, s3]


@scene("S41")
def s41(sc):
    sh = shots_of("S41")

    def a1(cv, t, u):
        J = actor(cv, L_TORCH, 960, 1500, 3.0, "hero", t, expr="determined", pose=dict(armR=(160, -30), look=(0.6, -1)))
        envs.obsidian_blade(cv, L_TORCH, J["haR"][0] + 80, J["haR"][1] - 40, 2.0, glint=ease(clamp(t / 1.8)))
    s1 = mk("S41", sh[0], lambda: envs.blurred(envs.plate_aztec(), (500, 200, 1400, 706), 18), "aztec_soft2", a1,
            envs.AZTEC_LIGHT, Cam((1.0, 960, 540), (1.05, 960, 520)),
            texts=[dict(text=sc["onscreen"][0], x=960, y=150, size=110, t0=0.4)])

    def a2(cv, t, u):
        k = ease(t / sh[1]["dur"])
        cv.paint([("rrect", 640, 120, 1280, 1080, 0)], "#06060A", None, outline=0, flat=True)
        w = 640 * (1 - 0.35 * k)
        cv.paint([("rrect", 640, 120, 640 + w, 1080, 6)], "#6A6E7A", L_ROOM, outline=7, tex=0.06)
        cv.paint([("ellipse", 640 + w * 0.5, 340, 90 * (1 - 0.35 * k), 90)], "#1E2636", None, outline=7, flat=True)
    s2 = mk("S41", sh[1], cafe_dark, "cafe_dark", a2, CAFE_DARK, Cam((1.0, 960, 560), (1.06, 960, 560)))
    return [s1, s2]


@scene("S42")
def s42(sc):
    sh = shots_of("S42")

    def a1(cv, t, u):
        porthole_door(cv, L_ROOM, 960, 560, 1.5)
        if t > 0.5:   # a shadow lunges across the porthole, then one thud
            sx = 700 + (t - 0.5) * 900
            cv.soft([("ellipse", sx, 380, 90, 110)], "#000000", blur=10, alpha=0.8)
        if 0.9 < t < 1.1:
            for i in range(6):
                a = math.radians(i * 60)
                cv.flat([("line", [(960 + math.cos(a) * 280, 560 + math.sin(a) * 380),
                                   (960 + math.cos(a) * 340, 560 + math.sin(a) * 440)], 8)], "#F2EAE0")
    s1 = mk("S42", sh[0], envs.plate_gallery_night, "gallery_night", a1, envs.NIGHT_LIGHT,
            Cam((1.0, 960, 540), (1.04, 960, 540), shake_amp=2), twos=False)

    def a2(cv, t, u):
        J = actor(cv, L_ROOM, 760 + t * 60, 980, 1.3, "hero", t, expr="relief", facing=1,
                  pose=dict(armR=(150, -100), armL=(-20, 10)))
        envs.obsidian_blade(cv, L_ROOM, J["haL"][0], J["haL"][1] + 10, 0.6)
        actor(cv, L_ROOM, 1360, 980, 1.0, "priya", t, expr="relief", facing=-1)
    s2 = mk("S42", sh[1], envs.plate_cafe, "cafe", a2, envs.CAFE_LIGHT, Cam((1.1, 1060, 620), (1.15, 1060, 620)))
    return [s1, s2]


# ==================================================================== S43-S45: Okafor's knee
@scene("S43")
def s43(sc):
    sh = shots_of("S43")

    def a1(cv, t, u):
        fall = ease(clamp((t - 0.6) / 0.5))
        actor(cv, envs.L_HERO_WARM, 960, 820 + 40 * fall, 1.3, "okafor", t, expr="wince",
              action="sit" if fall > 0.5 else "limp", pose=dict(armL=(30, 40), armR=(-20, -40), head=10 * fall))
    s1 = mk("S43", sh[0], envs.plate_staircase, "stair_front", a1, envs.STAIR_LIGHT, Cam((1.35, 960, 700),
                                                                                         (1.45, 960, 720)),
            texts=[dict(text=sc["onscreen"][0], x=960, y=150, size=100, t0=0.1)])

    def a2(cv, t, u):
        J = actor(cv, envs.L_HERO_WARM, 900, 860, 2.4, "okafor", t, action="sit", expr="determined", facing=1,
                  pose=dict(armR=(150, -30), armL=(-30, 120)))
        h = J["haR"]
        halberd(cv, envs.L_HERO_WARM, (h[0] - 60, h[1] + 500), (h[0] + 40, h[1] - 260), 2.0)
    s2 = mk("S43", sh[1], lambda: envs.blurred(envs.plate_staircase(), (460, 150, 1460, 712), 14), "stair_soft", a2,
            envs.STAIR_LIGHT, Cam((1.0, 960, 540), (1.05, 960, 520)))
    return [s1, s2]


def ill_leave(cv, cx, cy):
    person(cv, cards.L_CARD, cx, cy + 120, 0.5, "okafor", expr="determined", shadow=False)
    cv.paint([("rrect", cx + 60, cy - 110, cx + 160, cy + 120, 6)], "#6E4A2C", cards.L_CARD, outline=4)


def ill_carry(cv, cx, cy):
    person(cv, cards.L_CARD, cx - 30, cy + 120, 0.5, "hero", shadow=False, pose=dict(armR=(150, -20)))
    person(cv, cards.L_CARD, cx + 40, cy + 120, 0.5, "okafor", shadow=False, pose=dict(armL=(-150, 20)),
           expr="wince")


@scene("S44")
def s44(sc):
    sh = shots_of("S44")
    a_txt, b_txt = sc["onscreen"]

    def a(t0):
        def f(cv, t, u):
            cards.choice_cards(cv, t + t0, a_txt, b_txt, ill_leave, ill_carry)
            cards.clock_tick(cv, 960, 760, t + t0, 1.2)
        return f
    out = []
    for i, s in enumerate(sh):   # split shot: same cards, second part pushes in slightly
        z0 = 1.0 + i * 0.05
        out.append(mk("S44", s, envs.plate_card_backdrop, "card_bg", a(i * sh[0]["dur"]), None,
                      Cam((z0, 960, 540), (z0 + 0.04, 960, 540))))
    return out


@scene("S45")
def s45(sc):
    sh = shots_of("S45")

    def a1(cv, t, u):
        actor(cv, envs.L_HERO_WARM, 860 + t * 50, 860, 1.25, "hero", t, action="walk", speed=0.7, expr="determined",
              facing=1, pose=dict(armL=(-150, 60)))
        actor(cv, envs.L_HERO_WARM, 760 + t * 50, 870, 1.22, "okafor", t, action="limp", speed=0.7, expr="wince",
              facing=1, pose=dict(armR=(150, -60)))
    s1 = mk("S45", sh[0], envs.plate_staircase, "stair_front", a1, envs.STAIR_LIGHT, Cam((1.4, 900, 620),
                                                                                         (1.45, 950, 620)))

    def a2(cv, t, u):
        J = actor(cv, L_TORCH, 960, 1020, 1.4, "priya", t, action="walk", expr="determined", facing=1,
                  pose=dict(armR=(175, 0)))
        lens = flashlight(cv, L_TORCH, J["haR"], 120, 1.2)
        beam(cv, lens, (1700, 300), 220, alpha=0.35)
    s2 = mk("S45", sh[1], envs.plate_corridor, "corridor", a2, envs.CORR_LIGHT, Cam((1.1, 960, 600),
                                                                                    (1.15, 1000, 600)))
    return [s1, s2]


# ==================================================================== S46-S49: hunger, the kitchen, dry
def ration_tin(cv, L, x, y, s=1.0, dent=0.0):
    cv.paint([("rrect", x - 50 * s, y - 120 * s, x + 50 * s, y, 10 * s)], "#7A7A5A", L, outline=4 * s, tex=0.15)
    cv.paint([("ellipse", x, y - 120 * s, 50 * s, 12 * s)], "#8A8A6A", L, outline=4 * s)
    cv.flat([("rrect", x - 50 * s, y - 86 * s, x + 50 * s, y - 40 * s, 0)], "#C8B88A")
    if dent:
        cv.flat([("ellipse", x + 20 * s, y - 60 * s, 14 * s, 18 * s)], "#5A5A40")


@scene("S46")
def s46(sc):
    sh = shots_of("S46")
    on = sc["onscreen"]   # ['DAY 19', 'FOOD 15%']

    def a1(cv, t, u):
        r = random.Random(46)
        for i in range(14):
            crisp_bag(cv, r.uniform(300, 1600), r.uniform(700, 1000), "#8A8A92", 1.4, r.uniform(-80, 80))
    s1 = mk("S46", sh[0], envs.plate_giftshop, "giftshop", a1, ("#5A6078", [(960, 400, 900, "#C8D0E8", 0.3)]),
            Cam((1.2, 960, 760), (1.28, 960, 780)), texts=[dict(text=on[1], x=960, y=180, size=100, t0=0.4)])

    def a2(cv, t, u):
        cv.paint([("rrect", 460, 300, 1460, 820, 8), ("rrect", 470, 310, 1450, 810, 6, "sub")], "#CFE8FF", None,
                 outline=0, flat=True, alpha=0.6)
        for i in range(5):
            ration_tin(cv, L_ROOM, 620 + i * 170, 760, 1.2, dent=i % 2)
        cv.paint([("rrect", 1500, 600, 1760, 720, 6)], "#E8E0CC", L_ROOM, outline=4)
    s2 = mk("S46", sh[1], envs.plate_gallery_night, "gallery_night", a2, envs.NIGHT_LIGHT, Cam((1.0, 960, 560),
                                                                                               (1.08, 960, 560)))

    def a3(cv, t, u):
        walk = t > 1.4
        actor(cv, L_ROOM, 960 - (t - 1.4) * 260 * walk, 1000, 1.3, "hero", t, action="walk" if walk else "idle",
              expr="exhausted", facing=-1 if walk else 1, pose=dict(armL=(-20, 30), armR=(20, -30)))
        if 0.3 < t < 1.2:
            for i in range(3):
                cv.flat([("line", [(1000 + i * 20, 740), (1030 + i * 24, 720), (1010 + i * 20, 700)], 4)], "#F2EAE0")
    s3 = mk("S46", sh[2], envs.plate_gallery_night, "gallery_night", a3, envs.NIGHT_LIGHT, Cam((1.2, 960, 640),
                                                                                               (1.25, 900, 640)))

    def a4(cv, t, u):
        ration_tin(cv, L_ROOM, 960, 1000, 6.0, dent=0)
        cv.flat([("rrect", 700, 520, 1220, 760, 10)], "#D8C8A0")
        cv.flat([("ellipse", 960, 640, 120, 70)], "#A89870", alpha=0.6)
        for i in range(3):
            cv.flat([("rrect", 760, 560 + i * 60, 760 + (380 - i * 80), 580 + i * 60, 6)], "#8A7A5A", alpha=0.7)
    s4 = mk("S46", sh[3], lambda: envs.blurred(envs.plate_gallery_night(), (400, 300, 1500, 920), 18),
            "gallery_night_soft", a4, envs.NIGHT_LIGHT, Cam((1.0, 960, 540), (1.06, 960, 520)))
    return [s1, s2, s3, s4]


@scene("S47")
def s47(sc):
    sh = shots_of("S47")

    def a1(cv, t, u):
        k = 0.95 - 0.3 * ease(t / sh[0]["dur"])
        actor(cv, L_ROOM, 960 + math.sin(t * 2) * 20, 1020 - (0.95 - k) * 500, k, "priya", t, action="creep",
              back=True, outfit=dict(shoe="#E8E8E8"))
    s1 = mk("S47", sh[0], envs.plate_corridor, "corridor", a1, envs.CORR_LIGHT, Cam((1.0, 960, 560),
                                                                                    (1.1, 960, 540)))

    def a2(cv, t, u):
        cv.paint([("rrect", 400, 160, 1520, 860, 10)], "#7A8E8A", L_ROOM, outline=7)
        cv.paint([("rrect", 430, 190, 1490, 830, 6)], "#2A3032", None, outline=4, flat=True)
        cv.paint([("rrect", 430, 520, 1490, 540, 2)], "#8AA09C", L_ROOM, outline=3)
        items = [lambda: envs.jar(cv, L_ROOM, 560, 516, 1.6), lambda: envs.jar(cv, L_ROOM, 760, 516, 1.6, "#2F6FD0"),
                 lambda: (cv.paint([("ellipse", 1100, 440, 150, 70), ("rrect", 950, 440, 1250, 516, 0)], "#C0392B",
                                   L_ROOM, outline=5), ctext(cv, "BISCUITS", 1100, 480, 34, "#F2E6C8")),
                 lambda: (cv.paint([("poly", [(560, 820), (600, 600), (900, 600), (940, 820)])], "#E8DCC4", L_ROOM,
                                   outline=5, tex=0.1), ctext(cv, "RICE", 750, 720, 50, "#7A2A1E"))]
        for i, f in enumerate(items):
            if t > 0.2 + i * 0.4:
                f()
    s2 = mk("S47", sh[1], envs.plate_kitchen, "kitchen", a2, envs.KITCHEN_LIGHT, Cam((1.0, 960, 540),
                                                                                     (1.05, 960, 520)),
            texts=[dict(text=sc["onscreen"][0], x=1500, y=890 - 90, size=80, t0=1.6)])

    def a3(cv, t, u):
        cv.paint([("rrect", 300, 760, 1620, 800, 8)], "#B8AEA0", L_ROOM, outline=5)
        envs.jar(cv, L_ROOM, 960, 760, 1.4)
        for i, (who, x, f) in enumerate((("hero", 480, 1), ("priya", 960, 0), ("okafor", 1440, -1))):
            k = 1.3 if who != "priya" else 1.0
            J = actor(cv, L_ROOM, x if who != "priya" else 700, 1080, k, who, t + i, expr="relief", facing=f,
                      pose=dict(armR=(150, -60)))
            h = J["haR"]
            lick = abs(math.sin(t * 3 + i)) * 20
            cv.paint([("capsule", (h[0], h[1]), (h[0] + 10, h[1] - 90 + lick), 8, 6), ("ellipse", h[0] + 10,
                                                                                         h[1] - 100 + lick, 20, 14)],
                     "#C8D0DA", L_ROOM, outline=4)
            cv.flat([("ellipse", h[0] + 10, h[1] - 104 + lick, 14, 8)], "#B8783A")
    s3 = mk("S47", sh[2], envs.plate_kitchen, "kitchen", a3, envs.KITCHEN_LIGHT, Cam((1.05, 960, 620),
                                                                                     (1.1, 960, 620)))

    def a4(cv, t, u):
        actor(cv, L_ROOM, 760, 1000, 1.3, "priya", t, expr="shock", pose=dict(armL=(-20, -150), armR=(20, 150),
                                                                              look=(1, -0.2)))
        x = 1880 - t * 260
        cv.soft([("ellipse", x, 300, 70, 90)], "#000000", blur=8, alpha=0.75)

    def kitchen_win(f, t, u):
        return f
    s4 = mk("S47", sh[3], envs.plate_kitchen, "kitchen", a4, envs.KITCHEN_LIGHT, Cam((1.2, 1100, 560),
                                                                                     (1.25, 1100, 560)))
    return [s1, s2, s3, s4]


@scene("S48")
def s48(sc):
    sh = shots_of("S48")
    on = sc["onscreen"]   # ['DAY 21', '14 L LEFT']

    def a1(cv, t, u):
        scrape = math.sin(t * 6) * 30
        cv.flat([("line", [(960, 0), (960 + scrape, 520)], 6)], "#C8B48A")
        bucket(cv, L_ROOM, 960 + scrape, 680, 2.2, water="#5A5A40", level=0.05)
        cv.paint([("ellipse", 960, 760, 600, 70)], "#3A3A2E", None, outline=0, flat=True)
        if abs(scrape) > 25:
            for i in range(3):
                cv.flat([("line", [(960 + scrape + 140, 740 + i * 10), (960 + scrape + 200, 720 + i * 14)], 5)],
                        "#E8E0C8")
    s1 = mk("S48", sh[0], None, "black", a1, ("#5A6278", [(960, 300, 700, "#C8D8FF", 0.5)]),
            Cam((1.0, 960, 540), (1.06, 960, 560)), texts=[dict(text=on[1], x=960, y=140, size=110, t0=0.4)])

    def a2(cv, t, u):
        cards.panel(cv, 480, 300, 1440, 700, col="#26222E")
        blink_on = int(t * 3) % 2 == 0
        cv.paint([("rrect", 560, 440, 1360, 560, 20)], "#1A1620", None, outline=6, flat=True)
        if blink_on:
            cv.paint([("rrect", 570, 450, 570 + 780 * 0.08, 550, 14)], "#E5383B", None, outline=0, flat=True)
        ctext(cv, "WATER", 960, 380, 50, "#F2E6C8")
    s2 = mk("S48", sh[1], envs.plate_card_backdrop, "card_bg", a2, None, Cam((1.0, 960, 540), (1.06, 960, 500)))

    def a3(cv, t, u):
        cv.paint([("rrect", 260, 700, 1660, 760, 8)], "#7A5A3A", L_ROOM, outline=5, tex=0.1)
        for i, x in enumerate((560, 960, 1360)):
            cv.paint([("rrect", x - 90, 440, x + 90, 700, 14)], "#8EA0B4", L_ROOM, outline=6)
            cv.paint([("rrect", x - 80, 660, x + 80, 692, 8)], "#3FA9F5", None, outline=0, flat=True)
            cv.flat([("ellipse", x, 440, 90, 18)], "#C8E8F8")
    s3 = mk("S48", sh[2], cafe_dark, "cafe_dark", a3, CAFE_DARK, Cam((1.0, 960, 560), (1.08, 960, 600)))
    return [s1, s2, s3]


@scene("S49")
def s49(sc):
    sh = shots_of("S49")

    def a1(cv, t, u):
        wave = math.sin(t * 7) * 40
        cv.soft([("ellipse", 960, 540, 150, 100)], "#FFFFFF", blur=20, alpha=0.2, add=True)
        person(cv, envs.L_room(key=(0, 1)), 960, 560, 0.55, "priya", expr="relief", shadow=False,
               pose=dict(armR=(170 + wave, 0), armL=(-20, 10)))
    s1 = mk("S49", sh[0], envs.plate_ceiling, "ceiling", a1, envs.CEIL_LIGHT, Cam((1.6, 960, 540),
                                                                                  (1.7, 960, 520)))

    def a2(cv, t, u):
        for i in range(12):   # glints travelling along the gutter ring at the base of the dome
            a = (i / 12 + t * 0.05) % 1
            x = 1430 + math.cos(a * 2 * math.pi) * 380
            y = 560 + math.sin(a * 2 * math.pi) * 40
            cv.soft([("ellipse", x, y, 24, 8)], "#E8F4FF", blur=4, alpha=0.9 * (0.5 + 0.5 * math.sin(t * 6 + i)),
                    add=True)
        cv.paint([("ellipse", 1430, 566, 400, 44), ("ellipse", 1430, 560, 380, 32, "sub")], "#6A8AB8", LR, outline=3,
                 alpha=0.8)
    s2 = mk("S49", sh[1], envs.plate_roof, "roof", a2, envs.ROOF_LIGHT, Cam((1.6, 1430, 540), (1.7, 1430, 560)))

    def a3(cv, t, u):
        for i in range(10):
            a = i / 10 * 2 * math.pi
            fx = 960 + math.cos(a) * 150
            cv.paint([("poly", [(fx - 14, 800), (fx, 760 - wobble(t, 8, i) * 10), (fx + 14, 800)])], "#4A8AFF",
                     None, outline=0, flat=True)
        cv.paint([("rrect", 720, 520, 1200, 780, 30), ("rrect", 1200, 580, 1340, 610, 8)], "#AEB8C6", L_ROOM,
                 outline=6)
        cv.paint([("ellipse", 960, 520, 240, 40)], "#9FC8E0", None, outline=5, flat=True)
        for i in range(8):
            ph = (t * 3 + i * 0.37) % 1
            cv.paint([("ellipse", 760 + i * 58, 520 - ph * 10, 10 + ph * 10, 8 + ph * 6)], "#E8F4FF", None,
                     outline=2, flat=True)
        for i in range(4):
            ph = (t * 0.8 + i / 4) % 1
            cv.soft([("ellipse", 860 + i * 70, 460 - ph * 300, 40 + ph * 60, 30 + ph * 40)], "#F2F2F2", blur=18,
                    alpha=0.4 * (1 - ph))
    s3 = mk("S49", sh[2], envs.plate_hob, "hob", a3, envs.HOB_LIGHT, Cam((1.0, 960, 540), (1.06, 960, 560)))
    return [s1, s2, s3]


# ==================================================================== S50-S53: the signal
@scene("S50")
def s50(sc):
    sh = shots_of("S50")

    def a1(cv, t, u):
        cards.phone(cv, 960, 560, 1.4, ["DAY 30, 06:00.", "SIGNAL WITH", "FIRE OR SMOKE."], t=t)
    s1 = mk("S50", sh[0], lambda: envs.blurred(envs.plate_gallery_night(), (300, 200, 1500, 875), 18),
            "gallery_night_soft2", a1, ("#7A80A0", [(960, 540, 700, "#BFD8FF", 0.4)]),
            Cam((1.0, 960, 540), (1.08, 960, 520)), texts=[dict(text=sc["onscreen"][1], x=1540, y=440, size=110,
                                                                t0=1.4)])

    def a2(cv, t, u):
        for who, x, k in (("priya", 700, 1.9), ("hero", 1000, 2.2), ("okafor", 1300, 2.2)):
            actor(cv, envs.L_room(key=(0, 1), key_col="#BFD8FF", rim_col="#4A6AD0"), x, 1500, k, who, t,
                  expr="determined", pose=dict(look=(0, 1)))
        cv.soft([("ellipse", 1000, 1080, 300, 100)], "#BFD8FF", blur=40, alpha=0.6, add=True)
    s2 = mk("S50", sh[1], None, "black", a2, ("#3A4060", [(1000, 1080, 900, "#BFD8FF", 0.9)]),
            Cam((1.0, 960, 540), (1.06, 960, 560)))

    def a3(cv, t, u):
        k = clamp((t - 0.3) / 1.6)
        cv.paint([("rrect", 0, 0, 1920, 1080, 0)], "#C8BEB0", L_ROOM, outline=0, tex=0.08, size_hint=600)
        n = int(len("6:00") * k + 0.999)
        ctext(cv, "6:00", 860, 500, 260, "#1A1418", alpha=0.9) if n >= 4 else ctext(cv, "6:00"[:n], 860, 500, 260,
                                                                                   "#1A1418", alpha=0.9)
        hx = 700 + 380 * k
        cv.paint([("capsule", (hx + 400, 1100), (hx + 40, 620), 70, 56)], "#D9E2EE", L_ROOM, outline=6)
        cv.paint([("ellipse", hx + 30, 600, 50, 46)], "#F4EBDD", L_ROOM, outline=5)
        cv.paint([("capsule", (hx, 560), (hx - 40, 520), 12, 10)], "#1A1418", L_ROOM, outline=4)
    s3 = mk("S50", sh[2], None, "black", a3, ("#8A8AA0", [(960, 500, 900, "#FFD8A0", 0.4)]),
            Cam((1.0, 960, 540), (1.05, 960, 540)))
    return [s1, s2, s3]


def ship_model(cv, L, x, y, s=1.0, t=0.0):
    cv.paint([("poly", [(x - 240 * s, y - 60 * s), (x + 260 * s, y - 60 * s), (x + 200 * s, y + 30 * s),
                        (x - 200 * s, y + 30 * s)])], "#7A4A2A", L, outline=5 * s, tex=0.12)
    cv.flat([("rrect", x - 230 * s, y - 48 * s, x + 240 * s, y - 36 * s, 0)], "#C9A24A")
    for mx, h in ((-110, 300), (30, 360), (160, 260)):
        cv.paint([("capsule", (x + mx * s, y - 60 * s), (x + mx * s, y - (60 + h) * s), 6 * s, 5 * s)], "#5A3A22", L,
                 outline=3 * s)
        for j in range(3):
            yy = y - (110 + j * h / 3.4) * s
            w = (90 - j * 20) * s
            cv.paint([("poly", [(x + mx * s - w, yy), (x + mx * s + w, yy), (x + mx * s + w * 0.8, yy + 60 * s),
                                (x + mx * s - w * 0.8, yy + 60 * s)])], "#F2E6C8", L, outline=3 * s)
    cv.paint([("rrect", x - 160 * s, y + 30 * s, x + 160 * s, y + 70 * s, 6 * s)], "#3A2A20", L, outline=4 * s)


@scene("S51")
def s51(sc):
    sh = shots_of("S51")

    def a1(cv, t, u):
        x0 = 400 - t * 260
        ship_model(cv, L_ROOM, x0, 720, 0.9)
        for i, col in enumerate(("#C0392B", "#1F4E8A", "#E8C25A")):   # old flags
            fx = x0 + 650 + i * 130
            cv.flat([("line", [(fx, 760), (fx, 360)], 6)], "#5A3A22")
            cv.paint([("poly", [(fx, 360), (fx + 110 + math.sin(t * 3 + i) * 8, 380), (fx, 440)])], col, L_ROOM,
                     outline=4)
        for i in range(2):   # painted chairs
            cx = x0 + 1150 + i * 200
            cv.paint([("rrect", cx - 60, 560, cx + 60, 760, 10), ("rrect", cx - 70, 660, cx + 70, 690, 6)],
                     "#2A8A6A" if i else "#B8643A", L_ROOM, outline=5)
        cv.paint([("rrect", x0 + 1600, 260, x0 + 2100, 720, 8)], "#8A3A3A", L_ROOM, outline=6, tex=0.15)   # tapestry
        for j in range(4):
            cv.flat([("line", [(x0 + 1620, 320 + j * 100), (x0 + 2080, 320 + j * 100)], 8)], "#E8C25A")
    s1 = mk("S51", sh[0], envs.plate_gallery_night, "gallery_night", a1, envs.NIGHT_LIGHT,
            Cam((1.0, 960, 540), (1.04, 980, 540)))

    def a2(cv, t, u):
        look = math.sin(t * 2.2)
        actor(cv, L_ROOM, 960, 1600, 3.0, "hero", t, expr="wince" if look > 0 else "neutral",
              pose=dict(look=(look, 0), head=look * 4))
    s2 = mk("S51", sh[1], lambda: envs.blurred(envs.plate_gallery_night(), (400, 200, 1500, 819), 16),
            "gallery_night_soft3", a2, envs.NIGHT_LIGHT, Cam((1.0, 960, 540), (1.05, 960, 560)))
    return [s1, s2]


def ill_ship(cv, cx, cy):
    ship_model(cv, cards.L_CARD, cx, cy + 70, 0.4)


def ill_shirts(cv, cx, cy):
    for i, col in enumerate(("#F2F2F2", "#D7263D", "#2F6FD0")):
        x = cx - 90 + i * 90
        y = cy + i * 10
        cv.paint([("poly", [(x - 50, y - 60), (x - 20, y - 70), (x + 20, y - 70), (x + 50, y - 60), (x + 70, y - 30),
                            (x + 40, y - 20), (x + 40, y + 60), (x - 40, y + 60), (x - 40, y - 20), (x - 70, y - 30)])],
                 col, cards.L_CARD, outline=4)


@scene("S52")
def s52(sc):
    sh = shots_of("S52")
    a_txt, b_txt = sc["onscreen"]

    def a1(cv, t, u):
        cards.choice_cards(cv, t, a_txt, b_txt, ill_ship, ill_shirts)
        cards.clock_tick(cv, 960, 760, t, 1.2)
    s1 = mk("S52", sh[0], envs.plate_card_backdrop, "card_bg", a1, None, Cam((1.0, 960, 540), (1.03, 960, 540)))

    def a2(cv, t, u):
        J = actor(cv, envs.L_room(), 960, 1500, 2.4, "priya", t, expr="relief",
                  pose=dict(armL=(-150, -20), armR=(150, 20)))
        hl, hr = J["haL"], J["haR"]
        x0, x1 = hl[0] - 20, hr[0] + 20
        y = min(hl[1], hr[1]) - 10
        sway = math.sin(t * 3) * 6
        cv.paint([("poly", [(x0, y + sway), (x1, y - sway), (x1 - 30, y + 420), (x0 + 30, y + 420)])], "#F2F2F2",
                 envs.L_room(), outline=6)
        ctext(cv, "I LOVE", (x0 + x1) / 2, y + 120, 64, "#D7263D")
        ctext(cv, "HISTORY", (x0 + x1) / 2, y + 200, 64, "#1A1418")
    s2 = mk("S52", sh[1], lambda: envs.blurred(envs.plate_giftshop(), (300, 100, 1600, 831), 16), "giftshop_soft2",
            a2, envs.SHOP_LIGHT, Cam((1.0, 960, 540), (1.05, 960, 540)))

    def a3(cv, t, u):
        ship_model(cv, L_ROOM, 900, 900, 2.4)
        for i, x in enumerate((560, 760, 1100)):   # tiny painted sailors on deck
            person(cv, L_ROOM, x + math.sin(t * 2 + i) * 4, 750, 0.32, "hero", scarf=False, shadow=False,
                   outfit=dict(top=["#2F6FD0", "#F2F2F2", "#C0392B"][i]))
    s3 = mk("S52", sh[2], lambda: envs.blurred(envs.plate_gallery_night(), (400, 200, 1500, 819), 16),
            "gallery_night_soft3", a3, envs.NIGHT_LIGHT, Cam((1.1, 900, 640), (1.2, 900, 620)))
    from sc_ch1 import choice_hold
    return [s1, s2, s3, choice_hold("S52", sh[3], a_txt, b_txt, ill_ship, ill_shirts)]


@scene("S53")
def s53(sc):
    sh = shots_of("S53")

    def a1(cv, t, u):
        for i, col in enumerate(("#F2F2F2", "#D7263D", "#2F6FD0", "#F2F2F2")):
            cv.paint([("rrect", 760 + i * 90, 860 - i * 20, 880 + i * 90, 900 - i * 20, 10)], col, LR, outline=4)
        smoke(cv, 900, 840, (60, -500), n=10, seed=int(t * 3) + 1, scale=0.6, col="#6A6672")
        cv.soft([("ellipse", 900, 860, 120, 40)], "#FF8A3A", blur=20, alpha=0.4 + 0.2 * math.sin(t * 9), add=True)
    s1 = mk("S53", sh[0], envs.plate_roof, "roof", a1, envs.ROOF_LIGHT, Cam((1.4, 900, 720), (1.45, 900, 700)))

    def a2(cv, t, u):
        for i in range(5):
            y = 900 - i * 90
            x = 900 + (i % 2) * 30
            cv.paint([("rrect", x - 110, y - 20, x + 110, y, 6), ("rrect", x - 100, y - 130, x - 80, y - 20, 4),
                      ("rrect", x + 80, y - 130, x + 100, y - 20, 4)], "#B8643A", LR, outline=4)
    s2 = mk("S53", sh[1], envs.plate_roof, "roof", a2, envs.ROOF_LIGHT, Cam((1.35, 900, 640), (1.4, 900, 620)))

    def a3(cv, t, u):
        up = ease(t / sh[2]["dur"])
        y = 1100 - 260 * up
        for yy in range(300, 1100, 90):   # ladder
            cv.paint([("rrect", 700, yy, 1220, yy + 16, 4)], "#8E96A6", LR, outline=3)
        cv.paint([("rrect", 690, 200, 716, 1100, 4), ("rrect", 1204, 200, 1230, 1100, 4)], "#8E96A6", LR, outline=3)
        actor(cv, LR, 960, y, 1.6, "hero", t, expr="wince", pose=dict(armL=(-170, 0), armR=(170, 0)))
        ship_model(cv, LR, 960, y - 1.6 * 300, 0.7)
    s3 = mk("S53", sh[2], lambda: envs.blurred(envs.plate_roof(), (300, 200, 1500, 875), 14), "roof_soft", a3,
            envs.ROOF_LIGHT, Cam((1.0, 960, 540), (1.04, 960, 520)))
    return [s1, s2, s3]


# ==================================================================== S54-S58: the roof
def hatch(cv, L, hx, hy, t, bounce=0.0, hands=True):
    b = abs(math.sin(t * 9)) * bounce
    cv.paint([("poly", [(hx - 190, hy + 40), (hx + 190, hy + 40), (hx + 160, hy - 50), (hx - 160, hy - 50)])],
             "#1A161C", None, outline=4, flat=True)
    if hands:
        for i, (bx, a) in enumerate(((hx - 120, 205), (hx - 40, 170), (hx + 90, 150), (hx + 150, 190))):
            reach_hand(cv, envs.L_ZOMBIE, (bx + math.sin(t * 5 + i) * 8, hy - 30 + b * 0.5), a, 0.85)
    cv.paint([("poly", [(hx - 200, hy + 20 - b), (hx + 200, hy + 20 - b), (hx + 172, hy - 66 - b),
                        (hx - 172, hy - 66 - b)])], "#7A7E88", L, outline=5, tex=0.1)
    for tt in (0.25, 0.5, 0.75):
        cv.flat([("line", [(hx - 200 + 400 * tt, hy + 20 - b), (hx - 172 + 344 * tt, hy - 66 - b)], 4)], "#5A5E68")
    if bounce:
        for (sx, sy, a) in ((hx - 220, hy - 70, -40), (hx + 220, hy - 70, 40), (hx - 230, hy, -80), (hx + 235, hy, 80)):
            rad = math.radians(a)
            cv.flat([("line", [(sx, sy), (sx + math.sin(rad) * 36, sy - math.cos(rad) * 36)], 5)], "#F2EAE0")
    return b


@scene("S54")
def s54(sc):
    sh = shots_of("S54")

    def a1(cv, t, u):
        r = random.Random(54)
        for i in range(26):
            row = i // 5
            x = 960 + (i % 5 - 2) * (300 - row * 30) + r.uniform(-20, 20)
            y = 1100 - row * 140 - t * 20
            from scenes_museum import zback_sprite
            cv.blit(zback_sprite(i, round(0.9 - row * 0.1, 2)), x, y)
    s1 = mk("S54", sh[0], envs.plate_stairwell, "stairwell", a1, envs.WELL_LIGHT, Cam((1.05, 960, 600),
                                                                                      (1.12, 960, 640)),
            texts=[dict(text=sc["onscreen"][1], x=960, y=150, size=90, t0=0.4)])

    def a2(cv, t, u):
        rat = math.sin(t * 30) * 6 if (t % 0.7) < 0.35 else 0
        cv.paint([("rrect", 200, 200, 1720, 900, 10)], "#7A7E88", LR, outline=8, tex=0.1, size_hint=400)
        cv.paint([("rrect", 760, 480 + rat, 1160, 560 + rat, 10)], "#5A5E68", LR, outline=6)   # bolt housing
        cv.paint([("rrect", 820, 500 + rat, 1300 + rat * 3, 540 + rat, 10)], "#AEB8C6", LR, outline=6)
        cv.paint([("ellipse", 1000, 470 + rat, 30, 40)], "#AEB8C6", LR, outline=5)
    s2 = mk("S54", sh[1], None, "black", a2, envs.ROOF_LIGHT, Cam((1.0, 960, 540), (1.05, 960, 540), shake_amp=4),
            twos=False)
    return [s1, s2]


@scene("S55")
def s55(sc):
    sh = shots_of("S55")

    def a1(cv, t, u):
        y = 1100 - 500 * ease(t / sh[0]["dur"])
        cv.flat([("line", [(960, 0), (960, y - 260)], 7)], "#C8B48A")
        cv.paint([("rrect", 820, y - 260, 1100, y, 30)], "#AEB8C6", LR, outline=6)
        cv.paint([("ellipse", 960, y - 260, 140, 26)], "#3FA9F5", None, outline=5, flat=True)
    s1 = mk("S55", sh[0], envs.plate_roof, "roof", a1, envs.ROOF_LIGHT, Cam((1.3, 960, 700), (1.35, 960, 660)))

    def a2(cv, t, u):
        for (a, b, col) in (((200, 900), (420, 820), "#7A4E2C"), ((240, 820), (470, 900), "#8A5A34"),
                            ((260, 870), (380, 760), "#6A4024"), ((300, 760), (450, 880), "#5A3A22")):
            cv.paint([("capsule", a, b, 12, 12)], col, LR, outline=3.5, tex=0.12)
        cv.paint([("poly", [(220, 880), (300, 800), (380, 860), (330, 905)])], "#9E1C30", LR, outline=3.5)
        ship_model(cv, LR, 420, 760, 0.35)
    s2 = mk("S55", sh[1], envs.plate_roof, "roof", a2, envs.ROOF_LIGHT, Cam((1.6, 360, 760), (1.65, 380, 760)))

    def a3(cv, t, u):
        for i, (x0, ph) in enumerate(((700, 0.0), (1100, 0.25))):
            tt = clamp((t - ph) / 0.9)
            x = x0 + 200 * tt
            y = 1100 - 900 * tt + 900 * tt * tt
            if i == 0:
                cv.paint([("ellipse", x, y, 70, 64)], "#AEB8C6", LR, outline=5)
                cv.paint([("poly", [(x - 60, y - 40), (x, y - 100), (x + 60, y - 40)])], "#7E8A9A", LR, outline=5)
            else:
                cv.paint([("poly", [(x - 90, y - 90), (x + 90, y - 90), (x + 70, y + 90), (x, y + 110), (x - 70, y + 90)])],
                         "#AEB8C6", LR, outline=6)
    s3 = mk("S55", sh[2], envs.plate_roof, "roof", a3, envs.ROOF_LIGHT, Cam((1.2, 960, 640), (1.25, 960, 620)),
            twos=False)

    def a4(cv, t, u):
        pull = ease(t / sh[3]["dur"])
        hatch(cv, LR, 960, 930, t, hands=False)
        actor(cv, LR, 960, 980 - 140 * pull, 1.0, "okafor", t, expr="wince", pose=dict(armL=(-160, 0), armR=(160, 0)))
        cv.paint([("rrect", 760, 940, 1160, 1080, 0)], "#1A161C", None, outline=0, flat=True)
        actor(cv, LR, 700, 900, 1.05, "hero", t, expr="determined", facing=1, pose=dict(armR=(120, 30), lean=-10))
        actor(cv, LR, 1220, 900, 0.8, "priya", t, expr="determined", facing=-1, pose=dict(armL=(-120, -30), lean=10))
    s4 = mk("S55", sh[3], envs.plate_roof, "roof", a4, envs.ROOF_LIGHT, Cam((1.3, 960, 760), (1.35, 960, 740)),
            texts=[dict(text=sc["onscreen"][0], x=960, y=150, size=100, t0=0.0)])
    return [s1, s2, s3, s4]


def fire_pile(cv, t, lit=1.0):
    for (a, b, col) in (((200, 900), (420, 820), "#7A4E2C"), ((240, 820), (470, 900), "#8A5A34"),
                        ((260, 870), (380, 760), "#6A4024"), ((300, 760), (450, 880), "#5A3A22")):
        cv.paint([("capsule", a, b, 12, 12)], col, LR, outline=3.5, tex=0.12)
    if lit > 0:
        smoke(cv, 320, 760, (-220 * lit, -760 * lit), n=int(8 + 12 * lit), seed=3 + int(t * 6), scale=1.2 * lit)
        fire(cv, 330, 900, 190 * lit, 210 * lit, seed=2 + int(t * 12), flicker=0.15)
        cv.particles("ember", int(60 * lit), (150, 380, 560, 880), seed=int(t * 12), size=(1.5, 3.5), color="#FFB040",
                     alpha=(0.5, 1.0), blur=0.5)


def s56_layout(cv, t, lit=1.0, bounce=60):
    b = hatch(cv, LR, 960, 930, t, bounce=bounce)
    fire_pile(cv, t, lit)
    Jp = actor(cv, LR, 560, 960, 0.78, "priya", t, expr="determined", facing=-1,
               pose=dict(lean=-22, head=6, armL=(-80, -20), armR=(-60, -40), legL=(-30, 50), legR=(20, -30),
                         look=(-1, 0.3)))
    actor(cv, LR, 950, 1000 - b, 0.95, "hero", t, action="sit", expr="determined", sweat=True, facing=-1,
          pose=dict(armL=(-28, 10), armR=(30, -10), look=(-1, 0)))
    Jo = actor(cv, LR, 1360, 990, 1.0, "okafor", t, expr="determined", facing=-1,
               pose=dict(lean=-18, head=4, armL=(-120, -20), armR=(-100, -30), legL=(-30, 10), legR=(26, -6)))
    halberd(cv, LR, (Jo["haR"][0] + 40, Jo["haR"][1] - 40), (1110, 880 - b), 1.0)


@scene("S56")
def s56(sc):
    sh = shots_of("S56")
    on = sc["onscreen"]   # ['DAY 30', '5:58 AM']
    t_txt = [dict(text=on[1], x=960, y=140, size=110, t0=0.0)]

    def a1(cv, t, u):
        hatch(cv, LR, 960, 930, t, bounce=30)
        fire_pile(cv, t, 0.0)
    s1 = mk("S56", sh[0], envs.plate_roof, "roof", a1, envs.ROOF_LIGHT, Cam((1.0, 960, 540), (1.04, 1000, 520)),
            texts=t_txt)

    def a2(cv, t, u):
        b = hatch(cv, LR, 960, 930, t, bounce=70)
        actor(cv, LR, 950, 1000 - b, 0.95, "hero", t, action="sit", expr="fear", sweat=True, tremble=1.0)
    s2 = mk("S56", sh[1], envs.plate_roof, "roof", a2, envs.ROOF_LIGHT, Cam((1.7, 960, 800), (1.75, 960, 800),
                                                                           shake_amp=6), texts=t_txt, twos=False)

    def a3(cv, t, u):
        s56_layout(cv, t, lit=ease_out(clamp(t / 0.6)))
    s3 = mk("S56", sh[2], lambda: envs.plate_roof(fire=True), "roof_fire", a3, envs.ROOF_FIRE,
            Cam((1.4, 500, 700), (1.3, 600, 640)), texts=t_txt)

    def a4(cv, t, u):
        s56_layout(cv, t + 1.3)
    s4 = mk("S56", sh[3], lambda: envs.plate_roof(fire=True), "roof_fire", a4, envs.ROOF_FIRE,
            Cam((1.0, 960, 540), (1.06, 960, 560), shake_amp=3), texts=t_txt)
    return [s1, s2, s3, s4]


@scene("S57")
def s57(sc):
    sh = shots_of("S57")

    def a1(cv, t, u):
        smoke(cv, 960, 700, (-160, -700), n=22, seed=57 + int(t * 4), scale=0.9)
    s1 = mk("S57", sh[0], envs.plate_aerial, "aerial", a1, envs.AIR_LIGHT, Cam((1.0, 960, 540), (1.08, 960, 520)))

    def a2(cv, t, u):
        smoke(cv, 960, 700, (-160, -700), n=22, seed=60 + int(t * 4), scale=0.9)
        k = ease(t / sh[1]["dur"])
        helicopter(cv, t, 1700 - 300 * k, 260 + 40 * k, 0.4 + 0.2 * k)
    s2 = mk("S57", sh[1], envs.plate_aerial, "aerial", a2, envs.AIR_LIGHT, Cam((1.1, 1100, 460), (1.12, 1000, 460)),
            twos=False)
    return [s1, s2]


def helicopter(cv, t, x, y, s, silhouette=True):
    envs.helicopter(cv, envs.L_room(), x, y, s, t, col="#1E1A24" if silhouette else "#C0392B")


@scene("S58")
def s58(sc):
    sh = shots_of("S58")

    def door(cv, t):
        cv.paint([("rrect", 1000, -40, 1960, 1120, 30), ("rrect", 1100, 120, 1860, 980, 20, "sub")], "#C0392B", LR,
                 outline=8, size_hint=300)
        cv.flat([("rrect", 1080, 980, 1900, 1080, 0)], "#2A2E36")

    def a1(cv, t, u):
        k = ease(t / sh[0]["dur"])
        door(cv, t)
        J = actor(cv, LR, 1500 - 300 * k, 1080 - 120 * k, 1.1, "priya", t, expr="relief", facing=-1,
                  pose=dict(armL=(-150, 0)))
        cv.paint([("capsule", (2000, 400), (J["haL"][0], J["haL"][1]), 34, 26)], "#E8902A", LR, outline=6)
    s1 = mk("S58", sh[0], lambda: envs.plate_roof(fire=True), "roof_fire", a1, envs.ROOF_FIRE,
            Cam((1.0, 960, 540), (1.04, 1000, 540), shake_amp=3))

    def a2(cv, t, u):
        k = ease(t / sh[1]["dur"])
        door(cv, t)
        actor(cv, LR, 1500 - 260 * k, 1080 - 160 * k, 1.15, "okafor", t, expr="wince", facing=-1,
              pose=dict(armL=(-160, 0), armR=(-150, 20)))
    s2 = mk("S58", sh[1], lambda: envs.plate_roof(fire=True), "roof_fire", a2, envs.ROOF_FIRE,
            Cam((1.0, 960, 540), (1.04, 1000, 540), shake_amp=3))

    def a3(cv, t, u):
        burst = ease_out(clamp((t - 0.8) / 0.3))
        hx, hy = 760, 930
        if burst > 0:
            cv.paint([("poly", [(hx - 190, hy + 40), (hx + 190, hy + 40), (hx + 160, hy - 50), (hx - 160, hy - 50)])],
                     "#1A161C", None, outline=4, flat=True)
            cv.paint([("poly", [(hx - 180, hy - 40), (hx + 180, hy - 40), (hx + 150, hy - 40 - 300 * burst),
                                (hx - 150, hy - 40 - 300 * burst)])], "#7A7E88", LR, outline=5)
            for i, (bx, a) in enumerate(((hx - 100, 190), (hx + 60, 170))):
                reach_hand(cv, envs.L_ZOMBIE, (bx, hy - 20), a, 1.0)
        else:
            hatch(cv, LR, hx, hy, t, bounce=50, hands=False)
        k = ease(t / sh[2]["dur"])
        actor(cv, LR, 1300 + 240 * k, 1000 - 200 * k, 1.15, "hero", t, action="run", armour=True, expr="fear",
              facing=1)
        door(cv, t)
    s3 = mk("S58", sh[2], lambda: envs.plate_roof(fire=True), "roof_fire", a3, envs.ROOF_FIRE,
            Cam((1.0, 960, 540), (1.04, 1000, 540), shake_amp=4), twos=False)
    return [s1, s2, s3]


# ==================================================================== S59-S62: lift-off, the twist, outro
@scene("S59")
def s59(sc):
    sh = shots_of("S59")

    def a1(cv, t, u):
        actor(cv, envs.L_room(key=(0.6, -0.6), key_col="#FFD8B0"), 1360, 1500, 2.6, "priya", t, expr="shock",
              facing=1, pose=dict(armR=(140, 40), look=(1, 1)))
        actor(cv, envs.L_room(key=(0.6, -0.6), key_col="#FFD8B0"), 500, 1600, 2.8, "hero", t, armour=True,
              expr="neutral", facing=1, pose=dict(look=(1, 0.3)))
    s1 = mk("S59", sh[0], envs.plate_heli_interior, "heli_int", a1, envs.HELI_LIGHT, Cam((1.0, 960, 540),
                                                                                         (1.04, 960, 520),
                                                                                         shake_amp=3))

    def a2(cv, t, u):
        k = ease(t / sh[1]["dur"])
        smoke(cv, 900, 700, (-160, -600), n=18, seed=59 + int(t * 4), scale=0.8)
        helicopter(cv, t, 1000 + 200 * k, 600 - 300 * k, 0.5, silhouette=False)
    s2 = mk("S59", sh[1], envs.plate_aerial, "aerial", a2, envs.AIR_LIGHT, Cam((1.2, 980, 640), (1.05, 980, 540)),
            twos=False)
    return [s1, s2]


@scene("S60")
def s60(sc):
    sh = shots_of("S60")

    def a1(cv, t, u):
        pass
    s1 = mk("S60", sh[0], envs.plate_aerial, "aerial", a1, None, Cam((1.0, 960, 560), (2.6, 960, 760),
                                                                      curve=lambda x: ease(x) ** 1.6))

    def a2(cv, t, u):
        on = t > 0.8
        if on:
            cv.soft([("poly", [(1600, 520), (1700, 490), (1820, 700), (1420, 700)])], "#FFE0A0", blur=24, alpha=0.5,
                    add=True)
        sx = 300 + (t - 1.4) * 700
        if t > 1.4:
            cv.soft([("ellipse", sx, 520, 160, 420)], "#000000", blur=30, alpha=0.75)

    def dark(f, t, u):
        return f * (0.35 if t < 0.8 else 0.75)
    s2 = mk("S60", sh[1], envs.plate_archive, "archive", a2, envs.ARCH_LIGHT, Cam((1.15, 1300, 560),
                                                                                  (1.2, 1300, 560)), post=dark,
            texts=[dict(text=sc["onscreen"][0], x=960, y=170, size=90, t0=1.6)], twos=False)
    return [s1, s2]


@scene("S61")
def s61(sc):
    sh = shots_of("S61")

    def a1(cv, t, u):
        actor(cv, envs.L_room(key=(0.6, -0.6), key_col="#FFD8B0"), 960, 1560, 3.0, "hero", t, expr="relief",
              pose=dict(look=(0, 0)))
    s1 = mk("S61", sh[0], envs.plate_heli_interior, "heli_int", a1, envs.HELI_LIGHT, Cam((1.0, 960, 540),
                                                                                         (1.06, 960, 540),
                                                                                         shake_amp=2))
    from episode import SC
    a_txt, b_txt = SC["S21"]["onscreen"]   # the Day 7 choice reappears

    def a2(cv, t, u):
        from sc_ch3 import ill_barricade, ill_open
        cards.choice_cards(cv, t, a_txt, b_txt, ill_open, ill_barricade)
    s2 = mk("S61", sh[1], envs.plate_card_backdrop, "card_bg", a2, None, Cam((1.15, 960, 470), (1.12, 960, 480)),
            texts=[dict(text=sc["onscreen"][0], x=960, y=760, size=110, t0=0.5)])
    return [s1, s2]


@scene("S62")
def s62(sc):
    sh = shots_of("S62")

    def a1(cv, t, u):
        k = ease(t / sh[0]["dur"])
        cv.paint([("rrect", 760, 160, 1160, 960, 4)], "#06060A", None, outline=6, flat=True)
        cv.soft([("rrect", 760, 160, 760 + 400 * k, 960, 4)], "#FFE0A0", blur=30, alpha=0.4 * k, add=True)
        cv.paint([("poly", [(760, 160), (760 + 400 * (1 - 0.4 * k), 160 - 30 * k), (760 + 400 * (1 - 0.4 * k),
                                                                                   960 + 30 * k), (760, 960)])],
                 "#5A5E68", L_ROOM, outline=7, tex=0.08)

    def dark(f, t, u):
        return f * 0.45
    s1 = mk("S62", sh[0], envs.plate_archive, "archive", a1, envs.ARCH_LIGHT, Cam((1.0, 960, 560),
                                                                                  (1.06, 960, 560)), post=dark)

    def endscreen(cv, t, u):
        # slots for YouTube end-screen elements (video + subscribe), museum at night behind
        for (x0, y0, x1, y1, lab) in ((180, 300, 1000, 760, "NEXT EPISODE"), (1240, 330, 1640, 730, "SUBSCRIBE")):
            k = ease_out(clamp(t / 0.4))
            if lab == "SUBSCRIBE":
                cv.paint([("ellipse", 1440, 530, 200 * k, 200 * k)], "#1A1420", None, outline=6, flat=True, alpha=0.7)
            else:
                cv.paint([("rrect", x0, y0, x0 + (x1 - x0) * k, y1, 20)], "#1A1420", None, outline=6, flat=True,
                         alpha=0.7)
    texts = [dict(text=sc["onscreen"][0], x=960, y=120, size=110, t0=0.2)]
    s2 = mk("S62", sh[1], lambda: envs.plate_lobby("#4A3A5A"), "lobby_dusk", endscreen, None,
            Cam((1.0, 960, 540), (1.02, 960, 540)), texts=texts)
    s3 = mk("S62", sh[2], lambda: envs.plate_lobby("#4A3A5A"), "lobby_dusk", lambda cv, t, u: endscreen(cv, 5, u),
            None, Cam((1.02, 960, 540), (1.06, 960, 540)), texts=[dict(text=sc["onscreen"][0], x=960, y=120,
                                                                       size=110, t0=0.0)])
    return [s1, s2, s3]
