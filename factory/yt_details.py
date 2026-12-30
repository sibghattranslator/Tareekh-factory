"""Tareekh Ki Kahani - DETAILS (YouTube API, no browser clicking, fast).
You upload the video files in YouTube Studio by hand (any way, the title may be just the file name).
DETAILS.bat then finds each video on the channel and fills in: title, description + chapters, tags, category, language,
'not made for kids', 'not AI/altered', thumbnail, Urdu + English subtitles and the publish schedule.
Videos it already finished are remembered (meta_done.json in each episode folder), so running it again is safe.
Needs a Google 'OAuth client' file (client_secret.json) - the same one as for the Chestha channel works."""
import os, sys, json, re, time, shutil, traceback, datetime as dt
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import yt_upload as Y                                   # reuses: upload.txt reader, settings, schedule slots

ROOT, READY = Y.ROOT, Y.READY
CHANNEL_ID = Y.CHANNEL_ID
SECRET_F, TOKEN_F = HERE / "client_secret.json", HERE / "yt_token.json"
SCOPES = ["https://www.googleapis.com/auth/youtube", "https://www.googleapis.com/auth/youtube.force-ssl"]
CATEGORY = "27"                                          # Education


class Stop(Exception): pass


LOG_F = HERE.parent / "Ready to Upload" / "_publish_log.txt"


class _Tee:
    def __init__(self, a, f): self.a, self.f = a, f
    def write(self, x):
        self.a.write(x)
        try: self.f.write(x); self.f.flush()
        except Exception: pass
    def flush(self): self.a.flush()


def log(m): print("  " + m, flush=True)


def norm(s):
    """Same text however YouTube / Windows wrote it: Unicode-normalised, only letters and digits kept (Hindi nukta, Urdu marks, dashes, colons ignored)."""
    import unicodedata
    s = unicodedata.normalize("NFKD", s or "").casefold()
    return "".join(c for c in s if c.isalnum())


# ----------------------------------------------------------------------------- Google sign-in
def find_secret():
    """client_secret.json: here, or copied from a sibling project folder (Chestha / Badrango) on the same drive."""
    if SECRET_F.exists(): return SECRET_F
    skip = {"$recycle.bin", "system volume information", "program files", "moviecache", "recovery", "tareekh ki kahani"}
    for sib in sorted(ROOT.parent.iterdir()) if ROOT.parent.exists() else []:
        if not sib.is_dir() or sib.name.lower() in skip: continue
        base = len(sib.parts)
        for dp, dn, fn in os.walk(sib):
            if len(Path(dp).parts) - base >= 3: dn[:] = []; continue
            dn[:] = [d for d in dn if d not in (".git", "node_modules", "images", "recordings", "Ready to Upload", "music")]
            for f in fn:
                if f.lower().startswith("client_secret") and f.lower().endswith(".json"):
                    p = Path(dp) / f
                    try:
                        if "installed" in json.loads(p.read_text(encoding="utf-8")):
                            shutil.copy(p, SECRET_F); log(f"Google sign-in file copied from {p}"); return SECRET_F
                    except Exception: pass
    return None


def get_service():
    try:
        import google.oauth2.credentials, google_auth_oauthlib.flow, googleapiclient.discovery
    except ImportError:                                  # install the Google packages into THIS python, then go on
        import subprocess
        log("Installing the Google packages (one time, about a minute) ...")
        subprocess.call([sys.executable, "-m", "pip", "install", "--user", "google-api-python-client", "google-auth-oauthlib", "google-auth-httplib2"])
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    creds = None
    if TOKEN_F.exists():
        try: creds = Credentials.from_authorized_user_file(str(TOKEN_F), SCOPES)
        except Exception: creds = None
    if creds and not creds.valid and creds.refresh_token:
        try: creds.refresh(Request())
        except Exception: creds = None                   # app in 'Testing' mode: sign-in expires every 7 days
    if not creds or not creds.valid:
        sec = find_secret()
        if not sec:
            sys.exit("\n  The Google sign-in file (client_secret.json) was not found.\n"
                     "  Copy the file client_secret....json from your Chestha Exams Winner folder into:\n"
                     f"     {HERE}\n  and rename it to client_secret.json. Then run DETAILS.bat again.")
        print(GUIDE)
        creds = InstalledAppFlow.from_client_secrets_file(str(sec), SCOPES).run_local_server(port=0, prompt="select_account consent")
    TOKEN_F.write_text(creds.to_json())
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def call(req):
    """Runs an API request; stops everything if today's Google quota is used up."""
    from googleapiclient.errors import HttpError
    try: return req.execute()
    except HttpError as e:
        if e.resp.status == 403 and b"quotaExceeded" in (e.content or b""):
            raise Stop("Google's daily limit is used up. Run DETAILS.bat again tomorrow - finished videos are remembered.")
        raise


