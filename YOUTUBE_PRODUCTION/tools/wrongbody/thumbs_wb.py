"""Thumbnails for Wrong Body S1E1 (1280x720). Original composition: the hero looks at his phone's selfie camera and
sees the bully's face. A: "HIS BODY?!"  B: "WE SWAPPED"   python3 thumbs_wb.py A|B <v>"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

import cast_wb as C
import inserts_wb as I

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "../../01_PROJECTS/wrong_body_s1e1"))
TW, TH = 1280, 720
INK = (16, 14, 24)


def bg():
    p = os.path.join(PROJ, "renders/plates/corridor_lockers_day_v1.png")
    im = Image.open(p).convert("RGB").resize((TW, TH)).filter(ImageFilter.GaussianBlur(6))
    shade = Image.new("RGB", (TW, TH), (20, 30, 70))
    im = Image.blend(im, shade, 0.45)
    v = Image.new("L", (TW, TH), 0)
    ImageDraw.Draw(v).ellipse([-200, -150, TW + 200, TH + 150], fill=255)
    return Image.composite(im, Image.new("RGB", (TW, TH), (6, 6, 12)), v.filter(ImageFilter.GaussianBlur(120)))


def bust(name, expr, width, pose="idle", frac=0.5):
    """Head-and-shoulders crop (top `frac` of the sprite, trimmed to content), scaled to `width` px."""
    sp = C.draw_char(name, pose, expr, 0, False)
    bb = sp.getchannel("A").getbbox()
    sp = sp.crop((bb[0], bb[1], bb[2], bb[1] + int((bb[3] - bb[1]) * frac)))
    return sp.resize((width, int(sp.height * width / sp.width)), Image.LANCZOS)


def title(d, words, y=30):
    x = 40
    for w, col in words:
        f = I.font("black", 128)
        d.text((x, y), w, font=f, fill=col, stroke_width=12, stroke_fill=INK)
        x += int(f.getlength(w)) + 34


def thumb_A(v):
    im = bg()
    d = ImageDraw.Draw(im)
    hero = bust("slim", "shock", 620, "shock", 0.52)
    im.paste(hero, (20, TH - hero.height + 40), hero)
    px, py, pw, ph = 730, 150, 420, 540
    rot = Image.new("RGBA", (pw + 40, ph + 40), (0, 0, 0, 0))
    ImageDraw.Draw(rot).rounded_rectangle([0, 0, pw + 39, ph + 39], 54, fill=(18, 18, 24, 255))
    scr = Image.new("RGB", (pw, ph), (150, 40, 50))
    sd = ImageDraw.Draw(scr)
    for k in range(10):
        sd.line([(0, k * 70), (pw, k * 70 - 140)], fill=(170, 52, 62), width=24)
    face = bust("big", "angry", 470, "idle", 0.42)
    scr.paste(face, (pw // 2 - face.width // 2, ph - face.height + 10), face)
    sd.ellipse([pw // 2 - 12, 16, pw // 2 + 12, 40], fill=(18, 18, 24))
    m = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, pw, ph], 40, fill=255)
    rot.paste(scr, (20, 20), m)
    rot = rot.rotate(-7, expand=True, resample=Image.BICUBIC)
    glow = Image.new("RGBA", rot.size, (255, 70, 60, 0))
    glow.putalpha(rot.getchannel("A").filter(ImageFilter.GaussianBlur(28)).point(lambda a: int(a * 0.8)))
    im.paste(glow, (px - 20, py - 10), glow)
    im.paste(rot, (px - 20, py - 10), rot)
    d.polygon([(640, 420), (700, 400), (690, 440)], fill=(255, 255, 255), outline=INK)
    title(d, [("HIS", (255, 60, 50)), ("BODY?!", (255, 255, 255))], y=14)
    return im


def thumb_B(v):
    im = bg()
    d = ImageDraw.Draw(im)
    a = bust("big", "shock", 560, "shock", 0.52)
    b = bust("slim", "shock", 560, "shock", 0.52)
    im.paste(a, (40, TH - a.height + 30), a)
    im.paste(b, (TW - b.width - 40, TH - b.height + 30), b)
    pts = [(650, 170), (590, 360), (690, 390), (610, 720)]
    d.line(pts, fill=(255, 220, 90), width=30)
    d.line(pts, fill=(255, 255, 255), width=10)
    title(d, [("WE", (255, 255, 255)), ("SWAPPED", (255, 60, 50))], y=14)
    return im


if __name__ == "__main__":
    k, v = sys.argv[1], sys.argv[2]
    out = os.path.join(PROJ, "13_Thumbnails", f"thumb_{k}_{'his_body' if k == 'A' else 'we_swapped'}_v{v}.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if os.path.exists(out):
        raise SystemExit(f"{out} exists (never overwritten)")
    (thumb_A if k == "A" else thumb_B)(v).save(out)
    print(out)
