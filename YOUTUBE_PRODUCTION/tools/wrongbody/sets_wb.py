"""Low-poly 3D sets built from scratch in Blender (bpy) and rendered as still plates with EEVEE.
blender -b -P sets_wb.py -- <set> <cam> <tod> <out.png> <marks.json>
Every set, prop and colour here is original."""
import json
import math
import sys

import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

import os
W, H = int(os.environ.get("PW", 2304)), int(os.environ.get("PH", 1296))   # 1.2x of 1920x1080: headroom for camera pushes


# ------------------------------------------------------------------ helpers
def hexc(h, a=1.0):
    h = h.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (*lin, a)


_mats = {}


def mat(col, rough=0.7, emit=0.0, metal=0.0):
    key = (col, rough, emit, metal)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(f"m{len(_mats)}")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hexc(col)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = hexc(col)
        b.inputs["Emission Strength"].default_value = emit
    _mats[key] = m
    return m


def box(x, y, z, sx, sy, sz, col, rough=0.7, bevel=0.015, emit=0.0, rz=0.0, metal=0.0):
    """Axis box: (x, y) centre on the floor plan, z = bottom; size sx, sy, sz."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z + sz / 2), rotation=(0, 0, rz))
    o = bpy.context.object
    o.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(scale=True)
    if bevel and min(sx, sy, sz) > bevel * 3:
        md = o.modifiers.new("b", "BEVEL")
        md.width, md.segments = bevel, 2
    o.data.materials.append(mat(col, rough, emit, metal))
    return o


def cyl(x, y, z, r, h, col, rough=0.6, verts=24, emit=0.0, rx=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=(x, y, z + h / 2),
                                        rotation=(rx, 0, 0))
    o = bpy.context.object
    o.data.materials.append(mat(col, rough, emit))
    bpy.ops.object.shade_smooth()
    return o


def sphere(x, y, z, r, col, emit=0.0, rough=0.5):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(x, y, z), segments=24, ring_count=12)
    o = bpy.context.object
    o.data.materials.append(mat(col, rough, emit))
    bpy.ops.object.shade_smooth()
    return o


def plane_v(x, y, z, sx, sz, col, emit=0.0, axis="y", rough=0.8):
    """Vertical plane facing -y (axis y) or +x (axis x)."""
    rot = (math.pi / 2, 0, 0) if axis == "y" else (math.pi / 2, 0, math.pi / 2)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, z), rotation=rot)
    o = bpy.context.object
    o.scale = (sx, sz, 1)
    o.data.materials.append(mat(col, rough, emit))
    return o


def light_point(x, y, z, col, power, radius=0.15):
    bpy.ops.object.light_add(type="POINT", location=(x, y, z))
    L = bpy.context.object.data
    L.color = hexc(col)[:3]
    L.energy = power
    L.shadow_soft_size = radius
    return L


def light_area(x, y, z, sx, sy, col, power, rot=(0, 0, 0)):
    bpy.ops.object.light_add(type="AREA", location=(x, y, z), rotation=rot)
    L = bpy.context.object.data
    L.shape = "RECTANGLE"
    L.size, L.size_y = sx, sy
    L.color = hexc(col)[:3]
    L.energy = power
    return L


def sun(rot, col, strength):
    bpy.ops.object.light_add(type="SUN", rotation=rot)
    L = bpy.context.object.data
    L.color = hexc(col)[:3]
    L.energy = strength
    L.angle = 0.05
    return L


def world(col, strength):
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = hexc(col)
    bg.inputs["Strength"].default_value = strength


def room(w, d, h, wall, floor, ceil="#E8E2D6", back=True, left=True, right=True, front=False, plank=None):
    """Room centred on x=0, back wall at y=d/2, floor at z=0."""
    box(0, 0, -0.1, w + 0.4, d + 0.4, 0.1, floor, rough=0.55, bevel=0)
    if plank:                                   # floor boards
        n = int(w / 0.22)
        for i in range(n):
            if i % 2:
                box(-w / 2 + (i + 0.5) * w / n, 0, -0.098, 0.006, d, 0.1, plank, bevel=0)
    box(0, 0, h, w + 0.4, d + 0.4, 0.1, ceil, bevel=0)
    if back:
        box(0, d / 2 + 0.05, 0, w + 0.4, 0.1, h, wall, bevel=0)
    if left:
        box(-w / 2 - 0.05, 0, 0, 0.1, d + 0.4, h, wall, bevel=0)
    if right:
        box(w / 2 + 0.05, 0, 0, 0.1, d + 0.4, h, wall, bevel=0)
    if front:
        box(0, -d / 2 - 0.05, 0, w + 0.4, 0.1, h, wall, bevel=0)
    box(0, d / 2 - 0.01, 0, w, 0.03, 0.1, "#3B2E28", bevel=0)          # skirting


def window(x, y, z, w, h, tod, frame="#EDE6DA", city=True, axis="y"):
    """Window in a wall facing -y: an outside backdrop plane, a frame and mullions."""
    sky = {"night": "#1C2A55", "dawn": "#F2A77A", "day": "#9FD4F5", "dusk": "#E9876B"}[tod]
    em = {"night": 0.6, "dawn": 1.6, "day": 2.2, "dusk": 1.4}[tod]
    plane_v(x, y + 0.6, z + h / 2, w + 0.4, h + 0.4, sky, emit=em)
    if city:
        for i, (bx, bh) in enumerate([(-0.45, 0.9), (-0.15, 1.3), (0.2, 0.7), (0.5, 1.1)]):
            bc = {"night": "#141A33", "dawn": "#8A5D6B", "day": "#B9C4D6", "dusk": "#5C3C55"}[tod]
            box(x + bx * w, y + 0.45, z - 0.3, w * 0.26, 0.05, bh * h * 0.6, bc, bevel=0)
            if tod in ("night", "dusk"):
                for j in range(3):
                    box(x + bx * w + (j - 1) * 0.07 * w, y + 0.42, z - 0.1 + j * 0.18, 0.05, 0.01, 0.07,
                        "#FFD27A", emit=4, bevel=0)
    t = 0.07
    for (cx, cz, sx, sz) in ((x, z, w + t, t), (x, z + h, w + t, t), (x - w / 2, z + h / 2, t, h),
                             (x + w / 2, z + h / 2, t, h), (x, z + h / 2, t * 0.6, h), (x, z + h * 0.55, w, t * 0.6)):
        box(cx, y, cz - sz / 2, sx, 0.14, sz, frame, bevel=0.01)
    box(x, y - 0.12, z - 0.05, w + 0.3, 0.26, 0.05, frame)          # sill


def lamp_floor(x, y, col="#FFB765", on=True, power=60):
    cyl(x, y, 0, 0.18, 0.04, "#2A2A30")
    cyl(x, y, 0, 0.02, 1.45, "#2A2A30")
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.26, radius2=0.16, depth=0.32, location=(x, y, 1.55))
    o = bpy.context.object
    o.data.materials.append(mat("#F6E3B8", 0.6, emit=2.5 if on else 0))
    if on:
        light_point(x, y, 1.45, col, power, 0.2)


def lamp_table(x, y, z, on=True, power=25):
    cyl(x, y, z, 0.06, 0.25, "#B8803E")
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.16, radius2=0.1, depth=0.18, location=(x, y, z + 0.33))
    bpy.context.object.data.materials.append(mat("#F8E8C4", 0.6, emit=2.5 if on else 0))
    if on:
        light_point(x, y, z + 0.3, "#FFB765", power, 0.1)


def poster(x, y, z, w, h, cols, axis="y"):
    plane_v(x, y, z, w, h, cols[0], axis=axis)
    off = -0.006 if axis == "y" else 0.006
    for i, c in enumerate(cols[1:]):
        if axis == "y":
            plane_v(x + (i - 0.5) * w * 0.3, y + off * (i + 1), z + (i - 1) * h * 0.18, w * 0.5, h * 0.22, c)
        else:
            plane_v(x + off * (i + 1), y + (i - 0.5) * w * 0.3, z + (i - 1) * h * 0.18, w * 0.5, h * 0.22, c, axis="x")


def couch(x, y, col, rz=0.0, sag=True):
    box(x, y, 0.12, 2.1, 0.9, 0.32, col, rough=0.9, bevel=0.06)
    box(x, y + 0.36, 0.12, 2.1, 0.22, 0.85, col, rough=0.9, bevel=0.08)
    for s in (-1, 1):
        box(x + s * 1.0, y, 0.12, 0.2, 0.9, 0.6, col, rough=0.9, bevel=0.07)
    for s in (-0.5, 0.5):
        box(x + s * 1.0, y - 0.05, 0.42, 0.95, 0.75, 0.14 if not sag else 0.1, col, rough=0.95, bevel=0.06)
    for sx in (-0.95, 0.95):
        for sy in (-0.35, 0.35):
            box(x + sx, y + sy, 0, 0.06, 0.06, 0.12, "#2B211C", bevel=0)


def table(x, y, w, d, h=0.76, col="#8A5A3B", legs="#5B3A26"):
    box(x, y, h - 0.05, w, d, 0.05, col, rough=0.5)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(x + sx * (w / 2 - 0.06), y + sy * (d / 2 - 0.06), 0, 0.05, 0.05, h - 0.05, legs, bevel=0)


def chair(x, y, col="#B5473A", face=-1):
    box(x, y, 0.44, 0.44, 0.44, 0.05, col)
    box(x, y - face * 0.2, 0.49, 0.44, 0.05, 0.45, col)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(x + sx * 0.19, y + sy * 0.19, 0, 0.04, 0.04, 0.44, "#3A2A20", bevel=0)


def shelf_items(x, y, z, w, cols, n=8, h=0.22):
    for i in range(n):
        c = cols[i % len(cols)]
        bh = h * (0.7 + 0.3 * ((i * 37) % 7) / 7)
        box(x - w / 2 + (i + 0.5) * w / n, y, z, w / n * 0.8, 0.18, bh, c, rough=0.5, bevel=0.005)


# ------------------------------------------------------------------ sets
MARKS = {}
CAMS = {}


def set_flat(tod):
    """Cole's flat: worn living room + kitchen, one open space; tiny bathroom at x=20."""
    night = tod == "night"
    room(9, 7.6, 2.7, "#2F4A5C", "#6E4A33", plank="#5E3E2A", front=True)
    # back wall: window, posters, hole
    window(-1.2, 3.45, 1.0, 1.8, 1.3, tod)
    poster(1.4, 3.42, 1.7, 0.6, 0.85, ["#C84B3A", "#F2C14E", "#1E1E26"])
    poster(-3.4, 3.42, 1.6, 0.55, 0.75, ["#2E2E44", "#E86A92", "#F2F2F2"])
    plane_v(0.55, 3.43, 1.25, 0.32, 0.26, "#121216")                # hole punched in the wall
    plane_v(0.55, 3.435, 1.25, 0.44, 0.36, "#9FA3A8")               # cracked plaster ring
    couch(-1.2, 2.4, "#8E2F2F")
    box(-3.0, 1.2, 0, 1.0, 0.6, 0.42, "#5B3A26")                     # coffee table
    for i, (px, py) in enumerate([(-3.2, 1.1), (-2.8, 1.3)]):         # pizza boxes
        box(px, py, 0.42 + i * 0.05, 0.45, 0.45, 0.05, "#D9B37A", rough=0.9, rz=0.3 * i)
    for (cx, cy) in [(-2.6, 1.0), (-2.68, 1.15), (-3.3, 1.35), (-2.0, 0.95)]:
        cyl(cx, cy, 0.42, 0.035, 0.14, "#3FB37F", rough=0.3)        # energy drink cans
    cyl(-0.4, 0.7, 0, 0.035, 0.14, "#3FB37F", rough=0.3, rx=math.pi / 2)
    box(-4.1, -0.2, 0, 0.5, 1.4, 0.55, "#3A3A44")                     # tv stand + tv
    box(-4.05, -0.2, 0.55, 0.08, 1.2, 0.7, "#121216", rough=0.2)
    # curtains, rug, shelf, clock, radiator, ceiling lamp
    for sx in (-1, 1):
        box(-1.2 + sx * 1.15, 3.3, 0.1, 0.45, 0.12, 2.45, "#A33A3A", rough=0.95, bevel=0.05)
    box(-1.2, 3.3, 2.5, 2.9, 0.06, 0.06, "#2B211C", bevel=0)
    box(-1.2, 1.4, -0.09, 3.0, 2.0, 0.02, "#2E4F8F", rough=0.95, bevel=0)
    box(-1.2, 1.4, -0.085, 2.6, 1.6, 0.02, "#C8A04A", rough=0.95, bevel=0)
    box(-1.2, 1.4, -0.08, 2.4, 1.4, 0.02, "#2E4F8F", rough=0.95, bevel=0)
    box(2.0, 3.35, 1.55, 1.1, 0.25, 0.04, "#5B3A26")
    shelf_items(2.0, 3.32, 1.59, 1.0, ["#E8E2D6", "#C84B3A", "#3557A8"], n=5, h=0.26)
    cyl(-3.4, 3.38, 2.0, 0.17, 0.04, "#F2F2F2", rx=math.pi / 2)
    box(-1.2, 3.38, 0.15, 1.4, 0.08, 0.55, "#D9D9D9", rough=0.4)
    cyl(0, 0, 2.55, 0.25, 0.15, "#F6E3B8", emit=1.5 if night else 0.3)
    lamp_floor(0.3, 2.9, on=True, power=70 if night else 30)
    box(-4.3, 2.9, 0, 0.3, 0.3, 0.9, "#D2C2A8")                      # laundry basket pile
    for i in range(3):
        box(-4.3, 2.9, 0.9 + i * 0.07, 0.34, 0.3, 0.06, ["#3557A8", "#C84B3A", "#E8E2D6"][i], bevel=0.02)
    # kitchen (right side)
    for i in range(4):
        box(3.0 + i * 0.0, 2.2 - i * 0.62, 0, 0.62, 0.6, 0.9, "#E8E2D6", rough=0.6)        # base units along x=3
    box(3.0, 1.27, 0.9, 0.66, 2.5, 0.04, "#6B6F78", rough=0.4)                            # worktop
    box(3.0, 3.0, 0, 0.8, 0.7, 1.85, "#DADDE2", rough=0.3)                                 # fridge
    box(2.6, 3.0, 1.05, 0.02, 0.05, 0.4, "#9AA0A8", bevel=0)
    box(3.0, 0.4, 0.9, 0.6, 0.6, 0.02, "#2A2A30")                                          # stove top
    for sx in (-0.13, 0.13):
        for sy in (-0.13, 0.13):
            cyl(3.0 + sx, 0.4 + sy, 0.92, 0.09, 0.01, "#121216")
    cyl(3.0, 0.25, 0.93, 0.14, 0.08, "#2E2E36", rough=0.3)                                 # frying pan
    box(4.38, 1.3, 1.5, 0.35, 2.6, 0.7, "#C9B79A")                                         # wall cupboards
    for i in range(3):
        box(4.2, 2.3 - i * 0.9, 1.5, 0.02, 0.02, 0.5, "#6B6F78", bevel=0)
    table(1.4, 0.6, 1.1, 0.8)
    chair(1.4, 1.2, face=-1)
    chair(1.4, 0.0, face=1)
    cyl(1.25, 0.55, 0.76, 0.12, 0.02, "#F2F2F2")                                            # plates
    cyl(1.55, 0.7, 0.76, 0.12, 0.02, "#F2F2F2")
    box(3.7, 3.4, 2.3, 0.5, 0.02, 0.02, "#FFF5DD", emit=0)
    # front door (left wall)
    box(-4.48, -1.6, 0, 0.08, 1.0, 2.1, "#7A4B2E", rough=0.6)
    sphere(-4.42, -1.25, 1.0, 0.04, "#C9A44C")
    box(-4.45, -0.7, 1.6, 0.06, 0.5, 0.06, "#3A2A20")                                      # coat hooks
    box(-4.38, -0.85, 1.0, 0.1, 0.35, 0.65, "#3557A8", bevel=0.04)                         # hanging coat (scrubs)
    plane_v(-2.5, 3.43, 1.05, 1.0, 2.1, "#1E2C36")                                          # doorway to hall
    # bathroom (x = 20)
    box(20, 0, -0.1, 3, 3, 0.1, "#DCE3E6", bevel=0)
    box(20, 1.55, 0, 3, 0.1, 2.6, "#BFD3D8", bevel=0)
    for i in range(10):
        box(20 - 1.5 + i * 0.3 + 0.15, 1.49, 0, 0.004, 0.01, 2.6, "#A9C0C6", bevel=0)
    box(20, 1.25, 0.8, 0.8, 0.5, 0.15, "#F4F4F4", rough=0.2)
    cyl(20, 1.3, 0, 0.12, 0.8, "#F4F4F4")
    box(20, 1.47, 1.2, 0.9, 0.04, 0.8, "#AFC6D0", rough=0.05, metal=0.6)                  # mirror
    box(-0.0 + 20, 1.47, 2.05, 0.9, 0.06, 0.05, "#FFF3D6", emit=6)
    light_point(20, 0.6, 2.3, "#FFF0D0", 60 if night else 80, 0.3)
    # lights
    if night:
        world("#2A3A66", 1.1)
        light_point(3.7, 2.0, 2.4, "#BFD8FF", 120, 0.4)                      # cold kitchen bulb
        light_area(-1.2, 3.2, 1.6, 1.8, 1.3, "#5B7BD6", 120, rot=(math.pi / 2, 0, 0))
        light_point(-1.0, -1.5, 2.3, "#FFB06A", 160, 1.0)                    # warm fill
        light_point(0.3, 2.6, 1.6, "#FFB765", 120, 0.3)
        light_point(-3.2, -1.0, 2.2, "#FFC080", 90, 0.6)                     # hallway bulb by the door
    else:
        world("#C9D6EA", 1.3 if tod == "day" else 1.1)
        light_area(-1.2, 3.25, 1.65, 1.8, 1.3, "#FFD2A0" if tod == "dawn" else "#FFF4E0", 600, rot=(math.pi / 2, 0, 0))
        light_point(-1.2, 2.6, 0.8, "#FFC88A" if tod == "dawn" else "#FFF4E0", 250, 0.8)
        light_point(1.5, -1.0, 2.4, "#FFE9C8", 250, 1.0)
        light_point(3.2, 1.2, 2.3, "#FFF0D8", 150, 0.8)
    MARKS.update(couch=(-1.1, 1.65), hall=(-2.4, 2.6), kitchen=(2.2, 1.4), stove=(2.3, 0.4), table=(1.4, -0.1),
                 table2=(0.7, 0.55), door=(-3.7, -1.3), doorin=(-2.3, 0.0), mirror=(20, 0.65))
    CAMS.update(couch=((-1.0, -3.3, 1.5), (-1.2, 2.2, 1.15), 28),
                kitchen=((0.2, -1.6, 1.55), (3.0, 1.6, 1.05), 30),
                table=((-0.9, -2.8, 1.5), (1.8, 1.0, 1.05), 32),
                door=((0.9, -1.5, 1.5), (-3.2, -0.3, 1.05), 28),
                mirror=((20, -1.2, 1.5), (20, 1.3, 1.25), 30),
                end=((-1.0, -3.3, 1.5), (-1.2, 2.2, 1.15), 28))


