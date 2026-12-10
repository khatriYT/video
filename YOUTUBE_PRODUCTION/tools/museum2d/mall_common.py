"""Shared building blocks for the mall episode (S1E3). Run with EP=mall.
Plates come from envs_mall (keyed by location + day so the time props of bible §5 appear on the right days),
characters from rig_mall through act_mall (scarf sway, day progression), cards from cards.py."""
import math
import random

import cards
import envs
import envs_mall as M
from act_mall import actor
from anim import Cam, Shot, clamp, ease, ease_out, sprite, wobble
from episode import SC, make_overlay
from props import beam, ctext, skateboard
import rig_mall as R

LD, LN = M.L_mall(False), M.L_mall(True)
SEC_DAY = ("#C0C4CC", [(960, 40, 900, "#FFF4DC", 0.4), (960, 300, 700, "#9FC8FF", 0.25)])
SEC_NIGHT = ("#4A5070", [(960, 300, 700, "#9FC8FF", 0.45), (960, 640, 600, "#FFD9A0", 0.3)])
COR_DAY = ("#C0BCB8", [(960, 300, 900, "#FFF4DC", 0.25)])
COR_NIGHT = ("#5A6084", [(960, 600, 700, "#9FB4FF", 0.35)])
MKT = ("#D0D4D0", [(960, 40, 1000, "#F0FFF8", 0.45)])
MKT_DARK = ("#4A5070", [(960, 500, 600, "#FFE6A8", 0.35)])
SVC = ("#4A5060", [(960, 260, 600, "#E8F8FF", 0.4)])
RAMP_N = ("#3A4060", [(960, 300, 900, "#9FB4FF", 0.25)])
RAMP_D = ("#C8B8B0", [(1500, 380, 1100, "#FFC890", 0.35)])
ROOF = {"day": ("#D0D4DC", [(1500, 100, 1300, "#FFF4DC", 0.5)]), "rain": ("#A0A4B0", [(960, 200, 1000, "#E0E8F0", 0.3)]),
        "night": ("#3A4060", [(960, 300, 900, "#9FB4FF", 0.25)]), "dawn": ("#C8B8B8", [(1450, 500, 1200, "#FFC890", 0.6)])}
CIN = ("#5A4A70", [(1550, 400, 500, "#FFE0A0", 0.5), (960, 300, 900, "#C8A0FF", 0.2)])
CIN3 = ("#3A3450", [(960, 300, 800, "#8A90C8", 0.3)])
TOY = ("#D8D0C0", [(960, 40, 1000, "#FFF4DC", 0.45)])
FOOD_DARK = ("#4A4868", [(960, 600, 700, "#FFC870", 0.45)])
CARD = ("#9A9AB0", [(960, 540, 900, "#FFE0B0", 0.3)])
NIGHTS = set()
EXTRA_PROPS = {}


def _p(fn, light, night=False, name=None):
    if night and name:
        NIGHTS.add(name)
    return (fn, light)


# ---------------------------------------------------------------- plates: key -> (function, actor light)
PL = {"card": (envs.plate_card_backdrop, CARD), "black": (None, CARD)}


def _lift(light, k=0.45, to=(0xA8, 0xB0, 0xD8)):
    """Night plates are dark by design, but actors must stay readable (bible §3): lift the actor ambient."""
    amb, lights = light
    c = [int(amb[i:i + 2], 16) for i in (1, 3, 5)]
    c = [round(a + (b - a) * k) for a, b in zip(c, to)]
    return ("#%02X%02X%02X" % tuple(c), lights)


def reg(name, fn, light, night=False):
    PL[name] = (fn, _lift(light) if night else light)
    if night:
        NIGHTS.add(name)


for d in (0, 3, 17):
    reg(f"atrium_{d}", (lambda d=d: lambda: M.plate_atrium(d, False))(), M.DAY_LIGHT)
for d in (0, 1, 12, 14, 17, 22, 29, 30):
    reg(f"atrium_n{d}", (lambda d=d: lambda: M.plate_atrium(d, True))(), M.NIGHT_LIGHT, True)
