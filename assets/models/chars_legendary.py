"""Legendary, Mythic and Secret brainrots (see kit.py for the building blocks).

These are the rarest and most shown off, so they get the most detail: faces that sit on the
surface (Kit.face_on) with glossy eyes, secondary shapes (craters, gills, laces, treads, wood
grain), and clear silhouettes. Units are studs, +Z up, facing -Y.
"""
import math

from kit import (WHITE, Kit, between, box, cone, cyl, ell, front, lathe, on_surface, rgb, shape, torus,
                 tube, turn)

SKIN = rgb(235, 190, 155)
BLUSH = rgb(255, 140, 160)
FLAT_CONE = [(0, 0), (1, 0), (0, 1)]


def sneaker(k, shoe, sole, lace, x, y, size=1.0):
    """A chunky cartoon sneaker centred at (x, y) on the ground, toe toward -Y."""
    s = size
    box(sole, (x, y - 0.1 * s, 0.07 * s), (0.62 * s, 1.08 * s, 0.14 * s))
    ell(sole, (x, y - 0.6 * s, 0.1 * s), (0.31 * s, 0.14 * s, 0.1 * s))
    ell(shoe, (x, y - 0.18 * s, 0.32 * s), (0.32 * s, 0.52 * s, 0.24 * s))
    ell(shoe, (x, y + 0.12 * s, 0.42 * s), (0.3 * s, 0.3 * s, 0.3 * s))
    for i in range(3):  # laces across the top
        box(lace, (x, y - 0.42 * s + i * 0.13 * s, 0.53 * s - i * 0.02 * s), (0.34 * s, 0.05 * s, 0.035 * s), rx=-25)
    box(sole, (x, y - 0.2 * s, 0.3 * s), (0.66 * s, 0.4 * s, 0.05 * s), rx=8)  # side stripe


def la_vaca_saturno_saturnita():
    """A cratered planet with a cow's face and spots, a two-tone ring, and two hoofed legs."""
    k = Kit()
    body, crater = k.part("Body", rgb(232, 182, 112)), k.part("Crater", rgb(205, 150, 90))
    spots, ring = k.part("Spots", rgb(45, 40, 42)), k.part("Ring", rgb(232, 212, 165))
    band = k.part("Band", rgb(190, 150, 210))
    head, snout = k.part("Head", rgb(248, 248, 248)), k.part("Snout", rgb(245, 160, 175))
    horns, hooves = k.part("Horns", rgb(245, 230, 190)), k.part("Hooves", rgb(45, 40, 42))
    blush = k.part("Blush", BLUSH)

    planet = ((0, 0.3, 3.1), (1.7, 1.7, 1.7))
    ell(body, *planet)
    for d, r in (((1, 0.6, 1.2), 0.32), ((-1.1, 0.8, -0.4), 0.26), ((0.4, 1.2, -1.0), 0.22), ((-0.5, 1.0, 1.3), 0.2)):
        ell(crater, on_surface(planet, d, 0.1), (r, r, r))
    for d, r in (((1.0, 0.2, 0.5), 0.5), ((-1.0, 0.5, 0.2), 0.42), ((0.2, 1.0, 0.9), 0.38), ((-0.4, 0.9, -0.8), 0.44)):
        ell(spots, on_surface(planet, d, 0.32), (r, r, r))
    torus(ring, planet[0], 2.55, 0.16, rx=14, sy=0.95)
    torus(band, planet[0], 2.2, 0.1, rx=14, sy=0.95)

    face = ((0, -1.25, 3.25), (0.92, 0.62, 0.78))
    ell(head, *face)
    muzzle = (front(face, 0, -0.38, -0.25), (0.62, 0.32, 0.36))
    ell(snout, *muzzle)
    for side in (-1, 1):
        ell(k.pupil, front(muzzle, side * 0.22, 0.05, -0.02), (0.08, 0.04, 0.11))
        ell(spots, (side * 1.0, -1.15, 3.6), (0.38, 0.12, 0.22), rz=side * 25)  # ears
        ell(snout, (side * 1.02, -1.23, 3.6), (0.22, 0.05, 0.13), rz=side * 25)
        tube(horns, (side * 0.45, -1.2, 3.92), (side * 0.72, -1.25, 4.25), 0.12, 0.09)
        tube(horns, (side * 0.72, -1.25, 4.25), (side * 0.7, -1.3, 4.5), 0.09, 0.04)
    ell(spots, front(face, 0.42, 0.42, -0.06), (0.26, 0.08, 0.2))  # a patch around one eye
    k.face_on(face, 0.3, 0.2, s=0.7, mouth=None, blush=blush)

    for side in (-1, 1):
        tube(head, (side * 0.6, 0.3, 1.8), (side * 0.62, 0.3, 0.55), 0.22)
        cyl(hooves, (side * 0.62, 0.25, 0), (side * 0.62, 0.25, 0.45), 0.3, 0.26)
    tube(head, (0, 1.9, 2.6), (0.2, 2.3, 1.9), 0.06)  # tail
    ell(spots, (0.22, 2.35, 1.8), (0.12, 0.12, 0.16))
    return k.finish()