def set_kids_room(tod):
    room(4.2, 4, 2.6, "#E7A3A8", "#B08A6A", plank="#9C7658")
    window(0.9, 1.95, 1.0, 1.1, 1.0, tod, city=True)
    box(-1.0, 1.2, 0, 1.0, 1.7, 0.35, "#F2EDE2", rough=0.9)                       # bed
    box(-1.0, 1.2, 0.35, 0.95, 1.65, 0.12, "#7DB6E8", rough=0.95, bevel=0.04)     # blanket
    box(-1.0, 1.85, 0.45, 0.6, 0.3, 0.14, "#FFFFFF", rough=0.95, bevel=0.05)      # pillow
    box(-1.0, 2.0, 0, 1.0, 0.06, 0.8, "#C58A52")                                  # headboard
    for i, c in enumerate(["#F5C542", "#7BC67E", "#F07F6B", "#8E7BE0"]):          # crayon drawings on the wall
        plane_v(-1.6 + i * 0.42, 1.97, 1.45 + (i % 2) * 0.12, 0.32, 0.26, "#FAFAF5")
        plane_v(-1.6 + i * 0.42, 1.965, 1.45 + (i % 2) * 0.12, 0.18, 0.12, c)
    box(1.5, 1.6, 0, 0.6, 0.4, 0.7, "#F2EDE2")                                    # toy chest
    sphere(1.35, 1.6, 0.82, 0.12, "#F07F6B")
    sphere(1.6, 1.55, 0.8, 0.1, "#7BC67E")
    lamp_table(0.25, 1.75, 0, on=tod == "night", power=18)
    sphere(0.25, 1.75, 0.15, 0.0001, "#FFFFFF")
    for i in range(5):                                                             # star night-light glow
        sphere(-1.6 + i * 0.35, 1.96, 2.2 - (i % 2) * 0.12, 0.04, "#FFF2A8", emit=5 if tod == "night" else 0.5)
    if tod == "night":
        world("#1A1E36", 0.3)
        light_point(0.25, 1.6, 0.5, "#FFB36B", 30, 0.3)
        light_area(0.9, 1.8, 1.5, 1.1, 1.0, "#4E6BC9", 20, rot=(math.pi / 2, 0, 0))
    else:
        world("#C9D8EE", 0.6)
        light_area(0.9, 1.8, 1.5, 1.1, 1.0, "#FFF0D8", 160, rot=(math.pi / 2, 0, 0))
        light_point(0, 0, 2.3, "#FFF0D8", 60, 0.6)
    MARKS.update(floor=(0.3, 0.5), bed=(-1.0, 0.7))
    CAMS.update(bed=((0.0, -2.6, 1.3), (-0.2, 1.2, 0.95), 32))