for d, z in ((0, 0), (7, 10), (8, 10), (9, 12), (19, 14), (20, 14), (22, 16), (29, 18), (30, 18)):
    reg(f"entr_n{d}", (lambda d=d, z=z: lambda: M.plate_entrance(d, True, z))(), M.NIGHT_LIGHT, True)
reg("entr_d0", lambda: M.plate_entrance(0, False, 8), M.DAY_LIGHT)
reg("entr_d22", lambda: M.plate_entrance(22, False, 16), M.DAY_LIGHT)
for d in (6, 16, 18, 24):
    reg(f"food_{d}", (lambda d=d: lambda: M.plate_foodcourt(d, False))(), M.DAY_LIGHT if d < 12 else
        ("#B0ACC0", [(960, 600, 700, "#FFC870", 0.35)]))
reg("food_n29", lambda: M.plate_foodcourt(29, True), FOOD_DARK, True)
for d in (1, 4, 9, 10):
    reg(f"sec_{d}", (lambda d=d: lambda: M.plate_security(d, False))(), SEC_DAY)
for d in (15, 24, 30):
    reg(f"sec_{d}", (lambda d=d: lambda: M.plate_security(d, True))(), SEC_NIGHT, True)
reg("cor_10", lambda: M.plate_corridor(False, 10), COR_DAY)
reg("cor_n12", lambda: M.plate_corridor(True, 12, glow=True), COR_NIGHT, True)
reg("cor_n23", lambda: M.plate_corridor(True, 23, glow=True), COR_NIGHT, True)
reg("cor_d5", lambda: M.plate_corridor(False, 5), COR_DAY)
reg("mkt_5", lambda: M.plate_market(5), MKT)
reg("mkt_17", lambda: M.plate_market(17, True), MKT_DARK, True)
reg("svc", lambda: M.plate_service(True), SVC, True)
reg("ramp_n", lambda: M.plate_ramp(False), RAMP_N, True)
reg("ramp_dawn", lambda: M.plate_ramp(True), RAMP_D)
reg("roof_day", lambda: M.plate_roof("day"), ROOF["day"])
reg("roof_buckets", lambda: M.plate_roof("day", buckets=True), ROOF["day"])
reg("roof_rain", lambda: M.plate_roof("rain", buckets=True), ROOF["rain"])
reg("roof_dawn_b", lambda: M.plate_roof("dawn", buckets=True), ROOF["dawn"])
reg("roof_h", lambda: M.plate_roof("day", buckets=True, h_mark=True), ROOF["day"])
reg("roof_heli", lambda: M.plate_roof("dawn", buckets=True, h_mark=True, heli=True), ROOF["dawn"])
reg("cinema", lambda: M.plate_cinema(False), CIN, True)
reg("cinema3", lambda: M.plate_cinema(True), CIN3, True)
reg("toy", lambda: M.plate_toystore(False), TOY)
reg("wash", M.plate_washroom, ("#D0D8DC", [(960, 100, 900, "#FFFFFF", 0.35)]))
reg("heli", M.plate_heli, ("#9A9098", [(1560, 380, 700, "#FFC890", 0.6)]))


def soft_of(key, box, r=14):
    fn, light = PL[key]
    return (lambda: envs.blurred(fn(), box, r)), light


# ---------------------------------------------------------------- sprites (cached by key)
def zfront(i, k, frame, facing=-1):
    def draw(cv):
        actor(cv, LD, 160, 420, k, "zombie", frame / 4.0 / 0.8, action="shamble", facing=facing, seed=i)
    return sprite(f"mzf_{i}_{k:.2f}_{frame}_{facing}", draw, 320, 440, (160, 420))


def zback(i, k):
    def draw(cv):
        R.person(cv, LD, 150, 400, k, "zombie", back=True, seed=i, shadow=False,
                 pose=dict(armL=(-150, -10), armR=(150, 10)))
    return sprite(f"mzb_{i}_{k:.2f}", draw, 300, 420, (150, 400))


