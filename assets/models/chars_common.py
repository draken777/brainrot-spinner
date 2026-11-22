"""Common brainrots (see kit.py for the building blocks). Faces sit on the head's surface
(Kit.face_on) with glossy eyes; each gets a few secondary details. +Z up, facing -Y."""
import math

from kit import WHITE, Kit, box, cone, cyl, ell, ell_stripes, front, on_surface, rgb, torus, tube

SKIN = rgb(235, 190, 155)
BLUSH = rgb(255, 140, 160)
TIGER, TIGER_DARK = rgb(242, 142, 40), rgb(36, 30, 30)
WATERMELON, WATERMELON_DARK = rgb(72, 172, 72), rgb(32, 92, 32)


def antenna(k, x, y, z, height=1.0):
    pole, light = k.part("Pole", rgb(152, 152, 162)), k.part("Light", rgb(255, 60, 60))
    tube(pole, (x, y, z), (x, y, z + height), 0.06)
    cyl(pole, (x, y, z), (x, y, z + 0.12), 0.14)
    ell(light, (x, y, z + height + 0.12), 0.18)
    for r in (0.3, 0.5):  # signal waves
        torus(pole, (x, y, z + height + 0.12), r, 0.035, rx=90, sx=1, sy=1)
    return pole


def sneakers(k, spots, shoe_color, size=0.9):
    shoe, sole = k.part("Shoes", shoe_color), k.part("Soles", WHITE)
    for x, y in spots:
        s = size
        box(sole, (x, y - 0.12 * s, 0.05 * s), (0.5 * s, 0.8 * s, 0.1 * s))
        ell(shoe, (x, y - 0.15 * s, 0.24 * s), (0.27 * s, 0.42 * s, 0.2 * s))
        box(sole, (x, y - 0.4 * s, 0.33 * s), (0.28 * s, 0.05 * s, 0.03 * s), rx=-30)


def tiger_parts(k, body_c, body_r, ears_at):
    """Tiger ears (with pink insides), striped legs with paws, and a striped tail."""
    fur, dark = k.part("Fur", TIGER), k.part("Stripes", TIGER_DARK)
    inner, paws = k.part("Inner", rgb(255, 170, 175)), k.part("Paws", rgb(255, 235, 210))
    for side in (-1, 1):
        x, y, z = ears_at
        cone(fur, (side * x, y, z), (side * (x + 0.15), y, z + 0.55), 0.28)
        cone(inner, (side * x, y - 0.1, z + 0.03), (side * (x + 0.13), y - 0.1, z + 0.42), 0.15)
    spots = [(-0.6, -0.5), (0.6, -0.5), (-0.6, 0.7), (0.6, 0.7)]
    top = body_c[2] - body_r[2] * 0.6
    for x, y in spots:
        tube(fur, (x, y, top), (x, y, 0.42), 0.22)
        ell(paws, (x, y - 0.12, 0.17), (0.26, 0.32, 0.17))
        for z in (0.55, 0.85):
            cyl(dark, (x, y, z), (x, y, z + 0.08), 0.235)
    a = (0, body_c[1] + body_r[1] * 0.9, body_c[2] - 0.3)
    b = (0, body_c[1] + body_r[1] + 0.6, body_c[2] + 0.3)
    c = (0.15, body_c[1] + body_r[1] + 0.85, body_c[2] + 0.75)
    tube(fur, a, b, 0.12)
    tube(fur, b, c, 0.12)
    for t in (0.4, 0.8):
        ell(dark, (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t), (0.14, 0.06, 0.14))
    ell(dark, c, 0.15)
    return fur, dark


