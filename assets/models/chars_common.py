"""Common brainrots (see kit.py for the building blocks)."""
import math

from kit import WHITE, Kit, box, cone, cyl, ell, ell_stripes, rgb, torus, tube

SKIN = rgb(235, 190, 155)
TIGER, TIGER_DARK = rgb(240, 140, 40), rgb(35, 30, 30)
WATERMELON, WATERMELON_DARK = rgb(70, 170, 70), rgb(30, 90, 30)


def antenna(k, x, y, z, height=1.0):
    pole, light = k.part("Pole", rgb(150, 150, 160)), k.part("Light", rgb(255, 60, 60))
    tube(pole, (x, y, z), (x, y, z + height), 0.06)
    ell(light, (x, y, z + height + 0.12), 0.18)
    for i, r in enumerate((0.3, 0.5)):  # signal waves
        torus(pole, (x, y, z + height + 0.12), r, 0.035, rx=90, sx=1, sy=1)
    return pole


def tiger_parts(k, body_c, body_r, ears_at):
    """Tiger ears, striped legs and tail around a round fruit body."""
    fur, dark = k.part("Fur", TIGER), k.part("Stripes", TIGER_DARK)
    for side in (-1, 1):
        x, y, z = ears_at
        cone(fur, (side * x, y, z), (side * (x + 0.15), y, z + 0.55), 0.28)
    spots = [(-0.6, -0.5), (0.6, -0.5), (-0.6, 0.7), (0.6, 0.7)]
    k.legs(fur, spots, top=body_c[2] - body_r[2] * 0.6, r=0.22, foot=fur, foot_size=0.8)
    for x, y in spots:
        for z in (0.55, 0.85):
            cyl(dark, (x, y, z), (x, y, z + 0.08), 0.235)
    tube(fur, (0, body_c[1] + body_r[1] * 0.9, body_c[2] - 0.3), (0, body_c[1] + body_r[1] + 0.8, body_c[2] + 0.6), 0.12)
    ell(dark, (0, body_c[1] + body_r[1] + 0.82, body_c[2] + 0.66), 0.15)
    return fur, dark


def banh_mi_ram_ram():
    """A ram whose body is a banh mi sandwich."""
    k = Kit()
    bread, filling = k.part("Bread", rgb(225, 175, 105)), k.part("Filling", rgb(200, 45, 35))
    lettuce, wool = k.part("Lettuce", rgb(110, 180, 60)), k.part("Wool", rgb(245, 245, 235))
    horns, hooves = k.part("Horns", rgb(150, 110, 70)), k.part("Hooves", rgb(60, 50, 45))
    ell(bread, (0, 0.3, 1.95), (0.85, 1.5, 0.65))
    ell(filling, (0, 0.3, 1.95), (0.88, 1.4, 0.12))
    ell(lettuce, (0, 0.3, 1.82), (0.9, 1.38, 0.1))
    ell(wool, (0, -1.3, 2.5), 0.62)
    ell(wool, (0, -1.6, 2.25), (0.38, 0.35, 0.32))
    for side in (-1, 1):
        torus(horns, (side * 0.55, -1.2, 2.75), 0.24, 0.1, ry=90, rz=side * 10)
    k.face(0, -1.82, 2.55, s=0.4, brows=12, mouth=None, gap=0.2)
    ell(k.mouth, (0, -1.95, 2.12), (0.14, 0.04, 0.04))
    spots = [(-0.45, -0.6), (0.45, -0.6), (-0.45, 1.2), (0.45, 1.2)]
    k.legs(wool, spots, top=1.5, r=0.16, bottom=0.25)
    for x, y in spots:
        cyl(hooves, (x, y, 0), (x, y, 0.3), 0.19)
    return k.finish()


