"""Essai conte16 v3 large: edition 'enterrer le navet' sur p07 large. usage: bury.py PREV seed [seed2]"""
import json, sys, time
from pathlib import Path
sys.path.insert(0, '/home/instinct/video-publisher/scripts/tales')
import launcher as L, comfy_client as cc
prod = Path('/home/instinct/video-publisher/var/project/tales/productions/conte16-navet-geant'); T = prod / 'v3test'
c = L.load(prod); cid = c['id']
log = open(T / 'journal.txt', 'a')
def say(m):
    s = time.strftime('%H:%M:%S ') + m; print(s, flush=True); log.write(s + '\n'); log.flush()
prev, seeds = sys.argv[1], [int(x) for x in sys.argv[2:]]
cc.upload(Path(prev), '%s-v3w-bury-prev.png' % cid)
txt = ('Edit Image 1. Keep EVERYTHING exactly unchanged: the old peasant in the red tunic with his hands on the leaves, his pose, the leaves and stems, the house on the hill, the fence, the path, the framing, the style. '
       'Only change the soil around the giant turnip: bury the turnip deep in the ground so that the earth covers the whole lower part of the white-violet bulb. Only the upper part of the bulb (white with violet) emerges from flat level soil, '
       'the rest of the bulb is hidden underground. No hole, no pit, no heap of dug earth around it, just flat soil touching the bulb. No other person. No text.')
for sd in seeds:
    t = time.time()
    out = cc.run_one(T / ('bury-s%d.receipt.json' % sd), L.image_workflow(txt, sd, 'contes/%s/v3w-bury-s%d' % (cid, sd), ['%s-v3w-bury-prev.png' % cid]), 'bury-s%d' % sd, log=say)
    m = cc.first_file(out, '.png'); say('bury seed %d: %d s -> %s' % (sd, time.time() - t, L.COMFY_OUT / m['subfolder'] / m['filename']))
