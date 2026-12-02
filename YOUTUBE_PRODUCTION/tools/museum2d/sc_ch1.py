"""Hook + Day 0: S01, S03-S11."""
import math
import random

import numpy as np

import cards
import envs
from act import actor
from anim import Cam, Shot, clamp, ease, ease_out, lerp, sprite, wobble
from episode import SC, make_overlay, scene, shots_of
from gfx import Light
from props import ctext, reach_hand
from rig import person

L_WARM = envs.L_HERO_WARM
L_ROOM = envs.L_room()
CREAM = (0xFF, 0xF1, 0xD6)


def mk(sid, sh, plate, key, actors=None, light=None, cam=None, texts=None, stamp=None, post=None, extra=None,
       twos=True, grain=0.045):
    ov, ok = make_overlay(sid, sh["start"], texts=texts, stamp=stamp, extra=extra)
    shot = Shot(sh["id"], sh["dur"], plate=plate, plate_key=key, actors=actors, light=light, cam=cam or Cam(),
                overlay=ov, ov_key=ok, post=post, twos=twos, grain=grain)
    shot.meta = dict(stamp=bool(stamp), texts=[t["text"] for t in texts or []])   # for QC
    return shot


def bottle(cv, x, y, s=1.0, L=L_ROOM):
    cv.paint([("rrect", x - 14 * s, y - 70 * s, x + 14 * s, y, 7 * s), ("rrect", x - 7 * s, y - 86 * s, x + 7 * s,
                                                                         y - 66 * s, 3 * s)],
             "#A8DCFF", L, outline=3 * s, alpha=0.95)
    cv.flat([("rrect", x - 14 * s, y - 46 * s, x + 14 * s, y - 28 * s, 0)], "#2F6FD0")
    cv.flat([("rrect", x - 8 * s, y - 92 * s, x + 8 * s, y - 84 * s, 2)], "#2F6FD0")


def bottle_spr(s):
    return sprite(f"bottle_{s:.2f}", lambda c: bottle(c, 40, 110, s), 80, 120, (40, 110))


# ==================================================================== S01
@scene("S01")
def s01(sc):
    sh = shots_of("S01")
    narr0 = sc["narration_offset"]

    def visor(cv, t, close_t):
        """Visor plate drops from the top and leaves an eye slit (clank at close_t)."""
        k = ease((t - (close_t - 0.25)) / 0.25)
        if k <= 0:
            return
        top = -1100 + 1100 * k
        slit_y = 470 + top
        cv.paint([("rrect", -60, top - 400, 1980, slit_y, 0), ("rrect", -60, slit_y + 120, 1980, 1200 + top, 0)],
                 "#20242C", Light(key_dir=(0, -1), key_col="#AEB8C6", shadow_col="#0A0C10", rim_dir=(0, 1),
                                  rim_col="#FFD08A", rim_k=0.8), outline=8, size_hint=200)
        for i, x in enumerate(range(160, 1900, 230)):   # rivets
            cv.paint([("ellipse", x, slit_y - 60, 12, 12), ("ellipse", x, slit_y + 180, 12, 12)], "#6A7280", None,
                     outline=3, flat=True)

    def a1(cv, t, u):
        visor(cv, t, 0.7)

    def post1(f, t, u):   # before the clank: out of focus and dim; after: only the slit
        if t < 0.45:
            return f * (0.25 + 0.5 * t)
        return f

    s1 = mk("S01", sh[0], lambda: envs.blurred(envs.plate_ceiling(), (0, 0, 1920, 1080), 18), "ceiling_soft", a1,
            envs.CEIL_LIGHT, Cam((1.1, 960, 540), (1.15, 960, 520), shake_amp=0), post=post1,
            texts=[dict(text="DAY 11", x=960, y=200, size=150, t0=max(0.9, narr0))])

    def a2(cv, t, u):
        visor(cv, 10, 0.7)
        for i in range(3):   # breath fog blooms on the inside of the slit
            ph = (t * 0.7 + i / 3) % 1
            cv.soft([("ellipse", 960 + (i - 1) * 380, 540 + 60 - ph * 40, 260 * (0.5 + ph), 90 * (0.5 + ph))],
                    "#DDE6F2", blur=40, alpha=0.5 * math.sin(ph * math.pi))
    s2 = mk("S01", sh[1], envs.plate_ceiling, "ceiling", a2, envs.CEIL_LIGHT,
            Cam((1.05, 900, 520), (1.12, 1020, 560), shake_amp=4))
    return [s1, s2]