def tralalero_tralala():
    """A grinning blue shark on three legs in chunky sneakers."""
    k = Kit()
    body, belly = k.part("Body", rgb(70, 135, 210)), k.part("Belly", rgb(240, 246, 252))
    gills, fins = k.part("Gills", rgb(45, 95, 160)), k.part("Fins", rgb(60, 120, 195))
    socks, shoes = k.part("Socks", WHITE), k.part("Shoes", rgb(250, 250, 250))
    soles, laces = k.part("Soles", rgb(40, 95, 220)), k.part("Laces", rgb(255, 80, 80))

    shape(body, [(0, -2.5), (0.5, -2.3), (0.85, -1.6), (0.98, -0.6), (0.92, 0.6), (0.7, 1.5), (0.4, 2.1), (0, 2.4)],
          (0, 0, 2.75), sx=1.0, sz=0.95, rx=-90)
    head = ((0, -1.45, 2.8), (0.82, 0.95, 0.8))
    ell(body, *head)
    ell(belly, (0, -0.45, 2.3), (0.72, 1.55, 0.52))
    for side in (-1, 1):
        for i in range(3):
            box(gills, (side * 0.78, -0.55 + i * 0.22, 2.75), (0.05, 0.06, 0.5), rz=side * 8)
        ell(fins, (side * 0.95, -0.5, 2.25), (0.5, 0.35, 0.08), ry=side * 35, rz=side * -20)
    ell(fins, (0, 0.2, 3.85), (0.09, 0.6, 0.65), rx=-25)  # dorsal fin
    ell(fins, (0, 2.45, 3.2), (0.08, 0.35, 0.65), rx=-35)  # tail, top lobe
    ell(fins, (0, 2.4, 2.45), (0.08, 0.3, 0.45), rx=35)  # tail, bottom lobe
    k.face_on(head, 0.36, 0.28, s=0.78, brows=16, mouth="shark", mouth_z=-0.38, mouth_w=1.15)

    for x, y in ((-0.45, -0.55), (0.45, -0.55), (0, 1.0)):
        tube(body, (x, y, 2.1), (x, y, 0.75), 0.19)
        cyl(socks, (x, y, 0.45), (x, y, 0.85), 0.22)
        sneaker(k, shoes, soles, laces, x, y, 0.9)
    return k.finish()


def ballerina_cappuccina():
    """A ballerina whose head is a cappuccino cup with latte art, arms up in a pose."""
    k = Kit()
    cup, coffee = k.part("Cup", WHITE), k.part("Coffee", rgb(150, 100, 62))
    foam, dress = k.part("Foam", rgb(250, 238, 220)), k.part("Dress", rgb(245, 175, 200))
    tutu, skin = k.part("Tutu", rgb(255, 160, 205)), k.part("Skin", SKIN)
    shoes, ribbon = k.part("Shoes", rgb(255, 130, 180)), k.part("Ribbon", rgb(255, 205, 225))
    blush = k.part("Blush", BLUSH)

    cyl(cup, (0, 0, 4.0), (0, 0, 5.25), 0.62, 0.82)
    torus(cup, (0, 0, 5.25), 0.8, 0.06)
    cyl(coffee, (0, 0, 5.18), (0, 0, 5.27), 0.76)
    ell(foam, (0, 0, 5.28), (0.6, 0.6, 0.06))
    for side in (-1, 1):  # a heart drawn in the foam
        ell(coffee, (side * 0.11, -0.05, 5.33), (0.14, 0.12, 0.03))
    cone(coffee, (0, 0.03, 5.33), (0, -0.25, 5.33), 0.17)
    torus(cup, (0.88, 0, 4.6), 0.26, 0.08, rx=90)
    k.face_on(((0, 0, 4.6), (0.72, 0.72, 100)), 0.24, 0.12, s=0.5, mouth="smile", blush=blush)

    tube(skin, (0, 0, 3.6), (0, 0, 4.05), 0.17)
    shape(dress, [(0, 2.95), (0.5, 3.0), (0.45, 3.4), (0.36, 3.75), (0, 3.8)], (0, 0, 0))
    for i, (r, z) in enumerate(((1.3, 2.88), (1.05, 3.02))):
        cyl(tutu, (0, 0, z), (0, 0, z + 0.14), r, r * 0.75)
        for j in range(14):  # ruffled edge
            a = 2 * math.pi * (j + i * 0.5) / 14
            ell(tutu, (math.cos(a) * r * 0.97, math.sin(a) * r * 0.97, z + 0.04), (0.16, 0.16, 0.08))
    for side in (-1, 1):  # arms curved up over the head
        tube(skin, (side * 0.42, 0, 3.65), (side * 0.85, 0, 4.4), 0.11)
        tube(skin, (side * 0.85, 0, 4.4), (side * 0.55, 0, 5.75), 0.1)
        ell(skin, (side * 0.45, 0, 5.85), 0.13)
    k.legs(skin, [(-0.22, 0), (0.22, 0)], top=2.95, r=0.15, bottom=0.4)
    for side in (-1, 1):
        ell(shoes, (side * 0.22, -0.06, 0.32), (0.17, 0.28, 0.24))
        for z in (0.55, 0.75):
            torus(ribbon, (side * 0.22, 0, z), 0.16, 0.03)
    return k.finish()


