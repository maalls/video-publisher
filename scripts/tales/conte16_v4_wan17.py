#!/usr/bin/env python3
# Conte16 v4 : animation Wan i2v 5 s des 17 plans refaits, motion du conte + L.MOVE, YDIF mesure.
# Sources : etapes harmonisees v4-* ou images regenerees harmonisees v4h-* (HSEED : seed d'harmonisation retenue).
import sys, time, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import launcher as L, comfy_client as cc

CID = 'conte16-navet-geant'
OUT = L.COMFY_OUT / 'contes' / CID
T = Path('/home/instinct/video-publisher/var/project/tales/productions/conte16-navet-geant/v3test')
HSEED = 551005  # seed d'harmonisation retenue pour les v4h (a ajuster apres inspection)
STAGE = {'p04': 'v4-1-grand-pere-s551001', 'p07': 'v4-2-grand-mere-s551001',
         'p08': 'v4-3-fille-s551002', 'p09': 'v4-3-fille-s551002', 'p10': 'v4-3-fille-s551002',
         'p11': 'v4-4-chien-s551001', 'p12': 'v4-5-chat-s551001', 'p13': 'v4-5-chat-s551001',
         'p16': 'v4-6-souris-s551001', 'p17': 'v4-6-souris-s551001'}
REGEN = ['p03', 'p05', 'p14', 'p15', 'p18', 'p19', 'p21']
PLANS = ['p03', 'p04', 'p05', 'p07', 'p08', 'p09', 'p10', 'p11', 'p12', 'p13', 'p14', 'p15',
         'p16', 'p17', 'p18', 'p19', 'p21']

def say(m): print(time.strftime('%H:%M:%S'), m, flush=True)

if __name__ == '__main__':
    conte = json.loads((Path('/home/instinct/video-publisher/var/project/tales/productions') / CID / 'conte.json').read_text())
    motions = {p['name']: p['motion'] for p in conte['plans']}
    say('debut wan17')
    for i, name in enumerate(PLANS, 1):
        if name in STAGE:
            src = OUT / (STAGE[name] + '_00001_.png')
        else:
            src = OUT / ('v4h-%s-s%d_00001_.png' % (name, HSEED))
        assert src.is_file(), src
        ref = '%s-v4wan-src-%s.png' % (CID, name)
        cc.upload(src, ref)
        sd = 662000 + i
        t = time.time()
        w = L.anim_workflow(motions[name] + L.MOVE, sd, ref, 'contes/%s/v4wan-%s' % (CID, name))
        out = cc.run_one(T / ('v4wan-%s.receipt.json' % name), w, 'v4wan-%s' % name, log=say)
        clip = L.anim_clip_path(out)
        y = L.clip_motion(clip)
        say('WAN17 %s s%d fini %.0fs clip=%s YDIF=%.3f' % (name, sd, time.time() - t, clip, y))
    say('fin wan17')
