"""3 lignes du suivi quotidien: total depuis le 15/01/2026 (API, heures-yt.csv), heures du dernier jour dispo, reste a faire pour 4000 h au 15/01/2027.
A lancer apres ytwh_update.py. Le dernier jour dispo est en general J-2 ou J-3 (delai de l'API)."""
import csv
from datetime import date, timedelta
f = "/home/instinct/suivi-tabac/heures-yt.csv"
H = {r["date"]: float(r.get("h_public") or r["h_videos"]) for r in csv.DictReader(open(f))}   # videos longues publiques seulement (estimation API, hors Shorts, non repertoriees, privees): les heures des Shorts ne comptent pas pour les 4 000 h
START = "2026-01-15"; GOAL = 4000.0; END = date(2027, 1, 15)
last = max(H); tot = sum(v for k, v in H.items() if k >= START)
left = GOAL - tot; days = (END - date.fromisoformat(last)).days
print("Total depuis le 15/01/2026 : %.0f h (API, jusqu'au %s)" % (tot, last))
print("Heures du %s : %.1f h (veille %s : %s)" % (last, H[last], (date.today() - timedelta(days=1)).isoformat(), H.get((date.today() - timedelta(days=1)).isoformat(), "pas encore dispo")))
print("Reste %.0f h sur %d jours jusqu'au 15/01/2027, soit %.1f h/jour necessaires" % (left, days, left / days if days > 0 else 0))
