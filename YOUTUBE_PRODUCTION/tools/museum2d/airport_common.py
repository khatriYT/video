"""Airport episode (S1E4) shared pieces: plate registration, effects and hand props, on top of mall_common
(same rig, actors, shot builder). Bible: 01_PROJECTS/zombie_airport_s1e4/VISUAL_BIBLE_v1.md."""
import math
import random

import cards
import envs_airport as A
import mall_common as MC
from anim import clamp, ease, ease_out, sprite
from mall_common import EXTRA_PROPS, FX, LD, LN, reg, zfront
from props import beam, ctext
import rig_mall as R

DAYL = A.LIGHTS["day"]
INT_DAY = ("#D4D8DE", [(960, 60, 1100, "#FFF6E0", 0.5), (1500, 300, 700, "#D8E8FF", 0.25)])
INT_NIGHT = ("#3A4262", [(960, 300, 900, "#9FB4FF", 0.35), (400, 700, 600, "#FFD9A0", 0.25)])
TORCH = ("#2A3048", [(800, 640, 700, "#FFE6A8", 0.45)])

# ---------------------------------------------------------------- plates
reg("dep", lambda: A.plate_departures(False), ("#D4D8DE", [(960, 40, 1100, "#FFF6E0", 0.5)]))
reg("chk_d", lambda: A.plate_checkpoint(False, False), INT_DAY)
reg("chk_dw", lambda: A.plate_checkpoint(False, True), INT_DAY)
reg("chk_nw", lambda: A.plate_checkpoint(True, True), INT_NIGHT, True)
reg("bag_lit", lambda: A.plate_baggage(True), ("#D0CCC4", [(960, 40, 1000, "#FFF6E0", 0.45)]))
reg("bag_dark", lambda: A.plate_baggage(False), TORCH, True)
for key, d, sky, extra in (("g0e", 0, "evening", {}), ("g1", 1, "day", {}), ("g1n", 1, "night", {}), ("g2", 2, "day", {}),
                           ("g3", 3, "day", {}), ("g5", 5, "day", {}), ("g9n", 9, "night", {}),
                           ("g12d", 12, "night", {"dark": True}), ("g15", 15, "day", {}), ("g16", 16, "day", {}),
                           ("g18", 18, "day", {}), ("g19", 19, "day", {}), ("g22b", 22, "night", {"broken": True}),
                           ("g29e", 29, "evening", {}), ("g29n", 29, "night", {})):
    night = sky in ("night", "evening")
    reg(key, (lambda d=d, sky=sky, extra=extra: lambda: A.plate_gate(d, sky, **extra))(),
        A.LIGHTS["night" if sky == "night" else sky] if not extra.get("dark") else INT_NIGHT, night)
for key, sky, view, kw in (("ap_g2", "day", "gate2", {}), ("ap_g2_dawn", "dawn", "gate2", {}),
                           ("ap_run_blk", "day", "runway", {"blocked": True}), ("ap_run_clr", "day", "runway", {"blocked": False}),
                           ("ap_run_eve", "evening", "runway", {"blocked": True}),
                           ("ap_run_dawn", "dawn", "runway", {"blocked": False}), ("ap_twr_dusk", "dusk", "tower", {"dead_tower": True}),
                           ("ap_roof", "day", "roof", {}), ("ap_roof_dawn", "dawn", "roof", {}), ("ap_wide_n", "night", "wide", {}), ("ap_run_n", "night", "runway", {"blocked": False})):
    reg(key, (lambda sky=sky, view=view, kw=kw: lambda: A.plate_apron(sky, view, **kw))(), A.LIGHTS[sky],
        sky in ("night", "evening", "dusk"))
for key, d, night, kw in (("ops1", 1, False, {}), ("ops7", 7, False, {}), ("ops21", 21, False, {}),
                          ("ops22t", 22, True, {"torch": True}), ("ops24n", 24, True, {}), ("ops27", 27, False, {}),
                          ("ops29t", 29, True, {"torch": True})):
    reg(key, (lambda d=d, night=night, kw=kw: lambda: A.plate_ops(d, night, **kw))(),
        (TORCH if kw.get("torch") else INT_NIGHT) if night else INT_DAY, night)
