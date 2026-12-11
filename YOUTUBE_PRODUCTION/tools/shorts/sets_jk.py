"""Original 3D sets for the Short "She Fell From the Sky", built from scratch with bpy and rendered with EEVEE as native
vertical plates (1242x2208 = 1080x1920 + 15% overscan for camera moves).
  blender -b -P sets_jk.py -- <set> <variant> <layer: all|bg|fg> <out.png> <marks.json>
Every model, colour and layout here is our own illustration (no real liveries, logos or likenesses)."""
import json
import math
import os
import random
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

PW, PH = int(os.environ.get("PW", 1242)), int(os.environ.get("PH", 2208))
R = random.Random(7)
FG = []          # objects that belong to the foreground layer
MARKS = {}       # name -> world point on the ground (x, y, z)


# ------------------------------------------------------------------ helpers
def hexc(h, a=1.0):
    h = h.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return (*[c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb], a)


_M = {}


def mat(col, rough=0.7, emit=0.0, metal=0.0, alpha=1.0, spec=0.5):
    key = (col, rough, emit, metal, alpha, spec)
    if key in _M:
        return _M[key]
    m = bpy.data.materials.new(f"m{len(_M)}")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hexc(col)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    if emit:
        b.inputs["Emission Color"].default_value = hexc(col)
        b.inputs["Emission Strength"].default_value = emit
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
        m.blend_method = "BLEND"
        m.shadow_method = "HASHED"
    _M[key] = m
    return m


