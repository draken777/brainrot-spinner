"""Rare brainrots (see kit.py for the building blocks). Faces sit on the head's surface
(Kit.face_on) with glossy eyes; each gets a few secondary details. +Z up, facing -Y."""
import math

from kit import Kit, box, cone, cyl, ell, ell_stripes, front, on_surface, rgb, shape, torus, tube

FLAT_CONE = [(0, 0), (1, 0), (0, 1)]
COCONUT, COCONUT_DARK = rgb(122, 82, 52), rgb(72, 46, 30)
GRAY = rgb(152, 152, 162)
BLUSH = rgb(255, 140, 160)


def peel_flaps(p, inner, z, radius, count=3, start=-30, tilt=-35):
    """Banana peel flaps curling out, with their paler inside showing."""
    for i in range(count):
        a = start + i * 360 / count
        r = math.radians(a)
        c = (math.cos(r) * radius, math.sin(r) * radius, z)
        ell(p, c, (0.4, 0.12, 0.6), rx=tilt, rz=a + 90)
        ell(inner, (c[0] * 0.95, c[1] * 0.95, c[2]), (0.34, 0.08, 0.52), rx=tilt, rz=a + 90)


def coconut_hair(p, e, count=16, seed=0.0):
    """Little brown tufts poking out of a coconut ellipsoid."""
    for i in range(count):
        a = i * 2.39996 + seed
        d = (math.cos(a), math.sin(a), (i % 5 - 2) * 0.35)
        start = on_surface(e, d, 0.02)
        tip = on_surface(e, d, -0.16)
        tube(p, start, (tip[0], tip[1], tip[2] + 0.06), 0.035)


def bird_feet(p, x, length=0.4):
    for dx in (-0.18, 0, 0.18):
        tube(p, (x, 0, 0.12), (x + dx, -length, 0.08), 0.06)


def bananita_dolfinita():
    """A dolphin sitting in a banana peel, walking on yellow legs with brown banana-tip feet."""
    k = Kit()
    dolphin, belly = k.part("Dolphin", rgb(122, 172, 232)), k.part("Belly", rgb(222, 236, 250))
    peel, inner = k.part("Peel", rgb(255, 226, 62)), k.part("Inner", rgb(255, 246, 195))
    tip, blush = k.part("Tip", rgb(112, 82, 42)), k.part("Blush", BLUSH)

    cyl(peel, (0, 0, 1.2), (0, 0, 2.5), 0.65, 0.95)
    peel_flaps(peel, inner, 2.55, 0.95, start=0)
    hd = ((0, 0, 3.0), (0.75, 0.75, 1.2))
    ell(dolphin, *hd)
    ell(belly, (0, -0.35, 2.85), (0.5, 0.45, 0.85))
    tube(dolphin, front(hd, 0, 0.15, 0.1), (0, -1.35, 3.1), 0.3, 0.2)
    ell(dolphin, (0, -1.36, 3.1), (0.2, 0.15, 0.18))
    ell(dolphin, (0, -0.1, 4.22), (0.12, 0.12, 0.05))  # blowhole
    ell(tip, (0, -0.1, 4.25), (0.07, 0.07, 0.03))
    shape(dolphin, FLAT_CONE, (0, 0.55, 3.4), sx=0.1, sy=0.4, sz=0.7, rx=-25)
    for side in (-1, 1):
        ell(dolphin, (side * 0.75, -0.1, 2.8), (0.1, 0.3, 0.22), ry=side * 40)
    k.face_on(hd, 0.26, 0.65, s=0.48, brows=-10, mouth="smile", mouth_z=0.02, mouth_w=0.55, blush=blush)
    k.legs(peel, [(-0.3, 0), (0.3, 0)], top=1.4, r=0.15, foot=tip, foot_size=0.75)
    return k.finish()


