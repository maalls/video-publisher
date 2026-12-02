#!/usr/bin/env python3
"""Cree une NOUVELLE version (vN) de la fiche de relecture pre-prod d'un conte, sans toucher aux versions precedentes.
usage: new_version.py <id_conte> [--also p03,p05] [--notes "..."] [--refait p20="texte"]
- N = derniere version + 1 (v1 = dossier du conte, vN = sous-dossier vN/).
- Plans a revalider = ceux que Malo a marques 'a refaire' dans la version precedente + --also. Les autres: 'valide'.
- Les images viennent des recus courants pNN.receipt.json. La page affiche, pour chaque plan a revalider, l'ancienne image,
  son ancien commentaire et ses notes vocales, puis la nouvelle image avec des champs vierges (nouveau feedback.json absent)."""
import argparse, json, os, re, subprocess
from pathlib import Path
ap = argparse.ArgumentParser(); ap.add_argument('cid'); ap.add_argument('--also', default=''); ap.add_argument('--notes', default=''); ap.add_argument('--refait', action='append', default=[])
a = ap.parse_args()
cid = a.cid
prod = Path.home() / 'video-publisher/var/project/tales/productions' / cid
fb = Path.home() / 'feedback' / cid
OUT = Path(os.environ.get('COMFY_OUTPUT', '/home/malo/ComfyUI/output'))
vs = [1] + sorted(int(p.name[1:]) for p in fb.glob('v*') if re.fullmatch(r'v\d+', p.name) and (p / 'meta.json').is_file())
prev_n = vs[-1]; n = prev_n + 1
prev = fb if prev_n == 1 else fb / ('v%d' % prev_n)
F = fb / ('v%d' % n)
assert not F.exists(), 'existe deja'
pf = json.load(open(prev / 'feedback.json')) if (prev / 'feedback.json').exists() else {'plans': {}}
c = json.load(open(prod / 'conte.json'))
sents = []
for sg in c['narration']['segments']:
    sents += [x for x in re.split(r'(?<=[.!?])\s+', sg.strip()) if x]
also = set(x for x in a.also.split(',') if x); refait = dict(r.split('=', 1) for r in a.refait)
(F / 'thumbs').mkdir(parents=True); (F / 'images').mkdir()
plans = []
for p in c['plans']:
    pid = p['name']; s, e = p['phrases']
    rc = prod / (pid + '.receipt.json'); outs = json.load(open(rc)).get('outputs')
    m = next(x for nn in outs.values() for x in nn.get('images', []))
    src = OUT / m['subfolder'] / m['filename']
    subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-i', str(src), '-vf', 'scale=1024:-1', '-q:v', '3', '%s/images/%s-0.jpg' % (F, pid)], check=True)
    subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-i', str(src), '-frames:v', '1', '-vf', 'scale=320:-1', '-q:v', '4', '%s/thumbs/%s.jpg' % (F, pid)], check=True)
    rev = pid in also or pf['plans'].get(pid, {}).get('status') == 'refaire'
    d = {'id': pid, 'start': 0.0, 'end': 0.0, 'etat': 'a_revalider' if rev else 'valide', 'lignes': sents[s - 1:e],
         'prompt_image': p.get('image'), 'prompt_anim': p.get('motion'), 'images': [{'label': 'v%d' % n}]}
    if pid in refait: d['refait'] = refait[pid]
    plans.append(d)
notes = a.notes or ("Version %d : tes retours de la v%d sont integres. Pour chaque plan a revalider tu vois l'ancienne image, ta remarque et ta note vocale, puis la nouvelle image." % (n, prev_n))
json.dump({'id': c['id'], 'titre': c['title'], 'duree': 0.0, 'video': None, 'mode': 'preprod', 'notes': notes, 'plans': plans}, open(F / 'meta.json', 'w'), ensure_ascii=False, indent=1)
print('v%d' % n, sum(p['etat'] == 'a_revalider' for p in plans), 'a revalider,', sum(p['etat'] == 'valide' for p in plans), 'valides ->', F)
