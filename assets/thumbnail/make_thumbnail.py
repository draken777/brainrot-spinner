"""Renders the game thumbnail (1920x1080) in Blender from the game's own brainrot models.

  blender -b --python assets/thumbnail/make_thumbnail.py -- [out.png]
  blender -b --python assets/thumbnail/make_thumbnail.py -- icon [out.png]   (512x512 game icon)

Layout, following what top Roblox spin games do: one big hero (a Rainbow brainrot on a podium,
light rays behind it) with an in-game style floating label (name, mutation, income), a shocked
blocky avatar throwing a dice at it, and a small logo in the corner. Everything is original:
the brainrot comes from assets/models, the rest is built here.
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.join(HERE, "..", "models")
sys.path.insert(0, MODELS)

import make_models as mm  # noqa: E402
from kit import Kit, box, rgb  # noqa: E402

FONT = "C:/Windows/Fonts/ariblk.ttf"  # Arial Black: heavy, and its letters fill cleanly
WIDTH, HEIGHT = 1920, 1080
HERO = "tung_tung_tung_sahur"
HERO_NAME = "Tung Tung Tung Sahur"
HERO_INCOME = "$275M/s"  # its $1.1M/s x250 for Rainbow (Config/Brainrots/Mythic, Config/Variants)
RAINBOW = [(255, 40, 40), (255, 140, 0), (255, 225, 0), (40, 220, 70), (30, 140, 255), (110, 60, 255), (200, 60, 255)]

random.seed(7)


# ---------------------------------------------------------------- materials

def lin(c):
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c[:3]] + [1]


def mat(name, color, emission=0.0, rough=0.5, alpha=1.0, metal=0.0, shiny=True):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    c = lin([v / 255 for v in color])
    bsdf.inputs["Base Color"].default_value = c
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if not shiny:
        bsdf.inputs["Specular IOR Level"].default_value = 0.0  # no reflections (flat title text)
    if emission > 0:
        bsdf.inputs["Emission Color"].default_value = c
        bsdf.inputs["Emission Strength"].default_value = emission
    if alpha < 1:
        bsdf.inputs["Alpha"].default_value = alpha
        m.surface_render_method = 'BLENDED'
    m.diffuse_color = c
    return m


def link(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj


def mesh_obj(name, verts, faces, material):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    obj = link(bpy.data.objects.new(name, me))
    obj.data.materials.append(material)
    return obj


def group(name, objects, location=(0, 0, 0), rotation=(0, 0, 0), scale=1.0):
    empty = link(bpy.data.objects.new(name, None))
    for o in objects:
        o.parent = empty
    empty.location, empty.rotation_euler, empty.scale = location, Euler([math.radians(a) for a in rotation]), (scale,) * 3
    return empty


def height_of(objects):
    zs = [(o.matrix_world @ v.co).z for o in objects for v in o.data.vertices]
    return max(zs) - min(zs)


# ---------------------------------------------------------------- camera and screen placement

def make_camera():
    cam = link(bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")))
    cam.data.lens = 35
    cam.data.sensor_width = 36
    cam.location = (0, -21, 2.4)
    cam.rotation_euler = (Vector((0.4, 0, 3.9)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = cam
    bpy.context.view_layer.update()
    return cam


def screen(cam, u, v, depth):
    """World point at screen position (u right, v up; -1..1 edge to edge) `depth` studs in front of
    the camera."""
    half_w = depth * cam.data.sensor_width / (2 * cam.data.lens)
    half_h = half_w * HEIGHT / WIDTH
    return cam.matrix_world @ Vector((u * half_w, v * half_h, -depth))


def screen_height(cam, depth):
    return 2 * depth * cam.data.sensor_width / (2 * cam.data.lens) * HEIGHT / WIDTH


# ---------------------------------------------------------------- text

def color_mat(name, emission=0.8):
    """Matte material that takes its color from the mesh's "Col" color attribute."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nodes, links = m.node_tree.nodes, m.node_tree.links
    bsdf = nodes["Principled BSDF"]
    attr = nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "Col"
    links.new(attr.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(attr.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = emission
    bsdf.inputs["Roughness"].default_value = 1.0
    bsdf.inputs["Specular IOR Level"].default_value = 0.0
    return m


def islands(bm):
    """Connected pieces of a mesh (one per letter, or two for letters like i)."""
    parent = list(range(len(bm.verts)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for e in bm.edges:
        a, b = find(e.verts[0].index), find(e.verts[1].index)
        parent[a] = b
    groups = {}
    for v in bm.verts:
        groups.setdefault(find(v.index), []).append(v)
    return list(groups.values())


def gradient(colors, t):
    t = min(max(t, 0.0), 1.0) * (len(colors) - 1)
    i = min(int(t), len(colors) - 2) if len(colors) > 1 else 0
    if len(colors) == 1:
        return colors[0]
    f = t - i
    return [colors[i][k] * (1 - f) + colors[i + 1][k] * f for k in range(3)]


def text(cam, body, u, v, size, colors, axis="z", depth=9.0, outline=True, tilt=0.0, thin=False, per_letter=False):
    """Thick title text facing the camera at screen (u, v); size is a share of the screen height.
    colors: a top-to-bottom gradient (axis "z"), a left-to-right one (axis "x"), or with
    per_letter one solid color per letter. Outlines are rings of shifted copies of the letters
    (rounded, no spikes at sharp corners): white then dark, or just a thin dark one."""
    world_size = size * screen_height(cam, depth)
    curve = bpy.data.curves.new(f"T{body}", 'FONT')
    curve.body = body
    curve.font = bpy.data.fonts.load(FONT, check_existing=True)
    curve.size = world_size
    curve.align_x, curve.align_y = 'CENTER', 'CENTER'
    curve.extrude = world_size * 0.05
    curve.bevel_depth = world_size * 0.01
    obj = link(bpy.data.objects.new(f"Text_{body}", curve))
    obj.location = screen(cam, u, v, depth)
    obj.rotation_euler = cam.rotation_euler.copy()
    obj.rotation_euler.rotate_axis('Z', math.radians(tilt))
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.convert(target='MESH')
    obj = bpy.context.view_layer.objects.active

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='BEAUTY', ngon_method='EAR_CLIP')
    bm.verts.ensure_lookup_table()
    vertex_colors = [None] * len(bm.verts)
    xs, ys = [v.co.x for v in bm.verts], [v.co.y for v in bm.verts]
    if per_letter:
        pieces = sorted(islands(bm), key=lambda vs: sum(v.co.x for v in vs) / len(vs))
        for i, vs in enumerate(pieces):
            for v in vs:
                vertex_colors[v.index] = colors[i % len(colors)]
    else:
        lo, hi = (min(xs), max(xs)) if axis == "x" else (min(ys), max(ys))
        for v in bm.verts:
            p = v.co.x if axis == "x" else v.co.y
            t = (p - lo) / max(hi - lo, 1e-6)
            vertex_colors[v.index] = gradient(colors, t if axis == "x" else 1 - t)
    bm.to_mesh(obj.data)
    bm.free()
    attr = obj.data.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
    for i, c in enumerate(vertex_colors):
        attr.data[i].color = lin([x / 255 for x in c])
    obj.data.materials.clear()
    obj.data.materials.append(color_mat(f"C{body}"))
    objs = [obj]

    layers = [(0.07, (20, 12, 30), 0.12)] if thin else ([(0.06, (255, 255, 255), 0.1), (0.13, (20, 12, 30), 0.2)] if outline else [])
    for width, color, back in layers:
        shape = obj.data.copy()
        shape.materials.clear()
        shape.materials.append(mat(f"O{body}{width}", color, emission=0.9, rough=1.0, shiny=False))
        for poly in shape.polygons:
            poly.material_index = 0
        steps = 16
        for k in range(steps):
            a = 2 * math.pi * k / steps
            copy = link(bpy.data.objects.new(f"Outline_{body}_{width}_{k}", shape))
            offset = Vector((math.cos(a) * width, math.sin(a) * width, -back)) * world_size
            copy.matrix_world = obj.matrix_world @ Matrix.Translation(offset)
            objs.append(copy)
    return objs



# ---------------------------------------------------------------- props

def rounded_cube(name, size, material):
    bpy.ops.mesh.primitive_cube_add(size=size)
    cube = bpy.context.active_object
    cube.name = name
    bevel = cube.modifiers.new("Bevel", 'BEVEL')
    bevel.width, bevel.segments = size * 0.18, 5
    cube.data.materials.append(material)
    for f in cube.data.polygons:
        f.use_smooth = True
    return cube


PIPS = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (-1, 1), (1, -1), (1, 1)],
        5: [(-1, -1), (-1, 1), (0, 0), (1, -1), (1, 1)], 6: [(-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1)]}


def dice(name, size, color, pip_color, location, rotation, glow=0.0):
    body = rounded_cube(name, size, mat(name, color, emission=glow, rough=0.25))
    pip_mat = mat(name + "Pip", pip_color, rough=0.4)
    h, step, r = size / 2, size * 0.27, size * 0.085
    # face value -> (normal axis, sign); opposite faces add up to 7
    faces = {1: (2, 1), 6: (2, -1), 2: (1, -1), 5: (1, 1), 3: (0, 1), 4: (0, -1)}
    parts = [body]
    for value, (axis, sign) in faces.items():
        for a, b in PIPS[value]:
            p = [0.0, 0.0, 0.0]
            others = [i for i in range(3) if i != axis]
            p[axis] = sign * (h - r * 0.25)
            p[others[0]], p[others[1]] = a * step, b * step
            bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=p, segments=16, ring_count=8)
            pip = bpy.context.active_object
            scale = [1, 1, 1]
            scale[axis] = 0.45
            pip.scale = scale
            pip.data.materials.append(pip_mat)
            parts.append(pip)
    return group(name + "Group", parts, location, rotation)


