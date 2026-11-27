"""Step 3 — Ring roads + lane markings (reference perimeter road)."""
import os, sys
import bpy
sys.path.insert(0, os.path.dirname(__file__))
from _common import scene, save, proc_ground, new_mat, mesh_cube

M_ASPH = proc_ground("CampusAsphalt", (0.035, 0.038, 0.04), (0.075, 0.078, 0.08), 38, 0.012)
M_CURB = new_mat("CampusCurb", (0.50, 0.49, 0.45), rough=0.75)
M_MARK = new_mat("RoadMark", (0.84, 0.83, 0.76), rough=0.4)

mesh_cube("Road_S", (0, -18.5, 0.03), (54, 3.6, 0.06), M_ASPH, 0.06)
mesh_cube("Road_N", (0, 19.8, 0.03), (54, 3.6, 0.06), M_ASPH, 0.06)
mesh_cube("Road_W", (-24.0, 0.5, 0.03), (3.6, 40, 0.06), M_ASPH, 0.06)
mesh_cube("Road_E", (24.5, 0.5, 0.03), (3.6, 40, 0.06), M_ASPH, 0.06)
mesh_cube("Road_EOuter", (31.0, 0.5, 0.03), (5.0, 56, 0.06), M_ASPH, 0.06)
for i, x in enumerate(range(-22, 23, 4)):
    mesh_cube(f"MarkS_{i}", (x, -18.5, 0.061), (1.6, 0.14, 0.01), M_MARK)
    mesh_cube(f"MarkN_{i}", (x, 19.8, 0.061), (1.6, 0.14, 0.01), M_MARK)

s = scene()
s["campus_step"] = 3
print("STEP 3 done — roads")
save()
