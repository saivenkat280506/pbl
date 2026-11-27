"""Step 7 — Unified education-institution campus block (reference massing).

Replaces crude Wing_* connectors with a cohesive U-shaped institution:
beige plaster volumes, recessed window bands, terracotta parapets,
central portico, rooftop solar / water tank / flag.

Preserves Building_A/B/C empties + tags for energy HUD; hides old facades.
"""
import os
import sys
import math
import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(__file__))
from _common import scene, save, get_coll, link, new_mat, proc_ground, mesh_cube, mesh_cyl, aim_cam

COLL = get_coll()

# --------------------------------------------------------------------------- materials
M_WALL = new_mat("InstWall", (0.82, 0.66, 0.46), rough=0.62)
M_WALL_DARK = new_mat("InstWallDark", (0.58, 0.38, 0.22), rough=0.68)
M_ROOF = new_mat("InstRoof", (0.44, 0.39, 0.34), rough=0.82)
M_PARAPET = new_mat("InstParapet", (0.40, 0.14, 0.07), rough=0.72)
M_GLASS = new_mat("InstGlass", (0.08, 0.12, 0.16), rough=0.05, emit=(0.55, 0.38, 0.18), emit_str=0.35)
M_FRAME = new_mat("InstFrame", (0.16, 0.13, 0.10), rough=0.38, metal=0.15)
M_CONC = proc_ground("InstPlinth", (0.46, 0.40, 0.32), (0.58, 0.52, 0.44), 18, 0.02)
M_SOLAR = new_mat("InstRoofSolar", (0.03, 0.08, 0.28), rough=0.08, metal=0.45)
M_ALU = new_mat("InstSolarFrame", (0.58, 0.60, 0.62), rough=0.28, metal=0.85)
M_TANK = new_mat("InstWaterTank", (0.12, 0.28, 0.62), rough=0.35, metal=0.25)


def remove_prefix(prefix):
    for o in list(bpy.data.objects):
        if o.name.startswith(prefix):
            bpy.data.objects.remove(o, do_unlink=True)


def hide_old_building_meshes():
    for tag in ("A", "B", "C"):
        parent = bpy.data.objects.get(f"Building_{tag}")
        if not parent:
            continue
        for child in bpy.data.objects:
            if child.parent == parent and child.type == "MESH":
                child.hide_viewport = True
                child.hide_render = True


def block(name, loc, dims, mat=M_WALL, bevel=0.05):
    return mesh_cube(name, loc, dims, mat, bevel)


def parapet(name, loc, dims):
    return block(name, loc, dims, M_PARAPET, 0.02)


def roof_slab(name, loc, dims):
    return block(name, loc, dims, M_ROOF, 0.03)


def windows_on_face(prefix, face_y, xs, zs, width=0.55, height=0.72, depth=0.08, y_off=0.0):
    """South-facing (-Y) window recess grid."""
    for i, x in enumerate(xs):
        for j, z in enumerate(zs):
            tag = f"{prefix}_{i}_{j}"
            mesh_cube(
                f"InstWin_{tag}",
                (x, face_y + y_off, z),
                (width, depth, height),
                M_WALL_DARK,
                0.01,
            )
            mesh_cube(
                f"InstGlass_{tag}",
                (x, face_y + y_off - 0.02, z),
                (width * 0.82, 0.03, height * 0.82),
                M_GLASS,
            )
            mesh_cube(
                f"InstFrame_{tag}",
                (x, face_y + y_off - 0.01, z),
                (width * 0.92, 0.025, height * 0.92),
                M_FRAME,
            )