reg("tower_n", lambda: A.plate_tower("night"), ("#424A6A", [(960, 300, 900, "#9FB4FF", 0.3)]), True)
reg("tower_dawn", lambda: A.plate_tower("dawn"), ("#C8B8B8", [(1450, 520, 1200, "#FFC890", 0.6)]))
reg("stairs", A.plate_stairwell, ("#4A5A64", [(960, 540, 900, "#5CFF8A", 0.3)]), True)
reg("cockpit", lambda: A.plate_cockpit(True), ("#B0A8B0", [(960, 300, 1100, "#FFC890", 0.45)]))
reg("cockpit_off", lambda: A.plate_cockpit(False), ("#8A8494", [(960, 300, 1100, "#FFC890", 0.35)]))
reg("cat", lambda: A.plate_catering(False), ("#C8D8E4", [(960, 40, 900, "#E8F8FF", 0.45)]))
reg("cat_dark", lambda: A.plate_catering(True), TORCH, True)
reg("fire", A.plate_firestation, ("#C8CCD0", [(960, 400, 1000, "#FFF6E0", 0.4)]))
reg("duty3", lambda: A.plate_dutyfree(3), ("#E0DCD4", [(960, 40, 1100, "#FFF8E0", 0.5)]))
reg("duty16", lambda: A.plate_dutyfree(16), ("#E0DCD4", [(960, 40, 1100, "#FFF8E0", 0.5)]))
reg("cabin", A.plate_cabin, ("#D8D0C8", [(300, 400, 900, "#FFC890", 0.45)]))
reg("galley", A.plate_galley, ("#D8D8D4", [(960, 60, 1000, "#FFF6E0", 0.45)]))


# ---------------------------------------------------------------- hand props (prop="lamp", "tag", ...)
def _lamp(on):
    def f(cv, L, J, k, facing, t):
        hx, hy = J["haR"]
        ang = -14 if facing > 0 else 194
        A.signal_lamp(cv, L, hx + 10 * k * facing, hy - 10 * k, 0.55 * k, ang, "#5CFF8A" if on else None)
        if on:
            tx = hx + facing * 1400
            beam(cv, (hx + 50 * k * facing, hy - 20 * k), (tx, hy - 360), 160, "#5CFF8A", 0.6)
    return f


def _held(draw):
    def f(cv, L, J, k, facing, t):
        hx, hy = J["haR"]
        draw(cv, L, hx, hy, k, facing, t)
    return f


def d_tag(cv, L, x, y, k, f, t):
    cv.paint([("rrect", x - 34 * k, y - 60 * k, x + 34 * k, y - 4 * k, 6 * k)], "#F4F0E0", L, outline=3 * k)
    ctext(cv, "ORD", x, y - 40 * k, int(26 * k), "#1E1A2A")
    cv.flat([("line", [(x - 24 * k, y - 18 * k), (x + 24 * k, y - 18 * k)], 6 * k)], "#2A2A30")


def d_recorder(cv, L, x, y, k, f, t):
    cv.paint([("rrect", x - 46 * k, y - 80 * k, x + 46 * k, y - 4 * k, 8 * k)], "#F2782A", L, outline=3.5 * k)
    cv.flat([("line", [(x - 40 * k, y - 60 * k), (x + 40 * k, y - 60 * k)], 3 * k), ("line", [(x - 40 * k, y - 30 * k),
                                                                                    (x + 40 * k, y - 30 * k)], 3 * k)],
            "#FFFFFF")
    cv.soft([("ellipse", x, y - 42 * k, 70 * k, 60 * k)], "#FFA040", blur=20 * k, alpha=0.35, add=True)


def d_tray(cv, L, x, y, k, f, t):
    cv.paint([("rrect", x - 60 * k, y - 16 * k, x + 60 * k, y + 6 * k, 6 * k)], "#C8CCD4", L, outline=3 * k)
    cv.flat([("rrect", x - 50 * k, y - 26 * k, x + 50 * k, y - 12 * k, 4 * k)], "#E8E4DC")


def d_marker(cv, L, x, y, k, f, t):
    cv.paint([("capsule", (x - 4 * k, y), (x + 8 * k * f, y - 46 * k), 6 * k, 5 * k)], "#1E1A2A", L, outline=2 * k)


