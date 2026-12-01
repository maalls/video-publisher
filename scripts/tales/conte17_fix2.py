#!/usr/bin/env python3
"""2e passe : p08 jarre encore un visage, p18 visages sur les dunes."""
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
def ref(k):
    return '%s-%s-reference.png' % (cid, k)
def run(name, text, seed, refs):
    t = time.time()
    out = cc.run_one(prod / ('%s-r2.receipt.json' % name), L.image_workflow(text, seed, 'contes/%s/%s-r2' % (cid, name), refs), name + '-r2', log=say)
    m = cc.first_file(out, '.png')
    say('%s r2: %d s -> %s' % (name, time.time() - t, L.COMFY_OUT / m['subfolder'] / m['filename']))

p = next(x for x in c['plans'] if x['name'] == 'p08')
text = (L.ref_text(c, 'jarre') + c['style'] + ' ' + p['image'] +
        ' The jar is a plain inanimate copper pot: smooth engraved geometric patterns only, absolutely no face, no eyes, '
        'no mouth, no smile, no cheeks anywhere on its body or lid. Do not anthropomorphize the jar.')
run('p08', text, c['image_seed_base'] + 608, [ref('jarre')])

p = next(x for x in c['plans'] if x['name'] == 'p18')
text = (L.ref_text(c, 'lac') + c['style'] + ' ' + p['image'] +
        ' The dunes and mountains are inanimate landscape only: smooth rock and sand, absolutely no faces, no eyes, '
        'no smiles, no doodles drawn on them. No decorative frame or border around the picture.')
run('p18', text, c['image_seed_base'] + 618, [ref('lac')])
say('PASS2 DONE')
