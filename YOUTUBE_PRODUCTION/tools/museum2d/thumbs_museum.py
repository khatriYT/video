"""Code-drawn thumbnails for the museum episode (same renderer as the video). python3 thumbs_museum.py A"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

import envs
from anim import sprite
from gfx import Canvas, Light, font
from props import rope_post, velvet_rope, zombie_back
from rig import person

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../01_PROJECTS/zombie_museum_s1e1/13_Thumbnails")


def text_block(img, lines, x, y, size, red_word):
    """Heavy outlined words (white, danger word red-orange), right-aligned at x, with a soft shadow."""
    S = 2
    lay = Image.new("RGBA", (img.width * S, img.height * S), (0, 0, 0, 0))
    sh = Image.new("RGBA", lay.size, (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(lay), ImageDraw.Draw(sh)
    f = font("black", size * S)
    yy = y * S
    for ln in lines:
        col = (0xFF, 0x4A, 0x1C) if ln == red_word else (255, 255, 255)
        ds.text((x * S + 10 * S, yy + 14 * S), ln, font=f, anchor="ra", fill=(0, 0, 0, 200), stroke_width=16 * S,
                stroke_fill=(0, 0, 0, 200))
        d.text((x * S, yy), ln, font=f, anchor="ra", fill=col + (255,), stroke_width=14 * S, stroke_fill=(16, 10, 18, 255))
        yy += int(size * 1.02 * S)
    out = img.convert("RGBA")
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10 * S)).resize(img.size, Image.LANCZOS))
    out.alpha_composite(lay.resize(img.size, Image.LANCZOS))
    return out.convert("RGB")


def badge(img, txt="30 DAYS"):
    d = ImageDraw.Draw(img)
    f = font("black", 64)
    w = d.textlength(txt, font=f)
    x0, y0 = 70, 1080 - 70 - 110
    d.rounded_rectangle([x0, y0, x0 + w + 70, y0 + 110], radius=24, fill=(12, 10, 16), outline=(255, 255, 255),
                        width=5)
    d.text((x0 + 35 + w / 2, y0 + 56), txt, font=f, anchor="mm", fill=(255, 255, 255))
    return img


def thumb_A():
    cv = Canvas(seed=101)
    envs.staircase_back(cv, envs.L_STAIR_BG)
    steps = envs.stair_steps(cv, envs.L_STAIR_BG)
    # crowd climbing (back views), packed, on the right/lower part
    rows = [(860, 0.5, 9, 760), (950, 0.66, 8, 880), (1050, 0.85, 7, 1000), (1180, 1.1, 6, 1150)]
    i = 0
    for ry, k, n, spread in rows:
        for j in range(n):
            x = 1250 - spread * 0.5 + spread * 1.2 * (j + 0.5) / n
            zombie_back(cv, envs.L_ZOMBIE, x, ry + (j % 2) * 14, k, top=["#5E6A58", "#6B5A72", "#4F5F78", "#7A6248",
                                                                          "#5A6E6A"][(i) % 5], seed=i)
            i += 1
    # a few turned toward camera: glowing eyes
    zf = []
    for (x, y, k) in ((1500, 1010, 0.95), (1790, 1080, 1.05), (1200, 1120, 1.1)):
        zf.append((x, y, k))
    # hero, big, left half, bent under the armour, scared
    L = Light(key_dir=(-0.55, -0.8), key_col="#FFC36A", shadow_col="#2A3470", rim_dir=(0.75, -0.3), rim_col="#8CF0C8",
              rim_k=1.1)
    cv.soft([("ellipse", 560, 420, 520, 560)], "#FFC870", blur=80, alpha=0.35, add=True)
    J = person(cv, L, 540, 900, 2.05, "hero", expr="fear", armour="full", sweat=True, facing=1,
               pose=dict(lean=16, head=-8, armL=(-30, 40), armR=(10, -60), legL=(-12, 6), legR=(14, 0), look=(0.6, 0.5)))
    hx, hy = J["head"]
    for (dx, dy, s) in ((150, -40, 1.6), (175, 30, 1.2), (-150, -10, 1.3)):   # flying sweat
        x, y = hx + dx, hy + dy
        cv.paint([("ellipse", x, y + 6 * s, 9 * s, 13 * s), ("poly", [(x - 8 * s, y + 2 * s), (x, y - 18 * s),
                                                                    (x + 8 * s, y + 2 * s)])], "#9FD6FF", None,
                 outline=3, flat=True)
    for px in (130, 1060):     # the velvet rope between him and the crowd
        rope_post(cv, envs.L_STAIR_BG, px, 1000, 1.5)
    velvet_rope(cv, envs.L_STAIR_BG, (130, 855), (1060, 855), 110, k=1.6, wobble=10)
    for (x, y, k) in zf:       # a few turned toward camera, reaching up the stairs at him
        person(cv, envs.L_ZOMBIE, x, y, k, "zombie", outfit="#6B5A72", facing=-1,
               pose=dict(lean=-8, armL=(-105, -15), armR=(-95, 10), head=-4), shadow=False)
    cv.particles("dust", 120, (100, 40, 1100, 800), seed=4, size=(1, 3), color="#FFE7B8", alpha=(0.2, 0.7))
    cv.lightmap("#7E8494", [(560, 420, 700, "#FFB866", 0.55), (1300, 1080, 1000, "#3FD49A", 0.45),
                            (560, 0, 500, "#FFE0B0", 0.2)])
    cv.bloom(0.86, 26, 0.3)
    img = cv.finish(grain=0.025, vignette=0.45)
    img = text_block(img, ["TOO", "HEAVY"], 1850, 60, 230, "HEAVY")
    img = badge(img)
    return img


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for k in sys.argv[1:]:
        img = {"A": thumb_A}[k]()
        p = os.path.join(OUT, f"thumb_{k}_too_heavy_v1.png")
        assert not os.path.exists(p), "versioned file exists"
        img.resize((1280, 720), Image.LANCZOS).save(p)
        print(p)