def banh_mi_ram_ram():
    """A ram whose body is a crusty banh mi sandwich, with curly horns and fluffy wool."""
    k = Kit()
    bread, crust = k.part("Bread", rgb(228, 178, 106)), k.part("Crust", rgb(190, 130, 60))
    filling, lettuce = k.part("Filling", rgb(202, 46, 36)), k.part("Lettuce", rgb(112, 182, 60))
    carrot, wool = k.part("Carrot", rgb(255, 150, 40)), k.part("Wool", rgb(246, 246, 236))
    horns, hooves = k.part("Horns", rgb(152, 112, 70)), k.part("Hooves", rgb(60, 50, 45))
    face_c, blush = k.part("Face", rgb(240, 225, 210)), k.part("Blush", BLUSH)

    loaf = ((0, 0.3, 1.95), (0.85, 1.5, 0.65))
    ell(bread, *loaf)
    for i in range(4):  # diagonal score marks on top
        ell(crust, on_surface(loaf, (0, -0.55 + i * 0.4, 1), 0.04), (0.35, 0.05, 0.03), rz=35)
    ell(filling, (0, 0.3, 1.95), (0.88, 1.4, 0.12))
    ell(lettuce, (0, 0.3, 1.82), (0.9, 1.38, 0.1))
    for i in range(5):
        ell(carrot, (0.88, -0.6 + i * 0.4, 2.02), (0.06, 0.15, 0.04))
        ell(carrot, (-0.88, -0.5 + i * 0.4, 2.02), (0.06, 0.15, 0.04))
    hd = ((0, -1.3, 2.5), (0.62, 0.62, 0.62))
    for i in range(7):  # woolly puffs around the head
        a = i * 2 * math.pi / 7
        ell(wool, (math.cos(a) * 0.48, -1.15, 2.6 + math.sin(a) * 0.45), 0.25)
    ell(wool, *hd)
    muzzle = (front(hd, 0, -0.18, -0.25), (0.36, 0.32, 0.32))
    ell(face_c, *muzzle)
    for side in (-1, 1):
        ell(k.pupil, front(muzzle, side * 0.1, 0.08, -0.02), (0.04, 0.02, 0.03))
        torus(horns, (side * 0.58, -1.18, 2.72), 0.24, 0.1, ry=90, rz=side * 10)
        torus(horns, (side * 0.66, -1.16, 2.62), 0.12, 0.07, ry=90, rz=side * 10)
    k.face_on(muzzle, 0.15, 0.17, s=0.36, brows=12, mouth="smile", mouth_z=-0.12, mouth_w=0.5, blush=blush)
    spots = [(-0.45, -0.6), (0.45, -0.6), (-0.45, 1.2), (0.45, 1.2)]
    k.legs(wool, spots, top=1.5, r=0.16, bottom=0.25)
    for x, y in spots:
        cyl(hooves, (x, y, 0), (x, y, 0.3), 0.19)
    ell(wool, (0, 1.85, 2.1), 0.2)
    return k.finish()


def barontin_baronto():
    """A chubby little baron: top hat, monocle on a chain, bow tie and a waistcoat."""
    k = Kit()
    fur, belly = k.part("Fur", rgb(172, 102, 52)), k.part("Belly", rgb(228, 178, 128))
    hat, gold = k.part("Hat", rgb(32, 32, 38)), k.part("Gold", rgb(232, 188, 52))
    vest, bow = k.part("Vest", rgb(120, 40, 60)), k.part("Bow", rgb(200, 40, 50))
    nose, blush = k.part("Nose", rgb(45, 30, 30)), k.part("Blush", BLUSH)

    ell(fur, (0, 0, 1.9), (1.05, 0.95, 1.1))
    ell(vest, (0, -0.35, 1.95), (0.85, 0.65, 0.95))
    ell(belly, (0, -0.52, 1.8), (0.55, 0.5, 0.68))
    for z in (1.45, 1.8, 2.15):
        ell(gold, (0, -1.0, z), 0.06)
    for side in (-1, 1):
        ell(bow, (side * 0.17, -0.85, 2.75), (0.16, 0.07, 0.11), ry=side * 15)
    ell(bow, (0, -0.9, 2.75), 0.07)
    hd = ((0, -0.1, 3.3), (0.8, 0.8, 0.8))
    ell(fur, *hd)
    muzzle = (front(hd, 0, -0.2, -0.22), (0.38, 0.2, 0.28))
    ell(belly, *muzzle)
    ell(nose, front(muzzle, 0, 0.1, -0.02), (0.1, 0.05, 0.07))
    for side in (-1, 1):
        ell(fur, (side * 0.62, -0.1, 3.9), 0.25)
        ell(belly, (side * 0.62, -0.2, 3.9), 0.14)
        tube(fur, (side * 0.9, -0.1, 2.3), (side * 1.25, -0.5, 1.8), 0.15)
        ell(belly, (side * 1.27, -0.53, 1.75), 0.15)
    k.face_on(hd, 0.24, 0.17, s=0.42, brows=-8, mouth="smile", mouth_z=-0.35, mouth_w=0.5, blush=blush)
    mono = front(hd, 0.24, 0.15, 0.08)
    torus(gold, mono, 0.17, 0.035, rx=90)
    tube(gold, (mono[0] + 0.16, mono[1], mono[2] - 0.05), (0.55, -0.85, 2.3), 0.02)
    cyl(hat, (0.1, -0.1, 3.95), (0.1, -0.1, 4.02), 0.65)
    cyl(hat, (0.1, -0.1, 4.0), (0.1, -0.1, 4.7), 0.42)
    cyl(gold, (0.1, -0.1, 4.05), (0.1, -0.1, 4.2), 0.43)
    ell(fur, (0, 0.95, 1.4), (0.3, 0.3, 0.3))
    k.legs(fur, [(-0.45, 0), (0.45, 0)], top=1.0, r=0.2, foot=hat, foot_size=0.75)
    return k.finish()


