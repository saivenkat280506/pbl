"""Step 2 — Realistic grass terrain (expanded ground plane)."""
import os, sys
import bpy
sys.path.insert(0, os.path.dirname(__file__))
from _common import scene, save, proc_ground

M_GRASS = proc_ground("CampusGrass", (0.04, 0.12, 0.03), (0.10, 0.24, 0.06), 26, 0.06)
ground = bpy.data.objects.get("Ground_Plane")
if ground:
    ground.data.materials.clear()
    ground.data.materials.append(M_GRASS)
    ground.scale = (2.2, 2.2, 1.0)

s = scene()
s["campus_step"] = 2
print("STEP 2 done — grass terrain")
save()
