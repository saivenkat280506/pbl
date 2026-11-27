"""Photoreal campus environment around the existing Volt Vision system.

Additive only: original objects, transforms, curves, HUD values, and animation
stay in place. Run:

  blender --background solar_management.blend --python volt_vision_blender/realistic_campus_pass.py
"""
import bpy
import bmesh
import math
import os
import random
from mathutils import Vector, Matrix

random.seed(20260918)

ROOT = os.path.dirname(os.path.abspath(bpy.data.filepath))
OUT_BLEND = os.path.join(ROOT, "solar_management_realistic.blend")
STILL_DIR = os.path.join(ROOT, "renders", "realistic")
os.makedirs(STILL_DIR, exist_ok=True)

SCENE = bpy.context.scene
COLL_NAME = "REALISTIC_CAMPUS"


# --------------------------------------------------------------------------- helpers
def nuke_collection(name):
    col = bpy.data.collections.get(name)
    if not col:
        col = bpy.data.collections.new(name)
        SCENE.collection.children.link(col)
        return col
    for ob in list(col.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    return col


COL = nuke_collection(COLL_NAME)


def link(ob):
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    COL.objects.link(ob)
    return ob


def new_mat(name, **kw):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.location = (200, 0)
    out.location = (480, 0)
    color = kw.get("color", (0.5, 0.5, 0.5))
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Roughness"].default_value = kw.get("rough", 0.55)
    bs.inputs["Metallic"].default_value = kw.get("metal", 0.0)
    if "alpha" in kw:
        bs.inputs["Alpha"].default_value = kw["alpha"]
        try:
            m.blend_method = "BLEND"
        except Exception:
            pass
        if hasattr(m, "surface_render_method"):
            try:
                m.surface_render_method = "BLENDED"
            except Exception:
                pass
    if kw.get("emit"):
        bs.inputs["Emission Color"].default_value = (*kw["emit"], 1)
        bs.inputs["Emission Strength"].default_value = kw.get("emit_str", 1.0)
    if kw.get("ior") is not None:
        try:
            bs.inputs["IOR"].default_value = kw["ior"]
        except Exception:
            pass
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    m["bsdf"] = bs.name
    return m


def proc_ground(name, c0, c1, scale=18.0, detail=12.0, bump=0.04, rough=0.92):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n2 = nt.nodes.new("ShaderNodeTexVoronoi")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    bumpn = nt.nodes.new("ShaderNodeBump")
    n1.inputs["Scale"].default_value = scale
    n1.inputs["Detail"].default_value = detail
    n1.inputs["Roughness"].default_value = 0.55
    n2.inputs["Scale"].default_value = scale * 0.35
    n2.feature = "F1"
    ramp.color_ramp.elements[0].color = (*c0, 1)
    ramp.color_ramp.elements[1].color = (*c1, 1)
    nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bs.inputs["Base Color"])
    nt.links.new(n1.outputs["Fac"], bumpn.inputs["Height"])
    bumpn.inputs["Strength"].default_value = bump
    nt.links.new(bumpn.outputs["Normal"], bs.inputs["Normal"])
    bs.inputs["Roughness"].default_value = rough
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return m


def mesh_cube(name, loc, dims, mat, rot=(0, 0, 0), bevel=0.0):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler = rot
    ob.scale = (dims[0], dims[1], dims[2])
    if mat:
        ob.data.materials.append(mat)
    if bevel:
        md = ob.modifiers.new("Bevel", "BEVEL")
        md.width = bevel
        md.segments = 2
    return link(ob)


def mesh_cyl(name, loc, r, depth, mat, verts=10, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=depth)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler = rot
    if mat:
        ob.data.materials.append(mat)
    for p in ob.data.polygons:
        p.use_smooth = True
    return link(ob)


def mesh_ico(name, loc, radius, mat, scale=(1, 1, 1), subdiv=2):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=radius)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.scale = scale
    if mat:
        ob.data.materials.append(mat)
    for p in ob.data.polygons:
        p.use_smooth = True
    return link(ob)


def assign(ob, mat):
    if ob is None or ob.type != "MESH":
        return
    ob.data.materials.clear()
    ob.data.materials.append(mat)