def set_owen_room(tod):
    room(4.4, 4, 2.6, "#3E5E52", "#A0805E", plank="#8C6D4E")
    window(-1.0, 1.95, 1.05, 1.0, 1.0, tod)
    box(0.9, 1.6, 0, 1.4, 0.6, 0.74, "#C9A57A")                                   # desk
    lamp_table(1.4, 1.7, 0.74, on=True, power=30)
    for i in range(6):                                                             # comic notebooks
        box(0.4 + i * 0.12, 1.65, 0.74, 0.1, 0.3, 0.03 + 0.012 * i, ["#E86A3A", "#3A7BE8", "#F2C14E"][i % 3])
    for i, (px, pz) in enumerate([(0.3, 1.7), (0.95, 1.85), (1.55, 1.65)]):       # comic pages on the wall
        plane_v(px, 1.97, pz, 0.42, 0.56, "#FAF6EC")
        for j in range(3):
            plane_v(px, 1.965, pz + 0.17 - j * 0.17, 0.36, 0.13, ["#BFD7F2", "#F2D9BF", "#D7F2BF"][j])
    box(-1.5, 0.6, 0, 1.0, 1.9, 0.5, "#E8E2D6", rough=0.9)                        # bed
    box(-1.5, 0.6, 0.5, 0.95, 1.85, 0.12, "#3A5BA8", rough=0.95, bevel=0.04)
    box(-0.15, 1.75, 0, 0.5, 0.5, 1.6, "#6B4A33")                                 # bookcase
    for k in range(4):
        shelf_items(-0.15, 1.65, 0.1 + k * 0.38, 0.45, ["#C84B3A", "#3A7BE8", "#F2C14E", "#2F8F6B"], n=5, h=0.28)
    box(1.9, -0.6, 0, 0.08, 0.95, 2.05, "#EDE6DA")                               # door (right wall)
    sphere(1.84, -0.3, 1.0, 0.04, "#C9A44C")
    world("#2A3A66", 1.0)
    light_point(0, 0, 2.3, "#FFE2B8", 120, 0.6)
    light_point(0.5, -1.2, 1.8, "#FFB070", 90, 0.8)
    light_area(-1.0, 1.8, 1.55, 1.0, 1.0, "#5B7BD6", 80, rot=(math.pi / 2, 0, 0))
    MARKS.update(desk=(0.7, 0.8), door=(1.45, -0.6))
    CAMS.update(desk=((-0.6, -2.4, 1.45), (0.9, 1.2, 1.05), 30),
                door=((-1.6, -1.8, 1.5), (1.4, -0.2, 1.05), 32))


