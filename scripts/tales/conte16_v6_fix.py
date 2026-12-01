#!/usr/bin/env python3
# conte16 v6 fix : p05 (navet replante, paysan v5 conserve) et p08 (fille retiree, habits v4 conserves).
# p05 : reference = image v5 choisie (paysan juge bon), on renfonce le navet.
# p08 : reference = image v4 chaine (habits corrects), on retire la petite fille.
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import launcher as L, comfy_client as cc

OUT = Path('/home/malo/ComfyUI/output/contes/conte16-navet-geant')
RECEIPTS = Path('/home/instinct/logs/receipts-v6fix')
RECEIPTS.mkdir(parents=True, exist_ok=True)
SEEDS = [773101, 773102]

JOBS = [
 ('p05', OUT / 'v5img-p05-s771102_00001_.png',
  'Push the giant turnip back into the ground: only its round violet-and-white top and its leaves '
  'stay above the soil, the rest of the root is buried again. Keep the old man, his size, his '
  'clothes, the field, the fence, the house and the watercolor style exactly identical.'),
 ('p08', OUT / 'v4-3-fille-s551002_00001_.png',
  'Remove the little girl completely from the scene; only the old man and the grandmother remain, '
  'pulling the giant turnip together. Keep their clothes and their colors, the turnip, the field, '
  'the fence, the house and the watercolor style exactly identical.'),
]

def say(m): print(time.strftime('%H:%M:%S'), m, flush=True)

if __name__ == '__main__':
    say('debut v6fix : p05 p08 x2 seeds')
    for label, refpath, txt in JOBS:
        assert refpath.is_file(), refpath
        ref = 'conte16-v6fix-%s.png' % label
        cc.upload(refpath, ref)
        for sd in SEEDS:
            t = time.time()
            wf = L.image_workflow(txt, sd, 'contes/conte16-navet-geant/v6img-%s-s%d' % (label, sd),
                                  [ref], size=(704, 832))
            out = cc.run_one(RECEIPTS / ('v6img-%s-s%d.receipt.json' % (label, sd)), wf,
                             'v6img-%s-s%d' % (label, sd), log=say)
            say('%s s%d fini %ds -> %s' % (label, sd, time.time()-t, out))
    say('fin v6fix')
