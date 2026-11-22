"""Epic brainrots (see kit.py for the building blocks). Faces sit on the head's surface
(Kit.face_on) with glossy eyes; each gets a few secondary details. +Z up, facing -Y."""
import math

from kit import BLACK, WHITE, Kit, box, cone, cyl, ell, ell_stripes, front, on_surface, rgb, shape, torus, tube

SKIN = rgb(235, 190, 155)
BLUSH = rgb(255, 140, 160)


def spikes_around(p, z_low, z_high, radius, count=12, length=0.3):
    for i in range(count):
        a = i * 2 * math.pi / count + 0.2
        z = z_low + (i % 3) * (z_high - z_low) / 2
        cone(p, (math.cos(a) * radius, math.sin(a) * radius, z),
             (math.cos(a) * (radius + length), math.sin(a) * (radius + length), z + 0.1), 0.06)


def ribs_around(p, center_z, half_height, radius, count=8):
    for i in range(count):
        a = i * 2 * math.pi / count
        ell(p, (math.cos(a) * radius, math.sin(a) * radius, center_z), (0.09, 0.09, half_height), rz=math.degrees(a))


def girafa_celestre():
    """A giraffe astronaut: glass helmet with a collar, a little backpack and an antenna."""
    k = Kit()
    hide, spots = k.part("Hide", rgb(242, 202, 92)), k.part("Spots", rgb(168, 106, 46))
    suit, glass = k.part("Suit", rgb(235, 238, 245)), k.part("Glass", rgb(180, 220, 255), transparency=0.55)
    light, blush = k.part("Light", rgb(255, 80, 80)), k.part("Blush", BLUSH)

    body = ((0, 0.3, 2.9), (0.8, 1.3, 0.7))
    ell(hide, *body)
    for d, r in (((0.8, -0.2, 0.6), 0.28), ((-0.8, 0.3, 0.5), 0.3), ((0.6, 0.8, 0.2), 0.24),
                 ((-0.5, -0.6, 0.4), 0.22), ((0, 0.3, 1), 0.26), ((-0.3, 0.9, 0.6), 0.2)):
        ell(spots, on_surface(body, d, 0.2), (r, r, r))
    box(suit, (0, 0.6, 3.6), (0.7, 0.6, 0.5))  # backpack
    cyl(light, (0.25, 0.6, 3.85), (0.25, 0.6, 3.95), 0.08)
    for x, y in ((-0.45, -0.6), (0.45, -0.6), (-0.45, 1.1), (0.45, 1.1)):
        tube(hide, (x, y, 2.6), (x, y, 0.45), 0.17)
        cyl(spots, (x, y, 0), (x, y, 0.35), 0.21, 0.19)
    tube(hide, (0, -0.7, 3.2), (0, -1.1, 4.6), 0.28, 0.24)
    for z in (3.5, 4.0):
        ell(spots, (0.2, -0.9 - (z - 3.5) * 0.3, z), (0.11, 0.14, 0.17))
    head = ((0, -1.25, 4.95), (0.45, 0.55, 0.42))
    ell(hide, *head)
    muzzle = (front(head, 0, -0.18, -0.25), (0.32, 0.3, 0.26))
    ell(hide, *muzzle)
    for side in (-1, 1):
        ell(k.pupil, front(muzzle, side * 0.1, 0.08, -0.02), (0.04, 0.02, 0.03))
        tube(spots, (side * 0.18, -1.1, 5.3), (side * 0.22, -1.1, 5.6), 0.05)
        ell(spots, (side * 0.22, -1.1, 5.65), 0.09)
        ell(hide, (side * 0.45, -1.0, 5.15), (0.2, 0.08, 0.1), rz=side * 25)
    k.face_on(head, 0.19, 0.12, s=0.38, mouth="smile", mouth_z=-0.32, mouth_w=0.7, blush=blush)
    tube(hide, (0, 1.5, 3.0), (0, 1.8, 2.3), 0.06)
    ell(spots, (0, 1.82, 2.2), 0.1)
    ell(glass, (0, -1.25, 5.05), 0.85)
    torus(suit, (0, -1.15, 4.3), 0.48, 0.1, rx=20)
    tube(suit, (0.3, -1.0, 5.85), (0.35, -1.0, 6.3), 0.03)
    ell(light, (0.35, -1.0, 6.33), 0.07)
    return k.finish()


