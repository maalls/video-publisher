#!/usr/bin/env python3
"""Cree/rafraichit la fiche de relecture pre-prod (images cles) d'un conte dans ~/feedback/<id>/ (v1).
usage: build_review.py <id_conte>   -- lit conte.json + pNN.receipt.json (sorties ComfyUI)."""
import json, os, re, subprocess, sys
from pathlib import Path
cid = sys.argv[1]
if (Path.home()/"feedback"/cid/"feedback.json").exists():
    sys.exit("REFUS: cette fiche a deja des retours de Malo. Utiliser new_version.py <id_conte> pour creer une nouvelle version (v2, v3...) au lieu d ecraser la page.")
prod = Path.home() / 'video-publisher/var/project/tales/productions' / cid
fb = Path.home() / 'feedback' / cid
OUT = Path(os.environ.get('COMFY_OUTPUT', '/home/malo/ComfyUI/output'))
c = json.load(open(prod / 'conte.json'))
sents = []
for sg in c['narration']['segments']:
    sents += [x for x in re.split(r'(?<=[.!?])\s+', sg.strip()) if x]
(fb / 'thumbs').mkdir(parents=True, exist_ok=True); (fb / 'images').mkdir(exist_ok=True)
plans = []
for p in c['plans']:
    pid = p['name']; a, b = p['phrases']
    r = prod / (pid + '.receipt.json')
    outs = json.load(open(r)).get('outputs') if r.exists() else None
    if not outs:
        print('image manquante', pid); continue
    m = next(x for n in outs.values() for x in n.get('images', []))
    src = OUT / m['subfolder'] / m['filename']
    subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-i', str(src), '-vf', 'scale=1024:-1', '-q:v', '3', '%s/images/%s-0.jpg' % (fb, pid)], check=True)
    subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-i', str(src), '-frames:v', '1', '-vf', 'scale=320:-1', '-q:v', '4', '%s/thumbs/%s.jpg' % (fb, pid)], check=True)
    plans.append({'id': pid, 'start': 0.0, 'end': 0.0, 'etat': 'a_revalider', 'lignes': sents[a - 1:b],
                  'prompt_image': p.get('image'), 'prompt_anim': p.get('motion'), 'images': [{'label': 'v1'}]})
notes = "Images cles avant animation (pre-prod). Script complet: " + ' '.join('[%d] %s' % (i + 1, s) for i, s in enumerate(sents))
json.dump({'id': c['id'], 'titre': c['title'], 'duree': 0.0, 'video': None, 'mode': 'preprod', 'notes': notes, 'plans': plans},
          open(fb / 'meta.json', 'w'), ensure_ascii=False, indent=1)
print(cid, len(plans), '/', len(c['plans']), 'plans dans la fiche')
