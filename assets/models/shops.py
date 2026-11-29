"""The four market buildings (Potions, Dice Shop, Pets, Fusion Machine) as low-poly models.

Same conventions as the characters (kit.py): studs, +Z up, the front faces -Y, flat-colored
parts with letter-only names. The ground point the game places the building at is (0, 0, 0)
and is marked by a tiny "Anchor" part. Name hints for the Studio import script:
  Glow*    -> Neon            Glass* -> Glass (transparency from the JSON)
  Collider -> invisible, the only part players bump into (simple convex boxes and prisms)
"""
import math

from mathutils import Matrix, Vector

from kit import Part, at, between, box, cube, curve, dot, ell, lathe, rgb, sphere, torus


# ---------------------------------------------------------------- helpers

class Building:
    def __init__(self):
        self.parts = {}
        self.part("Anchor", rgb(255, 0, 255)).add(*cube(), at(0, 0, 0.05, 0.1, 0.1, 0.1))

    def part(self, name, color, transparency=0.0):
        if name not in self.parts:
            self.parts[name] = Part(name, color, transparency)
        return self.parts[name]

    def __getitem__(self, name):
        return self.parts[name]

    def finish(self):
        return [p for p in self.parts.values() if p.faces]


def cyl(p, a, b, r1, r2=None, segments=16):
    """Flat-capped cylinder or frustum from a to b, with a chosen number of sides."""
    h = (Vector(b) - Vector(a)).length
    r2 = r1 if r2 is None else r2
    prof = [(0, 0), (r1, 0), (r2, h), (0, h)] if r2 > 0 else [(0, 0), (r1, 0), (0, h)]
    return p.add(*lathe(prof, segments), between(a, b))


def post(p, x, y, z0, z1, r, segments=16):
    return cyl(p, (x, y, z0), (x, y, z1), r, segments=segments)


def ball(p, c, r, matrix=None):
    r = (r, r, r) if isinstance(r, (int, float)) else r
    m = at(*c, *r)
    return p.add(*(sphere(12, 24) if max(r) > 1.2 else sphere()), matrix @ m if matrix else m)


def rbox(p, size, r, matrix):
    """Box with rounded edges and corners (size centered on the origin of `matrix`)."""
    sx, sy, sz = (s / 2 for s in size)
    for dims in ((sx, sy - r, sz - r), (sx - r, sy, sz - r), (sx - r, sy - r, sz)):
        p.add(*cube(), matrix @ Matrix.Diagonal((2 * dims[0], 2 * dims[1], 2 * dims[2], 1)))
    ex, ey, ez = sx - r, sy - r, sz - r
    for u in (-1, 1):
        for v in (-1, 1):
            for a, b in (((-ex, u * ey, v * ez), (ex, u * ey, v * ez)), ((u * ex, -ey, v * ez), (u * ex, ey, v * ez)),
                         ((u * ex, v * ey, -ez), (u * ex, v * ey, ez))):
                p.add(*lathe([(0, 0), (r, 0), (r, (Vector(b) - Vector(a)).length), (0, (Vector(b) - Vector(a)).length)], 12),
                      matrix @ between(a, b))
    for x in (-ex, ex):
        for y in (-ey, ey):
            for z in (-ez, ez):
                p.add(*sphere(4, 12), matrix @ at(x, y, z, r, r, r))
    return p


def die(b, body, center, size, rz=0.0, rx=0.0, pip="Pip"):
    """A rounded die with pips on its top (1), front (2) and right (3) faces."""
    m = at(*center, rx=rx, rz=rz)
    rbox(b[body], (size, size, size), size * 0.16, m)
    h, s = size / 2, size * 0.25
    faces = [
        ((0, 0, 1), [(0, 0)]),
        ((0, -1, 0), [(-s, s), (s, -s)]),
        ((1, 0, 0), [(-s, s), (0, 0), (s, -s)]),
    ]
    for normal, spots in faces:
        n = Vector(normal)
        u = Vector((1, 0, 0)) if abs(n.x) < 0.5 else Vector((0, 1, 0))
        v = n.cross(u)
        for su, sv in spots:
            c = n * (h - 0.02) + u * su + v * sv
            cyl(b[pip], m @ c, m @ (c + n * 0.08), size * 0.09, segments=10)


