"""Pets sold at the Pets stall (see kit.py for the building blocks). Chibi style: a big round head
(about half their height), big glossy eyes that sit on the face, blush, short stubby legs, and one
signature detail each. About 2 studs tall; they follow their owner around.

Coordinates: studs, +Z up, the pet faces -Y, feet on z = 0.
"""
import math

from mathutils import Vector

from kit import Kit, at, cone, cyl, lathe, rgb, sphere, torus, tube

BLUSH = rgb(255, 150, 175)


# ---------------------------------------------------------------- helpers

def ball(p, c, r, rx=0.0, ry=0.0, rz=0.0):
    """A smoother ellipsoid than kit.ell (pets are seen up close)."""
    r = (r, r, r) if isinstance(r, (int, float)) else r
    return p.add(*sphere(10, 20), at(*c, *r, rx=rx, ry=ry, rz=rz))


def front(e, dx, dz, out=0.0):
    """The point on the front (-Y) of ellipsoid e = (center, radii), dx right and dz up from its
    center, moved `out` studs further forward (negative = into the surface)."""
    (cx, cy, cz), (ax, ay, az) = e
    t = max(0.0, 1 - (dx / ax) ** 2 - (dz / az) ** 2)
    return (cx + dx, cy - ay * math.sqrt(t) - out, cz + dz)


def turn(e, dx):
    """Degrees to turn something at dx so it faces out from the ellipsoid's curve."""
    return math.degrees(math.asin(max(-0.95, min(0.95, dx / e[1][0])))) * 0.8


def on_surface(e, direction, sink=0.0):
    """The point where a ray from e's center along `direction` meets its surface, pulled `sink`
    studs back toward the center."""
    (c, r), d = e, Vector(direction)
    k = 1 / math.sqrt(sum((d[i] / r[i]) ** 2 for i in range(3)))
    hit = Vector(c) + d * k
    return tuple(hit - (hit - Vector(c)).normalized() * sink)


def eyes(k, head, gap, z, size=1.0, sclera=False, happy=False):
    """Big cartoon eyes on the head's front: black ovals with two white shines. `sclera` puts them
    on white eyeballs (for dark faces); `happy` draws closed ^ ^ eyes instead."""
    for side in (-1, 1):
        dx = side * gap
        rz = side * turn(head, dx)
        if happy:
            a = front(head, dx - 0.1 * size, z - 0.03 * size, 0.0)
            b = front(head, dx, z + 0.06 * size, 0.0)
            c = front(head, dx + 0.1 * size, z - 0.03 * size, 0.0)
            tube(k.pupil, a, b, 0.03 * size)
            tube(k.pupil, b, c, 0.03 * size)
            continue
        if sclera:
            ball(k.eye, front(head, dx, z, -0.04), (0.15 * size, 0.08, 0.18 * size), rz=rz)
            ball(k.pupil, front(head, dx, z - 0.02 * size, 0.0), (0.09 * size, 0.05, 0.12 * size), rz=rz)
        else:
            ball(k.pupil, front(head, dx, z, -0.01), (0.115 * size, 0.06, 0.155 * size), rz=rz)
        ball(k.eye, front(head, dx - 0.035 * size, z + 0.055 * size, 0.045), (0.042 * size, 0.02, 0.048 * size), rz=rz)
        ball(k.eye, front(head, dx + 0.04 * size, z - 0.06 * size, 0.04), 0.02 * size)


def cheeks(part, head, gap, z):
    for side in (-1, 1):
        ball(part, front(head, side * gap, z, -0.012), (0.095, 0.03, 0.06), rz=side * turn(head, side * gap))


def w_mouth(part, e, z, w=0.07, r=0.017):
    """A tiny cat-like "w" mouth on the front of ellipsoid e."""
    pts = [front(e, x * w, z + dz, 0.0) for x, dz in ((-1, 0.02), (-0.5, -0.02), (0, 0.012), (0.5, -0.02), (1, 0.02))]
    for a, b in zip(pts, pts[1:]):
        tube(part, a, b, r)