# ----------------------------------------------------------------------------- what is on the channel / what we know
def signed_channel(yt):
    try:
        me = call(yt.channels().list(part="id,snippet", mine=True)).get("items", [])
        return (me[0]["id"], me[0]["snippet"]["title"]) if me else (None, "no channel")
    except Stop: raise
    except Exception as e: return (None, str(e)[:100])


GUIDE = """
  ==================================================================
   GOOGLE SIGN-IN - please read, this is the step that goes wrong
   1. Click your account  Sibghatuu@gmail.com
   2. A list of CHANNELS / brand accounts appears.
      Click   TAREEKH KI KAHANI   (NOT 'Badrango Data Comparison')
      If you do not see it, scroll down or click 'Show all'.
   3. Click Continue / Allow (tick every box).
  =================================================================="""


def right_channel():
    """Private (just uploaded) videos are only visible when signed in AS the channel Tareekh Ki Kahani."""
    yt = get_service(); cid, name = signed_channel(yt)
    for attempt in (1, 2, 3):
        if cid == CHANNEL_ID: break
        print(f"\n  Signed in as '{name}' - that is the WRONG channel, so your new private videos are invisible.")
        print(GUIDE)
        if TOKEN_F.exists(): TOKEN_F.unlink()
        yt = get_service(); cid, name = signed_channel(yt)
    if cid != CHANNEL_ID:
        sys.exit(f"\n  STOPPED: still signed in as '{name}', not Tareekh Ki Kahani.\n"
                 "  Nothing was changed. Run DAILY_2_PUBLISH.bat again and click TAREEKH KI KAHANI in the channel list.")
    log(f"Signed in as: {name}")
    return yt


def match_by_file(yt, vids, targets):
    """For videos whose title does not match: compare the uploaded file's name / exact size (owner only)."""
    out = {}
    ids = [v["id"] for v in vids]
    by_name = {norm(t["name"]): t for t in targets}
    by_size = {t["size"]: t for t in targets if t.get("size")}
    try:
        for k in range(0, len(ids), 50):
            for it in call(yt.videos().list(part="fileDetails", id=",".join(ids[k:k + 50]))).get("items", []):
                f = it.get("fileDetails", {})
                t = by_size.get(int(f.get("fileSize") or 0)) or by_name.get(norm(Path(f.get("fileName") or "").stem))
                if t: out[it["id"]] = t
    except Stop: raise
    except Exception as e: log(f"(could not check file names: {str(e)[:120]})")
    return out


def channel_videos(yt):
    """Reads Tareekh Ki Kahani by its channel id (works whichever channel of Sibghatuu the sign-in landed on)."""
    items = call(yt.channels().list(part="id,snippet,contentDetails", id=CHANNEL_ID)).get("items", [])
    if not items: sys.exit("  Channel Tareekh Ki Kahani could not be read.")
    ch = items[0]
    try:
        me = call(yt.channels().list(part="id,snippet", mine=True)).get("items", [])
        if me and me[0]["id"] != CHANNEL_ID:
            log(f"Note: signed in as channel '{me[0]['snippet']['title']}'; reading 'Tareekh Ki Kahani' by its id.")
    except Exception: pass
    ids, tok = [], None
    uploads = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    while len(ids) < 400:
        r = call(yt.playlistItems().list(part="contentDetails", playlistId=uploads, maxResults=50, pageToken=tok))
        ids += [i["contentDetails"]["videoId"] for i in r["items"]]
        tok = r.get("nextPageToken")
        if not tok: break
    vids = []
    for k in range(0, len(ids), 50):
        vids += call(yt.videos().list(part="snippet,status,contentDetails", id=",".join(ids[k:k + 50])))["items"]
    return vids