def barontin_baronto():
    """A chubby little baron with a top hat and a monocle."""
    k = Kit()
    fur, belly = k.part("Fur", rgb(170, 100, 50)), k.part("Belly", rgb(225, 175, 125))
    hat, gold = k.part("Hat", rgb(30, 30, 35)), k.part("Gold", rgb(230, 185, 50))
    ell(fur, (0, 0, 1.9), (1.05, 0.95, 1.1))
    ell(belly, (0, -0.5, 1.75), (0.7, 0.5, 0.75))
    ell(fur, (0, -0.1, 3.3), 0.8)
    ell(belly, (0, -0.72, 3.1), (0.38, 0.2, 0.28))
    for side in (-1, 1):
        ell(fur, (side * 0.62, -0.1, 3.9), 0.25)
        ell(belly, (side * 0.62, -0.2, 3.9), 0.14)
        tube(fur, (side * 0.9, -0.1, 2.3), (side * 1.25, -0.5, 1.8), 0.15)
    ell(k.pupil, (0, -0.92, 3.18), (0.1, 0.05, 0.07))
    cyl(hat, (0.1, -0.1, 3.95), (0.1, -0.1, 4.02), 0.65)
    cyl(hat, (0.1, -0.1, 4.0), (0.1, -0.1, 4.7), 0.42)
    cyl(gold, (0.1, -0.1, 4.05), (0.1, -0.1, 4.2), 0.43)
    torus(gold, (0.24, -0.86, 3.47), 0.17, 0.035, rx=90)
    tube(gold, (0.4, -0.86, 3.4), (0.55, -0.6, 2.9), 0.02)
    k.face(0, -0.78, 3.47, s=0.42, brows=-8, mouth=None, gap=0.24)
    ell(k.mouth, (0, -0.92, 2.95), (0.14, 0.04, 0.04))
    ell(fur, (0, 0.95, 1.4), (0.3, 0.3, 0.3))
    k.legs(fur, [(-0.45, 0), (0.45, 0)], top=1.0, r=0.2, foot=hat, foot_size=0.75)
    return k.finish()


def burger_hotspot():
    """A burger with a face, legs in red sneakers and a wifi antenna."""
    k = Kit()
    bun, patty = k.part("Bun", rgb(215, 150, 70)), k.part("Patty", rgb(90, 50, 30))
    cheese, lettuce = k.part("Cheese", rgb(255, 205, 60)), k.part("Lettuce", rgb(90, 180, 60))
    seeds, legs = k.part("Seeds", rgb(250, 240, 210)), k.part("Legs", rgb(255, 220, 90))
    shoes = k.part("Shoes", rgb(220, 50, 50))
    cyl(bun, (0, 0, 1.2), (0, 0, 1.6), 1.45, 1.55)
    cyl(patty, (0, 0, 1.6), (0, 0, 2.05), 1.6)
    box(cheese, (0, 0, 2.1), (2.6, 2.6, 0.1), rz=45)
    torus(lettuce, (0, 0, 2.2), 1.45, 0.14)
    ell(bun, (0, 0, 2.25), (1.6, 1.6, 1.2))
    for i in range(9):
        a = math.radians(i * 40 + 20)
        rr = 0.5 + (i % 3) * 0.35
        ell(seeds, (math.cos(a) * rr, math.sin(a) * rr + 0.1, 2.25 + 1.2 * math.sqrt(max(0, 1 - (rr / 1.6) ** 2))), (0.1, 0.06, 0.05), rz=i * 40)
    k.face(0, -1.42, 2.85, s=0.62, brows=-10, mouth="grin", gap=0.36)
    antenna(k, 0.6, 0.3, 3.3)
    k.legs(legs, [(-0.5, 0), (0.5, 0)], top=1.3, r=0.17, foot=shoes, foot_size=0.95)
    return k.finish()


