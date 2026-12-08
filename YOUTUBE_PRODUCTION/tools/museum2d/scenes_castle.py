"""Castle episode scene table: one compact spec per JSON shot. Run with EP=castle."""
import math
import random

import numpy as np

import cards
import envs
import envs_castle as C
from anim import Cam, clamp, ease, ease_out
from castle_common import (FX, LW, LN, LZ, choice_spec, fx_crowd_back, fx_crowd_front, fx_lantern, make_shot,
                           zfront)
from episode import REGISTRY, SC, shots_of
from props import ctext, flashlight, beam, reach_hand, skateboard, walking_stick, smoke, fire
from rig import person


def H(x, y, k=1.1, a="idle", e="neutral", f=0, **kw):
    return ("hero", x, y, k, a, e, f, kw)


def G(x, y, k=1.1, a="idle", e="determined", f=0, **kw):
    kw.setdefault("prop", "stick")
    return ("gwen", x, y, k, a, e, f, kw)


def M(x, y, k=0.95, a="idle", e="neutral", f=0, **kw):
    return ("sam", x, y, k, a, e, f, kw)


def Z(x, y, k=1.0, a="shamble", f=-1, **kw):
    return ("zombie", x, y, k, a, "neutral", f, kw)


cam = lambda a, b: (a, b)          # noqa: E731
PUSH = ((1.0, 960, 540), (1.08, 960, 540))
GROUP_YARD = [H(820, 1000, 1.1, e="fear", f=1), G(1120, 1000, 1.15, f=-1), M(600, 1010, 0.95, f=1, prop="board")]


def S(p, cast=(), fx=(), c=None, **kw):
    d = dict(p=p, cast=list(cast), fx=list(fx), cam=c)
    d.update(kw)
    return d


# ---------------------------------------------------------------- custom bits
def title_post(f, t, u):
    k = ease(t / 0.6)
    g = f.mean(axis=2, keepdims=True)
    return (f * (1 - k) + (g * 0.8 + np.array([0.06, 0.05, 0.08], np.float32)) * k) * (1 - 0.35 * k)


def title_extra(ov, t, u):
    w = SC["S04"]["onscreen"][0].split(" · ")
    if t > 0.35:
        ov.text(w[0], 960, 300 - (1 - ease_out((t - 0.35) / 0.3)) * 60, 150, fill=(0xE8, 0x3A, 0x3A), stroke=10)
    if t > 0.6:
        ov.text(" · ".join(w[1:]), 960, 480, 84, fill=(0xFF, 0xF1, 0xD6), stroke=8)


def char_card(who, name, lines, expr="determined"):
    def f(cv, t, u):
        cards.char_card(cv, t, who, name, lines, LW, x0=1080, y0=230, expr=expr)
    return f


def portcullis(cv, t, u, drop=1.0):
    y = -600 + 1240 * drop
    for px in range(560, 1380, 60):
        cv.paint([("rrect", px - 9, y - 700, px + 9, y, 3)], "#2A2E36", LW, outline=4)
        cv.paint([("poly", [(px - 9, y), (px, y + 30), (px + 9, y)])], "#2A2E36", None, outline=3, flat=True)
    for yy in range(int(y - 680), int(y), 120):
        cv.paint([("rrect", 540, yy, 1400, yy + 16, 3)], "#2A2E36", LW, outline=4)


def bars_overlay(cv, t, u):
    portcullis(cv, t, u, 1.0)


def fact_card(draw):
    def f(cv, t, u):
        cards.panel(cv, 200, 160, 1720, 880)
        draw(cv, t, u)
    return f


def well_fact(cv, t, u):
    L = cards.L_CARD
    cv.paint([("poly", [(260, 420), (760, 300), (1260, 420), (1660, 840), (260, 840)])], "#8A7A5A", L, outline=5,
             tex=0.12)
    C.stone_wall(cv, L, 620, 200, 900, 330, seed=5, bw=40, bh=22)
    k = ease(clamp(t / 1.5))
    cv.paint([("rrect", 750, 330, 770, 330 + 480 * k, 3)], "#1A1418", None, outline=2, flat=True)
    cv.paint([("rrect", 260, 780, 1660, 840, 0)], "#3FA9F5", None, outline=3, flat=True, alpha=0.8)
    for i in range(int(6 * k)):   # stack of houses for scale
        cv.paint([("rrect", 1100, 760 - i * 80, 1200, 760 - i * 80 + 70, 4), ("poly", [(1090, 760 - i * 80),
                                                                                  (1150, 730 - i * 80),
                                                                                  (1210, 760 - i * 80)])],
                 "#D8B898", L, outline=3)


def slit_fact(cv, t, u):
    L = cards.L_CARD
    cv.paint([("poly", [(560, 300), (1360, 300), (1360, 760), (1000, 760), (980, 520), (940, 520), (920, 760),
                        (560, 760)])], "#8E8676", L, outline=6, tex=0.12)
    cv.paint([("poly", [(920, 760), (940, 520), (980, 520), (1000, 760)])], "#2A2228", None, outline=4, flat=True)
    k = ease(clamp(t / 1.2))
    for a in (-1, 1):
        cv.flat([("line", [(960, 530), (960 + a * 300 * k, 300)], 4)], "#D7263D")
    person(cv, L, 960, 860, 0.5, "hero", shadow=False, back=True)


def toilet_fact(cv, t, u):
    L = cards.L_CARD
    C.stone_wall(cv, L, 500, 220, 900, 760, seed=9, bw=50, bh=28)
    cv.paint([("rrect", 900, 380, 1060, 470, 6)], "#8E8676", L, outline=5)
    cv.paint([("rrect", 260, 760, 1660, 840, 0)], "#3A6A5A", None, outline=4, flat=True)
    ph = (t * 1.2) % 1
    cv.paint([("ellipse", 1000, 480 + ph * 280, 10, 14)], "#6A5A3A", None, outline=2, flat=True)