def d_can(cv, L, x, y, k, f, t):
    cv.paint([("rrect", x - 12 * k, y - 34 * k, x + 12 * k, y, 4 * k)], "#D7263D", L, outline=2.5 * k)


def d_phone(cv, L, x, y, k, f, t):
    cv.paint([("rrect", x - 14 * k, y - 50 * k, x + 14 * k, y, 5 * k)], "#1E2026", L, outline=2.5 * k)
    cv.soft([("rrect", x - 10 * k, y - 46 * k, x + 10 * k, y - 4 * k, 3 * k)], "#9FD8FF", blur=6 * k, alpha=0.8, add=True)


def d_bottle(cv, L, x, y, k, f, t):
    cv.paint([("rrect", x - 12 * k, y - 60 * k, x + 12 * k, y, 6 * k)], "#9FD8F8", L, outline=2.5 * k)
    cv.flat([("rrect", x - 6 * k, y - 72 * k, x + 6 * k, y - 58 * k, 2 * k)], "#2A6AC8")


def d_headset(cv, L, x, y, k, f, t):     # microphone held up to the mouth
    cv.paint([("rrect", x - 10 * k, y - 34 * k, x + 10 * k, y, 6 * k)], "#2A2A30", L, outline=2.5 * k)
    cv.flat([("line", [(x, y), (x - 20 * k * f, y + 40 * k)], 3 * k)], "#2A2A30")


EXTRA_PROPS.update({"lamp": _lamp(False), "lamp_on": _lamp(True), "tag": _held(d_tag), "recorder": _held(d_recorder),
                    "tray": _held(d_tray), "marker": _held(d_marker), "can": _held(d_can), "phone": _held(d_phone),
                    "bottle": _held(d_bottle), "mic": _held(d_headset)})


# ---------------------------------------------------------------- effects
def fx_board_flip(cv, t, u, rate=0.28, t0=0.3):
    base = ["ON TIME", "DELAYED", "ON TIME", "DELAYED", "ON TIME", "ON TIME", "DELAYED", "ON TIME"]
    st = ["CANCELLED" if t > t0 + i * rate else base[i] for i in range(8)]
    A.board(cv, LD, 560, 140, 1360, 440, st)
    i = int((t - t0) / rate)
    if 0 <= i < 8:                                  # the row being flipped: split-flap blur bar
        ry = 200 + i * 30
        ph = ((t - t0) / rate) % 1
        cv.flat([("rrect", 1130, ry - 14 + 24 * ph, 1350, ry + 14, 2)], "#0A0E1A", alpha=0.9 * (1 - ph))


def fx_plane(cv, t, u, x0=2300, y0=300, x1=-400, y1=300, s0=0.4, s1=0.4, dur=4.0, facing=-1, stairs=None, gear=True,
             lit=False, roll=0.0):
    k = ease(clamp(t / dur))
    x, y, s = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, s0 + (s1 - s0) * k
    A.plane(cv, LD, x, y, s, facing=facing, stairs=stairs, gear=gear, lit=lit, shadow=y1 > 700)


def fx_plane_rock(cv, t, u, x=960, y=420, s=1.0, amp=24, freq=2.4, dx=0.0):
    A.plane_front(cv, LD, x + dx * t, y, s, roll=amp * math.sin(t * freq * math.pi))


def fx_beam(cv, t, u, x0=900, y0=620, x1=-100, y1=200, col="#5CFF8A", t0=0.3, spread=170, flash=False):
    if t < t0 or (flash and int(t * 3) % 2):
        return
    a = min(1, (t - t0) / 0.25)
    beam(cv, (x0, y0), (x1, y1), spread, col, 0.65 * a)
    cv.soft([("ellipse", x0, y0, 60, 60)], col, blur=24, alpha=0.9 * a, add=True)


def fx_engine(cv, t, u, x0=200, x1=900, y=900, s=0.8, facing=1, dur=4.0, shake=True):
    k = ease_out(clamp(t / dur))
    x = x0 + (x1 - x0) * k
    A.fire_engine(cv, LD, x, y + (math.sin(t * 30) * 2 if shake else 0), s, facing, beacons=t + 0.01)


