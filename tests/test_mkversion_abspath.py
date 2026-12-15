"""mkversion.py : le chemin video enregistre doit etre absolu.

Reproduit le 404 du 15/12 (conte32 v3) : appele avec un chemin relatif, le serveur
de relecture resout le chemin depuis SON dossier de travail -> video introuvable.
ffprobe est remplace par un double : le comportement teste est l'absolutisation
du chemin (le runner CI n'a pas ffmpeg).
"""
import json
import os
import subprocess
import sys
import tempfile
import shutil
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MKVERSION = ROOT / 'scripts' / 'feedback' / 'mkversion.py'
VENV_PY = os.environ.get('LAUNCHER_TEST_PY', sys.executable)


class MkversionTests(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix='mkversion-test-'))
        d = self.dir
        (d / 'prod').mkdir()
        (d / 'fb' / 'thumbs').mkdir(parents=True)
        (d / 'work').mkdir()
        (d / 'prod' / 'conte.json').write_text(json.dumps({
            'id': 'conte99-fixture', 'title': 'Fixture',
            'narration': {'segments': ['Phrase un.', 'Phrase deux.']},
            'plans': [{'name': 'p01', 'phrases': [1, 1]}, {'name': 'p02', 'phrases': [2, 2]}]}))
        (d / 'prod' / 'subtitle-events.json').write_text(json.dumps([
            {'text': 'Phrase un.', 'start': 1.0}, {'text': 'Phrase deux.', 'start': 5.0}]))
        (d / 'fb' / 'feedback.json').write_text(json.dumps({'plans': {}}))
        (d / 'fb' / 'meta.json').write_text(json.dumps({'id': 'conte99-fixture', 'mode': 'preprod', 'plans': [
            {'id': 'p01', 'lignes': ['Phrase un.']}, {'id': 'p02', 'lignes': ['Phrase deux.']}]}))
        (d / 'work' / 'master.mp4').write_bytes(b'FAKE-MP4')
        (d / 'bin').mkdir()
        stub = d / 'bin' / 'ffprobe'
        stub.write_text('#!/bin/sh\necho "1.0"\n')
        stub.chmod(0o755)
        ff = d / 'bin' / 'ffmpeg'
        ff.write_text('#!/bin/sh\nfor last; do :; done\nprintf "FAKE-JPG" > "$last"\n')
        ff.chmod(0o755)
        (d / 'run.log').write_text('parts [3.0, 4.0]\n')

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def test_chemin_video_enregistre_absolu(self):
        d = self.dir
        env = {**os.environ, 'PATH': str(d / 'bin') + os.pathsep + os.environ.get('PATH', '')}
        # appel avec un chemin RELATIF depuis un autre dossier, comme le 15/12
        r = subprocess.run([VENV_PY, str(MKVERSION), str(d / 'prod'), str(d / 'fb'), '2',
                            'work/master.mp4', '--log', str(d / 'run.log'), '--changed', 'p01'],
                           capture_output=True, text=True, cwd=d, timeout=60, env=env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        meta = json.loads((d / 'fb' / 'v2' / 'meta.json').read_text())
        self.assertTrue(os.path.isabs(meta['video']), 'chemin relatif enregistre: %r' % meta['video'])
        # resolution comme le serveur de relecture (Path(vp).resolve() depuis un CWD etranger)
        resolu = Path(meta['video'])
        self.assertTrue(resolu.is_file(), 'le serveur de relecture renverrait 404 pour %r' % meta['video'])


if __name__ == '__main__':
    unittest.main()
