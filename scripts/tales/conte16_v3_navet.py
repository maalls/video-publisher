import json, sys, time
from pathlib import Path
sys.path.insert(0, '/home/instinct/video-publisher/scripts/tales')
import launcher as L, comfy_client as cc
prod = Path('/home/instinct/video-publisher/var/project/tales/productions/conte16-navet-geant'); T = prod / 'v3test'; c = L.load(prod); cid = c['id']
log = open(T / 'journal.txt', 'a')
def say(m):
    s = time.strftime('%H:%M:%S ') + m; print(s, flush=True); log.write(s + '\n'); log.flush()
NAVET = ('A giant Russian turnip PLANTED DEEP in the ground, seen from the side: the whole lower part of the bulb and the root are buried underground and NOT visible. '
         'Only the top of the turnip emerges from the dark soil: the upper shoulder of the bulb, white with a violet-purple blush, about a third of it showing, '
         'with a thick crown of large green leaves and stems on top. Soil heaped around it. Natural white and violet, never red or orange, not a carrot. '
         'Alone, plain cream paper background, no face, no character, no text.')
out = []
for k in range(4):
    t = time.time()
    o = cc.run_one(T / ('navetR%d.receipt.json' % (k + 1)), L.image_workflow(c['style'] + ' ' + NAVET, 20261720 + k, 'contes/%s/v3b-navetR%d' % (cid, k + 1)), 'navetR%d' % (k + 1), log=say)
    m = cc.first_file(o, '.png'); p = L.COMFY_OUT / m['subfolder'] / m['filename']; out.append(str(p)); say('navetR%d %d s -> %s' % (k + 1, time.time() - t, p))
json.dump(out, open(T / 'navet-cands-root.json', 'w')); say('NAVETS TERMINES')
