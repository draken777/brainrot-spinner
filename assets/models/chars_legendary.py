"""Legendary, Mythic and Secret brainrots (see kit.py for the building blocks)."""
import math

from mathutils import Matrix, Vector

from kit import (WHITE, Kit, at, cube, between, box, cone, curve, cyl, dot, ell, lathe, patch, rgb, shape, surface, thin,
                 torus, torus_shape, tube)

SKIN = rgb(235, 190, 155)
FLAT_CONE = [(0, 0), (1, 0), (0, 1)]


def la_vaca_saturno_saturnita():
    """A planet with a cow's face, standing on two legs. Saturn-style bands, cow spots and craters
    with raised rims on the surface, a three-band flat ring with rocks, stars and a tiny moon.
    The cow head has a pink muzzle with nostrils, blush, curved horns, a hair tuft, floppy ears
    and a red collar with a golden bell. Knobbly knees, split hooves and a tufted tail."""
    k = Kit()
    body = k.part("Body", rgb(230, 180, 110))
    bands = k.part("Bands", rgb(222, 168, 100))
    spots = k.part("Spots", rgb(45, 40, 40))
    craters = k.part("Craters", rgb(200, 150, 90))
    rims = k.part("Rims", rgb(240, 200, 140))
    ring = k.part("Ring", rgb(235, 215, 170))
    band = k.part("Band", rgb(190, 160, 110))
    dust = k.part("Dust", rgb(245, 235, 210), 0.25)
    rocks = k.part("Rocks", rgb(150, 140, 135))
    stars = k.part("Stars", rgb(255, 230, 90))
    head = k.part("Head", rgb(245, 245, 245))
    snout = k.part("Snout", rgb(240, 160, 170))
    nostril = k.part("Nostril", rgb(150, 70, 85))
    blush = k.part("Blush", rgb(255, 150, 165))
    horns = k.part("Horns", rgb(240, 225, 180))
    tuft = k.part("Tuft", rgb(120, 80, 50))
    collar = k.part("Collar", rgb(215, 50, 55))
    bell = k.part("Bell", rgb(255, 200, 60))
    legs, hooves = k.part("Legs", rgb(245, 245, 245)), k.part("Hooves", rgb(45, 40, 40))
    c, R = (0, 0.3, 3.1), 1.7

    # Planet with Saturn-style bands.
    ell(body, c, R)
    for dz, w in ((-0.6, 0.1), (0.45, 0.08), (1.05, 0.1)):
        r = math.sqrt(R * R - dz * dz) + 0.004
        ell(bands, (c[0], c[1], c[2] + dz), (r, r, w))

    # Cow spots: blobs of overlapping patches that hug the surface.
    for d in ((1, 0.4, 0.5), (-1, 0.6, -0.2), (0.4, 1, -0.5), (-0.5, 0.9, 0.8), (0.95, 0.7, -0.75), (-0.9, -0.2, 0.75)):
        dv = Vector(d).normalized()
        side = dv.cross(Vector((0, 0, 1))).normalized() if abs(dv.z) < 0.95 else Vector((1, 0, 0))
        up = side.cross(dv)
        for off, s in (((0, 0), (0.52, 0.42)), ((0.28, 0.18), (0.32, 0.3)), ((-0.22, -0.2), (0.3, 0.26))):
            patch(spots, c, R, tuple(dv + side * off[0] * 0.5 + up * off[1] * 0.5), s, depth=0.05, lift=0.01)

    # Craters: a darker floor inside a raised rim.
    for d, s in (((0.3, 0.6, 1.0), 0.3), ((-0.8, 0.5, 0.3), 0.24), ((0.9, 0.7, -0.4), 0.2), ((-0.2, 1, -0.6), 0.27),
                 ((0.75, 0.25, 0.8), 0.17), ((-0.6, -0.4, -0.75), 0.2)):
        point, normal = surface(c, R, d)
        rot = Vector((0, 0, 1)).rotation_difference(normal).to_matrix().to_4x4()
        rims.add(*torus_shape(s, 0.055, 16, 6), Matrix.Translation(point + normal * 0.02) @ rot)
        patch(craters, c, R, d, s * 0.95, depth=0.06)

    # Flat ring system, tilted: inner ring, darker band, a faint dusty outer ring.
    tilt = Matrix.Translation(c) @ Matrix.Rotation(math.radians(18), 4, 'X')
    for p, r0, r1, t in ((ring, 2.15, 2.42, 0.05), (band, 2.48, 2.64, 0.04), (dust, 2.7, 2.8, 0.03)):
        p.add(*lathe([(r0, -t), (r1, -t), (r1, t), (r0, t), (r0, -t)], 48), tilt)
    for a in range(0, 360, 23):  # rocks riding the ring
        t = math.radians(a + 7)
        rr = 2.28 + (a % 3) * 0.17
        rocks.add(*sphere_rock(), tilt @ at(math.cos(t) * rr, math.sin(t) * rr, 0.07, 0.07 + (a % 4) * 0.02,
                                              0.06 + (a % 3) * 0.02, 0.05, rz=a))
    moon_t = math.radians(215)
    moon = tilt @ Vector((math.cos(moon_t) * 2.6, math.sin(moon_t) * 2.6, 0.32))
    ell(rocks, tuple(moon), 0.32)
    for d in ((1, -0.5, 0.6), (-0.4, -1, 0.2), (0.2, -0.6, -0.9)):
        patch(craters, tuple(moon), 0.32, d, 0.08, depth=0.03)
    for a in (40, 160, 300):  # four-point stars
        t = math.radians(a)
        p = tilt @ Vector((math.cos(t) * 2.3, math.sin(t) * 2.3, 0.2))
        for i in range(4):
            r = math.radians(i * 90)
            cone(stars, tuple(p), (p.x + math.cos(r) * 0.24, p.y, p.z + math.sin(r) * 0.24), 0.07)
        dot(stars, tuple(p), 0.1)

    # Cow head.
    hc, hr = (0, -1.35, 3.3), (0.85, 0.6, 0.72)
    ell(head, hc, hr)
    patch(spots, hc, hr, (0.9, -0.3, 0.5), (0.3, 0.24), depth=0.04, lift=0.005)
    sc, sr = (0, -1.85, 2.92), (0.58, 0.32, 0.34)
    ell(snout, sc, sr)
    for side in (-1, 1):
        patch(nostril, sc, sr, (side * 0.4, -1, 0.25), (0.1, 0.07), depth=0.03)
        dot(blush, (side * 0.56, -1.82, 3.18), (0.16, 0.05, 0.09))
    k.face(0, -1.9, 3.5, s=0.75, brows=None, mouth=None, gap=0.3)
    curve(k.mouth, [(-0.24, -2.12, 2.74), (-0.1, -2.16, 2.68), (0.1, -2.16, 2.68), (0.24, -2.12, 2.74)], 0.035)
    for side in (-1, 1):
        ell(spots, (side * 0.98, -1.3, 3.5), (0.38, 0.12, 0.2), rz=side * 22, ry=side * 25)  # floppy ears
        ell(snout, (side * 0.98, -1.37, 3.5), (0.24, 0.05, 0.11), rz=side * 22, ry=side * 25)
        pts = [(side * 0.38, -1.3, 3.85), (side * 0.62, -1.3, 4.05), (side * 0.78, -1.27, 4.3), (side * 0.8, -1.22, 4.55)]
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            thin(horns, a, b, 0.13 - i * 0.03, 0.1 - i * 0.03)
        ell(horns, pts[-1], 0.045)
    for x, z, s in ((0, 4.0, 0.2), (-0.15, 3.95, 0.15), (0.16, 3.96, 0.15), (0.05, 4.1, 0.13)):
        ell(tuft, (x, -1.48, z), (s, s * 0.8, s))
    # Collar with a bell under the muzzle.
    torus(collar, (0, -1.02, 2.72), 0.62, 0.09, rx=72)
    shape(bell, [(0, 2.08), (0.2, 2.08), (0.22, 2.12), (0.17, 2.25), (0.12, 2.42), (0.06, 2.5), (0, 2.52)], (0, -1.7, 0))
    dot(nostril, (0, -1.72, 2.06), 0.06)

    # Tufted tail.
    curve(legs, [(0, 1.95, 2.7), (0.1, 2.3, 2.3), (0.05, 2.5, 1.85)], 0.055)
    for dx, dz in ((0, 0), (0.08, 0.08), (-0.07, 0.06)):
        ell(tuft, (0.05 + dx, 2.52, 1.72 + dz), (0.12, 0.12, 0.18))

    # Legs with knobbly knees, a spot each, and split hooves.
    for side in (-1, 1):
        x = side * 0.6
        tube(legs, (x, 0.3, 1.8), (x, 0.28, 1.05), 0.22, 0.2)
        ell(legs, (x, 0.24, 1.0), 0.25)
        tube(legs, (x, 0.28, 0.95), (x, 0.25, 0.45), 0.19, 0.2)
        patch(spots, (x, 0.29, 1.4), (0.22, 0.22, 0.4), (side, -0.4, 0.2), (0.12, 0.1), depth=0.03)
        cyl(hooves, (x, 0.25, 0), (x, 0.25, 0.42), 0.31, 0.25)
        box(legs, (x, -0.06, 0.2), (0.06, 0.1, 0.42))
    return k.finish()


def sphere_rock():
    """A lumpy low-poly rock (a squashed 5x8 sphere) for ring debris."""
    verts, faces = lathe([(0, -1), (0.8, -0.6), (1, 0.1), (0.7, 0.7), (0, 1)], 8)
    return verts, faces


