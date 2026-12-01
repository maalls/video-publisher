#!/usr/bin/env python3
# Conte16 v6 : harmonisation Qwen des 2 images corrigees (p05, p08), meme recette que v5.
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import launcher as L, comfy_client as cc

CID = 'conte16-navet-geant'
OUT = L.COMFY_OUT / 'contes' / CID
T = Path('/home/instinct/logs/receipts-v6harmon')
T.mkdir(parents=True, exist_ok=True)
SEEDS = [773201, 773202]
CHOICES = {'p05': 773101, 'p08': 773101}

TXT = ('Edit Image 1. Harmonize it into one coherent hand-drawn watercolor storybook illustration: '
       'unify the lighting, colors, outlines and paper texture between the characters and the background, '
       'same soft daylight everywhere. Keep EVERYTHING exactly unchanged: the composition, the framing, '
       'the giant turnip with its leaves, and every character with their face, clothes, pose '
       'and position. No new element, no text.')

def say(m): print(time.strftime('%H:%M:%S'), m, flush=True)

if __name__ == '__main__':
    say('debut v6 harmon')
    for label in ['p05', 'p08']:
        src = OUT / ('v6img-%s-s%d_00001_.png' % (label, CHOICES[label]))
        assert src.is_file(), src
        ref = '%s-v6h-%s.png' % (CID, label)
        cc.upload(src, ref)
        for sd in SEEDS:
            t = time.time()
            w = L.image_workflow(TXT, sd, 'contes/%s/v6h-%s-s%d' % (CID, label, sd), [ref], size=(704, 832))
            out = cc.run_one(T / ('v6h-%s-s%d.receipt.json' % (label, sd)), w, 'v6h-%s-s%d' % (label, sd), log=say)
            say('V6HARMON %s s%d fini %.0fs -> %s' % (label, sd, time.time() - t, out))
    say('fin v6 harmon')
