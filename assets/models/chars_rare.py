"""Rare brainrots (see kit.py for the building blocks)."""
import math

from kit import Kit, at, sphere, box, cone, curve, cyl, dot, ell, ell_stripes, patch, rgb, shape, thin, torus, tube

FLAT_CONE = [(0, 0), (1, 0), (0, 1)]
COCONUT, COCONUT_DARK = rgb(120, 80, 50), rgb(70, 45, 30)
GRAY = rgb(150, 150, 160)


def peel_flaps(p, z, radius, count=3, start=-30, tilt=-35):
    for i in range(count):
        a = start + i * 360 / count
        r = math.radians(a)
        ell(p, (math.cos(r) * radius, math.sin(r) * radius, z), (0.4, 0.12, 0.6), rx=tilt, rz=a + 90)


def bananita_dolfinita():
    """A dolphin sitting in a banana peel, walking on banana legs. Ribbed speckled peel with a
    brown stem tip and three peel strips curling out (yellow outside, cream inside); a smooth
    dolphin with a white belly, a beak with a smile and blush, a swept dorsal fin, flippers,
    a blowhole with a little water spout, and banana legs with dark tips for feet."""
    from chars_legendary import fin, strip
    from kit import lathe, surface
    from mathutils import Vector
    k = Kit()
    dolphin, belly = k.part("Dolphin", rgb(120, 170, 230)), k.part("Belly", rgb(220, 235, 250))
    dark = k.part("Dark", rgb(90, 135, 200))
    peel, inner = k.part("Peel", rgb(255, 225, 60)), k.part("Inside", rgb(255, 245, 190))
    tip = k.part("Tip", rgb(110, 80, 40))
    blush = k.part("Blush", rgb(255, 160, 180))
    water = k.part("Water", rgb(150, 210, 255), transparency=0.35)

    # Ribbed banana peel cup with speckles and a stem tip.
    peel.add(*lathe([(0, 1.15), (0.5, 1.18), (0.66, 1.35), (0.8, 1.9), (0.95, 2.5), (0.9, 2.55), (0, 2.55)], 10), at(0, 0, 0))
    for i in range(5):
        a = math.radians(i * 72 + 18)
        curve(peel, [(math.cos(a) * 0.66, math.sin(a) * 0.66, 1.35), (math.cos(a) * 0.97, math.sin(a) * 0.97, 2.5)], 0.035)
    for a, z in ((30, 1.6), (150, 2.0), (250, 1.5), (320, 2.2), (200, 2.3), (90, 1.75), (280, 1.95)):
        t = math.radians(a)
        rr = 0.66 + (z - 1.35) / 1.15 * 0.29 + 0.01
        ell(tip, (math.cos(t) * rr, math.sin(t) * rr, z), (0.06, 0.06, 0.04))
    cyl(tip, (0, 0, 1.2), (0, 0, 1.0), 0.22, 0.14)
    profile = [(0.9, 2.45), (1.02, 2.8), (1.25, 2.92), (1.45, 2.75), (1.55, 2.38), (1.6, 1.95)]
    widths = [0.95, 0.85, 0.75, 0.6, 0.45, 0.28]
    for a in (30, 150, 270):
        t = math.radians(a)
        d = Vector((math.cos(t), math.sin(t), 0))
        pts = [tuple(d * r + Vector((0, 0, z))) for r, z in profile]
        strip(peel, pts, widths, 0.05, tuple(d + Vector((0, 0, 0.6))), 0.03)
        strip(inner, pts, [w * 0.9 for w in widths], 0.03, tuple(d + Vector((0, 0, 0.6))), -0.02)
        ell(tip, tuple(Vector(pts[-1]) + Vector((0, 0, -0.03))), (0.09, 0.09, 0.06))

    # Dolphin body, belly, beak, smile.
    c, r = (0, 0, 3.0), (0.75, 0.75, 1.2)
    ell(dolphin, c, r)
    patch(belly, c, r, (0, -1, -0.2), (0.55, 0.8), depth=0.05)
    tube(dolphin, (0, -0.55, 3.25), (0, -1.38, 3.08), 0.3, 0.19)
    ell(belly, (0, -1.0, 2.98), (0.22, 0.38, 0.1))
    curve(k.mouth, [(-0.22, -1.1, 3.06), (-0.1, -1.3, 2.99), (0.1, -1.3, 2.99), (0.22, -1.1, 3.06)], 0.03)
    for side in (-1, 1):
        dot(blush, (side * 0.32, -0.95, 3.25), (0.1, 0.04, 0.06))
    k.face(0, -0.65, 3.65, s=0.5, brows=-10, mouth=None, gap=0.26)

    # Dorsal fin, flippers, blowhole and spout.
    side_plane = at(0, 0, 0, rz=90) @ at(0, 0, 0, rx=90)
    fin(dark, [(-0.3, 0), (0.4, 0), (0.6, 0.65), (0.35, 0.6), (0.0, 0.25)], 0.1, at(0, 0.45, 3.55, rx=-20) @ side_plane)
    for side in (-1, 1):
        fin(dolphin, [(0, -0.2), (0.45, 0.1), (0.6, 0.45), (0.4, 0.4), (0, 0.2)], 0.08,
            at(side * 0.7, -0.15, 2.85, ry=side * -35), mirror=side < 0)
    p, n = surface(c, r, (0, 0.05, 1))
    ell(dark, tuple(p), (0.08, 0.06, 0.03))
    for i, (dx, dz, s) in enumerate(((0, 0.25, 0.07), (-0.08, 0.45, 0.09), (0.08, 0.45, 0.09), (-0.15, 0.6, 0.07), (0.15, 0.6, 0.07))):
        ell(water, (p.x + dx, p.y, p.z + dz), s)

    # Banana legs with dark tips for feet.
    for side in (-1, 1):
        x = side * 0.3
        tube(peel, (x, 0, 1.4), (x, -0.05, 0.3), 0.15, 0.17)
        ell(tip, (x, -0.12, 0.18), (0.2, 0.26, 0.17))
        thin(peel, (x - 0.12, -0.02, 0.9), (x - 0.13, -0.04, 0.4), 0.025)
    return k.finish()


