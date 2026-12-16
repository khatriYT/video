"""Original flat-2D cast for Wrong Body (Pillow). sprite(name, pose, expr, mouth, blink) -> RGBA, feet at bottom centre.
Sprites are drawn at SS x supersampling and cached. Scale: PPM pixels per metre."""
import functools
import math

from PIL import Image, ImageDraw

SS = 2
PPM = 520                    # output sprite pixels per metre
INK = (30, 26, 46, 255)
OW = 7 * SS                  # outline width at supersampled scale


def rgb(h, a=255):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3]) + (c[3],)


# body: height m, head (w, h) m, shoulders, hips, colours, hair style, extras
SWEEP_SOFT = False   # Shorts set this True (soft sweep, hair-cap order fix, head-room); finished S1E1 renders use the originals
CAST = {
    "big": dict(H=1.86, head=(0.30, 0.33), sh=0.50, hip=0.36, skin="#E7B089", top="#C8323A", top2="#F4F1EA",
                legs="#3B3F4C", shoes="#F2F2F2", hair="#3A2A22", style="buzz", brows=1.4, scar=True, hood=True),
    "slim": dict(H=1.76, head=(0.27, 0.31), sh=0.40, hip=0.30, skin="#B87A55", top="#4F8A6B", top2="#F4F1EA",
                 legs="#C2A77C", shoes="#6B4A33", hair="#1E1A1A", style="curly", brows=1.0, glasses="round",
                 cardigan=True),
    "mia": dict(H=1.22, head=(0.27, 0.29), sh=0.27, hip=0.24, skin="#E7B089", top="#8E5CC9", top2="#F2C14E",
                legs="#8E5CC9", shoes="#F28AB0", hair="#7A4A2A", style="pigtails", brows=0.9, dress=True, star=True),
    "dana": dict(H=1.68, head=(0.26, 0.30), sh=0.38, hip=0.34, skin="#E7B089", top="#3E8E9E", top2="#3E8E9E",
                 legs="#3E8E9E", shoes="#F2F2F2", hair="#B58A4A", style="bun", brows=0.9, bags=True, badge=True),
    "trey": dict(H=1.84, head=(0.28, 0.32), sh=0.46, hip=0.34, skin="#7A4E35", top="#22232B", top2="#F08A2A",
                 legs="#3B5C8C", shoes="#F2F2F2", hair="#141212", style="cap", brows=1.1, stripe=True),
    "hale": dict(H=1.78, head=(0.28, 0.31), sh=0.44, hip=0.38, skin="#E0A97E", top="#C9A57A", top2="#F4F1EA",
                 legs="#55555F", shoes="#3A2A22", hair="#B9B9C2", style="bald", brows=1.0, glasses="rect",
                 tie="#3A5BA8", mustache=True),
    "osei": dict(H=1.76, head=(0.29, 0.31), sh=0.46, hip=0.40, skin="#5E3A26", top="#E8E2D6", top2="#2F5DA8",
                 legs="#3B3F4C", shoes="#2A2A30", hair="#2A2222", style="short", brows=1.0, beard="#9A9AA2",
                 apron=True),
    # Shorts cast (added for "The Unsolved Homework"; nothing above changes)
    "george": dict(H=1.80, head=(0.27, 0.31), sh=0.44, hip=0.34, skin="#EDBE98", top="#8A5A3C", top2="#F4F1EA",
                   legs="#4A4F5C", shoes="#3A2A22", hair="#2B211C", style="short", brows=1.1, cardigan=True,
                   tie="#7A2E2E"),
    "george_robe": dict(H=1.80, head=(0.27, 0.31), sh=0.46, hip=0.36, skin="#EDBE98", top="#7A2E3A", top2="#E8E2D6",
                        legs="#9AA3B8", shoes="#6B4A33", hair="#2B211C", style="short", brows=1.1, cardigan=True),
    "george_old": dict(H=1.78, head=(0.27, 0.31), sh=0.44, hip=0.36, skin="#E6B28E", top="#4F6B8A", top2="#F4F1EA",
                       legs="#55555F", shoes="#3A2A22", hair="#C9C9D0", style="short", brows=1.0, glasses="rect",
                       cardigan=True),
    "neyman": dict(H=1.76, head=(0.28, 0.31), sh=0.44, hip=0.38, skin="#E8B48E", top="#5E636E", top2="#F4F1EA",
                   legs="#4A4E58", shoes="#2A2A30", hair="#8E8A84", style="bald", brows=1.1, glasses="rect",
                   tie="#8C2F2F", mustache=True),
    # "She Fell From the Sky" Short (illustrations, not likenesses)
    "juliane": dict(H=1.66, head=(0.26, 0.30), sh=0.38, hip=0.31, skin="#F0C4A0", top="#E9E2CF", top2="#C9B48A",
                    legs="#F0C4A0", shoes="#8A6A4A", hair="#C49A5C", style="long", brows=0.9, dress=True, bare_arms=True),
    "maria": dict(H=1.68, head=(0.26, 0.30), sh=0.38, hip=0.34, skin="#EDC3A0", top="#5E7F9A", top2="#F4F1EA",
                  legs="#3B3F4C", shoes="#4A3A30", hair="#4A3528", style="bun", brows=0.9, glasses="round"),
    "hans": dict(H=1.80, head=(0.27, 0.31), sh=0.44, hip=0.36, skin="#E8B890", top="#9A8A5A", top2="#E8E2D6",
                 legs="#5A5244", shoes="#3A2A22", hair="#6B5A48", style="short", brows=1.1, glasses="rect", cardigan=True),
    "juliane_old": dict(H=1.64, head=(0.26, 0.30), sh=0.38, hip=0.34, skin="#EDBE9C", top="#6E7E52", top2="#E8E2D6",
                        legs="#5A5244", shoes="#4A3A30", hair="#D9D3C6", style="long", brows=0.9, glasses="rect",
                        cardigan=True),
    # "The Boy Who Forgot His Drink" Short (illustrations, not likenesses)
    "frank": dict(H=1.42, head=(0.28, 0.30), sh=0.31, hip=0.27, skin="#F0C4A0", top="#3F6EA8", top2="#F4F1EA",
                  legs="#6B5A48", shoes="#4A3426", hair="#8A5A2E", style="short", brows=1.0),
    "frank_adult": dict(H=1.78, head=(0.27, 0.31), sh=0.44, hip=0.36, skin="#EDBE98", top="#E8E2D6", top2="#F4F1EA",
                        legs="#4A4F5C", shoes="#3A2A22", hair="#6B4A2E", style="short", brows=1.1, apron=True,
                        tie="#B23A3A", mustache=True),
    "pop_boy": dict(H=1.20, head=(0.28, 0.29), sh=0.27, hip=0.24, skin="#F0C4A0", top="#D9822B", top2="#F4F1EA",
                    legs="#4A4F5C", shoes="#4A3426", hair="#7A4A22", style="short", brows=0.9),
    "pop_girl": dict(H=1.14, head=(0.28, 0.29), sh=0.26, hip=0.23, skin="#F0C4A0", top="#3E8E6E", top2="#F2C14E",
                     legs="#3E8E6E", shoes="#8A3A3A", hair="#8A5A2E", style="pigtails", brows=0.9, dress=True),
    "buyer": dict(H=1.80, head=(0.28, 0.31), sh=0.46, hip=0.38, skin="#E8B48E", top="#2F3A52", top2="#F4F1EA",
                  legs="#2F3A52", shoes="#1E1E24", hair="#3A3A3A", style="short", brows=1.1, tie="#7A5A2E"),
    # "The Candy Bar That Melted" + "The Mold Nobody Asked For" Shorts (illustrations, not likenesses)
    "percy": dict(H=1.78, head=(0.27, 0.31), sh=0.44, hip=0.36, skin="#EDBE98", top="#F2F2EE", top2="#9DB7D6",
                  legs="#5A5E68", shoes="#2A2A30", hair="#6B5A48", style="short", brows=1.1, cardigan=True, tie="#2F4A7A"),
    "mw_cowork": dict(H=1.74, head=(0.27, 0.31), sh=0.43, hip=0.36, skin="#E8B48E", top="#F2F2EE", top2="#D9C27A",
                      legs="#4A4E58", shoes="#2A2A30", hair="#2B211C", style="short", brows=1.0, cardigan=True, glasses="rect"),
    "fleming": dict(H=1.70, head=(0.27, 0.31), sh=0.42, hip=0.36, skin="#EDBE9C", top="#F2F2EE", top2="#C9B79A",
                    legs="#55555F", shoes="#3A2A22", hair="#A08A6A", style="short", brows=1.0, cardigan=True, tie="#6A2E4A"),
    "florey": dict(H=1.80, head=(0.27, 0.31), sh=0.44, hip=0.36, skin="#E8B48E", top="#F2F2EE", top2="#8FA3BF",
                   legs="#4A4E58", shoes="#2A2A30", hair="#6B4A2E", style="short", brows=1.1, cardigan=True, tie="#3A3A5A"),
    "chain": dict(H=1.70, head=(0.28, 0.31), sh=0.42, hip=0.36, skin="#E6B28E", top="#F2F2EE", top2="#B8C4A0",
                  legs="#3B3F4C", shoes="#2A2A30", hair="#1E1A1A", style="curly", brows=1.1, cardigan=True, mustache=True),
    "albert": dict(H=1.78, head=(0.27, 0.31), sh=0.45, hip=0.37, skin="#EDBE98", top="#1F2A44", top2="#1F2A44",
                   legs="#1F2A44", shoes="#141418", hair="#4A3528", style="short", brows=1.1, badge=True, tie="#141418"),
    # "She Was Right" (Monty Hall) + "He Said No to a Million" (Perelman) Shorts (illustrations, not likenesses)
    "marilyn": dict(H=1.68, head=(0.26, 0.30), sh=0.38, hip=0.34, skin="#EDBE9C", top="#7A3E8E", top2="#F4F1EA",
                    legs="#3B3F4C", shoes="#3A2A30", hair="#8A5A3A", style="long", brows=0.9, cardigan=True),
    "host": dict(H=1.80, head=(0.27, 0.31), sh=0.46, hip=0.37, skin="#E8B48E", top="#8E2A3A", top2="#F4F1EA",
                 legs="#2F3A52", shoes="#1E1E24", hair="#3A2E26", style="short", brows=1.1, tie="#E8B84A", cardigan=True),
    "erdos": dict(H=1.72, head=(0.28, 0.31), sh=0.42, hip=0.36, skin="#E6B28E", top="#5E636E", top2="#F4F1EA",
                  legs="#4A4E58", shoes="#2A2A30", hair="#B9B9C2", style="bald", brows=1.0, glasses="rect", tie="#4A4E58"),
    "perelman": dict(H=1.76, head=(0.28, 0.31), sh=0.43, hip=0.36, skin="#EDBE98", top="#5A5244", top2="#5A5244",
                     legs="#3B3F4C", shoes="#2A2A30", hair="#2B211C", style="long", brows=1.2, beard="#2B211C"),
    "poincare": dict(H=1.74, head=(0.28, 0.31), sh=0.44, hip=0.37, skin="#E8B48E", top="#2F2F36", top2="#F4F1EA",
                     legs="#2F2F36", shoes="#1E1E24", hair="#7A7068", style="short", brows=1.1, beard="#7A7068",
                     glasses="round", tie="#1E1E24", cardigan=True),
    "ruth": dict(H=1.66, head=(0.26, 0.30), sh=0.38, hip=0.34, skin="#B87A55", top="#E2793A", top2="#F4F1EA",
                 legs="#3B3F4C", shoes="#6B4A33", hair="#1E1A1A", style="puff", brows=0.9, cardigan=True),
}
WHO2BODY = {"OWEN": "big", "COLE": "slim", "MIA": "mia", "DANA": "dana", "TREY": "trey", "HALE": "hale",
            "OSEI": "osei", "RUTH": "ruth"}


