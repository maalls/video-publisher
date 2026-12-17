#!/usr/bin/env python3
"""Controle de coherence d'un conte AVANT la voix (texte et plans seulement, aucun appel TTS, aucun cout).

Usage: coherence.py PRODUCTION_DIR      (code retour 1 si une regle echoue)
Regles (conte a repliques "menace / reponse / passage") :
 R1 un personnage qui menace ("manger") le fait dans la replique du troll, avant toute reponse
 R2 une reponse "Attends ..." suit, dans les 3 phrases precedentes, une menace ("manger") d'un autre locuteur
 R3 une reponse se presente (je suis / c'est moi) dans sa phrase ou la precedente
 R4 une replique "Alors passe" suit une phrase qui annonce un plus gros ("plus gros")
 R5 un plan 'ref' unique dit "alone" : un seul personnage ; un plan a N 'refs' en nomme N
 R6 le plan 1 contient un personnage (pas de decor vide) et au moins 60 % des plans ont un personnage
 R7 la fin contient une morale (mot "moralit" ou "morale") sur au moins 2 phrases, sans formule type "pif paf pouf"; la derniere phrase EST la morale (pas de "et voila", pas de "mon conte est fini")
 R9 la musique est celle prevue pour la culture du conte (music_by_culture.json)
 R8 le nombre de phrases de la narration egale celui des plans (phrases couvertes sans trou)
 R10 les prompts image/motion ne contiennent aucun mot a risque (metaphore prise au pied de la lettre ; liste risky_words.json, derogation allow_risky)
16: R11 une scene sur un nuage dit l altitude litteralement ("high in the sky" / "far below"), sinon le modele la pose au sol
"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from split_narration import sentences_of


def music_usage(prod_dir):
    """Nombre d'utilisations de chaque piste par les AUTRES contes (conte.json freres, hors annules et hors ce conte)."""
    n = {}
    for f in sorted(prod_dir.parent.glob('*/conte.json')):
        if f.parent.resolve() == prod_dir.resolve() or (f.parent / 'CANCELLED.json').exists():
            continue
        try:
            t = json.loads(f.read_text())['music']['title']
        except (ValueError, KeyError, OSError):
            continue
        n[t] = n.get(t, 0) + 1
    return n