def brr_brr_patapim():
    """A big-nosed monkey face on bark-ringed tree-trunk legs, with a crown of leaves."""
    k = Kit()
    body, nose = k.part("Body", rgb(208, 168, 122)), k.part("Nose", rgb(222, 132, 105))
    leaves, dark = k.part("Leaves", rgb(70, 165, 62)), k.part("DarkLeaf", rgb(45, 125, 45))
    wood, bark = k.part("Wood", rgb(115, 82, 52)), k.part("Bark", rgb(85, 60, 38))
    blush = k.part("Blush", BLUSH)

    head = ((0, 0, 3.4), (1.15, 1.0, 1.15))
    ell(body, *head)
    tube(nose, front(head, 0, -0.05, 0.05), (0, -1.85, 3.05), 0.3, 0.4)
    ell(nose, (0, -1.9, 3.08), (0.42, 0.3, 0.38))
    k.face_on(head, 0.38, 0.38, s=0.72, brows=-12, mouth="flat", mouth_z=-0.68, mouth_w=0.9, blush=blush)
    for side in (-1, 1):
        ell(body, (side * 1.15, 0, 3.4), (0.16, 0.36, 0.42))
        tube(wood, (side * 0.9, 0, 3.0), (side * 1.55, -0.2, 2.0), 0.13)
        for a in (-35, 0, 35):
            ell(leaves, (side * 1.6, -0.25, 1.85), (0.12, 0.08, 0.32), ry=a)
    for i in range(8):  # two layers of leaves on top
        a = i * math.pi / 4
        part = leaves if i % 2 == 0 else dark
        ell(part, (math.cos(a) * 0.55, math.sin(a) * 0.55, 4.45), (0.6, 0.32, 0.16), rx=math.sin(a) * 35, ry=-math.cos(a) * 35, rz=math.degrees(a))
    for i in range(5):
        a = i * 2 * math.pi / 5 + 0.3
        ell(dark, (math.cos(a) * 0.25, math.sin(a) * 0.25, 4.72), (0.38, 0.22, 0.14), rx=math.sin(a) * 40, ry=-math.cos(a) * 40, rz=math.degrees(a))
    ell(leaves, (0, 0, 4.85), (0.3, 0.3, 0.2))

    for side in (-1, 1):
        tube(wood, (side * 0.45, 0, 2.6), (side * 0.5, 0, 0.5), 0.3, 0.26)
        for z in (0.95, 1.5, 2.05):
            torus(bark, (side * 0.48, 0, z), 0.28, 0.035)
        for dx, dy in ((-0.4, -0.3), (0.4, -0.3), (0, 0.4), (0, -0.5)):
            tube(bark, (side * 0.5, 0, 0.45), (side * 0.5 + dx, dy, 0.12), 0.14, 0.08)
    return k.finish()


