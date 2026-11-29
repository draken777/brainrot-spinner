"""Common brainrots (see kit.py for the building blocks). Each one is a full remake in the style of
the enhanced Legendary/Epic/Rare models: eyes sitting on the face, more props, more materials."""
import math

from mathutils import Matrix, Vector

from kit import (WHITE, Kit, at, box, cone, curve, cyl, dot, ell, lathe, patch, rgb, shape, sphere, surface,
                 thin, torus, tube)

SKIN = rgb(235, 190, 155)
TIGER, TIGER_DARK = rgb(240, 140, 40), rgb(35, 30, 30)
WATERMELON, WATERMELON_DARK = rgb(70, 170, 70), rgb(30, 90, 30)


def lell(p, c, r, rx=0.0, ry=0.0, rz=0.0):
    """A low-poly ellipsoid for small, repeated bits (lettuce frills, curls, crinkles)."""
    r = (r, r, r) if isinstance(r, (int, float)) else r
    return p.add(*sphere(6, 10), at(*c, *r, rx=rx, ry=ry, rz=rz))


def face_on(k, c, r, dz, s, **kw):
    """Puts the cartoon face on an ellipsoid (c, r), facing -Y, tilted up by dz."""
    p, _ = surface(c, r, (0, -1, dz))
    k.face(p.x, p.y + 0.03 * s, p.z, s=s, **kw)
    return p


def glove(p, c, side, s=1.0):
    """A white cartoon glove: palm, three chunky fingers and a thumb, open toward -Y."""
    x, y, z = c
    lell(p, (x, y, z), (0.17 * s, 0.13 * s, 0.17 * s))
    for i, dz in enumerate((-0.09, 0.0, 0.09)):
        thin(p, (x + side * 0.1 * s, y - 0.04 * s, z + dz * s), (x + side * 0.25 * s, y - 0.1 * s, z + dz * s * 1.1), 0.055 * s)
    thin(p, (x, y - 0.08 * s, z + 0.1 * s), (x - side * 0.05 * s, y - 0.2 * s, z + 0.2 * s), 0.05 * s)
    torus(p, (x - side * 0.12 * s, y, z), 0.12 * s, 0.05 * s, ry=90)  # cuff


def sneaker(k, shoe, sole, lace, x, y, s=1.0):
    """A chunky sneaker: rounded upper, a toe cap, a thick white sole and laces."""
    ell(shoe, (x, y - 0.12 * s, 0.24 * s), (0.27 * s, 0.42 * s, 0.2 * s))
    ell(shoe, (x, y - 0.42 * s, 0.17 * s), (0.22 * s, 0.18 * s, 0.13 * s))
    shape(sole, [(0, 0), (1, 0), (1, 0.6), (0, 0.6)], (x, y - 0.14 * s, 0.0), sx=0.29 * s, sy=0.47 * s, sz=0.16 * s)
    for j in range(3):
        yy = y - 0.3 * s + j * 0.12 * s
        thin(lace, (x - 0.12 * s, yy, 0.4 * s - j * 0.01), (x + 0.12 * s, yy + 0.03 * s, 0.4 * s - j * 0.01), 0.022 * s)


def wifi(k, x, y, z, height=1.0, tilt=0.0):
    """An antenna with a blinking bulb and wifi arcs facing the viewer."""
    pole, light = k.part("Pole", rgb(150, 150, 160)), k.part("Light", rgb(255, 60, 60))
    top = (x + tilt, y, z + height)
    thin(pole, (x, y, z), top, 0.05)
    cyl(pole, (x, y, z - 0.05), (x, y, z + 0.1), 0.15, 0.12)
    ell(light, (top[0], top[1], top[2] + 0.12), 0.17)
    dot(WHITE_PART(k), (top[0] - 0.06, top[1] - 0.12, top[2] + 0.2), 0.045)
    for r in (0.3, 0.48, 0.66):  # arcs, upper half only
        pts = []
        for i in range(7):
            a = math.radians(40 + i * 100 / 6)
            pts.append((top[0] + math.cos(a) * r, top[1] - 0.02, top[2] + 0.12 + math.sin(a) * r * 0.85))
        curve(pole, pts, 0.03)
    return pole


def WHITE_PART(k):
    for p in k.parts:
        if p.name == "Shine":
            return p
    return k.part("Shine", rgb(255, 255, 255))


# ---------------------------------------------------------------- 1. Banh Mi Ram Ram

def banh_mi_ram_ram():
    """A ram whose body is a crusty banh mi baguette, split along the top and stuffed with pork,
    pickled carrot and daikon, cucumber, cilantro and chili. A fluffy wool head, curled horns,
    floppy ears, a muzzle with nostrils, eyes on the face, woolly legs and split hooves."""
    k = Kit()
    bread, crust = k.part("Bread", rgb(232, 180, 105)), k.part("Crust", rgb(190, 125, 60))
    crumb = k.part("Crumb", rgb(250, 235, 200))
    pork, carrot = k.part("Pork", rgb(200, 95, 85)), k.part("Carrot", rgb(250, 140, 40))
    daikon, cucumber = k.part("Daikon", rgb(248, 245, 230)), k.part("Cucumber", rgb(120, 190, 80))
    herb, chili = k.part("Herb", rgb(70, 160, 60)), k.part("Chili", rgb(220, 40, 35))
    wool, face = k.part("Wool", rgb(245, 243, 232)), k.part("Face", rgb(215, 185, 160))
    horns, hooves = k.part("Horns", rgb(165, 120, 75)), k.part("Hooves", rgb(60, 50, 45))
    nose = k.part("Nose", rgb(170, 110, 105))

    # Baguette: a long loaf with pointed ends, lying along Y.
    prof = [(0, -1.75), (0.25, -1.6), (0.55, -1.25), (0.72, -0.7), (0.78, 0.0), (0.74, 0.7), (0.58, 1.25),
            (0.3, 1.6), (0, 1.72)]
    loaf = Matrix.Translation((0, 0.35, 1.95)) @ Matrix.Rotation(math.radians(-90), 4, 'X') @ Matrix.Diagonal((1.05, 0.82, 1, 1))
    bread.add(*lathe(prof, 16), loaf)
    for i, y in enumerate((-0.85, -0.3, 0.25, 0.8)):  # diagonal baked score marks along the sides
        for side in (-1, 1):
            p1 = (side * 0.62, 0.35 + y - 0.18, 2.22)
            p2 = (side * 0.78, 0.35 + y + 0.18, 1.98)
            thin(crust, p1, p2, 0.05)
    for y in (-1.45, 1.45):  # browner ends
        lell(crust, (0, 0.35 + y, 1.95), (0.32, 0.22, 0.28))
    # The split along the top, with the filling bulging out.
    ell(crumb, (0, 0.35, 2.47), (0.42, 1.25, 0.14))
    for i in range(6):  # pork slices fanned along the split
        y = 0.35 - 1.0 + i * 0.4
        lell(pork, (0, y, 2.57), (0.4, 0.2, 0.06), rx=25)
    for i in range(7):  # pickled carrot and daikon sticks
        y = 0.35 - 0.95 + i * 0.32
        part = carrot if i % 2 == 0 else daikon
        thin(part, (-0.32, y, 2.6), (0.32, y + 0.08, 2.66), 0.045)
    for side in (-1, 1):  # cucumber spears along the edges
        thin(cucumber, (side * 0.38, -0.5, 2.55), (side * 0.38, 1.25, 2.55), 0.06)
    for y in (-0.6, 0.1, 0.8):  # cilantro sprigs
        for a in (-40, 0, 40):
            t = math.radians(a)
            lell(herb, (math.sin(t) * 0.18, 0.35 + y + math.cos(t) * 0.05, 2.72), (0.09, 0.09, 0.03), rz=a)
        thin(herb, (0, 0.35 + y, 2.62), (0, 0.35 + y + 0.05, 2.72), 0.02, segments=4)
    for y in (-0.3, 0.45, 1.05):  # chili slices
        torus(chili, (0.12, 0.35 + y, 2.72), 0.06, 0.025)

    # Head: wool cap of curls, a tan face, muzzle, ears and spiral horns.
    hc = (0, -1.45, 2.55)
    ell(face, hc, (0.48, 0.45, 0.52))
    ell(face, (0, -1.82, 2.28), (0.3, 0.25, 0.24))  # muzzle
    for side in (-1, 1):
        dot(nose, (side * 0.09, -2.05, 2.34), (0.05, 0.03, 0.04))
    curve(k.mouth, [(-0.1, -2.04, 2.16), (0, -2.06, 2.12), (0.1, -2.04, 2.16)], 0.02)
    thin(k.mouth, (0, -2.06, 2.29), (0, -2.06, 2.16), 0.015, segments=4)
    curls = [(0, -1.3, 3.05), (-0.25, -1.4, 2.98), (0.25, -1.4, 2.98), (-0.12, -1.6, 2.93), (0.12, -1.6, 2.93),
             (0, -1.1, 2.95), (-0.35, -1.15, 2.85), (0.35, -1.15, 2.85), (-0.4, -1.4, 2.75), (0.4, -1.4, 2.75),
             (0, -0.95, 2.7), (-0.25, -1.0, 2.6), (0.25, -1.0, 2.6)]
    for c in curls:
        lell(wool, c, 0.17)
    for side in (-1, 1):
        ell(face, (side * 0.48, -1.35, 2.55), (0.2, 0.08, 0.11), rz=side * -25, ry=side * 30)  # floppy ears
        ell(nose, (side * 0.5, -1.38, 2.55), (0.12, 0.04, 0.06), rz=side * -25, ry=side * 30)
        pts = []
        for j in range(12):  # spiral horn curling back and down
            t = j / 11
            a = math.radians(90 + t * 330)
            rr = 0.32 * (1 - t * 0.55)
            pts.append((side * (0.42 + t * 0.12), -1.25 + math.cos(a) * rr * 0.7, 2.75 + math.sin(a) * rr))
        for j, (p1, p2) in enumerate(zip(pts, pts[1:])):
            r1 = 0.12 * (1 - j / 12 * 0.65)
            thin(horns, p1, p2, r1, r1 * 0.94, segments=10)
        for j in range(2, 10, 2):  # ridges on the horn
            torus(crust, pts[j], 0.12 * (1 - j / 12 * 0.65), 0.012, ry=90)
    face_on(k, hc, (0.48, 0.45, 0.52), 0.25, 0.42, brows=10, mouth=None, gap=0.2)

    # Woolly legs with split hooves, and a little tail.
    spots = [(-0.42, -0.65), (0.42, -0.65), (-0.42, 1.25), (0.42, 1.25)]
    for x, y in spots:  # chunky woolly legs: fleece down to the shin, hooves below
        for j, z in enumerate((1.45, 1.15, 0.85)):
            lell(wool, (x + (j % 2) * 0.03, y, z), (0.24 - j * 0.02, 0.24 - j * 0.02, 0.2))
        tube(face, (x, y, 0.75), (x, y, 0.32), 0.12)
        cyl(hooves, (x, y, 0), (x, y, 0.32), 0.18, 0.15)
        box(face, (x, y - 0.16, 0.16), (0.04, 0.08, 0.32))
    ell(wool, (0, 2.05, 2.05), 0.18)
    ell(wool, (0.1, 2.15, 2.15), 0.12)
    return k.finish()