def blueberrinni_octopussini():
    """A blueberry octopus with a star-shaped crown, a shine, and six curly arms with suckers."""
    k = Kit()
    berry, crown = k.part("Berry", rgb(62, 82, 192)), k.part("Crown", rgb(42, 92, 52))
    shine, arms = k.part("Shine", rgb(140, 160, 240)), k.part("Arms", rgb(152, 92, 202))
    suckers, blush = k.part("Suckers", rgb(220, 170, 240)), k.part("Blush", BLUSH)

    hd = ((0, 0, 2.5), (1.3, 1.3, 1.3))
    ell(berry, *hd)
    ell(shine, on_surface(hd, (-0.5, -0.6, 0.6), 0.08), (0.25, 0.12, 0.2), rz=-30)
    for i in range(5):
        a = math.radians(i * 72)
        cone(crown, (0, 0, 3.72), (math.cos(a) * 0.55, math.sin(a) * 0.55, 3.98), 0.15)
    cyl(crown, (0, 0, 3.7), (0, 0, 4.05), 0.12)
    for i in range(6):
        a = math.radians(i * 60 + 30)
        c, s = math.cos(a), math.sin(a)
        p1, p2, p3 = (c * 0.6, s * 0.6, 1.5), (c * 1.1, s * 1.1, 0.8), (c * 1.6, s * 1.6, 0.3)
        tube(arms, p1, p2, 0.24, 0.2)
        tube(arms, p2, p3, 0.2, 0.12)
        tube(arms, p3, (c * 1.85, s * 1.85, 0.5), 0.12, 0.08)  # curled tip
        ell(arms, (c * 1.9, s * 1.9, 0.62), 0.1)
        for t in (0.35, 0.7):
            q = (p2[0] + (p3[0] - p2[0]) * t, p2[1] + (p3[1] - p2[1]) * t, p2[2] + (p3[2] - p2[2]) * t - 0.12)
            ell(suckers, q, (0.07, 0.07, 0.04))
    k.face_on(hd, 0.36, 0.25, s=0.7, brows=-10, mouth="smile", blush=blush)
    return k.finish()


def bobrini_cocosini():
    """A beaver with a hairy coconut body, buck teeth and a crisscrossed flat tail."""
    k = Kit()
    shell, fur = k.part("Shell", COCONUT), k.part("Fur", rgb(152, 102, 62))
    tail, muzzle_c = k.part("Tail", rgb(92, 62, 40)), k.part("Muzzle", rgb(210, 170, 130))
    hair, blush = k.part("Hair", COCONUT_DARK), k.part("Blush", BLUSH)

    body = ((0, 0, 1.9), (1.15, 1.15, 1.15))
    ell(shell, *body)
    coconut_hair(hair, body)
    hd = ((0, -0.2, 3.35), (0.75, 0.68, 0.65))
    ell(fur, *hd)
    muzzle = (front(hd, 0, -0.2, -0.2), (0.4, 0.22, 0.26))
    ell(muzzle_c, *muzzle)
    ell(k.pupil, front(muzzle, 0, 0.1, -0.02), (0.11, 0.05, 0.07))
    box(k.teeth, front(muzzle, 0, -0.18, -0.02), (0.24, 0.06, 0.22))
    box(k.pupil, front(muzzle, 0, -0.18, 0.02), (0.02, 0.02, 0.2))
    for side in (-1, 1):
        ell(fur, (side * 0.55, -0.1, 3.85), 0.18)
        ell(muzzle_c, (side * 0.56, -0.17, 3.86), 0.1)
        tube(fur, (side * 1.0, -0.3, 2.2), (side * 1.35, -0.6, 1.7), 0.15)
        ell(fur, (side * 1.37, -0.63, 1.65), 0.16)
    k.face_on(hd, 0.23, 0.18, s=0.44, brows=-8, mouth=None, blush=blush)
    ell(tail, (0, 1.15, 0.9), (0.5, 0.75, 0.12), rx=-25)
    for i in range(3):
        box(hair, (0, 0.95 + i * 0.25, 0.99 + i * 0.12), (0.7, 0.03, 0.03), rx=-25)
    k.legs(fur, [(-0.45, -0.1), (0.45, -0.1)], top=1.0, r=0.2, foot=tail, foot_size=0.75)
    return k.finish()


