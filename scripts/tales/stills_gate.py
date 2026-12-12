"""Hash-bound approval for the key stills and their exact narration."""
import hashlib
import json
import re
from pathlib import Path


def required(c):
    episode = re.match(r'conte(\d+)(?:-|$)', c['id'])
    return c.get('stills_review_required') is True or bool(episode and int(episode[1]) >= 31)


def digest(p):
    with Path(p).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def snapshot(prod, c, items, resolve):
    sentences = [x for part in c['narration']['segments'] for x in re.split(r'(?<=[.!?…]) ', part) if x.strip()]
    review_fields = {k: c.get(k) for k in ('id','style','references','story_beats','narration','plans')}
    content_hash = hashlib.sha256(json.dumps(review_fields, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    return {'content_sha256': content_hash, 'plans': [
        {'id': p['name'], 'image': img, 'sha256': digest(resolve(c, img)), 'text': sentences[p['phrases'][0]-1:p['phrases'][1]]}
        for _, p, img, _ in items
    ]}


def verify(prod, current):
    base = Path(prod)
    review = json.loads((base/'stills-review.json').read_text())
    approval = json.loads((base/'stills-approved.json').read_text())
    if review != current or approval.get('review_sha256') != digest(base/'stills-review.json') or len(approval.get('evidence','').strip()) < 10:
        raise ValueError('Images ou texte modifies depuis la relecture ; presenter la nouvelle version et obtenir un nouveau feu vert.')