def burger_hotspot():
    """A juicy burger with a face: sesame bun, cheese drips, tomato, sneakers and a wifi antenna."""
    k = Kit()
    bun, patty = k.part("Bun", rgb(218, 152, 72)), k.part("Patty", rgb(92, 52, 30))
    cheese, lettuce = k.part("Cheese", rgb(255, 205, 60)), k.part("Lettuce", rgb(92, 182, 60))
    tomato, seeds = k.part("Tomato", rgb(230, 60, 50)), k.part("Seeds", rgb(250, 240, 210))
    legs, blush = k.part("Legs", rgb(255, 220, 92)), k.part("Blush", BLUSH)

    cyl(bun, (0, 0, 1.2), (0, 0, 1.6), 1.45, 1.55)
    cyl(patty, (0, 0, 1.6), (0, 0, 2.05), 1.6)
    box(cheese, (0, 0, 2.1), (2.6, 2.6, 0.1), rz=45)
    for i in range(4):  # cheese drips at the corners
        a = math.radians(45 + i * 90)
        ell(cheese, (math.cos(a) * 1.72, math.sin(a) * 1.72, 1.95), (0.12, 0.12, 0.2))
    cyl(tomato, (0, 0, 2.12), (0, 0, 2.2), 1.5)
    torus(lettuce, (0, 0, 2.22), 1.45, 0.14)
    for i in range(12):
        a = i * 2 * math.pi / 12
        ell(lettuce, (math.cos(a) * 1.55, math.sin(a) * 1.55, 2.18), (0.2, 0.2, 0.08))
    top = ((0, 0, 2.25), (1.6, 1.6, 1.2))
    ell(bun, *top)
    for i in range(12):
        a = math.radians(i * 30 + 15)
        rr = 0.4 + (i % 3) * 0.3
        d = (math.cos(a) * rr, math.sin(a) * rr + 0.25, 1.0)
        ell(seeds, on_surface(top, d, 0.02), (0.1, 0.06, 0.04), rz=i * 30)
    k.face_on(top, 0.36, 0.5, s=0.6, brows=-10, mouth="grin", mouth_z=0.08, blush=blush)
    antenna(k, 0.6, 0.3, 3.3)
    k.legs(legs, [(-0.5, 0), (0.5, 0)], top=1.3, r=0.17, bottom=0.3)
    sneakers(k, [(-0.5, 0), (0.5, 0)], rgb(222, 50, 50))
    return k.finish()


def burrito_hotspot():
    """A standing burrito in foil, filling spilling out the top, sneakers and a wifi antenna."""
    k = Kit()
    wrap, fold = k.part("Wrap", rgb(238, 202, 142)), k.part("Fold", rgb(216, 176, 116))
    foil, beans = k.part("Foil", rgb(205, 210, 220)), k.part("Beans", rgb(122, 60, 40))
    greens, rice = k.part("Greens", rgb(82, 162, 60)), k.part("Rice", rgb(250, 245, 230))
    spots, blush = k.part("Spots", rgb(200, 150, 90)), k.part("Blush", BLUSH)

    tube(wrap, (0, 0, 1.25), (0, 0, 3.6), 0.95, 0.95)
    cyl(foil, (0, 0, 1.1), (0, 0, 1.85), 0.98, 1.0)
    for i in range(10):  # crinkles in the foil
        a = i * 2 * math.pi / 10
        box(foil, (math.cos(a) * 1.0, math.sin(a) * 1.0, 1.5), (0.04, 0.12, 0.7), rz=math.degrees(a) + 15)
    torus(fold, (0, 0, 2.6), 0.93, 0.06, rx=8)
    for a, z in ((40, 2.2), (150, 3.1), (260, 2.4), (320, 3.3)):  # toasted spots
        r = math.radians(a)
        ell(spots, (math.cos(r) * 0.94, math.sin(r) * 0.94, z), (0.1, 0.1, 0.08))
    cyl(fold, (0, 0, 3.75), (0, 0, 4.15), 0.85, 0.9)
    for i, part in enumerate((greens, beans, rice, greens, beans, rice, greens)):
        a = math.radians(i * 51)
        ell(part, (math.cos(a) * 0.45, math.sin(a) * 0.45, 4.15), 0.28)
    ell(rice, (0, 0, 4.25), 0.3)
    k.face_on(((0, 0, 3.0), (0.95, 0.95, 100)), 0.32, 0.05, s=0.58, brows=-10, mouth="smile", blush=blush)
    antenna(k, -0.4, 0.2, 4.3, height=0.7)
    k.legs(wrap, [(-0.4, 0), (0.4, 0)], top=1.4, r=0.16, bottom=0.3)
    sneakers(k, [(-0.4, 0), (0.4, 0)], rgb(60, 60, 64))
    return k.finish()