def fx_carts(cv, t, u, x0=1060, y=720, n=4, dx=700, t0=0.6, dur=3.0, s=0.6, step=150):
    k = ease(clamp((t - t0) / dur))
    for i in range(n):
        A.bag_cart(cv, LD, x0 + i * step + dx * k * (1 + i * 0.08), y + (i % 2) * 18 + 40 * k, s, seed=i)


def fx_truck(cv, t, u, x=760, y=700, s=0.6, dx=-900, t0=0.4, dur=3.5, facing=1):
    k = ease(clamp((t - t0) / dur))
    A.fuel_truck(cv, LD, x + dx * k, y + 30 * k, s, facing)


def fx_wander(cv, t, u, n=6, y=640, k=0.45, x0=300, x1=1700, seed=3, drift=12):
    r = random.Random(seed)
    for i in range(n):
        f = r.choice((-1, 1))
        kk = round(k * r.uniform(0.85, 1.1), 2)
        x = x0 + (x1 - x0) * (i + 0.5) / n + r.uniform(-40, 40) + f * drift * t
        cv.blit(zfront((i + seed) % 8, kk, int(t * 4 + i) % 4, f), x, y + r.uniform(-20, 20) * k)


def fx_monitor(cv, t, u, scene="stairs", rec=True):
    """Full-frame CCTV monitor close-up: bezel, scanlines, a live picture with the dead moving, REC dot."""
    cv.vgrad([(0, "#1A1C22"), (1, "#0E1014")], 0, 1080)
    cv.paint([("rrect", 220, 90, 1700, 930, 24)], "#26282E", LN, outline=6)
    x0, y0, x1, y1 = 270, 140, 1650, 860
    cv.vgrad([(0, "#4A5258"), (1, "#3A4046")], y0, y1)
    if scene == "stairs":
        for j in range(8):
            yy = y0 + 120 + j * 80
            cv.flat([("rrect", x0 + 200 + j * 90, yy, x1 - 120, yy + 80, 0)], "#5A6268" if j % 2 else "#525A60")
        for i in range(4):
            cv.blit(zfront(i, 0.9, int(t * 4 + i) % 4, -1), x0 + 520 + i * 200 - 40 * t, y0 + 330 + i * 120)
    elif scene == "plane":
        A.plane(cv, LD, 960, 700, 0.8, facing=1, stairs="rear")
        for i in range(5):
            cv.blit(zfront(i, 0.55, int(t * 4 + i) % 4, (-1) ** i), 560 + i * 120 + 6 * math.sin(t + i), 760)
    elif scene == "kitchen":
        for i in range(4):
            cv.paint([("rrect", x0 + 60 + i * 330, y0 + 260, x0 + 330 + i * 330, y0 + 420, 6)], "#A8ACB4", LD, outline=3)
        for i in range(4):
            cv.blit(zfront(i + 2, 0.85, int(t * 4 + i) % 4, (-1) ** i), x0 + 260 + i * 280 + 10 * t, y0 + 690)
    cv.flat([("rrect", x0, y0, x1, y1, 0)], "#9AD8B8", alpha=0.12)
    for yy in range(y0, y1, 6):
        cv.flat([("line", [(x0, yy), (x1, yy)], 2)], "#000000", alpha=0.16)
    if rec and int(t * 2) % 2 == 0:
        cv.flat([("ellipse", x0 + 50, y0 + 46, 14, 14)], "#FF3A3A")
    ctext(cv, "CAM 07" if scene != "plane" else "CAM 12  GATE 2", x0 + 80, y0 + 46, 34, "#E8F4EC", anchor="lm")
    cv.soft([("rrect", x0, y0, x1, y1, 4)], "#9AD8B8", blur=40, alpha=0.15, add=True)