def membrane(p, pts, thickness=0.03):
    """A thin flat sheet (wing skin) through a fan of points, pts[0] being the root. Built with a
    front and a back face so it shows from both sides."""
    pts = [Vector(v) for v in pts]
    n = (pts[1] - pts[0]).cross(pts[2] - pts[0]).normalized() * thickness / 2
    count = len(pts)
    verts = [tuple(v + n) for v in pts] + [tuple(v - n) for v in pts]
    faces = []
    for i in range(1, count - 1):
        faces.append([0, i, i + 1])
        faces.append([count, count + i + 1, count + i])
    for i in range(count):
        j = (i + 1) % count
        faces.append([i, j, count + j, count + i])
    return p.add(verts, faces)


# ---------------------------------------------------------------- pets

def pebble_pup():
    """A round grey puppy with floppy ears, a pebble patch, and a red collar with a gold tag."""
    k = Kit()
    fur, patch = k.part("Fur", rgb(178, 181, 194)), k.part("Patch", rgb(122, 126, 142))
    ears, light = k.part("Ears", rgb(112, 116, 132)), k.part("Muzzle", rgb(238, 238, 244))
    nose, collar = k.part("Nose", rgb(38, 36, 42)), k.part("Collar", rgb(232, 58, 72))
    tag, blush = k.part("Tag", rgb(255, 205, 60)), k.part("Blush", BLUSH)

    body = ((0, 0.25, 0.6), (0.42, 0.5, 0.4))
    ball(fur, *body)
    ball(patch, (0.16, 0.36, 0.97), (0.22, 0.26, 0.07))
    for x, y in ((-0.22, 0.0), (0.22, 0.0), (-0.22, 0.5), (0.22, 0.5)):
        tube(fur, (x, y, 0.42), (x, y, 0.12), 0.12)
        ball(light, (x, y - 0.03, 0.07), (0.13, 0.15, 0.08))
    tube(fur, (0, 0.72, 0.72), (0, 0.9, 1.0), 0.07)
    ball(fur, (0, 0.93, 1.06), 0.09)

    head = ((0, -0.2, 1.32), (0.6, 0.52, 0.52))
    ball(fur, *head)
    ball(patch, (0.25, -0.1, 1.78), (0.2, 0.2, 0.07))
    muzzle = (front(head, 0, -0.17, -0.1), (0.25, 0.16, 0.16))
    ball(light, *muzzle)
    ball(nose, front(muzzle, 0, 0.06, -0.015), (0.085, 0.05, 0.06))
    w_mouth(k.mouth, muzzle, -0.06)
    eyes(k, head, 0.23, 0.07)
    cheeks(blush, head, 0.38, -0.09)
    for side in (-1, 1):
        ball(ears, (side * 0.56, -0.15, 1.22), (0.13, 0.2, 0.36), ry=side * -15)

    torus(collar, (0, -0.02, 0.92), 0.36, 0.06)
    cyl(tag, (0, -0.37, 0.8), (0, -0.43, 0.8), 0.085)
    return k.finish()


