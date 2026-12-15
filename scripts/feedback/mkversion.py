#!/usr/bin/env python3
"""Cree une nouvelle version de relecture d'un conte dans ~/feedback/<conte>/vN/.
usage: mkversion.py <conte_dir_prod> <feedback_dir_conte> <N> <video.mp4> (--log launcher.log | --parts 4.4,7.9,...) --changed p01,p02 [--notes "..."] [--refait p01="texte" ...]
Un plan est 'a_revalider' s'il est dans --changed ou si Malo l'a marque a refaire/commente dans la version precedente; sinon 'valide' (ok et inchange)."""
import argparse, json, os, re, subprocess
ap = argparse.ArgumentParser()
ap.add_argument('prod'); ap.add_argument('fb'); ap.add_argument('n', type=int); ap.add_argument('video', nargs='?', default='')
ap.add_argument('--mode', choices=['postprod', 'preprod'], default='postprod'); ap.add_argument('--images-json', help='{"p01": [{"path": "/x.png", "label": "v3"}, ...]} images cles par plan (carousel)')
ap.add_argument('--log'); ap.add_argument('--parts'); ap.add_argument('--changed', default='')
ap.add_argument('--notes', default=''); ap.add_argument('--refait', action='append', default=[])
a = ap.parse_args()
if a.video:
    a.video = os.path.abspath(a.video)  # chemin absolu : le serveur de relecture resout depuis son propre dossier (sinon 404)
c = json.load(open(a.prod + '/conte.json')); ev = json.load(open(a.prod + '/subtitle-events.json')); ev = ev if isinstance(ev, list) else ev['events']
PRE = a.mode == 'preprod'
if PRE: P = [0.0] * len(c['plans'])
elif a.parts: P = [float(x) for x in a.parts.split(',')]
else:
    txt = open(a.log).read(); m = re.findall(r"parts \[([^\]]+)\]", txt)
    P = [float(x) for x in m[-1].split(',')]
assert len(P) == len(c['plans']), (len(P), len(c['plans']))
b = [0.0]; cum = 1.0
for x in P: cum += x; b.append(round(cum, 2))
F = a.fb + '/v%d' % a.n; os.makedirs(F + '/thumbs', exist_ok=True)
prev = a.fb if a.n == 2 else a.fb + '/v%d' % (a.n - 1)
pf = json.load(open(prev + '/feedback.json')) if os.path.exists(prev + '/feedback.json') else {'plans': {}}
changed = set(x for x in a.changed.split(',') if x)
refait = dict(r.split('=', 1) for r in a.refait)
dur = 0.0 if not a.video else float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a.video]))
PM = prev + '/meta.json'
PL = {x['id']: x.get('lignes', []) for x in json.load(open(PM))['plans']} if PRE and os.path.exists(PM) else {}
plans = []
CP = {x['name'] for x in c['plans']}
IM = json.load(open(a.images_json)) if a.images_json else {}
for i, p in enumerate(c['plans']):
    pid = p['name']; q = pf['plans'].get(pid, {})
    rev = pid in changed or q.get('status') == 'refaire'
    d = {'id': pid, 'start': b[i], 'end': b[i + 1], 'etat': 'a_revalider' if rev else 'valide'}
    d['lignes'] = PL.get(pid, []) if PRE else [e['text'] for e in ev if d['start'] <= e['start'] + 1.0 < d['end']]
    if PRE: d['start'] = d['end'] = 0.0
    if PRE and not os.path.exists(a.prod + '/subtitle-events.json'): pass
    if pid in refait: d['refait'] = refait[pid]
    if pid in CP: d.update({k: v for k, v in (('prompt_image', p.get('image')), ('prompt_anim', p.get('motion'))) if v})
    plans.append(d)
    ims = IM.get(pid, [])
    if ims:
        os.makedirs(F + '/images', exist_ok=True)
        for k, im in enumerate(ims):
            subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-i', im['path'], '-vf', 'scale=1024:-1', '-q:v', '3', '%s/images/%s-%d.jpg' % (F, pid, k)], check=True)
        d['images'] = [{'label': im.get('label', '')} for im in ims]
    if PRE:
        assert ims, 'pre-prod: aucune image pour ' + pid
        subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-i', ims[-1]['path'], '-frames:v', '1', '-vf', 'scale=320:-1', '-q:v', '4', F + '/thumbs/' + pid + '.jpg'], check=True)
        continue
    mid = (d['start'] + d['end']) / 2
    subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-ss', str(mid), '-i', a.video, '-frames:v', '1', '-vf', 'scale=320:-1', '-q:v', '4', F + '/thumbs/' + pid + '.jpg'], check=True)
json.dump({'id': c['id'], 'titre': c['title'], 'duree': round(dur, 2), 'video': a.video or None, 'mode': a.mode, 'notes': a.notes, 'plans': plans}, open(F + '/meta.json', 'w'), ensure_ascii=False, indent=1)
print('v%d' % a.n, sum(1 for p in plans if p['etat'] == 'a_revalider'), 'a revalider,', sum(1 for p in plans if p['etat'] == 'valide'), 'deja valides')
