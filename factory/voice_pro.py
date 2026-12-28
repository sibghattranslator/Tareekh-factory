"""Stronger, clearer voice (new videos). Input: one cleaned scene (mono, 48 kHz). Output: same length, so all timings stay right.

0 noise    - RNNoise (trained on real rooms: fans, hum, street, breath) takes out what is left BEHIND the words; without this the
             louder voice would also bring up the room. Installed once by itself (pyrnnoise, 13 MB); a simpler way is used if it is missing
1 tone     - measures YOUR voice and gently moves it to the balance of a good documentary voice (less boom, clearer words)
2 leveller - quiet words and sentence ends are lifted, pauses are not (no room noise comes up)
3 compressor + s-softener + safe peaks
"""
import ctypes, importlib, importlib.util, subprocess, sys
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfiltfilt
from scipy.ndimage import maximum_filter1d, minimum_filter1d, uniform_filter1d

SR = 48000
LEVEL = -16.0                    # dB, level of the speaking voice (older videos: -19)
# average speech balance (1/3 octaves, Byrne et al. 1994) + a little more clarity at 2-5 kHz and less box at 300-500 Hz, as narrators have
_F = np.array([80, 100, 125, 160, 200, 250, 315, 400, 500, 630, 800, 1000, 1250, 1600, 2000, 2500, 3150, 4000, 5000, 6300, 8000, 10000, 12500])
_T = np.array([43.5, 54.4, 57.7, 56.8, 60.2, 60.3, 59.0, 62.1, 62.1, 60.5, 56.8, 53.7, 53.0, 52.0, 48.7, 48.1, 46.8, 45.6, 44.5, 44.3, 43.7, 43.4, 41.3])
_T = _T + np.interp(_F, [80, 200, 315, 500, 1000, 2000, 3150, 5000, 8000, 12500], [-1, 0, -1, -2, 0.5, 4, 5.5, 4.5, 2.5, 0])


_RN = [None]


def _rnnoise():
    """The noise remover's library, loaded straight from the package (its other parts are not needed). None if not possible."""
    if _RN[0] is None:
        try:
            for go in (0, 1):
                importlib.invalidate_caches(); sp = importlib.util.find_spec("pyrnnoise")
                if sp or go: break
                print("  installing the noise remover (one time, 13 MB) ...", flush=True)
                subprocess.run([sys.executable, "-m", "pip", "install", "--user", "--quiet", "--no-deps", "pyrnnoise==0.4.6"], check=False)
                import site
                if site.getusersitepackages() not in sys.path: sys.path.append(site.getusersitepackages())
            d = Path(sp.submodule_search_locations[0]); f = next(x for x in ("rnnoise.dll", "librnnoise.so", "librnnoise.dylib") if (d / x).exists())
            L = ctypes.CDLL(str(d / f)); F = ctypes.POINTER(ctypes.c_float)
            L.rnnoise_create.argtypes = [ctypes.c_void_p]; L.rnnoise_create.restype = ctypes.c_void_p; L.rnnoise_destroy.argtypes = [ctypes.c_void_p]
            L.rnnoise_process_frame.argtypes = [ctypes.c_void_p, F, F]; L.rnnoise_process_frame.restype = ctypes.c_float; _RN[0] = L
        except Exception as e:
            print(f"  (noise remover not available - simpler way used: {e})"); _RN[0] = False
    return _RN[0]


def denoise(a):
    a = np.asarray(a, np.float32); L = _rnnoise()
    if not L:
        import v2
        return v2.denoise(a, 1.6)[:len(a)]
    F = ctypes.POINTER(ctypes.c_float); pad = np.zeros(960, np.float32); x = np.concatenate([a, pad, np.zeros(480 - len(a) % 480, np.float32)]) * 32767
    x = np.ascontiguousarray(x, np.float32); o = np.zeros_like(x); st = L.rnnoise_create(None)
    try:
        for i in range(0, len(x), 480): L.rnnoise_process_frame(st, o[i:].ctypes.data_as(F), x[i:].ctypes.data_as(F))
    finally: L.rnnoise_destroy(st)
    y = o[960:960 + len(a)] / 32767                                                    # the remover answers 20 ms late
    if len(y) != len(a) or not np.isfinite(y).all() or np.mean(y ** 2) < .25 * np.mean(a ** 2): return a   # never lose words
    return _keep_consonants(a, y)


def _keep_consonants(a, y, hop=480):
    """s / sh / kh / ch at the start or end of a word look like noise to the remover: those short, sharp sounds that touch a word are put back.
    Breaths (longer, softer, alone) stay removed."""
    n = len(a) // hop
    if n < 50: return y
    hp = sosfiltfilt(butter(2, 2200, "high", fs=SR, output="sos"), a)
    f = lambda z: _db(np.sqrt(np.mean(z[:n * hop].reshape(n, hop) ** 2, 1)))
    A, Y, H = f(a), f(y), f(hp); top = np.percentile(A, 90)
    cand = (A > top - 21) & (H > A - 3) & (Y < A - 4); word = Y > top - 20; m = np.zeros(n); i = 0
    while i < n:
        if cand[i]:
            j = i
            while j < n and cand[j]: j += 1
            if (j - i <= 18 or (j - i <= 26 and A[i:j].mean() > top - 9)) and (word[max(0, i - 4):i].any() or word[j:j + 4].any()): m[max(0, i - 1):j + 1] = 1
            i = j
        else: i += 1
    if not m.any(): return y
    m = np.interp(np.arange(len(a)), np.arange(n) * hop + hop / 2, np.convolve(m, [.25, .5, .25], "same"))
    return (y * (1 - .8 * m) + a * .8 * m).astype(np.float32)


