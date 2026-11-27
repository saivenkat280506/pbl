"""Step 1 — Golden-hour sky, warm sun, exposure (reference angled view)."""
import math, os, sys
import bpy
sys.path.insert(0, os.path.dirname(__file__))
from _common import scene, save

s = scene()
w = s.world or bpy.data.worlds.new("World")
s.world = w
w.use_nodes = True
nt = w.node_tree
nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputWorld")
bg = nt.nodes.new("ShaderNodeBackground")
sky = nt.nodes.new("ShaderNodeTexSky")
sky.sky_type = "MULTIPLE_SCATTERING"
if hasattr(sky, "sun_elevation"):
    sky.sun_elevation = math.radians(35)
    sky.sun_rotation = math.radians(-25)
if hasattr(sky, "sun_intensity"):
    sky.sun_intensity = 1.2
bg.inputs["Strength"].default_value = 0.55
nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

sun = bpy.data.objects.get("Light_Sun_Key")
if sun:
    sun.rotation_euler = (math.radians(50), math.radians(-6), math.radians(-35))
    sun.data.energy = 5.8
    if hasattr(sun.data, "angle"):
        sun.data.angle = math.radians(0.45)
    if hasattr(sun.data, "color"):
        sun.data.color = (1.0, 0.88, 0.72)
fill = bpy.data.objects.get("Light_Fill")
if fill:
    fill.data.energy = 60
rim = bpy.data.objects.get("Light_Rim")
if rim:
    rim.data.energy = 40

s.render.engine = "BLENDER_EEVEE"
ee = s.eevee
if hasattr(ee, "use_gtao"):
    ee.use_gtao = True
if hasattr(ee, "use_bloom"):
    ee.use_bloom = False
s.view_settings.view_transform = "AgX"
s.view_settings.look = "AgX - Medium High Contrast"
s.view_settings.exposure = -0.2
s.view_settings.gamma = 1.08
s["campus_step"] = 1
print("STEP 1 done — golden-hour lighting")
save()
