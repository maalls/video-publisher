"""stop4: marche malo-3d-01 (cycle bouclant) enchainee avec la prise d'arret recue (recu-21h00.fbx), raccord de phase par recherche.
usage: stop4.py <outdir> ; env SC TS_W TS_S Z0 X0 XE BLACK DUMP=json"""
import sys, os, math, json
sys.path.insert(0,'/home/instinct/video-publisher/scripts/anim3d'); sys.path.insert(0,'/home/instinct/walkcor')
import numpy as np, skel
from cam import Cam
from PIL import Image, ImageDraw
out=sys.argv[1]; os.makedirs(out+'/ov',exist_ok=True); os.makedirs(out+'/sk',exist_ok=True)
N=81; FPS=16.; SC=float(os.environ.get('SC',1.3)); TSW=float(os.environ.get('TS_W',0.6)); TSS=float(os.environ.get('TS_S',1.0))
Z0=float(os.environ.get('Z0',110)); X0=float(os.environ.get('X0',-130)); XE=float(os.environ.get('XE',-150)); NB=int(os.environ.get('NB',4))
CAM=Cam(f=1000.,vp=(1450.,490.),Hc=150.)
mw,aw=skel.load('/home/instinct/animations3d/malo-3d-01.fbx'); dw=max(c[0][-1] for d in aw.values() for c in d.values())
ms,as_=skel.load('/home/instinct/animations3d/recu-21h00.fbx'); ds=max(c[0][-1] for d in as_.values() for c in d.values())
w0=skel.evaluate(mw,aw,0.0); w1=skel.evaluate(mw,aw,dw-1e-4); STEPW=w1['Hips']-w0['Hips']
def JW(t):
    k=math.floor(t/dw); j=skel.evaluate(mw,aw,t-k*dw); off=STEPW*k
    return {n:v+off for n,v in j.items()}
def JS(t): return skel.evaluate(ms,as_,min(max(t,0),ds-1e-4))
BODY=['Hips','Spine','Neck','Head','LeftArm','RightArm','LeftForeArm','RightForeArm','LeftHand','RightHand','LeftUpLeg','RightUpLeg','LeftLeg','RightLeg','LeftFoot','RightFoot']
def rel(j): return np.array([j[n]-j['Hips'] for n in BODY])

# stop5: UNE seule demarche (malo-3d-01), ralentissement progressif puis pose d'arret en double appui -> pieds joints
R0=TSW; ND=int(os.environ.get('ND',24)); NBL=int(os.environ.get('NBL',8)); TD=ND/FPS
# phase de double appui: les deux chevilles basses, ecart max
ts=np.arange(0,dw,0.005); A=[]
for t in ts:
    j=JW(t); A.append((j['LeftFoot'][1],j['RightFoot'][1],abs(j['LeftFoot'][2]-j['RightFoot'][2])))
A=np.array(A); ymn=min(A[:,0].min(),A[:,1].min())
ok=(A[:,0]<ymn+3)&(A[:,1]<ymn+3)
cand=np.where(ok)[0]
if len(cand)==0: cand=np.argsort(np.maximum(A[:,0],A[:,1]))[:20]
tws=ts[cand[np.argmax(A[cand,2])]]
print('phase double appui tw_stop=%.3f s, ecart pieds %.1f cm, chevilles +%.1f/+%.1f cm du sol'%(tws,A[cand,2].max(),A[cand[np.argmax(A[cand,2])],0]-ymn,A[cand[np.argmax(A[cand,2])],1]-ymn))
DP=float(os.environ.get('DP',1.27))
NA=int(round((DP/R0-TD/2)*FPS)); NH=N-NA-ND-NBL
print('frames: marche %d, ralenti %d, blend %d, tenue %d'%(NA,ND,NBL,NH))
DPe=R0*(NA/FPS+TD/2); tw_start=tws-DPe
def phase(n):
    if n<NA: return tw_start+R0*n/FPS
    if n<NA+ND:
        u=(n-NA)/FPS; return tw_start+R0*(NA/FPS+u-u*u/(2*TD))
    return tws
Jd=JW(tws)
# pose debout: jambes verticales sous les hanches, genou legerement devant (IK 2 os)
def stand(Jd):
    S=dict(Jd); H=Jd['Hips']
    for side in ('Left','Right'):
        h=Jd[side+'UpLeg']; k=Jd[side+'Leg']; a=Jd[side+'Foot']
        L1=np.linalg.norm(k-h); L2=np.linalg.norm(a-k)
        ya=min(Jd['LeftFoot'][1],Jd['RightFoot'][1])
        d=h[1]-ya; d=min(d,(L1+L2)*0.995)
        at=np.array([h[0],ya,h[2]])
        x=(L1*L1-L2*L2+d*d)/(2*d); hh=math.sqrt(max(L1*L1-x*x,0))
        kn=np.array([h[0],h[1]-x,h[2]+hh])
        S[side+'Leg']=kn; S[side+'Foot']=at
    return S
Sd=stand(Jd)
frames=[]
for n in range(N):
    if n<NA+ND: j=JW(phase(n))
    else:
        m=n-(NA+ND); a=min(1.0,(m+1)/NBL); a=a*a*(3-2*a)
        j={k:Jd[k]+(Sd[k]-Jd[k])*a for k in Jd}
    frames.append(j)
