"""Tareekh Ki Kahani - video factory (RENDER).
Makes every episode in episodes\\ that is not yet in "Ready to Upload".
Per scene: picture (images\\tkNNN\\NN.jpg) + voice (recordings\\tkNNN\\NN.wav = your voice,
otherwise AI Hindi voice) + on-screen text -> one MP4 per episode.
"""
import asyncio, json, os, re, shutil, subprocess, sys, wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
EPIS = ROOT / "episodes"; IMGS = ROOT / "images"; RECS = ROOT / "recordings"
READY = ROOT / "Ready to Upload"; MUSIC = ROOT / "music"; WORK = ROOT / "factory" / "_work"
W, H, FPS = 1920, 1080, 30
VOICE_HI = os.environ.get("TK_VOICE", "hi-IN-MadhurNeural")  # male Hindi voice (reads narration_hi); female: hi-IN-SwaraNeural
VOICE_UR = "ur-PK-AsadNeural"                            # only for old episodes that have no narration_hi
SW, SH = 1080, 1920                                      # Shorts (vertical)
TEST = os.environ.get("TK_TEST") == "1"                  # silent audio, for testing only


def ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe: return exe
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def run(args):
    r = subprocess.run([ffmpeg(), "-hide_banner", "-loglevel", "error", "-y"] + [str(a) for a in args])
    if r.returncode: raise RuntimeError("ffmpeg failed: " + " ".join(map(str, args[:6])))


def font(size, bold=True):
    win = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
    names = (["segoeuib.ttf", "arialbd.ttf"] if bold else ["segoeui.ttf", "arial.ttf"]) + ["DejaVuSans-Bold.ttf"]
    for n in names:
        for p in [win / n, Path("/usr/share/fonts/truetype/dejavu") / n]:
            if p.exists(): return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def latin_part(text):
    """On-screen text is 'Roman | Hindi | Urdu'. Windows fonts can't join Urdu/Hindi letters
    without extra libraries, so we show the Roman part on screen."""
    return text.split("|")[0].strip()