# ---------------------------------------------------------------- effects (name -> fn(cv, t, u, **kw))
def fx_crowd_front(cv, t, u, n=8, y=930, x0=200, x1=1700, k=0.9, drift=-40, seed=1, facing=-1):
    r = random.Random(seed)
    for i in range(n):
        kk = round(k * r.uniform(0.85, 1.1), 1)
        x = x0 + (x1 - x0) * (i + 0.5) / n + r.uniform(-30, 30) + drift * t
        cv.blit(zfront((i + seed * 7) % 8, kk, int(t * 4 + i) % 4, facing), x, y + (kk - k) * 120)


def fx_crowd_back(cv, t, u, y0=860, rows=4, half=500, cx=960, n0=5, k0=0.55, dk=0.15, push=6):
    r = random.Random(4)
    i = 0
    for ri in range(rows):
        k = k0 + ri * dk
        y = y0 + ri * (50 + ri * 16)
        h = half * (0.5 + ri * 0.15)
        n = n0 + ri
        for j in range(n):
            x = cx - h + 2 * h * (j + 0.5) / n + r.uniform(-15, 15)
            ph = i * 1.3
            cv.blit(zback(i % 8, round(k, 2)), x + math.sin(t * 2 + ph) * 6 * k,
                    y - t * push * k - abs(math.sin(t * 3 + ph)) * 6 * k)
            i += 1


def fx_shoppers(cv, t, u, n=7, y=1000, k=0.75, seed=2):
    """Day-0 crowd of ordinary shoppers walking both ways (maya/ray/leo bodies recoloured by seed)."""
    r = random.Random(seed)
    for i in range(n):
        f = r.choice((-1, 1))
        x = (r.uniform(0, 1920) + f * 90 * t) % 2100 - 90
        who = r.choice(("ray", "leo", "maya"))
        actor(cv, LD, x, y + r.uniform(-40, 20), k * r.uniform(0.85, 1.05), who, t + i, action="walk", facing=f,
              seed=100 + i, bag=r.random() < 0.5)


def fx_rain(cv, t, u, n=240):
    cv.particles("streak", n, (0, 0, 1920, 1080), seed=int(t * 12), size=(3, 7), color="#C8D0DA", alpha=(0.2, 0.5),
                 blur=0.3)


def fx_dust(cv, t, u, box=(0, 0, 1920, 1080), n=50, col="#FFE0B0"):
    cv.particles("dust", n, box, seed=int(t * 6), size=(1, 3), color=col, alpha=(0.3, 0.8))


def fx_thud(cv, t, u, x=960, y=540, r0=200, r1=280, period=0.6, n=6):
    if (t % period) < 0.15:
        for i in range(n):
            a = math.radians(i * 360 / n)
            cv.flat([("line", [(x + math.cos(a) * r0, y + math.sin(a) * r0),
                               (x + math.cos(a) * r1, y + math.sin(a) * r1)], 7)], "#F2EAE0")


def fx_phone(cv, t, u, lines=("",), x=960, y=560, s=1.3):
    cards.phone(cv, x + wobble(t, 2, 1) * 5, y, s, list(lines), t=t)


def fx_torch(cv, t, u, x=960, y=700, ang=-20, length=700, s=1.0, sweep=0.0):
    M.torch_prop(cv, LN, x, y, ang + sweep * math.sin(t * 1.3), s, True, length)


def fx_bigcard(cv, t, u, lines=()):
    cards.panel(cv, 300, 200, 1620, 820)
    for i, ln in enumerate(lines):
        if t > 0.2 + i * 0.3:
            ctext(cv, ln, 960, 340 + i * 110, 70 if i == 0 else 56, cards.INK if i else "#7A2A1E")