hz0=frames[0]['Hips'][2]; trip0=(frames[-1]['Hips'][2]-hz0)*SC
Z0=float(os.environ.get('ZEND',386))-trip0
print('trajet %.0f cm ; Z0 calcule %.0f'%(trip0,Z0))
def pts_j(j,DWM):
    g=lambda n:j[n]; head=g('Head'); neck=g('Neck')
    fwh=DWM.copy(); lh=np.cross(np.array([0.,1.,0.]),fwh); lh/=np.linalg.norm(lh); uh=np.array([0.,1.,0.])
    fc=head+fwh*6; nose=fc+fwh*5+uh*2.5; eyeR=fc-lh*3.3+uh*3; eyeL=fc+lh*3.3+uh*3; earR=fc-fwh*3-lh*7.5+uh*3.5; earL=fc-fwh*3+lh*7.5+uh*3.5
    return {'nose':nose,'neck':neck,'shR':g('RightArm'),'shL':g('LeftArm'),'elR':g('RightForeArm'),'elL':g('LeftForeArm'),'wrR':g('RightHand'),'wrL':g('LeftHand'),
       'hipR':g('RightUpLeg'),'hipL':g('LeftUpLeg'),'knR':g('RightLeg'),'knL':g('LeftLeg'),'anR':g('RightFoot'),'anL':g('LeftFoot'),
       'eyeR':eyeR,'eyeL':eyeL,'earR':earR,'earL':earL}
trip=(frames[-1]['Hips'][2]-hz0)*SC
DWM=np.array([-(XE-X0),0.,trip]); DWM/=np.linalg.norm(DWM)
print('trajet %.0f cm ; angle marche %.2f deg'%(trip,math.degrees(math.atan2(-(XE-X0),trip))))
# vitesse hanches par segment
hz=[f['Hips'][2]*SC for f in frames]
sp=lambda a,b:(hz[b]-hz[a])*FPS/(b-a)
print('vitesse cm/s: marche f0-%d %.0f ; ralenti f%d-%d %.0f ; derniere frame ralenti %.0f'%(NA,sp(0,NA),NA,NA+ND,sp(NA,NA+ND),sp(NA+ND-4,NA+ND-1)))
allP=[pts_j(f,DWM) for f in frames]
ymin=min(min(P['anR'][1],P['anL'][1]) for P in allP)
OPL=[["neck","shR",0],["neck","shL",1],["shR","elR",2],["elR","wrR",3],["shL","elL",4],["elL","wrL",5],["neck","hipR",6],["hipR","knR",7],["knR","anR",8],["neck","hipL",9],["hipL","knL",10],["knL","anL",11],["neck","nose",12],["nose","eyeR",13],["eyeR","earR",14],["nose","eyeL",15],["eyeL","earL",16]]
LC=[[255,0,0],[255,85,0],[255,170,0],[255,255,0],[170,255,0],[85,255,0],[0,255,0],[0,255,85],[0,255,170],[0,255,255],[0,170,255],[0,85,255],[0,0,255],[85,0,255],[170,0,255],[255,0,255],[255,0,170]]
CM={'nose':0,'neck':1,'shR':2,'elR':3,'wrR':4,'shL':5,'elL':6,'wrL':7,'hipR':8,'knR':9,'anR':10,'hipL':11,'knL':12,'anL':13,'eyeR':14,'eyeL':15,'earR':16,'earL':16}
SS=2; OW,OH=1280,714; K=OW/1600.
zf=frames[-1]['Hips'][2]-hz0
def world(P,n):
    prog=(frames[n]['Hips'][2]-hz0)/zf if zf else 0
    XB=X0+(XE-X0)*prog
    return {k:np.array([XB-v[0]*SC,(v[1]-ymin)*SC,Z0+(v[2]-hz0)*SC]) for k,v in P.items()}
def draw(base,Wd):
    keys=list(Wd); xy,z=CAM.proj([Wd[k] for k in keys]); Q={k:xy[i]*K*SS for i,k in enumerate(keys)}
    s=CAM.f/z.mean()*K*SS
    im=base.resize((OW*SS,OH*SS)) if base is not None else Image.new('RGB',(OW*SS,OH*SS),(0,0,0))
    d=ImageDraw.Draw(im); w=max(3,int(4.2*s))
    for A,B,i in OPL: d.line([tuple(Q[A]),tuple(Q[B])],fill=tuple(int(c*.7) for c in LC[i]),width=w)
    r=max(3,2.6*s)
    for k,i in CM.items():
        x,y=Q[k]; d.ellipse((x-r,y-r,x+r,y+r),fill=tuple(LC[i]))
    if base is not None:
        xe=int(1254*K*SS); bb=base.resize((OW*SS,OH*SS)); im.paste(bb.crop((xe,0,OW*SS,OH*SS)),(xe,0))
    return im.resize((OW,OH),Image.LANCZOS)
B=Image.open('/home/instinct/walkcor/corridor.jpg').convert('RGB')
dump=[]
for n in range(N):
    Wd=world(allP[n],n); draw(B,Wd).save('%s/ov/f%03d.png'%(out,n)); draw(None,Wd).save('%s/sk/f%03d.png'%(out,n))
    keys=list(Wd); xy,z=CAM.proj([Wd[k] for k in keys]); dump.append({k:[float(xy[i][0]*K),float(xy[i][1]*K)] for i,k in enumerate(keys)})
json.dump(dump,open(out+'/joints.json','w'))
print('Z fin %.0f ; X fin %.0f'%(Z0+zf*SC,XE))