def vol_mat(col, density, aniso=0.0, noise=None, emit=0.0):
    """Volume scatter; noise=(scale, contrast) shapes puffy clouds/mist with a noise texture in object space."""
    m = bpy.data.materials.new(f"v{len(_M)}_{len(bpy.data.materials)}")
    m["vol"] = 1
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    v = nt.nodes.new("ShaderNodeVolumePrincipled")
    v.inputs["Color"].default_value = hexc(col)
    v.inputs["Anisotropy"].default_value = aniso
    if emit:
        v.inputs["Emission Color"].default_value = hexc(col)
        v.inputs["Emission Strength"].default_value = emit
    if noise:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = noise[0]
        nz.inputs["Detail"].default_value = 6
        nz.inputs["Roughness"].default_value = 0.6
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = noise[1]
        cr.color_ramp.elements[1].position = min(0.99, noise[1] + 0.18)
        nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        mul.inputs[1].default_value = density
        nt.links.new(cr.outputs["Color"], mul.inputs[0])
        nt.links.new(mul.outputs[0], v.inputs["Density"])
    else:
        v.inputs["Density"].default_value = density
    nt.links.new(v.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    return m


def put(obj, m, smooth=False, fg=False):
    obj.data.materials.clear()
    obj.data.materials.append(m)
    if smooth:
        for p in obj.data.polygons:
            p.use_smooth = True
    if fg:
        FG.append(obj)
    return obj


def box(loc, size, m, rot=(0, 0, 0), fg=False, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.scale = size
    if bevel:
        md = o.modifiers.new("b", "BEVEL")
        md.width = bevel
        md.segments = 3
    return put(o, m, fg=fg)


def cyl(loc, r, depth, m, rot=(0, 0, 0), verts=24, fg=False, r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=depth, location=loc, rotation=rot)
    return put(bpy.context.object, m, smooth=True, fg=fg)


def ball(loc, r, m, scale=(1, 1, 1), sub=3, fg=False, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc, rotation=rot)
    o = bpy.context.object
    o.scale = scale
    return put(o, m, smooth=True, fg=fg)


def ribbon(path, width, z, m, n=260, fg=False):
    """Smooth strip (river/stream) along path(t)->(x, y), t in [0, 1]; width(t) in metres."""
    verts, faces = [], []
    for i in range(n + 1):
        t = i / n
        x, y = path(t)
        (x1, y1), (x2, y2) = path(max(0.0, t - 1e-3)), path(min(1.0, t + 1e-3))
        L = math.hypot(x2 - x1, y2 - y1) or 1.0
        nx, ny = -(y2 - y1) / L, (x2 - x1) / L
        w = width(t) / 2
        verts += [(x + nx * w, y + ny * w, z), (x - nx * w, y - ny * w, z)]
        if i:
            a = 2 * (i - 1)
            faces.append((a, a + 1, a + 3, a + 2))
    me = bpy.data.meshes.new("rib")
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new("rib", me)
    bpy.context.collection.objects.link(o)
    return put(o, m, smooth=True, fg=fg)


def lumpy(r, m, strength=0.9, size=0.8, sub=3, seed=0):
    """A lumpy crown/bush mesh (displaced icosphere, modifiers applied) - reused via linked duplicates."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=(0, 0, -500))
    o = bpy.context.object
    tex = bpy.data.textures.new(f"t{seed}", "CLOUDS")
    tex.noise_scale = size
    tex.noise_depth = 2
    md = o.modifiers.new("d", "DISPLACE")
    md.texture = tex
    md.strength = strength
    md.texture_coords = "GLOBAL"
    o.location = (seed * 37.0, 11.0, -500)
    bpy.context.view_layer.update()
    bpy.ops.object.modifier_apply(modifier="d")
    put(o, m, smooth=True)
    return o


def inst(base, loc, scale=1.0, rot_z=0.0, fg=False):
    o = bpy.data.objects.new(base.name + "_i", base.data)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.scale = (scale, scale, scale) if not isinstance(scale, tuple) else scale
    o.rotation_euler = (0, 0, rot_z)
    if fg:
        FG.append(o)
    return o


def sun(rot_deg, energy, col="#FFFFFF", angle=2.0):
    bpy.ops.object.light_add(type="SUN", rotation=tuple(math.radians(a) for a in rot_deg))
    l = bpy.context.object.data
    l.energy = energy
    l.color = hexc(col)[:3]
    l.angle = math.radians(angle)
    return bpy.context.object


def point(loc, energy, col="#FFFFFF", radius=0.3):
    bpy.ops.object.light_add(type="POINT", location=loc)
    l = bpy.context.object.data
    l.energy = energy
    l.color = hexc(col)[:3]
    l.shadow_soft_size = radius
    return bpy.context.object


def area(loc, rot_deg, energy, size, col="#FFFFFF"):
    bpy.ops.object.light_add(type="AREA", location=loc, rotation=tuple(math.radians(a) for a in rot_deg))
    l = bpy.context.object.data
    l.energy = energy
    l.size = size
    l.color = hexc(col)[:3]
    return bpy.context.object


def area_to(loc, tgt, energy, size, col="#FFFFFF"):
    """Area light at loc aimed at tgt (avoids hand-computed Euler angles)."""
    o = area(loc, (0, 0, 0), energy, size, col)
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def world_color(col, strength=1.0):
    w = bpy.context.scene.world or bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = hexc(col)
    bg.inputs["Strength"].default_value = strength


def world_sky(elev_deg, rot_deg, strength=1.0, dust=1.0, air=1.0):
    w = bpy.context.scene.world or bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "NISHITA"
    sky.sun_elevation = math.radians(elev_deg)
    sky.sun_rotation = math.radians(rot_deg)
    sky.dust_density = dust
    sky.air_density = air
    sky.sun_disc = False
    bg = nt.nodes["Background"]
    bg.inputs["Strength"].default_value = strength
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])


def camera(loc, tgt, lens, roll=0.0):
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.object
    d = Vector(tgt) - Vector(loc)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam.rotation_euler.rotate_axis("Z", math.radians(roll))
    cam.data.lens = lens
    cam.data.sensor_width = 36
    cam.data.clip_end = 2000
    bpy.context.scene.camera = cam
    return cam


GREENS = ["#2F6B2F", "#3E7D32", "#567D2E", "#24502A", "#6B8E23", "#3A6B3A", "#4F7F3F"]


# ------------------------------------------------------------------ sets
def set_storm(var):
    """Night storm: sculpted cloud masses (same lumpy language as the canopy) in moonlight; 'lit' = lightning between them."""
    world_color("#0B1430", 1.0)
    cm = [lumpy(1.0, mat(c, 1.0), strength=0.7, size=0.55, sub=4, seed=100 + k)
          for k, c in enumerate(("#4B5D86", "#56688F", "#3F4F78", "#5E6E92"))]
    def mass(cx, cy, cz, n, spread, rr):
        for k in range(n):
            r = R.uniform(*rr)
            inst(cm[k % 4], (cx + R.uniform(-spread, spread), cy + R.uniform(-spread, spread) * 0.6, cz + R.uniform(-spread, spread) * 0.45),
                 (r * R.uniform(1.0, 1.5), r, r * R.uniform(0.7, 1.0)), R.uniform(0, 6.28))
    mass(0, 90, -48, 70, 70, (9, 18))                 # cloud floor far below
    mass(-38, 60, -6, 26, 18, (6, 12))                # towers left and right, a wall far away
    mass(42, 75, 4, 26, 20, (6, 12))
    mass(0, 170, 10, 40, 60, (10, 20))
    mass(-14, 35, -22, 10, 9, (3, 6))                 # near puffs (depth)
    mass(18, 30, 16, 8, 8, (3, 6))
    box((0, 100, 0), (400, 300, 200), vol_mat("#8FA3C8", 0.0035))
    sun((48, 0, 35), 2.2, "#8EA2D6", angle=4)
    if var == "lit":
        for loc, e in (((-20, 70, 8), 6e5), ((26, 88, -14), 4e5), ((0, 140, 30), 8e5), ((-6, 48, -30), 2e5)):
            point(loc, e, "#D7E9FF", radius=3)
    camera((0, 0, 0), (0, 40, -9), 24)

def plane_model():
    """Stylised 1960s four-turboprop airliner (our own design, plain livery)."""
    white, silver, stripe = mat("#ECEFF2", 0.35), mat("#A9B0B8", 0.3, metal=0.6), mat("#2E5E9E", 0.4)
    win, dark = mat("#FFC27A", 0.5, emit=6.0), mat("#1C2028", 0.5)
    L = 30.0
    cyl((0, 0, 0), 1.45, L, white, rot=(0, math.radians(90), 0), verts=32)
    cyl((-L / 2 - 2.6, 0, -0.1), 1.45, 5.2, white, rot=(0, math.radians(-90), 0), r2=0.35)          # tail cone
    ball((L / 2, 0, -0.05), 1.45, white, scale=(2.2, 1.0, 1.0))                                         # nose
    box((L / 2 + 1.6, 0, 0.45), (1.2, 1.7, 0.5), dark, rot=(0, math.radians(18), 0))                    # cockpit glass
    box((0, 0, -0.55), (L, 2.95, 0.5), silver)                                                           # belly
    box((0, 1.46, -0.15), (L + 2, 0.02, 0.32), stripe)                                                   # cheat lines
    box((0, -1.46, -0.15), (L + 2, 0.02, 0.32), stripe)
    for s in (-1, 1):
        for k in range(18):
            box((-11 + k * 1.3, s * 1.43, 0.35), (0.42, 0.06, 0.5), win, bevel=0.1)
    for s in (-1, 1):                                                                                     # wings + engines
        box((1.5, s * 8.2, -0.6), (4.2, 14.5, 0.38), white, rot=(0, 0, math.radians(-s * 6)))
        for e in (4.5, 9.5):
            cyl((3.6, s * e, -0.75), 0.62, 4.6, silver, rot=(0, math.radians(90), 0))
            cyl((6.0, s * e, -0.75), 2.1, 0.05, mat("#2A2E36", 0.4, alpha=0.35), rot=(0, math.radians(90), 0), verts=32)
            ball((6.05, s * e, -0.75), 0.36, dark, scale=(1.4, 1, 1))
    box((-L / 2 - 1.8, 0, 2.6), (4.2, 0.28, 4.6), white, rot=(0, math.radians(-25), 0))                # fin
    box((-L / 2 - 2.0, 0, 0.6), (3.0, 11.0, 0.22), white)                                                # tailplane
    for s, c in ((-1, "#FF3B30"), (1, "#30D158")):                                                       # nav lights
        ball((1.0, s * 15.4, -0.6), 0.22, mat(c, 0.3, emit=40.0))


def set_plane(var):
    """Plane alone on a transparent film (the comp layers it over the storm and can split it apart)."""
    world_color("#1A2444", 1.2)
    plane_model()
    sun((35, 0, -60), 2.5, "#9DB0E0", angle=3)
    area((-10, 40, 25), (-60, 0, 0), 2e4, 30, "#7F93C9")                                     # cool rim from behind
    if var == "lit":
        sun((50, 10, 120), 22, "#E4F0FF", angle=1)
        area((10, -30, 20), (55, 0, 0), 8e4, 40, "#DCEBFF")
    cam = camera((36, -34, 13), (-1, 0, -0.5), 30, roll=34)
    MARKS["wing"] = (1.0, -15.0, -0.6)
    MARKS["mid"] = (0.0, 0.0, 0.0)
    MARKS["nose"] = (17.0, 0.0, 0.0)
    MARKS["tail"] = (-17.0, 0.0, 0.0)
    return cam

def seat(x, y, m_fab, m_cov, m_frame, fg=False):
    parts = [box((x, y, 0.42), (0.5, 0.5, 0.16), m_fab, fg=fg, bevel=0.04),                  # cushion
             box((x, y - 0.27, 0.86), (0.5, 0.12, 0.8), m_fab, rot=(math.radians(-8), 0, 0), fg=fg, bevel=0.04),
             box((x, y - 0.24, 1.18), (0.44, 0.13, 0.22), m_cov, rot=(math.radians(-8), 0, 0), fg=fg, bevel=0.03),
             box((x, y, 0.2), (0.4, 0.4, 0.3), m_frame, fg=fg)]
    for s in (-1, 1):
        parts.append(box((x + s * 0.27, y - 0.02, 0.6), (0.05, 0.5, 0.06), m_frame, fg=fg))
    return parts


def set_cabin(var):
    """Cabin at night, camera looking aft at row 0; the empty row in front (y=+0.85) is the foreground layer."""
    world_color("#000000", 0.0)
    shell = mat("#D9D2C2", 0.8)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=1.75, depth=16, location=(0.25, -4, 1.0), rotation=(math.radians(90), 0, 0))
    o = bpy.context.object
    put(o, shell, smooth=True)
    for p in o.data.polygons:
        p.flip()
    box((0.25, -4, -0.02), (3.4, 16, 0.04), mat("#3B3F52", 0.95))                               # carpet
    box((0.25, -4, 2.62), (0.5, 16, 0.04), mat("#FFE2B0", 0.6, emit=3.0))                        # light strip
    for s in (-1, 1):                                                                              # hat racks
        box((0.25 + s * 1.05, -4, 2.18), (0.7, 16, 0.12), mat("#C8C0AE", 0.7), rot=(0, math.radians(s * 12), 0))
    glass = mat("#9DC4FF" if var == "flash" else "#0E1A33", 0.2, emit=(9.0 if var == "flash" else 1.2))
    for k in range(12):
        y = 3.5 - k * 0.85
        box((-1.48, y, 1.25), (0.06, 0.32, 0.42), glass, bevel=0.08, rot=(0, math.radians(-12), 0))
        box((1.98, y, 1.25), (0.06, 0.32, 0.42), glass, bevel=0.08, rot=(0, math.radians(12), 0))
    fab, cov, frame = mat("#2D5D8C", 0.9), mat("#F2EFE6", 0.85), mat("#8A8F98", 0.4, metal=0.5)
    fab2 = mat("#B5652E", 0.9)
    for row in range(-7, 2):
        y = -row * 0.85 * -1
        for x in (-1.0, -0.45, 0.95, 1.5):
            f = fab if (row + (x > 0)) % 3 else fab2
            seat(x, y, f, cov, frame, fg=(row == 1))
    for k in range(5):
        point((0.25, 2.5 - k * 2.2, 2.45), 70, "#FFC98A", radius=0.5)
    area((0.0, 1.6, 2.5), (0, 0, 0), 60, 1.2, "#FFD7A8")                                    # warm reading light over row 0
    if var == "flash":
        area((-1.3, -1.5, 1.3), (0, -90, 0), 900, 3, "#CFE4FF")
        area((-1.3, 1.2, 1.3), (0, -90, 0), 600, 2, "#CFE4FF")
    MARKS["seatA"] = (-1.0, 0.05, 0.5)
    MARKS["seatB"] = (-0.45, 0.05, 0.5)
    return camera((-0.5, 2.0, 1.78), (-0.72, 0.0, 1.05), 26)


def crowns(n, area_xy, zr, rr, fg=False, flowers=True, avoid=None):
    bases = [lumpy(1.0, mat(c, 0.85), strength=0.55, size=0.6, sub=3, seed=k) for k, c in enumerate(GREENS)]
    if flowers:
        bases += [lumpy(1.0, mat(c, 0.8), strength=0.5, size=0.5, sub=3, seed=20 + k) for k, c in enumerate(("#D9B44A", "#C46A8C"))]
    out = []
    for k in range(n):
        b = bases[R.randrange(len(bases))] if (flowers and R.random() < 0.06) else bases[R.randrange(len(GREENS))]
        x, y = R.uniform(*area_xy[0]), R.uniform(*area_xy[1])
        if avoid and avoid(x, y):
            continue
        r = R.uniform(*rr)
        out.append(inst(b, (x, y, R.uniform(*zr)), (r, r, r * R.uniform(0.6, 0.85)), R.uniform(0, 6.28), fg=fg))
    return out


def set_canopy(var):
    """Rainforest canopy from the air: 'dawn' (mist, the empty seat row caught on a crown) or 'day' (bright, river)."""
    dawn = var == "dawn"
    world_sky(6 if dawn else 38, 350 if dawn else 30, strength=0.9 if dawn else 1.0, dust=1.2 if dawn else 0.8)
    box((0, 200, -1), (900, 900, 2), mat("#1E3A1E", 0.95))
    rx = lambda y: math.sin((y + 5) / 270 * 7) * 22 - 10  # noqa: E731
    avoid = (lambda x, y: math.hypot(x - 0.5, y - 37.0) < 8.0) if dawn else (lambda x, y: abs(x - rx(y)) < 11)
    crowns(4200, ((-170, 170), (-20, 420)), (14, 26), (3.0, 6.5), avoid=avoid)
    if not dawn:                                                                                    # river winding away
        ribbon(lambda t: (rx(-5 + t * 415), -5 + t * 415), lambda t: 12.5 + 2.0 * math.sin(t * 9), 12.0,
               mat("#6C9EA6", 0.05, spec=0.9), n=400)
        ribbon(lambda t: (rx(-5 + t * 415), -5 + t * 415), lambda t: 16.5 + 2.0 * math.sin(t * 9), 11.9,
               mat("#5B5236", 0.9), n=400)                                                         # muddy banks
        box((0, 200, 34), (700, 700, 20), vol_mat("#DDEBFF", 0.004))
        sun((52, 0, 150), 5.5, "#FFF4DD", angle=1.5)
        return camera((-8, -50, 95), (0, 140, 6), 30)
    box((0, 200, 18.5), (700, 700, 15), vol_mat("#FFE9D2", 0.05, aniso=0.6, noise=(0.03, 0.45)))
    sx, sy, sz = 4.0, 52.0, 27.4
    crowns(9, ((sx - 5, sx + 5), (sy - 4, sy + 5)), (21.5, 24), (4.0, 5.5), flowers=False)
    fab, cov, frame = mat("#2D5D8C", 0.9), mat("#F2EFE6", 0.85), mat("#8A8F98", 0.4, metal=0.5)
    bpy.ops.object.empty_add(location=(0, 0, 0))
    rig = bpy.context.object
    for x in (-0.55, 0.0, 0.55):
        for o in seat(x, 0, fab, cov, frame):
            o.parent = rig
    rig.location = (sx, sy, sz)
    rig.scale = (1.5, 1.5, 1.5)
    rig.rotation_euler = (math.radians(-12), math.radians(16), math.radians(200))                  # tilted, facing the camera
    MARKS["seats"] = (sx, sy, sz + 0.6)
    sun((86, 0, 190), 5.0, "#FFC27A", angle=1.0)
    area_to((sx - 3, sy - 12, sz + 5), (sx, sy, sz), 6000, 8, "#FFD9B8")                           # soft fill on the seat fronts
    return camera((0.5, 37.0, 31.0), (sx, sy, sz - 0.2), 30)


def jungle_base(sun_rot, sun_e, haze=0.02, stream=True, trees=28):
    world_color("#5B7048", 2.2)
    box((0, 20, -0.1), (200, 200, 0.2), mat("#3A2E22", 0.95))
    litter = [lumpy(0.12, mat(c, 0.9), strength=0.05, size=0.3, sub=1, seed=40 + k) for k, c in enumerate(("#6B4A2A", "#8A5A2A", "#4E5A2A", "#7A3E1E"))]
    for k in range(900):
        b = litter[k % 4]
        inst(b, (R.uniform(-18, 18), R.uniform(-2, 60), 0.0), (R.uniform(1, 2.6), R.uniform(0.6, 1.2), 0.15), R.uniform(0, 6.28))
    if stream:
        sp = lambda t: (math.sin((-6 + t * 80) * 0.09) * 4.5 + 1.2, -6 + t * 80)  # noqa: E731
        ribbon(sp, lambda t: 3.6 + 1.5 * t, 0.03, mat("#2F6F70", 0.04, spec=0.9))
        ribbon(sp, lambda t: 4.6 + 1.8 * t, 0.015, mat("#2A2218", 0.35, spec=0.7))
        for k in range(120):                                                                    # river stones
            y = R.uniform(-4, 60)
            x = math.sin(y * 0.09) * 4.5 + 1.2 + R.choice((-1, 1)) * R.uniform(1.6, 3.2)
            ball((x, y, 0.05), R.uniform(0.15, 0.45), mat("#6F6A5E", 0.7), scale=(1.3, 1, 0.5), sub=2)
    bark, moss = mat("#5A4A38", 0.9), mat("#4C6B2E", 0.9)
    for k in range(trees):
        x, y = R.uniform(-20, 20), R.uniform(4, 75)
        if abs(x - (math.sin(y * 0.09) * 4.5 + 1.2)) < 4.5:
            x += 9 * (1 if x >= 0 else -1)
        if y < 16 and abs(x) < 5:
            x += 8 * (1 if x >= 0 else -1)
        r = R.uniform(0.45, 1.3)
        cyl((x, y, 15), r, 30, bark if k % 3 else moss, verts=16)
        for j in range(R.randint(3, 5)):                                                         # buttress roots
            a = j * 6.28 / 5 + R.uniform(0, 1)
            box((x + math.cos(a) * r * 1.3, y + math.sin(a) * r * 1.3, 1.0), (r * 2.4, 0.18, 2.2), bark,
                rot=(0, 0, a))
        for j in range(R.randint(1, 3)):                                                         # vines
            cyl((x + R.uniform(-2, 2), y + R.uniform(-1, 1), R.uniform(6, 14)), 0.05, R.uniform(8, 18), moss, verts=6)
    fern = [lumpy(1.0, mat(c, 0.8), strength=0.4, size=0.4, sub=2, seed=60 + k) for k, c in enumerate(("#3E7D32", "#5E8F2E", "#2F6B2F"))]
    for k in range(220):
        y = R.uniform(-2, 70)
        x = R.uniform(-20, 20)
        if abs(x - (math.sin(y * 0.09) * 4.5 + 1.2)) < 3.0 or (abs(x - 1.0) < 1.6 and abs(y - 9.0) < 1.6):
            continue
        s = R.uniform(0.6, 1.6)
        inst(fern[k % 3], (x, y, 0.2), (s * 1.4, s * 1.4, s * 0.55), R.uniform(0, 6.28))
    crowns(240, ((-40, 40), (-10, 90)), (18, 30), (3.0, 6.0), flowers=False)
    box((0, 30, 14), (90, 110, 28), vol_mat("#FFF2D8", haze, aniso=0.6))
    return sun(sun_rot, sun_e, "#FFE2A8", angle=1.5)


def big_leaves(xs, fg=True):
    leaf = [lumpy(1.0, mat(c, 0.6), strength=0.15, size=0.5, sub=2, seed=80 + k) for k, c in enumerate(("#1F4A22", "#2C5E2A"))]
    for k, (x, y, z, s, rz, rx) in enumerate(xs):
        o = inst(leaf[k % 2], (x, y, z), (s * 0.35, s, s * 0.06), 0, fg=fg)
        o.rotation_euler = (math.radians(rx), 0, math.radians(rz))


def set_jungle(var):
    """Jungle floor with a stream and light shafts. var 'bank' (eye level on the bank) or 'mid' (low, in the stream)."""
    jungle_base((52, 0, 172), 11.0, haze=0.022)
    if var == "bank":
        big_leaves([(-1.6, 1.0, 0.9, 1.4, 30, 60), (2.6, 0.6, 1.4, 1.6, -40, 70), (-2.2, 1.4, 2.6, 1.2, 60, -30),
                    (2.4, 1.6, 0.3, 1.2, -10, 80)])
        MARKS["juliane"] = (1.0, 9.0, 0.0)
        MARKS["far"] = (1.5, 40.0, 0.0)
        MARKS["walkL"] = (-3.0, 9.0, 0.0)
        MARKS["walkR"] = (4.0, 9.0, 0.0)
        return camera((-1.6, -1.0, 1.55), (0.4, 30, 3.2), 24)
    MARKS["juliane"] = (math.sin(8 * 0.09) * 4.5 + 1.2, 8.0, 0.0)
    for k, y in enumerate((4, 9, 14, 20, 27, 35, 45, 58, 72)):                                  # stream centre line (comp arrow)
        MARKS[f"s{k}"] = (math.sin(y * 0.09) * 4.5 + 1.2, float(y), 0.03)
    return camera((math.sin(-1 * 0.09) * 4.5 + 1.2, -1.0, 0.9), (math.sin(30 * 0.09) * 4.5 + 1.2, 30, 2.2), 24)


def set_river(var):
    """River bank at dusk: a small shelter, a dugout canoe, a lantern."""
    world_sky(1.5, 255, strength=0.7, dust=3.0, air=1.4)
    box((0, 40, -0.15), (300, 300, 0.1), mat("#3E6A78", 0.03, spec=1.0))                         # river
    box((-38, 40, 0.2), (60, 300, 1.0), mat("#2F2A20", 0.95))                                     # near bank (left)
    box((42, 40, 0.2), (60, 300, 1.0), mat("#2F2A20", 0.95))
    wood, thatch = mat("#6B4A2E", 0.8), mat("#B99A5A", 0.95)
    hx, hy = -11.0, 14.0
    for dx in (-1.6, 1.6):
        for dy in (-1.4, 1.4):
            cyl((hx + dx, hy + dy, 1.6), 0.09, 3.2, wood, verts=8)
    box((hx, hy, 1.05), (3.6, 3.2, 0.12), wood)
    for s in (-1, 1):
        box((hx + s * 1.0, hy, 3.4), (2.6, 4.0, 0.12), thatch, rot=(0, math.radians(s * 32), 0))
    lan = ball((hx + 1.2, hy - 1.2, 1.5), 0.13, mat("#FFB347", 0.3, emit=60))
    point(lan.location, 120, "#FFB347", radius=0.2)
    canoe = ball((-7.3, 12.6, -0.02), 1.0, mat("#6A4426", 0.8), scale=(0.42, 2.6, 0.26))
    canoe.rotation_euler = (0, 0, math.radians(14))
    hull_in = ball((-7.3, 12.6, 0.07), 1.0, mat("#2A1C12", 0.9), scale=(0.33, 2.35, 0.2))
    hull_in.rotation_euler = (0, 0, math.radians(14))
    bark = mat("#2A2420", 0.9)
    for k in range(40):
        for side, x0 in ((-1, -12.0), (1, 14.0)):
            x = x0 + side * R.uniform(2, 30)
            y = R.uniform(18, 140)
            cyl((x, y, 9), R.uniform(0.3, 0.8), 18, bark, verts=10)
    crowns(380, ((-60, 60), (16, 160)), (12, 22), (3.0, 6.0), flowers=False)
    box((0, 60, 6), (160, 200, 12), vol_mat("#FFD9B0", 0.01, aniso=0.4))
    sun((88, 0, 255), 2.2, "#FF9A5A", angle=1.0)
    MARKS["juliane"] = (hx + 0.4, hy - 2.4, 0.7)
    MARKS["men"] = (hx + 1.4, hy - 5.4, 0.7)
    return camera((-4.2, 3.0, 1.9), (-10.6, 14, 1.9), 24)


def set_station(var):
    """A rainforest research station today: wooden lodge on stilts in a sunny clearing."""
    world_sky(52, 150, strength=1.0, dust=0.5)
    box((0, 30, -0.1), (200, 200, 0.2), mat("#4F8A3A", 0.9))
    wood, roof, white = mat("#8A5A32", 0.75), mat("#5E7F6A", 0.45, metal=0.4), mat("#EDE6D6", 0.8)
    lx, ly = 0.0, 16.0
    for dx in (-5, -1.7, 1.7, 5):
        for dy in (-2.5, 2.5):
            cyl((lx + dx, ly + dy, 0.6), 0.14, 1.2, wood, verts=10)
    box((lx, ly, 1.25), (10.8, 6.0, 0.18), wood)                                                  # deck
    box((lx, ly + 0.8, 2.75), (9.2, 4.0, 2.8), white)                                             # walls
    for k in range(4):
        box((lx - 3.3 + k * 2.2, ly - 1.21, 2.9), (1.1, 0.05, 1.0), mat("#2A3A44", 0.2, spec=0.8))  # windows
    box((lx, ly - 1.2, 2.3), (1.0, 0.06, 1.9), wood)                                              # door
    for s in (-1, 1):
        box((lx, ly + 0.8 + s * 1.9, 4.9), (11.6, 4.3, 0.14), roof, rot=(math.radians(s * 24), 0, 0))
    for k in range(11):                                                                           # railing
        cyl((lx - 5.2 + k * 1.04, ly - 2.9, 1.8), 0.05, 1.0, wood, verts=6)
    box((lx, ly - 2.9, 2.3), (10.6, 0.08, 0.08), wood)
    for k in range(5):                                                                            # steps
        box((lx + 3.2, ly - 3.4 - k * 0.32, 1.1 - k * 0.24), (1.4, 0.32, 0.08), wood)
    sx = lx - 3.7                                                                                 # sign: fully inside the frame
    bpy.ops.object.text_add(location=(sx, ly - 4.66, 1.24), rotation=(math.radians(90), 0, math.radians(8)))
    t = bpy.context.object
    t.data.body = "RESEARCH\nSTATION"
    t.data.size = 0.32
    t.data.align_x = "CENTER"
    t.data.extrude = 0.01
    put(t, mat("#F4EBD8", 0.6))
    box((sx, ly - 4.55, 1.45), (1.7, 0.08, 0.9), wood, rot=(0, 0, math.radians(8)))
    cyl((sx, ly - 4.5, 0.6), 0.07, 1.2, wood, verts=8)
    bark = mat("#5A4A38", 0.9)
    for k in range(60):
        a = R.uniform(0, 3.14)
        d = R.uniform(18, 45)
        x, y = math.cos(a) * d * 1.3, ly + math.sin(a) * d
        cyl((x, y, 10), R.uniform(0.4, 1.0), 20, bark, verts=10)
    crowns(520, ((-90, 90), (34, 130)), (12, 26), (3.0, 6.5))
    hel = mat("#D8342A", 0.6)
    for k in range(26):                                                                           # heliconia flowers at the sides
        x, y = R.choice((-1, 1)) * R.uniform(7, 14), R.uniform(6, 14)
        ball((x, y, R.uniform(0.6, 1.4)), 0.18, hel, scale=(0.6, 0.6, 1.6), sub=1)
        ball((x, y, 0.5), 0.6, mat(GREENS[k % 7], 0.8), scale=(1, 1, 0.8), sub=2)
    sun((42, 0, 150), 5.0, "#FFF4DD", angle=1.5)
    MARKS["juliane"] = (lx - 1.4, ly - 6.0, 0.0)                                                  # centred, clear of the sign
    return camera((-1.2, -1.0, 1.75), (-0.6, ly, 3.6), 26)


def set_seatfall(var):
    """A three-seat row falling through the storm, seen from the front and a little below, on a transparent film.
    Layer bg = seat backs and headrests, layer fg = cushions, frames, armrests: the comp seats Juliane between them."""
    world_color("#0B1430", 0.8)
    fab, cov, frame = mat("#2D5D8C", 0.9), mat("#F2EFE6", 0.85), mat("#4A4E57", 0.5, metal=0.4)
    for k, x in enumerate((-0.55, 0.0, 0.55)):
        parts = seat(x, 0, fab, cov, frame)
        FG.extend([parts[0], parts[3], parts[4], parts[5]])
        MARKS[f"hip{k}"] = (x, 0.08, 0.5)
    sun((50, 0, 200), 2.6, "#9DB0E0", angle=3)
    area_to((0.8, 3.5, 1.4), (0, 0, 0.7), 220, 3, "#AFC3F0")                                      # front fill
    area_to((0.3, -2.5, 2.6), (0, 0, 0.9), 700, 3, "#D9E6FF")                                     # cold rim from behind
    if var == "lit":
        area_to((-2.5, 2.5, 2.5), (0, 0, 0.7), 1600, 2, "#E9F2FF")                               # lightning from above-left
    return camera((0.5, 3.4, 0.15), (0.0, 0.0, 0.62), 38, roll=-8)


SETS = {"seatfall": set_seatfall, "storm": set_storm, "plane": set_plane, "cabin": set_cabin, "canopy": set_canopy, "jungle": set_jungle,
        "river": set_river, "station": set_station}


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    st, var, layer, out, marks_out = a
    sc = bpy.context.scene
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    cam = SETS[st](var)
    cam = sc.camera
    sc.render.engine = "BLENDER_EEVEE"
    ee = sc.eevee
    ee.taa_render_samples = 64
    ee.use_gtao = True
    ee.gtao_distance = 1.0
    ee.use_bloom = True
    ee.bloom_intensity = 0.06
    ee.bloom_threshold = 0.9
    ee.use_ssr = True
    ee.use_soft_shadows = True
    ee.shadow_cube_size = "1024"
    ee.shadow_cascade_size = "4096"
    ee.use_volumetric_lights = True
    ee.use_volumetric_shadows = True
    ee.volumetric_tile_size = "4"
    ee.volumetric_samples = 96
    ee.volumetric_start = 0.5
    ee.volumetric_end = 400 if st in ("storm", "canopy") else 140
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Punchy"
    sc.render.resolution_x, sc.render.resolution_y = PW, PH
    sc.render.film_transparent = st in ("plane", "seatfall") or layer == "fg"
    sc.render.image_settings.color_mode = "RGBA" if sc.render.film_transparent else "RGB"
    if layer in ("bg", "fg"):
        fgset = set(FG)
        for o in sc.objects:
            if o.type not in ("MESH", "FONT"):
                continue
            if layer == "bg":
                o.hide_render = o in fgset
            elif o not in fgset:
                if any(sl.material and sl.material.get("vol") for sl in o.material_slots):
                    o.hide_render = True
                else:
                    o.is_holdout = True
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
    res = {}
    for name, p in MARKS.items():
        p0 = world_to_camera_view(sc, cam, Vector(p))
        p1 = world_to_camera_view(sc, cam, Vector(p) + Vector((0, 0, 1)))
        if p0.z <= 0:
            continue
        res[name] = dict(x=round(p0.x * PW, 1), y=round((1 - p0.y) * PH, 1), ppm=round((p1.y - p0.y) * PH, 1))
    json.dump(res, open(marks_out, "w"), indent=1)


main()
