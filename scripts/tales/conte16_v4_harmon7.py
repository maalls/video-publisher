#!/usr/bin/env python3
# Conte16 v4 : harmonisation Qwen des 7 images regenerees (gen7 + fixes), meme recette que v4harmon.
# CHOICES : seed retenue pour chaque plan apres inspection des planches.
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import launcher as L, comfy_client as cc

CID = 'conte16-navet-geant'
OUT = L.COMFY_OUT / 'contes' / CID
T = Path('/home/instinct/video-publisher/var/project/tales/productions/conte16-navet-geant/v3test')
SEEDS = [551005, 551006]
CHOICES = {'p03': 661002, 'p05': 661002, 'p14': 661003, 'p15': 661003, 'p18': 661005, 'p19': 661005, 'p21': 661001}

TXT = ('Edit Image 1. Harmonize it into one coherent hand-drawn watercolor storybook illustration: '
       'unify the lighting, colors, outlines and paper texture between the characters and the background, '
       'same soft daylight everywhere. Keep EVERYTHING exactly unchanged: the composition, the framing, '
       'the giant turnip on the left with its leaves, and every character with their face, clothes, pose '
       'and position. No new element, no text.')

def say(m): print(time.strftime('%H:%M:%S'), m, flush=True)

if __name__ == '__main__':
    say('debut harmon7')
    for label in ['p03', 'p05', 'p14', 'p15', 'p18', 'p19', 'p21']:
        src = OUT / ('v4img-%s-s%d_00001_.png' % (label, CHOICES[label]))
        assert src.is_file(), src
        ref = '%s-v4h-%s.png' % (CID, label)
        cc.upload(src, ref)
        for sd in SEEDS:
            t = time.time()
            w = L.image_workflow(TXT, sd, 'contes/%s/v4h-%s-s%d' % (CID, label, sd), [ref], size=(704, 832))
            out = cc.run_one(T / ('v4h-%s-s%d.receipt.json' % (label, sd)), w, 'v4h-%s-s%d' % (label, sd), log=say)
            say('HARMON7 %s s%d fini %.0fs -> %s' % (label, sd, time.time() - t, out))
    say('fin harmon7')