def brri_brri_bicus():
    """A plump white bird in a golden helmet with a red crest, wing tips and a fluffy chest."""
    k = Kit()
    feathers, chest = k.part("Feathers", rgb(228, 228, 218)), k.part("Chest", rgb(250, 250, 242))
    beak, helmet = k.part("Beak", rgb(242, 160, 50)), k.part("Helmet", rgb(218, 178, 62))
    crest, rivets = k.part("Crest", rgb(205, 40, 40)), k.part("Rivets", rgb(160, 125, 40))
    blush = k.part("Blush", BLUSH)

    ell(feathers, (0, 0, 2.4), (1.1, 1.0, 1.25))
    for i in range(3):
        ell(chest, (0, -0.65, 2.0 + i * 0.35), (0.62 - i * 0.08, 0.35, 0.28))
    hd = ((0, -0.2, 3.6), (0.7, 0.7, 0.7))
    ell(feathers, *hd)
    ell(beak, front(hd, 0, -0.12, -0.08), (0.24, 0.32, 0.12))
    ell(beak, front(hd, 0, -0.24, -0.08), (0.2, 0.26, 0.08))
    ell(helmet, (0, -0.15, 3.78), (0.74, 0.74, 0.58))
    torus(rivets, (0, -0.15, 3.48), 0.7, 0.04)
    for i in range(6):
        a = math.pi * (0.2 + 0.6 * i / 5)
        ell(rivets, (math.cos(a) * 0.72, -0.15 - math.sin(a) * 0.72, 3.52), 0.04)
    for i in range(7):
        a = math.radians(-60 + i * 25)
        ell(crest, (0, -0.15 + math.sin(a) * 0.65, 3.78 + math.cos(a) * 0.65), (0.08, 0.16, 0.24), rx=math.degrees(a))
    for side in (-1, 1):
        ell(feathers, (side * 1.05, 0.1, 2.5), (0.2, 0.55, 0.75), ry=side * 15)
        for j in range(3):
            ell(chest, (side * 1.1, 0.35 + j * 0.12, 2.0 - j * 0.15), (0.12, 0.2, 0.2), ry=side * 15)
    k.face_on(hd, 0.22, 0.02, s=0.36, brows=20, mouth=None, blush=blush)
    k.legs(beak, [(-0.4, 0), (0.4, 0)], top=1.3, r=0.1)
    for side in (-1, 1):
        bird_feet(beak, side * 0.4)
    return k.finish()


def cocofanto_elefanto():
    """An elephant whose body is a big hairy coconut, with curled trunk and tusks."""
    k = Kit()
    shell, dark = k.part("Shell", COCONUT), k.part("Dark", COCONUT_DARK)
    skin, ears = k.part("Skin", GRAY), k.part("Ears", rgb(190, 165, 180))
    tusks, toes = k.part("Tusks", rgb(250, 245, 230)), k.part("Toes", rgb(225, 220, 210))
    blush = k.part("Blush", BLUSH)

    body = ((0, 0.4, 2.2), (1.45, 1.45, 1.45))
    ell(shell, *body)
    coconut_hair(dark, body, count=18, seed=0.7)
    for x, z in ((-0.4, 3.1), (0.4, 3.1), (0, 2.75)):
        ell(dark, (x, 0.9, z + 0.2), (0.17, 0.12, 0.17), rx=-50)
    hd = ((0, -1.1, 2.9), (0.85, 0.75, 0.8))
    ell(skin, *hd)
    trunk = [front(hd, 0, -0.15, 0.1), (0, -2.1, 1.95), (0, -2.35, 1.5), (0, -2.55, 1.35), (0, -2.6, 1.55)]
    for i, (a, b) in enumerate(zip(trunk, trunk[1:])):
        tube(skin, a, b, 0.28 - i * 0.04, 0.24 - i * 0.04)
    for side in (-1, 1):
        ell(ears, (side * 0.95, -0.85, 3.0), (0.14, 0.65, 0.7), rz=side * 20)
        tube(tusks, (side * 0.3, -1.65, 2.45), (side * 0.48, -2.08, 2.3), 0.09, 0.04)
    k.face_on(hd, 0.3, 0.25, s=0.5, mouth=None, blush=blush)
    for x, y in ((-0.7, -0.4), (0.7, -0.4), (-0.7, 1.2), (0.7, 1.2)):
        tube(skin, (x, y, 1.3), (x, y, 0.48), 0.28)
        for dx in (-0.12, 0.0, 0.12):
            ell(toes, (x + dx, y - 0.24, 0.15), (0.07, 0.04, 0.06))
    return k.finish()