def burrito_hotspot():
    """A standing burrito with a face, sneakers and a wifi antenna."""
    k = Kit()
    wrap, fold = k.part("Wrap", rgb(235, 200, 140)), k.part("Fold", rgb(215, 175, 115))
    beans, greens = k.part("Beans", rgb(120, 60, 40)), k.part("Greens", rgb(80, 160, 60))
    rice, shoes = k.part("Rice", rgb(250, 245, 230)), k.part("Shoes", rgb(60, 60, 60))
    tube(wrap, (0, 0, 1.25), (0, 0, 3.6), 0.95, 0.95)
    for z in (1.9, 2.6):
        torus(fold, (0, 0, z), 0.93, 0.06, rx=8)
    cyl(fold, (0, 0, 3.75), (0, 0, 4.15), 0.85, 0.9)
    for i, part in enumerate((greens, beans, rice, greens, beans, rice, greens)):
        a = math.radians(i * 51)
        ell(part, (math.cos(a) * 0.45, math.sin(a) * 0.45, 4.15), 0.28)
    ell(rice, (0, 0, 4.25), 0.3)
    k.face(0, -0.93, 3.0, s=0.6, brows=-10, mouth="smile", gap=0.32)
    antenna(k, -0.4, 0.2, 4.3, height=0.7)
    k.legs(wrap, [(-0.4, 0), (0.4, 0)], top=1.4, r=0.16, foot=shoes, foot_size=0.9)
    return k.finish()


def chimpanzini_capuchini():
    """A little monkey balancing a cappuccino cup on its head."""
    k = Kit()
    fur, face = k.part("Fur", rgb(110, 75, 50)), k.part("Face", rgb(225, 180, 145))
    cup, coffee = k.part("Cup", WHITE), k.part("Coffee", rgb(160, 110, 70))
    ell(fur, (0, 0, 1.9), (0.9, 0.8, 1.0))
    ell(face, (0, -0.45, 1.8), (0.55, 0.4, 0.65))
    ell(fur, (0, -0.1, 3.25), 0.78)
    ell(face, (0, -0.62, 3.1), (0.52, 0.3, 0.45))
    for side in (-1, 1):
        ell(face, (side * 0.8, -0.1, 3.35), (0.14, 0.24, 0.26))
        tube(fur, (side * 0.75, -0.1, 2.4), (side * 1.25, -0.2, 3.8), 0.13)  # holding up the cup
    tube(fur, (0, 0.75, 1.4), (0, 1.3, 2.4), 0.09)
    cyl(cup, (0, -0.1, 3.95), (0, -0.1, 4.55), 0.45, 0.55)
    cyl(coffee, (0, -0.1, 4.5), (0, -0.1, 4.6), 0.5)
    torus(cup, (0.6, -0.1, 4.25), 0.15, 0.05, rx=90)
    k.face(0, -0.85, 3.35, s=0.45, brows=-10, mouth=None, gap=0.22)
    for i in range(-2, 3):
        ell(k.mouth, (i * 0.09, -0.9, 2.95 + 0.01 * i * i * 4), (0.06, 0.04, 0.04))
    k.legs(fur, [(-0.4, 0), (0.4, 0)], top=1.1, r=0.17, foot=fur, foot_size=0.75)
    return k.finish()


def garamaraman():
    """A salt shaker with a red cap and a shy face."""
    k = Kit()
    glass, salt = k.part("Glass", rgb(235, 240, 250)), k.part("Salt", WHITE)
    cap, legs = k.part("Cap", rgb(200, 60, 60)), k.part("Legs", rgb(200, 200, 210))
    cyl(glass, (0, 0, 1.1), (0, 0, 3.4), 1.0, 0.9)
    torus(glass, (0, 0, 1.15), 0.95, 0.08)
    cyl(cap, (0, 0, 3.35), (0, 0, 3.9), 0.95)
    ell(cap, (0, 0, 3.9), (0.95, 0.95, 0.3))
    for i in range(5):
        a = math.radians(i * 72)
        ell(k.pupil, (math.cos(a) * 0.4, math.sin(a) * 0.4, 4.17), 0.07)
    k.face(0, -0.96, 2.6, s=0.6, brows=-18, mouth="flat", gap=0.32)
    k.legs(legs, [(-0.4, 0), (0.4, 0)], top=1.2, r=0.15, foot=legs, foot_size=0.75)
    return k.finish()


