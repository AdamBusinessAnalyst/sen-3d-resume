import argparse
import math
import sys
from dataclasses import dataclass
from typing import List, Tuple

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree

Vec3 = Tuple[float, float, float]


@dataclass
class Look:
    skin: str = "#E8B898"
    hair: str = "#3A2A20"
    brow: str = "#2E2119"
    iris: str = "#5B7FA6"
    shirt: str = "#28282A"
    mouth: str = "#7A3030"
    laptop_color: str = "#4A4E55"
    eye_size: float = 0.2
    beard: bool = False
    laptop: bool = False


argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
p = argparse.ArgumentParser()
p.add_argument("--out", required=True)
p.add_argument("--preview")
for field, default in Look.__dataclass_fields__.items():
    if isinstance(default.default, bool):
        p.add_argument(f"--{field}", action="store_true")
    else:
        p.add_argument(f"--{field.replace('_', '-')}", type=type(default.default), default=default.default)
args = p.parse_args(argv)
look = Look(**{k: getattr(args, k) for k in Look.__dataclass_fields__})

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def lin(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def material(name: str, hex_color: str, rough: float = 0.55) -> bpy.types.Material:
    h = hex_color.lstrip("#")
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*[lin(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)], 1)
    bsdf.inputs["Roughness"].default_value = rough
    return m


SKIN = material("skin", look.skin, 0.5)
HAIR = material("hair", look.hair, 0.6)
BROW = material("brow", look.brow, 0.7)
SHIRT = material("shirt", look.shirt, 0.85)
MOUTH = material("mouth", look.mouth, 0.6)
SCLERA = material("sclera", "#F4F1EC", 0.25)
IRIS = material("iris", look.iris, 0.3)
PUPIL = material("pupil", "#0E0B0A", 0.2)
GLINT = material("glint", "#FFFFFF", 0.1)


def finish(o: bpy.types.Object, mats: List[bpy.types.Material]) -> bpy.types.Object:
    for m in mats:
        o.data.materials.append(m)
    for poly in o.data.polygons:
        poly.use_smooth = True
    return o


def sphere_mesh(name: str, radii: Vec3, segments: int = 48, rings: int = 32) -> bpy.types.Object:
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=rings, radius=1.0)
    bmesh.ops.scale(bm, vec=Vector(radii), verts=bm.verts)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    return o


def ellipsoid(name: str, loc: Vec3, radii: Vec3, mat: bpy.types.Material, rot: Vec3 = (0, 0, 0), segments: int = 32, rings: int = 20) -> bpy.types.Object:
    o = sphere_mesh(name, radii, segments, rings)
    o.data.transform(Euler(rot).to_matrix().to_4x4())
    o.location = loc
    return finish(o, [mat])


# Head ---------------------------------------------------------------------
HEAD_R = (1.0, 0.95, 1.12)
head = sphere_mesh("head", HEAD_R, 96, 64)
for v in head.data.vertices:
    if v.co.z < 0:
        t = -v.co.z / HEAD_R[2]
        v.co.x *= 1 - 0.2 * t * t
        v.co.y *= 1 - 0.05 * t * t
finish(head, [SKIN])

bpy.context.view_layer.update()
tree = BVHTree.FromObject(head, bpy.context.evaluated_depsgraph_get())


def surface(x: float, z: float) -> Tuple[Vector, Vector]:
    loc, normal, _, _ = tree.ray_cast(Vector((x, -5, z)), Vector((0, 1, 0)))
    return loc, normal


def wrap_to_face(o: bpy.types.Object, lift: float) -> None:
    mw = o.matrix_world.copy()
    inv = mw.inverted()
    for v in o.data.vertices:
        w = mw @ v.co
        loc, _ = surface(w.x, w.z)
        if loc is None:
            continue
        w.y = loc.y + (w.y - o.location.y) - lift
        v.co = inv @ w