def chimpanzini_capuchini():
    """A little monkey proudly holding up a cappuccino with latte art and a saucer."""
    k = Kit()
    fur, face_c = k.part("Fur", rgb(112, 76, 50)), k.part("Face", rgb(228, 182, 148))
    cup, coffee = k.part("Cup", WHITE), k.part("Coffee", rgb(162, 112, 70))
    foam, blush = k.part("Foam", rgb(250, 238, 220)), k.part("Blush", BLUSH)

    ell(fur, (0, 0, 1.9), (0.9, 0.8, 1.0))
    ell(face_c, (0, -0.45, 1.8), (0.55, 0.4, 0.65))
    hd = ((0, -0.1, 3.25), (0.78, 0.78, 0.78))
    ell(fur, *hd)
    muzzle = (front(hd, 0, -0.15, -0.28), (0.52, 0.3, 0.45))
    ell(face_c, *muzzle)
    for side in (-1, 1):
        ell(face_c, (side * 0.8, -0.1, 3.35), (0.14, 0.24, 0.26))
        tube(fur, (side * 0.75, -0.1, 2.4), (side * 0.75, -0.2, 3.6), 0.13)
        tube(fur, (side * 0.75, -0.2, 3.6), (side * 0.5, -0.15, 3.98), 0.12)
        ell(face_c, (side * 0.48, -0.15, 4.02), 0.14)
        ell(k.pupil, front(muzzle, side * 0.1, 0.1, -0.02), (0.05, 0.03, 0.04))
    k.face_on(hd, 0.22, 0.12, s=0.44, brows=-10, mouth="smile", mouth_z=-0.3, mouth_w=0.6, blush=blush)
    tube(fur, (0, 0.75, 1.4), (0, 1.15, 2.0), 0.09)
    tube(fur, (0, 1.15, 2.0), (0.15, 1.1, 2.4), 0.09)
    cyl(cup, (0, -0.1, 4.0), (0, -0.1, 4.08), 0.7)  # saucer
    cyl(cup, (0, -0.1, 4.05), (0, -0.1, 4.6), 0.42, 0.55)
    cyl(coffee, (0, -0.1, 4.55), (0, -0.1, 4.63), 0.5)
    ell(foam, (0, -0.1, 4.64), (0.36, 0.36, 0.03))
    for side in (-1, 1):
        ell(coffee, (side * 0.07, -0.13, 4.67), (0.09, 0.08, 0.02))
    torus(cup, (0.6, -0.1, 4.3), 0.15, 0.05, rx=90)
    k.legs(fur, [(-0.4, 0), (0.4, 0)], top=1.1, r=0.17, foot=face_c, foot_size=0.75)
    return k.finish()


