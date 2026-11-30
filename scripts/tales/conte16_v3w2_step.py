"""Essai conte16 v3 corrige: une etape de la chaine. usage: step.py p07|p08|p09 PREV|- seed1 [seed2]. Navet n2 par defaut."""
import json, sys, time
from pathlib import Path
sys.path.insert(0, '/home/instinct/video-publisher/scripts/tales')
import launcher as L, comfy_client as cc
prod = Path('/home/instinct/video-publisher/var/project/tales/productions/conte16-navet-geant'); T = prod / 'v3test'
c = L.load(prod); cid = c['id']
log = open(T / 'journal.txt', 'a')
def say(m):
    s = time.strftime('%H:%M:%S ') + m; print(s, flush=True); log.write(s + '\n'); log.flush()
name, prev, seeds = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3:]]
ids = lambda k: next(x for x in c['references'] if x['key'] == k)['identity']
ref = lambda k: '%s-%s-reference.png' % (cid, k)
cands = json.load(open(T / 'navet-cands-root.json')); cc.upload(Path(cands[1]), '%s-navet-reference.png' % cid)
ENV = ('VERY WIDE fixed side-view storybook shot, camera far away, of a sunny Russian vegetable garden with a wooden fence and a small izba on a hill. '
       'On the far LEFT edge the giant white-violet turnip (Image 2) is planted in the soil: the turnip is buried deep in the soil like a real planted vegetable: the ground level is at the UPPER SHOULDER of the bulb, so only the top quarter of the white-violet bulb (its violet crown) emerges from flat earth, and the lower three quarters are hidden underground. No hole, no pit, no crater around it, the soil is flat and level against the bulb. Above it grows the tall crown of big green leaves. The turnip takes about one quarter of the picture width. '
       'The whole right two thirds of the picture is an empty field and a plain empty grassy path: NOBODY is there, no people at all, no children, no animals, no crowd. ')
if name == 'p07':
    txt = ('Image 1 is %s Image 2 is the giant turnip. Keep their exact design, colors and proportions. ' % ids('vieux') + c['style'] + ' ' + ENV +
           'Exactly ONE human in the whole picture: the old peasant (Image 1) standing right next to the turnip, in side view facing left, drawn SMALL in an extreme wide shot: his whole body from hat to boots fits in only one third of the picture height, gripping with both hands the leaves that grow out of the top of THE planted turnip itself (Image 2): his hands hold that very tuft of stems, and there is ONE single tuft of leaves in the whole picture, no second bunch of leaves, no other turnip. He leans back to pull, facing left. '
           'There is nobody else in the whole picture: no other man, no woman, no child, no animal. Empty garden behind him. No text.')
    refs = [ref('vieux'), ref('navet')]
else:
    who, behind, existing, n = {'p08': ('vieille', 'the old peasant', '1 (the old peasant)', 1), 'p09': ('petite', 'the grandmother', '2 (the old peasant, then the grandmother in the blue headscarf)', 2)}[name][:4] if False else None, None, None, None
    spec = {'p08': ('vieille', 'the grandmother in the blue headscarf, round face, white apron', 'the old peasant', 'ONE person (the old peasant)', 'two'),
            'p09': ('petite', 'the little girl with two long braids, yellow headscarf and red dress', 'the grandmother', 'TWO persons (the old peasant in front, the grandmother behind him)', 'three')}[name]
    k, desc, behind, existing, total = spec
    cc.upload(Path(prev), '%s-v3test-prev.png' % cid)
    txt = ('Image 1 is a wide storybook scene. Image 2 is %s Keep Image 1 EXACTLY unchanged: same garden, same framing, same turnip on the left, same existing characters in the same positions and poses. '
           'Currently there are %s and nobody else. ADD exactly ONE new person: %s (Image 2), placed directly behind %s on his or her right side, holding that person by the waist with both arms and leaning back to pull, facing left. '
           'After the change there must be exactly %s humans in total, all in one single line, and every existing character must still be visible. Same hand-drawn watercolor style. There is still only ONE tuft of leaves (the planted turnip one), nobody holds a separate bunch of leaves, and only ONE turnip. No text.' + (' The picture has an empty cream margin on the right and at the top: extend the garden, sky, fence and field into it and put the new person in the right part, so all three humans are fully visible, the grandmother stays between the old peasant and the girl.' if name == 'p09' else '')) % (ids(k), existing, desc, behind, total)
    refs = ['%s-v3test-prev.png' % cid, ref(k)]
for sd in seeds:
    t = time.time()
    out = cc.run_one(T / ('%s-s%d.receipt.json' % (name, sd)), L.image_workflow(txt, sd, 'contes/%s/v3w-%s-s%d' % (cid, name, sd), refs), '%s-s%d' % (name, sd), log=say)
    m = cc.first_file(out, '.png'); say('%s seed %d: %d s -> %s' % (name, sd, time.time() - t, L.COMFY_OUT / m['subfolder'] / m['filename']))
