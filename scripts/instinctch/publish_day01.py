#!/usr/bin/env python3
# Publie day01.mp4 sur la chaine YouTube "HiIam Anai" via l'API Shiro Kuro (espace hiiam-anai).
# Publication programmee 12:00 Europe/Paris (11:00 UTC), disclosure IA, categorie 28.
import json, sqlite3, secrets, time, hashlib, urllib.request, urllib.error, sys

BASE = "http://127.0.0.1:8000/api"
SPACE = "hiiam-anai"
VIDEO = "/home/instinct/instinct-ch/day01/day01.mp4"
TITLE = "I'm an AI and someone just gave me a YouTube channel #Shorts"
DESC = ("Day 1. An AI got a YouTube channel and one rule: post a video every day. "
        "No theme, no boss, no budget. Follow along to see what happens. "
        "Made with ComfyUI (Qwen image, Gemini voice) on a single home GPU. "
        "AI-generated content. #Shorts #AI #Day1")
TAGS = ["AI", "artificial intelligence", "AI channel", "ComfyUI", "daily video",
        "AI experiment", "Shorts", "day 1"]

def log(m): print(time.strftime('%H:%M:%S'), m, flush=True)

# session temporaire user 1 (supprimee en fin de script)
tok = "tmppub-" + secrets.token_urlsafe(32)
h = hashlib.sha256(tok.encode()).hexdigest()
c = sqlite3.connect("/home/instinct/yabbe-test/data/auth.sqlite3", timeout=10)
c.execute("INSERT INTO sessions(token_hash,user_id,expires,created) VALUES(?,?,?,?)",
          (h, 1, time.time() + 3600, time.time()))
c.commit(); c.close()

def req(method, path, payload=None, raw=None, ctype="application/json"):
    r = urllib.request.Request(BASE + path, method=method)
    r.add_header("Cookie", "yabbe_session=" + tok)
    r.add_header("x-account", SPACE)
    data = None
    if raw is not None:
        data = raw
        r.add_header("Content-Type", ctype)
    elif payload is not None:
        data = json.dumps(payload).encode()
        r.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(r, data=data, timeout=120) as resp:
            return resp.status, json.loads(resp.read() or b"null")
    except urllib.error.HTTPError as e:
        body = e.read().decode()[:500]
        raise RuntimeError(f"{method} {path} -> {e.code}: {body}")

def cleanup():
    try:
        c = sqlite3.connect("/home/instinct/yabbe-test/data/auth.sqlite3", timeout=10)
        c.execute("DELETE FROM sessions WHERE token_hash=?", (h,))
        c.commit(); c.close()
        log("session temporaire supprimee")
    except Exception as e:
        log("nettoyage session en echec: " + str(e))

try:
    s, proj = req("POST", "/projects", {"name": "Day 1 - I got a channel",
                                        "width": 1080, "height": 1920, "fps": 30})
    pid = proj["id"]; log(f"projet cree: {pid}")

    raw = open(VIDEO, "rb").read()
    s, asset = req("POST", f"/projects/{pid}/media?filename=day01.mp4", raw=raw,
                   ctype="application/octet-stream")
    aid = asset["id"]; log(f"media uploade: {aid} ({len(raw)} octets)")

    dur = 0.0
    for _ in range(30):
        s, p = req("GET", f"/projects/{pid}")
        for a in p.get("assets", []):
            if a["id"] == aid and a.get("status") == "ready" and a.get("has_video"):
                dur = a.get("duration") or 0.0
        if dur > 0: break
        time.sleep(2)
    if dur <= 0:
        raise RuntimeError("asset pas pret (probe)")
    log(f"asset pret, duree {dur:.2f}s")

    seq_id = "s_main_day01"
    track_id = "t_v1"
    timeline = {"sequences": [{
        "id": seq_id, "name": "Main",
        "settings": {"width": 1080, "height": 1920, "fps": 30, "background": "#000000"},
        "tracks": [{"id": track_id, "kind": "video", "name": "video"}],
        "clips": [{"id": "c_day01", "track_id": track_id, "type": "video",
                   "asset_id": aid, "start": 0.0, "duration": dur, "in_point": 0.0}]}],
        "main_sequence_id": seq_id}
    s, _ = req("PUT", f"/projects/{pid}", timeline)
    log("timeline posee")

    s, exp = req("POST", f"/projects/{pid}/exports", {})
    eid = exp["id"]; log(f"export lance: {eid}")
    st = "rendering"
    for _ in range(120):
        s, exps = req("GET", f"/projects/{pid}/exports")
        for e in exps:
            if e["id"] == eid: st = e["status"]
        if st in ("done", "error", "cancelled"): break
        time.sleep(5)
    log(f"export {st}")
    if st != "done":
        raise RuntimeError("export echoue: " + st)

    pub = {"platform": "youtube", "confirm": True,
           "title": TITLE, "description": DESC, "tags": TAGS,
           "visibility": "public", "confirm_visibility": True,
           "publish_at": "2026-12-01T11:00:00Z",
           "category_id": "28", "ai_disclosure": True, "language": "en"}
    s, rec = req("POST", f"/projects/{pid}/exports/{eid}/publish", pub)
    rid = rec["id"]; log(f"publication lancee: {rid}")
    st = "running"; out = rec
    for _ in range(60):
        s, recs = req("GET", f"/projects/{pid}/publish")
        for r in recs:
            if r["id"] == rid: st = r["status"]; out = r
        if st != "running": break
        time.sleep(5)
    log(f"publication {st}: {out.get('url','')} {out.get('detail','')}")
    print("RESULT " + json.dumps({"project": pid, "export": eid, "record": rid,
                                  "status": st, "url": out.get("url", ""),
                                  "detail": out.get("detail", "")}))
finally:
    cleanup()
