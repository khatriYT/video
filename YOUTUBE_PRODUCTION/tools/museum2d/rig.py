"""Jointed 2D stickman-style characters with volume: hero (intern / armoured), Mr. Okafor, Priya, zombies.

Coordinates are 1080p pixels. (x, y) = point between the feet on the ground; k = scale (1.0 ~ 330 px tall).
Angles in degrees: 0 = limb hanging straight down, positive = swung toward screen-right.
"""
import math

from gfx import C

SKIN = {"hero": "#F4EBDD", "okafor": "#8A5A3C", "priya": "#C98E62", "zombie": "#8FA88A", "gwen": "#F2D3BC",
        "sam": "#B9825A"}
EXPR = ("neutral", "fear", "shock", "determined", "exhausted", "relief", "wince", "deadpan", "sad")


def _pt(o, ang, L):
    a = math.radians(ang)
    return (o[0] + math.sin(a) * L, o[1] + math.cos(a) * L)


DEFAULT_POSE = dict(lean=0, head=0, armL=(-12, -6), armR=(12, 6), legL=(-6, 0), legR=(6, 0), look=(0, 0))


def skeleton(x, y, k, pose):
    p = dict(DEFAULT_POSE)
    p.update(pose or {})
    hip = (x, y - 122 * k)
    lean = p["lean"]
    neck = _pt(hip, 180 + lean, 96 * k)
    J = dict(hip=hip, neck=neck)
    for s, sx in (("L", -1), ("R", 1)):
        sh = (neck[0] + sx * 26 * k, neck[1] + 10 * k)
        a1, a2 = p["arm" + s]
        el = _pt(sh, a1, 52 * k)
        ha = _pt(el, a1 + a2, 50 * k)
        J["sh" + s], J["el" + s], J["ha" + s] = sh, el, ha
        hp = (hip[0] + sx * 15 * k, hip[1])
        l1, l2 = p["leg" + s]
        kn = _pt(hp, l1, 62 * k)
        ft = _pt(kn, l1 + l2, 60 * k)
        J["hp" + s], J["kn" + s], J["ft" + s] = hp, kn, ft
    J["head"] = _pt(neck, 180 + lean + p["head"], 50 * k)
    J["pose"] = p
    return J


def hand(cv, L, c, ang, k, skin, grip=False):
    """Palm + 4 fingers pointing along `ang` (limb direction)."""
    r = 11 * k
    prims = [("ellipse", c[0], c[1], r, r)]
    if k > 0.45:
        for i, off in enumerate((-26, -9, 9, 26)):
            a = ang + off * (0.35 if grip else 1.0)
            ln = (13 if i in (1, 2) else 11) * k * (0.6 if grip else 1.0)
            base = _pt(c, a, r * 0.6)
            tip = _pt(c, a, r * 0.6 + ln)
            prims.append(("capsule", base, tip, 4.2 * k, 3.4 * k))
        th = _pt(c, ang - 70, r * 0.9)
        prims.append(("capsule", c, th, 4.5 * k, 3.6 * k))
    cv.paint(prims, skin, L, outline=max(1.5, 3.2 * k), size_hint=24 * k)