# ---------------------------------------------------------------- Barontin Baronto (enhanced33)

def barontin_baronto():
    """A chubby bear baron. Eyes sitting on the face, a monocle on a gold chain, a curly moustache,
    a muzzle and nose, ears with inner fur; a velvet waistcoat over a white shirt with gold buttons
    and a red bow tie; a top hat with a gold band and buckle; white gloves, a gold-topped cane, a
    pocket watch on a chain, a little tail and polished shoes."""
    from kit import shape, surface
    k = Kit()
    fur, belly = k.part("Fur", rgb(170, 100, 50)), k.part("Belly", rgb(225, 175, 125))
    shirt = k.part("Shirt", rgb(250, 248, 240))
    hat, gold = k.part("Hat", rgb(30, 30, 35)), k.part("Gold", rgb(230, 185, 50))
    vest, bow = k.part("Vest", rgb(110, 40, 60)), k.part("Bow", rgb(200, 40, 50))
    gloves, cane = k.part("Gloves", rgb(245, 245, 240)), k.part("Cane", rgb(60, 30, 25))
    glass = k.part("Glass", rgb(200, 230, 255), transparency=0.5)

    # Body: velvet waistcoat over a white shirt front, buttons, watch and chain.
    ell(fur, (0, 0, 1.9), (1.05, 0.95, 1.1))
    ell(vest, (0, -0.02, 1.85), (1.08, 0.98, 0.95))
    ell(shirt, (0, -0.55, 2.0), (0.38, 0.45, 0.75))
    for z in (1.4, 1.7, 2.0):
        dot(gold, (0.2, -0.95, z), 0.06)
    for side in (-1, 1):
        curve(vest, [(side * 0.12, -0.92, 2.6), (side * 0.3, -0.95, 2.2), (side * 0.32, -0.97, 1.7), (side * 0.18, -0.95, 1.15)], 0.06)
    curve(gold, [(-0.55, -0.82, 1.7), (-0.3, -0.95, 1.55), (0.15, -0.98, 1.62)], 0.025)
    cyl(gold, (-0.6, -0.8, 1.7), (-0.62, -0.88, 1.7), 0.12)
    cyl(shirt, (-0.62, -0.885, 1.7), (-0.63, -0.89, 1.7), 0.09)

    # Head: muzzle, nose, ears, eyes on the surface, monocle, moustache, hat.
    hc, hr = (0, -0.1, 3.3), 0.8
    ell(fur, hc, hr)
    ell(belly, (0, -0.74, 3.08), (0.4, 0.22, 0.3))
    ell(k.pupil, (0, -0.95, 3.2), (0.11, 0.06, 0.08))
    dot(shirt, (-0.04, -1.0, 3.24), 0.025)
    for side in (-1, 1):
        ell(fur, (side * 0.62, -0.1, 3.9), 0.25)
        ell(belly, (side * 0.62, -0.2, 3.9), 0.14)
        curve(k.brow, [(side * 0.03, -0.97, 3.02), (side * 0.18, -0.97, 2.98), (side * 0.3, -0.94, 3.04),
                       (side * 0.34, -0.91, 3.13), (side * 0.3, -0.92, 3.18)], 0.035)
    p, n = surface(hc, hr, (0, -1, 0.25))
    k.face(0, p.y + 0.02, 3.5, s=0.42, brows=-8, mouth=None, gap=0.25)
    ell(k.mouth, (0, -0.93, 2.92), (0.14, 0.04, 0.04))
    mc = (0.25, -0.93, 3.49)
    torus(gold, mc, 0.16, 0.035, rx=90)
    cyl(glass, (0.25, -0.92, 3.49), (0.25, -0.94, 3.49), 0.14)
    curve(gold, [(0.4, -0.9, 3.42), (0.55, -0.75, 3.1), (0.5, -0.85, 2.7), (0.3, -0.92, 2.45)], 0.018)
    shape(hat, [(0, 3.95), (0.66, 3.95), (0.68, 3.99), (0.66, 4.03), (0, 4.03)], (0.08, -0.1, 0))
    shape(hat, [(0, 4.0), (0.42, 4.0), (0.43, 4.65), (0.45, 4.72), (0, 4.72)], (0.08, -0.1, 0))
    cyl(gold, (0.08, -0.1, 4.06), (0.08, -0.1, 4.22), 0.44)
    box(hat, (0.08, -0.55, 4.14), (0.14, 0.04, 0.12))
    box(gold, (0.08, -0.56, 4.14), (0.1, 0.02, 0.08))

    # Bow tie.
    for side in (-1, 1):
        ell(bow, (side * 0.17, -0.84, 2.62), (0.16, 0.06, 0.11), ry=side * 10)
    dot(bow, (0, -0.88, 2.62), 0.06)

    # Arms with gloves; a gold-topped cane in the right hand.
    for side in (-1, 1):
        tube(fur, (side * 0.92, -0.1, 2.3), (side * 1.25, -0.5, 1.8), 0.15)
        ell(gloves, (side * 1.28, -0.53, 1.75), 0.17)
        for j in range(3):
            thin(fur, (side * (1.18 + j * 0.06), -0.68, 1.85), (side * (1.18 + j * 0.06), -0.68, 1.68), 0.012, segments=4)
    thin(cane, (1.3, -0.55, 0.05), (1.3, -0.55, 1.75), 0.04)
    ell(gold, (1.3, -0.55, 1.95), 0.1)
    cyl(gold, (1.3, -0.55, 0.0), (1.3, -0.55, 0.08), 0.05)

    # Tail and legs with polished shoes.
    ell(fur, (0, 0.95, 1.4), (0.3, 0.3, 0.3))
    for side in (-1, 1):
        x = side * 0.45
        tube(fur, (x, 0, 1.0), (x, 0, 0.35), 0.2, 0.18)
        ell(hat, (x, -0.13, 0.15), (0.23, 0.34, 0.15))
        dot(shirt, (x - 0.07, -0.38, 0.22), (0.05, 0.03, 0.02))
    return k.finish()


# ---------------------------------------------------------------- 2. Burger Hotspot

