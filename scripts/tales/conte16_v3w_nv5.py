# Navet de depart v4 : texte seul, champ plat. V1 et V4.
import sys, time
from pathlib import Path
sys.path.insert(0, '/home/instinct/video-publisher/scripts/tales')
import launcher as L, comfy_client as cc
prod = Path('/home/instinct/video-publisher/var/project/tales/productions/conte16-navet-geant'); T = prod / 'v3test'; c = L.load(prod); cid = c['id']
V0 = {'V1': ('A wide fixed side view of a flat cultivated vegetable field with neat rows of small green lettuces, seen at eye level. On the far left stands one giant Russian turnip growing in the same flat field like the lettuces: only its top third is visible above the ground, white with a violet-purple blush, with a tall crown of large green leaves in one single tuft. The ground around it is perfectly level, the same brown garden soil as the lettuce rows, no mound, no hole, no pit, no pot, no nest. Blue sky, small wooden house on a gentle hill, wooden fence far behind. No characters, no text.'),
     'V4': ('Wide fixed side view of a sunny flat vegetable field with lettuce rows, a fence, a hill with a small wooden house. The giant turnip is on the far left, rooted in the flat field, only its top third (white with violet) above the ground, one tuft of large green leaves. The whole right two thirds of the picture is empty field and path, ready for characters to be added later, standing in a horizontal line. Flat ground, no mound, no hole, no pot. No characters, no text.')}
V = {'V5': ('Wide fixed side view, flat horizon at one third of the picture, in a sunny flat vegetable field. The rows of small green lettuces run parallel to the picture plane, left to right, in straight horizontal lines, no perspective. A fence, a gentle hill with a small wooden house far behind. The giant turnip is on the far left, rooted in the flat field like an ordinary vegetable: only its top third (white with violet) above the ground, one single tuft of large green leaves. The turnip has NO face, NO eyes, NO mouth, NO cheeks. The whole right two thirds of the picture is empty field and path, ready for characters to be added later in a horizontal line. Flat ground, no mound, no hole, no pit, no pot. No characters, no text.')}
def say(m): print(time.strftime('%H:%M:%S'), m, flush=True)
for name, sd in [('V5', 20262121), ('V5', 20262122), ('V5', 20262123), ('V5', 20262124)]:
    t = time.time()
    o = cc.run_one(T / ('nv4-%s-s%d.receipt.json' % (name, sd)), L.image_workflow(c['style'] + ' ' + V[name], sd, 'contes/%s/v3w-nv4-%s-s%d' % (cid, name, sd)), 'nv4-%s-s%d' % (name, sd), log=say)
    say('nv4 %s s%d fini %.0fs' % (name, sd, time.time() - t))
