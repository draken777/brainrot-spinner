"""Builds the low-poly brainrot models in Blender and exports them for Roblox.

Run headless:
  blender -b --python assets/models/make_models.py -- batch1          (one FBX for a whole batch)
  blender -b --python assets/models/make_models.py -- tung_tung_tung_sahur   (one character)
  blender -b --python assets/models/make_models.py -- previews batch1 (a picture of each character)

Characters live in chars_*.py, one function per brainrot id, built from kit.py. Every tinted
part is cut into STRIPES horizontal bands named <Part>_<n> (1 = top), so the Rainbow variant
can paint one rainbow color per band. In a batch FBX each object is named <id>__<Part>_<n>,
and <batch>.json holds every part's color, because Roblox imports the meshes grey.
"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import chars_common  # noqa: E402
import chars_epic  # noqa: E402
import chars_legendary  # noqa: E402
import chars_pets  # noqa: E402
import chars_rare  # noqa: E402
from kit import KEEP_COLOR, rgb  # noqa: E402

STRIPES = 7  # rainbow bands, one per rainbow color
SPACING = 7  # studs between characters in a batch
RAINBOW = [(255, 0, 0), (255, 130, 0), (255, 230, 0), (0, 210, 60), (0, 130, 255), (80, 0, 220), (170, 0, 255)]

CHARACTERS = {}
for module in (chars_common, chars_rare, chars_epic, chars_legendary, chars_pets):
    CHARACTERS.update(module.CHARACTERS)

BATCHES = {
    "batch1": ["la_vaca_saturno_saturnita", "tralalero_tralala", "ballerina_cappuccina", "brr_brr_patapim",
               "bombardino_crocodilo", "chimpanzini_bananini", "lirili_larila", "bombombini_gusini",
               "cappuccino_assassino", "trippi_troppi", "boneca_ambalabu"],
    "batch2": ["girafa_celestre", "frigo_camello", "glorbo_fruttodrillo", "trulimero_trulicina", "bobritto_bandito",
               "il_cacto_hipopotamo", "ta_ta_ta_sahur", "burbaloni_dogolini", "espressona_signora"],
    "batch3": ["bananita_dolfinita", "blueberrinni_octopussini", "bobrini_cocosini", "brri_brri_bicus",
               "cocofanto_elefanto", "el_bobrito_de_kurvito", "frulli_frulla", "gorillo_watermellondrillo",
               "orangutini_ananasini", "rhino_toasterino", "talpa_di_ferro", "u_din_din_dun"],
    "batch4": ["banh_mi_ram_ram", "barontin_baronto", "burger_hotspot", "burrito_hotspot", "chimpanzini_capuchini",
               "garamaraman", "graipussi_medussi", "serpentini_toiletini", "spijuniro_golubiro", "tigroligre_frutonni",
               "tigrrullini_watermellini", "tracotocutulo", "tric_trac_baraboom", "zibra_zubra_zibralini"],
    "batch5": ["tung_tung_tung_sahur"],  # its own batch, so it gets an import script like the others
    "batch6": ["pinguino_pizzaiolo", "lumaca_turbina"],
    "enhanced1": ["la_vaca_saturno_saturnita"],  # enhanced remakes, one at a time
    "enhanced2": ["tralalero_tralala"],
    "enhanced3": ["ballerina_cappuccina"],
    "enhanced4": ["brr_brr_patapim"],
    "enhanced5": ["bombardino_crocodilo"],
    "enhanced6": ["chimpanzini_bananini"],
    "enhanced7": ["lirili_larila"],
    "enhanced8": ["bombombini_gusini"],
    "enhanced9": ["cappuccino_assassino"],
    "enhanced10": ["trippi_troppi"],
    "enhanced11": ["boneca_ambalabu"],
    "enhanced12": ["girafa_celestre"],
    "enhanced13": ["frigo_camello"],
    "enhanced14": ["glorbo_fruttodrillo"],
    "enhanced15": ["trulimero_trulicina"],
    "enhanced16": ["bobritto_bandito"],
    "enhanced17": ["il_cacto_hipopotamo"],
    "enhanced18": ["ta_ta_ta_sahur"],
    "enhanced19": ["burbaloni_dogolini"],
    "enhanced20": ["espressona_signora"],
    "enhanced21": ["bananita_dolfinita"],
    "enhanced22": ["blueberrinni_octopussini"],
    "enhanced23": ["bobrini_cocosini"],
    "enhanced24": ["brri_brri_bicus"],
    "enhanced25": ["cocofanto_elefanto"],
    "enhanced26": ["el_bobrito_de_kurvito"],
    "enhanced27": ["frulli_frulla"],
    "enhanced28": ["gorillo_watermellondrillo"],
    "enhanced29": ["orangutini_ananasini"],
    "enhanced30": ["rhino_toasterino"],
    "enhanced31": ["talpa_di_ferro"],
    "enhanced32": ["u_din_din_dun"],
    "enhanced33": ["barontin_baronto"],
    "enhanced34": ["banh_mi_ram_ram", "burger_hotspot", "burrito_hotspot", "chimpanzini_capuchini", "garamaraman",
                   "graipussi_medussi", "serpentini_toiletini", "spijuniro_golubiro", "tigroligre_frutonni",
                   "tigrrullini_watermellini", "tracotocutulo", "tric_trac_baraboom",
                   "zibra_zubra_zibralini"],  # the rest of the Common remakes, in one import
    "enhanced35": ["serpentini_toiletini"],  # re-import after it was lost in a doubled setup run
    "pets": ["pebble_pup", "lucky_ladybug", "coin_cat", "clover_fox", "golden_dragonling"],
}


# ---------------------------------------------------------------- scene objects

def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def material(name, color, transparency=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = color
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in color[:3]] + [1]
    if mat.node_tree is None:
        mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = linear
    bsdf.inputs["Roughness"].default_value = 0.6
    bsdf.inputs["Alpha"].default_value = 1 - transparency
    return mat


def setup_render(scene, path, width, height):
    """EEVEE with a soft sky and a sun, so colors look close to Roblox."""
    scene.render.engine = 'BLENDER_EEVEE'
    scene.view_settings.view_transform = 'Standard'
    world = bpy.data.worlds.new("Sky")
    world.use_nodes = True
    background = world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = (1, 1, 1, 1)
    background.inputs["Strength"].default_value = 0.55
    scene.world = world
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN'))
    sun.data.energy = 2.8
    sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35))
    scene.collection.objects.link(sun)
    scene.render.film_transparent = True
    scene.render.resolution_x, scene.render.resolution_y = width, height
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def make_object(part, offset, prefix):
    mesh = bpy.data.meshes.new(part.name)
    mesh.from_pydata([tuple(v + offset) for v in part.verts], [], part.faces)
    mesh.update()
    # Smooth shading, but keep corners crisp (boxes, cylinder caps).
    bm = bmesh.new()
    bm.from_mesh(mesh)
    for face in bm.faces:
        face.smooth = True
    for edge in bm.edges:
        if len(edge.link_faces) == 2 and edge.calc_face_angle(0) > math.radians(50):
            edge.smooth = False
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(material(part.name, part.color, part.transparency))
    obj = bpy.data.objects.new(prefix + part.name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def cut_stripes(obj, top, bottom):
    """Replaces obj with one object per horizontal band, named <name>_<band> (1 = top band)."""
    height = (top - bottom) / STRIPES
    pieces = []
    for band in range(1, STRIPES + 1):
        hi, lo = top - (band - 1) * height, top - band * height
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        if band < STRIPES:  # the bottom band keeps everything below it
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, lo),
                                   plane_no=(0, 0, 1), clear_inner=True)
        if band > 1:  # the top band keeps everything above it
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, hi),
                                   plane_no=(0, 0, 1), clear_outer=True)
        if len(bm.faces) == 0:
            bm.free()
            continue
        mesh = obj.data.copy()
        bm.to_mesh(mesh)
        bm.free()
        piece = bpy.data.objects.new(f"{obj.name}_{band}", mesh)
        bpy.context.scene.collection.objects.link(piece)
        pieces.append(piece)
    bpy.data.objects.remove(obj)
    return pieces


def build_character(name, offset, prefix):
    """Adds one character to the scene. Returns its objects, {part: [r, g, b, transparency]}, faces."""
    parts = CHARACTERS[name]()
    objects = [make_object(p, offset, prefix) for p in parts]
    tinted = [o for o, p in zip(objects, parts) if p.name not in KEEP_COLOR]
    zs = [v.co.z for o in tinted for v in o.data.vertices]
    result = [o for o, p in zip(objects, parts) if p.name in KEEP_COLOR]
    for obj in tinted:
        result += cut_stripes(obj, max(zs), min(zs))
    colors = {p.name: [round(c * 255) for c in p.color[:3]] + [p.transparency] for p in parts}
    return result, colors, sum(len(p.faces) for p in parts)


# ---------------------------------------------------------------- export and previews

def export(objects, path):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects:
        obj.select_set(True)
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, apply_scale_options='FBX_SCALE_ALL',
                             axis_forward='-Z', axis_up='Y', mesh_smooth_type='OFF', bake_space_transform=True)


def paint_rainbow(objects):
    """Recolors banded objects like the game's Rainbow variant, for a preview render."""
    for obj in objects:
        band = obj.name.rsplit("_", 1)[-1]
        if band.isdigit():
            obj.data.materials.clear()
            obj.data.materials.append(material(obj.name, rgb(*RAINBOW[int(band) - 1])))


