"""New music for every video (from tk016 on, and tk014). Original, made by code on this PC - no copyright problems.

Why: the older sets (music_synth / music_pro) had three tunes in rotation and the same first track under all of them, so
every video sounded alike. Here each episode gets its OWN music: own style (instruments, scale, rhythm), key, tempo and
melodies, composed from the episode number. The same episode always gets the same music again.

Style: "music": "andalus" | "frontier" | "persia" | "empire" | "steppe" | "arabia" in the episode file; without it the
style rotates, so two videos in a row never have the same one.
Files (made only when missing):  music\\s016_bed_calm / bed_tense / bed_epic / hit / riser / fill_* / stinger .wav
"""
import wave
from pathlib import Path

import numpy as np
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

SR = 48000
VERSION = 1
HIJAZ = [0, 1, 4, 5, 7, 8, 10]; KURD = [0, 1, 3, 5, 7, 8, 10]; MINOR = [0, 2, 3, 5, 7, 8, 10]
HARM = [0, 2, 3, 5, 7, 8, 11]; DORIAN = [0, 2, 3, 5, 7, 9, 10]; PENTA = [0, 3, 5, 7, 10]; SHUR = [0, 1.5, 3, 5, 7, 8, 10]
# slots = eighth notes in a bar; drums: (slot, D = deep / T = edge / J = jingle, strength); chords in semitones from the key note
STYLES = {
    "andalus": dict(scale=HIJAZ, scale2=KURD, slots=6, slot=0.335, lead="oud", second="guitar", wind="ney", roots=(50, 52, 53),
                    prog=[[5, 8, 12], [3, 7, 10], [1, 5, 8], [0, 4, 7]],
                    calm=[(0, "D", .8), (2, "T", .35), (3, "D", .45), (5, "T", .4)], epic=[(0, "D", 1), (1, "T", .4), (2, "T", .6), (3, "D", .8), (4, "T", .5), (5, "T", .7)]),
    "frontier": dict(scale=KURD, scale2=DORIAN, slots=7, slot=0.27, lead="rubab", second="rubab", wind="bow", roots=(49, 50, 51),
                     prog=[[0, 7, 12], [0, 7, 15], [-2, 5, 10], [0, 7, 12]],
                     calm=[(0, "D", .8), (3, "T", .45), (5, "T", .4)], epic=[(0, "D", 1), (2, "T", .4), (3, "D", .7), (4, "T", .5), (5, "D", .7), (6, "T", .6)]),
    "persia": dict(scale=SHUR, scale2=MINOR, slots=6, slot=0.30, lead="santur", second="oud", wind="bow", roots=(50, 52, 54),
                   prog=[[0, 7, 12], [-2, 5, 10], [3, 7, 10], [0, 7, 12]],
                   calm=[(0, "D", .75), (2, "J", .3), (3, "T", .4), (5, "J", .3)], epic=[(0, "D", 1), (1, "T", .5), (2, "T", .5), (3, "D", .8), (4, "T", .6), (5, "J", .6)]),
    "empire": dict(scale=HARM, scale2=MINOR, slots=8, slot=0.29, lead="guitar", second="santur", wind="bow", roots=(48, 50, 51),
                   prog=[[0, 3, 7], [-4, 0, 3], [3, 7, 10], [-1, 2, 7]],
                   calm=[(0, "D", .75), (4, "T", .35), (6, "D", .3)], epic=[(0, "D", 1), (2, "D", .5), (3, "D", .6), (4, "T", .8), (6, "D", .7), (7, "T", .5)]),
    "steppe": dict(scale=PENTA, scale2=MINOR, slots=8, slot=0.25, lead="rubab", second="guitar", wind="bow", roots=(47, 48, 50),
                   prog=[[0, 7, 12], [3, 7, 10], [-2, 5, 10], [0, 7, 12]],
                   calm=[(0, "D", .75), (3, "T", .3), (4, "D", .45), (7, "T", .3)], epic=[(0, "D", 1), (1, "T", .45), (2, "T", .6), (4, "D", .85), (5, "T", .45), (6, "T", .6)]),
    "arabia": dict(scale=HIJAZ, scale2=HARM, slots=8, slot=0.265, lead="oud", second="santur", wind="ney", roots=(49, 50, 52),
                   prog=[[0, 7, 12], [1, 5, 8], [-2, 5, 10], [0, 7, 12]],
                   calm=[(0, "D", .75), (1, "T", .3), (3, "T", .35), (4, "D", .5), (6, "T", .4)], epic=[(0, "D", 1), (1, "T", .6), (3, "T", .7), (4, "D", .9), (6, "T", .7), (7, "J", .5)]),
}
ORDER = ["andalus", "persia", "frontier", "empire", "arabia", "steppe"]


