"""Epic brainrots (see kit.py for the building blocks)."""
import math

from mathutils import Vector

from kit import BLACK, WHITE, Kit, box, cone, curve, cyl, dot, ell, ell_stripes, patch, rgb, thin, torus, tube

SKIN = rgb(235, 190, 155)


def spikes_around(p, z_low, z_high, radius, count=10, length=0.32):
    for i in range(count):
        a = i * 2 * math.pi / count
        z = z_low + (i % 3) * (z_high - z_low) / 2
        cone(p, (math.cos(a) * radius, math.sin(a) * radius, z),
             (math.cos(a) * (radius + length), math.sin(a) * (radius + length), z + 0.1), 0.07)


def girafa_celestre():
    """A giraffe astronaut. White space suit with orange stripes, a chest control panel with glowing
    buttons, a belt and mission patch; a jetpack with twin silver tanks, nozzles and little flames;
    knee pads and chunky treaded boots. Spotted neck with a mane, muzzle, ossicones, eyelashes; a
    glass helmet with a gold rim, side lamps and an antenna; a tail tuft poking out the back."""
    k = Kit()
    hide, spots = k.part("Hide", rgb(240, 200, 90)), k.part("Spots", rgb(165, 105, 45))
    muzzle = k.part("Muzzle", rgb(250, 225, 160))
    glass = k.part("Glass", rgb(180, 220, 255), transparency=0.55)
    shine = k.part("Shine", rgb(255, 255, 255))
    suit, stripe = k.part("Suit", rgb(235, 235, 240)), k.part("Stripe", rgb(250, 140, 40))
    tank, gray = k.part("Tank", rgb(175, 185, 200)), k.part("Gray", rgb(90, 95, 110))
    badge, star = k.part("Badge", rgb(50, 80, 170)), k.part("Star", rgb(255, 220, 80))
    gold = k.part("Gold", rgb(240, 190, 60))
    glow_r, glow_g = k.part("LightRed", rgb(255, 80, 80)), k.part("LightGreen", rgb(90, 255, 120))
    flame = k.part("Flame", rgb(255, 150, 50), transparency=0.3)

    # Suited body: stripes, seams, belt, chest panel, mission patch.
    c, r = (0, 0.3, 2.9), (0.8, 1.3, 0.7)
    ell(suit, c, r)
    for side in (-1, 1):
        pts = []
        for i in range(9):
            y = -0.75 + i * 0.26
            q = 1 - ((y - 0.3) / 1.3) ** 2 - (0.22 / 0.7) ** 2
            pts.append((side * 0.8 * math.sqrt(max(q, 0.0)) * 1.01, y, 3.12))
        curve(stripe, pts, 0.05)
    torus(gray, c, 0.79, 0.06, ry=90)
    for y in (-0.55, 1.05):
        rr = math.sqrt(max(0.0, 1 - ((y - 0.3) / 1.3) ** 2))
        torus(gray, (0, y, 2.9), 1.0, 0.03, rx=90, sx=0.8 * rr, sy=0.7 * rr)
    box(gray, (0, -0.86, 2.7), (0.5, 0.12, 0.32), rx=-20)
    for i, x in enumerate((-0.15, 0, 0.15)):
        dot(glow_r if i == 1 else glow_g, (x, -0.94, 2.73), 0.045)
    patch(badge, c, r, (1, -0.1, 0.2), 0.22, depth=0.05)
    dot(star, (0.86, 0.17, 3.04), (0.03, 0.08, 0.08))

    # Jetpack.
    box(gray, (0, 0.55, 3.62), (0.6, 0.9, 0.2))
    for side in (-1, 1):
        tube(tank, (side * 0.22, 0.15, 3.78), (side * 0.22, 1.1, 3.75), 0.19)
        ell(glow_r, (side * 0.22, 0.1, 3.78), (0.1, 0.05, 0.1))
        cone(gray, (side * 0.22, 1.2, 3.75), (side * 0.22, 1.45, 3.7), 0.14)
        cone(flame, (side * 0.22, 1.45, 3.7), (side * 0.22, 1.85, 3.6), 0.11)
    torus(gray, c, 0.73, 0.05, rx=0, ry=90, sx=1.0)

    # Legs: suit sleeves, knee pads, chunky boots with treads.
    legs = ((-0.45, -0.6), (0.45, -0.6), (-0.45, 1.1), (0.45, 1.1))
    for x, y in legs:
        tube(suit, (x, y, 2.6), (x, y, 0.55), 0.2, 0.19)
        ell(gray, (x, y - 0.12, 1.45), (0.17, 0.12, 0.17))
        cyl(gray, (x, y, 0.0), (x, y, 0.45), 0.27, 0.24)
        torus(stripe, (x, y, 0.47), 0.21, 0.05)
        for a in range(0, 360, 60):
            t = math.radians(a)
            box(spots, (x + math.cos(t) * 0.25, y + math.sin(t) * 0.25, 0.06), (0.08, 0.08, 0.1), rz=a)

    # Neck with spots and a mane.
    a, b = Vector((0, -0.7, 3.2)), Vector((0, -1.1, 4.6))
    tube(hide, tuple(a), tuple(b), 0.28, 0.24)
    for i, (t, ang) in enumerate(((0.15, 200), (0.3, 330), (0.45, 250), (0.6, 20), (0.75, 290), (0.35, 160), (0.65, 180),
                                  (0.85, 230))):
        q = a.lerp(b, t)
        th = math.radians(ang)
        rad = 0.28 - t * 0.04
        ell(spots, (q.x + math.cos(th) * rad, q.y + math.sin(th) * rad, q.z), (0.11, 0.11, 0.13))
    for i in range(7):
        q = a.lerp(b, 0.05 + i * 0.13)
        ell(spots, (q.x, q.y + 0.25, q.z), (0.05, 0.09, 0.1))

    # Head: muzzle, nostrils, ossicones, ears, face with lashes.
    ell(hide, (0, -1.25, 4.95), (0.45, 0.55, 0.42))
    ell(muzzle, (0, -1.7, 4.8), (0.32, 0.3, 0.26))
    patch(spots, (0, -1.25, 4.95), (0.45, 0.55, 0.42), (0.8, 0.2, 0.4), 0.12, depth=0.03)
    patch(spots, (0, -1.25, 4.95), (0.45, 0.55, 0.42), (-0.7, 0.4, 0.3), 0.1, depth=0.03)
    for side in (-1, 1):
        ell(spots, (side * 0.1, -1.98, 4.86), (0.045, 0.02, 0.03))
        tube(hide, (side * 0.18, -1.1, 5.3), (side * 0.22, -1.1, 5.6), 0.055)
        ell(spots, (side * 0.22, -1.1, 5.66), 0.1)
        ell(hide, (side * 0.45, -1.0, 5.15), (0.22, 0.08, 0.1), rz=side * 25)
        ell(muzzle, (side * 0.45, -1.04, 5.15), (0.14, 0.04, 0.06), rz=side * 25)
        for j in range(3):
            x0 = side * (0.24 + j * 0.035)
            thin(k.brow, (x0, -1.76, 5.24 - j * 0.03), (x0 + side * 0.06, -1.78, 5.3 - j * 0.02), 0.01)
    k.face(0, -1.72, 5.12, s=0.42, brows=None, mouth=None, gap=0.2)
    curve(k.mouth, [(-0.16, -1.96, 4.73), (0, -2.0, 4.69), (0.16, -1.96, 4.73)], 0.025)

    # Helmet: glass, gold rim, collar ring, side lamps, antenna, glint.
    ell(glass, (0, -1.25, 5.05), 0.85)
    torus(gold, (0, -1.15, 4.42), 0.5, 0.06, rx=20)
    torus(suit, (0, -1.15, 4.32), 0.5, 0.1, rx=20)
    for side in (-1, 1):
        cyl(gray, (side * 0.8, -1.25, 5.05), (side * 0.92, -1.25, 5.05), 0.13)
        ell(star, (side * 0.93, -1.3, 5.05), (0.03, 0.08, 0.08))
    thin(gray, (0.35, -1.0, 5.75), (0.45, -0.9, 6.25), 0.025)
    dot(glow_r, (0.46, -0.9, 6.3), 0.07)
    curve(shine, [(-0.45, -1.85, 5.45), (-0.3, -1.95, 5.62), (-0.1, -1.98, 5.7)], 0.035)

    # Tail tuft.
    tube(hide, (0, 1.5, 3.0), (0, 1.8, 2.3), 0.06)
    ell(spots, (0, 1.82, 2.18), (0.11, 0.11, 0.2))
    return k.finish()


