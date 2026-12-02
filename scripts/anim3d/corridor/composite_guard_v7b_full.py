"""v7b FULL: applique le despill rouge durci aux 81 frames + verification complete (trous, magenta, rouge).
Sorties: v7bfinal/ (couloir), v7bsolo/ (magenta)."""
import json, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
import os

JJ = json.load(open('joints.json'))
S = 832/1280
cor = np.array(Image.open('corridor832.png').convert('RGB')).astype(float)
os.makedirs('v7bfinal', exist_ok=True)
os.makedirs('v7bsolo', exist_ok=True)
defauts = []
rouge_total = 0
mag_frames = []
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
    a = ndimage.gaussian_filter(keep.astype(float), sigma=0.6)[..., None]
    out = cor * (1 - a) + gen * a
    Image.fromarray(out.astype(np.uint8)).save(f'v7bfinal/f{i:03d}.png')
    MAG = np.array([255, 0, 255], dtype=float)
    Image.fromarray((MAG * (1 - a) + gen * a).astype(np.uint8)).save(f'v7bsolo/f{i:03d}.png')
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
