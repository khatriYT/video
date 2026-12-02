"""Character actions on top of rig.person: idle (breathing + blink), walk, limp (Okafor), run, creep, tremble.
Every call is a pure function of time t, so actors can be drawn per frame."""
import math

from anim import blink, breathe, run, walk, wobble
from rig import person

SEED = {"hero": 1, "okafor": 2, "priya": 3, "zombie": 4}


def actor(cv, L, x, y, k, who, t, action="idle", pose=None, expr="neutral", facing=0, speed=1.0, dx=0.0,
          tremble=0.0, armour=False, sweat=False, scarf=None, outfit=None, shadow=True, seed=None, **kw):
    if action == "sit":      # on a seat whose top is at y (thighs forward, shins down)
        p = dict(legL=(-80, 80), legR=(80, -80), lean=0)
        p.update(pose or {})
        return actor(cv, L, x, y + 122 * k - 4 * k, k, who, t, "idle", p, expr, facing, speed, dx, tremble, armour,
                     sweat, scarf, outfit, False, seed, **kw)
    if action == "lie":      # lying on a surface at y, head to the left
        p = dict(lean=90, head=0, legL=(88, 0), legR=(92, 0), armL=(70, 0), armR=(80, 0))
        p.update(pose or {})
        return actor(cv, L, x, y + 122 * k - 28 * k, k, who, t, "still", p, expr, facing, speed, dx, tremble, armour,
                     sweat, scarf, outfit, False, seed, **kw)
    """action: idle | walk | limp | run | creep | shamble. dx = horizontal travel in px/s (applied here).
    pose overrides are merged on top of the action pose (arms you want fixed, look direction, ...)."""
    sd = SEED.get(who, 5) if seed is None else seed
    bob = 0.0
    if action in ("walk", "creep", "limp", "shamble"):
        if action == "walk":
            p, bob = walk(t, 1.6 * speed, phase=sd * 0.3)
        elif action == "creep":
            p, bob = walk(t, 0.9 * speed, stride=18, lean=12, arm=8, phase=sd * 0.3)
        elif action == "limp":
            p, bob = walk(t, 1.1 * speed, stride=18, lean=6, arm=12, phase=sd * 0.3, limp=1.0)
        else:  # shamble: zombies, stiff and uneven
            p, bob = walk(t, 0.8 * speed, stride=14, lean=10, arm=4, phase=sd * 0.37, limp=0.6)
            p["armL"], p["armR"] = (100 + wobble(t, 0.7, sd) * 8, -8), (112 + wobble(t, 0.6, sd + 1) * 8, 6)
            p["head"] = 10 + wobble(t, 0.5, sd) * 6
    elif action == "run":
        p, bob = run(t, 2.6 * speed, phase=sd * 0.3)
    else:
        p = {}
    if pose:
        p.update(pose)
    if action not in ("run", "still"):
        p = breathe(p, t, sd, amt=1.0 if action == "idle" else 0.4)
    if tremble:
        p["lean"] = p.get("lean", 0) + wobble(t, 7, sd) * 1.5 * tremble
        x += wobble(t, 9, sd + 3) * 1.5 * tremble
    if who == "okafor" and action == "idle":
        p.setdefault("legR", (8, -6))      # weight off the bad knee
        p["lean"] = p.get("lean", 0) - 3
    return person(cv, L, x + dx * t, y + bob * k, k, who, pose=p, expr=expr, facing=facing, armour=armour,
                  blink=blink(t, sd) if who != "zombie" else 0.0, sweat=sweat, scarf=scarf, outfit=outfit,
                  shadow=shadow, **kw)