def face(cv, J, k, who, expr="neutral", facing=0, blink=0.0, sweat=False):
    hx, hy = J["head"]
    lx, ly = J["pose"]["look"]
    ex = facing * 6 * k
    eye_r = (15 if who != "zombie" else 12) * k
    ink = "#1B1420"
    openv = {"neutral": 1.0, "fear": 1.15, "shock": 1.3, "determined": 0.8, "exhausted": 0.55, "relief": 0.75,
             "wince": 0.25, "deadpan": 0.5, "sad": 0.7}[expr] * (1 - blink)
    for s in (-1, 1):
        cx, cy = hx + s * 19 * k + ex, hy - 4 * k
        ry = max(1.5 * k, eye_r * 1.12 * openv)
        if who == "zombie":
            cv.soft([("ellipse", cx, cy, eye_r * 1.6, eye_r * 1.6)], "#C8FFE0", blur=8 * k, alpha=0.5, add=True)
            cv.paint([("ellipse", cx, cy, eye_r, ry * 0.8)], "#E8FFF0", None, outline=2.5 * k, flat=True)
            continue
        cv.paint([("ellipse", cx, cy, eye_r, ry)], "#FFFFFF", None, outline=3 * k, flat=True)
        if openv > 0.3:
            pr = eye_r * (0.52 if expr not in ("shock", "fear") else 0.42)
            px, py = cx + lx * 5 * k + ex * 0.4, cy + ly * 5 * k + 2 * k
            cv.flat([("ellipse", px, py, pr, min(pr, ry * 0.9))], ink)
            cv.flat([("ellipse", px - pr * 0.35, py - pr * 0.4, pr * 0.32, pr * 0.32)], "#FFFFFF")
            cv.flat([("ellipse", px + pr * 0.35, py + pr * 0.3, pr * 0.15, pr * 0.15)], "#FFFFFF")
        # eyebrows
        bt = {"neutral": (0, 0), "fear": (-8, 8), "shock": (-14, 0), "determined": (6, -10), "exhausted": (-2, 6),
              "relief": (-6, 2), "wince": (8, -8), "deadpan": (2, 0), "sad": (-10, 10)}[expr]
        inner = (cx - s * 10 * k, cy - eye_r * 1.25 - 6 * k + bt[1] * k * 0.6)
        outer = (cx + s * 12 * k, cy - eye_r * 1.25 - 6 * k + (bt[0] * -0.3 + bt[1] * -0.3) * k)
        cv.paint([("capsule", inner, outer, 3.4 * k, 2.6 * k)], "#D8D8D8" if who in ("okafor", "gwen") else "#3A2A24",
                 None, outline=0, flat=True)
    # nose
    cv.flat([("capsule", (hx + ex * 1.6, hy + 8 * k), (hx + ex * 1.6 + 3 * k, hy + 14 * k), 1.8 * k, 1.8 * k)],
            "#B98C70" if who == "hero" else "#5A3A28")
    # mouth
    my = hy + 24 * k
    mx = hx + ex * 1.2
    if who == "zombie":
        cv.flat([("poly", [(mx - 12 * k, my), (mx + 12 * k, my - 2 * k), (mx + 8 * k, my + 7 * k),
                           (mx - 9 * k, my + 6 * k)])], "#2A1A20")
        return
    if expr in ("shock", "fear"):
        cv.paint([("ellipse", mx, my + 2 * k, 9 * k, (12 if expr == "shock" else 7) * k)], "#5A1E28", None,
                 outline=2.5 * k, flat=True)
    elif expr in ("relief",):
        cv.paint([("poly", [(mx - 14 * k, my - 2 * k), (mx + 14 * k, my - 2 * k), (mx + 6 * k, my + 9 * k),
                            (mx - 6 * k, my + 9 * k)])], "#5A1E28", None, outline=2.5 * k, flat=True)
    elif expr in ("exhausted",):
        cv.paint([("ellipse", mx, my + 3 * k, 8 * k, 6 * k)], "#5A1E28", None, outline=2.5 * k, flat=True)
    elif expr == "wince":
        cv.flat([("line", [(mx - 12 * k, my + 2 * k), (mx - 4 * k, my - 2 * k), (mx + 4 * k, my + 2 * k),
                           (mx + 12 * k, my - 2 * k)], 3 * k)], ink)
    elif expr == "sad":     # small downturned curve
        cv.flat([("line", [(mx - 11 * k, my + 5 * k), (mx - 4 * k, my + 1 * k), (mx + 4 * k, my + 1 * k),
                           (mx + 11 * k, my + 5 * k)], 3 * k)], ink)
    elif expr == "determined":
        cv.flat([("line", [(mx - 11 * k, my + 1 * k), (mx + 11 * k, my - 1 * k)], 3.2 * k)], ink)
    else:
        cv.flat([("line", [(mx - 10 * k, my), (mx, my + (3 if expr == "neutral" else 0) * k),
                           (mx + 10 * k, my)], 3 * k)], ink)
    if sweat:
        for (dx, dy, s) in ((40, -20, 1.0), (-44, 0, 0.8)):
            sx, sy = hx + dx * k, hy + dy * k
            cv.paint([("ellipse", sx, sy + 4 * k, 5 * s * k, 7 * s * k), ("poly", [(sx - 4 * s * k, sy + 2 * k),
                      (sx, sy - 9 * s * k), (sx + 4 * s * k, sy + 2 * k)])], "#9FD6FF", None, outline=2 * k, flat=True)


