"""Pipeline v7: tete symetrique + (PREPARE, NON APPLIQUE): + despill rouge independant sur la couronne de bord.
 SANS fill_holes + coupe explicite keep[dist<20]=False (tue les poches magenta pontees par le closing) + despill + erosion 2px.
 ref garde seul sur MAGENTA vif (loin de toutes les couleurs du garde) -> keying couleur fiable.
Armure grise/cyan dist>70 du magenta, donc seuil 40 sans risque. fill_holes sans danger (aucun trou n'est bg-like),
puis re-decoupe du canal bras/torse (polygone squelette elL-wrL-hipL-shL, pixels dist<12) comme v5f.
Sorties: v7final/ (couloir), v7solo/ (magenta vif 255,0,255)."""
import json, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
import os

JJ = json.load(open('joints.json'))
S = 832/1280
cor = np.array(Image.open('corridor832.png').convert('RGB')).astype(float)
os.makedirs('v7final', exist_ok=True)
os.makedirs('v7solo', exist_ok=True)
report=[]
for n in range(81):
    i = n + 1
    gen = np.array(Image.open(f'v7gen/f{i:03d}.png').convert('RGB')).astype(float)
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
        if (comp & anchor).any():
            keep |= comp
    keep[dist < 20] = False
    keep = ndimage.binary_erosion(keep, iterations=2)
    # despill: couronne de bord = pixels proches du contour
    ring = ndimage.binary_dilation(keep, iterations=2) & ~ndimage.binary_erosion(keep, iterations=1)
    R, G, B = gen[...,0], gen[...,1], gen[...,2]
    spill = (ring | keep) & (R > G + 15) & (B > G + 15)
    t = np.minimum(R, B) - G
    t = np.clip(t, 0, None)
    gen[...,0] = np.where(spill, R - t*0.9, R)
    gen[...,2] = np.where(spill, B - t*0.9, B)
    # despill rouge (liseres R>>G,B sur les bords, ex. talon/jambe gauche f041/f081):
    # couronne seulement pour ne pas toucher la peau du visage (interieur)
    spillr = ring & (R > G + 15) & (B <= G + 15)
    tr = np.clip(R - G, 0, None)
    gen[...,0] = np.where(spillr, R - tr*0.85, R)
    # verification: composantes fond enclavees
    pts = [(J[k][0]*S, J[k][1]*S) for k in ('elL','wrL','hipL','shL')]
    pim = Image.new('L', (dist.shape[1], dist.shape[0]), 0)
    ImageDraw.Draw(pim).polygon(pts, fill=1)
    poly = ndimage.binary_dilation(np.array(pim, bool), iterations=2)
    holes = ndimage.binary_fill_holes(keep) & ~keep
    labh, nh = ndimage.label(holes)
    legpoly_im = Image.new('L', (dist.shape[1], dist.shape[0]), 0)
    ImageDraw.Draw(legpoly_im).polygon([(J[k][0]*S, J[k][1]*S) for k in ('hipL','hipR','anR','anL')], fill=1)
    legpoly = ndimage.binary_dilation(np.array(legpoly_im, bool), iterations=6)
    defects=[]
    for c in range(1, nh+1):
        h = labh == c
        if h.sum() < 20: continue
        ys, xs = np.where(h)
        if (h & poly).any(): kind='canal-bras'
        elif legpoly[int(ys.mean()), int(xs.mean())]: kind='entre-jambes'
        else: kind='DEFAUT'
        defects.append((kind, int(h.sum()), int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())))
    report.append((i, defects))
    a = ndimage.gaussian_filter(keep.astype(float), sigma=0.6)[..., None]
    out = cor * (1 - a) + gen * a
    Image.fromarray(out.astype(np.uint8)).save(f'v7final/f{i:03d}.png')
    MAG = np.array([255, 0, 255], dtype=float)
    Image.fromarray((MAG * (1 - a) + gen * a).astype(np.uint8)).save(f'v7solo/f{i:03d}.png')
for i, ds in report:
    for d in ds: print('f%03d'%i, d)
print('done')
