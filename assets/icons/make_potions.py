"""Draws the potion icons (256x256 PNGs): a round flask with glowing liquid, a symbol for the
kind (clover = luck, $ = cash) and 1-3 stars for the strength. Same outline style as make_icons.py.
Run from this folder: python make_potions.py"""
import math
from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 4  # supersample
N = 256 * S
OUT = (30, 15, 50, 255)
W = (255, 255, 255, 255)

KINDS = {
    'luck': [(150, 235, 120), (60, 205, 90), (20, 160, 70)],
    'cash': [(255, 225, 120), (255, 195, 50), (240, 140, 20)],
}


def P(*xy):
    return [v * S for v in xy]


def star(d, cx, cy, r, fill):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append(((cx + rr * math.cos(a)) * S, (cy + rr * math.sin(a)) * S))
    d.polygon(pts, fill=fill)


def clover(d, cx, cy, color):
    for dx, dy in ((0, -15), (15, 0), (0, 15), (-15, 0)):
        d.ellipse(P(cx + dx - 14, cy + dy - 14, cx + dx + 14, cy + dy + 14), fill=color)
    d.line(P(cx, cy + 8, cx + 8, cy + 34), fill=color, width=6 * S)


def dollar(d, cx, cy, color):
    font = ImageFont.truetype('arialbd.ttf', 64 * S)
    d.text((cx * S, cy * S), '$', font=font, fill=color, anchor='mm')


def potion(kind, tier):
    liquid = KINDS[kind][tier]
    img = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    # glow behind stronger potions
    if tier > 0:
        glow = Image.new('RGBA', (N, N), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.ellipse(P(30, 50, 226, 246), fill=liquid + (90 + 50 * tier,))
        img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(16 * S)))
    d = ImageDraw.Draw(img)
    # neck, cork and round body
    d.rounded_rectangle(P(104, 40, 152, 100), 8 * S, fill=(225, 240, 255, 255))
    d.rounded_rectangle(P(96, 22, 160, 52), 10 * S, fill=(150, 95, 55, 255))
    d.ellipse(P(48, 78, 208, 238), fill=(225, 240, 255, 255))
    # liquid fills the lower body, with a lighter surface line
    liquid_img = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    ld = ImageDraw.Draw(liquid_img)
    ld.ellipse(P(56, 86, 200, 230), fill=liquid + (255,))
    mask = Image.new('L', (N, N), 0)
    ImageDraw.Draw(mask).rectangle(P(0, 128, 256, 256), fill=255)
    img.paste(liquid_img, (0, 0), Image.composite(liquid_img.getchannel('A'), Image.new('L', (N, N), 0), mask))
    d = ImageDraw.Draw(img)
    surface = tuple(min(255, c + 60) for c in liquid)
    d.ellipse(P(64, 120, 192, 138), fill=surface + (255,))
    # shine
    d.ellipse(P(74, 100, 96, 150), fill=(255, 255, 255, 170))
    # symbol
    mark = (255, 255, 255, 255)
    if kind == 'luck':
        clover(d, 128, 178, mark)
    else:
        dollar(d, 128, 182, mark)
    return img


def finish(img, tier, name):
    a = img.getchannel('A')
    outline = a.filter(ImageFilter.MaxFilter(25))
    base = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    ol = Image.new('RGBA', (N, N), OUT)
    ol.putalpha(outline)
    base.alpha_composite(ol)
    base.alpha_composite(img)
    # stars on top of the outline, bottom right, so they read on any background
    d = ImageDraw.Draw(base)
    for i in range(tier + 1):
        cx, cy = 222 - i * 40, 226
        star(d, cx, cy, 24, OUT)
        star(d, cx, cy, 18, (255, 220, 60, 255))
    base.resize((256, 256), Image.LANCZOS).save(name + '.png')


for kind, ids in (('luck', ['potion_luck', 'potion_luck2', 'potion_luck3']), ('cash', ['potion_cash', 'potion_cash2', 'potion_cash3'])):
    for tier, name in enumerate(ids):
        finish(potion(kind, tier), tier, name)
print('done')
