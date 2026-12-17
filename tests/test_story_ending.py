import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts' / 'tales'))
import story_ending as ending
import montage_generic as montage
import yabbe_project as yabbe


def example():
    return dict(id='conte34-demo', narration={'segments': ['Pourquoi chercher ?', 'La clé était dans la chambre.', 'Regarde au bon endroit.']},
                plans=[dict(phrases=[1,1]), dict(phrases=[2,2], story_role='resolution'),
                       dict(phrases=[3,3], story_role='moral', render='still', on_screen_text=False)])


class StoryEndingTests(unittest.TestCase):
    def test_accept_without_keyword(self):
        self.assertEqual(ending.problems(example()), [])

    def test_missing_moral(self):
        c=example(); c['plans'].pop(); self.assertTrue(ending.problems(c))

    def test_missing_resolution(self):
        c=example(); del c['plans'][-2]['story_role']; self.assertTrue(ending.problems(c))

    def test_only_one_moral(self):
        c=example(); c['plans'][0]['story_role']='moral'; self.assertTrue(ending.problems(c))

    def test_moral_is_still_and_textless(self):
        for field, value in [('render','wan'), ('on_screen_text',True), ('on_screen_text',None)]:
            c=example(); c['plans'][-1][field]=value; self.assertTrue(ending.problems(c))

    def test_moral_uses_a_distinct_voice_segment(self):
        c=example(); c['narration']['segments'][1:] = ['La clé était dans la chambre. Regarde au bon endroit.']; self.assertTrue(ending.problems(c))

    def test_legacy_is_not_retroactive(self):
        self.assertEqual(ending.problems(dict(id='conte33-demo', plans=[])), [])

    def test_export_and_yabbe_both_protect_moral(self):
        events=[{'start':0.00,'end':1.00,'text':'Ouverture'}, {'start':3.00,'end':5.01,'text':'Résolution'},
                {'start':5.01,'end':7.00,'text':'Morale'}]
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); (p/'conte.json').write_text(json.dumps(example())); (p/'subtitle-events.json').write_text(json.dumps(events));
            montage.make_ass(p,4.75)
            ass=(p/'sous-titres.ass').read_text(); self.assertIn('Ouverture',ass); self.assertIn('0:00:04.74',ass); self.assertNotIn('Morale',ass)
            ys=yabbe.filter_project_subtitles(p,{'clips':[dict(id='c_seg03',start=4.75)]},events)
            self.assertEqual([x['text'] for x in ys],['Ouverture','Résolution']); self.assertLess(ys[-1]['end'],4.75)
            with self.assertRaises(ValueError): yabbe.filter_project_subtitles(p,{'clips':[]},events)
            self.assertEqual(json.loads((p/'subtitle-events.json').read_text()),events)

    @unittest.skipUnless(os.getenv('CHECK_RENDER'), 'run with CHECK_RENDER=1 to test the FFmpeg still')
    def test_render_still_no_animation_receipt(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); img=p/'image.ppm'; img.write_bytes(b'P6\n48 56\n255\n'+bytes([35,42,61])*48*56)
            dest=p/'still.mp4'; montage.static_clip(img,2.0,dest)
            lines=subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height,nb_frames','-of','csv=p=0',str(dest)],text=True)
            self.assertEqual(lines.strip(),'704,832,48')
            frames=[subprocess.check_output(['ffmpeg','-v','error','-ss',t,'-i',str(dest),'-frames:v','1','-f','md5','-'],text=True) for t in ('0.2','1.5')]
            self.assertTrue(all(x.startswith('MD5=') for x in frames)); self.assertEqual(frames[0],frames[1])


if __name__=='__main__': unittest.main()