def blueberrinni_octopussini():
    """A blueberry octopus. Glossy berry with a dusty bloom and a highlight, a star-shaped crown
    with a stem and two leaves, a tiny pair of blueberries by the crown; eight tapered arms that
    curl into spirals with two rows of sucker rings; shiny eyes, an open smile with a tongue,
    blush and freckles."""
    from chars_legendary import fin
    from kit import surface, torus_shape, between
    from mathutils import Matrix, Vector
    k = Kit()
    berry, crown = k.part("Berry", rgb(60, 80, 190)), k.part("Crown", rgb(40, 90, 50))
    bloom = k.part("Bloom", rgb(110, 130, 220))
    shine = k.part("Shine", rgb(200, 215, 255))
    leaf = k.part("Leaf", rgb(90, 170, 70))
    arms, suckers = k.part("Arms", rgb(150, 90, 200)), k.part("Suckers", rgb(225, 180, 240))
    blush, tongue = k.part("Blush", rgb(230, 120, 200)), k.part("Tongue", rgb(240, 110, 140))

    c, R = (0, 0, 2.5), 1.3
    ell(berry, c, R)
    for d, s in (((0.8, -0.2, 0.5), 0.3), ((-0.7, 0.4, 0.6), 0.35), ((0.2, 0.9, 0.2), 0.3), ((-0.4, -0.3, 0.9), 0.22),
                 ((0.9, 0.5, -0.1), 0.25), ((-0.9, -0.1, 0.0), 0.2)):
        patch(bloom, c, R, d, s, depth=0.03)
    p, n = surface(c, R, (-0.45, -0.6, 0.65))
    ell(shine, tuple(p + n * 0.02), (0.22, 0.1, 0.14), rz=-35)
    # Star crown: five sepals around a dimple, a stem and two leaves.
    for i in range(5):
        a = math.radians(i * 72 + 18)
        fin(crown, [(0, -0.12), (0.5, 0), (0, 0.12)], 0.06,
            Matrix.Translation((0, 0, 3.76)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.radians(-25), 4, 'Y'))
    ell(crown, (0, 0, 3.78), (0.2, 0.2, 0.05))
    curve(crown, [(0, 0, 3.78), (0.05, 0.02, 4.05), (0.15, 0.05, 4.2)], 0.05)
    for a, tilt in ((30, 20), (200, -15)):
        t = math.radians(a)
        base = Vector((0.15, 0.05, 4.18))
        tip = base + Vector((math.cos(t) * 0.5, math.sin(t) * 0.5, 0.15))
        ell(leaf, tuple((base + tip) / 2), (0.28, 0.1, 0.03), rz=a, rx=tilt)
        thin(crown, tuple(base), tuple(tip), 0.015, segments=4)
    for dx, dy in ((0.95, 0.55), (1.1, 0.25)):  # tiny berry friends
        ell(berry, (dx, dy, 3.55), 0.16)
        ell(crown, (dx, dy, 3.7), (0.06, 0.06, 0.02))
    thin(crown, (0.15, 0.05, 4.05), (1.0, 0.45, 3.72), 0.02)

    # Eight curling arms with sucker rings.
    for i in range(8):
        a = math.radians(i * 45 + 22.5)
        ca, sa = math.cos(a), math.sin(a)
        pts = [(ca * 0.7, sa * 0.7, 1.55), (ca * 1.15, sa * 1.15, 0.85), (ca * 1.55, sa * 1.55, 0.35), (ca * 1.85, sa * 1.85, 0.22)]
        radii = [0.25, 0.2, 0.15, 0.11]
        for j, (u, v) in enumerate(zip(pts, pts[1:])):
            tube(arms, u, v, radii[j], radii[j + 1])
        # spiral curl at the tip
        sp = []
        for j in range(8):
            ang = j * 0.75
            rr = 0.22 * (1 - j / 10)
            sp.append((ca * (1.85 + rr * math.sin(ang)), sa * (1.85 + rr * math.sin(ang)), 0.22 + rr * (1 - math.cos(ang))))
        curve(arms, sp, 0.09, segments=8)
        for j in range(5):
            t = 0.15 + j * 0.17
            seg = min(int(t * 3), 2)
            q = Vector(pts[seg]).lerp(Vector(pts[seg + 1]), t * 3 - seg)
            out = Vector((ca, sa, 0))
            side = Vector((-sa, ca, 0))
            for sgn in (-1, 1):
                sc = q + side * sgn * radii[seg] * 0.45 - Vector((0, 0, radii[seg] * 0.8)) - out * 0.02
                suckers.add(*torus_shape(0.045, 0.018, 10, 5), Matrix.Translation(sc))

    # Face.
    k.face(0, -1.22, 2.78, s=0.7, brows=-10, mouth=None, gap=0.35)
    ell(k.mouth, (0, -1.24, 2.22), (0.26, 0.08, 0.12))
    ell(tongue, (0.04, -1.25, 2.15), (0.13, 0.06, 0.06))
    for side in (-1, 1):
        dot(blush, (side * 0.62, -1.12, 2.35), (0.15, 0.04, 0.09))
        for dx, dz in ((0.05, 0.08), (0.15, 0.0), (0.0, -0.06)):
            dot(bloom, (side * (0.55 + dx), -1.16, 2.5 + dz), 0.025)
    return k.finish()


def bobrini_cocosini():
    """A beaver with a hairy coconut body and a flat tail. Coconut with fibre strands, three
    coconut 'eyes' and a cocktail straw with a paper umbrella; beaver head with cheek tufts, a light
    muzzle, shiny nose, three whiskers a side, split buck teeth, ears and brows; paws holding a
    chewed stick with wood chips; webbed hind feet with claws; a paddle tail with a scale grid."""
    from chars_legendary import fin
    from kit import surface
    from mathutils import Matrix, Vector
    k = Kit()
    shell, fur = k.part("Shell", COCONUT), k.part("Fur", rgb(150, 100, 60))
    fibre = k.part("Fibre", COCONUT_DARK)
    muzzle = k.part("Muzzle", rgb(210, 170, 125))
    tail, hatch = k.part("Tail", rgb(90, 60, 40)), k.part("Hatch", rgb(65, 42, 28))
    nose = k.part("Nose", rgb(50, 35, 30))
    straw, umbrella = k.part("Straw", rgb(255, 255, 255)), k.part("Umbrella", rgb(255, 110, 150))
    stripe = k.part("StrawStripe", rgb(255, 80, 80))
    wood = k.part("Wood", rgb(200, 160, 110))

    # Hairy coconut body, coconut eyes, straw and umbrella.
    c, R = (0, 0, 1.9), 1.15
    ell(shell, c, R)
    for i in range(20):
        a = math.radians(i * 18 + 5)
        pts = []
        for j in range(4):
            el = -0.5 + j * 0.3 + (i % 3) * 0.1
            d = (math.cos(a + j * 0.1) * math.cos(el), math.sin(a + j * 0.1) * math.cos(el), math.sin(el))
            p, n = surface(c, R, d)
            pts.append(tuple(p + n * 0.02))
        curve(fibre, pts, 0.03, segments=5)
    for dx, dz in ((-0.18, 0.1), (0.18, 0.1), (0, -0.14)):
        p, n = surface(c, R, (dx, 1, 0.3 + dz))
        ell(fibre, tuple(p), (0.1, 0.05, 0.1))
    top, n = surface(c, R, (0.45, 0.45, 0.8))
    cyl(straw, tuple(top - n * 0.1), tuple(top + Vector((0.25, 0.3, 1.3))), 0.06)
    for t in (0.2, 0.45, 0.7, 0.95):
        q = top + Vector((0.25, 0.3, 1.3)) * t
        cyl(stripe, tuple(q), tuple(q + Vector((0.25, 0.3, 1.3)) * 0.06), 0.065)
    ut = top + Vector((-0.3, 0.55, 1.15))
    thin(wood, tuple(top), tuple(ut + Vector((0, 0, 0.05))), 0.02, segments=5)
    for i in range(8):
        a = math.radians(i * 45)
        fin(umbrella if i % 2 else straw, [(0, 0), (0.45 * math.cos(math.radians(22.5)), 0.45 * math.sin(math.radians(-22.5))),
                                          (0.45 * math.cos(math.radians(22.5)), 0.45 * math.sin(math.radians(22.5)))], 0.02,
            Matrix.Translation(ut) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.radians(20), 4, 'Y'))

    # Beaver head.
    hc, hr = (0, -0.2, 3.35), (0.75, 0.68, 0.65)
    ell(fur, hc, hr)
    ell(muzzle, (0, -0.75, 3.13), (0.4, 0.24, 0.27))
    for side in (-1, 1):
        ell(muzzle, (side * 0.17, -0.88, 3.1), (0.17, 0.12, 0.13))
        for j, dz in enumerate((0.05, -0.12)):
            cone(fur, (side * 0.66, -0.4, 3.25 + dz), (side * 0.9, -0.48, 3.2 + dz * 1.5), 0.1)
        ell(fur, (side * 0.55, -0.1, 3.85), 0.19)
        dot(nose, (side * 0.56, -0.2, 3.85), 0.09)
        for w in (-1, 0, 1):
            thin(nose, (side * 0.28, -0.95, 3.1 + w * 0.04), (side * 0.7, -0.84, 3.14 + w * 0.12), 0.012, segments=6)
        box(k.teeth, (side * 0.065, -0.93, 2.9), (0.12, 0.06, 0.26))
    ell(nose, (0, -0.99, 3.3), (0.11, 0.06, 0.08))
    dot(muzzle, (-0.04, -1.04, 3.34), 0.025)
    k.face(0, -0.78, 3.6, s=0.45, brows=-8, mouth=None, gap=0.22)

    # Arms holding a chewed stick, with wood chips below.
    for side in (-1, 1):
        tube(fur, (side * 0.98, -0.3, 2.3), (side * 0.6, -1.05, 2.25), 0.14, 0.12)
        ell(fur, (side * 0.5, -1.1, 2.25), 0.14)
    cyl(wood, (-0.75, -1.15, 2.25), (0.75, -1.15, 2.25), 0.09)
    ell(muzzle, (0.15, -1.15, 2.25), (0.1, 0.1, 0.07))
    for side in (-1, 1):
        cyl(hatch, (side * 0.75, -1.15, 2.25), (side * 0.77, -1.15, 2.25), 0.09)
    for x, y in ((-0.3, -1.3), (0.35, -1.2), (0.05, -1.45)):
        box(wood, (x, y, 0.03), (0.12, 0.06, 0.04), rz=x * 200)

    # Paddle tail with a scale grid.
    ell(tail, (0, 1.15, 0.9), (0.52, 0.78, 0.12), rx=-25)
    for i in (-2, -1, 0, 1, 2):
        y = 1.15 + i * 0.25
        box(hatch, (0, y, 0.9 + (y - 1.15) * 0.47 + 0.11), (0.82, 0.03, 0.02), rx=-25)
    for x in (-0.3, -0.1, 0.1, 0.3):
        box(hatch, (x, 1.15, 1.01), (0.03, 1.25, 0.02), rx=-25)

    # Legs and webbed feet with claws.
    for side in (-1, 1):
        x = side * 0.45
        tube(fur, (x, -0.1, 1.0), (x, -0.12, 0.3), 0.2, 0.18)
        fin(tail, [(0, 0.1), (-0.25, -0.35), (0, -0.42), (0.25, -0.35)], 0.06, Matrix.Translation((x, -0.15, 0.05)))
        for dx in (-0.2, 0, 0.2):
            cone(nose, (x + dx, -0.55, 0.06), (x + dx * 1.1, -0.65, 0.04), 0.03)
    return k.finish()


