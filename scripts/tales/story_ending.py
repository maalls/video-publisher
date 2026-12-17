"""Contract for the final story image (not the separate channel CTA)."""
import math
import re
from split_narration import sentences_of


def required(conte):
    episode = re.match(r'^conte(\d+)(?:-|$)', conte.get('id', ''))
    return bool(episode and int(episode[1]) >= 34) or any(
        p.get('story_role') == 'moral' for p in conte.get('plans', []))


def is_moral(plan):
    return plan.get('story_role') == 'moral'


def problems(conte):
    if not required(conte):
        return []
    plans = conte['plans']
    if len(plans) < 3 or not is_moral(plans[-1]) or sum(map(is_moral, plans)) != 1:
        return ['Prévoir un seul plan de morale après la résolution, dans la revue des images.']
    issues = []
    last, previous = plans[-1], plans[-2]
    if previous.get('story_role') != 'resolution':
        issues.append('Marquer le dernier plan du récit comme résolution, avant la morale.')
    if last.get('render') != 'still' or last.get('on_screen_text') is not False:
        issues.append('La morale doit être une illustration fixe, sans titre ni sous-titres.')
    segments = conte['narration']['segments']
    total = sum(len(sentences_of(s)) for s in segments)
    final = len(sentences_of(segments[-1])) if segments else 0
    if final not in (1, 2) or last.get('phrases') != [total-final+1, total] or previous.get('phrases', [0,0])[-1] != total-final:
        issues.append('Réserver à la morale un segment de voix distinct, après la résolution.')
    return issues


def before_moral(events, onset):
    """Leave the title/subtitle track blank as soon as the moral still appears."""
    cut = math.floor((onset - 0.001) * 100) / 100
    return [dict(event, end=min(event['end'], cut)) for event in events
            if event['start'] < min(event['end'], cut)]


def pacing(conte, edges, phrases, land):
    """Numbers for an editorial listen, not a prescribed running time."""
    plans = []
    for k, plan in enumerate(conte['plans']):
        a, b = plan['phrases']
        first, last = phrases[a - 1], phrases[b - 1]
        entry = edges[k] if k == 0 else edges[k] - .25
        cut = edges[k + 1] if k + 1 == len(conte['plans']) else edges[k + 1] - .25
        end_of_speech = last['start'] + last['duration']
        end = land if is_moral(plan) else cut
        plans.append(dict(plan=plan['name'], role=plan.get('story_role'), image_in_s=round(entry,3),
                          next_image_in_s=round(end,3), voice_in_s=round(first['start'],3),
                          voice_out_s=round(end_of_speech,3), hold_after_voice_s=round(end-end_of_speech,3)))
    return dict(plans=plans, note='Écouter le passage résolution → morale à vitesse normale : ne pas décider au seul chronomètre.')