def frigo_camello():
    """A fridge on camel legs, with a camel head, two humps, magnets and a freezer door."""
    k = Kit()
    fridge, handle = k.part("Fridge", rgb(236, 241, 246)), k.part("Handle", rgb(160, 165, 178))
    camel, dark = k.part("Camel", rgb(206, 160, 100)), k.part("Mane", rgb(160, 115, 65))
    magnet, blush = k.part("Magnet", rgb(255, 90, 110)), k.part("Blush", BLUSH)

    box(fridge, (0, 0, 2.75), (1.7, 1.5, 2.5))
    for x in (-0.84, 0.84):  # rounded edges
        cyl(fridge, (x, -0.74, 1.5), (x, -0.74, 4.0), 0.03)
    box(handle, (0, -0.76, 3.25), (1.6, 0.04, 0.05))  # freezer door gap
    box(handle, (0.6, -0.8, 2.45), (0.1, 0.1, 0.9))
    box(handle, (0.6, -0.8, 3.6), (0.1, 0.1, 0.4))
    for x, z, c in ((-0.45, 2.6, magnet), (-0.2, 2.2, dark), (-0.5, 3.6, magnet)):
        cyl(c, (x, -0.75, z), (x, -0.8, z), 0.1)
    for y in (-0.3, 0.35):
        ell(camel, (0, y, 4.0), (0.45, 0.4, 0.38))
    tube(camel, (0, -0.6, 3.6), (0, -1.0, 4.6), 0.24)
    for z in (3.8, 4.1, 4.4):
        ell(dark, (0, -0.68 - (z - 3.8) * 0.5, z + 0.05), (0.1, 0.12, 0.12))
    head = ((0, -1.15, 4.8), (0.4, 0.55, 0.38))
    ell(camel, *head)
    muzzle = (front(head, 0, -0.1, -0.25), (0.32, 0.3, 0.26))
    ell(camel, *muzzle)
    for side in (-1, 1):
        ell(k.pupil, front(muzzle, side * 0.12, 0.06, -0.02), (0.05, 0.02, 0.03))
        ell(camel, (side * 0.35, -0.95, 5.1), (0.14, 0.08, 0.18))
    k.face_on(head, 0.18, 0.15, s=0.38, brows=-8, mouth="smile", mouth_z=-0.28, mouth_w=0.7, blush=blush)
    for x, y in ((-0.6, -0.5), (0.6, -0.5), (-0.6, 0.5), (0.6, 0.5)):
        tube(camel, (x, y, 1.6), (x, y, 0.4), 0.17)
        ell(camel, (x, y, 0.95), (0.21, 0.21, 0.16))  # knobbly knees
        ell(handle, (x, y - 0.05, 0.18), (0.24, 0.28, 0.18))
    return k.finish()


