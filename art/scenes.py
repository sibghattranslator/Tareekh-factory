"""All animated history scenes.   python scenes.py list | still NAME sec out.jpg | make NAME ...   -> ..\\clips\\NAME.mp4 (1920x1080, no sound)"""
import sys, math
from pathlib import Path
from engine import *
from engine import _glow

OUT = Path(__file__).resolve().parent.parent / "clips"
SC = {}
A = lambda seed=0: np.random.default_rng(seed)
BIG = (-1.6, -.2, 1.8, 2.5)


def scene(sec=10):
    def d(f): SC[f.__name__] = (sec, f); return f
    return d


def kits(kind, n=6, seed=1):
    r = A(seed); o = []
    for i in range(n):
        if kind == "muslim": o.append(dict(cloth=CLOTH[i % len(CLOTH)], hat=("turban", "helm", "turban")[i % 3], hatc=dk((214, 200, 168), r.uniform(.75, 1.05)), weapon=("spear", "spear", "sword", "spear", "bow", "spear")[i % 6], shield="round" if i % 6 != 4 else None, shieldc=[(128, 62, 40), (150, 116, 60), (74, 84, 80)][i % 3], armour=i % 3 == 1, cloak=None if i % 2 else dk(CLOTH[(i + 3) % 8], .8)))
        elif kind == "goth": o.append(dict(cloth=GOTH[i % len(GOTH)], hat="nasal" if i % 4 else "hood", weapon="spear" if i % 3 else "sword", shield="kite" if i % 2 else "round", shieldc=[(110, 38, 34), (60, 70, 92), (140, 116, 70)][i % 3], armour=i % 2 == 0, cloak=dk(GOTH[(i + 2) % 6], .8) if i % 3 == 0 else None))
        elif kind == "india": o.append(dict(cloth=[(206, 178, 130), (160, 70, 40), (190, 130, 60), (110, 60, 40)][i % 4], hat="turban", hatc=[(190, 70, 50), (214, 180, 110), (226, 216, 196)][i % 3], weapon=("spear", "bow", "sword")[i % 3], shield="round" if i % 3 != 1 else None, shieldc=(60, 48, 40)))
        elif kind == "folk": o.append(dict(cloth=CLOTH[(i * 3 + 1) % 8], hat=("turban", "hood", "bare", "turban")[i % 4], hatc=dk((200, 180, 140), r.uniform(.6, 1)), weapon="none", shield=None))
        elif kind == "british": o.append(dict(cloth=(150, 34, 34), hat="shako", beard=0, weapon="spear" if i % 2 else "none", shield=None))
    return o


_C = {}


def crowd(kind, px, n=6, seed=1, mode="man", phases=12, pose="walk", walk=1.0, gait="gallop"):
    key = (kind, int(px), n, seed, mode, phases, pose, walk, gait)
    if key not in _C:
        ks = kits(kind, n, seed); hc = [(96, 62, 40), (60, 42, 34), (150, 126, 100), (120, 80, 48), (44, 38, 38)]
        if mode == "man": f = lambda p, ph, k: man(p, ph, k, walk, pose)
        elif mode == "rider": f = lambda p, ph, k: rider(p, ph, dict(k, weapon="spear" if k["weapon"] == "bow" else k["weapon"], cloak=k.get("cloak") or dk(k["cloth"], .8)), hc[ks.index(k) % 5], gait, "raise" if k["weapon"] == "sword" else "ride")
        _C[key] = Crowd(f, ks, px, phases, BIG)
    return _C[key]


def rows(L, t, cr, y, n, x0, x1, speed, step=1.1, seed=0, flip=False, jy=6, wrap=None):
    """one line of moving figures between x0 and x1 (they leave on one side and come back on the other)"""
    r = A(seed); span = x1 - x0
    for i in sorted(range(n), key=lambda i: r.random()):
        q = A(seed * 1000 + i); x = x0 + (i + q.uniform(.15, .85)) / n * span; x = (x - x0 + (-speed if flip else speed) * t) % span + x0
        L.put(cr.get(i * 7 + seed, (t * step + q.random()) % 1), x, y + q.uniform(-jy, jy), flip)


def view(im, dx): dx = int(max(0, min(im.shape[1] - W, dx))); return im[:, dx:dx + W].copy()


_B = {}
def bg(name, f):
    if name not in _B: _B[name] = f()
    return _B[name]


def one(draw, px, key, box=BIG):
    if ("one", key) not in _B: _B[("one", key)] = raster(draw, px, box)
    return _B[("one", key)]


def rock(w=W + 160, x0=700, top=250, base=640):
    """the rock of Gibraltar seen from the sea"""
    X = [0, .10, .17, .24, .33, .44, .54, .63, .72, .84, 1.0]; Y = [0, .10, .42, .80, .97, .90, .80, .72, .50, .18, 0]; x = np.arange(w); y = np.interp((x - x0) / 1050, X, Y, 0, 0); y = cv2.GaussianBlur(y.astype(np.float32)[None], (0, 0), 7)[0]; return base - y * (base - top) + ridge(w, 0, 9, 7, 6, 14) * (y > .02)