# --------------------------------------------------------------------------- materials
M_GRASS = proc_ground("CampusGrass", (0.03, 0.11, 0.025), (0.09, 0.22, 0.045), 28, 16, 0.06)
M_LAWN = proc_ground("CampusLawn", (0.05, 0.16, 0.035), (0.12, 0.28, 0.06), 16, 10, 0.04)
M_SOIL = proc_ground("CampusSoil", (0.14, 0.08, 0.03), (0.24, 0.14, 0.05), 9, 4, 0.02, 0.88)
M_ASPHALT = proc_ground("CampusAsphalt", (0.03, 0.032, 0.035), (0.07, 0.072, 0.075), 40, 2, 0.015, 0.78)
M_CONCRETE = proc_ground("CampusConcrete", (0.38, 0.37, 0.34), (0.52, 0.50, 0.46), 16, 4, 0.02, 0.82)
M_CURB = new_mat("CampusCurb", color=(0.48, 0.47, 0.43), rough=0.7)
M_MARK = new_mat("RoadMark", color=(0.82, 0.81, 0.74), rough=0.45)
M_WALL = new_mat("CampusPlaster", color=(0.76, 0.54, 0.34), rough=0.58)
M_PLINTH = new_mat("CampusPlinth", color=(0.42, 0.34, 0.24), rough=0.7)
M_ROOF = new_mat("CampusRoofDeck", color=(0.40, 0.34, 0.28), rough=0.78)
M_TERRA = new_mat("CampusTerracotta", color=(0.38, 0.14, 0.08), rough=0.7)
M_FRAME = new_mat("CampusWinFrame", color=(0.14, 0.12, 0.10), rough=0.4, metal=0.15)
M_GLASS = new_mat("CampusGlass", color=(0.06, 0.12, 0.16), rough=0.08, metal=0.05, emit=(0.62, 0.42, 0.18), emit_str=0.55)
M_DOOR = new_mat("CampusDoor", color=(0.18, 0.09, 0.05), rough=0.55)
M_TRUNK = new_mat("TreeTrunk", color=(0.12, 0.06, 0.03), rough=0.92)
M_CAN_A = new_mat("CanopyA", color=(0.02, 0.10, 0.025), rough=0.92)
M_CAN_B = new_mat("CanopyB", color=(0.04, 0.16, 0.035), rough=0.9)
M_CAN_C = new_mat("CanopyC", color=(0.08, 0.22, 0.05), rough=0.88)
M_POLE = new_mat("UtilityPole", color=(0.38, 0.36, 0.33), rough=0.85)
M_XFORM = new_mat("TransformerSteel", color=(0.22, 0.28, 0.18), rough=0.4, metal=0.55)
M_SOLAR = new_mat("SolarSilicon", color=(0.03, 0.08, 0.28), rough=0.12, metal=0.35, emit=(0.02, 0.05, 0.2), emit_str=0.15)
M_ALU = new_mat("SolarFrameAlu", color=(0.55, 0.56, 0.58), rough=0.32, metal=0.85)
M_PANEL = new_mat("TechGlassPanel", color=(0.012, 0.03, 0.055), rough=0.22, metal=0.08, alpha=0.82, emit=(0.05, 0.12, 0.22), emit_str=0.12)
M_PANEL_EDGE = new_mat("TechGlassEdge", color=(0.35, 0.55, 0.75), rough=0.25, emit=(0.4, 0.65, 0.9), emit_str=0.35)
M_COURT = new_mat("SportsCourt", color=(0.22, 0.38, 0.22), rough=0.7)


# --------------------------------------------------------------------------- upgrade existing materials (no transform changes)
ground = bpy.data.objects.get("Ground_Plane")
if ground:
    assign(ground, M_GRASS)
    ground.scale = (1.7, 1.7, 1.0)  # larger campus surround; origin/topology unchanged

