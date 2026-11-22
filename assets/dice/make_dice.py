import math, re
from PIL import Image, ImageDraw, ImageFilter
src=open('C:/Users/user/Desktop/Projects/brainrot-tycoon/src/ReplicatedStorage/Shared/Config/Dice.luau',encoding='utf-8').read()
dice=re.findall(r'id = "(\w+)",\s*displayName = "[^"]+",\s*rarity = "(\w+)",\s*price = \d+,\s*color = Color3.fromRGB\((\d+), (\d+), (\d+)\)',src)
S=4; W=256*S
def P(x,y): return (x*S,y*S)
top,UR,LR,bot,LL,UL,C=P(128,20),P(222,74),P(222,184),P(128,238),P(34,184),P(34,74),P(128,128)
def shade(c,f): return tuple(max(0,min(255,int(v*f))) for v in c)
def face_pt(o,a,b,u,v): return (o[0]+(a[0]-o[0])*u+(b[0]-o[0])*v, o[1]+(a[1]-o[1])*u+(b[1]-o[1])*v)
PIPS={1:[(.5,.5)],2:[(.27,.27),(.73,.73)],3:[(.25,.25),(.5,.5),(.75,.75)],5:[(.26,.26),(.74,.26),(.5,.5),(.26,.74),(.74,.74)]}
def pips(d,o,a,b,n,col):
    for (u,v) in PIPS[n]:
        pts=[face_pt(o,a,b,u+0.11*math.cos(t),v+0.11*math.sin(t)) for t in [i*math.pi/16 for i in range(32)]]
        d.polygon(pts,fill=col)
for i,(id,rar,r,g,b) in enumerate(dice):
    c=(int(r),int(g),int(b))
    lum=(0.3*c[0]+0.59*c[1]+0.11*c[2])/255
    pip=(30,30,40,255) if lum>0.72 else (255,255,255,255)
    img=Image.new('RGBA',(W,W),(0,0,0,0))
    if rar in ('Legendary','Mythic','Secret') or i>=12:
        glow=Image.new('RGBA',(W,W),(0,0,0,0)); gd=ImageDraw.Draw(glow)
        gc=c if lum>0.25 else (180,120,255)
        gd.ellipse([20*S,20*S,236*S,236*S],fill=gc+(150,))
        img=Image.alpha_composite(img,glow.filter(ImageFilter.GaussianBlur(18*S)))
    d=ImageDraw.Draw(img)
    d.polygon([top,UR,C,UL],fill=shade(c,1.15)+(255,))
    d.polygon([UL,C,bot,LL],fill=shade(c,0.85)+(255,))
    d.polygon([C,UR,LR,bot],fill=shade(c,0.65)+(255,))
    # top face: origin UL? parametrize with origin top, a=UR, b=UL
    pips(d,top,UR,UL,5,pip)
    pips(d,UL,C,LL,3,pip)
    pips(d,C,UR,bot,2,pip)
    for poly in ([top,UR,C,UL],[UL,C,bot,LL],[C,UR,LR,bot]):
        d.line(poly+[poly[0]],fill=(20,15,30,255),width=5*S,joint='curve')
    img=img.resize((256,256),Image.LANCZOS)
    img.save(f'dice/{id}.png')
print(len(dice))
