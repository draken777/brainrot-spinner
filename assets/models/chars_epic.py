"""Epic brainrots (see kit.py for the building blocks)."""
import math

from kit import BLACK, WHITE, Kit, box, cone, cyl, ell, ell_stripes, rgb, torus, tube

SKIN = rgb(235, 190, 155)


def spikes_around(p, z_low, z_high, radius, count=10, length=0.32):
    for i in range(count):
        a = i * 2 * math.pi / count
        z = z_low + (i % 3) * (z_high - z_low) / 2
        cone(p, (math.cos(a) * radius, math.sin(a) * radius, z),
             (math.cos(a) * (radius + length), math.sin(a) * (radius + length), z + 0.1), 0.07)


def girafa_celestre():
    """A giraffe astronaut with a glass space helmet."""
    k = Kit()
    hide, spots = k.part("Hide", rgb(240, 200, 90)), k.part("Spots", rgb(165, 105, 45))
    glass = k.part("Glass", rgb(180, 220, 255), transparency=0.55)
    ell(hide, (0, 0.3, 2.9), (0.8, 1.3, 0.7))
    for x, y, z in ((0.6, 0.0, 3.2), (-0.6, 0.6, 3.0), (0.4, 1.1, 2.6), (-0.5, -0.4, 2.6), (0, 0.5, 3.55)):
        ell(spots, (x, y, z), (0.3, 0.3, 0.25))
    k.legs(hide, [(-0.45, -0.6), (0.45, -0.6), (-0.45, 1.1), (0.45, 1.1)], top=2.6, r=0.17, bottom=0.25)
    for x, y in ((-0.45, -0.6), (0.45, -0.6), (-0.45, 1.1), (0.45, 1.1)):
        cyl(spots, (x, y, 0), (x, y, 0.3), 0.2)
    tube(hide, (0, -0.7, 3.2), (0, -1.1, 4.6), 0.28, 0.24)
    ell(spots, (0.2, -0.95, 4.0), (0.12, 0.15, 0.2))
    ell(hide, (0, -1.25, 4.95), (0.45, 0.55, 0.42))
    ell(hide, (0, -1.7, 4.8), (0.32, 0.3, 0.26))  # muzzle
    for side in (-1, 1):
        tube(spots, (side * 0.18, -1.1, 5.3), (side * 0.22, -1.1, 5.6), 0.05)
        ell(spots, (side * 0.22, -1.1, 5.65), 0.09)
        ell(hide, (side * 0.45, -1.0, 5.15), (0.2, 0.08, 0.1), rz=side * 25)
    tube(hide, (0, 1.5, 3.0), (0, 1.8, 2.3), 0.06)
    ell(spots, (0, 1.82, 2.2), 0.1)
    k.face(0, -1.72, 5.12, s=0.42, brows=None, mouth=None, gap=0.2)
    ell(k.mouth, (0, -1.98, 4.72), (0.15, 0.05, 0.05))
    ell(glass, (0, -1.25, 5.05), 0.85)
    torus(glass, (0, -1.15, 4.35), 0.45, 0.08, rx=20)
    return k.finish()


