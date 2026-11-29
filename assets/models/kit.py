"""Mesh building blocks for brainrot models (no Blender scene code here).

Units are studs, +Z up, the character faces -Y. A character is a Kit: a list of named,
flat-colored Parts. Part names are letters only (the game splits stripes off with _<n>).
"""
import math

from mathutils import Matrix, Vector

SEGMENTS = 16  # around every round shape; low enough for Roblox, high enough to look smooth
KEEP_COLOR = {"Eye", "Pupil", "Mouth", "Brow", "Teeth"}  # must match BrainrotModel.KEEP_COLOR


def rgb(r, g, b):
    return (r / 255, g / 255, b / 255, 1)


WHITE, BLACK = rgb(250, 250, 250), rgb(15, 15, 15)


class Part:
    """Collects verts/faces for one output object (one MeshPart in Roblox)."""

    def __init__(self, name, color, transparency=0.0):
        assert name.isalpha(), name
        self.name, self.color, self.transparency = name, color, transparency
        self.verts, self.faces = [], []

    def add(self, verts, faces, matrix=Matrix.Identity(4)):
        start = len(self.verts)
        self.verts += [matrix @ Vector(v) for v in verts]
        self.faces += [[i + start for i in f] for f in faces]
        return self


# ---------------------------------------------------------------- raw shapes (around the origin)

def lathe(profile, segments=SEGMENTS):
    """Spins a (radius, z) profile around Z. Radius 0 at either end becomes a pole."""
    verts, faces, rings = [], [], []
    for r, z in profile:
        if r == 0:
            rings.append([len(verts)])
            verts.append((0, 0, z))
            continue
        ring = []
        for i in range(segments):
            a = 2 * math.pi * i / segments
            ring.append(len(verts))
            verts.append((math.cos(a) * r, math.sin(a) * r, z))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1:
            faces += [[a[0], b[(i + 1) % segments], b[i]] for i in range(segments)]
        elif len(b) == 1:
            faces += [[a[i], a[(i + 1) % segments], b[0]] for i in range(segments)]
        else:
            faces += [[a[i], a[(i + 1) % segments], b[(i + 1) % segments], b[i]] for i in range(segments)]
    return verts, faces


def capsule_profile(length, r1, r2, steps=3):
    """Rounded tube from z=0 to z=length, radius r1 at the bottom and r2 at the top."""
    prof = []
    for i in range(steps + 1):
        a = -math.pi / 2 + (math.pi / 2) * i / steps
        prof.append((r1 * math.cos(a), r1 * math.sin(a)))
    for i in range(steps + 1):
        a = (math.pi / 2) * i / steps
        prof.append((r2 * math.cos(a), length + r2 * math.sin(a)))
    prof[0] = (0, prof[0][1])
    prof[-1] = (0, prof[-1][1])
    return prof


def sphere(rings=8, segments=SEGMENTS):
    prof = [(math.sin(math.pi * i / rings), -math.cos(math.pi * i / rings)) for i in range(rings + 1)]
    prof[0], prof[-1] = (0, -1), (0, 1)
    return lathe(prof, segments)


