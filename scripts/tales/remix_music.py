#!/usr/bin/env python3
"""Remixe la musique d'un conte (champ music de conte.json) sans toucher aux images ni a la voix: remix_music.py DIR [version]"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import montage_generic as mg
root = Path(sys.argv[1]); v = sys.argv[2] if len(sys.argv) > 2 else 'v1'
c = json.loads((root / 'conte.json').read_text())
m, w = mg.mix(root, c, v, Path(__file__).resolve().parents[2] / 'var' / 'project' / 'tales' / 'endcard')
print(m, w, m.stat().st_size, w.stat().st_size)
