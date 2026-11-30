from PIL import Image, ImageDraw, ImageFilter
import random, math
random.seed(11)
im=Image.open('rt-1.png').convert('RGB'); W,H=im.size
src=im.crop((60,708,230,746))
tex=Image.new('RGB',(W,H))
for r in range(0,H//38+1):
    for c in range(0,W//170+1):
        t=src
        if r%2: t=t.transpose(Image.FLIP_TOP_BOTTOM)
        if c%2: t=t.transpose(Image.FLIP_LEFT_RIGHT)
        tex.paste(t,(c*170,r*38))
tex=tex.filter(ImageFilter.GaussianBlur(1.2))
# lissage des raccords: melange avec une version tres floue
bl=tex.filter(ImageFilter.GaussianBlur(14)); tex=Image.blend(tex,bl,0.45)
m=Image.new('L',(W,H),0); d=ImageDraw.Draw(m)
pts=[]
for x in range(40,276,5):
    y=566+5*math.sin(x/15.0)+random.uniform(-2.5,2.5)
    pts.append((x,y))
d.polygon(pts+[(268,640),(262,700),(40,700)],fill=255)
d.ellipse((20,540,90,640),fill=255)  # coin gauche arrondi
m=m.filter(ImageFilter.GaussianBlur(2.2))
out=Image.composite(tex,im,m)
ov=Image.new('RGBA',(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
for (x,y),(x2,y2) in zip(pts,pts[1:]):
    od.line([(x,y+1),(x2,y2+1)],fill=(50,34,24,190),width=3)
for x,y in pts[::2]:
    h=random.randint(5,9); od.line([(x,y+1),(x+random.randint(-3,3),y-h)],fill=(100,135,55,230),width=2)
out=Image.alpha_composite(out.convert('RGBA'),ov.filter(ImageFilter.GaussianBlur(0.6))).convert('RGB')
out.save('rt1-colle.png')
cmp=Image.new('RGB',(W*2,H)); cmp.paste(im,(0,0)); cmp.paste(out,(W,0)); cmp.save('rt1-colle-cmp.jpg')
