"""Legendary, Mythic and Secret brainrots (see kit.py for the building blocks)."""
import math

from kit import WHITE, Kit, between, box, cone, cyl, ell, lathe, rgb, shape, torus, tube

SKIN = rgb(235, 190, 155)
FLAT_CONE = [(0, 0), (1, 0), (0, 1)]


def la_vaca_saturno_saturnita():
    """A planet with a cow's face, a ring and two hoofed legs."""
    k = Kit()
    body = k.part("Body", rgb(230, 180, 110))
    spots = k.part("Spots", rgb(45, 40, 40))
    ring = k.part("Ring", rgb(225, 205, 160))
    head = k.part("Head", rgb(245, 245, 245))
    snout = k.part("Snout", rgb(240, 160, 170))
    horns = k.part("Horns", rgb(240, 225, 180))
    legs, hooves = k.part("Legs", rgb(245, 245, 245)), k.part("Hooves", rgb(45, 40, 40))
    ell(body, (0, 0.3, 3.1), 1.7)
    for x, y, z in ((1.2, -0.2, 3.9), (-1.4, 0.4, 2.6), (0.9, 1.2, 2.2), (-0.6, 1.0, 4.4)):
        ell(spots, (x, y + 0.3, z), (0.45, 0.45, 0.35))
    torus(ring, (0, 0.3, 3.1), 2.55, 0.13, rx=14, sy=0.95)
    ell(head, (0, -1.35, 3.3), (0.85, 0.6, 0.72))
    ell(snout, (0, -1.85, 2.95), (0.55, 0.3, 0.32))
    for side in (-1, 1):
        ell(k.pupil, (side * 0.2, -2.12, 2.98), (0.08, 0.04, 0.1))
        ell(spots, (side * 0.95, -1.3, 3.55), (0.35, 0.12, 0.22), rz=side * 20)  # ears
        cone(horns, (side * 0.45, -1.3, 3.85), (side * 0.75, -1.3, 4.35), 0.13)
    k.face(0, -1.9, 3.5, s=0.75, brows=None, mouth=None, gap=0.3)
    k.legs(legs, [(-0.6, 0.3), (0.6, 0.3)], top=1.8, r=0.22)
    for side in (-1, 1):
        cyl(hooves, (side * 0.6, 0.25, 0), (side * 0.6, 0.25, 0.4), 0.3, 0.26)
    return k.finish()


def tralalero_tralala():
    """A blue shark standing on three legs in white sneakers."""
    k = Kit()
    body = k.part("Body", rgb(70, 130, 200))
    belly = k.part("Belly", rgb(240, 245, 250))
    legs, shoes = k.part("Legs", rgb(70, 130, 200)), k.part("Shoes", WHITE)
    soles = k.part("Soles", rgb(40, 90, 200))
    ell(body, (0, 0.2, 2.75), (0.95, 2.1, 0.95))
    ell(body, (0, -1.5, 2.7), (0.75, 0.8, 0.7))  # rounded snout
    ell(belly, (0, -0.6, 2.4), (0.72, 1.6, 0.62))
    shape(body, FLAT_CONE, (0, 0.4, 3.45), sx=0.14, sy=0.7, sz=1.1, rx=-18)  # dorsal fin
    shape(body, FLAT_CONE, (0, 2.3, 2.9), sx=0.12, sy=0.5, sz=1.2, rx=-35)  # tail up
    shape(body, FLAT_CONE, (0, 2.2, 2.6), sx=0.12, sy=0.45, sz=0.8, rx=-145)  # tail down
    for side in (-1, 1):
        shape(body, FLAT_CONE, (side * 0.8, -0.3, 2.4), sx=0.1, sy=0.4, sz=0.9, ry=side * 110)
    k.face(0, -1.95, 3.05, s=0.8, brows=12, mouth=None, gap=0.36)
    ell(k.mouth, (0, -2.0, 2.45), (0.45, 0.12, 0.13))
    for i in range(-3, 4):
        cone(k.teeth, (i * 0.11, -2.08, 2.52), (i * 0.11, -2.12, 2.4), 0.05)
    k.legs(legs, [(-0.45, -0.5), (0.45, -0.5), (0, 1.0)], top=2.1, r=0.2)
    for x, y in ((-0.45, -0.5), (0.45, -0.5), (0, 1.0)):
        ell(shoes, (x, y - 0.15, 0.3), (0.32, 0.5, 0.25))
        box(soles, (x, y - 0.15, 0.08), (0.6, 1.0, 0.16))
    return k.finish()