# Eyes ---------------------------------------------------------------------
re = look.eye_size
for side, tag in ((-1, "R"), (1, "L")):
    loc, _ = surface(side * 0.37, 0.06)
    centre = loc + Vector((0, re * 0.42, 0))

    eye = sphere_mesh(f"eye_{tag}", (re, re, re), 48, 36)
    eye.data.transform(Matrix.Rotation(math.radians(90), 4, "X"))
    finish(eye, [SCLERA, IRIS, PUPIL])
    for poly in eye.data.polygons:
        ang = math.degrees(math.acos(max(-1.0, min(1.0, -poly.center.normalized().y))))
        poly.material_index = 2 if ang < 13 else 1 if ang < 29 else 0
    eye.location = centre

    lid_r = re * 1.06
    lid = sphere_mesh(f"lid_{tag}", (lid_r, lid_r, lid_r), 48, 36)
    bm = bmesh.new()
    bm.from_mesh(lid.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < lid_r * 0.6 - 0.12 * v.co.x * side], context="VERTS")
    bm.to_mesh(lid.data)
    bm.free()
    lid.location = centre
    finish(lid, [SKIN])
    sol = lid.modifiers.new("thick", "SOLIDIFY")
    sol.thickness = 0.025

    d = Vector((0.3, -1, 0.42)).normalized()
    ellipsoid(f"glint_{tag}", tuple(centre + d * re * 0.99), (re * 0.13, re * 0.04, re * 0.1), GLINT,
              rot=(math.radians(-20), 0, math.radians(15)))

    brow = ellipsoid(f"brow_{tag}", (side * 0.37, 0, 0.37), (0.19, 0.035, 0.045), BROW,
                     rot=(0, math.radians(-7 * side), 0))
    wrap_to_face(brow, 0.012)

    ellipsoid(f"ear_{tag}", (side * 0.95, 0.06, -0.04), (0.09, 0.17, 0.24), SKIN,
              rot=(0, 0, math.radians(18 * side)))

# Nose and mouth ----------------------------------------------------------
nloc, _ = surface(0, -0.16)
ellipsoid("nose", tuple(nloc + Vector((0, 0.035, 0))), (0.12, 0.1, 0.095), SKIN)

me = bpy.data.meshes.new("mouth")
bm = bmesh.new()
ring_r, tube_r, span = 0.22, 0.032, math.radians(62)
rings: List[List[bmesh.types.BMVert]] = []
steps = 32
for i in range(steps + 1):
    a = -span + 2 * span * i / steps
    c = Vector((ring_r * math.sin(a), 0, -ring_r * math.cos(a)))
    nrm = -c.normalized()
    binorm = Vector((0, 1, 0))
    taper = 0.55 + 0.45 * math.sin(math.pi * i / steps)
    rings.append([bm.verts.new(c + (nrm * math.cos(2 * math.pi * k / 12) + binorm * math.sin(2 * math.pi * k / 12)) * tube_r * taper)
                  for k in range(12)])
for i in range(steps):
    for k in range(12):
        bm.faces.new((rings[i][k], rings[i][(k + 1) % 12], rings[i + 1][(k + 1) % 12], rings[i + 1][k]))
bm.faces.new(rings[0][::-1])
bm.faces.new(rings[-1])
bm.to_mesh(me)
bm.free()
mouth = bpy.data.objects.new("mouth", me)
scene.collection.objects.link(mouth)
mouth.location = (0, 0, -0.27)
finish(mouth, [MOUTH])
wrap_to_face(mouth, 0.0)

# Hair ---------------------------------------------------------------------
HAIR_R = (1.06, 1.02, 1.1)
HAIR_C = Vector((0, 0.03, 0.1))


def hairline(phi: float) -> float:
    c = math.cos(phi)
    base = 0.12 + (0.6 - 0.12) * c if c >= 0 else 0.12 + (-0.62 - 0.12) * -c
    fringe = 0.045 * math.sin(phi * 7) * max(c, 0) ** 2
    part = -0.08 * math.exp(-((phi - 0.55) ** 2) / 0.02)
    return base + fringe + part


COLS, ROWS = 160, 48
bm = bmesh.new()
grid: List[List[bmesh.types.BMVert]] = []
for j in range(ROWS):
    t = j / ROWS
    row = []
    for i in range(COLS):
        phi = -math.pi + 2 * math.pi * i / COLS
        h = hairline(phi)
        nz = h + (0.985 - h) * (1 - (1 - t) ** 1.6)
        rxy = math.sqrt(max(0.0, 1 - nz * nz))
        d = Vector((rxy * math.sin(phi), -rxy * math.cos(phi), nz))
        quiff = 0.13 * math.exp(-((phi + 0.3) ** 2) / 0.4 - ((nz - 0.8) ** 2) / 0.05)
        clumps = 0.022 * math.sin(phi * 13 + nz * 5) * min(1.0, t * 4) * rxy ** 2
        r = 1 + quiff + clumps
        row.append(bm.verts.new(Vector((d.x * r * HAIR_R[0], d.y * r * HAIR_R[1], d.z * r * HAIR_R[2]))))
    grid.append(row)
top = bm.verts.new(Vector((0, 0, HAIR_R[2] * 1.0)))
for j in range(ROWS - 1):
    for i in range(COLS):
        a, b = grid[j][i], grid[j][(i + 1) % COLS]
        c, d2 = grid[j + 1][(i + 1) % COLS], grid[j + 1][i]
        bm.faces.new((a, d2, c, b))
