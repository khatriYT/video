"""Props and set pieces shared by the museum scenes: signs, zombie back views, reaching hands, flashlight beam,
halberd, fire, smoke, marble, rope posts."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw

from gfx import C, font
from rig import _pt


def ctext(cv, txt, x, y, size, color, kind="black", anchor="mm", alpha=1.0):
    """Text painted INTO the scene (signs, plaques), so it is lit and graded with the frame."""
    S = cv.S
    f = font(kind, size * S)
    m = Image.new("L", (cv.W * S, cv.H * S), 0)
    ImageDraw.Draw(m).text((x * S, y * S), txt, font=f, anchor=anchor, fill=255)
    bb = m.getbbox()
    if not bb:
        return
    a = np.asarray(m.crop(bb), np.float32) / 255.0 * alpha
    cv._comp(bb, a, C(color))


def zombie_back(cv, L, x, y, k, top="#5E6A58", arms=True, seed=0):
    """Zombie seen from behind, climbing: shoulders, raised arms, scruffy head. y = shoulder line."""
    r = random.Random(seed)
    skin = "#8FA88A"
    lean = r.uniform(-8, 8)
    if arms:
        for s in (-1, 1):
            sh = (x + s * 30 * k, y + 6 * k)
            a1 = 180 - s * r.uniform(18, 40)
            el = _pt(sh, a1, 50 * k)
            ha = _pt(el, a1 - s * r.uniform(-10, 20), 46 * k)
            cv.paint([("capsule", sh, el, 13 * k, 11 * k), ("capsule", el, ha, 11 * k, 9 * k)], top, L,
                     outline=4 * k, size_hint=26 * k, tex=0.05)
            cv.paint([("ellipse", ha[0], ha[1], 11 * k, 12 * k)] +
                     [("capsule", ha, _pt(ha, a1 + off, 20 * k), 4 * k, 3 * k) for off in (-25, -8, 8, 25)],
                     skin, L, outline=3 * k, size_hint=22 * k)
    cv.paint([("ellipse", x, y + 40 * k, 46 * k, 52 * k), ("rrect", x - 44 * k, y + 10 * k, x + 44 * k, y + 140 * k,
                                                             16 * k)], top, L, outline=4.5 * k, tex=0.06)
    cv.flat([("poly", [(x - 20 * k, y + 50 * k), (x - 8 * k, y + 70 * k), (x - 24 * k, y + 86 * k)])], "#2E3428")
    hx, hy = x + lean * k * 0.6, y - 40 * k
    cv.paint([("ellipse", hx - 46 * k, hy + 2 * k, 9 * k, 13 * k), ("ellipse", hx + 46 * k, hy + 2 * k, 9 * k, 13 * k)],
             skin, L, outline=3.5 * k)
    cv.paint([("ellipse", hx, hy, 47 * k, 45 * k)], skin, L, outline=5 * k, size_hint=94 * k)
    hair = ("#2E3428", "#5A3E2A", "#4A4A4A", "#6E5A3A", None)[seed % 5]
    if hair:
        cv.paint([("ellipse", hx - 6 * k, hy - 14 * k, 42 * k, 30 * k), ("ellipse", hx + 24 * k, hy + 4 * k, 20 * k, 26 * k),
                  ("ellipse", hx - 30 * k, hy + 6 * k, 14 * k, 20 * k)], hair, L, outline=3 * k, tex=0.15)
    else:   # bald patchy scalp with a dark bruise-like patch (no gore)
        cv.flat([("ellipse", hx + 12 * k, hy - 8 * k, 12 * k, 9 * k)], "#6E8668")
    cv.flat([("line", [(x - 30 * k, y + 120 * k), (x - 14 * k, y + 104 * k), (x + 4 * k, y + 124 * k),
                       (x + 22 * k, y + 106 * k), (x + 36 * k, y + 122 * k)], 4 * k)], "#2A2622")


def reach_hand(cv, L, base, ang, k, skin="#8FA88A", sleeve="#5A5E50"):
    """A zombie forearm and open hand reaching out of a gap. ang: 180 = straight up."""
    el = base
    ha = _pt(el, ang, 70 * k)
    cv.paint([("capsule", _pt(el, ang + 180, 30 * k), ha, 14 * k, 11 * k)], skin, L, outline=4 * k, size_hint=26 * k)
    cv.paint([("capsule", _pt(el, ang + 180, 40 * k), _pt(el, ang, 6 * k), 17 * k, 16 * k)], sleeve, L, outline=4 * k,
             tex=0.08)
    prims = [("ellipse", ha[0], ha[1], 14 * k, 14 * k)]
    for off, ln in ((-38, 20), (-13, 26), (12, 25), (36, 19)):
        prims.append(("capsule", _pt(ha, ang + off, 8 * k), _pt(ha, ang + off, (8 + ln) * k), 5 * k, 4 * k))
    prims.append(("capsule", ha, _pt(ha, ang - 85, 22 * k), 5.5 * k, 4.5 * k))
    cv.paint(prims, skin, L, outline=3.5 * k, size_hint=30 * k)


def flashlight(cv, L, hand, ang, k):
    """Torch in hand pointing along ang (deg, 90 = screen right). Returns the lens point."""
    a = math.radians(ang)
    dx, dy = math.sin(a), math.cos(a)
    back = (hand[0] - dx * 18 * k, hand[1] - dy * 18 * k)
    lens = (hand[0] + dx * 34 * k, hand[1] + dy * 34 * k)
    cv.paint([("capsule", back, lens, 8 * k, 11 * k)], "#3A3F4A", L, outline=3.5 * k)
    cv.paint([("ellipse", lens[0], lens[1], 6 * k, 11 * k)], "#FFF6D0", None, outline=2.5 * k, flat=True)
    return lens


def beam(cv, origin, target, spread, color="#FFE7A8", alpha=0.55):
    ox, oy = origin
    tx, ty = target
    dx, dy = tx - ox, ty - oy
    Ln = math.hypot(dx, dy)
    nx, ny = -dy / Ln, dx / Ln
    cv.soft([("poly", [(ox + nx * 6, oy + ny * 6), (tx + nx * spread, ty + ny * spread),
                       (tx - nx * spread, ty - ny * spread), (ox - nx * 6, oy - ny * 6)])], color, blur=18, alpha=alpha,
            add=True)
    cv.soft([("ellipse", tx, ty, spread * 0.9, spread * 1.1)], color, blur=40, alpha=alpha * 0.9, add=True)


def halberd(cv, L, a, b, k):
    """Pole from a (butt) to b (head end), axe blade + spike at b."""
    cv.paint([("capsule", a, b, 6 * k, 6 * k)], "#7A4E2C", L, outline=3.5 * k, tex=0.1)
    ang = math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))
    tip = _pt(b, ang, 70 * k)
    side = _pt(b, ang + 90, 1)
    sx, sy = side[0] - b[0], side[1] - b[1]
    blade = [(b[0] + sx * 6 * k, b[1] + sy * 6 * k), _pt((b[0] + sx * 60 * k, b[1] + sy * 60 * k), ang, -20 * k),
             _pt((b[0] + sx * 62 * k, b[1] + sy * 62 * k), ang, 40 * k), _pt((b[0] + sx * 6 * k, b[1] + sy * 6 * k),
                                                                             ang, 30 * k)]
    hook = [_pt(b, ang, 10 * k), (b[0] - sx * 40 * k, b[1] - sy * 40 * k), _pt(b, ang, 24 * k)]
    cv.paint([("poly", blade), ("poly", hook), ("capsule", b, tip, 6 * k, 1.5 * k)], "#B9C3CF", L, outline=3.5 * k)


def fire(cv, x, y, w, h, seed=1, flicker=0.0):
    r = random.Random(seed)
    cv.soft([("ellipse", x, y - h * 0.35, w * 1.6, h * 1.1)], "#FF8A2A", blur=60, alpha=0.55, add=True)
    for layer, (col, sc) in enumerate((("#E2401E", 1.0), ("#FF8A1E", 0.78), ("#FFD24A", 0.52), ("#FFF6C8", 0.28))):
        prims = []
        for i in range(7):
            fx = x + (i - 3) / 3.5 * w * 0.5 * sc + r.uniform(-8, 8)
            fh = h * sc * r.uniform(0.6, 1.0) * (1 + flicker * r.uniform(-1, 1))
            fw = w * 0.22 * sc * r.uniform(0.8, 1.2)
            prims.append(("poly", [(fx - fw, y), (fx + r.uniform(-fw, fw) * 0.6, y - fh), (fx + fw, y)]))
            prims.append(("ellipse", fx, y - fw * 0.4, fw, fw * 0.8))
        cv.paint(prims, col, None, outline=0 if layer else 4, flat=True)


def smoke(cv, x, y, drift, n=14, seed=2, scale=1.0, col="#1A161C"):
    r = random.Random(seed)
    for i in range(n):
        t = i / n
        px = x + drift[0] * t + r.uniform(-30, 30) * scale
        py = y + drift[1] * t + r.uniform(-20, 20)
        rad = (40 + 160 * t) * scale * r.uniform(0.8, 1.2)
        shade = C(col) * (1 - t * 0.35) + C("#5A5662") * t * 0.35
        cv.soft([("ellipse", px, py, rad, rad * 0.85)], tuple(int(v * 255) for v in shade), blur=10 + 20 * t,
                alpha=0.9 - 0.35 * t)
        cv.soft([("ellipse", px - rad * 0.3, py - rad * 0.35, rad * 0.5, rad * 0.4)], "#6E6A78", blur=18 + 10 * t,
                alpha=0.25 * (1 - t))


def rope_post(cv, L, x, y, k=1.0):
    cv.paint([("ellipse", x, y, 26 * k, 8 * k)], "#B88A2E", L, outline=3 * k)
    cv.paint([("capsule", (x, y - 4 * k), (x, y - 92 * k), 6 * k, 5 * k)], "#D9AE4A", L, outline=3.5 * k)
    cv.paint([("ellipse", x, y - 100 * k, 11 * k, 11 * k)], "#E8C25A", L, outline=3 * k)


def velvet_rope(cv, L, a, b, sag, k=1.0, wobble=0.0):
    pts = []
    for i in range(21):
        t = i / 20
        x = a[0] + (b[0] - a[0]) * t
        y = a[1] + (b[1] - a[1]) * t + sag * 4 * t * (1 - t) + wobble * math.sin(t * math.pi * 3)
        pts.append((x, y))
    cv.paint([("line", pts, 11 * k)], "#B3122A", L, outline=3.5 * k, size_hint=12 * k)


def walking_stick(cv, L, hand, k=1.0, foot=None):
    """Gwen's walking stick from the hand to the ground (foot point)."""
    fx, fy = foot or (hand[0] + 20 * k, hand[1] + 150 * k)
    cv.paint([("capsule", (hand[0], hand[1] - 10 * k), (fx, fy), 5 * k, 4 * k)], "#6A4426", L, outline=3 * k)
    cv.paint([("ellipse", hand[0], hand[1] - 12 * k, 10 * k, 7 * k)], "#4A2E18", L, outline=2.5 * k)


def skateboard(cv, L, x, y, k=1.0, ang=0.0):
    a = math.radians(ang)
    dx, dy = math.cos(a) * 70 * k, math.sin(a) * 70 * k
    cv.paint([("capsule", (x - dx, y - dy), (x + dx, y + dy), 9 * k, 9 * k)], "#D7263D", L, outline=3.5 * k)
    for s in (-0.6, 0.6):
        cv.paint([("ellipse", x + dx * s, y + dy * s + 12 * k, 7 * k, 7 * k)], "#F2E6C8", L, outline=2.5 * k)