def awning(b, names, x0, x1, y_wall, depth, z, tilt=20, count=7):
    """Striped sloped canopy from the wall out to y_wall - depth, with a scalloped edge."""
    w = (x1 - x0) / count
    t = math.radians(tilt)
    cy, cz = y_wall - depth / 2 * math.cos(t), z - depth / 2 * math.sin(t)
    for i in range(count):
        x = x0 + (i + 0.5) * w
        name = names[i % len(names)]
        box(b[name], (x, cy, cz), (w + 0.01, depth, 0.3), rx=tilt)
        ell(b[name], (x, y_wall - depth * math.cos(t) - 0.05, z - depth * math.sin(t) - 0.1), (w / 2, 0.15, 0.55))


def arc_slab(p, cx, cy, r_in, r_out, a0, a1, z0, z1, segments=10):
    """A curved wall piece: the ring between r_in and r_out, angles a0..a1 (degrees, 0 = -Y), z0..z1."""
    verts, faces = [], []
    for i in range(segments + 1):
        a = math.radians(a0 + (a1 - a0) * i / segments)
        dx, dy = math.sin(a), -math.cos(a)
        for r in (r_in, r_out):
            for z in (z0, z1):
                verts.append((cx + dx * r, cy + dy * r, z))
    for i in range(segments):
        q, n = i * 4, (i + 1) * 4  # 0 in-low, 1 in-high, 2 out-low, 3 out-high
        faces += [[q + 2, n + 2, n + 3, q + 3], [q, q + 1, n + 1, n], [q + 1, q + 3, n + 3, n + 1], [q, n, n + 2, q + 2]]
    e = segments * 4
    faces += [[0, 2, 3, 1], [e, e + 1, e + 3, e + 2]]
    return p.add(verts, faces)


