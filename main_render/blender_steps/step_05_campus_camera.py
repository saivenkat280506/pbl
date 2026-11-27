"""Step 5 — Walkways, connected campus massing, materials, angled camera."""
import os, sys, math
import bpy
sys.path.insert(0, os.path.dirname(__file__))
from _common import scene, save, proc_ground, new_mat, mesh_cube, aim_cam, link

M_CONC = proc_ground("WalkConcrete", (0.40, 0.39, 0.36), (0.54, 0.52, 0.48), 14, 0.02)
M_WALL = new_mat("CampusPlaster", (0.78, 0.58, 0.36), rough=0.58)
M_ROOF = new_mat("CampusRoof", (0.42, 0.38, 0.32), rough=0.78)
M_TERRA = new_mat("CampusParapet", (0.40, 0.15, 0.08), rough=0.72)
M_GLASS = new_mat("CampusGlass", (0.06, 0.11, 0.15), rough=0.06, emit=(0.65, 0.45, 0.20), emit_str=0.45)
M_FRAME = new_mat("CampusFrame", (0.13, 0.11, 0.09), rough=0.35, metal=0.2)
M_PLINTH = new_mat("CampusPlinth", (0.44, 0.36, 0.26), rough=0.72)

# Internal walkway grid (reference paved paths)
mesh_cube("Walk_MainNS", (0, 5.2, 0.04), (1.0, 14, 0.05), M_CONC, 0.02)
mesh_cube("Walk_MainEW", (0, 8.8, 0.04), (16, 0.9, 0.05), M_CONC, 0.02)
mesh_cube("Walk_A", (-5.0, 6.2, 0.04), (0.85, 5.5, 0.05), M_CONC)
mesh_cube("Walk_B", (0.0, 6.2, 0.04), (0.85, 5.5, 0.05), M_CONC)
mesh_cube("Walk_C", (5.2, 6.2, 0.04), (0.85, 5.5, 0.05), M_CONC)
mesh_cube("Plaza", (0, 4.2, 0.035), (5.5, 1.3, 0.04), M_CONC)

# Connect A-B-C into one campus block silhouette (additive, originals untouched)
mesh_cube("Wing_AB", (-2.5, 8.7, 1.1), (2.8, 2.2, 2.2), M_WALL, 0.04)
mesh_cube("Wing_BC", (2.6, 8.85, 1.1), (2.8, 2.2, 2.2), M_WALL, 0.04)
mesh_cube("Wing_North", (0.0, 12.5, 1.2), (14.5, 3.5, 2.4), M_WALL, 0.05)
mesh_cube("Wing_NorthRoof", (0.0, 12.5, 2.55), (14.2, 3.2, 0.12), M_ROOF)
mesh_cube("Wing_West", (-9.5, 8.5, 1.0), (3.0, 5.0, 2.0), M_WALL, 0.04)
mesh_cube("Wing_East", (9.8, 8.5, 1.0), (3.0, 5.0, 2.0), M_WALL, 0.04)
mesh_cube("RoofDeck_Union", (0.0, 9.0, 2.45), (12.0, 6.5, 0.1), M_ROOF)

# Rooftop solar on center wing (reference) — decorative duplicate, ground array unchanged
M_SOLAR = new_mat("RoofSolar", (0.03, 0.08, 0.28), rough=0.1, metal=0.4)
M_ALU = new_mat("RoofSolarFrame", (0.58, 0.60, 0.62), rough=0.3, metal=0.85)
for i, (ox, oy) in enumerate([(0, 0), (1.3, 0), (2.6, 0), (0, 0.9), (1.3, 0.9), (2.6, 0.9)]):
    mesh_cube(f"RoofPV_{i}", (ox, 12.8 + oy, 2.72), (1.15, 0.75, 0.04), M_SOLAR)
    mesh_cube(f"RoofPVFrame_{i}", (ox, 12.8 + oy, 2.68), (1.22, 0.82, 0.02), M_ALU)

# Building material pass
for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    n = o.name
    if n.endswith("_Walls") or "_Column" in n or "_Pediment" in n or "_Cupola" in n:
        o.data.materials.clear(); o.data.materials.append(M_WALL)
    elif "_Roof_Deck" in n or "_Parapet" in n:
        o.data.materials.clear(); o.data.materials.append(M_TERRA if "_Parapet" in n else M_ROOF)
    elif "_Plinth" in n or "_Step_" in n:
        o.data.materials.clear(); o.data.materials.append(M_PLINTH)
    elif "WinPane" in n:
        o.data.materials.clear(); o.data.materials.append(M_GLASS)
    elif "WinFrame" in n:
        o.data.materials.clear(); o.data.materials.append(M_FRAME)
    elif n.endswith("_Lawn"):
        o.data.materials.clear(); o.data.materials.append(proc_ground("Lawn", (0.06, 0.18, 0.04), (0.14, 0.30, 0.08)))

# Angled aerial camera matching reference composition
old = bpy.data.objects.get("CAM_AERIAL_ANGLED")
if old:
    bpy.data.objects.remove(old, do_unlink=True)
data = bpy.data.cameras.new("CAM_AERIAL_ANGLED")
cam = bpy.data.objects.new("CAM_AERIAL_ANGLED", data)
scene().collection.objects.link(cam)
cam.location = (30.0, -36.0, 34.0)
data.lens = 36
data.clip_end = 500
aim_cam(cam, (0.0, 5.0, 1.5))
scene().camera = cam

s = scene()
s.render.resolution_x = 1920
s.render.resolution_y = 1080
s["campus_step"] = 5
print("STEP 5 done — walkways, campus massing, angled camera")
save()
