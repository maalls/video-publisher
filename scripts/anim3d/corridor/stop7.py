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
mw,aw=skel.load(os.environ.get('WALKF','/home/instinct/animations3d/malo-3d-01.fbx')); dw=max(c[0][-1] for d in aw.values() for c in d.values())
ms,as_=skel.load('/home/instinct/animations3d/recu-21h00.fbx'); ds=max(c[0][-1] for d in as_.values() for c in d.values())
w0=skel.evaluate(mw,aw,0.0); w1=skel.evaluate(mw,aw,dw-1e-4); STEPW=w1['Hips']-w0['Hips']
def JW(t):
    k=math.floor(t/dw); j=skel.evaluate(mw,aw,t-k*dw); off=STEPW*k
    return {n:v+off for n,v in j.items()}
def JS(t): return skel.evaluate(ms,as_,min(max(t,0),ds-1e-4))
BODY=['Hips','Spine','Neck','Head','LeftArm','RightArm','LeftForeArm','RightForeArm','LeftHand','RightHand','LeftUpLeg','RightUpLeg','LeftLeg','RightLeg','LeftFoot','RightFoot']
def rel(j): return np.array([j[n]-j['Hips'] for n in BODY])
# raccord de phase: pose + 2 frames suivantes
dtw=TSW/FPS; dts=TSS/FPS
best=(1e9,0)
for tw in np.arange(0,dw,0.005):
    c=sum(np.linalg.norm(rel(JW((tw+k*dtw)%dw))-rel(JS(k*dts)),axis=1).sum() for k in (0,2,4))
    if c<best[0]: best=(c,tw)
twsw=best[1]; print('phase marche de raccord tw=%.3f s, cout %.1f cm (somme 16 os x 3 poses)'%(twsw,best[0]),flush=True)
# nombre de frames: marche nW avant raccord + arret (ds/dts) + tenue
nS=int(ds/dts); nW=int(os.environ.get('NW',N-nS))
print('frames marche',nW,'arret',nS,'tenue',N-nW-nS)
# phase de depart pour que la marche arrive a twsw au frame nW
tw_start=twsw-nW*dtw
frames=[]
Hsw=JW(tw_start+nW*dtw)['Hips']  # hanche marche au raccord
S0h=JS(0)['Hips']
for n in range(N):
    if n<nW: j=JW(tw_start+n*dtw)
    else:
        m=n-nW; js=JS(m*dts); h=js['Hips']-S0h+Hsw
        j={k:v-js['Hips']+h for k,v in js.items()}
        if m<NB:  # fondu sur NB frames: marche prolongee -> arret
            jw=JW(tw_start+n*dtw); a=(m+1)/(NB+1)
            hw=jw['Hips']
            hh=(1-a)*hw+a*h
            j={k:(1-a)*(jw[k]-hw)+a*(j[k]-h)+hh for k in j}
    frames.append(j)

# stop6: jambes ecartees a l'arret (largeur d'epaules), rampe f%d->f%d
SPR=float(os.environ.get('SPREAD',6.0)); R0=int(os.environ.get('R0',37)); R1=int(os.environ.get('R1',46))
def spread(j,a):
    j=dict(j); mx=(j['LeftUpLeg'][0]+j['RightUpLeg'][0])/2
    for side in ('Left','Right'):
        h=j[side+'UpLeg']; k=j[side+'Leg']; f=j[side+'Foot']
        sg=1.0 if h[0]>mx else -1.0
        L1=np.linalg.norm(k-h); L2=np.linalg.norm(f-k)
        ft=f+np.array([sg*SPR*a,0,0])
        d=np.linalg.norm(ft-h); d=min(d,(L1+L2)*0.995); u=(ft-h)/np.linalg.norm(ft-h)
        x=(L1*L1-L2*L2+d*d)/(2*d); hh=math.sqrt(max(L1*L1-x*x,0))
        mid=(h+f)/2; pole=k-mid; pole=pole-u*np.dot(pole,u)
        if np.linalg.norm(pole)<1e-6: pole=np.array([0,0,1.])
        pole/=np.linalg.norm(pole)
        j[side+'Leg']=h+u*x+pole*hh; j[side+'Foot']=h+u*d
    return j
for n in range(R0,N):
    a=min(1.0,(n-R0+1)/max(R1-R0,1)); a=a*a*(3-2*a)
    frames[n]=spread(frames[n],a)
fl=frames[-1]; print('ecart chevilles f081: %.1f cm (x SC %.1f cm) ; largeur epaules %.1f cm'%(abs(fl['LeftFoot'][0]-fl['RightFoot'][0]),abs(fl['LeftFoot'][0]-fl['RightFoot'][0])*SC,abs(fl['LeftArm'][0]-fl['RightArm'][0])))
f0=frames[R0-1]; print('avant: ecart chevilles %.1f cm'%abs(f0['LeftFoot'][0]-f0['RightFoot'][0]))

# stop7: virage pendant le ralentissement : cap psi 0->90 deg (vers la porte, mur gauche = +X Mixamo), trajectoire integree
PSI=math.radians(float(os.environ.get('PSI',90))); P0=int(os.environ.get('P0',24)); P1=int(os.environ.get('P1',50))
def rotv(v,th): return np.array([v[0]*math.cos(th)+v[2]*math.sin(th),v[1],-v[0]*math.sin(th)+v[2]*math.cos(th)])
PSIs=[]; newf=[]; Pcur=np.zeros(3)
for n in range(N):
    a=0.0 if n<P0 else min(1.0,(n-P0+1)/max(P1-P0,1)); a=a*a*(3-2*a); psi=PSI*a; PSIs.append(psi)
    j=frames[n]; h=j['Hips']
    if n>0:
        dh=h-frames[n-1]['Hips']; dh[1]=0
        Pcur=Pcur+rotv(dh,psi)
    nj={k:rotv(v-h,psi)+np.array([Pcur[0],h[1],Pcur[2]]) if True else v for k,v in j.items()}
    # y: v-h a y relatif ; on remet y absolu
    for k,v in j.items(): nj[k][1]=v[1]
    newf.append(nj)
frames=newf
x_end=frames[-1]['Hips'][0]-frames[0]['Hips'][0]; z_end=frames[-1]['Hips'][2]-frames[0]['Hips'][2]
ZD=float(os.environ.get('ZDOOR',486)); XS=float(os.environ.get('XSTOP',-135))
X0=XS+x_end*SC; Z0=ZD-z_end*SC; XE=X0
print('virage %.0f deg de f%d a f%d ; depart X0=%.0f Z0=%.0f ; deplacement x=%.0f z=%.0f cm'%(math.degrees(PSI),P0+1,P1+1,X0,Z0,x_end*SC,z_end*SC))
THs=PSIs
# repere: z hanche frame 0 -> Z0
hz0=frames[0]['Hips'][2]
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
print('vitesse cm/s: marche f0-%d %.0f ; raccord ->arret ; arret derniere frame mouvement %.0f'%(nW,sp(0,max(nW,1)),sp(max(nW+nS-6,0),nW+nS-1)))
def rotD(D,th): return np.array([D[0]*math.cos(th)+D[2]*math.sin(th),0.,-D[0]*math.sin(th)+D[2]*math.cos(th)])
DWM=np.array([0.,0.,1.])
allP=[pts_j(f,rotD(DWM,THs[n])) for n,f in enumerate(frames)]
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
