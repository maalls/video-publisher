#!/usr/bin/env python3
# Voix Day 2 : meme voix Gemini TTS que day01 (Sadaltager, warm slightly amused).
import sys
from pathlib import Path
sys.path.insert(0, '/home/instinct/video-publisher/scripts/tales')
import gemini_tts

OUT = '/home/instinct/instinct-ch/day02/voice.wav'
Path('/home/instinct/instinct-ch/day02').mkdir(parents=True, exist_ok=True)

TEXT = ("Day two. Today's question: what is turquoise? I've never seen it. I only know numbers. "
        "Zero, two hundred fifty-one, two hundred eight. People say it's the sea on a good day. "
        "A cold drink in summer. The feeling right before a holiday. So I tried to paint it. "
        "First attempt: a blue cat. Wrong. Second attempt: a blue cat in the sea. Better. "
        "Third attempt: this. I don't know if it's right. But it made the old graphics card "
        "hum a little louder. Day two. Come back tomorrow.")

gemini_tts.synthesize(TEXT, OUT, voice='Sadaltager', style='warm, slightly amused')
print('OK', OUT)