def glorbo_fruttodrillo():
    """A crocodile with a watermelon body: stripes, a bitten-in slice of red with seeds."""
    k = Kit()
    melon, dark = k.part("Melon", rgb(82, 182, 82)), k.part("Dark", rgb(32, 96, 36))
    croc, belly = k.part("Croc", rgb(62, 142, 62)), k.part("Belly", rgb(170, 205, 120))
    red, blush = k.part("Red", rgb(240, 70, 80)), k.part("Blush", BLUSH)

    body = ((0, 0.4, 1.7), (1.25, 1.6, 1.05))
    ell(melon, *body)
    ell_stripes(dark, body[0], body[1], (-0.6, -0.2, 0.2, 0.6))
    ell(red, on_surface(body, (0.3, 0.2, 1), 0.25), (0.55, 0.65, 0.18))  # a slice cut into the top
    for dx, dy in ((-0.15, -0.1), (0.2, 0.15), (0.05, 0.35), (0.35, -0.15)):
        ell(k.pupil, on_surface(body, (0.3 + dx, 0.2 + dy, 1), 0.06), (0.05, 0.08, 0.03))
    head = ((0, -1.3, 1.85), (0.75, 0.75, 0.6))
    ell(croc, *head)
    ell(croc, (0, -2.4, 1.6), (0.55, 1.0, 0.3))
    ell(belly, (0, -2.3, 1.42), (0.48, 0.9, 0.14))
    for side in (-1, 1):
        bump = ((side * 0.3, -1.45, 2.38), (0.26, 0.28, 0.24))
        ell(croc, *bump)
        ell(k.eye, front(bump, 0, 0.0, -0.06), (0.17, 0.09, 0.19))
        ell(k.pupil, front(bump, 0, -0.02, 0.0), (0.1, 0.04, 0.12))
        ell(k.eye, front(bump, -0.04, 0.03, 0.03), (0.035, 0.015, 0.04))
        box(k.brow, front(bump, 0, 0.2, 0.0), (0.24, 0.05, 0.06), ry=side * 10)
        for i in range(4):
            cone(k.teeth, (side * 0.45, -1.9 - i * 0.35, 1.58), (side * 0.47, -1.9 - i * 0.35, 1.4), 0.06)
        ell(k.pupil, (side * 0.15, -3.35, 1.78), (0.05, 0.04, 0.04))
        ell(blush, front(head, side * 0.55, -0.05, -0.02), (0.13, 0.04, 0.08))
    for i in range(4):
        cone(croc, (0, 1.9 + i * 0.3, 1.5 - i * 0.07), (0, 1.95 + i * 0.3, 1.75 - i * 0.07), 0.12)
    cone(croc, (0, 1.9, 1.5), (0, 3.2, 1.2), 0.45)
    k.legs(croc, [(-0.8, -0.5), (0.8, -0.5), (-0.8, 1.2), (0.8, 1.2)], top=1.1, r=0.22, foot=croc, foot_size=0.8, bottom=0.15)
    return k.finish()


def trulimero_trulicina():
    """A fish with cat ears and whiskers, scales, standing on human legs in sneakers."""
    k = Kit()
    fish, fins = k.part("Fish", rgb(122, 168, 208)), k.part("Fins", rgb(86, 126, 172))
    scales, belly = k.part("Scales", rgb(100, 145, 190)), k.part("Belly", rgb(220, 235, 245))
    ears, inner = k.part("Ears", rgb(132, 132, 142)), k.part("Inner", rgb(255, 170, 180))
    skin, shoes = k.part("Skin", SKIN), k.part("Shoes", rgb(240, 90, 80))
    sole = k.part("Sole", WHITE)
    whisker, blush = k.part("Whisker", rgb(60, 60, 70)), k.part("Blush", BLUSH)

    body = ((0, 0.1, 3.0), (0.85, 1.5, 1.05))
    ell(fish, *body)
    ell(belly, (0, -0.1, 2.55), (0.65, 1.2, 0.55))
    for row in range(3):
        for i in range(4):
            ell(scales, on_surface(body, (0.95, -0.1 + i * 0.35 + row * 0.17, 0.35 - row * 0.3), 0.06), (0.05, 0.15, 0.13))
            ell(scales, on_surface(body, (-0.95, -0.1 + i * 0.35 + row * 0.17, 0.35 - row * 0.3), 0.06), (0.05, 0.15, 0.13))
    ell(fins, (0, 1.75, 3.0), (0.1, 0.55, 0.75))
    ell(fins, (0, 0.2, 4.05), (0.08, 0.6, 0.35))
    for side in (-1, 1):
        ell(fins, (side * 0.85, -0.2, 2.8), (0.08, 0.4, 0.25), rz=side * -20)
        cone(ears, (side * 0.45, -0.3, 3.8), (side * 0.6, -0.35, 4.45), 0.28)
        cone(inner, (side * 0.45, -0.42, 3.85), (side * 0.58, -0.44, 4.3), 0.15)
        for w in (-1, 1):
            start = front(body, side * 0.38, -0.1 + w * 0.06, -0.02)
            tube(whisker, start, (side * 1.05, start[1] + 0.1, start[2] + w * 0.08), 0.015)
    k.face_on(body, 0.3, 0.3, s=0.58, brows=-10, mouth="open", mouth_z=-0.15, blush=blush)
    k.legs(skin, [(-0.35, 0.1), (0.35, 0.1)], top=2.2, r=0.17)
    for side in (-1, 1):
        ell(shoes, (side * 0.35, -0.05, 0.22), (0.27, 0.4, 0.22))
        box(sole, (side * 0.35, -0.05, 0.04), (0.5, 0.75, 0.08))
    return k.finish()