def _db(x): return 20 * np.log10(np.maximum(x, 1e-9))


def _speech(a, hop=480):
    """10 ms speech / no speech, from the take itself."""
    n = len(a) // hop; e = _db(np.sqrt(np.mean(a[:n * hop].reshape(n, hop) ** 2, 1)))
    top = np.percentile(e, 90); return e, e > max(top - 26, -50)


def _tone(a):
    n = 8192; hop = 4096; e, sp = _speech(a); w = np.hanning(n); P = np.zeros(n // 2 + 1); k = 0
    for s in range(0, len(a) - n, hop):
        if sp[s // 480:(s + n) // 480].mean() > .6: P += np.abs(np.fft.rfft(a[s:s + n] * w)) ** 2; k += 1
    if k < 8: return a
    f = np.fft.rfftfreq(n, 1 / SR)
    L = np.array([10 * np.log10(P[(f >= c / 1.1225) & (f < c * 1.1225)].sum() + 1e-12) for c in _F])
    mid = (_F >= 200) & (_F <= 4000); d = (_T - _T[mid].mean()) - (L - L[mid].mean())
    d = np.convolve(np.pad(d, 2, "edge"), [.1, .2, .4, .2, .1], "valid")            # smooth, never sharp corrections
    d = np.clip(d * .8, -6, 9); d[_F > 7000] = np.minimum(d[_F > 7000], 3)          # no hiss
    N = len(a) + 9600; X = np.fft.rfft(a, N); ff = np.fft.rfftfreq(N, 1 / SR)
    G = np.interp(np.log(np.maximum(ff, 20)), np.log(_F), d); return np.fft.irfft(X * 10 ** (G / 20), N)[:len(a)]


def _rms(x, ms): return np.sqrt(np.maximum(uniform_filter1d(x * x, max(3, int(SR * ms / 1000)), mode="nearest"), 1e-12))


def _level(a):
    """Every phrase close to the same loudness. In pauses the gain only follows from its neighbours, never up."""
    hop = 480; e, sp = _speech(a)
    if sp.sum() < 20: return a
    p = 10 ** (e / 10); W = 45                                                         # 0.45 s window, looks both ways
    num = uniform_filter1d(np.where(sp, p, 0.0), W, mode="nearest"); den = uniform_filter1d(sp.astype(float), W, mode="nearest")
    l = np.where(den > .05, 10 * np.log10(num / np.maximum(den, .05) + 1e-12), np.nan); ref = 10 * np.log10(np.mean(p[sp]))
    g = np.clip((ref - l) * .7, -6, 9); i = np.arange(len(g)); ok = ~np.isnan(g); g = np.interp(i, i[ok], g[ok])
    far = maximum_filter1d(sp.astype(np.uint8), 25) == 0; g[far] = np.minimum(g[far], 0)
    g = uniform_filter1d(uniform_filter1d(g, 13, mode="nearest"), 13, mode="nearest")
    return a * 10 ** (np.interp(np.arange(len(a)), i * hop + hop / 2, g) / 20)


def _gate(x):
    """Between the words: everything far below the voice goes down further (soft, no cut word ends)."""
    l = _db(_rms(x, 30)); top = np.percentile(l[::480], 90); g = np.clip((l - top + 27) * 1.2, -22, 0)
    g = maximum_filter1d(g, int(.05 * SR)); return x * 10 ** (uniform_filter1d(g, int(.05 * SR), mode="nearest") / 20)


def _comp(x, thr, ratio, ms=18, knee=6.0):
    l = _db(_rms(x, ms)); o = l - thr
    r = np.where(o < -knee / 2, 0, np.where(o > knee / 2, o, (o + knee / 2) ** 2 / (2 * knee))) * (1 - 1 / ratio)
    r = uniform_filter1d(maximum_filter1d(r, int(.006 * SR)), int(.012 * SR), mode="nearest"); return x * 10 ** (-r / 20)


def _deess(x):
    s = sosfiltfilt(butter(2, [5200, 10500], "band", fs=SR, output="sos"), x); r = _db(_rms(s, 6)) - _db(_rms(x, 40))
    cut = uniform_filter1d(np.clip((r + 5) * .6, 0, 6), int(.006 * SR), mode="nearest"); return x - s * (1 - 10 ** (-cut / 20))


def _limit(x, top):
    n = int(.004 * SR); g = np.minimum(1, top / np.maximum(maximum_filter1d(np.abs(x), n * 2 + 1), 1e-9))
    return x * uniform_filter1d(minimum_filter1d(g, n * 2 + 1), n * 2 + 1, mode="nearest")


def enhance(a, level=LEVEL):
    a0 = np.asarray(denoise(a), np.float64); x = _gate(_level(_tone(a0))); e, sp = _speech(x)
    if sp.sum() < 20: return np.asarray(a, np.float32)
    x = x * 10 ** ((-20 - 10 * np.log10(np.mean(10 ** (e[sp] / 10)))) / 20)
    x = _deess(_comp(x, -24, 2.6)); x = _level(x); x = _comp(x, -20, 2, 8); m = np.repeat(sp, 480); v = x[:len(m)][m]
    x = x * 10 ** (level / 20) / np.sqrt(np.mean(v ** 2)); x = _limit(x, 10 ** (-1.8 / 20))
    return x.astype(np.float32) if np.all(np.isfinite(x)) else np.asarray(a, np.float32)