def garamaraman():
    """A salt shaker with a shiny red cap, salt grains inside, and a shy blushing face."""
    k = Kit()
    glass, salt = k.part("Glass", rgb(236, 241, 250)), k.part("Salt", WHITE)
    cap, legs = k.part("Cap", rgb(205, 60, 60)), k.part("Legs", rgb(200, 200, 212))
    grains, blush = k.part("Grains", rgb(250, 250, 255)), k.part("Blush", BLUSH)

    cyl(glass, (0, 0, 1.1), (0, 0, 3.4), 1.0, 0.9)
    for i in range(6):  # glass ridges
        a = i * 2 * math.pi / 6 + 0.5
        ell(salt, (math.cos(a) * 0.95, math.sin(a) * 0.95, 2.25), (0.06, 0.06, 1.0), rz=math.degrees(a))
    torus(glass, (0, 0, 1.15), 0.95, 0.08)
    cyl(cap, (0, 0, 3.35), (0, 0, 3.9), 0.95)
    for i in range(16):
        a = i * 2 * math.pi / 16
        box(cap, (math.cos(a) * 0.95, math.sin(a) * 0.95, 3.6), (0.05, 0.1, 0.45), rz=math.degrees(a))
    ell(cap, (0, 0, 3.9), (0.95, 0.95, 0.3))
    for i in range(5):
        a = math.radians(i * 72)
        ell(k.pupil, (math.cos(a) * 0.4, math.sin(a) * 0.4, 4.17), 0.07)
    for i in range(5):
        a = i * 1.7
        ell(grains, (math.cos(a) * 0.6 + 0.1, -0.2, 4.45 + (i % 3) * 0.12), 0.05)
    k.face_on(((0, 0, 2.6), (0.97, 0.97, 100)), 0.32, 0.0, s=0.58, brows=-18, mouth="flat", blush=blush)
    k.legs(legs, [(-0.4, 0), (0.4, 0)], top=1.2, r=0.15, foot=legs, foot_size=0.75)
    return k.finish()


def graipussi_medussi():
    """A jellyfish made of shiny grapes, with a vine leaf on top and wavy dangling arms."""
    k = Kit()
    grapes, light = k.part("Grapes", rgb(122, 50, 152)), k.part("Light", rgb(162, 92, 192))
    leaves, shine = k.part("Leaves", rgb(72, 162, 60)), k.part("Shine", rgb(210, 170, 230))
    blush = k.part("Blush", BLUSH)

    hd = ((0, 0, 2.6), (1.1, 1.0, 0.9))
    ell(grapes, *hd)
    for i in range(12):
        if i in (8, 9, 10):  # leave the front clear for the face
            continue
        a = math.radians(i * 30)
        z = 2.3 + (i % 2) * 0.55
        c = (math.cos(a) * 1.0, math.sin(a) * 0.95, z)
        ell(grapes if i % 3 else light, c, 0.38)
        ell(shine, (c[0] * 1.02 - 0.1, c[1] * 1.02 - 0.12, c[2] + 0.18), (0.08, 0.04, 0.06))
    ell(light, (0, 0, 3.45), 0.4)
    for side in (-1, 1):
        ell(leaves, (side * 0.4, 0.1, 3.85), (0.5, 0.25, 0.08), ry=side * -25)
        box(leaves, (side * 0.4, 0.1, 3.88), (0.45, 0.03, 0.02), ry=side * -25)
    tube(leaves, (0, 0.1, 3.7), (0.1, 0.15, 4.1), 0.06)
    tube(leaves, (0.1, 0.15, 4.1), (0.3, 0.1, 4.25), 0.03)
    for i in range(6):
        a = math.radians(i * 60 + 30)
        c, s = math.cos(a), math.sin(a)
        p1, p2, p3 = (c * 0.6, s * 0.6, 1.9), (c * 0.85, s * 0.85, 1.05), (c * 0.7, s * 0.7, 0.3)
        tube(light, p1, p2, 0.16, 0.13)
        tube(light, p2, p3, 0.13, 0.09)
        ell(grapes, (p3[0], p3[1], p3[2] - 0.05), 0.13)
    k.face_on(hd, 0.3, 0.15, s=0.54, brows=-10, mouth="smile", blush=blush)
    return k.finish()


def serpentini_toiletini():
    """A grinning snake with diamond markings peeking out of a toilet with a flush handle."""
    k = Kit()
    toilet, seat = k.part("Toilet", rgb(250, 250, 250)), k.part("Seat", rgb(222, 226, 236))
    snake, belly = k.part("Snake", rgb(92, 162, 70)), k.part("Belly", rgb(202, 222, 120))
    marks, tongue = k.part("Marks", rgb(52, 112, 45)), k.part("Tongue", rgb(222, 50, 60))
    water, handle = k.part("Water", rgb(120, 200, 240)), k.part("Handle", rgb(180, 185, 195))

    cyl(toilet, (0, 0, 0), (0, 0, 0.8), 0.55, 0.7)
    cyl(toilet, (0, 0, 0.8), (0, 0, 1.45), 0.8, 1.0)
    cyl(water, (0, 0, 1.38), (0, 0, 1.44), 0.82)
    torus(seat, (0, 0, 1.5), 0.9, 0.12)
    box(toilet, (0, 1.05, 2.0), (1.6, 0.6, 1.5))
    box(seat, (0, 1.05, 2.8), (1.7, 0.7, 0.12))
    box(handle, (-0.6, 0.72, 2.45), (0.3, 0.06, 0.08))
    pts = [(0, 0, 1.3), (0.35, -0.1, 2.0), (-0.1, -0.3, 2.7), (0, -0.4, 3.3)]
    for a, b in zip(pts, pts[1:]):
        tube(snake, a, b, 0.3, 0.28)
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 0.05, (a[2] + b[2]) / 2)
        ell(marks, (mid[0], mid[1] + 0.25, mid[2]), (0.14, 0.08, 0.14), rx=45)
    hd = ((0, -0.5, 3.6), (0.5, 0.55, 0.42))
    ell(snake, *hd)
    ell(belly, front(hd, 0, -0.16, -0.12), (0.32, 0.22, 0.16))
    tube(tongue, front(hd, 0, -0.18, 0.0), (0, -1.45, 3.3), 0.04)
    for side in (-1, 1):
        cone(tongue, (0, -1.45, 3.3), (side * 0.1, -1.6, 3.32), 0.04)
        ell(k.pupil, front(hd, side * 0.1, -0.05, -0.01), (0.03, 0.02, 0.02))
    k.face_on(hd, 0.19, 0.15, s=0.38, brows=12, mouth=None)
    return k.finish()