def _hz(m): return 440.0 * 2 ** ((m - 69) / 12)
def _norm(x, p=1.0): return x / (np.max(np.abs(x)) + 1e-9) * p
def _bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, min(hi, SR * .47)], "band", fs=SR, output="sos"), x)


# ------------------------------------------------------------------ instruments
def string(f, dur, rng, bright=.5, t60=3.0, pick=.13):
    """Plucked string, exactly in tune (fractional delay), with pick position and natural damping of the high partials."""
    n = int(dur * SR); per = SR / f; b = .5 - .42 * bright
    L = int(per - b); fr = per - b - L; g = 10 ** (-3 * per / (SR * t60))
    a = np.zeros(L + 3); a[0] = 1; a[L:L + 3] -= g * np.convolve([1 - fr, fr], [1 - b, b])
    e = rng.uniform(-1, 1, L); e = lfilter([.25 + .7 * bright], [1, -(.75 - .7 * bright)], e)
    e = e - np.roll(e, max(1, int(pick * L))); e -= e.mean()
    x = np.zeros(n); x[:min(L, n)] = e[:n]
    y = lfilter([1.0], a, x); fade = min(int(.05 * SR), n); y[-fade:] *= np.linspace(1, 0, fade)
    return _norm(y)


PLUCK = {   # brightness, ring time, pick position, strings per note
    "oud": (.42, 1.7, .10, 2), "guitar": (.55, 2.6, .17, 1), "rubab": (.62, 1.5, .08, 1), "santur": (.88, 3.2, .06, 2)}
BODY = {"oud": [(105, .09, .5), (205, .07, .9), (330, .05, .6), (520, .035, .5), (900, .02, .35)],
        "guitar": [(100, .10, .5), (200, .08, .7), (390, .05, .5), (700, .03, .3)],
        "rubab": [(180, .06, .5), (350, .05, .9), (620, .04, .7), (1100, .02, .5)], "santur": [(240, .06, .3), (800, .03, .3), (1900, .02, .3)]}


def pluck(kind, m, dur, rng):
    br, t60, pick, k = PLUCK[kind]; f = _hz(m)
    y = sum(string(f * (1 + .0011 * (j * 2 - k + 1)), dur, rng, br, t60 * (1.1 - .25 * (m - 50) / 24), pick) for j in range(k))
    t = np.arange(len(y)) / SR
    y = sosfilt(butter(1, 6500, "low", fs=SR, output="sos"), _norm(y) + .10 * rng.standard_normal(len(y)) * np.exp(-t * 500))
    y[:40] *= np.linspace(0, 1, 40); return _norm(y)                              # finger, not a click


def ney(m, dur, rng):
    """End-blown flute: breath, a small slide into the note, vibrato that grows."""
    n = int((dur + .12) * SR); t = np.arange(n) / SR; f = _hz(m)
    cents = -70 * np.exp(-t / .045) + 14 * np.clip((t - .3) / .5, 0, 1) * np.sin(2 * np.pi * (4.9 + rng.uniform(-.3, .3)) * t)
    ph = 2 * np.pi * np.cumsum(f * 2 ** (cents / 1200)) / SR
    y = sum(a * np.sin(h * ph + rng.uniform(0, 6)) for h, a in ((1, 1), (2, .30), (3, .24), (4, .07), (5, .05)))
    br = _bp(rng.standard_normal(n), f * .9, f * 5) * .55 + _bp(rng.standard_normal(n), 2500, 7000) * .12
    env = np.clip(t / .09, 0, 1) * np.clip((dur + .12 - t) / .16, 0, 1) * (.8 + .2 * np.sin(np.pi * t / t[-1]))
    return _norm((y + br * (.35 + .9 * np.exp(-t / .06))) * env)


