"""Gardes du lanceur : dry-run sans effet de bord, reprise qui protege les images approuvees.

Le double ComfyUI compte chaque requete (aucune tolerance : un port mort ne prouve pas
l'absence de tentatives). Le double TTS est injecte en processus pour le test dry-run.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TALES = ROOT / 'scripts' / 'tales'
sys.path.insert(0, str(TALES))
import launcher as L  # noqa: E402
import stills_gate as G  # noqa: E402

VENV_PY = os.environ.get('LAUNCHER_TEST_PY', sys.executable)


class ComfyDouble(BaseHTTPRequestHandler):
    """Double ComfyUI : compte toutes les requetes et repond un succes factice."""
    counts = {'POST /prompt': 0, 'POST /upload/image': 0, 'GET /history': 0}

    def log_message(self, *a):
        pass

    def _json(self, obj):
        b = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_POST(self):
        n = int(self.headers.get('Content-Length', 0))
        self.rfile.read(n)
        key = 'POST ' + self.path.split('?')[0]
        self.counts[key] = self.counts.get(key, 0) + 1
        if self.path == '/prompt':
            self._json({'prompt_id': 'double-0001'})
        elif self.path == '/upload/image':
            self._json({'name': 'double.png', 'subfolder': '', 'type': 'input'})
        else:
            self._json({})

    def do_GET(self):
        if self.path.startswith('/history/'):
            self.counts['GET /history'] += 1
            self._json({'double-0001': {'status': {'status_str': 'success'}, 'outputs': {
                '9': {'images': [{'filename': 'double_00001_.png', 'subfolder': 'contes/conte99-fixture', 'type': 'output'}]}}}})
        else:
            self._json({})


def make_fixture(base, with_voice=True):
    """Fausse production : 2 plans, p01 variante v1 liee a la revue approuvee sans recu, p02 avec recu."""
    prod = base / 'prod'
    out = base / 'comfyout' / 'contes' / 'conte99-fixture'
    (prod / 'musique').mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'p01-v1_00001_.png').write_bytes(b'FAKE-IMG-P01-V1')
    (out / 'p02_00001_.png').write_bytes(b'FAKE-IMG-P02')
    (prod / 'musique' / 'fake.mp3').write_bytes(b'FAKE-MP3')
    c = {
        'id': 'conte99-fixture', 'title': 'Fixture', 'origin': 'test', 'coherence': False,
        'stills_review_required': True, 'anim_engine': 'wan',
        'image_seed_base': 900000, 'anim_seed_base': 900100, 'style': 'test style.',
        'references': [{'key': 'rat', 'identity': 'a small gray rat', 'prompt': 'a small gray rat'}],
        'narration': {'voice': 'Sadaltager', 'voice_instructions': 'lent',
                      'opening_question': 'Phrase un.', 'segments': ['Phrase un.', 'Phrase deux.']},
        'music': {'file': 'musique/fake.mp3', 'title': 'Fake', 'artist': 'Test', 'volume': 0.1},
        'publication': {'title': 'Fixture', 'youtube_description': 'd', 'caption': 'c', 'hashtags': ['#t']},
        'plans': [
            {'name': 'p01', 'phrases': [1, 1], 'ref': 'rat', 'image': 'a rat on a rock', 'motion': 'the rat sniffs'},
            {'name': 'p02', 'phrases': [2, 2], 'ref': 'rat', 'image': 'a lion under a tree', 'motion': 'the lion breathes'}],
    }
    (prod / 'conte.json').write_text(json.dumps(c, ensure_ascii=False, indent=1))
    (prod / 'p02.receipt.json').write_text(json.dumps({'phase': 'done', 'prompt_id': 'fx-p02', 'outputs': {
        '9': {'images': [{'filename': 'p02_00001_.png', 'subfolder': 'contes/conte99-fixture', 'type': 'output'}]}}, 'seconds': 1}))
    (prod / 'ref-rat-a.receipt.json').write_text(json.dumps({'phase': 'done', 'prompt_id': 'fx-ref', 'outputs': {
        '9': {'images': [{'filename': 'ref-rat-a_00001_.png', 'subfolder': 'contes/conte99-fixture', 'type': 'output'}]}}, 'seconds': 1}))
    st = {'variants': {'img:p01': 1, 'anim:p01': 1},
          'stages': {'references': '2026-12-15T00:00:02'}}
    if with_voice:
        st['stages'].update({'voix': '2026-12-15T00:00:00', 'split': '2026-12-15T00:00:01'})
    (prod / 'launcher-state.json').write_text(json.dumps(st, indent=1))
    os.environ['COMFY_OUTPUT'] = str(base / 'comfyout')
    L.COMFY_OUT = Path(os.environ['COMFY_OUTPUT'])
    snap = G.snapshot(prod, c, L.plan_items(c, st), L.image_file)
    (prod / 'stills-review.json').write_text(json.dumps(snap, ensure_ascii=False, indent=1))
    appr = {'review_sha256': hashlib.sha256((prod / 'stills-review.json').read_bytes()).hexdigest(),
            'evidence': 'fixture approval evidence', 'approved_at': '2026-12-15T00:00:00+01:00'}
    (prod / 'stills-approved.json').write_text(json.dumps(appr, ensure_ascii=False, indent=1))
    return prod


class GuardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ComfyDouble.counts = {k: 0 for k in ComfyDouble.counts}
        cls.server = HTTPServer(('127.0.0.1', 0), ComfyDouble)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix='guard-test-'))
        self.prod = make_fixture(self.dir)
        self.env = {**os.environ, 'COMFY_OUTPUT': str(self.dir / 'comfyout'),
                    'COMFY_API': 'http://127.0.0.1:%d' % self.port, 'COMFY_POLL': '0.1'}
        ComfyDouble.counts = {k: 0 for k in ComfyDouble.counts}

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def run_launcher(self, extra):
        return subprocess.run([VENV_PY, str(TALES / 'launcher.py'), 'run', str(self.prod)] + extra,
                              capture_output=True, text=True, env=self.env, timeout=120)

    def receipts(self):
        return sorted(p.name for p in self.prod.glob('*.receipt.json'))

    def test_a_dry_run_zero_effet(self):
        before = hashlib.sha256((self.prod / 'launcher-state.json').read_bytes()).hexdigest()
        r = self.run_launcher(['--dry-run'])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        after = hashlib.sha256((self.prod / 'launcher-state.json').read_bytes()).hexdigest()
        self.assertEqual(before, after, 'le dry-run a modifie launcher-state.json')
        self.assertEqual(self.receipts(), ['p02.receipt.json', 'ref-rat-a.receipt.json'])
        self.assertTrue((self.prod / 'dry-run').is_dir(), 'workflows dry-run attendus')
        self.assertFalse((self.prod / 'timing.jsonl').exists(), 'le dry-run ne doit pas ecrire le journal de durees')
        self.assertEqual(ComfyDouble.counts['POST /prompt'], 0, 'tentatives ComfyUI en dry-run')
        self.assertEqual(ComfyDouble.counts['POST /upload/image'], 0, 'tentatives upload en dry-run')

    def test_b1_reprise_refuse_image_approuvee_sans_recu(self):
        r = self.run_launcher([])
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
        self.assertIn('revue approuvee', r.stdout + r.stderr)
        self.assertNotIn('p01-v1.receipt.json', self.receipts())
        self.assertEqual(ComfyDouble.counts['POST /prompt'], 0)

    def test_b2_reprise_refuse_image_approuvee_fichier_absent(self):
        (self.dir / 'comfyout' / 'contes' / 'conte99-fixture' / 'p01-v1_00001_.png').unlink()
        r = self.run_launcher([])
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
        self.assertIn('revue approuvee', r.stdout + r.stderr)
        self.assertEqual(ComfyDouble.counts['POST /prompt'], 0)

    def test_b3_reprise_refuse_image_approuvee_empreinte_changee(self):
        (self.dir / 'comfyout' / 'contes' / 'conte99-fixture' / 'p01-v1_00001_.png').write_bytes(b'TAMPERED')
        r = self.run_launcher([])
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
        self.assertIn('revue approuvee', r.stdout + r.stderr)
        self.assertEqual(ComfyDouble.counts['POST /prompt'], 0)

    def test_c_reprise_normale_avec_recu(self):
        (self.prod / 'p01-v1.receipt.json').write_text(json.dumps({'phase': 'done', 'prompt_id': 'fx-p01v1', 'outputs': {
            '9': {'images': [{'filename': 'p01-v1_00001_.png', 'subfolder': 'contes/conte99-fixture', 'type': 'output'}]}}, 'seconds': 1}))
        img = self.dir / 'comfyout' / 'contes' / 'conte99-fixture' / 'p01-v1_00001_.png'
        before = hashlib.sha256(img.read_bytes()).hexdigest()
        r = self.run_launcher([])
        # la fixture s'arrete plus loin (animations sans vraie sortie) : ce qui compte est l'etape images
        import re
        self.assertIsNone(re.search(r'^\[lanceur[^]]*\] p01-v1 soumis', r.stdout + r.stderr, re.M),
                          'image p01-v1 resoumise malgre le recu present')
        self.assertEqual(hashlib.sha256(img.read_bytes()).hexdigest(), before)

    def test_d_variante_explicite_non_bloquee(self):
        r = self.run_launcher(['--redo', 'p01'])
        # la nouvelle variante p01-v2 est soumise une fois au double, puis la revue (qui lie p01-v1) bloque proprement plus loin
        self.assertEqual(ComfyDouble.counts['POST /prompt'], 1, r.stdout + r.stderr)
        self.assertIn('p01-v2 soumis', r.stdout + r.stderr)
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
        self.assertIn('Feu vert explicite requis', r.stdout + r.stderr)

    def test_e_dry_run_ne_touche_pas_au_tts(self):
        # voix absente et etapes voix/split non faites : le dry-run ne doit pas appeler le TTS
        prod2 = make_fixture(self.dir, with_voice=False)
        marker = self.dir / 'tts-calls'
        runner = self.dir / 'runner.py'
        runner.write_text(
            'import sys, types, os\n'
            'fake = types.ModuleType("gemini_tts")\n'
            'class TTSError(RuntimeError): pass\n'
            'def synthesize(*a, **k):\n'
            '    open(os.environ["TTS_MARKER"], "a").write("x")\n'
            '    raise TTSError("double TTS")\n'
            'def load_credentials(*a, **k): return ("api_key", "x" * 20)\n'
            'fake.TTSError = TTSError\n'
            'fake.synthesize = synthesize\n'
            'fake.load_credentials = load_credentials\n'
            'sys.modules["gemini_tts"] = fake\n'
            'prod, script = sys.argv[1], sys.argv[2]\n'
            'sys.path.insert(0, os.path.dirname(script))\n'
            'sys.argv = ["launcher.py", "run", prod, "--dry-run"]\n'
            'try:\n'
            '    exec(compile(open(script).read(), script, "exec"), {"__name__": "__main__", "__file__": script})\n'
            'except SystemExit as e:\n'
            '    sys.exit(e.code or 0)\n')
        env = {**self.env, 'TTS_MARKER': str(marker)}
        r = subprocess.run([VENV_PY, str(runner), str(prod2), str(TALES / 'launcher.py')],
                           capture_output=True, text=True, env=env, timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertFalse(marker.exists(), 'le TTS a ete appele en dry-run')


if __name__ == '__main__':
    unittest.main()
