# Champ vide : retire personnages + navet de p09 (Qwen Edit, 1 reference)
import sys, time
from pathlib import Path
sys.path.insert(0, '/home/instinct/video-publisher/scripts/tales')
import launcher as L, comfy_client as cc
prod = Path('/home/instinct/video-publisher/var/project/tales/productions/conte16-navet-geant'); T = prod / 'v3test'; cid = 'conte16-navet-geant'
prev = sys.argv[1]; seeds = [int(x) for x in sys.argv[2:]]
ref = '%s-v3w-empty.png' % cid; cc.upload(Path(prev), ref)
txt = ('Edit Image 1. Remove the three people (old man, grandmother, girl) AND the giant turnip with all its leaves and stems. '
       'Fill the space with the empty cultivated field: continue the rows of green lettuces on flat brown garden soil to the left edge, the grass and the path on the right. '
       'Keep EVERYTHING else exactly unchanged: the sky, the hill, the little house, the fence, the framing, the colors and the hand-drawn watercolor style. Flat ground, no mound, no hole. No people, no turnip, no text.')
def say(m): print(time.strftime('%H:%M:%S'), m, flush=True)
for sd in seeds:
    t = time.time()
    cc.run_one(T / ('empty-s%d.receipt.json' % sd), L.image_workflow(txt, sd, 'contes/%s/v3w-empty-s%d' % (cid, sd), [ref]), 'empty-s%d' % sd, log=say)
    say('empty s%d fini %.0fs' % (sd, time.time() - t))
