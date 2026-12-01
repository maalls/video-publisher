#!/usr/bin/env python3
# Conte16 v5 : animation Wan 2.2 des 5 plans corriges. HSEED a ajuster apres inspection des v5h.
import json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import launcher as L, comfy_client as cc

CID = 'conte16-navet-geant'
OUT = L.COMFY_OUT / 'contes' / CID
T = Path('/home/instinct/video-publisher/var/project/tales/productions/conte16-navet-geant/v3test')
HSEED = 771201  # retenu p05/p08/p18 ; p15 -> 771202 (771201 = chat avec un gilet) ; p19 -> image v5img directe
SRC = {'p05': 'v5h-p05-s771201', 'p08': 'v5h-p08-s771201', 'p15': 'v5h-p15-s771202',
       'p18': 'v5h-p18-s771201', 'p19': 'v5img-p19-s771101'}  # p19 : l'harmon re-invente un navet, on garde le fix
PLANS = ['p05', 'p08', 'p15', 'p18', 'p19']
# p08 : la fille est retiree, la ligne passe de trois a deux.
MOTION_FIX = {'p08': 'The line of two strains and leans back together, their clothes sway, leaves flutter, golden light shifts.'}

def say(m): print(time.strftime('%H:%M:%S'), m, flush=True)

if __name__ == '__main__':
    conte = json.loads((Path('/home/instinct/video-publisher/var/project/tales/productions') / CID / 'conte.json').read_text())
    motions = {p['name']: p['motion'] for p in conte['plans']}
    say('debut v5 wan')
    for i, name in enumerate(PLANS, 1):
        src = OUT / (SRC[name] + '_00001_.png')
        assert src.is_file(), src
        ref = '%s-v5wan-src-%s.png' % (CID, name)
        cc.upload(src, ref)
        sd = 771300 + i
        t = time.time()
        mo = MOTION_FIX.get(name, motions[name])
        w = L.anim_workflow(mo + L.MOVE, sd, ref, 'contes/%s/v5wan-%s' % (CID, name))
        out = cc.run_one(T / ('v5wan-%s.receipt.json' % name), w, 'v5wan-%s' % name, log=say)
        clip = L.anim_clip_path(out)
        y = L.clip_motion(clip)
        say('V5WAN %s s%d fini %.0fs clip=%s YDIF=%.3f' % (name, sd, time.time() - t, clip, y))
    say('fin v5 wan')
