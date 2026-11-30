"""conte16 v3 large: 2e passe d'edition 'navet plante a ras du sol'. usage: root3.py LABEL PREV seed [seed2]"""
import json, sys, time
from pathlib import Path
sys.path.insert(0, '/home/instinct/video-publisher/scripts/tales')
import launcher as L, comfy_client as cc
prod = Path('/home/instinct/video-publisher/var/project/tales/productions/conte16-navet-geant'); T = prod / 'v3test'
c = L.load(prod); cid = c['id']
log = open(T / 'journal.txt', 'a')
def say(m):
    s = time.strftime('%H:%M:%S ') + m; print(s, flush=True); log.write(s + '\n'); log.flush()
label, prev, seeds = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3:]]
ref = '%s-v3w-root3-%s.png' % (cid, label)
cc.upload(Path(prev), ref)
txt = ('Edit Image 1. Remove the old peasant completely: nobody is in the picture, no person at all. Keep the sky, the hill, the house, the fence, the path, the rows of green lettuces on the left, the framing and the style, and keep the giant white-violet turnip with its tall crown of green leaves exactly as it is. '
       'Only change the ground around the turnip: the turnip is planted flush with the flat ground like a normal garden vegetable. The soil surface is level and continuous around it, like the cultivated garden field with rows of lettuces. '
       'Only the top third of the turnip is above the soil, the rest of the bulb is underground and not visible. No pit, no hole, no mound, no nest, no pot, no heap of earth. No text.')
for sd in seeds:
    t = time.time()
    out = cc.run_one(T / ('root3-%s-s%d.receipt.json' % (label, sd)), L.image_workflow(txt, sd, 'contes/%s/v3w-root3-%s-s%d' % (cid, label, sd), [ref]), 'root3-%s-s%d' % (label, sd), log=say)
    m = cc.first_file(out, '.png'); say('root3 %s seed %d: %d s -> %s' % (label, sd, time.time() - t, L.COMFY_OUT / m['subfolder'] / m['filename']))
