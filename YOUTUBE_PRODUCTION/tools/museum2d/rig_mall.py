"""Mall-episode characters (Visual Bible S1E3 §4): hero (hoodie + red scarf), Maya (security), Ray (cook),
Leo (skater) and varied shopper zombies. Same skeleton/scale as rig.py (k=1 ~ 330 px tall) with the bible's
mandatory detail list: ears, nose, hair tufts + highlight, seams, folds, pockets, sole lines, contact shadow.
"""
import math
import random

from gfx import C, mix
from rig import _pt, hand, skeleton

INK = "#1E1A2A"
SKIN = {"hero": ("#F4EBDD", "#D9C6AE", "#F2B8A8"), "maya": ("#8D5A3B", "#6E4329", "#A0604A"),
        "ray": ("#E8C4A6", "#C9A083", "#E89A88"), "leo": ("#C68A5C", "#A26B42", "#D88A70"),
        "zombie": ("#9DB59A", "#6E8A70", "#8FA88A"),
        # airport cast (Visual Bible S1E4 §4)
        "ines": ("#C08A64", "#9C6A48", "#D08870"), "omar": ("#6B4430", "#523222", "#8A5240"),
        "zoe": ("#A86E48", "#86522E", "#C8806A")}
HAIR = {"hero": "#3B2A22", "maya": "#1A1414", "ray": "#B8B8B8", "leo": "#2A1A12", "zombie": "#4A5444",
        "ines": "#A8A8B0", "omar": "#141012", "zoe": "#24160E"}

# zombie outfit templates (bible §4.7): top, legs, shoe, extra
ZOUT = [("#6A7A9A", "#3A3A44", "#2A2622", "tracksuit"), ("#D8D8D0", "#3A3E4A", "#1E1A1A", "office"),
        ("#7A2E3A", "#2A2A2E", "#1E1A1A", "usher"), ("#5E6A58", "#4A4A3A", "#3A2E22", "hoodie"),
        ("#8A6A9A", "#3E3A4A", "#E0E0E0", "cardigan"), ("#C89A4A", "#2E3442", "#2A2024", "polo"),
        ("#4F7F8F", "#2A3040", "#2A2024", "lanyard"), ("#9A4E3E", "#4A4038", "#2A2024", "jacket")]

# expression extensions on top of rig.face: sad -> exhausted face + drooped pose, sly -> determined
FACE_MAP = {"sly": "determined", "lonely": "sad", "happy": "relief"}


def _hex(a):
    return "#%02X%02X%02X" % tuple(int(round(max(0, min(1, v)) * 255)) for v in a)


def _mx(a, b, t):
    """Mix two hex colours -> hex (gfx.C wants 0-255 tuples or hex, so keep everything hex)."""
    return _hex(mix(a, b, t))


def _desat(col, t=0.4):
    c = C(col)
    g = float(sum(c)) / 3
    return _hex([ci * (1 - t) + g * t for ci in c])


def limb2(cv, L, a, b, c, r0, r1, r2, col, k, fold=True):
    cv.paint([("capsule", a, b, r0, r1), ("capsule", b, c, r1, r2)], col, L, outline=4.2 * k, size_hint=r0 * 2.4,
             tex=0.05)
    if fold and k > 0.35:   # fold lines at the bend (bible §4.2): two short arcs just past the joint
        ang = math.atan2(c[0] - b[0], c[1] - b[1])
        for j, off in enumerate((6, 13)):
            px, py = b[0] + math.sin(ang) * off * k, b[1] + math.cos(ang) * off * k
            nx, ny = math.cos(ang), -math.sin(ang)
            w = r1 * (0.7 - j * 0.2)
            cv.flat([("line", [(px - nx * w, py - ny * w), (px + nx * w * 0.3, py + ny * w * 0.3 + 2 * k)], 2.2 * k)],
                    _mx(col, INK, 0.45), alpha=0.7)


