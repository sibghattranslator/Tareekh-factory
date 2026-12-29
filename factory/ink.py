"""PEN AND INK STYLE of Tareekh Ki Kahani (from tk017 on).

A picture is DRAWN on old paper while the voice speaks: first the pen outlines, then the fine shading, then the colour wash.
After that the drawing lives: the camera glides, near things move more than far things, horses rise and fall, water, fire,
smoke, dust, birds and candle light move.

  art\\ink\\NAME.jpg      the drawing (16:9, about 2048 x 1152)
  art\\ink\\scenes.json   what moves in it:
     "NAME": {"focus": [x, y],                     where the pen starts and where the camera looks (0-1)
              "near":  [[x, y, rx, ry, k], ...],   things close to us (k 0-1)
              "move":  [[kind, x, y, rx, ry, k]],  kind = gallop | walk | breathe | sway | water | flame
              "fx":    [[kind, x, y, w, h, k]]}    kind = birds | dust | smoke | fire | candle | glint | rays | embers | snow
  shot in an episode:   {"ink": "NAME", "at": 4, "on": "word", "cam": [[x, y, zoom], [x, y, zoom]], "draw": 1.6, "label": {"ur", "en"}}
     cam  = camera at the start and at the end (left out: a slow push towards the focus)
     view = 0, 1, 2 ... : one of the camera moves listed for this drawing in scenes.json ("views"), so a drawing never comes twice in the same way
     draw = seconds the pen needs (0 = the drawing is already there; use 0 when the same drawing comes again)
  real pictures:        {"search": ..., "pen": true}  the pen draws the photo first, then the real photo appears
"""
import json, math, os, threading
from functools import lru_cache
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
PICS = ROOT / "art" / "ink"
FPS = 30
sin, cos, pi, TAU = math.sin, math.cos, math.pi, math.tau


def _cv():
    import v2
    cv2 = v2._need("cv2", "opencv-contrib-python-headless")
    if cv2 is None: raise RuntimeError("OpenCV is missing (python -m pip install opencv-contrib-python-headless)")
    return cv2


@lru_cache(None)
def registry():
    p = PICS / "scenes.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def picture(name):
    p = PICS / f"{name}.jpg"
    return p if p.exists() else None


