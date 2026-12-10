"""Full-frame 2D inserts for Wrong Body (phone app, papers, comics, close-ups). draw(name, u, ctx) -> RGB 1920x1080.
u = progress 0..1 through the shot. All art, UI and the app name "Panelly" are original/fictional."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

import cast_wb as C

FD = "/usr/share/fonts/opentype/inter/"
FN = {"black": "InterDisplay-Black.otf", "bold": "InterDisplay-Bold.otf", "semi": "InterDisplay-SemiBold.otf",
      "reg": "InterDisplay-Regular.otf", "med": "InterDisplay-Medium.otf"}
_fc = {}


def font(kind, size):
    k = (kind, int(size))
    if k not in _fc:
        try:
            _fc[k] = ImageFont.truetype(FD + FN[kind], int(size))
        except OSError:
            _fc[k] = ImageFont.truetype(FD + FN["bold"], int(size))
    return _fc[k]


W, H = 1920, 1080
INK = (30, 26, 46)


def bg_grad(c0, c1, vign=True):
    im = Image.new("RGB", (W, H), c0)
    top = Image.new("RGB", (W, H), c1)
    mask = Image.linear_gradient("L").resize((W, H))
    im = Image.composite(top, im, mask)
    if vign:
        v = Image.new("L", (W, H), 0)
        ImageDraw.Draw(v).ellipse([-300, -250, W + 300, H + 250], fill=255)
        v = v.filter(ImageFilter.GaussianBlur(160))
        im = Image.composite(im, Image.new("RGB", (W, H), (8, 8, 14)), v)
    return im


def ctext(d, s, x, y, size, fill, kind="bold", stroke=0, sfill=INK, anchor="mm"):
    d.text((x, y), s, font=font(kind, size), fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sfill)


def ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def paste_sprite(im, name, x, y, scale, pose="idle", expr="neutral", mouth=0, blink=False):
    sp = C.sprite(name, pose, expr, mouth, blink)
    sp = sp.resize((max(1, int(sp.width * scale)), max(1, int(sp.height * scale))), Image.LANCZOS)
    im.paste(sp, (int(x - sp.width / 2), int(y - sp.height)), sp)


# ----------------------------------------------------------------- phone UI
def phone(u, screen_fn, tilt=0):
    im = bg_grad((24, 28, 52), (60, 44, 80))
    d = ImageDraw.Draw(im)
    pw, ph = 620, 1180
    x0, y0 = W // 2 - pw // 2, 70 + int((1 - ease(u / 0.15)) * 60)
    d.rounded_rectangle([x0 - 18, y0 - 18, x0 + pw + 18, y0 + ph + 18], 70, fill=(18, 18, 24))
    scr = Image.new("RGB", (pw, ph), (246, 244, 250))
    screen_fn(scr, ImageDraw.Draw(scr), u)
    m = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, pw, ph], 56, fill=255)
    im.paste(scr, (x0, y0), m)
    d.rounded_rectangle([W // 2 - 70, y0 + 14, W // 2 + 70, y0 + 44], 15, fill=(18, 18, 24))
    return im


def app_header(sd, title="Panelly"):
    sd.rectangle([0, 0, 620, 150], fill=(255, 110, 84))
    sd.text((40, 105), title, font=font("black", 50), fill="white", anchor="ls")
    sd.ellipse([520, 62, 580, 122], fill=(255, 255, 255))
    sd.text((550, 93), "CM", font=font("black", 24), fill=(255, 110, 84), anchor="mm")


def mini_comic(sd, x, y, w, h):
    sd.rectangle([x, y, x + w, y + h], fill=(255, 250, 236), outline=INK, width=4)
    sd.rectangle([x + 10, y + 10, x + w // 2 - 5, y + h - 10], fill=(150, 205, 245), outline=INK, width=3)
    sd.rectangle([x + w // 2 + 5, y + 10, x + w - 10, y + h - 10], fill=(250, 200, 120), outline=INK, width=3)
    sd.ellipse([x + w // 4 - 25, y + h // 2 - 40, x + w // 4 + 25, y + h // 2 + 10], fill=(231, 176, 137), outline=INK, width=3)
    sd.polygon([(x + w // 4 - 30, y + h // 2 + 10), (x + w // 4 + 30, y + h // 2 + 10), (x + w // 4, y + h - 25)],
               fill=(142, 92, 201), outline=INK)
    sd.ellipse([x + 3 * w // 4 - 35, y + h // 2 - 55, x + 3 * w // 4 + 35, y + h // 2 + 15], fill=(60, 60, 70), outline=INK, width=3)
    for s in (-1, 1):
        sd.polygon([(x + 3 * w // 4 + s * 20, y + h // 2 - 45), (x + 3 * w // 4 + s * 35, y + h // 2 - 80),
                    (x + 3 * w // 4 + s * 8, y + h // 2 - 52)], fill=(60, 60, 70))


def scr_calls(s, sd, u):
    sd.rectangle([0, 0, 620, 150], fill=(40, 44, 60))
    sd.text((40, 105), "Recents", font=font("black", 48), fill="white", anchor="ls")
    n = int(3 + 37 * ease(u / 0.6))
    sd.text((310, 230), f"{n} missed calls", font=font("bold", 40), fill=(220, 50, 60), anchor="mm")
    for i in range(7):
        y = 300 + i * 118
        sd.rounded_rectangle([30, y, 590, y + 100], 18, fill=(255, 255, 255))
        sd.ellipse([50, y + 20, 110, y + 80], fill=(79, 138, 107))
        sd.text((80, y + 50), "NP", font=font("black", 22), fill="white", anchor="mm")
        sd.text((130, y + 40), "Nerd Price", font=font("bold", 32), fill=(220, 50, 60), anchor="lm")
        sd.text((130, y + 75), "missed call", font=font("reg", 22), fill=(120, 120, 130), anchor="lm")
        sd.text((570, y + 50), f"5:{58 - i:02d} AM", font=font("med", 22), fill=(120, 120, 130), anchor="rm")


def scr_post(s, sd, u, views=None, title=True):
    app_header(sd)
    sd.text((40, 210), "New comic", font=font("black", 40), fill=INK, anchor="ls")
    sd.rounded_rectangle([30, 240, 590, 330], 16, fill=(255, 255, 255), outline=(220, 220, 228), width=3)
    t = "My little sister thinks I'm a monster"
    k = int(len(t) * ease(u / 0.5)) if views is None else len(t)
    sd.text((50, 285), t[:k] if title else "", font=font("semi", 26), fill=INK, anchor="lm")
    mini_comic(sd, 30, 360, 560, 360)
    sd.text((40, 770), "@CaptainMia", font=font("bold", 30), fill=(255, 110, 84), anchor="ls")
    if views is None:
        pressed = u > 0.75
        sd.rounded_rectangle([170, 830, 450, 920], 45, fill=(255, 140, 110) if pressed else (255, 110, 84))
        sd.text((310, 875), "POST", font=font("black", 40), fill="white", anchor="mm")
    else:
        sd.text((40, 840), f"{views:,} views", font=font("black", 46), fill=INK, anchor="ls")
        hearts = max(0, views // 9)
        sd.text((40, 900), f"♥ {hearts:,}", font=font("bold", 34), fill=(230, 70, 90), anchor="ls")


def scr_views_high(s, sd, u):
    v = int(12403 + (480000 - 12403) * ease(u / 0.7))
    scr_post(s, sd, u, views=v)
    if u > 0.2:
        for i in range(10):
            rr = random.Random(i)
            x = 380 + rr.uniform(-60, 160)
            y = 900 - ((u * 900 + i * 90) % 700)
            sd.text((x, y), "♥", font=font("bold", 40 + rr.randint(0, 20)), fill=(240, 80, 110), anchor="mm")


def scr_comments(s, sd, u):
    app_header(sd)
    sd.text((40, 210), "Comments  (1,284)", font=font("black", 36), fill=INK, anchor="ls")
    cm = [("maya_draws", "This made me call my brother."), ("tomtom22", "Draw my family, I'll pay."),
          ("ella.k", "Captain Mia forever!!"), ("jaybird", "I cried in the bus ngl"), ("nana_rose", "Please make part 2")]
    for i, (a, t) in enumerate(cm):
        y = 250 + i * 170
        if u < i * 0.12:
            break
        sd.rounded_rectangle([30, y, 590, y + 150], 18, fill=(255, 255, 255))
        sd.ellipse([50, y + 25, 110, y + 85], fill=[(242, 193, 78), (58, 123, 232), (232, 106, 146), (47, 143, 107), (142, 92, 201)][i])
        sd.text((130, y + 45), a, font=font("bold", 26), fill=(120, 120, 130), anchor="lm")
        sd.text((130, y + 95), t, font=font("semi", 28), fill=INK, anchor="lm")


def scr_orders(s, sd, u):
    app_header(sd)
    sd.text((40, 210), "Portrait orders", font=font("black", 40), fill=INK, anchor="ls")
    n = min(12, int(1 + 12 * ease(u / 0.7)))
    for i in range(min(n, 7)):
        y = 245 + i * 100
        sd.rounded_rectangle([30, y, 590, y + 86], 16, fill=(255, 255, 255))
        sd.text((60, y + 43), f"Family portrait #{i + 1}", font=font("semi", 28), fill=INK, anchor="lm")
        sd.text((560, y + 43), "$40", font=font("black", 30), fill=(47, 143, 107), anchor="rm")
    sd.rounded_rectangle([30, 960, 590, 1080], 20, fill=(47, 143, 107))
    sd.text((310, 1020), f"{n} orders   ${n * 40}", font=font("black", 40), fill="white", anchor="mm")


# ----------------------------------------------------------------- papers and objects
def paper(title_lines, stamp=None, u=0.0):
    im = bg_grad((70, 54, 44), (110, 84, 62))
    d = ImageDraw.Draw(im)
    pg = Image.new("RGBA", (900, 1000), (250, 246, 236, 255))
    pd = ImageDraw.Draw(pg)
    for i, (t, size, col, kind) in enumerate(title_lines):
        pd.text((80, 120 + sum(l[1] * 1.6 for l in title_lines[:i])), t, font=font(kind, size), fill=col, anchor="ls")
    for k in range(6):
        pd.line([(80, 640 + k * 50), (820, 640 + k * 50)], fill=(200, 196, 186), width=6)
    if stamp:
        k = ease(u / 0.25)
        st = Image.new("RGBA", (620, 200), (0, 0, 0, 0))
        sd = ImageDraw.Draw(st)
        col = stamp[1]
        sd.rounded_rectangle([10, 10, 610, 190], 20, outline=col + (230,), width=14)
        sd.text((310, 100), stamp[0], font=font("black", 110), fill=col + (230,), anchor="mm")
        st = st.rotate(12, expand=True)
        sc = 1.6 - 0.6 * k
        st = st.resize((int(st.width * sc), int(st.height * sc)))
        if k > 0:
            pg.alpha_composite(st, (450 - st.width // 2, 640 - st.height // 2))
    pg = pg.rotate(-3, expand=True, fillcolor=(0, 0, 0, 0))
    im.paste(pg, (W // 2 - pg.width // 2, 50), pg)
    return im


def notice(u, paid=False):
    L = [("CITY POWER & LIGHT", 44, (40, 60, 110), "black"), ("FINAL NOTICE", 72, (200, 40, 50), "black"),
         ("Power will be disconnected:", 38, INK, "semi"), ("FRIDAY", 64, INK, "black"),
         ("Amount due: $186.00", 46, INK, "bold")]
    return paper(L, stamp=("PAID" if paid else None, (40, 150, 90)) if paid else None, u=u)


def fridge(u):
    im = Image.new("RGB", (W, H), (230, 240, 248))
    d = ImageDraw.Draw(im)
    g = Image.new("L", (W, H), 0)
    ImageDraw.Draw(g).ellipse([300, -200, 1620, 900], fill=255)
    g = g.filter(ImageFilter.GaussianBlur(200))
    im = Image.composite(Image.new("RGB", (W, H), (255, 255, 250)), im, g)
    d = ImageDraw.Draw(im)
    d.rectangle([380, 0, 1540, 1080], outline=(200, 208, 216), width=30)
    for y in (330, 620, 880):
        d.rectangle([410, y, 1510, y + 18], fill=(190, 210, 225))
    d.ellipse([900, 520, 990, 625], fill=(250, 244, 230), outline=INK, width=5)                  # one egg
    d.rounded_rectangle([560, 160, 820, 330], 30, fill=(240, 232, 210), outline=INK, width=5)    # half bag of rice
    d.text((690, 250), "RICE", font=font("black", 44), fill=(200, 60, 50), anchor="mm")
    d.rectangle([1250, 760, 1330, 880], fill=(250, 250, 250), outline=INK, width=5)               # an old sauce bottle
    return im


def board_x(u):
    im = Image.new("RGB", (W, H), (246, 246, 240))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 60], fill=(160, 166, 176))
    d.text((W // 2, 300), "Q4.", font=font("black", 70), fill=(40, 80, 170), anchor="mm")
    d.text((W // 2, 520), "3x + 6 = 27", font=font("bold", 190), fill=(40, 80, 170), anchor="mm")
    if u > 0.4:
        d.text((W // 2, 780), "x = ?", font=font("bold", 120), fill=(200, 60, 60), anchor="mm")
    return im


def sneakers(u):
    im = bg_grad((40, 46, 70), (80, 70, 100))
    d = ImageDraw.Draw(im)
    cx, cy = 960, 600
    d.polygon([(560, 720), (600, 520), (820, 470), (1000, 560), (1340, 620), (1380, 720)], fill=(245, 245, 245), outline=INK)
    d.line([(560, 720), (600, 520), (820, 470), (1000, 560), (1340, 620), (1380, 720), (560, 720)], fill=INK, width=10)
    d.rectangle([550, 720, 1390, 780], fill=(210, 210, 210), outline=INK, width=8)
    d.rectangle([700, 520, 900, 560], fill=(230, 80, 60))
    for k in range(3):                                                   # silver tape inside the heel
        d.rotated = None
        d.polygon([(620 + k * 40, 500 + k * 10), (760 + k * 40, 480 + k * 10), (770 + k * 40, 520 + k * 10),
                   (630 + k * 40, 540 + k * 10)], fill=(190, 196, 204), outline=INK)
    d.text((960, 900), "$12", font=font("black", 90), fill=(255, 210, 80), anchor="mm", stroke_width=6, stroke_fill=INK)
    return im


def cash_counter(u):
    im = bg_grad((60, 100, 160), (120, 150, 200), vign=True)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 620, W, H], fill=(232, 226, 214))
    k = ease(u / 0.5)
    for i in range(4):
        x = 700 + i * 60
        y = int(300 + 380 * min(1, k * (1 + i * 0.15)))
        d.rounded_rectangle([x, y - 90, x + 380, y + 90], 12, fill=(150, 200, 150), outline=INK, width=6)
        d.ellipse([x + 150, y - 50, x + 230, y + 50], outline=(80, 130, 80), width=6)
        d.text((x + 40, y - 50), "10", font=font("black", 40), fill=(60, 110, 60), anchor="lm")
    paste_sprite(im, "big", 1500, 1500, 1.4, "hold", "neutral")
    return im


# ----------------------------------------------------------------- comics and drawings
def comic_page(panels, u, sketch=False):
    """panels: list of callables(im, box). A page of 2-3 panels on paper."""
    im = Image.new("RGB", (W, H), (60, 52, 46))
    d = ImageDraw.Draw(im)
    d.rectangle([260, 40, 1660, 1040], fill=(252, 248, 236))
    n = len(panels)
    pw = (1300 - (n - 1) * 30) // n
    for i, fn in enumerate(panels):
        if u < i * 0.22:
            break
        box = (310 + i * (pw + 30), 120, 310 + i * (pw + 30) + pw, 960)
        fn(im, box)
        d.rectangle(box, outline=INK, width=8)
    if sketch:
        g = im.convert("L").convert("RGB")
        im = Image.blend(im, g, 0.85)
    return im


def p_sky(col):
    def f(im, b):
        ImageDraw.Draw(im).rectangle(b, fill=col)
    return f


def p_mia_fly(im, b):
    d = ImageDraw.Draw(im)
    d.rectangle(b, fill=(130, 190, 245))
    for i in range(5):
        x = b[0] + 40 + i * (b[2] - b[0] - 80) // 4
        d.rectangle([x - 40, b[3] - 160 - (i % 3) * 60, x + 40, b[3]], fill=(80, 90, 130), outline=INK, width=4)
    cx, cy = (b[0] + b[2]) // 2, (b[1] + b[3]) // 2
    d.polygon([(cx - 30, cy - 120), (cx + 170, cy + 60), (cx + 30, cy + 40)], fill=(220, 60, 70), outline=INK)  # cape
    paste_sprite(im, "mia", cx, cy + 160, 0.62, "wave", "happy")
    d.text((cx, b[1] + 60), "CAPTAIN MIA!", font=font("black", 54), fill=(255, 220, 80), anchor="mm", stroke_width=6,
           stroke_fill=INK)


def p_food(im, b):
    d = ImageDraw.Draw(im)
    d.rectangle(b, fill=(250, 210, 140))
    cx, cy = (b[0] + b[2]) // 2, (b[1] + b[3]) // 2 + 80
    d.ellipse([cx - 220, cy - 60, cx + 220, cy + 60], fill=(255, 255, 255), outline=INK, width=6)
    for i in range(9):
        rr = random.Random(i)
        gx, gy = cx - 150 + rr.randint(0, 260), cy - 40 + rr.randint(0, 40)
        d.ellipse([gx, gy, gx + 40, gy + 30], fill=(240, 200, 90), outline=INK, width=3)
    d.text((cx, b[1] + 80), "NEVER HUNGRY", font=font("black", 50), fill=(200, 60, 60), anchor="mm", stroke_width=5,
           stroke_fill=(255, 255, 255))


def p_monster(im, b):
    d = ImageDraw.Draw(im)
    d.rectangle(b, fill=(70, 60, 90))
    cx = (b[0] + b[2]) // 2
    paste_sprite(im, "big", cx, b[3] - 40, 0.55, "idle", "angry")
    for s in (-1, 1):
        d.polygon([(cx + s * 50, b[1] + 230), (cx + s * 95, b[1] + 120), (cx + s * 20, b[1] + 215)], fill=(30, 26, 46))
    d.text((cx, b[1] + 70), "A MONSTER...", font=font("black", 50), fill=(255, 255, 255), anchor="mm", stroke_width=5,
           stroke_fill=INK)


def p_hero(im, b):
    d = ImageDraw.Draw(im)
    d.rectangle(b, fill=(255, 225, 140))
    cx = (b[0] + b[2]) // 2
    for i in range(14):
        a = i * math.pi / 7
        d.line([(cx, (b[1] + b[3]) // 2), (cx + 700 * math.cos(a), (b[1] + b[3]) // 2 + 700 * math.sin(a))],
               fill=(255, 240, 190), width=30)
    d.rectangle(b, outline=INK, width=8)
    paste_sprite(im, "big", cx - 90, b[3] - 40, 0.5, "idle", "happy")
    paste_sprite(im, "mia", cx + 120, b[3] - 40, 0.5, "wave", "happy")
    d.text((cx, b[1] + 70), "...TRYING TO BE A HERO", font=font("black", 40), fill=INK, anchor="mm")


def comic_mom(u):
    def p(im, b):
        d = ImageDraw.Draw(im)
        d.rectangle(b, fill=(250, 222, 170))
        cx = (b[0] + b[2]) // 2
        paste_sprite(im, "dana", cx, b[3] + 120, 1.1, "idle", "tired", 0, True)
        d.rectangle([b[0], b[3] - 260, b[2], b[3]], fill=(138, 90, 59), outline=INK, width=8)   # kitchen table
        d.ellipse([cx + 260, b[3] - 330, cx + 380, b[3] - 260], fill=(255, 255, 255), outline=INK, width=5)  # mug
        for i in range(3):
            d.text((cx - 200 + i * 60, b[1] + 230 - i * 50), "z", font=font("black", 60 + i * 15), fill=(90, 90, 140),
                   anchor="mm")
        d.rectangle([b[0] + 30, b[1] + 30, b[2] - 30, b[1] + 130], fill=(255, 255, 255), outline=INK, width=5)
        d.text((cx, b[1] + 80), "My mom's real superpower: she never stops.", font=font("bold", 44), fill=INK, anchor="mm")
    return comic_page([p], u)


def comic_swap(u):
    def p1(im, b):
        d = ImageDraw.Draw(im)
        d.rectangle(b, fill=(40, 46, 80))
        x0, x1 = b[0], b[2]
        d.line([(x0 + 300, b[1]), (x0 + 220, b[1] + 200), (x0 + 330, b[1] + 220), (x0 + 240, b[1] + 420)],
               fill=(255, 240, 150), width=14)
        d.rectangle([x0 + 60, b[3] - 330, x0 + 90, b[3] - 40], fill=(140, 140, 150))
        d.rectangle([x0 + 30, b[3] - 380, x0 + 230, b[3] - 320], fill=(220, 220, 230), outline=INK, width=4)
        d.text((x0 + 130, b[3] - 350), "BUS", font=font("black", 34), fill=INK, anchor="mm")
        paste_sprite(im, "big", x0 + 350, b[3] - 30, 0.42, "idle", "shock")
        paste_sprite(im, "slim", x0 + 520, b[3] - 30, 0.42, "idle", "shock")

    def p2(im, b):
        d = ImageDraw.Draw(im)
        d.rectangle(b, fill=(255, 245, 200))
        cx, cy = (b[0] + b[2]) // 2, (b[1] + b[3]) // 2
        for i in range(16):
            a = i * math.pi / 8
            d.line([(cx, cy), (cx + 600 * math.cos(a), cy + 600 * math.sin(a))], fill=(255, 220, 120), width=24)
        d.rectangle(b, outline=INK, width=8)
        d.text((cx, cy), "SWAP!", font=font("black", 140), fill=(230, 70, 60), anchor="mm", stroke_width=10,
               stroke_fill=INK)
    return comic_page([p1, p2], u, sketch=False)


def comic_locker(u):
    def p(im, b):
        d = ImageDraw.Draw(im)
        d.rectangle(b, fill=(225, 225, 228))
        for i in range(6):
            x = b[0] + 40 + i * 190
            d.rectangle([x, b[1] + 80, x + 170, b[3] - 60], outline=(120, 120, 130), width=6)
        cx = (b[0] + b[2]) // 2
        d.ellipse([cx - 40, b[1] + 120, cx + 280, b[1] + 420], fill=(40, 40, 46))                 # a giant with no face
        d.rounded_rectangle([cx - 60, b[1] + 380, cx + 320, b[3] - 40], 60, fill=(40, 40, 46))
        d.line([(cx - 40, b[1] + 470), (cx - 230, b[1] + 520)], fill=(40, 40, 46), width=70)
        paste_sprite(im, "slim", cx - 330, b[3] - 40, 0.55, "shock", "scared")
    return comic_page([p], u, sketch=True)


def mia_drawing(u):
    im = Image.new("RGB", (W, H), (255, 253, 245))
    d = ImageDraw.Draw(im)
    rr = random.Random(3)

    def wob(pts, col, w=14):
        q = [(x + rr.uniform(-4, 4), y + rr.uniform(-4, 4)) for x, y in pts]
        d.line(q, fill=col, width=w, joint="curve")
    d.text((W // 2, 110), "MY FAMILY", font=font("black", 90), fill=(240, 120, 60), anchor="mm")
    # mom with nurse hat
    wob([(430 + 70 * math.cos(a / 10 * math.pi), 380 + 70 * math.sin(a / 10 * math.pi)) for a in range(21)], (230, 150, 110))
    wob([(370, 300), (490, 300), (470, 260), (390, 260), (370, 300)], (90, 170, 220))
    wob([(430, 450), (430, 700)], (60, 150, 170), 22)
    wob([(430, 700), (380, 860)], (60, 150, 170))
    wob([(430, 700), (480, 860)], (60, 150, 170))
    wob([(340, 540), (520, 540)], (60, 150, 170))
    # Mia with a balloon
    wob([(860 + 55 * math.cos(a / 10 * math.pi), 470 + 55 * math.sin(a / 10 * math.pi)) for a in range(21)], (230, 150, 110))
    wob([(860, 525), (800, 760), (920, 760), (860, 525)], (142, 92, 201), 16)
    wob([(910, 600), (990, 330)], (80, 80, 80), 6)
    d.ellipse([940, 220, 1040, 330], fill=(240, 80, 90))
    if u > 0.25:      # the monster
        k = ease((u - 0.25) / 0.4)
        for i in range(int(40 * k)):
            a = rr.uniform(0, 2 * math.pi)
            r = rr.uniform(0, 150)
            wob([(1400, 560), (1400 + r * math.cos(a), 560 + r * math.sin(a) * 1.4)], (20, 20, 24), 12)
        wob([(1340, 380), (1310, 270), (1370, 360)], (20, 20, 24))
        wob([(1460, 380), (1490, 270), (1430, 360)], (20, 20, 24))
        for t in range(5):
            wob([(1350 + t * 25, 600), (1362 + t * 25, 640), (1374 + t * 25, 600)], (255, 255, 255), 6)
    if u > 0.6:
        d.text((1400, 860), "Cole", font=font("black", 110), fill=(142, 92, 201), anchor="mm")
    return im


def mia_shoes(u):
    im = bg_grad((26, 30, 60), (50, 50, 90))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 640, W, H], fill=(125, 182, 232))
    for i in range(7):
        x = 200 + i * 260
        d.ellipse([x, 120 + (i % 2) * 60, x + 22, 142 + (i % 2) * 60], fill=(255, 242, 168))
    for s, x in ((0, 760), (1, 1060)):
        d.rounded_rectangle([x, 560, x + 260, 700], 60, fill=(242, 138, 176), outline=INK, width=8)
        d.rectangle([x - 6, 690, x + 266, 730], fill=(255, 255, 255), outline=INK, width=6)
        for k in range(3):
            d.line([(x + 80 + k * 40, 580), (x + 110 + k * 40, 620)], fill=(255, 255, 255), width=8)
    return im


def hole_wall(u):
    im = bg_grad((28, 46, 66), (50, 72, 96))
    d = ImageDraw.Draw(im)
    rr = random.Random(5)
    cx, cy = 960, 520
    pts = [(cx + (150 + rr.uniform(-40, 40)) * math.cos(a * math.pi / 9), cy + (120 + rr.uniform(-30, 30)) * math.sin(a * math.pi / 9))
           for a in range(18)]
    d.polygon([(x * 1.25 - cx * 0.25, y * 1.25 - cy * 0.25) for x, y in pts], fill=(170, 172, 176))
    d.polygon(pts, fill=(14, 14, 18))
    for i in range(7):
        a = rr.uniform(0, 2 * math.pi)
        x, y = cx + 180 * math.cos(a), cy + 150 * math.sin(a)
        d.line([(x, y), (x + 120 * math.cos(a) + rr.uniform(-30, 30), y + 120 * math.sin(a))], fill=(16, 20, 28), width=5)
    g = Image.new("L", (W, H), 0)
    ImageDraw.Draw(g).ellipse([1300, -200, 2300, 700], fill=150)
    g = g.filter(ImageFilter.GaussianBlur(150))
    im = Image.composite(Image.new("RGB", (W, H), (255, 180, 100)), im, g)
    return im


def mirror_reveal(u):
    im = Image.new("RGB", (W, H), (150, 190, 200))
    d = ImageDraw.Draw(im)
    for x in range(0, W, 120):
        d.line([(x, 0), (x, H)], fill=(130, 170, 182), width=4)
    for y in range(0, H, 120):
        d.line([(0, y), (W, y)], fill=(130, 170, 182), width=4)
    d.rounded_rectangle([520, 60, 1400, 1020], 40, fill=(70, 90, 100), outline=(235, 230, 220), width=26)
    k = 1.0 + 0.05 * ease(u)
    sp = C.sprite("big", "shock", "shock", 0, False)
    sp = sp.resize((int(sp.width * 1.9 * k), int(sp.height * 1.9 * k)), Image.LANCZOS)
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).rounded_rectangle([546, 86, 1374, 994], 30, fill=255)
    layer = Image.new("RGB", (W, H), (70, 90, 100))
    layer.paste(sp, (960 - sp.width // 2, 1180 - sp.height + int(sp.height * 0.47)), sp)
    im.paste(layer, (0, 0), m)
    d.line([(1150, 120), (1330, 330)], fill=(255, 255, 255), width=5)
    return im


def end_card(u):
    im = bg_grad((20, 18, 40), (70, 40, 80))
    d = ImageDraw.Draw(im)
    paste_sprite(im, "big", 560, 1010, 0.68, "idle", "worried")
    paste_sprite(im, "slim", 1360, 1010, 0.68, "idle", "worried")
    d.text((W // 2, 110), "PART 2", font=font("black", 120), fill=(255, 80, 70), anchor="mm", stroke_width=8, stroke_fill=INK)
    d.text((W // 2, 215), "FRIDAY NIGHT", font=font("black", 80), fill=(255, 255, 255), anchor="mm", stroke_width=6,
           stroke_fill=INK)
    if u > 0.3:
        d.rounded_rectangle([760, 640, 1160, 730], 45, fill=(220, 40, 50))
        d.text((960, 685), "SUBSCRIBE", font=font("black", 44), fill="white", anchor="mm")
    return im


INSERTS = {
    "hole_wall": hole_wall, "mirror_reveal": mirror_reveal, "phone_calls": lambda u: phone(u, scr_calls),
    "fridge": fridge, "notice": lambda u: notice(u), "notice_paid": lambda u: notice(u, paid=True), "board_x": board_x,
    "sneakers": sneakers, "comic_1": lambda u: comic_page([p_mia_fly, p_food], u),
    "comic_2": lambda u: comic_page([p_monster, p_hero], u), "app_post": lambda u: phone(u, scr_post),
    "app_views_low": lambda u: phone(u, lambda s, sd, uu: scr_post(s, sd, uu, views=11)),
    "app_views_high": lambda u: phone(u, scr_views_high), "app_comments": lambda u: phone(u, scr_comments),
    "app_orders": lambda u: phone(u, scr_orders), "comic_mom": comic_mom, "cash_counter": cash_counter,
    "comic_swap": comic_swap, "mia_shoes": mia_shoes, "end_card": end_card, "mia_drawing": mia_drawing,
    "comic_locker": comic_locker,
}


def draw(name, u):
    return INSERTS[name](u)


if __name__ == "__main__":
    import sys
    names = list(INSERTS)
    tiles = [draw(n, 0.9).resize((480, 270)) for n in names]
    cols = 6
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (480 * cols, 270 * rows))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % cols) * 480, (i // cols) * 270))
    sheet.save(sys.argv[1])
