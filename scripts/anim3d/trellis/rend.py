import numpy as np, trimesh, sys
from PIL import Image
m=trimesh.load('/data/instinct/trellis/guard_face.obj',process=False)
v=np.array(m.vertices); n=np.array(m.vertex_normals)
ext=v.max(0)-v.min(0); print('extent',ext)
up=int(np.argmax(ext)); print('up axis',up)
# reorder so up->y
ax=[a for a in range(3) if a!=up]
V=np.stack([v[:,ax[0]],v[:,up],v[:,ax[1]]],1); N=np.stack([n[:,ax[0]],n[:,up],n[:,ax[1]]],1)
V-= (V.max(0)+V.min(0))/2; s=1.0/ (V[:,1].max()-V[:,1].min()); V*=s
W,H=500,800; tiles=[]
for ang in [0,90,180,270]:
    a=np.radians(ang); R=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]])
    P=V@R.T; Nn=N@R.T
    x=((P[:,0]*0.95+0.5)*W*0.8+W*0.1).astype(int); y=((0.5-P[:,1])*H*0.95+H*0.025).astype(int)
    z=P[:,2]
    img=np.full((H,W),255,np.uint8); zb=np.full((H,W),-1e9)
    lum=np.clip(0.35+0.65*np.abs(Nn[:,2]*0.8+Nn[:,1]*0.3+Nn[:,0]*0.2),0,1)*220
    o=np.argsort(z)
    ok=(x>=1)&(x<W-1)&(y>=1)&(y<H-1)
    for dx in (0,1):
        for dy in (0,1):
            xi=x[o][ok[o]]+dx; yi=y[o][ok[o]]+dy
            img[yi,xi]=lum[o][ok[o]].astype(np.uint8)
    tiles.append(img)
Image.fromarray(np.hstack(tiles)).save('/tmp/guard_4.png')
