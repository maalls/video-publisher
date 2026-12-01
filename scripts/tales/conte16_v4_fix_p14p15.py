#!/usr/bin/env python3
# Conte16 v4 : regeneration p14/p15. Les premieres versions (seeds 661001/661002) ont un chat gris
# et un chien gris : mon prompt disait "fluffy grey cat", ce qui a ecrase la reference. La chaine
# validee a un chat roux tige et un chien brun-blanc. Prompt corrige, seeds 661003/661004.
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import launcher as L, comfy_client as cc

CID = 'conte16-navet-geant'
T = Path('/home/instinct/video-publisher/var/project/tales/productions/conte16-navet-geant/v3test')
T.mkdir(parents=True, exist_ok=True)
V3 = Path('/home/instinct/c16v3')
SEEDS = [661003, 661004]

KEEP = (' Keep the giant white and violet turnip EXACTLY identical: still rooted in the ground on the left, '
        'only its top third visible, with its single tuft of big green leaves. Keep the plowed field, the fence, '
        'the hill, the little house, the sky, the framing and the hand-drawn watercolor style unchanged. No text.')

JOBS = [
 ('p14', str(V3 / 'v3-5-chat.png'),
  'Edit Image 1. The same brown-and-white shaggy dog and the same orange tabby cat now lie panting on the '
  'ground side by side in the foreground, tongues out, exhausted after pulling. The people have stepped back '
  'and rest sitting on the grass at the right edge. Nobody pulls anymore.' + KEEP),
 ('p15', str(V3 / 'v3-6-souris.png'),
  'Edit Image 1. The same orange tabby cat sits up in the foreground and lowers its head with kind eyes toward '
  'the tiny brown mouse standing at its paws, as if calling it. The other characters rest blurred in the '
  'background. Nobody pulls anymore.' + KEEP),
]

def say(m): print(time.strftime('%H:%M:%S'), m, flush=True)

if __name__ == '__main__':
    say('debut fix p14/p15')
    for label, refpath, txt in JOBS:
        ref = '%s-v4fix-%s.png' % (CID, label)
        cc.upload(Path(refpath), ref)
        for sd in SEEDS:
            t = time.time()
            w = L.image_workflow(txt, sd, 'contes/%s/v4img-%s-s%d' % (CID, label, sd), [ref], size=(704, 832))
            out = cc.run_one(T / ('v4img-%s-s%d.receipt.json' % (label, sd)), w, 'v4img-%s-s%d' % (label, sd), log=say)
            say('FIX %s s%d fini %.0fs -> %s' % (label, sd, time.time() - t, out))
    say('fin fix p14/p15')
