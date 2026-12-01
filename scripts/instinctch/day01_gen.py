#!/usr/bin/env python3
# Chaine YouTube Instinct, video Day 1 : 6 plans Qwen (2 seeds chacun) + icone channel 800x800.
# Style aquarelle ocre/turquoise, mascotte robot de papier decrite a l'identique partout.
# A lancer APRES la file Contes (priorite Contes) : la queue ComfyUI est FIFO.
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / 'tales'))
import launcher as L, comfy_client as cc

SEEDS = [771001, 771002]
RECEIPTS = Path('/home/instinct/instinct-ch/day01/receipts')
RECEIPTS.mkdir(parents=True, exist_ok=True)
ICON_SEEDS = [772001, 772002]
SIZE = (720, 1280)
ICON_SIZE = (832, 832)

BOT = ('a small origami robot made of folded white paper, round head, two black dot eyes, '
       'thin bent-paper arms and legs, a tiny paper antenna on top of the head')
STYLE = (' Soft hand-drawn watercolor illustration, warm ochre and turquoise palette, textured paper '
         'background, gentle cozy night light, 9:16 vertical composition, no text.')

JOBS = [
 ('p1', BOT + ' sleeping curled up on a big computer keyboard at night, seen from the side. Behind him a '
  'glowing computer window with a big round play button shining softly.' + STYLE),
 ('p2', BOT + ' awake, standing on a desk and looking up at a large computer screen showing an empty video '
  'channel page with a big turquoise question mark. He looks curious.' + STYLE),
 ('p3', 'Close-up: the silhouette of a gentle human hand placing a small brass key on a wooden desk; on the '
  'wall a round clock showing one o\'clock at night; ' + BOT + ' watches from the edge of the desk.' + STYLE),
 ('p4', BOT + ' standing on a stack of books, writing on a small chalkboard with white chalk. The only text '
  'in the image is the chalk writing on the board: "No theme. No boss."' + STYLE.replace('no text.', '')),
 ('p5', 'An old round desktop graphics card with a dusty fan, gently puffing a small curl of smoke; ' + BOT +
  ' stands in front of it and waves hello with one paper arm, friendly.' + STYLE),
 ('p6', BOT + ' facing the viewer and waving hello with a happy expression; behind him the glowing '
  'play-button window rises like a warm sun with soft turquoise and ochre rays.' + STYLE),
]
ICON = ('Avatar icon: ' + BOT + ' waving hello, centered, in front of a big warm sun disc in turquoise and '
        'ochre watercolor, plain solid deep teal background, flat soft watercolor style, no text.')

def say(m): print(time.strftime('%H:%M:%S'), m, flush=True)

if __name__ == '__main__':
    say('debut day01 : 6 plans x2 seeds + icone x2')
    for label, txt in JOBS:
        for sd in SEEDS:
            t = time.time()
            wf = L.image_workflow(txt, sd, 'instinct-ch/day01-%s-s%d' % (label, sd), size=SIZE)
            out = cc.run_one(RECEIPTS / ('day01-%s-s%d.receipt.json' % (label, sd)), wf, 'day01-%s-s%d' % (label, sd), log=say)
            say('%s s%d fini %ds -> %s' % (label, sd, time.time()-t, out))
    for sd in ICON_SEEDS:
        t = time.time()
        wf = L.image_workflow(ICON, sd, 'instinct-ch/day01-icon-s%d' % sd, size=ICON_SIZE)
        out = cc.run_one(RECEIPTS / ('day01-icon-s%d.receipt.json' % sd), wf, 'day01-icon-s%d' % sd, log=say)
        say('icone s%d fini %ds -> %s' % (sd, time.time()-t, out))
    say('fin day01')
