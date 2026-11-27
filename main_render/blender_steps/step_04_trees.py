"""Step 4 — Dense perimeter trees (reference campus tree belt)."""
import os, sys, random
import bpy
sys.path.insert(0, os.path.dirname(__file__))
from _common import scene, save, new_mat, mesh_cyl, mesh_ico, link, get_coll

random.seed(42)
M_TRUNK = new_mat("TreeTrunk", (0.11, 0.05, 0.02), rough=0.92)
M_CA = new_mat("CanopyA", (0.03, 0.12, 0.04), rough=0.9)
M_CB = new_mat("CanopyB", (0.06, 0.20, 0.06), rough=0.88)
M_CC = new_mat("CanopyC", (0.12, 0.30, 0.08), rough=0.86)

KEEPOUT = [
    (-17, -11, -9, -3), (-5, -3.5, 1, 0), (-9, 5, 9, 13),
    (12, -2, 18, 4), (-15, -9, -1, -0.5),
]


def blocked(x, y, pad=1.0):
    for x0, y0, x1, y1 in KEEPOUT:
        if x0 - pad <= x <= x1 + pad and y0 - pad <= y <= y1 + pad:
            return True
    return False


def tree_at(name, x, y, s):
    parts = []
    parts.append(mesh_cyl(f"{name}_tr", (x, y, 0.9 * s), 0.13 * s, 1.6 * s, M_TRUNK, 8))
    for i, (dx, dy, dz, r, mat, sc) in enumerate([
        (0, 0, 2.1, 1.0, M_CA, (1.1, 1.0, 0.82)),
        (0.5, 0.15, 2.2, 0.65, M_CB, (1.05, 0.92, 0.78)),
        (-0.42, 0.2, 2.05, 0.68, M_CC, (0.95, 1.05, 0.75)),
        (0.06, -0.48, 2.35, 0.55, M_CB, (1.0, 1.0, 0.72)),
    ]):
        parts.append(mesh_ico(f"{name}_c{i}", (x + dx * s, y + dy * s, dz * s), r * s, mat, sc, 2))
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    parts[0].name = name


positions = []
for x in [i * 1.6 for i in range(-16, 17)]:
    positions.append((x + random.uniform(-0.4, 0.4), -21.5 + random.uniform(-0.5, 0.5), random.uniform(1.4, 2.2)))
    positions.append((x + random.uniform(-0.4, 0.4), 23.0 + random.uniform(-0.5, 0.5), random.uniform(1.4, 2.2)))
for y in [i * 1.7 for i in range(-12, 14)]:
    positions.append((-26.5 + random.uniform(-0.5, 0.5), y, random.uniform(1.3, 2.1)))
    positions.append((26.0 + random.uniform(-0.5, 0.5), y, random.uniform(1.3, 2.1)))
    positions.append((33.5 + random.uniform(-0.6, 0.6), y * 1.05, random.uniform(1.5, 2.4)))
for _ in range(180):
    x, y = random.uniform(-38, 38), random.uniform(-32, 34)
    if abs(x) < 17 and -13 < y < 15:
        continue
    positions.append((x, y, random.uniform(1.2, 2.3)))

n = 0
for x, y, s in positions:
    if blocked(x, y):
        continue
    tree_at(f"CampusTree_{n:03d}", x, y, s)
    n += 1

for o in bpy.data.objects:
    if "_Tree_" in o.name and o.name.startswith("Building_"):
        o.hide_render = True
        o.hide_viewport = True

s = scene()
s["campus_step"] = 4
print("STEP 4 done —", n, "trees")
save()