def portico():
    # Raised plinth + covered entry facing camera (south)
    block("Inst_PlazaDeck", (0.0, 4.0, 0.12), (7.5, 2.2, 0.08), M_CONC, 0.04)
    block("Inst_EntryBase", (0.0, 5.0, 1.35), (5.0, 2.4, 2.7), M_WALL, 0.05)
    block("Inst_EntryRoof", (0.0, 4.55, 2.95), (6.2, 1.6, 0.18), M_ROOF, 0.03)
    block("Inst_EntryParapet", (0.0, 4.55, 3.08), (6.4, 1.75, 0.10), M_PARAPET, 0.02)
    for x in (-1.8, -0.6, 0.6, 1.8):
        mesh_cyl(f"Inst_Column_{int(x*10)}", (x, 4.35, 1.45), 0.14, 2.9, M_WALL, 10)
    block("Inst_Door", (0.0, 5.85, 1.05), (1.6, 0.12, 2.0), M_WALL_DARK, 0.02)


def rooftop_details():
    # Solar on north main roof (decorative; ground array unchanged)
    base_x, base_y, base_z = 0.0, 12.2, 5.65
    for i, (ox, oy) in enumerate(
        [(-2.6, -0.5), (-1.3, -0.5), (0.0, -0.5), (1.3, -0.5), (2.6, -0.5),
         (-2.6, 0.5), (-1.3, 0.5), (0.0, 0.5), (1.3, 0.5), (2.6, 0.5)]
    ):
        mesh_cube(f"Inst_RoofPV_{i}", (base_x + ox, base_y + oy, base_z), (1.15, 0.75, 0.05), M_SOLAR)
        mesh_cube(f"Inst_RoofPVFrame_{i}", (base_x + ox, base_y + oy, base_z - 0.04), (1.22, 0.82, 0.02), M_ALU)

    mesh_cyl("Inst_WaterTank", (3.8, 11.8, 5.95), 0.55, 1.1, M_TANK, 16)
    mesh_cyl("Inst_TankCap", (3.8, 11.8, 6.55), 0.58, 0.12, M_ALU, 16)

    # Indian flag
    mesh_cyl("Inst_FlagPole", (-3.5, 12.0, 5.75), 0.03, 2.4, M_ALU, 8)
    saffron = new_mat("FlagSaffron", (0.95, 0.45, 0.08), rough=0.7)
    white = new_mat("FlagWhite", (0.95, 0.95, 0.95), rough=0.7)
    green = new_mat("FlagGreen", (0.05, 0.45, 0.18), rough=0.7)
    px, py, pz = -3.5, 12.0, 6.55
    mesh_cube("Inst_FlagSaffron", (px + 0.35, py, pz + 0.22), (0.7, 0.02, 0.14), saffron)
    mesh_cube("Inst_FlagWhite", (px + 0.35, py, pz + 0.08), (0.7, 0.02, 0.14), white)
    mesh_cube("Inst_FlagGreen", (px + 0.35, py, pz - 0.06), (0.7, 0.02, 0.14), green)