def hair(cv, L, who, hx, hy, k, back=False, seed=0):
    col = HAIR[who]
    hl = _mx(col, "#FFFFFF", 0.28)
    o = 4 * k
    if who == "hero":       # short messy, 5 spiky tufts, highlight strand
        cap = [("ellipse", hx, hy - 38 * k, 50 * k, 16 * k)]
        tufts = []
        for i, (dx, h, a) in enumerate(((-38, 22, -30), (-18, 30, -10), (2, 34, 5), (22, 28, 20), (40, 20, 35))):
            bx, by = hx + dx * k, hy - 46 * k + abs(dx) * 0.3 * k
            tip = _pt((bx, by), 180 + a, h * k)
            tufts.append(("poly", [(bx - 11 * k, by + 4 * k), tip, (bx + 11 * k, by + 4 * k)]))
        side = [("ellipse", hx - 45 * k, hy - 22 * k, 8 * k, 14 * k), ("ellipse", hx + 45 * k, hy - 22 * k, 8 * k,
                                                                         14 * k)]
        prims = cap + tufts + side + ([("ellipse", hx, hy - 2 * k, 50 * k, 46 * k)] if back else [])
        cv.paint(prims, col, L, outline=o, tex=0.1)
        cv.flat([("line", [(hx - 26 * k, hy - 40 * k), (hx - 6 * k, hy - 50 * k), (hx + 14 * k, hy - 46 * k)],
                  2.4 * k)], hl, alpha=0.9)
    elif who in ("maya", "ines"):     # tight bun on top, 2 loose strands (Ines: grey, same shape)
        prims = [("ellipse", hx, hy - 36 * k, 50 * k, 17 * k), ("ellipse", hx, hy - 60 * k, 19 * k, 15 * k),
                 ("ellipse", hx - 45 * k, hy - 20 * k, 8 * k, 15 * k), ("ellipse", hx + 45 * k, hy - 20 * k, 8 * k,
                                                                        15 * k)]
        if back:
            prims.append(("ellipse", hx, hy - 2 * k, 50 * k, 46 * k))
        cv.paint(prims, col, L, outline=o, tex=0.08)
        cv.flat([("line", [(hx - 12 * k, hy - 60 * k), (hx + 8 * k, hy - 64 * k)], 2.2 * k)], hl, alpha=0.8)
        if not back:
            for sx in (-1, 1):
                cv.flat([("line", [(hx + sx * 40 * k, hy - 26 * k), (hx + sx * 44 * k, hy - 8 * k),
                                   (hx + sx * 41 * k, hy + 6 * k)], 2.2 * k)], col)
    elif who == "omar":     # close crop with a sharp line-up + short beard (beard drawn in person())
        prims = [("ellipse", hx, hy - 30 * k, 50 * k, 22 * k), ("ellipse", hx - 46 * k, hy - 14 * k, 7 * k, 16 * k),
                 ("ellipse", hx + 46 * k, hy - 14 * k, 7 * k, 16 * k)]
        if back:
            prims.append(("ellipse", hx, hy - 4 * k, 50 * k, 44 * k))
        cv.paint(prims, col, L, outline=o, tex=0.18)
        cv.flat([("line", [(hx - 22 * k, hy - 44 * k), (hx + 18 * k, hy - 46 * k)], 2 * k)], hl, alpha=0.6)
    elif who == "zoe":      # two puff bunches high on the head + centre parting
        prims = [("ellipse", hx, hy - 34 * k, 50 * k, 18 * k), ("ellipse", hx - 46 * k, hy - 52 * k, 21 * k, 20 * k),
                 ("ellipse", hx + 46 * k, hy - 52 * k, 21 * k, 20 * k)]
        if back:
            prims.append(("ellipse", hx, hy - 2 * k, 50 * k, 46 * k))
        cv.paint(prims, col, L, outline=o, tex=0.14)
        for sx in (-1, 1):       # hair bobbles (yellow) + highlight
            cv.paint([("ellipse", hx + sx * 34 * k, hy - 42 * k, 6 * k, 6 * k)], "#F2C230", None, outline=2 * k,
                     flat=True)
            cv.flat([("line", [(hx + sx * 40 * k, hy - 62 * k), (hx + sx * 50 * k, hy - 64 * k)], 2 * k)], hl,
                    alpha=0.8)
        if not back:
            cv.flat([("line", [(hx, hy - 50 * k), (hx, hy - 30 * k)], 2 * k)], _mx(col, "#000000", 0.4))
    elif who == "ray":      # bald top with highlight, grey sides
        for sx in (-1, 1):
            cv.paint([("ellipse", hx + sx * 46 * k, hy - 10 * k, 7 * k, 15 * k)], col, L, outline=3 * k, tex=0.1)
        if back:
            cv.paint([("ellipse", hx, hy + 14 * k, 48 * k, 26 * k)], col, L, outline=o, tex=0.1)
        cv.soft([("ellipse", hx - 14 * k, hy - 30 * k, 16 * k, 8 * k)], "#FFFFFF", blur=4 * k, alpha=0.35, add=True)
    elif who == "leo":      # curly: 9 circles
        r = random.Random(7)
        prims = []
        for i in range(9):
            a = math.radians(-160 + i * 17.5)
            prims.append(("ellipse", hx + math.cos(a) * 46 * k, hy - 20 * k + math.sin(a) * 36 * k,
                          (16 + r.random() * 6) * k, (16 + r.random() * 6) * k))
        prims.append(("ellipse", hx, hy - 38 * k, 44 * k, 16 * k))
        if back:
            prims.append(("ellipse", hx, hy - 2 * k, 50 * k, 46 * k))
        cv.paint(prims, col, L, outline=o, tex=0.12)
        for i in (2, 4, 6):
            a = math.radians(-160 + i * 17.5)
            cx, cy = hx + math.cos(a) * 46 * k, hy - 20 * k + math.sin(a) * 36 * k
            cv.flat([("line", [(cx - 6 * k, cy - 4 * k), (cx + 2 * k, cy - 8 * k)], 2 * k)], hl, alpha=0.8)
    elif who == "zombie":
        r = random.Random(seed)
        pts = [(hx - 46 * k, hy - 26 * k)]
        for i in range(7):
            pts.append((hx - 40 * k + i * 13 * k, hy - (34 + r.random() * 22) * k))
            pts.append((hx - 34 * k + i * 13 * k, hy - (28 + r.random() * 8) * k))
        pts.append((hx + 46 * k, hy - 26 * k))
        cv.paint([("poly", pts)] + ([("ellipse", hx, hy - 4 * k, 48 * k, 44 * k)] if back else []),
                 _mx(HAIR["zombie"], ZOUT[seed % 8][0], 0.2), L, outline=3 * k, tex=0.15)