def bow(m, dur, rng, voices=4, dark=2600, att=.35, solo=False):
    """Bowed strings (stereo): several players, each a little different."""
    n = int((dur + .5) * SR); t = np.arange(n) / SR; f = _hz(m); N = 4096; ph = np.arange(N) / N
    H = np.arange(1, max(2, int(min(40, 9000 / f))) + 1)
    amp = 1 / H * np.exp(-H * f / dark) * (1 + .5 * np.exp(-((H * f - 550) / 220) ** 2) + .35 * np.exp(-((H * f - 1500) / 500) ** 2))
    tab = (amp[:, None] * np.sin(2 * np.pi * H[:, None] * ph)).sum(0); tab = _norm(tab)
    out = np.zeros((n, 2)); att = min(att, dur * .4)
    for v in range(voices):
        det = rng.uniform(-6, 6) if voices > 1 else 0
        vib = (9 if solo else 5) * np.clip((t - .25) / .5, 0, 1) * np.sin(2 * np.pi * rng.uniform(4.6, 5.8) * t + rng.uniform(0, 6))
        slide = -90 * np.exp(-t / .05) if solo else 0
        p = np.cumsum(f * 2 ** ((det + vib + slide) / 1200)) / SR + rng.random()
        y = tab[((p % 1) * N).astype(np.int32) % N]
        pan = rng.uniform(.2, .8) if voices > 1 else .5
        out[:, 0] += y * np.cos(pan * np.pi / 2); out[:, 1] += y * np.sin(pan * np.pi / 2)
    env = np.clip(t / att, 0, 1) ** 1.3 * np.clip((dur + .5 - t) / .5, 0, 1)
    return _norm(out * env[:, None])


def drum(kind, rng, big=False):
    """Skin drum from its real vibration modes + the slap of the hand. big = war drum."""
    if kind == "J":                                              # jingles
        t = np.arange(int(.22 * SR)) / SR
        y = _bp(rng.standard_normal(t.size), 5200, 13000) * (np.exp(-t * 28) + .5 * np.exp(-((t - .035) / .012) ** 2))
        return _norm(y, .5)
    f0, dec, dur = (62, 3.6, 1.6) if big else ((92, 6.5, .9) if kind == "D" else (235, 17, .35))
    t = np.arange(int(dur * SR)) / SR; drop = 1 + (.55 if kind == "D" else .15) * np.exp(-t * 38)
    ph = 2 * np.pi * np.cumsum(f0 * drop) / SR; y = np.zeros(t.size)
    for r, a, k in ((1, 1, 1), (1.59, .6, 1.5), (2.14, .45, 1.9), (2.65, .3, 2.4), (3.16, .22, 3), (4.06, .14, 3.8)):
        y += a * np.sin(r * ph + rng.uniform(0, .6)) * np.exp(-t * dec * k)
    sl = _bp(rng.standard_normal(t.size), 350 if kind == "D" else 900, 3800 if kind == "D" else 8500) * np.exp(-t * (60 if kind == "D" else 90))
    y = np.tanh(1.5 * (_norm(y) + sl * (.35 if kind == "D" else .6))); y[:60] *= np.linspace(0, 1, 60)
    return _norm(y)


# ------------------------------------------------------------------ mixing desk
class Desk:
    """Looping stereo tape: notes that ring over the end continue at the beginning, so the loop has no seam."""
    def __init__(self, n, seed): self.n = n; self.st = {}; self.rng = np.random.default_rng(seed); self.cache = {}

    def add(self, stem, sig, pos, gain=1.0, pan=.5):
        b = self.st.setdefault(stem, np.zeros((self.n, 2), np.float32))
        if sig.ndim == 1: sig = np.stack([sig * np.cos(pan * np.pi / 2), sig * np.sin(pan * np.pi / 2)], 1) * 1.2
        p = int(pos) % self.n; sig = sig[:self.n]; k = min(len(sig), self.n - p)
        b[p:p + k] += (sig[:k] * gain).astype(np.float32)
        if k < len(sig): b[:len(sig) - k] += (sig[k:] * gain).astype(np.float32)

    def note(self, key, make, variants=3):
        """Same note again = one of 3 slightly different takes (sounds played, not copied)."""
        k = key + (int(self.rng.integers(variants)),)
        if k not in self.cache: self.cache[k] = make().astype(np.float32)
        return self.cache[k]


