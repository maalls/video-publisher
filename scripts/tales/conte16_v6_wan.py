#!/usr/bin/env python3
# Conte16 v6 : animation Wan 2.2 des 2 plans corriges. SRC a ajuster apres inspection des v6h.
import json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import launcher as L, comfy_client as cc

CID = 'conte16-navet-geant'
OUT = L.COMFY_OUT / 'contes' / CID
T = Path('/home/instinct/logs/receipts-v6wan')
T.mkdir(parents=True, exist_ok=True)
SRC = {'p05': 'v6h-p05-s773201', 'p08': 'v6h-p08-s773201'}  # TODO ajuster apres inspection v6h
PLANS = ['p05', 'p08']
MOTION_FIX = {'p08': 'The line of two strains and leans back together, their clothes sway, leaves flutter, golden light shifts.'}

def say(m): print(time.strftime('%H:%M:%S'), m, flush=True)

if __name__ == '__main__':
    conte = json.loads((Path('/home/instinct/video-publisher/var/project/tales/productions') / CID / 'conte.json').read_text())
    motions = {p['name']: p['motion'] for p in conte['plans']}
    say('debut v6 wan')
    for i, name in enumerate(PLANS, 1):
        src = OUT / (SRC[name] + '_00001_.png')
        assert src.is_file(), src
        ref = '%s-v6wan-src-%s.png' % (CID, name)
        cc.upload(src, ref)
        sd = 773300 + i
        t = time.time()
        mo = MOTION_FIX.get(name, motions[name])
        w = L.anim_workflow(mo + L.MOVE, sd, ref, 'contes/%s/v6wan-%s' % (CID, name))
        out = cc.run_one(T / ('v6wan-%s.receipt.json' % name), w, 'v6wan-%s' % name, log=say)
        clip = L.anim_clip_path(out)
        y = L.clip_motion(clip)
        say('V6WAN %s s%d fini %.0fs clip=%s YDIF=%.3f' % (name, sd, time.time() - t, clip, y))
    say('fin v6 wan')
