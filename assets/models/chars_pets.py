"""Pets sold at the Pets stall (see kit.py for the building blocks). Small, about 2 studs tall,
round and cute; they follow their owner around."""
from kit import Kit, box, cone, cyl, ell, rgb, torus, tube


def pebble_pup():
    """A round grey puppy made of smooth pebbles, with floppy ears."""
    k = Kit()
    fur, spots = k.part("Fur", rgb(170, 172, 182)), k.part("Spots", rgb(120, 122, 135))
    ears, nose = k.part("Ears", rgb(110, 112, 125)), k.part("Nose", rgb(40, 40, 45))
    belly = k.part("Belly", rgb(215, 215, 222))
    ell(fur, (0, 0.15, 0.72), (0.55, 0.7, 0.48))
    ell(belly, (0, -0.15, 0.62), (0.38, 0.4, 0.3))
    ell(fur, (0, -0.55, 1.32), 0.5)
    ell(belly, (0, -0.95, 1.18), (0.26, 0.18, 0.18))
    ell(nose, (0, -1.1, 1.26), (0.1, 0.07, 0.07))
    for side in (-1, 1):
        ell(ears, (side * 0.5, -0.5, 1.3), (0.14, 0.24, 0.38), ry=side * 20)
    for x, y, z, r in ((0.3, 0.35, 1.05, 0.14), (-0.25, 0.55, 0.85, 0.11), (0.2, -0.45, 1.72, 0.1)):
        ell(spots, (x, y, z), (r, r, r * 0.5))
    k.face(0, -1.0, 1.42, s=0.42, mouth=None, gap=0.17)
    k.legs(fur, [(-0.3, -0.25), (0.3, -0.25), (-0.3, 0.55), (0.3, 0.55)], top=0.55, r=0.14, bottom=0.05)
    tube(fur, (0, 0.8, 0.85), (0, 1.05, 1.2), 0.08)
    return k.finish()


def lucky_ladybug():
    """A ladybug with a glossy dome shell and clover tips on its antennae."""
    k = Kit()
    shell, dots = k.part("Shell", rgb(230, 45, 50)), k.part("Dots", rgb(25, 20, 25))
    head, leaf = k.part("Head", rgb(35, 30, 40)), k.part("Leaf", rgb(70, 200, 90))
    ell(shell, (0, 0.15, 0.62), (0.72, 0.85, 0.52))
    box(dots, (0, 0.2, 1.1), (0.05, 1.5, 0.12))  # the line between the wings
    for x, y, z, r in ((0.38, -0.2, 0.92, 0.16), (-0.38, -0.2, 0.92, 0.16), (0.48, 0.45, 0.82, 0.14),
                       (-0.48, 0.45, 0.82, 0.14), (0.2, 0.75, 0.75, 0.11), (-0.2, 0.75, 0.75, 0.11)):
        ell(dots, (x, y, z), (r, r, r * 0.45))
    ell(head, (0, -0.72, 0.55), (0.42, 0.36, 0.36))
    k.face(0, -1.0, 0.62, s=0.36, mouth="smile", gap=0.16)
    for side in (-1, 1):
        tube(head, (side * 0.15, -0.8, 0.85), (side * 0.38, -1.05, 1.35), 0.04)
        for a in (-1, 0, 1):
            ell(leaf, (side * 0.38 + a * 0.09, -1.05, 1.42 + abs(a) * -0.04), (0.08, 0.05, 0.08))
        for y in (-0.35, 0.1, 0.55):
            tube(head, (side * 0.5, y, 0.4), (side * 0.75, y - 0.1, 0.08), 0.05)
    return k.finish()


def coin_cat():
    """A chubby golden cat hugging a big lucky coin, one paw waving."""
    k = Kit()
    fur, inner = k.part("Fur", rgb(255, 205, 80)), k.part("Inner", rgb(255, 150, 160))
    coin, rim = k.part("Coin", rgb(255, 225, 90)), k.part("Rim", rgb(215, 150, 30))
    belly = k.part("Belly", rgb(255, 240, 200))
    ell(fur, (0, 0.1, 0.65), (0.6, 0.55, 0.62))
    ell(belly, (0, -0.25, 0.6), (0.4, 0.3, 0.42))
    ell(fur, (0, -0.1, 1.45), (0.58, 0.5, 0.48))
    for side in (-1, 1):
        cone(fur, (side * 0.32, -0.1, 1.75), (side * 0.45, -0.1, 2.15), 0.2)
        cone(inner, (side * 0.32, -0.16, 1.78), (side * 0.43, -0.16, 2.07), 0.12)
        for w in (-1, 1):  # whiskers
            box(rim, (side * 0.55, -0.55, 1.33 + w * 0.06), (0.35, 0.02, 0.025), ry=side * w * 10)
    k.face(0, -0.58, 1.5, s=0.4, mouth="smile", gap=0.2)
    ell(inner, (0, -0.6, 1.36), (0.06, 0.04, 0.04))
    cyl(rim, (0, -0.55, 0.62), (0, -0.7, 0.62), 0.4)
    cyl(coin, (0, -0.58, 0.62), (0, -0.74, 0.62), 0.32)
    box(rim, (0, -0.75, 0.62), (0.08, 0.03, 0.34))
    tube(fur, (0.5, -0.2, 1.0), (0.75, -0.3, 1.55), 0.13)  # waving paw
    ell(belly, (0.77, -0.32, 1.62), 0.15)
    tube(fur, (-0.42, -0.45, 0.85), (-0.2, -0.65, 0.75), 0.12)  # paw on the coin
    k.legs(fur, [(-0.3, -0.25), (0.3, -0.25)], top=0.3, r=0.16, bottom=0.0)
    torus(fur, (0, 0.65, 0.55), 0.3, 0.08, rx=90, ry=0, sx=1, sy=1)
    return k.finish()


