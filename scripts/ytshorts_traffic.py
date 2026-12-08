"""Vues des videos longues Nantomas venues de chaque Short (lien 'video associee').
Lecture seule, API YouTube Analytics + Data API. Sortie: lignes compactes pour le rapport 20:40.
Note API: maxResults > 25 sur insightTrafficSourceDetail -> HTTP 500; filtre VIDEO_REMIXES non supporte (400)."""
import sys, json, re, urllib.parse, urllib.request
from datetime import date, timedelta
sys.path.insert(0, "/home/instinct/video-publisher/src")
from video_publisher import tokvault
D = "/home/instinct/video-publisher/var/project/nantomas/secrets/"
t = tokvault.read_json(D + "youtube-token.json"); raw = tokvault.read_json(D + "youtube-web-client.json"); c = raw.get("web") or raw.get("installed")
tok = json.loads(urllib.request.urlopen(urllib.request.Request("https://oauth2.googleapis.com/token", data=urllib.parse.urlencode({"client_id": c["client_id"], "client_secret": c["client_secret"], "refresh_token": t["refresh_token"], "grant_type": "refresh_token"}).encode()), timeout=30).read())["access_token"]
def api(u, params):
    try:
        return json.loads(urllib.request.urlopen(urllib.request.Request(u + "?" + urllib.parse.urlencode(params), headers={"Authorization": "Bearer " + tok}), timeout=40).read())
    except urllib.error.HTTPError as e:
        print("note: requete ignoree (%s)" % e.code, file=sys.stderr)
        return {}
A = "https://youtubeanalytics.googleapis.com/v2/reports"
V3 = "https://www.googleapis.com/youtube/v3/videos"
end = date.today() - timedelta(days=1); start = (end - timedelta(days=27)).isoformat()
CLASS_CACHE = "/home/instinct/video-publisher/var/short-class-cache.json"
def est_short(vid, duree):
    """Short ou non, via le canonical de la page /shorts/ (un vrai Short garde /shorts/, une video normale renvoie /watch).
    Cache disque persistant; repli sur la duree si la page est illisible."""
    try: cache = json.load(open(CLASS_CACHE))
    except Exception: cache = {}
    if vid in cache: return cache[vid]
    res = None
    try:
        req = urllib.request.Request("https://www.youtube.com/shorts/" + vid, headers={"User-Agent": "Mozilla/5.0", "Cookie": "CONSENT=YES+cb"})
        html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
        m = re.search(r'rel="canonical" href="https://www\.youtube\.com/(shorts/|watch\?v=)', html)
        if m: res = m.group(1) == "shorts/"
    except Exception: pass
    if res is None: res = duree <= 61
    cache[vid] = res
    try: json.dump(cache, open(CLASS_CACHE, "w"))
    except Exception: pass
    return res
def duree_s(iso):
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m: return 9999
    h, mn, s_ = (int(x) if x else 0 for x in m.groups())
    return h * 3600 + mn * 60 + s_
longs = [r[0] for r in api(A, {"ids": "channel==MINE", "startDate": start, "endDate": end.isoformat(), "metrics": "estimatedMinutesWatched", "dimensions": "video", "filters": "creatorContentType==videoOnDemand", "sort": "-estimatedMinutesWatched", "maxResults": 10}).get("rows", [])]
refs = {}   # video longue -> {id referent: vues}
for lv in longs:
    for r in api(A, {"ids": "channel==MINE", "startDate": start, "endDate": end.isoformat(), "metrics": "views", "dimensions": "insightTrafficSourceDetail", "filters": "video==%s;insightTrafficSourceType==RELATED_VIDEO" % lv, "sort": "-views", "maxResults": 10}).get("rows", []):
        refs.setdefault(lv, {})[r[0]] = r[1]
ids = list(dict.fromkeys(longs + [s for g in refs.values() for s in g]))
titles, pub, shorts = {}, {}, set()
for i in range(0, len(ids), 50):
    for v in api(V3, {"part": "snippet,status,contentDetails", "id": ",".join(ids[i:i + 50])}).get("items", []):
        titles[v["id"]] = v["snippet"]["title"][:40]; pub[v["id"]] = v["status"]["privacyStatus"] == "public"
        if est_short(v["id"], duree_s(v["contentDetails"].get("duration"))): shorts.add(v["id"])
total_rows = []
for lv, g in refs.items():
    if not pub.get(lv): continue
    got = {s: n for s, n in g.items() if s in shorts}
    if got:
        det = ", ".join("%s %d" % (titles.get(s, s), n) for s, n in sorted(got.items(), key=lambda x: -x[1]))
        total_rows.append("%s: %d vues referees par des Shorts (%s)" % (titles.get(lv, lv), sum(got.values()), det))
if total_rows:
    print("Vues referees par les Shorts (28 j, API: referent RELATED_VIDEO, pas des clics prouves sur le lien):")
    for line in total_rows: print("- " + line)
else:
    print("Vues referees par les Shorts (28 j): aucune pour l'instant.")
