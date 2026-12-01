#!/usr/bin/env python3
# Conte16 v4 : generation des 7 images manquantes (retours v2 de Malo), methode chaine Qwen-Image-Edit,
# reference = decor p07 ou composition v3, 2 seeds par plan, prompt/seed/duree en log.
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import launcher as L, comfy_client as cc

CID = 'conte16-navet-geant'
T = Path('/home/instinct/video-publisher/var/project/tales/productions/conte16-navet-geant/v3test')
T.mkdir(parents=True, exist_ok=True)
V3 = Path('/home/instinct/c16v3')
OUT = Path('/home/malo/ComfyUI/output/contes') / CID
SEEDS = [661001, 661002]

KEEP = (' Keep the giant white and violet turnip EXACTLY identical: still rooted in the ground on the left, '
        'only its top third visible, with its single tuft of big green leaves. Keep the plowed field, the fence, '
        'the hill, the little house, the sky, the framing and the hand-drawn watercolor style unchanged. No text.')

JOBS = [
 ('p03', '/home/instinct/p07.png',
  'Edit Image 1. The old Russian peasant in the red tunic steps back from the giant turnip, wide-eyed and amazed, '
  'both hands lifted in wonder, mouth open. He does not touch the turnip.' + KEEP),
 ('p05', '/home/instinct/p07.png',
  'Edit Image 1. The old Russian peasant in the red tunic stands panting next to the giant turnip, bent forward '
  'with his hands on his knees, tired and puzzled, looking at the turnip. The turnip is untouched, not pulled.' + KEEP),
 ('p14', str(V3 / 'v3-5-chat.png'),
  'Edit Image 1. The shaggy dog and the fluffy grey cat now lie panting on the ground side by side in the foreground, '
  'tongues out, exhausted after pulling. The people have stepped back and rest sitting on the grass at the right edge. '
  'Nobody pulls anymore.' + KEEP),
 ('p15', str(V3 / 'v3-6-souris.png'),
  'Edit Image 1. The fluffy grey cat sits up in the foreground and lowers its head with kind green eyes toward the tiny '
  'brown mouse standing at its paws, as if calling it. The other characters rest blurred in the background. '
  'Nobody pulls anymore.' + KEEP),
 ('p18', str(V3 / 'v3-6-souris.png'),
  'Edit Image 1. The whole line tumbles backward together onto the soft grass on the right, laughing: the old peasant, '
  'the grandmother, the little girl, the shaggy dog, the grey cat and the tiny mouse, same faces and clothes. '
  'The giant white and violet turnip has just popped out of the soil and rolls on the ground with its leaves, '
  'a small dark hole where it was rooted. Keep the field, the fence, the hill, the house, the sky, the framing and the style. No text.'),
 ('p19', str(V3 / 'v3-6-souris.png'),
  'Edit Image 1. A joyful celebration scene in the same field: the little girl with braids laughs happily in the center, '
  'holding a steaming bowl of turnip soup with both hands; around her the old peasant, the grandmother, the shaggy dog, '
  'the grey cat and the tiny mouse, all smiling, same faces and clothes. On a small wooden table, slices of white and '
  'violet turnip and a big soup pot with steam. Golden warm light.' + KEEP),
 ('p21', str(OUT / 'p20_00001_.png'),
  'Edit Image 1. The same tiny brown mouse sits on top of the same giant round white and violet turnip, '
  'now at a pink and gold sunset over a Russian village with wooden houses in the background. '
  'The mouse looks toward the sunset and smiles. Keep the mouse and the turnip exactly identical: the turnip stays '
  'huge, round, white and violet with its green leaves. Hand-drawn watercolor style. No text.'),
]

def say(m): print(time.strftime('%H:%M:%S'), m, flush=True)

if __name__ == '__main__':
    say('debut gen7')
    for label, refpath, txt in JOBS:
        ref = '%s-v4-%s.png' % (CID, label)
        cc.upload(Path(refpath), ref)
        for sd in SEEDS:
            t = time.time()
            w = L.image_workflow(txt, sd, 'contes/%s/v4img-%s-s%d' % (CID, label, sd), [ref], size=(704, 832))
            out = cc.run_one(T / ('v4img-%s-s%d.receipt.json' % (label, sd)), w, 'v4img-%s-s%d' % (label, sd), log=say)
            say('GEN7 %s s%d fini %.0fs -> %s' % (label, sd, time.time() - t, out))
    say('fin gen7')
