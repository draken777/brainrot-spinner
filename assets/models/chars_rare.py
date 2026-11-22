"""Rare brainrots (see kit.py for the building blocks)."""
import math

from kit import Kit, box, cone, cyl, ell, ell_stripes, rgb, shape, torus, tube

FLAT_CONE = [(0, 0), (1, 0), (0, 1)]
COCONUT, COCONUT_DARK = rgb(120, 80, 50), rgb(70, 45, 30)
GRAY = rgb(150, 150, 160)


def peel_flaps(p, z, radius, count=3, start=-30, tilt=-35):
    for i in range(count):
        a = start + i * 360 / count
        r = math.radians(a)
        ell(p, (math.cos(r) * radius, math.sin(r) * radius, z), (0.4, 0.12, 0.6), rx=tilt, rz=a + 90)


def bananita_dolfinita():
    """A dolphin sitting in a banana peel, walking on yellow legs."""
    k = Kit()
    dolphin, belly = k.part("Dolphin", rgb(120, 170, 230)), k.part("Belly", rgb(220, 235, 250))
    peel = k.part("Peel", rgb(255, 225, 60))
    tip = k.part("Tip", rgb(110, 80, 40))
    cyl(peel, (0, 0, 1.2), (0, 0, 2.5), 0.65, 0.95)
    peel_flaps(peel, 2.55, 0.95, start=0)
    ell(dolphin, (0, 0, 3.0), (0.75, 0.75, 1.2))
    ell(belly, (0, -0.35, 2.85), (0.5, 0.45, 0.85))
    tube(dolphin, (0, -0.55, 3.25), (0, -1.35, 3.1), 0.3, 0.2)
    shape(dolphin, FLAT_CONE, (0, 0.55, 3.4), sx=0.1, sy=0.4, sz=0.7, rx=-25)
    for side in (-1, 1):
        ell(dolphin, (side * 0.75, -0.1, 2.8), (0.1, 0.3, 0.22), ry=side * 40)
    k.face(0, -0.65, 3.65, s=0.5, brows=-10, mouth=None, gap=0.26)
    ell(k.mouth, (0, -1.2, 3.0), (0.18, 0.08, 0.05))
    k.legs(peel, [(-0.3, 0), (0.3, 0)], top=1.4, r=0.15, foot=tip, foot_size=0.75)
    return k.finish()


def blueberrinni_octopussini():
    """A blueberry octopus with a leafy crown and six wavy arms."""
    k = Kit()
    berry, crown = k.part("Berry", rgb(60, 80, 190)), k.part("Crown", rgb(40, 90, 50))
    arms = k.part("Arms", rgb(150, 90, 200))
    ell(berry, (0, 0, 2.5), 1.3)
    for i in range(5):
        a = math.radians(i * 72)
        cone(crown, (0, 0, 3.7), (math.cos(a) * 0.55, math.sin(a) * 0.55, 3.95), 0.15)
    cyl(crown, (0, 0, 3.7), (0, 0, 4.0), 0.12)
    for i in range(6):
        a = math.radians(i * 60 + 30)
        c, s = math.cos(a), math.sin(a)
        p1, p2, p3 = (c * 0.6, s * 0.6, 1.5), (c * 1.1, s * 1.1, 0.8), (c * 1.6, s * 1.6, 0.3)
        tube(arms, p1, p2, 0.24, 0.2)
        tube(arms, p2, p3, 0.2, 0.12)
        ell(arms, (c * 1.75, s * 1.75, 0.45), 0.13)
    k.face(0, -1.22, 2.75, s=0.7, brows=-10, mouth="smile", gap=0.35)
    return k.finish()


