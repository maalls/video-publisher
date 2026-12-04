"""Tableau jour par jour des heures de visionnage (API, h_public) + graphe, pour le rapport du soir.
Usage: python3 ytwh_table.py [csv] [dossier_sortie] [nb_jours=30] [publications-yt.json] (cree par ytwh_pubs.py)
Sorties: ytwh-graphe.png, ytwh-tableau.png, et 2 lignes de resume sur stdout.
Besoin de matplotlib. Pour chaque jour D: cumul depuis le 15/01/2026 inclus D, et h/jour necessaires = (4000 - cumul) / jours entre D et le 15/01/2027."""
import csv, sys
from datetime import date, timedelta
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.dates
f = sys.argv[1] if len(sys.argv) > 1 else "/home/instinct/suivi-tabac/heures-yt.csv"
out = sys.argv[2] if len(sys.argv) > 2 else "."
N = int(sys.argv[3]) if len(sys.argv) > 3 else 30
import json, os
PF = sys.argv[4] if len(sys.argv) > 4 else "/home/instinct/suivi-tabac/publications-yt.json"
P = {}
if os.path.exists(PF):
    for o in json.load(open(PF)):
        if o["privacy"] == "public": P.setdefault(date.fromisoformat(o["date"]), []).append(o)
J = ["lun", "mar", "mer", "jeu", "ven", "sam", "dim"]
def pubtxt(d):
    l = P.get(d, [])
    if not l: return ""
    if len(l) == 1: return l[0]["kind"] + " " + l[0]["title"].split("#")[0].strip()[:18]
    return " ".join("%s x%d" % (k, sum(1 for o in l if o["kind"] == k)) for k in "LS" if any(o["kind"] == k for o in l))
START, GOAL, END = date(2026, 1, 15), 4000.0, date(2027, 1, 15)
H = {date.fromisoformat(r["date"]): float(r.get("h_public") or r["h_videos"]) for r in csv.DictReader(open(f))}
last = max(H); today = date.today()
rows = []; cum = sum(v for k, v in H.items() if START <= k < last - timedelta(days=N - 1))
d = last - timedelta(days=N - 1)
while d <= last:
    h = H.get(d, 0.0); cum += h
    rem = (END - d).days
    rows.append((d, h, cum, (GOAL - cum) / rem if rem > 0 else 0.0, False)); d += timedelta(days=1)
tot = cum; pend = []
d = last + timedelta(days=1)
while d <= today:
    pend.append(d); d += timedelta(days=1)
for d in pend: rows.append((d, None, None, None, True))
# graphe: un seul line chart (memes unites h/jour, meme axe)
dd = [r for r in rows if not r[4]]
x = [r[0] for r in dd]
fig, ax = plt.subplots(figsize=(7, 5.5))
ax.plot(x, [r[1] for r in dd], color="#2563eb", lw=2, label="Heures de visionnage du jour")
ax.plot(x, [r[3] for r in dd], color="#dc2626", lw=2, ls="--", label="h/jour necessaires (4000 h au 15/01/2027)")
for p in pend: ax.axvspan(p - timedelta(hours=12), p + timedelta(hours=12), color="#fbbf24", alpha=.4)
hv = {r[0]: r[1] for r in dd}
for k, col, mk, lab, off in (("L", "#16a34a", "^", "Video longue publiee", 0), ("S", "#f97316", "D", "Short publie", 0)):
    xs = [d for d in P if any(o["kind"] == k for o in P[d]) and d >= rows[0][0]]
    ax.scatter(xs, [hv.get(d, 0.0) for d in xs], c=col, marker=mk, s=110, edgecolor="white", linewidth=1, label=lab, zorder=5)
ax.set_title("Nantomas: heures/jour, besoin et publications" + ("\n(jaune: jours pas encore dispo, retard API)" if pend else ""), fontsize=11)
ax.set_ylabel("heures par jour"); ax.grid(alpha=.3); ax.legend(loc="upper left", fontsize=8)
ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%d/%m")); ax.xaxis.set_major_locator(matplotlib.dates.DayLocator(interval=3))
fig.autofmt_xdate(); fig.tight_layout(); fig.savefig(out + "/ytwh-graphe.png", dpi=120); plt.close(fig)
# tableau
n = len(rows); fig = plt.figure(figsize=(8, 0.34 * (n + 3)))
ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off")
cells = []
for r in reversed(rows):
    if r[4]: cells.append([J[r[0].weekday()], r[0].strftime("%d/%m"), "en attente", "-", "-", pubtxt(r[0])])
    else: cells.append([J[r[0].weekday()], r[0].strftime("%d/%m"), "%.1f" % r[1], "%.0f" % r[2], "%.1f" % r[3], pubtxt(r[0])])
t = ax.table(cellText=cells, colLabels=["Jour", "Date", "Heures", "Cumul", "h/j requises", "Publie (L=longue, S=short)"], loc="center", cellLoc="center")
t.auto_set_font_size(False); t.set_fontsize(11); t.scale(1, 1.5); t.auto_set_column_width([0, 1, 2, 3, 4, 5])
for (i, j), c in t.get_celld().items():
    if i == 0: c.set_facecolor("#1f2937"); c.set_text_props(color="white", weight="bold")
    elif cells[i - 1][2] == "en attente": c.set_facecolor("#fde68a")
    elif i % 2 == 0: c.set_facecolor("#f3f4f6")
fig.savefig(out + "/ytwh-tableau.png", dpi=110); plt.close(fig)
r = rows[len(rows) - 1 - len(pend)]
print("Cumul %.0f h au %s (API), %.1f h ce jour-la; il faut %.1f h/jour jusqu'au 15/01/2027." % (r[2], r[0].strftime("%d/%m"), r[1], r[3]))
print("Jours en attente (retard API): %s." % (", ".join(p.strftime("%d/%m") for p in pend) or "aucun"))
