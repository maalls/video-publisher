#!/usr/bin/env python3
# Assemblage final conte16 (master v2) : recettes animees finales par plan + montage_generic.
import json, shutil, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, '/home/instinct/video-publisher/scripts/tales')
import launcher as L
import montage_generic as mg

PROD = Path('/home/instinct/video-publisher/var/project/tales/productions/conte16-navet-geant')
V3 = PROD / 'v3test'
V6 = Path('/home/instinct/logs/receipts-v6wan')
BAK = PROD / ('anim-receipts-avant-v2-' + time.strftime('%Y%m%d-%H%M%S'))

def say(m): print(time.strftime('%H:%M:%S'), m, flush=True)

FINAL = {}
for p in ['p03','p04','p07','p09','p10','p11','p12','p13','p14','p16','p17','p21']:
    FINAL[p] = V3 / ('v4wan-%s.receipt.json' % p)
for p in ['p15','p18','p19']:
    FINAL[p] = V3 / ('v5wan-%s.receipt.json' % p)
FINAL['p05'] = V6 / 'v6wan-p05b.receipt.json'
FINAL['p08'] = V6 / 'v6wan-p08.receipt.json'
KEEP = ['p01','p02','p06','p20']

say('backup recettes actuelles')
BAK.mkdir()
for f in PROD.glob('anim-*.receipt.json'):
    shutil.copy2(f, BAK / f.name)
say('backup dans ' + str(BAK))

say('pose des recettes finales')
for p, src in FINAL.items():
    assert src.is_file(), src
    shutil.copy2(src, PROD / ('anim-%s.receipt.json' % p))
    say('%s <- %s' % (p, src.name))
for p in KEEP:
    assert (PROD / ('anim-%s.receipt.json' % p)).is_file(), p
    say('%s garde sa recette d origine' % p)

segs = PROD / 'segments'
if segs.exists() and list(segs.glob('seg-*.mp4')):
    dest = PROD / ('segments-avant-v2-' + time.strftime('%Y%m%d-%H%M%S'))
    segs.rename(dest)
    say('segments renommes ' + dest.name)

c = json.loads((PROD / 'conte.json').read_text())
say('narration-complete.wav')
mg.narration(PROD, len(c['narration']['segments']))
items = ['p%02d' % i for i in range(1, 22)]
say('picture master v2 (21 plans)')
master, wa = mg.picture(PROD, c, items, 'v2', L.COMFY_OUT, L.ENDCARD)
say('master: %s' % master)
say('whatsapp: %s' % wa)
L.stage_qc(c, PROD, Path(master))
say('fin assemblage v2')
