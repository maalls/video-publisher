# Champ vide : retire personnages + navet de p09 (Qwen Edit, 1 reference)
import sys, time
from pathlib import Path
sys.path.insert(0, '/home/instinct/video-publisher/scripts/tales')
import launcher as L, comfy_client as cc
prod = Path('/home/instinct/video-publisher/var/project/tales/productions/conte16-navet-geant'); T = prod / 'v3test'; cid = 'conte16-navet-geant'
prev = sys.argv[1]; seeds = [int(x) for x in sys.argv[2:]]
ref = '%s-v3w-soil.png' % cid; cc.upload(Path(prev), ref)
txt = ('Edit Image 1. Replace the whole lettuce patch with plain flat plowed brown soil: a wide strip of bare tilled earth running across the full width of the picture, from the left edge to the right edge, in front of the fence, seen from the side at eye level. '
       'No lettuces, no plants, no vegetables, no rows in perspective, no mound, no hole, no stones. The soil is flat and level with only fine horizontal furrows. '
       'Keep EVERYTHING else exactly unchanged: the sky, the hill, the little house, the fence, the colors and the hand-drawn watercolor style. No people, no text.')
def say(m): print(time.strftime('%H:%M:%S'), m, flush=True)
for sd in seeds:
    t = time.time()
    cc.run_one(T / ('soil-s%d.receipt.json' % sd), L.image_workflow(txt, sd, 'contes/%s/v3w-soil-s%d' % (cid, sd), [ref]), 'soil-s%d' % sd, log=say)
    say('soil s%d fini %.0fs' % (sd, time.time() - t))
