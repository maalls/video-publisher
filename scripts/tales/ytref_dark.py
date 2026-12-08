# Retouche de la reference de marche : jambe et bras lointains (gauches) plus sombres pour que Wan Animate distingue les jambes.
import sys, time, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import launcher as L, comfy_client as cc
T = Path('/home/instinct/video-publisher/var/project/tales/productions/conte16-navet-geant/v3test')
ref = 'hero-profil-dark-in.png'; cc.upload(Path('/home/instinct/animate-test/hero-profil.png'), ref)
txt = ('Edit Image 1. Keep exactly the same anime young man, the same face, hair, green t-shirt, blue jeans, grey shoes, the same side view facing right, the same standing pose, the same plain light grey background and the same size and position. '
       'Only change the shading: the far side leg (the one behind the near leg) and its shoe, and the far side arm, are in a clearly darker shade, as if in shadow (darker blue jeans, darker grey shoe, darker skin), while the near side leg and the near arm keep their normal bright colors. No new objects, no text.')
def say(m): print(time.strftime('%H:%M:%S'), m, flush=True)
for sd in [int(x) for x in sys.argv[1:]]:
    w = L.image_workflow(txt, sd, 'contes/essais-anime/hero-profil-dark-s%d' % sd, [ref])
    t = time.time(); out = cc.run_one(T / ('refdark-s%d.receipt.json' % sd), w, 'refdark-s%d' % sd, log=say)
    say('refdark s%d fini %.0fs %s' % (sd, time.time() - t, out))