def build_institution():
    # Remove prior step-5 wing blocks + old roof PV + any prior institution pass
    for prefix in (
        "Wing_", "RoofPV_", "RoofDeck_", "RoofPVFrame_",
        "Inst_", "InstWin_", "InstGlass_", "InstFrame_",
    ):
        remove_prefix(prefix)

    hide_old_building_meshes()

    # --- main volumes (U-shaped institution around y=5..14) ---
    # North bar — tallest block, solar roof
    block("Inst_North", (0.0, 12.8, 2.75), (15.5, 3.2, 5.5), bevel=0.06)
    roof_slab("Inst_NorthRoof", (0.0, 12.8, 5.58), (15.2, 3.0, 0.14))
    parapet("Inst_NorthParapetN", (0.0, 14.25, 5.72), (15.4, 0.14, 0.22))
    parapet("Inst_NorthParapetS", (0.0, 11.35, 5.72), (15.4, 0.14, 0.22))

    # East / west wings
    block("Inst_West", (-10.0, 9.2, 2.35), (4.2, 9.0, 4.7), bevel=0.06)
    block("Inst_East", (10.0, 9.2, 2.35), (4.2, 9.0, 4.7), bevel=0.06)
    roof_slab("Inst_WestRoof", (-10.0, 9.2, 4.78), (4.0, 8.8, 0.12))
    roof_slab("Inst_EastRoof", (10.0, 9.2, 4.78), (4.0, 8.8, 0.12))

    # Center spine linking wings
    block("Inst_Spine", (0.0, 9.5, 2.05), (9.5, 3.6, 4.1), bevel=0.05)
    roof_slab("Inst_SpineRoof", (0.0, 9.5, 4.18), (9.2, 3.4, 0.12))

    # South flanking blocks (U opening toward camera / -Y)
    block("Inst_SouthWest", (-5.8, 6.0, 1.75), (5.8, 3.8, 3.5), bevel=0.05)
    block("Inst_SouthEast", (5.8, 6.0, 1.75), (5.8, 3.8, 3.5), bevel=0.05)
    roof_slab("Inst_SouthWestRoof", (-5.8, 6.0, 3.58), (5.6, 3.6, 0.12))
    roof_slab("Inst_SouthEastRoof", (5.8, 6.0, 3.58), (5.6, 3.6, 0.12))

    # Connectors (fill gaps between modules)
    block("Inst_Link_WN", (-7.2, 10.8, 2.15), (2.4, 2.2, 4.3), bevel=0.04)
    block("Inst_Link_EN", (7.2, 10.8, 2.15), (2.4, 2.2, 4.3), bevel=0.04)
    block("Inst_Link_WS", (-5.8, 8.0, 1.85), (2.2, 1.6, 3.7), bevel=0.04)
    block("Inst_Link_ES", (5.8, 8.0, 1.85), (2.2, 1.6, 3.7), bevel=0.04)

    # Perimeter parapet accents
    for name, loc, dims in (
        ("Inst_Para_SW_S", (-5.8, 4.05, 3.72), (5.8, 0.12, 0.20)),
        ("Inst_Para_SE_S", (5.8, 4.05, 3.72), (5.8, 0.12, 0.20)),
        ("Inst_Para_W_S", (-10.0, 4.65, 4.92), (4.0, 0.12, 0.20)),
        ("Inst_Para_E_S", (10.0, 4.65, 4.92), (4.0, 0.12, 0.20)),
    ):
        parapet(name, loc, dims)

    # Campus plinth / raised podium
    block("Inst_Podium", (0.0, 8.5, 0.18), (18.5, 12.5, 0.18), M_CONC, 0.04)

    portico()
    rooftop_details()

    # Window bands — south facades (visible from angled camera)
    windows_on_face("SW", 3.95, [-8.5, -7.0, -5.5, -4.0], [1.05, 2.05])
    windows_on_face("SE", 3.95, [4.0, 5.5, 7.0, 8.5], [1.05, 2.05])
    windows_on_face("Entry", 5.65, [-1.5, 0.0, 1.5], [1.0, 2.0], width=0.65, height=0.85)
    windows_on_face("Spine", 7.65, [-3.0, -1.0, 1.0, 3.0], [1.2, 2.2], width=0.5, height=0.65)

    # East-face windows on wings (side depth)
    for i, x in enumerate([8.0, 9.2, 10.4, 11.6]):
        for j, z in enumerate([1.2, 2.2]):
            tag = f"EW_{i}_{j}"
            mesh_cube(f"InstWin_{tag}", (x, 9.0, z), (0.08, 0.55, 0.72), M_WALL_DARK, 0.01)
            mesh_cube(f"InstGlass_{tag}", (x + 0.02, 9.0, z), (0.03, 0.45, 0.62), M_GLASS)


build_institution()

# Nudge angled camera to frame institution mass
cam = bpy.data.objects.get("CAM_AERIAL_ANGLED")
if cam:
    cam.location = (32.0, -34.0, 36.0)
    aim_cam(cam, (0.0, 8.0, 2.8))
    scene().camera = cam

scene()["campus_step"] = 7
print("STEP 7 done — education institution campus block")
save()
