"""Overlay graphics drawn after the lit scene: HUD (day counter + WATER/FOOD/BARRICADE meters), big on-screen
text, the REAL stamp. Drawn on a 2x RGBA layer and downsampled, so edges stay clean at 1080p.

Layout rules (brief section 5/6, museum overrides): day counter top-left (60, 50); meters top-right x 1480-1860,
y 50-200, 340x28 px bars with 14 px gaps; nothing in the bottom 15% (y > 918) of the frame.
"""
import math

from PIL import Image, ImageDraw, ImageFilter

from gfx import font

S = 2
INK = (0x1B, 0x14, 0x20)
METERS = (("water", "WATER", (0x3F, 0xA9, 0xF5)), ("food", "FOOD", (0xF2, 0xC2, 0x30)),
          ("barricade", "BARRICADE", (0x9A, 0xA6, 0xB8)))
LOW = (0xE5, 0x38, 0x3B)
SAFE_BOTTOM = 918


class Overlay:
    def __init__(self, W=1920, H=1080):
        self.W, self.H = W, H
        self.im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    # ---------------------------------------------------------------- text
    def text(self, txt, x, y, size, fill=(255, 255, 255), stroke=6, anchor="mt", kind="black", shadow=True):
        f = font(kind, size * S)
        bb = self.d.textbbox((x * S, y * S), txt, font=f, anchor=anchor, stroke_width=int(stroke * S))
        assert bb[3] / S <= SAFE_BOTTOM, f"text '{txt}' enters the caption zone"
        if shadow:
            sh = Image.new("RGBA", self.im.size, (0, 0, 0, 0))
            ImageDraw.Draw(sh).text((x * S + 5 * S, y * S + 7 * S), txt, font=f, anchor=anchor, fill=(0, 0, 0, 150),
                                    stroke_width=int(stroke * S), stroke_fill=(0, 0, 0, 150))
            self.im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6 * S)))
        self.d.text((x * S, y * S), txt, font=f, anchor=anchor, fill=fill + (255,), stroke_width=int(stroke * S),
                    stroke_fill=INK + (255,))
        return [v / S for v in bb]

    # ---------------------------------------------------------------- icons
    def _icon(self, key, cx, cy, col, r=19):
        d, s = self.d, S
        P = lambda pts: [(cx * s + x * s, cy * s + y * s) for x, y in pts]  # noqa
        ow = int(3 * s)
        if key == "water":   # drop
            pts = [(0, -r)] + [(math.sin(a) * r * 0.72, r * 0.28 - math.cos(a) * r * 0.72)
                               for a in [math.radians(t) for t in range(-140, 141, 10)]]
            d.polygon(P(pts), fill=col + (255,), outline=INK + (255,), width=ow)
            d.ellipse([(cx - 6) * s, (cy + 0) * s, (cx - 1) * s, (cy + 8) * s], fill=(255, 255, 255, 200))
        elif key == "food":  # tin can with label
            d.rounded_rectangle([(cx - 12) * s, (cy - 15) * s, (cx + 12) * s, (cy + 15) * s], radius=4 * s,
                                fill=col + (255,), outline=INK + (255,), width=ow)
            d.rectangle([(cx - 10) * s, (cy - 4) * s, (cx + 10) * s, (cy + 5) * s], fill=(0xC0, 0x3A, 0x2A, 255))
            d.ellipse([(cx - 12) * s, (cy - 19) * s, (cx + 12) * s, (cy - 11) * s], fill=(0xFF, 0xE0, 0x80, 255),
                      outline=INK + (255,), width=ow)
        else:                # crossed planks with nails
            for a in (-35, 35):
                ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
                w, h = 19, 5.5
                pts = [(-w * ca + h * sa, -w * sa - h * ca), (w * ca + h * sa, w * sa - h * ca),
                       (w * ca - h * sa, w * sa + h * ca), (-w * ca - h * sa, -w * sa + h * ca)]
                d.polygon(P(pts), fill=col + (255,), outline=INK + (255,), width=ow)
            d.ellipse([(cx - 3) * s, (cy - 3) * s, (cx + 3) * s, (cy + 3) * s], fill=INK + (255,))

    # ---------------------------------------------------------------- HUD
    def hud(self, day, values, pulse=0.6):
        if day is not None:
            self.text(f"DAY {day}", 60, 50, 64, anchor="lt", stroke=6)
        if not values:
            return
        d = self.d
        x0, x1, bw, bh, gap, y = 1520, 1860, 340, 28, 14, 58
        x0 = x1 - bw
        # backing plate
        plate = Image.new("RGBA", self.im.size, (0, 0, 0, 0))
        ImageDraw.Draw(plate).rounded_rectangle([(x0 - 64) * S, (y - 16) * S, (x1 + 16) * S,
                                                 (y + 3 * bh + 2 * gap + 16) * S], radius=16 * S, fill=(12, 10, 20, 120))
        self.im.alpha_composite(plate.filter(ImageFilter.GaussianBlur(2 * S)))
        for i, (key, label, col) in enumerate(METERS):
            v = max(0, min(100, values.get(key, 0)))
            low = v < 10
            c = LOW if low else col
            by = y + i * (bh + gap)
            self._icon(key, x0 - 32, by + bh / 2, c)
            if low:   # heart-rate pulse glow (frame shows pulse phase)
                g = Image.new("RGBA", self.im.size, (0, 0, 0, 0))
                ImageDraw.Draw(g).rounded_rectangle([(x0 - 6) * S, (by - 6) * S, (x1 + 6) * S, (by + bh + 6) * S],
                                                    radius=12 * S, fill=LOW + (int(200 * pulse),))
                self.im.alpha_composite(g.filter(ImageFilter.GaussianBlur(9 * S)))
            d.rounded_rectangle([x0 * S, by * S, x1 * S, (by + bh) * S], radius=9 * S, fill=(26, 22, 34, 235),
                                outline=INK + (255,), width=int(4 * S))
            fw = max(0, (bw - 8) * v / 100)
            if fw > 2:
                d.rounded_rectangle([(x0 + 4) * S, (by + 4) * S, (x0 + 4 + fw) * S, (by + bh - 4) * S],
                                    radius=6 * S, fill=c + (255,))
                hl = tuple(min(255, int(ch * 0.6 + 255 * 0.4)) for ch in c)
                d.rounded_rectangle([(x0 + 8) * S, (by + 6) * S, (x0 + max(10, fw - 2)) * S, (by + 11) * S],
                                    radius=3 * S, fill=hl + (200,))
            f = font("xbold", 17 * S)
            d.text(((x0 + 12) * S, (by + bh / 2 + 1) * S), label, font=f, anchor="lm", fill=(255, 255, 255, 255),
                   stroke_width=int(3 * S), stroke_fill=INK + (255,))
            d.text(((x1 - 10) * S, (by + bh / 2 + 1) * S), f"{v}%", font=f, anchor="rm", fill=(255, 255, 255, 255),
                   stroke_width=int(3 * S), stroke_fill=INK + (255,))

    # ---------------------------------------------------------------- REAL stamp
    def stamp(self, cx, cy, word="REAL", col=(0xE0, 0x24, 0x2C), angle=-12, scale=1.0):
        f = font("black", 84 * scale * S)
        tmp = Image.new("RGBA", (int(420 * scale * S), int(190 * scale * S)), (0, 0, 0, 0))
        td = ImageDraw.Draw(tmp)
        w, h = tmp.size
        td.rounded_rectangle([10 * S, 10 * S, w - 10 * S, h - 10 * S], radius=14 * S, outline=col + (255,),
                             width=int(11 * scale * S))
        td.rounded_rectangle([26 * S, 26 * S, w - 26 * S, h - 26 * S], radius=8 * S, outline=col + (255,),
                             width=int(4 * scale * S))
        td.text((w / 2, h / 2 + 4 * S), word, font=f, anchor="mm", fill=col + (255,))
        # rubber-stamp ink wear: knock random holes out of the alpha
        import numpy as np
        a = np.asarray(tmp, np.uint8).copy()
        rng = np.random.default_rng(7)
        holes = rng.random(a.shape[:2]) < 0.07
        a[..., 3] = np.where(holes, (a[..., 3] * 0.25).astype(np.uint8), a[..., 3])
        tmp = Image.fromarray(a).rotate(angle, resample=Image.BICUBIC, expand=True)
        assert cy + tmp.size[1] / S / 2 <= SAFE_BOTTOM
        self.im.alpha_composite(tmp, (int(cx * S - tmp.size[0] / 2), int(cy * S - tmp.size[1] / 2)))

    def onto(self, img):
        lay = self.im.resize((self.W, self.H), Image.LANCZOS)
        out = img.convert("RGBA")
        out.alpha_composite(lay)
        return out.convert("RGB")