def graipussi_medussi():
    """A jellyfish made of grapes, with leaves on top and wavy arms."""
    k = Kit()
    grapes, light = k.part("Grapes", rgb(120, 50, 150)), k.part("Light", rgb(160, 90, 190))
    leaves = k.part("Leaves", rgb(70, 160, 60))
    ell(grapes, (0, 0, 2.6), (1.1, 1.0, 0.9))
    for i in range(12):
        if i in (8, 9, 10):  # leave the front clear for the face
            continue
        a = math.radians(i * 30)
        z = 2.3 + (i % 2) * 0.55
        ell(grapes if i % 3 else light, (math.cos(a) * 1.0, math.sin(a) * 0.95, z), 0.38)
    ell(light, (0, 0, 3.45), 0.4)
    for side in (-1, 1):
        ell(leaves, (side * 0.4, 0.1, 3.85), (0.5, 0.25, 0.08), ry=side * -25)
    tube(leaves, (0, 0.1, 3.7), (0.1, 0.15, 4.1), 0.06)
    for i in range(6):
        a = math.radians(i * 60 + 30)
        c, s = math.cos(a), math.sin(a)
        p1, p2, p3 = (c * 0.6, s * 0.6, 1.9), (c * 0.85, s * 0.85, 1.05), (c * 0.7, s * 0.7, 0.3)
        tube(light, p1, p2, 0.16, 0.13)
        tube(light, p2, p3, 0.13, 0.09)
    k.face(0, -1.0, 2.75, s=0.55, brows=-10, mouth="smile", gap=0.3)
    return k.finish()


def serpentini_toiletini():
    """A snake peeking out of a toilet."""
    k = Kit()
    toilet, seat = k.part("Toilet", rgb(250, 250, 250)), k.part("Seat", rgb(220, 225, 235))
    snake, belly = k.part("Snake", rgb(90, 160, 70)), k.part("Belly", rgb(200, 220, 120))
    tongue = k.part("Tongue", rgb(220, 50, 60))
    cyl(toilet, (0, 0, 0), (0, 0, 0.8), 0.55, 0.7)
    cyl(toilet, (0, 0, 0.8), (0, 0, 1.45), 0.8, 1.0)
    torus(seat, (0, 0, 1.5), 0.9, 0.12)
    box(toilet, (0, 1.05, 2.0), (1.6, 0.6, 1.5))
    box(seat, (0, 1.05, 2.8), (1.7, 0.7, 0.12))
    pts = [(0, 0, 1.3), (0.35, -0.1, 2.0), (-0.1, -0.3, 2.7), (0, -0.4, 3.3)]
    for a, b in zip(pts, pts[1:]):
        tube(snake, a, b, 0.3, 0.28)
    ell(snake, (0, -0.5, 3.6), (0.5, 0.55, 0.42))
    ell(belly, (0, -0.95, 3.45), (0.32, 0.22, 0.18))
    tube(tongue, (0, -1.0, 3.35), (0, -1.45, 3.3), 0.04)
    for side in (-1, 1):
        cone(tongue, (0, -1.45, 3.3), (side * 0.1, -1.6, 3.32), 0.04)
    k.face(0, -0.95, 3.75, s=0.4, brows=12, mouth=None, gap=0.2)
    return k.finish()


