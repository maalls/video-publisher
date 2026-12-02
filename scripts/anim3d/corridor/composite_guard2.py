"""Recollage couloir d'origine, v2: masque resserre au plus pres du corps (Malo 02/12).
Corps-capsule depuis joints.json (tete horizontale), extras diff>40 dans une bande de 8 px,
trous remplis, bord adouci 0.8."""
import json, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
import os, sys

SRC = sys.argv[1] if len(sys.argv) > 1 else 'v3gen'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'v3final'
JJ = json.load(open('joints.json'))
S = 832/1280
cor = np.array(Image.open('corridor832.png').convert('RGB')).astype(float)
os.makedirs(OUT, exist_ok=True)

def body_mask(n):
    Q = {k: (v[0]*S, v[1]*S) for k, v in JJ[n].items()}
    h = abs(max(JJ[n]['anL'][1], JJ[n]['anR'][1]) - JJ[n]['nose'][1]) * S + 1e-6
    im = Image.new('L', (832, 464), 0)
    d = ImageDraw.Draw(im)
    def line(a, b, w): d.line([Q[a], Q[b]], fill=255, width=max(3, int(w)))
    d.polygon([Q['shL'], Q['shR'], Q['hipR'], Q['hipL']], fill=255)
    line('neck','shL', .07*h); line('neck','shR', .07*h)
    line('shL','elL', .07*h); line('elL','wrL', .065*h)
    line('shR','elR', .07*h); line('elR','wrR', .065*h)
    line('hipL','knL', .10*h); line('knL','anL', .085*h)
    line('hipR','knR', .10*h); line('knR','anR', .085*h)
    line('neck','nose', .09*h)
    nx, ny = Q['nose']; cx, cy = Q['neck']; r = .085*h
    d.ellipse((nx-r, ny-r, nx+r, ny+r), fill=255)
    d.ellipse((cx-r*.8, cy-r*.8, cx+r*.8, cy+r*.8), fill=255)
    for a in ('anL','anR'):
        x, y = Q[a]; r = .06*h
        d.ellipse((x-r*1.3, y-r*.6, x+r*1.3, y+r*.6), fill=255)
    m = np.array(im) > 0
    return ndimage.binary_dilation(m, iterations=max(2, int(.02*h/2)))

for n in range(81):
    i = n + 1
    gen = np.array(Image.open(f'{SRC}/f{i:03d}.png').convert('RGB')).astype(float)
    m = body_mask(n)
    diff = np.abs(gen - cor).mean(axis=2)
    near = ndimage.binary_dilation(m, iterations=8)
    extra = (diff > 40) & near
    lab, nlab = ndimage.label(extra)
    keep_extra = np.zeros_like(extra)
    touch = ndimage.binary_dilation(m, iterations=2)
    for c in range(1, nlab+1):
        comp = lab == c
        if (comp & touch).any():
            keep_extra |= comp
    mask = ndimage.binary_fill_holes(m | keep_extra)
    a = ndimage.gaussian_filter(mask.astype(float), sigma=0.8)[..., None]
    out = cor * (1 - a) + gen * a
    Image.fromarray(out.astype(np.uint8)).save(f'{OUT}/f{i:03d}.png')
print('composite', SRC, '->', OUT, 'ok')