def fin(p, pts, t, matrix, mirror=False):
    """A flat fin: polygon pts (u, v) in the local XY plane, t thick, fanned from pts[0].
    mirror flips it across X while keeping the faces pointing out."""
    if mirror:
        pts = [(-u, v) for u, v in reversed(pts)]
    n = len(pts)
    verts = [(u, v, -t / 2) for u, v in pts] + [(u, v, t / 2) for u, v in pts]
    faces = [[0, i + 1, i] for i in range(1, n - 1)] + [[n, n + i, n + i + 1] for i in range(1, n - 1)]
    faces += [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    return p.add(verts, faces, matrix)


def tralalero_tralala():
    """A blue shark standing on three legs in sneakers. Smooth torpedo body with a darker back and
    a white belly, swept dorsal and pectoral fins, a two-lobed tail, gill slits, nostrils and a big
    toothy grin with gums. Striped socks; sneakers with toe caps, tongues, lace bows, side stripes
    and heel tabs."""
    k = Kit()
    body = k.part("Body", rgb(70, 130, 200))
    back = k.part("Back", rgb(50, 100, 170))
    belly = k.part("Belly", rgb(240, 245, 250))
    gills = k.part("Gills", rgb(35, 70, 125))
    gums = k.part("Gums", rgb(230, 110, 130))
    legs = k.part("Legs", rgb(70, 130, 200))
    socks = k.part("Socks", rgb(250, 250, 250))
    stripe = k.part("Stripe", rgb(40, 90, 200))
    shoes = k.part("Shoes", WHITE)
    toe = k.part("Toe", rgb(215, 220, 230))
    soles = k.part("Soles", rgb(40, 90, 200))
    laces = k.part("Laces", rgb(200, 205, 215))

    # Torpedo body along Y (snout at -Y), slightly taller than wide.
    prof = [(0, 0), (0.1, 0.08), (0.25, 0.4), (0.45, 0.9), (0.64, 1.4), (0.8, 1.9), (0.9, 2.3), (0.95, 2.7),
            (0.94, 3.1), (0.88, 3.5), (0.75, 3.85), (0.5, 4.1), (0, 4.2)]
    body.add(*lathe(prof, 32), at(0, 2.4, 2.75, 1, 1.05, 1, rx=90))
    ell(body, (0, -1.45, 2.75), (0.8, 0.85, 0.75))  # round, blunt head
    ell(back, (0, 0.45, 3.12), (0.74, 1.9, 0.6))
    ell(belly, (0, -0.5, 2.22), (0.84, 1.85, 0.6))

    # Fins: dorsal, a small second dorsal, pectorals and the two-lobed tail.
    fin(back, [(-0.35, 0), (0.75, 0), (0.62, 0.32), (0.75, 1.15), (0.15, 0.55)], 0.14,
        at(0, -0.1, 3.55) @ at(0, 0, 0, rz=90) @ at(0, 0, 0, rx=90))
    fin(back, [(-0.1, 0), (0.3, 0), (0.3, 0.32)], 0.08, at(0, 1.55, 3.15) @ at(0, 0, 0, rz=90) @ at(0, 0, 0, rx=90))
    tail = at(0, 2.25, 2.85) @ at(0, 0, 0, rz=90) @ at(0, 0, 0, rx=90)
    fin(back, [(-0.25, 0), (0.2, -0.05), (0.95, 1.2), (0.68, 1.12), (0.15, 0.45)], 0.12, tail)
    fin(back, [(-0.25, 0), (0.05, -0.3), (0.5, -0.82), (0.75, -0.78), (0.2, 0.05)], 0.12, tail)
    for side in (-1, 1):
        fin(body, [(0, -0.4), (0.6, 0.0), (1.1, 0.75), (0.85, 0.8), (0.3, 0.45), (0, 0.35)], 0.12,
            at(side * 0.72, -0.5, 2.25, ry=side * 38), mirror=side < 0)
        for i in range(3):  # gill slits
            y = -0.95 + i * 0.2
            curve(gills, [(side * 0.88, y, 3.0), (side * 0.95, y + 0.04, 2.75), (side * 0.9, y, 2.5)], 0.035)

    # Face: eyes with brows, nostrils, a wide grin with gums and two rows of teeth.
    k.face(0, -2.2, 3.02, s=0.75, brows=12, mouth=None, gap=0.3)
    for side in (-1, 1):
        dot(gills, (side * 0.13, -2.28, 2.83), (0.045, 0.02, 0.03))
    ell(gums, (0, -2.08, 2.42), (0.5, 0.14, 0.16))
    ell(k.mouth, (0, -2.13, 2.42), (0.44, 0.12, 0.12))
    for i in range(-3, 4):
        x = i * 0.11
        y = -2.22 + abs(i) * 0.03
        cone(k.teeth, (x, y, 2.55), (x, y - 0.02, 2.43), 0.05)
        if abs(i) < 3:
            cone(k.teeth, (x + 0.05, y + 0.01, 2.3), (x + 0.05, y - 0.01, 2.4), 0.045)

    # Legs with striped socks and detailed sneakers.
    for x, y in ((-0.45, -0.5), (0.45, -0.5), (0, 1.0)):
        tube(legs, (x, y, 2.2), (x, y, 0.85), 0.2, 0.19)
        cyl(socks, (x, y, 0.42), (x, y, 1.0), 0.22, 0.21)
        for z in (0.78, 0.9):
            cyl(stripe, (x, y, z), (x, y, z + 0.06), 0.225)
        sy = y - 0.15
        ell(shoes, (x, sy, 0.3), (0.33, 0.55, 0.25))
        ell(toe, (x, sy - 0.33, 0.24), (0.3, 0.24, 0.17))
        ell(soles, (x, sy, 0.1), (0.37, 0.62, 0.11))
        box(shoes, (x, sy - 0.05, 0.06), (0.7, 1.0, 0.03))
        box(shoes, (x, sy + 0.05, 0.52), (0.24, 0.32, 0.06), rx=-25)  # tongue
        box(stripe, (x, sy + 0.52, 0.38), (0.14, 0.06, 0.2))  # heel tab
        for side in (-1, 1):
            curve(stripe, [(x + side * 0.31, sy - 0.25, 0.22), (x + side * 0.33, sy, 0.3), (x + side * 0.3, sy + 0.3, 0.38)], 0.035)
        for j in range(3):
            yy = sy - 0.28 + j * 0.13
            thin(laces, (x - 0.13, yy, 0.49 - j * 0.015), (x + 0.13, yy, 0.49 - j * 0.015), 0.025)
        for side in (-1, 1):  # bow
            ell(laces, (x + side * 0.09, sy - 0.33, 0.52), (0.08, 0.04, 0.05), rz=side * 20)
    return k.finish()


def ballerina_cappuccina():
    """A ballerina whose head is a cappuccino cup on a saucer. Gold rim, pink band, a coffee drip,
    curls of steam, a latte-art heart and a tiny tiara; eyelashes and blush. A laced, sparkly
    bodice, a three-layer petal tutu with a ribbon bow, one arm arched over her head, and a pose
    en pointe with the other leg raised (passe) in satin pointe shoes with ribbons."""
    k = Kit()
    cup = k.part("Cup", WHITE)
    band = k.part("CupBand", rgb(255, 150, 190))
    gold = k.part("Gold", rgb(255, 205, 70))
    gem = k.part("Gem", rgb(255, 90, 160))
    coffee = k.part("Coffee", rgb(140, 95, 60))
    foam = k.part("Foam", rgb(245, 225, 190))
    steam = k.part("Steam", rgb(255, 255, 255), 0.35)
    dress = k.part("Dress", rgb(240, 160, 195))
    laces = k.part("Laces", rgb(255, 245, 250))
    sequin = k.part("Sequin", rgb(255, 225, 240))
    tutu, frill = k.part("Tutu", rgb(255, 165, 205)), k.part("Frill", rgb(255, 210, 232))
    ribbon = k.part("Ribbon", rgb(230, 90, 150))
    skin = k.part("Skin", SKIN)
    shoes = k.part("Shoes", rgb(255, 185, 200))
    blush = k.part("Blush", rgb(255, 160, 170))

    # Saucer collar and the cup.
    shape(cup, [(0, 3.95), (0.5, 3.95), (0.95, 4.02), (1.08, 4.13), (1.03, 4.16), (0.5, 4.07), (0, 4.07)], (0, 0, 0))
    torus(band, (0, 0, 4.13), 1.04, 0.025)
    shape(cup, [(0, 4.06), (0.42, 4.06), (0.5, 4.14), (0.56, 4.22), (0.7, 4.5), (0.8, 4.9), (0.85, 5.22),
                (0.87, 5.31), (0.81, 5.31), (0.79, 5.22), (0, 5.22)], (0, 0, 0))
    torus(gold, (0, 0, 5.31), 0.84, 0.03)
    torus(band, (0, 0, 4.42), 0.66, 0.06)
    for z in (4.34, 4.5):
        torus(gold, (0, 0, z), 0.66 if z < 4.4 else 0.69, 0.015)
    torus(cup, (0.92, 0, 4.78), 0.27, 0.08, rx=90)  # handle
    torus(gold, (0.92, 0, 4.78), 0.27, 0.025, rx=90, sx=1.0)
    cyl(coffee, (0, 0, 5.2), (0, 0, 5.25), 0.8)
    ell(foam, (0, 0, 5.25), (0.62, 0.62, 0.08))
    for side in (-1, 1):  # latte-art heart
        ell(coffee, (side * 0.1, -0.08, 5.32), (0.12, 0.12, 0.025))
    cone(coffee, (0, -0.17, 5.32), (0, -0.36, 5.31), 0.15)
    curve(coffee, [(0.55, -0.6, 5.3), (0.57, -0.62, 5.1), (0.56, -0.6, 4.95)], 0.035)  # drip
    ell(coffee, (0.56, -0.6, 4.9), (0.06, 0.05, 0.08))
    for x, ph in ((-0.25, 0), (0.2, 1.5)):  # steam curls
        pts = [(x + 0.08 * math.sin(ph + t * 0.9), 0.15 + 0.04 * math.cos(ph + t * 0.9), 5.42 + t * 0.12) for t in range(9)]
        curve(steam, pts, 0.07)
    # Tiara on the front of the foam.
    for x, h in ((-0.2, 0.16), (0, 0.26), (0.2, 0.16)):
        cone(gold, (x, -0.62, 5.27), (x, -0.64, 5.27 + h), 0.05)
        dot(gem, (x, -0.65, 5.3), 0.045)
    curve(gold, [(-0.3, -0.58, 5.27), (0, -0.64, 5.27), (0.3, -0.58, 5.27)], 0.025)

    # Face on the cup.
    k.face(0, -0.77, 4.75, s=0.55, brows=-10, mouth="smile", gap=0.26)
    for side in (-1, 1):
        for j in range(3):  # eyelashes
            x0 = side * (0.3 + j * 0.05)
            thin(k.brow, (x0, -0.79, 4.9 - j * 0.04), (x0 + side * 0.08, -0.8, 4.98 - j * 0.03), 0.012)
        dot(blush, (side * 0.43, -0.7, 4.47), (0.1, 0.03, 0.06))

    # Neck, bodice with laces and sparkles, waist ribbon and bow.
    tube(skin, (0, 0, 3.8), (0, 0, 4.1), 0.15)
    shape(dress, [(0, 2.8), (0.44, 2.82), (0.36, 3.1), (0.4, 3.45), (0.5, 3.72), (0.44, 3.9), (0, 3.93)], (0, 0, 0), sy=0.85)
    pts = [(((i % 2) * 2 - 1) * 0.12, -0.37 - (0.02 if 3.15 < 3.12 + i * 0.12 < 3.6 else 0), 3.12 + i * 0.12) for i in range(6)]
    curve(laces, pts, 0.018)
    for a, z in ((30, 3.55), (150, 3.6), (60, 3.3), (120, 3.35), (90, 3.75), (20, 3.2), (160, 3.25)):
        t = math.radians(a + 180)
        r = 0.42 if z < 3.5 else 0.47
        dot(sequin, (math.cos(t) * r, math.sin(t) * r * 0.85, z), 0.035)
    torus(ribbon, (0, 0, 2.98), 0.4, 0.06, sy=0.85)
    for side in (-1, 1):
        ell(ribbon, (side * 0.13, 0.4, 3.0), (0.14, 0.06, 0.09), ry=side * 20)
        thin(ribbon, (side * 0.04, 0.38, 2.96), (side * 0.12, 0.42, 2.65), 0.03)
    ell(ribbon, (0, 0.39, 2.98), 0.06)

    # Tutu: three rings of petals over a core.
    cyl(tutu, (0, 0, 2.78), (0, 0, 3.0), 0.75, 0.6)
    for layer, (p, r, z, size, off) in enumerate(((frill, 1.08, 2.74, (0.5, 0.24, 0.07), 0),
                                                 (tutu, 0.98, 2.84, (0.5, 0.25, 0.075), 11.25),
                                                 (frill, 0.82, 2.94, (0.42, 0.22, 0.07), 0))):
        for i in range(16):
            a = i * 22.5 + off
            t = math.radians(a)
            ell(p, (math.cos(t) * r, math.sin(t) * r, z), size, ry=-8, rz=a)

    # Arms: the right arched over the head, the left out to the side.
    for pts in (((0.42, 0, 3.75), (1.25, -0.05, 4.35), (1.1, -0.05, 5.4), (0.55, -0.05, 5.95)),
                ((-0.42, 0, 3.75), (-1.0, -0.12, 3.8), (-1.55, -0.2, 4.0))):
        for a, b in zip(pts, pts[1:]):
            tube(skin, a, b, 0.11, 0.1)
        ell(skin, pts[-1], (0.12, 0.09, 0.14))

    # Legs: the right straight en pointe, the left raised with its toe at the right knee.
    hip_r, knee_r, ankle_r = (0.18, 0, 2.85), (0.18, -0.02, 1.62), (0.18, 0, 0.55)
    tube(skin, hip_r, knee_r, 0.17, 0.14)
    tube(skin, knee_r, ankle_r, 0.14, 0.1)
    ell(shoes, (0.18, 0, 0.32), (0.12, 0.14, 0.3))
    cyl(shoes, (0.18, 0, 0.06), (0.18, 0, 0.0), 0.06)
    hip_l, knee_l, foot_l = (-0.18, 0, 2.85), (-0.85, -0.4, 2.15), (0.04, -0.12, 1.7)
    tube(skin, hip_l, knee_l, 0.17, 0.14)
    tube(skin, knee_l, foot_l, 0.14, 0.1)
    d = (Vector(foot_l) - Vector(knee_l)).normalized()
    shoe_c = Vector(foot_l) - d * 0.05
    shoes.add(*lathe([(0, -0.3), (0.12, -0.22), (0.13, 0.0), (0.09, 0.22), (0.05, 0.3), (0, 0.3)]),
              Matrix.Translation(shoe_c) @ between((0, 0, 0), d))
    for x, z0 in ((0.18, 0.5),):  # criss-cross ribbons up the ankle
        pts = [(x + 0.13 * math.cos(math.radians(a)), 0.13 * math.sin(math.radians(a)), z0 + j * 0.09)
               for j, a in enumerate(range(0, 720, 120))]
        curve(shoes, pts, 0.022)
    curve(shoes, [(-0.38, -0.28, 1.98), (-0.25, -0.24, 1.86), (-0.12, -0.2, 1.8)], 0.022)
    return k.finish()


def leaf(p, vein, base, tip, width, roll=0.0):
    """A pointed flat leaf from base to tip with a center vein."""
    base, tip = Vector(base), Vector(tip)
    length = (tip - base).length
    pts = [(0, 0), (0.3 * length, 0.45 * width), (0.75 * length, 0.33 * width), (length, 0),
           (0.75 * length, -0.33 * width), (0.3 * length, -0.45 * width)]
    m = between(base, tip) @ at(0, 0, 0, rz=roll) @ at(0, 0, 0, ry=-90)
    fin(p, pts, 0.035, m)
    thin(vein, tuple(base), tuple(base + (tip - base) * 0.85), 0.022, 0.012, segments=6)


def brr_brr_patapim():
    """A big-nosed monkey face on tree-trunk legs. Fur brow ridge, cheek tufts, a light muzzle,
    a shiny bulbous nose and a toothy grin. Hair of pointed veined leaves, twig arms that branch
    into fingers with leaves, trunk legs with roots, bark ridges, knots and moss, and a cluster
    of spotted mushrooms."""
    k = Kit()
    body = k.part("Body", rgb(205, 165, 120))
    fur = k.part("Fur", rgb(160, 120, 80))
    muzzle = k.part("Muzzle", rgb(240, 205, 165))
    nose = k.part("Nose", rgb(220, 135, 105))
    shine = k.part("Shine", rgb(255, 225, 210))
    leaves = k.part("Leaves", rgb(70, 160, 60))
    sprout = k.part("Sprout", rgb(120, 200, 90))
    vein = k.part("Vein", rgb(45, 110, 40))
    wood = k.part("Wood", rgb(110, 80, 50))
    bark = k.part("Bark", rgb(80, 55, 35))
    moss = k.part("Moss", rgb(95, 150, 60))
    cap = k.part("Mushroom", rgb(220, 60, 50))
    dots = k.part("Dots", rgb(255, 250, 240))
    stem = k.part("Stem", rgb(240, 230, 205))
    hc, hr = (0, 0, 3.4), (1.15, 1.0, 1.15)

    # Head: fur, brow ridge, cheek tufts, muzzle.
    ell(body, hc, hr)
    patch(muzzle, hc, hr, (0, -1, -0.45), (0.8, 0.55), depth=0.07)
    patch(muzzle, hc, hr, (0, -1, 0.35), (0.75, 0.42), depth=0.05)
    ell(fur, (0, -0.72, 4.12), (0.85, 0.3, 0.16), rx=-12)
    for side in (-1, 1):
        for j, (dz, a) in enumerate(((0.1, 10), (-0.15, -5), (-0.4, -20))):
            base = Vector((side * 1.02, -0.35, 3.2 + dz))
            cone(fur, tuple(base), tuple(base + Vector((side * 0.32, -0.08, a / 100))), 0.13)
        ell(body, (side * 1.15, 0, 3.4), (0.15, 0.36, 0.42))  # ears
        ell(nose, (side * 1.21, -0.03, 3.4), (0.08, 0.23, 0.27))
    # Nose: a big bulb with nostrils and a shine.
    tube(nose, (0, -0.88, 3.3), (0, -1.55, 3.1), 0.3, 0.36)
    ell(nose, (0, -1.7, 3.02), (0.44, 0.4, 0.38))
    for side in (-1, 1):
        ell(bark, (side * 0.15, -1.92, 2.8), (0.09, 0.07, 0.06), rz=side * 25)
    dot(shine, (0.14, -1.98, 3.2), (0.1, 0.05, 0.08))
    k.face(0, -0.92, 3.8, s=0.75, brows=-12, mouth=None, gap=0.38)
    ell(k.mouth, (0, -0.8, 2.72), (0.45, 0.14, 0.17))
    box(k.teeth, (0, -0.9, 2.82), (0.55, 0.06, 0.1))

    # Leafy hair: an outer ring and an upright inner tuft.
    for i in range(11):
        a = math.radians(i * 360 / 11 + 8)
        base = (math.cos(a) * 0.5, math.sin(a) * 0.45, 4.35)
        tip = (math.cos(a) * 1.35, math.sin(a) * 1.2, 4.75 + 0.1 * (i % 2))
        leaf(leaves, vein, base, tip, 0.5, roll=i * 17)
    for i in range(6):
        a = math.radians(i * 60 + 30)
        leaf(sprout, vein, (math.cos(a) * 0.2, math.sin(a) * 0.2, 4.45),
             (math.cos(a) * 0.6, math.sin(a) * 0.55, 5.35), 0.36, roll=i * 30)
    ell(leaves, (0, 0, 4.48), (0.6, 0.55, 0.2))

    # Twig arms branching into fingers, with leaves.
    for side in (-1, 1):
        sh, el, hand = (side * 0.95, 0, 3.0), (side * 1.45, -0.15, 2.45), (side * 1.72, -0.35, 2.0)
        tube(wood, sh, el, 0.14, 0.12)
        tube(wood, el, hand, 0.12, 0.1)
        for f in ((0.25, -0.15, -0.25), (0.05, -0.3, -0.3), (0.3, 0.05, -0.15)):
            tip = (hand[0] + side * f[0], hand[1] + f[1], hand[2] + f[2])
            thin(wood, hand, tip, 0.06, 0.035)
        thin(wood, (side * 1.3, -0.1, 2.6), (side * 1.62, -0.2, 2.9), 0.05, 0.03)
        leaf(sprout, vein, (side * 1.62, -0.2, 2.9), (side * 1.95, -0.3, 3.15), 0.3, roll=40)
        leaf(leaves, vein, (side * 1.4, -0.12, 2.5), (side * 1.55, 0.25, 2.75), 0.26, roll=-30)

    # Trunk legs: flared bottoms, roots, bark ridges, knots and moss.
    for side in (-1, 1):
        x = side * 0.48
        shape(wood, [(0, 0.3), (0.42, 0.3), (0.34, 0.6), (0.29, 1.1), (0.28, 2.0), (0.3, 2.7), (0, 2.75)], (x, 0, 0))
        for j, a in enumerate(range(0, 360, 72)):
            t = math.radians(a + side * 20)
            d = Vector((math.cos(t), math.sin(t), 0))
            p0 = Vector((x, 0, 0.45)) + d * 0.25
            curve(wood, [tuple(p0), tuple(p0 + d * 0.3 + Vector((0, 0, -0.2))), tuple(p0 + d * 0.55 + Vector((0, 0, -0.38)))],
                  0.1 - 0.01 * (j % 2))
        for j, a in enumerate((15, 80, 150, 215, 285, 340)):
            t = math.radians(a)
            r = 0.3
            z1, z2 = 0.75 + (j % 3) * 0.15, 2.3 - (j % 2) * 0.35
            curve(bark, [(x + math.cos(t) * r, math.sin(t) * r, z1), (x + math.cos(t + 0.1) * r, math.sin(t + 0.1) * r, (z1 + z2) / 2),
                         (x + math.cos(t) * r, math.sin(t) * r, z2)], 0.035)
        kc = Vector((x + side * 0.24, -0.17, 1.7))
        bark.add(*torus_shape(0.09, 0.03, 10, 6), Matrix.Translation(kc) @ between((0, 0, 0), (side * 0.8, -0.6, 0)))
        patch(moss, (x, 0, 1.0), (0.3, 0.3, 0.9), (side * 0.3, 1, -0.2), (0.2, 0.3), depth=0.05)
        patch(moss, (x, 0, 2.2), (0.3, 0.3, 0.9), (-side * 0.5, 0.8, 0.1), (0.16, 0.2), depth=0.05)

    # Mushrooms growing on the left leg.
    for (mx, my, mz), s in (((-0.82, -0.08, 1.2), 1.0), ((-0.8, 0.12, 1.42), 0.7), ((-0.76, -0.22, 0.95), 0.6)):
        thin(stem, (mx + 0.05, my, mz - 0.05), (mx - 0.1 * s, my, mz + 0.14 * s), 0.05 * s)
        top = (mx - 0.12 * s, my, mz + 0.2 * s)
        ell(cap, top, (0.19 * s, 0.19 * s, 0.1 * s))
        for dx, dy in ((-0.06, -0.08), (0.07, 0.04), (-0.02, 0.1)):
            dot(dots, (top[0] + dx * s, top[1] + dy * s, top[2] + 0.07 * s), 0.03 * s)
    return k.finish()


def bombardino_crocodilo():
    """A bomber plane with a crocodile head. Tapered fuselage with panel lines and rivets, a lighter
    belly, a framed glass cockpit, open croc jaws with two rows of teeth, nostril bumps, eye bumps
    and head scales. Swept wings with roundels, engine nacelles with three-blade propellers and
    exhausts, bombs on pylons, a tail fin and stabilizers, a scale ridge, and wheels with tires."""
    k = Kit()
    body = k.part("Body", rgb(110, 120, 90))
    belly = k.part("Belly", rgb(150, 160, 125))
    panel = k.part("Panel", rgb(80, 88, 65))
    rivets = k.part("Rivets", rgb(170, 175, 160))
    head = k.part("Head", rgb(70, 130, 60))
    scales = k.part("Scales", rgb(50, 105, 45))
    wings = k.part("Wings", rgb(95, 105, 80))
    props = k.part("Propeller", rgb(55, 55, 65))
    wheels = k.part("Wheels", rgb(35, 35, 40))
    hub = k.part("Hub", rgb(190, 190, 195))
    bombs = k.part("Bombs", rgb(60, 70, 60))
    glass = k.part("Glass", rgb(150, 210, 240))
    roundel, mark = k.part("Roundel", rgb(240, 240, 235)), k.part("Mark", rgb(200, 50, 45))
    fz = 2.2

    # Fuselage, belly, panel lines with rivets, cockpit.
    body.add(*lathe([(0, 0), (0.22, 0.05), (0.42, 0.6), (0.68, 1.5), (0.84, 2.4), (0.86, 3.1), (0.83, 3.6), (0, 3.62)], 24),
             at(0, 2.7, fz, rx=90))
    ell(belly, (0, 0.6, fz - 0.42), (0.62, 1.8, 0.38))
    for y, r in ((-0.55, 0.86), (0.35, 0.86), (1.25, 0.8)):
        torus(panel, (0, y, fz), r, 0.02, rx=90)
        for i in range(10):
            t = math.radians(i * 36 + 18)
            dot(rivets, (math.cos(t) * (r + 0.01), y + 0.07, fz + math.sin(t) * (r + 0.01)), 0.025)
    ell(glass, (0, -0.25, 2.98), (0.42, 0.72, 0.33))
    for y in (-0.6, -0.25, 0.1):
        pts = [(math.cos(math.radians(a)) * 0.43, y, 2.98 + math.sin(math.radians(a)) * 0.33 * math.sqrt(max(0.0, 1 - (y + 0.25) ** 2 / 0.52)))
               for a in range(0, 181, 30)]
        curve(panel, pts, 0.025)
    thin(panel, (0, -0.95, 3.05), (0, 0.45, 3.08), 0.03)

    # Croc head: skull, upper and lower jaw, mouth, teeth, nostrils, eye bumps, scales.
    ell(head, (0, -1.55, 2.25), (0.82, 0.85, 0.66))
    ell(head, (0, -2.75, 2.2), (0.52, 1.05, 0.22))
    ell(head, (0, -2.55, 1.86), (0.46, 0.95, 0.15))
    ell(k.mouth, (0, -2.5, 2.01), (0.43, 0.95, 0.07))
    for side in (-1, 1):
        for i in range(6):
            y = -1.95 - i * 0.28
            x = side * (0.43 - i * 0.035)
            cone(k.teeth, (x, y, 2.06), (x, y, 1.92), 0.055)
            if i < 5:
                cone(k.teeth, (x * 0.95, y - 0.14, 1.95), (x * 0.95, y - 0.14, 2.05), 0.045)
        ell(head, (side * 0.16, -3.62, 2.36), 0.11)
        dot(scales, (side * 0.16, -3.66, 2.45), (0.05, 0.04, 0.03))
        ell(head, (side * 0.32, -1.75, 2.85), (0.26, 0.3, 0.26))
        for j in range(4):
            dot(scales, (side * 0.18, -2.1 - j * 0.32, 2.4), (0.08, 0.1, 0.05))
        for j in range(3):
            dot(scales, (side * 0.62, -1.4 - j * 0.25, 2.4), 0.09)
    k.face(0, -2.0, 2.95, s=0.55, brows=22, mouth=None, gap=0.32)

    # Swept wings with roundels and aileron lines.
    for side in (-1, 1):
        fin(wings, [(0.6, -0.5), (3.4, 0.05), (3.55, 0.3), (3.4, 0.55), (0.6, 1.0)], 0.14, at(0, 0, fz - 0.05),
            mirror=side < 0)
        cyl(roundel, (side * 2.6, 0.27, fz + 0.02), (side * 2.6, 0.27, fz + 0.05), 0.34)
        cyl(mark, (side * 2.6, 0.27, fz + 0.04), (side * 2.6, 0.27, fz + 0.07), 0.17)
        thin(panel, (side * 1.6, 0.82, fz + 0.03), (side * 3.2, 0.52, fz + 0.03), 0.02)

        # Engine nacelle, red cowling, spinner, three-blade propeller, exhausts.
        ex, ez = side * 1.65, fz - 0.15
        body.add(*lathe([(0, 0), (0.18, 0.05), (0.28, 0.5), (0.32, 1.1), (0.33, 1.45), (0.3, 1.55), (0, 1.56)]),
                 at(ex, 1.0, ez, rx=90))
        torus(mark, (ex, -0.5, ez), 0.31, 0.05, rx=90)
        cone(props, (ex, -0.55, ez), (ex, -0.85, ez), 0.14)
        for a in (90, 210, 330):
            t = math.radians(a)
            box(props, (ex + math.cos(t) * 0.33, -0.62, ez + math.sin(t) * 0.33), (0.13, 0.04, 0.56), ry=90 - a)
        for dz in (-0.12, 0.12):
            cyl(panel, (ex + side * 0.3, 0.1, ez + dz), (ex + side * 0.42, 0.25, ez + dz), 0.05)

        # Bomb on a pylon.
        bx = side * 1.05
        box(panel, (bx, 0.35, 1.88), (0.08, 0.5, 0.2))
        bombs.add(*lathe([(0, 0), (0.08, 0.05), (0.18, 0.3), (0.2, 0.7), (0.16, 1.0), (0.08, 1.12), (0, 1.14)]),
                  at(bx, 0.95, 1.6, rx=90))
        torus(mark, (bx, 0.1, 1.6), 0.19, 0.03, rx=90)
        for a in (45, 135, 225, 315):
            t = math.radians(a)
            box(bombs, (bx + math.cos(t) * 0.14, 0.9, 1.6 + math.sin(t) * 0.14), (0.02, 0.24, 0.18), ry=90 - a)

        # Landing gear: strut, tire, hub.
        tube(panel, (side * 0.5, -0.3, 1.7), (side * 0.6, -0.3, 0.45), 0.06)
        torus(wheels, (side * 0.6, -0.3, 0.33), 0.22, 0.11, ry=90)
        cyl(hub, (side * 0.6 - 0.1, -0.3, 0.33), (side * 0.6 + 0.1, -0.3, 0.33), 0.14)

        # Horizontal stabilizers.
        fin(wings, [(0.15, 1.9), (1.3, 2.25), (1.35, 2.5), (0.15, 2.6)], 0.1, at(0, 0, fz + 0.1), mirror=side < 0)

    # Tail fin with a red stripe, and the croc's scale ridge down the back.
    fin(wings, [(0, 0), (0.8, 0), (0.98, 0.98), (0.62, 1.02), (0.08, 0.25)], 0.12,
        at(0, 1.85, 2.75) @ at(0, 0, 0, rz=90) @ at(0, 0, 0, rx=90))
    for side in (-1, 1):
        box(mark, (side * 0.065, 2.45, 3.35), (0.02, 0.35, 0.16))
    for i in range(8):
        y = 0.55 + i * 0.17
        cone(scales, (0, y, 2.98 - i * 0.03), (0, y + 0.07, 3.2 - i * 0.04), 0.085)
    return k.finish()


def tung_tung_tung_sahur():
    """A grumpy wooden log with big eyes, stick arms and legs, holding a bat over its shoulder.
    Cut end-grain top with growth rings, bark ridges, knots, a little sprout, a rope belt,
    heavy grumpy eyelids and a taped bat."""
    k = Kit()
    body = k.part("Body", rgb(176, 122, 72))
    bark = k.part("Bark", rgb(122, 80, 45))
    grain = k.part("Grain", rgb(228, 185, 125))
    rings = k.part("Rings", rgb(160, 108, 60))
    rope = k.part("Rope", rgb(210, 175, 115))
    leaf = k.part("Leaf", rgb(105, 180, 70))
    bat = k.part("Bat", rgb(214, 160, 96))
    grip = k.part("Grip", rgb(60, 45, 40))
    sy = 0.9  # the log is a little flatter front to back

    # Log body with a flat, sawn top.
    prof = [(0, 1.1), (0.72, 1.11), (0.97, 1.28), (1.05, 1.9), (1.08, 2.7), (1.06, 3.5), (1.02, 4.4),
            (1.0, 5.0), (0.98, 5.22), (0.92, 5.3), (0, 5.3)]
    shape(body, prof, (0, 0, 0), sy=sy)

    # End grain: a lighter disc with growth rings, a heart and a few cracks.
    shape(grain, [(0, 5.29), (0.9, 5.29), (0.9, 5.33), (0, 5.34)], (0, 0, 0), sy=sy)
    for r in (0.72, 0.5, 0.28):
        torus(rings, (0.03, 0.02, 5.34), r, 0.025, sx=1.0, sy=sy)
    ell(rings, (0.03, 0.02, 5.34), (0.08, 0.07, 0.03))
    for a in (25, 140, 250):
        t = math.radians(a)
        box(rings, (math.cos(t) * 0.42, math.sin(t) * 0.38 * sy, 5.345), (0.42, 0.03, 0.02), rz=a)

    # Bark ridges on the sides and back (the front stays clear for the face).
    for i, a in enumerate((-30, 5, 35, 62, 90, 118, 145, 175, 210)):
        t = math.radians(a)
        z1, z2 = 1.45 + (i % 3) * 0.25, 4.6 - (i % 2) * 0.55
        p1 = (math.cos(t) * 1.04, math.sin(t) * 1.04 * sy, z1)
        p2 = (math.cos(t) * 1.02, math.sin(t) * 1.02 * sy, z2)
        thin(bark, p1, p2, 0.065, 0.05)
    for x in (-0.55, 0.15, 0.6):  # short ridges low on the front, below the belt
        y = -math.sqrt(max(0.0, 1.05 ** 2 - x * x)) * sy
        thin(bark, (x, y, 1.4), (x * 1.02, y, 1.95), 0.05, 0.04)

    # Knots: a flat dark ring with a lighter middle, sunk into the sides and back.
    for c, n in (((1.0, 0.05, 3.7), (1, 0, 0)), ((-1.0, 0.1, 4.45), (-1, 0, 0)), ((0.3, 0.88 * sy, 3.2), (0.3, 1, 0))):
        rot = between((0, 0, 0), Vector(n).normalized())
        bark.add(*torus_shape(0.15, 0.04, 12, 6), Matrix.Translation(c) @ rot @ Matrix.Diagonal((1, 1.35, 0.6, 1)))
        grain.add(*lathe([(0, -0.02), (0.11, -0.02), (0.1, 0.03), (0, 0.04)], 12),
                  Matrix.Translation(c) @ rot @ Matrix.Diagonal((1, 1.35, 1, 1)))

    # A little sprout on top.
    tube(bark, (0.35, 0.1, 5.32), (0.5, 0.15, 5.8), 0.05, 0.035)
    ell(leaf, (0.75, 0.1, 5.85), (0.25, 0.11, 0.04), ry=-20, rz=-10)
    ell(leaf, (0.38, 0.25, 5.95), (0.2, 0.09, 0.035), ry=35, rz=50)

    # Rope belt with a knot and two loose ends.
    for z in (2.28, 2.44):
        torus(rope, (0, 0, z), 1.09, 0.07, sy=sy)
    ell(rope, (-0.55, -0.88, 2.36), (0.16, 0.12, 0.14))
    thin(rope, (-0.55, -0.93, 2.3), (-0.68, -1.0, 1.85), 0.055)
    thin(rope, (-0.52, -0.93, 2.3), (-0.42, -1.0, 1.9), 0.055)

    # Legs and chunky stump feet with toes.
    for side in (-1, 1):
        tube(body, (side * 0.45, 0, 1.4), (side * 0.48, -0.02, 0.32), 0.21)
        ell(body, (side * 0.5, -0.2, 0.22), (0.35, 0.5, 0.24))
        for dx in (-0.16, 0.0, 0.16):
            ell(body, (side * 0.5 + dx, -0.62, 0.18), (0.11, 0.11, 0.11))

    # Left arm: bent, hanging, mitten hand.
    shoulder, elbow, hand = (-0.95, 0, 3.45), (-1.38, -0.05, 2.8), (-1.5, -0.25, 2.12)
    tube(body, shoulder, elbow, 0.17, 0.15)
    tube(body, elbow, hand, 0.15, 0.14)
    ell(body, hand, (0.25, 0.22, 0.27))
    ell(body, (-1.33, -0.38, 2.2), (0.09, 0.09, 0.12))  # thumb

    # Right arm: bent, gripping the bat.
    shoulder, elbow, hand = (0.95, 0, 3.45), (1.45, -0.12, 2.95), (1.5, -0.6, 2.5)
    tube(body, shoulder, elbow, 0.17, 0.15)
    tube(body, elbow, hand, 0.15, 0.14)
    ell(body, hand, 0.26)

    # Bat with a knob, grip tape, and a darker ring where the barrel starts.
    a, b = (1.5, -0.6, 2.5), (1.25, 0.5, 5.4)
    m = between(a, b)
    bat_prof = [(0, -0.32), (0.16, -0.3), (0.19, -0.24), (0.17, -0.17), (0.1, -0.12), (0.1, 1.0), (0.18, 1.7),
                (0.28, 2.4), (0.31, 3.0), (0.3, 3.2), (0.25, 3.32), (0, 3.36)]
    bat.add(*lathe(bat_prof), m)
    for t in (0.05, 0.25, 0.45, 0.65, 0.85):
        grip.add(*lathe([(0, t), (0.113, t), (0.113, t + 0.13), (0, t + 0.13)]), m)
    grip.add(*lathe([(0, 1.62), (0.183, 1.62), (0.19, 1.72), (0, 1.72)]), m)
    axis = (Vector(b) - Vector(a)).normalized()
    for i in range(3):  # fingers wrapped around the handle
        c = Vector(a) + axis * (0.12 + i * 0.12) + Vector((-0.06, -0.14, 0))
        ell(body, tuple(c), (0.1, 0.09, 0.08))

    # Grumpy face: angry brows, heavy eyelids, highlights, a nub nose and a frown.
    s, x, y, z, g = 1.2, 0.0, -0.9, 4.25, 0.4
    k.face(x, y, z, s=s, brows=None, mouth="frown", gap=g)
    for side in (-1, 1):
        ex = x + side * g
        ell(body, (ex, y + 0.06 * s, z + 0.2 * s), (0.31 * s, 0.17 * s, 0.17 * s), ry=-side * 18)  # eyelid
        box(k.brow, (ex, y - 0.06 * s, z + 0.42 * s), (0.52 * s, 0.14 * s, 0.13 * s), ry=-side * 24)
    ell(body, (0, y - 0.05, 3.82), (0.17, 0.13, 0.15))  # nose
    return k.finish()


def strip(p, pts, widths, thickness, outward, offset):
    """A thin curved band through pts (3D), width per point. The band's flat side faces roughly
    along `outward`; it is pushed `offset` along its normal (+ outside, - inside)."""
    pts = [Vector(q) for q in pts]
    verts, rows = [], []
    for i, q in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        side = t.cross(Vector(outward)).normalized()
        n = side.cross(t).normalized()
        if n.dot(Vector(outward)) < 0:
            n = -n
        c = q + n * offset
        w = widths[i] / 2
        row = []
        for s in (-1, 1):
            for h in (-1, 1):
                row.append(len(verts))
                verts.append(tuple(c + side * s * w + n * h * thickness / 2))
        rows.append(row)  # 0: left-in, 1: left-out, 2: right-in, 3: right-out
    faces = []
    for a, b in zip(rows, rows[1:]):
        faces += [[a[1], a[3], b[3], b[1]], [a[0], b[0], b[2], a[2]], [a[0], a[1], b[1], b[0]], [a[2], b[2], b[3], a[3]]]
    faces += [[rows[0][0], rows[0][2], rows[0][3], rows[0][1]], [rows[-1][0], rows[-1][1], rows[-1][3], rows[-1][2]]]
    return p.add(verts, faces)


def chimpanzini_bananini():
    """A chimp peeking out of a half-peeled banana. Ribbed banana with ripe speckles and a stem,
    four peel strips curling out and down (yellow outside, cream inside), a chimp torso, a
    heart-shaped face mask, a fur brow ridge, a hair tuft, big ears, nostrils and a toothy smile.
    Hands grip the front peels; feet have toes."""
    k = Kit()
    banana = k.part("Banana", rgb(255, 225, 60))
    peel = k.part("Peel", rgb(250, 212, 45))
    inner = k.part("Inside", rgb(255, 245, 190))
    speck = k.part("Speckles", rgb(140, 100, 40))
    stem = k.part("Stem", rgb(95, 70, 40))
    fur, face = k.part("Fur", rgb(110, 75, 50)), k.part("Face", rgb(225, 180, 145))

    # Banana body: a ten-sided tube (ribbed look), ridges, speckles, the stem at the bottom.
    banana.add(*lathe([(0, 0.2), (0.45, 0.28), (0.8, 0.6), (0.95, 1.2), (0.96, 2.4), (0.92, 3.3), (0.9, 3.6), (0, 3.6)], 10),
               at(0, 0, 0))
    ell(inner, (0, 0, 3.6), (0.86, 0.86, 0.12))
    for i in range(5):
        a = math.radians(i * 72 + 18)
        curve(peel, [(math.cos(a) * 0.93, math.sin(a) * 0.93, 0.8), (math.cos(a) * 0.98, math.sin(a) * 0.98, 2.0),
                     (math.cos(a) * 0.93, math.sin(a) * 0.93, 3.3)], 0.045)
    for a, z in ((200, 1.6), (250, 2.2), (300, 1.9), (60, 2.6), (120, 1.7), (20, 3.0), (160, 2.9), (330, 2.7),
                 (100, 1.1), (280, 1.2), (220, 2.9)):
        t = math.radians(a)
        patch(speck, (0, 0, 2.2), (0.95, 0.95, 2.1), (math.cos(t), math.sin(t), (z - 2.2) / 2.2), 0.06 + (a % 3) * 0.015,
              depth=0.03)
    cyl(stem, (0, 0, 0.32), (0, 0, 0.12), 0.2, 0.14)

    # Four peel strips curling out and down; yellow outside, cream inside.
    profile = [(0.9, 3.5), (1.02, 3.85), (1.27, 3.98), (1.48, 3.8), (1.6, 3.4), (1.66, 2.95)]
    widths = [0.95, 0.85, 0.75, 0.62, 0.48, 0.3]
    for a in (45, 135, 225, 315):
        t = math.radians(a)
        d = Vector((math.cos(t), math.sin(t), 0))
        pts = [tuple(d * r + Vector((0, 0, z))) for r, z in profile]
        strip(peel, pts, widths, 0.05, tuple(d + Vector((0, 0, 0.6))), 0.03)
        strip(inner, pts, [w * 0.9 for w in widths], 0.03, tuple(d + Vector((0, 0, 0.6))), -0.02)
        tip = Vector(pts[-1])
        ell(stem, tuple(tip + Vector((0, 0, -0.04))), (0.1, 0.1, 0.06))

    # The chimp: torso, head, face mask, brow, tuft, ears.
    ell(fur, (0, 0.05, 3.65), (0.72, 0.62, 0.55))
    ell(face, (0, -0.42, 3.62), (0.42, 0.25, 0.38))
    ell(fur, (0, 0.05, 4.4), (0.8, 0.75, 0.78))
    for side in (-1, 1):
        ell(face, (side * 0.23, -0.5, 4.5), (0.3, 0.28, 0.3))
        ell(fur, (side * 0.82, 0.05, 4.42), (0.14, 0.3, 0.32))
        ell(face, (side * 0.86, 0.02, 4.42), (0.08, 0.2, 0.22))
    ell(face, (0, -0.55, 4.15), (0.48, 0.34, 0.32))
    ell(fur, (0, -0.6, 4.75), (0.56, 0.18, 0.1))
    for x, lean in ((-0.12, -15), (0, 0), (0.12, 15)):
        cone(fur, (x, -0.05, 5.05), (x + lean / 100, -0.1, 5.45 - abs(lean) / 100), 0.1)
    k.face(0, -0.77, 4.5, s=0.5, brows=None, mouth=None, gap=0.23)
    for side in (-1, 1):
        ell(stem, (side * 0.08, -0.86, 4.22), (0.045, 0.03, 0.035))
    ell(k.mouth, (0, -0.86, 4.0), (0.26, 0.06, 0.1))
    box(k.teeth, (0, -0.9, 4.05), (0.32, 0.04, 0.06))

    # Arms gripping the front peels, with fingers.
    for side in (-1, 1):
        sh, el = (side * 0.65, 0, 3.8), (side * 1.15, -0.35, 3.6)
        hand = (side * 0.92, -0.95, 3.98)
        tube(fur, sh, el, 0.17, 0.15)
        tube(fur, el, hand, 0.15, 0.13)
        ell(fur, hand, 0.18)
        for j in range(3):
            fx = hand[0] - side * (0.06 - j * 0.07)
            thin(fur, (fx, hand[1] - 0.08, hand[2] + 0.08), (fx, hand[1] - 0.15, hand[2] - 0.08), 0.05)

    # Legs and feet with toes.
    for side in (-1, 1):
        x = side * 0.42
        tube(fur, (x, 0, 1.0), (x, -0.05, 0.3), 0.2, 0.18)
        ell(fur, (x, -0.2, 0.18), (0.25, 0.38, 0.17))
        for dx in (-0.12, 0, 0.12):
            ell(face, (x + dx, -0.52, 0.12), (0.07, 0.08, 0.06))
    return k.finish()


def ribbed(p, x, y, profile, radius, ribs, depth, segments=48):
    """A cactus body: (scale, z) profile spun around a vertical axis at (x, y), with `ribs`
    rounded ribs (radius varies with the angle). Scale 0 at either end becomes a pole."""
    verts, faces, rows = [], [], []
    for s, z in profile:
        if s == 0:
            rows.append([len(verts)])
            verts.append((x, y, z))
            continue
        row = []
        for i in range(segments):
            a = 2 * math.pi * i / segments
            r = radius * s * (1 + depth * math.cos(ribs * a))
            row.append(len(verts))
            verts.append((x + math.cos(a) * r, y + math.sin(a) * r, z))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        n = segments
        if len(a) == 1:
            faces += [[a[0], b[(i + 1) % n], b[i]] for i in range(n)]
        elif len(b) == 1:
            faces += [[a[i], a[(i + 1) % n], b[0]] for i in range(n)]
        else:
            faces += [[a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]] for i in range(n)]
    return p.add(verts, faces)


