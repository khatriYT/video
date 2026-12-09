"""Code-drawn thumbnails for the mall episode (same renderer, plates and rig as the video).
python3 thumbs_mall.py A B C   -> 01_PROJECTS/zombie_mall_s1e3/13_Thumbnails/thumb_{K}_{name}_v1.png (1280x720)
Words come only from the episode: 300 dead at the doors (S01), 8 days to the helicopter (S03),
every light goes out (S48, Day 12).
"""
import os
import sys

os.environ.setdefault("EP", "mall")
import numpy as np                      # noqa: E402
from PIL import Image                   # noqa: E402

import mall_common as MC                # noqa: E402
import envs_mall as M                   # noqa: E402
import rig_mall as R                    # noqa: E402
from gfx import Canvas                  # noqa: E402
from thumbs_museum import badge, text_block   # noqa: E402

OUT = os.environ.get("THUMB_OUT") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../01_PROJECTS/zombie_mall_s1e3/13_Thumbnails")


def on_plate(key, seed):
    plate = MC.PL[key][0]()
    plate = plate if isinstance(plate, Image.Image) else plate[0]
    cv = Canvas(seed=seed)
    big = plate.convert("RGB").resize((cv.W * cv.S, cv.H * cv.S), Image.LANCZOS)
    cv.img[...] = np.asarray(big, np.float32) / 255.0
    return cv


def thumb_A():
    """300 at the doors: the zombie wall pressed on the cracked glass, hero in front, terrified."""
    cv = Canvas(seed=501)
    MC.fx_glass_wall(cv, 0.6, 0.2, k=2.0, y=1080, crack=(1180, 360, 1.0, 1.8))
    cv.soft([("ellipse", 520, 700, 420, 420)], "#FFC870", blur=80, alpha=0.35, add=True)
    R.person(cv, MC.LD, 520, 1240, 2.4, "hero", expr="fear", sweat=True, facing=1, bag=True,
             pose=dict(lean=8, head=-8, armL=(-30, 20), armR=(30, -20)))
    cv.bloom(0.86, 26, 0.3)
    img = cv.finish(grain=0.025, vignette=0.45)
    return text_block(img, ["300", "OUTSIDE"], 1860, 60, 220, "300")


def thumb_B():
    """8 days: the hero on the roof by the painted H, waving at the dawn sky."""
    cv = on_plate("roof_h", 502)
    R.person(cv, MC.LD, 700, 1100, 2.2, "hero", expr="determined", facing=1, bag=False,
             pose=dict(lean=-6, head=-14, armR=(165, -35), armL=(-40, 10)))
    cv.soft([("ellipse", 1500, 200, 500, 300)], "#FFE0A0", blur=80, alpha=0.3, add=True)
    cv.bloom(0.86, 26, 0.3)
    img = cv.finish(grain=0.025, vignette=0.45)
    return text_block(img, ["8 DAYS", "LEFT"], 1860, 60, 220, "8 DAYS")


def thumb_C():
    """Lights out: the dark atrium, hero holding a torch, the beam on a zombie in the gloom."""
    cv = on_plate("atrium_n12", 503)
    R.person(cv, MC.LN, 1450, 1000, 1.5, "zombie", facing=-1, seed=3, pose=dict(armL=(-70, -10), armR=(-60, -14)))
    cv.soft([("poly", [(760, 760), (1700, 420), (1700, 1080)])], "#FFE6A8", blur=40, alpha=0.3, add=True)
    R.person(cv, MC.LD, 620, 1180, 2.2, "hero", expr="fear", sweat=True, facing=1, bag=False,
             pose=dict(lean=10, head=-6, armR=(80, -10), armL=(40, 20)))
    M.torch_prop(cv, MC.LD, 760, 850, 0, 1.6, True, 0)
    cv.bloom(0.86, 26, 0.3)
    img = cv.finish(grain=0.025, vignette=0.55)
    return text_block(img, ["LIGHTS", "OUT"], 1860, 60, 220, "OUT")


THUMBS = {"A": (thumb_A, "300_outside"), "B": (thumb_B, "8_days"), "C": (thumb_C, "lights_out")}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for k in sys.argv[1:]:
        fn, name = THUMBS[k]
        p = os.path.join(OUT, f"thumb_{k}_{name}_v1.png")
        assert not os.path.exists(p), f"{p} exists (versioned files are never overwritten)"
        img = badge(fn())
        img.resize((1280, 720), Image.LANCZOS).save(p)
        print(p)