def burger_hotspot():
    """A stacked burger: a seeded dome bun with a face on it, frilly lettuce, tomato slices,
    melted cheese dripping down, a grill-marked patty, pickles and a toasted bottom bun. Gloved
    arms, sneakers with laces, and a wifi antenna on top."""
    k = Kit()
    bun, toast = k.part("Bun", rgb(220, 150, 70)), k.part("Toast", rgb(185, 110, 45))
    patty, grill = k.part("Patty", rgb(105, 60, 35)), k.part("Grill", rgb(60, 32, 20))
    cheese, lettuce = k.part("Cheese", rgb(255, 200, 50)), k.part("Lettuce", rgb(110, 195, 70))
    tomato, pickle = k.part("Tomato", rgb(225, 55, 45)), k.part("Pickle", rgb(120, 160, 50))
    seeds, legs = k.part("Seeds", rgb(252, 244, 215)), k.part("Legs", rgb(255, 215, 90))
    shoes, soles = k.part("Shoes", rgb(220, 50, 50)), k.part("Soles", rgb(250, 250, 250))
    gloves, ketchup = k.part("Gloves", rgb(250, 250, 250)), k.part("Ketchup", rgb(200, 30, 30))
    k.part("Shine", rgb(255, 255, 255))

    # Bottom bun, toasted rim.
    shape(bun, [(0, 1.15), (1.35, 1.15), (1.52, 1.25), (1.58, 1.45), (1.5, 1.62), (0, 1.62)], (0, 0, 0))
    torus(toast, (0, 0, 1.6), 1.42, 0.05)
    # Patty with grill marks and bumpy edge.
    shape(patty, [(0, 1.6), (1.6, 1.6), (1.68, 1.72), (1.7, 1.85), (1.66, 1.98), (1.58, 2.05), (0, 2.05)], (0, 0, 0))
    for i in range(16):
        a = math.radians(i * 22.5 + 8)
        dot(patty, (math.cos(a) * 1.68, math.sin(a) * 1.68, 1.82 + (i % 2) * 0.08), (0.11, 0.11, 0.1))
    for x in (-0.8, -0.3, 0.2, 0.7):  # grill marks across the top
        w = math.sqrt(max(0.1, 1.55 ** 2 - x * x))
        box(grill, (x, 0, 2.06), (0.08, w * 2 * 0.95, 0.02), rz=30)
    # Cheese: a square with drips at the corners and edges.
    box(cheese, (0, 0, 2.1), (2.55, 2.55, 0.08), rz=45)
    for a in (0, 90, 180, 270):
        t = math.radians(a)
        p1 = (math.cos(t) * 1.8, math.sin(t) * 1.8, 2.1)
        thin(cheese, p1, (p1[0] * 1.02, p1[1] * 1.02, 1.75 - (a % 180) / 900), 0.09, 0.07)
        dot(cheese, (p1[0] * 1.02, p1[1] * 1.02, 1.7 - (a % 180) / 900), 0.1)
    for a in (35, 150, 250):
        t = math.radians(a)
        p1 = (math.cos(t) * 1.55, math.sin(t) * 1.55, 2.1)
        thin(cheese, p1, (p1[0] * 1.03, p1[1] * 1.03, 1.9), 0.06)
    # Pickles and tomato slices.
    for a in (60, 200, 320):
        t = math.radians(a)
        cyl(pickle, (math.cos(t) * 1.15, math.sin(t) * 1.15, 2.15), (math.cos(t) * 1.15, math.sin(t) * 1.15, 2.2), 0.3)
    for a in (0, 120, 240):
        t = math.radians(a)
        c = (math.cos(t) * 0.75, math.sin(t) * 0.75, 2.22)
        cyl(tomato, c, (c[0], c[1], c[2] + 0.1), 0.85)
    # Frilly lettuce around the edge.
    for i in range(22):
        a = math.radians(i * (360 / 22))
        lell(lettuce, (math.cos(a) * 1.55, math.sin(a) * 1.55, 2.33 + (i % 2) * 0.05), (0.32, 0.12, 0.09), rz=i * (360 / 22) + 90, rx=(-25 if i % 2 else 15))
    # Top bun: dome with sesame seeds and a ketchup drip.
    c, r = (0, 0, 2.38), (1.62, 1.62, 1.25)
    ell(bun, c, r)
    torus(toast, (0, 0, 2.42), 1.6, 0.06)
    for i in range(16):
        a = math.radians(i * 137.5)
        rr = 0.25 + (i % 5) * 0.27
        d = (math.cos(a) * rr, math.sin(a) * rr, 1.0)
        if d[1] < -0.55 and abs(d[0]) < 0.8:
            continue  # keep the face clear
        p, n = surface(c, r, d)
        rot = Vector((0, 0, 1)).rotation_difference(n).to_matrix().to_4x4()
        seeds.add(*sphere(4, 8), Matrix.Translation(p) @ rot @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((0.1, 0.055, 0.04, 1)))
    thin(ketchup, (0.9, -1.15, 2.33), (0.95, -1.2, 1.95), 0.07)
    dot(ketchup, (0.95, -1.2, 1.9), 0.09)
    face_on(k, c, r, 0.3, 0.68, brows=-10, mouth="grin", gap=0.4)
    p, _ = surface(c, r, (0, -1, 0.3))
    ell(tomato, (0, p.y + 0.02, p.z - 0.6), (0.11, 0.04, 0.06))  # tongue in the grin
    wifi(k, 0.55, 0.25, 3.5)
    # Arms with gloves, one waving.
    thin(legs, (1.6, -0.1, 1.85), (2.05, -0.25, 2.45), 0.08)
    glove(gloves, (2.1, -0.28, 2.6), 1)
    thin(legs, (-1.6, -0.1, 1.85), (-1.95, -0.35, 1.4), 0.08)
    glove(gloves, (-2.0, -0.4, 1.3), -1)
    # Legs and sneakers.
    for side in (-1, 1):
        tube(legs, (side * 0.5, 0, 1.25), (side * 0.5, 0, 0.35), 0.16)
        torus(soles, (side * 0.5, 0, 0.5), 0.17, 0.04)  # sock top
        sneaker(k, shoes, soles, soles, side * 0.5, 0.05)
    return k.finish()


# ---------------------------------------------------------------- 3. Burrito Hotspot

def burrito_hotspot():
    """A standing burrito: a tortilla wrapped in a spiral seam with toasted spots, foil crinkled
    around the bottom, rice, beans, peppers, cheese and guacamole piled out the top, a face, arms
    holding a little hot sauce bottle, sneakers and a wifi antenna."""
    k = Kit()
    wrap, fold = k.part("Wrap", rgb(238, 205, 145)), k.part("Fold", rgb(215, 175, 115))
    spots = k.part("Spots", rgb(190, 140, 80))
    foil, foil_dark = k.part("Foil", rgb(205, 210, 220)), k.part("FoilDark", rgb(160, 165, 180))
    rice, beans = k.part("Rice", rgb(250, 247, 235)), k.part("Beans", rgb(110, 55, 40))
    pepper, guac = k.part("Pepper", rgb(220, 50, 40)), k.part("Guac", rgb(140, 190, 70))
    cheese, shoes = k.part("Cheese", rgb(255, 200, 60)), k.part("Shoes", rgb(60, 60, 70))
    soles, sauce = k.part("Soles", rgb(245, 245, 245)), k.part("Sauce", rgb(210, 40, 30))
    k.part("Shine", rgb(255, 255, 255))

    # Body: a slightly bulging wrap.
    prof = [(0, 1.05), (0.82, 1.08), (0.95, 1.3), (1.0, 2.0), (1.0, 3.0), (0.95, 3.6), (0.9, 3.85), (0, 3.85)]
    shape(wrap, prof, (0, 0, 0))
    pts = []  # spiral seam of the fold
    for j in range(25):
        t = j / 24
        a = math.radians(-60 + t * 520)
        z = 1.6 + t * 2.2
        rr = 1.0 if z < 3.6 else 0.95
        pts.append((math.cos(a) * (rr + 0.02), math.sin(a) * (rr + 0.02), z))
    curve(fold, [p for p in pts if not (p[1] < -0.6 and 2.3 < p[2] < 3.55)], 0.05)
    for a, z in ((20, 2.2), (70, 3.1), (140, 2.6), (200, 3.3), (250, 2.1), (300, 2.9), (330, 3.5), (110, 1.9)):
        t = math.radians(a)
        patch(spots, (0, 0, 2.45), (1.0, 1.0, 1.6), (math.cos(t), math.sin(t), (z - 2.45) / 1.6), (0.12, 0.09), depth=0.03)
    # Foil around the bottom, crinkled top edge.
    shape(foil, [(0, 0.95), (0.9, 0.95), (1.03, 1.1), (1.05, 1.85), (0, 1.85)], (0, 0, 0))
    for i in range(14):
        a = math.radians(i * (360 / 14))
        lell(foil, (math.cos(a) * 1.02, math.sin(a) * 1.02, 1.86 + (i % 2) * 0.04), (0.2, 0.08, 0.1), rz=math.degrees(a) + 90)
        thin(foil_dark, (math.cos(a) * 1.055, math.sin(a) * 1.055, 1.2), (math.cos(a + 0.1) * 1.055, math.sin(a + 0.1) * 1.055, 1.8), 0.015, segments=4)
    # Filling piled out the top.
    cyl(fold, (0, 0, 3.82), (0, 0, 3.95), 0.9, 0.86)
    for i in range(10):
        a = math.radians(i * 36)
        part = (rice, beans, pepper, guac, rice)[i % 5]
        lell(part, (math.cos(a) * 0.5, math.sin(a) * 0.5, 4.0 + (i % 3) * 0.05), 0.24 if part is not pepper else (0.12, 0.25, 0.08))
    ell(rice, (0, 0, 4.15), (0.45, 0.45, 0.25))
    ell(guac, (0.15, -0.1, 4.33), (0.25, 0.22, 0.12))
    for i in range(5):
        a = math.radians(i * 72 + 20)
        dot(beans, (math.cos(a) * 0.28, math.sin(a) * 0.28, 4.3), (0.08, 0.06, 0.05))
    thin(cheese, (0.6, -0.65, 3.95), (0.68, -0.73, 3.5), 0.07)
    dot(cheese, (0.68, -0.73, 3.45), 0.09)
    face_on(k, (0, 0, 2.9), (1.0, 1.0, 1.2), 0.0, 0.62, brows=-10, mouth="smile", gap=0.33)
    wifi(k, -0.35, 0.3, 4.2, height=0.75)
    # Arms; the right hand holds a little hot sauce bottle.
    for side in (-1, 1):
        thin(wrap, (side * 0.95, 0, 2.7), (side * 1.3, -0.3, 2.25), 0.09)
        dot(wrap, (side * 1.33, -0.33, 2.2), 0.14)
    shape(sauce, [(0, 0), (0.12, 0), (0.13, 0.25), (0.06, 0.34), (0.05, 0.45), (0, 0.46)], (1.38, -0.42, 2.05))
    cyl(soles, (1.38, -0.42, 2.2), (1.38, -0.42, 2.26), 0.135)
    # Legs and sneakers.
    for side in (-1, 1):
        tube(wrap, (side * 0.4, 0, 1.2), (side * 0.4, 0, 0.35), 0.15)
        sneaker(k, shoes, soles, soles, side * 0.4, 0.05, 0.9)
    return k.finish()


# ---------------------------------------------------------------- 4. Chimpanzini Capuchini

