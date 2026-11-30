#!/usr/bin/env python3
"""Look up a YouTube video for every song and save the results to ids.json.

Run it from this folder:  python3 resolve_ids.py
It reads your key from config.js (or the YT_API_KEY environment variable),
skips songs that already have an ID, saves after every lookup, and stops
cleanly when the daily quota runs out. Run it again the next day to continue.
The free quota allows about 100 lookups a day, so ~800 songs take about 8 days.
"""
import json, os, re, sys, urllib.request, urllib.parse, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))

def read_key():
    key = os.environ.get("YT_API_KEY", "").strip()
    if key:
        return key
    try:
        text = open(os.path.join(HERE, "config.js"), encoding="utf-8").read()
        m = re.search(r'apiKey:\s*"([^"]+)"', text)
        return m.group(1) if m else ""
    except OSError:
        return ""

def read_tracks():
    html = open(os.path.join(HERE, "index.html"), encoding="utf-8").read()
    m = re.search(r'<script type="text/plain" id="data">(.*?)</script>', html, re.S)
    tracks = []
    for line in m.group(1).splitlines():
        line = line.strip()
        if not line or line.startswith("## ") or " | " not in line:
            continue
        artist, song = line.split(" | ", 1)
        tracks.append((artist, song))
    return tracks

def lookup(key, artist, song):
    q = (artist.replace(" ft. ", " ") + " " + song).strip()
    params = urllib.parse.urlencode({
        "part": "snippet", "type": "video", "videoEmbeddable": "true",
        "videoCategoryId": "10", "maxResults": "1", "q": q, "key": key,
    })
    url = "https://www.googleapis.com/youtube/v3/search?" + params
    with urllib.request.urlopen(url, timeout=20) as r:
        data = json.load(r)
    items = data.get("items", [])
    return items[0]["id"]["videoId"] if items else None

def main():
    key = read_key()
    if not key:
        sys.exit("No API key found. Put it in config.js or set YT_API_KEY.")
    path = os.path.join(HERE, "ids.json")
    try:
        ids = json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError):
        ids = {}
    todo = []
    seen = set()
    for a, s in read_tracks():
        k = (a + " | " + s).lower()
        if k not in ids and k not in seen:
            seen.add(k)
            todo.append((k, a, s))
    print(f"{len(ids)} saved, {len(todo)} to look up")
    done = 0
    for k, a, s in todo:
        try:
            vid = lookup(key, a, s)
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")
            if e.code == 403 and "quota" in body.lower():
                print(f"Daily quota used up after {done} lookups. Run again tomorrow.")
                break
            sys.exit(f"HTTP {e.code}: {body[:300]}")
        if vid:
            ids[k] = vid
            done += 1
            with open(path, "w", encoding="utf-8") as f:
                json.dump(ids, f, ensure_ascii=False, indent=0)
            print("ok  ", a, "-", s)
        else:
            print("none", a, "-", s)
    print(f"Done. {len(ids)} songs saved in ids.json")

if __name__ == "__main__":
    main()
