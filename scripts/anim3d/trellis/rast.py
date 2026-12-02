import numpy as np,sys
from PIL import Image
D='/data/instinct/trellis/'
z=np.load(D+sys.argv[1]+'.npz'); V=z['V'];f=z['f'];cols=z['cols'];H=float(z['H'])
W,Hh=640,1000; S=Hh*0.94/H; ss=2
tiles=[]
for ang in [0,90,180,270]:
    a=np.radians(ang); R=np.array([[np.cos(a),0,-np.sin(a)],[0,1,0],[np.sin(a),0,np.cos(a)]])
    P=V@R.T
    X=(P[:,0]*S+W/2)*ss; Y=(-P[:,1]*S+Hh/2)*ss; Z=P[:,2]
    img=np.full((Hh*ss,W*ss,3),245,np.float32); zb=np.full((Hh*ss,W*ss),-1e9)
    tri=P[f]; n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    light=np.array([0.3,0.5,0.8]); light/=np.linalg.norm(light)
    sh=0.45+0.55*np.clip(n@light,0,1)
    front=n[:,2]>-0.05
    for i in np.where(front)[0]:
        t=f[i]; x=X[t];y=Y[t]
        x0=int(max(x.min(),0));x1=int(min(x.max()+1,W*ss-1));y0=int(max(y.min(),0));y1=int(min(y.max()+1,Hh*ss-1))
        if x1<=x0 or y1<=y0: continue
        gx,gy=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5)
        d=(y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
        if abs(d)<1e-9: continue
        l0=((y[1]-y[2])*(gx-x[2])+(x[2]-x[1])*(gy-y[2]))/d
        l1=((y[2]-y[0])*(gx-x[2])+(x[0]-x[2])*(gy-y[2]))/d
        l2=1-l0-l1
        ins=(l0>=-1e-3)&(l1>=-1e-3)&(l2>=-1e-3)
        zz=l0*Z[t[0]]+l1*Z[t[1]]+l2*Z[t[2]]
        sub=zb[y0:y1+1,x0:x1+1]
        ok=ins&(zz>sub)
        if not ok.any(): continue
        c=(l0[...,None]*cols[t[0]]+l1[...,None]*cols[t[1]]+l2[...,None]*cols[t[2]])*sh[i]
        sub[ok]=zz[ok]; img[y0:y1+1,x0:x1+1][ok]=c[ok]
    im=Image.fromarray(img.clip(0,255).astype(np.uint8)).resize((W,Hh),Image.LANCZOS); tiles.append(np.array(im))
Image.fromarray(np.hstack(tiles)).save(D+sys.argv[2]+'.png')