def frigo_camello():
    """A fridge on camel legs, with a camel head and two humps. Rounded fridge with freezer and
    fridge doors, hinges, long handles, a badge, an ice dispenser with a blue glow, icicles and
    frost, heart/star/apple magnets, a note with scribbles and a vent grille. Furry humps, an
    S-curved neck, heavy eyelids with lashes, a split upper lip, a forelock, knobbly knees,
    two-toed padded feet and a tufted tail."""
    from shops import rbox
    from kit import at
    k = Kit()
    fridge, handle = k.part("Fridge", rgb(235, 240, 245)), k.part("Handle", rgb(160, 165, 175))
    gap = k.part("Gap", rgb(120, 125, 135))
    camel, dark = k.part("Camel", rgb(205, 160, 100)), k.part("Hump", rgb(175, 130, 75))
    lip = k.part("Lip", rgb(225, 185, 130))
    m1, m2, m3 = k.part("MagnetA", rgb(230, 70, 70)), k.part("MagnetB", rgb(70, 160, 230)), k.part("MagnetC", rgb(255, 210, 60))
    leaf = k.part("Leaf", rgb(90, 180, 70))
    paper, ink = k.part("Paper", rgb(255, 250, 220)), k.part("Ink", rgb(60, 90, 170))
    frost = k.part("Frost", rgb(200, 235, 255))
    glow = k.part("Glow", rgb(120, 200, 255))

    # Fridge body, doors, hinges, handles, badge.
    rbox(fridge, (1.7, 1.5, 2.5), 0.18, at(0, 0, 2.75))
    box(gap, (0, -0.755, 3.15), (1.6, 0.03, 0.04))
    box(gap, (0, -0.755, 1.68), (1.6, 0.03, 0.03))
    for z in (1.9, 3.0, 3.35, 3.9):
        box(handle, (-0.82, -0.72, z), (0.06, 0.1, 0.12))
    for z0, z1 in ((1.95, 2.95), (3.3, 3.85)):
        box(handle, (0.62, -0.84, (z0 + z1) / 2), (0.08, 0.08, z1 - z0))
        for z in (z0, z1):
            box(handle, (0.62, -0.8, z), (0.08, 0.1, 0.06))
    box(handle, (0, -0.765, 2.0), (0.32, 0.02, 0.08))
    # Ice dispenser on the freezer door.
    box(gap, (-0.3, -0.77, 3.6), (0.42, 0.03, 0.4))
    box(glow, (-0.3, -0.785, 3.72), (0.3, 0.02, 0.08))
    box(handle, (-0.3, -0.81, 3.52), (0.08, 0.06, 0.18))
    # Frost on the freezer door and icicles along the top edge.
    for i in range(6):
        dot(frost, (-0.7 + i * 0.27, -0.765, 3.96 - (i % 2) * 0.05), (0.14, 0.04, 0.07))
    for i, x in enumerate((-0.65, -0.35, -0.1, 0.2, 0.5, 0.72)):
        cone(frost, (x, -0.78, 4.0), (x, -0.78, 3.82 - (i % 3) * 0.06), 0.045)
    # Magnets and a note.
    for side in (-1, 1):
        dot(m1, (-0.42 + side * 0.06, -0.77, 2.72), (0.08, 0.04, 0.08))
    cone(m1, (-0.42, -0.77, 2.68), (-0.42, -0.77, 2.55), 0.12)
    for i in range(5):
        a = math.radians(90 + i * 72)
        cone(m3, (0.15, -0.77, 2.4), (0.15 + math.cos(a) * 0.14, -0.77, 2.4 + math.sin(a) * 0.14), 0.05)
    ell(m1, (-0.5, -0.78, 2.2), (0.12, 0.05, 0.12))
    ell(leaf, (-0.46, -0.79, 2.33), (0.06, 0.02, 0.03), ry=-30)
    box(paper, (-0.12, -0.765, 2.55), (0.34, 0.01, 0.42), ry=6)
    for j in range(4):
        thin(ink, (-0.24, -0.775, 2.68 - j * 0.08), (-0.24 + 0.24 - (j % 2) * 0.08, -0.775, 2.68 - j * 0.08), 0.012, segments=4)
    box(m2, (-0.12, -0.78, 2.74), (0.12, 0.04, 0.08))
    # Vent grille.
    for i in range(4):
        box(gap, (0, -0.76, 1.58 + i * 0.025), (1.2, 0.02, 0.012))

    # Furry humps.
    for y in (-0.3, 0.35):
        ell(camel, (0, y, 4.05), (0.46, 0.4, 0.38))
        ell(dark, (0, y, 4.28), (0.27, 0.23, 0.16))
        for a in range(0, 360, 45):
            t = math.radians(a)
            cone(dark, (math.cos(t) * 0.18, y + math.sin(t) * 0.16, 4.38), (math.cos(t) * 0.24, y + math.sin(t) * 0.21, 4.52), 0.05)

    # S-curved neck, head, lips, eyelids, ears, forelock.
    pts = [(0, -0.55, 3.75), (0, -0.85, 3.95), (0, -0.92, 4.35), (0, -1.05, 4.65)]
    for a, b in zip(pts, pts[1:]):
        tube(camel, a, b, 0.25, 0.23)
    ell(camel, (0, -1.15, 4.82), (0.4, 0.55, 0.38))
    ell(camel, (0, -1.6, 4.7), (0.32, 0.32, 0.26))
    for side in (-1, 1):
        ell(lip, (side * 0.09, -1.87, 4.6), (0.12, 0.08, 0.08))
        ell(camel, (side * 0.35, -0.95, 5.12), (0.15, 0.08, 0.18), rz=side * 20)
        thin(dark, (side * 0.08, -1.9, 4.8), (side * 0.13, -1.89, 4.74), 0.025)
        ell(camel, (side * 0.18, -1.55, 5.03), (0.17, 0.1, 0.07), rx=-15)  # heavy eyelid
        for j in range(3):
            x0 = side * (0.16 + j * 0.05)
            thin(k.brow, (x0, -1.66, 5.0), (x0 + side * 0.03, -1.72, 4.94), 0.012)
    ell(lip, (0, -1.83, 4.52), (0.16, 0.08, 0.06))
    for i in range(4):
        cone(dark, (-0.1 + i * 0.07, -1.1, 5.16), (-0.12 + i * 0.08, -1.3, 5.3), 0.06)
    k.face(0, -1.6, 4.95, s=0.4, brows=None, mouth=None, gap=0.2)
    curve(k.mouth, [(-0.12, -1.9, 4.5), (0, -1.92, 4.48), (0.12, -1.9, 4.5)], 0.02)

    # Tufted tail.
    curve(camel, [(0, 0.76, 3.0), (0, 0.95, 2.7), (0, 1.02, 2.35)], 0.05)
    for dx in (-0.05, 0, 0.05):
        ell(dark, (dx, 1.04, 2.2), (0.07, 0.07, 0.16))

    # Legs: knobbly knees, two-toed padded feet.
    for x, y in ((-0.6, -0.5), (0.6, -0.5), (-0.6, 0.5), (0.6, 0.5)):
        tube(camel, (x, y, 1.6), (x, y, 0.98), 0.17, 0.15)
        ell(camel, (x, y, 0.95), (0.22, 0.2, 0.2))
        ell(dark, (x, y - 0.12, 0.95), (0.12, 0.06, 0.1))
        tube(camel, (x, y, 0.92), (x, y, 0.3), 0.14, 0.13)
        for dx in (-0.1, 0.1):
            ell(dark, (x + dx, y - 0.12, 0.13), (0.12, 0.2, 0.13))
        ell(lip, (x, y - 0.05, 0.05), (0.24, 0.26, 0.05))
    return k.finish()


