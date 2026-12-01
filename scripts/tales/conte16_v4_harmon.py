#!/usr/bin/env python3
# Conte16 v4 : harmonisation Qwen des 6 compositions v3 (eclairage/couleurs unifies, tout le reste inchange),
# puis test d'animation Wan i2v 5 s sur l'etape 6 (2 seeds, YDIF mesure).
import sys, time, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import launcher as L, comfy_client as cc

CID = 'conte16-navet-geant'
T = Path('/home/instinct/video-publisher/var/project/tales/productions/conte16-navet-geant/v3test')
T.mkdir(parents=True, exist_ok=True)
V3 = Path('/home/instinct/c16v3')
STAGES = ['1-grand-pere', '2-grand-mere', '3-fille', '4-chien', '5-chat', '6-souris']
SEEDS_IMG = [551001, 551002]
SEEDS_WAN = [551003, 551004]
TXT = ('Edit Image 1. Harmonize it into one coherent hand-drawn watercolor storybook illustration: '
       'unify the lighting, colors, outlines and paper texture between the characters and the background, '
       'same soft daylight everywhere. Keep EVERYTHING exactly unchanged: the composition, the framing, '
       'the giant turnip on the left with its leaves, and every character with their face, clothes, pose '
       'and position. No new element, no text.')

def say(m): print(time.strftime('%H:%M:%S'), m, flush=True)

def harm():
    for st in STAGES:
        ref = '%s-v4-%s.png' % (CID, st)
        cc.upload(V3 / ('v3-%s.png' % st), ref)
        for sd in SEEDS_IMG:
            t = time.time()
            w = L.image_workflow(TXT, sd, 'contes/%s/v4-%s-s%d' % (CID, st, sd), [ref], size=(704, 832))
            out = cc.run_one(T / ('v4-%s-s%d.receipt.json' % (st, sd)), w, 'v4-%s-s%d' % (st, sd), log=say)
            say('HARMON %s s%d fini %.0fs -> %s' % (st, sd, time.time() - t, out))

def wan():
    # image d'entree : etape 6 harmonisee (seed 551001), sinon la v3 brute
    cand = L.COMFY_OUT / 'contes' / CID / ('v4-6-souris-s%d_00001_.png' % SEEDS_IMG[0])
    src = cand if cand.exists() else (V3 / 'v3-6-souris.png')
    say('WAN source: %s' % src)
    cc.upload(src, '%s-v4-6-wan.png' % CID)
    c = json.load(open('/home/instinct/video-publisher/var/project/tales/productions/%s/conte.json' % CID))
    mot = [p for p in c['plans'] if p['name'] == 'p17'][0]['motion'] + L.MOVE
    for sd in SEEDS_WAN:
        t = time.time()
        w = L.anim_workflow(mot, sd, '%s-v4-6-wan.png' % CID, 'contes/%s/v4wan-6-s%d' % (CID, sd))
        w['55']['inputs']['length'] = 81  # ~5 s a 16 i/s
        out = cc.run_one(T / ('v4wan-6-s%d.receipt.json' % sd), w, 'v4wan-6-s%d' % sd, log=say)
        clip = L.anim_clip_path(out)
        y = L.clip_motion(clip) if clip else None
        say('WAN s%d fini %.0fs clip=%s YDIF=%s' % (sd, time.time() - t, clip, y))

if __name__ == '__main__':
    say('debut v4 (harmonisation puis Wan)')
    harm()
    wan()
    say('fin v4')
