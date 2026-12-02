import sys, time
from pathlib import Path
sys.path.insert(0, '/home/instinct/video-publisher/scripts/tales'); sys.path.insert(0, '/home/instinct/video-publisher/src')
import importlib.util
spec = importlib.util.spec_from_file_location('L', '/home/instinct/video-publisher/scripts/tales/launcher.py')
L = importlib.util.module_from_spec(spec); spec.loader.exec_module(L)
import comfy_client as cc
prod = Path('/home/instinct/video-publisher/var/project/tales/productions/conte17-pecheur-genie')
c = L.load(prod); cid = c['id']
log = open(prod / 'journal-repairs.txt', 'a')
def say(m):
    s = time.strftime('%H:%M:%S ') + m; print(s, flush=True); log.write(s + '\n'); log.flush()
IDENT = {r['key']: r['identity'] for r in c['references']}
ids = 'Image 1 is %s Image 2 is %s' % (IDENT['pecheur'], IDENT['sultan'])
img = ("In an ornate palace hall with arches and hanging lamps, the sultan on his throne smiles warmly and broadly, delighted and amazed, "
       "while the old fisherman, standing before him, beams with a big joyful smile and happy bright eyes, bowing slightly; at the fisherman's feet a purse spills a heap of gold coins, "
       "and beside it a silver platter holds four gleaming fish: white, red, blue and yellow. Both characters clearly happy, smiling, cheerful faces. "
       "Exactly two characters: the sultan and the fisherman. No text.")
text = ('Use the reference images as the fixed visual identity and illustration style of the characters. %s Keep their exact design, colors and proportions. ' % ids) + c['style'] + ' ' + img
t = time.time()
out = cc.run_one(prod / 'p20-r4.receipt.json', L.image_workflow(text, c['image_seed_base'] + 820, 'contes/%s/p20-r4' % cid, ['%s-pecheur-reference.png' % cid, '%s-sultan-reference.png' % cid]), 'p20-r4', log=say)
m = cc.first_file(out, '.png'); say('p20 r4: %d s -> %s' % (time.time()-t, L.COMFY_OUT / m['subfolder'] / m['filename'])); say('PASS4 DONE')