def glorbo_fruttodrillo():
    """A crocodile with a watermelon body. Wavy dark melon stripes, a cut slice on top (rind, red
    flesh and teardrop seeds) and a curly stem; a croc head with open jaws, pink gums, a tongue,
    two rows of teeth, nostril and eye bumps and snout scales; a long curving tail with ridge
    scutes; bent croc legs with scale bumps and claws."""
    from kit import surface
    k = Kit()
    melon, dark = k.part("Melon", rgb(80, 180, 80)), k.part("Dark", rgb(30, 95, 35))
    flesh, rind = k.part("Flesh", rgb(240, 70, 80)), k.part("Rind", rgb(235, 245, 200))
    seeds = k.part("Seeds", rgb(30, 25, 25))
    stem = k.part("Stem", rgb(120, 90, 50))
    croc, scales = k.part("Croc", rgb(60, 140, 60)), k.part("Scales", rgb(45, 110, 45))
    gums, tongue = k.part("Gums", rgb(235, 120, 135)), k.part("Tongue", rgb(225, 80, 100))
    claws = k.part("Claws", rgb(240, 235, 210))

    # Watermelon body with wavy stripes.
    c, r = (0, 0.4, 1.7), (1.25, 1.6, 1.05)
    ell(melon, c, r)
    for j in range(10):
        phi = math.radians(j * 36 + 18)
        if math.sin(phi) < -0.55:
            continue  # leave the belly plain
        pts = []
        for i in range(11):
            t = -0.92 + i * 0.184
            ang = phi + 0.13 * math.sin(t * 9 + j)
            sq = math.sqrt(max(0.0, 1 - t * t))
            d = (math.cos(ang) * sq, t, math.sin(ang) * sq)
            p, n = surface(c, r, d)
            pts.append(tuple(p + n * 0.02))
        curve(dark, pts, 0.08)
    # Cut slice on top.
    patch(rind, c, r, (0.2, 0.5, 1), (0.62, 0.52), depth=0.07)
    patch(flesh, c, r, (0.2, 0.5, 1), (0.52, 0.42), depth=0.07, lift=0.02)
    top, n = surface(c, r, (0.2, 0.5, 1))
    for a, rr in ((0, 0.25), (60, 0.28), (120, 0.25), (180, 0.27), (240, 0.24), (300, 0.27), (30, 0.1), (200, 0.12)):
        t = math.radians(a)
        q = top + Vector((math.cos(t) * rr, math.sin(t) * rr * 0.85, 0)) + n * 0.1
        ell(seeds, tuple(q), (0.035, 0.06, 0.03), rz=a + 90)
    curve(stem, [(0, 1.95, 2.25), (0, 2.08, 2.45), (0.12, 2.15, 2.55), (0.18, 2.05, 2.62)], 0.05)

    # Croc head with open jaws.
    ell(croc, (0, -1.3, 1.85), (0.75, 0.75, 0.6))
    ell(croc, (0, -2.45, 1.7), (0.55, 1.02, 0.22))
    ell(croc, (0, -2.3, 1.36), (0.48, 0.92, 0.15))
    ell(gums, (0, -2.35, 1.53), (0.47, 0.92, 0.08))
    ell(k.mouth, (0, -2.3, 1.52), (0.42, 0.85, 0.06))
    ell(tongue, (0, -2.25, 1.46), (0.25, 0.55, 0.05))
    for side in (-1, 1):
        for i in range(6):
            y = -1.85 - i * 0.27
            x = side * (0.45 - i * 0.03)
            cone(k.teeth, (x, y, 1.58), (x, y, 1.46), 0.05)
            if i < 5:
                cone(k.teeth, (x * 0.95, y - 0.13, 1.47), (x * 0.95, y - 0.13, 1.57), 0.042)
        ell(croc, (side * 0.15, -3.38, 1.86), 0.09)
        dot(seeds, (side * 0.15, -3.42, 1.93), (0.04, 0.03, 0.02))
        ell(croc, (side * 0.3, -1.45, 2.4), (0.25, 0.27, 0.23))
        for j in range(3):
            dot(scales, (side * 0.58, -1.2 - j * 0.22, 2.05), 0.08)
    for i in range(7):
        dot(scales, ((i % 2 - 0.5) * 0.28, -1.9 - i * 0.2, 1.9), (0.07, 0.08, 0.04))
    k.face(0, -1.72, 2.48, s=0.5, brows=-10, mouth=None, gap=0.3)

    # Long curving tail with ridge scutes.
    pts = [(0, 1.85, 1.45), (0, 2.55, 1.15), (0.22, 3.2, 0.85), (0.5, 3.75, 0.6), (0.75, 4.15, 0.45)]
    radii = [0.48, 0.38, 0.27, 0.17, 0.08]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        tube(croc, a, b, radii[i], radii[i + 1])
    for i in range(8):
        seg = min(int(i / 2), 3)
        q = Vector(pts[seg]).lerp(Vector(pts[seg + 1]), (i % 2) * 0.5 + 0.25)
        h = radii[seg] * 0.9
        cone(scales, (q.x, q.y, q.z + h - 0.05), (q.x, q.y + 0.06, q.z + h + 0.18 - i * 0.012), 0.08 - i * 0.005)

    # Bent croc legs with scales and claws.
    for side in (-1, 1):
        for y in (-0.5, 1.2):
            sh, el, ft = (side * 0.95, y, 1.15), (side * 1.32, y, 0.7), (side * 1.25, y - 0.12, 0.18)
            tube(croc, sh, el, 0.24, 0.2)
            tube(croc, el, ft, 0.2, 0.17)
            dot(scales, (side * 1.3, y - 0.12, 0.85), 0.08)
            ell(croc, (ft[0], ft[1] - 0.12, 0.12), (0.26, 0.34, 0.12))
            for dx in (-0.13, 0, 0.13):
                cone(claws, (ft[0] + dx, ft[1] - 0.42, 0.1), (ft[0] + dx, ft[1] - 0.55, 0.05), 0.04)
    return k.finish()