def bombardino_crocodilo():
    """A bomber plane with a crocodile head, a glass cockpit and spinning propellers."""
    k = Kit()
    body, head = k.part("Body", rgb(112, 124, 90)), k.part("Head", rgb(72, 140, 62))
    belly, wings = k.part("Belly", rgb(170, 200, 120)), k.part("Wings", rgb(96, 108, 80))
    stripe, glass = k.part("Stripe", rgb(235, 225, 190)), k.part("Glass", rgb(150, 210, 240), 0.35)
    props, wheels = k.part("Propeller", rgb(60, 60, 70)), k.part("Wheels", rgb(35, 35, 40))
    bombs = k.part("Bombs", rgb(60, 72, 60))

    tube(body, (0, 2.1, 2.2), (0, -0.8, 2.2), 0.85, 0.85)
    ell(glass, (0, 0.3, 3.0), (0.45, 0.8, 0.35))
    ell(head, (0, -1.55, 2.3), (0.82, 0.88, 0.68))
    ell(head, (0, -2.75, 2.1), (0.56, 1.05, 0.3))
    ell(belly, (0, -2.65, 1.92), (0.5, 0.95, 0.16))
    for side in (-1, 1):
        ell(head, (side * 0.18, -3.62, 2.35), (0.08, 0.08, 0.06))  # nostrils
        for i in range(5):
            y = -2.0 - i * 0.33
            cone(k.teeth, (side * 0.46, y, 2.02), (side * 0.48, y, 1.82), 0.065)
        for i in range(3):
            ell(head, (0, -0.9 + i * 0.3, 2.95 - i * 0.02), (0.12, 0.1, 0.08))  # back ridges
        box(wings, (side * 1.95, 0.2, 2.2), (2.9, 1.35, 0.14), rz=side * -6)
        box(stripe, (side * 2.6, 0.2, 2.28), (0.35, 1.36, 0.02), rz=side * -6)
        box(wings, (side * 0.8, 2.05, 2.4), (1.2, 0.6, 0.1))
        cyl(body, (side * 1.6, -0.4, 2.0), (side * 1.6, 0.8, 2.0), 0.3)
        cone(props, (side * 1.6, -0.45, 2.0), (side * 1.6, -0.75, 2.0), 0.16)
        for a in (30, 150):
            box(props, (side * 1.6, -0.5, 2.0), (1.15, 0.05, 0.16), ry=side * a)
        ell(bombs, (side * 1.1, 0.3, 1.75), (0.18, 0.5, 0.18))
        cone(bombs, (side * 1.1, 0.75, 1.75), (side * 1.1, 0.95, 1.75), 0.15)
        tube(body, (side * 0.5, -0.3, 1.6), (side * 0.6, -0.3, 0.5), 0.07)
        cyl(wheels, (side * 0.6 - 0.12, -0.3, 0.35), (side * 0.6 + 0.12, -0.3, 0.35), 0.35)
    box(wings, (0, 2.15, 2.9), (0.1, 0.75, 1.05))
    k.face_on(((0, -1.75, 2.75), (0.6, 0.5, 0.4)), 0.3, 0.12, s=0.5, brows=22, mouth=None)
    return k.finish()


def chimpanzini_bananini():
    """A chimp peeking out of a half-peeled banana, holding the peel open."""
    k = Kit()
    banana, peel = k.part("Banana", rgb(255, 228, 70)), k.part("Peel", rgb(250, 212, 48))
    inner, tip = k.part("Inner", rgb(255, 245, 190)), k.part("Tip", rgb(95, 70, 45))
    fur, face = k.part("Fur", rgb(112, 76, 50)), k.part("Face", rgb(228, 182, 148))
    blush = k.part("Blush", BLUSH)

    tube(banana, (0, 0, 1.1), (0, 0.1, 3.6), 0.95, 0.85)
    cyl(tip, (0, 0, 0.92), (0, 0, 1.2), 0.3)
    for a in (-30, 90, 210):  # three peel flaps curling out, inside showing
        r = math.radians(a)
        for j, (dist, z, tilt) in enumerate(((1.0, 3.4, -25), (1.25, 3.9, -50))):
            c = (math.cos(r) * dist, math.sin(r) * dist, z)
            ell(peel, c, (0.42, 0.12, 0.62 - j * 0.15), rx=tilt, rz=a + 90)
            ell(inner, (c[0] * 0.96, c[1] * 0.96, c[2]), (0.36, 0.08, 0.55 - j * 0.15), rx=tilt, rz=a + 90)
    head = ((0, 0.05, 4.25), (0.82, 0.8, 0.8))
    ell(fur, *head)
    muzzle = (front(head, 0, -0.18, -0.35), (0.58, 0.4, 0.46))
    ell(face, *muzzle)
    for side in (-1, 1):
        ell(face, (side * 0.85, 0.05, 4.4), (0.13, 0.27, 0.29))
        ell(fur, (side * 0.86, 0.06, 4.4), (0.08, 0.3, 0.32))
        tube(fur, (side * 0.85, 0, 2.95), (side * 1.25, -0.3, 3.6), 0.16)  # hands on the peel
        ell(face, (side * 1.28, -0.33, 3.68), 0.2)
        ell(k.pupil, front(muzzle, side * 0.1, 0.02, -0.02), (0.05, 0.03, 0.04))
    k.face_on(head, 0.25, 0.22, s=0.52, brows=-8, mouth="smile", mouth_z=-0.25, mouth_w=0.8, blush=blush)
    k.legs(fur, [(-0.4, 0), (0.4, 0)], top=1.3, r=0.2, foot=face)
    return k.finish()