def fx_crack(cv, t, u, x=960, y=420, grow=1.0, s=1.0, seed=7):
    """Glass crack branching from (x, y); grow 0..1 (or animated when grow < 0: grows over 1.5 s)."""
    k = ease(clamp(t / 1.5)) if grow < 0 else grow
    r = random.Random(seed)
    for b in range(9):
        a = r.uniform(0, 2 * math.pi)
        pts = [(x, y)]
        L_ = r.uniform(120, 320) * s * k
        px, py = x, y
        for j in range(5):
            a += r.uniform(-0.5, 0.5)
            px += math.cos(a) * L_ / 5
            py += math.sin(a) * L_ / 5
            pts.append((px, py))
        cv.flat([("line", pts, 3 * s)], "#F0F8FF", alpha=0.9)
        cv.flat([("line", pts, 1.2 * s)], "#5A6A7A", alpha=0.6)
    cv.flat([("ellipse", x, y, 10 * s * k + 1, 10 * s * k + 1)], "#F0F8FF", alpha=0.8)


def fx_glass_faces(cv, t, u, y=520, n=7, x0=260, x1=1660, k=1.3):
    """Faces and palms pressed on the taped glass, eyes glowing (S01, S78): drawn big, darkened by glass."""
    r = random.Random(11)
    for i in range(n):
        x = x0 + (x1 - x0) * i / (n - 1) + r.uniform(-30, 30)
        yy = y + r.uniform(-40, 50) + math.sin(t * 2 + i) * 6
        kk = k * r.uniform(0.85, 1.15)
        col = ("#8FA88A", "#9AA890", "#86A094")[i % 3]
        cv.paint([("ellipse", x, yy, 70 * kk, 82 * kk)], col, LN, outline=4)
        cv.flat([("ellipse", x - 24 * kk, yy - 8 * kk, 12 * kk, 9 * kk), ("ellipse", x + 24 * kk, yy - 8 * kk, 12 * kk,
                                                                          9 * kk)], "#F2F4C8")
        cv.soft([("ellipse", x - 24 * kk, yy - 8 * kk, 22 * kk, 18 * kk), ("ellipse", x + 24 * kk, yy - 8 * kk, 22 * kk,
                                                                           18 * kk)], "#C8FF6A", blur=8, alpha=0.6,
                add=True)
        cv.flat([("rrect", x - 22 * kk, yy + 30 * kk, x + 22 * kk, yy + 40 * kk, 4)], "#3A2A2E", alpha=0.8)
        for sx in (-1, 1):       # palms flat on the glass
            hx, hy = x + sx * 100 * kk, yy - 40 * kk + r.uniform(-20, 20)
            cv.paint([("ellipse", hx, hy, 34 * kk, 40 * kk)], col, LN, outline=3)
            for f in range(4):
                fx_ = hx + (f - 1.5) * 15 * kk
                cv.paint([("capsule", (fx_, hy - 30 * kk), (fx_ + (f - 1.5) * 4 * kk, hy - 70 * kk), 6 * kk, 5 * kk)],
                         col, LN, outline=2.5)
    cv.flat([("rrect", -20, -20, 1940, 1100, 0)], "#1A2A3A", alpha=0.32)     # glass between us and them
    for a in (1, -1):                       # tape X
        cv.flat([("line", [(960 - 520 * a, 120), (960 + 520 * a, 980)], 46)], "#C8B898", alpha=0.85)
    cv.flat([("line", [(0, 60), (1920, 40)], 30)], "#C8B898", alpha=0.7)


def zglass(i, k, lift=0):
    """Front-facing zombie with palms raised flat against the glass (hook v2, bible fix 35)."""
    w, h, ay = int(300 * k), int(480 * k), int(440 * k)

    def draw(cv):
        R.person(cv, LD, w / 2, ay, k, "zombie", facing=0, seed=i, shadow=False,
                 pose=dict(armL=(-150 - lift, -30), armR=(150 + lift, 30), lean=0, head=(i % 3 - 1) * 6))
    return sprite(f"mzg_{i}_{k:.2f}_{lift}", draw, w, h, (w / 2, ay))


EYES = []