def brri_brri_bicus():
    """A plump white bird in a gladiator helmet. Golden helmet with a rim, rivets, cheek guards and
    a nose guard, topped by a tall layered red feather plume; scalloped chest feather rows; wings
    with long primary feathers and a small round shield; a fanned tail; a two-part beak with
    nostrils; legs with scale rings, three front toes and a back toe with claws."""
    k = Kit()
    feathers, beak = k.part("Feathers", rgb(225, 225, 215)), k.part("Beak", rgb(240, 160, 50))
    beak_low = k.part("BeakLow", rgb(215, 130, 35))
    shade = k.part("Shade", rgb(200, 200, 190))
    helmet, crest = k.part("Helmet", rgb(215, 175, 60)), k.part("Crest", rgb(200, 40, 40))
    crest2 = k.part("CrestDark", rgb(150, 25, 30))
    rivets = k.part("Rivets", rgb(170, 130, 40))
    claws = k.part("Claws", rgb(60, 50, 45))

    # Body with scalloped chest feather rows.
    c, r = (0, 0, 2.4), (1.1, 1.0, 1.25)
    ell(feathers, c, r)
    for row in range(5):
        for i in range(5 - row % 2):
            x = (i - (4 - row % 2) / 2) * 0.3
            patch(shade, c, r, (x, -1, 0.15 - row * 0.22), (0.15, 0.1), depth=0.03)
    for row in range(3):  # back feathers
        for i in range(4):
            x = (i - 1.5) * 0.35
            patch(shade, c, r, (x, 1, 0.4 - row * 0.3), (0.16, 0.11), depth=0.03)

    # Head, two-part beak with nostrils.
    ell(feathers, (0, -0.2, 3.6), 0.7)
    ell(beak, (0, -1.05, 3.3), (0.2, 0.42, 0.12))
    cone(beak, (0, -1.35, 3.3), (0, -1.6, 3.24), 0.12)
    ell(beak_low, (0, -0.98, 3.18), (0.16, 0.34, 0.07))
    for side in (-1, 1):
        dot(rivets, (side * 0.07, -1.25, 3.4), (0.03, 0.04, 0.02))
    k.face(0, -0.86, 3.5, s=0.38, brows=20, mouth=None, gap=0.22)

    # Gladiator helmet: dome, rim, rivets, cheek guards, nose guard.
    ell(helmet, (0, -0.15, 3.95), (0.75, 0.75, 0.55))
    torus(rivets, (0, -0.15, 3.74), 0.74, 0.045)
    for i in range(10):
        a = math.radians(i * 36)
        dot(rivets, (math.cos(a) * 0.73, -0.15 + math.sin(a) * 0.73, 3.84), 0.04)
    box(helmet, (0, -0.9, 3.7), (0.1, 0.08, 0.25))
    for side in (-1, 1):
        ell(helmet, (side * 0.6, -0.45, 3.3), (0.12, 0.28, 0.32), rz=side * -20)
        dot(rivets, (side * 0.66, -0.58, 3.3), 0.035)
    # Plume: a ridge of layered red feathers from front to back.
    box(rivets, (0, -0.15, 4.5), (0.1, 1.1, 0.08))
    for i in range(11):
        a = math.radians(-70 + i * 14)
        y, z = -0.15 + math.sin(a) * 0.62, 3.95 + math.cos(a) * 0.55
        part = crest if i % 2 == 0 else crest2
        ell(part, (0, y, z + 0.28), (0.09, 0.17, 0.32), rx=math.degrees(a) * 0.8)
        cone(part, (0, y, z + 0.4), (0, y + math.sin(a) * 0.35, z + 0.72), 0.08)

    # Wings with long primary feathers, a little round shield on the left.
    for side in (-1, 1):
        ell(feathers, (side * 1.05, 0.1, 2.55), (0.2, 0.55, 0.75), ry=side * 15)
        for j in range(5):
            ell(shade, (side * 1.12, 0.25 + j * 0.13, 1.85 - j * 0.04), (0.06, 0.09, 0.32), rx=-15 - j * 5)
        for j in range(3):
            patch(shade, (side * 1.05, 0.1, 2.55), (0.2, 0.55, 0.75), (side, 0, 0.5 - j * 0.35), (0.12, 0.2), depth=0.03)
    cyl(helmet, (-1.25, -0.15, 2.5), (-1.35, -0.15, 2.5), 0.48)
    cyl(crest, (-1.36, -0.15, 2.5), (-1.38, -0.15, 2.5), 0.3)
    dot(rivets, (-1.4, -0.15, 2.5), 0.09)
    torus(rivets, (-1.36, -0.15, 2.5), 0.46, 0.03, ry=90)

    # Fanned tail.
    for a in (-40, -20, 0, 20, 40):
        t = math.radians(a)
        ell(feathers, (math.sin(t) * 0.45, 1.05, 2.15), (0.12, 0.45, 0.06), rx=-35, rz=a)
        ell(shade, (math.sin(t) * 0.58, 1.38, 2.38), (0.1, 0.15, 0.05), rx=-35, rz=a)

    # Legs with scale rings, toes and claws.
    for side in (-1, 1):
        x = side * 0.4
        tube(beak, (x, 0, 1.3), (x, 0, 0.12), 0.1)
        for z in (0.35, 0.55, 0.75, 0.95):
            torus(beak_low, (x, 0, z), 0.1, 0.02)
        for dx in (-0.2, 0, 0.2):
            tube(beak, (x, 0, 0.12), (x + dx, -0.42, 0.07), 0.06, 0.05)
            cone(claws, (x + dx, -0.42, 0.07), (x + dx * 1.1, -0.52, 0.03), 0.04)
        tube(beak, (x, 0, 0.12), (x, 0.3, 0.07), 0.05)
        cone(claws, (x, 0.3, 0.07), (x, 0.38, 0.03), 0.035)
    return k.finish()