def lirili_larila():
    """A ribbed cactus with an elephant head (curled trunk, tusks) and strappy sandals."""
    k = Kit()
    cactus, ribs = k.part("Cactus", rgb(72, 155, 72)), k.part("Ribs", rgb(52, 125, 55))
    spikes, flower = k.part("Spikes", rgb(250, 240, 200)), k.part("Flower", rgb(255, 110, 170))
    head, ears = k.part("Head", rgb(152, 152, 165)), k.part("Ears", rgb(185, 160, 175))
    tusks, sandals = k.part("Tusks", rgb(250, 245, 230)), k.part("Sandals", rgb(145, 92, 52))

    tube(cactus, (0, 0, 1.3), (0, 0, 3.5), 1.0)
    for i in range(8):
        a = i * 2 * math.pi / 8
        ell(ribs, (math.cos(a) * 0.93, math.sin(a) * 0.93, 2.4), (0.09, 0.09, 1.25), rz=math.degrees(a))
    for side in (-1, 1):
        tube(cactus, (side * 0.9, 0, 2.5), (side * 1.45, 0, 2.5), 0.28)
        tube(cactus, (side * 1.45, 0, 2.5), (side * 1.45, 0, 3.3), 0.28)
        ell(flower, (side * 1.45, 0, 3.62), (0.2, 0.2, 0.1))
    for i in range(12):
        a = i * 2 * math.pi / 12 + 0.2
        z = 1.7 + (i % 3) * 0.6
        cone(spikes, (math.cos(a) * 0.95, math.sin(a) * 0.95, z), (math.cos(a) * 1.3, math.sin(a) * 1.3, z + 0.1), 0.06)
    face = ((0, -0.15, 4.3), (0.98, 0.88, 0.88))
    ell(head, *face)
    trunk = [(0, -0.92, 4.05), (0, -1.28, 3.45), (0, -1.25, 2.85), (0, -1.45, 2.55), (0, -1.6, 2.75)]
    for i, (a, b) in enumerate(zip(trunk, trunk[1:])):
        tube(head, a, b, 0.3 - i * 0.05, 0.25 - i * 0.05)
    for side in (-1, 1):
        ell(ears, (side * 1.02, 0.1, 4.35), (0.16, 0.75, 0.7), rz=side * 15)
        tube(tusks, (side * 0.28, -0.85, 3.8), (side * 0.45, -1.3, 3.55), 0.07, 0.03)
    k.face_on(face, 0.33, 0.25, s=0.55, mouth=None)
    k.legs(head, [(-0.45, 0), (0.45, 0)], top=1.5, r=0.22, bottom=0.35)
    for side in (-1, 1):
        box(sandals, (side * 0.45, -0.15, 0.08), (0.6, 1.0, 0.16))
        box(sandals, (side * 0.45, -0.3, 0.3), (0.62, 0.14, 0.3))
        box(sandals, (side * 0.45, 0.05, 0.4), (0.62, 0.14, 0.3), rx=-20)
    return k.finish()


