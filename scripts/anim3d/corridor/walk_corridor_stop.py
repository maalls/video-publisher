"""Squelette Mixamo (marche FBX) en perspective dans un couloir. Camera calee sur le point de fuite de l'image du couloir.
usage: walk_corridor.py <fbx> <couloir.jpg> <outdir> ; env: FRAMES(81) FPS(16) Z0(cm) X0(cm) CHECK=1 pour ne sortir que les images de calage"""
import sys, os, math, time
sys.path.insert(0,'/home/instinct/video-publisher/scripts/anim3d'); sys.path.insert(0,'/home/instinct/walkcor')
import numpy as np, skel
from cam import Cam
from PIL import Image, ImageDraw
fbx, bg, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
N=int(os.environ.get('FRAMES',81)); FPS=float(os.environ.get('FPS',16)); Z0=float(os.environ.get('Z0',430)); X0=float(os.environ.get('X0',-95))
CAM=Cam(f=1000.,vp=(1450.,490.),Hc=150.)
m,a=skel.load(fbx); dur=max(c[0][-1] for d in a.values() for c in d.values())
j0=skel.evaluate(m,a,0.0); j1=skel.evaluate(m,a,dur-1e-4); STEP=(j1['Hips']-j0['Hips'])
SG=-1 if os.environ.get('REV') else 1; SC=float(os.environ.get('SC',1)); TS=float(os.environ.get('TS',1)); XE=float(os.environ.get('XE',X0))
NCYC=min((N-1)/FPS*TS/dur,1.0) if os.environ.get('HOLD') else (N-1)/FPS*TS/dur; DZTOT=STEP[2]*SC*NCYC
DWM=np.array([-SG*(XE-X0),0.,SG*DZTOT]); DWM/=np.linalg.norm(DWM)  # v8 (Malo 20:26): tete orientee selon le vecteur de marche reel, derive vers le mur gauche incluse
print('angle marche %.2f deg'%(math.degrees(math.atan2(-SG*(XE-X0),SG*DZTOT)))); 
def joints(t):
    k=math.floor(t/dur); j=skel.evaluate(m,a,t-k*dur); off=STEP*k
    return {n:v+off for n,v in j.items()}
def pts(t):
    j=joints(t); g=lambda n:j[n]
    head=g('Head'); neck=g('Neck'); u=head-neck; u/=np.linalg.norm(u)
    l=g('LeftArm')-g('RightArm'); l/=np.linalg.norm(l); fw=np.cross(l,u); fw/=np.linalg.norm(fw)
    fwh=DWM.copy()  # v8: vecteur de marche (constante: derive lineaire + marche droite FBX)
    lh=np.cross(np.array([0.,1.,0.]),fwh); lh/=np.linalg.norm(lh); uh=np.array([0.,1.,0.])  # v8: axe gauche orthogonal au vecteur de marche
    fc=head+fwh*6; nose=fc+fwh*5+uh*2.5; eyeR=fc-lh*3.3+uh*3; eyeL=fc+lh*3.3+uh*3; earR=fc-fwh*3-lh*7.5+uh*3.5; earL=fc-fwh*3+lh*7.5+uh*3.5  # v7: points de face symetriques autour de fc (Malo 20:19: tete tournait a gauche), penchee vers le bas conservee  # tete legerement penchee vers le bas (Malo: regard trop haut en v3)
    P={'nose':nose,'neck':neck,'shR':g('RightArm'),'shL':g('LeftArm'),'elR':g('RightForeArm'),'elL':g('LeftForeArm'),'wrR':g('RightHand'),'wrL':g('LeftHand'),
       'hipR':g('RightUpLeg'),'hipL':g('LeftUpLeg'),'knR':g('RightLeg'),'knL':g('LeftLeg'),'anR':g('RightFoot'),'anL':g('LeftFoot'),
       'eyeR':eyeR,'eyeL':eyeL,'earR':earR,'earL':earL}
    return P
# pied au sol: Y min sur le cycle -> 0
ymin=min(min(pts(t)['anR'][1],pts(t)['anL'][1]) for t in np.linspace(0,dur,40))
hz0=pts(0)['hipR'][2]
PROG=0.0
def world(P):  # Mixamo (X gauche, Y haut, Z devant) -> couloir (x droite, y haut, z profondeur)
    sg=-1 if os.environ.get('REV') else 1; SC=float(os.environ.get('SC',1)); XB=X0+(float(os.environ.get('XE',X0))-X0)*PROG; return {k:np.array([XB-sg*v[0]*SC, (v[1]-ymin)*SC, Z0+sg*(v[2]-j0['Hips'][2])*SC]) for k,v in P.items()}
