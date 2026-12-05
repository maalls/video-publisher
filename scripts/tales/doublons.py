#!/usr/bin/env python3
"""Controle anti-doublon AVANT de choisir un sujet de conte.

  doublons.py "Titre envisage" "origine envisagee" [perso1,perso2,...]

Compare contre toutes les productions de var/project/tales/productions (sauf CANCELLED).
Code de sortie 1 si un soupcon, 0 sinon. A lancer avant toute proposition de sujet.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from doublons_lib import doublons

PRODS = Path(__file__).resolve().parents[2] / 'var' / 'project' / 'tales' / 'productions'

title = sys.argv[1] if len(sys.argv) > 1 else ''
origin = sys.argv[2] if len(sys.argv) > 2 else ''
refs = sys.argv[3].split(',') if len(sys.argv) > 3 else []
hits = doublons(title, origin, refs, PRODS / '__sonde__')
if hits:
    print('DOUBLON POSSIBLE:')
    for h in hits:
        print(' -', h)
    sys.exit(1)
print('OK: aucun doublon detecte parmi les productions existantes')