def chimpanzini_capuchini():
    """A little monkey holding a cappuccino on a saucer above its head with both hands: foam with a
    latte-art heart, rising steam and a sprinkle of cocoa. A heart-shaped face, round ears with
    pink insides, a pale belly, a curly tail and feet with toes."""
    k = Kit()
    fur, face = k.part("Fur", rgb(115, 78, 50)), k.part("Face", rgb(228, 185, 150))
    pink = k.part("Pink", rgb(235, 160, 150))
    cup, coffee = k.part("Cup", WHITE), k.part("Coffee", rgb(160, 110, 70))
    foam, cocoa = k.part("Foam", rgb(245, 235, 215)), k.part("Cocoa", rgb(110, 70, 40))
    steam = k.part("Steam", rgb(250, 250, 250), transparency=0.3)
    k.part("Shine", rgb(255, 255, 255))

    # Body with a pale belly.
    bc, br = (0, 0, 1.8), (0.82, 0.72, 0.92)
    ell(fur, bc, br)
    patch(face, bc, br, (0, -1, -0.15), (0.5, 0.62), depth=0.06)
    dot(fur, (0, -0.73, 1.6), (0.04, 0.02, 0.04))  # belly button
    # Head: heart-shaped face over two cheeks and a muzzle.
    hc, hr = (0, -0.1, 3.15), (0.75, 0.7, 0.68)
    ell(fur, hc, hr)
    for side in (-1, 1):
        ell(face, (side * 0.2, -0.6, 3.25), (0.3, 0.2, 0.28))  # the two lobes of the heart
        ell(fur, (side * 0.78, -0.08, 3.25), (0.12, 0.26, 0.27))
        ell(pink, (side * 0.83, -0.12, 3.25), (0.06, 0.17, 0.18))
        dot(k.pupil, (side * 0.06, -0.97, 2.98), (0.03, 0.02, 0.02))  # nostrils
    ell(face, (0, -0.58, 2.95), (0.42, 0.3, 0.3))  # muzzle
    ell(fur, (0, -0.15, 3.82), (0.25, 0.25, 0.08))  # hair swirl
    for i in range(3):
        a = math.radians(i * 120)
        thin(fur, (math.cos(a) * 0.1, -0.15 + math.sin(a) * 0.1, 3.82), (math.cos(a + 1) * 0.2, -0.15 + math.sin(a + 1) * 0.2, 3.88), 0.04)
    k.face(0, -0.82, 3.3, s=0.45, brows=-10, mouth=None, gap=0.2)
    curve(k.mouth, [(-0.2, -0.86, 2.86), (-0.08, -0.9, 2.8), (0.08, -0.9, 2.8), (0.2, -0.86, 2.86)], 0.03)
    # Arms up, both hands holding the saucer.
    for side in (-1, 1):
        sh, el, ha = (side * 0.7, -0.05, 2.35), (side * 1.05, -0.2, 3.0), (side * 0.7, -0.15, 3.95)
        tube(fur, sh, el, 0.14, 0.12)
        tube(fur, el, ha, 0.12, 0.11)
        ell(face, ha, (0.14, 0.12, 0.1))
        for dx in (-0.06, 0.0, 0.06):
            thin(face, (ha[0] + dx, ha[1] - 0.08, ha[2]), (ha[0] + dx * 1.3, ha[1] - 0.12, ha[2] + 0.1), 0.03, segments=6)
    # Saucer, cup, coffee, foam, heart, cocoa and steam.
    shape(cup, [(0, 3.98), (0.55, 3.98), (0.82, 4.08), (0.84, 4.12), (0.55, 4.06), (0, 4.06)], (0, -0.12, 0))
    shape(cup, [(0, 4.06), (0.38, 4.06), (0.5, 4.3), (0.58, 4.68), (0.55, 4.7), (0.5, 4.66), (0, 4.66)], (0, -0.12, 0))
    torus(cup, (0.62, -0.12, 4.38), 0.14, 0.045, rx=90)
    cyl(coffee, (0, -0.12, 4.6), (0, -0.12, 4.66), 0.52)
    ell(foam, (0, -0.12, 4.67), (0.48, 0.48, 0.06))
    for side in (-1, 1):
        dot(coffee, (side * 0.08, -0.16, 4.72), (0.1, 0.1, 0.02))
    cone(coffee, (0, -0.26, 4.72), (0, -0.42, 4.71), 0.12)
    for dx, dy in ((0.2, 0.15), (-0.25, 0.1), (0.1, 0.3), (-0.1, 0.25)):
        dot(cocoa, (dx, -0.12 + dy, 4.73), 0.02)
    for x in (-0.15, 0.15):
        curve(steam, [(x, -0.12, 4.78), (x + 0.1, -0.12, 5.0), (x - 0.06, -0.12, 5.22), (x + 0.04, -0.12, 5.42)], 0.05)
    # Curly tail and legs with feet and toes.
    curve(fur, [(0, 0.68, 1.4), (0.1, 1.15, 1.75), (0.05, 1.3, 2.3), (-0.15, 1.1, 2.55), (-0.2, 0.92, 2.35), (-0.08, 0.95, 2.2)], 0.08)
    for side in (-1, 1):
        x = side * 0.38
        tube(fur, (x, 0, 1.05), (x, -0.02, 0.32), 0.16)
        ell(face, (x, -0.15, 0.14), (0.2, 0.3, 0.13))
        for dx in (-0.1, 0.0, 0.1):
            dot(face, (x + dx, -0.43, 0.12), 0.06)
    return k.finish()




# ---------------------------------------------------------------- 5. Garamaraman

def garamaraman():
    """A glass salt shaker with a shy blushing face: salt grains visible through the glass, a
    shiny ribbed red cap with holes, a label band, a little salt spilling from the top, arms (one
    waving, one hiding a cheek) and feet in slippers."""
    k = Kit()
    glass = k.part("Glass", rgb(225, 238, 250), transparency=0.2)
    salt, grains = k.part("Salt", rgb(250, 250, 250)), k.part("Grains", rgb(235, 235, 240))
    cap, holes = k.part("Cap", rgb(205, 55, 55)), k.part("Holes", rgb(60, 20, 20))
    label, star = k.part("Label", rgb(80, 130, 200)), k.part("Star", rgb(255, 230, 120))
    legs, slippers = k.part("Legs", rgb(210, 210, 220)), k.part("Slippers", rgb(120, 170, 230))
    blush = k.part("Blush", rgb(255, 140, 150))
    k.part("Shine", rgb(255, 255, 255))

    # Salt inside, then the glass around it (see-through), with facets and a reflection.
    shape(salt, [(0, 1.15), (0.88, 1.15), (0.9, 2.6), (0.6, 2.75), (0, 2.8)], (0, 0, 0))
    for i in range(10):  # grains on the salt's surface, peeking through
        a = math.radians(i * 36 + 10)
        z = 1.4 + (i % 4) * 0.3
        box(grains, (math.cos(a) * 0.9, math.sin(a) * 0.9, z), (0.09, 0.09, 0.09), rz=i * 36, rx=45)
    shape(glass, [(0, 1.1), (0.98, 1.1), (1.02, 1.2), (0.98, 3.35), (0.92, 3.42), (0, 3.42)], (0, 0, 0))
    for i in range(8):  # vertical facets on the glass
        a = math.radians(i * 45 + 22.5)
        thin(glass, (math.cos(a) * 1.0, math.sin(a) * 1.0, 1.25), (math.cos(a) * 0.97, math.sin(a) * 0.97, 3.3), 0.03, segments=4)
    curve(WHITE_PART(k), [(-0.75, -0.62, 3.1), (-0.85, -0.5, 2.6), (-0.88, -0.45, 2.0)], 0.04)
    torus(glass, (0, 0, 1.15), 0.98, 0.08)
    # Label band with a star.
    cyl(label, (0, 0, 1.45), (0, 0, 1.78), 1.045, 1.04)
    for i in range(5):
        a = math.radians(90 + i * 72)
        cone(star, (0.5, -0.93, 1.61), (0.5 + math.cos(a) * 0.12, -0.95, 1.61 + math.sin(a) * 0.12), 0.05)
    # Ribbed cap with holes on top, and a little salt spilling out.
    shape(cap, [(0, 3.35), (0.96, 3.35), (0.98, 3.4), (0.98, 3.85), (0.9, 4.0), (0.6, 4.14), (0, 4.17)], (0, 0, 0))
    for i in range(20):
        a = math.radians(i * 18)
        thin(cap, (math.cos(a) * 0.985, math.sin(a) * 0.985, 3.42), (math.cos(a) * 0.985, math.sin(a) * 0.985, 3.83), 0.028, segments=4)
    dot(holes, (0, 0, 4.17), (0.07, 0.07, 0.02))
    for i in range(6):
        a = math.radians(i * 60)
        dot(holes, (math.cos(a) * 0.35, math.sin(a) * 0.35, 4.13), (0.07, 0.07, 0.02))
    dot(WHITE_PART(k), (-0.35, -0.55, 3.95), (0.12, 0.05, 0.05))
    for dx, dz in ((0.32, 4.3), (0.38, 4.45), (0.3, 4.58), (0.42, 4.7)):  # salt shaking out
        box(salt, (dx, -0.1, dz), (0.06, 0.06, 0.06), rx=45, rz=30)
    # Shy face: worried brows, eyes glancing sideways, blush, small wobbly mouth.
    k.face(0, -1.0, 2.65, s=0.6, brows=-18, mouth=None, gap=0.32)
    curve(k.mouth, [(-0.14, -1.02, 2.2), (-0.05, -1.03, 2.24), (0.05, -1.03, 2.2), (0.14, -1.02, 2.24)], 0.03)
    for side in (-1, 1):
        dot(blush, (side * 0.5, -0.92, 2.3), (0.14, 0.04, 0.08))
    # Arms: right one waving, left one hiding the cheek.
    thin(legs, (0.95, 0, 2.55), (1.35, -0.2, 3.05), 0.08)
    lell(legs, (1.38, -0.22, 3.15), 0.13)
    thin(legs, (-0.95, 0, 2.55), (-1.05, -0.55, 2.3), 0.08)
    lell(legs, (-0.85, -0.85, 2.35), 0.13)
    # Legs and slippers with pompoms.
    for side in (-1, 1):
        x = side * 0.4
        tube(legs, (x, 0, 1.15), (x, 0, 0.3), 0.14)
        ell(slippers, (x, -0.12, 0.15), (0.24, 0.36, 0.15))
        lell(salt, (x, -0.42, 0.28), 0.09)
    return k.finish()


# ---------------------------------------------------------------- 6. Graipussi Medussi