def sparkle(name, center, size, color=(255, 255, 230), facing=None):
    """A flat four-pointed star facing the camera."""
    verts, faces = [(0, 0, 0)], []
    for i in range(8):
        a = math.pi / 4 * i
        r = size if i % 2 == 0 else size * 0.22
        verts.append((math.cos(a) * r, math.sin(a) * r, 0))
    for i in range(8):
        faces.append([0, 1 + i, 1 + (i + 1) % 8])
    obj = mesh_obj(name, verts, faces, mat(name, color, emission=4.0))
    obj.location = center
    if facing:
        obj.rotation_euler = facing
    return obj


def sunburst(center, rays=28, radius=60):
    """Alternating light rays behind the hero, on a wall facing the camera."""
    colors = [mat("RayA", (255, 70, 200), emission=1.1), mat("RayB", (125, 45, 235), emission=1.1)]
    verts, faces_a, faces_b = [Vector(center)], [], []
    for i in range(rays):
        a1, a2 = 2 * math.pi * i / rays, 2 * math.pi * (i + 1) / rays
        for a in (a1, a2):
            verts.append(Vector(center) + Vector((math.cos(a) * radius, 0, math.sin(a) * radius)))
        (faces_a if i % 2 == 0 else faces_b).append([0, len(verts) - 2, len(verts) - 1])
    obj = mesh_obj("Rays", [tuple(v) for v in verts], faces_a + faces_b, colors[0])
    obj.data.materials.append(colors[1])
    for poly in obj.data.polygons[len(faces_a):]:
        poly.material_index = 1
    return obj


