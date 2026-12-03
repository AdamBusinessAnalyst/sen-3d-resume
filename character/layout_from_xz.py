import json
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
glb, out = argv[0], argv[1]
spots = json.loads(argv[2])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
pts = [o.matrix_world @ Vector(c) for o in bpy.context.scene.objects if o.type == "MESH" and "eye" not in o.name.lower() for c in o.bound_box]
lo = Vector([min(p[i] for p in pts) for i in range(3)])
hi = Vector([max(p[i] for p in pts) for i in range(3)])
mid, half = (lo + hi) / 2, (hi - lo) / 2
layout = [[round((x - mid.x) / half.x, 4), round((z - mid.z) / half.z, 4), size] for x, z, size in spots]
json.dump(layout, open(out, "w"))
print("bbox", tuple(lo), tuple(hi), "layout", layout)
