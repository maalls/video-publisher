"""conte16 v3 large: 2e passe d'edition 'navet plante a ras du sol'. usage: root4.py LABEL PREV seed [seed2]"""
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
ref = '%s-v3w-root4-%s.png' % (cid, label)
cc.upload(Path(prev), ref)
txt = ('Edit Image 1. Keep EVERYTHING exactly unchanged: the three people (old peasant, grandmother, little girl) with faces, clothes and poses, the leaves, the sky, the hill, the house, the fence, the lettuces, the framing, the colors and the style. '
       'Only fix the dark patch of soil around the base of the giant turnip, which was roughly pasted: repaint it so it blends naturally with the surrounding ground, in the same hand-drawn watercolor style, with a soft irregular edge where the soil meets the grass and path. '
       'The turnip stays planted deep in the soil: only its top third (white with violet) is visible above the ground, the lower part stays hidden. No pit, no hole, no pot, no extra objects. No text.')
for sd in seeds:
    t = time.time()
    out = cc.run_one(T / ('root4-%s-s%d.receipt.json' % (label, sd)), L.image_workflow(txt, sd, 'contes/%s/v3w-root4-%s-s%d' % (cid, label, sd), [ref]), 'root4-%s-s%d' % (label, sd), log=say)
    m = cc.first_file(out, '.png'); say('root4 %s seed %d: %d s -> %s' % (label, sd, time.time() - t, L.COMFY_OUT / m['subfolder'] / m['filename']))
