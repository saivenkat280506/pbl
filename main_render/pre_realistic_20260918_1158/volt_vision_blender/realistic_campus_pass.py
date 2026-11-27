"""Add a realistic campus environment to solar_management.blend.

This pass is deliberately additive: existing system objects, transforms, curves,
labels, values, and animation are left in place.  Run with:
  blender -b solar_management.blend --python realistic_campus_pass.py
"""
import bpy, math, random, os
from mathutils import Vector

random.seed(240918)
ROOT = os.path.dirname(os.path.abspath(bpy.data.filepath))
OUT = os.path.join(ROOT, "solar_management_realistic.blend")

def mat(name, color, rough=0.55, metallic=0.0, emission=None, strength=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metallic
    if emission:
        bs.inputs["Emission Color"].default_value = (*emission, 1)
        bs.inputs["Emission Strength"].default_value = strength
    return m

def noise_mat(name, base, scale=5.0, detail=3.0, rough=0.8):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tex = nt.nodes.new("ShaderNodeTexNoise"); tex.inputs["Scale"].default_value = scale; tex.inputs["Detail"].default_value = detail; tex.inputs["Roughness"].default_value = rough
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*tuple(v*0.55 for v in base), 1)
    ramp.color_ramp.elements[1].color = (*tuple(min(1,v*1.35) for v in base), 1)
    bs.inputs["Roughness"].default_value = 0.95
    nt.links.new(tex.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], bs.inputs["Base Color"]); nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return m

def collection(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
    return c

ENV = collection("REALISTIC_ENVIRONMENT")
LABELS = collection("REALISTIC_LABEL_PANELS")

def link_only(obj, coll):
    for c in list(obj.users_collection): c.objects.unlink(obj)
    coll.objects.link(obj)

def cube(name, loc, scale, material, bevel=0.0, coll=ENV):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object; o.name = name; o.dimensions = scale; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material: o.data.materials.append(material)
    if bevel:
        mod = o.modifiers.new("Soft architectural edges", "BEVEL"); mod.width = bevel; mod.segments = 3
    link_only(o, coll); return o

def cyl(name, loc, radius, depth, material, vertices=12, coll=ENV):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc)
    o=bpy.context.object; o.name=name; o.data.materials.append(material); link_only(o,coll); return o

def tree(name, x, y, s=1.0):
    trunk = mat("Tree trunk", (0.20,0.09,0.035), 0.9)
    bark = mat("Tree bark", (0.12,0.045,0.018), 1.0)
    canopy = [mat("Canopy deep",(0.025,0.16,0.045),0.95), mat("Canopy mid",(0.06,0.28,0.075),0.9), mat("Canopy light",(0.18,0.42,0.10),0.85)]
    cyl(name+"_trunk", (x,y,0.65*s), 0.13*s, 1.3*s, trunk, 10)
    for i,(dx,dy,dz,sc) in enumerate([(0,0,1.55,0.8),(0.35,0.05,1.65,0.58),(-0.3,0.1,1.62,0.62),(0,-0.3,1.75,0.5)]):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=sc*s, location=(x+dx*s,y+dy*s,dz*s))
        o=bpy.context.object; o.name=f"{name}_canopy_{i}"; o.scale=(1.0,0.9,0.8); o.data.materials.append(canopy[i%3]); link_only(o,ENV)
        for poly in o.data.polygons: poly.use_smooth = True
        sub=o.modifiers.new("Natural canopy smoothing", "SUBSURF"); sub.levels=1; sub.render_levels=1

# Materials
grass = noise_mat("Realistic grass", (0.10,0.28,0.07), 7.0, 5.0)
soil = noise_mat("Landscaped soil", (0.18,0.08,0.025), 3.0, 2.0)
asphalt = noise_mat("Warm asphalt", (0.035,0.045,0.05), 12.0, 2.0)
concrete = noise_mat("Walkway concrete", (0.48,0.50,0.47), 8.0, 2.0)
curb = mat("Curb stone", (0.32,0.34,0.32), 0.9)
wall = mat("Warm campus plaster", (0.58,0.34,0.20), 0.7)
roof = mat("Terracotta roof", (0.27,0.07,0.035), 0.75)
glass = mat("Reflective blue glass", (0.025,0.10,0.16), 0.18, 0.15)

# Replace only the ground material; the original ground mesh remains untouched.
ground = bpy.data.objects.get("Ground_Plane")
if ground:
    ground.data.materials.clear(); ground.data.materials.append(grass)

# Building material pass, preserving every object and transform.
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    if any(k in o.name for k in ("_Walls", "_Plinth", "_Column", "_Pediment", "_Door")):
        o.data.materials.clear(); o.data.materials.append(wall)
    elif any(k in o.name for k in ("_Roof", "_Parapet")):
        o.data.materials.clear(); o.data.materials.append(roof)
    elif "WinPane" in o.name:
        o.data.materials.clear(); o.data.materials.append(glass)

# Campus roads and curbs; these are deliberately outside the existing system routes.
for i,(y,w) in enumerate([(-14.0,2.4),(15.0,2.4)]):
    cube(f"Campus_Road_H_{i}",(0,y,0.025),(52,w,0.05),asphalt,0.08)
    cube(f"Campus_Curb_H_{i}",(0,y-w/2-0.12,0.07),(52,0.18,0.12),curb,0.03)