def prism(p, points, y0, y1):
    """An extruded polygon: points are (x, z) in order, extruded from y0 to y1 (a gable, a roof)."""
    n = len(points)
    verts = [(x, y0, z) for x, z in points] + [(x, y1, z) for x, z in points]
    faces = [list(range(n))[::-1], list(range(n, 2 * n))]
    faces += [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    return p.add(verts, faces)


# ---------------------------------------------------------------- the shops

NAVY, WHITE, GOLD = rgb(40, 60, 130), rgb(245, 247, 255), rgb(255, 205, 70)
DARK = rgb(30, 25, 45)


def dice_shop():
    """A building that is one giant die, with a shop window, a striped awning and dice on the roof."""
    b = Building()
    for name, color in [("Base", rgb(60, 75, 140)), ("Die", WHITE), ("Pip", NAVY), ("Inside", DARK),
                        ("Shelf", rgb(205, 160, 105)), ("Counter", rgb(60, 110, 220)), ("CounterTop", rgb(235, 240, 255)),
                        ("Trim", GOLD), ("Glow", rgb(90, 230, 255)), ("AwningA", rgb(50, 90, 200)), ("AwningB", WHITE),
                        ("DiceRed", rgb(240, 70, 70)), ("DiceBlue", rgb(70, 150, 255)), ("DiceGold", rgb(255, 200, 60)),
                        ("DiceGreen", rgb(80, 210, 110)), ("Post", rgb(35, 40, 70)), ("GlowLamp", rgb(255, 230, 140))]:
        b.part(name, color)

    rbox(b["Base"], (19, 13, 0.7), 0.3, at(0, 0, 0.35))
    rbox(b["Die"], (13, 9, 12), 1.2, at(0, 1.5, 6.7))
    # Pips: five on the left side, three on the right, two on the top.
    for y, z in [(-1, 3.7), (-1, 9.7), (4, 3.7), (4, 9.7), (1.5, 6.7)]:
        cyl(b["Pip"], (-6.48, y, z), (-6.62, y, z), 1.0, segments=14)
    for y, z in [(-1, 9.7), (1.5, 6.7), (4, 3.7)]:
        cyl(b["Pip"], (6.48, y, z), (6.62, y, z), 1.0, segments=14)
    # Shop window: dark inside, gold frame, two shelves of small dice.
    box(b["Inside"], (0, -2.97, 6.1), (10, 0.1, 5.4))
    for x, z, sx, sz in [(0, 3.35, 10.6, 0.35), (0, 8.85, 10.6, 0.35), (-5.15, 6.1, 0.35, 5.8), (5.15, 6.1, 0.35, 5.8)]:
        box(b["Trim"], (x, -3.1, z), (sx, 0.3, sz))
    colors = ["DiceRed", "DiceBlue", "DiceGold", "DiceGreen"]
    for z in (5.0, 7.3):
        box(b["Shelf"], (0, -2.55, z - 0.2), (9.4, 0.8, 0.25))
        for i in range(6):
            die(b, colors[(i + int(z)) % 4], (-3.9 + i * 1.56, -2.55, z + 0.4), 0.8, rz=(i * 23) % 40 - 20)
    # Counter with a glowing strip.
    box(b["Counter"], (0, -4.3, 1.95), (12, 2.4, 2.5))
    rbox(b["CounterTop"], (12.6, 2.9, 0.35), 0.12, at(0, -4.35, 3.35))
    box(b["Glow"], (0, -5.52, 2.55), (11.4, 0.1, 0.28))
    for x in (-4, 4):
        die(b, "DiceRed" if x < 0 else "DiceBlue", (x, -4.4, 4.05), 1.05, rz=x * 4)
    awning(b, ["AwningA", "AwningB"], -6.4, 6.4, -3.0, 3.3, 10.4)
    # Dice tumbling on the roof.
    die(b, "DiceRed", (-2.4, 2.6, 14.4), 3.4, rz=18)
    die(b, "DiceGold", (2.9, 3.6, 14.0), 2.6, rz=-28)
    die(b, "DiceBlue", (-2.0, 2.4, 17.15), 2.2, rz=48)
    die(b, "DiceGreen", (7.9, -4.6, 1.9), 2.4, rz=32)
    # Lamp posts at the front corners.
    for x in (-8.6, 8.6):
        post(b["Post"], x, -5.7, 0.7, 7.2, 0.25, 10)
        cyl(b["Trim"], (x, -5.7, 7.2), (x, -5.7, 7.45), 0.5, segments=12)
        ball(b["GlowLamp"], (x, -5.7, 8.1), 0.65)
        cyl(b["Trim"], (x, -5.7, 8.65), (x, -5.7, 9.2), 0.55, 0, segments=12)

    c = b.part("Collider", WHITE)
    box(c, (0, 0, 0.35), (19, 13, 0.7))
    box(c, (0, 1.5, 6.7), (13, 9, 12))
    box(c, (0, -4.35, 1.95), (12.6, 2.9, 3.5))
    return b.finish()


def potion_shop():
    """A round stone tower wearing a giant glowing potion flask as its roof, with a bubbling cauldron."""
    b = Building()
    for name, color, t in [("Base", rgb(120, 105, 150), 0), ("Wall", rgb(240, 225, 250), 0), ("Stone", rgb(170, 150, 200), 0),
                           ("Inside", DARK, 0), ("Trim", GOLD, 0), ("Roof", rgb(120, 60, 180), 0),
                           ("Glass", rgb(200, 240, 255), 0.55), ("GlowLiquid", rgb(80, 255, 140), 0),
                           ("GlowBubble", rgb(200, 255, 210), 0), ("Cork", rgb(170, 115, 65), 0),
                           ("Counter", rgb(140, 80, 200), 0), ("CounterTop", rgb(205, 160, 105), 0),
                           ("Pot", rgb(45, 45, 55), 0), ("Crate", rgb(185, 130, 75), 0),
                           ("BottleRed", rgb(255, 80, 90), 0), ("BottleBlue", rgb(80, 160, 255), 0),
                           ("BottleGold", rgb(255, 210, 70), 0), ("BottlePink", rgb(255, 120, 220), 0),
                           ("Shroom", rgb(235, 60, 70), 0), ("ShroomDot", WHITE, 0)]:
        b.part(name, color, t)

    cx, cy = 0, 1.2
    cyl(b["Base"], (0, 0, 0), (0, 0, 0.7), 9.4, segments=32)
    cyl(b["Stone"], (cx, cy, 0.7), (cx, cy, 1.5), 6.3, segments=32)
    cyl(b["Wall"], (cx, cy, 1.5), (cx, cy, 7.6), 5.8, segments=32)
    for z in (3.4, 5.4):  # stone bands
        arc_slab(b["Stone"], cx, cy, 5.7, 5.95, 60, 300, z, z + 0.35, 20)
    # Front opening: dark curved panel in a gold frame.
    arc_slab(b["Inside"], cx, cy, 5.75, 5.85, -42, 42, 3.4, 7.0)
    arc_slab(b["Trim"], cx, cy, 5.8, 6.05, -46, 46, 7.0, 7.35)
    arc_slab(b["Trim"], cx, cy, 5.8, 6.05, -46, 46, 3.05, 3.4)
    for a in (-44, 44):
        arc_slab(b["Trim"], cx, cy, 5.8, 6.05, a - 2, a + 2, 3.4, 7.0, 2)
    # Little bottles on a shelf inside the opening.
    names = ["BottleRed", "BottleBlue", "BottleGold", "BottlePink"]
    for i, a in enumerate(range(-32, 33, 9)):
        r = math.radians(a)
        x, y = cx + math.sin(r) * 5.25, cy - math.cos(r) * 5.25
        ell(b[names[i % 4]], (x, y, 4.9), (0.38, 0.38, 0.45))
        cyl(b["Cork"], (x, y, 5.3), (x, y, 5.6), 0.15, segments=8)
    arc_slab(b["CounterTop"], cx, cy, 4.9, 5.75, -38, 38, 4.2, 4.4)
    # Roof ring and the giant flask on top.
    cyl(b["Roof"], (cx, cy, 7.6), (cx, cy, 8.4), 6.6, 6.2, segments=32)
    ball(b["Roof"], (cx, cy, 8.4), (6.2, 6.2, 0.6))
    ball(b["Glass"], (cx, cy, 12.6), (5.0, 5.0, 4.7))
    cyl(b["Glass"], (cx, cy, 16.6), (cx, cy, 19.4), 1.5, segments=20)
    torus(b["Glass"], (cx, cy, 19.4), 1.55, 0.3)
    cyl(b["Cork"], (cx, cy, 19.0), (cx, cy, 20.7), 1.25, 1.45, segments=16)
    ball(b["GlowLiquid"], (cx, cy, 11.6), (4.55, 4.55, 3.3))
    for x, y, z, r in [(-1.5, 0.5, 13.4, 0.5), (1.8, 0.9, 14.1, 0.38), (0.3, -0.3, 15.0, 0.3), (-0.6, 1.6, 12.2, 0.45),
                       (2.4, 2.2, 12.9, 0.32), (0.4, 1.6, 21.4, 0.55), (-0.5, 1.0, 22.8, 0.42), (0.6, 1.4, 24.0, 0.3)]:
        ball(b["GlowBubble"], (x, cy + y - 1.2 + 0.0, z), r)
    # Counter in front of the opening.
    box(b["Counter"], (0, -5.6, 1.95), (10, 1.8, 2.5))
    rbox(b["CounterTop"], (10.6, 2.3, 0.35), 0.12, at(0, -5.65, 3.35))
    box(b["Trim"], (0, -6.52, 2.6), (9.6, 0.1, 0.25))
    for i, x in enumerate((-3.5, -1.2, 1.4, 3.6)):
        ell(b[names[i]], (x, -5.6, 4.0), (0.42, 0.42, 0.5))
        cyl(b["Cork"], (x, -5.6, 4.45), (x, -5.6, 4.8), 0.17, segments=8)
    # Bubbling cauldron on the left.
    kx, ky = -7.2, -4.2
    for a in (0, 120, 240):
        r = math.radians(a)
        post(b["Pot"], kx + math.cos(r) * 1.1, ky + math.sin(r) * 1.1, 0.7, 1.6, 0.18, 8)
    ball(b["Pot"], (kx, ky, 2.5), (1.8, 1.8, 1.4))
    torus(b["Pot"], (kx, ky, 3.55), 1.55, 0.22)
    ball(b["GlowLiquid"], (kx, ky, 3.5), (1.4, 1.4, 0.15))
    for x, y, z, r in [(-0.4, 0.2, 3.75, 0.35), (0.5, -0.3, 4.3, 0.28), (0.1, 0.4, 4.9, 0.22)]:
        ball(b["GlowBubble"], (kx + x, ky + y, z), r)
    # Crates with bottles on the right.
    rbox(b["Crate"], (2.4, 2.4, 2.0), 0.1, at(7.3, -4.0, 1.7))
    rbox(b["Crate"], (1.8, 1.8, 1.5), 0.1, at(7.0, -3.8, 3.45, rz=15))
    for i, (x, y) in enumerate([(7.9, -4.7), (6.6, -4.8)]):
        ell(b[names[i + 2]], (x, y, 3.1), (0.4, 0.4, 0.5))
        cyl(b["Cork"], (x, y, 3.55), (x, y, 3.85), 0.16, segments=8)
    # Mushrooms at the back.
    for x, y, s in [(-6.5, 5.5, 1.0), (6.8, 5.0, 0.8), (-7.8, 2.6, 0.6)]:
        post(b["ShroomDot"], x, y, 0.7, 0.7 + 1.0 * s, 0.25 * s, 10)
        ball(b["Shroom"], (x, y, 0.7 + 1.0 * s), (0.75 * s, 0.75 * s, 0.5 * s))
        for a in (30, 150, 270):
            r = math.radians(a)
            ball(b["ShroomDot"], (x + math.cos(r) * 0.45 * s, y + math.sin(r) * 0.45 * s, 0.7 + 1.35 * s), 0.14 * s)

    c = b.part("Collider", WHITE)
    cyl(c, (0, 0, 0), (0, 0, 0.7), 9.4, segments=8)
    cyl(c, (cx, cy, 0.7), (cx, cy, 8.4), 6.4, segments=8)
    box(c, (0, -5.65, 1.95), (10.6, 2.3, 3.5))
    cyl(c, (kx, ky, 0.7), (kx, ky, 3.7), 1.8, segments=8)
    box(c, (7.3, -4.0, 1.7), (2.4, 2.4, 2.0))
    return b.finish()


def pet_shop():
    """A big dog house with a bone on the roof, a paw on the gable, a pet bed and food bowls."""
    b = Building()
    for name, color in [("Base", rgb(110, 190, 110)), ("Wall", rgb(255, 190, 120)), ("Plank", rgb(235, 160, 95)),
                        ("Roof", rgb(60, 170, 190)), ("Trim", rgb(255, 245, 225)), ("Inside", DARK),
                        ("Counter", rgb(230, 80, 110)), ("CounterTop", rgb(255, 245, 225)),
                        ("AwningA", rgb(240, 90, 130)), ("AwningB", WHITE), ("Paw", rgb(150, 70, 60)),
                        ("Bone", rgb(255, 245, 220)), ("Bowl", rgb(230, 60, 70)), ("Food", rgb(150, 95, 55)),
                        ("Bed", rgb(120, 140, 230)), ("Cushion", rgb(255, 230, 240)), ("Toy", rgb(255, 210, 60)),
                        ("ToyStripe", rgb(240, 80, 80)), ("Bush", rgb(70, 160, 70)), ("Glow", rgb(255, 200, 120))]:
        b.part(name, color)

    rbox(b["Base"], (19, 13, 0.7), 0.3, at(0, 0, 0.35))
    box(b["Wall"], (0, 1.5, 4.2), (13, 9, 7))
    for z in (1.6, 3.0, 4.4, 5.8, 7.2):  # plank lines on the walls
        box(b["Plank"], (0, 1.5, z), (13.1, 9.1, 0.12))
    prism(b["Wall"], [(-6.5, 7.7), (6.5, 7.7), (0, 12.2)], -3.0, 6.0)
    # Roof: two slabs with an overhang and a ridge.
    angle = math.degrees(math.atan2(4.5, 6.5))
    length = math.hypot(6.5, 4.5) + 1.4
    for side in (-1, 1):
        nx, nz = side * math.sin(math.radians(angle)), math.cos(math.radians(angle))
        mx, mz = side * 3.25 + side * 0.7 * math.cos(math.radians(angle)), 9.95 - 0.7 * math.sin(math.radians(angle))
        rbox(b["Roof"], (length, 10.6, 0.6), 0.2, at(mx + nx * 0.3, 1.5, mz + nz * 0.3, ry=side * angle))
    cyl(b["Trim"], (0, -3.9, 12.75), (0, 6.9, 12.75), 0.4, segments=12)
    # Paw print on the front gable.
    ball(b["Paw"], (0, -3.05, 9.2), (1.05, 0.12, 0.85))
    for x, z in [(-1.05, 10.2), (-0.38, 10.75), (0.38, 10.75), (1.05, 10.2)]:
        ball(b["Paw"], (x, -3.05, z), (0.36, 0.12, 0.42))
    # Window, counter and awning.
    box(b["Inside"], (0, -3.02, 5.3), (9, 0.1, 3.8))
    for x, z, sx, sz in [(0, 3.3, 9.6, 0.3), (0, 7.3, 9.6, 0.3), (-4.65, 5.3, 0.3, 4.3), (4.65, 5.3, 0.3, 4.3)]:
        box(b["Trim"], (x, -3.12, z), (sx, 0.3, sz))
    box(b["Counter"], (0, -4.3, 1.95), (12, 2.4, 2.5))
    rbox(b["CounterTop"], (12.6, 2.9, 0.35), 0.12, at(0, -4.35, 3.35))
    box(b["Glow"], (0, -5.52, 2.55), (11.4, 0.1, 0.28))
    awning(b, ["AwningA", "AwningB"], -5.6, 5.6, -3.0, 2.6, 8.3, count=6)
    # A bone on the ridge.
    cyl(b["Bone"], (-2.0, 1.5, 13.6), (2.0, 1.5, 13.6), 0.45, segments=12)
    for x in (-2.2, 2.2):
        for dy in (-0.45, 0.45):
            ball(b["Bone"], (x, 1.5 + dy, 13.6), 0.62)
    # Pet bed, bowls and a toy ball out front.
    torus(b["Bed"], (7.3, -4.2, 1.15), 1.35, 0.45)
    ball(b["Cushion"], (7.3, -4.2, 1.0), (1.35, 1.35, 0.3))
    for x in (-8.1, -6.4):
        cyl(b["Bowl"], (x, -4.8, 0.7), (x, -4.8, 1.35), 0.55, 0.8, segments=16)
        ball(b["Food"], (x, -4.8, 1.3), (0.65, 0.65, 0.15))
    ball(b["Toy"], (-7.4, -2.7, 1.25), 0.55)
    torus(b["ToyStripe"], (-7.4, -2.7, 1.25), 0.55, 0.08, rx=60)
    # Bushes at the back corners and lanterns by the window.
    for x, y, r in [(-8.0, 5.0, 1.3), (-7.2, 5.6, 0.9), (8.0, 5.0, 1.2), (7.3, 5.7, 0.85)]:
        ball(b["Bush"], (x, y, 0.7 + r * 0.8), r)
    for x in (-5.8, 5.8):
        box(b["Trim"], (x, -3.4, 7.1), (0.15, 0.8, 0.15))
        ball(b["Glow"], (x, -3.75, 6.5), 0.4)

    c = b.part("Collider", WHITE)
    box(c, (0, 0, 0.35), (19, 13, 0.7))
    box(c, (0, 1.5, 4.2), (13, 9, 7))
    prism(c, [(-6.5, 7.7), (6.5, 7.7), (0, 12.2)], -3.0, 6.0)
    box(c, (0, -4.35, 1.95), (12.6, 2.9, 3.5))
    return b.finish()


def fusion_machine():
    """A glass reactor on a stepped platform: three feeders pipe brainrots in, a swirling core fuses them."""
    b = Building()
    for name, color, t in [("Metal", rgb(70, 55, 120), 0), ("MetalDark", rgb(40, 32, 70), 0), ("Trim", rgb(255, 205, 70), 0),
                           ("Glass", rgb(170, 230, 255), 0.6), ("GlowRing", rgb(200, 90, 255), 0),
                           ("GlowCore", rgb(120, 255, 240), 0), ("GlowSwirl", rgb(255, 120, 230), 0),
                           ("GlowFeed", rgb(60, 230, 220), 0), ("Pipe", rgb(110, 95, 160), 0), ("Coil", rgb(220, 120, 60), 0),
                           ("GlowScreen", rgb(80, 220, 255), 0), ("GlowRed", rgb(255, 70, 80), 0),
                           ("GlowGreen", rgb(90, 255, 120), 0)]:
        b.part(name, color, t)

    tx, ty = 0, 5  # tank center (the game puts it 5 studs behind the origin)
    cyl(b["MetalDark"], (tx, ty, 0), (tx, ty, 1.0), 8.8, segments=8)
    cyl(b["Metal"], (tx, ty, 1.0), (tx, ty, 2.2), 7.2, 6.8, segments=8)
    torus(b["GlowRing"], (tx, ty, 1.05), 7.6, 0.18)
    # Glass chamber with collars, ribs and glowing rings.
    cyl(b["Glass"], (tx, ty, 2.2), (tx, ty, 12.6), 4.2, segments=24)
    for z0, z1 in ((2.2, 3.7), (11.4, 12.9)):
        cyl(b["Metal"], (tx, ty, z0), (tx, ty, z1), 4.9, segments=24)
        torus(b["Trim"], (tx, ty, (z0 + z1) / 2), 4.95, 0.22)
    for i in range(6):
        a = math.radians(i * 60 + 30)
        x, y = tx + math.sin(a) * 4.35, ty - math.cos(a) * 4.35
        box(b["MetalDark"], (x, y, 7.55), (0.45, 0.45, 7.8), rz=-i * 60 - 30)
    for z in (4.2, 10.9):
        torus(b["GlowRing"], (tx, ty, z), 4.45, 0.2)
    # The core and a swirl of sparks around it.
    ball(b["GlowCore"], (tx, ty, 7.5), 2.0)
    for i in range(26):
        a = i * 0.75
        z = 4.3 + i * 0.25
        r = 3.0 - 0.6 * math.sin(i * 0.25)
        ball(b["GlowSwirl"], (tx + math.cos(a) * r, ty + math.sin(a) * r, z), 0.22 + 0.08 * math.sin(i))
    # Dome and antenna.
    ball(b["Metal"], (tx, ty, 12.9), (4.9, 4.9, 2.8))
    cyl(b["Trim"], (tx, ty, 15.4), (tx, ty, 19.2), 0.3, 0.2, segments=10)
    for z, r in ((16.4, 0.9), (17.6, 0.65)):
        torus(b["Trim"], (tx, ty, z), r, 0.12)
    ball(b["GlowCore"], (tx, ty, 19.6), 0.7)
    # Tesla coils on both sides.
    for side in (-1, 1):
        x = tx + side * 6.3
        cyl(b["MetalDark"], (x, ty, 2.2), (x, ty, 10.2), 0.75, segments=12)
        for k in range(8):
            torus(b["Coil"], (x, ty, 3.0 + k * 0.85), 1.0, 0.2)
        ball(b["GlowSwirl"], (x, ty, 10.8), 0.85)
        torus(b["Trim"], (x, ty, 10.2), 0.85, 0.15)
    # Three feeders in an arc in front, each piped into the chamber.
    for deg in (-40, 0, 40):
        a = math.radians(deg)
        fx, fy = tx + math.sin(a) * 10, ty - math.cos(a) * 10
        cyl(b["Metal"], (fx, fy, 0), (fx, fy, 3.4), 1.5, 1.3, segments=12)
        torus(b["GlowFeed"], (fx, fy, 3.2), 1.35, 0.15)
        cyl(b["Trim"], (fx, fy, 3.4), (fx, fy, 4.8), 0.9, 1.8, segments=16)
        ball(b["GlowFeed"], (fx, fy, 4.4), (1.3, 1.3, 0.2))
        # Pipe: out the back of the feeder, arching into the chamber wall.
        ox, oy = math.sin(a), -math.cos(a)
        p0 = Vector((fx - ox * 1.2, fy - oy * 1.2, 1.6))
        p2 = Vector((tx + ox * 4.9, ty + oy * 4.9, 5.2))
        p1 = (p0 + p2) / 2 + Vector((0, 0, 3.2))
        pts = [tuple((1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t * t * p2) for t in (i / 8 for i in range(9))]
        curve(b["Pipe"], pts, 0.42, segments=10)
        for t in (0.3, 0.7):
            q = (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t * t * p2
            dot(b["GlowFeed"], tuple(q), 0.52)
    # Console up front.
    rbox(b["Metal"], (8, 2.4, 2.6), 0.2, at(0, -9, 1.3))
    rbox(b["MetalDark"], (8.4, 2.6, 0.4), 0.12, at(0, -9.1, 2.75, rx=-18))
    box(b["GlowScreen"], (0, -9.1, 3.0), (4.2, 1.5, 0.1), rx=-18)
    for i, x in enumerate((-3.3, -2.6, 2.6, 3.3)):
        dot(b["GlowRed" if i % 2 else "GlowGreen"], (x, -9.4, 3.0), 0.22)

    c = b.part("Collider", WHITE)
    cyl(c, (tx, ty, 0), (tx, ty, 2.2), 8.8, segments=8)
    cyl(c, (tx, ty, 2.2), (tx, ty, 15.5), 5.0, segments=8)
    for side in (-1, 1):
        box(c, (tx + side * 6.3, ty, 6.2), (2.4, 2.4, 8.0))
    for deg in (-40, 0, 40):
        a = math.radians(deg)
        cyl(c, (tx + math.sin(a) * 10, ty - math.cos(a) * 10, 0), (tx + math.sin(a) * 10, ty - math.cos(a) * 10, 4.8), 1.6, segments=8)
    box(c, (0, -9, 1.5), (8.4, 2.6, 3.0))
    return b.finish()


SHOPS = {
    "dice_shop": dice_shop,
    "potion_shop": potion_shop,
    "pet_shop": pet_shop,
    "fusion_machine": fusion_machine,
}