def render(path, count):
    scene = bpy.context.scene
    cam_data = bpy.data.cameras.new("Cam")
    cam_data.type = 'ORTHO'
    cam_data.ortho_scale = max(count, 1.3) * SPACING
    cam = bpy.data.objects.new("Cam", cam_data)
    scene.collection.objects.link(cam)
    center = Vector(((count - 1) * SPACING / 2, 0, 3.0))
    cam.location = center + Vector((0, -40, 16))
    cam.rotation_euler = (center - cam.location).to_track_quat('-Z', 'Y').to_euler()
    scene.camera = cam
    setup_render(scene, path, 300 * max(count, 2), 330)
    bpy.data.objects.remove(cam)


def preview(name):
    """Renders one character from a three-quarter view into previews/<id>.png."""
    clear_scene()
    objects, _, _ = build_character(name, Vector((0, 0, 0)), "")
    zs = [(o.matrix_world @ v.co).z for o in objects for v in o.data.vertices]
    top = max(zs)
    scene = bpy.context.scene
    cam_data = bpy.data.cameras.new("Cam")
    cam_data.lens = 50
    cam = bpy.data.objects.new("Cam", cam_data)
    scene.collection.objects.link(cam)
    target = Vector((0, 0, top * 0.48))
    distance = 2.4 * max(top, 4.2)
    cam.location = target + Vector((0.45, -0.9, 0.3)).normalized() * distance
    cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
    scene.camera = cam
    os.makedirs(os.path.join(HERE, "previews"), exist_ok=True)
    setup_render(scene, os.path.join(HERE, "previews", name + ".png"), 640, 640)


def build(names, out_name, prefixed):
    clear_scene()
    objects, all_colors, tris = [], {}, 0
    for i, name in enumerate(names):
        objs, colors, count = build_character(name, Vector((i * SPACING, 0, 0)), f"{name}__" if prefixed else "")
        objects += objs
        all_colors[name] = colors
        tris += count
    out = os.path.join(HERE, out_name)
    export(objects, out + ".fbx")
    with open(out + ".json", "w") as f:
        json.dump(all_colors, f, indent=1)
    render(out + ".png", len(names))
    paint_rainbow(objects)
    render(out + "_rainbow.png", len(names))
    print(f"BUILT {out_name}: {len(names)} characters, {len(objects)} parts, ~{tris} faces")


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args and args[0] == "previews":
        for arg in args[1:]:
            for name in BATCHES.get(arg, [arg]):
                preview(name)
        args = []
    for arg in args:
        if arg in BATCHES:
            build(BATCHES[arg], arg, True)
        else:
            build([arg], arg, False)
