"""2D 'not flat' vector-ish renderer on numpy + Pillow (no extra installs).

Everything is drawn at S x supersampling in 1080p coordinates and downsampled at the end.
Every painted shape gets: dark outline, 3-tone cel shading (shadow / base / highlight) from the scene's key
light, a coloured rim light from the back light, optional texture, all composited in float RGB.
"""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_DIR = "/usr/share/fonts/opentype/inter/"
FONTS = {"black": "InterDisplay-Black.otf", "xbold": "InterDisplay-ExtraBold.otf", "bold": "InterDisplay-Bold.otf",
         "semi": "Inter-SemiBold.otf"}
OUTLINE = (0x1B, 0x14, 0x20)


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def C(c):
    """Colour to float 0..1 array."""
    if isinstance(c, str):
        c = hexc(c)
    return np.array(c[:3], np.float32) / 255.0


def mix(a, b, t):
    return C(a) * (1 - t) + C(b) * t


def font(kind, size):
    return ImageFont.truetype(FONT_DIR + FONTS[kind], int(size))


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


class Light:
    def __init__(self, key_dir=(-0.6, -0.8), key_col="#FFD7A0", shadow_col="#2E3F78", rim_dir=(0.8, -0.3),
                 rim_col="#7FD3FF", rim_k=0.9):
        k = np.array(key_dir, np.float32)
        self.key = k / (np.linalg.norm(k) + 1e-6)
        r = np.array(rim_dir, np.float32)
        self.rim = r / (np.linalg.norm(r) + 1e-6)
        self.key_col, self.shadow_col, self.rim_col, self.rim_k = key_col, shadow_col, rim_col, rim_k