def graipussi_medussi():
    """A jellyfish whose bell is a bunch of grapes: shiny grapes of two shades with highlights, a
    woody stem with curly tendrils and broad vine leaves on top, a frilly skirt under the bell and
    long wavy tentacles of grape strings. A happy face with rosy cheeks."""
    k = Kit()
    grapes, light = k.part("Grapes", rgb(115, 45, 145)), k.part("Light", rgb(165, 90, 195))
    shine = k.part("Shine", rgb(240, 220, 250))
    frill = k.part("Frill", rgb(200, 150, 225))
    leaves, vein = k.part("Leaves", rgb(80, 165, 65)), k.part("Vein", rgb(50, 120, 45))
    vine, blush = k.part("Vine", rgb(115, 90, 55)), k.part("Blush", rgb(240, 130, 190))

    bc, br = (0, 0, 2.7), (1.1, 1.0, 0.85)
    ell(grapes, bc, br)
    # Grapes clustered over the bell, leaving the face clear.
    rng = [(a, z) for z in (2.35, 2.75, 3.1, 3.38) for a in range(0, 360, 40 if z < 3 else 60)]
    for i, (a, z) in enumerate(rng):
        t = math.radians(a + (z * 37) % 30)
        d = (math.cos(t), math.sin(t), (z - 2.7) / 0.85)
        if d[1] < -0.6 and z < 3.15:
            continue
        p, n = surface(bc, br, d)
        part = light if i % 3 == 0 else grapes
        r = 0.33 if z < 3.3 else 0.28
        c = p + n * r * 0.45
        part.add(*sphere(7, 12), at(*c, r, r, r))
        shine.add(*sphere(4, 6), at(*(c + n * r * 0.8 + Vector((-0.06, -0.06, 0.08))), 0.06, 0.06, 0.06))
    # Frilly skirt under the bell.
    for i in range(16):
        a = math.radians(i * 22.5)
        lell(frill, (math.cos(a) * 0.95, math.sin(a) * 0.88, 1.95), (0.25, 0.1, 0.16), rz=i * 22.5 + 90, rx=-20)
    # Stem, tendrils and leaves on top.
    thin(vine, (0, 0.05, 3.55), (0.08, 0.1, 4.05), 0.07, 0.05)
    curve(vine, [(0.08, 0.1, 4.0), (0.35, 0.1, 4.15), (0.5, 0.05, 4.0), (0.4, 0.0, 3.88), (0.3, 0.05, 3.95)], 0.025)
    curve(vine, [(0.0, 0.1, 3.9), (-0.3, 0.2, 4.05), (-0.42, 0.25, 3.92), (-0.32, 0.25, 3.84)], 0.025)
    for side, ang in ((-1, 25), (1, -25)):
        c = (side * 0.45, 0.15, 3.82)
        ell(leaves, c, (0.48, 0.32, 0.05), ry=ang, rz=side * 15)
        for j in (-1, 0, 1):  # leaf lobes
            ell(leaves, (c[0] + side * 0.35, c[1] + j * 0.22, c[2] + side * -0.12 * -1 - 0.08), (0.18, 0.15, 0.04), ry=ang)
        thin(vein, (side * 0.08, 0.15, 3.88), (side * 0.85, 0.15, 3.65 + (0.4 if side < 0 else 0)), 0.018, segments=4)
    # Tentacles: strings of small grapes that wave and curl.
    for i in range(6):
        a = math.radians(i * 60 + 30)
        c, s_ = math.cos(a), math.sin(a)
        pts = []
        for j in range(7):
            t = j / 6
            rr = 0.62 + 0.25 * math.sin(t * math.pi) + 0.1 * t
            wob = math.sin(t * 6 + i) * 0.12
            pts.append((c * rr - s_ * wob, s_ * rr + c * wob, 1.85 - t * 1.55))
        curve(light, pts, 0.08)
        for j, p in enumerate(pts[1:], 1):
            (grapes if j % 2 else light).add(*sphere(4, 8), at(*p, *(0.12 - j * 0.008,) * 3))
        curve(light, [pts[-1], (pts[-1][0] + c * 0.15, pts[-1][1] + s_ * 0.15, 0.22), (pts[-1][0] + c * 0.22, pts[-1][1] + s_ * 0.22, 0.38)], 0.06)
    face_on(k, bc, br, 0.05, 0.55, brows=-10, mouth="smile", gap=0.3)
    for side in (-1, 1):
        dot(blush, (side * 0.5, -0.95, 2.48), (0.13, 0.04, 0.07))
    return k.finish()


# ---------------------------------------------------------------- 7. Serpentini Toiletini

def serpentini_toiletini():
    """A snake rising out of a toilet: a curved porcelain bowl with a seat and lid, a tank with a
    chrome flush handle, water in the bowl, a roll of paper on a holder. The snake has a diamond
    pattern, a pale scaled belly, a forked tongue, slit pupils and a sly grin."""
    k = Kit()
    toilet, seat = k.part("Toilet", rgb(250, 250, 250)), k.part("Seat", rgb(225, 230, 240))
    chrome, water = k.part("Chrome", rgb(190, 195, 205)), k.part("Water", rgb(120, 190, 240))
    paper = k.part("Paper", rgb(245, 245, 240))
    snake, belly = k.part("Snake", rgb(95, 165, 70)), k.part("Belly", rgb(210, 225, 130))
    pattern, tongue = k.part("Pattern", rgb(45, 105, 40)), k.part("Tongue", rgb(220, 50, 60))
    k.part("Shine", rgb(255, 255, 255))

    # Toilet: pedestal, bowl, seat, open lid, tank, handle.
    shape(toilet, [(0, 0), (0.62, 0), (0.6, 0.15), (0.52, 0.5), (0.58, 0.8), (0, 0.8)], (0, 0.1, 0), sy=1.25)
    shape(toilet, [(0, 0.75), (0.7, 0.75), (0.92, 1.0), (1.02, 1.3), (1.02, 1.45), (0, 1.45)], (0, 0, 0), sy=1.25)
    shape(water, [(0, 1.35), (0.86, 1.35), (0.86, 1.4), (0, 1.4)], (0, 0, 0), sy=1.25)
    torus(seat, (0, 0, 1.5), 0.9, 0.11, sy=1.25)
    shape(seat, [(0, 0), (0.95, 0), (0.95, 0.08), (0, 0.08)], (0, 1.3, 2.25), sy=1.25, rx=-80)  # lid standing up
    box(toilet, (0, 1.45, 2.1), (1.7, 0.55, 1.35))  # tank
    box(toilet, (0, 1.45, 2.82), (1.8, 0.62, 0.1))
    box(chrome, (0.62, 1.15, 2.6), (0.32, 0.06, 0.07))
    dot(chrome, (0.45, 1.15, 2.6), 0.07)
    dot(WHITE_PART(k), (-0.55, -0.95, 1.25), (0.15, 0.05, 0.1))
    # Paper roll on a holder.
    box(chrome, (-1.35, 1.2, 1.6), (0.06, 0.06, 0.4))
    cyl(chrome, (-1.35, 1.2, 1.4), (-1.35, 0.6, 1.4), 0.05)
    cyl(paper, (-1.35, 1.1, 1.4), (-1.35, 0.7, 1.4), 0.25)
    cyl(chrome, (-1.35, 1.12, 1.4), (-1.35, 0.68, 1.4), 0.08)
    box(paper, (-1.35, 0.9, 0.95), (0.02, 0.4, 0.75), rx=0)
    # Ripples where the snake comes out.
    for r in (0.38, 0.55):
        torus(water, (0.05, -0.1, 1.42), r, 0.025)
    # Snake: an S-curve out of the bowl, tapering up to the head.
    pts = [(0.05, -0.1, 1.2), (0.4, -0.15, 1.8), (0.0, -0.35, 2.4), (-0.3, -0.4, 2.9), (0.0, -0.5, 3.3)]
    radii = [0.32, 0.3, 0.28, 0.26, 0.25]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        tube(snake, a, b, radii[i], radii[i + 1])
        for t in (0.25, 0.75):  # diamonds down the back
            q = [a[j] + (b[j] - a[j]) * t for j in range(3)]
            rr = radii[i] * (1 - t) + radii[i + 1] * t
            for dz in (-0.04, 0.04):
                box(pattern, (q[0], q[1] + rr * 0.92, q[2] + dz), (0.16, 0.06, 0.16), ry=45)
        for t in (0.15, 0.4, 0.65, 0.9):  # belly scales on the front
            q = [a[j] + (b[j] - a[j]) * t for j in range(3)]
            rr = radii[i] * (1 - t) + radii[i + 1] * t
            ell(belly, (q[0], q[1] - rr * 0.85, q[2]), (rr * 0.6, 0.06, 0.09))
    # Head: wider, flat-topped, with brow ridges, slit pupils and a forked tongue.
    hc, hr = (0, -0.65, 3.6), (0.5, 0.58, 0.38)
    ell(snake, hc, hr)
    ell(belly, (0, -1.0, 3.45), (0.33, 0.25, 0.15))
    for d in ((0.5, 0.3, 1), (-0.5, 0.3, 1), (0, 0.8, 1)):
        patch(pattern, hc, hr, d, (0.14, 0.1), depth=0.03)
    for side in (-1, 1):
        dot(pattern, (side * 0.1, -1.2, 3.62), (0.03, 0.02, 0.02))  # nostrils
        ell(snake, (side * 0.22, -0.9, 3.85), (0.18, 0.18, 0.14))  # eye bumps
    k.face(0, -1.0, 3.88, s=0.38, brows=14, mouth=None, gap=0.22)
    for side in (-1, 1):  # slit pupils over the round ones
        box(pattern, (side * 0.19, -1.065, 3.86), (0.03, 0.02, 0.14))
    curve(k.mouth, [(-0.3, -1.05, 3.42), (-0.12, -1.13, 3.38), (0.12, -1.13, 3.38), (0.3, -1.05, 3.46)], 0.025)
    thin(tongue, (0, -1.12, 3.38), (0, -1.5, 3.32), 0.035)
    for side in (-1, 1):
        cone(tongue, (0, -1.5, 3.32), (side * 0.1, -1.65, 3.34), 0.035)
    return k.finish()


# ---------------------------------------------------------------- 8. Spijuniro Golubiro

