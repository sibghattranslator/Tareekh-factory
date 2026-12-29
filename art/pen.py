"""PEN LOOK for our own moving scenes: python pen.py NAME ... | all | sheet OUT.jpg [NAME ...]
clips\\NAME.mp4 (or a scene of hand.py) -> clips\\pen_NAME.mp4 : black ink outlines, hatching, old paper, a little colour only on the figures."""
import sys, subprocess
from pathlib import Path
import numpy as np, cv2

ROOT = Path(__file__).resolve().parent.parent; CL = ROOT / "clips"; sys.path.insert(0, str(ROOT / "factory"))
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "31"]
W, H = 1920, 1080; TAU = 2 * np.pi
_y, _x = np.mgrid[0:H, 0:W].astype(np.float32); _r = np.random.default_rng(3)
_wob = cv2.resize(_r.normal(0, 1, (46, 82)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * 2.2


def _hatch(a, per): return .5 + .5 * np.sin((_x * np.cos(a) + _y * np.sin(a) + _wob) * TAU / per)


H1, H2, H3 = _hatch(.92, 8.0), _hatch(-.70, 8.6), _hatch(1.55, 7.2)
_g = cv2.GaussianBlur(_r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.0) * 2.4; _b = cv2.resize(_r.random((7, 12)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * 12 - 6
PAPER = np.clip(np.array([203, 226, 239], np.float32)[None, None] + (_g + _b)[..., None], 0, 255)
_ed = np.hypot((_x / W - .5) * 1.75, (_y / H - .5) * 1.75); PAPER *= (1 - np.clip(_ed - .72, 0, 1) * .55)[..., None] ** np.array([1.35, 1.12, 1.0], np.float32)


def _lay(h, t, lo, hi, k=.80): q = np.clip((hi - t) / (hi - lo), 0, 1); return 1 - np.clip((h - (1 - q * .72)) * 4.5, 0, 1) * k


class Inker:
    """state = the slow part (where things are) is smoothed over time, so the lines do not flicker"""
    def __init__(s, colour=.80, night=False, dark=False): s.busy = None; s.dark = dark; s.colour = colour; s.night = night; s.lo = s.hi = s.amb = None
    def __call__(s, im):
        im = cv2.bilateralFilter(im, 5, 22, 3); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
        lo, hi = np.percentile(g[::8, ::8], (3, 90)); s.lo = lo if s.lo is None else s.lo * .92 + lo * .08; s.hi = hi if s.hi is None else s.hi * .92 + hi * .08
        f = np.clip((g - s.lo) / max(30, s.hi - s.lo), 0, 1)
        if s.night: f = f ** .75
        q = cv2.GaussianBlur(im, (0, 0), .9).astype(np.float32); e = np.zeros((H, W), np.float32)
        for c in range(3): e = np.maximum(e, np.hypot(cv2.Sobel(q[..., c], cv2.CV_32F, 1, 0), cv2.Sobel(q[..., c], cv2.CV_32F, 0, 1)))
        a, b = cv2.GaussianBlur(f, (0, 0), 1.1), cv2.GaussianBlur(f, (0, 0), 2.6); line = np.clip(1 - np.maximum(0, b * .985 - a - .006) * 34, 0, 1); line = np.minimum(line, 1 - np.clip((e - 34) / 80, 0, 1) * .90)
        n = cv2.GaussianBlur(cv2.resize(np.clip((e - 22) / 60, 0, 1), (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 3.2); n = np.clip(n * 3.6, 0, 1); s.busy = n if s.busy is None else s.busy * .7 + n * .3; m = cv2.resize(s.busy, (W, H), interpolation=cv2.INTER_LINEAR)
        t = cv2.GaussianBlur(f, (0, 0), 1.8); t = 1 - (1 - t) * (.30 + .70 * m)                      # empty sky and sand stay paper, shading only where something is drawn
        ink = line * _lay(H1, t, .10, .64, .72) * _lay(H2, t, .02, .36) * _lay(H3, t, 0, .16)
        amb = np.median(im[::8, ::8].reshape(-1, 3), 0).astype(np.float32) + 12; s.amb = amb if s.amb is None else s.amb * .9 + amb * .1; gain = 1 + (np.clip(s.amb.max() / s.amb, 1, 2.0) - 1) * (0 if s.night else .85)      # evening light away: the paper stays paper, only the clothes keep their colour
        col = np.minimum(cv2.GaussianBlur(im, (0, 0), 2.6).astype(np.float32) * gain, 255); mx = col.max(2, keepdims=True); w = col / (mx + 1); w = 1 - (1 - w) * (s.colour * (.12 + .88 * m))[..., None]; v = .80 + .20 * np.clip(mx / 170, 0, 1); w = w * (1 - (1 - v) * m[..., None])
        o = PAPER * w * (.09 + .91 * ink[..., None]); return np.clip(o * (DARK if s.dark else 1), 0, 255).astype(np.uint8)


DARK = np.array([.80, .66, .60], np.float32); DARKS = {"night_camp", "scouts", "night_raid"}      # blue night wash
NIGHT = {"night_camp", "scouts", "ships_burning", "city_burning", "treasure", "carved_doors", "scribe", "mystery"}


def frames(name):
    c = cv2.VideoCapture(str(CL / f"{name}.mp4")); i = 0
    while True:
        ok, im = c.read()
        if not ok: return
        if i % 2 == 0: yield im                                                      # 15 drawings a second, like real drawn animation
        i += 1


def write(name, films):
    out = CL / f"pen_{name}.mp4"; ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "15", "-i", "-", "-an", *ENC, "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    for im in films: ff.stdin.write(im.tobytes())
    ff.stdin.close(); ff.wait(); print(name, out.stat().st_size // 1024, "KB", flush=True)


def make(name, colour=.80): k = Inker(colour, name in NIGHT, name in DARKS); write(name, (k(im) for im in frames(name)))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "sheet":
        L = []
        for n in a[2:] or sorted(p.stem for p in CL.glob("*.mp4") if not p.stem.startswith("pen_")):
            c = cv2.VideoCapture(str(CL / f"{n}.mp4")); c.set(cv2.CAP_PROP_POS_FRAMES, 150); im = cv2.resize(Inker(night=n in NIGHT, dark=n in DARKS)(c.read()[1]), (480, 270), interpolation=cv2.INTER_AREA); cv2.putText(im, n, (8, 24), 0, .7, (0, 0, 200), 2, cv2.LINE_AA); L.append(im)
        while len(L) % 5: L.append(np.zeros_like(L[0]))
        cv2.imwrite(a[1], np.vstack([np.hstack(L[i:i + 5]) for i in range(0, len(L), 5)]))
    else:
        for n in (sorted(p.stem for p in CL.glob("*.mp4") if not p.stem.startswith("pen_")) if a[0] == "all" else a): make(n)
