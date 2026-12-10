"""Card graphics and screen inserts drawn on the actor layer (they animate): fact-card panel, icons, calendar,
phone alert, choice cards, character card, red X, timer. Text inside cards is painted with props.ctext.
Layout keeps all text above y = 918 (captions zone below)."""
import math

from anim import ease_out, clamp
from gfx import Light
from props import ctext
from rig import person

L_CARD = Light(key_dir=(-0.5, -0.85), key_col="#FFF0D0", shadow_col="#5A4A3A", rim_dir=(0.7, -0.4), rim_col="#FFFFFF",
               rim_k=0.25)
PARCH = "#EADBB8"
INK = "#2A1E1A"


def slide(t, t0=0.0, dur=0.35):
    """0 -> 1 ease-out slide-in progress."""
    return ease_out((t - t0) / dur)


def panel(cv, x0, y0, x1, y1, col=PARCH, r=22, shadow=True):
    if shadow:
        cv.soft([("rrect", x0 + 14, y0 + 20, x1 + 14, y1 + 20, r)], "#000000", blur=16, alpha=0.55)
    cv.paint([("rrect", x0, y0, x1, y1, r)], col, L_CARD, outline=6, tex=0.1, rim=0, size_hint=300)
    cv.paint([("rrect", x0 + 16, y0 + 16, x1 - 16, y1 - 16, r - 8), ("rrect", x0 + 22, y0 + 22, x1 - 22, y1 - 22,
                                                                     r - 10, "sub")], "#B89E6E", None, outline=0,
             flat=True)


def person_icon(cv, x, y, s=1.0, col="#2F6FD0"):
    cv.paint([("ellipse", x, y - 62 * s, 22 * s, 22 * s), ("rrect", x - 30 * s, y - 36 * s, x + 30 * s, y + 30 * s,
                                                            18 * s)], col, L_CARD, outline=4 * s)
    cv.paint([("ellipse", x, y - 66 * s, 10 * s, 6 * s)], "#FFFFFF", None, outline=0, flat=True, alpha=0.35)


def jug(cv, x, y, s=1.0, label="3.8 L", fill=1.0):
    """Water jug icon: bottom-centre (x, y)."""
    body = [("rrect", x - 46 * s, y - 150 * s, x + 46 * s, y, 18 * s), ("rrect", x - 18 * s, y - 182 * s, x + 18 * s,
                                                                          y - 140 * s, 6 * s)]
    cv.paint(body, "#CFE8FF", L_CARD, outline=5 * s, alpha=0.95)
    if fill > 0:
        top = y - 8 * s - 130 * s * fill
        cv.paint([("rrect", x - 38 * s, top, x + 38 * s, y - 8 * s, 12 * s)], "#3FA9F5", L_CARD, outline=0)
        cv.flat([("line", [(x - 30 * s, top + 8 * s), (x + 30 * s, top + 8 * s)], 3 * s)], "#9FDBFF")
    cv.paint([("rrect", x - 22 * s, y - 194 * s, x + 22 * s, y - 176 * s, 5 * s)], "#2F6FD0", L_CARD, outline=4 * s)
    cv.paint([("ellipse", x + 58 * s, y - 100 * s, 22 * s, 34 * s), ("ellipse", x + 58 * s, y - 100 * s, 12 * s,
                                                                      22 * s, "sub")], "#CFE8FF", L_CARD, outline=4 * s)
    if label:
        ctext(cv, label, x, y + 34 * s, 40 * s, INK)


def red_x(cv, x, y, s=1.0, k=1.0):
    """Big red X, k = draw-on progress 0..1."""
    a = 120 * s
    k1, k2 = clamp(k * 2), clamp(k * 2 - 1)
    if k1 > 0:
        cv.paint([("line", [(x - a, y - a), (x - a + 2 * a * k1, y - a + 2 * a * k1)], 30 * s)], "#E0242C", None,
                 outline=6 * s, flat=True)
    if k2 > 0:
        cv.paint([("line", [(x + a, y - a), (x + a - 2 * a * k2, y - a + 2 * a * k2)], 30 * s)], "#E0242C", None,
                 outline=6 * s, flat=True)


