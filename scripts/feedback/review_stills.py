#!/usr/bin/env python3
"""Publish a numbered image-and-script review without creating or approving animation."""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tales'))
import launcher
import stills_gate
import story_ending


def prepare(prod, feedback, version):
    c=launcher.load(prod); st=launcher.load_state(prod)
    issues=story_ending.problems(c)
    if issues:
        raise SystemExit(' '.join(issues))
    snap=launcher.stills_snapshot(c,prod,st)
    snap['version']=version
    root=feedback/c['id']
    root.mkdir(parents=True,exist_ok=True)
    final=root if version==1 else root/f'v{version}'
    if version==1 and (root/'meta.json').exists() or version>1 and final.exists():
        raise SystemExit('Review version already exists; use a new version')
    with tempfile.TemporaryDirectory(dir=root,prefix='.stills-') as tmp:
        staging=Path(tmp)
        (staging/'thumbs').mkdir(); (staging/'images').mkdir()
        rows=[]
        for plan in snap['plans']:
            key=plan['id']; img=launcher.image_file(c,plan['image'])
            for filename,width in [(staging/'thumbs'/f'{key}.jpg',320),(staging/'images'/f'{key}-0.jpg',1024)]:
                subprocess.run(['ffmpeg','-nostdin','-v','error','-i',str(img),'-frames:v','1','-vf',f'scale={width}:-1','-q:v','3',str(filename)],check=True)
            rows.append(dict(id=key,start=0,end=0,etat='a_revalider',lignes=plan['text'],images=[dict(label='Morale en voix off, sans texte à l’écran' if story_ending.is_moral(c['plans'][len(rows)]) else 'Image clé')]))
        current=launcher.stills_snapshot(c,prod,st)
        assert {k:v for k,v in snap.items() if k!='version'}==current
        (staging/'meta.json').write_text(json.dumps(dict(id=c['id'],titre=c['title'],mode='preprod',duree=0,video=None,notes='Images clés et texte à valider avant animation. Aucun plan n’a été animé.',plans=rows),ensure_ascii=False,indent=2))
        if version>1: final.mkdir(exist_ok=False)
        for name in ['thumbs','images','meta.json']:
            (staging/name).rename(final/name)
        (prod/'stills-review.json').write_text(json.dumps(current,ensure_ascii=False,indent=2))
    print(f'Review {version}, {len(rows)} plans, SHA-256 {stills_gate.digest(prod/"stills-review.json")}')


def approve(prod, expected, evidence):
    review=prod/'stills-review.json'
    assert len(evidence.strip())>=10 and stills_gate.digest(review)==expected,'Use the exact review SHA and explicit evidence'
    current=launcher.stills_snapshot(launcher.load(prod),prod,launcher.load_state(prod))
    assert current==json.loads(review.read_text()),'Review is stale'
    target=prod/'stills-approved.json'
    if target.exists():
        old=json.loads(target.read_text())['review_sha256']
        assert old!=expected and len(old)==64
        archive=prod/f'stills-approved-{old}.json'
        assert not archive.exists()
        target.rename(archive)
    with (prod/'stills-approved.json').open('x') as f:
        json.dump(dict(review_sha256=expected,evidence=evidence),f,ensure_ascii=False,indent=2)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('production',type=Path)
    sub=p.add_subparsers(dest='cmd',required=True)
    r=sub.add_parser('prepare'); r.add_argument('--feedback-root',type=Path,default=Path.home()/'feedback');r.add_argument('--version',type=int,default=1)
    a=sub.add_parser('approve');a.add_argument('--review-sha256',required=True);a.add_argument('--evidence',required=True)
    args=p.parse_args()
    if args.cmd=='prepare': prepare(args.production,args.feedback_root,args.version)
    else: approve(args.production,args.review_sha256,args.evidence)
