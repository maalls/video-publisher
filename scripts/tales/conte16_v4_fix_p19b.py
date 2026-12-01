#!/usr/bin/env python3
# Conte16 v4 : 2e regen p19. Les seeds 661005/661006 perdent le vieillard (661005 : aussi pas de chien).
# Prompt avec liste explicite des personnages. Seeds 661007/661008.
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import launcher as L, comfy_client as cc

CID = 'conte16-navet-geant'
T = Path('/home/instinct/video-publisher/var/project/tales/productions/conte16-navet-geant/v3test')
V3 = Path('/home/instinct/c16v3')
SEEDS = [661007, 661008]
KEEP = (' Keep the giant white and violet turnip EXACTLY identical: still rooted in the ground on the left, '
        'only its top third visible, with its single tuft of big green leaves. Keep the plowed field, the fence, '
        'the hill, the little house, the sky, the framing and the hand-drawn watercolor style unchanged. No text.')
TXT = ('Edit Image 1. A joyful celebration scene in the same field: the little girl with braids and a red '
       'headscarf laughs happily in the center, holding a steaming bowl of turnip soup with both hands; right '
       'next to her the old peasant with a white beard in his red tunic and the grandmother in her blue '
       'headscarf and apron, all smiling; at their feet the brown-and-white shaggy dog, the orange tabby cat '
       'and the tiny brown mouse. Exactly these six characters, nobody else. On a small wooden table, slices '
       'of white and violet turnip and a big soup pot with steam. Golden warm light.' + KEEP)

def say(m): print(time.strftime('%H:%M:%S'), m, flush=True)

if __name__ == '__main__':
    say('debut fix p19b')
    ref = '%s-v4fix-p19.png' % CID
    cc.upload(V3 / 'v3-6-souris.png', ref)
    for sd in SEEDS:
        t = time.time()
        w = L.image_workflow(TXT, sd, 'contes/%s/v4img-p19-s%d' % (CID, sd), [ref], size=(704, 832))
        out = cc.run_one(T / ('v4img-p19-s%d.receipt.json' % sd), w, 'v4img-p19-s%d' % sd, log=say)
        say('FIX p19 s%d fini %.0fs -> %s' % (sd, time.time() - t, out))
    say('fin fix p19b')
