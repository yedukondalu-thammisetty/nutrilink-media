"""Publish a day's NutriLink By NutriiGlow post straight to Instagram and YouTube (free, no Metricool).

Usage:
  python3 publish/publish.py <yyyy-mm-dd> morning   # YouTube Short + Instagram carousel
  python3 publish/publish.py <yyyy-mm-dd> evening   # Instagram Reel
  python3 publish/publish.py <yyyy-mm-dd> check     # only test the tokens, publish nothing

Reads posts/<date>/publish.json (captions, title, tags written by the daily task) and the validated
media in posts/<date>/. Writes what was published to posts/<date>/published.json, and never publishes
the same item twice (re-running is safe).

Secrets (GitHub repository secrets, passed in as environment variables):
  IG_USER_ID, IG_ACCESS_TOKEN                      Instagram professional account id + Facebook Page access token
  YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN  Google OAuth client + refresh token (scope youtube.upload)
A platform whose secrets are missing is skipped (the daily task then uses Metricool for it).
Uses only the Python standard library.
"""
import json
import os
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPO = os.environ.get("GITHUB_REPOSITORY", "yedukondalu-thammisetty/nutrilink-media")
GRAPH = "https://graph.facebook.com/" + os.environ.get("GRAPH_VERSION", "v26.0")
RUPLOAD = "https://rupload.facebook.com/ig-api-upload/" + os.environ.get("GRAPH_VERSION", "v26.0")


class Fail(Exception):
    pass