# ==================================================================== S03 / S04
def group_on_landing(cv, t, look_up=True):
    """Hero in armour on the landing; Okafor and Priya behind him, looking up at him."""
    actor(cv, envs.L_HERO_WARM, 760, 640, 0.92, "okafor", t, expr="determined", facing=1,
          pose=dict(look=(1, -0.6), head=-4))
    actor(cv, envs.L_HERO_WARM, 880, 650, 0.7, "priya", t, expr="fear" if not look_up else "determined", facing=1,
          pose=dict(look=(1, -0.8), head=-6, armR=(30, 40)))
    actor(cv, envs.L_HERO_WARM, 1110, 690, 1.12, "hero", t, armour="full", expr="fear", sweat=True, facing=-1,
          pose=dict(armL=(-24, 150), armR=(24, -150)), tremble=0.6)


@scene("S03")
def s03(sc):
    sh = shots_of("S03")

    def a1(cv, t, u):
        # armoured hand holding the phone up close
        cx, cy = 960 + wobble(t, 2, 1) * 6, 560 + wobble(t, 2, 2) * 6
        cards.phone(cv, cx, cy, 1.25, ["ROOFTOP", "EVACUATION:", "DAY 30"], t=t - 0.2)
        cv.paint([("capsule", (cx + 250, cy + 560), (cx + 150, cy + 250), 70, 58)], "#AEB8C6", L_WARM, outline=6)
        for i, dy in enumerate((-80, -20, 40, 100)):
            cv.paint([("capsule", (cx + 175, cy + dy + 150), (cx + 120, cy + dy + 140), 22, 18)], "#7E8A9A", L_WARM,
                     outline=5)
    s1 = mk("S03", sh[0], lambda: envs.blurred(envs.plate_staircase(), (460, 150, 1460, 712), 16), "stair_soft", a1,
            envs.STAIR_LIGHT, Cam((1.0, 960, 540), (1.08, 960, 560)))

    def a2(cv, t, u):
        group_on_landing(cv, t)
    s2 = mk("S03", sh[1], envs.plate_staircase, "stair_front", a2, envs.STAIR_LIGHT,
            Cam((1.75, 930, 470), (1.62, 960, 480)),
            texts=[dict(text=sc["onscreen"][0], x=960, y=150, size=96, t0=0.2)])
    return [s1, s2]


@scene("S04")
def s04(sc):
    sh = shots_of("S04")
    t_freeze = shots_of("S03")[1]["dur"]

    def a(cv, t, u):
        group_on_landing(cv, t_freeze)   # freeze frame of the previous shot

    def post(f, t, u):
        k = ease(t / 0.6)
        g = f.mean(axis=2, keepdims=True)
        out = f * (1 - k) + (g * 0.8 + np.array([0.06, 0.05, 0.08], np.float32)) * k
        return out * (1 - 0.35 * k)

    words = sc["onscreen"][0].split(" · ")   # ZOMBIE OUTBREAK / 30 DAYS / THE MUSEUM

    def extra(ov, t, u):
        if t > 0.35:
            k = ease_out((t - 0.35) / 0.3)
            ov.text(words[0], 960, 300 - (1 - k) * 60, 150, fill=(0xE8, 0x3A, 0x3A), stroke=10)
        if t > 0.6:
            ov.text(" · ".join(words[1:]), 960, 480, 84, fill=CREAM, stroke=8)
    s = mk("S04", sh[0], envs.plate_staircase, "stair_front", a, envs.STAIR_LIGHT, Cam((1.62, 960, 480),
                                                                                      (1.66, 960, 480)),
           post=post, extra=extra, twos=False)
    s.ov_key = lambda t: round(t * 24) if t < 1.0 else 0
    return [s]


