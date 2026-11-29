"""Catalogue des musiques autorisees (music_by_culture.json 'catalog'): licence verifiee, credit genere.
Licences admises: CC BY (toute version), CC0, domaine public. Jamais -SA/-NC/-ND."""
import json
import re
from pathlib import Path

PATH = Path(__file__).parent / 'music_by_culture.json'


def load():
    return json.load(open(PATH))


def find(title, data=None):
    for t in (data or load()).get('catalog', []):
        if t['title'] == title:
            return t
    return None


def license_ok(lic):
    l = (lic or '').strip()
    if re.fullmatch(r'CC0( 1\.0)?', l) or l.lower() in ('public domain', 'domaine public'):
        return True
    return bool(re.fullmatch(r'CC BY \d\.\d', l))


def problems(title, data=None):
    """Liste des raisons pour lesquelles la piste ne peut pas etre publiee (vide = OK)."""
    t = find(title, data)
    if not t:
        return ['piste "%s" absente du catalogue (licence non verifiee)' % title]
    err = []
    if not license_ok(t.get('license')):
        err.append('licence "%s" non autorisee (CC BY, CC0 ou domaine public seulement)' % t.get('license'))
    for k in ('artist', 'license_url', 'source_url', 'country', 'verified'):
        if not t.get(k):
            err.append('champ "%s" manquant' % k)
    return err


def credit(title, data=None):
    """Lignes de credit pour les legendes, depuis le catalogue."""
    t = find(title, data)
    if not t or problems(title, data):
        raise ValueError('musique sans licence verifiee: %s %s' % (title, problems(title, data)))
    site = ' (%s)' % t['credit_site'] if t.get('credit_site') else ''
    l = t['license']
    m = re.fullmatch(r'CC BY (\d\.\d)', l)
    if m:
        lic = 'Licence Creative Commons Attribution %s : %s' % (m.group(1), t['license_url'])
    elif l.startswith('CC0'):
        lic = 'Dedicace CC0 (domaine public) : %s' % t['license_url']
    else:
        lic = 'Domaine public : %s' % t['source_url']
    return 'Musique : "%s" de %s%s.\n%s' % (t['title'], t['artist'], site, lic)