def set_corridor(tod):
    room(4.0, 16, 3.0, "#D8D2C4", "#C9C1AE", ceil="#E9E6DE")
    for i in range(14):                                                           # floor tiles stripe
        box(0, -7.5 + i * 1.15, -0.098, 4.0, 0.03, 0.1, "#B3AA95", bevel=0)
    cols = ["#3A6FC9", "#2D5DB0"]
    for side in (-1, 1):
        for i in range(22):
            y = -7 + i * 0.62
            box(side * 1.78, y, 0, 0.42, 0.6, 1.9, cols[i % 2], rough=0.35, metal=0.3, bevel=0.01)
            box(side * 1.56, y, 1.5, 0.01, 0.3, 0.06, "#C9CDD6", bevel=0)
            for v in range(3):
                box(side * 1.565, y, 1.62 + v * 0.05, 0.005, 0.3, 0.015, "#1B2A4A", bevel=0)
        poster(side * 1.94, 3.2, 2.35, 0.9, 0.5, ["#F2C14E", "#C84B3A", "#FFFFFF"], axis="x")
    for i in range(7):                                                            # ceiling lights
        box(0, -6 + i * 2.2, 2.92, 0.5, 1.2, 0.05, "#FFFFFF", emit=6, bevel=0)
        light_area(0, -6 + i * 2.2, 2.85, 0.5, 1.2, "#F4F8FF", 160)
    plane_v(0, 7.95, 1.3, 2.0, 2.6, "#BFE3FF", emit=2.5)                         # end window
    world("#DDE6F0", 0.7)
    MARKS.update(center=(0, -1.5), left=(-0.8, 0.2), locker=(-1.25, 1.2), right=(0.7, -0.4))
    CAMS.update(wide=((0, -6.5, 1.55), (0, 4, 1.3), 30),
                lockers=((0.6, -3.6, 1.5), (-0.6, 1.8, 1.1), 34))