def spijuniro_golubiro():
    """A pigeon spy in dark sunglasses."""
    k = Kit()
    feathers, neck = k.part("Feathers", rgb(140, 145, 160)), k.part("Neck", rgb(90, 140, 120))
    beak, shades = k.part("Beak", rgb(240, 170, 60)), k.part("Shades", rgb(20, 20, 25))
    wings = k.part("Wings", rgb(110, 115, 130))
    ell(feathers, (0, 0.1, 2.1), (0.95, 1.2, 0.95))
    ell(neck, (0, -0.45, 2.85), (0.62, 0.55, 0.45))
    ell(feathers, (0, -0.55, 3.45), 0.62)
    cone(beak, (0, -1.1, 3.35), (0, -1.55, 3.25), 0.15)
    box(shades, (0, -1.08, 3.55), (0.95, 0.1, 0.24))
    for side in (-1, 1):
        ell(shades, (side * 0.24, -1.12, 3.53), (0.2, 0.06, 0.15))
        ell(wings, (side * 0.92, 0.3, 2.2), (0.18, 0.85, 0.55), rx=-15)
    ell(wings, (0, 1.35, 2.0), (0.5, 0.45, 0.1), rx=-25)
    k.legs(beak, [(-0.35, 0), (0.35, 0)], top=1.2, r=0.09)
    for side in (-1, 1):
        for dx in (-0.15, 0, 0.15):
            tube(beak, (side * 0.35, 0, 0.12), (side * 0.35 + dx, -0.35, 0.08), 0.05)
    ell(k.mouth, (0, -1.15, 3.12), (0.08, 0.03, 0.02))
    return k.finish()


def tigroligre_frutonni():
    """A round peach with tiger stripes, ears, legs and a tail."""
    k = Kit()
    peach, leaf = k.part("Peach", rgb(255, 150, 110)), k.part("Leaf", rgb(70, 150, 60))
    c, r = (0, 0, 2.1), (1.3, 1.25, 1.25)
    ell(peach, c, r)
    fur, dark = tiger_parts(k, c, r, (0.55, 0, 3.0))
    ell_stripes(dark, c, r, (-0.82, -0.5, 0.5, 0.82), width=0.08)
    ell(leaf, (0.25, 0.1, 3.4), (0.35, 0.15, 0.06), ry=-20)
    k.face(0, -1.22, 2.5, s=0.6, brows=15, mouth="open", gap=0.34)
    return k.finish()


def tigrrullini_watermellini():
    """A watermelon with tiger ears, striped legs and a tail."""
    k = Kit()
    melon, dark = k.part("Melon", WATERMELON), k.part("Dark", WATERMELON_DARK)
    c, r = (0, 0, 2.1), (1.3, 1.25, 1.2)
    ell(melon, c, r)
    ell_stripes(dark, c, r, (-0.6, -0.2, 0.2, 0.6))
    tiger_parts(k, c, r, (0.55, 0, 2.95))
    k.face(0, -1.2, 2.45, s=0.6, brows=15, mouth="grin", gap=0.36)
    return k.finish()


def tracotocutulo():
    """A little robot with a human face and an antenna."""
    k = Kit()
    metal, dark = k.part("Metal", rgb(170, 170, 180)), k.part("Dark", rgb(90, 90, 100))
    skin, lights = k.part("Skin", SKIN), k.part("Lights", rgb(60, 200, 255))
    box(metal, (0, 0, 2.3), (1.8, 1.3, 1.8))
    box(dark, (0, -0.66, 2.3), (1.2, 0.04, 1.1))
    for i, x in enumerate((-0.35, 0, 0.35)):
        ell(lights, (x, -0.7, 2.55), 0.11)
    box(dark, (0, -0.68, 2.05), (0.8, 0.05, 0.1))
    ell(skin, (0, 0, 3.75), (0.75, 0.7, 0.75))
    for side in (-1, 1):
        ell(skin, (side * 0.75, 0, 3.75), (0.12, 0.2, 0.25))
        tube(dark, (side * 0.95, 0, 2.7), (side * 1.25, -0.2, 1.9), 0.13)
        ell(metal, (side * 1.27, -0.22, 1.82), 0.2)
    tube(dark, (0, 0, 4.4), (0, 0, 5.0), 0.05)
    ell(lights, (0, 0, 5.05), 0.15)
    k.face(0, -0.7, 3.9, s=0.48, brows=-5, mouth="flat", gap=0.24)
    k.legs(dark, [(-0.45, 0), (0.45, 0)], top=1.5, r=0.18, foot=metal, foot_size=0.85)
    return k.finish()