def trulimero_trulicina():
    """A fish with cat ears, standing on human legs. Brick rows of scales, a light belly, a dorsal
    fin, side fins and a forked tail with fin rays, gills, pink fish lips and rising bubbles, cat
    ears with tufts, a cat nose and three whiskers a side. Legs with knees, striped swim trunks and
    detailed sneakers."""
    from chars_legendary import fin
    from kit import at
    k = Kit()
    fish, fins = k.part("Fish", rgb(120, 165, 205)), k.part("Fins", rgb(85, 125, 170))
    rays = k.part("Rays", rgb(60, 95, 140))
    scale = k.part("Scales", rgb(100, 145, 190))
    belly = k.part("Belly", rgb(220, 235, 245))
    lips = k.part("Lips", rgb(240, 130, 150))
    bubbles = k.part("Bubbles", rgb(210, 240, 255), transparency=0.45)
    ears, skin = k.part("Ears", rgb(130, 130, 140)), k.part("Skin", SKIN)
    pink = k.part("Pink", rgb(255, 170, 180))
    trunks, white = k.part("Trunks", rgb(230, 60, 60)), k.part("White", rgb(250, 250, 250))
    shoes, soles = k.part("Shoes", rgb(240, 90, 80)), k.part("Soles", rgb(250, 250, 250))

    c, r = (0, 0.1, 3.0), (0.85, 1.5, 1.05)
    ell(fish, c, r)
    patch(belly, c, r, (0, -1, -0.45), (0.55, 0.6), depth=0.05)
    for row in range(5):  # brick rows of scales
        for col in range(5):
            for side in (-1, 1):
                y = -0.25 + col * 0.32 + (row % 2) * 0.16
                z = 0.55 - row * 0.25
                patch(scale, c, r, (side, y, z), 0.13, depth=0.03)

    # Fins with rays: dorsal, side fins, forked tail.
    side_plane = at(0, 0, 0, rz=90) @ at(0, 0, 0, rx=90)
    dorsal = [(-0.5, 0), (0.7, 0), (0.55, 0.45), (-0.1, 0.62), (-0.45, 0.3)]
    m = at(0, 0.05, 3.95) @ side_plane
    fin(fins, dorsal, 0.08, m)
    for u in (-0.3, 0.0, 0.3, 0.55):
        thin(rays, tuple(m @ Vector((u, 0.02, 0))), tuple(m @ Vector((u * 0.8, 0.5 - abs(u) * 0.3, 0))), 0.018, segments=5)
    tail = [(0, 0), (0.95, 0.8), (0.72, 0.18), (0.72, -0.18), (0.95, -0.8)]
    m = at(0, 1.5, 3.0) @ side_plane
    fin(fins, tail, 0.08, m)
    for v in (-0.55, -0.25, 0.25, 0.55):
        thin(rays, tuple(m @ Vector((0.1, v * 0.1, 0))), tuple(m @ Vector((0.85, v, 0))), 0.018, segments=5)
    for side in (-1, 1):
        mm = at(side * 0.82, -0.2, 2.75, ry=side * 30)
        fin(fins, [(0, -0.2), (0.5, 0.05), (0.55, 0.35), (0, 0.25)], 0.06, mm, mirror=side < 0)
        for i in range(2):  # gills
            y = -0.78 + i * 0.18
            curve(rays, [(side * 0.7, y, 3.3), (side * 0.77, y + 0.04, 3.0), (side * 0.72, y, 2.7)], 0.025)

    # Face: cat ears with tufts, nose, whiskers, fish lips, bubbles.
    for side in (-1, 1):
        cone(ears, (side * 0.45, -0.3, 3.8), (side * 0.62, -0.35, 4.48), 0.29)
        cone(pink, (side * 0.46, -0.43, 3.86), (side * 0.59, -0.46, 4.32), 0.15)
        for dx in (-0.04, 0.04):
            thin(white, (side * 0.6 + dx, -0.36, 4.4), (side * 0.66 + dx, -0.38, 4.62), 0.02, 0.008, segments=5)
        for w in (-1, 0, 1):
            thin(rays, (side * 0.25, -1.3, 2.98 + w * 0.05), (side * 0.85, -1.2, 3.0 + w * 0.16), 0.014, segments=6)
    cone(pink, (0, -1.4, 3.13), (0, -1.43, 3.03), 0.07)
    k.face(0, -1.25, 3.3, s=0.6, brows=-10, mouth="open", gap=0.3)
    torus(lips, (0, -1.32, 2.88), 0.17, 0.06, rx=90, sx=1.1, sy=0.9)
    for x, y, z, s in ((0.5, -1.55, 2.95, 0.07), (0.72, -1.65, 3.3, 0.1), (0.85, -1.7, 3.75, 0.13)):
        ell(bubbles, (x, y, z), s)

    # Legs, striped swim trunks, sneakers.
    for side in (-1, 1):
        x = side * 0.35
        tube(skin, (x, 0.1, 2.2), (x, 0.08, 1.2), 0.17, 0.16)
        ell(skin, (x, 0.05, 1.2), 0.18)
        tube(skin, (x, 0.08, 1.2), (x, 0.1, 0.4), 0.15, 0.14)
        cyl(trunks, (x, 0.1, 1.7), (x, 0.1, 2.25), 0.26, 0.28)
        for z in (1.85, 2.05):
            cyl(white, (x, 0.1, z), (x, 0.1, z + 0.07), 0.27 if z < 2 else 0.285)
        ell(shoes, (x, -0.05, 0.25), (0.25, 0.42, 0.2))
        ell(soles, (x, -0.05, 0.08), (0.27, 0.45, 0.08))
        ell(white, (x, -0.33, 0.22), (0.2, 0.15, 0.13))
        for j in range(2):
            thin(soles, (x - 0.1, -0.25 + j * 0.12, 0.42), (x + 0.1, -0.25 + j * 0.12, 0.42), 0.022)
    return k.finish()