def bobrini_cocosini():
    """A beaver with a hairy coconut body and a flat tail."""
    k = Kit()
    shell, fur = k.part("Shell", COCONUT), k.part("Fur", rgb(150, 100, 60))
    tail = k.part("Tail", rgb(90, 60, 40))
    ell(shell, (0, 0, 1.9), 1.15)
    for i in range(10):
        a = math.radians(i * 36)
        ell(tail, (math.cos(a) * 1.0, math.sin(a) * 1.0, 1.9 + (i % 3 - 1) * 0.5), (0.18, 0.18, 0.06), rz=i * 36)  # hair tufts
    ell(fur, (0, -0.2, 3.35), (0.75, 0.68, 0.65))
    ell(fur, (0, -0.75, 3.15), (0.38, 0.22, 0.25))
    for side in (-1, 1):
        ell(fur, (side * 0.55, -0.1, 3.85), 0.18)
        tube(fur, (side * 1.0, -0.3, 2.2), (side * 1.35, -0.6, 1.7), 0.15)
    box(k.teeth, (0, -0.92, 2.92), (0.26, 0.06, 0.24))
    ell(k.pupil, (0, -0.97, 3.25), (0.1, 0.05, 0.07))
    k.face(0, -0.78, 3.6, s=0.45, brows=-8, mouth=None, gap=0.22)
    ell(tail, (0, 1.15, 0.9), (0.5, 0.75, 0.12), rx=-25)
    k.legs(fur, [(-0.45, -0.1), (0.45, -0.1)], top=1.0, r=0.2, foot=tail, foot_size=0.75)
    return k.finish()


def brri_brri_bicus():
    """A plump white bird in a golden helmet with a red crest."""
    k = Kit()
    feathers, beak = k.part("Feathers", rgb(225, 225, 215)), k.part("Beak", rgb(240, 160, 50))
    helmet, crest = k.part("Helmet", rgb(215, 175, 60)), k.part("Crest", rgb(200, 40, 40))
    ell(feathers, (0, 0, 2.4), (1.1, 1.0, 1.25))
    ell(feathers, (0, -0.2, 3.6), 0.7)
    cone(beak, (0, -0.75, 3.45), (0, -1.45, 3.35), 0.22)
    ell(helmet, (0, -0.15, 3.75), (0.74, 0.74, 0.6))
    box(helmet, (0, -0.68, 3.55), (0.18, 0.12, 0.35))  # nose guard
    for i in range(7):
        a = math.radians(-60 + i * 25)
        ell(crest, (0, -0.15 + math.sin(a) * 0.65, 3.75 + math.cos(a) * 0.65), (0.08, 0.16, 0.22), rx=math.degrees(a))
    for side in (-1, 1):
        ell(feathers, (side * 1.05, 0.1, 2.5), (0.2, 0.55, 0.75), ry=side * 15)
    k.face(0, -0.66, 3.6, s=0.38, brows=20, mouth=None, gap=0.22)
    k.legs(beak, [(-0.4, 0), (0.4, 0)], top=1.3, r=0.1)
    for side in (-1, 1):
        for dx in (-0.18, 0, 0.18):
            tube(beak, (side * 0.4, 0, 0.12), (side * 0.4 + dx, -0.4, 0.08), 0.06)
    return k.finish()


def cocofanto_elefanto():
    """An elephant whose body is a big coconut."""
    k = Kit()
    shell, dark = k.part("Shell", COCONUT), k.part("Dark", COCONUT_DARK)
    skin, ears = k.part("Skin", GRAY), k.part("Ears", rgb(175, 170, 180))
    tusks = k.part("Tusks", rgb(250, 245, 230))
    ell(shell, (0, 0.4, 2.2), 1.45)
    for x, z in ((-0.4, 3.1), (0.4, 3.1), (0, 2.75)):
        ell(dark, (x, 0.9, z + 0.2), (0.17, 0.12, 0.17), rx=-50)  # the coconut's three holes
    ell(skin, (0, -1.1, 2.9), (0.85, 0.75, 0.8))
    tube(skin, (0, -1.7, 2.65), (0, -2.1, 1.9), 0.28, 0.22)
    tube(skin, (0, -2.1, 1.9), (0, -2.35, 1.45), 0.22, 0.18)
    for side in (-1, 1):
        ell(ears, (side * 0.95, -0.85, 3.0), (0.14, 0.65, 0.7), rz=side * 20)
        cone(tusks, (side * 0.3, -1.65, 2.45), (side * 0.45, -2.05, 2.25), 0.09)
    k.face(0, -1.75, 3.15, s=0.5, brows=None, mouth=None, gap=0.3)
    k.legs(skin, [(-0.7, -0.4), (0.7, -0.4), (-0.7, 1.2), (0.7, 1.2)], top=1.3, r=0.28, bottom=0.2)
    return k.finish()


