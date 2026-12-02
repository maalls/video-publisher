import json,sys
from PIL import Image, ImageDraw
T=sys.argv[1]; JJ=json.load(open('joints-s7.json')); S=832/1280
fr=(1,21,36,41,46,51,61,81); tiles=[]
for i in fr:
    J=JJ[i-1]; nx,ny=J['nose'][0]*S,J['nose'][1]*S
    im=Image.open(f'{T}solo/f{i:03d}.png').crop((int(nx-42),int(ny-52),int(nx+42),int(ny+40))).resize((168,184),Image.LANCZOS)
    ImageDraw.Draw(im).text((4,4),'f%03d'%i,fill=(255,255,0)); tiles.append(im)
sh=Image.new('RGB',(168*4+10,184*2+6),(20,20,24))
for k,t in enumerate(tiles): sh.paste(t,((k%4)*170+2,(k//4)*186+2))
sh.save(f'{T}_heads.png')
# corps entier f46,f56,f81 + jambes
tiles=[]
for i in (46,56,81):
    J=JJ[i-1]; xs=[v[0]*S for v in J.values()]; ys=[v[1]*S for v in J.values()]
    box=(int(max(min(xs)-30,0)),int(max(min(ys)-20,0)),int(min(max(xs)+30,832)),464)
    tiles.append(Image.open(f'{T}final/f{i:03d}.png').crop(box).resize((int((box[2]-box[0])*2),int((box[3]-box[1])*2)),Image.LANCZOS))
W=sum(t.size[0] for t in tiles)+20; H=max(t.size[1] for t in tiles)
z=Image.new('RGB',(W,H),(30,30,30)); x=0
for t in tiles: z.paste(t,(x,0)); x+=t.size[0]+10
z.save(f'{T}_body.png')
