"""Actions (idle/walk/run/creep/shamble/sit/lie) for the mall characters: act.actor's motion system driving
rig_mall.person. Zombies facing left get mirrored angles; the hero's scarf tail sways (bible §8 secondary motion)."""
import act
import rig_mall
from anim import wobble

_STATE = {}


def _person(cv, L, x, y, k, who, pose=None, expr="neutral", facing=0, armour=False, blink=0.0, sweat=False,
            scarf=None, outfit=None, shadow=True, **kw):
    p = dict(pose or {})
    # conventions: arm/leg angle > 0 swings toward screen-right; lean/head > 0 tilts toward screen-left.
    # act.py's shamble is authored for a zombie walking left with arms to the right, so mirror per facing.
    if who == "zombie":
        if (facing or 1) < 0:
            for key in ("armL", "armR"):
                if key in p:
                    a, b = p[key]
                    p[key] = (-a, -b)
        else:
            for key in ("lean", "head"):
                if key in p:
                    p[key] = -p[key]
    st = _STATE
    return rig_mall.person(cv, L, x, y, k, who, pose=p, expr=expr, facing=facing, blink=blink, sweat=sweat,
                           shadow=shadow, back=st.get("back", False), day=st.get("day", 0), seed=st.get("seed", 0),
                           bag=st.get("bag"), sway=st.get("sway", 0.0))


def actor(cv, L, x, y, k, who, t, action="idle", pose=None, expr="neutral", facing=0, speed=1.0, dx=0.0,
          tremble=0.0, sweat=False, shadow=True, seed=None, day=0, bag=None, back=False):
    moving = action in ("walk", "run", "creep", "shamble")
    _STATE.update(day=day, bag=bag, back=back, seed=seed or 0,
                  sway=wobble(t, 1.3, (seed or 0) + 5) * 0.6 + (0.8 if moving else 0.0) * (-(facing or 1)))
    old = act.person
    act.person = _person
    try:
        return act.actor(cv, L, x, y, k, who, t, action=action, pose=pose, expr=expr, facing=facing, speed=speed,
                         dx=dx, tremble=tremble, sweat=sweat, shadow=shadow, seed=seed)
    finally:
        act.person = old
