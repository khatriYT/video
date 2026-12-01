"""Episode 4 thumbnail: original 2D stickman-style illustration (PIL, drawn at 2x then downsampled)."""
import math, random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD = "/usr/share/fonts/opentype/inter/"
def font(n, s):
    for f in ("InterDisplay-Black.otf", "Inter-Bold.otf"):
        try: return ImageFont.truetype("/usr/share/fonts/opentype/inter/" + f, s)
        except Exception: pass
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)
S = 2; W, H = 1280 * S, 720 * S
im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
INK = (24, 20, 28)
def P(x, y): return (x * S, y * S)
# --- sunset sky gradient
stops = [(0, (255, 214, 120)), (0.34, (255, 150, 90)), (0.62, (226, 86, 120)), (1, (92, 52, 130))]
for y in range(H):
    t = 1 - y / (H * 0.62); t = min(1, max(0, t))
    # gradient bottom->top: sunset horizon bright
    u = y / (H * 0.62)
    for i in range(len(stops) - 1):
        if u <= stops[i + 1][0] or i == len(stops) - 2:
            a, b = stops[i], stops[i + 1]; k = (u - a[0]) / (b[0] - a[0]); k = min(1, max(0, k))
            col = tuple(int(a[1][c] + (b[1][c] - a[1][c]) * k) for c in range(3)); break
    d.line([(0, y), (W, y)], fill=col)
sky = im.copy()
# flip so the bright band sits at the horizon (y ~ 0.62H) and the top is purple
for y in range(int(H * 0.62)):
    u = 1 - y / (H * 0.62)
    for i in range(len(stops) - 1):
        if u <= stops[i + 1][0] or i == len(stops) - 2:
            a, b = stops[i], stops[i + 1]; k = (u - a[0]) / (b[0] - a[0]); k = min(1, max(0, k))
            col = tuple(int(a[1][c] + (b[1][c] - a[1][c]) * k) for c in range(3)); break
    d.line([(0, y), (W, y)], fill=col)
# sun
d.ellipse([P(760, 330)[0] - 150 * S, P(760, 330)[1] - 150 * S, P(760, 330)[0] + 150 * S, P(760, 330)[1] + 150 * S], fill=(255, 236, 170))
# hills
d.polygon([P(0, 450), P(250, 420), P(520, 445), P(800, 410), P(1100, 440), P(1280, 425), P(1280, 470), P(0, 470)], fill=(168, 78, 96))
# --- ground: empty field
d.rectangle([0, int(H * 0.62), W, H], fill=(214, 150, 70))
for k in range(9):                                   # furrows converging to the horizon
    x0 = 760 + (k - 4) * 330
    d.line([P(760 + (k - 4) * 28, 448), P(x0, 720)], fill=(176, 112, 52), width=5 * S)
# barn + silo (flat, simple)
d.rectangle([P(930, 372), P(1030, 446)], fill=(190, 48, 48)); d.polygon([P(920, 374), P(980, 330), P(1040, 374)], fill=(150, 36, 40))
d.rectangle([P(1044, 340), P(1070, 446)], fill=(236, 226, 214)); d.ellipse([P(1044, 328), P(1070, 352)], fill=(236, 226, 214))
# a few dead/bare stalks
rnd = random.Random(4)
for k in range(14):
    x = rnd.uniform(560, 1260); y = rnd.uniform(470, 700); h = 40 + (y - 470) * 0.25
    d.line([P(x, y), P(x + rnd.uniform(-6, 6), y - h)], fill=(120, 96, 40), width=int(3 * S))
    d.line([P(x, y - h * 0.6), P(x + 14, y - h * 0.8)], fill=(120, 96, 40), width=int(2 * S))
# --- bat (left): cute 2D bat head hanging toward viewer, white nose fungus
bx, by = 330, 380
def oval(cx, cy, rx, ry, fill, outline=INK, w=6):
    d.ellipse([P(cx - rx, cy - ry), P(cx + rx, cy + ry)], fill=fill, outline=outline, width=w * S)
