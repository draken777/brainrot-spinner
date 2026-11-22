"""Draws the UI button icons (256x256 PNGs): chunky white shapes with a dark outline and shadow."""
import math
from PIL import Image, ImageDraw, ImageFilter
S = 4  # supersample
N = 256 * S
OUT = (30, 15, 50, 255)
W = (255, 255, 255, 255)


def canvas():
    return Image.new('RGBA', (N, N), (0, 0, 0, 0))


def P(*xy):
    return [v * S for v in xy]


def finish(img, name):
    # dark outline from a dilated alpha, plus a soft shadow
    a = img.getchannel('A')
    outline = a.filter(ImageFilter.MaxFilter(29))  # about 7px of outline at full size
    base = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    shadow = Image.new('RGBA', (N, N), (0, 0, 0, 120))
    shadow.putalpha(outline.point(lambda v: v * 120 // 255))
    base.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(6 * S)), (0, 6 * S))
    ol = Image.new('RGBA', (N, N), OUT)
    ol.putalpha(outline)
    base.alpha_composite(ol)
    base.alpha_composite(img)
    base.resize((256, 256), Image.LANCZOS).save(name + '.png')


def gear():
    img = canvas(); d = ImageDraw.Draw(img)
    cx = cy = 128
    pts = []
    for i in range(16):
        a = i * math.pi / 8
        r = 92 if i % 2 == 0 else 70
        for da in (-0.17, 0.17):
            pts.append((cx + r * math.cos(a + da), cy + r * math.sin(a + da)))
    d.polygon([(x * S, y * S) for x, y in pts], fill=W)
    d.ellipse(P(98, 98, 158, 158), fill=(0, 0, 0, 0))
    return img


def bag():
    img = canvas(); d = ImageDraw.Draw(img)
    d.rounded_rectangle(P(50, 80, 206, 220), 30 * S, fill=W)
    d.arc(P(85, 34, 171, 120), 180, 360, fill=W, width=16 * S)
    d.rounded_rectangle(P(90, 130, 166, 160), 10 * S, fill=(255, 200, 60, 255))
    return img


def arrow_up():
    img = canvas(); d = ImageDraw.Draw(img)
    d.polygon(P(128, 30, 220, 130, 165, 130, 165, 226, 91, 226, 91, 130, 36, 130), fill=W)
    return img


def rebirth():
    img = canvas(); d = ImageDraw.Draw(img)
    d.arc(P(48, 48, 208, 208), 30, 300, fill=W, width=30 * S)
    d.polygon(P(170, 30, 230, 70, 160, 110), fill=W)
    return img


def book():
    img = canvas(); d = ImageDraw.Draw(img)
    d.rounded_rectangle(P(40, 50, 216, 210), 16 * S, fill=W)
    d.line(P(128, 56, 128, 204), fill=(200, 190, 230, 255), width=10 * S)
    for y in (90, 120, 150):
        d.line(P(62, y, 110, y), fill=(200, 190, 230, 255), width=8 * S)
        d.line(P(146, y, 194, y), fill=(200, 190, 230, 255), width=8 * S)
    return img


def gift():
    img = canvas(); d = ImageDraw.Draw(img)
    d.rounded_rectangle(P(44, 100, 212, 220), 14 * S, fill=W)
    d.rounded_rectangle(P(34, 76, 222, 116), 12 * S, fill=W)
    d.rectangle(P(116, 76, 140, 220), fill=(255, 90, 170, 255))
    d.ellipse(P(70, 34, 128, 84), outline=W, width=14 * S)
    d.ellipse(P(128, 34, 186, 84), outline=W, width=14 * S)
    return img


def house():
    img = canvas(); d = ImageDraw.Draw(img)
    d.polygon(P(128, 30, 228, 120, 28, 120), fill=W)
    d.rectangle(P(56, 116, 200, 220), fill=W)
    d.rounded_rectangle(P(108, 150, 148, 220), 8 * S, fill=(80, 150, 255, 255))
    return img


def cart():
    img = canvas(); d = ImageDraw.Draw(img)
    d.polygon(P(30, 60, 70, 60, 92, 160, 200, 160, 222, 84, 80, 84), fill=W)
    d.ellipse(P(88, 176, 124, 212), fill=W)
    d.ellipse(P(168, 176, 204, 212), fill=W)
    return img


def coins():
    img = canvas(); d = ImageDraw.Draw(img)
    for i, (x, y) in enumerate(((70, 140), (128, 110), (186, 140))):
        d.ellipse(P(x - 46, y - 46, x + 46, y + 46), fill=(255, 210, 60, 255))
        d.ellipse(P(x - 30, y - 30, x + 30, y + 30), outline=(230, 160, 20, 255), width=8 * S)
    return img


