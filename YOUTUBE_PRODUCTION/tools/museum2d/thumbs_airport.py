"""Code-drawn thumbnails for the airport episode (same renderer, plates and rig as the video).
python3 thumbs_airport.py A B C -> 01_PROJECTS/zombie_airport_s1e4/13_Thumbnails/thumb_{K}_{name}_v1.png (1280x720)
Words come only from the episode: green light = cleared to land (S86), 12 hours (S03), 400 at the glass (S01).
"""
import os
import sys

os.environ.setdefault("EP", "airport")
import numpy as np                      # noqa: E402
from PIL import Image                   # noqa: E402

import airport_common as AC             # noqa: E402,F401  (registers the airport plates)
import envs_airport as A                # noqa: E402
import mall_common as MC                # noqa: E402
import rig_mall as R                    # noqa: E402
from gfx import Canvas                  # noqa: E402
from props import beam                  # noqa: E402
from thumbs_museum import badge, text_block   # noqa: E402

OUT = os.environ.get("THUMB_OUT") or os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                  "../../01_PROJECTS/zombie_airport_s1e4/13_Thumbnails")


def on_plate(key, seed):
    plate = MC.PL[key][0]()
    plate = plate if isinstance(plate, Image.Image) else plate[0]
    cv = Canvas(seed=seed)
    big = plate.convert("RGB").resize((cv.W * cv.S, cv.H * cv.S), Image.LANCZOS)
    cv.img[...] = np.asarray(big, np.float32) / 255.0
    return cv


def thumb_A():
    """Green = land: Ines fires the green signal lamp from the tower at the rescue plane; the dead reach in."""
    cv = on_plate("tower_dawn", 701)
    big = os.environ.get("THUMB_V", "1") in ("2", "3")
    if big:      # v2+: the rescue plane big against the sunrise, two of the dead reaching in from the left
        v3 = os.environ.get("THUMB_V") == "3"
        cv.soft([("ellipse", 1450, 300, 420, 260)], "#FFE8B0", blur=80, alpha=0.25 if v3 else 0.6, add=True)
        if v3:   # beam first, then the plane on top so it stays solid against the light
            beam(cv, (900, 560), (1420, 300), 170, "#5CFF8A", 0.7)
            A.plane_front(cv, MC.LD, 1420, 270, 1.35, roll=16)
        else:
            A.plane_front(cv, MC.LD, 1420, 270, 1.35, roll=16)
            beam(cv, (900, 560), (1420, 290), 190, "#5CFF8A", 0.8)
        R.person(cv, MC.LN, 60, 1160, 1.7, "zombie", facing=1, seed=6, pose=dict(armL=(70, -20), armR=(90, -10)))
    else:
        A.plane_front(cv, MC.LD, 1560, 300, 0.75, roll=18)
        beam(cv, (900, 560), (1560, 310), 150, "#5CFF8A", 0.75)
    R.person(cv, MC.LN, 160 if not big else 250, 1180, 1.9, "zombie", facing=1, seed=4,
             pose=dict(armL=(80, -20), armR=(95, -10)))
    R.person(cv, MC.LD, 640, 1180, 2.2, "ines", expr="determined", facing=1, pose=dict(armR=(100, -12), armL=(70, 10)))
    A.signal_lamp(cv, MC.LD, 860, 600, 1.3, -22, "#5CFF8A")
    cv.soft([("ellipse", 960, 600, 260, 200)], "#5CFF8A", blur=60, alpha=0.35, add=True)
    cv.bloom(0.86, 26, 0.3)
    img = cv.finish(grain=0.02, vignette=0.45)
    return text_block(img, ["GREEN", "= LAND"], 1860, 560, 200, "GREEN")


def thumb_B():
    """12 hours: the tower full of the dead at dusk, the hero looking up at it, scared."""
    cv = on_plate("ap_twr_dusk", 702)
    R.person(cv, MC.LD, 520, 1300, 2.6, "hero", expr="fear", sweat=True, facing=1, bag=True,
             pose=dict(lean=-6, head=-14, armL=(-30, 20), armR=(30, -20)))
    cv.soft([("ellipse", 1100, 380, 300, 160)], "#C8FF6A", blur=60, alpha=0.25, add=True)
    cv.bloom(0.86, 26, 0.3)
    img = cv.finish(grain=0.02, vignette=0.5)
    return text_block(img, ["12", "HOURS"], 1860, 560, 220, "12")


def thumb_C():
    """400 outside: the dead pressed on the gate glass (crack), Zoe and the hero in front."""
    cv = Canvas(seed=703)
    MC.fx_glass_wall(cv, 0.6, 0.2, k=2.0, y=1080, crack=(1180, 360, 1.0, 1.8), tape=False)
    cv.soft([("ellipse", 520, 700, 420, 420)], "#FFC870", blur=80, alpha=0.35, add=True)
    R.person(cv, MC.LD, 420, 1240, 2.3, "hero", expr="fear", sweat=True, facing=1, bag=True,
             pose=dict(lean=8, head=-8, armL=(-30, 20), armR=(30, -20)))
    R.person(cv, MC.LD, 760, 1180, 1.7, "zoe", expr="fear", facing=1, pose=dict(armL=(-20, 10), armR=(20, -10)))
    cv.bloom(0.86, 26, 0.3)
    img = cv.finish(grain=0.02, vignette=0.45)
    return text_block(img, ["400", "OUTSIDE"], 1860, 60, 220, "400")


THUMBS = {"A": (thumb_A, "green_land"), "B": (thumb_B, "12_hours"), "C": (thumb_C, "400_outside")}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for k in sys.argv[1:]:
        fn, name = THUMBS[k]
        p = os.path.join(OUT, f"thumb_{k}_{name}_v{os.environ.get('THUMB_V', '1')}.png")
        assert not os.path.exists(p), f"{p} exists (versioned files are never overwritten)"
        img = badge(fn())
        img.resize((1280, 720), Image.LANCZOS).save(p)
        print(p)
