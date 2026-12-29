import os, json, time, subprocess, threading, webbrowser
from flask import Flask, jsonify, request, send_from_directory

app = Flask(__name__, static_folder=".")
CONFIG_FILE = "config.json"
CACHE = {}
CACHE_TTL = 1800

def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"local_folder": ""}

def save_config(data):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def fetch_yt_full(query, limit=24):
    key = query.lower()
    if key in CACHE and (time.time() - CACHE[key]["ts"] < CACHE_TTL):
        return CACHE[key]["data"]
    try:
        cmd = ["python", "-m", "yt_dlp", "--flat-playlist", "--dump-single-json", f"ytsearch{limit + 10}:{query}"]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=18)
        data = json.loads(res.stdout)
        out = []
        for e in data.get("entries", []):
            vid = e.get("id")
            dur = e.get("duration") or 0
            if not vid or dur < 1300: continue
            mins = int(dur // 60)
            thumb = "https://i." + "ytimg.com" + "/vi/" + vid + "/hqdefault.jpg"
            out.append({"id": vid, "media_type": "yt_full", "title": e.get("title", "Full Stream"), "overview": f"Full-length stream ({mins} min) playing directly inside StreamHub.", "poster": thumb, "year": f"{mins}m"})
            if len(out) >= limit: break
        CACHE[key] = {"ts": time.time(), "data": out}
        return out
    except Exception:
        return []

@app.route("/images/<path:filename>")
def serve_images(filename): return send_from_directory("images", filename)

@app.route("/favicon.ico")
def favicon(): return send_from_directory("images", "logo.jpg")

@app.route("/")
def index(): return send_from_directory(".", "index.html")

@app.route("/api/config", methods=["GET", "POST"])
def api_config():
    cfg = load_config()
    if request.method == "POST":
        body = request.get_json(silent=True) or {}
        cfg["local_folder"] = body.get("local_folder", "").strip()
        save_config(cfg)
        return jsonify({"ok": True})
    return jsonify({"local_folder": cfg.get("local_folder", "")})

@app.route("/local_video/<path:filename>")
def serve_local_video(filename):
    folder = load_config().get("local_folder", "")
    if folder and os.path.isdir(folder):
        return send_from_directory(folder, filename)
    return "Not found", 404

def fetch_jpinx_channel(page=1):
    key = f"jpinx1_p{page}"
    if key in CACHE and (time.time() - CACHE[key]["ts"] < CACHE_TTL):
        return CACHE[key]["data"]
    try:
        ch_url = "".join(["https:/", "/www.", "youtube", ".com/@jpinx1/videos"])
        start = (page - 1) * 30 + 1
        end = page * 30
        cmd = ["python", "-m", "yt_dlp", "--flat-playlist", "--playlist-items", f"{start}:{end}", "--dump-single-json", ch_url]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
        data = json.loads(res.stdout)
        out = []
        for e in data.get("entries", []):
            vid = e.get("id")
            if not vid: continue
            dur = e.get("duration") or 0
            mins = f"{int(dur // 60)}m" if dur else "VIDEO"
            thumb = "".join(["https:/", "/i.", "ytimg", ".com/vi/", vid, "/hqdefault.jpg"])
            out.append({"id": vid, "media_type": "yt_full", "genre": "J.Pinx Official Channel (@jpinx1)", "title": e.get("title", "J.Pinx Upload"), "overview": "Official upload from @jpinx1 playing directly inside StreamHub.", "poster": thumb, "year": mins})
        CACHE[key] = {"ts": time.time(), "data": out}
        return out
    except Exception:
        return []
@app.route("/api/feed")
def api_feed():
    page = int(request.args.get("page", 1))
    cat = request.args.get("cat", "all")
    q = request.args.get("q", "").strip()
    items = []
    if page == 1 and cat in ("all", "local"):
        local_dir = load_config().get("local_folder", "").strip()
        if local_dir and os.path.isdir(local_dir):
            for v in os.listdir(local_dir):
                if v.lower().endswith((".mp4", ".webm", ".mkv", ".mov")):
                    items.append({"id": v, "media_type": "local", "genre": "Hard Drive Vault", "title": os.path.splitext(v)[0], "overview": "Streaming directly from your personal hard drive.", "poster": "/images/logo.jpg", "year": "MY DRIVE"})
    if cat == "jpinx": items.extend(fetch_jpinx_channel(page))
    elif cat != "local":
        queries = {
            "all": [("Featured Full Movies", "full movie FilmRise Popcornflix"), ("Binge-Worthy TV Series", "full episode TV series FilmRise"), ("True Crime & Mystery", "full episode true crime documentary series"), ("Horror & Thrillers", "full horror thriller movie free")],
            "movies": [("Action & Thrillers", "full action thriller movie free"), ("Drama & Suspense", "full drama movie FilmRise"), ("Indie & Cult Hits", "full movie Maverick Movies Popcornflix")],
            "tv": [("Crime & Detective Series", "full episode crime detective TV show"), ("Reality & Drama Series", "full episode reality drama TV series"), ("Paranormal & Supernatural", "full episode paranormal ghost TV show")],
            "crime": [("True Crime Series", "full episode true crime show FilmRise"), ("Crime Thrillers", "full crime thriller movie free")],
            "horror": [("Slasher & Horror Movies", "full horror movie FilmRise"), ("Supernatural & Psychological", "full psychological thriller horror full movie")],
            "scifi": [("Sci-Fi & Alien Movies", "full sci fi movie FilmRise"), ("Fantasy & Post-Apocalyptic", "full fantasy post apocalyptic full movie")],
            "comedy": [("Comedy Movies", "full comedy movie Popcornflix"), ("Sitcoms & Comedy Series", "full episode comedy TV series free")],
            "romance": [("Romance & Love Stories", "full romantic movie free YouTube"), ("Emotional Dramas", "full romance drama full movie")],
            "action": [("Action & Martial Arts", "full action martial arts movie free"), ("Survival & Adventure", "full adventure survival full movie")],
            "docs": [("Feature Documentaries", "full documentary movie free YouTube"), ("History & Nature Series", "full episode documentary series")],
            "anime": [("Full Anime Episodes & Movies", "full anime movie OR full episode English dub")]
        }
        if q:
            for item in fetch_yt_full(f"{q} full movie OR full episode", 30):
                item["genre"] = f"Search Results: {q}"
                items.append(item)
        else:
            pairs = queries.get(cat, queries["all"])
            label, term = pairs[(page - 1) % len(pairs)]
            if page > len(pairs): term += f" {2019 + (page % 7)}"
            for item in fetch_yt_full(term, 24):
                item["genre"] = label
                items.append(item)
    return jsonify({"items": items})
@app.route("/api/stream/<vid>")
def api_stream(vid):
    yt_url = "".join(["https:/", "/www.", "youtube", ".com/watch?v=", vid])
    cmd = ["python", "-m", "yt_dlp", "--force-ipv4", "--extractor-args", "youtube:player_client=android,web", "-f", "18/best[ext=mp4]/best", "-g", yt_url]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=18)
    lines = [l.strip() for l in res.stdout.splitlines() if l.strip().startswith("http")]
    if not lines:
        return jsonify({"error": res.stderr.strip() or "No stream URL returned"}), 500
    return jsonify({"url": lines[0]})
FAV_FILE = "favorites.json"

def load_favs():
    if os.path.exists(FAV_FILE):
        with open(FAV_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

@app.route("/api/favorites", methods=["GET", "POST"])
def api_favorites():
    favs = load_favs()
    if request.method == "POST":
        item = request.get_json(silent=True) or {}
        vid = item.get("id")
        if any(x.get("id") == vid for x in favs):
            favs = [x for x in favs if x.get("id") != vid]
        else:
            item["genre"] = "Crysi's Saved Favorites"
            favs.insert(0, item)
        with open(FAV_FILE, "w", encoding="utf-8") as f:
            json.dump(favs, f, indent=2)
        return jsonify({"ok": True, "favorites": favs})
    return jsonify({"favorites": favs})
if __name__ == "__main__":
    threading.Timer(1.2, lambda: webbrowser.open("http://127.0.0.1:5050")).start()
    app.run(host="0.0.0.0", port=5050, debug=False)