def el_bobrito_de_kurvito():
    """A little red devil beaver with curved black horns, a cape and a pointed tail."""
    k = Kit()
    fur, face = k.part("Fur", rgb(132, 36, 36)), k.part("Face", rgb(162, 56, 50))
    horns, cape = k.part("Horns", rgb(32, 32, 32)), k.part("Cape", rgb(30, 22, 30))
    lining, blush = k.part("Lining", rgb(200, 30, 40)), k.part("Blush", BLUSH)

    ell(fur, (0, 0, 2.1), (1.0, 0.9, 1.1))
    shape(cape, [(0, 3.05), (0.8, 2.9), (1.05, 1.9), (1.15, 1.1), (0, 1.1)], (0, 0.15, 0), sy=0.9)
    ell(lining, (0, -0.68, 2.0), (0.6, 0.06, 0.85))
    ell(fur, (0, -0.66, 2.0), (0.55, 0.06, 0.8))
    hd = ((0, -0.1, 3.45), (0.78, 0.7, 0.68))
    ell(fur, *hd)
    muzzle = (front(hd, 0, -0.2, -0.2), (0.4, 0.22, 0.28))
    ell(face, *muzzle)
    ell(k.pupil, front(muzzle, 0, 0.1, -0.02), (0.1, 0.05, 0.07))
    box(k.teeth, front(muzzle, 0, -0.2, -0.02), (0.24, 0.06, 0.2))
    for side in (-1, 1):
        tube(horns, (side * 0.35, -0.1, 3.95), (side * 0.6, -0.05, 4.35), 0.14, 0.09)
        tube(horns, (side * 0.6, -0.05, 4.35), (side * 0.5, -0.1, 4.7), 0.09, 0.02)
        tube(fur, (side * 0.85, -0.1, 2.5), (side * 1.25, -0.5, 2.0), 0.15)
        ell(face, (side * 1.27, -0.53, 1.95), 0.15)
    k.face_on(hd, 0.24, 0.2, s=0.45, brows=25, mouth=None, blush=blush)
    tube(fur, (0, 0.85, 1.6), (0, 1.3, 2.0), 0.07)
    tube(fur, (0, 1.3, 2.0), (0, 1.5, 2.3), 0.07)
    cone(horns, (0, 1.5, 2.25), (0, 1.65, 2.75), 0.22)
    k.legs(fur, [(-0.45, 0), (0.45, 0)], top=1.2, r=0.2, foot=horns, foot_size=0.75)
    return k.finish()


def frulli_frulla():
    """A round black bird with orange wings, aviator goggles with lenses, and a feather tuft."""
    k = Kit()
    body, orange = k.part("Body", rgb(36, 36, 46)), k.part("Orange", rgb(252, 142, 40))
    goggles, lens = k.part("Goggles", rgb(205, 210, 220)), k.part("Lens", rgb(160, 220, 255), 0.4)
    belly, strap = k.part("Belly", rgb(80, 80, 95)), k.part("Strap", rgb(120, 80, 50))

    hd = ((0, 0, 2.3), (1.0, 0.95, 1.3))
    ell(body, *hd)
    ell(belly, front(hd, 0, -0.45, -0.3), (0.62, 0.35, 0.65))
    ell(orange, front(hd, 0, 0.15, -0.1), (0.24, 0.42, 0.13))
    ell(orange, front(hd, 0, 0.03, -0.12), (0.2, 0.34, 0.08))
    for side in (-1, 1):
        ell(orange, (side * 1.0, 0.1, 2.3), (0.18, 0.55, 0.8), ry=side * 20)
        for j in range(3):
            ell(orange, (side * 1.05, 0.35 + j * 0.1, 1.75 - j * 0.15), (0.13, 0.15, 0.2), ry=side * 20)
    for i, a in enumerate((-20, 0, 20)):
        tube(body, (0, 0.05, 3.5), (math.sin(math.radians(a)) * 0.3, 0.1, 3.95 - abs(a) * 0.006), 0.06, 0.03)
    k.face_on(hd, 0.32, 0.65, s=0.5, mouth=None)
    for side in (-1, 1):
        c = front(hd, side * 0.32, 0.62, 0.02)
        torus(goggles, c, 0.25, 0.06, rx=90, rz=side * 15)
        ell(lens, (c[0], c[1] - 0.04, c[2]), (0.24, 0.03, 0.24), rz=side * 15)
    box(goggles, front(hd, 0, 0.62, 0.04), (0.2, 0.05, 0.06))
    torus(strap, (0, 0, 2.92), 0.9, 0.05, sx=1.0, sy=0.95)
    k.legs(orange, [(-0.35, 0), (0.35, 0)], top=1.1, r=0.1)
    for side in (-1, 1):
        bird_feet(orange, side * 0.35, 0.35)
    return k.finish()