def lirili_larila():
    """A ribbed saguaro cactus with an elephant head, wearing sandals. White areoles with spike
    clusters along the ribs, arms bending up with a flower bud, big lobed ears with pink insides,
    little tusks, a curling trunk with wrinkle rings and nostrils, forehead wrinkles, a layered
    flower on the head, thick legs with toenails and crossed-strap sandals with buckles."""
    k = Kit()
    cactus, spikes = k.part("Cactus", rgb(70, 150, 70)), k.part("Spikes", rgb(250, 240, 200))
    ribs = k.part("Ribs", rgb(50, 120, 55))
    areole = k.part("Areole", rgb(255, 255, 250))
    head = k.part("Head", rgb(150, 150, 160))
    wrinkles = k.part("Wrinkles", rgb(120, 120, 130))
    ears, inner = k.part("Ears", rgb(175, 170, 180)), k.part("Inner", rgb(240, 160, 180))
    tusks = k.part("Tusks", rgb(250, 245, 225))
    flower, middle = k.part("Flower", rgb(255, 120, 170)), k.part("Middle", rgb(255, 215, 80))
    petal = k.part("Petal", rgb(255, 175, 205))
    leafp = k.part("Leaf", rgb(110, 190, 80))
    sandals, buckle = k.part("Sandals", rgb(140, 90, 50)), k.part("Buckle", rgb(230, 190, 70))

    # Ribbed body and its areoles (white tufts with three spikes each).
    ribbed(cactus, 0, 0, [(0, 1.2), (0.7, 1.24), (0.95, 1.5), (1, 2.0), (1, 3.2), (0.95, 3.6), (0.7, 3.85), (0, 3.95)],
           1.0, 8, 0.07)
    for kk in range(8):
        if kk == 6:
            continue  # the front crest stays clear under the trunk
        a = kk * math.pi / 4
        d = Vector((math.cos(a), math.sin(a), 0))
        for j, z in enumerate((1.65, 2.2, 2.75, 3.3)):
            if (j + kk) % 2:
                continue
            c = d * 1.06 + Vector((0, 0, z))
            dot(areole, tuple(c), 0.075)
            for spread in (-0.35, 0, 0.35):
                tip = c + (d + Vector((-d.y, d.x, 0)) * spread + Vector((0, 0, 0.25))).normalized() * 0.3
                cone(spikes, tuple(c), tuple(tip), 0.03)

    # Arms bending up, with rib lines, areoles and a flower bud on the right.
    for side in (-1, 1):
        tube(cactus, (side * 0.85, 0, 2.4), (side * 1.45, 0, 2.4), 0.28)
        tube(cactus, (side * 1.45, 0, 2.4), (side * 1.45, 0, 3.35), 0.28, 0.26)
        for a in (0, 90, 180, 270):
            t = math.radians(a + 45)
            thin(ribs, (side * 1.45 + math.cos(t) * 0.27, math.sin(t) * 0.27, 2.55),
                 (side * 1.45 + math.cos(t) * 0.25, math.sin(t) * 0.25, 3.3), 0.035)
        for z in (2.75, 3.1):
            c = Vector((side * 1.45, -0.28, z))
            dot(areole, tuple(c), 0.06)
            cone(spikes, tuple(c), tuple(c + Vector((side * 0.08, -0.22, 0.08))), 0.025)
    ell(flower, (1.45, 0, 3.72), (0.16, 0.16, 0.2))
    for a in (0, 120, 240):
        t = math.radians(a)
        ell(leafp, (1.45 + math.cos(t) * 0.12, math.sin(t) * 0.12, 3.6), (0.1, 0.05, 0.12), rz=a)

    # Elephant head.
    ell(head, (0, -0.15, 4.25), (0.95, 0.85, 0.85))
    for z in (4.85, 4.95, 5.05):
        curve(wrinkles, [(-0.32, -0.7 + (z - 4.85) * 0.6, z), (0, -0.75 + (z - 4.85) * 0.6, z + 0.03), (0.32, -0.7 + (z - 4.85) * 0.6, z)], 0.02)
    ear = [(0.56 + 0.56 * math.cos(math.pi + i * math.pi / 8), 0.74 * math.sin(math.pi + i * math.pi / 8)) for i in range(16)]
    for side in (-1, 1):
        m = at(side * 0.72, 0.1, 4.35, rz=side * -18) @ at(0, 0, 0, rx=90)
        fin(ears, ear, 0.1, m, mirror=side < 0)
        fin(inner, [(u * 0.72 + 0.12, v * 0.72) for u, v in ear], 0.04, m @ at(0, 0, -0.06), mirror=side < 0)
        curve(tusks, [(side * 0.27, -0.82, 3.82), (side * 0.36, -1.08, 3.62), (side * 0.33, -1.25, 3.72)], 0.065)
        cone(tusks, (side * 0.33, -1.25, 3.72), (side * 0.3, -1.33, 3.86), 0.065)
    # Trunk curling up at the tip, with wrinkle rings and nostrils.
    pts = [(0, -0.82, 4.05), (0, -1.15, 3.6), (0, -1.28, 3.1), (0, -1.25, 2.72), (0, -1.42, 2.5), (0, -1.62, 2.6), (0, -1.68, 2.85)]
    radii = [0.31, 0.27, 0.23, 0.2, 0.17, 0.15, 0.14]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        tube(head, a, b, radii[i], radii[i + 1])
    for i in range(1, 5):
        a, b = Vector(pts[i]), Vector(pts[i + 1])
        for t in (0.3, 0.7):
            q = a.lerp(b, t)
            wrinkles.add(*torus_shape(radii[i] * 0.98, 0.02, 12, 4), Matrix.Translation(q) @ between((0, 0, 0), b - a))
    for side in (-1, 1):
        dot(ribs, (side * 0.05, -1.7, 2.99), (0.035, 0.03, 0.02))
    k.face(0, -0.85, 4.5, s=0.55, brows=-6, mouth=None, gap=0.32)
    curve(k.mouth, [(-0.26, -0.72, 3.78), (-0.14, -0.78, 3.72), (0.14, -0.78, 3.72), (0.26, -0.72, 3.78)], 0.03)

    # Layered flower on the head, with a leaf.
    fc = Vector((0.4, -0.05, 5.15))
    thin(leafp, (0.32, -0.05, 4.95), tuple(fc), 0.04)
    for i in range(8):
        t = math.radians(i * 45)
        ell(flower, tuple(fc + Vector((math.cos(t) * 0.2, math.sin(t) * 0.2, 0))), (0.17, 0.08, 0.04), rz=i * 45)
    for i in range(6):
        t = math.radians(i * 60 + 30)
        ell(petal, tuple(fc + Vector((math.cos(t) * 0.11, math.sin(t) * 0.11, 0.05))), (0.11, 0.06, 0.04), rz=i * 60 + 30)
    dot(middle, tuple(fc + Vector((0, 0, 0.09))), 0.08)
    ell(leafp, (0.15, -0.02, 5.02), (0.22, 0.08, 0.03), ry=-25)

    # Thick legs with toenails, sandals with crossed straps and buckles.
    for side in (-1, 1):
        x = side * 0.45
        tube(head, (x, 0, 1.5), (x, -0.02, 0.42), 0.27, 0.29)
        for dx in (-0.14, 0, 0.14):
            ell(tusks, (x + dx, -0.3, 0.3), (0.07, 0.04, 0.06))
        ell(sandals, (x, -0.1, 0.07), (0.38, 0.55, 0.07))
        for r in (35, -35):
            box(sandals, (x, -0.12, 0.3), (0.62, 0.1, 0.06), rz=r, ry=0)
        box(sandals, (x, 0.15, 0.25), (0.6, 0.08, 0.2))
        box(buckle, (x + side * 0.3, 0.15, 0.25), (0.05, 0.12, 0.12))
    return k.finish()