for i in range(COLS):
    bm.faces.new((grid[-1][i], top, grid[-1][(i + 1) % COLS]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new("hair")
bm.to_mesh(me)
bm.free()
hair = bpy.data.objects.new("hair", me)
scene.collection.objects.link(hair)
hair.location = HAIR_C
finish(hair, [HAIR])
sol = hair.modifiers.new("thick", "SOLIDIFY")
sol.thickness = 0.09
sol.offset = -1
bev = hair.modifiers.new("soft", "SUBSURF")
bev.levels = 1

if look.beard:
    beard = sphere_mesh("beard", (1, 1, 1), 96, 64)
    bm = bmesh.new()
    bm.from_mesh(beard.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > -0.18 or v.co.y > 0.15 or (abs(v.co.x) < 0.3 and v.co.z > -0.42)], context="VERTS")
    bm.to_mesh(beard.data)
    bm.free()
    for v in beard.data.vertices:
        t = max(0.0, -v.co.z)
        v.co.x *= HEAD_R[0] * (1 - 0.2 * t * t) + 0.02
        v.co.y *= HEAD_R[1] * (1 - 0.05 * t * t) + 0.02
        v.co.z *= HEAD_R[2] + 0.02
    finish(beard, [HAIR])
    beard.modifiers.new("thick", "SOLIDIFY").thickness = 0.03

# Neck and shirt -----------------------------------------------------------
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.36, depth=0.8, location=(0, 0.12, -1.15))
neck = bpy.context.object
neck.name = "neck"
finish(neck, [SKIN])

ellipsoid("shirt", (0, 0.14, -1.8), (1.6, 0.85, 0.6), SHIRT, segments=64, rings=32)
bpy.ops.mesh.primitive_torus_add(major_radius=0.37, minor_radius=0.06, location=(0, 0.12, -1.24))
collar = bpy.context.object
collar.name = "collar"
finish(collar, [SHIRT])

# Laptop (career stickers go on the back of the lid) ----------------------
if look.laptop:
    METAL = bpy.data.materials.new("laptop")
    METAL.use_nodes = True
    bsdf = next(n for n in METAL.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    h = look.laptop_color.lstrip("#")
    bsdf.inputs["Base Color"].default_value = (*[lin(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)], 1)
    bsdf.inputs["Metallic"].default_value = 0.6
    bsdf.inputs["Roughness"].default_value = 0.38

    def slab(name: str, size: Vec3, loc: Vec3, tilt_deg: float = 0.0) -> bpy.types.Object:
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
        o = bpy.context.object
        o.name = name
        o.scale = size
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        o.rotation_euler = (math.radians(tilt_deg), 0, 0)
        bev = o.modifiers.new("round", "BEVEL")
        bev.width = 0.03
        bev.segments = 4
        o.data.materials.append(METAL)
        for poly in o.data.polygons:
            poly.use_smooth = True
        return o

    LID_W, LID_H, LID_T, HINGE_Z, LID_Y = 1.9, 1.2, 0.05, -2.3, -1.3
    tilt = 12.0
    t = math.radians(tilt)
    centre = Vector((0, LID_Y, HINGE_Z)) + Vector((0, -math.sin(t), math.cos(t))) * LID_H / 2
    slab("lid", (LID_W, LID_T, LID_H), tuple(centre), tilt)
    slab("deck", (LID_W, 1.25, 0.06), (0, LID_Y + 0.62, HINGE_Z - 0.03))

# Export -------------------------------------------------------------------
for o in scene.objects:
    o.select_set(o.type == "MESH")
bpy.ops.export_scene.gltf(filepath=args.out, export_format="GLB", use_selection=True, export_apply=True,
                          export_cameras=False, export_lights=False)
print(f"wrote {args.out}")

if args.preview:
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.55, 0.6, 0.62, 1)
    bg.inputs["Strength"].default_value = 0.8
    scene.world = world
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 3.5
    sun.rotation_euler = (math.radians(50), math.radians(-10), math.radians(-35))
    scene.collection.objects.link(sun)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 70
    scene.collection.objects.link(cam)
    scene.camera = cam
    try:
        scene.render.engine = "BLENDER_EEVEE"
    except TypeError:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x, scene.render.resolution_y = 900, 1000
    target = Vector((0, 0, -0.35))
    for name, ang in (("front", 0), ("three-quarter", 35), ("side", 80), ("back", 160)):
        a = math.radians(ang)
        pos = target + Vector((9 * math.sin(a), -9 * math.cos(a), 0.4))
        cam.location = pos
        cam.rotation_euler = (target - pos).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = f"{args.preview}-{name}.png"
        bpy.ops.render.render(write_still=True)
    print("previews written")