def gorillo_watermellondrillo():
    """A gorilla with a watermelon body (with a slice cut out) and long knuckle-walking arms."""
    k = Kit()
    melon, dark = k.part("Melon", rgb(72, 172, 72)), k.part("Dark", rgb(32, 92, 32))
    red, rind = k.part("Red", rgb(240, 70, 80)), k.part("Rind", rgb(220, 240, 200))
    fur, face = k.part("Fur", rgb(62, 62, 67)), k.part("Face", rgb(112, 106, 112))
    nails = k.part("Nails", rgb(40, 40, 45))

    c, r = (0, 0.1, 2.3), (1.3, 1.1, 1.25)
    ell(melon, c, r)
    ell_stripes(dark, c, r, (-0.6, -0.2, 0.2, 0.6))
    ell(rind, on_surface((c, r), (0.5, -0.7, 0.25), 0.18), (0.4, 0.1, 0.42), rz=30)
    ell(red, on_surface((c, r), (0.5, -0.7, 0.25), 0.12), (0.34, 0.1, 0.36), rz=30)
    for dz in (-0.15, 0.1):
        ell(k.pupil, on_surface((c, r), (0.5, -0.7, 0.25 + dz * 0.5), 0.04), (0.04, 0.03, 0.06))
    hd = ((0, -0.35, 3.75), (0.8, 0.7, 0.7))
    ell(fur, *hd)
    muzzle = (front(hd, 0, -0.2, -0.22), (0.5, 0.3, 0.38))
    ell(face, *muzzle)
    ell(fur, front(hd, 0, 0.32, -0.08), (0.62, 0.15, 0.13))  # brow ridge
    for side in (-1, 1):
        ell(k.pupil, front(muzzle, side * 0.12, 0.12, -0.02), (0.06, 0.03, 0.04))
        ell(fur, (side * 1.25, -0.2, 3.0), 0.35)
        tube(fur, (side * 1.3, -0.2, 2.9), (side * 1.55, -0.5, 0.5), 0.28, 0.24)
        ell(fur, (side * 1.55, -0.55, 0.35), (0.3, 0.32, 0.25))
        for dx in (-0.12, 0, 0.12):
            ell(nails, (side * 1.55 + dx, -0.82, 0.3), (0.05, 0.04, 0.05))
    k.face_on(hd, 0.25, 0.12, s=0.42, brows=25, mouth="flat", mouth_z=-0.32, mouth_w=0.55)
    k.legs(fur, [(-0.5, 0), (0.5, 0)], top=1.2, r=0.26, foot=fur, foot_size=0.9)
    return k.finish()