def bobritto_bandito():
    """A beaver bandit. Cowboy hat with a pinched crown, curled brim and brass band with a star;
    a bandit mask with ties, round ears, cheek tufts, whiskers and split buck teeth; a polka-dot
    bandana; a bullet bandolier across the chest; a holster belt and a toy revolver (drum, barrel,
    hammer, grip); a loot sack with a drawstring and spilling coins; a paddle tail with crosshatch;
    cowboy boots with heels and star spurs."""
    from kit import shape
    k = Kit()
    fur, tail = k.part("Fur", rgb(140, 90, 50)), k.part("Tail", rgb(85, 55, 35))
    hatch = k.part("Hatch", rgb(65, 42, 28))
    hat, belly = k.part("Hat", rgb(30, 30, 35)), k.part("Belly", rgb(200, 160, 120))
    bandana, dots = k.part("Bandana", rgb(200, 50, 50)), k.part("Dots", rgb(250, 245, 240))
    belt, brass = k.part("Belt", rgb(90, 60, 35)), k.part("Brass", rgb(220, 180, 70))
    bag, gun = k.part("Bag", rgb(190, 165, 120)), k.part("Gun", rgb(60, 60, 70))
    boots = k.part("Boots", rgb(110, 70, 40))

    # Body, belly, holster belt, bandolier with bullets.
    ell(fur, (0, 0, 2.2), (1.0, 0.9, 1.1))
    ell(belly, (0, -0.45, 2.0), (0.7, 0.5, 0.8))
    torus(belt, (0, 0, 1.62), 0.98, 0.08, sy=0.9)
    box(brass, (0, -0.93, 1.62), (0.26, 0.05, 0.2))
    box(belt, (1.0, -0.15, 1.35), (0.14, 0.35, 0.5), rz=10)  # holster
    for i in range(9):
        t = i / 8
        x = -0.7 + t * 1.4
        z = 2.75 - t * 0.85
        rr = 1.0 * math.sqrt(max(0.0, 1 - ((z - 2.2) / 1.1) ** 2))
        y = -math.sqrt(max(0.0, (0.9 * rr) ** 2 - (x * 0.9) ** 2)) - 0.04
        ell(belt, (x, y, z), (0.12, 0.05, 0.08))
        cyl(brass, (x, y - 0.04, z - 0.08), (x, y - 0.04, z + 0.12), 0.035)

    # Head, ears, muzzle, nose, whiskers, buck teeth, cheek tufts.
    ell(fur, (0, -0.1, 3.55), (0.75, 0.7, 0.65))
    ell(belly, (0, -0.68, 3.33), (0.42, 0.22, 0.27))
    for side in (-1, 1):
        ell(fur, (side * 0.55, -0.05, 4.05), 0.19)
        ell(belly, (side * 0.55, -0.15, 4.05), (0.1, 0.05, 0.1))
        for j, dz in enumerate((0.05, -0.1)):
            cone(fur, (side * 0.68, -0.4, 3.35 + dz), (side * 0.92, -0.48, 3.3 + dz * 1.5), 0.1)
        for w in (-1, 0, 1):
            thin(hatch, (side * 0.2, -0.88, 3.3 + w * 0.04), (side * 0.62, -0.8, 3.33 + w * 0.12), 0.012, segments=6)
        box(k.teeth, (side * 0.065, -0.86, 3.12), (0.12, 0.06, 0.24))
    ell(hatch, (0, -0.9, 3.43), (0.1, 0.06, 0.07))
    # Bandit mask with ties.
    box(hat, (0, -0.55, 3.75), (1.3, 0.25, 0.22))
    for side in (-1, 1):
        curve(hat, [(side * 0.62, -0.45, 3.75), (side * 0.72, 0.1, 3.72), (side * 0.45, 0.65, 3.6), (side * 0.3, 0.8, 3.35)], 0.05)
    k.face(0, -0.72, 3.75, s=0.45, brows=25, mouth=None, gap=0.23)

    # Polka-dot bandana.
    cyl(bandana, (0, -0.05, 2.85), (0, -0.05, 3.05), 0.68, 0.62)
    cone(bandana, (0, -0.56, 2.95), (0, -0.72, 2.5), 0.2)
    for x, z in ((-0.35, 2.95), (0.3, 2.96), (0, 2.8), (-0.05, 2.65)):
        dot(dots, (x, -0.66 if abs(x) > 0.1 else -0.74, z), 0.04)

    # Cowboy hat: curled brim, pinched crown, brass band with a star.
    shape(hat, [(0, 4.1), (0.95, 4.1), (1.0, 4.16), (0.95, 4.2), (0, 4.2)], (0, -0.1, 0), sx=1.0, sy=0.85)
    for side in (-1, 1):
        ell(hat, (side * 0.9, -0.1, 4.28), (0.14, 0.62, 0.14))
    shape(hat, [(0, 4.15), (0.5, 4.15), (0.5, 4.5), (0.42, 4.72), (0.2, 4.78), (0, 4.72)], (0, -0.1, 0), sx=1.0, sy=0.85)
    ell(hatch, (0, -0.1, 4.78), (0.08, 0.3, 0.04))
    cyl(brass, (0, -0.1, 4.2), (0, -0.1, 4.32), 0.505, 0.5)
    for i in range(5):
        a = math.radians(90 + i * 72)
        cone(brass, (0, -0.55, 4.45), (math.cos(a) * 0.13, -0.56, 4.45 + math.sin(a) * 0.13), 0.045)

    # Arms; the right holds a toy revolver, the left a loot sack.
    for side in (-1, 1):
        tube(fur, (side * 0.85, -0.1, 2.6), (side * 1.25, -0.6, 2.2), 0.16)
        ell(fur, (side * 1.28, -0.65, 2.15), 0.17)
    gx = 1.3
    box(gun, (gx, -1.05, 2.3), (0.12, 0.65, 0.12))
    cyl(gun, (gx, -0.82, 2.22), (gx, -0.6, 2.22), 0.13)
    for i in range(6):
        t = math.radians(i * 60)
        dot(hatch, (gx + math.cos(t) * 0.09, -0.84, 2.22 + math.sin(t) * 0.09), 0.025)
    box(gun, (gx, -0.5, 2.38), (0.06, 0.1, 0.14), rx=-30)
    box(belt, (gx, -0.55, 2.0), (0.14, 0.2, 0.42), rx=-20)
    cyl(gun, (gx, -1.38, 2.3), (gx, -1.4, 2.3), 0.05)
    ell(bag, (-1.35, -0.55, 1.75), (0.4, 0.37, 0.44))
    torus(belt, (-1.35, -0.55, 2.12), 0.14, 0.04)
    cone(bag, (-1.35, -0.55, 2.12), (-1.35, -0.55, 2.4), 0.2)
    box(hatch, (-1.35, -0.92, 1.75), (0.06, 0.02, 0.3))
    curve(hatch, [(-1.27, -0.92, 1.86), (-1.38, -0.93, 1.82), (-1.3, -0.93, 1.72), (-1.42, -0.92, 1.66)], 0.025)
    for x, y in ((-1.1, -0.9), (-1.0, -0.7), (-1.2, -1.05)):
        cyl(brass, (x, y, 0.0), (x, y, 0.04), 0.1)

    # Paddle tail with crosshatch.
    ell(tail, (0, 1.05, 1.4), (0.5, 0.78, 0.12), rx=-30)
    for i in (-2, -1, 0, 1, 2):
        y = 1.05 + i * 0.25
        box(hatch, (0, y, 1.4 + (y - 1.05) * 0.58 + 0.1), (0.8, 0.03, 0.02), rx=-30)
    for x in (-0.3, -0.1, 0.1, 0.3):
        box(hatch, (x, 1.05, 1.5), (0.03, 1.3, 0.02), rx=-30)

    # Legs and cowboy boots with heels and star spurs.
    for side in (-1, 1):
        x = side * 0.45
        tube(fur, (x, 0, 1.3), (x, 0, 0.55), 0.2, 0.18)
        cyl(boots, (x, 0, 0.15), (x, 0, 0.75), 0.21, 0.23)
        ell(boots, (x, -0.25, 0.15), (0.21, 0.36, 0.15))
        box(hatch, (x, 0.12, 0.06), (0.22, 0.18, 0.12))
        for i in range(5):
            a = math.radians(i * 72)
            cone(brass, (x, 0.3, 0.2), (x + math.cos(a) * 0.1, 0.3, 0.2 + math.sin(a) * 0.1), 0.03)
        thin(brass, (x, 0.2, 0.2), (x, 0.3, 0.2), 0.02)
    return k.finish()


