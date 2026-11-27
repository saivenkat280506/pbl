import bpy
from collections import defaultdict

print("FILE", bpy.data.filepath)
print("FRAMES", bpy.context.scene.frame_start, bpy.context.scene.frame_end, "cam", bpy.context.scene.camera.name if bpy.context.scene.camera else None)
print("ENGINE", bpy.context.scene.render.engine)
print("--- collections ---")
for c in bpy.data.collections:
    print(" COL", c.name, len(c.objects))
print("--- objects ---")
by = defaultdict(list)
for o in bpy.data.objects:
    loc = tuple(round(v, 3) for v in o.location)
    dim = tuple(round(v, 3) for v in o.dimensions)
    hid = "H" if o.hide_render else ""
    print(f"{o.type:6} {hid:1} {o.name:48} loc={loc} dim={dim}")
print("--- world ---")
w = bpy.context.scene.world
if w and w.use_nodes:
    for n in w.node_tree.nodes:
        print(" WNODE", n.type, n.name)
print("--- lights ---")
for o in bpy.data.objects:
    if o.type == "LIGHT":
        print(o.name, o.data.type, "energy", o.data.energy, "loc", tuple(round(v,2) for v in o.location))