def build_targets(skip):
    """Every long video and Short of every episode in 'Ready to Upload' with the text that belongs to it."""
    out = []
    for d in sorted(READY.glob("tk[0-9][0-9][0-9]")):
        if d.name in skip or not (d / "upload.txt").exists(): continue
        longs = list(d.glob("*.mp4"))
        if not longs: continue
        ep = d.name
        meta = Y.parse_upload(d, ep)
        out.append(dict(ep=ep, dir=d, kind="long", name=longs[0].stem, norm=norm(longs[0].stem), size=longs[0].stat().st_size, index=0, meta=meta))
        shorts = Y.short_order(ep, (d / "Shorts").glob("*.mp4")) if (d / "Shorts").exists() else []
        for i, f in enumerate(shorts):
            sm = dict(meta); sm["title"] = f.stem[:100]
            sm["desc"] = f"{re.sub(r'#Shorts', '', f.stem).strip(' -')} - full video on the channel.\n\n#Shorts #TareekhKiKahani"
            out.append(dict(ep=ep, dir=d, kind="short", name=f.stem, norm=norm(f.stem), size=f.stat().st_size, index=i, meta=sm, many=len(shorts) > 3))
    return out


def match(video_title, targets):
    n = norm(video_title)
    if not n: return None
    for t in targets:
        if n == t["norm"]: return t
    for t in targets:                                    # YouTube may shorten a long file name
        if len(n) >= 25 and (t["norm"].startswith(n) or n.startswith(t["norm"])): return t
    import difflib
    best, br = None, 0.0
    for t in targets:                                    # small differences (a missing word or sign)
        r = difflib.SequenceMatcher(None, n, t["norm"]).ratio()
        if r > br: best, br = t, r
    return best if br >= 0.88 and len(n) >= 12 else None


def fit_bytes(text, limit=4900):
    while len(text.encode("utf-8")) > limit: text = text.rsplit("\n", 1)[0]
    return text


# ----------------------------------------------------------------------------- the work on one video
def utc_iso(local_naive):
    return local_naive.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def set_details(yt, v, t, when):
    """title, description, tags, language, category, kids/AI flags, and the schedule (only if still an unscheduled private video)."""
    from googleapiclient.errors import HttpError
    m = t["meta"]; st = dict(v["status"]); vid = v["id"]
    can_schedule = st.get("privacyStatus") == "private" and not st.get("publishAt")
    status = {"privacyStatus": st["privacyStatus"], "embeddable": st.get("embeddable", True),
              "license": st.get("license", "youtube"), "publicStatsViewable": st.get("publicStatsViewable", True),
              "selfDeclaredMadeForKids": False}
    if can_schedule and when <= dt.datetime.now() + dt.timedelta(minutes=10):
        status["privacyStatus"] = "public"; status.pop("publishAt", None)          # slot already passed today: publish right now
    elif can_schedule: status["privacyStatus"] = "private"; status["publishAt"] = utc_iso(when)
    elif st.get("publishAt"): status["publishAt"] = st["publishAt"]
    snippet = {"title": m["title"], "description": fit_bytes(m.get("desc") if t["kind"] == "short" else m["desc"]),
               "tags": m["tags"], "categoryId": CATEGORY, "defaultLanguage": "ur", "defaultAudioLanguage": "ur"}
    body = {"id": vid, "snippet": snippet, "status": dict(status, containsSyntheticMedia=False)}   # real voice + real pictures: NOT AI
    try:
        call(yt.videos().update(part="snippet,status", body=body))
    except HttpError as e:
        if e.resp.status != 400: raise
        body["status"] = status                          # this API version does not know the AI flag: set it once by hand
        call(yt.videos().update(part="snippet,status", body=body))
        log("  (AI/altered flag could not be set by the API - check 'Altered content: No' in Studio once)")
    return can_schedule


def set_thumb(yt, vid, path):
    from googleapiclient.http import MediaFileUpload
    call(yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(path), mimetype="image/jpeg")))


