import numpy as np, trimesh, sys
from PIL import Image
from scipy.ndimage import binary_dilation, binary_closing
D='/data/instinct/trellis/'
mesh_in=sys.argv[1]; out=sys.argv[2]; fsign=int(sys.argv[3]); pphi=float(sys.argv[4])
m=trimesh.load(D+mesh_in,process=False).simplify_quadric_decimation(face_count=90000)
v=np.array(m.vertices); f=np.array(m.faces)
V=np.stack([v[:,0],v[:,2],v[:,1]*fsign],1); mn=V.min(0); mx=V.max(0); V=V-(mn+mx)/2; H=mx[1]-mn[1]
tri=V[f]; nf=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]); nf/=np.linalg.norm(nf,axis=1,keepdims=True)+1e-9
cen=tri.mean(1)
if (nf*(cen-np.array([0,cen[:,1].mean(),0]))).sum()<0: nf=-nf; f=f[:,::-1]
vn=np.zeros_like(V)
for k in range(3): np.add.at(vn,f[:,k],nf)
vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-9
def load(n):
    a=np.array(Image.open(D+n+'_pre.png').convert('RGBA')); al=binary_closing(a[...,:3].max(2)>14,iterations=2)
    ys,xs=np.where(al); return a,al,(xs.min(),xs.max(),ys.min(),ys.max())
imgs={n:load(n) for n in ('face','profile','back')}
def proj(name,P):
    a,al,(x0,x1,y0,y1)=imgs[name]; s,tx,ty,phi=P; ph=np.radians(phi); hh=y1-y0; cx=(x0+x1)/2
    d=np.array([np.sin(ph),0,np.cos(ph)]); e1=np.array([np.cos(ph),0,-np.sin(ph)])
    u=V@e1; px=cx+(u*s+tx*H)*hh/H; py=y1-((V[:,1]*s+ty*H)+H/2)*hh/H
    return px,py,V@d,d
def iou(name,P):
    a,al,_=imgs[name]; px,py,_,_=proj(name,P); px=np.round(px).astype(int); py=np.round(py).astype(int)
    ok=(px>=0)&(px<518)&(py>=0)&(py<518); mk=np.zeros((518,518),bool); mk[py[ok],px[ok]]=True
    mk=binary_closing(binary_dilation(mk),iterations=2); return (mk&al).sum()/((mk|al).sum()+1)
PAR={}
for name,phi0 in (('face',0),('back',180),('profile',pphi)):
    best=(1,0,0,phi0); bs=iou(name,best); rng=np.random.default_rng(1)
    for phi in np.arange(-60,61,10):
        p=(1,0,0,phi0+phi); r=iou(name,p)
        if r>bs: bs,best=r,p
    for it in range(400):
        sc=0.05 if it<200 else 0.012
        q=np.array(best)+rng.normal(0,1,4)*np.array([sc,sc,sc,sc*200]); q[0]=np.clip(q[0],0.85,1.2); r=iou(name,tuple(q))
        if r>bs: bs,best=r,tuple(q)
    PAR[name]=best; print(name,'IoU',round(bs,3),[round(float(x),3) for x in best],flush=True)
cols=np.zeros((len(V),3)); wsum=np.zeros(len(V))
for name in ('face','back','profile'):
    a,al,_=imgs[name]; px,py,dep,d=proj(name,PAR[name])
    xi=np.clip(px.astype(int),0,517); yi=np.clip(py.astype(int),0,517)
    col=a[yi,xi,:3].astype(float)
    w=np.clip(vn@d,0,None)**2
    R=700; xs=((px-259)/518*R*1.0).astype(int)+R//2; ys=((py-259)/518*R).astype(int)+R//2
    xs=xs.clip(0,R-1); ys=ys.clip(0,R-1); zb=np.full((R,R),-1e9); np.maximum.at(zb,(ys,xs),dep)
    w=w*(dep>=zb[ys,xs]-0.03)*(al[yi,xi])
    cols+=col*w[:,None]; wsum+=w
cols=np.where(wsum[:,None]>1e-6,cols/np.maximum(wsum,1e-6)[:,None],np.array([60,70,90.]))
np.savez(D+out+'.npz',V=V,f=f,cols=cols,vn=vn,H=H); print('uncolored',(wsum<=1e-6).sum(),'/',len(V))
