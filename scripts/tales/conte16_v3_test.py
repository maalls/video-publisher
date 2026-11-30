"""Test conte16 v3: ref navet (4 candidats) puis chaine p07->p09 par edition du plan precedent."""
import json, sys, time
from pathlib import Path
sys.path.insert(0, '/home/instinct/video-publisher/scripts/tales')
import launcher as L
import comfy_client as cc
prod = Path('/home/instinct/video-publisher/var/project/tales/productions/conte16-navet-geant')
c = L.load(prod)
cid = c['id']
T = prod / 'v3test'; T.mkdir(exist_ok=True)
log = open(T / 'journal.txt', 'a')
def say(m):
    s = time.strftime('%H:%M:%S ') + m; print(s, flush=True); log.write(s + '\n'); log.flush()
def run(name, wf):
    t = time.time()
    out = cc.run_one(T / (name + '.receipt.json'), wf, name, log=say)
    m = cc.first_file(out, '.png')
    p = L.COMFY_OUT / m['subfolder'] / m['filename']
    say('%s fini en %d s -> %s' % (name, time.time() - t, p))
    return p
NAVET = ('A single giant Russian turnip growing in the ground, shown full length: a big round-oblong white bulb with a soft violet-purple blush '
         'on its upper shoulders, half buried in dark soil, thick root tip at the bottom, a crown of large green leaves on top. '
         'Natural turnip colors: white and pale violet, never red, never orange, not a carrot, not a ball. Alone, plain cream paper background, no character, no text.')
cands = []
for k in range(4):
    cands.append(run('navet-cand%d' % (k + 1), L.image_workflow(c['style'] + ' ' + NAVET, 20261690 + k, 'contes/%s/v3test-navet%d' % (cid, k + 1))))
json.dump([str(x) for x in cands], open(T / 'navet-cands.json', 'w'))
nav = cands[0]
cc.upload(nav, '%s-navet-reference.png' % cid)
SCENE = ('Wide fixed shot, side view, vertical storybook scene in a sunny Russian vegetable garden with a wooden fence and a small izba in the background. '
         'On the far LEFT of the frame the giant white-violet turnip stands planted in the ground with its green leaves, much taller than a person. '
         'A single line of characters on the right of the turnip all face left toward it and pull, leaning back, each one gripping the waist of the one in front, in this order from the turnip: ')
ids = lambda k: next(x for x in c['references'] if x['key'] == k)['identity']
def ref(k): return '%s-%s-reference.png' % (cid, k)
p7 = run('p07', L.image_workflow('Image 1 is %s Image 2 is the giant turnip. Keep their exact design, colors and proportions. ' % ids('vieux') + c['style'] + ' ' + SCENE +
    'ONLY the old peasant (Image 1) pulling the leaves of the turnip (Image 2) with both hands. Exactly one person in the picture. No text.',
    20261707, 'contes/%s/v3test-p07' % cid, [ref('vieux'), ref('navet')]))
prev = p7
for n, (key, who, behind) in enumerate([('vieille', 'the grandmother in the blue headscarf', 'the old peasant'),
                                        ('petite', 'the little girl with two braids', 'the grandmother')], 8):
    cc.upload(prev, '%s-v3test-prev.png' % cid)
    txt = ('Image 1 is a wide storybook scene of characters pulling a giant turnip. Image 2 is %s Keep Image 1 EXACTLY as it is: same background, same framing, same turnip on the left, '
           'same people in the same positions and poses. Only ADD %s (Image 2) at the end of the line, directly behind %s, holding his or her waist and leaning back to pull. '
           'Nobody else is added or removed. Same hand-drawn watercolor style. No text.') % (ids(key), who, behind)
    prev = run('p%02d' % n, L.image_workflow(txt, 20261707 + n, 'contes/%s/v3test-p%02d' % (cid, n), ['%s-v3test-prev.png' % cid, ref(key)]))
say('TERMINE')
