# Inpainting masque Qwen-Image-Edit 2511 : regenere seulement la zone du masque (bas du bulbe), le reste est recopie tel quel.
import sys, time, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import launcher as L, comfy_client as cc
label, prev, maskf = sys.argv[1], sys.argv[2], sys.argv[3]
seeds = [int(x) for x in sys.argv[4:]]
cid = 'conte16-navet-geant'
T = Path('/home/instinct/video-publisher/var/project/tales/productions/conte16-navet-geant/v3test')
ref = '%s-v3w-inp-%s.png' % (cid, label); mk = '%s-v3w-inpmask-%s.png' % (cid, label)
cc.upload(Path(prev), ref); cc.upload(Path(maskf), mk)
ovl = None
if os.environ.get('OVL'):
    ovl = '%s-v3w-ovl-%s.png' % (cid, label); cc.upload(Path(os.environ['OVL']), ovl)
txt = os.environ.get('TXT') or ('Edit Image 1. Repaint only the masked area at the base of the giant turnip: the turnip is rooted in flat cultivated soil, '
       'the lower part of the bulb disappears into dark brown garden earth with a soft irregular edge and a few grass tufts, same hand-drawn watercolor style as the rest. '
       'Only the top third (white with violet) stays visible. No pit, no pot, no mound, no nest. No text.')
def wf(sd):
    w = L.image_workflow(txt, sd, 'contes/%s/v3w-inp-%s-s%d' % (cid, label, sd), [ref] + ([ovl] if ovl else []) + ([os.environ['REF2']] if os.environ.get('REF2') else []))
    w['20'] = {'class_type': 'VAEEncode', 'inputs': {'pixels': ['12', 0], 'vae': ['3', 0]}}
    w['21'] = {'class_type': 'LoadImageMask', 'inputs': {'image': mk, 'channel': 'red'}}
    w['22'] = {'class_type': 'SetLatentNoiseMask', 'inputs': {'samples': ['20', 0], 'mask': ['21', 0]}}
    w['9']['inputs'].update(latent_image=['22', 0], denoise=float(os.environ.get('DENOISE','0.95')))
    w['23'] = {'class_type': 'ImageCompositeMasked', 'inputs': {'destination': ['12', 0], 'source': ['10', 0], 'x': 0, 'y': 0, 'resize_source': False, 'mask': ['21', 0]}}
    w['11']['inputs']['images'] = ['23', 0]
    return w
def say(m): print(time.strftime('%H:%M:%S'), m, flush=True)
for sd in seeds:
    t = time.time()
    out = cc.run_one(T / ('inp-%s-s%d.receipt.json' % (label, sd)), wf(sd), 'inp-%s-s%d' % (label, sd), log=say)
    say('inp s%d fini %.0fs %s' % (sd, time.time() - t, out))