class Canvas:
    def __init__(self, W=1920, H=1080, S=2, seed=1, transparent=False):
        """transparent=True: an actor layer. img is then premultiplied colour and self.alpha tracks coverage."""
        self.W, self.H, self.S = W, H, S
        self.img = np.zeros((H * S, W * S, 3), np.float32)
        self.alpha = np.zeros((H * S, W * S), np.float32) if transparent else None
        self.rnd = random.Random(seed)

    # ---------------------------------------------------------------- masks
    def _mask(self, prims, pad=40):
        S = self.S
        xs, ys = [], []
        for p in prims:
            k = p[0]
            if k == "ellipse":
                _, cx, cy, rx, ry = p[:5]
                xs += [cx - rx, cx + rx]
                ys += [cy - ry, cy + ry]
            elif k in ("poly", "line"):
                for (x, y) in p[1]:
                    xs.append(x)
                    ys.append(y)
            elif k == "capsule":
                _, a, b, r0, r1 = p[:5]
                rm = max(r0, r1)
                xs += [a[0] - rm, a[0] + rm, b[0] - rm, b[0] + rm]
                ys += [a[1] - rm, a[1] + rm, b[1] - rm, b[1] + rm]
            elif k == "rrect":
                _, x0, y0, x1, y1, r = p[:6]
                xs += [x0, x1]
                ys += [y0, y1]
        x0 = int(max(0, (min(xs) - pad) * S))
        y0 = int(max(0, (min(ys) - pad) * S))
        x1 = int(min(self.W * S, (max(xs) + pad) * S))
        y1 = int(min(self.H * S, (max(ys) + pad) * S))
        if x1 <= x0 + 2 or y1 <= y0 + 2:
            return None, None
        m = Image.new("L", (x1 - x0, y1 - y0), 0)
        d = ImageDraw.Draw(m)
        T = lambda x, y: (x * S - x0, y * S - y0)  # noqa
        for p in prims:
            k = p[0]
            val = p[-1] if (len(p) > 0 and p[-1] in ("sub",)) else None
            fill = 0 if val == "sub" else 255
            if k == "ellipse":
                _, cx, cy, rx, ry = p[:5]
                d.ellipse([T(cx - rx, cy - ry), T(cx + rx, cy + ry)], fill=fill)
            elif k == "poly":
                d.polygon([T(x, y) for x, y in p[1]], fill=fill)
            elif k == "line":
                d.line([T(x, y) for x, y in p[1]], fill=fill, width=max(1, int(p[2] * S)), joint="curve")
            elif k == "capsule":
                _, a, b, r0, r1 = p[:5]
                ax, ay = a
                bx, by = b
                dx, dy = bx - ax, by - ay
                L = math.hypot(dx, dy) or 1e-3
                nx, ny = -dy / L, dx / L
                d.polygon([T(ax + nx * r0, ay + ny * r0), T(bx + nx * r1, by + ny * r1),
                           T(bx - nx * r1, by - ny * r1), T(ax - nx * r0, ay - ny * r0)], fill=fill)
                d.ellipse([T(ax - r0, ay - r0), T(ax + r0, ay + r0)], fill=fill)
                d.ellipse([T(bx - r1, by - r1), T(bx + r1, by + r1)], fill=fill)
            elif k == "rrect":
                _, x0_, y0_, x1_, y1_, r = p[:6]
                d.rounded_rectangle([T(x0_, y0_), T(x1_, y1_)], radius=r * S, fill=fill)
        return np.asarray(m, np.float32) / 255.0, (x0, y0, x1, y1)

    def _dilate(self, m, r):
        """Round dilation by r px: small radii use an exact max filter, large ones blur + threshold (O(n))."""
        if r <= 4:
            om = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(int(r) * 2 + 1))
            return np.asarray(om, np.float32) / 255.0
        b = self._blur(m, r * 0.5)
        return smooth(0.012, 0.045, b)

    def _blur(self, a, r):
        if r <= 0:
            return a
        im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
        return np.asarray(im.filter(ImageFilter.GaussianBlur(float(r))), np.float32) / 255.0

    @staticmethod
    def _shift(a, dx, dy):
        dx, dy = int(round(dx)), int(round(dy))
        out = np.zeros_like(a)
        h, w = a.shape
        if abs(dx) >= w or abs(dy) >= h:
            return out
        xs0, xs1 = max(0, dx), min(w, w + dx)
        ys0, ys1 = max(0, dy), min(h, h + dy)
        out[ys0:ys1, xs0:xs1] = a[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
        return out

    def _comp(self, bb, alpha, color):
        x0, y0, x1, y1 = bb
        reg = self.img[y0:y1, x0:x1]
        a = alpha[..., None]
        if color.ndim == 1:
            reg[:] = reg * (1 - a) + color[None, None, :] * a
        else:
            reg[:] = reg * (1 - a) + color * a
        if self.alpha is not None:
            ar = self.alpha[y0:y1, x0:x1]
            ar[:] = ar * (1 - alpha) + alpha

    # ---------------------------------------------------------------- paint
    def paint(self, prims, base, light=None, outline=5.0, shade=1.0, rim=1.0, alpha=1.0, flat=False,
              outline_col=OUTLINE, tex=0.0, size_hint=None, glow=None):
        """Paint a union of primitives as one shaded, outlined, rim-lit shape."""
        S = self.S
        m, bb = self._mask(prims, pad=int(outline * 2 + 30))
        if m is None:
            return
        if outline > 0:
            om = self._dilate(m, outline * S)
            self._comp(bb, om * alpha, C(outline_col))
        base_c = C(base)
        if flat or light is None:
            col = base_c
            self._comp(bb, m * alpha, col)
            return m, bb
        # size-aware shading band
        h, w = m.shape
        sz = size_hint or (min(np.count_nonzero(m.sum(1) > 0), np.count_nonzero(m.sum(0) > 0)) / S)
        R = max(2.0, sz * 0.22) * S
        # the shading field is low-frequency: compute it on a reduced mask when the band is wide
        f = int(max(1, min(8, R // 6)))
        if f > 1:
            ms = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).reduce(f), np.float32) / 255.0
        else:
            ms = m
        Rf = R / f
        b = self._blur(ms, Rf * 0.6)
        kx, ky = light.key
        d = Rf * 0.9
        t = self._shift(b, -kx * d, -ky * d) - self._shift(b, kx * d, ky * d)   # >0 on the lit side
        if f > 1:
            ti = Image.fromarray(np.clip(t * 127.5 + 127.5, 0, 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)
            t = (np.asarray(ti, np.float32) - 127.5) / 127.5
        hi_t = smooth(0.13, 0.27, t) * shade
        sh_t = smooth(0.11, 0.26, -t) * shade
        sh_col = base_c * 0.72 * 0.72 + C(light.shadow_col) * 0.28 * 0.8
        hi_col = np.clip(base_c * 0.75 + C(light.key_col) * 0.35 + 0.06, 0, 1)
        col = base_c[None, None, :] * np.ones((h, w, 1), np.float32)
        col = col * (1 - sh_t[..., None]) + sh_col * sh_t[..., None]
        col = col * (1 - hi_t[..., None] * 0.85) + hi_col * hi_t[..., None] * 0.85
        if rim > 0:
            rx, ry = light.rim
            rr = max(1.2, sz * 0.035) * S
            br = self._blur(m, rr * 0.5)
            edge = np.clip(br - self._shift(br, -rx * rr * 1.4, -ry * rr * 1.4), 0, 1)
            rim_t = smooth(0.18, 0.6, edge) * rim * light.rim_k * 0.85
            col = col * (1 - rim_t[..., None]) + C(light.rim_col) * rim_t[..., None]
        if tex > 0:
            n = np.random.default_rng(len(prims) * 7 + h).normal(0, 1, (h // 4 + 1, w // 4 + 1)).astype(np.float32)
            n = np.asarray(Image.fromarray(((n * 0.25 + 0.5).clip(0, 1) * 255).astype(np.uint8)).resize(
                (w, h), Image.BICUBIC), np.float32) / 255.0 - 0.5
            col = col * (1 + n[..., None] * tex)
        self._comp(bb, m * alpha, np.clip(col, 0, 1))
        return m, bb

    def flat(self, prims, color, alpha=1.0):
        m, bb = self._mask(prims, pad=10)
        if m is not None:
            self._comp(bb, m * alpha, C(color))

    def soft(self, prims, color, blur=20, alpha=1.0, add=False):
        """Soft shape (glow, haze, cast shadow). add=True adds light instead of covering."""
        m, bb = self._mask(prims, pad=int(blur * 3 + 20))
        if m is None:
            return
        m = self._blur(m, float(blur * self.S)) * alpha
        x0, y0, x1, y1 = bb
        reg = self.img[y0:y1, x0:x1]
        if add:
            reg += m[..., None] * C(color)[None, None, :]
        else:
            a = m[..., None]
            reg[:] = reg * (1 - a) + C(color)[None, None, :] * a
            if self.alpha is not None:
                ar = self.alpha[y0:y1, x0:x1]
                ar[:] = ar * (1 - m) + m

    # ---------------------------------------------------------------- full-frame passes
    def vgrad(self, stops, y0=0, y1=None):
        y1 = self.H if y1 is None else y1
        S = self.S
        ys = np.linspace(0, 1, int((y1 - y0) * S))
        cols = np.zeros((len(ys), 3), np.float32)
        pos = [p for p, _ in stops]
        for c in range(3):
            cols[:, c] = np.interp(ys, pos, [C(col)[c] for _, col in stops])
        self.img[int(y0 * S):int(y0 * S) + len(ys)] = cols[:, None, :]

    def haze(self, color, amount, y0=0, y1=None):
        y1 = self.H if y1 is None else y1
        S = self.S
        reg = self.img[int(y0 * S):int(y1 * S)]
        reg[:] = reg * (1 - amount) + C(color) * amount

    def lightmap(self, ambient, lights, flicker=0.0):
        """Multiply by ambient + coloured radial lights (warm pools vs cold surround)."""
        S = self.S
        H, W = self.img.shape[:2]
        yy, xx = np.mgrid[0:H:4, 0:W:4].astype(np.float32)
        lm = np.ones((yy.shape[0], yy.shape[1], 3), np.float32) * C(ambient)
        for (x, y, r, col, k) in lights:
            dd = np.sqrt((xx - x * S) ** 2 + (yy - y * S) ** 2) / (r * S)
            f = np.clip(1 - dd, 0, 1) ** 1.6 * k * (1 + flicker)
            lm += f[..., None] * C(col)
        lm = np.asarray(Image.fromarray(np.clip(lm / 2.0 * 255, 0, 255).astype(np.uint8)).resize(
            (W, H), Image.BILINEAR), np.float32) / 255.0 * 2.0
        self.img *= lm

    def bloom(self, threshold=0.75, radius=30, k=0.5):
        lum = self.img.max(axis=2)
        mask = np.clip((lum - threshold) / (1 - threshold + 1e-3), 0, 1)
        src = self.img * mask[..., None]
        small = Image.fromarray(np.clip(src * 255, 0, 255).astype(np.uint8)).resize(
            (self.img.shape[1] // 8, self.img.shape[0] // 8), Image.BILINEAR)
        small = small.filter(ImageFilter.GaussianBlur(radius * self.S / 8))
        big = np.asarray(small.resize((self.img.shape[1], self.img.shape[0]), Image.BILINEAR), np.float32) / 255.0
        self.img += big * k

    def particles(self, kind, n, region, seed=3, size=(1, 3), color="#FFFFFF", alpha=(0.3, 0.8), blur=0.6):
        rnd = random.Random(seed)
        x0, y0, x1, y1 = region
        prims_by_a = []
        lay = Image.new("RGBA", (self.img.shape[1], self.img.shape[0]), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        col = hexc(color) if isinstance(color, str) else color
        S = self.S
        for _ in range(n):
            x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
            s = rnd.uniform(*size)
            a = int(255 * rnd.uniform(*alpha))
            if kind == "ember":
                d.ellipse([(x - s) * S, (y - s) * S, (x + s) * S, (y + s) * S], fill=col + (a,))
            elif kind == "dust":
                d.ellipse([(x - s) * S, (y - s) * S, (x + s) * S, (y + s) * S], fill=col + (a,))
            elif kind == "streak":
                d.line([(x * S, y * S), ((x - s * 2) * S, (y + s * 6) * S)], fill=col + (a,), width=max(1, int(S)))
        lay = lay.filter(ImageFilter.GaussianBlur(blur * S))
        arr = np.asarray(lay, np.float32) / 255.0
        a = arr[..., 3:4]
        self.img = self.img * (1 - a) + arr[..., :3] * a
        if self.alpha is not None:
            self.alpha = self.alpha * (1 - a[..., 0]) + a[..., 0]

    def blit(self, spr, x, y, alpha=1.0):
        """Paste a cached sprite (premultiplied rgb, alpha at canvas scale S) with its anchor at (x, y) frame px."""
        rgb, a, (ax, ay) = spr
        S = self.S
        h, w = a.shape
        x0, y0 = int(round(x * S - ax)), int(round(y * S - ay))
        X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(self.img.shape[1], x0 + w), min(self.img.shape[0], y0 + h)
        if X1 <= X0 or Y1 <= Y0:
            return
        sa = a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] * alpha
        sr = rgb[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] * alpha
        reg = self.img[Y0:Y1, X0:X1]
        reg[:] = reg * (1 - sa[..., None]) + sr
        if self.alpha is not None:
            ar = self.alpha[Y0:Y1, X0:X1]
            ar[:] = ar * (1 - sa) + sa

    def layer(self):
        """Fast 2x2 box downsample -> (premultiplied rgb float HxWx3, alpha HxW) at output size (actor layers)."""
        S, H, W = self.S, self.H, self.W
        rgb = self.img.reshape(H, S, W, S, 3).mean(axis=(1, 3))
        a = self.alpha.reshape(H, S, W, S).mean(axis=(1, 3)) if self.alpha is not None else np.ones((H, W), np.float32)
        return rgb, a

    def finish(self, grain=0.045, vignette=0.35, seed=5):
        """Downsample, vignette and film grain -> PIL RGB at 1080p."""
        im = Image.fromarray((np.clip(self.img, 0, 1) * 255).astype(np.uint8)).resize((self.W, self.H), Image.LANCZOS)
        a = np.asarray(im, np.float32) / 255.0
        yy, xx = np.mgrid[0:self.H, 0:self.W].astype(np.float32)
        r = np.sqrt(((xx - self.W / 2) / (self.W / 2)) ** 2 + ((yy - self.H / 2) / (self.H / 2)) ** 2)
        a *= (1 - vignette * np.clip(r - 0.45, 0, 1) ** 1.5)[..., None]
        g = np.random.default_rng(seed).normal(0, grain, (self.H, self.W, 1)).astype(np.float32)
        a = np.clip(a + g * (0.6 + 0.4 * a), 0, 1)
        return Image.fromarray((a * 255).astype(np.uint8))