def ballerina_cappuccina():
    """A ballerina whose head is a cappuccino cup."""
    k = Kit()
    cup = k.part("Cup", WHITE)
    coffee = k.part("Coffee", rgb(140, 95, 60))
    dress, tutu = k.part("Dress", rgb(240, 180, 200)), k.part("Tutu", rgb(255, 165, 205))
    skin, shoes = k.part("Skin", SKIN), k.part("Shoes", rgb(255, 130, 180))
    cyl(cup, (0, 0, 4.0), (0, 0, 5.2), 0.6, 0.8)
    cyl(coffee, (0, 0, 5.15), (0, 0, 5.25), 0.72)
    ell(cup, (0, 0, 5.3), (0.5, 0.5, 0.18))  # foam
    torus(cup, (0.85, 0, 4.6), 0.28, 0.08, rx=90)
    k.face(0, -0.7, 4.75, s=0.55, brows=-10, mouth="smile", gap=0.26)
    tube(skin, (0, 0, 3.6), (0, 0, 4.1), 0.18)  # neck
    ell(dress, (0, 0, 3.35), (0.55, 0.45, 0.6))
    cyl(tutu, (0, 0, 2.85), (0, 0, 3.1), 1.25, 0.85)
    for side in (-1, 1):
        tube(skin, (side * 0.45, 0, 3.7), (side * 0.95, 0, 4.7), 0.12)
        ell(skin, (side * 0.98, 0, 4.78), 0.15)
    k.legs(skin, [(-0.25, 0), (0.25, 0)], top=2.95, r=0.16, bottom=0.35)
    for side in (-1, 1):
        ell(shoes, (side * 0.25, -0.05, 0.3), (0.2, 0.3, 0.25))
    return k.finish()


def brr_brr_patapim():
    """A big-nosed monkey face on tree-trunk legs, with leaves for hair."""
    k = Kit()
    body = k.part("Body", rgb(205, 165, 120))
    nose = k.part("Nose", rgb(220, 135, 105))
    leaves = k.part("Leaves", rgb(70, 160, 60))
    wood = k.part("Wood", rgb(110, 80, 50))
    ell(body, (0, 0, 3.4), (1.15, 1.0, 1.15))
    tube(nose, (0, -0.9, 3.3), (0, -1.75, 3.05), 0.3, 0.38)
    k.face(0, -0.92, 3.8, s=0.75, brows=-12, mouth=None, gap=0.38)
    ell(k.mouth, (0, -0.88, 2.75), (0.35, 0.09, 0.1))
    for side in (-1, 1):
        ell(body, (side * 1.15, 0, 3.4), (0.15, 0.35, 0.4))  # ears
        tube(wood, (side * 0.9, 0, 3.0), (side * 1.5, -0.2, 2.0), 0.13)
        ell(leaves, (side * 1.55, -0.2, 1.9), (0.25, 0.2, 0.3))
    for i in range(6):
        a = i * math.pi / 3
        ell(leaves, (math.cos(a) * 0.5, math.sin(a) * 0.5, 4.5), (0.55, 0.35, 0.18), rx=math.sin(a) * 30, ry=-math.cos(a) * 30)
    ell(leaves, (0, 0, 4.65), (0.5, 0.5, 0.3))
    for side in (-1, 1):
        tube(wood, (side * 0.45, 0, 2.6), (side * 0.5, 0, 0.5), 0.3, 0.26)
        for dx, dy in ((-0.4, -0.3), (0.4, -0.3), (0, 0.4), (0, -0.5)):
            tube(wood, (side * 0.5, 0, 0.45), (side * 0.5 + dx, dy, 0.12), 0.14, 0.08)
    return k.finish()