def spijuniro_golubiro():
    """A pigeon secret agent: grey feathers with an iridescent green-purple neck, a trench coat
    with a belt and collar, dark sunglasses with glints, a fedora, a curly earpiece wire, a
    briefcase in one wing, tail feathers and orange feet with toes."""
    k = Kit()
    feathers, neck = k.part("Feathers", rgb(145, 150, 165)), k.part("Neck", rgb(90, 145, 120))
    sheen = k.part("Sheen", rgb(150, 90, 165))
    coat, belt = k.part("Coat", rgb(195, 160, 105)), k.part("Belt", rgb(110, 75, 45))
    beak, cere = k.part("Beak", rgb(240, 165, 55)), k.part("Cere", rgb(235, 235, 228))
    shades, glint = k.part("Shades", rgb(20, 20, 25)), k.part("Glint", rgb(235, 240, 255))
    hat, band = k.part("Hat", rgb(70, 60, 55)), k.part("Band", rgb(30, 30, 30))
    wire, case = k.part("Wire", rgb(230, 230, 235)), k.part("Case", rgb(60, 45, 35))
    metal, wings = k.part("Metal", rgb(200, 190, 140)), k.part("Wings", rgb(115, 120, 135))

    # Body in a trench coat.
    bc, br = (0, 0.1, 2.05), (0.92, 1.05, 0.95)
    ell(feathers, bc, br)
    ell(coat, (0, 0.1, 2.05), (0.96, 1.09, 0.99))
    torus(belt, (0, 0.1, 1.85), 0.97, 0.06, sy=1.12)
    box(metal, (0, -1.06, 1.85), (0.2, 0.05, 0.16))
    for side in (-1, 1):  # coat lapels (flat folded flaps) and buttons
        patch(belt, (0, 0.1, 2.05), (0.96, 1.09, 0.99), (side * 0.3, -1, 0.5), (0.14, 0.32), depth=0.03)
        for z in (2.25, 1.55):
            dot(belt, (side * 0.22, -1.02, z), 0.05)
    # Neck with sheen, head, beak, cere.
    ell(neck, (0, -0.4, 2.85), (0.62, 0.55, 0.45))
    for side in (-1, 1):
        patch(sheen, (0, -0.4, 2.85), (0.62, 0.55, 0.45), (side, -0.4, 0.2), (0.24, 0.2), depth=0.04)
    for side in (-1, 1):  # turned-up collar flaps
        ell(coat, (side * 0.42, -0.62, 2.75), (0.3, 0.06, 0.24), rz=side * -40, rx=-15)
    hc, hr = (0, -0.5, 3.45), 0.62
    ell(feathers, hc, hr)
    cone(beak, (0, -1.05, 3.33), (0, -1.55, 3.22), 0.15)
    thin(k.mouth, (0, -1.1, 3.29), (0, -1.48, 3.21), 0.015, segments=4)
    dot(cere, (0, -1.08, 3.43), (0.1, 0.06, 0.05))
    # Sunglasses with glints.
    box(shades, (0, -1.05, 3.57), (0.95, 0.08, 0.06))
    for side in (-1, 1):
        ell(shades, (side * 0.24, -1.1, 3.53), (0.21, 0.06, 0.16))
        dot(glint, (side * 0.24 - 0.08, -1.16, 3.6), (0.04, 0.02, 0.03))
        thin(shades, (side * 0.45, -1.05, 3.57), (side * 0.6, -0.6, 3.6), 0.025, segments=4)
    curve(k.brow, [(-0.4, -1.08, 3.73), (-0.15, -1.1, 3.68)], 0.03)
    curve(k.brow, [(0.15, -1.1, 3.68), (0.4, -1.08, 3.73)], 0.03)
    # Fedora with band and a pinched crown.
    shape(hat, [(0, 3.93), (0.78, 3.93), (0.8, 3.97), (0.75, 4.0), (0, 4.0)], (0, -0.45, 0))
    shape(hat, [(0, 3.98), (0.48, 3.98), (0.44, 4.35), (0.35, 4.42), (0, 4.36)], (0, -0.45, 0))
    cyl(band, (0, -0.45, 4.0), (0, -0.45, 4.1), 0.485, 0.475)
    box(band, (0, -0.45, 4.38), (0.04, 0.5, 0.05))  # crease on top
    # Earpiece with a curly wire running into the collar.
    dot(band, (0.6, -0.55, 3.45), 0.06)
    pts = [(0.6, -0.55, 3.42)]
    for j in range(9):
        a = j * 1.4
        pts.append((0.6 + math.cos(a) * 0.05, -0.5 + j * 0.01, 3.35 - j * 0.07 + math.sin(a) * 0.03))
    curve(wire, pts, 0.016, segments=6)
    # Wings: one at the side, one holding a briefcase.
    ell(wings, (-0.95, 0.25, 2.15), (0.18, 0.8, 0.55), rx=-15)
    for j in range(3):
        lell(feathers, (-1.05, 0.55 + j * 0.2, 1.75 - j * 0.07), (0.06, 0.12, 0.08))
    ell(wings, (0.98, -0.1, 2.0), (0.18, 0.5, 0.55), ry=-20)
    box(case, (1.2, -0.35, 1.25), (0.18, 0.75, 0.5))
    box(metal, (1.2, -0.35, 1.52), (0.2, 0.25, 0.04))
    torus(case, (1.2, -0.35, 1.58), 0.1, 0.025, rx=90, rz=90)
    for dy in (-0.25, 0.25):
        box(metal, (1.3, -0.35 + dy, 1.4), (0.02, 0.06, 0.08))
    # Tail feathers.
    for a in (-25, 0, 25):
        ell(wings, (math.sin(math.radians(a)) * 0.35, 1.3, 1.85), (0.17, 0.5, 0.06), rx=-25, rz=a)
    # Legs and feet with toes.
    for side in (-1, 1):
        x = side * 0.35
        thin(beak, (x, 0, 1.15), (x, 0, 0.15), 0.07)
        for dx in (-0.15, 0, 0.15):
            thin(beak, (x, 0, 0.12), (x + dx, -0.35, 0.06), 0.05, segments=6)
        thin(beak, (x, 0, 0.12), (x, 0.2, 0.06), 0.04, segments=6)
    return k.finish()


# ---------------------------------------------------------------- shared tiger bits

def tiger_body(k, c, r, ear_z, legs_top):
    """Tiger ears with pink insides, chunky striped legs with paws and toe beans, and a striped
    tail with a dark tip, around a round fruit body (c, r)."""
    fur, dark = k.part("Fur", TIGER), k.part("Stripes", TIGER_DARK)
    inner, cream = k.part("Inner", rgb(255, 175, 160)), k.part("Cream", rgb(255, 238, 215))
    for side in (-1, 1):
        base = (side * 0.6, c[1] - 0.05, ear_z)
        ell(fur, (base[0] + side * 0.08, base[1], base[2] + 0.28), (0.3, 0.14, 0.32), ry=side * -15)
        ell(inner, (base[0] + side * 0.08, base[1] - 0.1, base[2] + 0.26), (0.18, 0.06, 0.22), ry=side * -15)
        thin(dark, (base[0] + side * 0.02, base[1] - 0.12, base[2] + 0.48), (base[0] + side * 0.2, base[1] - 0.12, base[2] + 0.45), 0.03, segments=6)
    spots = [(-0.62, -0.5), (0.62, -0.5), (-0.62, 0.7), (0.62, 0.7)]
    for x, y in spots:
        tube(fur, (x, y, legs_top), (x, y, 0.3), 0.24, 0.22)
        for z in (0.6, 0.95):
            torus(dark, (x, y, z), 0.235, 0.035)
        ell(fur, (x, y - 0.12, 0.17), (0.26, 0.34, 0.17))
        if y < 0:
            ell(cream, (x, y - 0.38, 0.16), (0.16, 0.08, 0.1))
            for dx in (-0.09, 0, 0.09):
                dot(inner, (x + dx, y - 0.45, 0.09), (0.04, 0.02, 0.03))
    tail = [(0, c[1] + r[1] * 0.92, c[2] - 0.35), (0.15, c[1] + r[1] + 0.45, c[2] - 0.1), (0.25, c[1] + r[1] + 0.7, c[2] + 0.4),
            (0.12, c[1] + r[1] + 0.75, c[2] + 0.8)]
    curve(fur, tail, 0.12)
    for p in tail[1:3]:
        torus(dark, p, 0.125, 0.035, rx=-50)
    ell(dark, (0.08, c[1] + r[1] + 0.73, c[2] + 0.92), 0.15)
    return fur, dark, inner, cream


def whiskers(p, x, y, z, length=0.55):
    for side in (-1, 1):
        for w in (-1, 0, 1):
            thin(p, (x + side * 0.2, y, z + w * 0.05), (x + side * (0.2 + length), y + 0.12, z + w * 0.16), 0.014, segments=4)


# ---------------------------------------------------------------- 9. Tigroligre Frutonni

def tigroligre_frutonni():
    """A round peach with tiger stripes, ears, legs and a tail. A peach with its crease, a
    woody stem with two leaves, painted tiger stripes, a cream muzzle with a pink nose and
    whiskers, a roaring open mouth with little fangs and a tongue."""
    k = Kit()
    peach, blush = k.part("Peach", rgb(255, 155, 110)), k.part("Blush", rgb(250, 110, 90))
    leaf, stem = k.part("Leaf", rgb(80, 160, 60)), k.part("Stem", rgb(110, 80, 50))
    tongue = k.part("Tongue", rgb(230, 90, 110))
    k.part("Shine", rgb(255, 255, 255))
    c, r = (0, 0, 2.1), (1.3, 1.25, 1.25)
    ell(peach, c, r)
    curve(blush, [(0.02, 0.4, 3.32), (0.04, 0.95, 3.0), (0.03, 1.25, 2.3), (0.02, 1.1, 1.55)], 0.04)  # crease
    fur, dark, inner, cream = tiger_body(k, c, r, 2.95, c[2] - r[2] * 0.62)
    # Tiger stripes: pairs of tapered dark marks on the sides and top.
    for side in (-1, 1):
        for j, dz in enumerate((-0.35, 0.05, 0.45)):
            patch(dark, c, r, (side, 0.1 + j * 0.15, dz), (0.07, 0.32), depth=0.03)
            patch(dark, c, r, (side * 0.85, 0.55, dz + 0.15), (0.06, 0.24), depth=0.03)
    for dx in (-0.25, 0.0, 0.25):
        patch(dark, c, r, (dx, 0.05, 1), (0.05, 0.25), depth=0.03)
    # Stem and leaves.
    thin(stem, (0.02, 0.05, 3.3), (0.1, 0.1, 3.68), 0.06, 0.045)
    ell(leaf, (0.42, 0.1, 3.62), (0.36, 0.15, 0.05), ry=-20)
    ell(leaf, (-0.18, 0.22, 3.66), (0.27, 0.13, 0.045), ry=25, rz=40)
    for a, b in (((0.12, 0.1, 3.62), (0.72, 0.1, 3.52)), ((-0.02, 0.2, 3.65), (-0.38, 0.32, 3.72))):
        thin(stem, a, b, 0.015, segments=4)
    # Face: cream muzzle, nose, whiskers, roaring mouth.
    ell(cream, (0, -1.12, 1.95), (0.48, 0.25, 0.32))
    ell(inner, (0, -1.35, 2.08), (0.12, 0.06, 0.08))
    whiskers(dark, 0, -1.3, 1.98)
    face_on(k, c, r, 0.35, 0.6, brows=18, mouth=None, gap=0.36)
    ell(k.mouth, (0, -1.32, 1.8), (0.22, 0.06, 0.15))
    ell(tongue, (0, -1.34, 1.72), (0.12, 0.04, 0.06))
    for side in (-1, 1):
        cone(k.teeth, (side * 0.12, -1.36, 1.93), (side * 0.12, -1.37, 1.8), 0.04)
    return k.finish()


