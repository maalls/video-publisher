from PIL import Image, ImageDraw, ImageFilter, ImageChops
import random, math, numpy as np
random.seed(5); np.random.seed(5)
im=Image.open('rt-1.png').convert('RGB'); W,H=im.size
# texture : grand morceau de terre existante, recopie par petits morceaux aleatoires
src=im.crop((40,700,250,770))
tex=Image.new('RGB',(W,H))
for k in range(260):
    pw,ph=random.randint(40,90),random.randint(20,40)
    x0=random.randint(0,src.width-pw); y0=random.randint(0,src.height-ph)
    p=src.crop((x0,y0,x0+pw,y0+ph))
    if random.random()<.5:p=p.transpose(Image.FLIP_LEFT_RIGHT)
    pm=Image.new('L',p.size,0); ImageDraw.Draw(pm).ellipse((0,0,p.width-1,p.height-1),fill=255); pm=pm.filter(ImageFilter.GaussianBlur(7))
    tex.paste(p,(random.randint(-20,W),random.randint(520,780)),pm)
tex=tex.filter(ImageFilter.GaussianBlur(1.0))
# fond : terre moyenne comme base pour boucher les trous
avg=tuple(int(v) for v in np.array(src).reshape(-1,3).mean(0))
base=Image.new('RGB',(W,H),avg); base.paste(tex,(0,0),Image.new('L',(W,H),255).point(lambda v:200))
# masque : ligne du sol irreguliere en haut, bords doux
edge=lambda x:566+5*math.sin(x/17.0)+4*math.sin(x/6.0)
m=Image.new('L',(W,H),0); d=ImageDraw.Draw(m)
d.polygon([(x,edge(x)) for x in range(30,272,3)]+[(268,640),(240,690),(150,712),(60,700),(30,640)],fill=255)
soft=m.filter(ImageFilter.GaussianBlur(9))
top=Image.new('L',(W,H),0); td=ImageDraw.Draw(top)
td.polygon([(x,edge(x)) for x in range(0,300,3)]+[(300,H),(0,H)],fill=255); top=top.filter(ImageFilter.GaussianBlur(1.3))
mf=ImageChops.multiply(soft,top)
# le haut du masque doit rester plein: ou le masque dur l'est deja, garder le max sur la zone proche du bord
near=ImageChops.multiply(m.filter(ImageFilter.GaussianBlur(2)),top)
mf=Image.composite(near,mf,Image.eval(Image.linear_gradient('L').resize((W,H)),lambda v:0)) if False else ImageChops.lighter(mf,ImageChops.multiply(near,Image.new('L',(W,H),255)).crop((0,0,W,H)).point(lambda v:v) if False else mf)

sm=src.resize((W,H*0+120)).filter(ImageFilter.GaussianBlur(10)).resize((W,H))
n=(np.random.rand(H//3+1,W//3+1)*255).astype('uint8'); n=Image.fromarray(n).resize((W,H),Image.BICUBIC).filter(ImageFilter.GaussianBlur(2.5))
na=(np.array(n).astype(int)-128)//5
b=np.clip(np.array(Image.new('RGB',(W,H),avg)).astype(int)+na[...,None]+ (np.array(im.crop((0,0,1,1)).resize((W,H))).astype(int)*0),0,255).astype('uint8')
base=Image.fromarray(b)
out=Image.composite(base,im,mf)
# ombre sous le bulbe + ligne d'herbe
ov=Image.new('RGBA',(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
for x in range(34,270,3):
    y=edge(x); od.line([(x,y+2),(x+3,edge(x+3)+2)],fill=(40,28,20,120),width=3)
for x in range(40,266,9):
    y=edge(x); h=random.randint(6,12); od.line([(x,y+2),(x+random.randint(-4,4),y-h)],fill=(random.randint(85,120),random.randint(125,150),55,235),width=2)
sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).ellipse((70,556,250,590),fill=90); sh=sh.filter(ImageFilter.GaussianBlur(7))
out=Image.composite(Image.new('RGB',(W,H),(40,28,20)),out,ImageChops.multiply(sh,mf))
out=Image.alpha_composite(out.convert('RGBA'),ov.filter(ImageFilter.GaussianBlur(.6))).convert('RGB')
out.save('rt1-colle3.png')
c=Image.new('RGB',(W*2,H)); c.paste(im,(0,0)); c.paste(out,(W,0)); c.save('rt1-colle3-cmp.jpg')