def il_cacto_hipopotamo():
    """A barrel cactus with a hippo's head, in brown oxford shoes. Twelve ribs with golden
    spike clusters, one bent arm with a yellow flower and one arm of prickly-pear pads with pink
    fruit. Hippo head: wide muzzle with nostril bumps, a big open mouth with a tongue and lower
    tusks, eyes on top bumps, stubble, little ears and blush. Spiky cactus legs; oxford shoes
    with laces and stitching."""
    from chars_legendary import ribbed
    from mathutils import Vector
    k = Kit()
    cactus, spikes = k.part("Cactus", rgb(70, 150, 70)), k.part("Spikes", rgb(250, 215, 110))
    ribs = k.part("Ribs", rgb(50, 120, 55))
    areole = k.part("Areole", rgb(255, 255, 245))
    hippo, shoes = k.part("Hippo", rgb(160, 145, 170)), k.part("Shoes", rgb(140, 90, 50))
    sole = k.part("Sole", rgb(70, 45, 30))
    pink, flower = k.part("Pink", rgb(225, 170, 190)), k.part("Flower", rgb(255, 210, 60))
    inside, fruit = k.part("Inside", rgb(200, 90, 110)), k.part("Fruit", rgb(220, 60, 140))

    # Barrel cactus body with areoles and golden spike clusters.
    ribbed(cactus, 0, 0, [(0, 1.2), (0.75, 1.25), (0.97, 1.6), (1.04, 2.2), (1.0, 2.9), (0.82, 3.25), (0, 3.38)], 1.05, 12, 0.06)
    for kk in range(12):
        a = kk * math.pi / 6
        if abs(math.sin(a) + 1) < 0.15:
            continue  # keep the front middle clear
        d = Vector((math.cos(a), math.sin(a), 0))
        for j, z in enumerate((1.7, 2.3, 2.9)):
            if (j + kk) % 2:
                continue
            cc = d * 1.1 + Vector((0, 0, z))
            dot(areole, tuple(cc), 0.07)
            for spread in (-0.4, 0, 0.4):
                tip = cc + (d + Vector((-d.y, d.x, 0)) * spread + Vector((0, 0, 0.3))).normalized() * 0.32
                cone(spikes, tuple(cc), tuple(tip), 0.03)

    # Left arm bending up with a flower; right arm of prickly-pear pads with fruit.
    tube(cactus, (-0.95, 0, 2.2), (-1.42, 0, 2.2), 0.24)
    tube(cactus, (-1.42, 0, 2.2), (-1.42, 0, 2.95), 0.24, 0.22)
    for a in (45, 135, 225, 315):
        t = math.radians(a)
        thin(ribs, (-1.42 + math.cos(t) * 0.23, math.sin(t) * 0.23, 2.35), (-1.42 + math.cos(t) * 0.21, math.sin(t) * 0.21, 2.9), 0.03)
    for i in range(8):
        t = math.radians(i * 45)
        ell(flower, (-1.42 + math.cos(t) * 0.15, math.sin(t) * 0.15, 3.18), (0.13, 0.07, 0.04), rz=i * 45)
    dot(spikes, (-1.42, 0, 3.22), 0.07)
    for c, rz, s in (((1.3, -0.05, 2.35), 15, 1.0), ((1.62, -0.1, 2.95), -20, 0.8)):
        ell(cactus, c, (0.42 * s, 0.1, 0.5 * s), ry=rz)
        for dx, dz in ((-0.15, 0.1), (0.12, -0.15), (0.05, 0.25), (-0.1, -0.25)):
            dot(areole, (c[0] + dx * s, c[1] - 0.1, c[2] + dz * s), 0.04)
    for dx in (-0.15, 0.12):
        ell(fruit, (1.62 + dx, -0.1, 3.42), (0.1, 0.09, 0.14))

    # Hippo head.
    ell(hippo, (0, -0.1, 4.0), (1.0, 0.85, 0.75))
    ell(hippo, (0, -0.8, 3.65), (0.92, 0.55, 0.55))
    for side in (-1, 1):
        ell(hippo, (side * 0.32, -1.0, 4.05), (0.18, 0.18, 0.13))
        ell(k.pupil, (side * 0.32, -1.1, 4.13), (0.06, 0.04, 0.03), rz=side * 25)
        ell(hippo, (side * 0.32, -0.42, 4.5), 0.2)
        ell(hippo, (side * 0.62, 0.05, 4.68), (0.18, 0.12, 0.2))
        ell(pink, (side * 0.62, -0.03, 4.68), (0.1, 0.06, 0.12))
        dot(pink, (side * 0.62, -1.05, 3.62), (0.15, 0.06, 0.09))
        for j in range(3):
            dot(sole, (side * (0.15 + j * 0.1), -1.3, 3.72 - j * 0.04), 0.02)
        cone(k.teeth, (side * 0.38, -1.25, 3.3), (side * 0.36, -1.27, 3.55), 0.07)
        cone(k.teeth, (side * 0.15, -1.3, 3.53), (side * 0.15, -1.31, 3.44), 0.04)
    ell(inside, (0, -1.24, 3.42), (0.58, 0.09, 0.16))
    ell(k.mouth, (0, -1.28, 3.43), (0.5, 0.06, 0.11))
    ell(pink, (0, -1.27, 3.36), (0.25, 0.06, 0.06))
    k.face(0, -0.8, 4.42, s=0.48, brows=-6, mouth=None, gap=0.32)

    # Legs with little spikes, oxford shoes with laces and stitching.
    for side in (-1, 1):
        x = side * 0.45
        tube(cactus, (x, 0, 1.4), (x, 0, 0.4), 0.22, 0.2)
        for z in (0.7, 1.05):
            cone(spikes, (x + side * 0.2, 0, z), (x + side * 0.38, -0.05, z + 0.08), 0.03)
        ell(shoes, (x, -0.15, 0.24), (0.27, 0.45, 0.2))
        ell(sole, (x, -0.15, 0.07), (0.29, 0.47, 0.07))
        curve(sole, [(x - 0.2, -0.38, 0.25), (x, -0.5, 0.3), (x + 0.2, -0.38, 0.25)], 0.018)
        for j in range(3):
            y = -0.35 + j * 0.12
            thin(spikes, (x - 0.12, y, 0.42 - j * 0.01), (x + 0.12, y, 0.42 - j * 0.01), 0.022)
    return k.finish()


def ta_ta_ta_sahur():
    """A stovetop kettle on wooden legs. Kettle body with a base ring and a red band, a domed lid
    with a wooden knob, a curved tapered spout with a red whistle and flap, curling steam, a wooden
    handle with metal brackets and grain, and highlights. Wooden stick arms tapping a drumstick,
    knotted wooden legs with metal foot caps."""
    from kit import shape
    k = Kit()
    metal, lid = k.part("Metal", rgb(200, 200, 210)), k.part("Lid", rgb(160, 160, 175))
    shine = k.part("Shine", rgb(245, 248, 255))
    band = k.part("Band", rgb(220, 60, 50))
    whistle = k.part("Whistle", rgb(220, 60, 50))
    steam = k.part("Steam", rgb(250, 250, 250), transparency=0.3)
    wood, grain = k.part("Wood", rgb(140, 90, 50)), k.part("Grain", rgb(105, 65, 35))

    # Kettle body, base ring, red band, highlights.
    shape(metal, [(0, 1.45), (0.95, 1.45), (1.2, 1.6), (1.3, 1.9), (1.28, 2.4), (1.15, 2.9), (0.95, 3.3), (0.75, 3.5),
                  (0, 3.5)], (0, 0, 0))
    torus(lid, (0, 0, 1.6), 1.18, 0.07)
    torus(band, (0, 0, 1.82), 1.27, 0.06)
    torus(band, (0, 0, 1.97), 1.3, 0.03)
    curve(shine, [(-0.9, -0.75, 3.0), (-1.05, -0.55, 2.6), (-1.1, -0.38, 2.2)], 0.05)
    dot(shine, (-0.7, -0.92, 3.1), 0.06)

    # Lid with a wooden knob.
    shape(lid, [(0, 3.45), (0.78, 3.45), (0.8, 3.52), (0.62, 3.7), (0.28, 3.8), (0, 3.82)], (0, 0, 0))
    cyl(metal, (0, 0, 3.8), (0, 0, 3.92), 0.08)
    ell(wood, (0, 0, 4.02), (0.16, 0.16, 0.12))
    curve(grain, [(-0.1, -0.12, 4.02), (0, -0.15, 4.05), (0.1, -0.12, 4.02)], 0.015)

    # Curved spout with a whistle, flap and steam.
    pts = [(0.95, -0.3, 2.2), (1.45, -0.45, 2.45), (1.75, -0.55, 2.8), (1.92, -0.6, 3.12)]
    radii = [0.3, 0.22, 0.16, 0.12]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        tube(metal, a, b, radii[i], radii[i + 1])
    cyl(whistle, (1.88, -0.58, 3.05), (2.02, -0.63, 3.24), 0.15, 0.13)
    box(whistle, (2.0, -0.45, 3.2), (0.06, 0.25, 0.04), rx=20)
    dot(lid, (2.03, -0.63, 3.26), 0.05)
    for i, ph in enumerate((0, 2)):
        pts = [(2.05 + 0.06 * math.sin(ph + t * 0.7) + t * 0.025, -0.63, 3.32 + t * 0.09) for t in range(11)]
        curve(steam, pts, 0.07 - i * 0.015)

    # Wooden handle with metal brackets and grain.
    torus(wood, (0, 0, 3.6), 0.9, 0.09, rx=90)
    for side in (-1, 1):
        box(lid, (side * 0.86, 0, 3.42), (0.12, 0.2, 0.2))
        dot(shine, (side * 0.86, -0.11, 3.42), 0.03)
    for a in range(30, 160, 25):
        t = math.radians(a)
        dot(grain, (math.cos(t) * 0.9, -0.09, 3.6 + math.sin(t) * 0.9), (0.08, 0.02, 0.02))

    k.face(0, -1.2, 2.8, s=0.62, brows=18, mouth=None, gap=0.34)
    ell(k.mouth, (0, -1.25, 2.4), (0.24, 0.1, 0.17))
    box(k.teeth, (0, -1.31, 2.52), (0.3, 0.05, 0.07))

    # Stick arms tapping a drumstick.
    for side in (-1, 1):
        sh, el, hand = (side * 1.25, -0.1, 2.5), (side * 1.55, -0.45, 2.15), (side * 1.4, -0.85, 2.0)
        tube(wood, sh, el, 0.08)
        tube(wood, el, hand, 0.08, 0.07)
        ell(wood, hand, 0.14)
        for j in range(2):
            dot(grain, (sh[0] + side * (0.1 + j * 0.12), sh[1] - 0.12 - j * 0.12, sh[2] - 0.1 - j * 0.1), 0.03)
    thin(wood, (-1.4, -0.85, 2.0), (-0.95, -1.4, 2.35), 0.05, 0.04)
    ell(grain, (-0.93, -1.42, 2.37), 0.08)

    # Knotted wooden legs with metal foot caps.
    for side in (-1, 1):
        x = side * 0.45
        tube(wood, (x, 0, 1.6), (x, 0, 0.35), 0.2, 0.19)
        bark = Vector((x + side * 0.18, -0.1, 0.95))
        torus(grain, tuple(bark), 0.07, 0.025, ry=90)
        for z in (0.6, 1.25):
            thin(grain, (x - 0.06, -0.19, z), (x + 0.05, -0.19, z + 0.2), 0.02, segments=6)
        ell(wood, (x, -0.15, 0.2), (0.25, 0.36, 0.18))
        ell(lid, (x, -0.38, 0.17), (0.2, 0.13, 0.13))
    return k.finish()


