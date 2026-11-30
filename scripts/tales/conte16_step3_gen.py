# Etape 3 conte16: generation Qwen-Image-Edit avec UNE seule reference (canvas gris serre, vieux detoure). Pas de masque.
import sys, time, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import launcher as L, comfy_client as cc
label, refpath = sys.argv[1], sys.argv[2]
seeds = [int(x) for x in sys.argv[3:]]
cid = 'conte16-navet-geant'
T = Path('/home/instinct/video-publisher/var/project/tales/productions/conte16-navet-geant/v3test')
ref = '%s-s3-%s.png' % (cid, label); cc.upload(Path(refpath), ref)
txt = os.environ['TXT']
def say(m): print(time.strftime('%H:%M:%S'), m, flush=True)
for sd in seeds:
    t = time.time()
    w = L.image_workflow(txt, sd, 'contes/%s/s3-%s-s%d' % (cid, label, sd), [ref], size=tuple(int(x) for x in os.environ.get('SIZE','768x960').split('x')))
    out = cc.run_one(T / ('s3-%s-s%d.receipt.json' % (label, sd)), w, 's3-%s-s%d' % (label, sd), log=say)
    say('s3 s%d fini %.0fs %s' % (sd, time.time() - t, out))
