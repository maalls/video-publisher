"""Pipeline v5f: keying v4 (seuil 40 + fill trous) + re-decoupe du canal bras/torse par polygone squelette.
Polygone (elL, wrL, hipL, shL) par frame; les pixels fond-like (dist<12) dedans sont re-decoupes apres le fill.
Entrees: v5gen/f%03d.png, joints.json, corridor832.png. Sorties: v5final/ (couloir), v5solo/ (magenta)."""
import json, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
import os

JJ = json.load(open('joints.json'))
S = 832/1280
cor = np.array(Image.open('corridor832.png').convert('RGB')).astype(float)
os.makedirs('v5final', exist_ok=True)
os.makedirs('v5solo', exist_ok=True)
for n in range(81):
    i = n + 1
    gen = np.array(Image.open(f'v5gen/f{i:03d}.png').convert('RGB')).astype(float)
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
    keep = ndimage.binary_fill_holes(keep)
    # canal bras/torse: polygone elL-wrL-hipL-shL (coords 1280 -> 832)
    pts = [(J[k][0]*S, J[k][1]*S) for k in ('elL','wrL','hipL','shL')]
    pim = Image.new('L', (dist.shape[1], dist.shape[0]), 0)
    ImageDraw.Draw(pim).polygon(pts, fill=1)
    poly = np.array(pim, bool)
    poly = ndimage.binary_dilation(poly, iterations=2)
    keep[poly & (dist < 12)] = False
    keep = ndimage.binary_erosion(keep, iterations=1)
    a = ndimage.gaussian_filter(keep.astype(float), sigma=0.6)[..., None]
    out = cor * (1 - a) + gen * a
    Image.fromarray(out.astype(np.uint8)).save(f'v5final/f{i:03d}.png')
    MAG = np.array([255, 0, 255], dtype=float)
    Image.fromarray((MAG * (1 - a) + gen * a).astype(np.uint8)).save(f'v5solo/f{i:03d}.png')
print('done')
