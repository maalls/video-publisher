#!/usr/bin/env python3
"""Publication DIRECTE TikTok (post/publish/video/init/) avec description, sans invite interactive.

A lancer seulement sur feu vert explicite de Malo pour CE fichier et CE niveau de confidentialite.
Journal anti-doublon : un journal existant pour ce fichier bloque le renvoi (mode direct).
Lancer depuis var/project/tales avec PYTHONPATH=src.

  tiktok_direct_send.py VIDEO --title-file CAPTION.txt [--privacy SELF_ONLY]
"""
import sys, time
from pathlib import Path
import video_publisher.tiktok_inbox as t

args = sys.argv[1:]
video = Path(args[0]).resolve(strict=True)
title = Path(args[args.index('--title-file') + 1]).read_text(encoding='utf-8').strip()
privacy = args[args.index('--privacy') + 1] if '--privacy' in args else 'SELF_ONLY'
t.PENDING_DIR.mkdir(parents=True, exist_ok=True, mode=0o700)
token = t.load_token('secrets/tiktok-client.json', 'secrets/tiktok-token.json')
user = t.user_info(token)
journal = Path('state') / ('tiktok-direct-%s-%s.json' % (
    t.hashlib.sha256(token['open_id'].encode()).hexdigest()[:16], t.file_digest(video)))
print('compte', user.get('display_name'), '| privacy', privacy, '| journal', journal)
status = t.upload_direct(video, token, journal, title=title, privacy_level=privacy,
                         explicit_consent=True)
for _ in range(60):
    if status in {'PUBLISH_COMPLETE', 'FAILED', 'SEND_TO_USER_INBOX'}:
        break
    time.sleep(10)
    status = t.check_status(token, journal)
print('statut TikTok:', status)
