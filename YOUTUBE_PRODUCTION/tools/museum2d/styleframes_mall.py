"""Gate 1 style frames for the mall episode (Visual Bible S1E3 §11.1).
python3 styleframes_mall.py OUTDIR      (renders SF1-SF4 + a contact sheet into OUTDIR)
Plates from envs_mall, characters from rig_mall, lit by the plate's own light map (anim.lightmap_array) so actors
sit in the scene; light effects (torch beams) go on a top layer that is not darkened.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

import envs_mall as M
import rig_mall as R
from anim import lightmap_array
from gfx import Canvas, font


def compose(plate, light, draw_actors, draw_fx=None, day=None, grain=0.03, vignette=0.35, seed=7):
    frame = np.asarray(plate, np.float32)[..., :3] / 255.0
    cv = Canvas(seed=seed, transparent=True)
    draw_actors(cv)
    rgb, a = cv.layer()
    rgb = rgb * lightmap_array(*light)
    frame = frame * (1 - a[..., None]) + rgb
    if draw_fx:
        fx = Canvas(seed=seed + 1, transparent=True)
        draw_fx(fx)
        rgb2, a2 = fx.layer()
        frame = frame * (1 - a2[..., None]) + rgb2
    # film finish: vignette + grain (same look as the engine)
    H, W = frame.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    frame *= (1 - vignette * np.clip(d - 0.5, 0, 1) ** 1.5)[..., None]
    frame += np.random.default_rng(seed).normal(0, grain, frame.shape[:2])[..., None]
    img = Image.fromarray((np.clip(frame, 0, 1) * 255).astype(np.uint8))
    if day is not None:      # bible §9: one day label, top-left
        d_ = ImageDraw.Draw(img)
        d_.text((60, 44), f"DAY {day}", font=font("black", 72), fill=(255, 255, 255), stroke_width=6,
                stroke_fill=(30, 26, 42))
    return img


def ladle(cv, L, hand, k, down=True):
    x, y = hand
    sy = 1 if down else -1
    cv.paint([("capsule", (x, y), (x - 14 * k, y + sy * 100 * k), 4 * k, 4 * k)], "#C8CCD4", L, outline=2.5 * k)
    cv.paint([("ellipse", x - 16 * k, y + sy * 112 * k, 18 * k, 13 * k)], "#C8CCD4", L, outline=3 * k)


def sf1():
    """Day 0, atrium: the first infected shopper stumbles off the escalator; hero (shock) freezes with his bag,
    Maya (determined) already reaching for her radio."""
    L = M.L_mall(False)

    def actors(cv):
        R.person(cv, L, 1390, 905, 1.0, "zombie", facing=-1, seed=3)
        R.person(cv, L, 360, 985, 1.1, "maya", expr="determined", facing=1,
                 pose=dict(armR=(150, 50), look=(1, 0)))
        R.person(cv, L, 590, 1030, 1.25, "hero", expr="shock", facing=1, bag=True, sweat=True,
                 pose=dict(lean=-6, armL=(-40, -30), look=(1, -0.2)))
    return compose(M.plate_atrium(0), M.DAY_LIGHT, actors, day=0)


def sf2():
    """Day 16, food court: six cans left on the table. Ray (sad) holds his ladle, Leo stacks the cans,
    hero (determined) counts. Fridge half empty, one ceiling light dead."""
    L = M.L_mall(False)
    light = ("#C8C0B8", [(960, 60, 1100, "#FFF4DC", 0.45), (1870, 400, 400, "#BFE0F0", 0.25)])

    def actors(cv):
        J = R.person(cv, L, 1360, 960, 1.2, "ray", expr="sad", facing=-1, pose=dict(armR=(-20, -30), head=8))
        ladle(cv, L, J["haR"], 1.2)
        R.person(cv, L, 1150, 900, 1.0, "leo", expr="sad", facing=-1, pose=dict(armL=(-50, -40), armR=(-30, -50), head=10))
        R.person(cv, L, 600, 1000, 1.3, "hero", expr="determined", facing=1, day=16,
                 pose=dict(armR=(95, -15), look=(1, 0.4)))
    return compose(M.plate_foodcourt(16), light, actors, day=16)


def sf3():
    """Day 22, night, main entrance: the dead press on the boarded glass; Maya's torch finds them;
    hero (fear) holds the line behind the barricade."""
    L = M.L_mall(True)
    light = ("#5A6084", [(960, 40, 1000, "#FFD9A0", 0.45), (960, 500, 900, "#9FB4FF", 0.22),
                         (200, 900, 500, "#FFC070", 0.3), (1500, 900, 500, "#FFE6A8", 0.35)])
    J = {}

    def actors(cv):
        J["m"] = R.person(cv, L, 1560, 1050, 1.3, "maya", expr="determined", facing=-1,
                          pose=dict(armL=(-110, -10), look=(-1, -0.3)))
        R.person(cv, L, 640, 1060, 1.35, "hero", expr="fear", facing=1, day=22, sweat=True,
                 pose=dict(lean=-4, armL=(-30, -20), armR=(30, 20), look=(1, -0.6)))

    def fx(cv):
        hx, hy = J["m"]["haL"]
        M.torch_prop(cv, L, hx, hy, 200, 1.3, on=True, length=900)
    return compose(M.plate_entrance(22, zombies=3), light, actors, fx, day=22, vignette=0.5)


def sf4():
    """Day 12, power cut, atrium at night: hero and Leo creep past the dead fountain with a torch;
    shapes on the balcony above."""
    L = M.L_mall(True)
    light = ("#4A5070", [(960, 60, 900, "#9FB4FF", 0.3), (800, 900, 500, "#FFE6A8", 0.4)])
    J = {}

    def actors(cv):
        for i, x in enumerate((1450, 1560, 1700, 1820)):
            R.person(cv, L, x, 430, 0.5, "zombie", facing=-1, seed=20 + i, shadow=False)
        R.person(cv, L, 520, 1000, 1.05, "leo", expr="fear", facing=1, sweat=True,
                 pose=dict(lean=-8, armL=(-20, -60), armR=(40, 50), look=(1, -0.2)))
        J["h"] = R.person(cv, L, 760, 1020, 1.2, "hero", expr="determined", facing=1, day=12,
                          pose=dict(lean=-6, armR=(-80, -10), look=(1, -0.3)))

    def fx(cv):
        hx, hy = J["h"]["haR"]
        M.torch_prop(cv, L, hx, hy, -15, 1.2, on=True, length=800)
    return compose(M.plate_atrium(12, night=True), light, actors, fx, day=12, vignette=0.5)


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    tag = sys.argv[2] if len(sys.argv) > 2 else "test"
    ims = []
    for i, f in enumerate((sf1, sf2, sf3, sf4), 1):
        im = f()
        p = os.path.join(out, f"mall_SF{i}_{tag}.png")
        assert tag == "test" or not os.path.exists(p), f"{p} exists"
        im.save(p)
        ims.append(im)
    sheet = Image.new("RGB", (1920, 1080))
    for i, im in enumerate(ims):
        sheet.paste(im.resize((960, 540), Image.LANCZOS), ((i % 2) * 960, (i // 2) * 540))
    sheet.save(os.path.join(out, f"mall_SF_contact_{tag}.jpg"), quality=88)
    print("ok")