def fx_glass_wall(cv, t, u, k=2.2, y=1150, n=5, back=True, crack=None, tape=True, sway=1.0):
    """Close-up through the entrance glass: two ranks of zombies pressed on it, cold emergency light behind,
    glass tint, reflections, palm smudges, thin tape and steel door frames (hook v2)."""
    cv.vgrad([(0, "#1C2A3C"), (0.6, "#2A3A48"), (1, "#141C26")], 0, 1080)
    cv.soft([("ellipse", 1500, 120, 700, 260)], "#8CB8D8", blur=80, alpha=0.35, add=True)   # car-park lamp
    r = random.Random(23)
    if back:                                   # far rank: smaller, darker, hazier
        for i in range(n + 2):
            x = -80 + i * (2080 / (n + 1)) + r.uniform(-40, 40) + math.sin(t * 1.3 + i) * 8 * sway
            cv.blit(zglass(i + 10, round(k * 0.6, 2), (i * 7) % 15), x, y - 60 * k)
        cv.flat([("rrect", -20, -20, 1940, 1100, 0)], "#1C2A3C", alpha=0.45)
    for i in range(n):                         # front rank: pressed on the glass
        x = 120 + i * (1680 / (n - 1)) + r.uniform(-50, 50) + math.sin(t * 1.7 + i * 2) * 10 * sway
        yy = y + r.uniform(-30, 30) + math.sin(t * 2.3 + i) * 6 * sway
        cv.blit(zglass(i, k, (i * 11) % 20), x, yy)
        EYES.append((x, yy))
    for (x, yy) in EYES:                       # eyes catch the light: green glow (bible §4.7)
        for sx in (-1, 1):
            cv.soft([("ellipse", x + sx * 16 * k, yy - 279 * k, 13 * k, 9 * k)], "#C8FF6A", blur=10, alpha=0.55,
                    add=True)
    EYES.clear()
    # glass layer: tint, reflections, smudges
    cv.flat([("rrect", -20, -20, 1940, 1100, 0)], "#3A6A7A", alpha=0.16)
    for (x0, w, a) in ((260, 120, 0.10), (420, 40, 0.14), (1240, 160, 0.08), (1460, 50, 0.12)):
        cv.flat([("poly", [(x0, -20), (x0 + w, -20), (x0 + w - 700, 1100), (x0 - 700, 1100)])], "#E8F4FF", alpha=a)
    r2 = random.Random(5)
    for _ in range(14):                        # greasy palm prints
        x, yy = r2.uniform(80, 1840), r2.uniform(200, 760)
        cv.soft([("ellipse", x, yy, 46, 56)], "#C8D8D0", blur=10, alpha=0.10)
    if tape:                                   # thin parcel tape X on each pane
        for (a0, a1) in ((40, 620), (680, 1240), (1300, 1880)):
            for sgn in (1, -1):
                ya, yb = (60, 1020) if sgn > 0 else (1020, 60)
                cv.paint([("line", [(a0, ya), (a1, yb)], 18)], "#C9B48A", LN, outline=2, flat=True, alpha=0.92)
    for x in (650, 1270):                      # steel door frames
        cv.paint([("rrect", x - 22, -20, x + 22, 1100, 4)], "#3A4048", LN, outline=4)
        cv.flat([("line", [(x - 10, -20), (x - 10, 1100)], 3)], "#8A96A4", alpha=0.6)
    if crack is not None:
        fx_crack(cv, t, u, *crack)


def fx_hud_timer(cv, t, u, vals=("6:00",), x=1600, y=220):
    i = min(int(t / 1.4), len(vals) - 1)
    cards.panel(cv, x - 180, y - 80, x + 180, y + 80, col="#1E1E26")
    ctext(cv, vals[i], x, y, 96, "#FF5A4A")


FX = {k[3:]: v for k, v in globals().items() if k.startswith("fx_")}