# ---------------------------------------------------------------- 10. Tigrrullini Watermellini

def tigrrullini_watermellini():
    """A watermelon tiger: a striped melon body with a bite out of the back showing red flesh and
    seeds, a curly stem, tiger ears, legs and tail, a cream muzzle with whiskers and a toothy
    grin, and a slice of melon held in one paw."""
    k = Kit()
    melon, mdark = k.part("Melon", WATERMELON), k.part("Dark", WATERMELON_DARK)
    flesh, rind = k.part("Flesh", rgb(240, 70, 80)), k.part("Rind", rgb(235, 245, 200))
    seeds = k.part("Seeds", rgb(30, 25, 25))
    k.part("Shine", rgb(255, 255, 255))
    c, r = (0, 0, 2.1), (1.3, 1.25, 1.2)
    ell(melon, c, r)
    # Wavy dark melon stripes running pole to pole.
    for i in range(10):
        a = math.radians(i * 36 + 18)
        pts = []
        for j in range(9):
            t = j / 8
            el = math.radians(-80 + t * 160)
            wob = math.sin(t * 9 + i) * 0.08
            d = (math.cos(el) * math.cos(a + wob), math.cos(el) * math.sin(a + wob), math.sin(el))
            p, n = surface(c, r, d)
            pts.append(tuple(p + n * 0.01))
        if abs(math.degrees(a) - 270) < 30:
            pts = [q for q in pts if q[2] > 2.9 or q[2] < 1.4]  # keep the face clear
        if len(pts) > 1:
            curve(mdark, pts, 0.07, segments=6)
    fur, dark, inner, cream = tiger_body(k, c, r, 2.9, c[2] - r[2] * 0.62)
    # A bite out of the back: rind ring, red flesh, seeds.
    patch(rind, c, r, (0.45, 1, 0.45), (0.52, 0.44), depth=0.07)
    patch(flesh, c, r, (0.45, 1, 0.45), (0.42, 0.35), depth=0.07, lift=0.025)
    for dx, dz in ((-0.14, 0.05), (0.1, -0.1), (0.05, 0.16), (0.18, 0.04)):
        dot(seeds, (0.5 + dx, 1.0, 2.72 + dz), (0.04, 0.03, 0.06))
    curve(mdark, [(0, 0, 3.28), (0.05, 0, 3.52), (0.22, 0.02, 3.6), (0.3, 0.02, 3.46), (0.2, 0.02, 3.4)], 0.045)
    # Face: muzzle, nose, whiskers, grin with teeth.
    ell(cream, (0, -1.1, 1.92), (0.48, 0.25, 0.3))
    ell(inner, (0, -1.33, 2.05), (0.12, 0.06, 0.08))
    whiskers(dark, 0, -1.28, 1.95)
    face_on(k, c, r, 0.35, 0.6, brows=15, mouth="grin", gap=0.36)
    # A melon slice held up in the right paw.
    thin(fur, (1.15, -0.3, 2.2), (1.55, -0.55, 2.6), 0.12)
    ell(fur, (1.58, -0.6, 2.65), 0.14)
    sl = Matrix.Translation((1.62, -0.85, 2.95)) @ Matrix.Rotation(math.radians(80), 4, 'X') @ Matrix.Rotation(math.radians(20), 4, 'Y')
    melon.add(*lathe([(0, 0), (0.45, 0), (0.45, 0.06), (0, 0.06)], 12), sl @ Matrix.Diagonal((1, 1, 1, 1)))
    flesh.add(*lathe([(0, 0.06), (0.4, 0.06), (0.4, 0.1), (0, 0.1)], 12), sl)
    for i in range(4):
        a = math.radians(30 + i * 40)
        seeds.add(*sphere(4, 6), sl @ at(math.cos(a) * 0.22, math.sin(a) * 0.22, 0.11, 0.03, 0.05, 0.02))
    return k.finish()


# ---------------------------------------------------------------- 11. Tracotocutulo

def tracotocutulo():
    """A little robot with a human head: a rounded metal body with rivets, a screen showing a heart,
    a dial and vents, shoulder joints, segmented arms with claw hands, a neck of rings, a human
    face with a hair tuft, ear bolts, an antenna with a light, and tank-tread feet."""
    k = Kit()
    metal, dark = k.part("Metal", rgb(175, 178, 188)), k.part("Dark", rgb(85, 88, 98))
    screen, glow = k.part("Screen", rgb(30, 45, 60)), k.part("Glow", rgb(60, 220, 255))
    heart, red = k.part("Heart", rgb(255, 90, 120)), k.part("Dial", rgb(230, 70, 60))
    skin, hair = k.part("Skin", SKIN), k.part("Hair", rgb(70, 45, 30))
    blush = k.part("Blush", rgb(240, 150, 140))
    k.part("Shine", rgb(255, 255, 255))
    # Body: a rounded box with bevelled edges and rivets.
    box(metal, (0, 0, 2.3), (1.7, 1.2, 1.7))
    for x in (-0.85, 0.85):
        for y in (-0.6, 0.6):
            thin(metal, (x, y, 1.48), (x, y, 3.12), 0.08)
    for z in (1.45, 3.15):
        for y in (-0.6, 0.6):
            thin(metal, (-0.85, y, z), (0.85, y, z), 0.08)
        for x in (-0.85, 0.85):
            thin(metal, (x, -0.6, z), (x, 0.6, z), 0.08)
    for x in (-0.72, 0.72):
        for z in (1.6, 3.0):
            dot(dark, (x, -0.62, z), 0.05)
    # Screen with a heart, a dial and a row of lights.
    box(dark, (0, -0.61, 2.45), (1.1, 0.04, 0.8))
    box(screen, (0, -0.63, 2.45), (0.95, 0.03, 0.65))
    for side in (-1, 1):
        dot(heart, (side * 0.09, -0.655, 2.52), (0.11, 0.02, 0.1))
    cone(heart, (0, -0.655, 2.45), (0, -0.655, 2.27), 0.16)
    for x in (-0.35, -0.12, 0.12, 0.35):
        dot(glow, (x, -0.63, 1.85), (0.06, 0.03, 0.06))
    cyl(metal, (0.55, -0.6, 1.85), (0.55, -0.68, 1.85), 0.13)
    box(red, (0.59, -0.69, 1.88), (0.12, 0.02, 0.03), ry=-35)
    for side in (-1, 1):
        for z in (2.1, 2.3, 2.5):
            box(dark, (side * 0.86, 0, z), (0.02, 0.7, 0.07))
    # Neck rings and the human head.
    for i, z in enumerate((3.2, 3.3, 3.4)):
        cyl(dark if i % 2 else metal, (0, 0, z), (0, 0, z + 0.1), 0.28 - i * 0.02)
    hc, hr = (0, 0, 3.95), (0.72, 0.68, 0.72)
    ell(skin, hc, hr)
    for i in range(6):  # hair tuft
        a = math.radians(-50 + i * 20)
        thin(hair, (math.sin(a) * 0.25, -0.15, 4.55), (math.sin(a) * 0.5, -0.25, 4.85 - abs(i - 2.5) * 0.05), 0.08, 0.03)
    ell(hair, (0, 0.1, 4.48), (0.6, 0.55, 0.25))
    for side in (-1, 1):
        ell(skin, (side * 0.72, 0, 3.95), (0.12, 0.2, 0.25))
        cyl(dark, (side * 0.8, 0, 3.95), (side * 0.92, 0, 3.95), 0.1)
        cyl(metal, (side * 0.9, 0, 3.95), (side * 0.95, 0, 3.95), 0.06)
        dot(blush, (side * 0.4, -0.62, 3.72), (0.11, 0.03, 0.06))
    ell(skin, (0, -0.72, 3.82), (0.1, 0.06, 0.1))  # nose
    face_on(k, hc, hr, 0.25, 0.46, brows=-5, mouth="smile", gap=0.24)
    thin(dark, (0.3, 0.1, 4.55), (0.4, 0.15, 5.1), 0.04)
    ell(glow, (0.4, 0.15, 5.18), 0.12)
    # Shoulders, segmented arms, claw hands.
    for side in (-1, 1):
        ell(dark, (side * 0.95, 0, 2.85), 0.2)
        tube(metal, (side * 1.0, 0, 2.75), (side * 1.25, -0.15, 2.3), 0.11)
        ell(dark, (side * 1.27, -0.17, 2.25), 0.13)
        tube(metal, (side * 1.27, -0.17, 2.2), (side * 1.3, -0.35, 1.8), 0.1)
        ell(dark, (side * 1.3, -0.38, 1.72), 0.12)
        for dx in (-0.08, 0.08):
            cone(metal, (side * 1.3 + dx, -0.45, 1.65), (side * 1.3 + dx * 1.8, -0.55, 1.45), 0.05)
    # Legs and tank-tread feet.
    for side in (-1, 1):
        x = side * 0.45
        tube(dark, (x, 0, 1.45), (x, 0, 0.5), 0.15)
        ell(metal, (x, 0, 0.95), 0.17)
        shape(dark, [(0, 0), (1, 0), (1, 1), (0, 1)], (x, -0.1, 0.02), sx=0.22, sy=0.45, sz=0.32)
        for j in range(5):
            box(metal, (x, -0.5 + j * 0.2, 0.03), (0.46, 0.06, 0.06))
        for y in (-0.38, 0.18):
            cyl(metal, (x - 0.24, -0.1 + y, 0.18), (x + 0.24, -0.1 + y, 0.18), 0.12)
    return k.finish()


# ---------------------------------------------------------------- 12. Tric Trac Baraboom

