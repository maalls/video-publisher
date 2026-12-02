"""v8 FULL: tete orientee vecteur de marche (Malo 20:26) + despill rouge durci + verification complete.
Sorties: h12final/ (couloir), h12solo/ (magenta)."""
import json, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
import os

JJ = json.load(open('joints-s7.json'))
S = 832/1280
cor = np.array(Image.open('corridor832.png').convert('RGB')).astype(float)
os.makedirs('h12final', exist_ok=True)
os.makedirs('h12solo', exist_ok=True)

REF = np.array(Image.open('ref_profil_magenta.png').convert('RGB')).astype(float)
rd = np.abs(REF - np.array([255,0,255.])).mean(axis=2) > 40
rd[183:, :] = False
rd = ndimage.binary_erosion(ndimage.binary_closing(rd, iterations=2), iterations=1)
l_, n_ = ndimage.label(rd); sz = ndimage.sum(rd, l_, range(1, n_+1)); rd = l_ == (1+int(np.argmax(sz)))
ry, rx = np.where(rd); r0,r1,c0,c1 = ry.min(), ry.max(), rx.min(), rx.max()
Rr,Gr,Br = REF[...,0],REF[...,1],REF[...,2]
spl = (Rr > Gr+15) & (Br > Gr+15); tt = np.clip(np.minimum(Rr,Br)-Gr,0,None)
REF[...,0] = np.where(spl, Rr-tt*0.9, Rr); REF[...,2] = np.where(spl, Br-tt*0.9, Br)
REFIMG = Image.fromarray(REF.clip(0,255).astype(np.uint8)).crop((c0,r0,c1+1,r1+1))
REFMSK = Image.fromarray((ndimage.gaussian_filter(rd.astype(float),0.8)*255).astype(np.uint8)).crop((c0,r0,c1+1,r1+1))
REFW, REFH = c1-c0+1, r1-r0+1
REFNECKX = REFW*0.55
print('ref head bbox', c0,c1,r0,r1)
defauts = []
rouge_total = 0
mag_frames = []
for n in range(81):
    i = n + 1
    gen = np.array(Image.open(f'h12gen/f{i:03d}.png').convert('RGB')).astype(float)
    border = np.concatenate([gen[0].reshape(-1,3), gen[-1].reshape(-1,3), gen[:,0], gen[:,-1]])
    bgc = np.median(border, axis=0)
    dist = np.abs(gen - bgc).mean(axis=2)
    raw = dist > 40
    J = JJ[n]
    sk = np.zeros(dist.shape, bool)
    for v in J.values():
        x, y = int(v[0]*S), int(v[1]*S)
        sk[max(0,y-3):y+4, max(0,x-3):x+4] = True
    anchor = ndimage.binary_dilation(sk, iterations=15)
    m = ndimage.binary_closing(raw, iterations=2)
    lab, nl = ndimage.label(m)
    keep = np.zeros_like(m)
    for c in range(1, nl+1):
        comp = lab == c
        if (comp & anchor).any(): keep |= comp
    keep[dist < 20] = False
    keep = ndimage.binary_erosion(keep, iterations=2)
    R, G, B = gen[...,0], gen[...,1], gen[...,2]
    ring = ndimage.binary_dilation(keep, iterations=2) & ~ndimage.binary_erosion(keep, iterations=1)
    spill = (ring | keep) & (R > G + 15) & (B > G + 15)
    t = np.clip(np.minimum(R, B) - G, 0, None)
    gen[...,0] = np.where(spill, R - t*0.9, R)
    gen[...,2] = np.where(spill, B - t*0.9, B)
    R, G, B = gen[...,0], gen[...,1], gen[...,2]
    zone = ndimage.binary_dilation(keep, iterations=3) & ~ndimage.binary_erosion(keep, iterations=6)
    mb = np.maximum(G, B)
    redm = zone & (R > mb + 10)
    gen[...,0] = np.where(redm, mb + 10, R)
    rouge_total += int(redm.sum())
    # verification trous enclaves
    pts = [(J[k][0]*S, J[k][1]*S) for k in ('elL','wrL','hipL','shL')]
    pim = Image.new('L', (dist.shape[1], dist.shape[0]), 0)
    ImageDraw.Draw(pim).polygon(pts, fill=1)
    poly = ndimage.binary_dilation(np.array(pim, bool), iterations=2)
    ptsR = [(J[k][0]*S, J[k][1]*S) for k in ('elR','wrR','hipR','shR')]
    pimR = Image.new('L', (dist.shape[1], dist.shape[0]), 0)
    ImageDraw.Draw(pimR).polygon(ptsR, fill=1)
    polyR = ndimage.binary_dilation(np.array(pimR, bool), iterations=2)
    holes = ndimage.binary_fill_holes(keep) & ~keep
    labh, nh = ndimage.label(holes)
    legpoly_im = Image.new('L', (dist.shape[1], dist.shape[0]), 0)
    ImageDraw.Draw(legpoly_im).polygon([(J[k][0]*S, J[k][1]*S) for k in ('hipL','hipR','anR','anL')], fill=1)
    legpoly = ndimage.binary_dilation(np.array(legpoly_im, bool), iterations=6)
    for c in range(1, nh+1):
        h = labh == c
        if h.sum() < 20: continue
        ys, xs = np.where(h)
        if (h & poly).any(): kind='canal-bras-G'
        elif (h & polyR).any(): kind='ouverture-main-D'
        elif legpoly[int(ys.mean()), int(xs.mean())]: kind='entre-jambes'
        else: kind='DEFAUT'
        if kind == 'DEFAUT':
            defauts.append((i, int(h.sum()), int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())))
    # ---- recoloration bas des jambes + tete de profil strict ----
    LUMg = (gen[...,0]*0.3 + gen[...,1]*0.59 + gen[...,2]*0.11)
    lowy0 = int(min(J['knL'][1], J['knR'][1])*S) + 4
    lowy1 = int(max(J['anL'][1], J['anR'][1])*S) + 6
    rows = np.zeros(keep.shape, bool); rows[lowy0:lowy1, :] = True
    cy = keep & rows & ((gen[...,2] - gen[...,0]) > 14) & ((gen[...,1] - gen[...,0]) > 4) & (LUMg > 35)
    cy = ndimage.binary_dilation(cy, iterations=2) & keep & rows
    gl = np.clip(LUMg*0.75 + 4, 0, 255)
    for ch, k in enumerate((0.97, 1.0, 1.06)):
        gen[..., ch] = np.where(cy, gl*k, gen[..., ch])
    if i >= 41:
        w = min(1.0, (i-41)/5.0)
        ny = int(J['neck'][1]*S)
        hm = keep.copy(); hm[ny-1:, :] = False
        ys, xs = np.where(hm)
        if len(ys) > 50:
            gy0, gy1, gx0, gx1 = ys.min(), ys.max(), xs.min(), xs.max()
            gh = gy1 - gy0 + 1
            sc = 0.88*gh / REFH
            nw, nh_ = max(1, int(REFW*sc)), max(1, int(REFH*sc))
            rim = REFIMG.resize((nw, nh_), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.8)); rim = Image.fromarray((np.array(rim).astype(float)*0.90+6).clip(0,255).astype(np.uint8))
            ram = REFMSK.resize((nw, nh_), Image.LANCZOS)
            ra_ = np.array(ram).astype(float); fe = max(2,int(nh_*0.10)); ra_[-fe:,:] *= np.linspace(1,0,fe)[:,None]; ram = Image.fromarray(ra_.astype(np.uint8))
            # face (avant) a gauche : aligner le bord gauche du casque + bas sur le cou
            ox = int(gx0 - 0) ; oy = gy0 + int(0.19*gh)
            # centre horizontal sur le centre de la tete generee, decale vers le cou
            cx = int(J['neck'][0]*S) - int(REFNECKX*sc)
            ox = cx
            canvas = np.zeros(keep.shape + (3,)); cm = np.zeros(keep.shape)
            y2 = min(keep.shape[0], oy+nh_); x2 = min(keep.shape[1], ox+nw)
            xs0 = max(0, ox)
            canvas[oy:y2, xs0:x2] = np.array(rim)[:y2-oy, xs0-ox:x2-ox]
            cm[oy:y2, xs0:x2] = np.array(ram)[:y2-oy, xs0-ox:x2-ox]/255.0
            # efface la tete generee au-dessus du cou, puis colle
            oldhead = hm
            cmw = cm*w
            gen = gen*(1-cmw[...,None]) + canvas*cmw[...,None]
            oh2 = oldhead.copy(); oh2[ny-9:, :] = False
            keep = ((keep & ~(oh2 & (w>=1.0))) | (cm > 0.5)) if w >= 1.0 else (keep | (cm > 0.5))
    a = ndimage.gaussian_filter(keep.astype(float), sigma=0.6)[..., None]
    out = cor * (1 - a) + gen * a
    Image.fromarray(out.astype(np.uint8)).save(f'h12final/f{i:03d}.png')
    MAG = np.array([255, 0, 255], dtype=float)
    Image.fromarray((MAG * (1 - a) + gen * a).astype(np.uint8)).save(f'h12solo/f{i:03d}.png')
    # verification magenta residuel dans le composite couloir (composantes >=10 px)
    oc = out
    mag = (oc[...,0] > 200) & (oc[...,2] > 200) & (oc[...,1] < 80)
    labm, nm = ndimage.label(mag)
    big = sum(1 for c in range(1, nm+1) if (labm == c).sum() >= 10)
    if big: mag_frames.append((i, big, int(mag.sum())))
print('frames: 81')
print('DEFAUTS trous inexpliques:', len(defauts), defauts[:10])
print('frames avec magenta >=10px dans couloir:', len(mag_frames), mag_frames[:10])
print('pixels rouges despilles au total:', rouge_total)