def el_bobrito_de_kurvito():
    """A little red devil beaver with black horns and a pointed tail."""
    k = Kit()
    fur, face = k.part("Fur", rgb(130, 35, 35)), k.part("Face", rgb(160, 55, 50))
    horns = k.part("Horns", rgb(30, 30, 30))
    ell(fur, (0, 0, 2.1), (1.0, 0.9, 1.1))
    ell(fur, (0, -0.1, 3.45), (0.78, 0.7, 0.68))
    ell(face, (0, -0.68, 3.25), (0.4, 0.22, 0.28))
    for side in (-1, 1):
        cone(horns, (side * 0.35, -0.1, 3.95), (side * 0.55, -0.05, 4.6), 0.15)
        tube(fur, (side * 0.85, -0.1, 2.5), (side * 1.25, -0.5, 2.0), 0.15)
    box(k.teeth, (0, -0.86, 3.0), (0.26, 0.06, 0.22))
    ell(k.pupil, (0, -0.9, 3.35), (0.1, 0.05, 0.07))
    k.face(0, -0.74, 3.65, s=0.45, brows=25, mouth=None, gap=0.23)
    tube(fur, (0, 0.85, 1.6), (0, 1.5, 2.3), 0.07)
    cone(horns, (0, 1.5, 2.25), (0, 1.65, 2.75), 0.22)
    k.legs(fur, [(-0.45, 0), (0.45, 0)], top=1.2, r=0.2, foot=horns, foot_size=0.75)
    return k.finish()


def frulli_frulla():
    """A round black bird with orange wings and big round goggles."""
    k = Kit()
    body, orange = k.part("Body", rgb(35, 35, 45)), k.part("Orange", rgb(250, 140, 40))
    goggles = k.part("Goggles", rgb(200, 205, 215))
    ell(body, (0, 0, 2.3), (1.0, 0.95, 1.3))
    cone(orange, (0, -0.85, 2.6), (0, -1.6, 2.5), 0.2)
    for side in (-1, 1):
        ell(orange, (side * 1.0, 0.1, 2.3), (0.18, 0.55, 0.8), ry=side * 20)
        torus(goggles, (side * 0.32, -0.88, 3.0), 0.24, 0.06, rx=90)
    box(goggles, (0, -0.95, 3.0), (0.2, 0.05, 0.06))
    k.face(0, -0.85, 3.0, s=0.55, brows=None, mouth=None, gap=0.32)
    k.legs(orange, [(-0.35, 0), (0.35, 0)], top=1.1, r=0.1)
    for side in (-1, 1):
        for dx in (-0.16, 0, 0.16):
            tube(orange, (side * 0.35, 0, 0.12), (side * 0.35 + dx, -0.35, 0.08), 0.06)
    return k.finish()