def burbaloni_dogolini():
    """A puppy with long floppy ears on a round coconut body. Hairy coconut shell with fibre
    strands, three coconut 'eyes' on the back, a cracked top showing white coconut and a palm
    sprout. A domed head with a forehead tuft, a light muzzle with cheek puffs, a shiny nose, a
    happy open mouth with the tongue out, eyebrow dots and long wavy ears. A studded collar with a
    bone-shaped tag, a fluffy wagging tail, paws with toe lines and pink pads."""
    from kit import surface
    k = Kit()
    coat, head = k.part("Coat", rgb(125, 85, 55)), k.part("Head", rgb(235, 205, 155))
    fibre = k.part("Fibre", rgb(95, 62, 38))
    meat = k.part("Meat", rgb(250, 248, 240))
    palm = k.part("Palm", rgb(80, 170, 70))
    ears, spot = k.part("Ears", rgb(150, 100, 60)), k.part("Spot", rgb(190, 140, 90))
    muzzle = k.part("Muzzle", rgb(250, 235, 210))
    collar, tag = k.part("Collar", rgb(60, 130, 220)), k.part("Tag", rgb(240, 200, 60))
    tongue, pads = k.part("Tongue", rgb(240, 110, 120)), k.part("Pads", rgb(240, 150, 160))

    # Hairy coconut body.
    c, r = (0, 0.2, 1.6), (1.2, 1.2, 1.05)
    ell(coat, c, r)
    for i in range(22):
        a = math.radians(i * 16.4 + 7)
        pts = []
        for j in range(4):
            el = -0.2 + j * 0.28 + (i % 3) * 0.08
            d = (math.cos(a + j * 0.12) * math.cos(el), math.sin(a + j * 0.12) * math.cos(el), math.sin(el))
            p, n = surface(c, r, d)
            pts.append(tuple(p + n * 0.02))
        curve(fibre, pts, 0.03, segments=5)
    for dx, dz in ((-0.18, 0.1), (0.18, 0.1), (0, -0.15)):
        p, n = surface(c, r, (dx, 1, 0.35 + dz))
        ell(fibre, tuple(p), (0.1, 0.05, 0.1))
    # Cracked top with coconut flesh and a palm sprout.
    top, n = surface(c, r, (0.3, 0.6, 1))
    ell(meat, tuple(top + n * 0.01), (0.32, 0.26, 0.06))
    for i in range(6):
        a = math.radians(i * 60)
        cone(coat, tuple(top + Vector((math.cos(a) * 0.32, math.sin(a) * 0.26, 0.02))),
             tuple(top + Vector((math.cos(a) * 0.38, math.sin(a) * 0.31, 0.12))), 0.05)
    thin(palm, tuple(top), tuple(top + Vector((0, 0, 0.35))), 0.035)
    for a in (0, 120, 240):
        t = math.radians(a)
        tip = top + Vector((math.cos(t) * 0.35, math.sin(t) * 0.35, 0.3))
        curve(palm, [tuple(top + Vector((0, 0, 0.35))), tuple(top + Vector((math.cos(t) * 0.2, math.sin(t) * 0.2, 0.45))), tuple(tip)], 0.05)

    # Head, tuft, muzzle, nose, mouth, tongue, ears.
    hc, hr = (0, -0.55, 2.95), (0.85, 0.75, 0.75)
    ell(head, hc, hr)
    patch(spot, hc, hr, (0.6, -0.5, 0.5), 0.27, depth=0.04)
    for x, lean in ((-0.1, -12), (0, 0), (0.1, 12)):
        cone(spot, (x, -0.55, 3.6), (x + lean / 100, -0.62, 3.88), 0.09)
    ell(muzzle, (0, -1.15, 2.68), (0.45, 0.36, 0.33))
    for side in (-1, 1):
        ell(muzzle, (side * 0.2, -1.3, 2.68), (0.18, 0.14, 0.15))
        for j in range(3):
            dot(spot, (side * (0.12 + j * 0.07), -1.43, 2.75 - j * 0.03), 0.018)
        dot(spot, (side * 0.2, -1.28, 3.42), (0.08, 0.04, 0.05))
    ell(k.pupil, (0, -1.5, 2.83), (0.16, 0.09, 0.12))
    dot(muzzle, (-0.05, -1.59, 2.88), 0.035)
    ell(k.mouth, (0, -1.4, 2.47), (0.18, 0.06, 0.09))
    ell(tongue, (0.03, -1.47, 2.36), (0.1, 0.05, 0.13))
    thin(pads, (0.03, -1.52, 2.42), (0.03, -1.52, 2.28), 0.01, segments=4)
    k.face(0, -1.22, 3.15, s=0.5, brows=None, mouth=None, gap=0.28)
    for side in (-1, 1):
        pts = [(side * 0.75, -0.4, 3.2), (side * 0.98, -0.32, 2.85), (side * 1.02, -0.3, 2.45), (side * 0.95, -0.35, 2.1)]
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            tube(ears, a, b, 0.17 + i * 0.03, 0.2 + i * 0.03)
        ell(ears, (side * 0.93, -0.35, 2.02), (0.22, 0.14, 0.14))
        ell(spot, (side * 0.85, -0.45, 2.6), (0.08, 0.06, 0.35), ry=side * 10)

    # Studded collar with a bone-shaped tag.
    torus(collar, (0, -0.3, 2.3), 0.63, 0.09, rx=-25)
    for i in range(8):
        a = math.radians(200 + i * 20)
        dot(tag, (math.cos(a) * 0.68, -0.3 + math.sin(a) * 0.62 * 0.9, 2.3 + math.sin(a) * 0.62 * 0.42 * -1 * 0.5), 0.035)
    box(tag, (0, -0.96, 2.08), (0.2, 0.04, 0.08))
    for side in (-1, 1):
        for dz in (-0.04, 0.04):
            dot(tag, (side * 0.11, -0.96, 2.08 + dz), 0.045)

    # Fluffy wagging tail.
    curve(coat, [(0, 1.3, 1.7), (0.15, 1.55, 2.0), (0.1, 1.65, 2.35)], 0.1)
    for dx, dz, s in ((0.1, 2.45, 0.14), (0.02, 2.4, 0.1), (0.18, 2.38, 0.1)):
        dot(spot, (dx, 1.67, dz), s)

    # Paws with toe lines and pink pads.
    for x, y in ((-0.55, -0.4), (0.55, -0.4), (-0.55, 0.7), (0.55, 0.7)):
        tube(head, (x, y, 0.9), (x, y, 0.28), 0.2, 0.19)
        ell(head, (x, y - 0.1, 0.16), (0.24, 0.3, 0.16))
        for dx in (-0.08, 0.08):
            thin(spot, (x + dx, y - 0.36, 0.2), (x + dx, y - 0.3, 0.3), 0.015, segments=4)
        if y < 0:
            for dx in (-0.1, 0, 0.1):
                dot(pads, (x + dx, y - 0.38, 0.12), (0.045, 0.02, 0.04))
    return k.finish()