def http(method, url, data=None, headers=None, raw=None, timeout=300):
    headers = dict(headers or {})
    body = raw
    if data is not None:
        body = urllib.parse.urlencode(data).encode()
        headers.setdefault("Content-Type", "application/x-www-form-urlencoded")
    req = urllib.request.Request(url, data=body, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            txt = r.read().decode() or "{}"
            return r.status, dict(r.headers), (json.loads(txt) if txt.strip().startswith(("{", "[")) else txt)
    except urllib.error.HTTPError as e:
        msg = e.read().decode(errors="replace")
        safe = url.split("access_token=")[0]
        raise Fail(f"{method} {safe} -> HTTP {e.code}: {msg[:800]}")


def have(*names):
    return all(os.environ.get(n) for n in names)


# ---------------------------------------------------------------- Instagram (Graph API, Facebook Login, Page token)
def ig_token():
    return os.environ["IG_ACCESS_TOKEN"]


def ig_post(path, **params):
    params["access_token"] = ig_token()
    return http("POST", f"{GRAPH}/{path}", data=params)[2]


def ig_get(path, **params):
    params["access_token"] = ig_token()
    return http("GET", f"{GRAPH}/{path}?" + urllib.parse.urlencode(params))[2]


def ig_wait(container, minutes=10):
    for _ in range(minutes * 4):
        st = ig_get(container, fields="status_code,status").get("status_code")
        if st == "FINISHED":
            return
        if st in ("ERROR", "EXPIRED"):
            raise Fail(f"Instagram container {container} status {st}: {ig_get(container, fields='status')}")
        time.sleep(15)
    raise Fail(f"Instagram container {container} not ready after {minutes} min")


def ig_publish(container, first_comment):
    uid = os.environ["IG_USER_ID"]
    media = ig_post(f"{uid}/media_publish", creation_id=container)["id"]
    link = ig_get(media, fields="permalink").get("permalink", "")
    if first_comment:
        try:
            ig_post(f"{media}/comments", message=first_comment)
        except Fail as e:   # needs instagram_manage_comments; the post itself is already live
            print("WARNING first comment not added:", e)
    return {"id": media, "url": link}


def ig_carousel(date, sha, caption, first_comment):
    uid = os.environ["IG_USER_ID"]
    d = ROOT / "posts" / date
    slides = sorted(d.glob("carousel_*.jpg"), key=lambda p: int(p.stem.split("_")[1]))
    if not 2 <= len(slides) <= 10:
        raise Fail(f"expected 2-10 carousel slides, found {len(slides)}")
    kids = []
    for s in slides:
        url = f"https://raw.githubusercontent.com/{REPO}/{sha}/posts/{date}/{s.name}"
        kids.append(ig_post(f"{uid}/media", image_url=url, is_carousel_item="true")["id"])
    for k in kids:
        ig_wait(k, 5)
    parent = ig_post(f"{uid}/media", media_type="CAROUSEL", children=",".join(kids), caption=caption)["id"]
    ig_wait(parent, 5)
    return ig_publish(parent, first_comment)


def ig_reel(date, caption, first_comment):
    uid = os.environ["IG_USER_ID"]
    video = ROOT / "posts" / date / "short.mp4"
    c = ig_post(f"{uid}/media", media_type="REELS", upload_type="resumable", caption=caption, share_to_feed="true")
    data = video.read_bytes()
    http("POST", f"{RUPLOAD}/{c['id']}", raw=data,
         headers={"Authorization": f"OAuth {ig_token()}", "offset": "0", "file_size": str(len(data))}, timeout=900)
    ig_wait(c["id"], 10)
    return ig_publish(c["id"], first_comment)


# ---------------------------------------------------------------- YouTube (Data API v3, OAuth refresh token)
def yt_access_token():
    _, _, r = http("POST", "https://oauth2.googleapis.com/token", data={
        "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"})
    return r["access_token"]


def yt_short(date, meta):
    tok = yt_access_token()
    video = (ROOT / "posts" / date / "short.mp4").read_bytes()
    body = {
        "snippet": {"title": meta["title"][:100], "description": meta["description"][:4900],
                    "tags": meta.get("tags", []), "categoryId": "26",
                    "defaultLanguage": "te", "defaultAudioLanguage": "te"},
        "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": False},
    }
    _, h, _ = http("POST", "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
                   raw=json.dumps(body).encode(),
                   headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8",
                            "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(len(video))})
    loc = h.get("Location") or h.get("location")
    if not loc:
        raise Fail("YouTube did not return an upload URL")
    _, _, r = http("PUT", loc, raw=video, headers={"Authorization": f"Bearer {tok}", "Content-Type": "video/mp4"}, timeout=900)
    vid = r["id"]
    privacy = r.get("status", {}).get("privacyStatus")
    if privacy != "public":
        print(f"WARNING YouTube set the video to '{privacy}'. If this keeps happening, the Google Cloud project "
              "needs YouTube's free API audit before uploads can be public.")
    return {"id": vid, "url": f"https://www.youtube.com/shorts/{vid}", "privacy": privacy}


# ---------------------------------------------------------------- main
def main():
    date, slot = sys.argv[1], sys.argv[2]
    ig_ok, yt_ok = have("IG_USER_ID", "IG_ACCESS_TOKEN"), have("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")
    if slot == "check":
        status = {"checked_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "instagram": False, "youtube": False}
        try:
            _check(ig_ok, yt_ok, status)
        finally:
            (ROOT / "publish" / "status.json").write_text(json.dumps(status, indent=1) + "\n")
        return
    _run(date, slot, ig_ok, yt_ok)


def _check(ig_ok, yt_ok, status):
        if ig_ok:
            acct = ig_get(os.environ["IG_USER_ID"], fields="username")
            lim = ig_get(f"{os.environ['IG_USER_ID']}/content_publishing_limit", fields="quota_usage,config")
            print("Instagram OK:", acct.get("username"), lim)
            status["instagram"] = True
        else:
            print("Instagram secrets not set")
        if yt_ok:
            yt_access_token()
            print("YouTube OK: refresh token works")
            status["youtube"] = True
        else:
            print("YouTube secrets not set")


def _run(date, slot, ig_ok, yt_ok):
    d = ROOT / "posts" / date
    pj = d / "publish.json"
    if not pj.exists():
        raise Fail(f"{pj.relative_to(ROOT)} not found: the daily task did not finish a post for {date}")
    meta = json.loads(pj.read_text(encoding="utf-8"))
    sha = os.environ.get("GITHUB_SHA") or os.popen("git rev-parse HEAD").read().strip()
    out = d / "published.json"
    done = json.loads(out.read_text()) if out.exists() else {}
    jobs = {"morning": ["youtube_short", "instagram_carousel"], "evening": ["instagram_reel"]}[slot]
    errors = []
    for job in jobs:
        if job in done:
            print(f"{job}: already published {done[job].get('url')}")
            continue
        need_ig = job.startswith("instagram")
        if (need_ig and not ig_ok) or (not need_ig and not yt_ok):
            print(f"{job}: secrets not set, skipped (Metricool handles it)")
            continue
        try:
            if job == "youtube_short":
                res = yt_short(date, meta["youtube"])
            elif job == "instagram_carousel":
                m = meta["instagram_carousel"]
                res = ig_carousel(date, sha, m["caption"], m.get("first_comment", ""))
            else:
                m = meta["instagram_reel"]
                res = ig_reel(date, m["caption"], m.get("first_comment", ""))
            res["at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            done[job] = res
            out.write_text(json.dumps(done, ensure_ascii=False, indent=1))
            print(f"{job}: PUBLISHED {res['url']}")
        except Fail as e:
            errors.append(f"{job}: {e}")
            print(f"{job}: FAILED {e}")
    if errors:
        sys.exit("PUBLISH FAILED\n" + "\n".join(errors))


if __name__ == "__main__":
    main()