def bombombini_gusini():
    """A goose with a jet fighter for a body. Pointed fuselage with a dark nose cone, side air
    intakes, a framed glass canopy and red racing stripes; an S-curved goose neck, a two-part beak
    with nostrils, a head tuft and angry eyes. Delta wings with a row of feathers on the back edge,
    missiles with red tips, twin tail fins, stabilizers, a jet nozzle with a layered flame, and
    webbed goose feet for landing gear."""
    k = Kit()
    body = k.part("Body", rgb(150, 155, 165))
    nose = k.part("Nose", rgb(80, 85, 95))
    stripe = k.part("Stripe", rgb(220, 60, 55))
    intake = k.part("Intake", rgb(40, 40, 48))
    glass = k.part("Glass", rgb(150, 210, 240))
    neck = k.part("Neck", rgb(245, 245, 245))
    beak, beak_low = k.part("Beak", rgb(250, 160, 40)), k.part("BeakLow", rgb(225, 125, 30))
    wings = k.part("Wings", rgb(120, 125, 135))
    feathers = k.part("Feathers", rgb(235, 235, 240))
    missile = k.part("Missile", rgb(240, 240, 240))
    nozzle = k.part("Nozzle", rgb(70, 70, 80))
    flame, core = k.part("Flame", rgb(255, 120, 40), 0.25), k.part("Core", rgb(255, 230, 100))
    feet = k.part("Feet", rgb(250, 150, 40))
    fz = 1.8

    # Fuselage, nose cone, stripes, intakes, canopy.
    body.add(*lathe([(0, 0), (0.5, 0), (0.6, 0.3), (0.74, 1.0), (0.76, 2.2), (0.7, 2.9), (0.5, 3.5), (0.25, 3.95), (0, 4.2)], 24),
             at(0, 2.4, fz, rx=90))
    ell(nose, (0, -1.58, fz), (0.27, 0.32, 0.27))
    for side in (-1, 1):
        curve(stripe, [(side * 0.62, -1.0, fz + 0.32), (side * 0.75, 0.2, fz + 0.2), (side * 0.7, 1.6, fz + 0.15)], 0.05)
        box(body, (side * 0.68, -0.05, fz - 0.15), (0.28, 1.0, 0.42))
        box(intake, (side * 0.68, -0.56, fz - 0.15), (0.2, 0.03, 0.32))
    ell(glass, (0, -0.65, fz + 0.62), (0.33, 0.72, 0.3))
    curve(nozzle, [(0, -1.3, fz + 0.55), (0, -0.65, fz + 0.94), (0, 0.05, fz + 0.62)], 0.025)
    thin(nozzle, (-0.3, -0.25, fz + 0.62), (0.3, -0.25, fz + 0.62), 0.025)

    # S-curved goose neck, head, beak, tuft, face.
    pts = [(0, 0.3, fz + 0.55), (0, 0.25, 3.0), (0, -0.05, 3.5), (0, -0.45, 3.8)]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        tube(neck, a, b, 0.27 - i * 0.02, 0.25 - i * 0.02)
    ell(neck, (0, -0.65, 3.95), (0.38, 0.5, 0.36))
    ell(beak, (0, -1.2, 3.88), (0.17, 0.4, 0.09))
    ell(beak_low, (0, -1.12, 3.77), (0.14, 0.32, 0.06))
    dot(nozzle, (0, -1.58, 3.9), (0.06, 0.04, 0.04))
    for side in (-1, 1):
        dot(k.pupil, (side * 0.06, -1.42, 3.95), (0.025, 0.03, 0.02))
    for i in range(3):
        curve(neck, [(0, -0.6 + i * 0.1, 4.27), (0, -0.5 + i * 0.12, 4.45 - i * 0.03), (0, -0.35 + i * 0.12, 4.5 - i * 0.06)],
              0.045 - i * 0.008)
    k.face(0, -1.03, 4.05, s=0.4, brows=25, mouth=None, gap=0.2)

    # Delta wings with feathers, wingtip stripes, missiles.
    for side in (-1, 1):
        fin(wings, [(0.6, -0.6), (2.9, 1.1), (2.9, 1.45), (0.6, 1.6)], 0.12, at(0, 0, fz - 0.1), mirror=side < 0)
        for j in range(6):
            x = side * (0.8 + j * 0.38)
            y = 1.55 - j * 0.02
            ell(feathers, (x, y + 0.25, fz - 0.1), (0.16, 0.36, 0.04), rz=side * -8)
        box(stripe, (side * 2.75, 1.25, fz - 0.1), (0.3, 0.5, 0.13))
        mx = side * 1.8
        box(nozzle, (mx, 0.6, fz - 0.3), (0.06, 0.5, 0.2))
        missile.add(*lathe([(0, 0), (0.1, 0.02), (0.12, 0.2), (0.12, 1.1), (0.09, 1.25), (0, 1.32)]), at(mx, 1.25, fz - 0.5, rx=90))
        cone(stripe, (mx, -0.02, fz - 0.5), (mx, -0.12, fz - 0.5), 0.09)
        for a in (45, 135, 225, 315):
            t = math.radians(a)
            box(stripe, (mx + math.cos(t) * 0.12, 1.15, fz - 0.5 + math.sin(t) * 0.12), (0.02, 0.2, 0.14), ry=90 - a)

        # Twin canted tail fins and stabilizers.
        fin(wings, [(0, 0), (0.7, 0), (0.95, 0.85), (0.62, 0.88)], 0.08,
            at(side * 0.32, 1.55, fz + 0.4, ry=side * 15) @ at(0, 0, 0, rz=90) @ at(0, 0, 0, rx=90))
        fin(wings, [(0.3, 1.7), (1.2, 2.3), (1.2, 2.55), (0.3, 2.5)], 0.08, at(0, 0, fz), mirror=side < 0)

        # Webbed goose feet on struts.
        lx = side * 0.42
        thin(nozzle, (lx, -0.3, fz - 0.5), (lx, -0.3, 0.75), 0.06)
        tube(feet, (lx, -0.3, 0.8), (lx, -0.35, 0.12), 0.07, 0.06)
        fin(feet, [(0, 0.05), (-0.32, -0.42), (-0.1, -0.5), (0.1, -0.5), (0.32, -0.42)], 0.05, at(lx, -0.32, 0.05))
        for dx in (-0.25, 0, 0.25):
            thin(beak_low, (lx, -0.3, 0.09), (lx + dx, -0.78, 0.09), 0.025)

    # Jet nozzle with petals and a layered flame.
    cyl(nozzle, (0, 2.38, fz), (0, 2.75, fz), 0.5, 0.44)
    for i in range(10):
        t = math.radians(i * 36)
        box(nozzle, (math.cos(t) * 0.44, 2.72, fz + math.sin(t) * 0.44), (0.12, 0.12, 0.04), ry=90 - i * 36)
    cone(flame, (0, 2.75, fz), (0, 3.75, fz), 0.4)
    cone(flame, (0, 2.75, fz), (0, 3.35, fz), 0.32)
    cone(core, (0, 2.76, fz), (0, 3.15, fz), 0.22)
    return k.finish()