def add_subs(yt, vid, lang, name, path):
    from googleapiclient.http import MediaFileUpload
    have = {c["snippet"]["language"] for c in call(yt.captions().list(part="snippet", videoId=vid)).get("items", [])}
    if lang in have: return
    call(yt.captions().insert(part="snippet", body={"snippet": {"videoId": vid, "language": lang, "name": name, "isDraft": False}},
                              media_body=MediaFileUpload(str(path), mimetype="application/octet-stream")))


def work_video(yt, v, t, when, done):
    vid = v["id"]; rec = done.setdefault(vid, {}); d = t["dir"]; ep = t["ep"]
    label = f"{ep} {'long video' if t['kind'] == 'long' else 'Short'}: {t['name'][:55]}"
    print(f"\n  {label}\n      https://youtu.be/{vid}")
    steps = [("meta", lambda: set_details(yt, v, t, when))]
    if t["kind"] == "long":
        th, ur, en = d / f"{ep}_thumbnail.jpg", d / f"{ep}_subtitles_Urdu.srt", d / f"{ep}_subtitles_English.srt"
        if th.exists(): steps.append(("thumb", lambda: set_thumb(yt, vid, th)))
        for key, lang, nm, f in (("ur", "ur", "Urdu", ur), ("en", "en", "English", en)):
            if f.exists(): steps.append((key, lambda lang=lang, nm=nm, f=f: add_subs(yt, vid, lang, nm, f)))
            else: print(f"      [MISSING] {nm} subtitles file {f.name} - BOTH Urdu and English subtitles are required. Render this episode again.")
    else:
        cv = d / "Shorts" / f"{ep}_short{Y.short_number(ep, t['name'])}_cover.jpg"
        if cv.exists(): steps.append(("thumb", lambda: set_thumb(yt, vid, cv)))
    if t.get("now"): steps = steps[1:] + steps[:1]        # goes public at once: thumbnail and subtitles first, public last
    names = {"meta": "title, description, tags, flags", "thumb": "thumbnail", "ur": "Urdu subtitles", "en": "English subtitles"}
    for key, fn in steps:
        if rec.get(key): print(f"      [done before] {names[key]}"); continue
        try:
            r = fn(); rec[key] = True
            extra = (", PUBLISHED" if t.get("now") else f", scheduled {when:%Y-%m-%d %H:%M}") if key == "meta" and r else ""
            print(f"      [OK] {names[key]}{extra}")
        except Stop: raise
        except Exception as e:
            print(f"      [FAILED] {names[key]}: {str(e)[:200]}")
        (d / "meta_done.json").write_text(json.dumps(done), encoding="utf-8")
    (d / "meta_done.json").write_text(json.dumps(done), encoding="utf-8")


# ----------------------------------------------------------------------------- main
def pub_local(v):
    pa = v["status"].get("publishAt")
    return dt.datetime.fromisoformat(pa.replace("Z", "+00:00")).astimezone().replace(tzinfo=None) if pa else None


def is_future(v):
    p = pub_local(v)
    return bool(p and p > dt.datetime.now())


def quick_times(found, ep, times):
    """'now_tkNNN=2026-12-29 20:30, 2026-12-29 22:30, ...' in upload_settings.txt: the long video and Short 1 go out at once, the other
    Shorts take these times in order (extra times at the end are only used when it is run late). Running it again changes nothing."""
    now = dt.datetime.now(); slots = [Y.parse_when(x) for x in times.split(",") if x.strip()]
    mine = [(v, t) for v, t in found if t["ep"] == ep]; wait, taken = [], set()
    started = any(t["kind"] == "short" and v["status"]["privacyStatus"] == "public" for v, t in mine)
    for v, t in mine:
        if t["kind"] == "long" or v["status"]["privacyStatus"] == "public": t["when"], t["now"] = now, t["kind"] == "long"
        elif started and is_future(v) and pub_local(v) in slots: t["when"] = pub_local(v); taken.add(t["when"])
        else: wait.append(t)
    if wait and not started: t = wait.pop(0); t["when"], t["now"] = now, True
    free = [x for x in slots if x not in taken and x > now + dt.timedelta(minutes=12)]
    while len(free) < len(wait): free.append(max(free + slots + [now]) + dt.timedelta(hours=4))
    for t, x in zip(wait, free): t["when"] = x