OPL=[["neck","shR",0],["neck","shL",1],["shR","elR",2],["elR","wrR",3],["shL","elL",4],["elL","wrL",5],["neck","hipR",6],["hipR","knR",7],["knR","anR",8],["neck","hipL",9],["hipL","knL",10],["knL","anL",11],["neck","nose",12],["nose","eyeR",13],["eyeR","earR",14],["nose","eyeL",15],["eyeL","earL",16]]
LC=[[255,0,0],[255,85,0],[255,170,0],[255,255,0],[170,255,0],[85,255,0],[0,255,0],[0,255,85],[0,255,170],[0,255,255],[0,170,255],[0,85,255],[0,0,255],[85,0,255],[170,0,255],[255,0,255],[255,0,170]]
CM={'nose':0,'neck':1,'shR':2,'elR':3,'wrR':4,'shL':5,'elL':6,'wrL':7,'hipR':8,'knR':9,'anR':10,'hipL':11,'knL':12,'anL':13,'eyeR':14,'eyeL':15,'earR':16,'earL':16}
SS=2; OW,OH=1280,714; K=OW/1600.
def draw(base, P3):
    Wd=world(P3); keys=list(Wd); xy,z=CAM.proj([Wd[k] for k in keys]); Q={k:xy[i]*K*SS for i,k in enumerate(keys)}
    s=CAM.f/z.mean()*K*SS   # px par cm
    im=base.resize((OW*SS,OH*SS)) if base is not None else Image.new('RGB',(OW*SS,OH*SS),(0,0,0) if os.environ.get('BLACK') else (48,48,52))
    d=ImageDraw.Draw(im); w=max(3,int(4.2*s))
    for A,B,i in OPL:
        col=tuple(int(c*.7) for c in LC[i]); d.line([tuple(Q[A]),tuple(Q[B])],fill=col,width=w)
    r=max(3,2.6*s)
    for k,i in CM.items():
        x,y=Q[k]; d.ellipse((x-r,y-r,x+r,y+r),fill=tuple(LC[i]))
    if base is not None:  # pilier au premier plan a droite: masque (x >= 1254 px d'origine)
        xe=int(1254*K*SS); bb=base.resize((OW*SS,OH*SS)); im.paste(bb.crop((xe,0,OW*SS,OH*SS)),(xe,0))
    return im.resize((OW,OH),Image.LANCZOS)
B=Image.open(bg).convert('RGB')
if os.environ.get('CHECK'):
    for n,t in enumerate((0,dur*.37,2*dur,4*dur)):
        draw(B,pts(t)).save('%s/chk%d.png'%(out,n))
    # guides sol
    sys.exit()
if os.environ.get('REFPTS'):
    Wd=world(pts(0.0)); ks=list(Wd); xy,z=CAM.proj([Wd[k] for k in ks]); import json
    top=Wd['nose']+np.array([0,9,0]); tp,_=CAM.proj([top])
    print(json.dumps({'pts':{k:[round(float(xy[i][0]*K),1),round(float(xy[i][1]*K),1)] for i,k in enumerate(ks)},'headtop':[round(float(tp[0][0]*K),1),round(float(tp[0][1]*K),1)]})); sys.exit()
t0=time.time(); os.makedirs(out+'/ov',exist_ok=True); os.makedirs(out+'/sk',exist_ok=True)
for n in range(N):
    NM=(dur/TS*FPS) if os.environ.get('HOLD') else (N-1); PROG=min(n/NM,1.0); P=pts(min(n/FPS*float(os.environ.get('TS',1)),dur-1e-4) if os.environ.get('HOLD') else n/FPS*float(os.environ.get('TS',1))); (draw(B,P).save('%s/ov/f%03d.png'%(out,n)) if not os.environ.get('BLACK') else None); draw(None,P).save('%s/sk/f%03d.png'%(out,n))
print('frames %d en %.1fs ; cycle %.2fs ; pas par cycle %.0f cm ; trajet total %.0f cm'%(N,time.time()-t0,dur,STEP[2],STEP[2]*N/FPS/dur*float(os.environ.get('TS',1))*float(os.environ.get('SC',1))))
