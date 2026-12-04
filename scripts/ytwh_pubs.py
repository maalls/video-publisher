"""Publications de la chaine Nantomas (API YouTube, lecture seule) -> suivi-tabac/publications-yt.json
[{date (Paris), kind L|S, title, id, privacy, dur_s}]. Short = duree <= 180 s (regle YouTube depuis oct. 2024; approximation de la classification Analytics)."""
import sys, json, re, urllib.parse, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo
sys.path.insert(0, "/home/instinct/video-publisher/src")
from video_publisher import tokvault
D = "/home/instinct/video-publisher/var/project/nantomas/secrets/"
t = tokvault.read_json(D + "youtube-token.json"); raw = tokvault.read_json(D + "youtube-web-client.json"); c = raw.get("web") or raw.get("installed")
tok = json.loads(urllib.request.urlopen(urllib.request.Request("https://oauth2.googleapis.com/token", data=urllib.parse.urlencode({"client_id": c["client_id"], "client_secret": c["client_secret"], "refresh_token": t["refresh_token"], "grant_type": "refresh_token"}).encode()), timeout=40).read())["access_token"]
def api(path, **p):
    return json.loads(urllib.request.urlopen(urllib.request.Request("https://www.googleapis.com/youtube/v3/" + path + "?" + urllib.parse.urlencode(p), headers={"Authorization": "Bearer " + tok}), timeout=40).read())
up = api("channels", part="contentDetails", mine="true")["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
ids, pt = [], None
while True:
    r = api("playlistItems", part="contentDetails", playlistId=up, maxResults=50, **({"pageToken": pt} if pt else {}))
    ids += [i["contentDetails"]["videoId"] for i in r["items"]]; pt = r.get("nextPageToken")
    if not pt: break
def dur(s):
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", s); g = [int(x or 0) for x in m.groups()]
    return g[0] * 86400 + g[1] * 3600 + g[2] * 60 + g[3]
out = []
for i in range(0, len(ids), 50):
    for v in api("videos", part="snippet,contentDetails,status", id=",".join(ids[i:i + 50]))["items"]:
        d = dur(v["contentDetails"]["duration"])
        dt = datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00")).astimezone(ZoneInfo("Europe/Paris"))
        out.append({"date": dt.date().isoformat(), "kind": "S" if d <= 180 else "L", "title": v["snippet"]["title"], "id": v["id"], "privacy": v["status"]["privacyStatus"], "dur_s": d})
json.dump(out, open("/home/instinct/suivi-tabac/publications-yt.json", "w"), ensure_ascii=False, indent=1)
print(len(out), "videos;", sum(1 for o in out if o["privacy"] == "public"), "publiques")