class Pen:
    def __init__(self, c, d):
        self.c, self.d = c, d
        self.s = PPM * SS          # px per metre (supersampled)

    def P(self, x, y):             # metres (x from centre, y up from floor) -> canvas px
        return (self.c.width / 2 + x * self.s, self.c.height - 0.03 * self.s - y * self.s)

    def ell(self, x, y, rx, ry, fill, ow=OW):
        cx, cy = self.P(x, y)
        rx, ry = rx * self.s, ry * self.s
        if ow:
            self.d.ellipse([cx - rx - ow, cy - ry - ow, cx + rx + ow, cy + ry + ow], fill=INK)
        self.d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=fill)

    def poly(self, pts, fill, ow=OW):
        q = [self.P(*p) for p in pts]
        if ow:
            self.d.polygon(q, fill=fill, outline=INK, width=ow)
        else:
            self.d.polygon(q, fill=fill)

    def rrect(self, x0, y0, x1, y1, r, fill, ow=OW):
        a, b = self.P(x0, y1), self.P(x1, y0)
        rr = r * self.s
        if ow:
            self.d.rounded_rectangle([a[0] - ow, a[1] - ow, b[0] + ow, b[1] + ow], rr + ow, fill=INK)
        self.d.rounded_rectangle([a[0], a[1], b[0], b[1]], rr, fill=fill)

    def cap(self, pts, w, fill, ow=OW):
        """Capsule polyline (arms, legs): outline pass then fill pass."""
        q = [self.P(*p) for p in pts]
        W = w * self.s
        for col, ww in ((INK, W + 2 * ow), (fill, W)) if ow else ((fill, W),):
            self.d.line(q, fill=col, width=int(ww), joint="curve")
            for p in (q[0], q[-1]):
                self.d.ellipse([p[0] - ww / 2, p[1] - ww / 2, p[0] + ww / 2, p[1] + ww / 2], fill=col)

    def line(self, pts, w, fill):
        q = [self.P(*p) for p in pts]
        self.d.line(q, fill=fill, width=max(1, int(w * self.s)), joint="curve")

    def arc(self, x, y, rx, ry, a0, a1, w, fill):
        cx, cy = self.P(x, y)
        rx, ry = rx * self.s, ry * self.s
        self.d.arc([cx - rx, cy - ry, cx + rx, cy + ry], a0, a1, fill=fill, width=max(1, int(w * self.s)))