def fx_radio(cv, t, u, live=False, off=False):
    """Radio panel close-up: frequency window, signal needle (flat or jumping), push-to-talk button, cable."""
    cv.vgrad([(0, "#2A2E38"), (1, "#1A1C22")], 0, 1080)
    cv.paint([("rrect", 260, 200, 1660, 860, 30)], "#3A3E48", LD, outline=6)
    cv.flat([("rrect", 340, 280, 900, 440, 10)], "#0A1008")
    ctext(cv, "121.500", 620, 360, 110, "#6CFF8A" if not off else "#1A2A1A", kind="xbold")
    cv.paint([("ellipse", 1250, 520, 270, 230)], "#E8E4D4", LD, outline=5)
    for i in range(11):
        a = math.radians(-150 + i * 12)
        cv.flat([("line", [(1250 + 210 * math.cos(a), 600 + 210 * math.sin(a)),
                           (1250 + 240 * math.cos(a), 600 + 240 * math.sin(a))], 4)], "#2A2A30")
    lev = 0.0 if not live else 0.45 + 0.4 * abs(math.sin(t * 7)) * (0.6 + 0.4 * math.sin(t * 2.3))
    a = math.radians(-150 + 120 * lev)
    cv.flat([("line", [(1250, 600), (1250 + 220 * math.cos(a), 600 + 220 * math.sin(a))], 7)], "#D7263D")
    cv.paint([("ellipse", 1250, 600, 22, 22)], "#2A2A30", LD, outline=3)
    for i, lbl in enumerate(("VOL", "SQL", "PTT")):
        cv.paint([("ellipse", 420 + i * 200, 640, 60, 60)], "#2A2A30" if i < 2 else "#D7263D", LD, outline=4)
        ctext(cv, lbl, 420 + i * 200, 740, 40, "#C8CCD4")
    if live:
        cv.soft([("rrect", 340, 280, 900, 440, 10)], "#6CFF8A", blur=30, alpha=0.3 + 0.2 * math.sin(t * 9), add=True)
    if off:
        cv.flat([("rrect", 260, 200, 1660, 860, 30)], "#000000", alpha=0.35)


def fx_hand27(cv, t, u, write=True, glow=False):
    """Close-up: the back of Zoe's hand; '27' and an arrow W written stroke by stroke (or already there)."""
    cv.vgrad([(0, "#7A4AB4"), (1, "#4A2A7A")], 0, 1080)
    sk = R.SKIN["zoe"][0]
    cv.paint([("poly", [(-40, 1100), (300, 700), (700, 560), (1300, 520), (1500, 560), (1560, 640), (1440, 700),
                        (1700, 720), (1760, 790), (1640, 830), (1240, 850), (900, 1000), (700, 1100)])], sk, LD,
             outline=6)                                            # hand + wrist
    cv.paint([("rrect", -60, 760, 360, 1140, 40)], "#7A4AB4", LD, outline=6)      # raincoat cuff
    for (fy, fx) in ((600, 1500), (660, 1600), (730, 1690)):
        cv.flat([("line", [(fx - 80, fy), (fx, fy + 6)], 3)], "#000000", alpha=0.18)
    k = clamp((t - 0.2) / 1.6) if write else 1.0
    ink = "#1E2A6A"
    if k > 0:
        ctext(cv, "2" if k < 0.5 else "27", 880 + (0 if k >= 0.5 else -50), 700, 230, ink, alpha=0.9)
    if k >= 1 or not write:
        cv.flat([("line", [(1240, 700), (1060, 700)], 14), ("line", [(1110, 650), (1060, 700), (1110, 750)], 14)], ink,
                alpha=0.9)
        ctext(cv, "W", 1310, 700, 110, ink, alpha=0.9)
    if write and k < 1:                                            # pen tip
        px = 760 + 300 * k
        cv.paint([("capsule", (px, 760), (px + 260, 980), 16, 20)], "#2A4AC8", LD, outline=4)
    if glow:
        cv.soft([("ellipse", 1700, 100, 600, 300)], "#FFC890", blur=80, alpha=0.5, add=True)