def lucky_ladybug():
    """A chubby ladybug with a glossy spotted shell and four-leaf clovers on its antennae."""
    k = Kit()
    shell, dots = k.part("Shell", rgb(236, 40, 52)), k.part("Dots", rgb(30, 25, 36))
    body, leaf = k.part("Body", rgb(42, 36, 48)), k.part("Leaf", rgb(70, 205, 95))
    blush = k.part("Blush", BLUSH)

    ball(body, (0, 0.15, 0.4), (0.6, 0.68, 0.32))
    dome = ((0, 0.2, 0.55), (0.66, 0.72, 0.5))
    ball(shell, *dome)
    ball(dots, dome[0], (0.03, 0.735, 0.515))  # the line between the wings
    for d in ((0.5, -0.35, 0.75), (-0.5, -0.35, 0.75), (0.75, 0.3, 0.55), (-0.75, 0.3, 0.55),
              (0.4, 0.65, 0.8), (-0.4, 0.65, 0.8), (0.3, 0.1, 1.0), (-0.3, 0.1, 1.0)):
        ball(dots, on_surface(dome, d, 0.08), 0.13)
    for side in (-1, 1):
        for y in (-0.15, 0.2, 0.5):
            tube(body, (side * 0.45, y, 0.3), (side * 0.64, y - 0.05, 0.04), 0.045)

    head = ((0, -0.5, 0.62), (0.42, 0.36, 0.38))
    ball(body, *head)
    eyes(k, head, 0.16, 0.06, size=0.9, sclera=True)
    cheeks(blush, head, 0.29, -0.12)
    for side in (-1, 1):
        mid, tip = (side * 0.25, -0.62, 1.25), (side * 0.36, -0.6, 1.45)
        tube(body, (side * 0.12, -0.5, 0.95), mid, 0.03)
        tube(body, mid, tip, 0.03)
        for angle in (45, 135, 225, 315):  # a four-leaf clover facing forward
            a = math.radians(angle)
            for s in (-1, 1):
                perp = a + s * math.pi / 2
                c = (tip[0] + math.cos(a) * 0.075 + math.cos(perp) * 0.028, tip[1] - 0.01,
                     tip[2] + math.sin(a) * 0.075 + math.sin(perp) * 0.028)
                ball(leaf, c, (0.045, 0.02, 0.045))
    return k.finish()


def coin_cat():
    """A sitting golden lucky cat: one paw waving, the other holding a big coin, a bell collar."""
    k = Kit()
    fur, cream = k.part("Fur", rgb(255, 205, 85)), k.part("Cream", rgb(255, 242, 210))
    inner, collar = k.part("Inner", rgb(255, 160, 172)), k.part("Collar", rgb(226, 45, 62))
    bell, coin = k.part("Bell", rgb(255, 215, 70)), k.part("Coin", rgb(255, 226, 100))
    rim, whisker = k.part("Rim", rgb(214, 148, 34)), k.part("Whisker", rgb(150, 100, 50))
    blush = k.part("Blush", BLUSH)

    fur.add(*lathe([(0, 0), (0.42, 0.04), (0.5, 0.3), (0.46, 0.6), (0.32, 0.85), (0, 0.95)], 20), at(0, 0.1, 0))
    ball(cream, (0, -0.2, 0.45), (0.34, 0.3, 0.36))
    for side in (-1, 1):
        ball(cream, (side * 0.22, -0.32, 0.08), (0.14, 0.17, 0.09))
    tube(fur, (0, 0.5, 0.15), (0.3, 0.68, 0.4), 0.08)
    tube(fur, (0.3, 0.68, 0.4), (0.35, 0.62, 0.75), 0.08)
    ball(cream, (0.35, 0.6, 0.82), 0.09)

    head = ((0, 0, 1.35), (0.6, 0.5, 0.48))
    ball(fur, *head)
    muzzle = (front(head, 0, -0.14, -0.11), (0.22, 0.13, 0.13))
    ball(cream, *muzzle)
    ball(inner, front(muzzle, 0, 0.06, -0.015), (0.06, 0.035, 0.04))
    w_mouth(k.mouth, muzzle, -0.04)
    eyes(k, head, 0.24, 0.06, happy=True)
    cheeks(blush, head, 0.38, -0.1)
    for side in (-1, 1):
        cone(fur, (side * 0.32, 0, 1.68), (side * 0.46, 0.02, 2.05), 0.2)
        cone(inner, (side * 0.32, -0.1, 1.7), (side * 0.44, -0.08, 1.98), 0.12)
        for w in (-1, 1):
            start = front(head, side * 0.2, -0.13 + w * 0.04, -0.02)
            tube(whisker, start, (side * 0.56, start[1] - 0.04, start[2] + w * 0.05), 0.012)

    torus(collar, (0, 0, 0.92), 0.36, 0.06)
    ball(bell, (0, -0.38, 0.83), 0.1)
    cyl(k.pupil, (0, -0.47, 0.8), (0, -0.48, 0.8), 0.04)

    cyl(rim, (0, -0.36, 0.48), (0, -0.48, 0.48), 0.3)
    cyl(coin, (0, -0.47, 0.48), (0, -0.5, 0.48), 0.24)
    for dx, dz in ((0, 0.07), (0, -0.07), (0.07, 0), (-0.07, 0)):  # a clover stamped on the coin
        ball(rim, (dx, -0.505, 0.48 + dz), (0.055, 0.02, 0.055))
    tube(fur, (-0.38, -0.1, 0.75), (-0.27, -0.45, 0.64), 0.1)  # paw on the coin
    ball(cream, (-0.26, -0.52, 0.64), (0.11, 0.1, 0.1))
    tube(fur, (0.42, -0.05, 0.85), (0.6, -0.15, 1.25), 0.11)  # waving paw
    ball(cream, (0.62, -0.17, 1.33), (0.12, 0.1, 0.12))
    return k.finish()