def ears(cv, L, who, hx, hy, k, skin, facing):
    for sx in (-1, 1):
        if facing and sx != -facing and abs(facing) > 0:
            pass
        ex = hx + sx * 49 * k
        cv.paint([("ellipse", ex, hy + 2 * k, 9 * k, 13 * k)], skin, L, outline=3.2 * k)
        cv.flat([("line", [(ex - sx * 1 * k, hy - 5 * k), (ex + sx * 3 * k, hy + 2 * k), (ex - sx * 1 * k, hy + 8 * k)],
                  1.8 * k)], _mx(skin, INK, 0.45))


def nose_cheeks(cv, who, hx, hy, k, facing, skin3):
    ex = facing * 6 * k
    cv.flat([("line", [(hx + ex * 1.6 - 2 * k, hy + 4 * k), (hx + ex * 1.6 + 4 * k, hy + 12 * k),
                       (hx + ex * 1.6 - 2 * k, hy + 16 * k)], 2.4 * k)], _mx(skin3[1], INK, 0.35))
    if who != "zombie":
        for sx in (-1, 1):
            cv.soft([("ellipse", hx + sx * 30 * k + ex, hy + 14 * k, 9 * k, 5 * k)], skin3[2], blur=3 * k, alpha=0.45)


def zface(cv, hx, hy, k, facing):
    """Zombie face: sunken sockets, glowing eyes, heavy brow, slack open mouth (no teeth, no gore)."""
    ex = facing * 6 * k
    for sx in (-1, 1):
        cx, cy = hx + sx * 19 * k + ex, hy - 4 * k
        cv.soft([("ellipse", cx, cy, 17 * k, 15 * k)], "#2A3A2E", blur=3 * k, alpha=0.6)
        cv.soft([("ellipse", cx, cy, 16 * k, 16 * k)], "#C8FFE0", blur=8 * k, alpha=0.45, add=True)
        cv.paint([("ellipse", cx, cy + 1 * k, 10 * k, 8 * k)], "#E8F8D0", None, outline=2.4 * k, flat=True)
        cv.flat([("line", [(cx - sx * 4 * k, cy - 18 * k), (cx + sx * 14 * k, cy - 12 * k)], 3.6 * k)], "#3A4A3A")
    cv.paint([("ellipse", hx + ex * 1.2, hy + 26 * k, 9 * k, 12 * k)], "#2A1A20", None, outline=2.6 * k, flat=True)
    cv.flat([("line", [(hx - 30 * k + ex, hy + 12 * k), (hx - 22 * k + ex, hy + 22 * k)], 2 * k),
             ("line", [(hx + 30 * k + ex, hy + 12 * k), (hx + 22 * k + ex, hy + 22 * k)], 2 * k)], "#5E7A60")


