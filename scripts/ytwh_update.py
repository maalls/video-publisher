"""Met a jour suivi-tabac/heures-yt.csv (heures de visionnage par jour, API YouTube Analytics, lecture seule)
et imprime la ligne du rapport quotidien. Les valeurs relevees a la main par Malo (Studio, heures eligibles)
sont dans suivi-tabac/heures-yt-studio.csv (date,heures)."""
import sys, csv, json, os, urllib.parse, urllib.request
from datetime import date, timedelta
sys.path.insert(0, "/home/instinct/video-publisher/src")
from video_publisher import tokvault
D = "/home/instinct/video-publisher/var/project/nantomas/secrets/"; S = "/home/instinct/suivi-tabac/"
t = tokvault.read_json(D + "youtube-token.json"); raw = tokvault.read_json(D + "youtube-web-client.json"); c = raw.get("web") or raw.get("installed")
tok = json.loads(urllib.request.urlopen(urllib.request.Request("https://oauth2.googleapis.com/token", data=urllib.parse.urlencode({"client_id": c["client_id"], "client_secret": c["client_secret"], "refresh_token": t["refresh_token"], "grant_type": "refresh_token"}).encode()), timeout=30).read())["access_token"]
end = date.today() - timedelta(days=1); start = end - timedelta(days=364)
q = urllib.request.Request("https://youtubeanalytics.googleapis.com/v2/reports?" + urllib.parse.urlencode({"ids": "channel==MINE", "startDate": start.isoformat(), "endDate": end.isoformat(), "metrics": "estimatedMinutesWatched,views", "dimensions": "day,creatorContentType", "sort": "day"}), headers={"Authorization": "Bearer " + tok})
rows = json.loads(urllib.request.urlopen(q, timeout=40).read()).get("rows", [])
# Hours of unlisted/private long videos (current privacy status) per day: they do not count for the 4,000 h threshold.
def api(u, params):
    return json.loads(urllib.request.urlopen(urllib.request.Request(u + "?" + urllib.parse.urlencode(params), headers={"Authorization": "Bearer " + tok}), timeout=40).read())
A = "https://youtubeanalytics.googleapis.com/v2/reports"
vids = [r[0] for r in api(A, {"ids": "channel==MINE", "startDate": start.isoformat(), "endDate": end.isoformat(), "metrics": "estimatedMinutesWatched", "dimensions": "video", "filters": "creatorContentType==videoOnDemand", "sort": "-estimatedMinutesWatched", "maxResults": 200}).get("rows", [])]
nonpub = []
for i in range(0, len(vids), 50):
    for v in api("https://www.googleapis.com/youtube/v3/videos", {"part": "status", "id": ",".join(vids[i:i + 50])}).get("items", []):
        if v["status"]["privacyStatus"] != "public": nonpub.append(v["id"])
np_min = {}
if nonpub:
    for d, mn in api(A, {"ids": "channel==MINE", "startDate": start.isoformat(), "endDate": end.isoformat(), "metrics": "estimatedMinutesWatched", "dimensions": "day", "filters": "video==" + ",".join(nonpub) + ";creatorContentType==videoOnDemand", "sort": "day"}).get("rows", []): np_min[d] = mn
print("videos longues non publiques (non repertoriees/privees):", len(nonpub), "sur", len(vids), "->", round(sum(np_min.values()) / 60, 1), "h")
# creatorContentType comes back in camelCase (videoOnDemand, shorts, liveStream, story): match without case or underscores.
# An unknown type must never fall into the long-video column (it used to, and Shorts were counted as long videos).
K = {"videoondemand": 0, "shorts": 1, "livestream": 2}
new = {}
for d, ty, mn, v in rows:
    x = new.setdefault(d, [0, 0, 0, 0, np_min.get(d, 0)]); x[3] += v
    k = K.get(ty.replace("_", "").lower())
    if k is None: print("type ignore (ni video longue, ni Shorts, ni live):", ty, mn); continue
    x[k] += mn
f = S + "heures-yt.csv"; old = {}
if os.path.exists(f):
    for r in csv.DictReader(open(f)): old[r["date"]] = [int(r["min_videos"]), int(r["min_shorts"]), int(r["min_live"]), int(r["vues"]), int(r.get("min_nonpublic") or 0)]
for d in new: old[d] = new[d]   # l'API revise les derniers jours: on ecrase avec la derniere lecture
with open(f + ".tmp", "w") as o:
    w = csv.writer(o); w.writerow(["date", "min_videos", "min_shorts", "min_live", "vues", "min_nonpublic", "h_videos", "h_shorts", "h_public"])
    for d in sorted(old): w.writerow([d] + old[d] + [round(old[d][0] / 60, 2), round(old[d][1] / 60, 2), round((old[d][0] - old[d][4]) / 60, 2)])
os.replace(f + ".tmp", f); os.chmod(f, 0o600)
days = sorted(old); last = days[-1]
h = lambda ds: sum(old[d][0] - old[d][4] for d in ds) / 60   # videos longues PUBLIQUES seulement (hors Shorts, live, non repertoriees, privees)
hs = lambda ds: sum(old[d][1] for d in ds) / 60
win = [d for d in days if d > (end - timedelta(days=365)).isoformat()]
print("API: %d jours, dernier jour dispo %s, videos longues: %.0f h sur 365 j glissants, %.1f h sur 7 j; Shorts: %.0f h (365 j), non comptes" % (len(days), last, h(win), h(days[-7:]), hs(win)))
tgt = date(2027, 1, 15); w0 = (tgt - timedelta(days=365)).isoformat()
out = h([d for d in days if d < w0])
print("sortiront de la fenetre d'ici le 15/01 (jours avant %s): %.0f h" % (w0, out))