def set_classroom(tod):
    room(8, 7, 2.9, "#E9D9B8", "#9C8A72")
    box(0, 3.43, 0.9, 3.6, 0.04, 1.3, "#F7F7F2", rough=0.2)                     # whiteboard
    box(0, 3.4, 0.85, 3.7, 0.1, 0.05, "#9AA0A8")
    for i in range(3):                                                           # equation lines on the board
        box(-1.1 + i * 0.25, 3.40, 1.6 - i * 0.22, 1.4 - i * 0.3, 0.005, 0.04, "#2A4FA8", bevel=0)
    box(2.4, 2.6, 0, 1.4, 0.7, 0.76, "#8A5A3B")                                  # teacher desk
    for wx in (-3.0, 3.0):
        window(wx, 3.45, 1.0, 1.0, 1.3, tod, city=False)
    for wx in (-2.5, 0.0, 2.5):                                                  # windows on left wall (sun)
        pass
    for r in range(3):
        for c in range(4):
            x, y = -2.4 + c * 1.6, 1.2 - r * 1.3
            table(x, y, 0.9, 0.55, h=0.72, col="#D8B98A", legs="#4A4A52")
            chair(x, y - 0.45, col="#3A6FC9", face=1)
    poster(-3.2, 3.42, 1.8, 0.7, 0.9, ["#2F8F6B", "#F2C14E", "#FFFFFF"])
    sphere(3.4, 3.35, 2.3, 0.2, "#FFFFFF")                                       # clock
    world("#E6EEF8", 0.8)
    sun((math.radians(50), 0, math.radians(20)), "#FFF1D6", 3.5)
    light_point(0, 0, 2.7, "#FFF6E6", 150, 1.0)
    MARKS.update(board=(1.2, 2.5), desk=(-0.8, -0.4))
    CAMS.update(front=((0.2, -3.2, 1.6), (0.3, 2.2, 1.2), 28))