def shuriken(p, c, normal, r):
    """A flat four-point throwing star at c, facing along normal."""
    pts = []
    for i in range(8):
        a = math.radians(i * 45)
        rr = r if i % 2 == 0 else r * 0.35
        pts.append((math.cos(a) * rr, math.sin(a) * rr))
    fin(p, [(0, 0)] + pts + [pts[0]], 0.03, Matrix.Translation(c) @ between((0, 0, 0), normal))


def cappuccino_assassino():
    """A coffee cup ninja. Curved cup with a foot ring, rolled rim and handle; foam with a latte
    swirl and coffee beans; soft steam. A mask band, a red headband with a metal plate (bean emblem)
    and flowing tails. A cross-body strap with shurikens and a buckle, wrapped arms holding two
    katanas (curved blade, gold guard, wrapped handle), wrapped legs and split-toe ninja shoes."""
    k = Kit()
    cup, coffee = k.part("Cup", rgb(240, 240, 235)), k.part("Coffee", rgb(120, 75, 45))
    foam = k.part("Foam", rgb(235, 215, 180))
    steam = k.part("Steam", rgb(250, 250, 250), transparency=0.3)
    mask = k.part("Mask", rgb(35, 35, 40))
    band = k.part("Headband", rgb(200, 40, 45))
    plate = k.part("Plate", rgb(190, 195, 205))
    strap, buckle = k.part("Strap", rgb(120, 40, 40)), k.part("Buckle", rgb(220, 190, 80))
    blades, edge = k.part("Blades", rgb(205, 210, 220)), k.part("Edge", rgb(245, 248, 255))
    grip = k.part("Grip", rgb(60, 30, 30))
    ninja = k.part("Ninja", rgb(30, 30, 35))
    wraps = k.part("Wraps", rgb(70, 70, 80))

    # Cup, rim, foot ring, handle, coffee, foam, swirl, beans, steam.
    shape(cup, [(0, 1.25), (0.72, 1.25), (0.8, 1.32), (0.86, 1.45), (0.92, 2.0), (1.0, 2.8), (1.05, 3.45), (1.08, 3.52),
                (1.0, 3.52), (0.98, 3.45), (0, 3.45)], (0, 0, 0))
    torus(cup, (0, 0, 3.52), 1.04, 0.05)
    torus(cup, (0, 0, 1.33), 0.8, 0.06)
    curve(cup, [(0.92, 0, 3.05), (1.35, 0, 3.0), (1.48, 0, 2.6), (1.35, 0, 2.15), (0.9, 0, 2.05)], 0.1)
    cyl(coffee, (0, 0, 3.44), (0, 0, 3.5), 1.0)
    ell(foam, (0, 0, 3.5), (0.85, 0.85, 0.08))
    curve(coffee, [(0.4 * math.cos(t * 0.9) * (1 - t / 8), 0.4 * math.sin(t * 0.9) * (1 - t / 8), 3.575) for t in range(8)], 0.04)
    for x, y, a in ((0.5, 0.35, 30), (-0.45, 0.4, -20)):
        ell(coffee, (x, y, 3.6), (0.12, 0.08, 0.05), rz=a)
        thin(foam, (x - 0.08 * math.cos(math.radians(a)), y - 0.08 * math.sin(math.radians(a)), 3.65),
             (x + 0.08 * math.cos(math.radians(a)), y + 0.08 * math.sin(math.radians(a)), 3.65), 0.015)
    for i, x in enumerate((-0.35, 0.05, 0.4)):
        pts = [(x + 0.07 * math.sin(i + t * 0.9), 0.15, 3.65 + t * 0.12) for t in range(8 - i)]
        curve(steam, pts, 0.07)

    # Mask band, red headband with plate and emblem, flowing tails.
    cyl(mask, (0, 0, 2.72), (0, 0, 3.12), 1.03, 1.06)
    cyl(band, (0, 0, 3.12), (0, 0, 3.32), 1.065, 1.075)
    box(plate, (0, -1.08, 3.22), (0.55, 0.05, 0.22))
    ell(coffee, (0, -1.11, 3.22), (0.12, 0.02, 0.08))
    thin(plate, (0, -1.12, 3.15), (0, -1.12, 3.29), 0.012)
    ell(band, (0, 1.08, 3.22), (0.2, 0.12, 0.16))
    for side in (-1, 1):
        pts = [(side * 0.08, 1.12, 3.2), (side * 0.35, 1.5, 3.05), (side * 0.5, 1.85, 3.15), (side * 0.75, 2.15, 2.95)]
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            thin(band, a, b, 0.08 - i * 0.015, 0.065 - i * 0.015)
    k.face(0, -1.05, 2.93, s=0.55, brows=28, mouth=None, gap=0.3)

    # Cross-body strap with shurikens and a buckle.
    for t in range(6):
        a1, a2 = t / 6, (t + 1) / 6
        z1, z2 = 2.6 - a1 * 1.0, 2.6 - a2 * 1.0
        x1, x2 = -0.92 + a1 * 1.84, -0.92 + a2 * 1.84
        r1, r2 = 0.92 + (z1 - 1.45) / 2.0 * 0.12 + 0.03, 0.92 + (z2 - 1.45) / 2.0 * 0.12 + 0.03
        y1, y2 = -math.sqrt(max(0, r1 ** 2 - x1 ** 2)), -math.sqrt(max(0, r2 ** 2 - x2 ** 2))
        thin(strap, (x1, y1, z1), (x2, y2, z2), 0.08)
    box(buckle, (0, -0.97, 2.1), (0.24, 0.06, 0.2), ry=-29)
    shuriken(plate, Vector((-0.5, -0.86, 2.35)), (0, -1, 0), 0.17)
    shuriken(plate, Vector((0.52, -0.86, 1.85)), (0, -1, 0), 0.15)

    # Wrapped arms holding katanas.
    for side in (-1, 1):
        sh, hand = (side * 0.92, 0, 2.6), (side * 1.42, -0.42, 1.9)
        tube(ninja, sh, hand, 0.14, 0.12)
        for j in range(4):
            p = Vector(sh).lerp(Vector(hand), 0.4 + j * 0.13)
            wraps.add(*torus_shape(0.13, 0.03, 12, 6), Matrix.Translation(p) @ between((0, 0, 0), Vector(hand) - Vector(sh)))
        ell(ninja, hand, 0.16)
        hx, hy = side * 1.42, -0.42
        cyl(grip, (hx, hy, 1.55), (hx, hy, 2.25), 0.07)
        for j in range(5):
            z = 1.62 + j * 0.13
            box(buckle, (hx, hy, z), (0.15, 0.15, 0.03), rz=45)
        cyl(buckle, (hx, hy, 2.25), (hx, hy, 2.32), 0.2)
        ell(buckle, (hx, hy, 1.53), 0.08)
        pts = [(hx, hy, 2.32), (hx, hy - 0.04, 3.0), (hx, hy - 0.12, 3.6), (hx, hy - 0.25, 4.1)]
        for a, b in zip(pts, pts[1:]):
            blades.add(*cube(), between(a, b) @ at(0, 0, 0.5 * (Vector(b) - Vector(a)).length, 0.05, 0.2,
                                                     (Vector(b) - Vector(a)).length + 0.02))
            edge.add(*cube(), between(a, b) @ at(0, -0.11, 0.5 * (Vector(b) - Vector(a)).length, 0.04, 0.04,
                                                   (Vector(b) - Vector(a)).length + 0.02))
        cone(blades, pts[-1], (hx, hy - 0.4, 4.3), 0.1)

    # Wrapped legs and split-toe ninja shoes.
    for side in (-1, 1):
        x = side * 0.35
        tube(ninja, (x, 0, 1.4), (x, 0, 0.35), 0.17, 0.15)
        for z in (0.5, 0.65, 0.8):
            torus(wraps, (x, 0, z), 0.155, 0.03)
        ell(ninja, (x, -0.15, 0.17), (0.24, 0.38, 0.17))
        ell(ninja, (x - side * 0.1, -0.48, 0.12), (0.07, 0.1, 0.09))
        ell(ninja, (x + side * 0.05, -0.47, 0.12), (0.13, 0.12, 0.1))
    return k.finish()


