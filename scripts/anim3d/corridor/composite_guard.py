"""Recolle le couloir d'origine derriere le garde genere par Wan Animate.
Masque = corps-capsule construit sur les joints 3D (joints.json, dump_joints.py)
+ zones fortement differentes touchees par le corps (arme, reflet). Entrees:
joints.json + corridor832.png + v2gen/f%03d.png (frames Wan) -> v2final/f%03d.png.
Puis: ffmpeg -framerate 16 -i v2final/f%03d.png -c:v libx264 -crf 18 -pix_fmt yuv420p out.mp4"""
import json, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
import os

JJ = json.load(open('joints.json'))
S = 832/1280
cor = np.array(Image.open('corridor832.png').convert('RGB')).astype(float)
os.makedirs('v2final', exist_ok=True)

def body_mask(n):
    Q = {k: (v[0]*S, v[1]*S) for k, v in JJ[n].items()}
    h = abs(max(JJ[n]['anL'][1], JJ[n]['anR'][1]) - JJ[n]['nose'][1]) * S + 1e-6
    im = Image.new('L', (832, 464), 0)
    d = ImageDraw.Draw(im)
    def line(a, b, w): d.line([Q[a], Q[b]], fill=255, width=max(4, int(w)))
    d.polygon([Q['shL'], Q['shR'], Q['hipR'], Q['hipL']], fill=255)
    line('neck','shL', .10*h); line('neck','shR', .10*h)
    line('shL','elL', .10*h); line('elL','wrL', .09*h)
    line('shR','elR', .10*h); line('elR','wrR', .09*h)
    line('hipL','knL', .13*h); line('knL','anL', .11*h)
    line('hipR','knR', .13*h); line('knR','anR', .11*h)
    line('neck','nose', .12*h)
    nx, ny = Q['nose']; cx, cy = Q['neck']; r = .10*h
    d.ellipse((nx-r, ny-r, nx+r, ny+r), fill=255)
    d.ellipse((cx-r*.9, cy-r*.9, cx+r*.9, cy+r*.9), fill=255)
    for a in ('anL','anR'):
        x, y = Q[a]; r = .07*h
        d.ellipse((x-r*1.4, y-r*.7, x+r*1.4, y+r*.7), fill=255)
    m = np.array(im) > 0
    return ndimage.binary_dilation(m, iterations=max(2, int(.035*h/2)))

for n in range(81):
    i = n + 1
    gen = np.array(Image.open(f'v2gen/f{i:03d}.png').convert('RGB')).astype(float)
    m = body_mask(n)
    diff = np.abs(gen - cor).mean(axis=2)
    near = ndimage.binary_dilation(m, iterations=22)
    extra = (diff > 45) & near
    lab, nlab = ndimage.label(extra)
    keep_extra = np.zeros_like(extra)
    touch = ndimage.binary_dilation(m, iterations=3)
    for c in range(1, nlab+1):
        comp = lab == c
        if (comp & touch).any():
            keep_extra |= comp
    mask = ndimage.binary_fill_holes(m | keep_extra)
    a = ndimage.gaussian_filter(mask.astype(float), sigma=1.2)[..., None]
    out = cor * (1 - a) + gen * a
    Image.fromarray(out.astype(np.uint8)).save(f'v2final/f{i:03d}.png')
