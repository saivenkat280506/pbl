"""Step 4 (v2) — Replace blob trees with Poly Haven CC0 tree assets.

Uses real scanned broad-leaf tree models (island_tree_01/03, tree_small_02),
instanced around the campus perimeter with natural variation.
"""
import os
import sys
import random
import bpy
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(__file__))
from _common import ROOT, BLEND, scene, save, get_coll, aim_cam

random.seed(20260918)
ASSETS = os.path.join(ROOT, "assets", "trees")
TREES_COLL = "CAMPUS_TREES"
PROTO_COLL = "TREE_PROTOTYPES"

ASSET_SPECS = [
    ("island_tree_01", "island_tree_01_LOD0", 1.35),
    ("island_tree_03", "island_tree_03_LOD0", 1.55),
    ("tree_small_02", "tree_small_02_LOD0", 1.25),
]

KEEPOUT = [
    (-17.5, -11.5, -8.5, -2.5),
    (-5.0, -3.8, 1.2, 0.2),
    (-10.0, 5.0, 10.0, 13.5),
    (11.5, -2.5, 18.5, 4.5),
    (-14.5, -9.5, -1.0, -0.2),
    (-3.0, 2.5, 3.0, 7.5),
]


def blocked(x, y, pad=1.2):
    for x0, y0, x1, y1 in KEEPOUT:
        if x0 - pad <= x <= x1 + pad and y0 - pad <= y <= y1 + pad:
            return True
    return False


def ensure_coll(name, parent=None):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        (parent or scene().collection).children.link(c)
    return c


def clear_coll(name):
    c = bpy.data.collections.get(name)
    if not c:
        return
    for ob in list(c.objects):
        bpy.data.objects.remove(ob, do_unlink=True)


def append_object(blend_path, obj_name):
    before = set(bpy.data.objects)
    directory = blend_path + "/Object/"
    bpy.ops.wm.append(filepath=directory + obj_name, directory=directory, filename=obj_name)
    new = [o for o in bpy.data.objects if o not in before]
    if not new:
        raise RuntimeError(f"append failed: {obj_name} from {blend_path}")
    ob = new[0]
    # Apply geometry-nodes / modifiers so we get renderable mesh in target file.
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    for mod in list(ob.modifiers):
        try:
            bpy.ops.object.modifier_apply(modifier=mod.name)
        except Exception:
            pass
    if ob.type == "CURVE":
        try:
            bpy.ops.object.convert(target="MESH")
        except Exception:
            pass
    ob.select_set(False)
    return ob


def normalize_proto(ob):
    # Center XY, ground at Z=0
    deps = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(deps)
    bb = [ev.matrix_world @ Vector(c) for c in ev.bound_box]
    minx = min(v.x for v in bb)
    maxx = max(v.x for v in bb)
    miny = min(v.y for v in bb)
    maxy = max(v.y for v in bb)
    minz = min(v.z for v in bb)
    cx, cy = (minx + maxx) * 0.5, (miny + maxy) * 0.5
    ob.location.x -= cx
    ob.location.y -= cy
    ob.location.z -= minz
    return ob


# Remove old procedural trees
for ob in list(bpy.data.objects):
    if ob.name.startswith(("CampusTree_", "_proto_", "TreeProto_")):
        bpy.data.objects.remove(ob, do_unlink=True)

for o in bpy.data.objects:
    if "_Tree_" in o.name and o.name.startswith("Building_"):
        o.hide_render = True
        o.hide_viewport = True

proto_coll = ensure_coll(PROTO_COLL)
trees_coll = ensure_coll(TREES_COLL)
clear_coll(TREES_COLL)

prototypes = []
for asset_name, obj_name, base_scale in ASSET_SPECS:
    blend_path = os.path.join(ASSETS, asset_name, f"{asset_name}_1k.blend")
    if not os.path.isfile(blend_path):
        print("MISSING", blend_path)
        continue
    ob = append_object(blend_path, obj_name)
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    proto_coll.objects.link(ob)
    ob.name = f"TreeAsset_{asset_name}"
    normalize_proto(ob)
    ob.hide_render = True
    ob.hide_viewport = True
    prototypes.append((ob, base_scale))
    print("APPENDED", ob.name, tuple(round(v, 2) for v in ob.dimensions))

if not prototypes:
    raise SystemExit("No tree assets appended")

positions = []
# Road-edge tree avenues (reference: dense border planting)
for x in [i * 2.0 for i in range(-18, 19)]:
    positions.append((x + random.uniform(-0.6, 0.6), -21.0 + random.uniform(-0.8, 0.8), random.uniform(1.0, 1.6)))
    positions.append((x + random.uniform(-0.6, 0.6), 22.5 + random.uniform(-0.8, 0.8), random.uniform(1.0, 1.6)))
for y in [i * 2.1 for i in range(-13, 14)]:
    positions.append((-27.0 + random.uniform(-0.8, 0.8), y, random.uniform(1.0, 1.5)))
    positions.append((26.5 + random.uniform(-0.8, 0.8), y, random.uniform(1.0, 1.5)))
    positions.append((33.0 + random.uniform(-1.0, 1.0), y * 1.05, random.uniform(1.1, 1.7)))

# Outer grove fill
for _ in range(140):
    x = random.uniform(-40, 40)
    y = random.uniform(-34, 36)
    if abs(x) < 18 and -14 < y < 16:
        continue
    positions.append((x, y, random.uniform(0.95, 1.55)))

# Sparse inner accent trees (reference has a few near building edges, not covering facades)
for x, y, s in [
    (-12.5, 2.5, 1.1), (12.8, 3.0, 1.0), (-13.0, 12.5, 1.05), (13.2, 12.0, 1.0),
    (-16.0, 6.0, 1.15), (17.0, 7.0, 1.1), (9.5, -10.5, 0.95), (-9.0, -11.0, 0.95),
]:
    positions.append((x, y, s))

placed = 0
for i, (x, y, s_mul) in enumerate(positions):
    if blocked(x, y):
        continue
    proto, base_scale = prototypes[i % len(prototypes)]
    inst = bpy.data.objects.new(f"CampusTree_{i:03d}", proto.data)
    inst.location = (x, y, 0.0)
    sc = base_scale * s_mul * random.uniform(0.92, 1.08)
    inst.scale = (sc, sc, sc * random.uniform(0.95, 1.05))
    inst.rotation_euler = (0, 0, random.uniform(0, 6.283))
    trees_coll.objects.link(inst)
    placed += 1

# Ensure angled camera for preview
cam = bpy.data.objects.get("CAM_AERIAL_ANGLED")
if cam:
    scene().camera = cam

s = scene()
s["campus_step"] = "4_trees_assets"
print("STEP 4 v2 done —", placed, "asset trees,", len(prototypes), "prototypes")
save()