def halo(center, radii_alpha):
    """Soft glow behind the hero: stacked see-through discs."""
    for i, (r, a) in enumerate(radii_alpha):
        bpy.ops.mesh.primitive_circle_add(vertices=64, radius=r, fill_type='TRIFAN', location=center,
                                          rotation=(math.radians(90), 0, 0))
        disc = bpy.context.active_object
        disc.location.y += i * 0.05
        disc.data.materials.append(mat(f"Halo{i}", (255, 245, 190), emission=2.5, alpha=a))


# ---------------------------------------------------------------- characters

def avatar():
    """A generic blocky avatar (classic starter colors), arms up in surprise, holding a dice."""
    k = Kit()
    skin, shirt = k.part("Skin", rgb(255, 205, 60)), k.part("Shirt", rgb(30, 110, 225))
    pants, shoes = k.part("Pants", rgb(80, 175, 60)), k.part("Shoes", rgb(40, 40, 50))
    for side in (-1, 1):
        box(pants, (side * 0.5, 0, 1.15), (0.95, 0.95, 2.1))
        box(shoes, (side * 0.5, -0.06, 0.12), (1.0, 1.1, 0.25))
    box(shirt, (0, 0, 3.2), (2.0, 1.0, 2.0))
    box(skin, (-1.48, 0, 4.95), (0.95, 0.95, 2.0), ry=12)  # arm up, holding the dice
    box(skin, (1.75, -0.35, 3.95), (2.0, 0.95, 0.95), rz=-25, ry=-10)  # arm pointing at the hero
    box(skin, (0, 0, 4.85), (1.3, 1.25, 1.25))
    k.face(0, -0.63, 4.95, s=0.58, brows=-25, mouth="open")
    objs = [mm.make_object(p, Vector((0, 0, 0)), "Avatar_") for p in k.finish()]
    return objs


def hero(target_height, location, rotation):
    objs, _, _ = mm.build_character(HERO, Vector((0, 0, 0)), "Hero_")
    mm.paint_rainbow(objs)
    for o in objs:  # a bit of shine on the rainbow bands
        for m in o.data.materials:
            m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.3
            m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value
            m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.25
    scale = target_height / height_of(objs)
    return group("Hero", objs, location, rotation, scale)