def tric_trac_baraboom():
    """A green firecracker with ears, a lit fuse and bare feet."""
    k = Kit()
    tube_part, bands = k.part("Tube", rgb(70, 140, 60)), k.part("Bands", rgb(240, 220, 90))
    ears, fuse = k.part("Ears", rgb(170, 100, 50)), k.part("Fuse", rgb(90, 70, 50))
    spark, skin = k.part("Spark", rgb(255, 160, 30)), k.part("Skin", SKIN)
    cyl(tube_part, (0, 0, 1.2), (0, 0, 3.8), 0.85)
    for z in (1.5, 3.5):
        cyl(bands, (0, 0, z - 0.12), (0, 0, z + 0.12), 0.87)
    for side in (-1, 1):
        ell(ears, (side * 0.85, 0, 3.3), (0.12, 0.3, 0.35))
    tube(fuse, (0, 0, 3.8), (0.2, 0, 4.4), 0.05)
    tube(fuse, (0.2, 0, 4.4), (0.05, 0, 4.7), 0.05)
    for i in range(6):
        a = math.radians(i * 60)
        cone(spark, (0.05, 0, 4.75), (0.05 + math.cos(a) * 0.3, math.sin(a) * 0.3, 4.75 + 0.15), 0.07)
    k.face(0, -0.86, 2.8, s=0.55, brows=20, mouth="open", gap=0.3)
    k.legs(skin, [(-0.35, 0), (0.35, 0)], top=1.3, r=0.15, foot=skin, foot_size=0.8)
    return k.finish()


def zibra_zubra_zibralini():
    """A zebra with a watermelon body on long striped legs."""
    k = Kit()
    melon, white = k.part("Melon", WATERMELON), k.part("White", rgb(245, 245, 245))
    black = k.part("Black", rgb(30, 30, 30))
    c, r = (0, 0.3, 2.9), (0.95, 1.35, 0.9)
    ell(melon, c, r)
    ell_stripes(white, c, r, (-0.55, 0, 0.55), width=0.1)
    tube(white, (0, -0.8, 3.3), (0, -1.1, 4.2), 0.28)
    ell(white, (0, -1.3, 4.45), (0.42, 0.6, 0.4))
    ell(black, (0, -1.85, 4.3), (0.3, 0.2, 0.25))
    for i in range(5):
        box(black, (0, -1.0 + i * 0.05, 3.55 + i * 0.25), (0.1, 0.2, 0.18))  # mane
    for z in (4.6, 4.35, 3.8, 3.55):
        torus(black, (0, -1.25 if z > 4 else -0.95, z), 0.4 if z > 4 else 0.27, 0.04, rx=-20)
    for side in (-1, 1):
        cone(white, (side * 0.25, -1.15, 4.75), (side * 0.32, -1.1, 5.25), 0.12)
    k.face(0, -1.82, 4.6, s=0.4, brows=None, mouth=None, gap=0.24)
    spots = [(-0.5, -0.5), (0.5, -0.5), (-0.5, 1.1), (0.5, 1.1)]
    k.legs(white, spots, top=2.4, r=0.16, bottom=0.25)
    for x, y in spots:
        for z in (0.8, 1.3, 1.8):
            cyl(black, (x, y, z), (x, y, z + 0.1), 0.17)
        cyl(black, (x, y, 0), (x, y, 0.3), 0.19)
    return k.finish()


CHARACTERS = {f.__name__: f for f in (
    banh_mi_ram_ram, barontin_baronto, burger_hotspot, burrito_hotspot, chimpanzini_capuchini, garamaraman,
    graipussi_medussi, serpentini_toiletini, spijuniro_golubiro, tigroligre_frutonni, tigrrullini_watermellini,
    tracotocutulo, tric_trac_baraboom, zibra_zubra_zibralini,
)}