def gorillo_watermellondrillo():
    """A gorilla with a watermelon body and long knuckle-walking arms."""
    k = Kit()
    melon, dark = k.part("Melon", rgb(70, 170, 70)), k.part("Dark", rgb(30, 90, 30))
    fur, face = k.part("Fur", rgb(60, 60, 65)), k.part("Face", rgb(110, 105, 110))
    c, r = (0, 0.1, 2.3), (1.3, 1.1, 1.25)
    ell(melon, c, r)
    ell_stripes(dark, c, r, (-0.6, -0.2, 0.2, 0.6))
    ell(fur, (0, -0.35, 3.75), (0.8, 0.7, 0.7))
    ell(face, (0, -0.85, 3.55), (0.48, 0.3, 0.38))
    for side in (-1, 1):
        ell(fur, (side * 1.25, -0.2, 3.0), 0.35)
        tube(fur, (side * 1.3, -0.2, 2.9), (side * 1.55, -0.5, 0.5), 0.28, 0.24)
        ell(fur, (side * 1.55, -0.55, 0.35), (0.3, 0.32, 0.25))
    k.face(0, -1.05, 3.9, s=0.45, brows=25, mouth=None, gap=0.24)
    ell(k.mouth, (0, -1.12, 3.4), (0.22, 0.05, 0.05))
    k.legs(fur, [(-0.5, 0), (0.5, 0)], top=1.2, r=0.26, foot=fur, foot_size=0.9)
    return k.finish()


def orangutini_ananasini():
    """An orangutan with a pineapple body and a leafy top."""
    k = Kit()
    pine, bumps = k.part("Pine", rgb(240, 200, 60)), k.part("Bumps", rgb(200, 145, 40))
    fur, face = k.part("Fur", rgb(200, 100, 40)), k.part("Face", rgb(230, 170, 120))
    leaves = k.part("Leaves", rgb(60, 150, 60))
    ell(pine, (0, 0, 2.3), (1.1, 1.0, 1.4))
    for row in range(5):
        z = 1.3 + row * 0.5
        rad = 1.1 * math.sqrt(max(0.05, 1 - ((z - 2.3) / 1.4) ** 2))
        for i in range(8):
            a = math.radians(i * 45 + row * 22.5)
            ell(bumps, (math.cos(a) * rad, math.sin(a) * rad * 0.91, z), 0.09)
    ell(fur, (0, -0.2, 3.95), (0.75, 0.68, 0.65))
    ell(face, (0, -0.72, 3.8), (0.5, 0.25, 0.42))
    for i in range(6):
        a = math.radians(i * 60)
        ell(leaves, (math.cos(a) * 0.3, math.sin(a) * 0.3 - 0.2, 4.75), (0.12, 0.12, 0.45),
            rx=-math.sin(a) * 35, ry=math.cos(a) * 35)
    for side in (-1, 1):
        ell(fur, (side * 0.72, -0.2, 4.0), 0.2)
        tube(fur, (side * 1.0, -0.2, 2.9), (side * 1.45, -0.4, 1.0), 0.18)
        ell(fur, (side * 1.48, -0.42, 0.9), 0.22)
    k.face(0, -0.95, 4.0, s=0.45, brows=-10, mouth=None, gap=0.24)
    ell(k.mouth, (0, -0.96, 3.55), (0.2, 0.05, 0.05))
    k.legs(fur, [(-0.45, 0), (0.45, 0)], top=1.1, r=0.2, foot=fur, foot_size=0.8)
    return k.finish()


def rhino_toasterino():
    """A rhino whose body is a toaster with two slices of toast popping out."""
    k = Kit()
    metal, dark = k.part("Metal", rgb(190, 190, 200)), k.part("Dark", rgb(60, 60, 70))
    toast, crust = k.part("Toast", rgb(235, 190, 120)), k.part("Crust", rgb(170, 110, 50))
    skin, horn = k.part("Skin", rgb(130, 130, 140)), k.part("Horn", rgb(240, 235, 220))
    box(metal, (0, 0.3, 2.2), (2.0, 2.0, 1.6))
    for y in (-0.05, 0.65):
        box(dark, (0, y, 3.0), (1.4, 0.3, 0.04))
        box(crust, (0, y, 3.35), (1.15, 0.2, 0.8))
        box(toast, (0, y, 3.35), (1.0, 0.22, 0.68))
    box(dark, (1.02, 0.3, 2.5), (0.1, 0.2, 0.5))  # lever
    ell(skin, (0, -1.0, 2.35), (0.75, 0.7, 0.65))
    ell(skin, (0, -1.55, 2.15), (0.5, 0.4, 0.4))
    cone(horn, (0, -1.75, 2.45), (0, -1.95, 3.2), 0.2)
    for side in (-1, 1):
        cone(skin, (side * 0.45, -0.85, 2.85), (side * 0.55, -0.85, 3.25), 0.13)
    k.face(0, -1.6, 2.7, s=0.4, brows=18, mouth=None, gap=0.28)
    k.legs(skin, [(-0.7, -0.4), (0.7, -0.4), (-0.7, 1.0), (0.7, 1.0)], top=1.5, r=0.25, bottom=0.2)
    return k.finish()