# ---------------------------------------------------------------- scene

def setup(out, width, height):
    """Empty scene with render settings and a purple sky; sets the image size used by screen()."""
    global WIDTH, HEIGHT
    WIDTH, HEIGHT = width, height
    mm.clear_scene()
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.view_settings.view_transform = 'Standard'
    scene.render.resolution_x, scene.render.resolution_y = WIDTH, HEIGHT
    scene.render.filepath = out
    try:
        scene.eevee.use_raytracing = True
        scene.eevee.use_shadows = True
    except AttributeError:
        pass
    world = bpy.data.worlds.new("World")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.25, 0.1, 0.45, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.8
    scene.world = world


def build(out):
    setup(out, 1920, 1080)
    cam = make_camera()
    hero_x = 3.6

    # Light: a warm key from the front left, a pink rim behind the hero, soft fill.
    key = link(bpy.data.objects.new("Key", bpy.data.lights.new("Key", 'SUN')))
    key.data.energy, key.data.angle = 3.2, math.radians(8)
    key.rotation_euler = (math.radians(55), math.radians(-25), math.radians(-30))
    rim = link(bpy.data.objects.new("Rim", bpy.data.lights.new("Rim", 'POINT')))
    rim.data.energy, rim.data.color, rim.data.shadow_soft_size = 4500, (1, 0.6, 0.9), 2
    rim.location = (hero_x + 1, 4.5, 8)

    # Backdrop: light rays and a glow behind the hero, a glossy floor, a gold podium.
    sunburst((hero_x, 14, 4.8))
    halo((hero_x, 9, 4.8), [(7.8, 0.06), (6.6, 0.07), (5.4, 0.09), (4.3, 0.11), (3.3, 0.13)])
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0))
    bpy.context.active_object.data.materials.append(mat("Floor", (110, 40, 170), rough=0.25))
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=3.4, depth=0.5, location=(hero_x, 0.5, 0.25))
    bpy.context.active_object.data.materials.append(mat("Podium", (255, 195, 50), rough=0.25, metal=0.6))
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=2.9, depth=0.12, location=(hero_x, 0.5, 0.55))
    bpy.context.active_object.data.materials.append(mat("PodiumTop", (230, 40, 90), rough=0.4))

    hero(6.6, (hero_x, 0.5, 0.6), (0, 0, -22))
    group("Avatar", avatar(), (-5.9, -2.0, 0), (0, 0, 28), 0.88)
    dice("HeldDice", 0.85, (255, 255, 255), (20, 20, 30), (-6.95, -2.4, 5.95), (20, 35, 10))
    dice("BigDice", 1.7, (150, 70, 255), (255, 255, 255), (-1.2, -5.0, 5.6), (25, 38, 18), glow=0.6)
    for i, (x, y, z, s) in enumerate(((-12.5, 6, 4.5, 1.0), (10.8, 5, 9.6, 1.2), (-3.5, 10, 10.5, 0.8),
                                      (11.5, 2, 1.8, 0.9))):
        color = [(255, 210, 60), (60, 210, 255), (255, 90, 160), (110, 230, 90)][i]
        dice(f"Dice{i}", s, color, (255, 255, 255), (x, y, z), (random.uniform(0, 90), random.uniform(0, 90), 0))

    # Loot on the floor in front: gold coins and a few dice.
    coin_mat, rim_mat = mat("CoinFace", (255, 215, 60), emission=0.35, rough=0.3, metal=0.3), mat("CoinRim", (240, 165, 30), emission=0.25, rough=0.35, metal=0.3)
    for i in range(16):
        y = random.uniform(-5.5, -2.5)
        x = random.choice([random.uniform(-8.0, -3.0), random.uniform(1.5, 8.0)])
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.42, depth=0.12,
                                            location=(x, y, 0.06 + random.uniform(0, 0.25)),
                                            rotation=(math.radians(random.uniform(-25, 25)), math.radians(random.uniform(-25, 25)), 0))
        coin = bpy.context.active_object
        coin.data.materials.append(coin_mat)
        coin.data.materials.append(rim_mat)
        for poly in coin.data.polygons:
            poly.material_index = 0 if abs(poly.normal.z) > 0.9 else 1
    for i, (x, y) in enumerate(((-7.6, -4.6), (7.4, -4.8), (-1.6, -5.2))):
        color = [(255, 90, 160), (255, 210, 60), (60, 210, 255)][i]
        dice(f"FloorDice{i}", 0.8, color, (255, 255, 255), (x, y, 0.4), (0, 0, random.uniform(0, 90)))

    facing = cam.rotation_euler.copy()
    for i in range(14):
        a = random.uniform(0, 2 * math.pi)
        r = random.uniform(3.6, 6.0)
        c = (hero_x + math.cos(a) * r, -1.5, min(4.4 + math.sin(a) * r * 0.9, 6.3))
        sparkle(f"Spark{i}", c, random.uniform(0.18, 0.42), facing=facing)
    for i, (dx, dz, s) in enumerate(((-0.3, 1.4, 0.4), (1.3, -0.6, 0.3), (-1.3, -1.0, 0.22))):
        sparkle(f"DiceSpark{i}", (-1.2 + dx, -5.6, 5.6 + dz), s, facing=facing)

    # The hero's floating label, like the game's name signs, and a small logo top left.
    text(cam, HERO_NAME, 0.36, 0.91, 0.045, [(255, 255, 255)], thin=True)
    text(cam, "RAINBOW", 0.36, 0.8, 0.095, RAINBOW, per_letter=True)
    text(cam, HERO_INCOME, 0.36, 0.645, 0.125, [(170, 255, 120), (60, 220, 60), (20, 160, 40)], axis="z")
    text(cam, "BRAINROT", -0.72, 0.84, 0.085, [(255, 230, 70), (255, 150, 30)], axis="z", tilt=4)
    text(cam, "SPINNER", -0.72, 0.68, 0.085, [(120, 220, 255), (40, 120, 255)], axis="z", tilt=4)

    bpy.ops.render.render(write_still=True)
    print("THUMBNAIL", out)