def cocofanto_elefanto():
    """An elephant whose body is a big coconut. Hairy coconut with fibre strands and the three
    coconut 'eyes', a little palm tree on its back (curved trunk, fronds, mini coconuts); an
    elephant head with round fan ears (pink inside), forehead wrinkles, curved tusks, lashes and a
    smile; a trunk curling up with wrinkle rings and a spray of water drops; thick legs with
    wrinkle rings and toenails; a tufted tail."""
    from chars_legendary import fin, leaf
    from kit import surface, torus_shape, between
    from mathutils import Matrix, Vector
    k = Kit()
    shell, dark = k.part("Shell", COCONUT), k.part("Dark", COCONUT_DARK)
    skin, ears = k.part("Skin", GRAY), k.part("Ears", rgb(175, 170, 180))
    wrinkle = k.part("Wrinkle", rgb(120, 120, 130))
    pink = k.part("Pink", rgb(235, 170, 180))
    tusks = k.part("Tusks", rgb(250, 245, 230))
    palm, frond, vein = k.part("Palm", rgb(150, 110, 60)), k.part("Frond", rgb(70, 165, 60)), k.part("Vein", rgb(45, 115, 40))
    water = k.part("Water", rgb(150, 210, 255), transparency=0.35)

    # Hairy coconut body with the three holes.
    c, R = (0, 0.4, 2.2), 1.45
    ell(shell, c, R)
    for x, z in ((-0.4, 3.1), (0.4, 3.1), (0, 2.75)):
        ell(dark, (x, 0.9, z + 0.25), (0.17, 0.12, 0.17), rx=-50)
    for i in range(24):
        a = math.radians(i * 15 + 4)
        pts = []
        for j in range(4):
            el = -0.45 + j * 0.3 + (i % 3) * 0.08
            d = (math.cos(a + j * 0.1) * math.cos(el), math.sin(a + j * 0.1) * math.cos(el), math.sin(el))
            if d[1] < -0.55:
                break
            p, n = surface(c, R, d)
            pts.append(tuple(p + n * 0.02))
        if len(pts) > 1:
            curve(dark, pts, 0.035, segments=5)

    # Little palm tree on the back.
    base, n = surface(c, R, (0.15, 0.55, 0.85))
    pts = [base, base + Vector((0.1, 0.12, 0.45)), base + Vector((0.28, 0.2, 0.85)), base + Vector((0.5, 0.22, 1.15))]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        tube(palm, tuple(a), tuple(b), 0.11 - i * 0.015, 0.1 - i * 0.015)
        torus(dark, tuple(a.lerp(b, 0.5)), 0.1 - i * 0.015, 0.02)
    top = pts[-1]
    for i in range(6):
        t = math.radians(i * 60 + 10)
        tip = top + Vector((math.cos(t) * 0.75, math.sin(t) * 0.75, -0.25))
        leaf(frond, vein, tuple(top), tuple(tip), 0.3, roll=i * 25)
    for dx, dy in ((0.08, -0.08), (-0.06, 0.06), (0.1, 0.1)):
        ell(shell, (top.x + dx, top.y + dy, top.z - 0.1), 0.1)

    # Elephant head: fan ears, forehead wrinkles, tusks, face.
    ell(skin, (0, -1.1, 2.9), (0.85, 0.75, 0.8))
    ear = [(0.55 + 0.6 * math.cos(math.pi + i * math.pi / 8), 0.75 * math.sin(math.pi + i * math.pi / 8)) for i in range(16)]
    for side in (-1, 1):
        m = Matrix.Translation((side * 0.72, -0.95, 3.0)) @ Matrix.Rotation(math.radians(side * -15), 4, 'Z') @ Matrix.Rotation(math.radians(90), 4, 'X')
        fin(ears, ear, 0.1, m, mirror=side < 0)
        fin(pink, [(u * 0.72 + 0.12, v * 0.72) for u, v in ear], 0.04, m @ Matrix.Translation((0, 0, 0.06)), mirror=side < 0)
        curve(tusks, [(side * 0.3, -1.65, 2.45), (side * 0.42, -1.95, 2.25), (side * 0.38, -2.15, 2.4)], 0.08)
        cone(tusks, (side * 0.38, -2.15, 2.4), (side * 0.33, -2.22, 2.58), 0.08)
        for j in range(3):
            x0 = side * (0.25 + j * 0.05)
            thin(k.brow, (x0, -1.83, 3.33), (x0 + side * 0.04, -1.87, 3.4), 0.012)
    for z in (3.45, 3.55, 3.65):
        curve(wrinkle, [(-0.3, -1.6 + (z - 3.45) * 0.8, z), (0, -1.67 + (z - 3.45) * 0.8, z + 0.03), (0.3, -1.6 + (z - 3.45) * 0.8, z)], 0.02)
    k.face(0, -1.75, 3.15, s=0.5, brows=None, mouth=None, gap=0.3)
    curve(k.mouth, [(-0.22, -1.7, 2.52), (0, -1.78, 2.46), (0.22, -1.7, 2.52)], 0.03)

    # Trunk curling up, with wrinkle rings and a water spray.
    pts = [(0, -1.7, 2.75), (0, -2.1, 2.1), (0, -2.3, 1.6), (0, -2.55, 1.45), (0, -2.75, 1.65), (0, -2.8, 1.95)]
    radii = [0.3, 0.24, 0.2, 0.17, 0.15, 0.14]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        tube(skin, a, b, radii[i], radii[i + 1])
        for t in (0.35, 0.75):
            q = Vector(a).lerp(Vector(b), t)
            wrinkle.add(*torus_shape(radii[i] * 0.97, 0.02, 12, 4), Matrix.Translation(q) @ between((0, 0, 0), Vector(b) - Vector(a)))
    for i, (dy, dz, s) in enumerate(((0, 0.25, 0.08), (-0.1, 0.45, 0.1), (0.1, 0.5, 0.09), (-0.05, 0.7, 0.11), (0.12, 0.75, 0.07))):
        ell(water, (0, -2.8 + dy, 1.95 + dz), s)

    # Thick legs with wrinkle rings and toenails; tufted tail.
    for x, y in ((-0.7, -0.4), (0.7, -0.4), (-0.7, 1.2), (0.7, 1.2)):
        tube(skin, (x, y, 1.3), (x, y, 0.3), 0.29, 0.31)
        for z in (0.55, 0.65):
            torus(wrinkle, (x, y, z), 0.3, 0.02)
        for dx in (-0.14, 0, 0.14):
            ell(tusks, (x + dx, y - 0.27, 0.25), (0.07, 0.04, 0.07))
    curve(skin, [(0, 1.8, 2.0), (0, 2.05, 1.75), (0, 2.12, 1.45)], 0.05)
    for dx in (-0.04, 0, 0.04):
        ell(dark, (dx, 2.15, 1.35), (0.06, 0.06, 0.16))
    return k.finish()


