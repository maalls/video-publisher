#!/usr/bin/env python3
# Conte16 v5 : retours Malo v4. Edits Qwen depuis les images v4 (chaine harmonisee).
# p05 : paysan trop grand vs navet -> echelle. p08 : fille retiree (appelee seulement en p09).
# p15 : famille qui tire effacee du fond. p18 : 2 grand-meres -> remplacer celle de droite par le paysan.
# p19 : navet encore plante derriere -> retirer. 2 seeds par plan, inspection puis CHOICES dans v5_harmon.
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import launcher as L, comfy_client as cc

CID = 'conte16-navet-geant'
OUT = L.COMFY_OUT / 'contes' / CID
T = Path('/home/instinct/video-publisher/var/project/tales/productions/conte16-navet-geant/v3test')
SEEDS = [771101, 771102]

KEEP = (' Keep the plowed field, the fence, the hill, the little house, the sky, the framing and the '
        'hand-drawn watercolor style unchanged. No text.')

JOBS = [
 ('p05', OUT / 'v4h-p05-s551005_00001_.png',
  'Edit Image 1. The old peasant is far too big compared to the giant turnip: shrink him so the enormous '
  'turnip towers over him, taller than he is. Keep his face, grey beard, red shirt and tired pose '
  '(bent over, hands on knees). Keep the giant white and violet turnip EXACTLY identical: still rooted '
  'in the ground on the left, with its single tuft of big green leaves.' + KEEP),
 ('p08', OUT / 'v4-3-fille-s551002_00001_.png',
  'Edit Image 1. Remove the little girl completely from the pulling line: only two people remain, the old '
  'peasant in front gripping the turnip leaves and the grandmother behind holding his waist, both '
  'straining and leaning back together. Close the gap where the girl stood, keep the two remaining '
  'characters with their exact faces, clothes and poses. Keep the giant white and violet turnip rooted '
  'on the left EXACTLY identical, with its big green leaves.' + KEEP),
 ('p15', OUT / 'v4h-p15-s551005_00001_.png',
  'Edit Image 1. Remove all the people and the dog visible in the distant background near the fence and '
  'on the hill: the background shows only the empty plowed field, the fence, the green hill, the little '
  'house and the sky. Keep the foreground EXACTLY unchanged: the orange tabby cat sitting and the tiny '
  'brown mouse looking up at it, and the big turnip leaves at the left edge.' + KEEP),
 ('p18', OUT / 'v4h-p18-s551005_00001_.png',
  'Edit Image 1. This tumbling scene shows two grandmothers by mistake: replace the grandmother on the '
  'right (blue headscarf) with the old peasant (grey beard, red shirt), tumbling backward onto the grass '
  'and laughing like the others. Exactly six characters in the scene: one old peasant, one grandmother, '
  'one little girl with braids, the brown-and-white shaggy dog, the orange tabby cat and the tiny brown '
  'mouse. Keep the giant turnip lying on its side next to its small dark hole, the grass, the sky, the '
  'framing and the hand-drawn watercolor style unchanged. No text.'),
 ('p19', OUT / 'v4h-p19-s551005_00001_.png',
  'Edit Image 1. Remove the giant turnip that is still rooted in the ground on the left: it has already '
  'been pulled out and must NOT appear in the ground. Replace it with ordinary plowed field and grass '
  'matching the surroundings. Keep everything else EXACTLY unchanged: the little girl with braids holding '
  'her steaming soup bowl, the old peasant, the grandmother, the brown-and-white shaggy dog, the orange '
  'tabby cat, the tiny brown mouse, the wooden table with the soup pot and the turnip slices.' + KEEP),
]

def say(m): print(time.strftime('%H:%M:%S'), m, flush=True)

if __name__ == '__main__':
    say('debut v5 fix')
    for label, refpath, txt in JOBS:
        assert refpath.is_file(), refpath
        ref = '%s-v5fix-%s.png' % (CID, label)
        cc.upload(refpath, ref)
        for sd in SEEDS:
            t = time.time()
            w = L.image_workflow(txt, sd, 'contes/%s/v5img-%s-s%d' % (CID, label, sd), [ref], size=(704, 832))
            out = cc.run_one(T / ('v5img-%s-s%d.receipt.json' % (label, sd)), w, 'v5img-%s-s%d' % (label, sd), log=say)
            say('V5FIX %s s%d fini %.0fs -> %s' % (label, sd, time.time() - t, out))
    say('fin v5 fix')
