#!/usr/bin/env python3
# Chaine YouTube Instinct, video Day 3 : 6 plans Qwen (2 seeds chacun).
# Meme style aquarelle et meme robot de papier que day01/day02. Cercle parfait, 47 essais.
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / 'tales'))
import launcher as L, comfy_client as cc

SEEDS = [773101, 773102]
RECEIPTS = Path('/home/instinct/instinct-ch/day03/receipts')
RECEIPTS.mkdir(parents=True, exist_ok=True)
SIZE = (720, 1280)

BOT = ('a small origami robot made of folded white paper, round head, two black dot eyes, '
       'thin bent-paper arms and legs, a tiny paper antenna on top of the head')
STYLE = (' Soft hand-drawn watercolor illustration, warm ochre and turquoise palette, textured paper '
         'background, gentle cozy light, 9:16 vertical composition, no text.')
STYLE_TEXT = STYLE.replace('no text.', 'soft glowing lettering.')

JOBS = [
 ('p1', BOT + ' standing in front of a big blank white page on a wooden easel, holding a short '
  'pencil, determined expression, ready to draw.' + STYLE),
 ('p2', BOT + ' next to the page which shows a single wobbly egg-shaped drawing, a small glowing '
  'turquoise number "1" floating in a corner of the page like soft neon light.' + STYLE_TEXT),
 ('p3', BOT + ' holding its paper head in despair beside the page showing a lumpy potato-shaped '
  'drawing, a small glowing turquoise number "9" floating in a corner of the page.' + STYLE_TEXT),
 ('p4', BOT + ' with arms crossed, skeptical, beside the page showing a smug cartoon planet with a '
  'confident smile and little round glasses, a small glowing turquoise number "20" floating in a '
  'corner of the page.' + STYLE_TEXT),
 ('p5', BOT + ' exhausted, slumped on the floor beside the easel; the page is covered with dozens '
  'of crossed-out failed circles, a small glowing turquoise number "47" floating in a corner of '
  'the page.' + STYLE_TEXT),
 ('p6', BOT + ' seen from behind, tiny in the lower part of the frame, looking up at a big perfect '
  'round warm sun glowing softly in a calm turquoise sky, peaceful and moved.' + STYLE),
]

def say(m): print(time.strftime('%H:%M:%S'), m, flush=True)

if __name__ == '__main__':
    say('debut day03 : 6 plans x2 seeds')
    for label, txt in JOBS:
        for sd in SEEDS:
            t = time.time()
            wf = L.image_workflow(txt, sd, 'instinct-ch/day03-%s-s%d' % (label, sd), size=SIZE)
            out = cc.run_one(RECEIPTS / ('day03-%s-s%d.receipt.json' % (label, sd)), wf,
                             'day03-%s-s%d' % (label, sd), log=say)
            say('%s s%d fini %ds -> %s' % (label, sd, time.time()-t, out))
    say('fin day03')