def fx_tag(cv, t, u, point=True):
    """Close-up of the luggage tag on a suitcase handle: ORD in big letters, barcode, Zoe's finger tapping it."""
    cv.vgrad([(0, "#C8402F"), (1, "#8A2A1E")], 0, 1080)
    cv.paint([("rrect", 200, 80, 1720, 260, 40)], "#2A2A30", LD, outline=6)               # handle
    cv.flat([("line", [(820, 260), (900, 330)], 10)], "#E8E4D4")
    cv.paint([("rrect", 560, 320, 1360, 980, 30)], "#F4F0E0", LD, outline=6)
    cv.flat([("rrect", 560, 320, 1360, 420, 30)], "#1E5AA8")
    ctext(cv, "KESTREL AIR", 960, 372, 54, "#FFFFFF")
    ctext(cv, "ORD", 960, 590, 260, "#1E1A2A")
    for i in range(46):
        w = 4 + (i * 7) % 9
        cv.flat([("rrect", 620 + i * 15, 760, 620 + i * 15 + w * 0.7, 920, 0)], "#1E1A2A")
    if point:
        k = ease_out(clamp(t / 0.7))
        fx_ = 1700 - 300 * k + 10 * math.sin(t * 8) * (t > 0.7)
        cv.paint([("capsule", (fx_, 660), (fx_ + 600, 760), 44, 54)], R.SKIN["zoe"][0], LD, outline=5)
        cv.paint([("rrect", fx_ + 420, 580, fx_ + 900, 900, 60)], "#7A4AB4", LD, outline=5)


def fx_map(cv, t, u, mode="route"):
    """Map close-up on the ops room wall: route drawing, fire engine icon pushing carts, lamp sketch, stair count."""
    cv.vgrad([(0, "#B8BCC0"), (1, "#9EA2A8")], 0, 1080)
    A.airport_map(cv, LD, 160, 60, 1760, 1020, route=False)
    P = lambda u_, v: (160 + u_ * 1600, 60 + v * 960)   # noqa: E731
    if mode == "route":
        k = clamp((t - 0.3) / 2.2)
        pts = [P(0.6, 0.84), P(0.72, 0.74), P(0.82, 0.68)]
        pts2 = [P(0.82, 0.47), P(0.86, 0.36), P(0.5, 0.28), P(0.2, 0.28)]
        allp = pts + pts2
        n = max(2, int(len(allp) * k) + 1)
        cv.flat([("line", allp[:n], 14)], "#D7263D")
        if k > 0.8:
            cx, cy = P(0.94, 0.1)
            cv.flat([("ellipse", cx, cy, 50, 50)], "#FFC83A")
        if k < 1:
            mx, my = allp[min(n - 1, len(allp) - 1)]
            cv.paint([("capsule", (mx, my), (mx + 120, my + 260), 18, 22)], "#1E1A2A", LD, outline=4)
    elif mode == "fire":
        cx, cy = P(0.82, 0.47)
        r_ = 90 + 10 * math.sin(t * 6)
        cv.flat([("line", [(cx + r_ * 1.6 * math.cos(a / 16 * 6.283), cy + r_ * math.sin(a / 16 * 6.283))
                           for a in range(17)], 10)], "#D7263D")
        hx = 1500 + 40 * math.sin(t * 3)
        cv.paint([("capsule", (hx, cy + 40), (hx + 500, cy + 300), 30, 40)], R.SKIN["omar"][0], LD, outline=5)
    elif mode == "push":
        k = ease(clamp((t - 0.4) / 2.5))
        y = 60 + 0.28 * 960
        ex = 300 + 900 * k
        cv.paint([("rrect", ex - 70, y - 40, ex + 70, y + 40, 10)], "#E8C430", LD, outline=4)
        cv.flat([("rrect", ex - 60, y - 60, ex - 20, y - 40, 2)], "#D7263D")
        for i in range(4):
            cxx = 520 + i * 260
            off = max(0, ex + 90 - cxx) if ex + 90 > cxx else 0
            cv.paint([("rrect", cxx - 50, y - 30 + off * 0.9, cxx + 50, y + 30 + off * 0.9, 6)], "#5A6070", LD,
                     outline=3)
    elif mode == "lamp":
        k = clamp((t - 0.2) / 2.0)
        cv.paint([("rrect", 1180, 560, 1700, 960, 10)], "#F4F0E0", LD, outline=4)
        if k > 0:
            A.signal_lamp(cv, LD, 1420, 720, 1.6 * min(1, k * 1.5), -8, None)
        if k > 0.6:
            beam(cv, (1560, 700), (1700, 600), 40, "#5CFF8A", 0.6)
    elif mode == "stairs":
        x, y = P(0.82, 0.68)
        k = clamp((t - 0.2) / 2.2)
        for j in range(int(10 * k)):
            yy = y - 40 - j * 36
            cv.flat([("line", [(x - 40, yy), (x + 40, yy - 18)], 8)], "#D7263D")
        cv.flat([("ellipse", x, y - 420, 50, 34)], "#D7263D", alpha=0.0)