def bobritto_bandito():
    """A beaver bandit: bandana mask, cowboy-ish hat with a band, a toy pistol, a scaly tail."""
    k = Kit()
    fur, tail = k.part("Fur", rgb(142, 92, 52)), k.part("Tail", rgb(86, 56, 36))
    hat, band = k.part("Hat", rgb(32, 32, 38)), k.part("Band", rgb(200, 50, 50))
    belly, gun = k.part("Belly", rgb(205, 165, 122)), k.part("Gun", rgb(60, 60, 72))
    nose, blush = k.part("Nose", rgb(45, 30, 30)), k.part("Blush", BLUSH)

    ell(fur, (0, 0, 2.2), (1.0, 0.9, 1.1))
    ell(belly, (0, -0.45, 2.0), (0.7, 0.5, 0.8))
    head = ((0, -0.1, 3.55), (0.75, 0.7, 0.65))
    ell(fur, *head)
    muzzle = (front(head, 0, -0.22, -0.2), (0.42, 0.22, 0.26))
    ell(belly, *muzzle)
    ell(nose, front(muzzle, 0, 0.1, -0.02), (0.12, 0.06, 0.08))
    box(k.teeth, front(muzzle, 0, -0.17, -0.02), (0.24, 0.06, 0.22))
    box(k.pupil, front(muzzle, 0, -0.17, 0.02), (0.02, 0.02, 0.2))
    for side in (-1, 1):
        ell(fur, (side * 0.55, -0.05, 4.05), 0.18)
        ell(belly, (side * 0.56, -0.12, 4.06), 0.1)
        tube(fur, (side * 0.85, -0.1, 2.6), (side * 1.25, -0.6, 2.2), 0.16)
        ell(fur, (side * 1.28, -0.65, 2.15), 0.17)
    k.face_on(head, 0.24, 0.17, s=0.45, brows=25, mouth=None, blush=blush)
    shape(hat, [(0, 0), (0.75, 0), (0.75, 0.04)], (0, -0.4, 3.66), sy=0.3)  # bandit mask band
    box(hat, (0, -0.65, 3.72), (1.25, 0.08, 0.2))
    cyl(hat, (0, -0.1, 4.1), (0, -0.1, 4.18), 0.95)
    torus(hat, (0, -0.1, 4.16), 0.95, 0.05)
    cyl(hat, (0, -0.1, 4.15), (0, -0.1, 4.75), 0.5, 0.45)
    cyl(band, (0, -0.1, 4.22), (0, -0.1, 4.36), 0.51)
    box(gun, (1.3, -0.95, 2.25), (0.2, 0.75, 0.22))
    box(gun, (1.3, -0.65, 2.0), (0.18, 0.2, 0.4), rx=-15)
    cyl(band, (1.3, -1.33, 2.27), (1.3, -1.36, 2.27), 0.08)
    ell(tail, (0, 1.05, 1.4), (0.5, 0.75, 0.12), rx=-30)
    for i in range(3):
        box(nose, (0, 0.85 + i * 0.25, 1.48 + i * 0.13), (0.7, 0.03, 0.03), rx=-30)
    k.legs(fur, [(-0.45, 0), (0.45, 0)], top=1.3, r=0.2, foot=tail, foot_size=0.8)
    return k.finish()