def bombardino_crocodilo():
    """A bomber plane with a crocodile head."""
    k = Kit()
    body = k.part("Body", rgb(110, 120, 90))
    head = k.part("Head", rgb(70, 130, 60))
    wings = k.part("Wings", rgb(95, 105, 80))
    props, wheels = k.part("Propeller", rgb(55, 55, 65)), k.part("Wheels", rgb(35, 35, 40))
    bombs = k.part("Bombs", rgb(60, 70, 60))
    tube(body, (0, 2.0, 2.2), (0, -0.9, 2.2), 0.85, 0.85)
    ell(head, (0, -1.6, 2.3), (0.8, 0.85, 0.65))
    ell(head, (0, -2.8, 2.05), (0.55, 1.0, 0.3))  # snout
    for side in (-1, 1):
        ell(head, (side * 0.32, -1.75, 2.85), (0.26, 0.3, 0.25))  # eye bumps
        for i in range(4):
            cone(k.teeth, (side * 0.45, -2.2 - i * 0.38, 2.05), (side * 0.47, -2.2 - i * 0.38, 1.85), 0.07)
        box(wings, (side * 1.9, 0.2, 2.2), (2.8, 1.3, 0.14), rz=side * -6)
        box(wings, (side * 0.8, 2.0, 2.4), (1.2, 0.6, 0.1))
        cyl(body, (side * 1.6, -0.4, 2.0), (side * 1.6, 0.8, 2.0), 0.3)  # engines
        cyl(props, (side * 1.6, -0.55, 2.0), (side * 1.6, -0.45, 2.0), 0.12)
        box(props, (side * 1.6, -0.5, 2.0), (1.1, 0.05, 0.14), ry=side * 30)
        ell(bombs, (side * 1.1, 0.3, 1.75), (0.18, 0.5, 0.18))
        tube(body, (side * 0.5, -0.3, 1.6), (side * 0.6, -0.3, 0.5), 0.07)
        cyl(wheels, (side * 0.6 - 0.12, -0.3, 0.35), (side * 0.6 + 0.12, -0.3, 0.35), 0.35)
    box(wings, (0, 2.1, 2.9), (0.1, 0.7, 1.0))  # tail fin
    k.face(0, -2.0, 2.95, s=0.55, brows=22, mouth=None, gap=0.32)
    return k.finish()


def chimpanzini_bananini():
    """A chimp peeking out of a half-peeled banana."""
    k = Kit()
    banana = k.part("Banana", rgb(255, 225, 60))
    peel = k.part("Peel", rgb(250, 215, 50))
    fur, face = k.part("Fur", rgb(110, 75, 50)), k.part("Face", rgb(225, 180, 145))
    tube(banana, (0, 0, 1.1), (0, 0.1, 3.7), 0.95, 0.85)
    cyl(fur, (0, 0, 0.95), (0, 0, 1.2), 0.3)  # banana tip
    for a in (-20, 90, 200):  # peel flaps open to the sides and back, away from the face
        r = math.radians(a)
        ell(peel, (math.cos(r) * 1.05, math.sin(r) * 1.05, 3.55), (0.45, 0.13, 0.75), rx=-30, rz=a + 90)
    ell(fur, (0, 0.05, 4.3), 0.8)
    ell(face, (0, -0.5, 4.15), (0.55, 0.38, 0.45))
    for side in (-1, 1):
        ell(face, (side * 0.82, 0.05, 4.4), (0.12, 0.26, 0.28))
        tube(fur, (side * 0.85, 0, 2.9), (side * 1.4, -0.2, 2.0), 0.16)
        ell(fur, (side * 1.42, -0.2, 1.9), 0.22)
    k.face(0, -0.72, 4.5, s=0.55, brows=-8, mouth=None, gap=0.24)
    for i in range(-2, 3):
        ell(k.mouth, (i * 0.11, -0.86, 4.0 + 0.012 * i * i * 4), (0.07, 0.05, 0.05))
    k.legs(fur, [(-0.4, 0), (0.4, 0)], top=1.3, r=0.2, foot=fur)
    return k.finish()


def lirili_larila():
    """A cactus with an elephant head, wearing sandals."""
    k = Kit()
    cactus, spikes = k.part("Cactus", rgb(70, 150, 70)), k.part("Spikes", rgb(250, 240, 200))
    head = k.part("Head", rgb(150, 150, 160))
    ears = k.part("Ears", rgb(175, 170, 180))
    sandals = k.part("Sandals", rgb(140, 90, 50))
    tube(cactus, (0, 0, 1.3), (0, 0, 3.5), 1.0)
    for side in (-1, 1):
        tube(cactus, (side * 0.9, 0, 2.5), (side * 1.45, 0, 2.5), 0.28)
        tube(cactus, (side * 1.45, 0, 2.5), (side * 1.45, 0, 3.3), 0.28)
    for i in range(10):
        a = i * 2 * math.pi / 10
        z = 1.7 + (i % 3) * 0.6
        cone(spikes, (math.cos(a) * 0.95, math.sin(a) * 0.95, z), (math.cos(a) * 1.3, math.sin(a) * 1.3, z + 0.1), 0.07)
    ell(head, (0, -0.15, 4.25), (0.95, 0.85, 0.85))
    tube(head, (0, -0.85, 4.0), (0, -1.25, 3.3), 0.3, 0.24)
    tube(head, (0, -1.25, 3.3), (0, -1.15, 2.7), 0.24, 0.18)
    for side in (-1, 1):
        ell(ears, (side * 1.0, 0.05, 4.35), (0.15, 0.7, 0.65), rz=side * 15)
    k.face(0, -0.85, 4.5, s=0.55, brows=None, mouth=None, gap=0.32)
    k.legs(head, [(-0.45, 0), (0.45, 0)], top=1.5, r=0.22, bottom=0.35)
    for side in (-1, 1):
        box(sandals, (side * 0.45, -0.15, 0.08), (0.6, 1.0, 0.16))
        box(sandals, (side * 0.45, -0.25, 0.3), (0.62, 0.15, 0.3))
    return k.finish()