def _circ(x, ir):
    n = len(x); m = min(len(ir), n); h = np.zeros(n); h[:m] = ir[:m]
    return np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(h), n)


def room(sec, seed, dark=3500):
    rng = np.random.default_rng(seed); n = int(sec * SR); t = np.arange(n) / SR
    lo = sosfilt(butter(1, dark, "low", fs=SR, output="sos"), rng.standard_normal(n)) * np.exp(-6.9 * t / sec)
    hi = rng.standard_normal(n) * np.exp(-6.9 * t / (sec * .4)) * .35
    y = lo + hi; y[:int(.018 * SR)] *= np.linspace(0, 1, int(.018 * SR))
    for _ in range(9): y[int(rng.uniform(.008, .06) * SR)] += rng.choice([-1, 1]) * 2.5
    return y / np.sqrt((y ** 2).sum())


def body(x, kind, scale_hz=None):
    n = int(.35 * SR); t = np.arange(n) / SR
    ir = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / d) * f / 9000 for f, d, a in BODY[kind])
    y = np.stack([x[:, c] + _circ(x[:, c], ir) for c in (0, 1)], 1)
    if scale_hz is not None:                                        # rubab / santur: sympathetic strings ring along
        t = np.arange(int(2.2 * SR)) / SR
        for c in (0, 1):
            ir = sum(np.sin(2 * np.pi * f * t + i * (1 + c)) * np.exp(-t * 2.4) for i, f in enumerate(scale_hz)) / 9000
            y[:, c] += _circ(x[:, c], ir) * .5
    return y