def il_cacto_hipopotamo():
    """A ribbed cactus with a hippo's head, a flower, and brown shoes."""
    k = Kit()
    cactus, ribs = k.part("Cactus", rgb(72, 152, 72)), k.part("Ribs", rgb(52, 122, 55))
    spikes, flower = k.part("Spikes", rgb(250, 240, 200)), k.part("Flower", rgb(255, 200, 60))
    hippo, pink = k.part("Hippo", rgb(162, 146, 172)), k.part("Pink", rgb(245, 170, 185))
    shoes, blush = k.part("Shoes", rgb(142, 92, 52)), k.part("Blush", BLUSH)

    tube(cactus, (0, 0, 1.3), (0, 0, 3.3), 1.05)
    ribs_around(ribs, 2.3, 1.1, 0.98)
    spikes_around(spikes, 1.7, 3.0, 1.0)
    head = ((0, -0.1, 4.0), (1.0, 0.85, 0.75))
    ell(hippo, *head)
    snout = ((0, -0.75, 3.7), (0.85, 0.5, 0.5))
    ell(hippo, *snout)
    ell(pink, front(snout, 0, -0.18, -0.12), (0.6, 0.2, 0.18))
    for side in (-1, 1):
        ell(k.pupil, front(snout, side * 0.3, 0.12, -0.02), (0.1, 0.04, 0.08))
        ell(hippo, (side * 0.6, 0.0, 4.65), (0.18, 0.12, 0.2))
        ell(pink, (side * 0.6, -0.08, 4.66), (0.1, 0.05, 0.12))
        cone(k.teeth, front(snout, side * 0.3, -0.12, -0.02), front(snout, side * 0.32, -0.3, -0.05), 0.06)
    for i in range(5):
        a = i * 2 * math.pi / 5
        ell(flower, (0.35 + math.cos(a) * 0.12, 0.1 + math.sin(a) * 0.12, 4.75), (0.1, 0.1, 0.05))
    ell(blush, (0.35, 0.1, 4.78), 0.06)
    k.face_on(head, 0.32, 0.3, s=0.48, mouth=None, blush=blush)
    k.legs(cactus, [(-0.45, 0), (0.45, 0)], top=1.4, r=0.22, foot=shoes, foot_size=0.95)
    return k.finish()


def ta_ta_ta_sahur():
    """A shiny metal kettle with a lid, a curved spout puffing steam, and wooden legs."""
    k = Kit()
    metal, lid = k.part("Metal", rgb(205, 205, 215)), k.part("Lid", rgb(160, 160, 176))
    wood, steam = k.part("Wood", rgb(142, 92, 52)), k.part("Steam", rgb(245, 248, 255), 0.25)
    blush = k.part("Blush", BLUSH)

    pot = ((0, 0, 2.55), (1.25, 1.2, 1.15))
    ell(metal, *pot)
    torus(lid, (0, 0, 2.0), 1.13, 0.05)
    cyl(lid, (0, 0, 3.5), (0, 0, 3.75), 0.75, 0.6)
    ell(lid, (0, 0, 3.85), 0.2)
    tube(metal, (1.0, -0.3, 2.3), (1.6, -0.45, 2.75), 0.3, 0.2)
    tube(metal, (1.6, -0.45, 2.75), (1.95, -0.55, 3.2), 0.2, 0.12)
    for i, r in enumerate((0.16, 0.2, 0.15)):
        ell(steam, (2.05 + i * 0.12, -0.6, 3.45 + i * 0.28), r)
    torus(wood, (0, 0, 3.6), 0.9, 0.08, rx=90)
    for x in (-0.9, 0.9):
        cyl(lid, (x, 0, 3.5), (x, 0, 3.65), 0.1)
    k.face_on(pot, 0.34, 0.3, s=0.6, brows=18, mouth="open", blush=blush)
    k.legs(wood, [(-0.45, 0), (0.45, 0)], top=1.6, r=0.2, foot=wood)
    return k.finish()


def burbaloni_dogolini():
    """A puppy with long floppy ears, a collar, and a round hairy coconut body."""
    k = Kit()
    coat, face = k.part("Coat", rgb(126, 86, 56)), k.part("Head", rgb(236, 206, 156))
    ears, hair = k.part("Ears", rgb(150, 100, 60)), k.part("Hair", rgb(100, 68, 44))
    collar, tag = k.part("Collar", rgb(60, 150, 230)), k.part("Tag", rgb(255, 210, 60))
    blush = k.part("Blush", BLUSH)

    body = ((0, 0.2, 1.6), (1.2, 1.2, 1.05))
    ell(coat, *body)
    for i in range(14):  # coconut hairs
        a = i * 2.4
        d = (math.cos(a), 0.4 + math.sin(a) * 0.6, 0.2 + (i % 4) * 0.2)
        p = on_surface(body, d, 0.02)
        tube(hair, p, (p[0] * 1.08, p[1] + 0.05, p[2] + 0.12), 0.03)
    torus(collar, (0, -0.4, 2.3), 0.6, 0.08, rx=15)
    cyl(tag, (0, -0.98, 2.15), (0, -1.03, 2.15), 0.1)
    head = ((0, -0.55, 2.95), (0.85, 0.75, 0.75))
    ell(face, *head)
    muzzle = (front(head, 0, -0.25, -0.2), (0.42, 0.3, 0.3))
    ell(face, *muzzle)
    ell(k.pupil, front(muzzle, 0, 0.12, -0.03), (0.15, 0.08, 0.11))
    for side in (-1, 1):
        ell(ears, (side * 0.9, -0.3, 2.65), (0.16, 0.32, 0.65), ry=side * 25)
    ell(hair, (0, -0.7, 3.65), (0.2, 0.15, 0.12))
    k.face_on(head, 0.28, 0.2, s=0.5, brows=-12, mouth="smile", mouth_z=-0.42, mouth_w=0.5, blush=blush)
    ell(coat, (0, 1.35, 1.6), (0.12, 0.3, 0.12), rx=-40)
    k.legs(face, [(-0.55, -0.4), (0.55, -0.4), (-0.55, 0.7), (0.55, 0.7)], top=0.9, r=0.2, bottom=0.15)
    return k.finish()


