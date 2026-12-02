#!/usr/bin/env python3
# Master v1 conte16 : Ken Burns sur les 21 images validees (page v6), zero re-animation.
# Mouvement de camera tres leger (zoom 1.00->1.08 ou inverse), aucun pixel invente.
import json, sys, time
from pathlib import Path
sys.path.insert(0, '/home/instinct/video-publisher/scripts/tales')
import launcher as L
import montage_generic as mg

PROD = Path('/home/instinct/video-publisher/var/project/tales/productions/conte17-pecheur-genie')
V2IMG = Path('/home/instinct/feedback/conte17-pecheur-genie/v2/images')
FPS = 24
INTRO, OUTRO = mg.INTRO, mg.OUTRO

def say(m): print(time.strftime('%H:%M:%S'), m, flush=True)

def kb_segment(img, target, dest, zoom_in):
    D = max(1, round(target * FPS))
    z = '1+0.08*on/%d' % D if zoom_in else '1.08-0.08*on/%d' % D
    mg.ff(['-loop', '1', '-i', str(img),
           '-vf', "scale=1408:1664,zoompan=z='%s':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=%d:s=704x832:fps=%d" % (z, D, FPS),
           '-t', '%.8f' % target, '-an', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', str(dest)])
    d = mg.duration(dest)
    assert abs(d - target) < 0.045, (dest, d, target)

def picture_kb(root, conte, version, endcard_dir):
    n_seg = len(conte['narration']['segments'])
    wavs = [root / 'voix' / ('voix-%02d.wav' % i) for i in range(1, n_seg + 1)]
    voice_end = INTRO + sum(mg.duration(p) for p in wavs)
    total = voice_end + OUTRO
    shots = [p['phrases'] for p in conte['plans']]
    n = len(shots)
    endc = Path(endcard_dir)
    ph = json.loads((root / 'voix' / 'phrases.json').read_text())
    bnd = []
    for k in range(n - 1):
        last = ph[shots[k][1] - 1]
        nxt = ph[shots[k + 1][0] - 1]
        bnd.append((last['start'] + last['duration'] + nxt['start']) / 2)
    edges = [INTRO] + bnd + [voice_end]
    parts = [edges[i + 1] - edges[i] for i in range(n)]
    print('parts', [round(x, 2) for x in parts], flush=True)
    mg.make_ass(root)
    segs = root / 'segments'
    segs.mkdir(exist_ok=True)
    meta = json.loads(Path('/home/instinct/feedback/conte17-pecheur-genie/v2/meta.json').read_text())
    for i, p in enumerate(meta['plans']):
        pid = p['id']
        klast = len(p['images']) - 1
        img = V2IMG / ('%s-%d.jpg' % (pid, 0))
        assert img.is_file(), img
        tail = INTRO if i == 0 else OUTRO if i == n - 1 else 0
        target = parts[i] + (.25 if i in (0, n - 1) else .5) + tail
        dest = segs / ('seg-%02d.mp4' % (i + 1))
        kb_segment(img, target, dest, zoom_in=(i % 2 == 0))
        say('seg-%02d %s %.2fs %s' % (i + 1, pid, target, 'zoom-in' if i % 2 == 0 else 'zoom-out'))
    args = []
    for i in range(n):
        args += ['-i', segs / ('seg-%02d.mp4' % (i + 1))]
    args += ['-i', endc / 'endcard.mp4']
    filters, cum = [], INTRO
    for i in range(n - 1):
        cum += parts[i]
        left = '[0:v]' if i == 0 else '[x%d]' % i
        filters.append('%s[%d:v]xfade=transition=fade:duration=0.5:offset=%.8f[x%d]' % (left, i + 1, cum - .25, i + 1))
    filters.append('[x%d]subtitles=%s[s]' % (n - 1, root / 'sous-titres.ass'))
    filters.append('[%d:v]fps=24,fade=t=in:st=0:d=0.5,fade=t=out:st=%.8f:d=1[card]' % (n, mg.CARD_DUR - 1))
    filters.append('[s][card]concat=n=2:v=1:a=0[v]')
    full = total + mg.CARD_DUR
    mg.ff(args + ['-filter_complex_threads', '1', '-filter_complex', ';'.join(filters), '-map', '[v]', '-an',
               '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-t', full, root / 'picture-master.mp4'])
    return mg.mix(root, conte, version, endcard_dir)

if __name__ == '__main__':
    segs = PROD / 'segments'
    if segs.exists() and list(segs.glob('seg-*.mp4')):
        dest = PROD / ('segments-avant-v1-' + time.strftime('%Y%m%d-%H%M%S'))
        segs.rename(dest)
        say('segments renommes ' + dest.name)
    c = json.loads((PROD / 'conte.json').read_text())
    mg.narration(PROD, len(c['narration']['segments']))
    say('picture master v1 Ken Burns (20 plans)')
    master, wa = picture_kb(PROD, c, "v1", L.ENDCARD)
    say('master: %s' % master)
    say('whatsapp: %s' % wa)
    L.stage_qc(c, PROD, Path(master))
    say('fin assemblage v1')