def trippi_troppi():
    """A shrimp with a cat's head. Curved segmented shell with plate rims and swimmerets, a
    five-blade tail fan, long curving antennae and a spiky crest. Fluffy cat head with tabby
    stripes, tufted ears, cheek fur, a white muzzle, pink nose, a cat 'w' mouth, three whiskers a
    side and blush. Four cat legs with paws and pink toe beans."""
    k = Kit()
    shell, plates = k.part("Shell", rgb(255, 140, 110)), k.part("Plates", rgb(255, 190, 160))
    fan = k.part("Fan", rgb(255, 210, 185))
    head = k.part("Head", rgb(235, 165, 120))
    stripes = k.part("Stripes", rgb(190, 115, 75))
    muzzle = k.part("Muzzle", rgb(255, 245, 235))
    pink = k.part("Pink", rgb(255, 170, 180))
    whisker = k.part("Whiskers", rgb(250, 240, 230))

    # Segmented shell, curving up toward the tail, with plate rims and swimmerets.
    segs = []
    for i in range(6):
        r = 0.85 - i * 0.09
        y, z = -0.1 + i * 0.5, 1.9 + i * i * 0.045
        segs.append((r, y, z))
        ell(shell, (0, y, z), (r, 0.44, r * 0.9))
        nxt = Vector((0, 0.5, (2 * i + 1) * 0.045))
        plates.add(*torus_shape(r * 0.92, 0.06, 24, 6), Matrix.Translation((0, y + 0.24, z + 0.03)) @ between((0, 0, 0), nxt) @ at(0, 0, 0, 1, 0.9, 1))
        if 0 < i < 5:
            for side in (-1, 1):
                a = (side * r * 0.5, y, z - r * 0.78)
                b = (side * r * 0.62, y - 0.12, z - r * 0.78 - 0.3)
                thin(plates, a, b, 0.035)
                thin(plates, b, (side * r * 0.55, y - 0.02, z - r * 0.78 - 0.5), 0.03)
    # Tail fan: five blades spreading out behind the last segment.
    r, y, z = segs[-1]
    base = Vector((0, y + 0.35, z + 0.25))
    blade = [(0, 0), (0.13, 0.2), (0.2, 0.68), (0, 0.85), (-0.2, 0.68), (-0.13, 0.2)]
    for a in (-48, -24, 0, 24, 48):
        t = math.radians(a)
        d = Vector((math.sin(t) * 0.9, math.cos(t) * 0.8, 0.75)).normalized()
        m = between(base, base + d) @ at(0, 0, 0, rx=-90)
        fin(shell, blade, 0.06, m)
        fin(fan, [(u * 0.6, v * 0.75 + 0.08) for u, v in blade], 0.075, m)

    # Cat head.
    hc = (0, -0.85, 2.45)
    ell(head, hc, 0.8)
    for x in (-0.18, 0, 0.18):
        curve(stripes, [(x * 1.4, -1.25, 3.05), (x, -1.05, 3.2), (x * 0.8, -0.7, 3.25)], 0.035)
    for i in range(3):  # spiky shrimp crest
        cone(shell, (0, -0.65 + i * 0.25, 3.2 - i * 0.02), (0, -0.55 + i * 0.25, 3.45 - i * 0.04), 0.07)
    for side in (-1, 1):
        cone(head, (side * 0.45, -0.85, 3.0), (side * 0.62, -0.85, 3.58), 0.26)
        cone(pink, (side * 0.46, -0.97, 3.04), (side * 0.58, -0.97, 3.42), 0.13)
        for dx in (-0.04, 0.04):
            thin(muzzle, (side * 0.6 + dx, -0.88, 3.45), (side * 0.66 + dx, -0.9, 3.72), 0.025, 0.01, segments=6)
        for j, dz in enumerate((0.1, -0.08, -0.26)):  # cheek fur
            cone(head, (side * 0.68, -0.95, 2.35 + dz), (side * 0.98, -1.05, 2.3 + dz * 1.4), 0.12)
        ell(muzzle, (side * 0.17, -1.5, 2.24), (0.22, 0.15, 0.16))
        dot(pink, (side * 0.45, -1.42, 2.4), (0.12, 0.04, 0.07))
        for j, w in enumerate((-1, 0, 1)):
            thin(whisker, (side * 0.3, -1.6, 2.24 + w * 0.05), (side * 0.85, -1.52, 2.26 + w * 0.15), 0.014, segments=6)
        # antennae and antennules
        curve(plates, [(side * 0.15, -1.25, 3.0), (side * 0.45, -0.9, 3.9), (side * 0.85, 0.3, 4.4), (side * 1.1, 1.8, 4.2),
                       (side * 1.2, 2.9, 3.7)], 0.035, segments=6)
        curve(plates, [(side * 0.1, -1.35, 2.95), (side * 0.25, -1.6, 3.4), (side * 0.35, -1.5, 3.7)], 0.025, segments=6)
    ell(muzzle, (0, -1.42, 2.05), (0.22, 0.14, 0.12))
    cone(pink, (0, -1.63, 2.38), (0, -1.66, 2.26), 0.08)
    for side in (-1, 1):
        curve(k.mouth, [(0, -1.66, 2.24), (side * 0.06, -1.67, 2.16), (side * 0.13, -1.65, 2.2)], 0.022)
    k.face(0, -1.55, 2.64, s=0.6, brows=None, mouth=None, gap=0.28)

    # Cat legs with paws and toe beans.
    for x, y in ((-0.45, -0.6), (0.45, -0.6), (-0.4, 1.0), (0.4, 1.0)):
        tube(head, (x, y, 1.55), (x, y, 0.32), 0.15, 0.14)
        ell(head, (x, y - 0.1, 0.17), (0.2, 0.26, 0.16))
        for dx in (-0.09, 0, 0.09):
            dot(pink, (x + dx, y - 0.34, 0.12), (0.05, 0.03, 0.04))
        thin(stripes, (x - 0.14, y, 1.0), (x + 0.14, y - 0.02, 1.05), 0.03)
    return k.finish()