def fastforward():
    img = canvas(); d = ImageDraw.Draw(img)
    d.polygon(P(36, 50, 128, 128, 36, 206), fill=W)
    d.polygon(P(128, 50, 220, 128, 128, 206), fill=W)
    return img


def bolt():
    img = canvas(); d = ImageDraw.Draw(img)
    d.polygon(P(150, 24, 60, 146, 122, 146, 100, 232, 196, 104, 134, 104), fill=(255, 230, 70, 255))
    return img


def clover():
    img = canvas(); d = ImageDraw.Draw(img)
    g = (80, 220, 110, 255)
    for dx, dy in ((0, -50), (50, 0), (0, 50), (-50, 0)):
        d.ellipse(P(128 + dx - 44, 118 + dy - 44, 128 + dx + 44, 118 + dy + 44), fill=g)
    d.line(P(128, 150, 150, 236), fill=g, width=16 * S)
    return img


def dice_spin():
    img = canvas(); d = ImageDraw.Draw(img)
    d.rounded_rectangle(P(74, 74, 182, 182), 20 * S, fill=W)
    for x, y in ((100, 100), (156, 156), (128, 128), (156, 100), (100, 156)):
        d.ellipse(P(x - 10, y - 10, x + 10, y + 10), fill=(80, 150, 255, 255))
    d.arc(P(24, 24, 232, 232), 200, 330, fill=W, width=16 * S)
    d.arc(P(24, 24, 232, 232), 20, 150, fill=W, width=16 * S)
    return img


def gem():
    img = canvas(); d = ImageDraw.Draw(img)
    outer = [(128 + 104 * math.cos(math.pi / 6 + i * math.pi / 3), 128 + 104 * math.sin(math.pi / 6 + i * math.pi / 3)) for i in range(6)]
    inner = [(128 + 58 * math.cos(math.pi / 6 + i * math.pi / 3), 128 + 58 * math.sin(math.pi / 6 + i * math.pi / 3)) for i in range(6)]
    d.polygon(P(*[v for p in outer for v in p]), fill=(90, 230, 120, 255))
    d.polygon(P(*[v for p in inner for v in p]), fill=(40, 160, 80, 255))
    d.polygon(P(98, 96, 128, 78, 128, 128), fill=(200, 255, 210, 255))  # shine
    return img


def diamond():
    img = canvas(); d = ImageDraw.Draw(img)
    d.polygon(P(60, 92, 196, 92, 128, 220), fill=(70, 170, 255, 255))
    d.polygon(P(84, 46, 172, 46, 196, 92, 60, 92), fill=(140, 215, 255, 255))
    d.polygon(P(100, 92, 156, 92, 128, 200), fill=(110, 195, 255, 255))
    d.polygon(P(96, 54, 124, 54, 110, 86), fill=(225, 245, 255, 255))  # shine
    return img


def eye_off():
    img = canvas(); d = ImageDraw.Draw(img)
    d.ellipse(P(28, 70, 228, 186), fill=W)
    d.ellipse(P(92, 92, 164, 164), fill=(60, 50, 90, 255))
    d.ellipse(P(108, 100, 128, 120), fill=W)
    d.line(P(48, 216, 208, 40), fill=(40, 25, 60, 255), width=34 * S)
    d.line(P(48, 216, 208, 40), fill=(255, 80, 90, 255), width=18 * S)
    return img


def padlock():
    img = canvas(); d = ImageDraw.Draw(img)
    red = (255, 60, 80, 255)
    d.arc(P(70, 24, 186, 150), 180, 360, fill=W, width=28 * S)
    d.line(P(84, 86, 84, 120), fill=W, width=28 * S)
    d.line(P(172, 86, 172, 120), fill=W, width=28 * S)
    d.rounded_rectangle(P(44, 108, 212, 228), 24 * S, fill=red)
    d.ellipse(P(112, 136, 144, 168), fill=OUT)
    d.rounded_rectangle(P(120, 156, 136, 200), 6 * S, fill=OUT)
    return img


for name, fn in dict(settings=gear, inventory=bag, upgrades=arrow_up, rebirth=rebirth, index=book, rewards=gift, base=house,
                     shop=cart, autoCollect=coins, autoSkip=fastforward, speed=bolt, luck=clover, autoSpin=dice_spin, robux=gem, gems=diamond, hide=eye_off,
                     permanentLock=padlock).items():
    finish(fn(), name)
print('done')