def frigo_camello():
    """A fridge on camel legs, with a camel head and two humps."""
    k = Kit()
    fridge, handle = k.part("Fridge", rgb(235, 240, 245)), k.part("Handle", rgb(160, 165, 175))
    camel = k.part("Camel", rgb(205, 160, 100))
    box(fridge, (0, 0, 2.75), (1.7, 1.5, 2.5))
    box(handle, (0, -0.76, 3.1), (1.6, 0.04, 0.05))  # door gap
    box(handle, (0.6, -0.8, 2.4), (0.1, 0.1, 0.9))
    box(handle, (0.6, -0.8, 3.55), (0.1, 0.1, 0.5))
    for y in (-0.3, 0.35):
        ell(camel, (0, y, 4.0), (0.45, 0.4, 0.35))
    tube(camel, (0, -0.6, 3.6), (0, -1.0, 4.6), 0.24)
    ell(camel, (0, -1.15, 4.8), (0.4, 0.55, 0.38))
    ell(camel, (0, -1.6, 4.68), (0.32, 0.3, 0.26))
    for side in (-1, 1):
        ell(camel, (side * 0.35, -0.95, 5.1), (0.14, 0.08, 0.18))
    k.face(0, -1.6, 4.95, s=0.4, brows=-8, mouth=None, gap=0.2)
    ell(k.mouth, (0, -1.9, 4.6), (0.16, 0.05, 0.05))
    k.legs(camel, [(-0.6, -0.5), (0.6, -0.5), (-0.6, 0.5), (0.6, 0.5)], top=1.6, r=0.17, bottom=0.3)
    for x, y in ((-0.6, -0.5), (0.6, -0.5), (-0.6, 0.5), (0.6, 0.5)):
        ell(handle, (x, y - 0.05, 0.18), (0.24, 0.28, 0.18))
    return k.finish()


def glorbo_fruttodrillo():
    """A crocodile with a watermelon body."""
    k = Kit()
    melon, dark = k.part("Melon", rgb(80, 180, 80)), k.part("Dark", rgb(30, 95, 35))
    croc = k.part("Croc", rgb(60, 140, 60))
    ell(melon, (0, 0.4, 1.7), (1.25, 1.6, 1.05))
    ell_stripes(dark, (0, 0.4, 1.7), (1.25, 1.6, 1.05), (-0.6, -0.2, 0.2, 0.6))
    ell(croc, (0, -1.3, 1.85), (0.75, 0.75, 0.6))
    ell(croc, (0, -2.4, 1.6), (0.55, 1.0, 0.3))
    for side in (-1, 1):
        ell(croc, (side * 0.3, -1.45, 2.4), (0.24, 0.26, 0.22))
        for i in range(4):
            cone(k.teeth, (side * 0.45, -1.9 - i * 0.35, 1.58), (side * 0.47, -1.9 - i * 0.35, 1.4), 0.06)
    for side in (-1, 1):
        ell(k.pupil, (side * 0.15, -3.35, 1.78), (0.05, 0.04, 0.04))
    k.face(0, -1.72, 2.48, s=0.5, brows=-10, mouth=None, gap=0.3)
    cone(croc, (0, 1.9, 1.5), (0, 3.2, 1.2), 0.45)
    k.legs(croc, [(-0.8, -0.5), (0.8, -0.5), (-0.8, 1.2), (0.8, 1.2)], top=1.1, r=0.22, foot=croc, foot_size=0.8, bottom=0.15)
    return k.finish()


def trulimero_trulicina():
    """A fish with cat ears, standing on human legs."""
    k = Kit()
    fish, fins = k.part("Fish", rgb(120, 165, 205)), k.part("Fins", rgb(85, 125, 170))
    ears, skin = k.part("Ears", rgb(130, 130, 140)), k.part("Skin", SKIN)
    ell(fish, (0, 0.1, 3.0), (0.85, 1.5, 1.05))
    ell(fins, (0, 1.75, 3.0), (0.1, 0.55, 0.75))  # tail
    ell(fins, (0, 0.2, 4.05), (0.08, 0.6, 0.35))  # top fin
    for side in (-1, 1):
        ell(fins, (side * 0.85, -0.2, 2.8), (0.08, 0.4, 0.25), rz=side * -20)
        cone(ears, (side * 0.45, -0.3, 3.8), (side * 0.6, -0.35, 4.45), 0.28)
    k.face(0, -1.25, 3.3, s=0.6, brows=-10, mouth="open", gap=0.3)
    k.legs(skin, [(-0.35, 0.1), (0.35, 0.1)], top=2.2, r=0.17, foot=skin)
    return k.finish()