def cube():
    verts = [(-.5, -.5, -.5), (.5, -.5, -.5), (.5, .5, -.5), (-.5, .5, -.5),
             (-.5, -.5, .5), (.5, -.5, .5), (.5, .5, .5), (-.5, .5, .5)]
    faces = [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    return verts, faces


def torus_shape(radius, thickness, segments=SEGMENTS, sides=8):
    verts, faces = [], []
    for i in range(segments):
        a = 2 * math.pi * i / segments
        for j in range(sides):
            b = 2 * math.pi * j / sides
            r = radius + thickness * math.cos(b)
            verts.append((math.cos(a) * r, math.sin(a) * r, thickness * math.sin(b)))
    for i in range(segments):
        for j in range(sides):
            a, b = i * sides + j, i * sides + (j + 1) % sides
            c, d = ((i + 1) % segments) * sides + (j + 1) % sides, ((i + 1) % segments) * sides + j
            faces.append([a, d, c, b])
    return verts, faces


# ---------------------------------------------------------------- placement

def at(x, y, z, sx=1.0, sy=1.0, sz=1.0, rx=0.0, ry=0.0, rz=0.0):
    rot = (Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Rotation(math.radians(ry), 4, 'Y')
           @ Matrix.Rotation(math.radians(rx), 4, 'X'))
    return Matrix.Translation((x, y, z)) @ rot @ Matrix.Diagonal((sx, sy, sz, 1))


def between(p1, p2):
    """Matrix that moves a Z-axis shape starting at the origin to run from p1 toward p2."""
    p1, p2 = Vector(p1), Vector(p2)
    rot = Vector((0, 0, 1)).rotation_difference((p2 - p1).normalized()).to_matrix().to_4x4()
    return Matrix.Translation(p1) @ rot


# ---------------------------------------------------------------- shapes placed into a part

def ell(p, c, r, rx=0.0, ry=0.0, rz=0.0):
    """Ellipsoid at c with radii r (a number or (rx, ry, rz))."""
    r = (r, r, r) if isinstance(r, (int, float)) else r
    big = max(r) > 1.2  # big balls need more faces to look round
    return p.add(*(sphere(12, 24) if big else sphere()), at(*c, *r, rx=rx, ry=ry, rz=rz))


def ell_stripes(p, c, r, offsets, width=0.12, bulge=0.03):
    """Bands around an ellipsoid (c, r), cut across X at each offset (-1..1 of r.x)."""
    for t in offsets:
        f = math.sqrt(max(0.0, 1 - t * t))
        ell(p, (c[0] + t * r[0], c[1], c[2]), (width, r[1] * f + bulge, r[2] * f + bulge))


def tube(p, a, b, r1, r2=None):
    """Rounded tube (capsule) from a to b."""
    length = (Vector(b) - Vector(a)).length
    return p.add(*lathe(capsule_profile(length, r1, r2 or r1)), between(a, b))


def cyl(p, a, b, r1, r2=None):
    """Flat-capped cylinder (or cone frustum with r2) from a to b."""
    h = (Vector(b) - Vector(a)).length
    r2 = r1 if r2 is None else r2
    prof = [(0, 0), (r1, 0), (r2, h), (0, h)] if r2 > 0 else [(0, 0), (r1, 0), (0, h)]
    return p.add(*lathe(prof), between(a, b))


def cone(p, a, b, r):
    return cyl(p, a, b, r, 0)


def box(p, c, size, rx=0.0, ry=0.0, rz=0.0):
    return p.add(*cube(), at(*c, *size, rx=rx, ry=ry, rz=rz))


def torus(p, c, radius, thickness, rx=0.0, ry=0.0, rz=0.0, sx=1.0, sy=1.0):
    segments = SEGMENTS * 2 if radius > 1 else SEGMENTS  # big rings need more sides to look round
    return p.add(*torus_shape(radius, thickness, segments), at(*c, sx, sy, 1, rx=rx, ry=ry, rz=rz))


def shape(p, prof, c, sx=1.0, sy=1.0, sz=1.0, rx=0.0, ry=0.0, rz=0.0):
    """A lathe profile placed and scaled (for bodies like bottles, cups, bread)."""
    return p.add(*lathe(prof), at(*c, sx, sy, sz, rx=rx, ry=ry, rz=rz))


def thin(p, a, b, r1, r2=None, segments=8):
    """A small rounded tube with fewer sides (seams, laces, whiskers, mouths): cheap on triangles."""
    length = (Vector(b) - Vector(a)).length
    return p.add(*lathe(capsule_profile(length, r1, r2 or r1, steps=2), segments), between(a, b))


def dot(p, c, r):
    """A small low-poly ball (eye highlights, rivets, seeds)."""
    r = (r, r, r) if isinstance(r, (int, float)) else r
    return p.add(*sphere(6, 10), at(*c, *r))


def curve(p, points, r, segments=8):
    """A smooth line of thin tubes through points (smiles, frowns, rope, vines)."""
    for a, b in zip(points, points[1:]):
        thin(p, a, b, r, segments=segments)
    return p


def surface(c, r, direction):
    """The point on the ellipsoid (center c, radii r) in the given direction, and its outward normal."""
    r = (r, r, r) if isinstance(r, (int, float)) else r
    d = Vector(direction).normalized()
    t = 1 / math.sqrt(sum((d[i] / r[i]) ** 2 for i in range(3)))
    point = Vector(c) + d * t
    normal = Vector([d[i] / r[i] ** 2 for i in range(3)]).normalized()
    return point, normal


def patch(p, c, r, direction, size, depth=0.04, lift=0.0):
    """A flat oval stuck onto an ellipsoid body (spots, craters, bellies, buttons).
    size is a number or (width, height); depth is how far it stands out."""
    point, normal = surface(c, r, direction)
    w, h = (size, size) if isinstance(size, (int, float)) else size
    rot = Vector((0, 0, 1)).rotation_difference(normal).to_matrix().to_4x4()
    # keep the patch's "height" running up the body where possible
    return p.add(*sphere(6, 12), Matrix.Translation(point + normal * lift) @ rot @ Matrix.Diagonal((w, h, depth, 1)))


# ---------------------------------------------------------------- a character

class Kit:
    def __init__(self):
        self.parts = []
        self.eye = self.part("Eye", WHITE)
        self.pupil = self.part("Pupil", BLACK)
        self.mouth = self.part("Mouth", rgb(60, 15, 15))
        self.brow = self.part("Brow", rgb(50, 30, 20))
        self.teeth = self.part("Teeth", WHITE)

    def part(self, name, color, transparency=0.0):
        assert all(p.name != name for p in self.parts), name
        p = Part(name, color, transparency)
        self.parts.append(p)
        return p

    def face(self, x, y, z, s=1.0, brows=None, mouth="flat", gap=None, teeth=False, shine=True):
        """Cartoon face. (x, y, z) is the front surface between the eyes; s scales it.
        brows: angle in degrees (positive = angry, negative = worried), None for no brows.
        mouth: "flat", "open", "smile", "grin", "frown" or None.
        shine: a small white highlight on each pupil, so the eyes look alive."""
        g = 0.34 * s if gap is None else gap
        for side in (-1, 1):
            ell(self.eye, (x + side * g, y + 0.07 * s, z), (0.28 * s, 0.15 * s, 0.34 * s))
            px, pz = x + side * g * 0.88, z - 0.04 * s
            ell(self.pupil, (px, y - 0.06 * s, pz), (0.11 * s, 0.05 * s, 0.13 * s))
            if shine:
                dot(self.eye, (px - 0.035 * s, y - 0.105 * s, pz + 0.05 * s), 0.035 * s)
            if brows is not None:
                box(self.brow, (x + side * g, y - 0.02 * s, z + 0.45 * s), (0.45 * s, 0.1 * s, 0.1 * s), ry=-side * brows)
        mz = z - 0.7 * s
        if mouth == "flat":
            ell(self.mouth, (x, y + 0.03 * s, mz), (0.38 * s, 0.08 * s, 0.1 * s))
        elif mouth == "open":
            ell(self.mouth, (x, y + 0.04 * s, mz), (0.3 * s, 0.09 * s, 0.24 * s))
        elif mouth in ("smile", "grin", "frown"):
            bend = -0.13 if mouth == "frown" else 0.14
            pts = [(x + t * 0.4 * s, y + 0.03 * s, mz + bend * s * t * t) for t in (i / 3 for i in range(-3, 4))]
            curve(self.mouth, pts, 0.065 * s)
        if mouth == "grin" or teeth:
            box(self.teeth, (x, y - 0.02 * s, mz + 0.08 * s), (0.36 * s, 0.06 * s, 0.12 * s))

    def legs(self, p, spots, top, r=0.2, foot=None, foot_size=1.0, bottom=0.2):
        """Straight legs from z=top down to the ground at each (x, y), with optional feet."""
        for x, y in spots:
            tube(p, (x, y, top), (x, y, bottom + r), r)
            if foot is not None:
                ell(foot, (x, y - 0.15 * foot_size, 0.2 * foot_size), (0.3 * foot_size, 0.42 * foot_size, 0.2 * foot_size))

    def finish(self):
        """Drops face parts that stayed empty."""
        return [p for p in self.parts if p.faces]