# ---------------------------------------------------------------- props held by actors
def ladle(cv, L, hand, k):
    x, y = hand
    cv.paint([("capsule", (x, y), (x - 14 * k, y + 100 * k), 4 * k, 4 * k)], "#C8CCD4", L, outline=2.5 * k)
    cv.paint([("ellipse", x - 16 * k, y + 112 * k, 18 * k, 13 * k)], "#C8CCD4", L, outline=3 * k)


def pan(cv, L, hand, k):
    x, y = hand
    cv.paint([("capsule", (x, y), (x + 60 * k, y - 50 * k), 5 * k, 5 * k)], "#2A2A30", L, outline=2.5 * k)
    cv.paint([("ellipse", x + 100 * k, y - 84 * k, 48 * k, 40 * k)], "#3A3A44", L, outline=4 * k)
    cv.flat([("ellipse", x + 92 * k, y - 92 * k, 22 * k, 14 * k)], "#8A8E96", alpha=0.5)


def rc_car(cv, L, x, y, s=1.0, col="#E84A4A"):
    cv.paint([("rrect", x - 46 * s, y - 34 * s, x + 46 * s, y - 8 * s, 8 * s)], col, L, outline=3 * s)
    cv.paint([("rrect", x - 22 * s, y - 50 * s, x + 18 * s, y - 32 * s, 6 * s)], "#2A2E3A", L, outline=2.5 * s)
    for wx in (-30, 30):
        cv.paint([("ellipse", x + wx * s, y - 6 * s, 12 * s, 12 * s)], "#141418", L, outline=2 * s)
    cv.flat([("line", [(x + 30 * s, y - 50 * s), (x + 40 * s, y - 90 * s)], 2 * s)], "#2A2E3A")


def note(cv, x, y, s=1.0, col="#FFFFFF"):
    cv.flat([("ellipse", x, y, 10 * s, 8 * s), ("line", [(x + 9 * s, y), (x + 9 * s, y - 36 * s)], 3 * s),
             ("line", [(x + 9 * s, y - 36 * s), (x + 24 * s, y - 26 * s)], 3 * s)], col)


# ---------------------------------------------------------------- generic shot from a compact spec
def make_shot(sid, sh, spec, idx, nshots):
    """spec = dict(p=plate, cam=((z,x,y),(z,x,y)), cast=[(who,x,y,k,action,expr,facing,{pose/extra})],
    fx=[(name,{kw})], custom=fn(cv,t,u), late=fn drawn after cast, soft=box, texts, no_text, post, shake)."""
    s = SC[sid]
    pkey = spec.get("p", "card")
    if spec.get("soft"):
        plate, light = soft_of(pkey, spec["soft"])
        key = f"m_{pkey}_soft_{'_'.join(str(v) for v in spec['soft'])}"
    else:
        plate, light = PL[pkey]
        key = f"m_{pkey}"
    night = pkey in NIGHTS
    L = LN if night else LD
    cast = spec.get("cast", [])
    fxs = spec.get("fx", [])
    custom, late = spec.get("custom"), spec.get("late")
    day = s.get("day", 0)

    def actors(cv, t, u):
        if custom:
            custom(cv, t, u)
        for (nm, kw) in fxs:
            FX[nm](cv, t, u, **kw)
        for c in cast:
            who, x, y, k, action, expr, facing = c[:7]
            extra = dict(c[7]) if len(c) > 7 else {}
            prop = extra.pop("prop", None)
            dx = extra.pop("dx", 0.0)
            back = extra.pop("back", False)
            bag = extra.pop("bag", None)
            seed = extra.pop("seed", None)
            J = actor(cv, L, x, y, k, who, t, action=action, expr=expr, facing=facing, pose=extra or None, dx=dx,
                      back=back, day=day, bag=bag, seed=seed,
                      sweat=expr in ("fear", "exhausted", "shock"))
            if prop == "ladle":
                ladle(cv, L, J["haR"], k)
            elif prop == "board":
                skateboard(cv, L, J["haL"][0], J["haL"][1] + 10 * k, k * 0.9, 70)
            elif prop == "torch":
                M.torch_prop(cv, L, J["haR"][0], J["haR"][1], -10 if (facing or 1) > 0 else 190, k, True, 650)
            elif prop == "pan":
                pan(cv, L, J["haR"], k)
            elif prop == "rc":
                rc_car(cv, L, J["haR"][0], J["haR"][1] + 10 * k, k * 0.8)
            elif prop in EXTRA_PROPS:          # later episodes register their own hand props here
                EXTRA_PROPS[prop](cv, L, J, k, facing or 1, t)
        if late:
            late(cv, t, u)
    on = [o for o in s["onscreen"] if o != "REAL" and not o.startswith(("A: ", "B: "))]
    texts = []
    for i, o in enumerate(on):
        if min(i, nshots - 1) == idx and o not in spec.get("no_text", ()):
            texts.append(dict(text=o, x=960, y=spec.get("text_y", 150), size=110 if len(o) < 12 else 84, t0=0.15))
    if spec.get("texts") is not None:
        texts = spec["texts"]
    stamp = None
    if s["type"] == "fact" and idx == 0 and not spec.get("no_stamp"):
        stamp = dict(x=spec.get("stamp_x", 1600), y=spec.get("stamp_y", 690), t0=0.15, angle=-12, scale=0.85)
    ov, ok = make_overlay(sid, sh["start"], texts=texts, stamp=stamp, extra=spec.get("extra"))
    cam = Cam(*(spec.get("cam") or ((1.0, 960, 540), (1.06, 960, 540))), shake_amp=spec.get("shake", 0))
    shot = Shot(sh["id"], sh["dur"], plate=plate, plate_key=key, actors=actors if (cast or fxs or custom or late) else None,
                light=light, cam=cam, overlay=ov, ov_key=ok, post=spec.get("post"), twos=spec.get("twos", True))
    shot.meta = dict(stamp=bool(stamp), texts=[x["text"] for x in texts])
    return shot