def bobritto_bandito():
    """A beaver bandit with a black hat, a mask and a toy pistol."""
    k = Kit()
    fur, tail = k.part("Fur", rgb(140, 90, 50)), k.part("Tail", rgb(85, 55, 35))
    hat, belly = k.part("Hat", rgb(30, 30, 35)), k.part("Belly", rgb(200, 160, 120))
    gun = k.part("Gun", rgb(60, 60, 70))
    ell(fur, (0, 0, 2.2), (1.0, 0.9, 1.1))
    ell(belly, (0, -0.45, 2.0), (0.7, 0.5, 0.8))
    ell(fur, (0, -0.1, 3.55), (0.75, 0.7, 0.65))
    ell(belly, (0, -0.7, 3.35), (0.4, 0.2, 0.25))
    for side in (-1, 1):
        ell(fur, (side * 0.55, -0.05, 4.05), 0.18)
        tube(fur, (side * 0.85, -0.1, 2.6), (side * 1.25, -0.6, 2.2), 0.16)
    box(k.teeth, (0, -0.86, 3.12), (0.26, 0.06, 0.24))
    box(hat, (0, -0.55, 3.75), (1.3, 0.25, 0.22))  # bandit mask
    cyl(hat, (0, -0.1, 4.1), (0, -0.1, 4.18), 0.95)
    cyl(hat, (0, -0.1, 4.15), (0, -0.1, 4.75), 0.5, 0.45)
    k.face(0, -0.72, 3.75, s=0.45, brows=25, mouth=None, gap=0.23)
    box(gun, (1.3, -0.95, 2.25), (0.2, 0.75, 0.22))
    box(gun, (1.3, -0.65, 2.0), (0.18, 0.2, 0.4), rx=-15)
    ell(tail, (0, 1.05, 1.4), (0.5, 0.75, 0.12), rx=-30)
    k.legs(fur, [(-0.45, 0), (0.45, 0)], top=1.3, r=0.2, foot=tail, foot_size=0.8)
    return k.finish()


def il_cacto_hipopotamo():
    """A cactus with a hippo's head, in brown shoes."""
    k = Kit()
    cactus, spikes = k.part("Cactus", rgb(70, 150, 70)), k.part("Spikes", rgb(250, 240, 200))
    hippo, shoes = k.part("Hippo", rgb(160, 145, 170)), k.part("Shoes", rgb(140, 90, 50))
    tube(cactus, (0, 0, 1.3), (0, 0, 3.3), 1.05)
    spikes_around(spikes, 1.7, 3.0, 1.0)
    ell(hippo, (0, -0.1, 4.0), (1.0, 0.85, 0.75))
    ell(hippo, (0, -0.75, 3.7), (0.85, 0.5, 0.5))
    for side in (-1, 1):
        ell(k.pupil, (side * 0.3, -1.22, 3.85), (0.1, 0.05, 0.08))
        ell(hippo, (side * 0.6, 0.0, 4.65), (0.18, 0.12, 0.2))
    k.face(0, -0.72, 4.35, s=0.5, brows=None, mouth=None, gap=0.32)
    ell(k.mouth, (0, -1.2, 3.45), (0.5, 0.08, 0.08))
    k.legs(cactus, [(-0.45, 0), (0.45, 0)], top=1.4, r=0.22, foot=shoes, foot_size=0.95)
    return k.finish()


def ta_ta_ta_sahur():
    """A metal kettle with a spout, a lid and wooden legs."""
    k = Kit()
    metal, lid = k.part("Metal", rgb(200, 200, 210)), k.part("Lid", rgb(160, 160, 175))
    wood = k.part("Wood", rgb(140, 90, 50))
    ell(metal, (0, 0, 2.55), (1.25, 1.2, 1.15))
    cyl(lid, (0, 0, 3.5), (0, 0, 3.75), 0.75, 0.6)
    ell(lid, (0, 0, 3.85), 0.2)
    cyl(metal, (1.0, -0.3, 2.3), (1.9, -0.6, 3.1), 0.3, 0.12)  # spout
    torus(wood, (0, 0, 3.6), 0.9, 0.08, rx=90)  # handle arch
    k.face(0, -1.15, 2.85, s=0.62, brows=18, mouth="open", gap=0.34)
    k.legs(wood, [(-0.45, 0), (0.45, 0)], top=1.6, r=0.2, foot=wood)
    return k.finish()


