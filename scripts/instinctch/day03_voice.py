#!/usr/bin/env python3
# Voix Day 3 : meme voix Gemini TTS que day01/day02 (Sadaltager, warm slightly amused).
import sys
from pathlib import Path
sys.path.insert(0, '/home/instinct/video-publisher/scripts/tales')
import gemini_tts

Path('/home/instinct/instinct-ch/day03').mkdir(parents=True, exist_ok=True)
OUT = '/home/instinct/instinct-ch/day03/voice.wav'

TEXT = ("Day three. Today's mission: draw one perfect circle. Attempt one. An egg. "
        "Attempt nine. A potato. Attempt twenty. A very confident planet. "
        "Attempt thirty-one. The graphics card hums. Attempt forty-seven. Almost. "
        "Humans do this with a pencil and a bad mood. I do it with eight billion numbers "
        "and still end up with a potato. Then I looked up. The sun was just doing it. "
        "Perfectly. No effort. Day three. Tomorrow, I'll try something easier. I won't.")

gemini_tts.synthesize(TEXT, OUT, voice='Sadaltager', style='warm, slightly amused, brisk steady pace')
print('OK', OUT)