# ==================================================================== S05: archive, alarm
def alarm_post(start=0.0):
    def post(f, t, u):
        if t < start:
            return f
        p = 0.5 + 0.5 * math.sin((t - start) * 2 * math.pi * 1.4)
        red = np.array([1.0, 0.25, 0.22], np.float32)
        return f * (1 - 0.45 * p) + f * red * 0.45 * p + red * 0.08 * p
    return post


def beacon(cv, x, y, t):
    a = t * 6
    cv.paint([("rrect", x - 30, y, x + 30, y + 20, 4)], "#3A3A44", None, outline=3, flat=True)
    cv.paint([("ellipse", x, y - 6, 26, 30)], "#FF3A2A", None, outline=4, flat=True)
    for d in (0, math.pi):
        dx = math.cos(a + d)
        cv.soft([("poly", [(x, y - 6), (x + dx * 900 - 140, y + 500), (x + dx * 900 + 140, y + 500)])], "#FF4A3A",
                blur=40, alpha=0.35 * abs(dx), add=True)


@scene("S05")
def s05(sc):
    sh = shots_of("S05")

    def hero_at_table(cv, t, expr="neutral", look=(0.3, 0.8), gun=True, arm=None):
        pose = dict(lean=8, head=8, look=look, armL=(-30, 60), armR=(40, 50))
        if arm:
            pose.update(arm)
        J = actor(cv, L_ROOM, 1420, 740, 1.05, "hero", t, expr=expr, facing=-1, pose=pose)
        envs.worktable(cv, L_ROOM)
        envs.flint_tray(cv, L_ROOM, 1500, 712, 1.0)
        if gun:
            ha = J["haR"]
            envs.label_gun(cv, L_ROOM, ha[0] + 10, ha[1] - 10, -20, 0.8)
        return J

    def a1(cv, t, u):
        hero_at_table(cv, t, look=(0.4, 1))
        k = (t * 1.3) % 1
        if k < 0.3:   # the label gun spits a label onto a flint
            cv.flat([("rrect", 1515, 690, 1535, 698, 1)], "#FFFFFF")
    s1 = mk("S05", sh[0], envs.plate_archive, "archive", a1, envs.ARCH_LIGHT, Cam((1.25, 1300, 640), (1.4, 1400, 660)),
            texts=[dict(text=sc["onscreen"][1], x=700, y=210, size=110, t0=0.3)])

    def a2(cv, t, u):
        beacon(cv, 960, 30, t)
        hero_at_table(cv, t, expr="shock", look=(-0.6, -1), arm=dict(head=-10))
    s2 = mk("S05", sh[1], envs.plate_archive, "archive", a2, envs.ARCH_LIGHT, Cam((1.1, 1100, 560), (1.0, 960, 540),
                                                                                  shake_amp=2), post=alarm_post(0.1))

    def a3(cv, t, u):
        # close: hands and the label gun dropping onto the flint tray
        envs.flint_tray(cv, L_ROOM, 960, 820, 2.6)
        fall = clamp((t - 0.5) / 0.45)
        gy = 420 + 330 * fall * fall
        envs.label_gun(cv, L_ROOM, 900, gy, -20 + 80 * fall, 2.2)
        if fall >= 1:
            for i in range(5):
                cv.flat([("line", [(900 + (i - 2) * 70, 700), (900 + (i - 2) * 100, 640)], 6)], "#F2EEE4")
    s3 = mk("S05", sh[2], lambda: envs.blurred(envs.plate_archive(), (1000, 300, 1920, 820), 14), "archive_soft",
            a3, envs.ARCH_LIGHT, Cam((1.0, 960, 540), (1.06, 960, 600), shake_amp=3), post=alarm_post(0.0), twos=False)
    return [s1, s2, s3]