def wrap(draw, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


def placeholder(path, scene, idx):
    img = Image.new("RGB", (W, H), (14, 18, 28))
    d = ImageDraw.Draw(img)
    for y in range(H):  # dark gradient
        c = int(14 + 30 * y / H); d.line([(0, y), (W, y)], fill=(c, c // 2 + 8, 20))
    f = font(84); lines = wrap(d, latin_part(scene["text_on_screen"]), f, W - 300)
    y = H // 2 - len(lines) * 55
    for ln in lines:
        d.text(((W - d.textlength(ln, font=f)) / 2, y), ln, font=f, fill=(240, 200, 120)); y += 110
    img.save(path, quality=92)


def safe_name(title, limit=100):
    """Video title -> file name. YouTube uses the file name as the title when you upload."""
    t = re.sub(r'[\\/:*?"<>|]', "", title)
    return re.sub(r"\s+", " ", t).strip(" .")[:limit].strip(" .")


def cover(src, dst, w=W, h=H):
    """Scale/crop picture to the frame shape at double size (smooth slow zoom)."""
    im = Image.open(src).convert("RGB")
    tw, th = w * 2, h * 2
    r = max(tw / im.width, th / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    l, t = (im.width - tw) // 2, (im.height - th) // 2
    im.crop((l, t, l + tw, t + th)).save(dst, quality=93)


def lower_third(scene, dst):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    text = latin_part(scene["text_on_screen"])
    if text:
        d = ImageDraw.Draw(img); f = font(52)
        lines = wrap(d, text, f, W - 240)[:2]
        bh = 40 + 66 * len(lines)
        d.rectangle([0, H - bh - 70, W, H - 70], fill=(0, 0, 0, 150))
        d.rectangle([0, H - bh - 70, 14, H - 70], fill=(225, 170, 60, 255))
        y = H - bh - 50
        for ln in lines: d.text((70, y), ln, font=f, fill=(255, 255, 255, 255)); y += 66
    d2 = ImageDraw.Draw(img); f2 = font(30)
    d2.text((W - 40 - d2.textlength("Tareekh Ki Kahani", font=f2), 30), "Tareekh Ki Kahani", font=f2, fill=(255, 255, 255, 170))
    img.save(dst)


def short_frame(src, dst):
    """Vertical frame: blurred copy of the picture as background, sharp picture in the upper middle."""
    im = Image.open(src).convert("RGB"); tw, th = SW * 2, SH * 2
    r = max(tw / im.width, th / im.height)
    bg = im.resize((int(im.width * r) + 1, int(im.height * r) + 1))
    l, t = (bg.width - tw) // 2, (bg.height - th) // 2
    bg = bg.crop((l, t, l + tw, t + th)).filter(ImageFilter.GaussianBlur(40))
    bg = Image.blend(bg, Image.new("RGB", bg.size, (0, 0, 0)), 0.45)
    r = min(tw / im.width, (th * 0.5) / im.height)
    fg = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
    bg.paste(fg, ((tw - fg.width) // 2, int(th * 0.36) - fg.height // 2))
    bg.save(dst, quality=92)


def subscribe_button(d, cx, cy, scale=1.0, label="SUBSCRIBE", left=None):
    """Red YouTube-style Subscribe pill with a bell, centred at (cx, cy)."""
    f = font(int(46 * scale)); tw = d.textlength(label, font=f)
    bw, bh = tw + 150 * scale, 92 * scale
    if left is not None: cx = left + bw / 2
    x0, y0 = cx - bw / 2, cy - bh / 2
    d.rounded_rectangle((x0 + 4, y0 + 6, x0 + bw + 4, y0 + bh + 6), radius=bh / 2, fill=(0, 0, 0, 110))
    d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), radius=bh / 2, fill=(230, 20, 20, 255), outline=(255, 255, 255, 255), width=max(3, int(4 * scale)))
    d.text((x0 + 38 * scale, cy - 30 * scale), label, font=f, fill=(255, 255, 255, 255))
    bx, by, r = x0 + bw - 62 * scale, cy, 22 * scale          # bell
    d.pieslice((bx - r, by - r - 6 * scale, bx + r, by + r - 6 * scale), 180, 360, fill=(255, 255, 255, 255))
    d.rectangle((bx - r, by - 6 * scale, bx + r, by + 12 * scale), fill=(255, 255, 255, 255))
    d.rectangle((bx - r - 6 * scale, by + 10 * scale, bx + r + 6 * scale, by + 16 * scale), fill=(255, 255, 255, 255))
    d.ellipse((bx - 6 * scale, by + 17 * scale, bx + 6 * scale, by + 29 * scale), fill=(255, 255, 255, 255))
    return bw


def short_text(scene, dst, last=False):
    img = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    f2 = font(40); name = "Tareekh Ki Kahani"
    d.text(((SW - d.textlength(name, font=f2)) / 2, 150), name, font=f2, fill=(255, 255, 255, 200))
    f3 = font(40)                                               # bottom area, like the Chestha Shorts: button left, small line right
    sc_ = 1.25 if last else 1.0; cy = 1580
    bw = subscribe_button(d, 0, cy, sc_, left=60)
    msg = "More stories daily" if last else "New history story daily"
    d.text((60 + bw + 30, cy - 22), msg, font=f3, fill=(255, 255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0, 255))
    text = latin_part(scene.get("text_on_screen", ""))
    if text:
        f = font(76); lines = wrap(d, text, f, SW - 140)[:2]; y = 1290
        for ln in lines:
            d.text(((SW - d.textlength(ln, font=f)) / 2, y), ln, font=f, fill=(255, 215, 80, 255),
                   stroke_width=6, stroke_fill=(0, 0, 0, 255)); y += 96
    img.save(dst)


async def tts(text, voice, out_mp3):
    import edge_tts
    await edge_tts.Communicate(text, voice, rate="-4%").save(str(out_mp3))


def voice_text(scene):
    """Hindi voice reads narration_hi (Hindi script). Old episodes without it use the Urdu voice."""
    if scene.get("narration_hi"): return scene["narration_hi"], VOICE_HI
    return scene["narration_ur"], VOICE_UR


def wav_seconds(p):
    with wave.open(str(p)) as w: return w.getnframes() / w.getframerate()


def scene_audio(ep, i, scene, work, rec_dir=None):
    wav = work / f"{i:02d}.wav"
    mine = (rec_dir or RECS / ep) / f"{i:02d}.wav"
    if mine.exists():
        src, who = mine, "your voice"
    elif TEST:
        secs = max(3, len((scene.get("narration_roman") or scene.get("narration_hi", "")).split()) / 2.4)
        run(["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", f"{secs:.2f}", wav]); return wav, "test-silence"
    else:
        src = work / f"{i:02d}_ai.mp3"; who = "AI voice"
        if not src.exists():
            for attempt in range(3):
                try: asyncio.run(tts(*voice_text(scene), src)); break
                except Exception as e:
                    if attempt == 2: raise RuntimeError(f"AI voice failed (internet?): {e}")
    chain = "loudnorm=I=-16:TP=-1.5:LRA=11"
    if who == "your voice":
        try:
            import v2; chain = v2.VOICE_CHAIN + "," + chain
        except Exception: pass
    run(["-i", src, "-af", chain, "-ar", "48000", "-ac", "2", wav])
    return wav, who


MOTIONS = [
    ("min(1+0.12*on/{F},1.12)", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),            # zoom in
    ("max(1.12-0.12*on/{F},1)", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),            # zoom out
    ("1.12", "(iw-iw/zoom)*on/{F}", "ih/2-(ih/zoom/2)"),                             # pan right
    ("1.12", "(iw-iw/zoom)*(1-on/{F})", "ih/2-(ih/zoom/2)"),                         # pan left
    ("min(1+0.10*on/{F},1.10)", "(iw-iw/zoom)*0.3", "(ih-ih/zoom)*0.3"),           # zoom to upper-left
]


def make_clip(img2x, overlay, wav, out, secs, idx, w=W, h=H):
    frames = int(secs * FPS) + 1
    m = MOTIONS[idx % len(MOTIONS)] if w > h else MOTIONS[idx % 2]   # Shorts: zoom in / zoom out only
    z, x, y = [k.replace("{F}", str(frames)) for k in m]
    zoom = f"zoompan=z='{z}':x='{x}':y='{y}':d={frames}:s={w}x{h}:fps={FPS}"
    run(["-loop", "1", "-i", img2x, "-i", overlay, "-i", wav,
         "-filter_complex", f"[0:v]{zoom}[bg];[bg][1:v]overlay=0:0,format=yuv420p[v];[2:a]apad[a]",
         "-map", "[v]", "-map", "[a]", "-t", f"{secs:.2f}",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", FPS,
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", out])


TRANSITIONS = ["fade", "smoothleft", "circleopen", "dissolve", "slideleft", "fadeblack", "radial", "smoothright", "wiperight", "zoomin"]
XF = 0.8  # seconds of each transition


def join_with_transitions(clips, durs, out, work, fade_in=True):
    """Join scene clips with a different smooth transition between every two scenes."""
    if len(clips) == 1: shutil.copy(clips[0], out); return
    v, a, parts, t = "[0:v]", "[0:a]", [], durs[0]
    for i in range(1, len(clips)):
        off = t - XF
        tr = TRANSITIONS[(i - 1) % len(TRANSITIONS)]
        parts.append(f"{v}[{i}:v]xfade=transition={tr}:duration={XF}:offset={off:.3f}[v{i}]")
        parts.append(f"{a}[{i}:a]acrossfade=d={XF}[a{i}]")
        v, a = f"[v{i}]", f"[a{i}]"
        t = off + durs[i]
    parts.append(f"{v}{'fade=t=in:st=0:d=0.6,' if fade_in else ''}fade=t=out:st={t-1:.2f}:d=1,format=yuv420p[vout]")
    script = work / "join_filter.txt"; script.write_text(";\n".join(parts), encoding="utf-8")
    args = []
    for c in clips: args += ["-i", c]
    tail = ["-map", "[vout]", "-map", a, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", FPS,
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", out]
    try:   # ffmpeg 7.1 and newer
        run(args + ["-/filter_complex", script] + tail)
    except RuntimeError:   # older ffmpeg
        run(args + ["-filter_complex_script", script] + tail)


def _download(url, dest):
    """Try Windows' own curl.exe first (uses Windows certificates), then Python."""
    tmp = dest.with_suffix(".part")
    curl = shutil.which("curl") or shutil.which("curl.exe")
    if curl:
        r = subprocess.run([curl, "-L", "-f", "-s", "-S", "--retry", "3", "-A", "Mozilla/5.0", "-o", str(tmp), url],
                           capture_output=True, text=True)
        if r.returncode == 0 and tmp.exists() and tmp.stat().st_size > 10000: return tmp
        err = r.stderr.strip()
    else:
        err = "curl not found"
    import urllib.request, ssl
    try:
        ctx = ssl.create_default_context()
        data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=90, context=ctx).read()
    except Exception:
        ctx = ssl._create_unverified_context()   # public image; Windows Python often lacks root certificates
        data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=90, context=ctx).read()
    tmp.write_bytes(data)
    if tmp.stat().st_size < 10000: raise RuntimeError(f"download too small ({err})")
    return tmp


def fetch_pictures(ep):
    """Download AI pictures listed in images\\tkNNN\\download.txt (lines: 'NN url').
    Returns True if any new picture was downloaded."""
    folder = IMGS / ep; lst = folder / "download.txt"; done = folder / ".downloaded"
    if not lst.exists(): return False
    have = set(done.read_text().split()) if done.exists() else set()
    new = False
    for line in lst.read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) != 2 or parts[0] in have: continue
        n, url = parts
        print(f"  downloading AI picture {n} ...", end=" ", flush=True)
        try:
            tmp = _download(url, folder / f"{n}.jpg")
            Image.open(tmp).convert("RGB").save(folder / f"{n}.jpg", quality=93); tmp.unlink()
        except Exception as e:
            print("FAILED")
            raise RuntimeError(f"AI picture {n} could not be downloaded ({e}). Check internet and run RENDER.bat again. Nothing was rendered.")
        have.add(n); done.write_text("\n".join(sorted(have))); new = True; print("ok")
    return new


def thumbnail(ep, data, out):
    if ready_art(ep, f"{ep}_thumbnail", out): return
    custom = IMGS / ep / "thumbnail.jpg"      # a ready-made thumbnail (e.g. with Urdu text) wins
    if custom.exists() and not data.get("thumb_ur"): shutil.copy(custom, out); return
    if data.get("thumb_ur"):                  # new episodes: Urdu + English thumbnail
        try:
            import v2; v2.thumb_card(data, ep, out); return
        except Exception as e: print(f"  (Urdu thumbnail failed: {e}; using the simple one)")
    first = []
    for pat in ("02.*", "01.*", "01a.*", "02a.*", "03a.*"):
        first = [p for p in sorted((IMGS / ep).glob(pat)) if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")]
        if first: break
    base = Image.open(first[0]).convert("RGB") if first else Image.new("RGB", (W, H), (20, 20, 30))
    r = max(1280 / base.width, 720 / base.height)
    base = base.resize((int(base.width * r) + 1, int(base.height * r) + 1)).crop((0, 0, 1280, 720))
    base = Image.blend(base, Image.new("RGB", base.size, (0, 0, 0)), 0.35)
    d = ImageDraw.Draw(base)
    title = data.get("thumb_text") or data["title"].split("–")[0].split("-")[0].strip()
    f = font(110); lines = wrap(d, title.upper(), f, 1180)[:3]
    y = 360 - len(lines) * 62
    for ln in lines:
        x = (1280 - d.textlength(ln, font=f)) / 2
        d.text((x, y), ln, font=f, fill=(255, 215, 80), stroke_width=8, stroke_fill=(0, 0, 0)); y += 125
    base.save(out, quality=94)


def update_status(ep):
    """Move 'tkNNN | ...' from SCRIPT SAVED to RENDERED in VIDEO_STATUS.txt."""
    p = ROOT / "VIDEO_STATUS.txt"
    if not p.exists(): return
    lines = p.read_text(encoding="utf-8").splitlines()
    sec, moved, out = None, None, []
    for ln in lines:
        if ln.startswith("RENDERED"): sec = "R"
        elif ln.startswith("SCRIPT SAVED"): sec = "S"
        elif ln.startswith("REMAINING"): sec = "X"
        if sec == "S" and ln.startswith(ep + " |"):
            import datetime; moved = ln + " | rendered " + datetime.date.today().isoformat(); continue
        out.append(ln)
    if not moved: return
    res, sec = [], None
    for i, ln in enumerate(out):
        if ln.startswith("RENDERED"): sec = "R"
        elif ln.startswith("SCRIPT SAVED"): sec = "S"
        if sec in ("R", "R2") and ln.strip() == "(none yet)": continue
        res.append(ln)
        if sec == "R" and ln.startswith("----"): res.append(moved); sec = "R2"
    # put "(none yet)" back if SCRIPT SAVED is empty
    for i, ln in enumerate(res):
        if ln.startswith("SCRIPT SAVED"):
            nxt = res[i + 2] if i + 2 < len(res) else ""
            if not nxt.strip(): res.insert(i + 2, "(none yet)")
            break
    p.write_text("\n".join(res) + "\n", encoding="utf-8")


SUB_SPEECH = {}   # label -> seconds of speech in every scene of the last build (for subtitles)


def _srt_time(t):
    ms = int(round(max(t, 0) * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def _chunks(text, limit=84):
    """Split a long sentence into subtitle-sized pieces."""
    out, cur = [], ""
    for w in text.split():
        if cur and len(cur) + 1 + len(w) > limit: out.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    if cur: out.append(cur)
    if len(out) > 1 and len(out[-1]) < limit * 0.3:
        tail = out.pop(); out[-1] += " " + tail
    return out


def _ur_sentences(scene):
    return [x.strip() for x in re.findall(r"[^\u06d4\u061f!]+[\u06d4\u061f!]", scene.get("narration_ur", ""))]


def write_subs(ep, scenes, speech, out_dir):
    """Write tkNNN_subtitles_English.srt / _Urdu.srt (upload them to YouTube as captions).
    English comes from scene["subtitle_en"] (list of sentences), Urdu from scene["narration_ur"].
    Each sentence gets a share of its scene's speech time, by the length of the spoken (Urdu) sentence."""
    if len(speech) != len(scenes): return
    def en(sc):
        v = sc.get("subtitle_en") or []
        return [v] if isinstance(v, str) else list(v)
    for name, get in (("English", en), ("Urdu", _ur_sentences)):
        if not any(get(sc) for sc in scenes): continue
        cues, start = [], 0.0
        for sc, sp in zip(scenes, speech):
            sents, spoken = get(sc), _ur_sentences(sc)
            weights = [len(x) for x in (spoken if len(spoken) == len(sents) else sents)]
            total, t, span = (sum(weights) or 1), start + 0.1, max(sp - 0.2, 0.5)
            for sent, wgt in zip(sents, weights):
                win, parts = span * wgt / total, _chunks(sent)
                plen = sum(len(p) for p in parts) or 1
                for p in parts:
                    d = win * len(p) / plen; cues.append((t, t + d - 0.04, p)); t += d
            start += sp + 0.7
        (out_dir / f"{ep}_subtitles_{name}.srt").write_text(
            "".join(f"{k}\n{_srt_time(a)} --> {_srt_time(b)}\n{p}\n\n" for k, (a, b, p) in enumerate(cues, 1)), encoding="utf-8")


def find_pic(ep, n):
    stem = n if isinstance(n, str) and not n.isdigit() else f"{int(n):02d}"      # Shorts of new episodes use shot names like 03b
    pics = [p for p in (IMGS / ep).glob(f"{stem}.*") if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")]
    return pics[0] if pics else None


def build(ep, scenes, work, label, vertical=False, rec_dir=None):
    """Make one clip per scene and join them. Returns (joined file, missing picture numbers, voices used)."""
    work.mkdir(parents=True, exist_ok=True)
    w, h = (SW, SH) if vertical else (W, H)
    missing, voices, clips, durs = [], {}, [], []
    n = len(scenes)
    for i, sc in enumerate(scenes, 1):
        print(f"  {label} scene {i}/{n} ...", end=" ", flush=True)
        pic = find_pic(ep, sc.get("image", i))
        had = bool(pic)
        if not pic:
            pic = work / f"{i:02d}_placeholder.jpg"; placeholder(pic, sc, i); missing.append(sc.get("image", i))
        clip = work / f"{i:02d}.mp4"; wav = work / f"{i:02d}.wav"
        if clip.exists() and wav.exists() and clip.stat().st_size > 100000:   # finished in an earlier run
            secs = wav_seconds(wav) + 0.7; who = "reused"
        else:
            img2x = work / f"{i:02d}_2x.jpg"; ov = work / f"{i:02d}_text.png"
            if vertical: short_frame(pic, img2x); short_text(sc, ov, last=(i == n))
            else: cover(pic, img2x); lower_third(sc, ov)
            wav, who = scene_audio(ep, i, sc, work, rec_dir)
            secs = wav_seconds(wav) + 0.7
            make_clip(img2x, ov, wav, clip, secs + XF, i - 1, w, h)
        voices[who] = voices.get(who, 0) + 1; clips.append(clip); durs.append(secs + XF)
        print(f"{secs:.0f}s ({who}{'' if had else ', NO PICTURE'})")
    SUB_SPEECH[label] = [d - XF - 0.7 for d in durs]
    joined = work / "joined.mp4"
    print("  joining scenes with transitions (this takes a few minutes) ...")
    join_with_transitions(clips, durs, joined, work)
    return joined, missing, voices


def add_music(joined, final):
    music = [m for m in MUSIC.glob("bed_calm.*") if m.suffix.lower() in (".mp3", ".wav", ".m4a")] if MUSIC.exists() else []
    if not music and MUSIC.exists():
        music = [m for m in MUSIC.glob("*") if m.suffix.lower() in (".mp3", ".wav", ".m4a") and not m.stem.startswith(("hit", "riser", "bed_tense", "bed_epic"))]
    if music:
        run(["-i", joined, "-stream_loop", "-1", "-i", music[0], "-filter_complex",
             "[1:a]volume=0.12[m];[0:a][m]amix=inputs=2:duration=first:dropout_transition=0[a]",
             "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", final])
    else:
        shutil.copy(joined, final)


READY_ART = ROOT / "thumbnails"          # finished thumbnails and Shorts covers that come with UPDATE.bat
_VOICE = {}


def ready_art(ep, name, out):
    """thumbnails\\tkNNN\\name.jpg from the repo -> copied next to the video"""
    p = READY_ART / ep / f"{name}.jpg"
    if not p.exists(): return False
    out.parent.mkdir(parents=True, exist_ok=True); shutil.copy(p, out); return True


def short_text_v3(scene, ur, dst, last=False):
    """text over a full-screen moving scene: Urdu title of the Short on top, a short English line below, Subscribe button at the bottom"""
    import v2, numpy as np
    y = np.mgrid[0:SH, 0:SW][0].astype(np.float32); a = np.maximum(np.clip(1 - y / 620, 0, 1) ** .8 * 190, np.clip((y - 1000) / 480, 0, 1) * 200)
    img = Image.fromarray(np.dstack([np.zeros((SH, SW, 3), np.uint8), a.astype(np.uint8)]), "RGBA"); d = ImageDraw.Draw(img); name = "Tareekh Ki Kahani"; f2 = font(38)
    d.text(((SW - d.textlength(name, font=f2)) / 2, 110), name, font=f2, fill=(255, 255, 255, 210))
    if ur:
        fu = v2.urdu(104); yy = 190
        ls = v2.wrap(d, ur, fu, SW - 130, True); w_ = ur.split()
        if len(ls) == 2: ls = min(([" ".join(w_[:c]), " ".join(w_[c:])] for c in range(1, len(w_))), key=lambda q: max(v2.tlen(d, x, fu, True) for x in q))      # two lines of equal length
        for ln in ls[:2]: v2.draw_c(d, ln, fu, SW / 2, yy, (255, 255, 255, 255), True, stroke=6); yy += 165
    sc_ = 1.15 if last else 1.0; cy = 1450; bw = subscribe_button(d, 0, cy, sc_, left=60); line = "Full video on the channel"; fs = 36      # above YouTube's own buttons and title
    while fs > 22 and 60 + bw + 24 + d.textlength(line, font=font(fs)) > SW - 60: fs -= 1
    d.text((60 + bw + 24, cy - fs * .62), line, font=font(fs), fill=(255, 255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0, 255))
    text = latin_part(scene.get("text_on_screen", ""))
    if text:
        f = font(70); yy = 1165
        for ln in wrap(d, text, f, SW - 140)[:2]: d.text(((SW - d.textlength(ln, font=f)) / 2, yy), ln, font=f, fill=(255, 215, 80, 255), stroke_width=6, stroke_fill=(0, 0, 0, 255)); yy += 90
    img.save(dst)


def make_clip_v3(sc, pic, ov, wav, out, secs, idx, cover=None):
    """one part of a Short: the scene fills the whole phone screen and glides slowly. cover = picture shown for the first half second (so it can be chosen as the cover on the phone)"""
    import v2
    fr = int(secs * FPS) + 1
    if sc.get("ink"):                                            # pen drawing: the first part of a Short is already complete, later parts are drawn
        import ink
        if ink.name_ok(sc):
            fx = float(sc.get("fx", .5)); e = .05 if idx % 2 else -.05; big = Path(str(out) + "_ink.mp4"); ink.ink_shot(dict(sc, draw=sc.get("draw", 0 if idx == 0 else 1.3), pen_hand=False), fr + 2, big, SW, SH, [[fx - e, .5, 1.02], [fx + e, .5, 1.12]]); sc = dict(sc, _film=big)
    if sc.get("_film"): parts = 1; v = f"[0:v]fps={FPS},setsar=1[bg]"; src = ["-i", sc["_film"]]
    elif sc.get("clip") and v2.clip_file(sc["clip"]):
        fx = float(sc.get("fx", .5)); parts = max(1, int(-(-secs // 9.6))); each = secs / parts; src = []; v = ""      # longer than the 10-second scene: another camera view, never a jump back
        for j in range(parts):
            t0 = max(0.0, min(float(sc.get("from", 0)) if j == 0 else 9.0, 9.9 - each)); f_ = (fx, .3, .7, .5)[j % 4]; a, b = max(0, f_ - .10), min(1, f_ + .10); fj = int(each * FPS) + 1; zh = int(SH * (1.22 if j % 2 else 1)) // 2 * 2
            if (idx + j) % 2: a, b = b, a
            v += f"[{j}:v]trim=start={t0:.2f}:duration={each + (1 if j == parts - 1 else 0):.3f},setpts=PTS-STARTPTS," + ("hflip," if bool(sc.get("flip")) != (j % 2 == 1) else "") + f"scale=-2:{zh}:flags=bicubic,crop={SW}:{SH}:x='(iw-{SW})*({a:.3f}+({b - a:.3f})*min(1,n/{fj}))':y=ih-{SH},fps={FPS},setsar=1[p{j}];"
            src += ["-stream_loop", "-1", "-i", v2.clip_file(sc["clip"])]
        v += "".join(f"[p{j}]" for j in range(parts)) + f"concat=n={parts}:v=1:a=0[bg]"
    else:
        im = Image.open(pic).convert("RGB"); r = max(SW * 1.25 / im.width, SH / im.height); im = im.resize((int(im.width * r) // 2 * 2, int(im.height * r) // 2 * 2), Image.LANCZOS); big = Path(str(out) + ".jpg"); im.save(big, quality=92)
        parts = 1; a, b = (.25, .75) if idx % 2 == 0 else (.75, .25); v = f"[0:v]crop={SW}:{SH}:x='(iw-{SW})*({a}+({b - a})*min(1,n/{fr}))':y='(ih-{SH})/2',fps={FPS},setsar=1[bg]"; src = ["-loop", "1", "-framerate", FPS, "-i", big]
    cv = cover and Path(cover).exists()
    run(src + ["-i", ov, "-i", wav] + (["-loop", "1", "-framerate", FPS, "-t", "0.9", "-i", cover] if cv else []) + ["-filter_complex", v + (f";[{parts + 2}:v]scale={SW}:{SH},format=rgba,fade=t=out:st=0.55:d=0.3:alpha=1[cv];[bg][{parts}:v]overlay=0:0[b1];[b1][cv]overlay=0:0:eof_action=pass,format=yuv420p[v]" if cv else f";[bg][{parts}:v]overlay=0:0,format=yuv420p[v]") + f";[{parts + 1}:a]apad[a]", "-map", "[v]", "-map", "[a]", "-t", f"{secs:.2f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", FPS, "-c:a", "aac", "-b:a", "192k", "-ar", "48000", out])


def long_slice(ep, spec, scenes, work):
    """A Short made from YOUR recording of the long video: sentences spec["from"] .. spec["to"]-1 (0-based) of scene spec["scene"]."""
    import v2, numpy as np
    n = spec["scene"]; sc = scenes[n - 1]; rec = RECS / ep; (work / "_long").mkdir(parents=True, exist_ok=True)
    if (ep, n) not in _VOICE: _VOICE[(ep, n)] = v2.scene_voice(ep, n, sc, work / "_long", rec)      # clean every scene only once for all Shorts
    a, who = _VOICE[(ep, n)]
    sents = v2.split_sentences(sc["narration_ur"]); total = len(a) / v2.SR; starts = None
    try:
        import transcribe
        d = transcribe.scene_text(ep, n, sc, a, rec / f"{n:02d}.wav", rec / "_text")
        if d and d.get("n") == len(sents): starts = transcribe.sentence_starts(d, total)
    except Exception as e: print(f"    (sentence times: {e})")
    if not starts:                                       # no listening result: share the time by sentence length
        L = np.array([max(len(x), 1) for x in sents], float); starts = list(np.concatenate([[0], np.cumsum(L)])[:-1] / L.sum() * total)
    i0, i1 = spec.get("from", 0), spec.get("to", len(sents))
    t0 = max(0.0, starts[i0] - 0.12); t1 = total if i1 >= len(sents) else max(t0 + 1.0, starts[i1] - 0.05)
    out = a[int(t0 * v2.SR):int(t1 * v2.SR)].copy(); f = int(0.03 * v2.SR)
    out[:f] *= np.linspace(0, 1, f); out[-f:] *= np.linspace(1, 0, f)
    return out.astype(np.float32), who + " (cut from the long video)"


def build_short_v2(ep, sh, k, work, rec_dir, final, long_scenes=None, data=None):
    """Shorts of format-2 episodes: same voice clean-up, mood colour, music beds, ducking and drum/guitar accents as the long video."""
    import v2, numpy as np
    work.mkdir(parents=True, exist_ok=True)
    if v2.new_sound(ep): v2.use_sound(ep, data)                    # same own music as the long video, also when only the Shorts are made
    elif v2.NEW_SOUND[0]: v2.use_sound(ep)
    clips, durs, voices, starts = [], [], [], []
    n = len(sh["scenes"]); t = 0.0
    for i, sc in enumerate(sh["scenes"], 1):
        print(f"  {ep} SHORT {k} scene {i}/{n} ...", end=" ", flush=True)
        full = bool(sc.get("clip") or sc.get("ink")) or v2.new_sound(ep); pic = find_pic(ep, sc.get("image", i)); had = bool(pic) or bool(sc.get("clip") or sc.get("ink"))
        if not pic and not sc.get("clip") and not sc.get("ink"):
            pic = work / f"{i:02d}_placeholder.jpg"; placeholder(pic, sc, i)
        a, who = long_slice(ep, sc["long"], long_scenes, work) if sc.get("long") else v2.scene_voice(ep, i, sc, work, rec_dir)
        wav = work / f"{i:02d}.wav"; v2.write_wav(wav, a)
        secs = len(a) / v2.SR + 0.7
        img2x = work / f"{i:02d}_2x.jpg"; ov = work / f"{i:02d}_text.png"
        clip = work / f"{i:02d}.mp4"
        if full: short_text_v3(sc, sh.get("ur", ""), ov, last=(i == n)); make_clip_v3(sc, pic, ov, wav, clip, secs + XF, i - 1, READY_ART / ep / f"{ep}_short{k}_cover.jpg" if i == 1 else None)
        else: short_frame(pic, img2x); short_text(sc, ov, last=(i == n)); make_clip(img2x, ov, wav, clip, secs + XF, i - 1, SW, SH)
        clips.append(clip); durs.append(secs + XF); voices.append((int(round(t * v2.SR)) + int(0.15 * v2.SR), a))
        t += secs + XF - XF
        print(f"{secs:.0f}s ({who}{'' if had else ', NO PICTURE'})")
    joined = work / "joined.mp4"
    join_with_transitions(clips, durs, joined, work, fade_in=not v2.new_sound(ep))      # new Shorts start at once with the cover: no black first moment
    total = int(round((sum(durs) - XF * (n - 1)) * v2.SR))
    hit = v2.load_music("hit"); fills = [v2.load_music(x) for x in ("fill_a", "fill_b", "fill_c")]
    hits = []
    for j, (off, a) in enumerate(voices):
        if hit is not None and j > 0: hits.append((max(off - int(0.15 * v2.SR), 0), hit * 0.7))
        f = fills[j % 3]
        if f is not None and j < len(voices) - 1: hits.append((off + len(a) - int(0.25 * v2.SR), f * 0.5))
    if hit is not None: hits.append((int(0.1 * v2.SR), hit * 0.8))
    old = v2.MUSIC_GAIN; v2.MUSIC_GAIN = old                       # same music level as the long video
    try: master = v2.build_master([(0, total, "calm")], total, voices, hits, [])
    finally: v2.MUSIC_GAIN = old
    mw = work / "master.wav"; v2.write_wav(mw, master)
    run(["-i", joined, "-i", mw, "-map", "0:v", "-map", "1:a", "-af", v2.final_sound(mw, -14, "loudnorm=I=-14:TP=-1.5:LRA=9"),
         "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", final])


def render(ep_file):
    ep = ep_file.stem
    data = json.loads(ep_file.read_text(encoding="utf-8"))
    out_dir = READY / ep; sh_dir = out_dir / "Shorts"
    (IMGS / ep).mkdir(parents=True, exist_ok=True)
    old = list(out_dir.glob("*.mp4")) if out_dir.exists() else []
    if data.get("format") == 2:
        import v2
        if v2.purge_banned(ep, data) and old:
            print(f"  {ep}: unsafe/old pictures removed - making the video again")
            for f in old: f.unlink()
            shutil.rmtree(sh_dir, ignore_errors=True); old = []
            if data.get("reupload"): (out_dir / "uploaded.json").unlink(missing_ok=True)   # new version replaces the live one
    if old and any(s.get("script_date") and (RECS / ep / f"{i:02d}.wav").exists() and (RECS / ep / f"{i:02d}.wav").stat().st_mtime > max(f.stat().st_mtime for f in old)
                   for i, s in enumerate(data["scenes"], 1)):          # a changed scene was recorded again after this video was made
        print(f"  {ep}: newer recording found - making the video again")
        for f in old: f.unlink()
        shutil.rmtree(sh_dir, ignore_errors=True); old = []
    if old and data.get("remake", 0) > max(f.stat().st_mtime for f in old):        # new scenes / Shorts were made for this video after it was rendered
        print(f"  {ep}: new visuals and Shorts - making the video again")
        for f in old: f.unlink()
        shutil.rmtree(sh_dir, ignore_errors=True); old = []
    if fetch_pictures(ep) and old:
        print(f"  {ep}: new pictures downloaded - making the video again")
        for f in old: f.unlink()
        shutil.rmtree(sh_dir, ignore_errors=True); old = []
    work = WORK / ep; out_dir.mkdir(parents=True, exist_ok=True)
    # the file name IS the video title, so YouTube fills the title box by itself
    final = out_dir / (safe_name(data["title"]) + ".mp4")
    if old:
        print(f"  {ep}: long video already rendered - skipped")
        if data.get("format") == 2:                                 # its thumbnail is made fresh (takes a second), unless the video is already uploaded
            import v2
            if v2.new_sound(ep) and not (out_dir / "uploaded.json").exists(): thumbnail(ep, data, out_dir / f"{ep}_thumbnail.jpg"); print(f"  {ep}: thumbnail made again")
    elif data.get("format") == 2:
        import v2
        rep = v2.render_episode(ep, data, work, final, out_dir)
        thumbnail(ep, data, out_dir / f"{ep}_thumbnail.jpg")
        update_status(ep)
        print(f"  DONE: {final}  ({rep['seconds'] / 60:.1f} minutes; pictures downloaded: {rep['downloaded']}; without picture: {rep['missing_pictures']})")
    else:
        joined, missing, voices = build(ep, data["scenes"], work, ep)
        add_music(joined, final)
        thumbnail(ep, data, out_dir / f"{ep}_thumbnail.jpg")
        write_subs(ep, data["scenes"], SUB_SPEECH.get(ep, []), out_dir)
        if missing:
            (out_dir / "MISSING_PICTURES.txt").write_text(
                "These scenes used a plain title card because no picture was found in images\\" + ep + "\\\n"
                "Put a picture named like 05.jpg there, delete this video and run RENDER.bat again.\n\n" +
                "\n".join(f"{i:02d}.jpg  ->  {data['scenes'][i-1]['visual']}" for i in missing), encoding="utf-8")
        update_status(ep)
        print(f"  DONE: {final}  (voices: {voices}; missing pictures: {len(missing)})")
    up = EPIS / f"{ep}_upload.txt"
    if up.exists(): shutil.copy(up, out_dir / "upload.txt")
    for k, sh in enumerate(data.get("shorts", []), 1):   # vertical Shorts made from the same pictures
        sfinal = sh_dir / (safe_name(sh["title"]) + ".mp4")
        if sfinal.exists(): continue
        sdir = RECS / ep / f"short{k}"
        from_long = all(x.get("long") for x in sh["scenes"])          # cut from the long recording: nothing extra to record
        if from_long and not any((RECS / ep).glob("*.wav")):
            print(f"  Short {k}: waits for your long-video recording"); continue
        if not from_long and any((RECS / ep).glob("*.wav")) and not (sdir.exists() and any(sdir.glob("*.wav"))):
            print(f"  Short {k}: not recorded yet - skipped (record it in RECORD.bat, then run RENDER.bat again)"); continue
        sh_dir.mkdir(parents=True, exist_ok=True)
        if data.get("format") == 2:
            build_short_v2(ep, sh, k, work / f"short{k}", RECS / ep / f"short{k}", sfinal, data["scenes"], data)
        else:
            joined, _, _ = build(ep, sh["scenes"], work / f"short{k}", f"{ep} SHORT {k}", vertical=True,
                                 rec_dir=RECS / ep / f"short{k}")
            add_music(joined, sfinal)
        print(f"  DONE: {sfinal}")
    for k, sh in enumerate(data.get("shorts", []), 1):   # a cover picture for every Short
        cv = sh_dir / f"{ep}_short{k}_cover.jpg"
        sh_dir.mkdir(parents=True, exist_ok=True)                      # covers are always made, even before the Shorts are rendered
        if not ready_art(ep, f"{ep}_short{k}_cover", cv) and not cv.exists():
            try: short_cover(ep, data, sh, k, cv)
            except Exception as e: print(f"  (cover for Short {k} failed: {e})")
    shutil.rmtree(work, ignore_errors=True)


def short_cover(ep, data, sh, k, out):
    """1080x1920 cover picture for a Short (YouTube lets you choose it from the phone app when you upload by hand)."""
    import v2
    TW, TH = 1080, 1920
    pics = []
    def walk(o):
        if isinstance(o, dict):
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
        elif isinstance(o, str) and re.fullmatch(r"\d\d[a-z]", o): pics.append(o)
    walk(sh.get("scenes", []))
    base = None
    for st in pics:
        p = v2.find_pic(ep, st)
        if p:
            try: base = Image.open(p).convert("RGB"); break
            except Exception: pass
    if base is None:
        tmp = IMGS / ep / "_short_bg.jpg"; v2.card_bg(tmp, seed=7 + k); base = Image.open(tmp).convert("RGB")
    r = max(TW / base.width, TH / base.height)
    base = base.resize((int(base.width * r) + 1, int(base.height * r) + 1)); l, t = (base.width - TW) // 2, (base.height - TH) // 2
    base = base.crop((l, t, l + TW, t + TH))
    base = Image.blend(base, Image.new("RGB", base.size, (0, 0, 0)), 0.5).convert("RGBA")
    ov = Image.new("RGBA", (TW, TH), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.rectangle([0, 0, 16, TH], fill=(225, 170, 60, 255))
    en = sh["title"].replace("#Shorts", "").strip()
    ur = data.get("thumb_ur", "")
    if ur: v2.draw_c(d, ur, v2.urdu(80), TW / 2, 130, (255, 214, 80, 255), True, stroke=5)          # the series name, small, at the top
    try: tur = json.loads((EPIS / "cover_text.json").read_text(encoding="utf-8")).get(ep, {}).get("shorts_ur", [])[k - 1]
    except Exception: tur = ""
    y = 520
    if tur:                                                                                           # the Short's own title: big Urdu
        fu = v2.urdu(150)
        for ln in v2.wrap(d, tur, fu, TW - 120, True)[:3]:
            v2.draw_c(d, ln, fu, TW / 2, y, (255, 255, 255, 255), True, stroke=7); y += 230
        y += 90
    f = v2.latin(66 if tur else 88)
    for ln in v2.wrap(d, en, f, TW - 140)[:4]:
        v2.draw_c(d, ln, f, TW / 2, y, (255, 214, 80, 255), False, stroke=6); y += 82 if tur else 108
    v2.draw_c(d, "TAREEKH KI KAHANI", v2.latin(44), TW / 2, TH - 220, (255, 255, 255, 235), False, stroke=3)
    Image.alpha_composite(base, ov).convert("RGB").save(out, quality=94)


def missing_takes(e):
    """Only for an episode you have started recording: list the scenes that still have no recording (empty list = complete or nothing recorded)."""
    d = RECS / e.stem
    if not (d.exists() and any(d.rglob("*.wav"))): return []
    data = json.loads(e.read_text(encoding="utf-8")); out = []
    for name, folder, scenes in [("Long video", d, data["scenes"])] + [(f"Short {k}", d / f"short{k}", sh["scenes"]) for k, sh in enumerate(data.get("shorts", []), 1)]:
        if name != "Long video" and not (folder.exists() and any(folder.glob("*.wav"))): continue   # Short not recorded yet: it waits
        gone = [i for i in range(1, len(scenes) + 1) if not (folder / f"{i:02d}.wav").exists()]
        late = [i for i, s in enumerate(scenes, 1) if (folder / f"{i:02d}.wav").exists() and (folder / f"{i:02d}.wav").stat().st_mtime < float(s.get("script_date") or 0)]
        if late: out.append(f"{name}: box " + ", ".join(f"{i:02d}" for i in late) + " was recorded with the OLD script - open RECORD.bat and record it again")
        if gone: out.append(f"{name}: no recording for box " + ", ".join(f"{i:02d}" for i in gone) + f" ({len(scenes) - len(gone)} of {len(scenes)} found)")
    return out


def main():
    eps = sorted(EPIS.glob("tk[0-9][0-9][0-9].json"))
    only = [re.sub(r"\D", "", a).zfill(3) for a in sys.argv[1:] if re.search(r"\d", a)]
    if only: eps = [e for e in eps if e.stem[2:] in only]; print("Rendering only:", ", ".join("tk" + o for o in only))
    if not eps: print("No episodes found in", EPIS); return
    if not only:   # plain RENDER.bat: only episodes you have recorded (a long-video or Short voice file); others wait, no robot voice
        def recorded(e):
            d = RECS / e.stem
            return d.exists() and any(d.rglob("*.wav"))
        todo = []
        for e in eps:
            if recorded(e): todo.append(e)
            else: print(f"  {e.stem}: no recording yet - skipped (record it, or run RENDER.bat {int(e.stem[2:])} to use the AI voice)")
        eps = todo
        if not eps: print("Nothing recorded to render."); return
    for e in eps:
        miss = missing_takes(e)
        if miss:
            print(f"\n  {e.stem}: STOPPED - some recordings are missing or were made with an older script:")
            for m in miss: print("    -", m)
            print("  Fix: copy ALL phone files into  Phone recordings\\" + e.stem + "  and run IMPORT_PHONE.bat " + str(int(e.stem[2:])) + " again (it shows what it imported), then render.")
            continue
        try: render(e)
        except Exception as ex: print(f"\n  ERROR in {e.stem}: {ex}")


if __name__ == "__main__":
    main()