def limb(cv, L, a, b, c, r0, r1, r2, col, k, tex=0.0):
    cv.paint([("capsule", a, b, r0, r1), ("capsule", b, c, r1, r2)], col, L, outline=4.2 * k, size_hint=r0 * 2.4,
             tex=tex)


def person(cv, L, x, y, k, who="hero", pose=None, expr="neutral", facing=0, armour=False, outfit=None, blink=0.0,
           sweat=False, props=None, shadow=True, scarf=None, back=False):
    J = skeleton(x, y, k, pose)
    skin = SKIN[who]
    o = dict(top="#D9E2EE", legs="#2E3442", shoe="#2A2024", accent=None)
    if who == "okafor":
        o = dict(top="#2C3E66", legs="#22304F", shoe="#141018")
    elif who == "priya":
        o = dict(top="#7A1F3D", legs="#4A4E5A", shoe="#2A2024")
    elif who == "gwen":     # castle volunteer, 70: long green re-enactor's dress, walking boots
        o = dict(top="#3E7A4A", legs="#2E3A30", shoe="#5A3A22")
    elif who == "sam":      # 15: blue hoodie, jeans, white trainers
        o = dict(top="#2F5F9E", legs="#3A4458", shoe="#E8E8E8")
    elif who == "zombie":
        o = dict(top=(outfit or "#6A6E5A"), legs="#3A3A36", shoe="#2A2622")
    if outfit and who != "zombie":
        o.update(outfit)
    steel, steel_d, brass = "#AEB8C6", "#7E8A9A", "#C9A24A"
    if shadow:
        cv.soft([("ellipse", x, y + 4 * k, 70 * k, 12 * k)], "#000000", blur=8 * k, alpha=0.35)
    # back pack (Priya) behind body
    if who == "priya":
        n = J["neck"]
        cv.paint([("rrect", n[0] - 34 * k, n[1] + 6 * k, n[0] + 34 * k, n[1] + 80 * k, 14 * k)], "#E0A030", L,
                 outline=4 * k)
    # legs
    for s in ("L", "R"):
        col = steel if armour == "full" else o["legs"]
        limb(cv, L, J["hp" + s], J["kn" + s], J["ft" + s], 15 * k, 13 * k, 12 * k, col, k)
        ft = J["ft" + s]
        sx = 1 if s == "R" else -1
        cv.paint([("ellipse", ft[0] + sx * 8 * k, ft[1] - 2 * k, 20 * k, 9 * k)],
                 steel_d if armour == "full" else o["shoe"], L, outline=3.5 * k)
    # torso
    hp, n = J["hip"], J["neck"]
    tw = 38 * k if who != "priya" else 33 * k
    torso = [("poly", [(n[0] - tw, n[1] + 4 * k), (n[0] + tw, n[1] + 4 * k), (hp[0] + tw * 0.82, hp[1] + 6 * k),
                       (hp[0] - tw * 0.82, hp[1] + 6 * k)]),
             ("ellipse", n[0], n[1] + 10 * k, tw, 16 * k), ("ellipse", hp[0], hp[1], tw * 0.84, 14 * k)]
    cv.paint(torso, o["top"], L, outline=4.5 * k, tex=0.04)
    if who == "gwen":     # long skirt over the legs + cream shawl collar
        cv.paint([("poly", [(hp[0] - tw * 0.85, hp[1] - 6 * k), (hp[0] + tw * 0.85, hp[1] - 6 * k),
                            (hp[0] + tw * 1.25, hp[1] + 100 * k), (hp[0] - tw * 1.25, hp[1] + 100 * k)])], o["top"], L,
                 outline=4.5 * k, tex=0.06)
        cv.paint([("ellipse", n[0], n[1] + 12 * k, tw * 0.95, 18 * k)], "#E8DCC0", L, outline=3.5 * k)
    if who == "sam":      # hood behind the neck, front pocket, drawstrings
        cv.paint([("ellipse", n[0], n[1] + 2 * k, tw * 0.9, 16 * k)], "#26508A", L, outline=3.5 * k)
        cv.paint([("rrect", hp[0] - tw * 0.55, hp[1] - 36 * k, hp[0] + tw * 0.55, hp[1] - 6 * k, 8 * k)], "#26508A",
                 None, outline=3 * k, flat=True)
        cv.flat([("line", [(n[0] - 8 * k, n[1] + 14 * k), (n[0] - 10 * k, n[1] + 44 * k)], 2.5 * k),
                 ("line", [(n[0] + 8 * k, n[1] + 14 * k), (n[0] + 10 * k, n[1] + 44 * k)], 2.5 * k)], "#E8E8E8")
    if who == "zombie":   # ragged hem and tears
        cv.flat([("poly", [(hp[0] - tw * 0.8, hp[1] + 4 * k), (hp[0] - tw * 0.5, hp[1] + 18 * k),
                           (hp[0] - tw * 0.2, hp[1] + 6 * k), (hp[0] + tw * 0.1, hp[1] + 20 * k),
                           (hp[0] + tw * 0.5, hp[1] + 6 * k), (hp[0] + tw * 0.8, hp[1] + 16 * k),
                           (hp[0] + tw * 0.8, hp[1] + 2 * k)])], o["top"])
        cv.flat([("poly", [(n[0] + 6 * k, n[1] + 40 * k), (n[0] + 18 * k, n[1] + 52 * k), (n[0] + 4 * k, n[1] + 62 * k)])],
                "#3A3A30")
    if who == "okafor":   # badge, belt, radio
        cv.paint([("rrect", hp[0] - tw * 0.85, hp[1] - 14 * k, hp[0] + tw * 0.85, hp[1] - 4 * k, 3 * k)], "#141018",
                 None, outline=0, flat=True)
        cv.paint([("ellipse", n[0] - 18 * k, n[1] + 32 * k, 7 * k, 8 * k)], "#D8B04A", L, outline=2.5 * k)
        cv.paint([("rrect", n[0] + 12 * k, n[1] + 24 * k, n[0] + 26 * k, n[1] + 46 * k, 3 * k)], "#202428", L,
                 outline=2.5 * k)
    if who == "priya":    # white collar + crest
        cv.flat([("poly", [(n[0] - 14 * k, n[1] + 4 * k), (n[0], n[1] + 26 * k), (n[0] + 14 * k, n[1] + 4 * k)])],
                "#F2F2F2")
        cv.paint([("ellipse", n[0] - 16 * k, n[1] + 40 * k, 6 * k, 7 * k)], "#E0B84A", None, outline=2 * k, flat=True)
    if armour:
        cv.paint([("poly", [(n[0] - tw * 0.95, n[1] + 8 * k), (n[0] + tw * 0.95, n[1] + 8 * k),
                            (hp[0] + tw * 0.75, hp[1] - 10 * k), (hp[0], hp[1] + 4 * k),
                            (hp[0] - tw * 0.75, hp[1] - 10 * k)])], steel, L, outline=4.5 * k)
        cv.flat([("line", [(n[0], n[1] + 14 * k), (hp[0], hp[1] - 4 * k)], 2.5 * k)], steel_d)
        for (sx, colp) in ((-1, steel), (1, brass)):        # mismatched pauldrons
            sh = J["shL" if sx < 0 else "shR"]
            cv.paint([("ellipse", sh[0] + sx * 4 * k, sh[1] - 2 * k, 24 * k, 17 * k)], colp, L, outline=4 * k)
    # lanyard (hero, not when armoured)
    if who == "hero" and not armour:
        cv.flat([("line", [(n[0] - 12 * k, n[1] + 4 * k), (n[0] - 3 * k, n[1] + 52 * k), (n[0] + 3 * k, n[1] + 52 * k),
                           (n[0] + 12 * k, n[1] + 4 * k)], 3 * k)], "#2F6FD0")
        cv.paint([("rrect", n[0] - 10 * k, n[1] + 50 * k, n[0] + 10 * k, n[1] + 76 * k, 3 * k)], "#FFFFFF", L,
                 outline=2.5 * k)
        cv.flat([("rrect", n[0] - 7 * k, n[1] + 55 * k, n[0] + 7 * k, n[1] + 60 * k, 1 * k)], "#2F6FD0")
    # head
    hx, hy = J["head"]
    if who == "priya":     # hair behind head (ponytail)
        cv.paint([("ellipse", hx - 40 * k, hy - 6 * k, 18 * k, 34 * k)], "#1E1418", L, outline=3.5 * k)
    cv.paint([("ellipse", hx, hy, 50 * k, 47 * k)], skin, L, outline=5 * k, size_hint=100 * k)
    if who == "priya":
        cv.paint([("ellipse", hx, hy - 32 * k, 50 * k, 20 * k), ("ellipse", hx - 38 * k, hy - 10 * k, 15 * k, 26 * k),
                  ("ellipse", hx + 40 * k, hy - 16 * k, 12 * k, 18 * k)], "#1E1418", L, outline=4 * k)
    if who == "okafor" and not back:
        beard = [("ellipse", hx, hy + 40 * k, 26 * k, 13 * k)]
        for sx in (-1, 1):   # jawline: from the ear down to the chin, hugging the head outline
            pts = [(hx + sx * 47 * k * math.cos(math.radians(a)), hy + 45 * k * math.sin(math.radians(a)))
                   for a in range(5, 80, 8)]
            beard.append(("line", pts, 9 * k))
        cv.paint(beard, "#D4D4D0", L, outline=3 * k, tex=0.12, size_hint=40 * k)
    if who == "okafor":
        cv.paint([("ellipse", hx, hy - 34 * k, 50 * k, 20 * k), ("rrect", hx - 6 * k, hy - 34 * k, hx + 64 * k,
                  hy - 22 * k, 6 * k)], "#1E2A48", L, outline=4 * k)
        cv.paint([("ellipse", hx, hy - 42 * k, 8 * k, 6 * k)], "#D8B04A", None, outline=2 * k, flat=True)
    if who == "gwen":     # grey hair with a bun on top
        cv.paint([("ellipse", hx, hy - 28 * k, 50 * k, 24 * k), ("ellipse", hx, hy - 58 * k, 20 * k, 16 * k),
                  ("ellipse", hx - 42 * k, hy - 8 * k, 12 * k, 22 * k), ("ellipse", hx + 42 * k, hy - 8 * k, 12 * k,
                                                                        22 * k)], "#C8C8CC", L, outline=4 * k, tex=0.08)
    if who == "sam":      # messy dark hair
        cv.paint([("poly", [(hx - 52 * k, hy - 8 * k), (hx - 50 * k, hy - 40 * k), (hx - 30 * k, hy - 60 * k),
                            (hx - 10 * k, hy - 50 * k), (hx + 8 * k, hy - 66 * k), (hx + 24 * k, hy - 52 * k),
                            (hx + 46 * k, hy - 58 * k), (hx + 52 * k, hy - 30 * k), (hx + 50 * k, hy - 6 * k),
                            (hx + 30 * k, hy - 26 * k), (hx - 30 * k, hy - 26 * k)])], "#2A1E18", L, outline=4 * k)
    if who == "zombie":
        cv.flat([("poly", [(hx - 40 * k, hy - 30 * k), (hx - 20 * k, hy - 46 * k), (hx + 6 * k, hy - 40 * k),
                           (hx + 30 * k, hy - 46 * k), (hx + 44 * k, hy - 28 * k)])], "#4A5444")
    if back:   # seen from behind: no face; hair covers the head
        if who == "priya":
            cv.paint([("ellipse", hx, hy - 4 * k, 50 * k, 46 * k)], "#1E1418", L, outline=4 * k)
            cv.paint([("ellipse", hx + 6 * k, hy + 34 * k, 12 * k, 26 * k)], "#1E1418", L, outline=3 * k)
        elif who == "zombie":
            cv.paint([("ellipse", hx, hy - 10 * k, 44 * k, 34 * k)], "#3E463A", L, outline=0, tex=0.15)
        elif who in ("gwen", "sam"):
            cv.paint([("ellipse", hx, hy - 4 * k, 50 * k, 46 * k)], "#C8C8CC" if who == "gwen" else "#2A1E18", L,
                     outline=4 * k, tex=0.08)
    else:
        face(cv, J, k, who, expr, facing, blink, sweat)
    if armour:    # bascinet: dome with an open face, cheek guards, visor raised on side pivots
        cv.paint([("ellipse", hx, hy - 4 * k, 59 * k, 58 * k), ("ellipse", hx, hy + 12 * k, 43 * k, 44 * k, "sub"),
                  ("rrect", hx - 80 * k, hy + 40 * k, hx + 80 * k, hy + 90 * k, 0, "sub")], steel, L, outline=5 * k)
        cv.flat([("line", [(hx, hy - 60 * k), (hx, hy - 34 * k)], 3 * k)], steel_d)
        for sx in (-1, 1):
            cv.paint([("ellipse", hx + sx * 50 * k, hy - 8 * k, 7 * k, 7 * k)], brass, L, outline=2.5 * k)
        visor = [("poly", [(hx - 50 * k, hy - 14 * k), (hx - 38 * k, hy - 52 * k), (hx, hy - 84 * k),
                           (hx + 38 * k, hy - 52 * k), (hx + 50 * k, hy - 14 * k), (hx, hy - 34 * k)])]
        cv.paint(visor, steel_d, L, outline=4.5 * k)
        cv.flat([("line", [(hx - 30 * k, hy - 46 * k), (hx - 6 * k, hy - 58 * k)], 3 * k),
                 ("line", [(hx + 30 * k, hy - 46 * k), (hx + 6 * k, hy - 58 * k)], 3 * k)], "#2A2E36")
        for dx_ in (-12, 0, 12):
            cv.flat([("ellipse", hx + dx_ * k, hy - 70 * k + abs(dx_) * 0.6 * k, 2.2 * k, 2.2 * k)], "#2A2E36")
    # red scarf (hero signature, always on)
    if (who == "hero") if scarf is None else scarf:
        n = J["neck"]
        cv.paint([("ellipse", n[0], n[1] + 4 * k, 34 * k, 14 * k)], "#D7263D", L, outline=4 * k, tex=0.06)
        cv.paint([("poly", [(n[0] + 10 * k, n[1] + 6 * k), (n[0] + 30 * k, n[1] + 52 * k), (n[0] + 16 * k, n[1] + 56 * k),
                            (n[0] + 2 * k, n[1] + 12 * k)])], "#D7263D", L, outline=3.5 * k, tex=0.06)
    # arms (in front)
    for s in ("L", "R"):
        sh, el, ha = J["sh" + s], J["el" + s], J["ha" + s]
        col = o["top"]
        limb(cv, L, sh, el, ha, 13 * k, 11.5 * k, 10 * k, col, k)
        if armour:
            cv.paint([("capsule", el, _pt(el, math.degrees(math.atan2(ha[0] - el[0], ha[1] - el[1])), 36 * k),
                       13 * k, 11 * k)], steel, L, outline=3.5 * k)
        ang = math.degrees(math.atan2(ha[0] - el[0], ha[1] - el[1]))
        hcol = steel_d if armour else (skin if who != "okafor" else skin)
        hand(cv, L, ha, ang, k, hcol, grip=(props is not None and s in (props or {})))
    return J