def el_bobrito_de_kurvito():
    """A little red devil beaver. Curved tapered horns, a layered flame tuft, bat wings with finger
    bones, a barbed pitchfork, a spade-tipped tail, buck teeth with a cheeky grin, a nose,
    whiskers, a belly patch, angry brows and cloven hooves."""
    from chars_legendary import fin
    from mathutils import Matrix, Vector
    k = Kit()
    fur, face = k.part("Fur", rgb(130, 35, 35)), k.part("Face", rgb(170, 60, 55))
    horns = k.part("Horns", rgb(30, 30, 30))
    wing, bone = k.part("Wing", rgb(70, 20, 25)), k.part("Bone", rgb(45, 12, 15))
    fork, flame, core = k.part("Fork", rgb(60, 60, 70)), k.part("Flame", rgb(255, 130, 40)), k.part("Core", rgb(255, 220, 80))
    nose = k.part("Nose", rgb(40, 20, 20))

    c, r = (0, 0, 2.1), (1.0, 0.9, 1.1)
    ell(fur, c, r)
    patch(face, c, r, (0, -1, -0.1), (0.58, 0.72), depth=0.05)
    ell(fur, (0, -0.1, 3.45), (0.78, 0.7, 0.68))
    ell(face, (0, -0.68, 3.25), (0.42, 0.24, 0.3))
    for i, (x, h) in enumerate(((-0.18, 0.35), (0, 0.55), (0.18, 0.35), (-0.08, 0.3), (0.1, 0.3))):
        cone(flame, (x, -0.15, 3.98), (x * 1.3, -0.12, 3.98 + h), 0.1)
        if i < 3:
            cone(core, (x, -0.2, 3.98), (x * 1.2, -0.17, 3.98 + h * 0.6), 0.06)
    for side in (-1, 1):
        pts = [(side * 0.35, -0.1, 3.9), (side * 0.55, -0.12, 4.25), (side * 0.6, -0.05, 4.55), (side * 0.5, 0.05, 4.78)]
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            tube(horns, a, b, 0.15 - i * 0.045, 0.11 - i * 0.04)
    wing_pts = [(0, 0), (0.6, 0.55), (1.15, 0.45), (0.95, 0.15), (1.1, -0.1), (0.7, -0.15), (0.75, -0.4), (0.3, -0.2)]
    for side in (-1, 1):
        m = Matrix.Translation((side * 0.35, 0.82, 2.75)) @ Matrix.Rotation(math.radians(side * -25), 4, 'Z') @ Matrix.Rotation(math.radians(90), 4, 'X')
        fin(wing, wing_pts, 0.04, m, mirror=side < 0)
        for u, v in ((0.6, 0.55), (1.15, 0.45), (1.1, -0.1), (0.75, -0.4)):
            q = m @ Vector((side * u, v, 0))
            thin(bone, tuple(m @ Vector((0, 0, 0))), tuple(q), 0.03, 0.02)
    ell(nose, (0, -0.92, 3.35), (0.1, 0.05, 0.07))
    for side in (-1, 1):
        for w in (-1, 0, 1):
            thin(nose, (side * 0.22, -0.88, 3.2 + w * 0.04), (side * 0.6, -0.8, 3.23 + w * 0.12), 0.012, segments=6)
        box(k.teeth, (side * 0.06, -0.9, 3.0), (0.11, 0.06, 0.22))
        cone(k.teeth, (side * 0.2, -0.88, 3.12), (side * 0.2, -0.9, 3.0), 0.035)
    k.face(0, -0.74, 3.65, s=0.45, brows=25, mouth=None, gap=0.23)
    curve(k.mouth, [(-0.28, -0.86, 3.2), (-0.12, -0.9, 3.12), (0.12, -0.9, 3.12), (0.28, -0.86, 3.22)], 0.03)
    for side in (-1, 1):
        tube(fur, (side * 0.85, -0.1, 2.5), (side * 1.25, -0.5, 2.0), 0.15)
        ell(fur, (side * 1.28, -0.55, 1.95), 0.16)
    thin(fork, (1.28, -0.55, 0.9), (1.28, -0.55, 3.25), 0.045)
    cyl(fork, (1.1, -0.55, 3.25), (1.46, -0.55, 3.25), 0.045)
    for dx in (-0.18, 0, 0.18):
        cone(fork, (1.28 + dx, -0.55, 3.23), (1.28 + dx, -0.55, 3.65 + (0.08 if dx == 0 else 0)), 0.05)
        if dx:
            cone(fork, (1.28 + dx, -0.55, 3.45), (1.28 + dx * 1.35, -0.55, 3.38), 0.03)
    curve(fur, [(0, 0.85, 1.6), (0.1, 1.25, 1.85), (0.05, 1.5, 2.25)], 0.07)
    fin(horns, [(0, 0), (0.22, 0.15), (0, 0.45), (-0.22, 0.15)], 0.06,
        Matrix.Translation((0.05, 1.52, 2.25)) @ Matrix.Rotation(math.radians(90), 4, 'X'))
    for side in (-1, 1):
        x = side * 0.45
        tube(fur, (x, 0, 1.2), (x, 0, 0.35), 0.2, 0.18)
        for dx in (-0.08, 0.08):
            ell(horns, (x + dx, -0.12, 0.17), (0.11, 0.24, 0.17))
    return k.finish()


def frulli_frulla():
    """A round black aviator bird. Aviator goggles with a leather strap, rims and glints, a white
    flowing scarf, a two-part beak, a scalloped white chest, orange wings with feather rows and
    dark tips, tail feathers, a curly head tuft and legs with scale rings, toes and claws."""
    from chars_legendary import strip
    k = Kit()
    body, orange = k.part("Body", rgb(35, 35, 45)), k.part("Orange", rgb(250, 140, 40))
    dark_orange = k.part("OrangeDark", rgb(215, 105, 25))
    chest, shade = k.part("Chest", rgb(235, 235, 240)), k.part("ChestShade", rgb(210, 210, 220))
    goggles, lens = k.part("Goggles", rgb(200, 205, 215)), k.part("Lens", rgb(150, 210, 240), transparency=0.4)
    strap, scarf = k.part("Strap", rgb(120, 70, 40)), k.part("Scarf", rgb(250, 250, 245))
    claws = k.part("Claws", rgb(60, 50, 45))

    c, r = (0, 0, 2.3), (1.0, 0.95, 1.3)
    ell(body, c, r)
    patch(chest, c, r, (0, -1, -0.4), (0.62, 0.78), depth=0.05)
    for row in range(3):
        for i in range(4 - row % 2):
            x = (i - (3 - row % 2) / 2) * 0.28
            patch(shade, c, r, (x, -1, -0.2 - row * 0.25), (0.13, 0.09), depth=0.06)
    cone(orange, (0, -0.85, 2.62), (0, -1.6, 2.52), 0.2)
    cone(dark_orange, (0, -0.85, 2.48), (0, -1.4, 2.42), 0.14)
    for side in (-1, 1):
        torus(goggles, (side * 0.32, -0.88, 3.0), 0.25, 0.07, rx=90)
        cyl(lens, (side * 0.32, -0.85, 3.0), (side * 0.32, -0.95, 3.0), 0.22)
        dot(scarf, (side * 0.32 - 0.1, -0.97, 3.1), 0.04)
    torus(strap, (0, 0, 3.0), 0.96, 0.06, sy=0.92)
    box(goggles, (0, -0.96, 3.0), (0.2, 0.05, 0.07))
    torus(scarf, (0, -0.05, 2.55), 0.75, 0.1, sy=0.9)
    strip(scarf, [(0.3, 0.7, 2.5), (0.5, 1.1, 2.4), (0.7, 1.5, 2.5), (0.95, 1.85, 2.35)], [0.3, 0.28, 0.25, 0.2], 0.04,
          (0, 0, 1), 0)
    for side in (-1, 1):
        ell(orange, (side * 1.0, 0.1, 2.3), (0.18, 0.55, 0.8), ry=side * 20)
        for j in range(5):
            ell(dark_orange, (side * 1.07, 0.2 + j * 0.12, 1.75 - j * 0.03), (0.06, 0.08, 0.28), rx=-12 - j * 4)
            dot(body, (side * 1.09, 0.2 + j * 0.12, 1.5 - j * 0.03), (0.05, 0.07, 0.08))
    for i in range(3):
        curve(body, [(0, -0.1 + i * 0.1, 3.5), ((i - 1) * 0.12, -0.05 + i * 0.1, 3.85), ((i - 1) * 0.2, 0.1 + i * 0.08, 3.95),
                     ((i - 1) * 0.22, 0.2 + i * 0.05, 3.85)], 0.05)
    for a in (-30, -10, 10, 30):
        ell(body, (math.sin(math.radians(a)) * 0.35, 1.0, 1.5), (0.12, 0.42, 0.06), rx=30, rz=a)
    k.face(0, -0.85, 3.0, s=0.55, brows=None, mouth=None, gap=0.32)
    for side in (-1, 1):
        x = side * 0.35
        tube(orange, (x, 0, 1.1), (x, 0, 0.12), 0.1)
        for z in (0.35, 0.55, 0.75):
            torus(dark_orange, (x, 0, z), 0.1, 0.02)
        for dx in (-0.16, 0, 0.16):
            tube(orange, (x, 0, 0.12), (x + dx, -0.38, 0.08), 0.06, 0.05)
            cone(claws, (x + dx, -0.38, 0.08), (x + dx * 1.1, -0.48, 0.04), 0.04)
    return k.finish()