def orangutini_ananasini():
    """An orangutan with a pineapple body (diamond pattern) and a tall leafy top."""
    k = Kit()
    pine, bumps = k.part("Pine", rgb(242, 202, 62)), k.part("Bumps", rgb(202, 146, 40))
    fur, face = k.part("Fur", rgb(202, 102, 40)), k.part("Face", rgb(232, 172, 122))
    leaves, dark = k.part("Leaves", rgb(62, 152, 62)), k.part("DarkLeaf", rgb(40, 115, 45))
    blush = k.part("Blush", BLUSH)

    body = ((0, 0, 2.3), (1.1, 1.0, 1.4))
    ell(pine, *body)
    for row in range(5):
        z = 1.3 + row * 0.5
        for i in range(8):
            a = math.radians(i * 45 + row * 22.5)
            ell(bumps, on_surface(body, (math.cos(a), math.sin(a), (z - 2.3) / 1.4 * 0.9), 0.04), 0.09)
    hd = ((0, -0.2, 3.95), (0.75, 0.68, 0.65))
    ell(fur, *hd)
    muzzle = (front(hd, 0, -0.12, -0.25), (0.5, 0.25, 0.42))
    ell(face, *muzzle)
    for i in range(8):
        a = math.radians(i * 45)
        part = leaves if i % 2 == 0 else dark
        ell(part, (math.cos(a) * 0.3, math.sin(a) * 0.3 - 0.2, 4.78), (0.12, 0.12, 0.5 if i % 2 == 0 else 0.38),
            rx=-math.sin(a) * 35, ry=math.cos(a) * 35)
    for side in (-1, 1):
        ell(fur, (side * 0.72, -0.2, 4.0), 0.2)
        ell(face, (side * 0.74, -0.27, 4.0), 0.11)
        tube(fur, (side * 1.0, -0.2, 2.9), (side * 1.45, -0.4, 1.0), 0.18)
        ell(fur, (side * 1.48, -0.42, 0.9), 0.22)
        ell(k.pupil, front(muzzle, side * 0.1, 0.08, -0.02), (0.05, 0.03, 0.04))
    k.face_on(hd, 0.24, 0.12, s=0.42, brows=-10, mouth="smile", mouth_z=-0.33, mouth_w=0.6, blush=blush)
    k.legs(fur, [(-0.45, 0), (0.45, 0)], top=1.1, r=0.2, foot=fur, foot_size=0.8)
    return k.finish()


def rhino_toasterino():
    """A rhino whose body is a chrome toaster with two slices of toast popping out."""
    k = Kit()
    metal, dark = k.part("Metal", rgb(195, 195, 205)), k.part("Dark", rgb(60, 60, 72))
    toast, crust = k.part("Toast", rgb(238, 192, 122)), k.part("Crust", rgb(172, 112, 50))
    skin, horn = k.part("Skin", rgb(132, 132, 142)), k.part("Horn", rgb(242, 236, 222))
    dial, blush = k.part("Dial", rgb(230, 60, 50)), k.part("Blush", BLUSH)

    box(metal, (0, 0.3, 2.2), (2.0, 2.0, 1.6))
    for x in (-1.0, 1.0):
        for z in (1.4, 3.0):
            cyl(metal, (x, -0.7, z), (x, 1.3, z), 0.06)
    for y in (-0.05, 0.65):
        box(dark, (0, y, 3.0), (1.4, 0.3, 0.04))
        box(crust, (0, y, 3.35), (1.15, 0.2, 0.8))
        box(toast, (0, y, 3.35), (1.0, 0.22, 0.68))
        for dx in (-0.25, 0.2):
            ell(crust, (dx, y - 0.12, 3.4 + dx * 0.4), (0.06, 0.02, 0.05))
    box(dark, (1.02, 0.3, 2.5), (0.1, 0.2, 0.5))
    cyl(dial, (1.0, 0.9, 1.9), (1.08, 0.9, 1.9), 0.15)
    hd = ((0, -1.0, 2.35), (0.75, 0.7, 0.65))
    ell(skin, *hd)
    snout = ((0, -1.55, 2.15), (0.5, 0.4, 0.4))
    ell(skin, *snout)
    cone(horn, (0, -1.75, 2.45), (0, -1.95, 3.2), 0.2)
    cone(horn, (0, -1.35, 2.75), (0, -1.4, 3.0), 0.1)
    for side in (-1, 1):
        cone(skin, (side * 0.45, -0.85, 2.85), (side * 0.55, -0.85, 3.25), 0.13)
        ell(k.pupil, front(snout, side * 0.16, -0.05, -0.02), (0.05, 0.03, 0.06))
    k.face_on(hd, 0.28, 0.25, s=0.38, brows=18, mouth=None, blush=blush)
    k.legs(skin, [(-0.7, -0.4), (0.7, -0.4), (-0.7, 1.0), (0.7, 1.0)], top=1.5, r=0.25, bottom=0.2)
    return k.finish()