def clover_fox():
    """An orange fox with a fluffy white-tipped tail and a four-leaf clover on its head."""
    k = Kit()
    fur, white = k.part("Fur", rgb(255, 135, 45)), k.part("White", rgb(252, 245, 235))
    paws, nose = k.part("Paws", rgb(70, 45, 35)), k.part("Nose", rgb(35, 25, 25))
    leaf = k.part("Leaf", rgb(60, 195, 85))
    ell(fur, (0, 0.2, 0.75), (0.5, 0.75, 0.45))
    ell(white, (0, -0.3, 0.75), (0.32, 0.3, 0.32))
    ell(fur, (0, -0.55, 1.35), (0.48, 0.45, 0.42))
    cone(white, (0, -0.85, 1.25), (0, -1.25, 1.2), 0.2)
    ell(nose, (0, -1.24, 1.21), (0.07, 0.05, 0.05))
    for side in (-1, 1):
        cone(fur, (side * 0.27, -0.5, 1.6), (side * 0.4, -0.5, 2.2), 0.17)
        cone(paws, (side * 0.37, -0.52, 1.98), (side * 0.4, -0.5, 2.2), 0.06)
    k.face(0, -0.92, 1.42, s=0.38, mouth=None, gap=0.17)
    stem = (0.05, -0.45, 1.75)
    tube(leaf, stem, (0.1, -0.4, 2.0), 0.03)
    for dx, dz in ((-0.1, 0), (0.1, 0), (0, 0.1), (0, -0.1)):
        ell(leaf, (0.1 + dx, -0.4, 2.05 + dz), (0.1, 0.03, 0.1))
    k.legs(paws, [(-0.25, -0.15), (0.25, -0.15), (-0.25, 0.6), (0.25, 0.6)], top=0.6, r=0.11, bottom=0.05)
    ell(fur, (0, 1.15, 1.0), (0.28, 0.5, 0.28), rx=-35)
    ell(white, (0, 1.5, 1.32), 0.2)
    return k.finish()


def golden_dragonling():
    """A small golden dragon with flappy orange wings, ivory horns and a spiky back."""
    k = Kit()
    scales, belly = k.part("Scales", rgb(255, 195, 40)), k.part("Belly", rgb(255, 240, 170))
    wing, horn = k.part("Wing", rgb(255, 115, 40)), k.part("Horn", rgb(255, 250, 230))
    ell(scales, (0, 0.15, 0.8), (0.55, 0.7, 0.55))
    ell(belly, (0, -0.25, 0.75), (0.38, 0.32, 0.42))
    ell(scales, (0, -0.5, 1.5), (0.5, 0.48, 0.45))
    ell(scales, (0, -0.95, 1.4), (0.3, 0.25, 0.2))
    for side in (-1, 1):
        ell(horn, (side * 0.1, -1.18, 1.48), (0.04, 0.03, 0.03))  # nostrils
        cone(horn, (side * 0.25, -0.35, 1.85), (side * 0.38, -0.1, 2.3), 0.09)
        # wing: a thin fan of three ribs and the skin between them
        for i in range(3):
            tube(scales, (side * 0.45, 0.2, 1.15), (side * (0.45 + 0.75 * (i + 1) / 3), 0.35, 1.15 + 0.6 - i * 0.15), 0.04)
        ell(wing, (side * 0.85, 0.3, 1.45), (0.45, 0.06, 0.35), ry=side * -20)
    k.face(0, -0.92, 1.62, s=0.38, mouth=None, gap=0.18)
    for i in range(4):
        cone(horn, (0, 0.1 + i * 0.25, 1.32 - i * 0.08), (0, 0.2 + i * 0.25, 1.55 - i * 0.1), 0.08)
    k.legs(scales, [(-0.3, -0.05), (0.3, -0.05), (-0.3, 0.45), (0.3, 0.45)], top=0.55, r=0.13, bottom=0.05)
    cone(scales, (0, 0.75, 0.6), (0, 1.5, 0.35), 0.2)
    cone(wing, (0, 1.45, 0.38), (0, 1.7, 0.32), 0.12)
    return k.finish()


CHARACTERS = {f.__name__: f for f in (pebble_pup, lucky_ladybug, coin_cat, clover_fox, golden_dragonling)}