def calendar(cv, x0, y0, t, lit, total=30, cell=86, cols=10, lit_col="#3FA9F5", text=None, stagger=0.03):
    """Grid of day squares, `lit` coloured, the rest greyed; squares pop in one after another."""
    for i in range(total):
        k = ease_out((t - i * stagger) / 0.2)
        if k <= 0:
            continue
        cx = x0 + (i % cols) * (cell + 10) + cell / 2
        cy = y0 + (i // cols) * (cell + 10) + cell / 2
        r = cell / 2 * k
        on = i < lit
        cv.paint([("rrect", cx - r, cy - r, cx + r, cy + r, 10 * k)], lit_col if on else "#5A5A66", L_CARD,
                 outline=4, alpha=1.0 if on else 0.8)
        if k > 0.9:
            ctext(cv, str(i + 1), cx, cy - (12 if text else 0), 30, "#FFFFFF" if on else "#9A9AA6", kind="xbold")
            if text and on:
                ctext(cv, text, cx, cy + 22, 15, "#FFFFFF", kind="xbold")


def phone(cv, cx, cy, s, lines, t=1.0, header="EMERGENCY ALERT", glow=True, size=25, step=0.25, gap=46):
    """Phone in portrait with an alert banner; lines appear one by one."""
    w, h = 300 * s, 600 * s
    if glow:
        cv.soft([("rrect", cx - w * 0.7, cy - h * 0.6, cx + w * 0.7, cy + h * 0.6, 60 * s)], "#9FC8FF", blur=40 * s,
                alpha=0.35, add=True)
    cv.paint([("rrect", cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 44 * s)], "#1E2230", L_CARD, outline=6 * s)
    cv.paint([("rrect", cx - w / 2 + 14 * s, cy - h / 2 + 14 * s, cx + w / 2 - 14 * s, cy + h / 2 - 14 * s, 32 * s)],
             "#26324E", None, outline=0, flat=True)
    cv.flat([("rrect", cx - 40 * s, cy - h / 2 + 24 * s, cx + 40 * s, cy - h / 2 + 38 * s, 7 * s)], "#0E1018")
    k = ease_out(t / 0.3)
    by = cy - h / 2 + 70 * s + (1 - k) * -60 * s
    bh = 120 * s + gap * s * len(lines)
    cv.paint([("rrect", cx - w / 2 + 26 * s, by, cx + w / 2 - 26 * s, by + bh, 20 * s)], "#F4F1EA", None,
             outline=3 * s, flat=True, alpha=k)
    if k > 0.6:
        cv.paint([("rrect", cx - w / 2 + 26 * s, by, cx + w / 2 - 26 * s, by + 56 * s, 20 * s)], "#D7263D", None,
                 outline=0, flat=True)
        ctext(cv, header, cx, by + 28 * s, 22 * s, "#FFFFFF", kind="black")
        for i, ln in enumerate(lines):
            if t > 0.35 + i * step:
                ctext(cv, ln, cx, by + 92 * s + i * gap * s, size * s, INK, kind="black")


def choice_cards(cv, t, a_text, b_text, ill_a=None, ill_b=None, chosen=None, hold_from=None):
    """Two 760x420 option cards slide in from left and right. ill_x(cv, cx, cy): small illustration.
    chosen = 'A'/'B' flashes that card (used at the start of the next scene)."""
    for side, txt, ill, x0, d in (("A", a_text, ill_a, 140, -1), ("B", b_text, ill_b, 1020, 1)):
        k = slide(t, 0.0 if side == "A" else 0.15, 0.4)
        off = (1 - k) * 1100 * d
        x0 += off
        y0 = 250
        flash = chosen == side and int(t * 8) % 2 == 0
        col = "#FFF6DC" if flash else "#F2E6C8"
        cv.soft([("rrect", x0 + 16, y0 + 22, x0 + 776, y0 + 442, 30)], "#000000", blur=18, alpha=0.6)
        cv.paint([("rrect", x0, y0, x0 + 760, y0 + 420, 30)], col, L_CARD, outline=7, tex=0.08, rim=0, size_hint=300)
        acc = "#2F6FD0" if side == "A" else "#D7263D"
        cv.paint([("ellipse", x0 + 80, y0 + 80, 52, 52)], acc, L_CARD, outline=6)
        ctext(cv, side, x0 + 80, y0 + 80, 64, "#FFFFFF")
        if ill:
            ill(cv, x0 + 470, y0 + 150)
        words = txt.split(": ", 1)[-1]
        size = 54 if len(words) < 16 else 44 if len(words) < 22 else 38
        ctext(cv, words, x0 + 380, y0 + 340, size, INK)
        if chosen == side:
            cv.paint([("rrect", x0 - 8, y0 - 8, x0 + 768, y0 + 428, 34), ("rrect", x0 + 4, y0 + 4, x0 + 756, y0 + 416,
                                                                           28, "sub")], "#FFD24A", None, outline=0,
                     flat=True)


def clock_tick(cv, x, y, t, s=1.0):
    """Small stopwatch whose hand ticks once per second (choice-scene timer)."""
    cv.paint([("ellipse", x, y, 46 * s, 46 * s)], "#F4F1EA", L_CARD, outline=6 * s)
    cv.paint([("rrect", x - 10 * s, y - 64 * s, x + 10 * s, y - 46 * s, 4 * s)], "#5A5A66", L_CARD, outline=4 * s)
    a = math.radians(math.floor(t) * 30)
    cv.flat([("line", [(x, y), (x + math.sin(a) * 34 * s, y - math.cos(a) * 34 * s)], 6 * s)], "#D7263D")
    cv.flat([("ellipse", x, y, 7 * s, 7 * s)], INK)


def char_card(cv, t, who, name, lines, L, x0=1080, y0=230, expr="neutral", portrait_kw=None):
    """Character card: portrait (head and shoulders) + name + info lines, sliding in from the right."""
    k = slide(t, 0, 0.4)
    x0 += (1 - k) * 1000
    w, h = 700, 520
    panel(cv, x0, y0, x0 + w, y0 + h, col="#F2E6C8")
    cv.paint([("rrect", x0 + 40, y0 + 40, x0 + 300, y0 + 380, 18)], "#3A4A6A", None, outline=5, flat=True)
    from anim import sprite
    pk = portrait_kw or {}

    def draw(c):
        c.soft([("ellipse", 130, 120, 150, 150)], "#6A8AC0", blur=30, alpha=0.6, add=True)
        person(c, L, 130, 400, 1.3, who, expr=expr, shadow=False, pose=dict(armL=(-14, -6), armR=(14, 6)), **pk)
    spr = sprite(f"portrait_{who}_{expr}_{sorted(pk.items())}", draw, 252, 332, (0, 0))
    cv.blit(spr, x0 + 44, y0 + 44)
    ctext(cv, name, x0 + 330, y0 + 90, 44 if len(name) > 7 else 56, INK, anchor="lm")
    for i, ln in enumerate(lines):
        if t > 0.3 + i * 0.2:
            ctext(cv, ln, x0 + 340, y0 + 170 + i * 64, 40, "#7A2A1E" if i == 0 else INK, kind="xbold", anchor="lm")
