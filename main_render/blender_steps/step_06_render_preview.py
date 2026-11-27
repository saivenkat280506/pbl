"""Render angled preview from main_render scene."""
import os, sys
import bpy
sys.path.insert(0, os.path.dirname(__file__))
from _common import scene, ROOT

out_dir = os.path.join(ROOT, "renders")
os.makedirs(out_dir, exist_ok=True)
s = scene()
cam = bpy.data.objects.get("CAM_AERIAL_ANGLED") or bpy.data.objects.get("Main_Camera")
s.camera = cam
s.frame_set(5100)
bpy.context.view_layer.update()
s.render.engine = "BLENDER_EEVEE"
s.render.resolution_percentage = 100
s.render.image_settings.file_format = "PNG"
if hasattr(s.eevee, "taa_render_samples"):
    s.eevee.taa_render_samples = 32
path = os.path.join(out_dir, "angled_campus_preview.png")
s.render.filepath = path
bpy.ops.render.render(write_still=True)
print("RENDERED", path)