# ==================================================================== S06: lobby, shutters, Okafor
@scene("S06")
def s06(sc):
    sh = shots_of("S06")

    def a1(cv, t, u):
        yb = 76 + 520 * ease(t / sh[0]["dur"])
        envs.shutter(cv, L_ROOM, 92, 1528, 76, yb)
        for i, x in enumerate((420, 900, 1240)):   # figures beyond the glass, hurrying past
            envs.silhouette(cv, x + t * 120 * (1 if i % 2 else -1), 640, 0.5, t, seed=i, col="#2A2436")
        envs.shutter(cv, L_ROOM, 92, 1528, 76, yb)
    s1 = mk("S06", sh[0], envs.plate_lobby, "lobby", a1, envs.LOBBY_LIGHT, Cam((1.0, 960, 540), (1.08, 820, 470)),
            post=alarm_post(0.0))

    def a2(cv, t, u):
        envs.shutter(cv, L_ROOM, 92, 1528, 76, 596)
        for i in range(4):   # school group hurrying out the side exit (kids: small figures, different blazers)
            x = 1300 + i * 70 + t * 150
            if x < 1880:
                actor(cv, L_ROOM, x, 700 - i * 4, 0.55, "priya", t + i * 0.3, action="walk", speed=1.8, facing=1,
                      outfit=dict(top=["#2F6FD0", "#2A8A5A", "#7A1F3D", "#C8762A"][i]), seed=10 + i, expr="fear")
        actor(cv, L_ROOM, 1180 + t * 40, 800, 1.05, "okafor", t, action="limp", facing=1, expr="determined",
              pose=dict(armR=(150, -20), armL=(-20, 10)))
    s2 = mk("S06", sh[1], envs.plate_lobby, "lobby", a2, envs.LOBBY_LIGHT, Cam((1.45, 1340, 540), (1.5, 1420, 540)),
            post=alarm_post(0.0))

    def a3(cv, t, u):
        cards.char_card(cv, t, "okafor", "MR. OKAFOR", ["SECURITY", "61", "BAD KNEE"], L_ROOM, x0=1080, y0=230,
                        expr="determined")
        actor(cv, L_ROOM, 520, 900, 1.5, "okafor", t, action="idle", expr="determined", facing=1)
    s3 = mk("S06", sh[2], lambda: envs.blurred(envs.plate_lobby(), (900, 200, 1920, 774), 14), "lobby_soft", a3,
            envs.LOBBY_LIGHT, Cam((1.0, 960, 540), (1.05, 960, 540)))
    return [s1, s2, s3]