def bombombini_gusini():
    """A goose with a jet plane for a body."""
    k = Kit()
    body = k.part("Body", rgb(150, 155, 165))
    neck = k.part("Neck", rgb(245, 245, 245))
    beak = k.part("Beak", rgb(250, 160, 40))
    wings = k.part("Wings", rgb(120, 125, 135))
    flame = k.part("Flame", rgb(255, 120, 40))
    tube(body, (0, 1.9, 1.8), (0, -0.7, 1.8), 0.75)
    cone(body, (0, -0.7, 1.8), (0, -1.7, 1.8), 0.75)
    cyl(body, (0, 2.0, 1.8), (0, 2.4, 1.8), 0.5, 0.42)
    cone(flame, (0, 2.4, 1.8), (0, 3.0, 1.8), 0.35)
    tube(neck, (0, -0.4, 2.3), (0, -0.7, 3.5), 0.28)
    ell(neck, (0, -0.8, 3.85), (0.45, 0.55, 0.42))
    cone(beak, (0, -1.25, 3.8), (0, -1.9, 3.72), 0.2)
    k.face(0, -1.22, 4.05, s=0.42, brows=25, mouth=None, gap=0.2)
    for side in (-1, 1):
        box(wings, (side * 1.5, 0.5, 1.75), (2.6, 1.0, 0.12), rz=side * 25)
        box(wings, (side * 0.6, 2.0, 1.95), (1.0, 0.5, 0.08), rz=side * 20)
        tube(body, (side * 0.45, -0.2, 1.2), (side * 0.5, -0.2, 0.45), 0.07)
        ell(k.pupil, (side * 0.5, -0.2, 0.3), (0.12, 0.3, 0.3))  # wheels
    box(wings, (0, 2.0, 2.5), (0.1, 0.7, 0.9))
    return k.finish()


def cappuccino_assassino():
    """A coffee cup ninja with a mask and two blades."""
    k = Kit()
    cup, coffee = k.part("Cup", rgb(240, 240, 235)), k.part("Coffee", rgb(120, 75, 45))
    mask = k.part("Mask", rgb(35, 35, 40))
    blades, ninja = k.part("Blades", rgb(205, 210, 220)), k.part("Ninja", rgb(30, 30, 35))
    cyl(cup, (0, 0, 1.3), (0, 0, 3.5), 0.85, 1.05)
    cyl(coffee, (0, 0, 3.45), (0, 0, 3.55), 0.97)
    torus(cup, (1.1, 0, 2.5), 0.32, 0.09, rx=90)
    cyl(mask, (0, 0, 2.75), (0, 0, 3.2), 1.02, 1.05)
    tube(mask, (-0.3, 0.9, 3.0), (-0.6, 1.6, 2.6), 0.07)  # headband tails
    tube(mask, (0.3, 0.9, 3.0), (0.6, 1.6, 2.7), 0.07)
    k.face(0, -1.05, 3.0, s=0.55, brows=28, mouth="flat", gap=0.3)
    for side in (-1, 1):
        tube(ninja, (side * 0.9, 0, 2.6), (side * 1.4, -0.4, 1.9), 0.13)
        cyl(ninja, (side * 1.42, -0.42, 1.65), (side * 1.42, -0.42, 2.1), 0.07)
        box(blades, (side * 1.42, -0.42, 3.0), (0.06, 0.2, 1.8))
        box(ninja, (side * 1.42, -0.42, 2.1), (0.3, 0.3, 0.06))
    k.legs(ninja, [(-0.35, 0), (0.35, 0)], top=1.4, r=0.15, foot=ninja, foot_size=0.8)
    return k.finish()


