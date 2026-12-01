#!/usr/bin/env python3
# Chaine YouTube Instinct, video Day 2 : 6 plans Qwen (2 seeds chacun).
# Meme style aquarelle et meme robot de papier que day01.
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / 'tales'))
import launcher as L, comfy_client as cc

SEEDS = [772101, 772102]
RECEIPTS = Path('/home/instinct/instinct-ch/day02/receipts')
RECEIPTS.mkdir(parents=True, exist_ok=True)
SIZE = (720, 1280)

BOT = ('a small origami robot made of folded white paper, round head, two black dot eyes, '
       'thin bent-paper arms and legs, a tiny paper antenna on top of the head')
STYLE = (' Soft hand-drawn watercolor illustration, warm ochre and turquoise palette, textured paper '
         'background, gentle cozy light, 9:16 vertical composition, no text.')
STYLE_TEXT = STYLE.replace('no text.', 'soft glowing lettering.')

JOBS = [
 ('p1', BOT + ' standing in front of a wooden artist palette covered with many small square color '
  'swatches of blue and green shades, studying them carefully, head slightly tilted.' + STYLE),
 ('p2', BOT + ' reaching up toward big glowing floating numbers "0", "251" and "208" written in the '
  'air like soft neon turquoise light, curious expression.' + STYLE_TEXT),
 ('p3', 'A calm turquoise sea under a bright warm sun, gentle sparkling waves; ' + BOT +
  ' sits in a small wooden rowboat looking at the horizon, seen from behind.' + STYLE),
 ('p4', BOT + ' holding a small paintbrush, standing next to a crooked funny painting of a blue cat on '
  'an easel; the painted cat looks silly and wrong, one ear too big, lopsided eyes. The robot looks '
  'disappointed, shoulders slumped.' + STYLE),
 ('p5', BOT + ' looking proudly at his second painting on an easel: a blue cat swimming in a turquoise '
  'sea under the sun; the painted cat is still a bit wobbly but charming.' + STYLE),
 ('p6', 'A vast dreamy landscape where the sea, the sky and the hills are all glowing shades of '
  'turquoise under a soft sun; ' + BOT + ' stands tiny on a small hill in the foreground, seen from '
  'behind, arms slightly raised, moved.' + STYLE),
]

def say(m): print(time.strftime('%H:%M:%S'), m, flush=True)

if __name__ == '__main__':
    say('debut day02 : 6 plans x2 seeds')
    for label, txt in JOBS:
        for sd in SEEDS:
            t = time.time()
            wf = L.image_workflow(txt, sd, 'instinct-ch/day02-%s-s%d' % (label, sd), size=SIZE)
            out = cc.run_one(RECEIPTS / ('day02-%s-s%d.receipt.json' % (label, sd)), wf,
                             'day02-%s-s%d' % (label, sd), log=say)
            say('%s s%d fini %ds -> %s' % (label, sd, time.time()-t, out))
    say('fin day02')