# ==================================================================== S07
@scene("S07")
def s07(sc):
    sh = shots_of("S07")

    def door_frame(cv):
        L = L_ROOM
        cv.paint([("rrect", -40, -40, 1960, 1120, 0), ("rrect", 420, 60, 1500, 1100, 10, "sub")], "#3A3E4A", L,
                 outline=8, size_hint=300)
        cv.paint([("rrect", 1500, 60, 1720, 1100, 6)], "#6A6E7A", L, outline=6, tex=0.06)   # open door leaf

    def a1(cv, t, u):
        for i, (x0, sp, k) in enumerate(((300, 420, 0.8), (700, 360, 0.95), (1100, 300, 0.7), (-100, 500, 1.1))):
            envs.silhouette(cv, x0 + t * sp, 800 + (k - 0.8) * 200, k, t + i, seed=i)
        door_frame(cv)
    s1 = mk("S07", sh[0], envs.plate_street, "street", a1, envs.STREET_LIGHT, Cam((1.0, 960, 540), (1.08, 960, 560)))

    def a2(cv, t, u):
        L = L_ROOM
        slam = ease_out(t / 0.2)
        cv.paint([("rrect", 300, 0, 1620, 1080, 0)], "#6A6E7A", L, outline=8, tex=0.06, size_hint=400)
        cv.paint([("rrect", 400, 420, 1540, 470, 12)], "#C0C6D0", L, outline=5)
        # lock + keys, turning after the slam
        cv.paint([("ellipse", 1180, 620, 60, 60)], "#C9A24A", L, outline=6)
        ang = 90 * ease((t - 0.6) / 0.4)
        a = math.radians(ang)
        tip = (1180 + math.sin(a) * 140, 620 - math.cos(a) * 20)
        cv.paint([("capsule", (1180, 620), tip, 14, 10)], "#D8DCE4", L, outline=5)
        cv.paint([("ellipse", tip[0], tip[1], 46, 34), ("ellipse", tip[0] + 30, tip[1] + 40, 30, 30)], "#D8DCE4", L,
                 outline=5)
        # Okafor's hand on the key
        cv.paint([("capsule", (1700, 1000), (tip[0] + 40, tip[1] + 30), 60, 46)], "#2C3E66", L, outline=6)
        cv.paint([("ellipse", tip[0] + 40, tip[1] + 30, 44, 40)], "#8A5A3C", L, outline=5)
        if t < 0.35:
            for i in range(6):
                cv.flat([("line", [(320, 100 + i * 160), (220, 80 + i * 160)], 8)], "#F2EAE0")
    s2 = mk("S07", sh[1], None, "black", a2, ("#9A9AB0", [(1180, 620, 600, "#FFE0B0", 0.3)]),
            Cam((1.0, 960, 540), (1.04, 1000, 560), shake_amp=5), twos=False)

    def a3(cv, t, u):
        envs.shutter(cv, L_ROOM, 92, 1528, 76, 596)
        actor(cv, L_ROOM, 1680, 820, 1.15, "okafor", t, expr="determined", facing=-1, pose=dict(look=(-1, 0)))
        actor(cv, L_ROOM, 420, 860, 1.1, "hero", t, expr="shock", facing=1, pose=dict(look=(1, 0)))
    s3 = mk("S07", sh[2], envs.plate_lobby, "lobby", a3, envs.LOBBY_LIGHT, Cam((1.05, 1000, 560), (1.12, 1000, 560)))
    return [s1, s2, s3]


# ==================================================================== S08: phones
@scene("S08")
def s08(sc):
    sh = shots_of("S08")
    r = random.Random(8)
    spots = [(r.uniform(150, 1750), r.uniform(700, 1000), r.uniform(-30, 30), r.uniform(0, 1.4)) for _ in range(10)]

    def a1(cv, t, u):
        for (x, y, ang, t0) in spots:
            on = t > t0
            buzz = math.sin(t * 60) * 4 if on and (t - t0) % 1.0 < 0.4 else 0
            a = math.radians(ang)
            w, h = 60, 110
            pts = [(x + (dx * math.cos(a) - dy * math.sin(a)) + buzz, y + (dx * math.sin(a) + dy * math.cos(a)) * 0.6)
                   for dx, dy in ((-w, -h), (w, -h), (w, h), (-w, h))]
            cv.paint([("poly", pts)], "#1E2230", L_ROOM, outline=4)
            inner = [(x + (px - x) * 0.82, y + (py - y) * 0.82) for px, py in pts]
            cv.paint([("poly", inner)], "#F4F1EA" if on else "#26324E", None, outline=0, flat=True)
            if on:
                cv.soft([("ellipse", x, y, 150, 100)], "#BFD8FF", blur=30, alpha=0.4, add=True)
                cv.flat([("poly", [inner[0], inner[1], (inner[1][0] + (inner[2][0] - inner[1][0]) * 0.25,
                                                        inner[1][1] + (inner[2][1] - inner[1][1]) * 0.25),
                                   (inner[0][0] + (inner[3][0] - inner[0][0]) * 0.25,
                                    inner[0][1] + (inner[3][1] - inner[0][1]) * 0.25)])], "#D7263D")
    s1 = mk("S08", sh[0], lambda: envs.plate_lobby("#9A6A7A"), "lobby_night", a1,
            ("#5A6078", [(960, 850, 900, "#9FC0FF", 0.35)]), Cam((1.25, 960, 780), (1.35, 960, 800)))

    def a2(cv, t, u):
        cards.phone(cv, 960 + wobble(t, 1.5, 3) * 5, 540, 1.5, ["CITY CENTRE LOST.", "ROOFTOP", "EVACUATION",
                                                                 "IN 30 DAYS."], t=t)
    s2 = mk("S08", sh[1], lambda: envs.blurred(envs.plate_lobby("#9A6A7A"), (300, 300, 1500, 975), 18),
            "lobby_night_soft", a2, ("#7A80A0", [(960, 540, 700, "#BFD8FF", 0.4)]), Cam((1.0, 960, 540),
                                                                                          (1.1, 960, 520)),
            texts=[dict(text=sc["onscreen"][0], x=1520, y=420, size=120, t0=1.4)])
    return [s1, s2]