def set_cafeteria(tod):
    room(10, 8, 3.0, "#F0CF8E", "#D7D2C6", ceil="#ECE8DE")
    for r in range(2):
        for c in range(3):
            x, y = -3 + c * 3, 1.5 - r * 2.4
            box(x, y, 0.72, 2.2, 0.8, 0.05, "#E25F3B", rough=0.4)
            box(x, y, 0, 0.1, 0.1, 0.72, "#4A4A52", bevel=0)
            for s in (-1, 1):
                box(x, y + s * 0.65, 0.42, 2.0, 0.3, 0.05, "#E25F3B", rough=0.4)
    box(0, 3.6, 0, 6, 0.8, 1.0, "#B9C0C8", metal=0.5, rough=0.3)                 # serving counter
    for i in range(6):
        box(-2.5 + i, 3.6, 1.0, 0.7, 0.5, 0.1, "#8D949C", metal=0.6, rough=0.2)
    for wx in (-3.0, 3.0):
        window(wx, 3.95, 1.4, 1.6, 1.2, "day", city=False)
    for i in range(4):
        light_area(-3 + i * 2, 0, 2.9, 1.2, 1.2, "#FFF6E2", 220)
    world("#E8EEF4", 0.7)
    MARKS.update(table=(0, -0.2), stand=(1.3, 0.3))
    CAMS.update(table=((0.3, -4.0, 1.55), (0.2, 1.5, 1.1), 32))


