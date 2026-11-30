"""Chaine cumulative conte16 v3x depuis le navet pose. usage: chain.py p07..p12 PREV seed [seed...]
p07: image 1 = decor+navet (navet-pose), image 2 = fiche du vieux. Ensuite image 1 = plan precedent, image 2 = fiche du nouveau personnage."""
import sys, time
from pathlib import Path
sys.path.insert(0, '/home/instinct/video-publisher/scripts/tales')
import launcher as L, comfy_client as cc
prod = Path('/home/instinct/video-publisher/var/project/tales/productions/conte16-navet-geant'); T = prod / 'v3test'
c = L.load(prod); cid = c['id']
name, prev, seeds = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3:]]
ids = lambda k: next(x for x in c['references'] if x['key'] == k)['identity']
ref = lambda k: '%s-%s-reference.png' % (cid, k)
def say(m): print(time.strftime('%H:%M:%S'), m, flush=True)
cc.upload(Path(prev), '%s-v3x-prev-%s.png' % (cid, name))
P = '%s-v3x-prev-%s.png' % (cid, name)
CHAIN = [('p07', 'vieux', 'the old peasant', None, 'ONE'), ('p08', 'vieille', 'the grandmother', 'the old peasant', 'TWO'), ('p09', 'petite', 'the little girl', 'the grandmother', 'THREE'),
         ('p10', 'chien', 'the dog', 'the little girl', 'FOUR'), ('p11', 'chat', 'the cat', 'the dog', 'FIVE'), ('p12', 'souris', 'the mouse', 'the cat', 'SIX')]
k = [x[0] for x in CHAIN].index(name); _, key, who, behind, total = CHAIN[k]
order = ['the old peasant', 'the grandmother', 'the little girl', 'the dog', 'the cat', 'the mouse']
present = ', '.join(order[:k]) if k else 'nobody'
if name == 'p07':
    txt = ('Image 1 is a wide storybook scene: a flat plowed field with a giant white and violet turnip on the left, rooted in the ground with only its top third visible, and one single tuft of big green leaves. Image 2 is %s Keep Image 1 EXACTLY unchanged: same field, same sky, same turnip, same framing. '
           'ADD exactly ONE character: the old peasant (Image 2), standing on the field directly to the right of the turnip, in side view facing left, gripping with both hands the leaves of THE planted turnip itself: his hands hold that very single tuft of stems, he leans back to pull. '
           'There is only ONE turnip and ONE tuft of leaves in the whole picture, nobody else, no other person, no animal. Same hand-drawn watercolor style. No text.') % ids(key)
else:
    txt = ('Image 1 is a wide storybook scene. Image 2 is %s Keep Image 1 EXACTLY unchanged: same field, same framing, the same turnip on the left (still rooted, same size), and the same existing characters in the same positions and poses. '
           'Currently the characters present are: %s, in one horizontal line going to the right, and nobody else. ADD exactly ONE new character: %s (Image 2), placed directly behind %s, on the right of %s, in the same horizontal line, holding on to %s and leaning back to pull, facing left. '
           'After the change there must be exactly %s characters in total, all in one single horizontal line, every existing character still fully visible. Nothing else changes: still ONE turnip, ONE tuft of leaves, nobody holds a separate bunch of leaves. Same hand-drawn watercolor style. No text.') % (ids(key), present, who, behind, behind, behind, total)
refs = [P, ref(key)]
for sd in seeds:
    t = time.time()
    out = cc.run_one(T / ('x-%s-s%d.receipt.json' % (name, sd)), L.image_workflow(txt, sd, 'contes/%s/v3x-%s-s%d' % (cid, name, sd), refs), 'x-%s-s%d' % (name, sd), log=say)
    m = cc.first_file(out, '.png'); say('%s seed %d: %d s -> %s' % (name, sd, time.time() - t, L.COMFY_OUT / m['subfolder'] / m['filename']))