def talpa_di_ferro():
    """An iron mole with riveted plates, a spinning drill nose and big digging claws."""
    k = Kit()
    iron, plates = k.part("Iron", rgb(117, 117, 127)), k.part("Plates", rgb(86, 86, 96))
    nose, drill = k.part("Nose", rgb(242, 150, 160)), k.part("Drill", rgb(205, 205, 215))
    rivets, lamp = k.part("Rivets", rgb(170, 170, 180)), k.part("Lamp", rgb(255, 230, 120))

    body = ((0, 0.2, 1.8), (1.2, 1.5, 1.1))
    ell(iron, *body)
    for y in (-0.4, 0.2, 0.8):
        ell(plates, (0, y + 0.2, 1.85), (1.22, 0.12, 1.12))
        for i in range(5):
            a = math.pi * (0.1 + 0.8 * i / 4)
            ell(rivets, (math.cos(a) * 1.22, y + 0.2 - 0.12, 1.85 + math.sin(a) * 1.1), 0.05)
    cyl(plates, (0, -0.4, 2.85), (0, -0.4, 3.0), 0.22)
    ell(lamp, (0, -0.55, 2.92), (0.15, 0.1, 0.12))
    ell(nose, (0, -1.25, 1.75), 0.3)
    cyl(drill, (0, -1.45, 1.75), (0, -1.6, 1.75), 0.32)
    cone(drill, (0, -1.6, 1.75), (0, -2.6, 1.75), 0.3)
    for i in range(3):
        torus(plates, (0, -1.75 - i * 0.28, 1.75), 0.26 - i * 0.07, 0.04, rx=90)
    for side in (-1, 1):
        for dz in (-0.12, 0, 0.12):
            cone(drill, (side * 1.0, -0.9, 1.0 + dz), (side * 1.35, -1.25, 0.9 + dz), 0.08)
        ell(plates, (side * 1.0, -0.8, 1.0), (0.35, 0.3, 0.25))
    k.face_on(body, 0.3, 0.55, s=0.4, brows=15, mouth=None)
    k.legs(plates, [(-0.7, 0.9), (0.7, 0.9)], top=1.0, r=0.2, bottom=0.15)
    return k.finish()


def u_din_din_dun():
    """A big strong ape with a broad chest, heavy brow, long arms and knuckles."""
    k = Kit()
    fur, face = k.part("Fur", rgb(96, 62, 40)), k.part("Face", rgb(178, 128, 88))
    dark, blush = k.part("Dark", rgb(70, 45, 30)), k.part("Blush", BLUSH)

    ell(fur, (0, 0, 2.6), (1.25, 0.95, 1.4))
    ell(face, (0, -0.62, 2.35), (0.68, 0.38, 0.72))  # chest
    hd = ((0, -0.25, 4.15), (0.78, 0.72, 0.7))
    ell(fur, *hd)
    muzzle = (front(hd, 0, -0.18, -0.25), (0.52, 0.28, 0.45))
    ell(face, *muzzle)
    ell(dark, front(hd, 0, 0.32, -0.06), (0.6, 0.14, 0.12))
    for i in range(3):
        tube(fur, (0, 0, 4.82), ((i - 1) * 0.15, 0.05, 5.05), 0.06, 0.02)
    for side in (-1, 1):
        ell(face, (side * 0.78, -0.25, 4.25), 0.18)
        ell(fur, (side * 1.2, 0, 3.4), 0.42)
        tube(fur, (side * 1.3, 0, 3.3), (side * 1.6, -0.3, 0.6), 0.32, 0.26)
        ell(fur, (side * 1.6, -0.35, 0.45), (0.32, 0.34, 0.28))
        ell(k.pupil, front(muzzle, side * 0.12, 0.12, -0.02), (0.06, 0.03, 0.04))
    k.face_on(hd, 0.25, 0.12, s=0.46, brows=22, mouth="open", mouth_z=-0.35, blush=blush)
    k.legs(fur, [(-0.55, 0), (0.55, 0)], top=1.4, r=0.3, foot=fur, foot_size=0.95)
    return k.finish()


CHARACTERS = {f.__name__: f for f in (
    bananita_dolfinita, blueberrinni_octopussini, bobrini_cocosini, brri_brri_bicus, cocofanto_elefanto,
    el_bobrito_de_kurvito, frulli_frulla, gorillo_watermellondrillo, orangutini_ananasini, rhino_toasterino,
    talpa_di_ferro, u_din_din_dun,
)}
