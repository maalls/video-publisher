#!/usr/bin/env python3
# Pose la banniere de la chaine HiIam Anai : channelBanners.insert puis channels.update
# (brandingSettings.image.bannerExternalUrl), en repostant les champs channel existants.
import sys, json, time, urllib.request, urllib.parse
sys.path.insert(0, '/home/instinct/video-publisher/src')
from video_publisher import tokvault

P = '/home/instinct/video-publisher/var/project/hiiam-anai/secrets/youtube-token.json'
CID = 'UCzWi1LaaZfEyq-BCyepHiMg'
IMG = sys.argv[1]

def log(m): print(time.strftime('%H:%M:%S'), m, flush=True)

def token():
    tok = tokvault.read_json(P)
    if tok.get('expires_at', 0) < time.time() + 120:
        req = urllib.request.Request('https://oauth2.googleapis.com/token',
            data=urllib.parse.urlencode({'grant_type': 'refresh_token',
                'refresh_token': tok['refresh_token'], 'client_id': tok['client_id'],
                'client_secret': tok['client_secret']}).encode())
        up = json.loads(urllib.request.urlopen(req, timeout=60).read())
        tok['access_token'] = up['access_token']
        tok['expires_at'] = time.time() + up.get('expires_in', 3600)
        if up.get('refresh_token'): tok['refresh_token'] = up['refresh_token']
        json.dump(tok, open(P, 'w'))
        log('token rafraichi')
    return tok['access_token']

AT = token()

def call(method, url, body=None, raw=None, ctype='application/json'):
    r = urllib.request.Request(url, method=method)
    r.add_header('Authorization', 'Bearer ' + AT)
    data = raw
    if raw is None and body is not None:
        data = json.dumps(body).encode()
        r.add_header('Content-Type', ctype)
    elif raw is not None:
        r.add_header('Content-Type', ctype)
    try:
        with urllib.request.urlopen(r, data=data, timeout=120) as resp:
            return json.loads(resp.read() or b'null')
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{method} {url} -> {e.code}: {e.read().decode()[:400]}")

# 1) upload banniere
img = open(IMG, 'rb').read()
log(f'upload banniere {IMG} ({len(img)} octets)')
up = call('POST', 'https://www.googleapis.com/upload/youtube/v3/channelBanners/insert?uploadType=media',
          raw=img, ctype='image/png')
url = up.get('url')
log(f'channelBanners.insert ok: {url}')

# 2) lecture brandingSettings actuels
cur = call('GET', f'https://www.googleapis.com/youtube/v3/channels?part=brandingSettings&id={CID}')
bs = cur['items'][0]['brandingSettings']
ch = bs.get('channel', {})
keep = {k: ch[k] for k in ('title', 'description', 'keywords', 'country', 'defaultLanguage') if k in ch}
log('channel conserve: ' + json.dumps({k: (v[:40] + '...' if isinstance(v, str) and len(v) > 40 else v) for k, v in keep.items()}, ensure_ascii=False))

# 3) update avec banniere
bs['channel'] = keep
bs.setdefault('image', {})['bannerExternalUrl'] = url
res = call('PUT', 'https://www.googleapis.com/youtube/v3/channels?part=brandingSettings',
           {'id': CID, 'brandingSettings': bs})
got = res['brandingSettings'].get('image', {})
print('RESULT ' + json.dumps({'bannerImageUrl': got.get('bannerImageUrl'),
                              'bannerExternalUrl': got.get('bannerExternalUrl'),
                              'bannerMobileImageUrl': got.get('bannerMobileImageUrl')}))
log('banniere posee')