def set_park(tod):
    box(0, 0, -0.1, 40, 40, 0.1, "#5C8A4A", bevel=0)
    box(0, -1.2, -0.095, 40, 1.6, 0.1, "#B9A98A", bevel=0)                      # path
    box(0, 0.3, 0, 2.0, 0.5, 0.06, "#8A5A3B")                                    # bench
    box(0, 0.3, 0.42, 2.0, 0.5, 0.06, "#8A5A3B")
    box(0, 0.55, 0.5, 2.0, 0.06, 0.45, "#8A5A3B")
    for s in (-0.9, 0.9):
        box(s, 0.3, 0, 0.08, 0.5, 0.45, "#2E2E36", bevel=0)
    for (tx, ty, s) in [(-4, 4, 1.2), (3.5, 5, 1.4), (-1.5, 9, 1.6), (6, 2, 1.0), (-7, 1, 1.1), (1.5, 12, 1.8)]:
        cyl(tx, ty, 0, 0.12 * s, 2.0 * s, "#5B3A26")
        sphere(tx, ty, 2.3 * s, 1.1 * s, "#2F6B4A", rough=0.9)
        sphere(tx + 0.4 * s, ty - 0.2, 2.0 * s, 0.8 * s, "#3D7F55", rough=0.9)
    cyl(2.2, 0.4, 0, 0.05, 3.2, "#2E2E36")                                       # lamp post
    sphere(2.2, 0.4, 3.3, 0.18, "#FFE2A0", emit=8)
    light_point(2.2, 0.4, 3.2, "#FFC27A", 220, 0.2)
    box(0, 25, 0, 60, 1, 6, "#3B4A6B", bevel=0)                                   # far city silhouette
    world("#E9876B", 1.0)
    sun((math.radians(82), 0, math.radians(160)), "#FFB37A", 2.0)
    MARKS.update(bench_l=(-0.55, -0.05), bench_r=(0.55, -0.05))
    CAMS.update(bench=((0.0, -4.5, 1.35), (0.0, 1.0, 1.0), 34))


