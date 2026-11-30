"""Heures de visionnage YouTube (lecture seule, jeton rafraichi en memoire, jamais affiche)."""
import sys, json, urllib.parse, urllib.request, urllib.error
from datetime import date, timedelta
sys.path.insert(0, "/home/instinct/video-publisher/src")
from video_publisher import tokvault
D = "/home/instinct/video-publisher/var/project/" + (sys.argv[1] if len(sys.argv) > 1 else "nantomas") + "/secrets/"
t = tokvault.read_json(D + "youtube-token.json"); raw = tokvault.read_json(D + "youtube-web-client.json")
c = raw.get("web") or raw.get("installed")
r = json.loads(urllib.request.urlopen(urllib.request.Request("https://oauth2.googleapis.com/token", data=urllib.parse.urlencode({"client_id": c["client_id"], "client_secret": c["client_secret"], "refresh_token": t["refresh_token"], "grant_type": "refresh_token"}).encode()), timeout=30).read())
tok = r["access_token"]; print("scopes:", [s.split("/")[-1] for s in r.get("scope", "").split()])
def rep(**p):
    q = urllib.request.Request("https://youtubeanalytics.googleapis.com/v2/reports?" + urllib.parse.urlencode(p), headers={"Authorization": "Bearer " + tok})
    try: return json.loads(urllib.request.urlopen(q, timeout=40).read())
    except urllib.error.HTTPError as e: return {"error": e.code, "body": e.read().decode()[:300]}
end = date.today() - timedelta(days=1); start = end - timedelta(days=364)
a = rep(ids="channel==MINE", startDate=start.isoformat(), endDate=end.isoformat(), metrics="estimatedMinutesWatched,views", dimensions="day", sort="day")
print(json.dumps(a)[:200] if "error" in a else "")
rows = a.get("rows", [])
print("jours:", len(rows), "du", rows[0][0] if rows else None, "au", rows[-1][0] if rows else None)
print("heures 365j:", round(sum(x[1] for x in rows)/60, 1), "vues:", sum(x[2] for x in rows))
print("heures 28 derniers j:", round(sum(x[1] for x in rows[-28:])/60, 1), " 7 derniers j:", round(sum(x[1] for x in rows[-7:])/60, 1))
json.dump(rows, open("/tmp/ytwh-daily.json", "w"))
# le format long (hors Shorts) / par type
b = rep(ids="channel==MINE", startDate=start.isoformat(), endDate=end.isoformat(), metrics="estimatedMinutesWatched,views", dimensions="creatorContentType")
print("par type:", json.dumps(b)[:300])
