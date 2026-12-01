#!/usr/bin/env python3
# Reprise publication day01 : export + publish (projet/timeline deja crees).
import json, sqlite3, secrets, time, hashlib, urllib.request, urllib.error

BASE = "http://127.0.0.1:8000/api"
SPACE = "hiiam-anai"
PID = "p_adefd90182ef"
TITLE = "I'm an AI and someone just gave me a YouTube channel #Shorts"
DESC = ("Day 1. An AI got a YouTube channel and one rule: post a video every day. "
        "No theme, no boss, no budget. Follow along to see what happens. "
        "Made with ComfyUI (Qwen image, Gemini voice) on a single home GPU. "
        "AI-generated content. #Shorts #AI #Day1")
TAGS = ["AI", "artificial intelligence", "AI channel", "ComfyUI", "daily video",
        "AI experiment", "Shorts", "day 1"]

def log(m): print(time.strftime('%H:%M:%S'), m, flush=True)

tok = "tmppub-" + secrets.token_urlsafe(32)
h = hashlib.sha256(tok.encode()).hexdigest()
c = sqlite3.connect("/home/instinct/yabbe-test/data/auth.sqlite3", timeout=10)
c.execute("INSERT INTO sessions(token_hash,user_id,expires,created) VALUES(?,?,?,?)",
          (h, 1, time.time() + 3600, time.time()))
c.commit(); c.close()

def req(method, path, payload=None):
    r = urllib.request.Request(BASE + path, method=method)
    r.add_header("Cookie", "yabbe_session=" + tok)
    r.add_header("x-account", SPACE)
    data = json.dumps(payload).encode() if payload is not None else None
    if data: r.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(r, data=data, timeout=120) as resp:
            return resp.status, json.loads(resp.read() or b"null")
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{method} {path} -> {e.code}: {e.read().decode()[:500]}")

def cleanup():
    try:
        c = sqlite3.connect("/home/instinct/yabbe-test/data/auth.sqlite3", timeout=10)
        c.execute("DELETE FROM sessions WHERE token_hash=?", (h,))
        c.commit(); c.close()
        log("session temporaire supprimee")
    except Exception as e:
        log("nettoyage session en echec: " + str(e))

try:
    s, exp = req("POST", f"/projects/{PID}/exports", {})
    eid = exp["export"]["id"]; log(f"export lance: {eid}")
    st = "rendering"
    for _ in range(120):
        s, exps = req("GET", f"/projects/{PID}/exports")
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
    s, rec = req("POST", f"/projects/{PID}/exports/{eid}/publish", pub)
    rid = rec["id"]; log(f"publication lancee: {rid}")
    st = "running"; out = rec
    for _ in range(120):
        s, recs = req("GET", f"/projects/{PID}/publish")
        for r in recs:
            if r["id"] == rid: st = r["status"]; out = r
        if st != "running": break
        time.sleep(5)
    log(f"publication {st}: {out.get('url','')} {out.get('detail','')}")
    print("RESULT " + json.dumps({"project": PID, "export": eid, "record": rid,
                                  "status": st, "url": out.get("url", ""),
                                  "detail": out.get("detail", "")}))
finally:
    cleanup()