for i,(x,w) in enumerate([(-20.0,2.4),(20.0,2.4)]):
    cube(f"Campus_Road_V_{i}",(x,0,0.025),(w,34,0.05),asphalt,0.08)
    cube(f"Campus_Curb_V_{i}",(x-w/2-0.12,0,0.07),(0.18,34,0.12),curb,0.03)

# Main internal paths and landscaped strips.
for i,(x,y,sx,sy) in enumerate([(0,-5.3,1.5,7.0),(0,5.4,1.4,6.0),(-8,3.0,10.0,0.8),(8,3.0,10.0,0.8)]):
    cube(f"Walkway_{i}",(x,y,0.08),(sx,sy,0.08),concrete,0.04)
for i,(x,y,sx,sy) in enumerate([(-11,3,4,5),(11,3,4,5),(-12,-5,3,4),(12,-5,3,4)]):
    cube(f"Landscape_Bed_{i}",(x,y,0.06),(sx,sy,0.04),soil,0.15)

# Dense but controlled vegetation, kept away from labels and the energy equipment.
positions=[]
for x in range(-18,19,3):
    for y in (-12,-9,12,14): positions.append((x+random.uniform(-0.8,0.8),y+random.uniform(-0.8,0.8),random.uniform(0.8,1.5)))
for y in range(-10,12,3):
    for x in (-18,-15,15,18): positions.append((x+random.uniform(-0.6,0.6),y+random.uniform(-0.8,0.8),random.uniform(0.8,1.4)))
for i,(x,y,s) in enumerate(positions): tree(f"CampusTree_{i:03d}",x,y,s)

# Improve the existing energy materials without changing curves/routes.
for name, color in [("Wire_DC",(0.95,0.03,0.02)),("Wire_AC",(1.0,0.25,0.02)),("Wire_Data",(0.02,0.9,0.16)),("Wire_Grid",(0.72,0.76,0.8))]:
    o=bpy.data.objects.get(name)
    if o and o.type=='CURVE':
        for s in o.data.splines: pass
        m=mat(name+" emissive",color,0.28,0.0,color,1.7)
        o.data.materials.clear(); o.data.materials.append(m)

# Professional dark backing panels for existing technical labels. Text itself is untouched.
panel_mat=mat("Technical glass panel",(0.008,0.025,0.045),0.28,0.05)
targets=[o for o in bpy.data.objects if o.type=='FONT' and (o.name.startswith(('Tag_','Pointer_Intro_Text_','HUD_Line_BALANCED','Legend_Item')))]
for idx,t in enumerate(targets):
    if t.hide_render: continue
    w=max(float(t.dimensions.x)+0.25,0.8); h=max(float(t.dimensions.y)+0.18,0.28)
    p=cube(f"AnnotationPanel_{idx:03d}",t.location+(Vector((0,0,0.025))), (w,0.045,h), panel_mat,0.06,LABELS)
    p.rotation_euler=t.rotation_euler

# Lighting and world: warm natural sun, sky fill, contact-friendly ambient.
world=bpy.context.scene.world or bpy.data.worlds.new("World"); bpy.context.scene.world=world; world.use_nodes=True
world.node_tree.nodes["Background"].inputs["Color"].default_value=(0.055,0.10,0.16,1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value=0.28
sun=bpy.data.objects.get("Realistic_Sun")
if not sun:
    data=bpy.data.lights.new("Realistic_Sun",'SUN'); sun=bpy.data.objects.new("Realistic_Sun",data); bpy.context.scene.collection.objects.link(sun)
sun.rotation_euler=(math.radians(28),math.radians(-18),math.radians(-28)); sun.data.energy=3.2; sun.data.angle=math.radians(18)
area=bpy.data.objects.get("Realistic_Sky_Fill")
if not area:
    data=bpy.data.lights.new("Realistic_Sky_Fill",'AREA'); area=bpy.data.objects.new("Realistic_Sky_Fill",data); bpy.context.scene.collection.objects.link(area)
area.location=(0,-2,25); area.data.energy=900; area.data.shape='DISK'; area.data.size=25

# Additional geometrically consistent camera views.
def look(cam, target=(0,3,0)):
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
def camera(name, loc, lens):
    d=bpy.data.cameras.new(name); c=bpy.data.objects.new(name,d); bpy.context.scene.collection.objects.link(c); c.location=loc; d.lens=lens; look(c); return c
cam_top=camera("CAM_AERIAL_TOP",(0,2,64),50)
cam_angle=camera("CAM_AERIAL_ANGLED",(25,-28,25),48)
cam_tech=camera("CAM_TECHNICAL_REALISTIC",(-1,-30,19),52)

scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=1920; scene.render.resolution_y=1080; scene.render.resolution_percentage=75
scene.render.image_settings.file_format='PNG'
scene.render.film_transparent=False
scene.view_settings.look='AgX - Medium High Contrast'
scene.render.filepath=os.path.join(ROOT,'renders','realistic_technical.png')
scene.camera=cam_tech
scene['realistic_campus_pass']='Additive environment pass; original system topology and labels preserved.'
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SAVED',OUT)