def person(cv, L, x, y, k, who="hero", pose=None, expr="neutral", facing=0, blink=0.0, sweat=False, shadow=True,
           back=False, day=0, seed=0, props=None, bag=None, sway=0.0):
    from rig import face
    p = dict(pose or {})
    if expr in ("sad", "lonely"):      # body language (bible §4.6): shoulders drop, head tilt
        p.setdefault("head", 6)
        p.setdefault("lean", 4)
    if who == "zombie":       # bible §4.7: head forward, arms reaching, knees bent
        f = facing or 1
        p.setdefault("lean", -14 * f)
        p.setdefault("head", -10 * f)
        p.setdefault("armL", (78 * f, 8 * f))
        p.setdefault("armR", (66 * f, 14 * f))
        p.setdefault("legL", (-8, 10))
        p.setdefault("legR", (8, 12))
    J = skeleton(x, y, k, p)
    skin3 = SKIN[who]
    skin = skin3[0]
    wide = {"ray": 1.25, "omar": 1.12}.get(who, 1.0)
    if who == "hero":
        o = dict(top="#8C93A0", legs="#334055", shoe="#F2F2F2", sole="#9A9A9A")
    elif who == "maya":
        o = dict(top="#2C3E66", legs="#1E2230", shoe="#141018", sole="#3A3A40")
    elif who == "ray":
        o = dict(top="#F2EFE8", legs="#DDDDDD", shoe="#2A2024", sole="#4A4A4A")
    elif who == "leo":
        o = dict(top="#F2C230", legs="#1E1E24", shoe="#E8E8E8", sole="#D7263D")
    elif who == "ines":       # pilot: white shirt, navy trousers, black shoes
        o = dict(top="#F4F4F0", legs="#1E2436", shoe="#141018", sole="#3A3A40")
    elif who == "omar":       # navy work shirt under the hi-vis, cargo trousers, work boots
        o = dict(top="#2E3A5A", legs="#3A4050", shoe="#4A3222", sole="#2A1E14")
    elif who == "zoe":        # purple raincoat, jeans, white trainers with pink soles
        o = dict(top="#7A4AB4", legs="#3A5A8E", shoe="#F2F2F2", sole="#E86A9A")
    else:
        t = ZOUT[seed % len(ZOUT)]
        o = dict(top=_desat(t[0]), legs=_desat(t[1]), shoe=t[2], sole="#3A3A3A", kind=t[3])
    if shadow:   # contact shadow (bible §3.1-4)
        cv.soft([("ellipse", x, y + 3 * k, 62 * k * wide, 11 * k)], "#000000", blur=6 * k, alpha=0.38)
    n, hp = J["neck"], J["hip"]
    # backpack behind body (hero from day 3)
    if who == "hero" and day >= 3:
        cv.paint([("rrect", n[0] - 36 * k, n[1] + 8 * k, n[0] + 36 * k, n[1] + 86 * k, 16 * k)], "#3E5A4A", L,
                 outline=4 * k, tex=0.06)
    # legs
    for s in ("L", "R"):
        limb2(cv, L, J["hp" + s], J["kn" + s], J["ft" + s], 15 * k, 13 * k, 12 * k, o["legs"], k)
        ft = J["ft" + s]
        sx = 1 if s == "R" else -1
        if who == "zombie" and s == "L" and seed % 4 == 0:      # one missing shoe on 1 in 4
            cv.paint([("ellipse", ft[0] + sx * 6 * k, ft[1] - 3 * k, 15 * k, 7 * k)], "#B8B0A0", L, outline=3 * k)
            continue
        cv.paint([("ellipse", ft[0] + sx * 8 * k, ft[1] - 3 * k, 21 * k, 10 * k)], o["shoe"], L, outline=3.5 * k)
        cv.flat([("line", [(ft[0] + sx * 8 * k - 18 * k, ft[1] + 3 * k), (ft[0] + sx * 8 * k + 18 * k, ft[1] + 3 * k)],
                  2.6 * k)], o["sole"])
        if who in ("hero", "leo", "zoe") and k > 0.5:     # lace dashes
            for i in range(3):
                lx = ft[0] + sx * (2 + i * 5) * k
                cv.flat([("line", [(lx - 2 * k, ft[1] - 10 * k), (lx + 2 * k, ft[1] - 8 * k)], 1.6 * k)], "#8A8A8A")
    if who == "ray":    # checked trousers: dark check lines over the legs
        for s in ("L", "R"):
            a, b = J["hp" + s], J["ft" + s]
            for i in range(1, 9):
                t = i / 9
                cx_, cy_ = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                cv.flat([("line", [(cx_ - 12 * k, cy_), (cx_ + 12 * k, cy_)], 1.8 * k)], "#3A3A3A", alpha=0.55)
    if who == "leo" and k > 0.4:    # ripped knee with threads
        kn = J["knR"]
        cv.paint([("ellipse", kn[0], kn[1], 9 * k, 6 * k)], skin, None, outline=2 * k, flat=True)
        for i in range(3):
            cv.flat([("line", [(kn[0] - 8 * k, kn[1] - 3 * k + i * 3 * k), (kn[0] + 8 * k, kn[1] - 2 * k + i * 3 * k)],
                      1.2 * k)], "#F0F0F0")
    # torso
    tw = 38 * k * wide
    torso = [("poly", [(n[0] - tw, n[1] + 4 * k), (n[0] + tw, n[1] + 4 * k), (hp[0] + tw * 0.84, hp[1] + 8 * k),
                       (hp[0] - tw * 0.84, hp[1] + 8 * k)]),
             ("ellipse", n[0], n[1] + 10 * k, tw, 16 * k), ("ellipse", hp[0], hp[1] + 2 * k, tw * 0.86, 14 * k)]
    cv.paint(torso, o["top"], L, outline=4.5 * k, tex=0.05)
    fold = _mx(o["top"], INK, 0.4)
    # torso folds (2) and side seam
    cv.flat([("line", [(n[0] - tw * 0.5, hp[1] - 30 * k), (n[0] - tw * 0.2, hp[1] - 20 * k)], 2.4 * k),
             ("line", [(n[0] + tw * 0.55, hp[1] - 44 * k), (n[0] + tw * 0.25, hp[1] - 30 * k)], 2.4 * k)], fold,
            alpha=0.6)
    if who == "hero":       # hoodie: hood behind neck, kangaroo pocket, drawstrings with aglets, stitched hem
        cv.paint([("ellipse", n[0], n[1] + 2 * k, tw * 0.92, 17 * k)], "#767D8A", L, outline=3.5 * k)
        cv.paint([("rrect", hp[0] - tw * 0.58, hp[1] - 38 * k, hp[0] + tw * 0.58, hp[1] - 6 * k, 9 * k)], "#7E8594",
                 None, outline=3 * k, flat=True)
        for sx in (-1, 1):
            a, b = (n[0] + sx * 8 * k, n[1] + 14 * k), (n[0] + sx * 10 * k, n[1] + 44 * k)
            cv.flat([("line", [a, b], 2.6 * k)], "#E8E8E8")
            cv.flat([("ellipse", b[0], b[1] + 3 * k, 2.4 * k, 3.4 * k)], "#B8BCC4")
        for i in range(9):   # hem stitch dashes
            xx = hp[0] - tw * 0.8 + i * tw * 0.2
            cv.flat([("line", [(xx, hp[1] + 2 * k), (xx + 4 * k, hp[1] + 2 * k)], 1.6 * k)], fold, alpha=0.8)
    elif who == "maya":     # uniform: button placket, pockets, epaulettes, badge patch, belt, radio, keys
        cv.flat([("line", [(n[0], n[1] + 12 * k), (hp[0], hp[1] - 8 * k)], 2.2 * k)], fold)
        for i in range(4):
            cv.flat([("ellipse", n[0] + 4 * k, n[1] + (22 + i * 20) * k, 2.4 * k, 2.4 * k)], "#D8D8E0")
        for sx in (-1, 1):
            cv.paint([("rrect", n[0] + sx * 24 * k - 11 * k, n[1] + 24 * k, n[0] + sx * 24 * k + 11 * k, n[1] + 42 * k,
                       3 * k)], "#26375C", None, outline=2.2 * k, flat=True)
            sh = J["sh" + ("L" if sx < 0 else "R")]
            cv.paint([("rrect", sh[0] - 14 * k, sh[1] - 6 * k, sh[0] + 14 * k, sh[1] + 2 * k, 2 * k)], "#1E2A48", None,
                     outline=2 * k, flat=True)
        cv.paint([("rrect", n[0] - 34 * k, n[1] + 6 * k, n[0] - 18 * k, n[1] + 22 * k, 4 * k)], "#E8C440", None,
                 outline=2 * k, flat=True)
        cv.paint([("rrect", hp[0] - tw * 0.86, hp[1] - 12 * k, hp[0] + tw * 0.86, hp[1] - 2 * k, 2 * k)], "#141018",
                 None, outline=0, flat=True)
        cv.paint([("rrect", hp[0] + tw * 0.5, hp[1] - 30 * k, hp[0] + tw * 0.5 + 14 * k, hp[1] - 4 * k, 3 * k)],
                 "#202428", L, outline=2.2 * k)
        cv.flat([("line", [(hp[0] + tw * 0.5 + 3 * k, hp[1] - 30 * k), (hp[0] + tw * 0.5 + 3 * k, hp[1] - 44 * k)],
                  2 * k)], "#202428")
        cv.flat([("ellipse", hp[0] + tw * 0.5 + 10 * k, hp[1] - 24 * k, 1.8 * k, 1.8 * k)], "#FF3030")
        for i in range(3):   # keys
            cv.flat([("line", [(hp[0] - tw * 0.4, hp[1] - 2 * k), (hp[0] - tw * 0.4 + (i - 1) * 4 * k, hp[1] + 14 * k)],
                      2 * k)], "#C8C8B0")
    elif who == "ines":     # pilot: placket, black tie, gold wings, pen, 4-stripe epaulettes, ID badge
        cv.flat([("line", [(n[0], n[1] + 12 * k), (hp[0], hp[1] - 8 * k)], 1.8 * k)], fold)
        cv.paint([("poly", [(n[0] - 6 * k, n[1] + 8 * k), (n[0] + 6 * k, n[1] + 8 * k), (n[0] + 4 * k, n[1] + 16 * k),
                            (n[0] + 8 * k, n[1] + 66 * k), (n[0], n[1] + 76 * k), (n[0] - 8 * k, n[1] + 66 * k),
                            (n[0] - 4 * k, n[1] + 16 * k)])], "#16161C", None, outline=1.6 * k, flat=True)
        cv.flat([("line", [(n[0] - 34 * k, n[1] + 26 * k), (n[0] - 14 * k, n[1] + 24 * k)], 4 * k),
                 ("line", [(n[0] - 30 * k, n[1] + 22 * k), (n[0] - 18 * k, n[1] + 28 * k)], 2 * k)], "#D8B040")
        cv.paint([("rrect", n[0] + 14 * k, n[1] + 24 * k, n[0] + 32 * k, n[1] + 44 * k, 2 * k)], "#E8E8E4", None,
                 outline=1.6 * k, flat=True)
        cv.flat([("line", [(n[0] + 20 * k, n[1] + 18 * k), (n[0] + 20 * k, n[1] + 30 * k)], 2.4 * k)], "#2A4A9A")
        for sx in (-1, 1):
            sh = J["sh" + ("L" if sx < 0 else "R")]
            cv.paint([("rrect", sh[0] - 15 * k, sh[1] - 7 * k, sh[0] + 15 * k, sh[1] + 3 * k, 2 * k)], "#1A1E2E", None,
                     outline=2 * k, flat=True)
            for i in range(4):
                xx = sh[0] - 10 * k + i * 6.5 * k
                cv.flat([("line", [(xx, sh[1] - 5 * k), (xx, sh[1] + 1 * k)], 2.2 * k)], "#E8C040")
        cv.flat([("line", [(n[0] + 30 * k, n[1] + 4 * k), (n[0] + 26 * k, n[1] + 50 * k)], 2 * k)], "#2A4A9A")
        cv.paint([("rrect", n[0] + 18 * k, n[1] + 50 * k, n[0] + 36 * k, n[1] + 72 * k, 2 * k)], "#FFFFFF", None,
                 outline=1.6 * k, flat=True)
    elif who == "omar":     # orange hi-vis vest with two silver bands, radio clip, ear defenders round the neck
        vest = [("poly", [(n[0] - tw * 1.02, n[1] + 6 * k), (n[0] - tw * 0.3, n[1] + 4 * k), (n[0] - 4 * k, hp[1] - 6 * k),
                          (hp[0] - tw * 0.9, hp[1] + 8 * k)]),
                ("poly", [(n[0] + tw * 1.02, n[1] + 6 * k), (n[0] + tw * 0.3, n[1] + 4 * k), (n[0] + 4 * k, hp[1] - 6 * k),
                          (hp[0] + tw * 0.9, hp[1] + 8 * k)])]
        cv.paint(vest, "#F2782A", L, outline=3.2 * k, tex=0.04)
        for yy in (hp[1] - 44 * k, hp[1] - 18 * k):
            for sx in (-1, 1):
                cv.flat([("line", [(n[0] + sx * 8 * k, yy), (n[0] + sx * tw * 0.98, yy)], 6 * k)], "#D8DCE0")
                cv.flat([("line", [(n[0] + sx * 8 * k, yy - 1 * k), (n[0] + sx * tw * 0.98, yy - 1 * k)], 1.4 * k)],
                        "#FFFFFF", alpha=0.8)
        cv.paint([("rrect", n[0] - tw * 0.7, n[1] + 22 * k, n[0] - tw * 0.45, n[1] + 46 * k, 3 * k)], "#202428", L,
                 outline=2 * k)
        cv.flat([("line", [(n[0] - 30 * k, n[1] + 4 * k), (n[0] - 12 * k, n[1] + 16 * k), (n[0] + 12 * k, n[1] + 16 * k),
                           (n[0] + 30 * k, n[1] + 4 * k)], 5 * k)], "#2A2A30")
        for sx in (-1, 1):
            cv.paint([("ellipse", n[0] + sx * 28 * k, n[1] + 6 * k, 13 * k, 14 * k)], "#E8C430", L, outline=2.5 * k)
            cv.flat([("ellipse", n[0] + sx * 28 * k, n[1] + 6 * k, 6 * k, 7 * k)], "#D7263D")
    elif who == "zoe":      # raincoat: toggles, hood behind, big pockets; lanyard with UM pouch
        cv.paint([("ellipse", n[0], n[1] + 2 * k, tw * 0.95, 16 * k)], "#6A3CA0", L, outline=3.2 * k)
        for i in range(3):
            cv.paint([("rrect", n[0] - 7 * k, n[1] + (22 + i * 22) * k, n[0] + 7 * k, n[1] + (27 + i * 22) * k,
                       2 * k)], "#F2C230", None, outline=1.4 * k, flat=True)
        for sx in (-1, 1):
            cv.paint([("rrect", hp[0] + sx * tw * 0.55 - 12 * k, hp[1] - 30 * k, hp[0] + sx * tw * 0.55 + 12 * k,
                       hp[1] - 8 * k, 3 * k)], "#6A3CA0", None, outline=2 * k, flat=True)
        cv.flat([("line", [(n[0] - 16 * k, n[1] + 6 * k), (n[0] - 2 * k, n[1] + 40 * k), (n[0] + 14 * k, n[1] + 6 * k)],
                  2.4 * k)], "#2F8FE0")
        cv.paint([("rrect", n[0] - 16 * k, n[1] + 38 * k, n[0] + 14 * k, n[1] + 70 * k, 3 * k)], "#E8F0F8", None,
                 outline=2 * k, flat=True, alpha=0.9)
        cv.flat([("rrect", n[0] - 12 * k, n[1] + 44 * k, n[0] + 10 * k, n[1] + 52 * k, 1 * k)], "#2F6FD0")
        cv.flat([("line", [(n[0] - 10 * k, n[1] + 58 * k), (n[0] + 8 * k, n[1] + 58 * k)], 1.4 * k),
                 ("line", [(n[0] - 10 * k, n[1] + 63 * k), (n[0] + 4 * k, n[1] + 63 * k)], 1.4 * k)], "#5A6070")
    elif who == "ray":      # cook jacket: double button row, apron with stains
        for i in range(3):
            for sx in (-1, 1):
                cv.flat([("ellipse", n[0] + sx * 12 * k, n[1] + (20 + i * 18) * k, 2.8 * k, 2.8 * k)], "#9A9A9A")
        cv.paint([("poly", [(n[0] - tw * 0.7, n[1] + 40 * k), (n[0] + tw * 0.7, n[1] + 40 * k),
                            (hp[0] + tw * 0.8, hp[1] + 40 * k), (hp[0] - tw * 0.8, hp[1] + 40 * k)])], "#E6E0D2", L,
                 outline=3.2 * k, tex=0.04)
        for (dx, dy, r) in ((-12, 60, 5), (10, 80, 3.5), (18, 54, 2.5)):
            cv.flat([("ellipse", n[0] + dx * k, n[1] + dy * k, r * k, r * 0.8 * k)], "#C8B090", alpha=0.7)
    elif who == "leo":      # T-shirt bolt print + open checked overshirt panels
        cv.paint([("poly", [(n[0] + 2 * k, n[1] + 22 * k), (n[0] - 10 * k, n[1] + 46 * k), (n[0] + 2 * k, n[1] + 46 * k),
                            (n[0] - 6 * k, n[1] + 70 * k), (n[0] + 14 * k, n[1] + 40 * k), (n[0] + 2 * k, n[1] + 40 * k),
                            (n[0] + 10 * k, n[1] + 22 * k)])], "#1E1E24", None, outline=0, flat=True)
        for sx in (-1, 1):
            pan = [("poly", [(n[0] + sx * tw, n[1] + 4 * k), (n[0] + sx * tw * 0.45, n[1] + 6 * k),
                             (hp[0] + sx * tw * 0.5, hp[1] + 8 * k), (hp[0] + sx * tw * 0.86, hp[1] + 8 * k)])]
            cv.paint(pan, "#3F7A4E", L, outline=3.2 * k)
            for i in range(5):
                yy = n[1] + (14 + i * 18) * k
                cv.flat([("line", [(n[0] + sx * tw * 0.5, yy), (n[0] + sx * tw * 0.95, yy)], 1.6 * k)], "#2A5636",
                        alpha=0.8)
        cv.flat([("line", [(n[0] - 30 * k, n[1] + 2 * k), (n[0] - 10 * k, n[1] + 14 * k), (n[0] + 10 * k, n[1] + 14 * k),
                           (n[0] + 30 * k, n[1] + 2 * k)], 5 * k)], "#202028")      # headphone band
        for sx in (-1, 1):
            cv.paint([("ellipse", n[0] + sx * 26 * k, n[1] + 6 * k, 11 * k, 12 * k)], "#2A2A30", L, outline=2.5 * k)
    elif who == "zombie":   # torn hem, kind-specific detail, dust stain
        kind = o["kind"]
        cv.flat([("poly", [(hp[0] - tw * 0.84, hp[1] + 6 * k)] + [(hp[0] - tw * 0.84 + i * tw * 0.24,
                           hp[1] + (18 if i % 2 else 6) * k) for i in range(1, 8)] + [(hp[0] + tw * 0.84, hp[1])])],
                o["top"])
        if kind == "office":
            cv.flat([("poly", [(n[0] - 4 * k, n[1] + 8 * k), (n[0] + 4 * k, n[1] + 8 * k), (n[0] + 6 * k, n[1] + 60 * k),
                               (n[0], n[1] + 68 * k), (n[0] - 6 * k, n[1] + 60 * k)])], "#4A5A7A")
        elif kind in ("lanyard",):
            cv.flat([("line", [(n[0] - 10 * k, n[1] + 4 * k), (n[0], n[1] + 46 * k), (n[0] + 10 * k, n[1] + 4 * k)],
                      2.4 * k)], "#C84A4A")
        elif kind == "tracksuit":
            for sx in (-1, 1):
                cv.flat([("line", [(n[0] + sx * tw * 0.7, n[1] + 8 * k), (hp[0] + sx * tw * 0.65, hp[1])], 2.4 * k)],
                        "#E0E0E0")
        elif kind == "usher":
            for i in range(3):
                cv.flat([("ellipse", n[0], n[1] + (24 + i * 18) * k, 2.6 * k, 2.6 * k)], "#D8B04A")
        cv.soft([("ellipse", n[0] + 10 * k, n[1] + 56 * k, 14 * k, 10 * k)], "#5A5040", blur=4 * k, alpha=0.2)
    # head
    hx, hy = J["head"]
    if not back:
        ears(cv, L, who, hx, hy, k, skin, facing)
    cv.paint([("ellipse", hx, hy, 50 * k, 47 * k)], skin, L, outline=5 * k, size_hint=100 * k)
    hair(cv, L, who, hx, hy, k, back, seed)
    if who == "omar" and not back:    # short beard + moustache (drawn under the face lines)
        cv.paint([("poly", [(hx - 47 * k, hy + 4 * k), (hx - 32 * k, hy + 34 * k), (hx, hy + 46 * k),
                            (hx + 32 * k, hy + 34 * k), (hx + 47 * k, hy + 4 * k), (hx + 36 * k, hy + 26 * k),
                            (hx, hy + 37 * k), (hx - 36 * k, hy + 26 * k)])], HAIR["omar"], L, outline=1.8 * k, tex=0.2)
        cv.paint([("ellipse", hx - 10 * k + facing * 6 * k, hy + 17 * k, 11 * k, 4 * k),
                  ("ellipse", hx + 10 * k + facing * 6 * k, hy + 17 * k, 11 * k, 4 * k)], HAIR["omar"], None,
                 outline=1.6 * k, flat=True)
    if who == "ray" and not back:     # moustache
        cv.paint([("ellipse", hx - 12 * k + facing * 6 * k, hy + 18 * k, 14 * k, 6 * k),
                  ("ellipse", hx + 12 * k + facing * 6 * k, hy + 18 * k, 14 * k, 6 * k)], "#A8A8A8", L, outline=2.6 * k)
    if not back:
        nose_cheeks(cv, who, hx, hy, k, facing, skin3)
        if who == "zombie":
            zface(cv, hx, hy, k, facing)
        else:
            face(cv, J, k, "hero", FACE_MAP.get(expr, expr), facing, blink, sweat)
        if who == "hero" and day >= 15:     # plaster on cheek
            cv.paint([("rrect", hx + 22 * k, hy + 4 * k, hx + 38 * k, hy + 12 * k, 2 * k)], "#E8C9A0", None,
                     outline=1.6 * k, flat=True)
    hair(cv, L, who, hx, hy, k, back, seed)
    # red scarf (hero signature, always on; frayed end from day 25)
    if who == "hero":
        cv.paint([("ellipse", n[0], n[1] + 4 * k, 34 * k, 14 * k)], "#D7263D", L, outline=4 * k, tex=0.06)
        sw = sway * 14 * k      # secondary motion: the tail tip swings, the knot stays
        tail = [(n[0] + 10 * k, n[1] + 6 * k), (n[0] + 30 * k + sw, n[1] + 54 * k - abs(sw) * 0.3),
                (n[0] + 16 * k + sw, n[1] + 58 * k - abs(sw) * 0.3), (n[0] + 2 * k, n[1] + 12 * k)]
        if day >= 25:
            tail = tail[:2] + [(n[0] + 26 * k, n[1] + 50 * k), (n[0] + 22 * k, n[1] + 58 * k),
                               (n[0] + 19 * k, n[1] + 52 * k)] + tail[2:]
        cv.paint([("poly", tail)], "#D7263D", L, outline=3.5 * k, tex=0.06)
        cv.flat([("line", [(n[0] + 12 * k, n[1] + 18 * k), (n[0] + 22 * k, n[1] + 44 * k)], 2 * k)], "#A81A2E",
                alpha=0.8)
    # arms (in front)
    for s in ("L", "R"):
        sh, el, ha = J["sh" + s], J["el" + s], J["ha" + s]
        top = o["top"]
        if who == "hero" and day >= 10:      # sleeves pushed up: skin forearm
            limb2(cv, L, sh, el, el, 13 * k, 11.5 * k, 11.5 * k, top, k)
            limb2(cv, L, el, ha, ha, 10.5 * k, 9.5 * k, 9.5 * k, skin, k, fold=False)
            cv.paint([("ellipse", el[0], el[1], 13 * k, 9 * k)], top, L, outline=3 * k)
        else:
            limb2(cv, L, sh, el, ha, 13 * k * (1.1 if wide > 1 else 1), 11.5 * k, 10 * k, top, k)
        if who == "zombie" and s == "R":    # torn sleeve end
            cv.flat([("poly", [(el[0] - 10 * k, el[1] + 8 * k), (el[0] - 4 * k, el[1] + 16 * k),
                               (el[0] + 2 * k, el[1] + 8 * k), (el[0] + 8 * k, el[1] + 16 * k), (el[0] + 12 * k, el[1] + 6 * k)])],
                    o["top"])
        ang = math.degrees(math.atan2(ha[0] - el[0], ha[1] - el[1]))
        hand(cv, L, ha, ang, k, skin, grip=(props is not None and s in (props or {})))
    if bag and who == "hero":   # shopping bag in the right hand (days 0-2)
        ha = J["haR"]
        cv.paint([("rrect", ha[0] - 18 * k, ha[1] + 6 * k, ha[0] + 18 * k, ha[1] + 50 * k, 3 * k)], "#E8E0D0", L,
                 outline=3 * k)
        cv.flat([("line", [(ha[0] - 8 * k, ha[1] + 8 * k), (ha[0], ha[1] - 2 * k), (ha[0] + 8 * k, ha[1] + 8 * k)],
                  2 * k)], "#8A7A60")
        cv.flat([("rrect", ha[0] - 10 * k, ha[1] + 22 * k, ha[0] + 10 * k, ha[1] + 32 * k, 1 * k)], "#2F6FD0")
    return J
