from PIL import Image, ImageDraw, ImageFilter, ImageChops
import numpy as np, math, random
random.seed(3)
bg=Image.open('so-1.png').convert('RGB'); W,H=bg.size
r2=Image.open('n/v3b-navetR2.png').convert('RGB')
a=np.array(r2).astype(int)
cream=np.median(a[5:25,5:25].reshape(-1,3),axis=0)
dist=np.sqrt(((a-cream)**2).sum(2))
alpha=(dist>34).astype('uint8')*255
m=Image.fromarray(alpha)
# zone utile : au-dessus de 415 tout; entre 415 et 497 seulement le bulbe
zone=Image.new('L',r2.size,0); d=ImageDraw.Draw(zone)
d.rectangle((150,20,700,360),fill=255)
d.ellipse((266,350,452,500),fill=255)   # bulbe
zone=zone.filter(ImageFilter.GaussianBlur(1))
m=ImageChops.multiply(m,zone)
# bulbe plein (blanc proche du fond) : remplir l'ellipse
fill=Image.new('L',r2.size,0); ImageDraw.Draw(fill).ellipse((268,360,452,500),fill=255)
m=ImageChops.lighter(m,fill)
m=m.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(0.8))
# coupe basse ondulee a y=486 (le bas du bulbe est enfonce)
cut=Image.new('L',r2.size,0); cd=ImageDraw.Draw(cut)
cd.polygon([(x,484+3*math.sin(x/9)+random.uniform(-1.5,1.5)) for x in range(200,480,3)][::1]+[(480,0),(200,0)],fill=255)
cut=cut.filter(ImageFilter.GaussianBlur(1.0))
cut=Image.new('L',r2.size,255); cd=ImageDraw.Draw(cut); cd.polygon([(0,484),(r2.size[0],484),(r2.size[0],r2.size[1]),(0,r2.size[1])],fill=0)
m=ImageChops.multiply(m,cut)
s=0.92; ax,ay=360,486; tx,ty=165,540
sw,sh=int(r2.size[0]*s),int(r2.size[1]*s)
r2s=r2.resize((sw,sh),Image.LANCZOS); ms=m.resize((sw,sh),Image.LANCZOS)
ox,oy=int(tx-ax*s),int(ty-ay*s)
out=bg.copy(); out.paste(r2s,(ox,oy),ms)
full=Image.new('L',(W,H),0); full.paste(ms,(ox,oy)); full.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(6)).save('mask-navet.png')
# herbes / terre au pied pour ancrer
ov=Image.new('RGBA',(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
for x in range(int(tx-98),int(tx+98),3):
    y=ty+3*math.sin((x-ox)/s/9)
    od.line([(x,y+2),(x+3,y+2)],fill=(55,38,26,150),width=3)
sh_=Image.new('L',(W,H),0); ImageDraw.Draw(sh_).ellipse((tx-120,ty-6,tx+120,ty+22),fill=90); sh_=sh_.filter(ImageFilter.GaussianBlur(7))
out=Image.composite(Image.new('RGB',(W,H),(45,30,22)),out,sh_)
out=Image.alpha_composite(out.convert('RGBA'),ov.filter(ImageFilter.GaussianBlur(0.8))).convert('RGB')
out.save('navet-pose.png')
# masque du pied pour la passe douce
pm=Image.new('L',(W,H),0); ImageDraw.Draw(pm).ellipse((tx-130,ty-45,tx+130,ty+60),fill=255)
pm.filter(ImageFilter.GaussianBlur(10)).save('mask-pied.png')
c=Image.new('RGB',(W*2,H)); c.paste(bg,(0,0)); c.paste(out,(W,0)); c.save('navet-pose-cmp.jpg',quality=88)
