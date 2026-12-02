#!/usr/bin/env python3
"""3e passe : retours Malo 02/12 - p06 (priere sans raison), p07 (sceau rouge trop present),
p12 (genie invisible), p20 (scene avec le sultan) + nouvelle reference sultan."""
import sys, time, json
from pathlib import Path
sys.path.insert(0, '/home/instinct/video-publisher/scripts/tales')
sys.path.insert(0, '/home/instinct/video-publisher/src')
import importlib.util
spec = importlib.util.spec_from_file_location('L', '/home/instinct/video-publisher/scripts/tales/launcher.py')
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)
import comfy_client as cc

prod = Path('/home/instinct/video-publisher/var/project/tales/productions/conte17-pecheur-genie')
c = L.load(prod)
cid = c['id']
base = c['image_seed_base']
log = open(prod / 'journal-repairs.txt', 'a')
def say(m):
    s = time.strftime('%H:%M:%S ') + m
    print(s, flush=True); log.write(s + '\n'); log.flush()
def ref(k):
    return '%s-%s-reference.png' % (cid, k)
def run(name, text, seed, refs):
    t = time.time()
    out = cc.run_one(prod / ('%s-r3.receipt.json' % name), L.image_workflow(text, seed, 'contes/%s/%s-r3' % (cid, name), refs), name + '-r3', log=say)
    m = cc.first_file(out, '.png')
    say('%s r3: %d s -> %s' % (name, time.time() - t, L.COMFY_OUT / m['subfolder'] / m['filename']))

IDENT = {r['key']: r['identity'] for r in c['references']}
IDENT['sultan'] = 'a dignified sultan in an emerald and gold brocade robe and a white turban adorned with a ruby.'
def multi(keys, image):
    ids = ' '.join('Image %d is %s' % (n, IDENT[k]) for n, k in enumerate(keys, 1))
    return ('Use the reference images as the fixed visual identity and illustration style of the characters. %s '
            'Keep their exact design, colors and proportions. ' % ids) + c['style'] + ' ' + image
def single(key, image):
    return ('Use the reference as the fixed visual identity and illustration style for: %s '
            'Keep their exact design, colors and proportions. ' % IDENT[key]) + c['style'] + ' ' + image

# 1) nouvelle reference : le sultan (portrait, meme recette que stage_references)
sultan_prompt = ('Character portrait of a dignified sultan of the Arabian Nights, rich emerald and gold brocade robe, '
                 'white turban adorned with a glowing ruby and aigrette feather, short groomed black beard streaked with grey, '
                 'warm commanding eyes, seated on an ornate throne with red cushions in a palace hall, full body, warm light, no text.')
t = time.time()
out = cc.run_one(prod / 'ref-sultan-a.receipt.json', L.image_workflow(c['style'] + ' ' + sultan_prompt, base + 905, 'contes/%s/ref-sultan-a' % cid), 'ref-sultan-a', log=say)
m = cc.first_file(out, '.png')
say('ref-sultan-a: %d s -> %s' % (time.time() - t, L.COMFY_OUT / m['subfolder'] / m['filename']))
cc.upload(L.COMFY_OUT / m['subfolder'] / m['filename'], ref('sultan'))
say('sultan reference uploadee sous ' + ref('sultan'))

# 2) p06 : plus de priere, il hale son filet
p = next(x for x in c['plans'] if x['name'] == 'p06')
run('p06', multi(['pecheur', 'jarre'],
    'The old fisherman hauls his net hand over hand with effort, hopeful eyes on the meshes where the small sealed copper jar glints, '
    'sunbeam on the jar. He is pulling the rope, not praying: no joined hands, no prayer gesture. '
    'Exactly two subjects: the fisherman hauling his net, and the small copper jar glinting in the meshes. No text.'), base + 706, [ref('pecheur'), ref('jarre')])

# 3) p07 : le sceau rouge redevient un detail
p = next(x for x in c['plans'] if x['name'] == 'p07')
run('p07', single('jarre',
    'Close-up of wrinkled old hands lifting the lid of the small antique copper jar, a thin wisp of smoke beginning to curl from the opening, '
    'fine engravings visible, warm light. The red wax seal is a small discreet stamp on the lid, a minor detail, not the focus of the image. '
    'Only hands, no faces. No text.'), base + 707, [ref('jarre')])

# 4) p12 : le genie bien visible, apaise
p = next(x for x in c['plans'] if x['name'] == 'p12')
run('p12', multi(['pecheur', 'genie', 'jarre'],
    'The old fisherman stands calm and confident holding the small sealed copper jar under one arm, while the gigantic genie, '
    'appeased and no longer menacing, towers beside him listening attentively, ember eyes softened, arms slowly uncrossing. '
    'The genie is fully visible and fills the upper half of the frame. Sea and sky behind. '
    'Exactly two characters: the fisherman and the genie. No text.'), base + 712, [ref('pecheur'), ref('genie'), ref('jarre')])

# 5) p20 : scene du sultan dans son palais
p = next(x for x in c['plans'] if x['name'] == 'p20')
run('p20', multi(['pecheur', 'sultan'],
    'In an ornate palace hall with arches and hanging lamps, the sultan on his throne leans forward in wonder, while the old fisherman '
    'bows deeply before him; at the fisherman\'s feet a purse spills a heap of gold coins, and beside it a silver platter holds four '
    'gleaming fish: white, red, blue and yellow. Exactly two characters: the sultan and the fisherman. No text.'), base + 720, [ref('pecheur'), ref('sultan')])

say('PASS3 DONE')