def gorillo_watermellondrillo():
    """A gorilla with a watermelon body and long knuckle-walking arms. Wavy melon stripes, a
    bitten chest (rind, red flesh, seeds, bite marks), a silver back, a brow ridge, face mask, big
    nostrils, ears and a toothy grin; shoulder fur tufts; knuckle hands with fingers and nails."""
    from kit import surface
    k = Kit()
    melon, dark = k.part("Melon", rgb(70, 170, 70)), k.part("Dark", rgb(30, 90, 30))
    flesh, rind = k.part("Flesh", rgb(240, 70, 80)), k.part("Rind", rgb(235, 245, 200))
    seeds = k.part("Seeds", rgb(30, 25, 25))
    fur, face = k.part("Fur", rgb(60, 60, 65)), k.part("Face", rgb(110, 105, 110))
    silver, nails = k.part("Silver", rgb(150, 150, 160)), k.part("Nails", rgb(50, 48, 52))

    c, r = (0, 0.1, 2.3), (1.3, 1.1, 1.25)
    ell(melon, c, r)
    for j in range(10):
        phi = math.radians(j * 36 + 18)
        pts = []
        for i in range(11):
            t = -0.92 + i * 0.184
            ang = phi + 0.12 * math.sin(t * 9 + j)
            sq = math.sqrt(max(0.0, 1 - t * t))
            p, n = surface(c, r, (math.cos(ang) * sq, math.sin(ang) * sq, t))
            pts.append(tuple(p + n * 0.02))
        curve(dark, pts, 0.07)
    d = (0.15, -1, -0.3)
    patch(rind, c, r, d, (0.6, 0.5), depth=0.08)
    patch(flesh, c, r, d, (0.5, 0.4), depth=0.08, lift=0.02)
    p, n = surface(c, r, d)
    for dx, dz in ((-0.15, 0.08), (0.12, -0.05), (0.2, 0.15), (-0.02, -0.15), (-0.2, -0.1)):
        ell(seeds, (p.x + dx, p.y - 0.1, p.z + dz), (0.035, 0.03, 0.06))
    for a in range(0, 360, 45):
        t = math.radians(a)
        ell(melon, (p.x + math.cos(t) * 0.55, p.y + 0.02, p.z + math.sin(t) * 0.45), 0.09)
    ell(fur, (0, -0.35, 3.75), (0.8, 0.7, 0.7))
    patch(silver, (0, -0.35, 3.75), (0.8, 0.7, 0.7), (0, 1, 0.4), (0.55, 0.45), depth=0.05)
    ell(face, (0, -0.85, 3.55), (0.5, 0.32, 0.4))
    ell(fur, (0, -0.95, 4.08), (0.55, 0.17, 0.12))
    ell(face, (0, -1.08, 3.6), (0.24, 0.12, 0.13))
    for side in (-1, 1):
        ell(fur, (side * 0.1, -1.18, 3.6), (0.07, 0.04, 0.05))
        ell(face, (side * 0.8, -0.3, 3.8), (0.1, 0.15, 0.18))
        ell(fur, (side * 0.82, -0.32, 3.8), (0.05, 0.08, 0.1))
    k.face(0, -1.05, 3.9, s=0.45, brows=25, mouth=None, gap=0.24)
    ell(k.mouth, (0, -1.1, 3.35), (0.28, 0.06, 0.08))
    box(k.teeth, (0, -1.14, 3.38), (0.38, 0.03, 0.05))
    for side in (-1, 1):
        ell(fur, (side * 1.25, -0.2, 3.0), 0.37)
        for j in range(3):
            cone(fur, (side * 1.4, -0.2, 3.1 - j * 0.2), (side * 1.7, -0.25, 3.0 - j * 0.25), 0.1)
        tube(fur, (side * 1.3, -0.2, 2.9), (side * 1.55, -0.5, 0.5), 0.29, 0.25)
        ell(fur, (side * 1.55, -0.55, 0.35), (0.31, 0.33, 0.26))
        for dx in (-0.15, -0.05, 0.05, 0.15):
            ell(face, (side * 1.55 + dx, -0.84, 0.3), (0.06, 0.07, 0.07))
            dot(nails, (side * 1.55 + dx, -0.9, 0.24), (0.04, 0.02, 0.03))
    for side in (-1, 1):
        x = side * 0.5
        tube(fur, (x, 0, 1.2), (x, 0, 0.35), 0.27, 0.26)
        ell(fur, (x, -0.15, 0.2), (0.3, 0.4, 0.2))
        for dx in (-0.12, 0, 0.12):
            dot(nails, (x + dx, -0.53, 0.15), (0.05, 0.03, 0.04))
    return k.finish()


def orangutini_ananasini():
    """An orangutan with a pineapple body. Diamond pineapple scales with little spikes, a
    two-tier crown of pointed veined leaves, big cheek pads, a face with a hairy fringe, long
    shaggy hair on the arms, long arms with fingered hands holding a little leaf, legs with feet."""
    from chars_legendary import leaf
    k = Kit()
    pine, bumps = k.part("Pine", rgb(240, 200, 60)), k.part("Bumps", rgb(200, 145, 40))
    spike = k.part("Spike", rgb(150, 100, 30))
    fur, face = k.part("Fur", rgb(200, 100, 40)), k.part("Face", rgb(230, 170, 120))
    shag = k.part("Shag", rgb(170, 80, 30))
    leaves, light, vein = k.part("Leaves", rgb(60, 150, 60)), k.part("Sprout", rgb(110, 190, 80)), k.part("Vein", rgb(40, 110, 40))

    c, r = (0, 0, 2.3), (1.1, 1.0, 1.4)
    ell(pine, c, r)
    for row in range(6):
        z = 1.2 + row * 0.44
        rad = 1.1 * math.sqrt(max(0.05, 1 - ((z - 2.3) / 1.4) ** 2))
        for i in range(9):
            a = math.radians(i * 40 + row * 20)
            x, y = math.cos(a) * rad, math.sin(a) * rad * 0.91
            ell(bumps, (x, y, z), (0.11, 0.11, 0.11))
            cone(spike, (x * 1.06, y * 1.06, z + 0.02), (x * 1.14, y * 1.14, z + 0.1), 0.03)
    for i in range(9):
        a = math.radians(i * 40)
        for sgn in (-1, 1):
            pts = []
            for j in range(6):
                z = 1.2 + j * 0.44
                rad = 1.1 * math.sqrt(max(0.05, 1 - ((z - 2.3) / 1.4) ** 2)) + 0.01
                aa = a + sgn * math.radians(j * 20)
                pts.append((math.cos(aa) * rad, math.sin(aa) * rad * 0.91, z))
            curve(bumps, pts, 0.02, segments=4)
    ell(fur, (0, -0.2, 3.95), (0.75, 0.68, 0.65))
    ell(face, (0, -0.72, 3.8), (0.5, 0.26, 0.42))
    for side in (-1, 1):
        ell(face, (side * 0.58, -0.75, 3.78), (0.22, 0.12, 0.3))
        ell(fur, (side * 0.72, -0.2, 4.0), 0.2)
        dot(spike, (side * 0.06, -0.97, 3.72), (0.035, 0.02, 0.02))
    for i in range(5):
        x = (i - 2) * 0.12
        cone(shag, (x, -0.55, 4.4), (x * 1.3, -0.82, 4.22), 0.08)
    k.face(0, -0.95, 4.0, s=0.45, brows=-10, mouth=None, gap=0.24)
    curve(k.mouth, [(-0.2, -0.95, 3.6), (-0.08, -0.98, 3.53), (0.08, -0.98, 3.53), (0.2, -0.95, 3.6)], 0.03)
    for i in range(8):
        a = math.radians(i * 45)
        leaf(leaves, vein, (math.cos(a) * 0.2, math.sin(a) * 0.2 - 0.2, 4.55),
             (math.cos(a) * 0.75, math.sin(a) * 0.7 - 0.2, 5.15), 0.28, roll=i * 20)
    for i in range(5):
        a = math.radians(i * 72 + 20)
        leaf(light, vein, (math.cos(a) * 0.08, math.sin(a) * 0.08 - 0.2, 4.6),
             (math.cos(a) * 0.3, math.sin(a) * 0.3 - 0.2, 5.45), 0.22, roll=i * 35)
    for side in (-1, 1):
        tube(fur, (side * 1.0, -0.2, 2.9), (side * 1.45, -0.4, 1.0), 0.19, 0.17)
        for j in range(5):
            q = (side * (1.05 + j * 0.09), -0.2 - j * 0.04, 2.75 - j * 0.36)
            curve(shag, [q, (q[0] + side * 0.14, q[1] + 0.05, q[2] - 0.2), (q[0] + side * 0.16, q[1] + 0.04, q[2] - 0.42)], 0.05)
        ell(fur, (side * 1.48, -0.42, 0.9), (0.2, 0.18, 0.22))
        for dx in (-0.08, 0, 0.08):
            tube(fur, (side * 1.48 + dx, -0.5, 0.8), (side * 1.48 + dx, -0.55, 0.62), 0.05)
    leaf(light, vein, (-1.48, -0.6, 0.9), (-1.5, -1.0, 1.25), 0.25, roll=60)
    for side in (-1, 1):
        x = side * 0.45
        tube(fur, (x, 0, 1.1), (x, 0, 0.3), 0.2, 0.19)
        ell(fur, (x, -0.15, 0.17), (0.24, 0.35, 0.17))
        for dx in (-0.1, 0, 0.1):
            dot(face, (x + dx, -0.48, 0.12), (0.05, 0.03, 0.04))
    return k.finish()


