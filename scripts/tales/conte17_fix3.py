#!/usr/bin/env python3
"""3e passe : nouvelle reference lac sans visages ni cadre, puis p18."""
import sys, time
from pathlib import Path
sys.path.insert(0, '/home/instinct/video-publisher/scripts/tales')
sys.path.insert(0, '/home/instinct/video-publisher/src')
import importlib.util
spec = importlib.util.spec_from_file_location('L', '/home/instinct/video-publisher/scripts/tales/launcher.py')
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)
import comfy_client as cc

prod = Path('/home/instinct/video-publisher/var/project/tales/productions/conte17-pecheur-genie')
c = L.load(prod)
cid = c['id']
log = open(prod / 'journal-repairs.txt', 'a')
def say(m):
    s = time.strftime('%H:%M:%S ') + m
    print(s, flush=True); log.write(s + '\n'); log.flush()

lac_prompt = ('Landscape of a hidden mountain lake among golden sand dunes, turquoise water with many fish of four colors '
              '(red, blue, yellow, white) visible under the surface, sparkling light, storybook style. '
              'The dunes and mountains are inanimate landscape only: smooth rock and sand, absolutely no faces, no eyes, '
              'no smiles drawn on them. Full-bleed picture, no decorative frame, no border, no doodle lines around it. No text.')
t = time.time()
out = cc.run_one(prod / 'ref-lac-b.receipt.json', L.image_workflow(c['style'] + ' ' + lac_prompt, 20261833, 'contes/%s/ref-lac-b' % cid), 'ref-lac-b', log=say)
m = cc.first_file(out, '.png')
say('ref-lac-b: %d s' % (time.time() - t))
cc.upload(L.COMFY_OUT / m['subfolder'] / m['filename'], '%s-lac-reference.png' % cid)

p = next(x for x in c['plans'] if x['name'] == 'p18')
text = (L.ref_text(c, 'lac') + c['style'] + ' ' + p['image'] +
        ' The dunes and mountains are inanimate landscape: absolutely no faces, no eyes, no smiles on them. '
        'Full-bleed picture, no frame, no border.')
t = time.time()
out = cc.run_one(prod / 'p18-r3.receipt.json', L.image_workflow(text, c['image_seed_base'] + 718, 'contes/%s/p18-r3' % cid, ['%s-lac-reference.png' % cid]), 'p18-r3', log=say)
m = cc.first_file(out, '.png')
say('p18 r3: %d s -> %s' % (time.time() - t, L.COMFY_OUT / m['subfolder'] / m['filename']))
say('PASS3 DONE')