def boneca_ambalabu():
    """A frog head on a tire, standing on human legs. Chunky tire with V-tread and sidewall rings,
    an alloy rim with five spokes, a center cap, lug nuts and a valve stem. Frog head with bulging
    eyes and lids, a throat pouch, a wide grin with the tongue poking out, nostrils, warts and spots.
    Frog arms with webbed hands and finger pads gripping the tire; human legs with knees, striped
    socks and sneakers."""
    k = Kit()
    tire, rim = k.part("Tire", rgb(40, 40, 45)), k.part("Rim", rgb(170, 170, 180))
    cap = k.part("Cap", rgb(220, 60, 55))
    frog = k.part("Frog", rgb(90, 170, 70))
    spots = k.part("Spots", rgb(60, 125, 50))
    belly = k.part("Belly", rgb(200, 225, 140))
    tongue = k.part("Tongue", rgb(240, 110, 130))
    skin = k.part("Skin", SKIN)
    socks, shoes = k.part("Socks", rgb(250, 250, 250)), k.part("Shoes", rgb(245, 245, 245))
    soles = k.part("Soles", rgb(70, 150, 60))

    # Tire with V-tread and sidewall rings.
    torus(tire, (0, 0, 2.2), 1.05, 0.5)
    for i in range(20):
        a = i * 18
        t = math.radians(a)
        for dz, tilt in ((0.15, 30), (-0.15, -30)):
            box(tire, (math.cos(t) * 1.53, math.sin(t) * 1.53, 2.2 + dz), (0.1, 0.32, 0.12), rz=a, rx=tilt)
    for r in (0.82, 1.3):
        torus(tire, (0, 0, 2.62 + (0.05 if r < 1 else 0.02)), r, 0.035)
    # Alloy rim: disc, spokes, center cap, lug nuts, valve.
    cyl(rim, (0, 0, 1.95), (0, 0, 2.42), 0.62)
    for i in range(5):
        a = i * 72
        t = math.radians(a)
        box(rim, (math.cos(t) * 0.36, math.sin(t) * 0.36, 2.45), (0.45, 0.12, 0.06), rz=a)
        dot(rim, (math.cos(t + 0.63) * 0.22, math.sin(t + 0.63) * 0.22, 2.46), 0.05)
    ell(cap, (0, 0, 2.45), (0.14, 0.14, 0.06))
    cyl(rim, (0.5, -0.3, 2.4), (0.52, -0.31, 2.55), 0.03)

    # Frog head.
    hc, hr = (0, 0, 3.25), (1.1, 0.95, 0.75)
    ell(frog, hc, hr)
    ell(belly, (0, -0.5, 2.86), (0.6, 0.42, 0.3))
    for d, s in (((0.7, 0.3, 0.6), 0.16), ((-0.6, 0.6, 0.5), 0.13), ((0.2, 0.8, 0.6), 0.11), ((-0.9, -0.1, 0.4), 0.1),
                 ((0.95, 0.2, -0.1), 0.12), ((-0.3, 0.9, 0.2), 0.09)):
        patch(spots, hc, hr, d, s, depth=0.04)
    for d in ((0.5, 0.5, 0.75), (-0.45, 0.6, 0.7), (0.85, -0.2, 0.45), (-0.8, 0.1, 0.55), (0.1, 0.95, 0.4), (-0.15, 0.7, 0.75)):
        point, normal = surface(hc, hr, d)
        dot(spots, tuple(point + normal * 0.01), 0.05)
    for side in (-1, 1):
        ell(frog, (side * 0.45, -0.35, 3.85), 0.42)
        ell(frog, (side * 0.45, -0.52, 4.12), (0.38, 0.22, 0.12), rx=-25)  # eyelid
        dot(spots, (side * 0.1, -0.9, 3.45), (0.045, 0.02, 0.03))
    k.face(0, -0.72, 3.92, s=0.78, brows=None, mouth=None, gap=0.45)
    curve(k.mouth, [(-0.78, -0.65, 3.18), (-0.45, -0.88, 3.0), (0, -0.95, 2.95), (0.45, -0.88, 3.0), (0.78, -0.65, 3.18)], 0.05)
    ell(tongue, (0.42, -0.92, 2.92), (0.13, 0.08, 0.1))

    # Arms with webbed hands gripping the tire.
    for side in (-1, 1):
        tube(frog, (side * 0.85, -0.2, 2.95), (side * 1.1, -0.55, 2.75), 0.13, 0.11)
        fin(frog, [(0, 0), (-0.2, -0.28), (0, -0.35), (0.2, -0.28)], 0.05, at(side * 1.15, -0.6, 2.72, rx=-20))
        for dx in (-0.18, 0, 0.18):
            dot(belly, (side * 1.15 + dx, -0.9 + abs(dx) * 0.3, 2.65), 0.06)

    # Human legs with knees, striped socks and sneakers.
    for side in (-1, 1):
        x = side * 0.45
        tube(skin, (x, 0, 1.8), (x, -0.02, 1.0), 0.2, 0.18)
        ell(skin, (x, -0.06, 1.0), 0.2)
        tube(skin, (x, -0.02, 1.0), (x, 0, 0.45), 0.17, 0.16)
        cyl(socks, (x, 0, 0.3), (x, 0, 0.72), 0.18, 0.17)
        for z in (0.55, 0.65):
            cyl(soles, (x, 0, z), (x, 0, z + 0.05), 0.185)
        ell(shoes, (x, -0.15, 0.25), (0.26, 0.42, 0.2))
        ell(soles, (x, -0.15, 0.08), (0.28, 0.45, 0.08))
        for j in range(2):
            thin(soles, (x - 0.1, -0.35 + j * 0.12, 0.42), (x + 0.1, -0.35 + j * 0.12, 0.42), 0.02)
    return k.finish()


