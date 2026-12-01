#!/usr/bin/env python3
"""Reparations pre-review conte17 : jarre sans visage (+ plans jarre), p09 sans personnage en trop,
p17 genie fumeux (pas de clone humain), p18 dunes sans visage."""
import json, sys, time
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

NOFACE_JAR = ' The jar is an inanimate object: absolutely no face, no eyes, no smile on it.'
def ids(k):
    return next(x for x in c['references'] if x['key'] == k)['identity']
def ref(k):
    return '%s-%s-reference.png' % (cid, k)

def run(name, text, seed, refs):
    t = time.time()
    out = cc.run_one(prod / ('%s-r1.receipt.json' % name), L.image_workflow(text, seed, 'contes/%s/%s-r1' % (cid, name), refs), name + '-r1', log=say)
    m = cc.first_file(out, '.png')
    say('%s: %d s -> %s' % (name, time.time() - t, L.COMFY_OUT / m['subfolder'] / m['filename']))

# 1) nouvelle reference jarre, sans visage
jar_prompt = ('Object portrait of a small antique copper jar with a rounded belly, ornate engravings and a stopped lid sealed '
              'with red wax stamped with an eight-pointed star seal, standing alone on pale sand, warm light, storybook style. '
              'The jar is an inanimate object: absolutely no face, no eyes, no mouth, no smile anywhere on it. No text.')
t = time.time()
out = cc.run_one(prod / 'ref-jarre-b.receipt.json', L.image_workflow(c['style'] + ' ' + jar_prompt, 20261733, 'contes/%s/ref-jarre-b' % cid), 'ref-jarre-b', log=say)
m = cc.first_file(out, '.png')
say('ref-jarre-b: %d s' % (time.time() - t))
cc.upload(L.COMFY_OUT / m['subfolder'] / m['filename'], ref('jarre'))

# 2) plans utilisant la jarre
JAR_PLANS = ['p01', 'p06', 'p08', 'p12', 'p14', 'p15', 'p16']
for i, p in enumerate(c['plans']):
    if p['name'] not in JAR_PLANS:
        continue
    keys = p.get('refs') or [p['ref']]
    if len(keys) == 1:
        text = L.ref_text(c, keys[0]) + c['style'] + ' ' + p['image']
    else:
        idtxt = ' '.join('Image %d is %s' % (n, ids(k)) for n, k in enumerate(keys, 1))
        text = ('Use the reference images as the fixed visual identity and illustration style of the characters. %s '
                'Keep their exact design, colors and proportions. ' % idtxt) + c['style'] + ' ' + p['image']
    run(p['name'], text + NOFACE_JAR, c['image_seed_base'] + 500 + i, ['%s-%s-reference.png' % (cid, k) for k in keys])

# 3) p09 : genie + pecheur, SANS le personnage en trop
p = next(x for x in c['plans'] if x['name'] == 'p09')
idtxt = 'Image 1 is %s Image 2 is %s' % (ids('pecheur'), ids('genie'))
text = ('Use the reference images as the fixed visual identity and illustration style of the characters. %s '
        'Keep their exact design, colors and proportions. ' % idtxt) + c['style'] + ' ' + p['image'] + \
       ' There are EXACTLY two figures in the whole picture: the old fisherman and the genie. No child, no second man, no other person, nobody else on the beach.'
run('p09', text, c['image_seed_base'] + 509, [ref('pecheur'), ref('genie')])

# 4) p17 : le genie reste une silhouette de fumee, pas un clone humain
p = next(x for x in c['plans'] if x['name'] == 'p17')
text = ('Use the reference images as the fixed visual identity and illustration style of the characters. %s '
        'Keep their exact design, colors and proportions. ' % idtxt) + c['style'] + ' ' + p['image'] + \
       ' The genie is NOT a human and NOT an old man: he stays a supernatural figure made of dark swirling smoke with glowing ember-orange eyes and bronze armbands, calm now. Do not draw him as a second fisherman. No boat, no ship, no object in the dunes.'
run('p17', text, c['image_seed_base'] + 517, [ref('pecheur'), ref('genie')])

# 5) p18 : dunes sans visage
p = next(x for x in c['plans'] if x['name'] == 'p18')
text = L.ref_text(c, 'lac') + c['style'] + ' ' + p['image'] + ' The dunes and mountains are inanimate landscape: no faces, no eyes, no smiles anywhere. No decorative frame or border around the picture.'
run('p18', text, c['image_seed_base'] + 518, [ref('lac')])

say('REPAIRS DONE')