def fx_hatch(cv, t, u):
    """Dark service corridor framing a small hatch: the runway end beyond."""
    cv.flat([("poly", [(-20, -20), (1940, -20), (1940, 1100), (-20, 1100), (-20, 1080), (1460, 1080), (1460, 300),
                       (460, 300), (460, 1080), (-20, 1080)])], "#14161E")
    cv.paint([("rrect", 440, 280, 1480, 320, 4), ("rrect", 440, 280, 480, 1100, 4), ("rrect", 1440, 280, 1480, 1100, 4)],
             "#5A5E66", LN, outline=4)
    for (bx, by) in ((470, 310), (1450, 310)):
        cv.flat([("ellipse", bx, by, 8, 8)], "#8A8E96")


def fx_porthole(cv, t, u):
    """S102: the aircraft window; outside the airport shrinks away below, sunrise over the sea."""
    k = ease(clamp(t / 4.5))
    cv.vgrad([(0, "#5A5A9A"), (0.45, "#E8A0A8"), (0.6, "#FFC890"), (1, "#3A6A9A")], 0, 1080)
    cv.soft([("ellipse", 1250, 560, 160, 80)], "#FFE8B0", blur=50, alpha=0.9, add=True)
    cv.flat([("rrect", -20, 600, 1940, 1100, 0)], "#3A6A9A")
    for i in range(14):
        cv.flat([("line", [(200 + i * 120, 640 + i * 20), (300 + i * 120, 640 + i * 20)], 3)], "#FFD8A8", alpha=0.5)
    s = 1 - 0.75 * k
    cx, cy = 820 - 300 * k, 880 + 120 * k
    cv.flat([("poly", [(cx - 600 * s, cy), (cx + 700 * s, cy - 40 * s), (cx + 700 * s, cy + 300 * s),
                       (cx - 600 * s, cy + 300 * s)])], "#6A8A5A")
    cv.flat([("poly", [(cx - 520 * s, cy + 80 * s), (cx + 620 * s, cy + 50 * s), (cx + 620 * s, cy + 90 * s),
                       (cx - 520 * s, cy + 120 * s)])], "#4A4C52")
    ctext(cv, "27", cx - 470 * s, cy + 100 * s, int(max(10, 40 * s)), "#F4F2EA")
    cv.flat([("rrect", cx - 300 * s, cy + 150 * s, cx + 100 * s, cy + 210 * s, 3)], "#C8C4BC")
    cv.flat([("rrect", cx + 300 * s, cy + 40 * s, cx + 316 * s, cy + 160 * s, 2)], "#C8C4BC")
    # cabin wall with the oval window cut out
    cv.flat([("poly", [(-20, -20), (1940, -20), (1940, 1100), (-20, 1100)])], "#E8E4DC", alpha=0.0)
    wall = []
    for a in range(0, 361, 10):
        r_ = math.radians(a)
        wall.append((960 + 420 * math.sin(r_), 520 - 470 * math.cos(r_)))
    cv.flat([("poly", [(-20, -20), (960, -20)] + wall + [(960, -20), (1940, -20), (1940, 1100), (-20, 1100)])],
            "#E8E4DC")
    cv.flat([("line", wall, 26)], "#C8C4BC")
    cv.flat([("line", wall, 6)], "#9A968E")
    cv.flat([("rrect", 640, 20, 1280, 64, 8)], "#D8D4CC")          # blind pulled up


def fx_lights_off(cv, t, u, n=7, y=120):
    for i in range(n):
        x = 140 + i * 270
        if t < 0.4 + i * 0.3:
            cv.soft([("ellipse", x, y, 170, 120)], "#FFF4DC", blur=30, alpha=0.45, add=True)
    k = clamp((t - 0.4) / (0.3 * n))
    cv.flat([("rrect", -20, -20, 140 + k * 1940, 1100, 0)], "#0A0C18", alpha=0.5)