def fixed_times(found, ep, times):
    """'plan_tkNNN=2026-12-31 07:00, 2027-01-01 11:00, ...' in upload_settings.txt: the first time is the long video, the others are its Shorts
    in order. A time that has already passed: the long video goes out at once, the Shorts take the next times. Running it again changes nothing."""
    now = dt.datetime.now(); slots = [Y.parse_when(x) for x in times.split(",") if x.strip()]
    mine = [(v, t) for v, t in found if t["ep"] == ep and v["status"]["privacyStatus"] != "public"]
    for v, t in found:
        if t["ep"] == ep: t["when"] = now                                             # already out: untouched
    soon = now + dt.timedelta(minutes=12)
    for v, t in mine:
        if t["kind"] != "long": continue
        if slots[0] > soon or (is_future(v) and pub_local(v) == slots[0]): t["when"] = slots[0]
        else: t["now"] = True
    wait = [(v, t) for v, t in mine if t["kind"] == "short"]; has = {pub_local(v) for v, t in wait if is_future(v)}
    free = [x for x in slots[1:] if x > soon or (x > now and x in has)]
    while len(free) < len(wait): free.append(max(free + slots + [now]) + dt.timedelta(hours=4))
    for (v, t), x in zip(wait, free): t["when"] = x


def quick_plan(found, ep, per_day, live, earliest):
    """'now_tkNNN=5' in upload_settings.txt: the long video goes out at once, its Shorts 5 a day from the next day (10:00 to 22:00).
    Shorts that already have a date keep it once the long video is out, so running it again changes nothing."""
    mine = [(v, t) for v, t in found if t["ep"] == ep]
    taken, wait = set(), []
    for v, t in mine:
        t["now"] = t["kind"] == "long"
        if t["now"]: t["when"] = dt.datetime.now()
        elif v["status"]["privacyStatus"] == "public": t["when"] = dt.datetime.now()                  # already out: untouched
        elif is_future(v) and ep in live: t["when"] = pub_local(v); taken.add(t["when"])
        else: wait.append(t)
    step = 12 / max(1, per_day - 1); day = dt.date.today() + dt.timedelta(days=1)
    while wait:
        for k in range(per_day):
            at = dt.datetime.combine(day, dt.time(10)) + dt.timedelta(minutes=round(step * k * 2) * 30)
            if wait and at >= earliest and at not in taken: wait.pop(0)["when"] = at
        day += dt.timedelta(days=1)


def reschedule(yt, found):
    """Videos that are already scheduled (not yet live) are moved to the plan: 1 episode per day from today."""
    for v, t in found:
        if not is_future(v): continue
        cur, new = pub_local(v), t["when"]
        if abs((cur - new).total_seconds()) < 120: continue
        st = v["status"]
        body = {"id": v["id"], "status": {"privacyStatus": "private", "publishAt": utc_iso(new.astimezone()),
                "embeddable": st.get("embeddable", True), "license": st.get("license", "youtube"),
                "publicStatsViewable": st.get("publicStatsViewable", True), "selfDeclaredMadeForKids": False}}
        if t.get("now"): body["status"]["privacyStatus"] = "public"; body["status"].pop("publishAt")
        call(yt.videos().update(part="status", body=body))
        v["status"]["privacyStatus"] = body["status"]["privacyStatus"]; v["status"].pop("publishAt")       # so the next step does not put the old date back
        if "publishAt" in body["status"]: v["status"]["publishAt"] = body["status"]["publishAt"]
        log(f"{t['ep']} {t['kind']} moved {cur:%b %d %H:%M} -> {new:%b %d %H:%M}   {v['snippet']['title'][:40]}")


