"""Dump JSON des statuts YouTube live (privacyStatus, publishAt) de tous les contes.

Usage: python3 scripts/tales/yt_status_dump.py  ->  {"<video_id>": {"privacyStatus": ..., "publishAt": ...}}
Lit state/*-youtube.json, interroge videos.list par lots de 50. Sortie JSON sur stdout."""
import glob, json, os, sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))
import requests
from video_publisher import tokvault

BASE = os.path.join(os.path.dirname(__file__), "..", "..", "var", "project", "tales")
TOKEN = os.environ.get("YOUTUBE_TOKEN_FILE", os.path.join(BASE, "secrets", "youtube-token.json"))
API = "https://www.googleapis.com/youtube/v3/videos"


def main():
    token = tokvault.read_json(TOKEN)
    session = requests.Session()
    expiry = token.get("expiry")
    refresh = not token.get("token")
    if expiry:
        dt = datetime.fromisoformat(expiry.replace("Z", "+00:00"))
        refresh = refresh or dt <= datetime.now(timezone.utc) + timedelta(seconds=120)
    if refresh:
        r = session.post("https://oauth2.googleapis.com/token", data={
            "grant_type": "refresh_token",
            "refresh_token": token["refresh_token"],
            "client_id": token["client_id"],
            "client_secret": token["client_secret"]}, timeout=60)
        r.raise_for_status()
        updated = r.json()
        token["token"] = updated["access_token"]
        if updated.get("refresh_token"):
            token["refresh_token"] = updated["refresh_token"]
        token["expiry"] = (datetime.now(timezone.utc) + timedelta(seconds=int(updated["expires_in"]))).isoformat().replace("+00:00", "Z")
        tokvault.write_json(TOKEN, token)
    session.headers["Authorization"] = "Bearer " + token["token"]

    ids = []
    for f in glob.glob(os.path.join(BASE, "state", "*-youtube.json")):
        try:
            v = json.load(open(f)).get("video_id")
            if v:
                ids.append(v)
        except Exception:
            pass
    out = {}
    for i in range(0, len(ids), 50):
        r = session.get(API, params={"part": "status", "id": ",".join(ids[i:i+50])}, timeout=60)
        r.raise_for_status()
        for item in r.json().get("items", []):
            st = item.get("status") or {}
            out[item["id"]] = {"privacyStatus": st.get("privacyStatus", ""), "publishAt": st.get("publishAt", "")}
    json.dump(out, sys.stdout)


if __name__ == "__main__":
    main()
