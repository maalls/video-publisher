"""Rend la video OpenPose (81 images, 480x832, 16 fps) depuis un set de poses du labo /lab/skel (meme geometrie que editor.html)."""
import json, math, sys, subprocess
from PIL import Image, ImageDraw
setf, outmp4 = sys.argv[1], sys.argv[2]; N = int(__import__("os").environ.get("NF","81")); SS = 3; CYC = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0   # nombre de cycles sur les 81 images
P = json.load(open(setf))['poses']
NAMES = ["nose","neck","shR","shL","elR","elL","wrR","wrL","hipR","hipL","knR","knL","anR","anL"]
OPL = [["neck","shR",0],["neck","shL",1],["shR","elR",2],["elR","wrR",3],["shL","elL",4],["elL","wrL",5],["neck","hipR",6],["hipR","knR",7],["knR","anR",8],["neck","hipL",9],["hipL","knL",10],["knL","anL",11],["neck","nose",12],["nose","eyeR",13],["eyeR","earR",14],["nose","eyeL",15]]
import os
PROF = os.environ.get('PROF') in ('1','2')
if PROF: OPL = [x for x in OPL if x[1]!='eyeL']
PROF2 = os.environ.get('PROF')=='2'
if PROF2: OPL = [x for x in OPL if x[1] not in ('eyeL','eyeR') and x[0]!='eyeR']
LC = [[255,0,0],[255,85,0],[255,170,0],[255,255,0],[170,255,0],[85,255,0],[0,255,0],[0,255,85],[0,255,170],[0,255,255],[0,170,255],[0,85,255],[0,0,255],[85,0,255],[170,0,255],[255,0,255],[255,0,170]]
S = 2.1 * 0.752
def derived(p):
    n = p['nose']; o = dict(p); import os; EX=float(os.environ.get('EX',13)); EY=float(os.environ.get('EY',15)); EA=float(os.environ.get('EA',37)); o['eyeR'] = [n[0]-EX, n[1]-EY]; o['eyeL'] = [n[0]-11, n[1]-13]; o['earR'] = [n[0]-EA, n[1]-5]; return o
def layout(p):
    d = derived(p); hx = (d['hipR'][0]+d['hipL'][0])/2; lo = max(d['anR'][1], d['anL'][1])
    return {k: [240+(v[0]-hx)*S, 750+(v[1]-lo)*S] for k, v in d.items()}
def cr(p0,p1,p2,p3,t): return 0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t*t*t)
def sample(ph):
    i = math.floor(ph); t = ph - i; g = lambda k: P[str(((k % 8)+8) % 8 + 1)]
    return {nm: [cr(g(i-1)[nm][a], g(i)[nm][a], g(i+1)[nm][a], g(i+2)[nm][a], t) for a in (0, 1)] for nm in NAMES}
def hsl(h):
    import colorsys; r,g,b = colorsys.hls_to_rgb(h/360, .5, 1); return (int(r*255), int(g*255), int(b*255))
def dot(d, x, y, r, col): d.ellipse([ (x-r)*SS, (y-r)*SS, (x+r)*SS, (y+r)*SS ], fill=col)
def line(d, a, b, w, col):
    d.line([a[0]*SS, a[1]*SS, b[0]*SS, b[1]*SS], fill=col, width=int(w*SS)); dot(d, a[0], a[1], w/2, col); dot(d, b[0], b[1], w/2, col)
def hand(d, w, e):
    base = math.atan2(w[1]-e[1], w[0]-e[0]); L = [26,34,36,32,24]
    for f in range(5):
        a = base + (f-2)*18*math.pi/180; end = (w[0]+math.cos(a)*L[f], w[1]+math.sin(a)*L[f])
        line(d, w, end, 2, hsl(f*72)); dot(d, end[0], end[1], 2, (255,0,0))
def skel(p):
    Q = layout(p); im = Image.new('RGB', (480*SS, 832*SS), (0,0,0)); d = ImageDraw.Draw(im)
    for a, b, i in OPL: line(d, Q[a], Q[b], 9, tuple(round(v*0.6) for v in LC[i]))
    cm = {'nose':0,'neck':1,'shR':2,'elR':3,'wrR':4,'shL':5,'elL':6,'wrL':7,'hipR':8,'knR':9,'anR':10,'hipL':11,'knL':12,'anL':13,'eyeR':14,'eyeL':15,'earR':16}
    for k, i in cm.items():
        if PROF and k=='eyeL': continue
        if PROF2 and k in ('eyeR',): continue
        dot(d, Q[k][0], Q[k][1], 4, tuple(LC[i]))
    hand(d, Q['wrR'], Q['elR']); hand(d, Q['wrL'], Q['elL'])
    return im.resize((480, 832), Image.LANCZOS)
for n in range(N): skel(sample((n*8*CYC/N) % 8)).save('/downloads/fbx/vid/s%03d.png' % n)
subprocess.run(['ffmpeg','-v','error','-y','-framerate','16','-i','/downloads/fbx/vid/s%03d.png','-c:v','libx264','-crf','10','-pix_fmt','yuv420p',outmp4], check=True)
print('ok', outmp4)