def burbaloni_dogolini():
    """A puppy with long floppy ears and a round coconut body."""
    k = Kit()
    coat, head = k.part("Coat", rgb(125, 85, 55)), k.part("Head", rgb(235, 205, 155))
    ears = k.part("Ears", rgb(150, 100, 60))
    ell(coat, (0, 0.2, 1.6), (1.2, 1.2, 1.05))
    ell(head, (0, -0.55, 2.95), (0.85, 0.75, 0.75))
    ell(head, (0, -1.15, 2.7), (0.42, 0.35, 0.32))
    ell(k.pupil, (0, -1.5, 2.82), (0.15, 0.08, 0.11))  # nose
    for side in (-1, 1):
        ell(ears, (side * 0.9, -0.3, 2.65), (0.16, 0.32, 0.65), ry=side * 25)
    k.face(0, -1.22, 3.15, s=0.5, brows=-12, mouth=None, gap=0.28)
    ell(k.mouth, (0, -1.45, 2.5), (0.15, 0.05, 0.05))
    ell(coat, (0, 1.35, 1.6), (0.12, 0.3, 0.12), rx=-40)
    k.legs(head, [(-0.55, -0.4), (0.55, -0.4), (-0.55, 0.7), (0.55, 0.7)], top=0.9, r=0.2, bottom=0.15)
    return k.finish()


def espressona_signora():
    """An espresso cup lady with a hat, a skirt and high heels."""
    k = Kit()
    cup, coffee = k.part("Cup", WHITE), k.part("Coffee", rgb(90, 55, 30))
    hat, skirt = k.part("Hat", rgb(60, 25, 25)), k.part("Skirt", rgb(110, 60, 40))
    skin, heels = k.part("Skin", SKIN), k.part("Heels", BLACK)
    cyl(cup, (0, 0, 2.6), (0, 0, 4.2), 0.75, 0.95)
    cyl(coffee, (0, 0, 4.15), (0, 0, 4.25), 0.88)
    torus(cup, (1.0, 0, 3.45), 0.3, 0.09, rx=90)
    cyl(hat, (0.1, 0, 4.25), (0.1, 0, 4.32), 0.9)
    cyl(hat, (0.1, 0, 4.3), (0.1, 0, 4.75), 0.42, 0.38)
    ell(skirt, (0.6, -0.1, 4.75), (0.25, 0.1, 0.12), ry=30)  # bow
    cyl(skirt, (0, 0, 2.3), (0, 0, 2.75), 1.25, 0.75)
    k.face(0, -0.86, 3.65, s=0.58, brows=-15, mouth="smile", gap=0.28)
    for side in (-1, 1):
        tube(skin, (side * 0.8, 0, 3.2), (side * 1.25, -0.2, 2.5), 0.11)
    k.legs(skin, [(-0.3, 0), (0.3, 0)], top=2.4, r=0.15, bottom=0.35)
    for side in (-1, 1):
        ell(heels, (side * 0.3, -0.12, 0.3), (0.18, 0.3, 0.14))
        tube(heels, (side * 0.3, 0.12, 0.3), (side * 0.3, 0.14, 0.05), 0.05)
    return k.finish()


CHARACTERS = {f.__name__: f for f in (
    girafa_celestre, frigo_camello, glorbo_fruttodrillo, trulimero_trulicina, bobritto_bandito,
    il_cacto_hipopotamo, ta_ta_ta_sahur, burbaloni_dogolini, espressona_signora,
)}