ARMS = {   # (shoulder offset factor, elbow, hand) in units of (shoulder half-width, body height), per side L/R
    "idle": dict(L=((-1.15, -0.17), (-1.25, -0.33)), R=((1.15, -0.17), (1.25, -0.33))),
    "phone": dict(L=((-1.15, -0.17), (-1.25, -0.33)), R=((1.05, -0.14), (0.45, 0.02))),
    "draw": dict(L=((-1.0, -0.14), (-0.35, -0.12)), R=((1.0, -0.14), (0.35, -0.10))),
    "shock": dict(L=((-1.7, 0.05), (-0.75, 0.17)), R=((1.7, 0.05), (0.75, 0.17))),
    "point": dict(L=((-1.15, -0.17), (-1.25, -0.33)), R=((1.6, -0.06), (2.3, -0.02))),
    "wave": dict(L=((-1.15, -0.17), (-1.25, -0.33)), R=((1.7, -0.02), (1.75, 0.16))),
    "hold": dict(L=((-1.0, -0.15), (-0.35, -0.13)), R=((1.0, -0.15), (0.35, -0.13))),
    "treat": dict(L=((-1.0, -0.15), (-0.35, -0.13)), R=((1.0, -0.15), (0.35, -0.13))),   # hands together, no prop (Shorts)
    "wipe": dict(L=((-1.15, -0.17), (-1.25, -0.33)), R=((0.9, -0.05), (0.25, 0.10))),
}