# ears
d.polygon([P(bx - 150, by - 70), P(bx - 100, by - 230), P(bx - 40, by - 110)], fill=(120, 80, 62), outline=INK, width=6 * S)
d.polygon([P(bx + 150, by - 70), P(bx + 100, by - 230), P(bx + 40, by - 110)], fill=(120, 80, 62), outline=INK, width=6 * S)
d.polygon([P(bx - 128, by - 90), P(bx - 98, by - 190), P(bx - 66, by - 112)], fill=(232, 160, 160))
d.polygon([P(bx + 128, by - 90), P(bx + 98, by - 190), P(bx + 66, by - 112)], fill=(232, 160, 160))
# wings (folded behind head)
d.polygon([P(bx - 150, by + 40), P(bx - 300, by + 20), P(bx - 250, by + 120), P(bx - 290, by + 190), P(bx - 190, by + 170), P(bx - 140, by + 230)], fill=(96, 62, 76), outline=INK, width=6 * S)
d.polygon([P(bx + 150, by + 40), P(bx + 300, by + 20), P(bx + 250, by + 120), P(bx + 290, by + 190), P(bx + 190, by + 170), P(bx + 140, by + 230)], fill=(96, 62, 76), outline=INK, width=6 * S)
oval(bx, by + 20, 170, 150, (142, 96, 72))               # head
oval(bx, by + 70, 100, 70, (176, 124, 96), outline=None)  # muzzle
# white fungus on nose/muzzle
for (fx, fy, r) in ((bx - 38, by + 82, 24), (bx + 8, by + 96, 30), (bx + 50, by + 80, 22), (bx - 8, by + 70, 20), (bx - 70, by + 66, 16), (bx + 78, by + 64, 16)):
    oval(fx, fy, r, r * 0.8, (250, 250, 252), outline=(200, 200, 210), w=2)
oval(bx, by + 60, 14, 10, INK, outline=None)             # nose
# big sad eyes
for ex in (-62, 62):
    oval(bx + ex, by - 20, 40, 46, (255, 255, 255))
    oval(bx + ex * 0.92, by - 10, 21, 25, INK, outline=None)
    oval(bx + ex * 0.92 - 7, by - 20, 8, 8, (255, 255, 255), outline=None)
d.line([P(bx - 110, by - 62), P(bx - 30, by - 86)], fill=INK, width=8 * S)   # worried brows (inner ends up)
d.line([P(bx + 110, by - 62), P(bx + 30, by - 86)], fill=INK, width=8 * S)
# --- stickman (right): simple round head, line body, worried, red scarf
sx, sy = 620, 610
d.line([P(sx, sy - 190), P(sx, sy - 70)], fill=INK, width=12 * S)                   # body
d.line([P(sx, sy - 160), P(sx - 70, sy - 110)], fill=INK, width=12 * S)             # arms (hands on cheeks/up)
d.line([P(sx, sy - 160), P(sx + 70, sy - 110)], fill=INK, width=12 * S)
d.line([P(sx, sy - 70), P(sx - 50, sy + 40)], fill=INK, width=12 * S)               # legs
d.line([P(sx, sy - 70), P(sx + 50, sy + 40)], fill=INK, width=12 * S)
d.polygon([P(sx - 34, sy - 205), P(sx + 34, sy - 205), P(sx + 52, sy - 172), P(sx - 14, sy - 172)], fill=(220, 50, 40), outline=INK, width=4 * S)  # scarf
d.polygon([P(sx + 10, sy - 178), P(sx + 40, sy - 130), P(sx + 18, sy - 126), P(sx - 2, sy - 174)], fill=(220, 50, 40), outline=INK, width=4 * S)
oval(sx, sy - 270, 82, 82, (255, 255, 255), w=8)                                    # head
oval(sx - 28, sy - 280, 8, 10, INK, outline=None); oval(sx + 28, sy - 280, 8, 10, INK, outline=None)   # eyes
d.line([P(sx - 40, sy - 298), P(sx - 14, sy - 312)], fill=INK, width=6 * S)         # brows (worried)
d.line([P(sx + 40, sy - 298), P(sx + 14, sy - 312)], fill=INK, width=6 * S)
d.arc([P(sx - 22, sy - 250), P(sx + 22, sy - 222)], 200, 340, fill=INK, width=6 * S)  # frown
# --- text
im = im.resize((1280, 720), Image.LANCZOS)
d = ImageDraw.Draw(im)
def outlined(xy, text, f, fill, outline=INK, ow=10):
    x, y = xy
    for dx in range(-ow, ow + 1, 2):
        for dy in range(-ow, ow + 1, 2):
            if dx * dx + dy * dy <= ow * ow: d.text((x + dx, y + dy), text, font=f, fill=outline)
    d.text((x, y), text, font=f, fill=fill)
def fit(text, size, maxw):
    f = font("b", size)
    while d.textlength(text, font=f) > maxw and size > 40:
        size -= 4; f = font("b", size)
    return f
REGION_X0, REGION_X1 = 700, 1250
T1, T2 = (sys.argv[2], sys.argv[3]) if len(sys.argv) > 3 else ("90%", "GONE")
f1 = fit(T1, 170, REGION_X1 - REGION_X0 - 20)
f2 = fit(T2, 210, REGION_X1 - REGION_X0 - 20)
cx = (REGION_X0 + REGION_X1) / 2
outlined((cx - d.textlength(T1, font=f1) / 2, 6), T1, f1, (255, 255, 255))
outlined((cx - d.textlength(T2, font=f2) / 2, 150), T2, f2, (230, 48, 36))
out = sys.argv[1]
im.save(out, quality=94)
print("saved", out)