# ================================================================== SEA
@scene(10)
def ships_burning(t):
    hor = 560
    def b():
        im = sky((10, 14, 34), (34, 28, 54), (120, 56, 40), None, clouds=.5, cloudc=(90, 48, 50), stars=.8, horizon=.52, seed=4); im = fill_below(im, rock(), (22, 20, 34), (14, 12, 22)); return im
    im = view(bg("sb", b), 20 + t * 5); smoke = Layer(); S = [(360, 70, 150), (800, 40, 118), (1200, 66, 146), (1640, 34, 112), (1010, 8, 78), (560, 10, 74), (1440, 6, 70)]
    for i, (x, d, px) in sorted(enumerate(S), key=lambda q: q[1][2]):
        y = hor + d + 4 * sin(t * 1.2 + i); L = Layer(); L.put(one(lambda p, i=i: ship(p, .5 + i, (130, 96, 70), 0, False, seed=i), px, ("bs", i), (-1.7, -.6, 1.8, 2.7)), x, y, i % 2 == 1); im = L.over(im, (.34, .22, .20), (60, 28, 24), .15, (-3 if i % 2 else 3, 2), (255, 140, 50), .9)
    for i, (x, d, px) in sorted(enumerate(S), key=lambda q: q[1][2]):
        y = hor + d + 4 * sin(t * 1.2 + i); s = -1 if i % 2 else 1; k = px / 150
        for j, (dx, dy, ww, hh, pw) in enumerate([(-.65, .30, 190, 270, 1.05), (-.15, .34, 230, 420, 1.2), (.40, .32, 210, 330, 1.1), (.85, .45, 140, 200, .95), (.20, 1.25, 250, 330, 1.05)]): im = fire(im, t + i * .7, x + s * dx * px, y - dy * px + 14, int(ww * k), int(hh * k), i * 7 + j, pw, .75)
    n = roll(noise(8, 1024, 1024, 4, 6), -t * 26, t * 46, W // 4, 130); m = np.clip((n - .42) * 2.4, 0, 1) * np.linspace(1, 0, 130)[:, None] ** 1.2; im[:520] = mixc(im[:520], cv2.resize(m.astype(np.float32), (W, 520)) * .7, (30, 18, 22))
    im = water(im, t, hor + 78, (10, 16, 34), .78, 960, (255, 150, 60), 1.15); _.sp.draw(im, t)
    # the beach and the soldiers who watch
    ys = 905 + ridge(W, 0, 16, 3, 4) + np.linspace(30, -10, W); im = fill_below(im, ys, (58, 38, 32), (18, 12, 14), .5, 3); L = Layer(); c = crowd("muslim", 250, 6, 3, walk=0., phases=1); r = A(5)
    for i in range(15): x = 40 + i * 132 + r.uniform(-30, 30); L.put(c.get(i, 0), x, 1000 + r.uniform(-16, 60), i % 5 == 0)
    im = L.over(im, (.20, .15, .16), rim=(2, 3), rimc=(255, 140, 56), rimk=1.0); g = .9 + .1 * sin(t * 11) * sin(t * 5.3); return vign(zoom(im, 1.02 + .006 * t), .5)


@scene(10)
def fleet(t):
    hor = 600
    def b(): return fill_below(sky((66, 110, 150), (196, 176, 150), (255, 206, 140), (1240, 470, 46), (255, 226, 170), clouds=.55, cloudc=(255, 226, 190), seed=11, horizon=.58), rock(x0=640, top=290, base=602), (120, 116, 128), (150, 138, 134), .25)
    im = view(bg("fl", b), 60 + t * 3); im = rays(im, 1190, 470, .22, t=t)
    for (y, px, n, sp, hz, sd) in ((hor + 6, 34, 11, 7, .5, 1), (hor + 26, 58, 8, 11, .34, 2)):
        L = Layer(); fr = [one(lambda p, i=i: ship(p, i * .8, [(226, 208, 170), (206, 150, 96), (214, 196, 158)][i % 3], 7, True, seed=i), px, ("fs", px, i), (-1.7, -.6, 1.8, 2.7)) for i in range(5)]
        for i in range(n): L.put(fr[i % 5], (i * (W + 300) / n + sd * 60 + t * sp * 1.6) % (W + 300) - 150, y + 3 * sin(t * 1.3 + i * 1.7))
        im = L.over(im, (.86, .78, .70), (222, 188, 152), hz, (-2, 1), (255, 224, 170), .5)
    im = water(im, t, hor + 32, (30, 74, 92), .62, 1200, (255, 226, 170))
    for j, (x, y, px, v) in enumerate(((420, 860, 190, 13), (1330, 800, 150, 10), (900, 1010, 250, 17))):
        f = one(lambda p, j=j, q=int(t * 6) % 12: ship(p, q * TAU / 12, [(222, 200, 158), (190, 96, 62), (228, 214, 180)][j], 10, True, seed=20 + j), px, ("fb", j, int(t * 6) % 12), (-1.7, -.6, 1.8, 2.7)); rot = 1.6 * sin(t * 1.1 + j * 2); img, ax, ay = f; M = cv2.getRotationMatrix2D((ax, ay), rot, 1); im2 = cv2.warpAffine(img, M, (img.shape[1], img.shape[0])); L = Layer(); X = x + t * v; Y = y + 7 * sin(t * 1.1 + j * 1.4); L.put((im2, ax, ay), X, Y); im = L.over(im, (.82, .74, .68), (150, 130, 120), .06, (-3, 2), (255, 220, 160), .8)
        w = int(px * 3.0); n = roll(noise(30, 512, 512, 14, 4), -t * 70, t * 12, w // 2, 30); m = np.clip((n - .42) * 3, 0, 1) * np.sin(np.linspace(0, pi, 30))[:, None] * np.sin(np.linspace(0, pi, w // 2))[None]; x0 = int(X - w / 2); y0 = int(Y - 12); l, r_ = max(0, x0), min(W, x0 + w // 2 * 2)
        if y0 + 60 < H and r_ > l: mm = cv2.resize(m.astype(np.float32), (w // 2 * 2, 60))[:, l - x0:r_ - x0]; im[y0:y0 + 60, l:r_] = mixc(im[y0:y0 + 60, l:r_], mm * .75, (238, 236, 226))
    return vign(im, .45)


# ================================================================== ARMIES
def dusk(seed=1, sun=(1420, 430, 58)): return sky((52, 60, 98), (206, 118, 76), (255, 196, 116), sun, (255, 222, 150), clouds=.6, cloudc=(255, 168, 110), seed=seed, horizon=.6)


@scene(10)
def army_march(t):
    def b(): im = dusk(2); im = fill_below(im, ridge(W + 160, 560, 90, 5), (150, 96, 88), (196, 128, 96)); return fill_below(im, ridge(W + 160, 625, 40, 9), (128, 80, 66), (150, 98, 70), .3)
    im = view(bg("am", b), 20 + t * 4); im = rays(im, 1390 - t * 4, 430, .3, t=t)
    for k, (y, px, n, sp, hz) in enumerate(((655, 62, 60, 14, .55), (688, 84, 46, 18, .42), (735, 118, 34, 25, .28), (800, 165, 24, 35, .14))):
        L = Layer(); c = crowd("muslim", px, 6, 1); rows(L, t, c, y, n, -120, W + 120, sp, 1.0, k + 1)
        if k: b_ = _.ban(px); [L.put(b_.get(i, (t + i * .3) % 1), (i * 610 + k * 210 + sp * t) % (W + 500) - 200, y - 6) for i in range(4)]
        im = L.over(im, (.80, .62, .54), (226, 150, 100), hz, (-2, 1), (255, 214, 140), .75); im = dust(im, t, y - int(px * .5), min(H, y + int(px * .35)), (232, 168, 112), .55, 50 + k * 20, 3 + k)
    im = fill_below(im, 838 + ridge(W, 0, 10, 8, 4), (104, 64, 48), (44, 26, 24), .55, 2); L = Layer(); c = crowd("muslim", 330, 6, 2, phases=20); rows(L, t, c, 1012, 9, -260, W + 260, 74, .95, 31, jy=22)
    im = L.over(im, (.52, .38, .36), rim=(-3, 2), rimc=(255, 200, 120), rimk=.95); im = dust(im, t, 880, 1080, (214, 144, 96), .42, 120, 9); return vign(im, .5)


@scene(10)
def cavalry(t):
    def b(): im = dusk(6, (560, 420, 64)); im = fill_below(im, ridge(W + 160, 590, 120, 15), (150, 92, 80), (200, 126, 90)); return fill_below(im, ridge(W + 160, 655, 26, 19), (150, 92, 62), (168, 106, 68), .3)
    im = view(bg("cv", b), 150 - t * 12); im = rays(im, 480, 420, .3, t=t)
    for k, (y, px, n, sp, hz) in enumerate(((680, 74, 26, 60, .45), (745, 122, 15, 95, .26))):
        L = Layer(); rows(L, t, crowd("muslim", px, 6, 1, "rider"), y, n, -260, W + 260, sp, 1.9, 40 + k); im = L.over(im, (.80, .60, .50), (226, 150, 100), hz, (2, 1), (255, 214, 140), .8); im = dust(im, t, y - int(px * .9), y + int(px * .4), (236, 176, 120), .8, 200, 5 + k)
    im = fill_below(im, 800 + ridge(W, 0, 12, 28, 4), (120, 74, 52), (50, 30, 26), .5, 5); L = Layer(); c = crowd("muslim", 270, 6, 1, "rider", 16)
    for i in range(6): x = (i * 440 + 150 * sin(i * 2.1) + (90 + 18 * sin(i)) * t) % 2700 - 380; L.put(c.get(i, (t * 2.0 + i * .31) % 1), x, 955 + (i * 53) % 90)
    im = L.over(im, (.56, .40, .36), rim=(3, 2), rimc=(255, 206, 126), rimk=1.0); im = dust(im, t, 800, 1080, (226, 160, 108), .72, 420, 8); return vign(im, .5)


@scene(10)
def battle(t):
    def b(): im = sky((60, 56, 74), (176, 112, 86), (238, 168, 108), (980, 400, 60), (255, 210, 140), clouds=.8, cloudc=(120, 80, 76), seed=21, horizon=.6); im = fill_below(im, ridge(W + 160, 585, 80, 25), (120, 80, 78), (180, 116, 90)); return fill_below(im, ridge(W + 160, 660, 20, 29), (128, 80, 60), (150, 94, 64), .3)
    im = view(bg("bt", b), 60 + 10 * sin(t * .3)); im = rays(im, 910, 400, .28, t=t)
    for k, (y, px, n, hz) in enumerate(((690, 80, 26, .42), (760, 128, 15, .24))):
        L = Layer()
        for side, kind in ((0, "muslim"), (1, "goth")):
            c = crowd(kind, px, 6, 1); r = A(60 + k * 2 + side)
            for i in range(n): x = r.uniform(-60, 930); q = r.random(); x = (x + 26 * t) % 990 - 40 if x < 700 else x + 14 * sin(t * 3 + q * 9); L.put(c.get(i, (t * 1.3 + q) % 1), x if not side else W - x, y + r.uniform(-10, 10), side == 1)
        im = L.over(im, (.72, .56, .50), (214, 142, 104), hz, (0, 2), (255, 206, 140), .7); im = dust(im, t, y - int(px * .9), y + int(px * .4), (224, 160, 116), .7, 60 + 30 * k, 12 + k)
    im = fill_below(im, 815 + ridge(W, 0, 10, 38, 4), (110, 68, 50), (44, 26, 24), .5, 7); L = Layer()
    for i in range(26):          # arrows in the air
        q = A(300 + i); u = (t * .42 + q.random()) % 1; s = 1 if i % 2 else -1; x = W / 2 - s * (900 - 1800 * u) + q.uniform(-200, 200); y = 520 - 420 * 4 * u * (1 - u) * q.uniform(.6, 1) + 160 * u; dy = -420 * 4 * (1 - 2 * u) + 160; a = math.atan2(dy, 1800 * s); cv2.line(im, (int(x), int(y)), (int(x - 46 * cos(a)), int(y - 46 * sin(a))), (30, 24, 26), 3, cv2.LINE_AA)
    cm, cg = crowd("muslim", 285, 6, 1, phases=12), crowd("goth", 285, 6, 1, phases=12); rm, rg = crowd("muslim", 250, 6, 1, "rider", 14), crowd("goth", 250, 6, 1, "rider", 14)
    for i in range(3): L.put(rm.get(i, (t * 1.7 + i * .3) % 1), -160 + i * 270 + 46 * t, 940 + i * 14); L.put(rg.get(i + 1, (t * 1.7 + i * .4) % 1), W + 160 - i * 280 - 46 * t, 946 + i * 12, True)
    im = L.over(im, (.50, .38, .36), (190, 120, 90), .08, (0, 3), (255, 206, 130), .85); L = Layer(); st = [one(lambda p, i=i, k=k: man(p, i / 14, k, .7, "strike" if (i % 14) < 7 else "raise"), 300, ("stk", i, j)) for j, k in enumerate((dict(cloth=CLOTH[2], hat="helm", armour=True, weapon="sword"), dict(cloth=GOTH[4], hat="nasal", armour=True, weapon="sword", shield="kite", shieldc=(110, 38, 34)), dict(cloth=CLOTH[0], weapon="sword"), dict(cloth=GOTH[0], hat="nasal", weapon="sword", shield="round"))) for i in range(14)]
    for d, x in enumerate((330, 830, 1330, 1730)): q = int((t * 1.2 + d * .37) * 14) % 14; w = 10 * sin(t * 4 + d); L.put(st[(d % 2) * 28 + q], x - 105 + w, 1030 + (d % 2) * 18); L.put(st[14 + (d % 2) * 28 + (q + 7) % 14], x + 125 + w, 1034 + (d % 2) * 18, True)
    im = L.over(im, (.44, .33, .33), rim=(0, 3), rimc=(255, 200, 124), rimk=.95); im = dust(im, t, 820, 1080, (206, 142, 100), .6, 90, 17); return vign(im, .55)


def paint(draw, unit, x, y, w=W + 160, h=H):
    """full-size sheet: draw(pen) in units of `unit` pixels, ground point at (x, y)"""
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(sf); c.translate(x, y); c.scale(unit, -unit); draw(Pen(c)); sf.flush(); return np.frombuffer(sf.get_data(), np.uint8).reshape(h, sf.get_stride() // 4, 4)[:, :w].copy()


def lay(im, sheet, light=(1, 1, 1), haze=(0, 0, 0), hz=0., rim=None, rimc=(255, 200, 130), rimk=.8): L = Layer(im.shape[1], im.shape[0]); L.a = sheet; L.y0, L.y1 = 0, im.shape[0]; return L.over(im, light, haze, hz, rim, rimc, rimk)


def stand(L, d, x, y, px, key, flip=False, box=BIG): L.put(one(d, px, (key, px), box), x, y, flip)


def live(L, d, x, y, px, key, t, n=16, per=2.0, flip=False, box=BIG): q = int((t / per % 1) * n) % n; L.put(one(lambda p: d(p, q / n), px, (key, px, q), box), x, y, flip)


NIGHT = dict(top=(8, 12, 32), mid=(22, 30, 62), low=(66, 70, 104))
MOON = (232, 236, 246)
KING = dict(cloth=(104, 34, 44), hat="crown", cloak=(120, 28, 34), weapon="none", shield=None)
CALIPH = dict(cloth=(40, 64, 60), hat="turban", hatc=(230, 224, 206), weapon="none", shield=None, cloak=(30, 44, 44))
HERO = dict(cloth=(176, 144, 96), hat="turban", hatc=(230, 220, 196), weapon="sword", shield="round", cloak=(122, 34, 32), armour=True)
MUSA = dict(cloth=(92, 76, 60), hat="turban", hatc=(236, 232, 220), weapon="sword", shield=None, cloak=(44, 62, 70))


@scene(10)
def landing(t):
    hor = 500
    def b(): im = sky((86, 130, 164), (206, 190, 160), (255, 214, 150), (420, 400, 44), clouds=.55, cloudc=(255, 232, 200), seed=31, horizon=.5); X = np.arange(W + 160); y = 505 - 420 * np.exp(-((X - 1650) / 420.) ** 2) + ridge(W + 160, 0, 14, 33, 6, 12); return fill_below(im, y, (128, 118, 118), (150, 128, 108), .4, 2)
    im = view(bg("ld", b), 40 + t * 3); L = Layer()
    for i, (x, y, px) in enumerate(((250, 512, 50), (600, 520, 66), (980, 515, 54))): stand(L, lambda p, i=i: ship(p, i, seed=i), x + t * 4, y, px, ("ls", i), box=(-1.7, -.6, 1.8, 2.7))
    im = L.over(im, (.8, .74, .68), (220, 196, 164), .35); im = water(im, t, hor + 20, (34, 86, 98), .55, 420, (255, 232, 180)); L = Layer()
    for i, (x, y, px, f) in enumerate(((560, 730, 185, 0), (1210, 760, 200, 0))): live(L, lambda p, q, i=i: ship(p, q * TAU, [(222, 200, 158), (196, 110, 70)][i], 6, False, True, seed=40 + i), x, y + 5 * sin(t + i), px, ("lb", i), t, 12, 5.7, box=(-1.7, -.6, 1.8, 2.7))
    im = L.over(im, (.72, .64, .58), rim=(3, 2), rimc=(255, 226, 170), rimk=.7); ys = 838 + ridge(W, 0, 14, 35, 4) + 6 * sin(t * 1.3); im = fill_below(im, ys - 10, (226, 226, 214), (226, 226, 214)); im = fill_below(im, ys + 6, (196, 160, 112), (132, 98, 68), .22, 6); L = Layer()
    rows(L, t, crowd("muslim", 150, 6, 1), 862, 12, -120, W + 120, 34, 1.0, 71, jy=12); im = L.over(im, (.78, .68, .60), (220, 180, 130), .1, (3, 2), (255, 232, 180), .7); L = Layer(); rows(L, t, crowd("muslim", 300, 6, 2, phases=20), 1040, 8, -260, W + 260, 66, .95, 72, jy=16); im = L.over(im, (.62, .52, .48), rim=(3, 2), rimc=(255, 228, 170), rimk=.9); return vign(im, .42)


@scene(10)
def speech(t):
    hor = 520
    def b(): return fill_below(sky((60, 84, 124), (220, 160, 110), (255, 210, 140), (1180, 420, 52), (255, 226, 160), clouds=.6, cloudc=(255, 200, 150), seed=44, horizon=.5), rock(x0=1250, top=300, base=522), (96, 82, 96), (130, 104, 104), .3)
    im = view(bg("sp", b), 30 + t * 3); im = rays(im, 1130, 420, .3, t=t); L = Layer()
    for i in range(6): stand(L, lambda p, i=i: ship(p, i, seed=i), 120 + i * 330, 530 + (i % 2) * 12, 52, ("sps", i), box=(-1.7, -.6, 1.8, 2.7))
    im = L.over(im, (.6, .5, .5), (230, 170, 120), .3); im = water(im, t, hor + 24, (40, 70, 92), .6, 1130, (255, 224, 160)); X = np.arange(W); im = fill_below(im, 830 - 210 * np.exp(-((X - 1330) / 300.) ** 4) + ridge(W, 0, 10, 45, 5), (104, 72, 56), (50, 32, 30), .5, 3); L = Layer(); live(L, lambda p, q: rider(p, 0, dict(HERO, weapon="sword"), (150, 126, 100), "stand", "raise"), 1330, 640, 260, "sph", t, 1, flip=True); im = L.over(im, (.62, .48, .44), rim=(-3, 3), rimc=(255, 216, 140), rimk=1.); L = Layer(); c = crowd("muslim", 230, 6, 3, walk=0., phases=1); c2 = crowd("muslim", 230, 6, 3, walk=0., phases=1, pose="raise"); r = A(9)
    for i in range(24): x = 30 + (i % 12) * 98 + r.uniform(-20, 20) + (i // 12) * 40; up = sin(t * 1.6 + r.uniform(0, 1.2)) > .55 and i % 3 == 0; L.put((c2 if up else c).get(i, 0), x, 960 + (i // 12) * 95 + r.uniform(-8, 8) + 3 * sin(t * 3 + i))
    im = L.over(im, (.36, .28, .28), rim=(-3, 3), rimc=(255, 206, 130), rimk=.95); return vign(im, .5)


@scene(10)
def few_men(t):
    """a small band under a huge sky; far away the enemy's endless army"""
    def b(): im = sky((40, 50, 88), (170, 104, 92), (250, 180, 116), (1500, 470, 50), clouds=.7, cloudc=(226, 140, 110), seed=52, horizon=.6); im = fill_below(im, ridge(W + 160, 600, 70, 51), (122, 82, 86), (170, 110, 92)); return im
    im = view(bg("fm", b), 20 + t * 5); L = Layer(); rows(L, t, crowd("goth", 40, 6, 1), 640, 120, 650, W + 90, 4, .6, 53, True, 14); im = L.over(im, (.6, .46, .46), (214, 140, 108), .45, (-1, 1), (255, 210, 140), .6); im = dust(im, t, 590, 690, (226, 156, 116), .5, 20, 4)
    X = np.arange(W); im = fill_below(im, 700 + 170 * np.clip((X - 500) / 700., 0, 1) ** 1.3 + ridge(W, 0, 12, 55, 5), (92, 60, 52), (36, 22, 24), .5, 4); L = Layer(); stand(L, lambda p: rider(p, 0, dict(HERO, weapon="banner", flag=(206, 178, 120)), (60, 42, 34), "stand"), 620, 800, 250, "fmh"); c = crowd("muslim", 235, 6, 1, walk=0., phases=1); [L.put(c.get(i, 0), 90 + i * 92 + (i % 3) * 14, 790 + (i % 3) * 38) for i in range(5)]; im = L.over(im, (.40, .30, .30), rim=(-3, 2), rimc=(255, 200, 130), rimk=1.); return vign(zoom(im, 1.0 + .005 * t, .7, .6), .5)


@scene(10)
def big_army(t):
    """the king's army: rank behind rank to the horizon"""
    def b(): return fill_below(sky((70, 74, 100), (168, 140, 128), (236, 200, 160), (400, 380, 40), clouds=.8, cloudc=(210, 180, 160), seed=61, horizon=.5), ridge(W + 160, 480, 60, 61), (120, 104, 108), (166, 134, 108))
    im = view(bg("ba", b), 40 + t * 4)
    for k, (y, px, n, hz) in enumerate(((520, 34, 130, .58), (552, 48, 100, .48), (592, 66, 74, .38), (645, 92, 54, .28), (715, 130, 39, .18), (812, 188, 27, .09))):
        L = Layer(); rows(L, t, crowd("goth", px, 6, 1, walk=.0 if k > 3 else 1.), y, n, -120, W + 120, 0 if k > 3 else 3, .5, 62 + k, True, 4); b_ = crowd("goth", px, 6, 1); f = _.ban(px); [L.put(f.get(i + k, (t * .5 + i * .3) % 1), 200 + i * 480 + k * 90, y - 5, True) for i in range(4)]; im = L.over(im, (.74, .66, .64), (206, 176, 150), hz, (2, 1), (255, 226, 180), .5)
        if k < 5: im = dust(im, t, y - 14, y + 26, (206, 176, 146), .4, 30, k)
    L = Layer(); c = crowd("goth", 330, 6, 1, walk=0., phases=1); [L.put(c.get(i, 0), 60 + i * 225 + (i % 2) * 20, 1010 + (i % 2) * 40 + 2 * sin(t * 2 + i), True) for i in range(9)]; im = L.over(im, (.52, .46, .46), rim=(3, 2), rimc=(255, 226, 180), rimk=.75); return vign(zoom(im, 1.05 - .004 * t, .5, .4), .5)


@scene(10)
def armies_face(t):
    def b(): im = sky((58, 56, 78), (180, 128, 104), (244, 190, 132), (980, 430, 50), clouds=.8, cloudc=(140, 100, 96), seed=71, horizon=.58); return fill_below(im, ridge(W + 160, 620, 60, 71), (128, 92, 84), (160, 108, 80), .3)
    im = view(bg("af", b), 80)
    for k, (y, px, n, hz) in enumerate(((680, 70, 22, .4), (740, 112, 15, .24), (830, 180, 10, .1))):
        L = Layer()
        for s, kind in ((0, "muslim"), (1, "goth")):
            c = crowd(kind, px, 6, 1, walk=0., phases=1); r = A(72 + k + s); [L.put(c.get(i, 0), (x := (i + r.uniform(.1, .9)) / n * (760 - 40 * k)) if not s else W - (i + r.uniform(.1, .9)) / n * (760 - 40 * k), y + r.uniform(-9, 9) + 1.5 * sin(t * 2 + i), s == 1) for i in range(n)]; f = _.ban(px); [L.put(f.get(s + i, (t * .7 + i * .4) % 1), 180 + i * 330 if not s else W - 180 - i * 330, y - 5, s == 1) for i in range(2)]
        im = L.over(im, (.66, .54, .5), (220, 160, 120), hz, (0, 2), (255, 214, 150), .6); im = dust(im, t, y - 30, y + 40, (214, 156, 116), .4, 40, k)
    im = fill_below(im, 905 + ridge(W, 0, 8, 75, 4), (92, 60, 48), (38, 24, 24), .5, 3); L = Layer(); live(L, lambda p, q: rider(p, q, HERO, (150, 126, 100), "stand"), 520, 1000, 290, "afh", t, 1); live(L, lambda p, q: rider(p, q, dict(KING, weapon="sword", armour=True), (56, 40, 34), "stand"), 1400, 1000, 290, "afk", t, 1, flip=True); im = L.over(im, (.46, .35, .35), rim=(0, 3), rimc=(255, 210, 140), rimk=1.); return vign(zoom(im, 1 + .007 * t, .5, .7), .5)


@scene(10)
def retreat(t):
    """a beaten army runs, banners fall"""
    def b(): im = sky((44, 44, 62), (130, 84, 78), (206, 130, 92), (300, 470, 48), clouds=.9, cloudc=(90, 62, 66), seed=81, horizon=.6); im = fill_below(im, ridge(W + 160, 600, 90, 81), (98, 66, 68), (140, 90, 74)); return fill_below(im, ridge(W + 160, 665, 20, 83), (110, 70, 58), (128, 80, 60), .3)
    im = view(bg("rt", b), 20 + t * 10)
    for k, (y, px, n, sp, hz) in enumerate(((700, 82, 26, 60, .36), (770, 140, 15, 95, .2))): L = Layer(); rows(L, t, crowd("goth", px, 6, 1, walk=1.5), y, n, -200, W + 200, sp, 1.9, 82 + k); im = L.over(im, (.6, .46, .44), (190, 120, 92), hz, (2, 1), (255, 190, 130), .7); im = dust(im, t, y - px, y + int(px * .4), (196, 130, 98), .7, 160, k)
    im = fill_below(im, 838 + ridge(W, 0, 10, 85, 4), (84, 52, 44), (30, 18, 20), .5, 5); L = Layer(); g = raster(lambda p: (p.col(WOOD).line([(0, 0), (.55, .95)], .02, 0), p.col((110, 38, 34)).blob([(.55, .95), (.30, .78), (.02, .62), (.10, .42), (.32, .52), (.46, .66)])), 300, (-1, -.2, 1.5, 1.5)); L.put(g, 1220, 960); im = L.over(im, (.45, .33, .33), rim=(3, 2), rimc=(255, 180, 120)); L = Layer(); rows(L, t, crowd("goth", 300, 6, 2, walk=1.6, phases=16), 1000, 5, -300, W + 300, 230, 2.1, 86, jy=26); c = crowd("goth", 260, 6, 1, "rider", 14); L.put(c.get(1, (t * 2) % 1), (t * 330 + 200) % 2900 - 500, 930); im = L.over(im, (.42, .32, .33), rim=(3, 2), rimc=(255, 186, 124), rimk=.95); im = dust(im, t, 820, 1080, (180, 116, 88), .6, 260, 7); return vign(im, .6)


@scene(10)
def deserters(t):
    """half of the king's army turns round and walks away from him"""
    def b(): return fill_below(sky((56, 58, 80), (150, 118, 112), (226, 180, 140), (960, 420, 46), clouds=.9, cloudc=(130, 104, 104), seed=91, horizon=.55), ridge(W + 160, 590, 60, 91), (118, 92, 88), (156, 114, 90), .3)
    im = view(bg("ds", b), 60)
    for k, (y, px, n, sp, hz) in enumerate(((650, 74, 20, 16, .36), (730, 125, 12, 26, .2))):
        L = Layer(); c = crowd("goth", px, 6, 1); r = A(92 + k); [L.put(c.get(i, (t * 1.0 + i * .17) % 1), W * .52 + (i + r.uniform(0, .8)) / n * W * .6 + sp * t, y + r.uniform(-9, 9)) for i in range(n)]; [L.put(c.get(i, (t * 1.0 + i * .21) % 1), W * .48 - (i + r.uniform(0, .8)) / n * W * .6 - sp * t, y + r.uniform(-9, 9), True) for i in range(n)]; im = L.over(im, (.62, .52, .5), (206, 158, 128), hz, (0, 1), (255, 214, 160), .6); im = dust(im, t, y - 30, y + 40, (206, 158, 124), .45, 50, k)
    im = fill_below(im, 850 + ridge(W, 0, 8, 95, 4), (92, 64, 54), (34, 24, 26), .5, 5); L = Layer(); c = crowd("goth", 290, 6, 2, phases=20); [L.put(c.get(i, (t * .95 + i * .3) % 1), 1240 + i * 300 + 58 * t, 1010 + (i % 2) * 30) for i in range(4)]; [L.put(c.get(i + 3, (t * .95 + i * .4) % 1), 620 - i * 300 - 58 * t, 1010 + (i % 2) * 30, True) for i in range(4)]; stand(L, lambda p: rider(p, 0, dict(KING, armour=True, weapon="sword"), (56, 40, 34), "stand"), 930, 985, 300, "dsk"); im = L.over(im, (.44, .37, .38), rim=(0, 3), rimc=(255, 214, 160), rimk=.95); return vign(zoom(im, 1 + .006 * t, .5, .7), .55)


# ================================================================== HALLS
def hall(key, wall, glow, arches=5, horseshoe=False, win=True, banner=None):
    def b():
        w = W + 160; im = np.zeros((H, w, 3), np.uint8); im[:] = rgb(dk(wall, .30)).astype(np.uint8); yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; im = np.clip(im * (1.25 - .7 * yy), 0, 255).astype(np.uint8)
        def d(p):
            s = w / 1000 / arches * 10
            for i in range(-1, arches + 1):
                x = (i + .5) * s; arch(p, x, 0, s * .66, 6.3, dk(wall, .62), 1, horseshoe); arch(p, x, 0, s * .58, 6.0, dk(wall, .42), 1, horseshoe)
                if win: arch(p, x, 2.4, s * .24, 2.4, glow, .95, horseshoe); p.col(dk(wall, .3)); [p.line([(x + q * s * .06, 2.4), (x + q * s * .06, 4.7)], .035, 0) for q in (-1, 0, 1)]; [p.line([(x - s * .13, y), (x + s * .13, y)], .035, 0) for y in (3.0, 3.6, 4.2)]
                X = i * s; p.grad(X - .32, 0, X + .32, 0, dk(wall, .45), dk(wall, 1.0)).poly([(X - .26, 0), (X - .24, 5.2), (X + .24, 5.2), (X + .26, 0)]); p.col(dk(wall, .9)).poly([(X - .42, 5.2), (X - .5, 5.6), (X + .5, 5.6), (X + .42, 5.2)]).poly([(X - .4, 0), (X - .4, .3), (X + .4, .3), (X + .4, 0)])
                if banner: p.grad(0, 7.6, 0, 4.2, banner, dk(banner, .5)).poly([(X - .42, 8), (X - .42, 4.6), (X, 4.1), (X + .42, 4.6), (X + .42, 8)]); p.col((214, 172, 90)).ell(X, 5.7, .2)
        im = lay(im, paint(d, 100, 0, 820)); X = np.arange(w); im = fill_below(im, np.full(w, 820.), dk(wall, .55), dk(wall, .22), .25, 5); f = im[820 - 260:820][::-1]; im[820:] = np.clip(im[820:] * .72 + cv2.GaussianBlur(f, (0, 0), 6) * .32, 0, 255).astype(np.uint8); return im
    return bg(key, b)


def shafts(im, t, xs, col, k=.3):
    m = np.zeros((H // 4, W // 4), np.float32); [cv2.fillPoly(m, [np.array([(x // 4, 60), (x // 4 + 32, 60), (x // 4 + 190, 262), (x // 4 + 70, 262)], np.int32)], 1.) for x in xs]; m = cv2.GaussianBlur(m, (0, 0), 7); m *= .75 + .5 * roll(noise(70, 512, 512, 5, 5), t * 7, -t * 4, W // 4, H // 4); return add(im, cv2.resize(m, (W, H))[..., None] * rgb(col) * k)


def lamps(im, t, xs, y=300, s=1.):
    for i, x in enumerate(xs): f = .9 + .1 * sin(t * 9 + i * 2) * sin(t * 5 + i); G = cv2.resize(_glow(60), (int(420 * s), int(420 * s)))[..., None] * np.array([40, 120, 210], np.float32) * f; cv2.line(im, (int(x), 0), (int(x), int(y - 20 * s)), (20, 24, 32), 3, cv2.LINE_AA); add_at(im, G, x - 210 * s, y - 210 * s); cv2.ellipse(im, (int(x), int(y)), (int(26 * s), int(14 * s)), 0, 0, 360, (60, 110, 160), -1, cv2.LINE_AA); add_at(im, flames(t + i, int(34 * s), int(60 * s), i, 1.1), x - 17 * s, y - 62 * s)
    return im


@scene(10)
def king_throne(t):
    im = view(hall("hk", (128, 108, 98), (190, 206, 226), 5, banner=(112, 32, 36)), 40 + t * 3); L = Layer(); c = crowd("goth", 300, 6, 1, walk=0., phases=1); [L.put(c.get(i, 0), x, 860, f) for i, (x, f) in enumerate(((250, 0), (420, 0), (1500, 1), (1700, 1)))]; im = L.over(im, (.55, .5, .52), (70, 60, 66), .1, (-2, 2), (200, 210, 230), .6)
    cv2.rectangle(im, (640, 880), (1240, 960), (46, 40, 58), -1); cv2.rectangle(im, (700, 830), (1180, 882), (58, 50, 72), -1); L = Layer(); live(L, lambda p, q: seated(p, KING, q), 900, 832, 400, "kt", t, 8, 4.); im = L.over(im, (.92, .84, .80), rim=(-3, 2), rimc=(220, 226, 240), rimk=.7); im = shafts(im, t, (330, 760, 1190), (190, 206, 230), .34); im = lamps(im, t, (180, 1740), 330); return vign(zoom(im, 1 + .008 * t, .47, .55), .7)


@scene(10)
def empty_throne(t):
    im = view(hall("hk", (128, 108, 98), (190, 206, 226), 5, banner=(112, 32, 36)), 40 + t * 2); cv2.rectangle(im, (640, 880), (1240, 960), (46, 40, 58), -1); cv2.rectangle(im, (700, 830), (1180, 882), (58, 50, 72), -1); L = Layer()
    def d(p): g = (120, 84, 40); p.grad(-.3, 0, .2, 0, dk(g, .5), g).poly([(-.27, 0), (-.27, 1.32), (-.20, 1.42), (-.13, 1.32), (-.13, .46), (.22, .46), (.22, 0)]); p.col((150, 40, 36)).poly([(-.24, .50), (-.24, 1.22), (-.155, 1.22), (-.155, .50)]); p.col((226, 184, 90)).ell(-.20, 1.43, .035).ell(.22, .66, .03); p.line([(-.13, .66), (.22, .66)], .035, 0).line([(.20, .66), (.20, .46)], .03, 0)
    stand(L, d, 900, 832, 400, "et"); stand(L, crown, 1090, 962, 150, "etc", box=(-1, -.2, 1, 1)); im = L.over(im, (.85, .8, .8), rim=(-3, 2), rimc=(220, 226, 240), rimk=.7); im = shafts(im, t, (330, 760, 1190), (190, 206, 230), .42); return vign(zoom(im, 1.02 + .012 * t, .52, .75), .8)


def crown(p, r=.12): c = p.c; c.rotate(-.35); p.grad(-.3, 0, .3, 0, (140, 96, 34), (255, 220, 130)).poly([(-.30, 0), (-.36, .42), (-.18, .22), (-.09, .50), (0, .24), (.09, .50), (.18, .22), (.36, .42), (.30, 0)]); p.col((120, 80, 30)).line([(-.30, .05), (.30, .05)], .05, 0); [p.col(k).ell(x, .05, .035) for x, k in ((-.18, (180, 40, 40)), (0, (50, 90, 170)), (.18, (180, 40, 40)))]; [p.col((255, 226, 150)).ell(x, y, .03) for x, y in ((-.36, .43), (-.09, .51), (.09, .51), (.36, .43))]


@scene(10)
def court_trial(t):
    """the caliph's hall: two men stand and must answer"""
    im = view(hall("hc", (168, 138, 104), (255, 216, 150), 6, True), 20 + t * 3); L = Layer(); c = crowd("muslim", 285, 6, 5, walk=0., phases=1); [L.put(c.get(i * 2, 0), x, 850, f) for i, (x, f) in enumerate(((120, 0), (270, 0), (1660, 1), (1810, 1)))]; im = L.over(im, (.62, .54, .48), (110, 84, 60), .1, (-2, 2), (255, 220, 160), .5); cv2.rectangle(im, (300, 860), (820, 930), (44, 66, 100), -1); cv2.rectangle(im, (300, 860), (820, 868), (90, 150, 200), -1); L = Layer(); live(L, lambda p, q: seated(p, CALIPH, q), 540, 862, 390, "cc", t, 8, 4.); stand(L, lambda p: man(p, 0, dict(MUSA, weapon="none"), 0), 1180, 985, 400, "ccm", True); stand(L, lambda p: man(p, 0, dict(HERO, weapon="none", shield=None, armour=False), 0), 1390, 1000, 400, "cct", True); im = L.over(im, (.80, .70, .62), rim=(-3, 2), rimc=(255, 224, 160), rimk=.85); im = shafts(im, t, (560, 960, 1360), (255, 216, 150), .3); im = lamps(im, t, (330, 960, 1590), 260); return vign(zoom(im, 1 + .007 * t, .55, .7), .6)


@scene(10)
def robe_gift(t):
    """honour from the caliph: men bring a robe and gifts to the ruler"""
    im = view(hall("hg", (150, 116, 92), (255, 210, 140), 6, True), 60 + t * 3); cv2.rectangle(im, (250, 850), (760, 930), (60, 50, 110), -1); cv2.rectangle(im, (250, 850), (760, 858), (90, 160, 210), -1); L = Layer(); live(L, lambda p, q: seated(p, dict(cloth=(150, 110, 50), hat="turban", hatc=(236, 226, 200)), q), 500, 852, 390, "rg", t, 8, 4.); r = lambda c: raster(lambda p: (p.grad(-.3, 0, .3, 0, dk(c, .7), dk(c, 1.2)).blob([(-.32, .0), (-.30, .14), (0, .17), (.30, .14), (.32, 0), (.24, -.22), (-.24, -.22)], .7), p.col((222, 180, 90)).line([(-.3, .02), (0, .05), (.3, .02)], .03)), 190, (-1, -.5, 1, .6))
    for i, x in enumerate((1010, 1290, 1570)): X = x - 26 * t * max(0, 1 - t / 14); live(L, lambda p, q, i=i: man(p, q, dict(cloth=CLOTH[(i * 3) % 8], weapon="none", shield=None, hatc=(226, 214, 190)), .5, "point"), X, 985 + i * 8, 370, ("rgm", i), t + i * .3, 16, 1.6, True); L.put(r([(150, 40, 44), (206, 164, 84), (40, 80, 90)][i]), X - 118, 985 + i * 8 - 318)
    im = L.over(im, (.82, .72, .62), rim=(-3, 2), rimc=(255, 224, 160), rimk=.8); im = shafts(im, t, (560, 960, 1360), (255, 210, 140), .3); im = lamps(im, t, (180, 960, 1740), 260); return vign(zoom(im, 1 + .006 * t, .45, .7), .6)


# ================================================================== MEN ALONE
@scene(10)
def messenger(t):
    def b(): im = sky((30, 38, 74), (150, 84, 96), (250, 170, 110), (1380, 560, 60), clouds=.8, cloudc=(210, 116, 104), seed=101, horizon=.62); im = fill_below(im, ridge(W + 1200, 640, 130, 101, 6, 5)[:W + 160], (104, 70, 88), (150, 92, 86)); return im
    im = view(bg("ms", b), t * 9); im = fill_below(im, 720 + ridge(W + 1600, 0, 60, 103, 5, 6)[int(t * 60):int(t * 60) + W], (84, 54, 62), (100, 62, 58)); im = fill_below(im, 885 + ridge(W + 5200, 0, 16, 105, 6, 20)[int(t * 420):int(t * 420) + W], (52, 32, 38), (20, 12, 18), 0); L = Layer(); live(L, lambda p, q: rider(p, q, dict(cloth=(120, 90, 60), weapon="none", shield=None, cloak=(120, 40, 36)), (70, 46, 36)), 900 + 30 * sin(t * .7), 905, 330, "ms", t, 20, .55); im = L.over(im, (.34, .26, .28), rim=(-4, 2), rimc=(255, 180, 120), rimk=1.1); im = dust(im, t, 800, 990, (150, 92, 80), .6, 520, 7); r = np.zeros_like(im)
    for i in range(7): x = (i * 420 - t * 700) % 2700 - 300; cv2.ellipse(im, (int(x), 1085), (90 + i % 3 * 30, 46), 0, 180, 360, (18, 10, 14), -1, cv2.LINE_AA)
    return vign(im, .55)


@scene(10)
def scouts(t):
    """two spies on a hill look down at a rich city at night"""
    def b():
        im = sky(NIGHT["top"], NIGHT["mid"], NIGHT["low"], (1500, 220, 46), MOON, .7, .4, (90, 100, 140), 111, .6, 1.); im = fill_below(im, ridge(W + 160, 560, 90, 111), (30, 36, 62), (34, 38, 60)); im = lay(im, paint(lambda p: city(p, (92, 84, 96), 4, .8, "goth"), 330, 1150, 720), (.8, .8, .95)); return fill_below(im, np.full(W + 160, 718.), (24, 28, 46), (14, 16, 28))
    im = view(bg("sc", b), 20 + t * 4); G = cv2.resize(_glow(100), (1500, 520))[..., None] * np.array([20, 50, 90], np.float32) * (.9 + .1 * sin(t * 3)); add_at(im, G, 330, 420); X = np.arange(W); im = fill_below(im, 1000 - 250 * np.exp(-((X - 260) / 420.) ** 2) + ridge(W, 0, 10, 115, 5), (20, 20, 34), (6, 6, 12), .4, 3); L = Layer(); stand(L, lambda p: man(p, 0, dict(cloth=CLOTH[3], hat="hood", hatc=(70, 58, 44), weapon="none", shield=None, cloak=(50, 44, 40)), 0, "point"), 330, 800, 300, "sc1"); stand(L, lambda p: man(p, 0, dict(cloth=CLOTH[4], hat="turban", weapon="sword", shield=None, cloak=(40, 44, 50)), 0), 150, 820, 300, "sc2"); im = L.over(im, (.24, .24, .32), rim=(-3, 3), rimc=(190, 206, 240), rimk=.9); return vign(zoom(im, 1 + .008 * t, .6, .6), .5)


@scene(10)
def two_commanders(t):
    def b(): im = sky((74, 90, 124), (206, 160, 126), (250, 208, 150), (960, 430, 50), clouds=.7, cloudc=(240, 200, 166), seed=121, horizon=.6); im = fill_below(im, ridge(W + 160, 610, 90, 121), (134, 108, 104), (176, 134, 104)); return lay(im, paint(lambda p: city(p, (164, 128, 98), 7, 0, "goth", 4), 150, 1020, 660), (.8, .74, .7), (220, 180, 140), .35)
    im = view(bg("tc", b), 60 + t * 2); L = Layer(); c = crowd("muslim", 130, 6, 1, walk=0., phases=1); [L.put(c.get(i, 0), 60 + i * 62, 760 + (i % 3) * 12) for i in range(9)]; [L.put(c.get(i + 2, 0), W - 60 - i * 62, 760 + (i % 3) * 12, True) for i in range(9)]; im = L.over(im, (.66, .56, .52), (220, 176, 134), .22, (0, 1), (255, 226, 170), .6); im = fill_below(im, 830 + ridge(W, 0, 10, 125, 4), (128, 92, 66), (56, 38, 32), .4, 5); L = Layer(); a = min(1, t / 5); stand(L, lambda p: rider(p, 0, HERO, (150, 126, 100), "stand"), 470 + 60 * a, 1010, 360, "tc1"); stand(L, lambda p: rider(p, 0, MUSA, (60, 42, 34), "stand", "point"), 1470 - 60 * a, 1010, 360, "tc2", True); im = L.over(im, (.58, .48, .46), rim=(0, 3), rimc=(255, 224, 160), rimk=.95); return vign(zoom(im, 1 + .008 * t, .5, .75), .5)


@scene(10)
def tower_lord(t):
    """the lord of the fortress on his tower, looking at the sea"""
    hor = 610
    def b(): return fill_below(sky((34, 40, 74), (126, 78, 92), (226, 140, 104), (1300, 560, 54), clouds=.9, cloudc=(120, 74, 90), seed=131, horizon=.56), rock(x0=900, top=430, base=612), (66, 52, 74), (90, 66, 78), .2)
    im = view(bg("tl", b), 20 + t * 3); L = Layer(); [stand(L, lambda p, i=i: ship(p, i, seed=i), 900 + i * 260 + t * 5, 618 + i % 2 * 8, 44, ("tls", i), box=(-1.7, -.6, 1.8, 2.7)) for i in range(4)]; im = L.over(im, (.5, .4, .44), (150, 96, 98), .3); im = water(im, t, hor + 14, (24, 34, 58), .6, 1240, (255, 170, 110)); im = lay(im, one_sheet("tlc", lambda p: (box(p, -2.6, .62, -4, 0, (112, 92, 84)), box(p, -2.9, -1.35, -4, 1.7, (98, 80, 76)), arch(p, -2.1, .55, .26, .62, (255, 190, 100))), 300, 620, 860), (.62, .52, .54), rim=(-4, 3), rimc=(255, 170, 120), rimk=.8); L = Layer(); live(L, lambda p, q: man(p, 0, dict(cloth=(70, 66, 90), hat="nasal", armour=True, weapon="sword", shield=None, cloak=dk((112, 36, 36), .95 + .05 * sin(q * TAU))), 0), 560, 852, 380, "tl", t, 8, 2.); im = L.over(im, (.42, .34, .38), rim=(-4, 3), rimc=(255, 176, 120), rimk=1.); im = fire(im, t, 145, 610, 90, 130, 5, 1.1, 1.); return vign(zoom(im, 1 + .007 * t, .35, .6), .55)


def one_sheet(key, d, unit, x, y):
    if ("sheet", key) not in _B: _B[("sheet", key)] = paint(d, unit, x, y, W, H)
    return _B[("sheet", key)]


@scene(10)
def riderless(t):
    """the king is gone: his horse alone by the river, his crown in the water"""
    hor = 600
    def b(): im = sky((40, 44, 66), (130, 104, 108), (220, 170, 140), (520, 470, 42), clouds=.9, cloudc=(120, 100, 108), seed=141, horizon=.56); return fill_below(im, ridge(W + 160, 585, 80, 141), (84, 72, 84), (110, 88, 90))
    im = view(bg("rl", b), 60 + t * 3); im = water(im, t, hor, (34, 44, 60), .7, 470, (255, 206, 160), .8); im = mixc(im, np.repeat(np.exp(-((np.arange(H) - 620) / 60.) ** 2)[:, None], W, 1).astype(np.float32) * (.45 + .25 * cv2.resize(roll(noise(77, 512, 512, 3, 4), t * 10, 0, 240, 135), (W, H))), (206, 180, 166)); im = fill_below(im, 905 + ridge(W, 0, 14, 145, 5) + np.linspace(60, -70, W), (70, 56, 50), (24, 20, 22), .5, 5); L = Layer(); live(L, lambda p, q: horse(p, .02 * sin(q * TAU), (70, 48, 38), "stand", (120, 34, 36)), 1290, 930, 400, "rl", t, 8, 3.); im = L.over(im, (.42, .37, .40), rim=(4, 3), rimc=(255, 214, 170), rimk=.95); L = Layer(); stand(L, crown, 610, 960, 190, "rlc", box=(-1, -.2, 1, 1)); im = L.over(im, (.95, .86, .76), rim=(2, 2), rimc=(255, 236, 190), rimk=.7); return vign(zoom(im, 1 + .010 * t, .38, .8), .6)


@scene(10)
def mystery(t):
    """an unknown man in a cloak walks away into the fog"""
    def b(): return sky((34, 40, 56), (84, 90, 104), (172, 164, 158), (960, 470, 90), (230, 226, 214), .7, .5, (120, 124, 134), 151, .62)
    im = view(bg("my", b), 80); im = fill_below(im, 760 + ridge(W, 0, 14, 151, 4), (104, 100, 104), (46, 46, 54), .25, 3)
    for k in range(2): n = roll(noise(80 + k, 1024, 512, 3, 5), t * (18 + 14 * k), 0, W // 4, H // 4); im = mixc(im, cv2.resize(np.clip((n - .4) * 1.8, 0, 1).astype(np.float32) * np.exp(-((np.arange(H // 4) / (H // 4) - .66) / .20) ** 2)[:, None].astype(np.float32), (W, H)) * .7, (178, 174, 172))
    L = Layer(); s = 1 - t * .012; live(L, lambda p, q: man(p, q, dict(cloth=(64, 56, 52), hat="hood", hatc=(58, 50, 48), weapon="none", shield=None, cloak=(52, 46, 46)), .8), 900 + t * 16, 930 - t * 4, int(560 * 1), "my", t, 24, 1.5); im = L.over(im, (.40, .40, .44), (150, 148, 150), .16 + .012 * t, (0, 4), (240, 236, 224), .8); n = roll(noise(83, 1024, 512, 4, 5), t * 60, 0, W // 4, 70); im[800:1080] = mixc(im[800:1080], cv2.resize(np.clip((n - .38) * 1.7, 0, 1).astype(np.float32) * np.sin(np.linspace(0, pi, 70))[:, None].astype(np.float32), (W, 280)) * .8, (170, 166, 166)); return vign(zoom(im, 1 + .006 * t), .7)


@scene(10)
def lonely(t):
    """an old forgotten man alone in the evening"""
    def b(): im = sky((40, 44, 78), (168, 104, 96), (244, 172, 118), (1450, 600, 54), clouds=.7, cloudc=(220, 136, 116), seed=161, horizon=.64); im = fill_below(im, ridge(W + 160, 690, 60, 161), (112, 78, 84), (130, 86, 80)); return lay(im, paint(lambda p: city(p, (134, 98, 88), 9, .3, "east", 5), 120, 1500, 720), (.7, .6, .6), (220, 150, 120), .4)
    im = view(bg("ln", b), 40 + t * 3); im = fill_below(im, 830 + ridge(W, 0, 14, 163, 4), (84, 56, 52), (30, 20, 22), .5, 3); im = lay(im, one_sheet("lnt", lambda p: (p.col((40, 28, 26)).line([(0, 0), (.1, .7), (-.05, 1.3), (.15, 2.0)], .22), p.line([(0, 1.25), (-.7, 1.75), (-1.2, 1.8)], .10), p.line([(.08, 1.6), (.8, 2.1), (1.3, 2.0)], .09), p.line([(-.4, 1.55), (-.6, 2.1)], .05), p.line([(.6, 1.98), (.7, 2.5)], .05), p.line([(.12, 1.9), (-.1, 2.6)], .06), p.grad(.4, .2, .9, -.3, (92, 74, 68), (44, 34, 36)).blob([(.36, -.42), (.34, -.02), (.46, .17), (.74, .16), (.86, -.04), (.90, -.42)], .7)), 330, 520, 880), (.6, .5, .5), rim=(-4, 2), rimc=(255, 180, 120), rimk=.8); L = Layer(); live(L, lambda p, q: seated(p, dict(cloth=(120, 104, 84), hat="turban", hatc=(206, 196, 176)), q, False), 720, 1010, 400, "ln", t, 8, 4.); im = L.over(im, (.46, .38, .38), rim=(-4, 2), rimc=(255, 190, 130), rimk=1.); r = A(3)
    for i in range(16): u = (t * .10 + r.random()) % 1; x = 420 + r.uniform(0, 700) + 180 * u + 30 * sin(t * 1.5 + i); y = 260 + 700 * u; cv2.ellipse(im, (int(x), int(y)), (9, 4), (t * 90 + i * 40) % 360, 0, 360, (40, 74, 128), -1, cv2.LINE_AA)
    return vign(zoom(im, 1 + .008 * t, .4, .8), .6)


# ================================================================== BOOKS, LETTERS, GOLD
@scene(10)
def scribe(t):
    """a man of letters writes by candle light"""
    def b():
        im = np.zeros((H, W, 3), np.uint8); im[:] = (22, 26, 38); im = lay(im, paint(lambda p: [arch(p, 7.6, 2.6, 2.4, 4.6, (44, 56, 92)), arch(p, 7.6, 2.8, 2.0, 4.2, (24, 34, 66))] + [p.col(dk([(120, 50, 40), (90, 76, 50), (60, 80, 80), (130, 100, 56)][i % 4], .55)).poly([(x, y), (x, y + h), (x + .26, y + h), (x + .26, y)]) for y in (3.3, 5.0, 6.7) for i, (x, h) in enumerate(zip(np.arange(.4, 5.4, .30), A(int(y * 10)).uniform(.8, 1.3, 20)))] + [p.col((60, 42, 32)).poly([(.2, y - .14), (.2, y), (5.6, y), (5.6, y - .14)]) for y in (3.3, 5.0, 6.7)], 125, 0, 1080, W, H)); return im
    im = bg("sb2", b).copy(); f = .88 + .12 * sin(t * 8) * sin(t * 4.7); G = cv2.resize(_glow(120), (1900, 1500))[..., None] * np.array([26, 84, 170], np.float32) * f; add_at(im, G, 180, -90); L = Layer(); q = t * 1.3; live(L, lambda p, u: (seated(p, dict(cloth=(110, 92, 66), hat="turban", hatc=(226, 216, 190)), 0, False), p.col((110, 92, 66)).limb(.0, .93, .16, .80, .05, .04).limb(.16, .80, .36 + .035 * sin(u * TAU), .80, .04, .028), p.col(SKIN).ell(.385 + .035 * sin(u * TAU), .805, .03), p.col((236, 230, 214)).line([(.395 + .035 * sin(u * TAU), .775), (.33 + .035 * sin(u * TAU), 1.02)], .016)), 760, 1110, 640, "sbm", t, 16, 1.4); im = L.over(im, (.62, .50, .42), rim=(-4, 1), rimc=(255, 184, 100), rimk=1.); im = lay(im, one_sheet("sbt", lambda p: (p.grad(0, .1, 0, -1, (124, 82, 50), (50, 32, 22)).poly([(-1.0, 0), (-1.0, .10), (2.2, .10), (2.2, 0)]).poly([(-.8, 0), (-.8, -1), (2.0, -1), (2.0, 0)]), p.col((226, 208, 168)).blob([(-.42, .10), (-.40, .16), (-.02, .13), (.36, .16), (.38, .10)], .4), p.col((120, 60, 40)).poly([(1.30, .10), (1.30, .24), (1.9, .24), (1.9, .10)]), p.col((70, 90, 84)).poly([(1.34, .24), (1.34, .36), (1.84, .36), (1.84, .24)]), p.col((222, 210, 184)).poly([(.86, .10), (.86, .42), (.96, .42), (.96, .10)]), p.col((190, 146, 76)).ell(.91, .11, .16, .03)), 420, 960, 640), (.85, .72, .60)); im = fire(im, t, 960 + .91 * 420, 640 - .40 * 420, 46, 110, 3, 1.25, 1.1); return vign(zoom(im, 1 + .008 * t, .55, .6), .75)


@scene(10)
def old_book(t):
    """an old hand-written book, pages turning, lines of writing"""
    def b(): im = np.zeros((H, W + 160, 3), np.uint8); im[:] = (28, 40, 62); n = cv2.resize(noise(91, 1024, 256, 3, 6), (W + 160, H)); return np.clip(im * (.7 + .7 * n[..., None]), 0, 255).astype(np.uint8)
    im = view(bg("ob", b), 80)
    def page(p, s, seed, a=1.):
        q = (232, 214, 172); p.grad(0, 0, s * 3.2, 0, dk(q, .62), q).blob([(0, -2.1), (0, 2.1), (s * 1.6 * a, 2.28), (s * 3.2 * a, 2.12), (s * 3.24 * a, -2.05), (s * 1.6 * a, -1.92)], .55); r = A(seed)
        for i in range(13):
            y = 1.72 - i * .28; w = 0; x = .34
            if i == 0: p.col((150, 44, 36))
            else: p.col((52, 38, 30))
            while x < 2.8: l = r.uniform(.12, .42); p.line([(s * a * x, y + .02), (s * a * (x + l * .3), y + r.uniform(-.05, .06)), (s * a * (x + l * .7), y + r.uniform(-.06, .05)), (s * a * (x + l), y)], .028); r.random() < .5 and p.ell(s * a * (x + l * .5), y + r.choice([-.10, .10]), .018); x += l + r.uniform(.05, .12)
    im = lay(im, one_sheet("obp", lambda p: (p.col((70, 34, 26)).poly([(-3.5, -2.35), (-3.5, 2.35), (3.5, 2.35), (3.5, -2.35)]), [p.col(dk((226, 206, 164), .72 + .04 * i)).poly([(-3.3 + i * .015, -2.2 + i * .03), (-3.3 + i * .015, 2.16), (3.3 - i * .015, 2.16), (3.3 - i * .015, -2.2 + i * .03)]) for i in range(5)], page(p, -1, 5), page(p, 1, 8)), 205, 960, 560)); u = (t % 5) / 1.8
    if u < 1: a = cos(u * pi); L = Layer(); im = lay(im, paint(lambda p: page(p, 1 if a > 0 else -1, 11, max(.02, abs(a))), 205, 960, 560 - int(60 * sin(u * pi)), W, H), (.94, .92, .9))
    f = .9 + .1 * sin(t * 8) * sin(t * 4.3); y, x = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32); m = np.clip(1.12 - np.hypot(x - 170, y - 40) / 190, .22, 1.1) * f; im = np.clip(im * cv2.resize(m, (W, H))[..., None] * np.array([.78, .92, 1.0], np.float32), 0, 255).astype(np.uint8); return vign(zoom(im, 1.06 + .012 * t, .5 + .02 * sin(t * .3), .5), .6)


@scene(10)
def letter(t):
    """a rolled letter with a red seal is opened"""
    def b(): im = np.zeros((H, W + 160, 3), np.uint8); im[:] = (30, 44, 74); n = cv2.resize(noise(92, 1024, 128, 2, 6), (W + 160, H)); im = np.clip(im * (.6 + .9 * n[..., None]), 0, 255).astype(np.uint8); [cv2.line(im, (0, y), (W + 160, y + 6), (14, 20, 34), 4, cv2.LINE_AA) for y in (250, 520, 800)]; return im
    im = view(bg("lt", b), 80); o = min(1, max(0, (t - .6) / 2.2)); o = o * o * (3 - 2 * o); h = .35 + 1.75 * o
    def d(p):
        q = (234, 214, 168); p.c.rotate(.07); p.grad(-1.9, 0, 1.9, 0, dk(q, .75), q).poly([(-1.7, -h), (-1.7, h), (1.7, h), (1.7, -h)]); r = A(7)
        for i in range(12):
            y = 1.62 - i * .27
            if abs(y) > h - .1: continue
            x = -1.45; p.col((60, 40, 32))
            while x < 1.05: l = r.uniform(.12, .4); p.line([(x, y), (x + l * .35, y + r.uniform(-.05, .06)), (x + l * .7, y + r.uniform(-.05, .05)), (x + l, y)], .026); x += l + .09
        for s in (1, -1): p.grad(0, s * h - .13, 0, s * h + .13, dk(q, .55), dk(q, 1.05)).blob([(-1.78, s * h - .12), (-1.82, s * h), (-1.78, s * h + .12), (1.78, s * h + .12), (1.82, s * h), (1.78, s * h - .12)], .4); p.col((96, 60, 36)).ell(-1.86, s * h, .07, .10).ell(1.86, s * h, .07, .10)
        if o > .6: p.col((120, 22, 24)).ell(1.05, -1.42, .24, .23); p.col((176, 44, 40)).ell(1.04, -1.40, .19, .18); p.col((214, 90, 74)).line([(.94, -1.40), (1.04, -1.30), (1.14, -1.40), (1.04, -1.50), (.94, -1.40)], .02)
    im = lay(im, paint(d, 230, 960, 540, W, H), rim=(-6, -6), rimc=(0, 0, 0), rimk=.1); f = .9 + .1 * sin(t * 8) * sin(t * 4.3); y, x = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32); m = np.clip(1.15 - np.hypot(x - 60, y - 20) / 230, .2, 1.1) * f; im = np.clip(im * cv2.resize(m, (W, H))[..., None] * np.array([.78, .92, 1.0], np.float32), 0, 255).astype(np.uint8); return vign(zoom(im, 1.02 + .008 * t), .6)


@scene(10)
def treasure(t):
    """gold coins and jewels pour down"""
    def b():
        im = np.zeros((H, W + 160, 3), np.uint8); im[:] = (16, 22, 40); r = A(6); yy = 700 + 330 * ((np.arange(W + 160) - 1040) / 900.) ** 2
        def d(p):
            for i in range(2600):
                x = r.uniform(0, W + 160); y0 = 690 + 360 * abs((x - 1040) / 900.) ** 1.6; y = y0 + (H + 40 - y0) * (i / 2600) ** .8 + r.uniform(-8, 8); a = r.uniform(-.6, .6); s = r.uniform(17, 25); g = r.uniform(.55, 1.1)
                if r.random() < .035: q = [(190, 30, 50), (40, 110, 190), (30, 150, 100), (230, 236, 246)][int(r.integers(4))]; p.col(dk(q, g)).poly([(x - 14, -y), (x, -y + 15), (x + 14, -y), (x, -y - 16)]); p.col(dk(q, 1.5), .8).poly([(x - 6, -y + 3), (x, -y + 11), (x + 6, -y + 3)]); continue
                p.col(dk((120, 78, 24), g)).ell(x, -y - 3, s, s * .5, a); p.col(dk((226, 172, 66), g)).ell(x, -y, s, s * .5, a); p.col(dk((255, 220, 130), g), .8).ell(x - 2, -y + 1.5, s * .62, s * .28, a)
        return lay(im, paint(d, 1, 0, 0))
    im = view(bg("tr", b), 80 + 10 * sin(t * .3)); G = cv2.resize(_glow(120), (1700, 1100))[..., None] * np.array([20, 70, 120], np.float32); add_at(im, G, 110, 260); L = Layer(); cs = [[one((lambda p, i=i, c=c: (p.col((120, 78, 24)).ell(0, -.12, 1, max(.12, abs(cos(i / 8 * pi)))), p.col(c).ell(0, 0, 1, max(.10, abs(cos(i / 8 * pi)))), p.col((255, 232, 160), .8).ell(-.1, .05, .6, max(.05, .6 * abs(cos(i / 8 * pi)))))), 24, ("coin", i, k), (-1.2, -1.3, 1.2, 1.2)) for i in range(8)] for k, c in enumerate(((236, 184, 78), (250, 206, 110)))]; js = [one(lambda p, c=c: (p.col(c).poly([(-1, .2), (0, 1), (1, .2), (0, -1.1)]), p.col(dk(c, 1.6), .8).poly([(-.4, .3), (0, .8), (.4, .3)])), 19, ("jw", k), (-1.2, -1.2, 1.2, 1.2)) for k, c in enumerate(((200, 34, 54), (50, 120, 204), (36, 160, 110), (226, 232, 246)))]; r = A(17)
    for i in range(150): p0, sp = r.random(), r.uniform(.75, 1.25); u = (t * .9 * sp + p0) % 1; x = 960 + r.normal(0, 60) + (r.uniform(-300, 300)) * u ** 1.5; y = -40 + 840 * u ** 1.7; L.put(js[i % 4] if i % 6 == 0 else cs[i % 2][int(t * 14 + i) % 8], x, y)
    im = L.over(im); r = A(int(t * 10))
    for i in range(22): x, y = int(r.uniform(100, W - 100)), int(r.uniform(700, 1050)); s = int(r.uniform(6, 18)); [cv2.line(im, a, b_, (220, 244, 255), 1, cv2.LINE_AA) for a, b_ in (((x - s, y), (x + s, y)), ((x, y - s), (x, y + s)))]
    return vign(zoom(im, 1.02 + .006 * t, .5, .7), .6)


# ================================================================== PLACES
@scene(10)
def golden_city(t):
    """a rich city of learning: domes, minarets, river, birds"""
    hor = 720
    def b(): im = sky((70, 100, 146), (230, 180, 130), (255, 222, 160), (1380, 500, 56), clouds=.55, cloudc=(255, 220, 180), seed=171, horizon=.62); im = fill_below(im, ridge(W + 160, 600, 80, 171), (150, 124, 124), (184, 148, 122)); im = lay(im, paint(lambda p: city(p, (190, 150, 108), 21, .25, "east", 5.6), 330, 1040, 722), (.94, .86, .78), rim=(-3, 2), rimc=(255, 232, 180), rimk=.5); return im
    im = view(bg("gc", b), 10 + t * 8); im = rays(im, 1370 - t * 8, 500, .22, t=t); im = water(im, t, hor, (50, 84, 92), .75, 1370, (255, 226, 160), .7); L = Layer(); [stand(L, lambda p, i=i: ship(p, i, [(222, 200, 158), (200, 120, 80)][i % 2], 4, True, seed=i), (i * 700 + 200 + t * (14 + 5 * i)) % 2200 - 140, 850 + i * 60, 80 + i * 26, ("gcs", i), box=(-1.7, -.6, 1.8, 2.7)) for i in range(3)]; im = L.over(im, (.8, .7, .62), rim=(-2, 2), rimc=(255, 226, 170)); birds(im, t, 300); return vign(zoom(im, 1.0 + .004 * t), .42)


def birds(im, t, y0, n=14, seed=1, col=(40, 40, 50)):
    r = A(seed)
    for i in range(n): x = (r.uniform(0, W) + t * r.uniform(40, 60)) % (W + 100) - 50; y = y0 + r.uniform(-90, 90) + 10 * sin(t + i); a = 9 * sin(t * 9 + i * 1.7); s = r.uniform(.6, 1.2); cv2.polylines(im, [np.array([(x - 16 * s, y - a * s), (x - 6 * s, y - 3), (x, y + 1), (x + 6 * s, y - 3), (x + 16 * s, y - a * s)], np.int32)], False, col, 2, cv2.LINE_AA)
    return im


@scene(10)
def city_burning(t):
    def b(): im = sky((16, 14, 26), (64, 30, 34), (170, 70, 36), None, clouds=.8, cloudc=(90, 40, 36), seed=181, horizon=.6, stars=.3); im = lay(im, paint(lambda p: city(p, (110, 76, 60), 14, .7, "east", 5.6), 340, 1040, 800), (.5, .36, .34), rim=(0, -3), rimc=(255, 130, 50), rimk=.5); return im
    im = view(bg("cb", b), 20 + t * 5); r = A(7)
    for i in range(17): x = 70 + i * 112 + r.uniform(-30, 30); h = r.uniform(150, 420); im = fire(im, t + i * .4, x, 790 - r.uniform(0, 200), int(h * r.uniform(.5, .75)), int(h), i, 1.05, .5)
    n = roll(noise(8, 1024, 1024, 4, 6), -t * 30, t * 60, W // 4, 160); m = np.clip((n - .40) * 2.4, 0, 1) * np.linspace(1, 0, 160)[:, None] ** 1.1; im[:640] = mixc(im[:640], cv2.resize(m.astype(np.float32), (W, 640)) * .72, (30, 16, 18)); _.sp2.draw(im, t); im = fill_below(im, 830 + ridge(W, 0, 16, 185, 4), (40, 22, 22), (12, 8, 12), .5, 3); L = Layer(); c = crowd("muslim", 210, 6, 3, "rider", 1, gait="stand"); [L.put(c.get(i, 0), 180 + i * 330, 985 + (i % 2) * 36, i > 3) for i in range(6)]; im = L.over(im, (.16, .11, .12), rim=(0, 3), rimc=(255, 130, 50), rimk=1.1); return vign(zoom(im, 1.0 + .005 * t, .5, .7), .5)


@scene(10)
def fortress_attack(t):
    """a walled city is stormed"""
    def b(): im = sky((50, 54, 80), (168, 116, 100), (240, 182, 126), (430, 400, 48), clouds=.8, cloudc=(140, 100, 100), seed=191, horizon=.6); im = fill_below(im, ridge(W + 160, 640, 90, 191), (120, 88, 86), (150, 104, 84)); im = lay(im, paint(lambda p: castle(p, (156, 126, 98), 0, 3), 440, 1330, 800), (.78, .68, .62), (220, 164, 124), .12, (3, 2), (255, 220, 160), .6); return fill_below(im, 790 + ridge(W + 160, 0, 8, 193, 4), (130, 90, 66), (70, 46, 38), .4, 3)
    im = view(bg("fa", b), 40 + t * 4); L = Layer(); c = crowd("goth", 80, 6, 1, walk=0., phases=1); [L.put(c.get(i, 0), 760 + i * 98 - t * 4, 535 + (i % 2) * 5, True) for i in range(11)]; im = L.over(im, (.6, .5, .48), (220, 164, 124), .15); im = fire(im, t, 1015 - t * 4, 420, 130, 210, 2, 1., .7); im = fire(im, t + 2, 1600 - t * 4, 520, 150, 230, 5, 1., .7); n = roll(noise(8, 1024, 1024, 4, 6), -t * 20, t * 40, W // 4, 120); im[:480] = mixc(im[:480], cv2.resize((np.clip((n - .48) * 2.2, 0, 1) * np.linspace(1, 0, 120)[:, None]).astype(np.float32), (W, 480)) * .5, (70, 52, 56))
    for i in range(22): q = A(400 + i); u = (t * .5 + q.random()) % 1; x = 100 + 1300 * u + q.uniform(-100, 200); y = 900 - 1700 * u * (1 - u * .8) + q.uniform(-60, 60); a = math.atan2(-1700 * (1 - 1.6 * u), 1300); cv2.line(im, (int(x), int(y)), (int(x - 40 * cos(a)), int(y - 40 * sin(a))), (24, 20, 24), 3, cv2.LINE_AA)
    L = Layer(); rows(L, t, crowd("muslim", 150, 6, 1, walk=1.3), 880, 12, -160, 1500, 60, 1.5, 194, jy=14); im = L.over(im, (.60, .48, .44), (200, 140, 104), .1, (3, 2), (255, 216, 150), .8); im = dust(im, t, 800, 930, (214, 156, 116), .6, 90, 6); L = Layer(); [L.put(crowd("muslim", 290, 6, 2, walk=1.4, phases=16).get(i, (t * 1.6 + i * .3) % 1), (i * 420 + t * 120) % 2300 - 200, 1050 + (i % 2) * 14) for i in range(5)]; im = L.over(im, (.42, .33, .33), rim=(3, 2), rimc=(255, 214, 150), rimk=1.); im = dust(im, t, 900, 1080, (190, 130, 100), .4, 160, 9); return vign(im, .5)


@scene(10)
def kingdom_falls(t):
    """the castle of the old kingdom breaks down"""
    def b(): im = sky((34, 34, 50), (104, 78, 80), (186, 130, 104), (960, 430, 50), clouds=.95, cloudc=(80, 64, 70), seed=201, horizon=.6); return fill_below(im, ridge(W + 160, 640, 70, 201), (84, 66, 70), (100, 74, 68))
    im = view(bg("kf", b), 80); s = one_sheet("kfc", lambda p: castle(p, (146, 122, 106), 0, 5), 520, 960, 860); f = max(0., t - 1.2); sheet = np.zeros_like(s); n = 12; bw = 1700 // n
    for i in range(n):
        x0 = 110 + i * bw; q = A(500 + i); dl = q.uniform(0, 1.6) + (i % 4 != 1) * .6; u = max(0., f - dl); fall = min(620., 70 * u ** 2.0); M = np.float32([[1, 0, q.uniform(-10, 10) * u + 5 * sin(t * 30 + i) * (0 < f < 7) * .6], [0, 1, fall]]); part = np.zeros_like(s[:860]); part[:, x0:x0 + bw] = s[:860, x0:x0 + bw]; w = cv2.warpAffine(part, M, (W, 860)); a = 255 - cv2.merge([w[..., 3]] * 4); sheet[:860] = cv2.add(cv2.multiply(sheet[:860], a, scale=1 / 255), w)
    im = lay(im, sheet, (.62, .55, .55), rim=(0, 3), rimc=(255, 200, 150), rimk=.7); k = min(1., f / 2.5); im = dust(im, t, 420, 1000, (164, 128, 112), .25 + .9 * k, 40, 5); im = dust(im, t, 700, 1000, (176, 138, 118), .9 * k, 90, 8); im = fill_below(im, 880 + ridge(W, 0, 18, 205, 5), (66, 50, 48), (22, 18, 22), .5, 4)
    for i in range(40): q = A(600 + i); u = (f - q.uniform(.4, 5)) / 1.3; x = 400 + q.uniform(0, 1100) + q.uniform(-90, 90) * u; y = 420 + 480 * u * u; 0 < u < 1 and cv2.fillPoly(im, [np.array([(x + 14 * q.uniform(.5, 1.3) * cos(a + t * 3), y + 14 * q.uniform(.5, 1.3) * sin(a + t * 3)) for a in (0, 1.4, 2.8, 4.4)], np.int32)], (52, 58, 72), cv2.LINE_AA)
    L = Layer(); stand(L, crown, 960, 960, 170, "kfk", box=(-1, -.2, 1, 1)); im = L.over(im, (.8, .7, .62), rim=(0, 3), rimc=(255, 220, 160)); im = dust(im, t, 860, 1080, (150, 118, 104), .5 * k, 60, 9); return vign(im, .6)


@scene(10)
def caravan(t):
    def b(): im = sky((78, 96, 138), (232, 170, 116), (255, 214, 146), (1350, 430, 60), clouds=.4, cloudc=(255, 214, 170), seed=211, horizon=.6); im = fill_below(im, ridge(W + 160, 640, 70, 211, 3), (206, 150, 104), (222, 166, 112)); return im
    im = view(bg("cr", b), 20 + t * 5); im = rays(im, 1320, 430, .2, t=t); im = fill_below(im, 720 + ridge(W + 400, 0, 60, 213, 3)[int(t * 14):int(t * 14) + W], (196, 136, 90), (170, 110, 74), .15, 3); L = Layer(); c = [[one(lambda p, i=i, k=k: camel(p, i / 16, [(158, 120, 76), (132, 96, 62), (176, 140, 96)][k], k != 1, dict(cloth=CLOTH[k * 2], hatc=(220, 206, 176)) if k == 1 else None), 150, ("cm", i, k), (-1.2, -.1, 1.4, 2.3)) for i in range(16)] for k in range(3)]
    for i in range(9): L.put(c[i % 3][int((t * .7 + i * .23) * 16) % 16], (i * 290 + t * 38) % 2600 - 300, 800 + 8 * sin(i))
    im = L.over(im, (.70, .56, .48), (226, 160, 110), .15, (-2, 2), (255, 224, 160), .8); im = dust(im, t, 760, 860, (232, 180, 126), .4, 50, 5); im = fill_below(im, 900 + ridge(W + 900, 0, 46, 215, 3)[int(t * 50):int(t * 50) + W], (142, 92, 62), (72, 44, 36), .25, 4); return vign(im, .45)


@scene(10)
def desert_army(t):
    """an army crosses a waterless desert, camels carry the water"""
    def b(): im = sky((150, 150, 150), (240, 206, 150), (255, 226, 166), (960, 200, 52), (255, 246, 216), 1.2, .25, (255, 236, 200), 221, .6); return fill_below(im, ridge(W + 160, 600, 60, 221, 3), (226, 182, 126), (214, 162, 106))
    im = view(bg("da", b), 20 + t * 5); L = Layer(); rows(L, t, crowd("muslim", 50, 6, 1), 640, 70, -100, W + 100, 9, .8, 222, jy=8); im = L.over(im, (.8, .68, .58), (236, 190, 136), .42); im = fill_below(im, 690 + ridge(W + 400, 0, 50, 223, 3)[int(t * 12):int(t * 12) + W], (214, 158, 104), (182, 124, 80), .15, 3); L = Layer(); c = [one(lambda p, i=i: camel(p, i / 16, (158, 120, 76), True), 170, ("cw", i), (-1.2, -.1, 1.4, 2.3)) for i in range(16)]; m = crowd("muslim", 165, 6, 1)
    for i in range(12): x = (i * 200 + t * 42) % 2500 - 200; L.put(c[int((t * .7 + i * .23) * 16) % 16] if i % 2 == 0 else m.get(i, (t * .9 + i * .3) % 1), x, 830 + (i % 3) * 8)
    im = L.over(im, (.66, .54, .46), (226, 170, 116), .1, (0, 2), (255, 236, 186), .6); im = dust(im, t, 760, 920, (236, 190, 134), .55, 90, 5); im = fill_below(im, 935 + ridge(W + 900, 0, 40, 225, 3)[int(t * 60):int(t * 60) + W], (170, 114, 74), (96, 60, 44), .25, 4); im = dust(im, t, 700, 1080, (240, 200, 146), .35, 240, 9); return vign(im, .4)


@scene(10)
def elephants(t):
    """war elephants in the line of battle"""
    def b(): im = sky((74, 70, 96), (196, 136, 104), (250, 200, 138), (1450, 420, 52), clouds=.7, cloudc=(200, 150, 130), seed=231, horizon=.6); im = fill_below(im, ridge(W + 160, 600, 100, 231), (136, 98, 92), (176, 122, 94)); return fill_below(im, ridge(W + 160, 670, 18, 233), (138, 94, 70), (150, 100, 72), .3)
    im = view(bg("el", b), 80); K = dict(cloth=(190, 120, 60), hat="turban", hatc=(190, 70, 50)); BX = (-1.6, -.2, 1.9, 3.3)
    for k, (y, px, n, sp, hz) in enumerate(((715, 78, 7, 10, .36), (800, 128, 5, 16, .18))): L = Layer(); e = [one(lambda p, i=i: elephant(p, i / 14, kit=K), px, ("el", px, i), BX) for i in range(14)]; rows(L, t, crowd("india", px * .62, 6, 1), y + 4, 18 - k * 5, -120, W + 120, sp, .9, 234 + k, True); [L.put(e[int((t * .55 + i * .27) * 14) % 14], (i * W * 1.25 / n - t * sp) % (W * 1.3) - 200, y, True) for i in range(n)]; im = L.over(im, (.70, .56, .50), (224, 160, 116), hz, (-2, 2), (255, 220, 150), .7); im = dust(im, t, y - 50, y + 50, (220, 160, 116), .55, 50, k)
    im = fill_below(im, 868 + ridge(W, 0, 10, 235, 4), (106, 70, 54), (44, 28, 28), .5, 4); L = Layer(); e = [one(lambda p, i=i: elephant(p, i / 20, kit=dict(K, trunk=.1)), 262, ("el", 262, i), BX) for i in range(20)]; L.put(e[int((t * .55) * 20) % 20], 1560 - 40 * t, 1040, True); L.put(e[int((t * .55 + .4) * 20) % 20], 640 - 40 * t, 1046, True); rows(L, t, crowd("india", 235, 6, 2, phases=16), 1050, 5, -200, W + 400, 44, .9, 239, True); im = L.over(im, (.52, .42, .40), rim=(-3, 3), rimc=(255, 216, 150), rimk=.95); im = dust(im, t, 900, 1080, (200, 140, 104), .5, 80, 7); return vign(im, .5)


@scene(10)
def temple_sea(t):
    hor = 700
    def b(): im = sky((70, 84, 130), (232, 150, 110), (255, 204, 136), (1420, 560, 66), clouds=.7, cloudc=(255, 180, 140), seed=241, horizon=.64); return lay(im, paint(lambda p: (temple(p, (182, 142, 104), 1)), 290, 760, 704), (.76, .64, .60), rim=(-4, 2), rimc=(255, 220, 150), rimk=.9)
    im = view(bg("ts", b), 20 + t * 5); im = rays(im, 1390 - t * 5, 560, .25, t=t); im = water(im, t, hor, (44, 64, 90), .72, 1390, (255, 210, 140), 1.0); X = np.arange(W); im = fill_below(im, 700 + 330 * np.clip((X - 560) / 900., 0, 1) ** .8 + ridge(W, 0, 10, 243, 5), (120, 88, 70), (44, 32, 34), .4, 4); L = Layer(); c = crowd("india", 140, 6, 5); k = [dict(cloth=[(226, 206, 166), (206, 110, 50), (190, 150, 90)][i % 3], hat=["bare", "turban"][i % 2], hatc=(210, 90, 50), weapon="none", shield=None) for i in range(6)]; key = "tsp"
    if key not in _C: _C[key] = Crowd(lambda p, ph, q: man(p, ph, q), k, 165, 14, BIG)
    [L.put(_C[key].get(i, (t * .7 + i * .3) % 1), 40 + i * 120 + t * 16, 800 + (i % 3) * 40) for i in range(6)]; im = L.over(im, (.52, .42, .42), rim=(-3, 2), rimc=(255, 210, 150), rimk=.9); birds(im, t, 330, 12, 4); return vign(zoom(im, 1 + .005 * t, .4, .6), .45)


@scene(10)
def temple_siege(t):
    hor = 690
    def b(): im = sky((44, 46, 70), (150, 96, 92), (236, 160, 112), (1450, 520, 54), clouds=.9, cloudc=(110, 80, 86), seed=251, horizon=.62); return lay(im, paint(lambda p: (temple(p, (160, 124, 96)), box(p, -1.9, 1.9, -.1, .34, (140, 110, 88)), [box(p, x - .14, x + .14, -.1, .52, (150, 118, 92)) for x in (-1.8, -.6, .6, 1.8)], arch(p, 0, -.1, .30, .36, (40, 28, 26))), 330, 1330, 760), (.62, .52, .50), (210, 140, 110), .1, (-4, 2), (255, 200, 140), .8)
    im = view(bg("tg", b), 60 + t * 4); im = fill_below(im, 780 + ridge(W, 0, 10, 253, 4), (116, 80, 62), (60, 40, 36), .4, 3); L = Layer(); c = crowd("india", 84, 6, 1, walk=0., phases=1); [L.put(c.get(i, 0), 740 + i * 90 - t * 4, 652, True) for i in range(12)]; im = L.over(im, (.55, .45, .44), (210, 140, 110), .12)
    for i in range(20): q = A(700 + i); u = (t * .5 + q.random()) % 1; s = 1 if i % 3 else -1; x = (120 + 1150 * u if s > 0 else 1300 - 1150 * u) + q.uniform(-90, 150); y = 880 - 1500 * u * (1 - u * .82) + q.uniform(-60, 60); a = math.atan2(-1500 * (1 - 1.64 * u), 1150 * s); cv2.line(im, (int(x), int(y)), (int(x - 40 * cos(a)), int(y - 40 * sin(a))), (24, 20, 24), 3, cv2.LINE_AA)
    L = Layer(); rows(L, t, crowd("muslim", 150, 6, 1, walk=1.2), 880, 11, -160, 1350, 44, 1.3, 254, jy=14); im = L.over(im, (.56, .45, .43), (200, 134, 104), .1, (-3, 2), (255, 204, 140), .8); im = dust(im, t, 790, 930, (206, 144, 110), .55, 70, 6); L = Layer(); c = crowd("muslim", 260, 6, 1, "rider", 1, gait="stand"); [L.put(c.get(i, 0), 160 + i * 430, 1040 + (i % 2) * 20) for i in range(4)]; im = L.over(im, (.36, .29, .31), rim=(-3, 2), rimc=(255, 200, 140), rimk=1.); return vign(im, .55)


@scene(10)
def tomb_doors(t):
    """soldiers in red coats take the doors from the old tomb"""
    def b(): im = sky((92, 116, 146), (206, 188, 160), (240, 214, 170), (380, 330, 40), clouds=.6, cloudc=(236, 226, 206), seed=261, horizon=.6); im = fill_below(im, ridge(W + 160, 590, 150, 261), (150, 132, 124), (186, 156, 124)); im = lay(im, paint(lambda p: (minaret(p, -1.9, 1.7, (176, 136, 98), .2), tomb(p)), 420, 1250, 820), (.92, .86, .80), rim=(3, 2), rimc=(255, 236, 200), rimk=.4); return fill_below(im, 815 + ridge(W + 160, 0, 6, 263, 4), (176, 138, 100), (110, 80, 60), .3, 3)
    im = view(bg("td", b), 60 + t * 3); L = Layer(); c = crowd("british", 175, 2, 1, walk=0., phases=1); [L.put(c.get(1 if i % 2 else 0, 0), x, 850) for i, x in enumerate((1010, 1090, 1430, 1510, 1590))]; im = L.over(im, (.8, .74, .7), (210, 186, 150), .1, (3, 2), (255, 236, 200), .5); X = 880 - 40 * t; L = Layer()
    def cart(p, q): p.c.save(); p.c.translate(0, .98); p.c.rotate(1.42); p.c.scale(.62, .62); doors(p); p.c.restore(); p.col((96, 66, 42)).poly([(-1.75, .56), (-1.75, .68), (.75, .68), (.75, .56)]); [(p.col((60, 40, 28)).ell(x, .34, .34), p.col((130, 100, 70)).ell(x, .34, .27), p.col((60, 40, 28)).ell(x, .34, .06), [p.line([(x, .34), (x + .3 * cos(a + q * TAU / 8), .34 + .3 * sin(a + q * TAU / 8))], .035, 0) for a in np.arange(0, TAU, TAU / 8)]) for x in (-1.2, .2)]
    live(L, cart, X + 300, 1010, 300, "tdc", -t, 8, .85, False, (-2.2, -.2, 1.6, 2.2)); w = crowd("british", 290, 2, 1, phases=16); [L.put(w.get(i, (t * .85 + i * .3) % 1), X - 420 - i * 150, 1012 + (i % 2) * 20, True) for i in range(3)]; [L.put(w.get(i, (t * .85 + i * .37) % 1), X + 640 + i * 160, 1016 + (i % 2) * 18, True) for i in range(3)]; im = L.over(im, (.74, .67, .62), rim=(3, 2), rimc=(255, 236, 200), rimk=.7); im = dust(im, t, 930, 1080, (214, 180, 138), .4, 40, 5); return vign(im, .45)


@scene(10)
def carved_doors(t):
    """close: the carved doors in moving light"""
    def b(): im = np.zeros((H, W + 160, 3), np.uint8); im[:] = (40, 52, 70); n = cv2.resize(noise(93, 1024, 1024, 5, 6), (W + 160, H)); im = np.clip(im * (.6 + .8 * n[..., None]), 0, 255).astype(np.uint8); return lay(im, paint(lambda p: (arch(p, 0, -.2, 1.9, 2.9, (120, 96, 74)), arch(p, 0, -.2, 1.66, 2.72, (50, 36, 30)), doors(p)), 400, 1040, 990))
    im = view(bg("cd", b), 80); x0 = 40 + 15 * t; y, x = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32); f = .92 + .08 * sin(t * 9) * sin(t * 5); m = np.clip(1.25 - np.hypot(x - x0 - 20, y - 60) / 120, .16, 1.2) * f; im = np.clip(im * cv2.resize(m, (W, H))[..., None] * np.array([.70, .88, 1.05], np.float32), 0, 255).astype(np.uint8); im = fire(im, t, (x0 + 20) * 8, 560, 70, 150, 4, 1.15, .8); cv2.line(im, (int((x0 + 20) * 8), 555), (int((x0 + 20) * 8) + 30, 900), (22, 34, 52), 20, cv2.LINE_AA); return vign(zoom(im, 1.05 + .012 * t, .5, .5), .6)


@scene(10)
def captives(t):
    """prisoners are led away"""
    def b(): im = sky((60, 58, 78), (150, 112, 104), (226, 172, 130), (520, 470, 44), clouds=.9, cloudc=(140, 110, 108), seed=271, horizon=.6); im = fill_below(im, ridge(W + 160, 620, 70, 271), (116, 90, 88), (150, 110, 90)); return im
    im = view(bg("cp", b), 20 + t * 5); im = fill_below(im, 740 + ridge(W, 0, 12, 273, 4), (128, 90, 70), (52, 36, 34), .4, 3); L = Layer(); key = "cpt"
    if key not in _C: _C[key] = Crowd(lambda p, ph, q: man(p, ph, q, .55), kits("folk", 6, 3), 250, 16, BIG)
    X = [(i * 205 + t * 34) % 2700 - 300 for i in range(13)]
    for i, x in enumerate(X): L.put(_C[key].get(i, (t * .62 + i * .29) % 1), x, 960 + (i % 3) * 16)
    im = L.over(im, (.46, .38, .38), rim=(3, 2), rimc=(255, 206, 150), rimk=.8)
    for i, x in enumerate(X):
        if -200 < x < W + 100: a = (int(x + 26), int(960 + (i % 3) * 16 - 130)); b_ = (int(x + 231), int(960 + ((i + 1) % 3) * 16 - 130)); pts = [(a[0] + (b_[0] - a[0]) * u, a[1] + (b_[1] - a[1]) * u + 34 * sin(pi * u)) for u in np.linspace(0, 1, 12)]; cv2.polylines(im, [np.array(pts, np.int32)], False, (40, 44, 52), 5, cv2.LINE_AA)
    L = Layer(); c = crowd("muslim", 235, 6, 1, "rider", 14, gait="walk"); [L.put(c.get(i, (t * .7 + i * .4) % 1), (i * 900 + 500 + t * 40) % 2700 - 300, 1056) for i in range(3)]; im = L.over(im, (.36, .29, .30), rim=(3, 2), rimc=(255, 206, 150), rimk=1.); im = dust(im, t, 860, 1080, (190, 142, 112), .4, 60, 6); return vign(im, .6)


@scene(10)
def funeral(t):
    """camels with gold come in at one gate, a funeral goes out"""
    def b(): im = sky((70, 74, 104), (178, 134, 120), (240, 192, 144), (1500, 470, 48), clouds=.9, cloudc=(180, 144, 134), seed=281, horizon=.6); im = lay(im, paint(lambda p: city(p, (168, 130, 102), 31, 0, "east", 6), 300, 1040, 780), (.74, .66, .62), (220, 170, 136), .25); return fill_below(im, 775 + ridge(W + 160, 0, 6, 283, 4), (156, 116, 86), (84, 58, 48), .3, 3)
    im = view(bg("fn", b), 20 + t * 4); L = Layer(); c = [one(lambda p, i=i: camel(p, i / 16, (158, 120, 76), True), 130, ("cw2", i), (-1.2, -.1, 1.4, 2.3)) for i in range(16)]; [L.put(c[int((t * .6 + i * .3) * 16) % 16], 40 + i * 230 + t * 22, 850) for i in range(4)]; im = L.over(im, (.62, .53, .50), (214, 160, 124), .14, (-2, 2), (255, 220, 170), .7); L = Layer(); key = "fnm"
    if key not in _C: _C[key] = Crowd(lambda p, ph, q: man(p, ph, q, .55, "raise" if q.get("up") else "walk"), [dict(cloth=(214, 204, 184), hatc=(236, 232, 222), weapon="none", shield=None, up=i < 3) for i in range(6)], 270, 16, BIG)
    X = 1500 - 30 * t; [L.put(_C[key].get(3 + i % 3, (t * .6 + i * .27) % 1), X - 420 + i * 150, 975, True) for i in range(8)]; stand(L, lambda p: (p.grad(-1.2, 0, 1.2, 0, (130, 92, 60), (170, 126, 84)).poly([(-1.25, -.02), (-1.25, .06), (1.25, .06), (1.25, -.02)]), p.grad(0, .4, 0, 0, (60, 104, 84), (34, 66, 56)).blob([(-1.0, .05), (-.96, .24), (-.5, .33), (.4, .33), (.92, .22), (.98, .05)], .7), p.col((214, 180, 104)).line([(-.98, .10), (0, .12), (.97, .10)], .025)), X, 1040 - 305 + 3 * sin(t * 4), 270, "fnb", box=(-1.4, -.2, 1.4, .6)); [L.put(_C[key].get(i % 3, (t * .6 + i * .31) % 1), X - 300 + i * 200, 1040, True) for i in range(4)]; im = L.over(im, (.52, .45, .45), rim=(-3, 2), rimc=(255, 220, 170), rimk=.85); return vign(zoom(im, 1 + .006 * t, .6, .7), .55)


@scene(10)
def port_fort(t):
    """a fortress by the sea with ships in its harbour"""
    hor = 660
    def b(): im = sky((74, 104, 146), (206, 176, 146), (252, 212, 156), (480, 470, 46), clouds=.6, cloudc=(255, 226, 190), seed=291, horizon=.6); X = np.arange(W + 160); im = fill_below(im, 662 - 190 * np.exp(-((X - 1420) / 520.) ** 4) + ridge(W + 160, 0, 8, 293, 5), (134, 112, 100), (120, 94, 80), .35, 3); return lay(im, paint(lambda p: castle(p, (176, 142, 108), 0, 7), 250, 1420, 482), (.88, .80, .74), (220, 186, 150), .1, (3, 2), (255, 232, 190), .5)
    im = view(bg("pf", b), 30 + t * 4); im = water(im, t, hor, (36, 78, 94), .6, 450, (255, 226, 170)); L = Layer(); [live(L, lambda p, q, i=i: ship(p, q * TAU, [(222, 200, 158), (190, 96, 62)][i % 2], 6 if i < 2 else 3, i < 2, i >= 2, seed=60 + i), x, y + 4 * sin(t + i), px, ("pf", i), t, 10, 5.7, box=(-1.7, -.6, 1.8, 2.7)) for i, (x, y, px) in enumerate(((330 + 12 * t, 860, 175), (930 + 9 * t, 780, 120), (1330, 730, 90), (1590, 745, 98), (1130, 725, 76)))]; im = L.over(im, (.78, .70, .64), (200, 176, 150), .06, (3, 2), (255, 228, 176), .7); birds(im, t, 260, 12, 5); return vign(zoom(im, 1 + .004 * t), .42)


@scene(10)
def mountain(t):
    """Jabal Tariq, clouds move fast over the rock"""
    hor = 740
    def b(): return sky((70, 110, 160), (180, 180, 180), (255, 220, 170), (300, 420, 50), clouds=0, seed=301, horizon=.66)
    im = view(bg("mt", b), 60); n = cv2.resize(roll(noise(94, 1024, 512, 3, 7), t * 26, 0, W // 2, 380), (W, 760)); q = np.clip((n - .50) * 3, 0, 1).astype(np.float32); im[:760] = mixc(im[:760], q * .75, (255, 240, 220)); r = rock(W, 330, 170, 742); im = fill_below(im, r, (112, 100, 104), (146, 124, 108), .55, 4); y, x = np.mgrid[0:H, 0:W].astype(np.float32) if "mtg" not in _B else _B["mtg"]; _B["mtg"] = (y, x); m = np.clip((roll(noise(95, 1024, 512, 6, 6), t * 34, 0, W, H).astype(np.float32) - .45) * 2.6, 0, 1) * np.exp(-((y - r[None, :] - 40) / 80.) ** 2); im = mixc(im, m * .7, (250, 238, 224)); im = water(im, t, hor, (34, 84, 104), .6, 240, (255, 230, 180)); L = Layer(); [stand(L, lambda p, i=i: ship(p, i, seed=i), (i * 520 + 100 + t * 9) % 2200 - 100, 830 + i % 2 * 60, 62 + i % 2 * 30, ("mts", i), box=(-1.7, -.6, 1.8, 2.7)) for i in range(4)]; im = L.over(im, (.8, .74, .7), (210, 200, 190), .15); return vign(zoom(im, 1 + .005 * t, .5, .5), .42)


@scene(10)
def village(t):
    """old mud-brick town of North Africa / Khorasan, horsemen come home"""
    def b():
        im = sky((84, 116, 158), (226, 186, 146), (255, 220, 166), (420, 420, 48), clouds=.45, cloudc=(255, 232, 200), seed=311, horizon=.6); im = fill_below(im, ridge(W + 160, 560, 200, 311), (156, 126, 124), (196, 150, 118)); r = A(5)
        def d(p): [box(p, x - w / 2, x + w / 2, 0, h, dk((190, 134, 88), k)) for x, w, h, k in ((-1.7, .7, .7, .8), (-.9, .6, 1.15, .85), (0, .8, .95, .9), (.8, .55, 1.3, .86), (1.6, .8, .8, .8), (-1.3, .8, .5, 1.), (-.4, .7, .62, 1.02), (.5, .8, .52, 1.04), (1.3, .7, .6, .98))]; [arch(p, r.uniform(-1.9, 1.9), r.uniform(.1, .7), .06, .13, (74, 46, 32)) for _ in range(34)]
        im = lay(im, paint(d, 340, 1150, 770), (.92, .84, .76), (230, 180, 140), .1, (3, 2), (255, 232, 180), .5); return fill_below(im, 765 + ridge(W + 160, 0, 8, 313, 4), (190, 142, 100), (120, 82, 60), .3, 3)
    im = view(bg("vl", b), 20 + t * 5); L = Layer(); [stand(L, lambda p, i=i: palm(p, i), x - t * 3, 800, h, ("pl", i), box=(-.8, -.05, .8, 1.6)) for i, (x, h) in enumerate(((230, 260), (330, 210), (640, 230), (1780, 280)))]; rows(L, t, crowd("folk", 110, 6, 2), 815, 8, -80, W + 80, 18, .8, 314); im = L.over(im, (.76, .66, .60), (226, 180, 136), .12, (3, 2), (255, 228, 176), .6); L = Layer(); c = crowd("muslim", 270, 6, 1, "rider", 16, gait="walk"); [L.put(c.get(i, (t * .65 + i * .37) % 1), (i * 620 + t * 52) % 2600 - 350, 1000 + (i % 2) * 24) for i in range(4)]; im = L.over(im, (.60, .50, .46), rim=(3, 2), rimc=(255, 228, 176), rimk=.85); im = dust(im, t, 900, 1080, (220, 170, 126), .4, 70, 6); return vign(im, .45)


@scene(10)
def night_camp(t):
    def b(): im = sky(NIGHT["top"], NIGHT["mid"], (90, 76, 100), (1450, 200, 44), MOON, .6, .4, (80, 88, 130), 321, .6, 1.); return fill_below(im, ridge(W + 160, 600, 80, 321), (30, 32, 54), (30, 28, 44))
    im = view(bg("nc", b), 20 + t * 3); r = A(8)
    for k, (y, px, n) in enumerate(((650, 60, 17), (720, 100, 11), (820, 165, 7))):
        L = Layer(); [stand(L, lambda p, q=q: tent(p, [(170, 140, 104), (150, 110, 90), (130, 120, 104)][q]), (i + r.uniform(.2, .8)) / n * W, y + r.uniform(-8, 8), px, ("tn", q), box=(-.7, -.05, .7, 1.)) for i in range(n) for q in [i % 3]]; im = L.over(im, (.36, .30, .34), (60, 54, 80), .3 - .1 * k, (0, -2), (255, 140, 60), .35); [fire(im, t + i + k, (i + .5) / (n // 2) * W + r.uniform(-60, 60), y + 14, px // 2, int(px * .75), i + k * 9, 1., .8) for i in range(n // 2)]
        im = fill_below(im, y + 20 + ridge(W, 0, 6, 323 + k, 4), (34, 28, 40), (18, 15, 24), .3, k) if k == 2 else im
    L = Layer(); c = crowd("muslim", 260, 6, 1, walk=0., phases=1); [L.put(c.get(i, 0), x, 1020, f) for i, (x, f) in enumerate(((560, 0), (700, 0), (1180, 1), (1330, 1), (1700, 1)))]; im = L.over(im, (.28, .21, .22), rim=(0, -3), rimc=(255, 150, 70), rimk=.7); im = fire(im, t, 940, 1040, 210, 300, 3, 1.15, 1.2); _.sp3.draw(im, t); return vign(zoom(im, 1 + .005 * t, .5, .7), .6)


class _:
    sp = Sparks(150, 100, 1850, 620, 3, 190, 3.4, 46); sp2 = Sparks(170, 60, 1880, 760, 5, 210, 3.6, 50); sp3 = Sparks(40, 890, 990, 960, 6, 170, 2.6, 20)
    @staticmethod
    def ban(px):
        k = ("ban", px)
        if k not in _C: _C[k] = Crowd(lambda p, ph, f: man(p, ph, dict(cloth=CLOTH[3], weapon="banner", shield=None, flag=f)), [(150, 40, 36), (206, 178, 120), (40, 66, 62)], px, 12, BIG)
        return _C[k]


# ================================================================== run
def frame(name, t): return SC[name][1](t)[:H, :W]


def make(name, crf=27):
    OUT.mkdir(exist_ok=True); sec, f = SC[name]; p = ffmpeg_out(OUT / f"{name}.mp4", crf)
    for i in range(int(sec * FPS)): p.stdin.write(frame(name, i / FPS)[..., ::-1].tobytes())
    p.stdin.close(); p.wait(); print(name, round((OUT / f"{name}.mp4").stat().st_size / 1e6, 1), "MB", flush=True)


if __name__ == "__main__":
    c = sys.argv[1] if len(sys.argv) > 1 else "list"; cv2.setNumThreads(1)
    if c == "list": print(*SC)
    elif c == "still": cv2.imwrite(sys.argv[4], frame(sys.argv[2], float(sys.argv[3])))
    else: [make(n) for n in (sys.argv[2:] or list(SC))]