def spijuniro_golubiro():
    """A pigeon spy in sleek sunglasses, with an iridescent neck and a tiny earpiece."""
    k = Kit()
    feathers, neck = k.part("Feathers", rgb(142, 147, 162)), k.part("Neck", rgb(92, 142, 122))
    sheen, beak = k.part("Sheen", rgb(150, 100, 170)), k.part("Beak", rgb(242, 172, 60))
    shades, wings = k.part("Shades", rgb(20, 20, 26)), k.part("Wings", rgb(112, 117, 132))
    bars, wire = k.part("Bars", rgb(60, 62, 72)), k.part("Wire", rgb(240, 240, 240))

    ell(feathers, (0, 0.1, 2.1), (0.95, 1.2, 0.95))
    ell(neck, (0, -0.45, 2.85), (0.62, 0.55, 0.45))
    ell(sheen, (0, -0.65, 2.75), (0.45, 0.3, 0.3))
    hd = ((0, -0.55, 3.45), (0.62, 0.62, 0.62))
    ell(feathers, *hd)
    ell(beak, front(hd, 0, -0.08, -0.1), (0.13, 0.3, 0.1))
    ell(wire, front(hd, 0, 0.0, -0.05), (0.1, 0.08, 0.06))
    shade_c = front(hd, 0, 0.12, 0.0)
    box(shades, shade_c, (0.95, 0.1, 0.07))
    for side in (-1, 1):
        ell(shades, (side * 0.24, shade_c[1] - 0.04, shade_c[2] - 0.06), (0.21, 0.06, 0.15))
        ell(wings, (side * 0.92, 0.3, 2.2), (0.18, 0.85, 0.55), rx=-15)
        for j in range(2):
            box(bars, (side * 1.08, 0.3 + j * 0.3, 2.1), (0.03, 0.12, 0.6), rx=-15)
    ell(wire, (0.62, -0.5, 3.4), (0.05, 0.05, 0.07))  # earpiece
    tube(wire, (0.62, -0.5, 3.33), (0.55, -0.4, 2.8), 0.015)
    ell(wings, (0, 1.35, 2.0), (0.5, 0.45, 0.1), rx=-25)
    k.legs(beak, [(-0.35, 0), (0.35, 0)], top=1.2, r=0.09)
    for side in (-1, 1):
        for dx in (-0.15, 0, 0.15):
            tube(beak, (side * 0.35, 0, 0.12), (side * 0.35 + dx, -0.35, 0.08), 0.05)
    ell(k.mouth, front(hd, 0, -0.24, -0.02), (0.08, 0.03, 0.02))
    return k.finish()


def tigroligre_frutonni():
    """A round fuzzy peach with tiger stripes, ears, paws, a leaf and a curly tail."""
    k = Kit()
    peach, leaf = k.part("Peach", rgb(255, 152, 110)), k.part("Leaf", rgb(72, 152, 60))
    crease, blush = k.part("Crease", rgb(235, 115, 85)), k.part("Blush", BLUSH)
    c, r = (0, 0, 2.1), (1.3, 1.25, 1.25)
    ell(peach, c, r)
    ell(crease, c, (0.04, r[1] + 0.01, r[2] + 0.01))  # the peach's crease, front to back
    fur, dark = tiger_parts(k, c, r, (0.55, 0, 3.0))
    ell_stripes(dark, c, r, (-0.82, -0.5, 0.5, 0.82), width=0.08)
    ell(leaf, (0.25, 0.1, 3.4), (0.35, 0.15, 0.06), ry=-20)
    tube(leaf, (0.05, 0.05, 3.3), (0.0, 0.05, 3.5), 0.04)
    k.face_on((c, r), 0.36, 0.3, s=0.58, brows=15, mouth="open", blush=blush)
    return k.finish()