def rochester_fact(cv, t, u):
    L = cards.L_CARD
    cv.paint([("rrect", 260, 600, 1660, 840, 10)], "#8A6E4E", L, outline=5, tex=0.15)
    C.stone_wall(cv, L, 760, 230, 1260, 600, seed=31, bw=60, bh=34)
    cv.paint([("rrect", 640, 640, 1240, 760, 30)], "#2A1E1A", None, outline=5, flat=True)
    for px in range(700, 1240, 90):
        cv.paint([("rrect", px - 9, 640, px + 9, 760, 3)], "#B8864A", L, outline=3)
    if t > 0.8:
        for i in range(7):
            x = 700 + i * 80
            h = 60 + 30 * math.sin(t * 9 + i)
            cv.paint([("poly", [(x - 30, 760), (x, 760 - h), (x + 30, 760)])], "#FF8A1E", None, outline=0, flat=True)
    for i in range(5):
        x, y = 340 + (i % 3) * 110, 680 + (i // 3) * 80
        cv.paint([("ellipse", x, y, 48, 30), ("ellipse", x + 44, y - 4, 20, 18)], "#F2A8B0", L, outline=4)
    ctext(cv, "x40", 330, 800, 64, "#7A2A1E")


def corner_fall(cv, t, u):
    rochester_fact(cv, 2.0, u)
    k = ease(clamp(t / 1.5))
    cv.paint([("poly", [(1180, 600 + 200 * k), (1260, 600 + 220 * k), (1260, 260 + 300 * k), (1200, 380 + 260 * k)])],
             "#8E8676", cards.L_CARD, outline=4)


def starve_fact(cv, t, u):
    for i, x in enumerate((640, 960, 1280)):
        person(cv, cards.L_CARD, x, 760, 0.9, "hero", scarf=False, expr="exhausted", shadow=False,
               outfit=dict(top="#8A7A5A"), pose=dict(lean=10, head=10))
    cv.paint([("rrect", 880, 560, 1040, 600, 10)], "#C8A060", cards.L_CARD, outline=4)


def kenilworth_fact(cv, t, u):
    L = cards.L_CARD
    cv.paint([("ellipse", 960, 520, 620, 280)], "#3FA9F5", None, outline=6, flat=True)
    C.stone_wall(cv, L, 840, 380, 1080, 560, seed=7, bw=40, bh=22)
    C.battlements(cv, L, 840, 1080, 380, 30, 20, 30)
    bx = 420 + 300 * ease(clamp(t / 2)) - 300 * ease(clamp((t - 2.2) / 1.0))
    for i in range(3):
        cv.paint([("poly", [(bx + i * 90 - 40, 700), (bx + i * 90 + 40, 700), (bx + i * 90 + 30, 730),
                            (bx + i * 90 - 30, 730)])], "#6A4426", L, outline=3)


def dysentery_fact(cv, t, u):
    cv.paint([("rrect", 420, 360, 860, 760, 10)], "#8A7A5A", cards.L_CARD, outline=5)
    ctext(cv, "2 DAYS", 640, 560, 80, cards.INK)
    cv.paint([("ellipse", 1240, 600, 90, 110), ("poly", [(1160, 560), (1240, 400), (1320, 560)])], "#8AB0C0",
             cards.L_CARD, outline=5)
    cards.red_x(cv, 1240, 580, 1.0, clamp((t - 0.6) / 0.5))


def murder_fact(cv, t, u):
    L = cards.L_CARD
    C.stone_wall(cv, L, 400, 220, 1520, 420, seed=3, bw=60, bh=30)
    for mx in (620, 960, 1300):
        cv.paint([("rrect", mx - 40, 400, mx + 40, 430, 4)], "#1A1418", None, outline=3, flat=True)
    icons = [("STONES", "#8E8676"), ("WATER", "#3FA9F5"), ("SAND", "#D8B878"), ("LIME", "#F2F2F2")]
    for i, (lab, col) in enumerate(icons):
        if t > 0.3 + i * 0.3:
            x = 460 + i * 280
            cv.paint([("ellipse", x + 70, 600, 70, 60)], col, L, outline=5)
            ctext(cv, lab, x + 70, 710, 34, cards.INK)
    if t > 1.6:
        cv.paint([("rrect", 1580, 520, 1660, 660, 12)], "#2A2A2A", L, outline=4)
        cards.red_x(cv, 1620, 590, 0.6, clamp((t - 1.6) / 0.4))


def harlech_fact(cv, t, u):
    L = cards.L_CARD
    cv.paint([("rrect", 260, 600, 1660, 840, 0)], "#3FA9F5", None, outline=4, flat=True)
    cv.paint([("poly", [(400, 600), (500, 360), (900, 330), (1000, 600)])], "#7A6A5A", L, outline=5, tex=0.15)
    C.stone_wall(cv, L, 520, 200, 880, 360, seed=11, bw=40, bh=22)
    C.battlements(cv, L, 520, 880, 200, 30, 20, 30)
    sx = 1500 - 360 * ease(clamp(t / 2.5))
    cv.paint([("poly", [(sx - 100, 640), (sx + 100, 640), (sx + 70, 700), (sx - 70, 700)])], "#6A4426", L, outline=4)
    cv.paint([("poly", [(sx, 640), (sx, 520), (sx + 70, 620)])], "#F2E6C8", L, outline=3)


def endscreen(cv, t, u):
    k = ease_out(clamp(t / 0.4))
    cv.paint([("rrect", 180, 300, 180 + 820 * k, 760, 20)], "#1A1420", None, outline=6, flat=True, alpha=0.7)
    cv.paint([("ellipse", 1440, 530, 200 * k, 200 * k)], "#1A1420", None, outline=6, flat=True, alpha=0.7)


def boat(cv, t, x, y, s=1.0):
    cv.paint([("poly", [(x - 260 * s, y), (x + 260 * s, y), (x + 200 * s, y + 90 * s), (x - 220 * s, y + 90 * s)])],
             "#E8602A", LW, outline=5)
    cv.paint([("rrect", x - 120 * s, y - 90 * s, x + 80 * s, y, 10 * s)], "#F2F2F2", LW, outline=5)
    cv.paint([("rrect", x - 100 * s, y - 70 * s, x + 60 * s, y - 40 * s, 6 * s)], "#26324E", None, outline=3, flat=True)


def sea_boat(cv, t, u, x0=1500, x1=1100, y=700, s=0.5):
    boat(cv, t, x0 + (x1 - x0) * ease(u), y + math.sin(t * 2) * 6, s)


# ---------------------------------------------------------------- the table: scene -> list of shot specs
T = {}
T["S01"] = [S("passage", fx=[("thud_lines", dict(x=960, y=700, period=0.7))], c=cam((1.1, 960, 700), (1.2, 960, 720)),
              shake=5),
            S("gate", fx=[("crowd_back", dict(y0=860, rows=5, half=420))], c=cam((1.15, 960, 700), (1.05, 960, 620)))]
T["S02"] = [S("passage", fx=[("dust", dict(box=(400, 160, 1500, 700)))], c=cam((1.2, 960, 300), (1.3, 960, 260))),
            S("tower", cast=[H(960, 1000, 1.4, e="fear", f=0, lean=30, head=20, look=(0, 1))],
              c=cam((1.2, 960, 640), (1.25, 960, 660)))]
T["S03"] = [S("sea_grey", c=cam((1.0, 1200, 540), (1.08, 1300, 520))),
            S("wall", cast=[G(700, 990, 1.2, f=1), M(1220, 1000, 1.0, f=-1), H(960, 1010, 1.3, e="determined")],
              c=PUSH)]
T["S04"] = [S("wall", cast=[G(700, 990, 1.2, f=1), M(1220, 1000, 1.0, f=-1), H(960, 1010, 1.3, e="determined")],
              post=title_post, extra=title_extra, texts=[], twos=False)]
T["S05"] = [S("yard", cast=[H(860, 1000, 1.0, e="neutral", f=1), G(1300, 1000, 1.0, f=-1)] +
              [("sam", 300 + i * 160, 1040, 0.8, "walk", "neutral", 1, dict(dx=30)) for i in range(3)], c=PUSH),
            S("carpark", custom=lambda cv, t, u: (cv.paint([("rrect", 700 + min(t, 0.8) * 400, 820, 1000 + min(t, 0.8) * 400,
                                                                  920, 30)], "#C0392B", LW, outline=5),
                                                   FX["thud_lines"](cv, t, u, 1420, 870, 80, 160, 2.0) if t > 0.8 else None),
              c=cam((1.0, 960, 600), (1.05, 1100, 600)), shake=2)]
T["S06"] = [S("yard", cast=[G(600, 1000, 1.15, a="run", f=1, e="determined")], c=cam((1.1, 700, 640), (1.15, 900, 640))),
            S("yard", custom=char_card("gwen", "GWEN", ["HEAD VOLUNTEER", "70", "KNOWS EVERY STONE"]),
              soft=(400, 200, 1500, 820), cast=[G(520, 920, 1.5, f=1)])]
T["S07"] = [S("passage", custom=lambda cv, t, u: portcullis(cv, t, u, ease(clamp(t / 0.6))), twos=False, shake=4),
            S("passage", cast=[M(900, 1000, 1.1, a="run", e="fear", f=1, prop="board")],
              custom=lambda cv, t, u: portcullis(cv, t, u, 1.0)),
            S("yard", custom=char_card("sam", "SAM", ["15", "FAST"]), soft=(400, 200, 1500, 820),
              cast=[M(520, 920, 1.4, f=1, prop="board")])]
T["S08"] = [S("carpark", fx=[("crowd_front", dict(n=7, y=900, k=0.75, drift=-30))], custom=bars_overlay),
            S("passage", cast=[H(700, 1000, 1.2, e="shock", f=1), G(1000, 1000, 1.25, f=0, e="fear"),
                               M(1280, 1010, 1.05, f=-1, e="fear")], c=PUSH)]
T["S09"] = [S("passage", fx=[("phone", dict(lines=("",), x=960, y=860, s=0.7))], c=cam((1.2, 960, 800), (1.3, 960, 800))),
            S("card", fx=[("phone", dict(lines=("COAST", "EVACUATION", "BY SEA:", "DAY 30"), s=1.4))])]
T["S10"] = [S("wall_night", cast=[G(600, 990, 1.1, a="walk", f=1, prop="lantern"), H(860, 1000, 1.1, a="walk", f=1),
                                  M(1080, 1005, 0.95, a="walk", f=1)], c=cam((1.0, 900, 540), (1.06, 1000, 540))),
            S("card", fx=[("bigcard", dict(lines=("RAVENSCAR", "KEEP", "CURTAIN WALL", "GATEHOUSE")))])]
T["S11"] = [S("card", fx=[("phone", dict(lines=("CALLING", "MUM...")))]),
            S("yard", cast=[M(900, 1000, 1.1, a="sit", e="exhausted", f=1), H(1120, 1000, 1.15, a="sit", e="neutral",
                                                                              f=-1)], c=PUSH, post=lambda f, t, u: f * 0.55)]
T["S12"] = [S("gate", fx=[("crowd_back", dict(y0=880, rows=3, half=260, push=2))], c=PUSH),
            S("tower", cast=[G(700, 1000, 1.3, f=1, armR=(120, -20))], c=PUSH)]
T["S13"] = [S("card", custom=fact_card(slit_fact)), S("tower", cast=[H(960, 1000, 1.3, e="determined", back=True)])]
T["S14"] = [S("tower", c=cam((1.6, 960, 470), (1.7, 960, 470))),
            S("card", fx=[("bigcard", dict(lines=("WATCH LOG", "|||| |||| |||| ...", "40  52  61")))])]
T["S15"] = [S("yard", soft=(1400, 400, 1920, 800), cast=[H(960, 1100, 1.6, e="shock", armR=(120, -10))]),
            S("card", fx=[("bigcard", dict(lines=("LEMONADE", "x 30")))])]
T["S16"] = [S("yard", custom=lambda cv, t, u: C.well(cv, LW, 960, 880, 1.0),
              cast=[G(1320, 960, 1.15, f=-1, e="determined", armR=(-40, -60))], c=PUSH),
            S("yard", custom=lambda cv, t, u: C.well(cv, LW, 960, 880, 1.0, grille=False),
              cast=[H(960, 860, 1.2, e="fear", lean=40, head=20, look=(0, 1))], c=cam((1.5, 960, 760), (1.6, 960, 800)))]
T["S17"] = [S("card", custom=fact_card(well_fact)), S("card", custom=fact_card(well_fact))]
T["S18"] = [S("yard", custom=lambda cv, t, u: C.well(cv, LW, 960, 700, 1.8), c=cam((1.7, 1270, 700), (1.8, 1270, 700)))]
T["S19"] = [S("yard", custom=lambda cv, t, u: C.well(cv, LW, 960, 880, 1.0, open_k=ease(clamp(t / 1.0))),
              cast=[H(760, 960, 1.2, e="determined", f=1, armR=(80, 20))], c=cam((1.3, 960, 760), (1.35, 960, 760))),
            S("yard", fx=[("flags", dict(x=700, y=1000))], cast=[M(960, 1000, 1.2, e="determined", armL=(40, 60),
                                                                   armR=(-40, -60))], c=PUSH),
            S("yard", custom=lambda cv, t, u: C.well(cv, LW, 960, 700, 1.6, grille=False),
              c=cam((1.5, 960, 700), (1.7, 960, 720)))]
T["S20"] = [S("yard", custom=lambda cv, t, u: (C.well(cv, LW, 960, 880, 1.0, grille=False),
                                              cv.paint([("poly", [(880, 880 - 120 * ease(u)), (1040, 880 - 120 * ease(u)),
                                                                  (1020, 960 - 120 * ease(u)), (900, 960 - 120 * ease(u))])],
                                                       "#9AA4B2", LW, outline=4)), c=cam((1.4, 960, 800), (1.45, 960, 780))),
            S("yard", cast=[H(820, 1000, 1.2, e="relief", f=1), G(1120, 1000, 1.2, e="relief", f=-1),
                            M(600, 1010, 1.0, e="relief", f=1)], c=PUSH)]
T["S21"] = [S("corner_night", fx=[("dust", dict(box=(760, 300, 1160, 900), col="#C8C0B0"))],
              c=cam((1.1, 960, 560), (1.2, 960, 600))),
            S("corner_night", fx=[("dust", dict(box=(760, 300, 1160, 900), col="#C8C0B0"))], shake=3,
              c=cam((1.5, 960, 700), (1.55, 960, 720)))]
T["S22"] = [S("carpark", fx=[("crowd_front", dict(n=8, y=920, k=0.7))], c=PUSH),
            S("yard", cast=[M(960, 1000, 1.4, e="wince", legL=(10, 0), legR=(-10, 0))], c=PUSH)]
T["S23"] = [S("card", custom=fact_card(toilet_fact)), S("card", fx=[("bigcard", dict(lines=("BODIAM CASTLE", "28")))])]
T["S24"] = [S("garderobe", c=cam((1.2, 1500, 600), (1.3, 1500, 620))),
            S("garderobe", cast=[M(1100, 1000, 1.3, e="relief", f=1, armR=(120, -20))],
              custom=lambda cv, t, u: (cv.paint([("rrect", 1380, 420, 1620, 520, 6)], "#F2F2F2", LW, outline=4),
                                       ctext(cv, "ENGAGED", 1500, 470, 40, "#D7263D")))]
T["S25"] = [S("yard", soft=(0, 400, 960, 940), custom=lambda cv, t, u: [cv.paint([("ellipse", 400 + i * 160, 900, 70, 40)],
                                                                                  "#C8A060", LW, outline=4) for i in range(6)]),
            S("card", fx=[("bigcard", dict(lines=("200 ROLLS", "1 BOX OF FUDGE", "DRIED PEAS")))])]
T["S26"] = [S("hall", cast=[H(700, 1000, 1.2, e="neutral", f=1), G(1000, 1000, 1.2, f=0), M(1250, 1005, 1.0, f=-1)],
              c=PUSH),
            S("card", custom=lambda cv, t, u: (cards.panel(cv, 300, 170, 1620, 640),
                                               cards.calendar(cv, 350, 220, t * 2.2, lit=30, total=30, cell=112, cols=10,
                                                              lit_col="#5A9A3A", text="PEAS")))]
T["S27"] = [S("hall_fire", cast=[M(960, 1000, 1.3, e="relief", armR=(150, -40))], c=PUSH),
            S("hall_fire", cast=[M(900, 1000, 1.3, e="relief", armR=(160, -60), armL=(-40, 20))],
              fx=[("lantern", dict(x=1300, y=900))], c=cam((1.2, 960, 640), (1.25, 960, 640)))]
T["S28"] = [S("hall", cast=[G(960, 1000, 1.4, e="neutral")], c=PUSH),
            S("hall", cast=[H(760, 1000, 1.3, e="deadpan", f=1), M(1160, 1005, 1.15, e="deadpan", f=-1)], c=PUSH)]
T["S29"] = [S("corner", fx=[("crowd_front", dict(n=10, y=980, x0=600, x1=1350, k=0.8, drift=0))], c=PUSH),
            S("wall", cast=[H(960, 1010, 1.4, e="shock", lean=20, look=(0, 1))], c=PUSH)]
T["S30"] = [S("card", custom=fact_card(rochester_fact), stamp_x=1560, stamp_y=280),
            S("card", custom=fact_card(corner_fall))]
T["S31"] = [S("card", custom=fact_card(starve_fact)), S("hall", cast=[], fx=[("lantern", dict(x=960, y=900))])]
T["S32"] = [S("corner", cast=[M(700 + 0, 1000, 1.1, a="walk", e="determined", f=1, dx=60), H(1100, 1000, 1.1,
                                                                                            e="determined", f=-1)],
              c=PUSH),
            S("corner", cast=[M(500, 1000, 1.1, a="walk", e="determined", f=1, dx=120)], c=PUSH)]
T["S33"] = [S("yard", cast=[G(1100, 1000, 1.2, a="walk", f=-1, dx=-40), H(700, 1000, 1.1, a="sit", e="exhausted", f=1)],
              c=PUSH),
            S("wall_sunny", cast=[G(800, 1000, 1.3, f=1, armR=(150, -40)), M(1150, 1010, 1.1, f=-1)], c=PUSH)]
T["S34"] = [S("gate", fx=[("crowd_front", dict(n=9, y=1000, k=0.85, drift=-20))], c=PUSH),
            S("hall", fx=[("bigcard", dict(lines=("CASTLE PLAN", "MOAT", "STREAM")))])]
T["S35"] = [S("card", custom=fact_card(kenilworth_fact)), S("card", custom=fact_card(kenilworth_fact)),
            S("card", fx=[("bigcard", dict(lines=("KENILWORTH", "172 DAYS")))])]
T["S36"] = [S("hall", fx=[("bigcard", dict(lines=("STREAM", "→ CULVERT → SEA")))]),
            S("culvert", cast=[H(960, 1000, 1.2, a="creep", e="fear", prop="torch")], c=PUSH)]
T["S37"] = [S("culvert", cast=[H(760, 1000, 1.2, e="determined", f=1), M(1160, 1000, 1.0, e="determined", f=-1)],
              c=PUSH),
            S("gate", custom=lambda cv, t, u: cv.paint([("rrect", -20, 1080 - 200 * ease(u), 1940, 1100, 0)], "#3A5A6A",
                                                       None, outline=0, flat=True, alpha=0.8))]
T["S38"] = [S("gate", fx=[("wading", dict(n=7, y=1000))], c=PUSH),
            S("wall", cast=[G(700, 990, 1.2, f=1, e="relief"), H(960, 1010, 1.3, e="relief"), M(1220, 1000, 1.0, f=-1,
                                                                                               e="relief")], c=PUSH)]
T["S39"] = [S("hall", cast=[H(960, 900, 1.2, a="lie", e="neutral")], post=lambda f, t, u: f * 1.15),
            S("hall", soft=(500, 500, 1400, 1006), custom=lambda cv, t, u: (
                cv.paint([("rrect", 820, 640, 1100, 760, 30)], "#F2F2F2", LW, outline=5),
                cv.paint([("ellipse", 960, 600, 30, 30)], "#9A5AD0", LW, outline=4)))]
T["S40"] = [S("hall", cast=[H(960, 1000, 1.4, e="exhausted")], c=PUSH),
            S("hall", cast=[G(760, 1000, 1.3, e="deadpan", f=1), M(1160, 1005, 1.15, e="deadpan", f=-1)], c=PUSH)]
T["S41"] = [S("card", fx=[("bigcard", dict(lines=("GIFT SHOP", "OUTSIDE THE WALLS")))]),
            S("carpark", c=cam((1.6, 1400, 560), (1.7, 1400, 580)))]
T["S43"] = [S("corner", c=cam((1.3, 960, 860), (1.4, 960, 880))),
            S("carpark", fx=[("crowd_front", dict(n=6, y=900, k=0.75, drift=0))],
              cast=[M(200, 960, 0.9, a="run", e="determined", f=1, dx=500, prop="board")]),
            S("passage", cast=[M(1300, 1000, 1.2, a="run", e="relief", f=-1, dx=-300)], shake=3)]
T["S44"] = [S("hall", custom=lambda cv, t, u: [cv.paint([("ellipse", 600 + i * 90, 920, 40, 20), ("rrect", 560 + i * 90,
                                                                                                    860, 640 + i * 90,
                                                                                                    920, 4)],
                                                        "#2F6FD0" if i % 2 else "#C0392B", LW, outline=3)
                                               for i in range(9)]),
            S("hall", cast=[M(900, 1000, 1.3, e="relief", armR=(170, 0)), G(1300, 1000, 1.2, e="deadpan", f=-1)])]
T["S45"] = [S("yard", cast=[H(960, 1000, 1.5, e="exhausted", f=0)], post=lambda f, t, u: f * 0.45),
            S("yard", post=lambda f, t, u: f * 0.25, c=cam((1.0, 960, 540), (1.05, 960, 520)))]
T["S46"] = [S("yard", cast=[M(960, 1000, 1.4, e="relief", armR=(120, -20))], c=PUSH),
            S("hall", fx=[("lantern", dict(x=960, y=820, s=1.6))], c=cam((1.3, 960, 700), (1.4, 960, 700)))]
T["S47"] = [S("hall", fx=[("lantern", dict(x=960, y=900))], cast=[G(960, 1000, 1.3, e="relief")], c=PUSH),
            S("hall", fx=[("lantern", dict(x=960, y=900))], cast=[H(700, 1000, 1.2, a="sit", e="relief", f=1),
                                                                  M(1220, 1000, 1.05, a="sit", e="relief", f=-1)])]
T["S48"] = [S("hall", c=cam((1.3, 960, 760), (1.35, 960, 760))),
            S("hall", cast=[M(960, 1000, 1.3, e="fear", f=1, back=True)])]
T["S49"] = [S("hall", cast=[G(960, 940, 1.2, a="lie", e="exhausted")], c=PUSH),
            S("hall", soft=(500, 500, 1400, 1006), custom=lambda cv, t, u: cv.paint(
                [("ellipse", 960, 760, 200, 70)], "#6A6A4A", LW, outline=5))]
T["S50"] = [S("card", custom=fact_card(dysentery_fact)), S("card", custom=fact_card(dysentery_fact))]
T["S52"] = [S("wall_night", cast=[H(960, 1000, 1.3, e="neutral", prop="lantern")], c=PUSH),
            S("gate", fx=[("wading", dict(n=6, y=1000))], post=lambda f, t, u: f * 0.4)]
T["S53"] = [S("wall_night", cast=[H(960, 1300, 2.2, e="neutral")], c=PUSH),
            S("wall_night", fx=[("lantern", dict(x=1200, y=900, s=0.6))], c=cam((1.0, 960, 540), (1.04, 960, 520)))]
T["S54"] = [S("hall_fire", cast=[M(960, 1000, 1.3, e="determined", armR=(80, 10))], c=PUSH),
            S("hall_fire", custom=lambda cv, t, u: [cv.paint([("ellipse", 820 + i * 50, 700 - ((t * 2 + i * 0.3) % 1) * 30,
                                                                12, 10)], "#E8F4FF", None, outline=2, flat=True)
                                                    for i in range(6)], c=cam((1.6, 960, 720), (1.7, 960, 700))),
            S("hall_fire", cast=[G(960, 940, 1.3, a="sit", e="deadpan")], c=PUSH)]
T["S55"] = [S("yard", cast=[M(960, 1000, 1.3, e="determined", back=False, armL=(30, 40), armR=(-20, -40))], c=PUSH),
            S("card", fx=[("bigcard", dict(lines=("WIND-UP RADIO",)))])]
T["S56"] = [S("hall", fx=[("lantern", dict(x=960, y=900))], custom=lambda cv, t, u: [
                cv.flat([("line", [(700 + i * 120, 500), (760 + i * 120, 460)], 4)], "#F2EAE0") for i in range(4)],
              c=cam((1.5, 960, 700), (1.6, 960, 700))),
            S("hall", fx=[("lantern", dict(x=960, y=900))], cast=[H(700, 1000, 1.2, e="shock", f=1),
                                                                  G(960, 1000, 1.2, e="determined"),
                                                                  M(1220, 1005, 1.0, e="shock", f=-1)])]
T["S57"] = [S("yard", cast=[M(960, 1000, 1.3, a="sit", e="neutral")], c=PUSH),
            S("yard", cast=[H(760, 1000, 1.2, e="neutral", f=1), G(1160, 1000, 1.2, e="relief", f=-1)], c=PUSH)]
T["S58"] = [S("hall", cast=[G(960, 1000, 1.3, e="determined", armR=(60, 60), armL=(-60, -60))], c=PUSH),
            S("hall", fx=[("lantern", dict(x=960, y=820))], cast=[M(960, 1000, 1.3, e="relief")], c=PUSH)]
T["S59"] = [S("gate", fx=[("crowd_back", dict(y0=860, rows=5, half=420))], shake=4, c=PUSH),
            S("passage", custom=lambda cv, t, u: portcullis(cv, t, u, 1.0 + 0.01 * math.sin(t * 30)), shake=3)]
T["S60"] = [S("card", custom=fact_card(murder_fact)), S("card", custom=fact_card(murder_fact))]
T["S61"] = [S("tower", cast=[G(960, 1000, 1.3, e="determined", armR=(60, 30))],
              custom=lambda cv, t, u: [cv.paint([("rrect", 400 + i * 140, 880, 520 + i * 140, 960, 10)], "#D8C8A0", LW,
                                                outline=4) for i in range(3)]),
            S("passage", fx=[("sandfall", dict())], c=cam((1.1, 960, 500), (1.15, 960, 500)))]
T["S62"] = [S("passage_sand", fx=[("lantern", dict(x=1600, y=500, s=0.8))], c=PUSH),
            S("gate", fx=[("crowd_back", dict(y0=880, rows=4, half=380, push=0))], c=PUSH)]
T["S63"] = [S("wall", cast=[G(700, 990, 1.2, a="sit", e="relief", f=1), H(960, 1000, 1.25, a="sit", e="relief"),
                            M(1220, 1000, 1.05, a="sit", e="relief", f=-1)], c=PUSH),
            S("wall", cast=[M(960, 1000, 1.4, e="deadpan", armL=(40, 120), armR=(-40, -120))], c=PUSH)]
T["S64"] = [S("hall", cast=[G(960, 980, 1.2, e="fear", tremble=1.0), M(1180, 1000, 1.0, e="relief", f=-1)],
              custom=lambda cv, t, u: skateboard(cv, LW, 960, 990, 1.2, 0)),
            S("hall", cast=[G(400 + 1100 * ease(clamp(0.5)), 980, 1.2, e="relief", armR=(170, 0))],
              custom=lambda cv, t, u: skateboard(cv, LW, 950, 990, 1.2, 0), c=cam((1.0, 900, 540), (1.06, 1100, 540)))]
T["S65"] = [S("wall_night", cast=[H(400, 1000, 1.2, e="fear", f=1, prop="lantern")], c=PUSH),
            S("wall_night", cast=[Z(1500, 1000, 1.1, f=-1)], c=cam((1.2, 1400, 600), (1.3, 1400, 620)))]
T["S66"] = [S("wall_night", cast=[Z(900, 1000, 1.3, f=-1)], c=PUSH),
            S("hall", cast=[G(800, 940, 1.1, a="lie", e="neutral"), M(1200, 940, 0.95, a="lie", e="neutral")],
              post=lambda f, t, u: f * 0.6)]
T["S67"] = [S("wall_night", cast=[H(1100 - 200 * ease(clamp(0.5)), 1000, 1.2, a="walk", e="fear", f=1, prop="lantern"),
                                  Z(700, 1000, 1.1, f=1)], c=PUSH),
            S("tower", cast=[Z(960, 1000, 1.2, f=1)], post=lambda f, t, u: f * 0.6),
            S("tower", cast=[H(960, 1000, 1.3, e="determined", armR=(90, 0))], fx=[("thud_lines", dict(x=960, y=600))])]
T["S68"] = [S("yard", cast=[M(960, 1000, 1.3, e="relief", armR=(80, 30))],
              custom=lambda cv, t, u: (cv.paint([("rrect", 1100, 620, 1500, 780, 6)], "#F2F2F2", LW, outline=4),
                                       ctext(cv, "OCCUPIED.", 1300, 670, 44, "#D7263D"),
                                       ctext(cv, "PERMANENTLY.", 1300, 730, 34, "#1A1418"))),
            S("tower", fx=[("thud_lines", dict(x=960, y=600, period=1.2))])]
T["S69"] = [S("yard", custom=lambda cv, t, u: C.well(cv, LW, 960, 880, 1.0, grille=False), shake=3,
              c=cam((1.4, 960, 800), (1.5, 960, 820))),
            S("yard", custom=lambda cv, t, u: C.well(cv, LW, 960, 700, 1.6, grille=False),
              cast=[H(700, 1000, 1.3, e="shock", f=1), M(1200, 1000, 1.1, e="shock", f=-1)])]
T["S70"] = [S("hall", cast=[M(960, 1000, 1.3, e="determined", armL=(40, 60), armR=(-40, -60))], c=PUSH),
            S("chapel", cast=[H(1500, 1000, 1.2, e="determined", armR=(170, 0), armL=(-170, 0))], c=PUSH)]
T["S71"] = [S("yard", fx=[("lantern", dict(x=1200, y=900))], custom=lambda cv, t, u: C.well(cv, LN, 960, 880, 1.0,
                                                                                            grille=False),
              cast=[H(800, 1000, 1.2, e="exhausted", f=1)], post=lambda f, t, u: f * 0.5),
            S("yard", custom=lambda cv, t, u: C.well(cv, LW, 960, 880, 1.0, grille=False),
              cast=[H(800, 1000, 1.2, e="relief", f=1, armR=(160, 0), armL=(140, 0)), G(1200, 1000, 1.15, e="relief",
                                                                                        f=-1)], c=PUSH)]
T["S72"] = [S("yard", cast=[G(960, 1000, 1.3, e="determined", armR=(90, 0))], c=PUSH),
            S("stairs", c=cam((1.0, 700, 600), (1.12, 700, 700)))]
T["S73"] = [S("card", custom=fact_card(harlech_fact)), S("card", custom=fact_card(harlech_fact))]
T["S74"] = [S("steps", cast=[H(600, 420, 0.9, e="determined", f=1)], c=PUSH),
            S("stairs", cast=[G(560, 400, 0.42, f=1), H(610, 404, 0.42, e="relief", f=1), M(650, 408, 0.36, f=1)],
              c=PUSH)]
T["S75"] = [S("hall", custom=lambda cv, t, u: [cv.paint([("ellipse", 600 + i * 360, 900, 90, 30)], "#C8A060", LW,
                                                        outline=4) for i in range(3)]),
            S("card", custom=lambda cv, t, u: (cards.panel(cv, 300, 170, 1620, 640),
                                               cards.calendar(cv, 350, 220, 10, lit=24, total=30, cell=112, cols=10,
                                                              lit_col="#5A5A66")))]
T["S76"] = [S("hall", cast=[H(800, 1000, 1.3, e="neutral", f=1, armR=(80, 10)), M(1160, 1000, 1.1, f=-1, back=True)]),
            S("hall", cast=[G(960, 1000, 1.4, e="relief", armR=(80, 10))], c=PUSH)]
T["S77"] = [S("steps", cast=[H(700, 520, 1.0, a="creep", e="determined", f=1)], c=PUSH),
            S("steps_gap", c=cam((1.3, 1100, 620), (1.4, 1100, 660)))]
T["S78"] = [S("stairs_grey", cast=[H(600, 460, 0.5, a="walk", f=1), M(660, 470, 0.45, a="walk", f=1)], c=PUSH),
            S("steps_gap", custom=lambda cv, t, u: cv.paint([("rrect", 760, 580, 1140, 610, 6)], "#7A5A3A", LW,
                                                            outline=4))]
T["S79"] = [S("steps_gap", custom=lambda cv, t, u: cv.paint([("rrect", 760, 580, 1140, 610, 6)], "#7A5A3A", LW,
                                                            outline=4),
              cast=[G(800 + 200 * ease(clamp(0.5)), 600, 0.9, a="creep", e="fear", f=1)]),
            S("steps", cast=[G(960, 700, 1.2, e="relief", armR=(30, 20))], c=PUSH)]
T["S80"] = [S("card", fx=[("bigcard", dict(lines=("ESCAPE ROUTE", "KEEP → DOOR", "210 STEPS → BRIDGE", "LANDING")))]),
            S("stairs_grey", cast=[G(560, 400, 0.42, a="walk", f=1), H(610, 404, 0.42, a="run", f=1),
                                   M(650, 408, 0.36, a="run", f=1)], c=PUSH)]
T["S81"] = [S("card", fx=[("bigcard", dict(lines=("9:02", "7:10", "6:00")))]),
            S("steps", cast=[G(960, 700, 1.2, a="sit", e="wince")], c=PUSH)]
T["S82"] = [S("chapel", c=cam((1.6, 480, 540), (1.7, 480, 560))),
            S("chapel", cast=[M(600, 1000, 1.2, e="determined", armR=(120, -40)), H(900, 1000, 1.2, e="relief", f=-1)],
              custom=lambda cv, t, u: ctext(cv, "SAM · GWEN · H", 520, 560, 26, "#2A2420"))]
T["S83"] = [S("corner_night", fx=[("rain", dict())], c=PUSH, shake=2),
            S("corner_night", fx=[("rain", dict()), ("dust", dict(box=(760, 400, 1160, 900), col="#8A7A6A"))], shake=4)]
T["S84"] = [S("corner_night", fx=[("rain", dict()), ("crowd_front", dict(n=14, y=900, k=0.5, drift=10))],
              post=lambda f, t, u: f * (1.6 if (t % 1.2) < 0.12 else 0.6)),
            S("wall_night", cast=[H(960, 1300, 2.2, e="shock")], fx=[("rain", dict())],
              post=lambda f, t, u: f * (1.5 if (t % 1.0) < 0.1 else 0.7))]
T["S86"] = [S("roof", fx=[("lantern", dict(x=960, y=960)), ("rain", dict(n=120))],
              cast=[G(760, 980, 1.0, a="sit", e="neutral", f=1), H(960, 990, 1.05, a="sit", e="determined"),
                    M(1160, 990, 0.9, a="sit", e="exhausted", f=-1)], c=PUSH),
            S("corner_night", fx=[("rain", dict())], c=PUSH, post=lambda f, t, u: f * 0.7)]
T["S87"] = [S("roof", fx=[("lantern", dict(x=960, y=960))], cast=[G(860, 980, 1.2, a="sit", e="relief", f=1),
                                                                  M(1080, 990, 1.0, a="sit", e="exhausted", f=-1)],
              c=PUSH),
            S("roof", fx=[("lantern", dict(x=960, y=960))], cast=[G(960, 990, 1.4, a="sit", e="relief")], c=PUSH)]
T["S88"] = [S("passage_sand", custom=lambda cv, t, u: reach_hand(cv, LZ, (960, 1000 - 100 * ease(u)), 180, 1.5),
              shake=2),
            S("roof_dawn", cast=[H(960, 1000, 1.4, e="shock", f=-1)], c=PUSH)]
T["S89"] = [S("corner_fallen", fx=[("dust", dict(box=(600, 400, 1300, 900), col="#B8A890"))], shake=6),
            S("yard", fx=[("crowd_front", dict(n=12, y=1000, k=0.85, drift=60))], post=lambda f, t, u: f * 0.75)]
T["S90"] = [S("sea_grey", custom=lambda cv, t, u: sea_boat(cv, t, u, 1700, 1400, 600, 0.25)),
            S("roof_dawn", cast=[M(960, 1000, 1.3, e="relief", armR=(170, -20), armL=(-170, 20))], c=PUSH)]
T["S91"] = [S("roof_dawn", cast=[H(960, 1000, 1.3, e="determined", armR=(150 + 30 * math.sin(0), 0))],
              fx=[("lantern", dict(x=1150, y=650))], c=PUSH),
            S("sea_grey", custom=lambda cv, t, u: (sea_boat(cv, t, u, 1400, 1300, 600, 0.25),
                                                   cv.soft([("ellipse", 1360, 560, 30, 30)], "#FFF0C0", blur=6,
                                                           alpha=1.0 if (t % 0.6) < 0.3 else 0.0, add=True)))]
T["S92"] = [S("stairs_grey", cast=[G(600, 470, 0.45, a="run", f=1), H(650, 480, 0.48, a="run", f=1),
                                   M(700, 490, 0.42, a="run", f=1)], c=PUSH),
            S("stairs_grey", fx=[("crowd_front", dict(n=6, y=420, x0=200, x1=520, k=0.35, drift=40))], c=PUSH)]
T["S93"] = [S("steps_gap", custom=lambda cv, t, u: cv.paint([("rrect", 760, 580, 1140, 610, 6)], "#7A5A3A", LW,
                                                            outline=4),
              cast=[G(960, 610, 1.0, e="fear", f=1, lean=-20), H(820, 600, 1.0, e="fear", f=1, armR=(120, -20))],
              shake=3),
            S("steps", cast=[M(960, 700, 1.3, e="determined", lean=-14, armR=(120, 10), armL=(100, -10))], shake=2),
            S("sea_grey", c=cam((1.4, 1100, 900), (1.5, 1100, 940)), shake=2)]
T["S94"] = [S("sea_grey", custom=lambda cv, t, u: boat(cv, t, 1200, 820, 1.2),
              cast=[M(700, 800, 1.0, a="run", e="fear", f=1, dx=160)]),
            S("sea_grey", custom=lambda cv, t, u: boat(cv, t, 1100, 820, 1.2), cast=[G(1050, 820, 1.0, e="relief")]),
            S("sea_grey", custom=lambda cv, t, u: (boat(cv, t, 1300 + 200 * ease(u), 820, 1.2),
                                                   fx_crowd_front(cv, t, u, n=5, y=980, x0=100, x1=600, k=0.8, drift=0)),
              cast=[H(1100, 820, 1.0, e="determined", f=1)])]
T["S95"] = [S("sea", custom=lambda cv, t, u: boat(cv, t, 960, 900, 2.0),
              cast=[M(960, 880, 1.3, e="relief", armR=(170, -150))]),
            S("sea", custom=lambda cv, t, u: boat(cv, t, 960, 900, 2.0),
              cast=[G(760, 880, 1.2, e="relief", f=1, armR=(100, 20)), M(980, 890, 1.0, e="relief"),
                    H(1220, 890, 1.15, e="relief", f=-1)])]
T["S96"] = [S("sea", custom=lambda cv, t, u: boat(cv, t, 1300 + 200 * ease(u), 820, 0.6),
              c=cam((1.0, 900, 540), (1.06, 900, 540))),
            S("sea", custom=lambda cv, t, u: cv.soft([("ellipse", 300, 360, 20, 20)], "#FFF0C0", blur=5,
                                                     alpha=1.0 if (t % 0.8) < 0.4 else 0.1, add=True),
              c=cam((1.6, 300, 420), (1.8, 300, 400)))]
T["S97"] = [S("sea", custom=lambda cv, t, u: boat(cv, t, 960, 1000, 2.4), cast=[H(960, 1050, 2.0, e="relief")]),
            S("card", custom=lambda cv, t, u: cards.choice_cards(cv, t, *SC["S42"]["onscreen"][:2]),
              c=cam((1.15, 960, 470), (1.12, 960, 480)), text_y=760)]
T["S98"] = [S("gate", post=lambda f, t, u: f * 0.4, c=PUSH),
            S("gate", custom=endscreen, post=lambda f, t, u: f * 0.4, texts=None),
            S("gate", custom=lambda cv, t, u: endscreen(cv, 5, u), post=lambda f, t, u: f * 0.4)]


def build(sid):
    s = SC[sid]
    entries = shots_of(sid)
    specs = list(T.get(sid, []))
    if s["type"] == "choice":
        cards_spec, hold_spec = choice_spec(sid)
        specs = [cards_spec] + specs
    out = []
    for e in entries:
        if e.get("hold"):
            spec = choice_spec(sid)[1]
        elif e.get("exempt"):
            spec = specs[-1]
        else:
            spec = dict(specs[min(e["shot"] - 1, len(specs) - 1)]) if specs else dict(p="card")
            if e.get("part"):   # split shot: second part gets a tighter camera set-up
                a, b = spec.get("cam") or PUSH
                spec["cam"] = ((b[0] + 0.12 * e["part"], b[1], b[2]), (b[0] + 0.12 * e["part"] + 0.06, b[1], b[2]))
        out.append(make_shot(sid, e, spec, e["shot"] - 1, len(s["shots"])))
    return out


for _sid in SC:
    REGISTRY[_sid] = (lambda sid: (lambda sc: build(sid)))(_sid)