def new_thumbs(yt, found):
    """THUMBNAILS.bat: the ready thumbnails and Shorts covers go on the videos that are on the channel. Titles, dates and texts are not touched."""
    todo = []
    for v, t in found:
        k = Y.short_number(t["ep"], t["name"]) if t["kind"] == "short" else 0
        p = ROOT / "thumbnails" / t["ep"] / (f"{t['ep']}_short{k}_cover.jpg" if t["kind"] == "short" else f"{t['ep']}_thumbnail.jpg")
        f = t["dir"] / "thumb_done.json"; done = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        if p.exists() and done.get(v["id"]) != p.stat().st_size: todo.append((v, t, p, f))
    if not todo: print("\n  All thumbnails are already the new ones."); return
    print(f"\n  New thumbnails / covers for {len(todo)} videos:")
    for v, t, p, f in todo: print(f"     {t['ep']} {t['kind']:5}  {v['snippet']['title'][:60]}")
    if input("\n  Type YES to put them on the channel: ").strip().upper() != "YES": return
    for v, t, p, f in todo:
        try:
            set_thumb(yt, v["id"], p); done = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
            done[v["id"]] = p.stat().st_size; f.write_text(json.dumps(done), encoding="utf-8"); print(f"     [OK] {t['ep']} {t['kind']}")
        except Stop as s: print("\n  STOPPED: " + str(s)); return
        except Exception as e: print(f"     [FAILED] {t['ep']} {t['kind']}: {str(e)[:150]}")
    print("\n  DONE.")