# ==================================================================== S09: counting supplies
@scene("S09")
def s09(sc):
    sh = shots_of("S09")
    n_bottles = 96

    def a1(cv, t, u):
        k = clamp(t / (sh[0]["dur"] * 0.75))
        n = int(round(n_bottles * ease(k)))
        for i in range(n):   # stack on the counter: 6 rows of 16
            row, col = divmod(i, 16)
            cv.blit(bottle_spr(0.55), 80 + col * 30 + (row % 2) * 12, 580 - row * 46)
    s1 = mk("S09", sh[0], envs.plate_cafe, "cafe", a1, envs.CAFE_LIGHT, Cam((1.12, 700, 520), (1.2, 620, 520)),
            texts=[dict(text=sc["onscreen"][0], x=1200, y=180, size=96, t0=1.6)],
            extra=lambda ov, t, u: ov.text(str(int(round(n_bottles * ease(clamp(t / (sh[0]["dur"] * 0.75)))))),
                                           480, 230, 140, fill=(0x9F, 0xDB, 0xFF), stroke=9))

    def a2(cv, t, u):
        for i in range(5):   # sandwich stack: triangles with filling
            y = 760 - i * 64
            x = 820 + (i % 2) * 30
            cv.paint([("poly", [(x - 160, y), (x + 160, y), (x, y - 120)])], "#F2D8A0", L_ROOM, outline=5, tex=0.12)
            cv.flat([("poly", [(x - 140, y - 6), (x + 140, y - 6), (x + 128, y - 20), (x - 128, y - 20)])], "#5AB04A")
            cv.flat([("poly", [(x - 120, y - 22), (x + 120, y - 22), (x + 110, y - 34), (x - 110, y - 34)])], "#E8604A")
        cards.clock_tick(cv, 1250, 360, t * 2, 1.6)
    s2 = mk("S09", sh[1], lambda: envs.blurred(envs.plate_cafe(), (0, 380, 960, 920), 14), "cafe_soft", a2,
            envs.CAFE_LIGHT, Cam((1.0, 960, 540), (1.08, 900, 560)),
            texts=[dict(text=sc["onscreen"][1], x=1250, y=520, size=84, t0=0.6)])

    def a3(cv, t, u):
        cv.soft([("ellipse", 960, 500, 300, 160)], "#FFE8B0", blur=30, alpha=0.25, add=True)
        k = ease_out((t - 0.3) / 0.4)
        cv.paint([("rrect", 880, 650 - 40 * k, 1040, 740 - 40 * k, 8)], "#7A4A2A", L_ROOM, outline=5)
        cv.flat([("rrect", 900, 670 - 40 * k, 1020, 700 - 40 * k, 4)], "#F2E6C8")
        ctext(cv, "FUDGE", 960, 685 - 40 * k, 22, "#7A2A1E")
    s3 = mk("S09", sh[2], envs.plate_giftshop, "giftshop", a3, envs.SHOP_LIGHT, Cam((1.0, 960, 540), (1.12, 960, 480)),
            extra=lambda ov, t, u: ov.text("300", 340, 330, 130, fill=(0xF2, 0xC2, 0x30), stroke=9) if t > 0.4 else None)
    return [s1, s2, s3]