def bombombini_gusini():
    """A goose with a jet plane for a body: cockpit, swept wings and a two-color flame."""
    k = Kit()
    body, neck = k.part("Body", rgb(155, 160, 172)), k.part("Neck", rgb(248, 248, 248))
    beak, wings = k.part("Beak", rgb(252, 160, 40)), k.part("Wings", rgb(122, 127, 140))
    glass, flame = k.part("Glass", rgb(120, 190, 240), 0.3), k.part("Flame", rgb(255, 120, 40))
    core, stripe = k.part("Core", rgb(255, 220, 80)), k.part("Stripe", rgb(220, 60, 60))
    blush = k.part("Blush", BLUSH)

    tube(body, (0, 1.9, 1.8), (0, -0.7, 1.8), 0.75)
    cone(body, (0, -0.7, 1.8), (0, -1.75, 1.8), 0.75)
    torus(stripe, (0, 0.5, 1.8), 0.75, 0.05, rx=90)
    ell(glass, (0, -0.95, 2.25), (0.32, 0.55, 0.28))
    cyl(body, (0, 2.0, 1.8), (0, 2.4, 1.8), 0.5, 0.42)
    cone(flame, (0, 2.4, 1.8), (0, 3.15, 1.8), 0.38)
    cone(core, (0, 2.4, 1.8), (0, 2.85, 1.8), 0.22)
    tube(neck, (0, -0.2, 2.3), (0, -0.55, 3.5), 0.28)
    head = ((0, -0.7, 3.85), (0.48, 0.58, 0.45))
    ell(neck, *head)
    ell(beak, (0, -1.3, 3.72), (0.2, 0.42, 0.11))
    ell(beak, (0, -1.25, 3.6), (0.17, 0.36, 0.07))
    ell(k.mouth, (0, -1.1, 3.67), (0.18, 0.2, 0.02))
    k.face_on(head, 0.2, 0.15, s=0.4, brows=25, mouth=None, blush=blush)
    for side in (-1, 1):
        box(wings, (side * 1.5, 0.6, 1.75), (2.6, 1.0, 0.12), rz=side * 28)
        box(stripe, (side * 2.4, 1.02, 1.8), (0.3, 1.0, 0.02), rz=side * 28)
        box(wings, (side * 0.6, 2.05, 1.95), (1.0, 0.5, 0.08), rz=side * 20)
        cyl(body, (side * 0.6, -0.5, 1.45), (side * 0.6, 0.3, 1.45), 0.2)  # air intakes
        cyl(k.pupil, (side * 0.6, -0.52, 1.45), (side * 0.6, -0.48, 1.45), 0.15)
        tube(body, (side * 0.45, -0.2, 1.2), (side * 0.5, -0.2, 0.45), 0.07)
        cyl(k.pupil, (side * 0.5 - 0.12, -0.2, 0.3), (side * 0.5 + 0.12, -0.2, 0.3), 0.3)
    box(wings, (0, 2.05, 2.5), (0.1, 0.7, 0.9))
    return k.finish()


def cappuccino_assassino():
    """A coffee cup ninja: cup sleeve, mask with a knotted headband, and two katanas."""
    k = Kit()
    cup, coffee = k.part("Cup", rgb(242, 242, 237)), k.part("Coffee", rgb(122, 76, 46))
    foam, sleeve = k.part("Foam", rgb(235, 215, 185)), k.part("Sleeve", rgb(170, 120, 80))
    mask, blades = k.part("Mask", rgb(35, 35, 42)), k.part("Blades", rgb(210, 216, 228))
    ninja, wrap = k.part("Ninja", rgb(30, 30, 36)), k.part("Wrap", rgb(200, 40, 50))

    cyl(cup, (0, 0, 1.3), (0, 0, 3.5), 0.85, 1.05)
    torus(cup, (0, 0, 3.5), 1.03, 0.06)
    cyl(coffee, (0, 0, 3.45), (0, 0, 3.55), 0.98)
    for i in range(5):  # foam swirl
        a = i * 1.3
        ell(foam, (math.cos(a) * 0.12 * i, math.sin(a) * 0.12 * i, 3.57), (0.22, 0.22, 0.04))
    cyl(sleeve, (0, 0, 1.6), (0, 0, 2.35), 0.9, 0.99)
    torus(cup, (1.1, 0, 2.5), 0.32, 0.09, rx=90)
    cyl(mask, (0, 0, 2.62), (0, 0, 3.22), 1.0, 1.04)
    ell(mask, (0, 1.0, 3.0), (0.2, 0.15, 0.18))  # knot
    tube(mask, (-0.1, 1.05, 3.0), (-0.5, 1.75, 2.55), 0.08, 0.05)
    tube(mask, (0.1, 1.05, 3.0), (0.55, 1.7, 2.7), 0.08, 0.05)
    k.face_on(((0, 0, 2.95), (1.03, 1.03, 100)), 0.32, 0.0, s=0.52, brows=28, mouth=None)
    ell(k.mouth, front(((0, 0, 2.3), (0.95, 0.95, 100)), 0, 0, -0.02), (0.22, 0.06, 0.05))
    for side in (-1, 1):
        tube(ninja, (side * 0.9, 0, 2.6), (side * 1.4, -0.4, 1.9), 0.13)
        ell(ninja, (side * 1.42, -0.42, 1.85), 0.17)
        cyl(wrap, (side * 1.42, -0.42, 1.55), (side * 1.42, -0.42, 2.15), 0.07)
        for z in (1.65, 1.85, 2.05):
            torus(ninja, (side * 1.42, -0.42, z), 0.075, 0.02)
        cyl(ninja, (side * 1.42, -0.42, 2.15), (side * 1.42, -0.42, 2.2), 0.2)  # guard
        box(blades, (side * 1.42, -0.42, 3.15), (0.05, 0.2, 1.9))
        cone(blades, (side * 1.42, -0.42, 4.1), (side * 1.42, -0.42, 4.35), 0.1)
    k.legs(ninja, [(-0.35, 0), (0.35, 0)], top=1.4, r=0.15, foot=ninja, foot_size=0.8)
    return k.finish()