def rhino_toasterino():
    """A rhino whose body is a rounded toaster. Chrome highlights, two slots with toast popping
    out (crust edges, toasted marks), melting butter with a drip, a red lever, dials, a badge and a
    power cord with a plug for a tail; a rhino head with wrinkles, two horns, ears, nostrils and a
    smile; legs with toenails."""
    from shops import rbox
    k = Kit()
    metal, dark = k.part("Metal", rgb(190, 190, 200)), k.part("Dark", rgb(60, 60, 70))
    chrome = k.part("Chrome", rgb(240, 242, 250))
    toast, crust = k.part("Toast", rgb(235, 190, 120)), k.part("Crust", rgb(170, 110, 50))
    burnt = k.part("Burnt", rgb(140, 85, 40))
    butter, knob = k.part("Butter", rgb(255, 230, 120)), k.part("Knob", rgb(200, 60, 50))
    skin, horn = k.part("Skin", rgb(130, 130, 140)), k.part("Horn", rgb(240, 235, 220))
    wrinkle = k.part("Wrinkle", rgb(105, 105, 115))

    rbox(metal, (2.0, 2.0, 1.6), 0.28, at(0, 0.3, 2.2))
    for side in (-1, 1):
        curve(chrome, [(side * 1.01, -0.45, 2.75), (side * 1.01, 0.3, 2.82), (side * 1.01, 1.05, 2.75)], 0.04)
    box(dark, (0, 0.3, 1.45), (1.7, 1.7, 0.08))
    for y in (-0.05, 0.65):
        rbox(dark, (1.45, 0.32, 0.1), 0.04, at(0, y, 3.0))
        rbox(crust, (1.18, 0.22, 0.85), 0.1, at(0, y, 3.35))
        rbox(toast, (1.02, 0.24, 0.7), 0.1, at(0, y, 3.37))
        for dx in (-0.25, 0.25):
            box(burnt, (dx, y - 0.13, 3.4), (0.06, 0.02, 0.5), ry=30)
    rbox(butter, (0.32, 0.08, 0.22), 0.03, at(0.15, -0.2, 3.5, ry=12))
    curve(butter, [(0.12, -0.2, 3.38), (0.1, -0.21, 3.2), (0.11, -0.2, 3.1)], 0.03)
    ell(butter, (0.11, -0.2, 3.07), (0.05, 0.04, 0.06))
    box(dark, (1.04, 0.3, 2.45), (0.1, 0.2, 0.6))
    rbox(knob, (0.14, 0.32, 0.14), 0.05, at(1.1, 0.3, 2.75))
    for x in (-0.55, 0.55):
        cyl(dark, (x, 1.3, 2.0), (x, 1.38, 2.0), 0.17)
        box(knob, (x, 1.39, 2.06), (0.04, 0.02, 0.13))
        for a in range(0, 360, 60):
            t = math.radians(a)
            dot(chrome, (x + math.cos(t) * 0.24, 1.32, 2.0 + math.sin(t) * 0.24), 0.02)
    box(chrome, (0, -0.71, 1.75), (0.4, 0.02, 0.12))
    curve(dark, [(0, 1.3, 1.65), (0.15, 1.6, 1.35), (0.05, 1.9, 1.0), (0.2, 2.1, 0.7)], 0.05)
    box(dark, (0.2, 2.15, 0.6), (0.2, 0.15, 0.25))
    for dx in (-0.05, 0.05):
        box(chrome, (0.2 + dx, 2.15, 0.43), (0.03, 0.03, 0.12))
    ell(skin, (0, -1.0, 2.35), (0.75, 0.7, 0.65))
    ell(skin, (0, -1.55, 2.15), (0.5, 0.42, 0.4))
    for z in (2.65, 2.75, 2.85):
        curve(wrinkle, [(-0.3, -1.25 + (z - 2.65) * 0.5, z), (0, -1.3 + (z - 2.65) * 0.5, z + 0.02), (0.3, -1.25 + (z - 2.65) * 0.5, z)], 0.02)
    for side in (-1, 1):
        torus(wrinkle, (side * 0.55, -1.0, 2.1), 0.15, 0.02, ry=90)
    cone(horn, (0, -1.75, 2.45), (0, -2.0, 3.25), 0.21)
    cone(horn, (0, -1.4, 2.75), (0, -1.5, 3.08), 0.12)
    for side in (-1, 1):
        cone(skin, (side * 0.45, -0.85, 2.85), (side * 0.58, -0.83, 3.28), 0.13)
        cone(knob, (side * 0.46, -0.9, 2.9), (side * 0.56, -0.88, 3.2), 0.06)
        ell(dark, (side * 0.13, -1.93, 2.1), (0.06, 0.03, 0.05))
    k.face(0, -1.6, 2.7, s=0.4, brows=18, mouth=None, gap=0.28)
    curve(k.mouth, [(-0.22, -1.88, 1.95), (0, -1.94, 1.9), (0.22, -1.88, 1.95)], 0.025)
    for x, y in ((-0.7, -0.4), (0.7, -0.4), (-0.7, 1.0), (0.7, 1.0)):
        tube(skin, (x, y, 1.5), (x, y, 0.3), 0.26, 0.28)
        torus(wrinkle, (x, y, 0.6), 0.27, 0.02)
        for dx in (-0.12, 0, 0.12):
            ell(horn, (x + dx, y - 0.25, 0.25), (0.07, 0.04, 0.07))
    return k.finish()