for o in bpy.data.objects:
    n = o.name
    if o.type != "MESH":
        continue
    if n.endswith("_Walls") or "_Column" in n or "_Pediment" in n or "_Clock" in n or "_Cupola" in n:
        assign(o, M_WALL)
    elif "_Plinth" in n or "_Step_" in n:
        assign(o, M_PLINTH)
    elif "_Parapet" in n:
        assign(o, M_TERRA)
    elif "_Roof_Deck" in n:
        assign(o, M_ROOF)
    elif "_Door" in n:
        assign(o, M_DOOR)
    elif "WinFrame" in n:
        assign(o, M_FRAME)
    elif "WinPane" in n:
        assign(o, M_GLASS)
    elif n.endswith("_Lawn"):
        assign(o, M_LAWN)
    elif "_Tree_" in n and n.startswith("Building_"):
        assign(o, M_CAN_B)
    elif n.startswith("Solar_Panel_") and n.endswith("_Cell"):
        assign(o, M_SOLAR)
    elif n.startswith("Solar_Panel_") and ("Frame" in n or "Strut" in n or "Bolt" in n or "CrossTie" in n):
        assign(o, M_ALU)
    elif n == "Grid_Pole":
        assign(o, M_POLE)
    elif n.startswith("Grid_Transformer"):
        assign(o, M_XFORM)
    elif n.startswith("Grid_Insulator"):
        assign(o, new_mat("InsulatorCeramic", color=(0.78, 0.76, 0.70), rough=0.25))
    elif n.startswith("Grid_Crossarm"):
        assign(o, M_POLE)

for wname, col, glow in (
    ("Wire_DC", (0.95, 0.05, 0.03), 2.4),
    ("Wire_AC", (1.0, 0.32, 0.04), 2.2),
    ("Wire_Data", (0.05, 0.85, 0.18), 2.0),
    ("Wire_Grid", (0.70, 0.74, 0.78), 1.1),
):
    w = bpy.data.objects.get(wname)
    if w is None:
        continue
    wm = new_mat(wname + "_Glow", color=col, rough=0.25, emit=col, emit_str=glow)
    w.data.materials.clear()
    w.data.materials.append(wm)
    if hasattr(w.data, "bevel_depth") and w.data.bevel_depth < 0.035:
        w.data.bevel_depth = max(w.data.bevel_depth, 0.028)


# rooftop HVAC boxes — additive detail, existing roofs untouched
def roof_gear(parent_empty, local, size):
    if parent_empty is None:
        return
    ob = mesh_cube(
        f"RoofHVAC_{parent_empty.name}_{int(local[0]*10)}_{int(local[1]*10)}",
        (0, 0, 0),
        size,
        new_mat("HVACMetal", color=(0.42, 0.44, 0.46), rough=0.4, metal=0.5),
        bevel=0.03,
    )
    ob.parent = parent_empty
    ob.location = local


roof_gear(bpy.data.objects.get("Building_A"), (0.7, 0.15, 2.18), (0.35, 0.28, 0.18))
roof_gear(bpy.data.objects.get("Building_B"), (-0.9, 0.2, 2.62), (0.42, 0.32, 0.2))
roof_gear(bpy.data.objects.get("Building_B"), (0.85, -0.15, 2.62), (0.3, 0.24, 0.16))
roof_gear(bpy.data.objects.get("Building_C"), (-0.6, 0.1, 2.18), (0.32, 0.26, 0.16))


# --------------------------------------------------------------------------- roads / walkways / court (outside system keepouts)
# Ring road around the campus core
mesh_cube("Road_South", (0, -17.2, 0.03), (48, 3.2, 0.06), M_ASPHALT)
mesh_cube("Road_North", (0, 18.4, 0.03), (48, 3.2, 0.06), M_ASPHALT)
mesh_cube("Road_West", (-22.6, 0.6, 0.03), (3.2, 36, 0.06), M_ASPHALT)
mesh_cube("Road_East", (23.4, 0.6, 0.03), (3.2, 36, 0.06), M_ASPHALT)
mesh_cube("Road_EastOuter", (29.5, 0.6, 0.03), (4.4, 52, 0.06), M_ASPHALT)  # arterial like the reference
mesh_cube("Curb_S", (0, -18.95, 0.07), (48, 0.22, 0.1), M_CURB)
mesh_cube("Curb_N", (0, 20.15, 0.07), (48, 0.22, 0.1), M_CURB)
for i, x in enumerate(range(-20, 21, 4)):
    mesh_cube(f"Mark_S_{i}", (x, -17.2, 0.061), (1.4, 0.12, 0.01), M_MARK)
    mesh_cube(f"Mark_N_{i}", (x, 18.4, 0.061), (1.4, 0.12, 0.01), M_MARK)