def talpa_di_ferro():
    """An iron mole with a drill on its nose and big digging claws."""
    k = Kit()
    iron, plates = k.part("Iron", rgb(115, 115, 125)), k.part("Plates", rgb(85, 85, 95))
    nose, drill = k.part("Nose", rgb(240, 150, 160)), k.part("Drill", rgb(200, 200, 210))
    ell(iron, (0, 0.2, 1.8), (1.2, 1.5, 1.1))
    for y in (-0.4, 0.2, 0.8):
        ell(plates, (0, y + 0.2, 1.85), (1.22, 0.12, 1.12))
    ell(nose, (0, -1.25, 1.75), 0.3)
    cyl(drill, (0, -1.45, 1.75), (0, -1.6, 1.75), 0.32)
    cone(drill, (0, -1.6, 1.75), (0, -2.6, 1.75), 0.3)
    for i in range(3):
        torus(plates, (0, -1.75 - i * 0.28, 1.75), 0.26 - i * 0.07, 0.04, rx=90)
    for side in (-1, 1):
        for dz in (-0.12, 0, 0.12):
            cone(drill, (side * 1.0, -0.9, 1.0 + dz), (side * 1.35, -1.25, 0.9 + dz), 0.08)
        ell(plates, (side * 1.0, -0.8, 1.0), (0.35, 0.3, 0.25))
    k.face(0, -1.05, 2.4, s=0.42, brows=15, mouth=None, gap=0.3)
    k.legs(plates, [(-0.7, 0.9), (0.7, 0.9)], top=1.0, r=0.2, bottom=0.15)
    return k.finish()


def u_din_din_dun():
    """A big strong ape with long arms and a stocky body."""
    k = Kit()
    fur, face = k.part("Fur", rgb(95, 62, 40)), k.part("Face", rgb(175, 125, 85))
    ell(fur, (0, 0, 2.6), (1.25, 0.95, 1.4))
    ell(face, (0, -0.65, 2.4), (0.75, 0.4, 0.75))  # chest
    ell(fur, (0, -0.25, 4.15), (0.78, 0.72, 0.7))
    ell(face, (0, -0.78, 4.0), (0.52, 0.28, 0.45))
    for side in (-1, 1):
        ell(face, (side * 0.78, -0.25, 4.25), 0.18)
        ell(fur, (side * 1.2, 0, 3.4), 0.42)
        tube(fur, (side * 1.3, 0, 3.3), (side * 1.6, -0.3, 0.6), 0.32, 0.26)
        ell(fur, (side * 1.6, -0.35, 0.45), (0.32, 0.34, 0.28))
    k.face(0, -1.02, 4.25, s=0.48, brows=22, mouth="open", gap=0.25)
    k.legs(fur, [(-0.55, 0), (0.55, 0)], top=1.4, r=0.3, foot=fur, foot_size=0.95)
    return k.finish()


CHARACTERS = {f.__name__: f for f in (
    bananita_dolfinita, blueberrinni_octopussini, bobrini_cocosini, brri_brri_bicus, cocofanto_elefanto,
    el_bobrito_de_kurvito, frulli_frulla, gorillo_watermellondrillo, orangutini_ananasini, rhino_toasterino,
    talpa_di_ferro, u_din_din_dun,
)}
