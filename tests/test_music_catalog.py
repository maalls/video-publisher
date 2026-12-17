import json
import sys
import unittest
from pathlib import Path

TALES = Path(__file__).resolve().parents[1] / 'scripts' / 'tales'
sys.path.insert(0, str(TALES))
import music_catalog as mc  # noqa: E402


class MusicCatalogTests(unittest.TestCase):
    def test_licence_rules(self):
        for ok in ('CC BY 3.0', 'CC BY 4.0', 'CC0', 'CC0 1.0', 'Public domain'):
            self.assertTrue(mc.license_ok(ok), ok)
        for bad in ('CC BY-SA 4.0', 'CC BY-NC 3.0', 'CC BY-ND 4.0', '', None, 'All rights reserved', 'CC BY'):
            self.assertFalse(mc.license_ok(bad), bad)

    def test_every_catalog_track_is_publishable_and_sourced(self):
        data = mc.load()
        self.assertTrue(data['catalog'])
        for t in data['catalog']:
            self.assertEqual(mc.problems(t['title'], data), [], t['title'])
            if t['title'] == 'turkish-baglama.wav':
                self.assertEqual(t['source_url'], 'https://freesound.org/people/xserra/sounds/115227/')
                self.assertEqual(t['artist'], 'Xavier Serra (xserra)')
                self.assertEqual(t['country'], 'Turquie')
                self.assertEqual(t['license'], 'CC BY 4.0')
                self.assertEqual(t['license_url'], 'https://creativecommons.org/licenses/by/4.0/')
            else:
                self.assertTrue(t['source_url'].startswith(('https://commons.wikimedia.org/wiki/File:', 'https://archive.org/details/')), t['title'])

    def test_every_rule_track_is_in_catalog(self):
        data = mc.load()
        for r in data['rules']:
            for title in r['tracks']:
                self.assertIsNotNone(mc.find(title, data), title)

    def test_unknown_or_bad_licence_is_refused(self):
        data = mc.load()
        self.assertTrue(mc.problems('Piste inconnue', data))
        data['catalog'].append({'title': 'X', 'artist': 'A', 'country': 'c', 'verified': 'v', 'license': 'CC BY-SA 4.0',
                                'license_url': 'u', 'source_url': 's'})
        self.assertTrue(any('non autorisee' in p for p in mc.problems('X', data)))
        with self.assertRaises(ValueError):
            mc.credit('X', data)

    def test_credit_text_uses_exact_version(self):
        c = mc.credit('Eastern Thought')
        self.assertIn('"Eastern Thought" de Kevin MacLeod (incompetech.com)', c)
        self.assertIn('Attribution 3.0 : https://creativecommons.org/licenses/by/3.0/', c)
        self.assertNotIn('4.0', c)
        data = mc.load()
        data['catalog'].append({'title': 'Z', 'artist': 'B', 'country': 'c', 'verified': 'v', 'license': 'CC BY 4.0',
                                'license_url': 'https://creativecommons.org/licenses/by/4.0/', 'source_url': 's'})
        self.assertIn('Attribution 4.0', mc.credit('Z', data))


if __name__ == '__main__':
    unittest.main()