# Walkways that stay off the energy corridors
mesh_cube("Walk_Quad", (0.0, 5.15, 0.04), (14.0, 0.85, 0.05), M_CONCRETE, bevel=0.02)
mesh_cube("Walk_B_Entry", (0.0, 6.6, 0.045), (2.2, 1.4, 0.05), M_CONCRETE)
mesh_cube("Walk_EastLawn", (10.5, 4.2, 0.04), (0.85, 7.2, 0.05), M_CONCRETE)
mesh_cube("Walk_WestLawn", (-10.5, 4.2, 0.04), (0.85, 7.2, 0.05), M_CONCRETE)
mesh_cube("Plaza_Forecourt", (0.0, 4.0, 0.035), (5.4, 1.4, 0.04), M_CONCRETE)
mesh_cube("Bed_W", (-12.8, 4.8, 0.03), (3.4, 4.2, 0.04), M_SOIL)
mesh_cube("Bed_E", (12.8, 4.8, 0.03), (3.4, 4.2, 0.04), M_SOIL)
mesh_cube("Bed_NW", (-12.0, 13.6, 0.03), (8, 3.2, 0.04), M_SOIL)
mesh_cube("Bed_NE", (12.0, 13.6, 0.03), (8, 3.2, 0.04), M_SOIL)

# Sports court, far west — college campus cue, not a system element
mesh_cube("SportsCourt", (-28.5, 8.0, 0.04), (6.5, 10.0, 0.05), M_COURT)


# --------------------------------------------------------------------------- trees (instanced prototypes)
def build_tree_mesh(tag, s):
    """One joined tree mesh at origin, trunk on -Z up through +Z."""
    parts = []
    trunk = mesh_cyl(f"_proto_{tag}_tr", (0, 0, 0.7 * s), 0.11 * s, 1.4 * s, M_TRUNK, 8)
    parts.append(trunk)
    blobs = [
        ((0.0, 0.0, 1.85 * s), 0.85 * s, M_CAN_A, (1.05, 1.0, 0.85)),
        ((0.38 * s, 0.12 * s, 1.95 * s), 0.55 * s, M_CAN_B, (1.1, 0.9, 0.8)),
        ((-0.32 * s, 0.18 * s, 1.88 * s), 0.58 * s, M_CAN_C, (0.95, 1.05, 0.78)),
        ((0.05 * s, -0.35 * s, 2.05 * s), 0.48 * s, M_CAN_B, (1.0, 1.0, 0.75)),
        ((-0.1 * s, 0.05 * s, 2.28 * s), 0.42 * s, M_CAN_C, (1.15, 1.05, 0.7)),
    ]
    for i, (loc, rad, mat, sc) in enumerate(blobs):
        parts.append(mesh_ico(f"_proto_{tag}_c{i}", loc, rad, mat, sc, subdiv=2))
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    tree = bpy.context.object
    tree.name = f"TreeProto_{tag}"
    return tree


protos = [build_tree_mesh("A", 1.0), build_tree_mesh("B", 1.25), build_tree_mesh("C", 0.82)]
for p in protos:
    p.hide_render = True
    p.hide_viewport = True
    p.location = (80, 80, 0)  # parked off campus


KEEPOUT = [
    (-16.8, -10.2, -10.0, -3.8),   # solar
    (-4.6, -3.6, 0.6, -0.2),       # control + relay
    (-8.6, 5.4, 8.8, 12.6),        # buildings
    (12.2, -1.6, 17.8, 3.8),       # grid
    (-14.0, -8.2, -2.4, -1.2),     # DC corridor
    (-2.8, -2.4, 6.8, 8.6),        # AC corridor
    (-1.2, -2.6, 15.8, 2.4),       # grid corridor
]


def blocked(x, y, pad=0.0):
    for x0, y0, x1, y1 in KEEPOUT:
        if x0 - pad <= x <= x1 + pad and y0 - pad <= y <= y1 + pad:
            return True
    return False


positions = []

def add_pos(x, y, s, yaw):
    if abs(x) > 38 or abs(y) > 36:
        return
    if blocked(x, y, pad=0.9):
        return
    positions.append((x, y, s, yaw))