def espressona_signora():
    """An espresso cup lady. Cup with a flared lip, gold rim and handle; crema with a latte heart;
    a tilted wide-brim hat with a ribbon band, bow, flower and feather plume; two strands of
    pearls with a drop pendant, pearl earrings, red lips, lashes, blush and a beauty mark; a
    pleated flared skirt with a saucer belt and gold buckle; long gloves; a structured handbag with
    a gold clasp; stiletto heels with ankle straps and bows."""
    from kit import shape
    k = Kit()
    cup, coffee = k.part("Cup", WHITE), k.part("Coffee", rgb(90, 55, 30))
    crema = k.part("Crema", rgb(200, 150, 90))
    gold = k.part("Gold", rgb(235, 190, 70))
    hat, ribbon = k.part("Hat", rgb(60, 25, 25)), k.part("Ribbon", rgb(200, 60, 90))
    skirt, pleat = k.part("Skirt", rgb(110, 60, 40)), k.part("Pleat", rgb(90, 48, 32))
    feather, pearls = k.part("Feather", rgb(240, 120, 160)), k.part("Pearls", rgb(250, 245, 235))
    bag, lips = k.part("Bag", rgb(200, 60, 80)), k.part("Lips", rgb(210, 40, 60))
    gloves = k.part("Gloves", rgb(250, 250, 250))
    skin, heels = k.part("Skin", SKIN), k.part("Heels", BLACK)

    # Cup, gold rim, handle, crema with a heart.
    shape(cup, [(0, 2.62), (0.72, 2.62), (0.78, 2.7), (0.86, 3.2), (0.93, 3.9), (1.0, 4.2), (1.02, 4.25),
                (0.95, 4.25), (0.92, 4.18), (0, 4.18)], (0, 0, 0))
    torus(gold, (0, 0, 4.24), 0.99, 0.03)
    torus(gold, (0, 0, 2.66), 0.76, 0.03)
    curve(cup, [(0.88, 0, 3.85), (1.3, 0, 3.8), (1.4, 0, 3.45), (1.25, 0, 3.12), (0.86, 0, 3.08)], 0.09)
    cyl(coffee, (0, 0, 4.16), (0, 0, 4.22), 0.92)
    ell(crema, (0, 0, 4.22), (0.82, 0.82, 0.04))
    for side in (-1, 1):
        ell(coffee, (0.3 + side * 0.08, -0.25, 4.26), (0.1, 0.1, 0.02))
    cone(coffee, (0.3, -0.33, 4.26), (0.3, -0.5, 4.25), 0.13)

    # Tilted wide-brim hat with ribbon, bow, flower and feather plume.
    tilt = dict(rx=-8, ry=10)
    ell(hat, (0.15, 0.1, 4.3), (1.15, 1.1, 0.05), **tilt)
    ell(hat, (0.18, 0.12, 4.52), (0.45, 0.42, 0.28), **tilt)
    torus(ribbon, (0.17, 0.12, 4.4), 0.45, 0.06, **tilt)
    for side in (-1, 1):
        ell(ribbon, (0.62 + side * 0.13, 0.05, 4.45), (0.14, 0.06, 0.09), rz=side * 25)
    dot(ribbon, (0.62, 0.02, 4.45), 0.06)
    for i in range(5):
        a = math.radians(i * 72)
        ell(feather, (0.3 + math.cos(a) * 0.08, -0.32 + math.sin(a) * 0.05, 4.48), (0.07, 0.04, 0.05))
    dot(gold, (0.3, -0.34, 4.48), 0.04)
    pts = [(0.5, 0.25, 4.55), (0.62, 0.42, 4.95), (0.55, 0.52, 5.3), (0.4, 0.55, 5.55)]
    curve(feather, pts, 0.03)
    for i in range(1, 8):
        t = i / 8
        seg = min(int(t * 3), 2)
        q = Vector(pts[seg]).lerp(Vector(pts[seg + 1]), t * 3 - seg)
        for side in (-1, 1):
            thin(feather, tuple(q), (q.x + side * 0.15, q.y + 0.05, q.z - 0.05), 0.025, 0.01, segments=5)

    # Face: lashes, red lips, blush, beauty mark, pearl earrings.
    k.face(0, -0.86, 3.65, s=0.58, brows=-15, mouth=None, gap=0.28)
    for side in (-1, 1):
        dot(feather, (side * 0.45, -0.8, 3.3), (0.1, 0.03, 0.06))
        for j in range(3):
            thin(k.pupil, (side * (0.22 + j * 0.06), -0.95, 3.88), (side * (0.25 + j * 0.09), -0.97, 3.98), 0.012, segments=6)
        ell(lips, (side * 0.07, -0.9, 3.3), (0.1, 0.04, 0.05))
        dot(pearls, (side * 0.92, -0.05, 3.5), 0.05)
        dot(pearls, (side * 0.93, -0.06, 3.38), 0.07)
    ell(lips, (0, -0.9, 3.23), (0.13, 0.04, 0.05))
    dot(k.pupil, (0.3, -0.88, 3.35), 0.02)

    # Two strands of pearls with a drop pendant.
    for strand, (rad, sag) in enumerate(((0.86, 0.06), (0.88, 0.13))):
        for i in range(11):
            a = math.radians(215 + i * 11)
            dot(pearls, (math.cos(a) * rad, math.sin(a) * rad, 3.1 - math.sin(math.radians(i * 18)) * sag), 0.055 - strand * 0.008)
    dot(gold, (0, -0.9, 2.93), 0.05)

    # Pleated flared skirt, saucer belt with a gold buckle.
    cyl(skirt, (0, 0, 2.25), (0, 0, 2.75), 1.3, 0.75)
    for i in range(16):
        a = math.radians(i * 22.5)
        thin(pleat, (math.cos(a) * 0.76, math.sin(a) * 0.76, 2.74), (math.cos(a) * 1.3, math.sin(a) * 1.3, 2.27), 0.03)
    cyl(cup, (0, 0, 2.72), (0, 0, 2.82), 0.88, 0.82)
    box(gold, (0, -0.86, 2.77), (0.22, 0.05, 0.12))

    # Arms with long gloves; the left holds a handbag.
    for side in (-1, 1):
        tube(skin, (side * 0.85, 0, 3.25), (side * 1.05, -0.1, 2.95), 0.11)
        tube(gloves, (side * 1.05, -0.1, 2.95), (side * 1.28, -0.2, 2.5), 0.12, 0.11)
        ell(gloves, (side * 1.3, -0.22, 2.42), 0.13)
    box(bag, (-1.32, -0.25, 2.12), (0.45, 0.18, 0.34))
    box(ribbon, (-1.32, -0.35, 2.22), (0.46, 0.04, 0.16))
    box(gold, (-1.32, -0.38, 2.17), (0.08, 0.02, 0.06))
    torus(bag, (-1.32, -0.25, 2.35), 0.14, 0.025, rx=90)

    # Legs and stiletto heels with straps and bows.
    for side in (-1, 1):
        x = side * 0.3
        tube(skin, (x, 0, 2.4), (x, 0, 0.42), 0.15, 0.12)
        ell(heels, (x, -0.14, 0.24), (0.15, 0.3, 0.1), rx=-15)
        thin(heels, (x, 0.12, 0.3), (x, 0.14, 0.02), 0.035, 0.02)
        torus(heels, (x, 0, 0.45), 0.125, 0.025)
        for s2 in (-1, 1):
            ell(ribbon, (x + s2 * 0.06, -0.35, 0.3), (0.06, 0.03, 0.04))
    return k.finish()


CHARACTERS = {f.__name__: f for f in (
    girafa_celestre, frigo_camello, glorbo_fruttodrillo, trulimero_trulicina, bobritto_bandito,
    il_cacto_hipopotamo, ta_ta_ta_sahur, burbaloni_dogolini, espressona_signora,
)}
