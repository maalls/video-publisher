#!/usr/bin/env python3
# Conte16 v4 : regeneration p18/p19. p18 : les 2 seeds montraient un navet en double (encore en terre
# + sorti). p19 : mon prompt disait "the grey cat" -> chat gris au lieu du roux tige de la chaine.
# Prompts corriges, seeds 661005/661006.
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import launcher as L, comfy_client as cc

CID = 'conte16-navet-geant'
T = Path('/home/instinct/video-publisher/var/project/tales/productions/conte16-navet-geant/v3test')
T.mkdir(parents=True, exist_ok=True)
V3 = Path('/home/instinct/c16v3')
SEEDS = [661005, 661006]

KEEP = (' Keep the giant white and violet turnip EXACTLY identical: still rooted in the ground on the left, '
        'only its top third visible, with its single tuft of big green leaves. Keep the plowed field, the fence, '
        'the hill, the little house, the sky, the framing and the hand-drawn watercolor style unchanged. No text.')

JOBS = [
 ('p18', str(V3 / 'v3-6-souris.png'),
  'Edit Image 1. The whole line tumbles backward together onto the soft grass on the right, laughing: the old '
  'peasant, the grandmother, the little girl, the brown-and-white shaggy dog, the orange tabby cat and the tiny '
  'brown mouse, same faces and clothes. The giant white and violet turnip has just popped out of the soil and '
  'lies on its side on the ground with its green leaves, next to a small dark empty hole in the earth. '
  'NO turnip remains in the ground. Keep the field, the fence, the hill, the house, the sky, the framing and '
  'the hand-drawn watercolor style. No text.'),
 ('p19', str(V3 / 'v3-6-souris.png'),
  'Edit Image 1. A joyful celebration scene in the same field: the little girl with braids laughs happily in '
  'the center, holding a steaming bowl of turnip soup with both hands; around her the old peasant, the '
  'grandmother, the brown-and-white shaggy dog, the orange tabby cat and the tiny brown mouse, all smiling, '
  'same faces and clothes. On a small wooden table, slices of white and violet turnip and a big soup pot with '
  'steam. Golden warm light.' + KEEP),
]

def say(m): print(time.strftime('%H:%M:%S'), m, flush=True)

if __name__ == '__main__':
    say('debut fix p18/p19')
    for label, refpath, txt in JOBS:
        ref = '%s-v4fix-%s.png' % (CID, label)
        cc.upload(Path(refpath), ref)
        for sd in SEEDS:
            t = time.time()
            w = L.image_workflow(txt, sd, 'contes/%s/v4img-%s-s%d' % (CID, label, sd), [ref], size=(704, 832))
            out = cc.run_one(T / ('v4img-%s-s%d.receipt.json' % (label, sd)), w, 'v4img-%s-s%d' % (label, sd), log=say)
            say('FIX %s s%d fini %.0fs -> %s' % (label, sd, time.time() - t, out))
    say('fin fix p18/p19')