def trippi_troppi():
    """A shrimp with a curled, segmented shell and a cute cat's head with whiskers."""
    k = Kit()
    shell, plates = k.part("Shell", rgb(255, 142, 110)), k.part("Plates", rgb(255, 195, 165))
    head, white = k.part("Head", rgb(238, 168, 122)), k.part("Muzzle", rgb(255, 238, 220))
    pink, whisker = k.part("Pink", rgb(255, 160, 175)), k.part("Whisker", rgb(120, 80, 60))
    blush = k.part("Blush", BLUSH)

    for i in range(7):  # segments get smaller and curl up toward the tail
        r = 0.85 - i * 0.08
        a = i * 0.32
        y, z = -0.1 + math.sin(a) * 1.6, 1.9 + (1 - math.cos(a)) * 1.6
        ell(shell, (0, y, z), (r, 0.42, r * 0.9), rx=-math.degrees(a))
        ell(plates, (0, y + 0.2 * math.cos(a), z + 0.2 * math.sin(a)), (r * 0.96, 0.1, r * 0.86), rx=-math.degrees(a))
        for side in (-1, 1):
            tube(plates, (side * r * 0.5, y, z - r * 0.7), (side * r * 0.7, y - 0.1, z - r * 1.1), 0.04)
    for side in (-1, 1):
        ell(shell, (side * 0.32, 2.15, 3.55), (0.28, 0.12, 0.55), rx=-60, ry=side * 30)
    face = ((0, -0.85, 2.5), (0.82, 0.78, 0.78))
    ell(head, *face)
    muzzle = (front(face, 0, -0.22, -0.18), (0.36, 0.22, 0.24))
    ell(white, *muzzle)
    ell(pink, front(muzzle, 0, 0.1, -0.02), (0.1, 0.05, 0.07))
    for side in (-1, 1):
        cone(head, (side * 0.45, -0.8, 3.05), (side * 0.6, -0.82, 3.62), 0.26)
        cone(pink, (side * 0.45, -0.95, 3.1), (side * 0.58, -0.96, 3.47), 0.13)
        tube(plates, (side * 0.2, -1.3, 3.0), (side * 0.85, 0.5, 4.3), 0.035)
        for w in (-1, 1):
            start = front(muzzle, side * 0.25, -0.02 + w * 0.06, -0.03)
            tube(whisker, start, (side * 0.95, start[1] - 0.05, start[2] + w * 0.08), 0.015)
    k.face_on(face, 0.28, 0.12, s=0.55, mouth="smile", mouth_z=-0.38, mouth_w=0.55, blush=blush)
    k.legs(head, [(-0.45, -0.6), (0.45, -0.6), (-0.4, 1.0), (0.4, 1.0)], top=1.5, r=0.15)
    for x, y in ((-0.45, -0.6), (0.45, -0.6), (-0.4, 1.0), (0.4, 1.0)):
        ell(white, (x, y - 0.06, 0.12), (0.18, 0.22, 0.1))
    return k.finish()


def boneca_ambalabu():
    """A big-smiling frog head on a treaded tire with a hubcap, standing on human legs."""
    k = Kit()
    tire, rim = k.part("Tire", rgb(42, 42, 48)), k.part("Rim", rgb(185, 185, 195))
    frog, belly = k.part("Frog", rgb(92, 175, 72)), k.part("Belly", rgb(200, 230, 130))
    skin, shoes = k.part("Skin", SKIN), k.part("Shoes", rgb(200, 60, 50))
    blush = k.part("Blush", BLUSH)

    torus(tire, (0, 0, 2.2), 1.05, 0.5)
    for i in range(20):  # tread blocks around the outside
        a = 2 * math.pi * i / 20
        box(tire, (math.cos(a) * 1.52, math.sin(a) * 1.52, 2.2), (0.16, 0.22, 0.75), rz=math.degrees(a))
    cyl(rim, (0, 0, 1.95), (0, 0, 2.45), 0.7)
    for i in range(5):
        a = 2 * math.pi * i / 5
        ell(rim, (math.cos(a) * 0.4, math.sin(a) * 0.4, 2.47), (0.1, 0.1, 0.05))
    head = ((0, 0, 3.25), (1.12, 0.98, 0.78))
    ell(frog, *head)
    ell(belly, front(head, 0, -0.25, -0.25), (0.8, 0.4, 0.38))
    bumps = []
    for side in (-1, 1):
        bump = ((side * 0.45, -0.35, 3.88), (0.42, 0.42, 0.42))
        ell(frog, *bump)
        bumps.append(bump)
        ell(k.pupil, front(head, side * 0.18, 0.05, -0.02), (0.05, 0.03, 0.03))  # nostrils
    for side, bump in zip((-1, 1), bumps):
        ell(k.eye, front(bump, 0, 0.0, -0.08), (0.3, 0.16, 0.3))
        ell(k.pupil, front(bump, 0, -0.02, 0.0), (0.17, 0.06, 0.2))
        ell(k.eye, front(bump, -0.06, 0.05, 0.05), (0.06, 0.02, 0.07))
    for i in range(-4, 5):
        a = i / 4
        ell(k.mouth, front(head, a * 0.75, -0.18 + 0.16 * a * a, -0.01), (0.09, 0.06, 0.07))
    for side in (-1, 1):
        ell(blush, front(head, side * 0.72, -0.05, -0.015), (0.16, 0.05, 0.1), rz=side * turn(head, side * 0.72))
    k.legs(skin, [(-0.45, 0), (0.45, 0)], top=1.8, r=0.2)
    for side in (-1, 1):
        ell(shoes, (side * 0.45, -0.15, 0.2), (0.3, 0.45, 0.2))
    return k.finish()