def talpa_di_ferro():
    """An iron mole machine. Riveted armour plates, a drill nose with a double spiral groove and a
    riveted base ring, a pink nose, buck teeth, wire whiskers, a miner's helmet with a glowing lamp,
    exhaust pipes puffing smoke, big three-clawed digging hands and plated legs."""
    from shops import rbox
    k = Kit()
    iron, plates = k.part("Iron", rgb(115, 115, 125)), k.part("Plates", rgb(85, 85, 95))
    rivets = k.part("Rivets", rgb(160, 160, 170))
    nose, drill = k.part("Nose", rgb(240, 150, 160)), k.part("Drill", rgb(200, 200, 210))
    lamp, light = k.part("Lamp", rgb(230, 190, 50)), k.part("Light", rgb(255, 250, 200))
    helmet = k.part("Helmet", rgb(240, 200, 40))
    smoke = k.part("Smoke", rgb(200, 200, 205), transparency=0.35)

    c, r = (0, 0.2, 1.8), (1.2, 1.5, 1.1)
    ell(iron, c, r)
    for y in (-0.4, 0.2, 0.8):
        ell(plates, (0, y + 0.2, 1.85), (1.22, 0.12, 1.12))
        for a in range(0, 360, 30):
            if 200 < a < 340:
                continue
            t = math.radians(a)
            dot(rivets, (math.cos(t) * 1.21, y + 0.12, 1.85 + math.sin(t) * 1.11), 0.045)
    ell(nose, (0, -1.25, 1.75), 0.3)
    cyl(plates, (0, -1.42, 1.75), (0, -1.55, 1.75), 0.38)
    for a in range(0, 360, 45):
        t = math.radians(a)
        dot(rivets, (math.cos(t) * 0.36, -1.56, 1.75 + math.sin(t) * 0.36), 0.035)
    cone(drill, (0, -1.55, 1.75), (0, -2.65, 1.75), 0.32)
    for turn in (0, math.pi):
        pts = []
        for j in range(15):
            t = j / 14
            rr = 0.32 * (1 - t) + 0.015
            a = t * 4 * math.pi + turn
            pts.append((math.cos(a) * rr, -1.55 - t * 1.05, 1.75 + math.sin(a) * rr))
        curve(plates, pts, 0.03, segments=6)
    for side in (-1, 1):
        box(k.teeth, (side * 0.06, -1.05, 1.42), (0.1, 0.05, 0.18))
        for w in (-1, 0, 1):
            thin(rivets, (side * 0.25, -1.15, 1.8 + w * 0.06), (side * 0.75, -1.05, 1.85 + w * 0.15), 0.015, segments=6)
    k.face(0, -1.05, 2.4, s=0.42, brows=15, mouth=None, gap=0.3)
    ell(helmet, (0, -0.15, 2.75), (0.85, 0.85, 0.45))
    torus(helmet, (0, -0.15, 2.6), 0.88, 0.06)
    curve(lamp, [(0, -0.95, 2.6), (0, -0.4, 3.18), (0, 0.4, 3.12)], 0.05)
    cyl(lamp, (0, -0.85, 2.85), (0, -1.05, 2.9), 0.17, 0.21)
    cyl(light, (0, -1.05, 2.9), (0, -1.08, 2.91), 0.18)
    for side in (-1, 1):
        cyl(plates, (side * 0.45, 1.3, 2.4), (side * 0.5, 1.4, 3.05), 0.1)
        cyl(rivets, (side * 0.5, 1.4, 3.0), (side * 0.5, 1.4, 3.1), 0.12)
        for j, s in enumerate((0.12, 0.16, 0.2)):
            ell(smoke, (side * (0.52 + j * 0.06), 1.45 + j * 0.08, 3.25 + j * 0.25), s)
    for side in (-1, 1):
        rbox(plates, (0.55, 0.5, 0.4), 0.12, at(side * 1.0, -0.8, 1.0))
        for dz in (-0.14, 0, 0.14):
            cone(drill, (side * 1.15, -1.0, 1.0 + dz), (side * 1.45, -1.35, 0.85 + dz), 0.09)
        dot(rivets, (side * 1.27, -0.8, 1.0), 0.05)
    for side in (-1, 1):
        x = side * 0.7
        tube(plates, (x, 0.9, 1.0), (x, 0.9, 0.3), 0.21, 0.2)
        torus(rivets, (x, 0.9, 0.6), 0.21, 0.03)
        rbox(iron, (0.42, 0.55, 0.25), 0.08, at(x, 0.75, 0.13))
    return k.finish()


def u_din_din_dun():
    """A big strong ape drummer. Muscular body with chest pecs and abs, shoulder fur tufts, a face
    with a brow ridge, ears, nostrils and a shouting mouth with teeth; a laced drum (V tension
    ropes, hoops, drumheads) on a strap; drumsticks in both hands; wrist bands; knuckles."""
    k = Kit()
    fur, face = k.part("Fur", rgb(95, 62, 40)), k.part("Face", rgb(175, 125, 85))
    drum, skin = k.part("Drum", rgb(200, 60, 50)), k.part("Drumhead", rgb(245, 235, 210))
    band, gold = k.part("Band", rgb(240, 200, 60)), k.part("Gold", rgb(215, 170, 50))
    rope, stick = k.part("Rope", rgb(250, 245, 230)), k.part("Stick", rgb(200, 150, 90))

    ell(fur, (0, 0, 2.6), (1.25, 0.95, 1.4))
    for side in (-1, 1):
        ell(face, (side * 0.35, -0.68, 2.95), (0.38, 0.25, 0.32))
    ell(face, (0, -0.62, 2.25), (0.6, 0.35, 0.55))
    for j in range(2):
        thin(fur, (-0.25, -0.88, 2.4 - j * 0.3), (0.25, -0.88, 2.4 - j * 0.3), 0.02)
    ell(fur, (0, -0.25, 4.15), (0.78, 0.72, 0.7))
    ell(face, (0, -0.78, 4.0), (0.52, 0.28, 0.45))
    ell(fur, (0, -0.92, 4.48), (0.57, 0.16, 0.11))
    for side in (-1, 1):
        ell(face, (side * 0.78, -0.25, 4.25), 0.18)
        ell(fur, (side * 0.8, -0.27, 4.25), (0.08, 0.1, 0.11))
        ell(fur, (side * 0.11, -1.06, 4.05), (0.07, 0.03, 0.05))
    k.face(0, -1.02, 4.27, s=0.48, brows=22, mouth=None, gap=0.25)
    ell(k.mouth, (0, -1.0, 3.75), (0.25, 0.08, 0.17))
    box(k.teeth, (0, -1.05, 3.88), (0.34, 0.04, 0.06))
    box(k.teeth, (0, -1.05, 3.62), (0.28, 0.04, 0.05))
    for side in (-1, 1):
        ell(fur, (side * 1.2, 0, 3.4), 0.42)
        for j in range(3):
            cone(fur, (side * 1.4, 0, 3.55 - j * 0.2), (side * 1.75, -0.05, 3.5 - j * 0.25), 0.11)
        sh, el, hand = (side * 1.3, 0, 3.3), (side * 1.55, -0.35, 2.4), (side * 0.85, -1.15, 2.1)
        tube(fur, sh, el, 0.32, 0.28)
        tube(fur, el, hand, 0.28, 0.24)
        torus(band, (side * 1.12, -0.82, 2.22), 0.25, 0.06, rx=60, ry=side * 30)
        ell(fur, hand, (0.27, 0.25, 0.24))
        for dx in (-0.12, 0, 0.12):
            dot(face, (hand[0] + dx, hand[1] - 0.22, hand[2] + 0.1), (0.07, 0.05, 0.06))
        thin(stick, (hand[0], hand[1], hand[2] + 0.05), (side * 0.3, -1.4, 2.4), 0.04, 0.035)
        ell(stick, (side * 0.27, -1.42, 2.42), 0.07)
    cyl(drum, (0, -0.85, 1.65), (0, -1.3, 1.65), 0.55)
    for y in (-0.86, -1.29):
        cyl(skin, (0, y, 1.65), (0, y + (-0.02 if y < -1 else 0.02), 1.65), 0.52)
        torus(gold, (0, y, 1.65), 0.55, 0.05, rx=90)
    for i in range(8):
        a = math.radians(i * 45)
        b = math.radians(i * 45 + 22.5)
        thin(rope, (math.cos(a) * 0.56, -0.9, 1.65 + math.sin(a) * 0.56), (math.cos(b) * 0.56, -1.25, 1.65 + math.sin(b) * 0.56), 0.018, segments=5)
        thin(rope, (math.cos(b) * 0.56, -1.25, 1.65 + math.sin(b) * 0.56),
             (math.cos(a + math.radians(45)) * 0.56, -0.9, 1.65 + math.sin(a + math.radians(45)) * 0.56), 0.018, segments=5)
    curve(band, [(-0.5, -0.95, 2.05), (-0.85, -0.6, 2.9), (-0.7, -0.2, 3.6), (0.0, 0.5, 3.8), (0.7, 0.4, 3.2),
                 (0.9, -0.2, 2.3), (0.5, -0.9, 2.05)], 0.07)
    for side in (-1, 1):
        x = side * 0.55
        tube(fur, (x, 0, 1.4), (x, 0, 0.35), 0.31, 0.29)
        ell(fur, (x, -0.17, 0.2), (0.33, 0.45, 0.2))
        for dx in (-0.14, 0, 0.14):
            dot(face, (x + dx, -0.58, 0.15), (0.06, 0.04, 0.05))
    return k.finish()


CHARACTERS = {f.__name__: f for f in (
    bananita_dolfinita, blueberrinni_octopussini, bobrini_cocosini, brri_brri_bicus, cocofanto_elefanto,
    el_bobrito_de_kurvito, frulli_frulla, gorillo_watermellondrillo, orangutini_ananasini, rhino_toasterino,
    talpa_di_ferro, u_din_din_dun,
)}