def ease(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


# ------------------------------------------------------------------ textures (made once)
@lru_cache(None)
def noise(seed, w=512, h=512, base=4, octs=5, gain=.55):
    """soft clouds 0..1 that repeat without a seam"""
    cv2 = _cv(); r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); a = 1.0
    for o in range(octs):
        n = base * 2 ** o
        if n > min(w, h) // 2: break
        g = np.pad(r.random((n, n)).astype(np.float32), 3, mode="wrap"); k = cv2.resize(g, ((n + 6) * w // n, (n + 6) * h // n), interpolation=cv2.INTER_CUBIC)
        out += a * k[3 * h // n:3 * h // n + h, 3 * w // n:3 * w // n + w]; a *= gain
    out -= out.min(); return out / out.max()


def roll(t, dx, dy, w, h):
    y = (np.arange(h) + int(dy)) % t.shape[0]; x = (np.arange(w) + int(dx)) % t.shape[1]; return t[y][:, x]


def paper(w, h, tone, seed=4):
    cv2 = _cv(); r = np.random.default_rng(seed); g = cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.0) * 5.0; big = (cv2.resize(noise(41), (w, h)) - .5) * 13
    return np.clip(np.asarray(tone, np.float32)[None, None] + (g + big)[..., None], 0, 255).astype(np.uint8)


def ell(w, h, x, y, rx, ry, soft=1.0):
    """soft spot 0..1 (all numbers as part of the picture)"""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); d = np.hypot((xx / w - x) / max(rx, 1e-3), (yy / h - y) / max(ry, 1e-3))
    k = np.clip(1.35 - d * soft, 0, 1); return k * k * (3 - 2 * k)


# ------------------------------------------------------------------ taking a drawing apart: outlines, shading, colour
def _lines(gray, r):
    """dark pen lines on white, without the colour and the big shadows (0..1)"""
    cv2 = _cv(); f = gray.astype(np.float32); s = 4; q = cv2.resize(f, (f.shape[1] // s, f.shape[0] // s), interpolation=cv2.INTER_AREA)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r // s + 1, 2 * r // s + 1)); q = cv2.GaussianBlur(cv2.dilate(q, k), (0, 0), max(1.0, r / s)); return np.clip(f / np.maximum(cv2.resize(q, (f.shape[1], f.shape[0])), 24), 0, 1)


def _grow(dark, focus, seeds=9):
    """in which order the pen reaches every point (0..1): it runs quickly along dark lines and slowly over empty paper"""
    cv2 = _cv(); H, W = dark.shape; w, h = 320, 180; d = cv2.resize(cv2.resize(dark, (w * 2, h * 2), interpolation=cv2.INTER_AREA), (w, h), interpolation=cv2.INTER_AREA); d = np.clip(d / max(1e-3, float(np.percentile(d, 97))), 0, 1); r = np.random.default_rng(7)
    cost = 1.0 / (.05 + d ** 1.3) + .8 * noise(43, w, h if h > 32 else 32, 6, 4)[:h, :w]; T = np.full((h, w), 1e9, np.float32); T[min(h - 1, int(focus[1] * h)), min(w - 1, int(focus[0] * w))] = 0
    c = np.argwhere(d > .45)
    if len(c):
        for i in range(seeds): y, x = c[r.integers(len(c))]; T[y, x] = min(T[y, x], 60 * float(np.hypot(x / w - focus[0], y / h - focus[1])) + r.uniform(4, 26))
    st = [(0, 1, 1.0), (1, 0, 1.0), (0, -1, 1.0), (-1, 0, 1.0), (1, 1, 1.42), (1, -1, 1.42), (-1, 1, 1.42), (-1, -1, 1.42)]
    P = np.pad(T, 1, constant_values=1e9); cost = cost.astype(np.float32)
    for i in range(700):
        old = P[1:-1, 1:-1].copy()
        for dy, dx, k in st: P[1:-1, 1:-1] = np.minimum(P[1:-1, 1:-1], P[1 + dy:h + 1 + dy, 1 + dx:w + 1 + dx] + cost * k)
        if i % 20 == 19 and float(np.max(old - P[1:-1, 1:-1])) < 1e-3: break
    T = P[1:-1, 1:-1]; o = np.argsort(T.ravel()); wt = (.12 + d.ravel()[o]); q = np.empty(w * h, np.float32); q[o] = np.cumsum(wt) / wt.sum()      # the pen always draws the same amount of ink per second
    return cv2.resize(q.reshape(h, w), (W, H), interpolation=cv2.INTER_CUBIC)


class Drawing:
    """one picture, ready to be drawn"""
    def __init__(s, img, w, h, info, draw):
        cv2 = _cv(); s.img, s.w, s.h, s.info = img, w, h, info; s.f = info.get("focus", [.5, .5]); g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        q = cv2.resize(img, (240, 135), interpolation=cv2.INTER_AREA).reshape(-1, 3); lum = q.sum(1); s.tone = q[lum >= np.percentile(lum, 88)].mean(0); s.tone = .6 * s.tone + .4 * np.array([206, 228, 240])
        if draw:
            fine = _lines(g, 14); wide = _lines(cv2.GaussianBlur(g, (0, 0), 1.3), 30); s.paper = paper(w, h, s.tone)
            s.fine = np.clip(fine ** 1.15 * 255, 0, 255).astype(np.uint8); s.out = np.clip((np.clip((wide - .34) / .42, 0, 1)) * 235 + 20, 0, 255).astype(np.uint8)
            T = _grow(1 - wide, s.f); jag = (cv2.resize(noise(45, 512, 512, 32, 3), (w, h)) - .5) * .05; s.T = T + jag
            b = ell(240, 135, s.f[0], s.f[1], 1.0, 1.0, .75); n = noise(47, 512, 512, 5, 5); n = cv2.resize(n, (w, h)); d = cv2.resize(1 - b, (w, h)); s.C = np.clip(.45 * d + .55 * n, 0, 1); s.C = (s.C - s.C.min()) / (s.C.max() - s.C.min())
            s.track = s._track()

    def _track(s):
        """where the tip of the pen is (follows the newest ink, never jumps)"""
        cv2 = _cv(); t = cv2.resize(s.T, (160, 90), interpolation=cv2.INTER_AREA); k = cv2.resize(255 - s.out, (160, 90), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; pts = []; x, y = s.f[0] * 160, s.f[1] * 90; yy, xx = np.mgrid[0:90, 0:160]
        for i in range(61):
            m = (np.abs(t - i / 60) < .018) * (.05 + k) * np.exp(-np.hypot(xx - x, yy - y) / 9)
            if m.sum() > 1e-4: x, y = float((m * xx).sum() / m.sum()), float((m * yy).sum() / m.sum())
            pts.append((x / 160, y / 90))
        return pts

    def at(s, t, draw):
        """the picture t seconds after the pen started; draw = seconds until it is complete"""
        cv2 = _cv()
        if draw <= 0 or t >= draw: return s.img
        p = t / draw; a, b, c = ease(p / .62) * 1.08, ease((p - .22) / .55) * 1.10, ease((p - .48) / .52) * 1.30
        m1 = np.clip((a - s.T) * 26 * 255, 0, 255).astype(np.uint8); K = 255 - cv2.multiply(255 - s.out, m1, scale=1 / 255)
        if b > 0: m2 = np.clip((b - s.T) * 9 * 255, 0, 255).astype(np.uint8); K = cv2.add(cv2.multiply(K, 255 - m2, scale=1 / 255), cv2.multiply(s.fine, m2, scale=1 / 255))
        im = cv2.multiply(s.paper, cv2.merge([K] * 3), scale=1 / 255)
        if c > 0:
            m3 = np.clip((c - s.C) * 3.4, 0, 1); edge = np.clip(1 - np.abs(m3 - .35) * 4, 0, 1) * .10 * (c < 1.25); m = (m3 * 255).astype(np.uint8); m = cv2.merge([m] * 3)
            im = cv2.add(cv2.multiply(im, 255 - m, scale=1 / 255), cv2.multiply(s.img, m, scale=1 / 255)); e = 255 - (edge * 255).astype(np.uint8); im = cv2.multiply(im, cv2.merge([e] * 3), scale=1 / 255)
        return im


@lru_cache(None)
def nib():
    """the dip pen (art\\ink\\_pen.png, tip at the bottom left corner)"""
    p = PICS / "_pen.png"; cv2 = _cv()
    return cv2.imdecode(np.fromfile(str(p), np.uint8), cv2.IMREAD_UNCHANGED) if p.exists() else None


def put_pen(im, x, y, a, size):
    cv2 = _cv(); q = nib()
    if q is None or a <= 0: return im
    k = size / q.shape[0]; q = cv2.resize(q, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); h, w = q.shape[:2]; X, Y = int(x), int(y) - h; l, t, r, b = max(0, X), max(0, Y), min(im.shape[1], X + w), min(im.shape[0], Y + h)
    if r <= l or b <= t: return im
    s = q[t - Y:b - Y, l - X:r - X]; al = (s[..., 3:].astype(np.float32) / 255) * a; d = im[t:b, l:r].astype(np.float32); im = im.copy(); im[t:b, l:r] = np.clip(d * (1 - al) + s[..., :3] * al, 0, 255).astype(np.uint8); return im


# ------------------------------------------------------------------ things that move over the drawing
def _region(e, w, h, cam):
    """a rectangle of the drawing (centre x, y, width, height) -> pixels on the screen, following the camera"""
    cx, cy, z = cam["c"]; sx, sy = cam["s"]; X = w / 2 + (e[0] - cx) * sx * z; Y = h / 2 + (e[1] - cy) * sy * z; return X, Y, e[2] * sx * z, e[3] * sy * z


def _screen(im, L, x, y, mode="screen"):
    cv2 = _cv(); h, w = L.shape[:2]; X, Y = int(x), int(y); l, t, r, b = max(0, X), max(0, Y), min(im.shape[1], X + w), min(im.shape[0], Y + h)
    if r <= l or b <= t: return im
    d = im[t:b, l:r]; q = np.clip(L[t - Y:b - Y, l - X:r - X], 0, 255).astype(np.uint8)
    im[t:b, l:r] = cv2.multiply(d, q, scale=1 / 255) if mode == "mul" else cv2.add(cv2.multiply(d, 255 - q, scale=1 / 255), q); return im


def effects(im, t, info, cam, seed=0):
    cv2 = _cv(); h, w = im.shape[:2]
    for n, e in enumerate(info.get("fx", [])):
        kind, k = e[0], (e[5] if len(e) > 5 else 1.0); X, Y, RW, RH = _region(e[1:5], w, h, cam); u = min(w, h) / 1080
        if kind == "birds":
            r = np.random.default_rng(50 + n)
            for i in range(int(7 * k)):
                s = r.uniform(9, 22) * u * cam["c"][2]; x = X + (r.uniform(-.5, .5)) * RW + t * r.uniform(10, 26) * u; y = Y + r.uniform(-.5, .5) * RH + 8 * sin(t * .7 + i) * u; f = sin(t * r.uniform(7, 10) + i * 1.9) * .55 + .15
                a = np.array([[x - s, y - s * f], [x - s * .45, y - s * (.30 * f + .22)], [x, y], [x + s * .45, y - s * (.30 * f + .22)], [x + s, y - s * f]]) * 8; cv2.polylines(im, [a.astype(np.int32)], False, (38, 34, 40), max(1, int(round(2.2 * u * cam["c"][2]))), cv2.LINE_AA, 3)
        elif kind in ("dust", "smoke"):
            ww, hh = max(8, int(RW) // 6), max(8, int(RH) // 6)
            if ww > 900 or hh > 700: continue
            vx, vy = (-26, 3) if kind == "dust" else (6, 24); a = roll(noise(60 + n, 512, 512, 4, 6), 900 - t * vx, t * vy, ww, hh) * .6 + roll(noise(61 + n, 512, 512, 7, 5), 400 - t * vx * 1.8, 90 + t * vy * 1.7, ww, hh) * .5
            yy, xx = np.mgrid[-1:1:hh * 1j, -1:1:ww * 1j].astype(np.float32); m = np.clip((a - .46) * 2.6, 0, 1) * np.clip(1 - xx ** 2, 0, 1) ** .8 * (np.clip(1 - yy ** 2, 0, 1) if kind == "dust" else np.clip((1 - np.abs(yy)) * 2.2, 0, 1)) * min(1.0, k)
            m = cv2.resize(m.astype(np.float32), (int(RW), int(RH)))[..., None]; col = np.array([188, 214, 230], np.float32) if kind == "dust" else np.array([60, 58, 62], np.float32)
            x0, y0 = int(X - RW / 2), int(Y - RH / 2); l, tp, rr, b = max(0, x0), max(0, y0), min(w, x0 + int(RW)), min(h, y0 + int(RH))
            if rr > l and b > tp: q = m[tp - y0:b - y0, l - x0:rr - x0] * (.72 if kind == "dust" else .62); im[tp:b, l:rr] = np.clip(im[tp:b, l:rr].astype(np.float32) * (1 - q) + col * q, 0, 255).astype(np.uint8)
        elif kind in ("fire", "candle"):
            f = .72 + .16 * sin(t * 11 + n) * sin(t * 6.3 + 2 * n) + .12 * sin(t * 17.1 + n); R = int(max(RW, RH) / 2) // 4 * 4
            if R > 8: g = cv2.resize(_glow(64), (R * 2, R * 2)); L = g[..., None] * np.array([26, 104, 235] if kind == "fire" else [60, 128, 200], np.float32) * f * (.55 if kind == "fire" else .40) * k; im = _screen(im, L, X - R, Y - R)
        elif kind == "embers":
            r = np.random.default_rng(70 + n)
            for i in range(int(46 * k)):
                q = (t / r.uniform(2.2, 4.2) + r.random()) % 1; x = X + r.uniform(-.5, .5) * RW + sin(q * 9 + i) * 16 * u; y = Y + RH / 2 - q * RH * r.uniform(.6, 1.1); c = (1 - q) ** .6; cv2.circle(im, (int(x * 8), int(y * 8)), int(r.uniform(1.2, 3.4) * u * 8), (int(40 + 60 * c), int(90 + 110 * c), 250), -1, cv2.LINE_AA, 3)
        elif kind == "snow":
            r = np.random.default_rng(80 + n)
            for i in range(int(120 * k)): v = r.uniform(.05, .12); y = (r.random() + t * v) % 1; x = X + (r.uniform(-.5, .5)) * RW + sin(t * .9 + i) * 12 * u; cv2.circle(im, (int(x * 8), int((Y - RH / 2 + y * RH) * 8)), int(r.uniform(1.4, 3.6) * u * 8), (250, 252, 252), -1, cv2.LINE_AA, 3)
        elif kind == "glint":
            r = np.random.default_rng(90 + n)
            for i in range(int(9 * k)):
                q = (t * r.uniform(.45, .8) + r.random()) % 1; a = max(0.0, sin(q * pi)) ** 6; x, y, s = X + r.uniform(-.5, .5) * RW, Y + r.uniform(-.5, .5) * RH, r.uniform(16, 34) * u * a
                if s > 3:
                    for dx, dy in ((1, 0), (0, 1)): pts = np.array([[x - dx * s, y - dy * s], [x + dy * s * .09, y + dx * s * .09], [x + dx * s, y + dy * s], [x - dy * s * .09, y - dx * s * .09]]) * 8; cv2.fillPoly(im, [pts.astype(np.int32)], (210, 245, 255), cv2.LINE_AA, 3)
        elif kind == "rays":
            q = 6; hh, ww = h // q, w // q; yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32); a = np.arctan2(yy - Y / q, xx - X / q); d = np.hypot(yy - Y / q, xx - X / q) / ww; s = noise(95, 1024, 64, 8, 5)[int(t * 2) % 64][((a + pi) / TAU * 2046 + t * 4).astype(int) % 1024]
            m = cv2.GaussianBlur(np.clip((s - .45) * 3, 0, 1) * np.exp(-d * 2.4) * .30 * k, (0, 0), 3); im = _screen(im, cv2.resize(m, (w, h))[..., None] * np.array([170, 222, 250], np.float32), 0, 0)
    return im


@lru_cache(None)
def _glow(R): y, x = np.mgrid[-R:R, -R:R].astype(np.float32); return np.clip(1 - np.hypot(x, y) / R, 0, 1) ** 1.7


@lru_cache(4)
def _edge(w, h):
    y, x = np.mgrid[-1:1:h * 1j, -1:1:w * 1j].astype(np.float32); d = np.clip(np.hypot(x * .92, y * .92) - .78, 0, 1); k = 1 - np.clip(d ** 1.25 * .62, 0, .34)
    return np.clip(np.dstack([k ** 1.45, k ** 1.18, k]) * 255, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ the film
def _view(cam, p):
    """camera at p = 0..1 -> x, y, zoom"""
    a, b = cam[0], cam[-1]; e = p * .75 + ease(p) * .25; return [a[i] + (b[i] - a[i]) * e for i in range(3)]


def _load(path, w, h):
    """the drawing, big enough to fill w x h; also returned: how many screen pixels its full width / height take at zoom 1"""
    cv2 = _cv(); im = cv2.imdecode(np.fromfile(str(path), np.uint8), cv2.IMREAD_COLOR); k = max(w / im.shape[1], h / im.shape[0]); return im, im.shape[1] * k, im.shape[0] * k


def clip(path, info, frames, out, w=1920, h=1080, cam=None, draw=1.7, pen=True, t0=0.0, after=None, flip=False, label=None):
    """makes the film of one drawing. after = (picture path, seconds): the drawing turns into this real picture; label = (png, second it appears)"""
    import subprocess, v2
    cv2 = _cv(); im, SX, SY = _load(path, w, h); f = info.get("focus", [.5, .5]); T = frames / FPS; draw = min(draw, T * .72) if draw else 0
    if flip:
        im = im[:, ::-1].copy(); info = json.loads(json.dumps(info)); f = [1 - f[0], f[1]]; info["focus"] = f
        for e in info.get("near", []): e[0] = 1 - e[0]
        for e in info.get("move", []) + info.get("fx", []): e[1] = 1 - e[1]
        cam = [[1 - c[0], c[1], c[2]] for c in cam] if cam else None
    if not cam: tall = h > w; cam = [[f[0] if tall else .5, .5, 1.03], [f[0] if tall else .5 + (f[0] - .5) * .55, .5 + (f[1] - .5) * .45, 1.17]]
    S = im.shape[1]; d = Drawing(im, im.shape[1], im.shape[0], info, draw > 0); q = 5; gw, gh = w // q, h // q; yy, xx = np.mgrid[0:gh, 0:gw].astype(np.float32); xx = (xx + .5) * q - .5 - w / 2; yy = (yy + .5) * q - .5 - h / 2
    dw, dh = 256, 144; near = cv2.resize(np.linspace(0, .55, dh, dtype=np.float32)[:, None] ** 1.3, (dw, dh)) if not info.get("flat") else np.zeros((dh, dw), np.float32)
    for e in info.get("near", []): near = np.maximum(near, ell(dw, dh, *e[:4]) * (e[4] if len(e) > 4 else 1))
    near = cv2.GaussianBlur(near, (0, 0), 5); mv = [(m[0], ell(dw, dh, *m[1:5]), (m[5] if len(m) > 5 else 1.0), i) for i, m in enumerate(info.get("move", []))]
    ff = subprocess.Popen([v2.ffmpeg(), "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-an", "-vf", "format=yuv420p", "-frames:v", str(frames), "-c:v", "libx264", "-preset", v2.PRESET, "-crf", str(v2.CRF), "-pix_fmt", "yuv420p", "-r", str(FPS), str(out)], stdin=subprocess.PIPE)
    aft = None
    if after: a_, ax, ay = _load(after[0], w, h); aft = (a_, after[1])
    ed = _edge(w, h); u = min(w, h) / 1080; side = 1 if cam[0][0] <= cam[-1][0] else -1; lab = None
    if label:
        q_ = cv2.imdecode(np.fromfile(str(label[0]), np.uint8), cv2.IMREAD_UNCHANGED); ys = np.where(q_[..., 3].max(1) > 0)[0]; y0 = int(ys.min()) if len(ys) else 0; q_ = q_[y0:]; al = cv2.merge([q_[..., 3]] * 3); lab = (y0, cv2.multiply(q_[..., :3], al, scale=1 / 255), 255 - al, label[1])
    try:
        for n in range(frames):
            t = n / FPS; p = n / max(1, frames - 1); cx, cy, z = _view(cam, p); base = d.at(t, draw); k = S / SX
            mx, my = xx / z + cx * SX, yy / z + cy * SY                                       # screen -> drawing (in screen-size pixels at zoom 1)
            cx = min(max(cx, w / 2 / z / SX), 1 - w / 2 / z / SX); cy = min(max(cy, h / 2 / z / SY), 1 - h / 2 / z / SY); mx, my = xx / z + cx * SX, yy / z + cy * SY
            par = side * 26 * u * (p - .5); uu, vv = np.clip(mx / SX * dw, 0, dw - 1).astype(np.float32), np.clip(my / SY * dh, 0, dh - 1).astype(np.float32); N = cv2.remap(near, uu, vv, cv2.INTER_LINEAR); mx = mx + par * (N - .3); my = my - 5 * u * (p - .5) * N
            tt = t + t0; on = ease((t - draw * .55) / .7) if draw else 1.0
            for kind, M, a, i in mv:
                m = cv2.remap(M, uu, vv, cv2.INTER_LINEAR) * a * on
                if kind == "gallop": s = tt * TAU * 1.55 + i * 1.7; my = my + m * 7.5 * sin(s) * u; mx = mx + m * 4.5 * cos(s) * u
                elif kind == "walk": s = tt * TAU * .75 + i * 1.3; my = my + m * 3.4 * abs(sin(s)) * u; mx = mx + m * 2.6 * sin(s) * u
                elif kind == "breathe": s = tt * TAU * .27 + i * 1.1; my = my + m * 2.6 * sin(s) * u; mx = mx + m * 1.6 * sin(s * .7 + 1) * u
                elif kind == "sway": s = tt * 1.9 + i; mx = mx + m * 7 * np.sin(s + my / (120 * u)) * u; my = my + m * 2.5 * np.sin(s * 1.2 + mx / (90 * u)) * u
                elif kind == "water": mx = mx + m * 4.2 * np.sin(my / (13 * u) + tt * 2.4) * u; my = my + m * 3.0 * np.sin(mx / (52 * u) - tt * 1.9 + my / (40 * u)) * u
                elif kind == "flame": mx = mx + m * 6.0 * np.sin(my / (26 * u) + tt * 8.5) * u; my = my + m * 5.0 * np.sin(my / (38 * u) + tt * 7.0 + mx / (60 * u)) * u
            A, B = cv2.resize(np.float32(mx * k), (w, h), interpolation=cv2.INTER_LINEAR), cv2.resize(np.float32(my * k), (w, h), interpolation=cv2.INTER_LINEAR); fr = cv2.remap(base, A, B, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            C = {"c": (cx, cy, z), "s": (SX, SY)}
            if on > .02 and info.get("fx"): e = effects(fr.copy(), tt, info, C); fr = e if on >= 1 else cv2.addWeighted(e, on, fr, 1 - on, 0)
            if aft is not None and t > aft[1]:
                g = ease((t - aft[1]) / .55); a_ = aft[0]; ka = a_.shape[1] / ax; R = cv2.remap(a_, cv2.resize(np.float32((xx / z + cx * ax) * ka), (w, h)), cv2.resize(np.float32((yy / z + cy * ay) * ka), (w, h)), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); fr = R if g >= 1 else cv2.addWeighted(R, g, fr, 1 - g, 0)
                fr = cv2.multiply(fr, cv2.addWeighted(ed, .7, np.full_like(ed, 255), .3, 0), scale=1 / 255)
            else: fr = cv2.multiply(fr, ed, scale=1 / 255)
            if draw and pen and t < draw * .80:
                i = min(60.0, ease(t / draw / .62) * 1.08 * 60); j = int(i); P0, P1 = d.track[min(60, j)], d.track[min(60, j + 1)]; px, py = P0[0] + (P1[0] - P0[0]) * (i - j), P0[1] + (P1[1] - P0[1]) * (i - j); jx, jy = 5 * u * sin(t * 31), 6 * u * sin(t * 39 + 1); o = ease((t / draw - .60) / .20)
                X, Y, _, _ = _region([px, py, 0, 0], w, h, C); fr = put_pen(fr, X + jx + o * 420 * u, Y + jy - o * 160 * u, min(1.0, t / .15) * (1 - o * .6), 620 * u)
            if lab is not None and t > lab[3]:
                g = ease((t - lab[3]) / .5); y0, c_, ia, _t = lab; d_ = fr[y0:]; n_ = cv2.add(cv2.multiply(d_, ia, scale=1 / 255), c_); fr = fr if fr.flags.writeable else fr.copy(); fr[y0:] = n_ if g >= 1 else cv2.addWeighted(n_, g, d_, 1 - g, 0)
            ff.stdin.write(fr.tobytes())
    finally:
        ff.stdin.close(); ff.wait()
    if ff.returncode: raise RuntimeError("the drawing could not be filmed (ffmpeg)")
    return out


_POOL, _JOBS, _LOCK = [None], [], threading.Lock()


def later(f, *a, **k):
    """film this drawing in the background (2-3 at the same time on a PC with 4 or more cores)"""
    if _POOL[0] is None: from concurrent.futures import ThreadPoolExecutor; _POOL[0] = ThreadPoolExecutor(int(os.environ.get("TK_PEN_JOBS", 0)) or max(1, min(3, (os.cpu_count() or 2) // 2)))
    _JOBS.append(_POOL[0].submit(f, *a, **k))


def wait_all():
    jobs = list(_JOBS); _JOBS.clear(); [j.result() for j in jobs]


def photo_or_plain(c2, frames, out, tmp, motion):
    """real picture drawn by the pen; if that fails, the normal moving picture"""
    try: photo_shot(c2, frames, out, tmp, motion)
    except Exception as e:
        import v2; print(f"    (pen drawing of a picture failed: {e} - normal picture used)"); v2.shot_clip(c2, frames, motion, out)


def name_ok(s): return bool(s.get("ink")) and picture(s["ink"]) is not None


def ink_shot(s, frames, out, w=1920, h=1080, cam=None, tmp=None):
    """film of one shot {"ink": NAME, ...}"""
    info = registry().get(s["ink"], {}); dr = float(s.get("draw", 1.7)); vs = info.get("views") or []; cam = cam or s.get("cam") or (vs[int(s["view"]) % len(vs)] if vs and s.get("view") is not None else None); lab = s.get("label") or {}; label = None
    if tmp and (lab.get("ur") or lab.get("en")):
        with _LOCK: label_png(tmp, lab.get("ur", ""), lab.get("en", ""), w, h)
        label = (tmp, max(.45, dr * .75))
    return clip(picture(s["ink"]), info, frames, out, w, h, cam, dr, bool(s.get("pen_hand", dr >= 1.5)), float(s.get("from", 0)), flip=bool(s.get("flip")), label=label)


# ------------------------------------------------------------------ real pictures: the pen draws them first
def photo_ink(img):
    """a photo or painting -> pen drawing with fine hatching on paper"""
    cv2 = _cv(); h, w = img.shape[:2]; g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY); g = cv2.createCLAHE(2.0, (6, 6)).apply(cv2.bilateralFilter(g, 7, 40, 5)); f = g.astype(np.float32) / 255
    a, b = cv2.GaussianBlur(f, (0, 0), 1.0 * w / 1920), cv2.GaussianBlur(f, (0, 0), 2.1 * w / 1920); line = np.clip(1 - np.maximum(0, b * .985 - a - .003) * 44, 0, 1); t = cv2.GaussianBlur(f, (0, 0), 2.2 * w / 1920); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); k = w / 1920
    wob = cv2.resize(noise(33, 512, 512, 24, 3), (w, h)) * 5 * k; s = line
    for ang, per, lo, hi in ((.9, 6.6, .20, .66), (-.75, 7.0, .08, .40), (1.55, 6.0, 0, .20)): H = .5 + .5 * np.sin((xx * cos(ang) + yy * sin(ang) + wob) * TAU / (per * k)); q = np.clip((hi - t) / (hi - lo), 0, 1); s = s * (1 - np.clip((H - (1 - q * .74)) * 5, 0, 1) * .82)
    p = paper(w, h, (206, 228, 240)).astype(np.float32); wash = cv2.GaussianBlur(img, (0, 0), 5 * k).astype(np.float32); wash = 1 - (1 - wash / (wash.max(2, keepdims=True) + 1)) * .35
    return np.clip(p * wash * (.10 + .90 * s[..., None]), 0, 255).astype(np.uint8)


def photo_shot(pic, frames, out, tmp, motion=0, w=1920, h=1080):
    """pic = a ready 16:9 picture: pen drawing first (1.3 seconds), then the real picture"""
    cv2 = _cv(); im = cv2.imdecode(np.fromfile(str(pic), np.uint8), cv2.IMREAD_COLOR); im = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA); dr = photo_ink(im); f1, f2 = Path(str(tmp) + "_ink.png"), Path(str(tmp) + "_pic.png")
    for f_, a in ((f1, dr), (f2, im)): cv2.imencode(".png", a, [cv2.IMWRITE_PNG_COMPRESSION, 1])[1].tofile(str(f_))
    c = [[[.5, .5, 1.02], [.5, .47, 1.20]], [[.44, .5, 1.14], [.56, .5, 1.14]], [[.5, .47, 1.20], [.5, .5, 1.03]], [[.56, .5, 1.14], [.44, .5, 1.14]]][motion % 4]; d = min(1.5, frames / FPS * .45)
    r = clip(f1, {"focus": [.5, .45], "flat": True}, frames, out, w, h, c, d, False, after=(f2, d * .92)); f1.unlink(missing_ok=True); f2.unlink(missing_ok=True); return r


def label_png(dst, ur, en, w=1920, h=1080):
    """big words in ink on a pale paper wash at the bottom"""
    from PIL import Image, ImageDraw
    import v2
    y0 = int(h * .56); yy = np.mgrid[0:h, 0:w][0].astype(np.float32); n = _cv().resize(noise(35, 512, 512, 6, 5), (w, h)); a = np.clip((yy - y0 + (n - .5) * 170) / (h * .20), 0, 1) ** .9 * 236; c = np.empty((h, w, 4), np.uint8); c[..., :3] = (241, 230, 207); c[..., 3] = a.astype(np.uint8); img = Image.fromarray(c, "RGBA"); d = ImageDraw.Draw(img); base = h - 66
    if en: base -= 78; v2.draw_c(d, en, v2.latin(56), w / 2, base, (146, 34, 28, 255), False, stroke=0)
    if ur:
        sz = 132
        while sz > 70 and v2.tlen(d, ur, v2.urdu(sz), True) > w - 260: sz -= 8
        pr = Image.new("RGBA", (w, h + 300), (0, 0, 0, 0)); v2.draw_c(ImageDraw.Draw(pr), ur, v2.urdu(sz), w / 2, 400, (255, 255, 255, 255), True, stroke=0); bb = pr.getbbox()
        if bb: v2.draw_c(d, ur, v2.urdu(sz), w / 2, 400 + (base - 14) - bb[3], (36, 24, 22, 255), True, stroke=0)
    img.save(dst)


if __name__ == "__main__":                                        # python ink.py NAME [seconds] [out.mp4]  = look at one drawing
    import sys
    s = {"ink": sys.argv[1]}; ink_shot(s, int(float(sys.argv[2] if len(sys.argv) > 2 else 5) * FPS), sys.argv[3] if len(sys.argv) > 3 else f"{sys.argv[1]}_test.mp4")