def tung_tung_tung_sahur():
    """A grumpy wooden log with wood grain and knots, stick limbs, and a taped bat on its shoulder."""
    k = Kit()
    body, grain = k.part("Body", rgb(178, 124, 74)), k.part("Grain", rgb(150, 100, 58))
    bat, tape = k.part("Bat", rgb(216, 162, 98)), k.part("Tape", rgb(40, 40, 46))
    prof = [(0, 1.1), (0.75, 1.12), (0.98, 1.3), (1.05, 2.0), (1.06, 3.2), (1.0, 4.4), (0.95, 5.0),
            (0.82, 5.35), (0.5, 5.52), (0, 5.56)]
    shape(body, prof, (0, 0, 0), sy=0.9)
    ell(grain, (0, 0, 5.53), (0.55, 0.5, 0.04))  # rings on the top cut
    torus(body, (0, 0, 5.56), 0.32, 0.03)
    for z in (2.1, 2.5):
        shape(grain, [(1.07, z - 0.04), (1.1, z), (1.07, z + 0.04)], (0, 0, 0), sy=0.9)
    for a, z0, z1 in ((150, 1.4, 3.6), (215, 1.6, 4.6), (35, 1.5, 3.2), (330, 2.8, 4.9), (95, 1.3, 4.2)):
        r = math.radians(a)
        x, y = math.cos(r) * 1.04, math.sin(r) * 0.94
        box(grain, (x, y, (z0 + z1) / 2), (0.05, 0.05, z1 - z0), rz=a)
    log = ((0, 0, 3.0), (1.05, 0.95, 100))
    ell(grain, front(log, -0.6, 0.0, -0.04), (0.16, 0.06, 0.2))  # knot
    ell(body, front(log, -0.6, 0.0, 0.0), (0.08, 0.05, 0.1))

    for side in (-1, 1):
        tube(body, (side * 0.45, 0, 1.4), (side * 0.48, 0, 0.25), 0.2)
        ell(body, (side * 0.5, -0.18, 0.2), (0.32, 0.45, 0.22))
    tube(body, (-0.95, 0, 3.4), (-1.55, -0.1, 2.0), 0.16)
    ell(body, (-1.58, -0.1, 1.9), 0.24)
    tube(body, (0.95, 0, 3.4), (1.45, -0.55, 2.55), 0.16)
    ell(body, (1.5, -0.6, 2.5), 0.24)
    bat_prof = [(0, -0.25), (0.15, -0.22), (0.17, -0.15), (0.1, -0.08), (0.1, 1.0), (0.18, 1.7),
                (0.28, 2.4), (0.31, 3.0), (0.27, 3.25), (0, 3.3)]
    grip = between((1.5, -0.6, 2.5), (1.25, 0.5, 5.4))
    bat.add(*lathe(bat_prof), grip)
    tape.add(*lathe([(0, 0.05), (0.115, 0.05), (0.115, 0.75), (0, 0.75)]), grip)
    k.face_on(((0, 0, 4.25), (1.0, 0.92, 100)), 0.38, 0.0, s=1.1, brows=20, mouth="flat", mouth_z=-0.7, mouth_w=0.8)
    return k.finish()


CHARACTERS = {f.__name__: f for f in (
    la_vaca_saturno_saturnita, tralalero_tralala, ballerina_cappuccina, brr_brr_patapim, bombardino_crocodilo,
    tung_tung_tung_sahur, chimpanzini_bananini, lirili_larila, bombombini_gusini, cappuccino_assassino,
    trippi_troppi, boneca_ambalabu,
)}