def pinguino_pizzaiolo():
    """A chubby penguin chef: white belly and face mask, orange beak and feet, a puffy chef hat,
    a red scarf, and a pepperoni pizza held up on one flipper."""
    k = Kit()
    navy = k.part("Feathers", rgb(40, 50, 80))
    belly = k.part("Belly", rgb(245, 245, 250))
    beak = k.part("Beak", rgb(255, 160, 40))
    hat = k.part("Hat", rgb(255, 255, 255))
    scarf = k.part("Scarf", rgb(220, 50, 50))
    crust = k.part("Crust", rgb(225, 165, 90))
    cheese = k.part("Cheese", rgb(255, 215, 80))
    pep = k.part("Pepperoni", rgb(200, 45, 40))
    blush = k.part("Blush", rgb(255, 150, 160))

    ell(navy, (0, 0, 1.9), (1.25, 1.1, 1.6))
    ell(belly, (0, -0.5, 1.75), (0.95, 0.65, 1.25))
    ell(navy, (0, 0, 3.6), (0.95, 0.88, 0.85))
    ell(belly, (0, -0.42, 3.5), (0.75, 0.52, 0.6))
    k.face(0, -0.93, 3.68, s=0.85, brows=8, mouth=None)
    cone(beak, (0, -0.85, 3.22), (0, -1.45, 3.12), 0.22)
    for side in (-1, 1):
        dot(blush, (side * 0.5, -0.82, 3.3), (0.14, 0.04, 0.08))
        ell(beak, (side * 0.5, -0.4, 0.18), (0.38, 0.5, 0.18))
    # Chef hat: a band and a puffy top.
    cyl(hat, (0, 0, 4.3), (0, 0, 4.9), 0.62)
    ell(hat, (0, 0, 5.1), (0.85, 0.8, 0.5))
    for x, y in ((-0.45, 0.2), (0.45, 0.2), (0, -0.4)):
        ell(hat, (x, y, 5.2), 0.38)
    torus(scarf, (0, 0, 2.95), 0.98, 0.15)
    box(scarf, (0.45, -0.85, 2.55), (0.3, 0.1, 0.7), ry=-15)
    # Flippers: the left hangs down, the right holds the pizza up.
    ell(navy, (-1.25, -0.05, 2.0), (0.22, 0.45, 0.85), ry=-20)
    ell(navy, (1.35, -0.35, 2.55), (0.22, 0.45, 0.8), ry=40, rx=-30)
    c = Vector((1.55, -0.95, 3.0))
    cyl(crust, tuple(c), tuple(c + Vector((0, 0, 0.14))), 0.95)
    cyl(cheese, tuple(c + Vector((0, 0, 0.1))), tuple(c + Vector((0, 0, 0.2))), 0.82)
    for a, r in ((20, 0.45), (140, 0.5), (260, 0.42), (80, 0.1)):
        t = math.radians(a)
        cyl(pep, (c.x + math.cos(t) * r, c.y + math.sin(t) * r, c.z + 0.18),
            (c.x + math.cos(t) * r, c.y + math.sin(t) * r, c.z + 0.25), 0.17)
    return k.finish()


def lumaca_turbina():
    """A happy snail whose shell is a jet engine: intake fan and spinner up front, a red rim,
    little wings, and a flame out the back. Eye stalks with glowing tips."""
    k = Kit()
    skin = k.part("Skin", rgb(110, 200, 150))
    metal = k.part("Metal", rgb(200, 205, 215))
    intake = k.part("Intake", rgb(40, 40, 50))
    fan = k.part("Fan", rgb(150, 155, 170))
    rim = k.part("Rim", rgb(220, 50, 50))
    wing = k.part("Wing", rgb(220, 50, 50))
    flame = k.part("Flame", rgb(255, 140, 30))
    core = k.part("Core", rgb(255, 235, 120))
    tips = k.part("Tips", rgb(255, 220, 80))

    # Slug body: low tail to the back, the head rising at the front.
    tube(skin, (0, 1.5, 0.45), (0, -0.9, 0.55), 0.45, 0.62)
    tube(skin, (0, -0.95, 0.6), (0, -1.15, 2.15), 0.62, 0.55)
    k.face(0, -1.66, 2.15, s=0.8, brows=-8, mouth="grin")
    for side in (-1, 1):
        thin(skin, (side * 0.22, -1.1, 2.55), (side * 0.45, -1.15, 3.35), 0.07)
        dot(tips, (side * 0.47, -1.15, 3.42), 0.16)
    # The jet engine shell, lying along Y with the intake at the front.
    cyl(metal, (0, -0.35, 1.8), (0, 1.25, 1.8), 1.15, 1.2)
    torus(rim, (0, -0.35, 1.8), 1.12, 0.16, rx=90)
    cyl(intake, (0, -0.3, 1.8), (0, -0.25, 1.8), 1.0)
    for i in range(8):
        a = i * 45
        t = math.radians(a)
        box(fan, (math.cos(t) * 0.55, -0.34, 1.8 + math.sin(t) * 0.55), (0.75, 0.04, 0.2), ry=-a, rx=0)
    cone(metal, (0, -0.35, 1.8), (0, -0.85, 1.8), 0.32)
    torus(rim, (0, 0.55, 1.8), 1.2, 0.1, rx=90)
    cyl(metal, (0, 1.25, 1.8), (0, 1.75, 1.8), 1.2, 0.8)
    cone(flame, (0, 1.7, 1.8), (0, 2.9, 1.8), 0.7)
    cone(core, (0, 1.72, 1.8), (0, 2.35, 1.8), 0.42)
    for side in (-1, 1):
        box(wing, (side * 1.45, 0.75, 1.75), (1.0, 0.7, 0.12), ry=side * 12)
    return k.finish()


CHARACTERS = {f.__name__: f for f in (
    la_vaca_saturno_saturnita, tralalero_tralala, ballerina_cappuccina, brr_brr_patapim, bombardino_crocodilo,
    tung_tung_tung_sahur, chimpanzini_bananini, lirili_larila, bombombini_gusini, cappuccino_assassino,
    trippi_troppi, boneca_ambalabu, pinguino_pizzaiolo, lumaca_turbina,
)}