# ------------------------------------------------------------------ composing
class Song:
    def __init__(self, ep, style):
        self.n = int("".join(c for c in str(ep) if c.isdigit()) or 1); self.cfg = STYLES[style]; self.style = style
        r = np.random.default_rng(7919 * self.n + 13)
        self.key = int(r.choice(self.cfg["roots"])); self.slot = self.cfg["slot"] * r.uniform(.95, 1.06); self.S = self.cfg["slots"]
        self.motifs = [self._motif(r) for _ in range(4)]
        self.arp = [int(x) for x in r.permutation([0, 1, 2, 1, 2, 3, 2, 1])[:self.S]]; self.arp[0] = 0
        self.r = r

    def _motif(self, r):
        """A singable two-bar phrase: mostly steps, one leap, long last note; then its answer that comes home."""
        S = self.S; durs = []; left = 2 * S - r.integers(2, 4)
        while left > 0:
            d = int(min(left, r.choice([1, 1, 2, 2, 3]))); durs.append(d); left -= d
        durs.append(2 * S - sum(durs)); deg = int(r.choice([2, 4, 4])); q = []; leap = r.integers(1, max(2, len(durs) - 1))
        for i in range(len(durs)):
            q.append(deg); deg = int(np.clip(deg + (r.choice([-3, 3]) if i == leap else r.choice([-1, -1, 1, 1, 0])), 0, 8))
        a = q[:-1] + [int(r.choice([1, 4]))]
        b = [max(0, x - int(r.integers(0, 2))) for x in q[:-1]] + [0]
        return [(d, x) for d, x in zip(durs, a)], [(d, x) for d, x in zip(durs, b)]

    def deg(self, d, scale): return scale[d % len(scale)] + 12 * (d // len(scale))

    def fit(self, iv, slot_pos, long):
        """Tune note that would rub against the chord under it moves to the chord note (as oud / guitar players do)."""
        C = {c % 12 for c in self.chord(int(slot_pos // self.S))}; pc = iv % 12
        if pc in C: return iv
        for d in (-1, 1):
            q = (pc + d) % 12
            if q in C and (long or {pc, q} in ({3, 4}, {10, 11})): return iv + d
        return iv

    def melody(self, desk, bar0, motif, inst, octave, gain, scale, bars=8, ans=True, free=False):
        """Phrase - answer - phrase (moved up) - answer, with rests between so the voice has space."""
        for k in range(bars // 4):
            for h, shift in ((0, 0), (1, 0)):
                line = self.motifs[motif][h if ans else 0]; pos = (bar0 + k * 4 + h * 2) * self.S
                up = 2 if (k % 2 == 1 and h == 0) else 0
                for d, x in line:
                    m = self.key + (self.deg(x + up, scale) if free else self.fit(self.deg(x + up, scale), pos, d >= 2)) + octave; T = d * self.slot; at = (pos + desk.rng.uniform(-.03, .03)) * self.slot * SR
                    if inst in PLUCK:
                        ln = 2.4 if T > .5 else 1.5
                        if d >= 2 and desk.rng.random() < .35:                       # grace note from the scale step above
                            g = self.key + self.deg(x + up + 1, scale) + octave
                            desk.add(inst, desk.note((inst, g, .5), lambda: pluck(inst, g, .5, desk.rng)), at - .07 * SR, gain * .5, .42)
                        desk.add(inst, desk.note((inst, m, ln), lambda: pluck(inst, m, ln, desk.rng)), at, gain * desk.rng.uniform(.85, 1.05), .42)
                        if d >= 4:                                                  # long note: soft tremolo, as on oud / rubab
                            for j in range(2, d * 2):
                                desk.add(inst, desk.note((inst, m, .9), lambda: pluck(inst, m, .9, desk.rng)), at + j * self.slot / 2 * SR, gain * (.28 + .02 * j), .42)
                    elif inst == "ney":
                        desk.add("wind", ney(m, T * .96, desk.rng), at, gain, .6)
                    else:
                        desk.add("wind", bow(m, T * .96, desk.rng, 1, 3200, .09, True), at, gain)
                    pos += d

    def chord(self, bar): return self.cfg["prog"][(bar // 2) % 4]

    def pad(self, desk, bar0, bars, gain, octave=0, dark=2000):
        L = 2 * self.S * self.slot
        for b in range(bar0, bar0 + bars, 2):
            for j, s in enumerate(self.chord(b)):
                desk.add("strings", desk.note(("pad", s, octave, dark), lambda: bow(self.key + s + octave, L * 1.05, desk.rng, 4, dark, 1.1), 1), (b * self.S * self.slot - .35) * SR, gain * (1 - .15 * j))

    def bass(self, desk, bar0, bars, gain):
        for b in range(bar0, bar0 + bars, 2):
            m = self.key + self.chord(b)[0] - 12
            desk.add("strings", desk.note(("bass", m), lambda: bow(m, 2 * self.S * self.slot, desk.rng, 2, 900, .5), 1), (b * self.S * self.slot - .15) * SR, gain)

    def drone(self, desk, bar0, bars, gain):
        for b in range(bar0, bar0 + bars, 4):
            for s, g in ((-12, 1), (-5, .5), (0, .45)):
                desk.add("strings", desk.note(("dr", s), lambda: bow(self.key + s, 4 * self.S * self.slot + .4, desk.rng, 3, 1100, 1.4), 1), (b * self.S * self.slot - .4) * SR, gain * g)

    def arps(self, desk, bar0, bars, gain, inst):
        for b in range(bar0, bar0 + bars):
            c = self.chord(b); tones = [c[0], c[1], c[2], c[0] + 12]
            for i, k in enumerate(self.arp):
                m = self.key + tones[k]; v = (.95 if i == 0 else .62) * desk.rng.uniform(.85, 1.1)
                desk.add(inst + "2", desk.note((inst, m, 2.0), lambda: pluck(inst, m, 2.0, desk.rng)), ((b * self.S + i) * self.slot + desk.rng.uniform(-.008, .008)) * SR, gain * v, .68 if i % 2 else .3)

    def drums(self, desk, bar0, bars, gain, pattern, big=False, fill=True):
        for b in range(bar0, bar0 + bars):
            pat = list(pattern)
            if fill and (b - bar0) % 8 == 7: pat += [(self.S - 2 + .5 * i, "T", .4 + .12 * i) for i in range(4)]
            for s, k, v in pat:
                desk.add("drums", desk.note(("dr", k, big and k == "D"), lambda: drum(k, desk.rng, big and k == "D"), 4), ((b * self.S + s) * self.slot + desk.rng.uniform(-.006, .006)) * SR,
                         gain * v * desk.rng.uniform(.88, 1.08), {"D": .5, "T": .62, "J": .35}[k])

    def finish(self, desk, levels, db, wet, sec):
        hz = [_hz(self.key + 12 * o + s) for o in (0, 1) for s in self.cfg["scale"]]; n = desk.n; dry = np.zeros((n, 2)); send = np.zeros((n, 2))
        for name, x in desk.st.items():
            x = x.astype(np.float64); kind = name.rstrip("2")
            if kind in BODY: x = body(x, kind, hz if kind in ("rubab", "santur") else None)
            act = np.abs(x).max(1); r = np.sqrt(np.mean(x[act > act.max() * .02] ** 2)) + 1e-9          # level of the instrument where it plays
            x = x * 10 ** (levels.get(kind, -20) / 20) / r
            dry += x; send += x * {"drums": .45, "strings": .8, "wind": 1.3}.get(kind, .9)
        out = np.stack([dry[:, c] + wet * _circ(send[:, c], room(sec, 50 + c)) for c in (0, 1)], 1)
        X = np.fft.rfft(out, axis=0); f = np.fft.rfftfreq(n, 1 / SR)
        eq = np.clip((f - 38) / 30, 0, 1) * (1 - .25 * np.exp(-((f - 320) / 160) ** 2)); out = np.fft.irfft(X * eq[:, None], n, axis=0)
        hop = SR // 20; e = np.sqrt((out[:n // hop * hop] ** 2).reshape(-1, hop, 2).mean((1, 2))) + 1e-6                 # gentle glue compression
        k = np.ones(20) / 20; e = np.convolve(np.concatenate([e[-20:], e, e[:20]]), k, "same")[20:-20]; ref = np.sqrt(np.mean(e ** 2))
        g = np.clip((ref / e) ** .4, .6, 1.7); out *= np.interp(np.arange(n), (np.arange(len(g)) + .5) * hop, g)[:, None]
        out *= 10 ** (db / 20) / np.sqrt(np.mean(out ** 2)); return (np.tanh(out * .9) / .9).astype(np.float32)

    def bed(self, mood):
        c = self.cfg; A, B = c["scale"], c["scale2"]; n8 = {"calm": 12, "tense": 6, "epic": 6}[mood]; bars = 8 * n8
        slot0 = self.slot
        if mood == "tense": self.slot *= .86
        if mood == "epic": self.slot *= .80
        d = Desk(int(bars * self.S * self.slot * SR), 1000 * self.n + len(mood)); L, W, P2 = c["lead"], c["wind"], c["second"]
        if mood == "calm":
            for i in range(n8):
                b = i * 8; k = i % 6; m = 0 if i < 6 else 2; sc = A if i < 6 else B
                if k == 0: self.drone(d, b, 8, .9); self.melody(d, b, m, L, 0, 1, sc, free=True)                               # alone, free
                if k == 1: self.pad(d, b, 8, .7); self.arps(d, b, 8, .8, P2); self.drums(d, b + 4, 4, .5, c["calm"])
                if k == 2: self.pad(d, b, 8, .7); self.arps(d, b, 8, .7, P2); self.melody(d, b, m + 1, W, 12, .9, sc); self.drums(d, b, 8, .6, c["calm"])
                if k == 3: self.bass(d, b, 8, .8); self.melody(d, b, m, L, 12, 1, sc); self.drums(d, b, 8, .75, c["calm"]); self.arps(d, b, 8, .45, P2)
                if k == 4: self.pad(d, b, 8, 1.0); self.bass(d, b, 8, .7); self.melody(d, b, m, W, 12, .8, sc, 4); self.drums(d, b, 6, .6, c["calm"])
                if k == 5: self.drone(d, b, 8, 1.0); self.melody(d, b, m + 1, L, 0, .9, sc, 8, free=True)
            out = self.finish(d, {"strings": -22, "wind": -20, "drums": -21, "oud": -18, "guitar": -20, "rubab": -18, "santur": -20}, -18.5, .42, 2.6)
        elif mood == "tense":
            for i in range(n8):
                b = i * 8; k = i % 3
                for bar in range(b, b + 8):                                                                      # restless low strings
                    for s in range(self.S):
                        m = self.key - 12 + (A[1] if (s == self.S - 1 and bar % 2) else 0)
                        d.add("chug", d.note(("chug", m), lambda: bow(m, .13, d.rng, 3, 1900, .012)), (bar * self.S + s) * self.slot * SR, .95 if s in (0, self.S // 2) else .5)
                    d.add("drums", d.note(("dr", "D", True), lambda: drum("D", d.rng, True), 4), bar * self.S * self.slot * SR, .9)
                    d.add("drums", d.note(("dr", "D", True), lambda: drum("D", d.rng, True), 4), (bar * self.S + 1) * self.slot * SR, .45)      # heartbeat
                self.drone(d, b, 8, .6)
                if k >= 1:
                    self.drums(d, b, 8, .6, c["epic"], fill=k == 2)
                    for j, s in enumerate((0, A[1], A[2], A[1])):                                                # slow rising strings
                        for o in (0, 12): d.add("strings", bow(self.key + s + o, 2 * self.S * self.slot, d.rng, 4, 2400, 1.2), (b + 2 * j) * self.S * self.slot * SR, .75)
                if k == 2: self.melody(d, b, 1 if i < 3 else 3, L, 0, .9, A, free=True)
                if k == 0 and i: self.melody(d, b, 3, W, 12, .6, A, 4, free=True)
            out = self.finish(d, {"strings": -22, "wind": -22, "drums": -18, "chug": -20, "oud": -19, "guitar": -20, "rubab": -19, "santur": -21}, -18, .32, 2.0)
        else:
            for i in range(n8):
                b = i * 8; k = i % 3
                self.drums(d, b, 8, 1, c["epic"], True); self.bass(d, b, 8, 1); self.pad(d, b, 8, .8, 0, 2600)
                if k == 0: self.arps(d, b, 8, .8, P2)
                if k >= 1:                                                                                      # the whole string section sings the tune
                    pos = b * self.S; mo = self.motifs[0 if i < 3 else 2]
                    for line in (mo[0], mo[1], mo[0], mo[1]):
                        for dd, x in line:
                            for o in (0, 12): d.add("strings", bow(self.key + self.fit(self.deg(x, A), pos, dd >= 2) + o, dd * self.slot * .97, d.rng, 5, 3400, .08), pos * self.slot * SR, 1.1 if o else .8)
                            pos += dd
                if k == 2: self.melody(d, b, 0 if i < 3 else 2, L, 12, .9, A)
            out = self.finish(d, {"strings": -19, "wind": -20, "drums": -17, "oud": -20, "guitar": -21, "rubab": -20, "santur": -21}, -17, .34, 2.4)
        self.slot = slot0; return out

    # -------------------------------------------------------------- transitions
    def _oneshot(self, parts, sec, wet=.35, peak=.9):
        x = np.zeros((int(sec * SR), 2))
        for sig, t, g, pan in parts:
            if sig.ndim == 1: sig = np.stack([sig * np.cos(pan * np.pi / 2), sig * np.sin(pan * np.pi / 2)], 1) * 1.2
            p = int(t * SR); k = min(len(sig), len(x) - p)
            if k > 0: x[p:p + k] += sig[:k] * g
        y = np.stack([x[:, c] + wet * fftconvolve(x[:, c], room(2.0, 60 + c))[:len(x)] for c in (0, 1)], 1)
        f = int(.45 * SR); y[-f:] *= np.linspace(1, 0, f)[:, None]; return _norm(np.tanh(_norm(y) * 1.25), peak).astype(np.float32)

    def shots(self):
        r = np.random.default_rng(31 * self.n + 5); L = self.cfg["lead"]; A = self.cfg["scale"]; K = lambda d, o=0: self.key + self.deg(d, A) + o
        P = lambda m, t, g=.8, pan=.45, ln=1.8: (pluck(L, m, ln, r), t, g, pan); D = lambda t, g, k="D", big=False: (drum(k, r, big), t, g, .5)
        run = [int(x) for x in np.cumsum(np.concatenate([[int(r.integers(0, 3))], r.choice([1, 1, 2, -1], 4)]))]; run = [max(0, x) for x in run]; q = self.slot * .5
        out = {"hit": self._oneshot([D(0, 1, "D", True), D(.012, .8), D(0, .5, "T"), (bow(self.key - 12, 1.2, r, 5, 1800, .02), 0, .6, .5), P(self.key, 0, .7), P(self.key + 7, .02, .5)], 3.2, .6, .95),
               "fill_a": self._oneshot([P(K(x), i * q, .8 - .05 * i) for i, x in enumerate(run)] + [P(self.key + 12, 5 * q, .8), D(0, .7), D(5 * q, .8), D(3 * q, .4, "T")], 2.9),
               "fill_b": self._oneshot([P(K(x), i * q, .75) for i, x in enumerate(run[::-1])] + [P(self.key, 5 * q, .9), D(5 * q, .85), D(2 * q, .45, "T"), D(4 * q, .5, "T")], 2.9),
               "fill_c": self._oneshot([(bow(K(4, 12) if self.cfg["wind"] == "bow" else K(4), 1.3, r, 3, 2600, .3), 0, .5, .5), P(K(4), 0, .8), P(K(2), 2 * q, .7), P(K(0), 4 * q, .85), D(0, .6), D(4 * q, .7)], 2.9),
               "fill_tense": self._oneshot([D(0, 1, "D", True), D(q, .5), D(3 * q, .8, "D", True), D(4 * q, .5, "T"), (bow(self.key - 12, .9, r, 4, 1700, .05), 0, .7, .5), (bow(self.key - 12 + A[1], .9, r, 4, 1700, .3), 3 * q, .5, .5)], 2.7),
               "fill_epic": self._oneshot([D(0, 1, "D", True), D(2 * q, .7), D(3 * q, .7), D(4 * q, 1, "D", True), P(self.key, 0, .8), P(self.key + 7, .03, .7), P(self.key + 12, .06, .7), (bow(self.key, 1.4, r, 5, 3000, .05), 0, .7, .5)], 3.0),
               "stinger": self._oneshot([P(K(4), 0, .7), P(self.key + 12, .13, .9), D(.13, .5), D(0, .4, "T")], 1.9)}
        sec = 1.4; n = int(sec * SR); t = np.arange(n) / SR; parts = []; pos = 0; gap = .2; i = 0                       # riser ends exactly where the hit begins
        while pos < sec - .05: parts.append(D(pos, .25 + .75 * (pos / sec) ** 1.5, "D" if i % 2 == 0 else "T")); gap = max(.05, gap * .9); pos += gap; i += 1
        sw = bow(self.key, sec, r, 5, 3500, 1.3)[:n] * ((t / sec) ** 2)[:, None]; x = np.zeros((n, 2))
        for s, p, g, _ in parts: k = min(len(s), n - int(p * SR)); x[int(p * SR):int(p * SR) + k] += s[:k, None] * g * .7
        nz = _bp(r.standard_normal(n), 900, 9000) * (t / sec) ** 2.5 * .5; out["riser"] = _norm(np.tanh(x + sw + nz[:, None]), .8).astype(np.float32); return out


# ------------------------------------------------------------------ files
def _write(path, a):
    tmp = Path(str(path) + ".part")
    with wave.open(str(tmp), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(a, -1, 1) * 32767).astype("<i2").tobytes())
    tmp.replace(path)


def style_for(ep, data=None):
    s = (data or {}).get("music")
    return s if s in STYLES else ORDER[int("".join(c for c in str(ep) if c.isdigit()) or 0) % len(ORDER)]


def ensure(folder, ep, data=None, log=print):
    """Compose this episode's music when it is not there yet. Returns the file-name prefix."""
    folder = Path(folder); folder.mkdir(parents=True, exist_ok=True); num = "".join(c for c in str(ep) if c.isdigit()); style = style_for(ep, data)
    pre = f"s{num}_{style}{VERSION}_"; names = ["bed_calm", "bed_tense", "bed_epic", "hit", "riser", "fill_a", "fill_b", "fill_c", "fill_tense", "fill_epic", "stinger"]
    if all((folder / f"{pre}{n}.wav").exists() for n in names): return pre
    for f in folder.glob("s[0-9][0-9][0-9]_*.wav"):
        if not f.name.startswith(pre): f.unlink()                      # music of another video (it can always be made again)
    song = Song(ep, style); log(f"  composing new music for {ep}: {style} (once, about 2-3 minutes) ...")
    for n, a in song.shots().items(): _write(folder / f"{pre}{n}.wav", a)
    for m in ("calm", "tense", "epic"): log(f"    {m} ...", flush=True); _write(folder / f"{pre}bed_{m}.wav", song.bed(m))
    return pre