def main():
    try:
        sys.stdout = _Tee(sys.stdout, open(LOG_F, "a", encoding="utf-8")); print("\n===== " + dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S") + " " + " ".join(sys.argv[1:]))
    except Exception: pass
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", action="store_true", help="only show which videos were found and when they would go out")
    ap.add_argument("--thumbs", action="store_true", help="only put the new thumbnails (folder 'thumbnails') on the videos that are already on the channel")
    a = ap.parse_args()
    st = Y.load_settings(); gap = int(st["gap_minutes"])
    targets = build_targets(Y.skipped_episodes())
    if not targets: sys.exit("  No finished episodes found in 'Ready to Upload'.")
    print("\n  Signing in to Google / reading your channel ...")
    yt = right_channel(); vids = channel_videos(yt)
    found, unmatched = [], []
    private = [v for v in vids if match(v["snippet"]["title"], targets) is None]          # any visibility: compare the uploaded file name / size
    by_file = match_by_file(yt, private, targets) if private else {}
    log(f"{len(vids)} videos read from the channel.")
    for v in vids:
        t = match(v["snippet"]["title"], targets) or by_file.get(v["id"])
        if t: found.append((v, t))
        elif v["status"]["privacyStatus"] == "private" and not v["status"].get("publishAt"): unmatched.append(v["snippet"]["title"])
    pv = sum(1 for v in vids if v["status"]["privacyStatus"] == "private")
    log(f"{pv} private and {len(vids) - pv} public/unlisted videos visible; {len(found)} matched to your episodes.")
    if len(found) < len(targets):                                                      # help to find out why (also saved in the log file)
        log("Videos on the channel that matched nothing (newest first):")
        for v in sorted(vids, key=lambda x: x["snippet"]["publishedAt"], reverse=True)[:25]:
            if not any(v is f[0] for f in found): log(f"   {v['status']['privacyStatus']:8} {v['snippet']['publishedAt'][:16]}  {v['snippet']['title'][:70]}")
    have = {(t["ep"], t["kind"], t["index"]) for v, t in found}
    missing = [t for t in targets if (t["ep"], t["kind"], t["index"]) not in have]
    if missing:
        print("\n  NOT FOUND on the channel (upload these, or check they went to Tareekh Ki Kahani):")
        for t in missing: print(f"     {t['ep']} {t['kind']:5}  {t['name'][:60]}")
        print()
    if not found:
        print("  No video on the channel matches your episodes yet. Upload the video files in YouTube Studio first")
        print("  (keep the file name as the title). Private videos that were not recognised:")
        for u in unmatched[:15]: print("     -", u)
        return
    seen = {}; dup = []
    for v, t in found:                                   # the same file uploaded twice: only the newest one is used
        k = (t["ep"], t["kind"], t["index"])
        if k in seen:
            old = seen[k]
            keep, drop = (v, old[0]) if v["snippet"]["publishedAt"] > old[0]["snippet"]["publishedAt"] else (old[0], v)
            seen[k] = (keep, t); dup.append(drop)
        else: seen[k] = (v, t)
    found = sorted(seen.values(), key=lambda x: (x[1]["ep"], x[1]["kind"] != "long", x[1]["index"]))
    if a.thumbs: return new_thumbs(yt, found)
    queued = sorted({t["ep"] for v, t in found
                     if (v["status"]["privacyStatus"] == "private" and not v["status"].get("publishAt")) or is_future(v)})
    now = dt.datetime.now()
    earliest = (now + dt.timedelta(minutes=20)).replace(second=0, microsecond=0)
    earliest += dt.timedelta(minutes=(30 - earliest.minute % 30) % 30)             # next half hour
    day = dt.date.today() + dt.timedelta(days=int(st["first_day_offset"]))
    slot = {}
    live = {t["ep"] for v, t in found if t["kind"] == "long" and v["status"]["privacyStatus"] == "public"}
    quick = [e for e in queued if st.get("now_" + e) or st.get("plan_" + e)]   # video out now or at a fixed time, Shorts in the next days (upload_settings.txt)
    for ep in quick:
        if st.get("plan_" + ep): fixed_times(found, ep, st["plan_" + ep])
        elif ":" in st["now_" + ep]: quick_times(found, ep, st["now_" + ep])
        else: quick_plan(found, ep, int(st["now_" + ep]), live, earliest)
    queued = [e for e in queued if e not in quick]
    rest = {t["ep"] for v, t in found if t.get("many")} & live & set(queued)          # video is out, only its extra Shorts wait: they keep their dates and take no new day
    queued = [e for e in queued if e not in rest]
    for ep in queued:                                                                # 1 episode per day, starting today
        sh = dt.datetime.combine(day, dt.datetime.strptime(st["shorts_time"], "%H:%M").time())
        lt = dt.datetime.combine(day, dt.datetime.strptime(st["long_time"], "%H:%M").time())
        if sh < earliest: sh = earliest                                              # today's passed slots -> next free time
        nsh = min(3, max(1, sum(1 for v, t in found if t["ep"] == ep and t["kind"] == "short")))     # more than 3 Shorts: the others go out on the next days
        lt = max(lt, sh + dt.timedelta(minutes=gap * (nsh - 1) + 60))
        slot[ep] = (lt, sh); day += dt.timedelta(days=int(st["days_between_episodes"]))
    for v, t in found:
        if t["ep"] in quick: continue
        if t["ep"] in rest: t["when"] = pub_local(v) if is_future(v) else Y.short_when(earliest, gap, t["index"], now, True); continue
        if t["ep"] not in slot: t["when"] = dt.datetime.now(); continue          # already live: untouched
        lt, sh = slot[t["ep"]]; t["when"] = lt if t["kind"] == "long" else Y.short_when(sh, gap, t["index"], lt, t.get("many"))
    if a.plan:
        for v, t in found:
            if t["ep"] in quick and (t.get("now") or v["status"]["privacyStatus"] == "public"):
                out = v["status"]["privacyStatus"] == "public"
                print(f"  {t['ep']} {t['kind']:5} -> {'already public  ' if out else 'NOW (public)    '}   {v['snippet']['title'][:60]}")
                if not out and (v["status"].get("uploadStatus") != "processed" or v.get("contentDetails", {}).get("definition") != "hd"):
                    print("        (!) YouTube has not finished the HD version of this video yet. Better close this and run it again in 30-60 minutes.")
                continue
            if t['ep'] not in slot and t['ep'] not in rest and t['ep'] not in quick: continue
            print(f"  {t['ep']} {t['kind']:5} -> {t['when']:%Y-%m-%d %H:%M}   {v['snippet']['title'][:60]}")
        return
    try:
        reschedule(yt, found)
        for v, t in found:
            done_f = t["dir"] / "meta_done.json"
            done = json.loads(done_f.read_text(encoding="utf-8")) if done_f.exists() else {}
            work_video(yt, v, t, t["when"], done)
    except Stop as s:
        print("\n  STOPPED: " + str(s)); return
    if dup:
        print("\n  The same video was uploaded more than once. Only the NEWEST copy was filled in. Delete these extra copies in Studio:")
        for v in dup: print(f"     https://studio.youtube.com/video/{v['id']}/edit   {v['snippet']['title'][:60]}")
    if unmatched:
        print("\n  Private videos on your channel that match no episode (left untouched):")
        for u in unmatched[:15]: print("     -", u)
    print("\n  DONE. Open YouTube Studio > Content to check the dates.")


if __name__ == "__main__":
    try: main()
    except SystemExit: raise
    except Exception: traceback.print_exc()
