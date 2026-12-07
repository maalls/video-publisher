"""Anti-doublon des contes : comparaison d'un projet contre les productions soeurs.

Signaux bloquants :
- titre normalise identique a une production non annulee ;
- origine tres proche (Jaccard tokens >= 0.4, au moins 3 tokens communs) ;
- personnage distinctif partage (cle de reference >= 6 caracteres, hors noms generiques) ;
- vocabulaire distinctif partage : au moins 3 tokens rares communs (presents dans <= 2
  productions du catalogue) entre titre+origine+narration, dont un de 6 lettres ou plus
  (attrape le meme conte sous un titre different, ex. "Le Gâteau de Riz de Lang Liêu"
  vs "Bánh chưng et bánh dầy" : lang, lieu, gateaux, chich, linh, quai, chung).
"""
import json, re, unicodedata
from pathlib import Path

STOP = {'conte', 'legende', 'domaine', 'public', 'tradition', 'orale', 'siecle', 'traduction',
        'traduit', 'version', 'histoire', 'edite', 'compilee', 'par', 'des', 'les', 'une',
        'avec', 'dans', 'pour', 'sur', 'fin', 'xive', 'xve', 'xvie',
        'https', 'http', 'www', 'com', 'org', 'net', 'consultable', 'ligne',
        'recueilli', 'populaire', 'asbj', 'rnsen', 'asbjrnsen', 'norvegien', 'norvege'}
GENERIC_REFS = {'roi', 'reine', 'prince', 'princesse', 'esprit', 'grandmere', 'grandpere', 'enfant',
                'fille', 'fils', 'garcon', 'vieillard', 'marchand', 'paysan', 'chasseur', 'pecheur',
                'sultan', 'calife', 'derviche', 'mere', 'pere', 'femme', 'epoux', 'berger', 'meunier'}


def tok(s):
    s = unicodedata.normalize('NFKD', (s or '').lower())
    s = ''.join(ch for ch in s if not unicodedata.combining(ch))
    return set(t for t in re.findall(r'[a-z0-9]+', s) if len(t) >= 4) - STOP


def _segments(c):
    return (c.get('narration') or {}).get('segments') or []


def _siblings(prod_dir, exclude=None):
    """Productions soeurs non annulees : [(nom, conte_json, all_tokens)]."""
    excl_base = re.match(r'conte\d+', Path(exclude).name).group(0) if exclude and re.match(r'conte\d+', Path(exclude).name) else None
    out = []
    for sib in sorted(Path(prod_dir).parent.glob('*/conte.json')):
        if exclude and sib.parent.resolve() == Path(exclude).resolve():
            continue
        if excl_base:
            m = re.match(r'conte\d+', sib.parent.name)
            if m and m.group(0) == excl_base:
                continue  # lignee de versions (conte15 / conte15v2) : meme conte, pas un doublon
        if (sib.parent / 'CANCELLED.json').exists():
            continue
        try:
            o = json.loads(sib.read_text())
        except Exception:
            continue
        all_t = tok((o.get('title') or '') + ' ' + (o.get('origin') or '') + ' ' + ' '.join(_segments(o)))
        out.append((sib.parent.name, o, all_t))
    return out


def doublons(title, origin, ref_keys, prod_dir, exclude=None, segments=None):
    """Renvoie la liste des productions soeurs suspectes (non annulees)."""
    me_t, me_o = tok(title), tok(origin)
    me_all = tok((title or '') + ' ' + (origin or '') + ' ' + ' '.join(segments or []))
    me_refs = set(ref_keys or ())
    sibs = _siblings(prod_dir, exclude=exclude)
    # rarete d'un token = nombre de productions soeurs qui le contiennent
    rarity = {}
    for _, _, all_t in sibs:
        for t in all_t:
            rarity[t] = rarity.get(t, 0) + 1
    out = []
    for name, o, o_all in sibs:
        t, oo = tok(o.get('title')), tok(o.get('origin'))
        who = '%s (%s)' % (name, o.get('title', '?'))
        if me_t and me_t == t:
            out.append('titre identique a ' + who)
        if me_o and oo and len(me_o & oo) >= 3 and len(me_o & oo) / len(me_o | oo) >= 0.4:
            out.append('origine tres proche de ' + who)
        shared = sorted(k for k in (me_refs & {r.get('key', '') for r in o.get('references', [])})
                        if k not in GENERIC_REFS and len(k) >= 6)
        if len(shared) >= 2:
            out.append('personnages distinctifs %s deja dans %s' % (', '.join(shared), who))
        rare_shared = sorted(x for x in ((me_t | me_o) & o_all) if rarity.get(x, 0) <= 2)
        if len(rare_shared) >= 3 and any(len(x) >= 6 for x in rare_shared):
            out.append('vocabulaire distinctif partage avec %s: %s' % (who, ', '.join(rare_shared[:8])))
    return out