def tigrrullini_watermellini():
    """A watermelon with tiger ears, striped legs with paws, and a curly tail."""
    k = Kit()
    melon, dark = k.part("Melon", WATERMELON), k.part("Dark", WATERMELON_DARK)
    stem, blush = k.part("Stem", rgb(110, 80, 50)), k.part("Blush", BLUSH)
    c, r = (0, 0, 2.1), (1.3, 1.25, 1.2)
    ell(melon, c, r)
    ell_stripes(dark, c, r, (-0.6, -0.2, 0.2, 0.6))
    tube(stem, (0, 0.2, 3.25), (0.1, 0.25, 3.5), 0.06)
    tiger_parts(k, c, r, (0.55, 0, 2.95))
    k.face_on((c, r), 0.38, 0.25, s=0.58, brows=15, mouth="grin", blush=blush)
    return k.finish()


def tracotocutulo():
    """A little robot with a human head, a chest screen, bolts and a blinking antenna."""
    k = Kit()
    metal, dark = k.part("Metal", rgb(172, 172, 182)), k.part("Dark", rgb(90, 90, 102))
    skin, lights = k.part("Skin", SKIN), k.part("Lights", rgb(60, 200, 255))
    screen, hair = k.part("Screen", rgb(30, 40, 60)), k.part("Hair", rgb(90, 60, 40))
    bolts, blush = k.part("Bolts", rgb(210, 210, 220)), k.part("Blush", BLUSH)

    box(metal, (0, 0, 2.3), (1.8, 1.3, 1.8))
    box(dark, (0, -0.66, 2.3), (1.25, 0.04, 1.15))
    box(screen, (0, -0.68, 2.4), (1.0, 0.04, 0.6))
    for x in (-0.3, 0, 0.3):
        ell(lights, (x, -0.72, 2.45), 0.11)
    box(dark, (0, -0.7, 1.95), (0.8, 0.05, 0.1))
    for x in (-0.8, 0.8):
        for z in (1.5, 3.1):
            ell(bolts, (x, -0.66, z), (0.07, 0.04, 0.07))
    cyl(dark, (0, 0, 3.2), (0, 0, 3.35), 0.3)  # neck
    hd = ((0, 0, 3.75), (0.75, 0.7, 0.75))
    ell(skin, *hd)
    ell(hair, (0, 0.1, 4.15), (0.68, 0.62, 0.42))
    ell(skin, front(hd, 0, -0.05, 0.0), (0.09, 0.07, 0.1))  # nose
    for side in (-1, 1):
        ell(skin, (side * 0.75, 0, 3.75), (0.12, 0.2, 0.25))
        tube(dark, (side * 0.95, 0, 2.7), (side * 1.25, -0.2, 1.9), 0.13)
        torus(metal, (side * 1.12, -0.1, 2.3), 0.15, 0.04)
        ell(metal, (side * 1.27, -0.22, 1.82), 0.2)
        cyl(bolts, (side * 0.9, 0, 2.95), (side * 1.0, 0, 2.95), 0.12)
    tube(dark, (0, 0, 4.4), (0, 0, 5.0), 0.05)
    ell(lights, (0, 0, 5.05), 0.15)
    k.face_on(hd, 0.24, 0.15, s=0.46, brows=-5, mouth="smile", mouth_z=-0.33, mouth_w=0.6, blush=blush)
    k.legs(dark, [(-0.45, 0), (0.45, 0)], top=1.5, r=0.18, foot=metal, foot_size=0.85)
    return k.finish()