def espressona_signora():
    """An espresso cup lady: a hat with a bow, pearl necklace, a skirt and high heels."""
    k = Kit()
    cup, coffee = k.part("Cup", WHITE), k.part("Coffee", rgb(92, 56, 30))
    hat, bow = k.part("Hat", rgb(62, 26, 26)), k.part("Bow", rgb(230, 70, 110))
    skirt, skin = k.part("Skirt", rgb(112, 62, 42)), k.part("Skin", SKIN)
    heels, pearls = k.part("Heels", BLACK), k.part("Pearls", rgb(250, 245, 235))
    saucer, blush = k.part("Saucer", rgb(240, 240, 235)), k.part("Blush", BLUSH)

    cyl(cup, (0, 0, 2.6), (0, 0, 4.2), 0.75, 0.95)
    torus(cup, (0, 0, 4.2), 0.93, 0.05)
    cyl(coffee, (0, 0, 4.15), (0, 0, 4.25), 0.88)
    torus(cup, (1.0, 0, 3.45), 0.3, 0.09, rx=90)
    cyl(saucer, (0, 0, 2.5), (0, 0, 2.62), 1.05, 1.1)
    cyl(hat, (0.1, 0, 4.25), (0.1, 0, 4.32), 0.9)
    cyl(hat, (0.1, 0, 4.3), (0.1, 0, 4.75), 0.42, 0.38)
    cyl(bow, (0.1, 0, 4.36), (0.1, 0, 4.46), 0.43)
    for side in (-1, 1):
        ell(bow, (0.55 + side * 0.15, -0.2, 4.45), (0.14, 0.06, 0.09), ry=side * 30)
    ell(bow, (0.55, -0.24, 4.45), 0.06)
    for i in range(11):
        a = math.pi * (0.15 + 0.7 * i / 10)
        ell(pearls, (math.cos(a) * 0.82, -math.sin(a) * 0.82, 2.85 - math.sin(a) * 0.15), 0.06)
    cyl(skirt, (0, 0, 2.2), (0, 0, 2.55), 1.25, 0.8)
    k.face_on(((0, 0, 3.65), (0.88, 0.88, 100)), 0.28, 0.05, s=0.56, brows=-15, mouth="smile", blush=blush)
    for side in (-1, 1):
        tube(skin, (side * 0.8, 0, 3.2), (side * 1.25, -0.2, 2.5), 0.11)
        ell(skin, (side * 1.27, -0.22, 2.45), 0.13)
    k.legs(skin, [(-0.3, 0), (0.3, 0)], top=2.3, r=0.15, bottom=0.35)
    for side in (-1, 1):
        ell(heels, (side * 0.3, -0.12, 0.3), (0.18, 0.3, 0.14))
        tube(heels, (side * 0.3, 0.12, 0.3), (side * 0.3, 0.14, 0.05), 0.05)
    return k.finish()


CHARACTERS = {f.__name__: f for f in (
    girafa_celestre, frigo_camello, glorbo_fruttodrillo, trulimero_trulicina, bobritto_bandito,
    il_cacto_hipopotamo, ta_ta_ta_sahur, burbaloni_dogolini, espressona_signora,
)}