def set_street(tod):
    box(0, 0, -0.1, 60, 60, 0.1, "#55555C", bevel=0)
    box(0, 0, -0.08, 60, 3.0, 0.1, "#9A968E", bevel=0)                           # sidewalk
    for i in range(14):                                                          # buildings
        x = -26 + i * 4.0
        h = 5 + (i * 7) % 6
        box(x, 4.5, 0, 3.8, 3, h, ["#B5473A", "#8E6E5A", "#C9A57A", "#6B5A7A"][i % 4], bevel=0.02)
        for fy in range(int(h / 1.4)):
            for fx in range(2):
                box(x - 0.8 + fx * 1.6, 2.98, 1.0 + fy * 1.4, 0.7, 0.02, 0.8, "#FFD8A0" if (i + fx + fy) % 3 == 0 else "#3A4660",
                    emit=1.5 if (i + fx + fy) % 3 == 0 else 0, bevel=0)
    for i in range(6):
        cyl(-12 + i * 5, 1.6, 0, 0.05, 3.0, "#2E2E36")
    world("#F2A77A", 0.9)
    sun((math.radians(80), 0, math.radians(120)), "#FFB37A", 2.5)
    MARKS.update(center=(0, -6.0))
    CAMS.update(run=((0.0, -13.0, 1.6), (0.0, 2.0, 2.6), 30))


def set_shop(tod):
    room(8, 6, 2.8, "#F2EDE2", "#CFC8B8", ceil="#F4F2EC")
    box(2.2, 1.6, 0, 2.0, 0.7, 1.0, "#3A6FC9")                                   # counter
    box(2.2, 1.6, 1.0, 2.1, 0.75, 0.04, "#E8E2D6")
    box(2.7, 1.6, 1.04, 0.4, 0.35, 0.25, "#2A2A30")                              # till
    for r in range(4):                                                           # shelves on back wall
        box(-1.4, 2.8, 0.3 + r * 0.5, 3.6, 0.4, 0.04, "#C9CDD6", metal=0.4)
        shelf_items(-1.4, 2.8, 0.34 + r * 0.5, 3.4, ["#E25F3B", "#F2C14E", "#3A7BE8", "#2F8F6B", "#E86A92"], n=14)
    box(-3.75, 0.5, 0, 0.5, 2.0, 2.0, "#DDE3EA", rough=0.1, metal=0.2)          # drinks fridge
    box(-3.5, 0.5, 0.1, 0.02, 1.8, 1.8, "#BFE3FF", emit=1.2, bevel=0)
    for k in range(4):                                                           # shoe rack
        box(0.5, 2.2, 0.2 + k * 0.35, 1.0, 0.35, 0.03, "#8A5A3B")
        for j in range(3):
            box(0.2 + j * 0.3, 2.2, 0.23 + k * 0.35, 0.22, 0.12, 0.1, ["#F28AB0", "#3A7BE8", "#FFFFFF"][j])
    box(0, -2.95, 0, 1.2, 0.05, 2.2, "#BFE3FF", emit=1.5)                        # glass door
    for i in range(3):
        light_area(-2 + i * 2, 0, 2.75, 1.0, 1.0, "#FFF6E6", 220)
    world("#EEF2F6", 0.6)
    MARKS.update(counter=(2.2, 2.25), aisle=(0.0, 0.4), aisle2=(-0.8, 0.0))
    CAMS.update(counter=((-0.4, -2.6, 1.5), (1.2, 1.8, 1.1), 32))


SETS = dict(flat=set_flat, kids_room=set_kids_room, owen_room=set_owen_room, corridor=set_corridor,
            classroom=set_classroom, cafeteria=set_cafeteria, park=set_park, street=set_street, shop=set_shop)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    st, cam_name, tod, out, marks_out = argv
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    SETS[st](tod)
    loc, tgt, lens = CAMS[cam_name]
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.object
    d = Vector(tgt) - Vector(loc)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cam.data.sensor_width = 36
    sc.camera = cam
    sc.render.engine = "BLENDER_EEVEE"
    ee = sc.eevee
    ee.taa_render_samples = 48
    ee.use_gtao = True
    ee.gtao_distance = 0.8
    ee.use_bloom = True
    ee.bloom_intensity = 0.04
    ee.use_soft_shadows = True
    ee.shadow_cube_size = "1024"
    ee.shadow_cascade_size = "2048"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Punchy"
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
    # marks: floor point and a point 1 m up -> pixel feet position and pixels per metre (full plate size)
    res = {}
    for name, (mx, my) in MARKS.items():
        p0 = world_to_camera_view(sc, cam, Vector((mx, my, 0)))
        p1 = world_to_camera_view(sc, cam, Vector((mx, my, 1)))
        if p0.z <= 0:
            continue
        res[name] = dict(x=round(p0.x * W, 1), y=round((1 - p0.y) * H, 1), ppm=round((p0.y - p1.y) * -H, 1))
    json.dump(res, open(marks_out, "w"), indent=1)


main()
