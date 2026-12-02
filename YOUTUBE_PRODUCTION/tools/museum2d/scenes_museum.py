"""Scene builders: each returns the list of Shots for one scene, using the timed shot list."""
import math
import random

import envs
from anim import Cam, Shot, blink, breathe, ease, lerp, sprite, wobble
from episode import make_overlay, scene, shots_of
from props import rope_post, velvet_rope, zombie_back
from rig import person

ZTOPS = ["#5E6A58", "#6B5A72", "#4F5F78", "#7A6248", "#5A6E6A", "#6E4E4E"]


def S(sh, **kw):
    """Shot name/dur from the timed shot entry."""
    return dict(name=sh["id"], dur=sh["dur"])


def zback_sprite(i, k):
    r = random.Random(i)
    top = r.choice(ZTOPS)
    return sprite(f"zback_{i}_{k:.2f}", lambda cv: zombie_back(cv, envs.L_ZOMBIE, 150, 150, k, top=top, seed=i),
                  300, 360, (150, 150))


def crowd_rows():
    r = random.Random(2)
    out = []
    rows = [(760, 0.42, 9, 520), (830, 0.55, 8, 680), (920, 0.72, 7, 860), (1040, 0.95, 5, 1040), (1180, 1.25, 4, 1250)]
    i = 0
    for ri, (ry, kk, n, spread) in enumerate(rows):
        for j in range(n):
            x = 960 - spread + (2 * spread) * (j + 0.5) / n + r.uniform(-30, 30)
            out.append((x, ry + r.uniform(-12, 12), kk, i))
            i += 1
    return out


# ==================================================================== S02
@scene("S02")
def s02(sc):
    sh = shots_of("S02")
    crowd = crowd_rows()

    def hero(cv, t, tremble=1.0):
        p = breathe(dict(lean=-4, armL=(-24, 150), armR=(24, -150), legL=(-12, 4), legR=(10, -2), look=(0, 1)), t)
        p["lean"] += wobble(t, 6, 1) * 1.2 * tremble
        person(cv, envs.L_HERO_WARM, 960 + wobble(t, 5, 2) * 1.5 * tremble, 640, 1.08, "hero", expr="fear",
               armour="full", sweat=True, blink=blink(t, 1), pose=p)

    def rope(cv, t, k=1.0):
        for px in (560, 1360):
            rope_post(cv, envs.L_STAIR_BG, px + wobble(t, 3, px) * 2, 686, 1.0)
        velvet_rope(cv, envs.L_STAIR_BG, (560, 590), (1360, 590), 55, wobble=8 * math.sin(t * 9))

    def a1(cv, t, u):
        hero(cv, t)
        rope(cv, t)
        for (x, y, k, i) in crowd:   # climbing: sway and bob, slowly pressing up the stairs
            ph = i * 1.7
            cv.blit(zback_sprite(i, k), x + math.sin(t * 2.2 + ph) * 6 * k, y - t * 8 * k - abs(math.sin(t * 3 + ph)) * 8 * k)

    ov, key = make_overlay("S02", sh[0]["start"])
    shot1 = Shot(**S(sh[0]), plate=envs.plate_staircase, plate_key="stair_front", actors=a1, light=envs.STAIR_LIGHT,
                 cam=Cam((1.45, 960, 860), (1.12, 960, 470)), overlay=ov, ov_key=key)

    # overhead: crowd from above, pushing toward the top of frame
    def ztop(i):
        r = random.Random(i + 100)
        top = r.choice(ZTOPS)
        return sprite(f"ztop_{i}", lambda cv: _ztop(cv, top, i), 260, 260, (130, 130))

    r = random.Random(5)
    heads = [(r.uniform(300, 1620), r.uniform(80, 1100), i) for i in range(40)]

    def a2(cv, t, u):
        for (x, y, i) in heads:
            cv.blit(ztop(i), x + math.sin(t * 2 + i) * 5, y - t * 22 - abs(math.sin(t * 3 + i)) * 6)

    ov2, key2 = make_overlay("S02", sh[1]["start"],
                             texts=[dict(text=sc["onscreen"][0], x=960, y=330, size=230, t0=0.25)])
    shot2 = Shot(**S(sh[1]), plate=envs.plate_stairs_overhead, plate_key="stair_overhead", actors=a2,
                 light=envs.OVER_LIGHT, cam=Cam((1.08, 960, 560), (1.18, 960, 500)), overlay=ov2, ov_key=key2)

    # rope close-up, wobbling under pressure, grabbing hands rising into frame
    def a3(cv, t, u):
        for px in (330, 1590):
            rope_post(cv, envs.L_STAIR_BG, px + wobble(t, 4, px) * 6, 1040, 3.2)
        sag = 150 + math.sin(t * 7) * 18
        velvet_rope(cv, envs.L_STAIR_BG, (330, 740), (1590, 740), sag, k=3.0, wobble=26 * math.sin(t * 11))
        from props import reach_hand
        for j, (bx, a, ph) in enumerate(((560, 165, 0.0), (900, 185, 0.7), (1250, 200, 1.3), (1450, 170, 0.4))):
            rise = ease((t - ph * 0.6) / 1.2)
            reach_hand(cv, envs.L_ZOMBIE, (bx + math.sin(t * 5 + j) * 10, 1180 - rise * 260 + math.sin(t * 6 + j) * 12),
                       a, 2.0)

    ov3, key3 = make_overlay("S02", sh[2]["start"])
    shot3 = Shot(**S(sh[2]), plate=envs.plate_rope_closeup, plate_key="rope_closeup", actors=a3,
                 light=envs.STAIR_LIGHT, cam=Cam((1.0, 960, 540), (1.07, 960, 560), shake_amp=3), overlay=ov3,
                 ov_key=key3)
    return [shot1, shot2, shot3]


def _ztop(cv, top, i):
    """Zombie seen from directly above: shoulders, head with hair whorl, two arms reaching forward (up-frame)."""
    L = envs.L_ZOMBIE
    r = random.Random(i)
    skin = "#8FA88A"
    for s in (-1, 1):
        sh = (130 + s * 46, 140)
        hand = (130 + s * r.uniform(30, 52), 34 + r.uniform(-10, 10))
        cv.paint([("capsule", sh, hand, 15, 11)], top, L, outline=4, size_hint=26)
        cv.paint([("ellipse", hand[0], hand[1], 13, 15)] +
                 [("capsule", hand, (hand[0] + dx, hand[1] - 22), 4.5, 3.5) for dx in (-12, -4, 4, 12)], skin, L,
                 outline=3, size_hint=24)
    cv.paint([("ellipse", 130, 158, 58, 30)], top, L, outline=4.5, tex=0.06)
    cv.paint([("ellipse", 130, 132, 46, 48)], skin, L, outline=5)
    cv.paint([("ellipse", 94, 136, 8, 12), ("ellipse", 166, 136, 8, 12)], skin, L, outline=3)
    hair = ("#2E3428", "#5A3E2A", "#4A4A4A", "#6E5A3A", None)[i % 5]
    if hair:
        cv.paint([("ellipse", 130, 140, 42, 40), ("ellipse", 120, 110, 20, 14)], hair, L, outline=3, tex=0.15)
        cv.flat([("line", [(118, 146), (130, 138), (140, 150), (128, 156)], 3)], "#1E1A16")


import sc_ch1  # noqa: E402,F401
import sc_ch2  # noqa: E402,F401
import sc_ch3  # noqa: E402,F401
import sc_ch4  # noqa: E402,F401