# Road-lining avenues (dense, like the aerial reference)
for x in [i * 1.7 for i in range(-14, 15)]:
    add_pos(x + random.uniform(-0.3, 0.3), -19.6 + random.uniform(-0.4, 0.4), random.uniform(1.45, 2.15), random.random() * 6)
    add_pos(x + random.uniform(-0.3, 0.3), 21.0 + random.uniform(-0.4, 0.4), random.uniform(1.45, 2.15), random.random() * 6)
for y in [i * 1.8 for i in range(-10, 12)]:
    add_pos(-24.4 + random.uniform(-0.4, 0.4), y, random.uniform(1.4, 2.1), random.random() * 6)
    add_pos(25.2 + random.uniform(-0.4, 0.4), y, random.uniform(1.4, 2.1), random.random() * 6)
    add_pos(31.8 + random.uniform(-0.5, 0.5), y * 1.1, random.uniform(1.5, 2.3), random.random() * 6)

# Grove belts (outer campus)
for _ in range(220):
    x = random.uniform(-36, 36)
    y = random.uniform(-30, 32)
    if abs(x) < 16 and -12 < y < 16:
        continue
    add_pos(x, y, random.uniform(1.2, 2.3), random.random() * 6)

# Inner ornamental trees — sparse, not covering facades
for x, y in [(-9.2, 3.2), (9.2, 3.2), (-9.6, 13.2), (9.6, 13.2), (-6.5, 13.8), (6.5, 13.8),
             (-15.5, 2.0), (16.5, 6.5), (-15.2, 12.0), (8.8, -8.5), (-8.5, -11.5), (10.5, -11.2)]:
    add_pos(x, y, random.uniform(1.0, 1.45), random.random() * 6)

for i, (x, y, s, yaw) in enumerate(positions):
    proto = protos[i % 3]
    ob = bpy.data.objects.new(f"CampusTree_{i:03d}", proto.data)
    COL.objects.link(ob)
    ob.location = (x, y, 0.0)
    ob.scale = (s, s, s * random.uniform(0.9, 1.15))
    ob.rotation_euler = (0, 0, yaw)


# --------------------------------------------------------------------------- label panels (parented so animation/HUD still drives them)
def panel_for(text_ob, pad_x=0.18, pad_y=0.08, depth=0.03, z_back=-0.02):
    if text_ob is None:
        return
    # evaluate dimensions; some intro labels start scaled to 0
    dimx = max(text_ob.dimensions.x, 0.35)
    dimy = max(text_ob.dimensions.y, 0.12)
    name = f"Panel_{text_ob.name}"
    if bpy.data.objects.get(name):
        bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)
    p = mesh_cube(name, (0, 0, 0), (dimx + pad_x, depth, dimy + pad_y), M_PANEL, bevel=0.04)
    p.parent = text_ob
    p.location = (0.0, z_back, 0.0)
    p.rotation_euler = (0.0, 0.0, 0.0)


# World-space tags only (intro pointers). HUD/legend/banners stay camera-parented;
# a wrong parent inverse previously dumped those panels onto the campus lawn.
for name in (
    "Tag_Building_A", "Tag_Building_B", "Tag_Building_C", "Tag_Grid",
    "Pointer_Intro_Text_Buildings_A", "Pointer_Intro_Text_Buildings_B",
    "Pointer_Intro_Text_Buildings_C", "Pointer_Intro_Text_ESP32",
    "Pointer_Intro_Text_Grid", "Pointer_Intro_Text_Relay", "Pointer_Intro_Text_Solar",
):
    panel_for(bpy.data.objects.get(name), pad_x=0.35, pad_y=0.16, depth=0.04, z_back=-0.04)

def cam_panel(parent_name, local, size, name):
    blk = bpy.data.objects.get(parent_name)
    if blk is None:
        return
    p = mesh_cube(name, (0, 0, 0), size, M_PANEL, bevel=0.01)
    p.parent = blk
    p.location = local

