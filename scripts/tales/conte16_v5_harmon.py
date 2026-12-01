#!/usr/bin/env python3
# Conte16 v5 : harmonisation Qwen des 5 images corrigees, meme recette que v4 harmon7.
# CHOICES : seed retenue par plan apres inspection des planches v5img.
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import launcher as L, comfy_client as cc

CID = 'conte16-navet-geant'
OUT = L.COMFY_OUT / 'contes' / CID
T = Path('/home/instinct/video-publisher/var/project/tales/productions/conte16-navet-geant/v3test')
SEEDS = [771201, 771202]
CHOICES = {'p05': 771102, 'p08': 771101, 'p15': 771101, 'p18': 771101, 'p19': 771101}

TXT = ('Edit Image 1. Harmonize it into one coherent hand-drawn watercolor storybook illustration: '
       'unify the lighting, colors, outlines and paper texture between the characters and the background, '
       'same soft daylight everywhere. Keep EVERYTHING exactly unchanged: the composition, the framing, '
       'the giant turnip with its leaves, and every character with their face, clothes, pose '
       'and position. No new element, no text.')

def say(m): print(time.strftime('%H:%M:%S'), m, flush=True)

if __name__ == '__main__':
    assert set(CHOICES) == {'p05', 'p08', 'p15', 'p18', 'p19'}, CHOICES
    say('debut v5 harmon')
    for label in ['p05', 'p08', 'p15', 'p18', 'p19']:
        src = OUT / ('v5img-%s-s%d_00001_.png' % (label, CHOICES[label]))
        assert src.is_file(), src
        ref = '%s-v5h-%s.png' % (CID, label)
        cc.upload(src, ref)
        for sd in SEEDS:
            t = time.time()
            w = L.image_workflow(TXT, sd, 'contes/%s/v5h-%s-s%d' % (CID, label, sd), [ref], size=(704, 832))
            out = cc.run_one(T / ('v5h-%s-s%d.receipt.json' % (label, sd)), w, 'v5h-%s-s%d' % (label, sd), log=say)
            say('V5HARMON %s s%d fini %.0fs -> %s' % (label, sd, time.time() - t, out))
    say('fin v5 harmon')
