"""v7b (PREPARE, NON APPLIQUE au set complet): durcit le despill rouge.
Diagnostique v7: le despill rouge ne couvrait que le ring 2px avec seuil R>G+15 et facteur 0.85,
or les pixels rouges s'etendent de -12 (dehors) a +6 px (dedans) du contour -> 717/1111 px non couverts sur f041.
Correctif: zone = dilate(keep,3) & ~erode(keep,6) (couvre -3..+6), seuil R>max(G,B)+10,
clamp dur R:=max(G,B)+10 (pas de virage vert), facteur 1.0. Interieur du visage hors zone."""
import json, numpy as np
from PIL import Image
from scipy import ndimage
import os

JJ = json.load(open('joints.json'))
S = 832/1280
os.makedirs('v7btest', exist_ok=True)
for i in (1, 41, 81):
    gen = np.array(Image.open(f'v7gen/f{i:03d}.png').convert('RGB')).astype(float)
    border = np.concatenate([gen[0].reshape(-1,3), gen[-1].reshape(-1,3), gen[:,0], gen[:,-1]])
    bgc = np.median(border, axis=0)
    dist = np.abs(gen - bgc).mean(axis=2)
    raw = dist > 40
    J = JJ[i-1]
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
    # despill magenta inchange
    ring = ndimage.binary_dilation(keep, iterations=2) & ~ndimage.binary_erosion(keep, iterations=1)
    spill = (ring | keep) & (R > G + 15) & (B > G + 15)
    t = np.clip(np.minimum(R, B) - G, 0, None)
    gen[...,0] = np.where(spill, R - t*0.9, R)
    gen[...,2] = np.where(spill, B - t*0.9, B)
    R, G, B = gen[...,0], gen[...,1], gen[...,2]
    # v7b: despill rouge durci
    zone = ndimage.binary_dilation(keep, iterations=3) & ~ndimage.binary_erosion(keep, iterations=6)
    mb = np.maximum(G, B)
    redm = zone & (R > mb + 10)
    gen[...,0] = np.where(redm, mb + 10, R)
    n_red = int(redm.sum())
    a = ndimage.gaussian_filter(keep.astype(float), sigma=0.6)[..., None]
    MAG = np.array([255, 0, 255], dtype=float)
    out = MAG * (1 - a) + gen * a
    Image.fromarray(out.astype(np.uint8)).save(f'v7btest/f{i:03d}.png')
    # comptage residuel apres traitement
    R2 = gen[...,0]
    resid = zone & (R2 > np.maximum(gen[...,1], gen[...,2]) + 10)
    print(f'f{i:03d}: {n_red} px despilles, residu rouge en zone: {int(resid.sum())}')