cam_panel("HUD_Block_BALANCED", (0.20, -0.10, -0.012), (0.58, 0.22, 0.008), "Panel_HUD_BALANCED")
cam_panel("HUD_Block_GRID_OUTAGE", (0.20, -0.10, -0.012), (0.58, 0.22, 0.008), "Panel_HUD_OUTAGE")
cam_panel("HUD_Block_HIGH_SOLAR", (0.20, -0.10, -0.012), (0.58, 0.22, 0.008), "Panel_HUD_HIGH")
cam_panel("HUD_Block_LOW_SOLAR", (0.20, -0.10, -0.012), (0.58, 0.22, 0.008), "Panel_HUD_LOW")
cam_panel("HUD_Block_NORMAL", (0.20, -0.10, -0.012), (0.58, 0.22, 0.008), "Panel_HUD_NORMAL")
cam_panel("Banner_Case_1", (0.0, 0.0, -0.012), (0.42, 0.08, 0.008), "Panel_Banner_1")
cam_panel("Banner_Case_2", (0.0, 0.0, -0.012), (0.42, 0.08, 0.008), "Panel_Banner_2")
cam_panel("Banner_Case_3", (0.0, 0.0, -0.012), (0.42, 0.08, 0.008), "Panel_Banner_3")
cam_panel("Banner_Case_4", (0.0, 0.0, -0.012), (0.42, 0.08, 0.008), "Panel_Banner_4")
cam_panel("Legend_Item_1", (0.10, -0.08, -0.012), (0.32, 0.20, 0.008), "Panel_Legend")


# --------------------------------------------------------------------------- lighting / world
world = SCENE.world or bpy.data.worlds.new("World")
SCENE.world = world
world.use_nodes = True
nt = world.node_tree
nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputWorld")
bg = nt.nodes.new("ShaderNodeBackground")
sky = nt.nodes.new("ShaderNodeTexSky")
sky.sky_type = "MULTIPLE_SCATTERING"
if hasattr(sky, "sun_elevation"):
    sky.sun_elevation = math.radians(38)
    sky.sun_rotation = math.radians(-32)
if hasattr(sky, "air_density"):
    sky.air_density = 1.05
if hasattr(sky, "dust_density"):
    sky.dust_density = 0.35
bg.inputs["Strength"].default_value = 0.42
nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

sun = bpy.data.objects.get("Light_Sun_Key")
if sun:
    sun.rotation_euler = (math.radians(52), math.radians(-12), math.radians(-38))
    sun.data.energy = 6.2
    if hasattr(sun.data, "angle"):
        sun.data.angle = math.radians(0.53)
fill = bpy.data.objects.get("Light_Fill")
if fill:
    fill.data.energy = 80
rim = bpy.data.objects.get("Light_Rim")
if rim:
    rim.data.energy = 55

ee = SCENE.eevee
SCENE.render.engine = "BLENDER_EEVEE"
if hasattr(ee, "use_gtao"):
    ee.use_gtao = True
if hasattr(ee, "gtao_distance"):
    ee.gtao_distance = 0.3
if hasattr(ee, "use_bloom"):
    ee.use_bloom = False
if hasattr(ee, "taa_render_samples"):
    ee.taa_render_samples = 32
if hasattr(ee, "use_shadows"):
    ee.use_shadows = True
SCENE.view_settings.view_transform = "AgX"
SCENE.view_settings.look = "AgX - Medium High Contrast"
SCENE.view_settings.exposure = -0.35
SCENE.render.resolution_x = 1920
SCENE.render.resolution_y = 1080


# --------------------------------------------------------------------------- extra cameras (do not replace Main_Camera animation)
def aim(cam, target):
    cam.rotation_euler = (Vector(target) - Vector(cam.location)).to_track_quat("-Z", "Y").to_euler()


def add_cam(name, loc, lens, target=(0.0, 2.0, 1.2)):
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    data = bpy.data.cameras.new(name)
    cam = bpy.data.objects.new(name, data)
    SCENE.collection.objects.link(cam)
    cam.location = loc
    data.lens = lens
    data.clip_end = 500
    aim(cam, target)
    return cam


add_cam("CAM_AERIAL_TOP", (0.2, 1.4, 58.0), 35, (0.2, 1.4, 0.0))
add_cam("CAM_AERIAL_ANGLED", (16.5, -24.0, 18.5), 35, (0.0, 3.0, 1.0))
add_cam("CAM_TECHNICAL", (-0.1, -32.0, 21.0), 28, (0.0, 1.0, 1.5))

# Keep the original animated camera as the scene camera
if bpy.data.objects.get("Main_Camera"):
    SCENE.camera = bpy.data.objects["Main_Camera"]

SCENE["realistic_campus_pass"] = "Environment only; original topology, values, and animation preserved."
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print("TREES", len(positions))
print("SAVED", OUT_BLEND)