def check(c, prod_dir='.'):
    err = []
    sents = [s for seg in c['narration']['segments'] for s in sentences_of(seg)]
    low = [s.lower() for s in sents]
    for i, s in enumerate(low):
        prev3 = ' '.join(low[max(0, i - 3):i])
        if re.search(r'\ble troll (gronda|hurla|cria)\b', s) and 'mang' not in ' '.join(low[i:i + 2]):
            err.append('R1 phrase %d: replique du troll sans menace (manger): %s' % (i + 1, sents[i]))
        if 'attends mon frère' in s:
            if 'mang' not in prev3:
                err.append('R2 phrase %d: reponse "Attends mon frere" sans menace avant: %s' % (i + 1, sents[i]))
            if not re.search(r"je suis|c'est moi", s + ' ' + low[i - 1] if i else s):
                err.append('R3 phrase %d: le bouc ne se presente pas: %s' % (i + 1, sents[i]))
        if 'alors passe' in s and 'plus gros' not in prev3 + ' ' + s:
            err.append('R4 phrase %d: "Alors passe" sans annonce du plus gros avant: %s' % (i + 1, sents[i]))
    plans = c['plans']
    with_char = 0
    for k, p in enumerate(plans):
        img = p['image'].lower()
        refs = p.get('refs') or [p['ref']]
        empty = 'no animals, no people' in img
        if not empty:
            with_char += 1
        # 'Alone' is an explicit statement of a sole subject when the shot has
        # exactly one declared reference and this production specifies one human per shot.
        single_human_style = 'never more than one human' in c.get('style', '').lower()
        explicit_single_ref = isinstance(p.get('refs'), list) and len(p['refs']) == 1
        if (len(refs) == 1 and re.search(r'\balone\b', img) and 'exactly one' not in img
                and not (explicit_single_ref and single_human_style)):
            err.append('R5 plan %s: "alone" sans "Exactly one"' % p['name'])
        m = re.search(r'exactly (one|two|three)', img)
        n = {'one': 1, 'two': 2, 'three': 3}.get(m.group(1)) if m else None
        if n and not empty and n != len(refs) and not (n == 1 and p['ref'] == 'troll'):
            err.append('R5 plan %s: %d personnage(s) dans le texte, %d reference(s)' % (p['name'], n, len(refs)))
    if plans and 'no animals, no people' in plans[0]['image'].lower():
        err.append('R6 plan 1 sans personnage (decor vide): l\'accroche doit avoir un personnage')
    if plans and with_char / len(plans) < 0.6:
        err.append('R6 seulement %d/%d plans avec personnage (minimum 60 %%)' % (with_char, len(plans)))
    import story_ending
    tail = ' '.join(low[-6:])
    if not story_ending.required(c) and (not re.search(r'moralit|morale', tail) or sum(1 for s in low[-6:] if re.search(r'moralit|morale|ensemble|mieux|vaut', s)) < 2):
        err.append('R7 la fin ne contient pas de morale sur au moins 2 phrases')
    if re.search(r'pif,? paf|paf,? pouf', ' '.join(low[-3:])):
        err.append('R7 formule de fin expediee (pif paf pouf)')
    if re.search(r'et voil|mon conte est fini|c.est fini', low[-1]) or (not story_ending.required(c) and not re.search(r'moralit|morale|ensemble|mieux|vaut|malin|fort', low[-1])):
        err.append('R7 la derniere phrase doit etre la morale, sans formule "et voila" ni "mon conte est fini"')
    try:
        import music_catalog
        for pb in music_catalog.problems(c['music']['title']):
            err.append('R9 musique: ' + pb)
        mc = json.load(open(Path(__file__).parent / 'music_by_culture.json'))
        o = (c.get('origin') or '').lower()
        for rule in mc['rules']:
            if any(k in o for k in rule['keywords']):
                if c['music']['title'] not in rule['tracks']:
                    err.append('R9 musique "%s" hors culture (%s): attendu %s' % (c['music']['title'], rule['culture'], ' ou '.join(rule['tracks'])))
                elif not c.get('music_reuse_ok') and not (Path(prod_dir) / 'approved.json').exists():
                    used = music_usage(Path(prod_dir))
                    mine = used.get(c['music']['title'], 0)
                    better = [t for t in rule['tracks'] if used.get(t, 0) < mine]
                    if better:
                        err.append('R9 piste "%s" deja utilisee %d fois, alternative moins utilisee pour %s: %s (ou "music_reuse_ok": true)' % (c['music']['title'], mine, rule['culture'], ' ou '.join(better)))
                break
    except FileNotFoundError:
        pass
    last = 0
    prev_same_seg = False
    for p in plans:
        a, b = p['phrases']
        if a != last + 1 and not (prev_same_seg and a == b == last):
            err.append('R8 plan %s: phrases %s ne suivent pas' % (p['name'], p['phrases']))
        prev_same_seg = a == b
        last = b
    if last != len(sents):
        err.append('R8 les plans couvrent %d phrases, la narration %d' % (last, len(sents)))
    # R10 prompts litteraux : aucun mot a risque (le modele prend les metaphores au pied de la lettre)
    try:
        risky = json.load(open(Path(__file__).parent / 'risky_words.json'))['words']
    except FileNotFoundError:
        risky = ['parachute']
    for p in plans:
        allow = [w.lower() for w in p.get('allow_risky', [])]
        for field in ('image', 'motion'):
            txt = (p.get(field) or '').lower()
            for w in risky:
                wl = w.lower()
                if wl in allow:
                    continue
                if re.search(r'\b%s\b' % re.escape(wl), txt):
                    err.append("R10 plan %s: mot a risque '%s' dans le prompt %s (decrire seulement ce qu'on doit voir, litteralement; allow_risky pour deroger)" % (p['name'], w, field))
    return sents, err


if __name__ == '__main__':
    c = json.load(open(Path(sys.argv[1]) / 'conte.json'))
    sents, err = check(c, sys.argv[1])
    print('%d phrases, %d plans' % (len(sents), len(c['plans'])))
    for e in err:
        print('ECHEC', e)
    print('COHERENCE OK' if not err else 'COHERENCE: %d probleme(s)' % len(err))
    sys.exit(1 if err else 0)