def clover_fox():
    """An orange fox with a fluffy cheek ruff, a huge white-tipped tail and a clover on its head."""
    k = Kit()
    fur, white = k.part("Fur", rgb(255, 132, 42)), k.part("White", rgb(252, 246, 238))
    dark, inner = k.part("Socks", rgb(72, 46, 36)), k.part("Inner", rgb(255, 205, 175))
    nose, leaf = k.part("Nose", rgb(38, 28, 28)), k.part("Leaf", rgb(60, 196, 86))
    blush = k.part("Blush", BLUSH)

    ball(fur, (0, 0.25, 0.68), (0.38, 0.55, 0.38))
    ball(white, (0, -0.12, 0.72), (0.26, 0.22, 0.3))
    for x, y in ((-0.2, 0.0), (0.2, 0.0), (-0.2, 0.5), (0.2, 0.5)):
        tube(fur, (x, y, 0.58), (x, y, 0.36), 0.11)
        tube(dark, (x, y, 0.4), (x, y, 0.1), 0.1)
    for c, r in (((0, 0.8, 0.8), (0.22, 0.25, 0.22)), ((0, 1.0, 1.05), (0.26, 0.26, 0.28)),
                 ((0, 1.05, 1.35), (0.24, 0.22, 0.24))):
        ball(fur, c, r)
    ball(white, (0, 1.02, 1.58), 0.18)

    head = ((0, -0.25, 1.38), (0.56, 0.48, 0.46))
    ball(fur, *head)
    for side in (-1, 1):
        ball(white, (side * 0.36, -0.42, 1.2), (0.22, 0.18, 0.18))
    snout = (front(head, 0, -0.13, -0.12), (0.18, 0.24, 0.13))
    ball(white, *snout)
    ball(nose, front(snout, 0, 0.03, -0.015), (0.075, 0.05, 0.05))
    w_mouth(k.mouth, snout, -0.06, w=0.05)
    eyes(k, head, 0.22, 0.08)
    cheeks(blush, head, 0.35, -0.08)
    for side in (-1, 1):
        cone(fur, (side * 0.28, -0.22, 1.7), (side * 0.42, -0.2, 2.25), 0.2)
        cone(inner, (side * 0.29, -0.33, 1.72), (side * 0.41, -0.31, 2.1), 0.11)
        cone(dark, (side * 0.395, -0.2, 2.08), (side * 0.42, -0.2, 2.25), 0.07)

    tip = (0.14, -0.28, 2.08)
    tube(leaf, (0.08, -0.3, 1.82), tip, 0.025)
    for angle in (45, 135, 225, 315):
        a = math.radians(angle)
        for s in (-1, 1):
            perp = a + s * math.pi / 2
            ball(leaf, (tip[0] + math.cos(a) * 0.08 + math.cos(perp) * 0.03, tip[1],
                        tip[2] + math.sin(a) * 0.08 + math.sin(perp) * 0.03), (0.05, 0.022, 0.05))
    return k.finish()