# ==================================================================== S10: fact card, water per person
@scene("S10")
def s10(sc):
    sh = shots_of("S10")

    def card(cv, t, n):
        cards.panel(cv, 260, 180, 1660, 860)
        for i in range(n):
            k = ease_out((t - 0.15 - i * 0.35) / 0.35) if n > 1 else 1.0
            if k <= 0:
                continue
            cx = 760 + i * 520 if n > 1 else 760
            cards.person_icon(cv, cx - 120, 640, 1.6 * k + 0.01)
            cards.jug(cv, cx + 110, 700, 1.25 * k + 0.01, label="3.8 L" if k > 0.8 else None)

    def a1(cv, t, u):
        card(cv, t, 1)
    s1 = mk("S10", sh[0], envs.plate_card_backdrop, "card_bg", a1, None, Cam((1.0, 960, 540), (1.04, 960, 540)),
            texts=[dict(text=sc["onscreen"][1], x=1180, y=340, size=72, t0=0.6)],
            stamp=dict(x=1420, y=660, t0=0.15, angle=-12, scale=0.9))

    def a2(cv, t, u):
        card(cv, t, 2)
    s2 = mk("S10", sh[1], envs.plate_card_backdrop, "card_bg", a2, None, Cam((1.04, 960, 540), (1.08, 960, 540)),
            texts=[dict(text=sc["onscreen"][1], x=960, y=250, size=72, t0=0.0)],
            stamp=dict(x=1500, y=780, t0=-1, angle=-12, scale=0.7))
    return [s1, s2]


# ==================================================================== S11
@scene("S11")
def s11(sc):
    sh = shots_of("S11")

    def a1(cv, t, u):
        cards.panel(cv, 380, 200, 1540, 600 + 0)
        cards.calendar(cv, 430, 260, t * 1.6, lit=6, total=30, cell=80, cols=10)
    s1 = mk("S11", sh[0], envs.plate_card_backdrop, "card_bg", a1, None, Cam((1.0, 960, 540), (1.05, 960, 500)),
            texts=[dict(text=sc["onscreen"][0], x=960, y=680, size=96, t0=0.7)])

    def a2(cv, t, u):
        for i in range(12):   # the bottles on a café table, both of them staring
            cv.blit(bottle_spr(1.1), 640 + i * 54, 760)
        cv.paint([("rrect", 520, 760, 1420, 800, 8)], "#8A5A3A", L_ROOM, outline=5)
        actor(cv, L_ROOM, 520, 1060, 1.35, "hero", t, expr="deadpan", facing=1, pose=dict(look=(0.6, 1)))
        actor(cv, L_ROOM, 1420, 1060, 1.35, "okafor", t, expr="deadpan", facing=-1, pose=dict(look=(-0.6, 1)))
    s2 = mk("S11", sh[1], envs.plate_cafe, "cafe", a2, envs.CAFE_LIGHT, Cam((1.05, 960, 600), (1.12, 960, 620)))
    return [s1, s2]


def choice_hold(sid, sh, a_txt, b_txt, ill_a, ill_b):
    """The A/B cards held in silence for pause_after_s, clock ticking (brief: choice scenes)."""
    import cards as _cards

    def a(cv, t, u):
        _cards.choice_cards(cv, t + 5.0, a_txt, b_txt, ill_a, ill_b)
        _cards.clock_tick(cv, 960, 760, t + 5.0, 1.2)
    return mk(sid, sh, envs.plate_card_backdrop, "card_bg", a, None, Cam((1.03, 960, 540), (1.07, 960, 540)))
