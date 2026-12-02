import sys, os, math, json
sys.path.insert(0,'/home/instinct/video-publisher/scripts/anim3d'); sys.path.insert(0,'/home/instinct/walkcor')
import numpy as np, skel
from cam import Cam
fbx = sys.argv[1]
N=int(os.environ.get('FRAMES',81)); FPS=float(os.environ.get('FPS',16)); Z0=float(os.environ.get('Z0',430)); X0=float(os.environ.get('X0',-95))
CAM=Cam(f=1000.,vp=(1450.,490.),Hc=150.)
m,a=skel.load(fbx); dur=max(c[0][-1] for d in a.values() for c in d.values())
j0=skel.evaluate(m,a,0.0); j1=skel.evaluate(m,a,dur-1e-4); STEP=(j1['Hips']-j0['Hips'])
SG=-1 if os.environ.get('REV') else 1; SC=float(os.environ.get('SC',1)); TS=float(os.environ.get('TS',1)); XE=float(os.environ.get('XE',X0))
NCYC=min((N-1)/FPS*TS/dur,1.0) if os.environ.get('HOLD') else (N-1)/FPS*TS/dur; DZTOT=STEP[2]*SC*NCYC
DWM=np.array([-SG*(XE-X0),0.,SG*DZTOT]); DWM/=np.linalg.norm(DWM)  # v8 (Malo 20:26): tete orientee selon le vecteur de marche reel, derive vers le mur gauche incluse
print('angle marche %.2f deg'%(math.degrees(math.atan2(-SG*(XE-X0),SG*DZTOT))))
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
    return {'nose':nose,'neck':neck,'shR':g('RightArm'),'shL':g('LeftArm'),'elR':g('RightForeArm'),'elL':g('LeftForeArm'),'wrR':g('RightHand'),'wrL':g('LeftHand'),
       'hipR':g('RightUpLeg'),'hipL':g('LeftUpLeg'),'knR':g('RightLeg'),'knL':g('LeftLeg'),'anR':g('RightFoot'),'anL':g('LeftFoot'),
       'eyeR':eyeR,'eyeL':eyeL,'earR':earR,'earL':earL}
ymin=min(min(pts(t)['anR'][1],pts(t)['anL'][1]) for t in np.linspace(0,dur,40))
PROG=0.0
def world(P):
    sg=-1 if os.environ.get('REV') else 1; SC=float(os.environ.get('SC',1)); XB=X0+(float(os.environ.get('XE',X0))-X0)*PROG
    return {k:np.array([XB-sg*v[0]*SC, (v[1]-ymin)*SC, Z0+sg*(v[2]-j0['Hips'][2])*SC]) for k,v in P.items()}
OW,OH=1280,714; K=OW/1600.
out=[]
for n in range(N):
    NM=(dur/TS*FPS) if os.environ.get('HOLD') else (N-1); PROG=min(n/NM,1.0); P=pts(min(n/FPS*float(os.environ.get('TS',1)),dur-1e-4) if os.environ.get('HOLD') else n/FPS*float(os.environ.get('TS',1)))
    Wd=world(P); keys=list(Wd); xy,z=CAM.proj([Wd[k] for k in keys])
    Q={k:[float(xy[i][0]*K), float(xy[i][1]*K)] for i,k in enumerate(keys)}
    out.append(Q)
json.dump(out, open(sys.argv[2],'w'))
print('dumped', len(out), 'frames')