def build_icon(out):
    """The square game icon: the same rainbow hero up close in front of the rays, a dice, and the
    logo big enough to read at the small sizes icons are shown at."""
    setup(out, 1024, 1024)
    scene = bpy.context.scene  # 1024x1024; Roblox scales it to its 512x512 icon
    cam = link(bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")))
    cam.data.lens, cam.data.sensor_width = 35, 36
    cam.location = (0, -11.0, 3.0)
    cam.rotation_euler = (Vector((0, 0, 4.3)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    scene.camera = cam
    bpy.context.view_layer.update()

    key = link(bpy.data.objects.new("Key", bpy.data.lights.new("Key", 'SUN')))
    key.data.energy, key.data.angle = 3.2, math.radians(8)
    key.rotation_euler = (math.radians(55), math.radians(-25), math.radians(-30))
    rim = link(bpy.data.objects.new("Rim", bpy.data.lights.new("Rim", 'POINT')))
    rim.data.energy, rim.data.color, rim.data.shadow_soft_size = 3000, (1, 0.6, 0.9), 2
    rim.location = (1, 4, 7)

    sunburst((0, 10, 3.6), rays=22)
    halo((0, 6, 3.6), [(5.2, 0.07), (4.3, 0.09), (3.4, 0.11), (2.6, 0.14)])
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0))
    bpy.context.active_object.data.materials.append(mat("Floor", (110, 40, 170), rough=0.25))
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=2.8, depth=0.5, location=(0, 0.5, 0.25))
    bpy.context.active_object.data.materials.append(mat("Podium", (255, 195, 50), rough=0.25, metal=0.6))

    hero(7.0, (0.3, 0.5, 0.5), (0, 0, -15))
    dice("IconDice", 1.9, (150, 70, 255), (255, 255, 255), (-3.0, -3.4, 1.4), (25, 38, 18), glow=0.6)
    dice("IconDice2", 1.0, (255, 210, 60), (255, 255, 255), (3.2, -3.0, 0.9), (10, 20, 35))
    facing = cam.rotation_euler.copy()
    for i, (x, z, size) in enumerate(((-2.6, 4.6, 0.35), (3.0, 4.0, 0.3), (2.4, 2.4, 0.22), (-1.9, 2.0, 0.2))):
        sparkle(f"IconSpark{i}", (x, -1.5, z), size, facing=facing)

    text(cam, "BRAINROT", 0, 0.81, 0.165, [(255, 230, 70), (255, 150, 30)], tilt=4)
    text(cam, "SPINNER", 0, 0.6, 0.165, [(120, 220, 255), (40, 120, 255)], tilt=4)

    bpy.ops.render.render(write_still=True)
    print("ICON", out)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args and args[0] == "icon":
        build_icon(os.path.abspath(args[1]) if len(args) > 1 else os.path.join(HERE, "icon_v3.png"))
    else:
        build(os.path.abspath(args[0]) if args else os.path.join(HERE, "thumbnail_v3.png"))
