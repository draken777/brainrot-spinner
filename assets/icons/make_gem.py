"""Draws the gems currency icon (256x256 PNG): a light blue cut gem with facets, a shine and a
thick dark outline. Run from this folder: python make_gem.py"""
from PIL import Image, ImageDraw, ImageFilter

S = 4  # supersample
N = 256 * S
OUT = (30, 15, 50, 255)


def P(pts):
    return [(x * S, y * S) for x, y in pts]


img = Image.new('RGBA', (N, N), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
# corners of the gem: flat top (crown) and a point at the bottom
tl, tr = (78, 52), (178, 52)
l, r = (28, 102), (228, 102)
bottom = (128, 226)
m1, m2 = (100, 102), (156, 102)
# crown facets
d.polygon(P([tl, tr, r, l]), fill=(150, 225, 255, 255))
d.polygon(P([tl, (128, 52), m1, l]), fill=(185, 240, 255, 255))
d.polygon(P([(128, 52), tr, r, m2]), fill=(120, 205, 250, 255))
d.polygon(P([(128, 52), m2, m1]), fill=(215, 248, 255, 255))
# pavilion facets
d.polygon(P([l, m1, bottom]), fill=(95, 190, 245, 255))
d.polygon(P([m1, m2, bottom]), fill=(130, 215, 255, 255))
d.polygon(P([m2, r, bottom]), fill=(60, 160, 230, 255))
# thin facet lines
for a, b in ((l, r), (tl, m1), (tr, m2), ((128, 52), m1), ((128, 52), m2), (m1, bottom), (m2, bottom)):
    d.line(P([a, b]), fill=(235, 252, 255, 200), width=3 * S)
# shine
d.polygon(P([(88, 62), (112, 62), (70, 96), (50, 96)]), fill=(255, 255, 255, 210))

a = img.getchannel('A')
base = Image.new('RGBA', (N, N), (0, 0, 0, 0))
ol = Image.new('RGBA', (N, N), OUT)
ol.putalpha(a.filter(ImageFilter.MaxFilter(25)))
base.alpha_composite(ol)
base.alpha_composite(img)
base.resize((256, 256), Image.LANCZOS).save('gem_blue.png')
print('done')