def trippi_troppi():
    """A shrimp with a cat's head."""
    k = Kit()
    shell, plates = k.part("Shell", rgb(255, 140, 110)), k.part("Plates", rgb(255, 190, 160))
    head = k.part("Head", rgb(235, 165, 120))
    pink = k.part("Pink", rgb(255, 170, 180))
    for i in range(6):
        r = 0.85 - i * 0.09
        y, z = -0.1 + i * 0.5, 1.9 + i * i * 0.04
        ell(shell, (0, y, z), (r, 0.42, r * 0.9))
        ell(plates, (0, y + 0.22, z + 0.05), (r * 0.95, 0.12, r * 0.88))
    for side in (-1, 1):
        ell(shell, (side * 0.35, 3.0, 3.3), (0.3, 0.12, 0.6), ry=side * 30)  # tail fan
    ell(head, (0, -0.85, 2.45), 0.8)
    for side in (-1, 1):
        cone(head, (side * 0.45, -0.85, 3.0), (side * 0.6, -0.85, 3.55), 0.25)
        cone(pink, (side * 0.45, -0.95, 3.03), (side * 0.57, -0.95, 3.4), 0.12)
        tube(plates, (side * 0.2, -1.3, 3.0), (side * 0.8, 0.5, 4.2), 0.04)  # antennae
    ell(pink, (0, -1.62, 2.3), (0.11, 0.06, 0.08))  # nose
    k.face(0, -1.55, 2.6, s=0.55, brows=None, mouth="smile", gap=0.27)
    k.legs(head, [(-0.45, -0.6), (0.45, -0.6), (-0.4, 1.0), (0.4, 1.0)], top=1.5, r=0.15)
    return k.finish()


def boneca_ambalabu():
    """A frog head on a tire, standing on human legs."""
    k = Kit()
    tire, rim = k.part("Tire", rgb(40, 40, 45)), k.part("Rim", rgb(170, 170, 180))
    frog = k.part("Frog", rgb(90, 170, 70))
    skin = k.part("Skin", SKIN)
    torus(tire, (0, 0, 2.2), 1.05, 0.5)
    cyl(rim, (0, 0, 1.95), (0, 0, 2.45), 0.7)
    ell(frog, (0, 0, 3.25), (1.1, 0.95, 0.75))
    for side in (-1, 1):
        ell(frog, (side * 0.45, -0.35, 3.85), 0.4)
    k.face(0, -0.72, 3.95, s=0.78, brows=None, mouth=None, gap=0.45)
    ell(k.mouth, (0, -0.88, 3.05), (0.7, 0.1, 0.1))
    k.legs(skin, [(-0.45, 0), (0.45, 0)], top=1.8, r=0.2, foot=skin)
    return k.finish()


def tung_tung_tung_sahur():
    """A grumpy wooden log with big eyes, stick arms and legs, holding a bat over its shoulder."""
    k = Kit()
    body = k.part("Body", rgb(176, 122, 72))
    bat = k.part("Bat", rgb(214, 160, 96))
    prof = [(0, 1.1), (0.75, 1.12), (0.98, 1.3), (1.05, 2.0), (1.06, 3.2), (1.0, 4.4), (0.95, 5.0),
            (0.82, 5.35), (0.5, 5.52), (0, 5.56)]
    shape(body, prof, (0, 0, 0), sy=0.9)
    for z in (2.1, 2.5):
        shape(body, [(1.07, z - 0.04), (1.1, z), (1.07, z + 0.04)], (0, 0, 0), sy=0.9)
    for side in (-1, 1):
        tube(body, (side * 0.45, 0, 1.4), (side * 0.48, 0, 0.25), 0.2)
        ell(body, (side * 0.5, -0.18, 0.2), (0.32, 0.45, 0.22))
    tube(body, (-0.95, 0, 3.4), (-1.55, -0.1, 2.0), 0.16)
    ell(body, (-1.58, -0.1, 1.9), 0.24)
    tube(body, (0.95, 0, 3.4), (1.45, -0.55, 2.55), 0.16)
    ell(body, (1.5, -0.6, 2.5), 0.24)
    bat_prof = [(0, -0.25), (0.15, -0.22), (0.17, -0.15), (0.1, -0.08), (0.1, 1.0), (0.18, 1.7),
                (0.28, 2.4), (0.31, 3.0), (0.27, 3.25), (0, 3.3)]
    bat.add(*lathe(bat_prof), between((1.5, -0.6, 2.5), (1.25, 0.5, 5.4)))
    k.face(0, -0.9, 4.25, s=1.15, brows=20, mouth="flat", gap=0.38)
    return k.finish()


CHARACTERS = {f.__name__: f for f in (
    la_vaca_saturno_saturnita, tralalero_tralala, ballerina_cappuccina, brr_brr_patapim, bombardino_crocodilo,
    tung_tung_tung_sahur, chimpanzini_bananini, lirili_larila, bombombini_gusini, cappuccino_assassino,
    trippi_troppi, boneca_ambalabu,
)}