def fx_shatter(cv, t, u, cx=640, cy=420):
    k = ease_out(clamp(t / 0.7))
    r = random.Random(5)
    for i in range(80):
        a = r.uniform(-math.pi * 0.9, math.pi * 0.2)
        d = r.uniform(80, 900) * k
        x, y = cx + math.cos(a) * d * 1.2, cy + math.sin(a) * d * 0.5 + k * k * 420
        s = r.uniform(8, 28)
        cv.flat([("poly", [(x, y - s), (x + s, y), (x, y + s * 0.6)])], "#DFF4FF", alpha=0.85 * (1 - 0.4 * k))
    if t < 0.25:
        cv.flat([("rrect", -20, -20, 1940, 1100, 0)], "#FFFFFF", alpha=0.5 * (1 - t / 0.25))


def fx_stove(cv, t, u, x=960, y=960, s=1.0):
    cv.paint([("rrect", x - 70 * s, y - 40 * s, x + 70 * s, y, 8 * s)], "#3A5A3A", LD, outline=3 * s)
    cv.soft([("ellipse", x, y - 46 * s, 50 * s, 12 * s)], "#4AA0FF", blur=8 * s, alpha=0.8, add=True)
    cv.paint([("ellipse", x, y - 56 * s, 90 * s, 18 * s)], "#2A2A30", LD, outline=3 * s)
    fl = abs(math.sin(t * 3))
    cv.paint([("ellipse", x, y - 70 * s - 60 * s * fl, 70 * s, 14 * s * (1 - fl) + 3)], "#E8C890", LD, outline=3 * s)
    for i in range(3):
        sy = y - 120 * s - ((t * 60 + i * 50) % 150) * s
        cv.soft([("ellipse", x - 30 * s + i * 30 * s, sy, 20 * s, 30 * s)], "#FFFFFF", blur=14 * s, alpha=0.3)


def fx_sunrise(cv, t, u, x=1450, y=500, r=300):
    cv.soft([("ellipse", x, y - 40 * min(t, 4) / 4, r, r * 0.45)], "#FFE8B0", blur=60, alpha=0.6, add=True)


def fx_dot_light(cv, t, u, x=1500, y=300, grow=True):
    s = 1 + (t * 0.3 if grow else 0)
    cv.soft([("ellipse", x, y, 14 * s, 14 * s)], "#FFFFFF", blur=10, alpha=0.9, add=True)
    cv.soft([("ellipse", x, y, 40 * s, 30 * s)], "#FFE8B0", blur=30, alpha=0.5 * (0.6 + 0.4 * math.sin(t * 5)), add=True)


def fx_pans(cv, t, u, xs=(700, 1100), y=560):
    for i, x in enumerate(xs):
        if int(t * 4 + i) % 2 == 0:
            for j in range(3):
                a = j * 2.1 + i
                cv.flat([("line", [(x + 60 * math.cos(a), y + 60 * math.sin(a)), (x + 100 * math.cos(a),
                                                                                  y + 100 * math.sin(a))], 6)],
                        "#FFFFFF", alpha=0.8)


def fx_smoke(cv, t, u, x=960, y=600, n=6):
    for i in range(n):
        ph = (t * 0.6 + i / n) % 1
        cv.soft([("ellipse", x + ph * 120, y - ph * 300, 60 + ph * 100, 50 + ph * 80)], "#E8E8E8", blur=30,
                alpha=0.4 * (1 - ph))


def fx_can_throw(cv, t, u, x0=600, y0=700, x1=1500, y1=860):
    k = clamp(t / 1.0)
    x = x0 + (x1 - x0) * k
    y = y0 + (y1 - y0) * k - 380 * math.sin(math.pi * k)
    cv.paint([("rrect", x - 12, y - 18, x + 12, y + 18, 4)], "#D7263D", LD, outline=3)
    if k >= 1:
        cv.soft([("ellipse", x1, y1, 60 + 40 * (t - 1), 20)], "#FFFFFF", blur=10, alpha=max(0, 0.6 - (t - 1)))


for _k, _v in list(globals().items()):
    if _k.startswith("fx_"):
        FX[_k[3:]] = _v