def tric_trac_baraboom():
    """A green firecracker with paper bands, ears, a sparking fuse and bare feet."""
    k = Kit()
    tube_part, bands = k.part("Tube", rgb(72, 142, 60)), k.part("Bands", rgb(242, 222, 92))
    ears, fuse = k.part("Ears", rgb(172, 102, 50)), k.part("Fuse", rgb(92, 70, 50))
    spark, glow = k.part("Spark", rgb(255, 162, 30)), k.part("Glow", rgb(255, 240, 120))
    skin, blush = k.part("Skin", SKIN), k.part("Blush", BLUSH)

    cyl(tube_part, (0, 0, 1.2), (0, 0, 3.8), 0.85)
    for z in (1.5, 3.5):
        cyl(bands, (0, 0, z - 0.12), (0, 0, z + 0.12), 0.87)
        for i in range(8):  # stars printed on the band
            a = i * 2 * math.pi / 8
            ell(spark, (math.cos(a) * 0.88, math.sin(a) * 0.88, z), (0.05, 0.05, 0.05))
    cyl(bands, (0, 0, 3.78), (0, 0, 3.84), 0.75)
    for side in (-1, 1):
        ell(ears, (side * 0.85, 0, 3.3), (0.12, 0.3, 0.35))
        ell(blush, (side * 0.87, -0.06, 3.3), (0.05, 0.16, 0.2))
    tube(fuse, (0, 0, 3.8), (0.2, 0, 4.4), 0.05)
    tube(fuse, (0.2, 0, 4.4), (0.05, 0, 4.7), 0.05)
    ell(glow, (0.05, 0, 4.75), 0.12)
    for i in range(8):
        a = math.radians(i * 45)
        cone(spark, (0.05, 0, 4.75), (0.05 + math.cos(a) * 0.32, math.sin(a) * 0.32, 4.75 + 0.15), 0.06)
    k.face_on(((0, 0, 2.8), (0.86, 0.86, 100)), 0.3, 0.0, s=0.54, brows=20, mouth="open", blush=blush)
    k.legs(skin, [(-0.35, 0), (0.35, 0)], top=1.3, r=0.15, foot=skin, foot_size=0.8)
    return k.finish()


def zibra_zubra_zibralini():
    """A zebra with a watermelon body (white stripes), a striped head with a mane, on striped legs."""
    k = Kit()
    melon, white = k.part("Melon", WATERMELON), k.part("White", rgb(246, 246, 246))
    black, nose = k.part("Black", rgb(30, 30, 30)), k.part("Nose", rgb(80, 80, 85))
    blush = k.part("Blush", BLUSH)

    c, r = (0, 0.3, 2.9), (0.95, 1.35, 0.9)
    ell(melon, c, r)
    ell_stripes(white, c, r, (-0.55, 0, 0.55), width=0.1)
    tube(white, (0, -0.8, 3.3), (0, -1.1, 4.2), 0.28)
    hd = ((0, -1.3, 4.45), (0.42, 0.6, 0.4))
    ell(white, *hd)
    snout = ((0, -1.82, 4.3), (0.3, 0.22, 0.25))
    ell(nose, *snout)
    for side in (-1, 1):
        ell(black, front(snout, side * 0.1, 0.06, -0.02), (0.04, 0.02, 0.04))
    for i in range(6):
        box(black, (0, -1.0 + i * 0.05, 3.45 + i * 0.25), (0.1, 0.22, 0.2))
    for z in (4.62, 4.4, 3.8, 3.55):
        torus(black, (0, -1.25 if z > 4 else -0.95, z), 0.4 if z > 4 else 0.27, 0.04, rx=-20)
    for side in (-1, 1):
        cone(white, (side * 0.25, -1.15, 4.75), (side * 0.32, -1.1, 5.25), 0.12)
        cone(black, (side * 0.3, -1.12, 5.08), (side * 0.32, -1.1, 5.25), 0.05)
    k.face_on(hd, 0.2, 0.12, s=0.36, mouth=None, blush=blush)
    spots = [(-0.5, -0.5), (0.5, -0.5), (-0.5, 1.1), (0.5, 1.1)]
    k.legs(white, spots, top=2.4, r=0.16, bottom=0.25)
    for x, y in spots:
        for z in (0.8, 1.3, 1.8):
            cyl(black, (x, y, z), (x, y, z + 0.1), 0.17)
        cyl(black, (x, y, 0), (x, y, 0.3), 0.19)
    tube(white, (0, 1.6, 3.0), (0, 1.9, 2.4), 0.05)
    ell(black, (0, 1.92, 2.3), (0.08, 0.08, 0.14))
    return k.finish()


CHARACTERS = {f.__name__: f for f in (
    banh_mi_ram_ram, barontin_baronto, burger_hotspot, burrito_hotspot, chimpanzini_capuchini, garamaraman,
    graipussi_medussi, serpentini_toiletini, spijuniro_golubiro, tigroligre_frutonni, tigrrullini_watermellini,
    tracotocutulo, tric_trac_baraboom, zibra_zubra_zibralini,
)}