def draw_char(name, pose="idle", expr="neutral", mouth=0, blink=False):
    b = CAST[name]
    H = b["H"]
    wpx = int(max(1.6, H * 0.95) * PPM * SS)
    hpx = int((H + (0.3 if SWEEP_SOFT else 0.12)) * PPM * SS)     # Shorts: headroom so the bun is not clipped
    im = Image.new("RGBA", (wpx, hpx), (0, 0, 0, 0))
    p = Pen(im, ImageDraw.Draw(im))
    skin, top, top2 = rgb(b["skin"]), rgb(b["top"]), rgb(b["top2"])
    hw, hh = b["head"][0] * 1.6, b["head"][1] * 1.6
    neck_y = H - hh * 0.98
    sh, hip = b["sh"] / 2 * 1.12, b["hip"] / 2 * 1.1
    torso_top, torso_bot = neck_y - 0.02, H * 0.40
    leg_w = hip * 0.8
    # legs + shoes
    if not b.get("dress"):
        for s in (-1, 1):
            p.rrect(s * hip * 0.52 - leg_w / 2, 0.06, s * hip * 0.52 + leg_w / 2, torso_bot + 0.03, 0.03, rgb(b["legs"]))
    else:
        for s in (-1, 1):
            p.rrect(s * hip * 0.45 - leg_w * 0.35, 0.06, s * hip * 0.45 + leg_w * 0.35, torso_bot, 0.03, skin)
    for s in (-1, 1):
        p.rrect(s * hip * 0.55 - leg_w * 0.72 + s * 0.02, 0.0, s * hip * 0.55 + leg_w * 0.72 + s * 0.02, 0.09, 0.04,
                rgb(b["shoes"]))
    if b["style"] == "long":     # Shorts: long hair hangs behind the shoulders (torso and arms drawn over it)
        hy_ = neck_y + hh / 2 + 0.02
        p.ell(0, hy_ - hh * 0.05, hw * 0.6, hh * 0.56, rgb(b["hair"]))
        p.rrect(-hw * 0.56, hy_ - hh * 0.98, hw * 0.56, hy_ - hh * 0.05, hw * 0.2, rgb(b["hair"]))
    # torso
    if b.get("dress"):
        p.poly([(-sh, torso_top), (sh, torso_top), (hip * 1.6, torso_bot - 0.08), (-hip * 1.6, torso_bot - 0.08)], top)
    else:
        p.poly([(-sh, torso_top), (sh, torso_top), (sh * 0.92, torso_top - 0.05), (hip * 1.12, torso_bot - 0.02),
                (-hip * 1.12, torso_bot - 0.02), (-sh * 0.92, torso_top - 0.05)], top)
        p.poly([(-sh * 0.25, torso_top - 0.15), (sh * 0.25, torso_top - 0.15), (sh * 0.2, torso_bot + 0.1),
                (-sh * 0.2, torso_bot + 0.1)], shade(top, 0.86), ow=0)
    if b.get("cardigan"):
        p.poly([(-sh * 0.32, torso_top), (sh * 0.32, torso_top), (sh * 0.12, torso_bot - 0.02),
                (-sh * 0.12, torso_bot - 0.02)], top2, ow=OW // 2)
        for k in range(3):
            p.ell(-sh * 0.2, torso_top - 0.12 - k * 0.09, 0.012, 0.012, rgb("#3A2A22"), ow=0)
    if b.get("hood"):
        p.ell(0, torso_top - 0.01, sh * 0.62, 0.05, shade(top, 0.8), ow=OW // 2)
        for s in (-1, 1):
            p.line([(s * 0.05, torso_top - 0.04), (s * 0.06, torso_top - 0.22)], 0.012, top2)
        p.rrect(-sh * 0.55, torso_bot + 0.04, sh * 0.55, torso_bot + 0.16, 0.03, shade(top, 0.85), ow=OW // 2)
    if b.get("stripe"):
        p.poly([(-sh * 0.95, torso_top - 0.12), (sh * 0.95, torso_top - 0.12), (sh * 0.95, torso_top - 0.18),
                (-sh * 0.95, torso_top - 0.18)], top2, ow=0)
    if b.get("apron"):
        p.rrect(-hip * 1.0, torso_bot - 0.12, hip * 1.0, torso_top - 0.12, 0.04, top2, ow=OW // 2)
        p.rrect(-hip * 0.5, torso_bot + 0.08, hip * 0.5, torso_bot + 0.2, 0.02, shade(top2, 0.8), ow=OW // 3)
    if b.get("tie"):
        p.poly([(-0.025, torso_top - 0.01), (0.025, torso_top - 0.01), (0.03, torso_top - 0.3), (0, torso_top - 0.34),
                (-0.03, torso_top - 0.3)], rgb(b["tie"]), ow=OW // 2)
    if b.get("star"):
        cx, cy, r = 0, torso_top - 0.17, 0.06
        p.poly([(cx + (r if i % 2 == 0 else r * 0.45) * math.sin(i * math.pi / 5),
                 cy + (r if i % 2 == 0 else r * 0.45) * math.cos(i * math.pi / 5)) for i in range(10)], top2, ow=OW // 2)
    if b.get("badge"):
        p.rrect(sh * 0.35, torso_top - 0.18, sh * 0.75, torso_top - 0.1, 0.01, rgb("#F4F1EA"), ow=OW // 2)
        p.ell(-sh * 0.45, torso_top - 0.15, 0.03, 0.035, shade(top, 0.8), ow=OW // 3)
    # neck
    p.rrect(-hw * 0.18, neck_y - 0.06, hw * 0.18, neck_y + 0.05, 0.02, shade(skin, 0.9), ow=OW // 2)
    # arms
    arm_w = sh * 0.38
    A = ARMS.get(pose, ARMS["idle"])
    sleeve = shade(top, 0.95) if not b.get("cardigan") else top
    for side, s in (("L", -1), ("R", 1)):
        (ex, ey), (hx, hy) = A[side]
        S0 = (s * sh * 0.9, torso_top - 0.06)
        E = (ex * sh, torso_top + ey * H)
        Hh = (hx * sh, torso_top + hy * H)
        if pose == "shock":
            hy0_ = neck_y + hh / 2 + 0.02
            E, Hh = (s * (sh + hw * 0.45), torso_top + hh * 0.35), (s * hw * 0.5, hy0_ + hh * 0.3)
        p.cap([S0, E, Hh], arm_w, sleeve if name != "mia" and not b.get("bare_arms") else skin)
        p.ell(Hh[0], Hh[1], arm_w * 0.72, arm_w * 0.72, skin)
    if pose == "phone":
        hx, hy = ARMS["phone"]["R"][1]
        x, y = hx * sh, torso_top + hy * H
        p.rrect(x - 0.045, y - 0.02, x + 0.045, y + 0.14, 0.015, rgb("#22232B"))
        p.rrect(x - 0.035, y - 0.005, x + 0.035, y + 0.125, 0.01, rgb("#9FD4F5"), ow=0)
    if pose in ("draw", "hold"):
        y = torso_top - 0.13 * H
        p.rrect(-sh * 0.55, y - 0.02, sh * 0.55, y + 0.2, 0.01, rgb("#FAF6EC"))
        for k in range(3):
            p.line([(-sh * 0.4, y + 0.04 + k * 0.05), (sh * 0.3, y + 0.04 + k * 0.05)], 0.006, rgb("#7A8CA8"))
        if pose == "draw":
            for side in ("L", "R"):
                hx, hy = ARMS["draw"][side][1]
                p.ell(hx * sh, torso_top + hy * H, arm_w * 0.72, arm_w * 0.72, skin)
            p.line([(sh * 0.35, torso_top - 0.10 * H), (sh * 0.15, torso_top - 0.02 * H)], 0.012, rgb("#F2C14E"))
    # head
    hy0 = neck_y + hh / 2 + 0.02
    draw_head(p, b, 0, hy0, hw, hh, expr, mouth, blink, pose)
    if pose == "shock":
        for s_ in (-1, 1):
            p.ell(s_ * hw * 0.5, hy0 + hh * 0.3, arm_w * 0.8, arm_w * 0.8, skin)
    return im


def head_pts(x, y, hw, hh, a0=0, a1=360, n=72):
    """Smooth head: superellipse, chin narrower than the crown. Angles in degrees, counter-clockwise from +x."""
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        c, s = math.cos(a), math.sin(a)
        px = math.copysign(abs(c) ** 0.75, c) * hw * 0.5
        py = math.copysign(abs(s) ** 0.85, s) * hh * 0.5
        if s < 0:
            px *= 1 - 0.22 * abs(s) ** 1.5
        pts.append((x + px, y + py))
    return pts


def draw_head(p, b, x, y, hw, hh, expr, mouth, blink, pose):
    skin, hair = rgb(b["skin"]), rgb(b["hair"])
    st = b["style"]
    # hair behind
    if st == "pigtails":
        for s in (-1, 1):
            p.ell(x + s * hw * 0.62, y + hh * 0.18, hw * 0.28, hh * 0.3, hair)
            p.ell(x + s * hw * 0.5, y + hh * 0.3, hw * 0.06, hh * 0.06, rgb("#F28AB0"))
    if st == "bun":
        p.ell(x, y + hh * 0.56, hw * 0.24, hh * 0.18, hair)
    if st == "puff":
        p.ell(x, y + hh * 0.2, hw * 0.68, hh * 0.62, hair)
    if st == "curly":
        for i in range(9):
            a = math.pi * (0.05 + 0.9 * i / 8)
            p.ell(x + math.cos(a) * hw * 0.48, y + hh * 0.12 + math.sin(a) * hh * 0.42, hw * 0.17, hw * 0.17, hair)
    # ears
    for s in (-1, 1):
        p.ell(x + s * hw * 0.5, y - hh * 0.02, hw * 0.09, hh * 0.1, skin)
    p.poly(head_pts(x, y, hw, hh), skin)
    # hair cap: head outline between two angles, pushed out a little, closed by a hairline
    caps = {"buzz": (8, 172, 0.22, "flat"), "curly": None, "pigtails": (0, 180, 0.12, "part"), "long": (0, 180, 0.16, "sweep"), "bun": (0, 180, 0.18, "sweep"),
            "puff": (0, 180, 0.16, "sweep"), "cap": (12, 168, 0.26, "flat"), "bald": None, "short": (10, 170, 0.28, "flat")}
    cfg = caps[st]
    if cfg:
        a0, a1, hl, kind = cfg
        top = [(x + px_ - x, py_) for px_, py_ in head_pts(x, y, hw * 1.06, hh * 1.06, a0, a1, n=28)]
        top = [(x + (px_ - x), y + (py_ - y) + hh * 0.02) for px_, py_ in top]
        xr, xl = top[0][0], top[-1][0]
        ylh = y + hh * hl
        if kind == "flat":
            line_ = [(xl, ylh), (x - hw * 0.2, ylh + hh * 0.04), (x + hw * 0.2, ylh + hh * 0.04), (xr, ylh)]
        elif kind == "part":
            line_ = [(xl, ylh - hh * 0.05), (x - hw * 0.15, ylh + hh * 0.06), (x, ylh + hh * 0.2), (x + hw * 0.15, ylh + hh * 0.06),
                     (xr, ylh - hh * 0.05)]
        elif SWEEP_SOFT:     # opt-in (Shorts): hairline stays above the eyes at big close-up sizes
            line_ = [(xl, ylh + hh * 0.04), (x - hw * 0.3, ylh + hh * 0.12), (x + hw * 0.1, ylh + hh * 0.16), (xr, ylh + hh * 0.08)]
        else:
            line_ = [(xl, ylh - hh * 0.1), (x - hw * 0.3, ylh + hh * 0.08), (x + hw * 0.1, ylh + hh * 0.16), (xr, ylh + hh * 0.05)]
        col = rgb("#F2C14E") if st == "cap" else hair
        if SWEEP_SOFT:       # Shorts: hairline continues from the cap's last point (the old order crossed itself)
            p.poly(top + line_, col)
        else:
            p.poly(top + line_[::-1] if top[0][0] > top[-1][0] else top + line_, col)
        if st == "cap":
            p.rrect(x - hw * 0.56, ylh - hh * 0.02, x + hw * 0.56, ylh + hh * 0.06, 0.01, rgb("#D9A52E"))
    if st == "curly":
        for i in range(8):
            a = math.pi * (0.08 + 0.84 * i / 7)
            p.ell(x + math.cos(a) * hw * 0.42, y + hh * 0.3 + math.sin(a) * hh * 0.16, hw * 0.15, hw * 0.13, hair,
                  ow=OW // 2)
    if st == "bald":
        for s in (-1, 1):
            p.ell(x + s * hw * 0.47, y + hh * 0.12, hw * 0.08, hh * 0.15, hair, ow=OW // 2)
    if b.get("beard"):
        p.poly([(x - hw * 0.5, y - hh * 0.05), (x - hw * 0.34, y - hh * 0.44), (x, y - hh * 0.53), (x + hw * 0.34, y - hh * 0.44),
                (x + hw * 0.5, y - hh * 0.05), (x + hw * 0.25, y - hh * 0.25), (x - hw * 0.25, y - hh * 0.25)],
               rgb(b["beard"]), ow=OW // 2)
    face(p, b, x, y, hw, hh, expr, mouth, blink)


def face(p, b, x, y, hw, hh, expr, mouth, blink):
    ink = INK
    ex, ey = hw * 0.2, y + hh * 0.02
    erx, ery = hw * 0.105, hh * 0.105
    if expr in ("shock", "scared"):
        erx, ery = erx * 1.15, ery * 1.2
    closed = blink or expr in ("pain",)
    for s in (-1, 1):
        cx = x + s * ex
        if closed:
            if expr == "pain":
                p.line([(cx - s * erx, ey + ery * 0.5), (cx + s * erx * 0.6, ey), (cx - s * erx, ey - ery * 0.5)], 0.008, ink)
            else:
                p.arc(cx, ey, erx, ery * 0.5, 0, 180, 0.008, ink)
            continue
        p.ell(cx, ey, erx, ery, rgb("#FFFFFF"), ow=OW // 2)
        ir = erx * (0.45 if expr in ("shock", "scared") else 0.62)
        p.ell(cx, ey - ery * 0.08, ir, ir * 1.08, rgb("#2A1E1A"), ow=0)
        p.ell(cx + ir * 0.35, ey + ery * 0.2, ir * 0.3, ir * 0.3, rgb("#FFFFFF"), ow=0)
        if expr in ("tired", "smirk", "angry"):
            lid = {"tired": 0.25, "smirk": 0.1, "angry": 0.15}[expr]
            p.d.rectangle([*p.P(cx - erx * 1.2, ey + ery * 1.25), *p.P(cx + erx * 1.2, ey + ery * lid)], fill=rgb(b["skin"]))
            p.line([(cx - erx * 1.05, ey + ery * lid), (cx + erx * 1.05, ey + ery * lid)], 0.008, ink)
        if expr in ("cry", "sad") and expr == "cry":
            p.line([(cx - s * erx * 0.2, ey - ery * 0.9), (cx - s * erx * 0.3, y - hh * 0.38)], 0.02, rgb("#7CC4F2"))
        if b.get("bags"):
            p.arc(cx, ey - ery * 0.9, erx * 0.8, ery * 0.35, 20, 160, 0.004, shade(rgb(b["skin"]), 0.7))
    # brows
    bw = 0.013 * b["brows"]
    by = ey + ery * 1.55
    tilt = {"angry": -1.0, "sad": 0.9, "cry": 1.0, "worried": 0.8, "scared": 0.8, "shock": 0.0, "confused": 0.0,
            "tired": 0.3, "smirk": -0.4, "pain": -0.6}.get(expr, 0.0)
    lift = 0.35 if expr in ("shock", "scared") else 0.0
    for s in (-1, 1):
        cx = x + s * ex
        inner = by + ery * (lift + tilt * 0.45)
        outer = by + ery * (lift - tilt * 0.2)
        if expr == "confused" and s == 1:
            inner += ery * 0.5
            outer += ery * 0.6
        p.line([(cx - s * erx * 0.2 - s * 0.0, inner), (cx + s * erx * 1.1, outer)], bw, rgb(b["hair"]) if b["style"] != "bald" else ink)
    if b.get("scar"):
        p.line([(x + ex + erx * 0.2, by + ery * 0.6), (x + ex + erx * 0.5, by - ery * 0.3)], 0.006, rgb("#F4D8C4"))
    if b.get("glasses"):
        for s in (-1, 1):
            cx = x + s * ex
            if b["glasses"] == "round":
                p.arc(cx, ey, erx * 1.6, ery * 1.55, 0, 360, 0.008, ink)
            else:
                a, c = p.P(cx - erx * 1.6, ey + ery * 1.2), p.P(cx + erx * 1.6, ey - ery * 1.2)
                p.d.rectangle([*a, *c], outline=ink, width=int(0.008 * p.s))
        p.line([(x - ex + erx * 1.55, ey + ery * 0.3), (x + ex - erx * 1.55, ey + ery * 0.3)], 0.008, ink)
    # nose
    p.arc(x, y - hh * 0.12, hw * 0.04, hh * 0.04, 200, 340, 0.007, shade(rgb(b["skin"]), 0.6))
    # cheeks
    if expr in ("happy", "cry") or b["style"] == "pigtails":
        for s in (-1, 1):
            p.ell(x + s * hw * 0.3, y - hh * 0.16, hw * 0.07, hh * 0.035, rgb("#F08A8A", 120), ow=0)
    if expr in ("worried", "scared"):
        p.ell(x + hw * 0.47, y + hh * 0.25, hw * 0.04, hh * 0.06, rgb("#9FD4F5"), ow=OW // 3)
    if b.get("mustache"):
        p.ell(x, y - hh * 0.22, hw * 0.16, hh * 0.04, rgb(b["hair"]), ow=OW // 3)
    # mouth
    my = y - hh * 0.27
    mw = hw * 0.13
    red, tongue = rgb("#6B1F2E"), rgb("#E0727F")
    if mouth > 0:
        mh = hh * (0.035 + 0.07 * mouth)
        if expr in ("happy",):
            p.d.chord([*p.P(x - mw * 1.2, my + mh * 0.3), *p.P(x + mw * 1.2, my - mh * 1.4)], 0, 180, fill=red, outline=ink,
                      width=OW // 2)
        else:
            p.ell(x, my, mw * (0.8 + 0.2 * mouth), mh, red, ow=OW // 2)
            p.ell(x, my - mh * 0.45, mw * 0.5, mh * 0.35, tongue, ow=0)
        return
    if expr in ("happy",):
        p.arc(x, my + hh * 0.03, mw * 1.3, hh * 0.06, 20, 160, 0.009, ink)
    elif expr in ("sad", "cry", "worried", "tired"):
        p.arc(x, my - hh * 0.04, mw, hh * 0.04, 200, 340, 0.009, ink)
    elif expr in ("shock", "scared"):
        p.ell(x, my - hh * 0.01, mw * 0.55, hh * 0.05, red, ow=OW // 2)
    elif expr == "smirk":
        p.line([(x - mw, my), (x + mw * 0.6, my + hh * 0.005), (x + mw * 1.1, my + hh * 0.03)], 0.009, ink)
    elif expr == "angry":
        p.line([(x - mw, my - hh * 0.01), (x + mw, my - hh * 0.01)], 0.011, ink)
    elif expr == "confused":
        p.line([(x - mw, my - hh * 0.01), (x + mw, my + hh * 0.02)], 0.009, ink)
    elif expr == "pain":
        p.rrect(x - mw, my - hh * 0.03, x + mw, my + hh * 0.02, 0.005, rgb("#FFFFFF"), ow=OW // 2)
    else:
        p.arc(x, my + hh * 0.01, mw, hh * 0.02, 20, 160, 0.008, ink)


@functools.lru_cache(maxsize=512)
def sprite(name, pose="idle", expr="neutral", mouth=0, blink=False):
    im = draw_char(name, pose, expr, mouth, blink)
    return im.resize((im.width // SS, im.height // SS), Image.LANCZOS)


if __name__ == "__main__":
    import sys
    out = sys.argv[1]
    names = list(CAST)
    exprs = ["neutral", "happy", "sad", "angry", "shock", "worried", "cry", "tired"]
    tiles = [sprite(n, ["idle", "phone", "shock", "draw", "wave", "hold", "point", "idle"][i], exprs[i], 0)
             for i, n in enumerate(names)]
    W = sum(t.width for t in tiles)
    Hh = max(t.height for t in tiles)
    sheet = Image.new("RGB", (W, Hh), (150, 160, 175))
    x = 0
    for t in tiles:
        sheet.paste(t, (x, Hh - t.height), t)
        x += t.width
    sheet = sheet.resize((W // 2, Hh // 2))
    sheet.save(out)
    print(sheet.size)