def golden_dragonling():
    """A chubby golden dragon with bat wings, curved ivory horns, belly plates and a spade tail."""
    k = Kit()
    scales, belly = k.part("Scales", rgb(255, 195, 45)), k.part("Belly", rgb(255, 240, 178))
    wing, horn = k.part("Wing", rgb(255, 112, 48)), k.part("Horn", rgb(255, 248, 226))
    blush = k.part("Blush", BLUSH)

    body = ((0, 0.2, 0.72), (0.45, 0.55, 0.48))
    ball(scales, *body)
    for dz in (-0.24, -0.08, 0.08, 0.24):
        ball(belly, front(body, 0, dz, -0.07), (0.27 - abs(dz) * 0.3, 0.11, 0.09))
    for i in range(4):
        y = -0.05 + i * 0.22
        z = body[0][2] + body[1][2] * math.sqrt(max(0.0, 1 - ((y - body[0][1]) / body[1][1]) ** 2))
        cone(horn, (0, y, z - 0.04), (0, y + 0.06, z + 0.16), 0.07)
    for x, y in ((-0.25, 0.05), (0.25, 0.05), (-0.25, 0.45), (0.25, 0.45)):
        tube(scales, (x, y, 0.42), (x, y, 0.13), 0.13)
        for dx in (-0.06, 0, 0.06):
            ball(horn, (x + dx, y - 0.13, 0.04), 0.035)
    tube(scales, (0, 0.7, 0.5), (0, 1.1, 0.35), 0.16, 0.1)
    tube(scales, (0, 1.1, 0.35), (0, 1.4, 0.42), 0.1, 0.05)
    ball(wing, (0, 1.52, 0.44), (0.15, 0.17, 0.03))

    head = ((0, -0.25, 1.45), (0.55, 0.48, 0.46))
    ball(scales, *head)
    snout = (front(head, 0, -0.15, -0.14), (0.3, 0.22, 0.18))
    ball(scales, *snout)
    for side in (-1, 1):
        ball(k.pupil, front(snout, side * 0.1, 0.07, -0.01), (0.035, 0.02, 0.03))
    w_mouth(k.mouth, snout, -0.05)
    eyes(k, head, 0.22, 0.1)
    cheeks(blush, head, 0.36, -0.06)
    for side in (-1, 1):
        tube(horn, (side * 0.22, -0.1, 1.8), (side * 0.32, 0.0, 2.05), 0.07, 0.05)
        tube(horn, (side * 0.32, 0.0, 2.05), (side * 0.36, 0.15, 2.2), 0.05, 0.02)
        cone(wing, (side * 0.48, -0.15, 1.52), (side * 0.76, -0.05, 1.62), 0.08)
        tube(scales, (side * 0.35, -0.25, 0.8), (side * 0.3, -0.45, 0.6), 0.08)

        root = Vector((side * 0.35, 0.3, 1.0))
        tips = [Vector((side * 1.15, 0.45, 1.7)), Vector((side * 1.32, 0.55, 1.25)), Vector((side * 1.05, 0.6, 0.85))]
        outline = [root]
        for i, tip_point in enumerate(tips):
            outline.append(tip_point)
            if i < len(tips) - 1:
                outline.append(root.lerp((tip_point + tips[i + 1]) / 2, 0.78))  # scallop between fingers
        membrane(wing, [tuple(v) for v in outline])
        for i, tip_point in enumerate(tips):
            tube(scales, tuple(root), tuple(tip_point), 0.05 if i == 0 else 0.035)
    return k.finish()


CHARACTERS = {f.__name__: f for f in (pebble_pup, lucky_ladybug, coin_cat, clover_fox, golden_dragonling)}
