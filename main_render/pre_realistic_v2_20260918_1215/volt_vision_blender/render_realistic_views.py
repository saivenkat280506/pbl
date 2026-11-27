import bpy, os
root = os.path.dirname(os.path.abspath(bpy.data.filepath))
out = os.path.join(root, "renders", "realistic")
os.makedirs(out, exist_ok=True)
s = bpy.context.scene
s.render.engine = "BLENDER_EEVEE"
s.render.resolution_x = 1920
s.render.resolution_y = 1080
s.render.resolution_percentage = 100
s.render.image_settings.file_format = "PNG"
if hasattr(s.eevee, "taa_render_samples"):
    s.eevee.taa_render_samples = 24
jobs = [
    ("CAM_TECHNICAL", 5100, "view_technical_balanced.png"),
    ("CAM_AERIAL_TOP", 5100, "view_aerial_top.png"),
    ("CAM_AERIAL_ANGLED", 5100, "view_aerial_angled.png"),
    ("Main_Camera", 180, "view_intro_solar.png"),
    ("Main_Camera", 5100, "view_maincam_balanced.png"),
]
for cam_name, frame, fname in jobs:
    cam = bpy.data.objects.get(cam_name)
    if cam is None:
        print("MISSING", cam_name)
        continue
    s.camera = cam
    s.frame_set(frame)
    bpy.context.view_layer.update()
    s.render.filepath = os.path.join(out, fname)
    print("RENDER", fname)
    bpy.ops.render.render(write_still=True)
print("DONE", out)