def tric_trac_baraboom():
    """A firecracker critter: a green paper tube with gold bands, a red star, printed sparkle
    marks and a paper cap, a lit fuse throwing sparks and embers, big ears, an excited face with
    an open mouth, little arms (one with fingers crossed) and bare feet with toes."""
    k = Kit()
    tube_part, bands = k.part("Tube", rgb(70, 145, 65)), k.part("Bands", rgb(245, 215, 80))
    star, marks = k.part("Star", rgb(235, 65, 55)), k.part("Marks", rgb(255, 240, 150))
    ears, inner = k.part("Ears", rgb(175, 105, 55)), k.part("Inner", rgb(240, 160, 140))
    fuse, spark = k.part("Fuse", rgb(90, 70, 50)), k.part("Spark", rgb(255, 160, 30))
    ember, skin = k.part("Ember", rgb(255, 240, 130)), k.part("Skin", SKIN)
    tongue = k.part("Tongue", rgb(230, 90, 100))
    k.part("Shine", rgb(255, 255, 255))
    shape(tube_part, [(0, 1.2), (0.85, 1.2), (0.86, 1.25), (0.86, 3.75), (0.84, 3.8), (0, 3.8)], (0, 0, 0))
    for z in (1.5, 3.5):
        cyl(bands, (0, 0, z - 0.13), (0, 0, z + 0.13), 0.89)
        for i in range(16):
            a = math.radians(i * 22.5)
            dot(star, (math.cos(a) * 0.89, math.sin(a) * 0.89, z), 0.03)
    shape(bands, [(0, 3.78), (0.65, 3.78), (0.5, 3.92), (0, 3.95)], (0, 0, 0))  # paper cap
    for i in range(5):  # a star on the back
        a = math.radians(90 + i * 72)
        cone(star, (0, 0.87, 2.45), (math.cos(a) * 0.4, 0.88, 2.45 + math.sin(a) * 0.4), 0.15)
    dot(marks, (0, 0.9, 2.45), 0.08)
    for a, z in ((40, 2.0), (140, 2.9), (-20, 2.95), (200, 2.1), (110, 1.85)):  # printed sparkles
        t = math.radians(a)
        p = (math.cos(t) * 0.87, math.sin(t) * 0.87, z)
        for j in range(4):
            b = math.radians(j * 45)
            tang = Vector((-math.sin(t), math.cos(t), 0))
            dv = tang * math.cos(b) * 0.1 + Vector((0, 0, math.sin(b) * 0.1))
            thin(marks, tuple(Vector(p) - dv), tuple(Vector(p) + dv), 0.02, segments=4)
    for side in (-1, 1):
        ell(ears, (side * 0.9, 0, 3.25), (0.14, 0.32, 0.4), ry=side * 10)
        ell(inner, (side * 0.96, -0.03, 3.25), (0.06, 0.2, 0.27), ry=side * 10)
    # Fuse with a spark burst and embers.
    curve(fuse, [(0, 0, 3.92), (0.15, 0, 4.25), (0.25, 0, 4.45), (0.12, 0, 4.7)], 0.055)
    for i in range(10):
        a = math.radians(i * 36)
        cone(spark, (0.12, 0, 4.75), (0.12 + math.cos(a) * 0.38, math.sin(a) * 0.15, 4.75 + math.sin(a) * 0.38 + 0.1), 0.06)
    dot(ember, (0.12, 0, 4.78), 0.13)
    for dx, dy, dz in ((0.55, -0.2, 5.15), (-0.4, 0.15, 5.25), (0.25, 0.3, 5.4), (-0.25, -0.3, 5.0), (0.6, 0.2, 4.85)):
        dot(ember, (0.12 + dx, dy, dz), 0.05)
    # Excited face: raised brows, open mouth with tongue.
    k.face(0, -0.87, 2.85, s=0.58, brows=-15, mouth=None, gap=0.3)
    ell(k.mouth, (0, -0.86, 2.32), (0.2, 0.08, 0.17))
    ell(tongue, (0, -0.9, 2.24), (0.11, 0.04, 0.06))
    box(k.teeth, (0, -0.92, 2.44), (0.22, 0.03, 0.05))
    # Arms: one waving, one with crossed fingers.
    thin(skin, (0.85, 0, 2.3), (1.25, -0.2, 2.8), 0.08)
    ell(skin, (1.28, -0.22, 2.9), 0.12)
    for dx in (-0.06, 0.06):
        thin(skin, (1.28 + dx, -0.25, 2.95), (1.28 + dx * 1.5, -0.28, 3.1), 0.03, segments=6)
    thin(skin, (-0.85, 0, 2.3), (-1.2, -0.25, 1.95), 0.08)
    ell(skin, (-1.23, -0.27, 1.88), 0.12)
    thin(skin, (-1.23, -0.33, 1.92), (-1.18, -0.38, 2.08), 0.03, segments=6)
    thin(skin, (-1.23, -0.33, 1.92), (-1.3, -0.38, 2.07), 0.03, segments=6)
    # Legs and bare feet with toes.
    for side in (-1, 1):
        x = side * 0.38
        tube(skin, (x, 0, 1.25), (x, 0, 0.3), 0.15)
        ell(skin, (x, -0.12, 0.15), (0.22, 0.33, 0.14))
        for dx in (-0.12, -0.04, 0.04, 0.12):
            dot(skin, (x + dx, -0.43, 0.11), 0.055)
    return k.finish()


# ---------------------------------------------------------------- 13. Zibra Zubra Zibralini

def zibra_zubra_zibralini():
    """A zebra with a watermelon body on long striped legs: wavy dark melon stripes, a red melon
    slice saddle with seeds, a striped neck and head with a black muzzle and nostrils, a standing
    two-tone mane, striped ears with pink insides, hooves and a tufted tail."""
    k = Kit()
    melon, mdark = k.part("Melon", WATERMELON), k.part("MelonDark", WATERMELON_DARK)
    white, black = k.part("White", rgb(245, 245, 245)), k.part("Black", rgb(30, 30, 30))
    flesh, rind = k.part("Flesh", rgb(240, 70, 80)), k.part("Rind", rgb(235, 245, 200))
    pink = k.part("Pink", rgb(240, 165, 175))
    k.part("Shine", rgb(255, 255, 255))
    c, r = (0, 0.3, 2.9), (0.95, 1.35, 0.9)
    ell(melon, c, r)
    for i in range(8):  # wavy melon stripes along the body
        a = math.radians(i * 45 + 22.5)
        pts = []
        for j in range(9):
            t = j / 8
            el = math.radians(-75 + t * 150)
            wob = math.sin(t * 8 + i) * 0.1
            d = (math.cos(a + wob) * math.cos(el), math.sin(el), math.sin(a + wob) * math.cos(el))
            p, n = surface(c, r, d)
            pts.append(tuple(p + n * 0.01))
        curve(mdark, pts, 0.06, segments=6)
    patch(rind, c, r, (0, 0.15, 1), (0.62, 0.48), depth=0.07)  # melon slice saddle
    patch(flesh, c, r, (0, 0.15, 1), (0.52, 0.4), depth=0.07, lift=0.025)
    for dx, dy in ((-0.18, -0.1), (0.15, 0.05), (0.0, 0.25), (-0.1, 0.4), (0.2, 0.4)):
        dot(black, (dx, 0.3 + dy - 0.05, 3.86), (0.04, 0.06, 0.03))
    # Neck and head with stripes.
    tube(white, (0, -0.75, 3.25), (0, -1.1, 4.2), 0.3, 0.27)
    for t in (0.2, 0.45, 0.7):
        z = 3.25 + 0.95 * t
        torus(black, (0, -0.75 - 0.35 * t, z), 0.29 - t * 0.03, 0.04, rx=-20)
    hc, hr = (0, -1.3, 4.45), (0.42, 0.6, 0.4)
    ell(white, hc, hr)
    for t in (-0.3, 0.0, 0.3):  # stripes across the head
        torus(black, (0, -1.3 + t * 0.6, 4.45), 0.4 * math.sqrt(1 - t * t) + 0.01, 0.035, rx=90, sx=1.05)
    ell(black, (0, -1.85, 4.3), (0.3, 0.22, 0.25))  # muzzle
    for side in (-1, 1):
        dot(pink, (side * 0.11, -2.06, 4.35), (0.05, 0.03, 0.04))
        cone(white, (side * 0.24, -1.15, 4.75), (side * 0.32, -1.1, 5.25), 0.13)
        cone(pink, (side * 0.24, -1.21, 4.8), (side * 0.31, -1.18, 5.15), 0.07)
        torus(black, (side * 0.27, -1.13, 5.0), 0.1, 0.025, rx=10)
    curve(k.mouth, [(-0.12, -2.02, 4.15), (0, -2.05, 4.12), (0.12, -2.02, 4.15)], 0.02)
    face_on(k, hc, hr, 0.6, 0.4, brows=None, mouth=None, gap=0.22)
    # Mane: a standing two-tone ridge from head to shoulders.
    for i in range(9):
        y = -1.15 + i * 0.07
        z = 4.85 - i * 0.16
        box(black if i % 2 else white, (0, y, z), (0.1, 0.12, 0.26), rx=-25)
    # Long striped legs with hooves, and a tufted tail.
    spots = [(-0.5, -0.5), (0.5, -0.5), (-0.5, 1.1), (0.5, 1.1)]
    for x, y in spots:
        tube(white, (x, y, 2.4), (x, y, 0.35), 0.17, 0.15)
        for z in (0.75, 1.15, 1.55, 1.95):
            torus(black, (x, y, z), 0.165, 0.035)
        cyl(black, (x, y, 0), (x, y, 0.32), 0.2, 0.17)
    curve(white, [(0, 1.62, 3.1), (0.05, 1.85, 2.8), (0.02, 1.95, 2.45)], 0.05)
    ell(black, (0.02, 1.98, 2.3), (0.11, 0.11, 0.22))
    return k.finish()


CHARACTERS = {f.__name__: f for f in (
    banh_mi_ram_ram, barontin_baronto, burger_hotspot, burrito_hotspot, chimpanzini_capuchini, garamaraman, graipussi_medussi,
    serpentini_toiletini, spijuniro_golubiro, tigroligre_frutonni, tigrrullini_watermellini, tracotocutulo,
    tric_trac_baraboom, zibra_zubra_zibralini,
)}