def choice_spec(sid, ill_a=None, ill_b=None):
    a_txt, b_txt = SC[sid]["onscreen"][:2]

    def cust(cv, t, u, off=0.0):
        cards.choice_cards(cv, t + off, a_txt, b_txt, ill_a, ill_b)
        cards.clock_tick(cv, 960, 760, t + off, 1.2)
    return (dict(p="card", custom=cust, no_text=(a_txt, b_txt)),
            dict(p="card", custom=lambda cv, t, u: cust(cv, t, u, 5.0), cam=((1.03, 960, 540), (1.07, 960, 540))))


def char_card(who, name, lines, expr="determined", day=0, **pk):
    """Character card with a rig_mall portrait (the castle card uses the old rig)."""
    def f(cv, t, u):
        k = cards.slide(t, 0, 0.4)
        x0, y0 = 1080 + (1 - k) * 1000, 230
        cards.panel(cv, x0, y0, x0 + 700, y0 + 520, col="#F2E6C8")
        cv.paint([("rrect", x0 + 40, y0 + 40, x0 + 300, y0 + 380, 18)], "#3A4A6A", None, outline=5, flat=True)

        def draw(c):
            c.soft([("ellipse", 130, 120, 150, 150)], "#6A8AC0", blur=30, alpha=0.6, add=True)
            R.person(c, LD, 130, 470, 1.5, who, expr=expr, shadow=False, day=day,
                     pose=dict(armL=(-14, -6), armR=(14, 6)), **pk)
        cv.blit(sprite(f"mportrait_{who}_{expr}_{day}", draw, 252, 332, (0, 0)), x0 + 44, y0 + 44)
        ctext(cv, name, x0 + 330, y0 + 90, 56, cards.INK, anchor="lm")
        for i, ln in enumerate(lines):
            if t > 0.3 + i * 0.2:
                ctext(cv, ln, x0 + 340, y0 + 170 + i * 64, 40, "#7A2A1E" if i == 0 else cards.INK, kind="xbold",
                      anchor="lm")
    return f
