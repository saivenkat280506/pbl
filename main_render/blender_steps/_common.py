"""Shared helpers for incremental campus build steps."""
import bpy
import bmesh
import math
import os
import random
from mathutils import Vector

# Override with PBL_MAIN_RENDER_ROOT if the scripts are run from a copy.
ROOT = os.environ.get(
    "PBL_MAIN_RENDER_ROOT",
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
)
BLEND = ROOT + "/solar_management.blend"
COLL = "CAMPUS_BUILD"


def scene():
    return bpy.context.scene


def get_coll():
    c = bpy.data.collections.get(COLL)
    if not c:
        c = bpy.data.collections.new(COLL)
        scene().collection.children.link(c)
    return c


def link(ob, coll=None):
    coll = coll or get_coll()
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    coll.objects.link(ob)
    return ob


def save():
    bpy.ops.wm.save_mainfile(filepath=BLEND)
    print("SAVED", BLEND)


def new_mat(name, color, rough=0.55, metal=0.0, emit=None, emit_str=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metal
    if emit:
        bs.inputs["Emission Color"].default_value = (*emit, 1)
        bs.inputs["Emission Strength"].default_value = emit_str
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return m


def proc_ground(name, c0, c1, scale=20.0, bump=0.05):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    bumpn = nt.nodes.new("ShaderNodeBump")
    n1.inputs["Scale"].default_value = scale
    n1.inputs["Detail"].default_value = 12
    ramp.color_ramp.elements[0].color = (*c0, 1)
    ramp.color_ramp.elements[1].color = (*c1, 1)
    nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bs.inputs["Base Color"])
    nt.links.new(n1.outputs["Fac"], bumpn.inputs["Height"])
    bumpn.inputs["Strength"].default_value = bump
    nt.links.new(bumpn.outputs["Normal"], bs.inputs["Normal"])
    bs.inputs["Roughness"].default_value = 0.92
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return m


def mesh_cube(name, loc, dims, mat, bevel=0.0):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.scale = dims
    if mat:
        ob.data.materials.append(mat)
    if bevel:
        md = ob.modifiers.new("Bevel", "BEVEL")
        md.width = bevel
        md.segments = 2
    return link(ob)


def mesh_cyl(name, loc, r, depth, mat, verts=10):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=depth)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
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


def aim_cam(cam, target):
    cam.rotation_euler = (Vector(target) - Vector(cam.location)).to_track_quat("-Z", "Y").to_euler()
