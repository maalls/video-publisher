import sys, json, math; sys.path.insert(0,'/downloads/fbx')
import numpy as np, skel
from PIL import Image, ImageDraw
m,a=skel.load('/downloads/fbx/w1.fbx'); dur=max(c[0][-1] for d in a.values() for c in d.values())
SC=2.2
def pts(t):
    j=skel.evaluate(m,a,t); hp=j['Hips'].copy()
    g=lambda n:(j[n]-np.array([hp[0],0,hp[2]]))
    head=g('Head'); neck=g('Neck'); u=(head-neck); u/=np.linalg.norm(u)
    nose=head+u*7+np.array([0,0,11])
    P={'nose':nose,'neck':neck,'shR':g('RightArm'),'shL':g('LeftArm'),'elR':g('RightForeArm'),'elL':g('LeftForeArm'),'wrR':g('RightHand'),'wrL':g('LeftHand'),
       'hipR':g('RightUpLeg'),'hipL':g('LeftUpLeg'),'knR':g('RightLeg'),'knL':g('LeftLeg'),'anR':g('RightFoot'),'anL':g('LeftFoot')}
    return P
# phase de depart : contact pied droit devant (cheville D la plus avancee par rapport aux hanches)
ts=np.linspace(0,dur,97)[:-1]
zr=[pts(t)['anR'][2] for t in ts]; t0=ts[int(np.argmax(zr))]
def toed(P,hx0=230,ymax=455):
    lo=max(P['anR'][1],P['anL'][1])  # hauteur la plus basse = Y min; ici y haut=cm
    lo=min(P['anR'][1],P['anL'][1])
    return {k:[round(hx0+v[2]*SC,1),round(ymax-(v[1]-lo)*SC,1)] for k,v in P.items()}
poses={}
for i in range(8):
    poses[str(i+1)]=toed(pts((t0+i*dur/8)%dur))
json.dump({'poses':poses},open('points-fbx01.json','w'))
print('t0',t0,'dur',dur)
# rendu : meme geometrie que l'app
OPL=[["neck","shR",0],["neck","shL",1],["shR","elR",2],["elR","wrR",3],["shL","elL",4],["elL","wrL",5],["neck","hipR",6],["hipR","knR",7],["knR","anR",8],["neck","hipL",9],["hipL","knL",10],["knL","anL",11],["neck","nose",12],["nose","eyeR",13],["eyeR","earR",14],["nose","eyeL",15]]
LC=[[255,0,0],[255,85,0],[255,170,0],[255,255,0],[170,255,0],[85,255,0],[0,255,0],[0,255,85],[0,255,170],[0,255,255],[0,170,255],[0,85,255],[0,0,255],[85,0,255],[170,0,255],[255,0,255],[255,0,170]]
CM={'nose':0,'neck':1,'shR':2,'elR':3,'wrR':4,'shL':5,'elL':6,'wrL':7,'hipR':8,'knR':9,'anR':10,'hipL':11,'knL':12,'anL':13,'eyeR':14,'eyeL':15,'earR':16}
S=2.1*0.752
def draw(p):
    n=p['nose']; d=dict(p); d['eyeR']=[n[0]-13,n[1]-15]; d['eyeL']=[n[0]-11,n[1]-13]; d['earR']=[n[0]-37,n[1]-5]
    hx=(d['hipR'][0]+d['hipL'][0])/2; lo=max(d['anR'][1],d['anL'][1])
    Q={k:(240+(v[0]-hx)*S,750+(v[1]-lo)*S) for k,v in d.items()}
    im=Image.new('RGB',(480,832)); dr=ImageDraw.Draw(im)
    for A,B,i in OPL: dr.line([Q[A],Q[B]],fill=tuple(int(c*.6) for c in LC[i]),width=9)
    for k,i in CM.items():
        x,y=Q[k]; dr.ellipse((x-4,y-4,x+4,y+4),fill=tuple(LC[i] if i<17 else (255,0,85)))
    return im
def sheet(P,out):
    W=Image.new('RGB',(8*240,416))
    for i in range(8): W.paste(draw(P[str(i+1)]).resize((240,416)),(i*240,0))
    W.save(out)
sheet(poses,'fbx01-8poses.png')
old=json.load(open('/downloads/fbx/old-points.json'))['poses'] if False else None
