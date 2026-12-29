"""PEN SCENES OF tk019 (the time of Hazrat Umar): ONLY places and things, never a person. Use: python hand.py sheet x.jpg NAME | make NAME"""
from hand import *
from hand import _Flip, _B2, _
MUD, PAPERC, IRON = (206, 176, 132), (240, 226, 192), (84, 82, 88)


def still(key, draw, bg=SKYC):
    if key not in _B2: _B2[key] = base(draw, bg)
    return _B2[key].copy()


def names(*W_):
    """words written on the drawing after the ink: (urdu, english, x, y, colour, size, from second)"""
    def f(im, t):
        from PIL import Image, ImageDraw
        import v2
        L = tuple(i for i, w in enumerate(W_) if t >= w[6]); k = ("nm", id(W_), L)
        if not L: return im
        if k not in _B2:
            o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
            for i in L:
                ur, en, x, y, c, s, _t = W_[i]; c = {"red": (140, 34, 28, 255), "blue": (34, 60, 112, 255), "ink": (40, 28, 24, 255), "green": (52, 84, 50, 255)}[c]
                if ur: v2.draw_c(d, ur, v2.urdu(s), x, y, c, True, stroke=0)
                if en: v2.draw_c(d, en, v2.latin(int(s * .42)), x, y + (s * 1.95 if ur else 0), c, False, stroke=0)
            _B2[k] = np.asarray(o)[..., [2, 1, 0, 3]].astype(np.float32)
        q = _B2[k]; a = q[..., 3:] / 255; return np.clip(im * (1 - a) + q[..., :3] * a, 0, 255).astype(np.uint8)
    return f


def both(*F):
    def f(im, t):
        for g in F: im = g(im, t)
        return im
    return f


def wall(p, c=MUD, floor=800, seed=3):
    """a room of mud brick: cracks, straw, floor"""
    r = A(seed); p.grad(0, 0, W, 0, dk(c, 1.12), dk(c, .92)).poly([(0, 0), (W, 0), (W, floor), (0, floor)]); p.col(dk(c, .70))
    for _i in range(16):
        x, y = r.uniform(40, W - 40), r.uniform(20, floor - 160); P = [(x, y)]
        for _j in range(5): P.append((P[-1][0] + r.uniform(-26, 26), P[-1][1] + r.uniform(12, 34)))
        p.line(P, r.uniform(2, 4), 0)
    p.col(dk(c, .84)); [p.line([(x, y), (x + r.uniform(-22, 22), y + r.uniform(-7, 7))], 2.6, 0) for x, y in zip(r.uniform(0, W, 190), r.uniform(0, floor, 190))]
    p.grad(0, floor, 0, H, dk(c, .90), dk(c, .70)).poly([(0, floor), (W, floor), (W, H), (0, H)]); p.col(dk(c, .55)).line([(0, floor), (W, floor)], 7, 0)


def oil_lamp(p, x, y, s=1.):
    p.grad(x - 90 * s, y - 40 * s, x + 90 * s, y + 40 * s, (196, 130, 82), (120, 72, 46)).blob([(x - 96 * s, y), (x - 80 * s, y - 34 * s), (x - 20 * s, y - 44 * s), (x + 40 * s, y - 34 * s), (x + 110 * s, y - 26 * s), (x + 132 * s, y - 10 * s), (x + 80 * s, y + 20 * s), (x + 20 * s, y + 38 * s), (x - 50 * s, y + 34 * s)]); p.col((92, 54, 36)).ell(x - 16 * s, y - 36 * s, 34 * s, 9 * s); p.line([(x - 90 * s, y - 14 * s), (x - 134 * s, y - 34 * s), (x - 130 * s, y + 8 * s), (x - 88 * s, y + 14 * s)], 11 * s, .8)


def flame(p, x, y, s, t, k=1.):
    if k <= .03: return
    w = 7 * sin(t * 11) + 5 * sin(t * 17); p.col((240, 150, 50)).blob([(x - 19 * s * k, y), (x - 21 * s * k, y - 38 * s * k), (x + w * s, y - 112 * s * k), (x + 21 * s * k, y - 38 * s * k), (x + 19 * s * k, y)]); p.col((255, 232, 150)).blob([(x - 9 * s * k, y - 4 * s), (x - 10 * s * k, y - 30 * s * k), (x + w * .6 * s, y - 72 * s * k), (x + 10 * s * k, y - 30 * s * k), (x + 9 * s * k, y - 4 * s)])


def tongues(p, x, y, w, h, t, seed=0):
    """a fire painted after the ink filter, so it stays orange also at night"""
    r = A(seed); n = max(3, int(w / 34)); K = [(x + (i / (n - 1) - .5) * w * .86, r.uniform(.62, 1.) * (1 - abs(i / (n - 1) - .5) * .9), r.uniform(0, 6)) for i in range(n)]
    for k, c in ((1., (206, 84, 34)), (.74, (240, 150, 48)), (.44, (255, 226, 140))):
        for X, q, a in K: hh = h * q * k * (.86 + .14 * sin(t * 9 + a)); b = w / n * .95 * k; d = b * .5 * sin(t * 6 + a); p.col(c).blob([(X - b, y), (X - b * 1.04, y - hh * .34), (X - b * .3 + d * .4, y - hh * .66), (X + d, y - hh), (X + b * .5 + d * .4, y - hh * .58), (X + b * 1.04, y - hh * .3), (X + b, y)])


def sack(p, x, y, s=1., c=(222, 204, 166), tie=True, seed=0):
    """a full sack standing on the ground (x = middle, y = ground)"""
    r = A(seed); p.grad(x - 130 * s, 0, x + 130 * s, 0, dk(c, 1.08), dk(c, .70)).blob([(x - 118 * s, y), (x - 140 * s, y - 96 * s), (x - 116 * s, y - 212 * s), (x - 44 * s, y - 268 * s), (x + 44 * s, y - 268 * s), (x + 116 * s, y - 212 * s), (x + 140 * s, y - 96 * s), (x + 118 * s, y)], .9)
    p.col(dk(c, .62)); [p.line([(x + q * s, y - 250 * s), (x + q * 1.9 * s, y - 180 * s), (x + q * 2.2 * s, y - 120 * s)], 4 * s) for q in (-36, -12, 14, 38)]; [p.line([(x + a * s, y - b * s), (x + (a + 24) * s, y - (b - 5) * s)], 2.4 * s, 0) for a, b in zip(r.uniform(-110, 80, 22), r.uniform(16, 150, 22))]
    if tie: p.col(c).blob([(x - 52 * s, y - 262 * s), (x - 74 * s, y - 322 * s), (x - 20 * s, y - 306 * s), (x + 24 * s, y - 330 * s), (x + 70 * s, y - 312 * s), (x + 50 * s, y - 262 * s)]); p.col((112, 78, 48)).line([(x - 52 * s, y - 262 * s), (x, y - 254 * s), (x + 52 * s, y - 262 * s)], 13 * s)
    else: p.col((246, 240, 226)).ell(x, y - 266 * s, 74 * s, 24 * s); p.col(dk(c, .8)).line([(x - 76 * s, y - 268 * s), (x - 30 * s, y - 248 * s), (x + 30 * s, y - 248 * s), (x + 76 * s, y - 268 * s)], 10 * s)


def coin(p, x, y, r=20, c=(216, 170, 74)): p.col(dk(c, .55)).ell(x, y + r * .22, r, r * .46); p.col(c).ell(x, y, r, r * .46); p.col(dk(c, .7)).ell(x, y, r * .62, r * .26); p.col(c).ell(x, y, r * .5, r * .2)
def heap(p, x, y, w, h, n=90, seed=1, r=20, c=(216, 170, 74)): q = A(seed); P = sorted([(q.normal(0, .34), q.random()) for _i in range(n)], key=lambda v: -v[1]); [coin(p, x + u * w, y - max(0, (1 - abs(u) * 1.5)) * h * v, r, dk(c, q.uniform(.85, 1.15))) for u, v in P]


def adobe(p, x, y, w, h, c=MUD, seed=0, palms=False):
    """low mud house of old Medina (x = left, y = ground)"""
    r = A(seed); p.grad(x, 0, x + w, 0, dk(c, 1.10), dk(c, .80)).poly([(x, y), (x + 4, y - h), (x + w - 4, y - h), (x + w, y)]); p.col(dk(c, .62)).line([(x - 6, y - h), (x + w + 6, y - h)], 9, 0); p.col((108, 78, 50)); [p.ell(x + q, y - h + 22, 6) for q in np.arange(24, w - 10, 38)]
    dx = x + w * r.uniform(.3, .6); p.col((74, 52, 38)).poly([(dx, y), (dx, y - h * .56), (dx + w * .2, y - h * .56), (dx + w * .2, y)]); p.col((90, 66, 46)).poly([(x + w * .78, y - h * .6), (x + w * .78, y - h * .78), (x + w * .88, y - h * .78), (x + w * .88, y - h * .6)]); p.col(dk(c, .74)); [p.line([(a, b), (a + 20, b)], 2.6, 0) for a, b in zip(r.uniform(x + 8, x + w - 30, 9), r.uniform(y - h * .9, y - 8, 9))]


def palmy(L, x, y, px, seed=0): stand(L, lambda p: palm(p, seed), x, y, px, ("pm", seed), box=(-.8, -.05, .8, 1.7))


# ------------------------------------------------------------------ the scenes
@hand()
def medina(t):
    """a small mud town between palms, bare hills behind"""
    def b(p):
        hills(p, 470, 150, 12, (206, 186, 160)); hills(p, 560, 70, 15, (216, 196, 164)); ground(p, 640, SAND, 8, 13); r = A(4)
        for row, (y, h, n, k) in enumerate(((672, 84, 12, .86), (742, 112, 10, .95), (836, 150, 8, 1.05))):
            x = -40 + row * 30
            for i in range(n): w = r.uniform(120, 200) * (1 + row * .28); adobe(p, x, y + r.uniform(-8, 8), w, h * r.uniform(.8, 1.2), dk(MUD, k * r.uniform(.94, 1.06)), int(r.integers(99))); x += w + r.uniform(4, 60)
    im = still("medina", b, (240, 232, 212)); L = Layer()
    for i, (x, y, s) in enumerate(((110, 700, 200), (330, 712, 230), (800, 700, 210), (1230, 706, 230), (1500, 700, 200), (1790, 716, 250), (60, 990, 420), (1860, 1000, 440), (1700, 960, 330))): palmy(L, x, y, s, i)
    im = L.over(im); im = puff(im, 930 + 30 * t, 560 - 6 * t, 26 + 5 * t, .5 - .04 * t, 3, (226, 220, 210)); birds(im, t, 200, 9, 5); return im


def _mq(p, t):
    k = 1 - soft(t, 6.0, 6.6); x = 960 + 7 * sin(t * 1.1); flame(p, x + 82, 352, 1.0, t, k)


@hand(post=ink_over(_mq))
def mosque_dawn(t):
    """the first mosque: trunks of palm trees, roof of leaves, a lamp - and the lamp goes out"""
    def b(p):
        p.col((226, 206, 168)).poly([(0, 0), (W, 0), (W, H), (0, H)]); p.col((214, 190, 148)).poly([(560, 250), (1360, 250), (1360, 720), (560, 720)]); p.grad(0, 720, 0, H, (214, 188, 142), (178, 146, 102)).poly([(560, 720), (1360, 720), (W, H), (0, H)]); r = A(9)
        p.col((186, 150, 100)); [p.line([(560 - 560 * k + 0, 720 + 360 * k), (1360 + 560 * k, 720 + 360 * k)], 3 + 3 * k, 0) for k in (.06, .15, .28, .46, .70)]
        for i in range(-6, 7): p.line([(960 + i * 66, 720), (960 + i * 260, H)], 3, 0)                      # mats of palm leaves
        p.col((150, 112, 74)).poly([(0, 0), (W, 0), (1360, 250), (560, 250)]); p.col((112, 128, 76))
        for _i in range(420): k = r.random() ** .7; x = 960 + r.uniform(-1, 1) * (400 + 560 * k); y = 250 - 250 * k; a = r.uniform(-.5, .5); p.col(dk((126, 136, 84), r.uniform(.7, 1.2))).line([(x, y), (x + 60 * cos(a) * (.4 + k), y + 24 * sin(a) + 7)], 3 + 3 * k, 0)
        p.col(dk(MUD, .7)).line([(560, 250), (560, 720), (1360, 720), (1360, 250), (560, 250)], 7, 0)
        for s in (-1, 1):
            for k in (.10, .36, .82):
                x = 960 + s * (430 + 560 * k * .9); y0, y1 = 250 - 250 * k, 720 + 360 * k; w = 24 + 46 * k; p.grad(x - w, 0, x + w, 0, (166, 122, 80), (104, 72, 48)).poly([(x - w, y1), (x - w * .8, y0), (x + w * .8, y0), (x + w, y1)]); p.col((84, 58, 40)); [p.line([(x - w * .94, y), (x, y + w * .34), (x + w * .94, y)], 3 + 3 * k, 0) for y in np.arange(y0 + 14, y1, 26 + 30 * k)]
        p.col((196, 168, 124)).poly([(860, 720), (860, 480), (900, 420), (960, 396), (1020, 420), (1060, 480), (1060, 720)]); p.col(dk(MUD, .62)).line([(860, 720), (860, 480), (900, 420), (960, 396), (1020, 420), (1060, 480), (1060, 720)], 7, .5)
    im = still("mqd", b); k = 1 - soft(t, 6.0, 6.6); im = np.clip(im.astype(np.float32) * (.66 + .34 * k), 0, 255).astype(np.uint8)
    def d(p):
        x = 960 + 7 * sin(t * 1.1); p.col((70, 54, 42)).line([(960, 120), (x, 300)], 5, 0).line([(x, 300), (x - 52, 352)], 4, 0).line([(x, 300), (x + 52, 352)], 4, 0); oil_lamp(p, x, 372, .66)
    im = on(im, full(d))
    if t > 6.3: q = t - 6.3; [im := puff(im, 1045 + 26 * sin(q * 2 + j), 330 - 58 * q - 26 * j, 14 + 9 * q, .55 - .13 * q, 40 + j, (150, 146, 142)) for j in range(3)]
    return im


@hand()
def dagger(t):
    """a dagger with two blades, the handle in the middle"""
    def b(p):
        r = A(5); p.grad(0, 0, W, H, (214, 190, 152), (180, 150, 110)).poly([(0, 0), (W, 0), (W, H), (0, H)]); p.col((166, 134, 94)); [p.line([(0, y), (W, y + 26)], 4, 0) for y in np.arange(-20, H, 98)]; p.col((184, 154, 112)); [p.line([(x, y), (x + r.uniform(60, 220), y + 5)], 2.6, 0) for x, y in zip(r.uniform(0, W, 110), r.uniform(0, H, 110))]
        p.grad(300, 300, 1600, 900, (150, 54, 46), (98, 32, 30)).blob([(230, 380), (520, 250), (960, 290), (1420, 220), (1700, 380), (1650, 720), (1720, 880), (1300, 870), (900, 930), (440, 860), (250, 760), (290, 560)]); p.col((84, 26, 26)); [p.line(P, 7) for P in ([(330, 420), (560, 520), (620, 700)], [(1500, 330), (1380, 460), (1460, 640)], [(520, 840), (760, 760), (1040, 830)], [(960, 320), (1040, 400), (1220, 410)])]
    im = still("dgr", b); c0 = (206, 212, 220)
    def d(p):
        c = p.c; c.save(); c.translate(960, 580); c.rotate(-.16)
        for s in (-1, 1):
            c.save(); c.scale(s, 1); p.col((58, 24, 22)).poly([(110, 34), (520, 44), (700, 30), (520, -26), (110, -30)]); p.grad(0, -52, 0, 52, dk(c0, 1.1), dk(c0, .72)).poly([(108, -46), (500, -52), (640, -26), (720, 0), (640, 26), (500, 52), (108, 46)]); p.col(dk(c0, .55)).line([(110, 0), (700, 0)], 6, 0).line([(108, -46), (500, -52), (640, -26), (720, 0), (640, 26), (500, 52), (108, 46)], 5, 0); p.grad(0, -70, 0, 70, (206, 160, 80), (130, 88, 40)).blob([(84, -84), (122, -80), (128, 0), (122, 80), (84, 84), (92, 0)]); c.restore()
        p.grad(0, -40, 0, 40, (120, 78, 48), (66, 42, 28)).poly([(-96, -36), (96, -36), (96, 36), (-96, 36)]); p.col((44, 28, 20)); [p.line([(x, -36), (x + 18, 36)], 6, 0) for x in range(-90, 80, 24)]
        q = (t * .42) % 1.5 - .25
        for s in (-1, 1): x = s * (120 + 560 * q); (p.col((255, 255, 255)).poly([(x - 16, -46), (x + 16, -46), (x + 34, 44), (x + 4, 44)]) if 0 < q < .9 else None)
        c.restore()
    return on(im, full(d))


@hand()
def rock_writing(t):
    """a red rock in the desert; letters are scratched into it one after another"""
    def b(p):
        hills(p, 420, 120, 22, (214, 178, 140)); ground(p, 760, SAND, 10, 23); r = A(24); R = [(300, 900), (250, 620), (330, 360), (560, 200), (900, 150), (1290, 190), (1560, 330), (1690, 600), (1660, 900), (1200, 960), (700, 960)]
        p.grad(300, 200, 1650, 900, (212, 146, 104), (150, 88, 62)).blob(R, .8); p.col((112, 62, 44)); [p.line(P, 9, .6) for P in ([(330, 380), (420, 470), (400, 640), (470, 800)], [(1290, 200), (1380, 330), (1540, 380)], [(1660, 600), (1560, 700), (1590, 860)], [(560, 210), (640, 260), (760, 250)])]
        p.col((170, 104, 74)); [p.line([(x, y), (x + r.uniform(20, 70), y + r.uniform(-10, 14))], 3, 0) for x, y in zip(r.uniform(330, 1560, 170), r.uniform(250, 920, 170))]
        for x, y, s in ((150, 960, 90), (1800, 930, 120), (1720, 1010, 70), (420, 1010, 60)): p.grad(x - s, y - s, x + s, y, (204, 140, 100), (136, 82, 58)).blob([(x - s, y), (x - s * .8, y - s * .6), (x, y - s * .8), (x + s * .8, y - s * .5), (x + s, y)])
    return still("rkw", b, (242, 232, 212))


def _kufi(p, t):
    """straight, simple strokes like the oldest Arabic writing (a drawing, not a copy of the stone)"""
    r = A(31); G = []; x = 1380
    for row in range(4):
        x = 1400 - row * 26; y = 430 + row * 112
        while x > 560 + row * 14:
            k = int(r.integers(6)); w = r.uniform(44, 86); G.append({0: [[(x, y), (x - w, y)], [(x, y), (x, y - 64)]], 1: [[(x, y - 74), (x, y)]], 2: [[(x, y), (x - w, y), (x - w, y - 30), (x - w * .4, y - 30), (x - w * .4, y)]], 3: [[(x, y - 26), (x, y), (x - w, y)], [(x - w, y), (x - w, y - 70)]], 4: [[(x, y), (x - w * .6, y), (x - w * .6, y + 32), (x - w, y + 32)]], 5: [[(x, y - 28), (x - w * .3, y), (x - w * .6, y - 28), (x - w, y)]]}[k]); x -= w + r.uniform(12, 34)
    n = len(G) * min(1, t / 7.5); [p.col((250, 232, 206)).line([(a + 3, b + 4) for a, b in P], 11, 0) for g in G[:int(n)] for P in g]; [p.col((66, 30, 22)).line(P, 8, 0) for g in G[:int(n)] for P in g]


HD["rock_writing"] = (rock_writing, False, ink_over(_kufi))


@hand()
def empty_house(t):
    """the house of the ruler: a patched shirt on a peg, a mat, dates, a jar - no throne"""
    def b(p):
        wall(p, (214, 186, 144), 790, 8); r = A(2); p.col((250, 244, 222)).poly([(1360, 150), (1540, 150), (1540, 360), (1360, 360)]); p.col((92, 66, 46)).line([(1360, 150), (1540, 150), (1540, 360), (1360, 360), (1360, 150)], 16, 0).line([(1450, 150), (1450, 360)], 10, 0).line([(1360, 255), (1540, 255)], 10, 0); p.col((244, 232, 200)).poly([(1360, 370), (1540, 370), (1130, 1000), (760, 1000)])
        p.col((84, 58, 38)).line([(560, 214), (560, 186)], 22, 0).ell(560, 196, 17); q = (226, 214, 186); p.grad(360, 0, 800, 0, dk(q, 1.04), dk(q, .74)).poly([(540, 226), (580, 226), (640, 250), (800, 380), (740, 460), (660, 396), (690, 760), (430, 760), (460, 396), (380, 460), (320, 380), (480, 250)]); p.col(dk(q, .5)).line([(520, 228), (560, 262), (600, 228)], 7).line([(560, 262), (560, 330)], 5, 0); [p.line([(x, 480), (x + d, 750)], 5) for x, d in ((500, -14), (560, 4), (620, 20))]
        for i, (x, y, w, h, c) in enumerate(((460, 300, 62, 54, (190, 150, 96)), (590, 296, 56, 60, (156, 118, 78)), (380, 372, 50, 44, (128, 104, 84)), (706, 366, 54, 46, (196, 160, 110)), (490, 420, 70, 60, (170, 132, 88)), (610, 440, 60, 66, (128, 100, 74)), (450, 540, 58, 62, (206, 170, 118)), (560, 530, 66, 56, (146, 110, 76)), (640, 600, 50, 60, (184, 144, 96)), (470, 650, 64, 58, (134, 104, 80)), (580, 664, 60, 60, (196, 156, 104)), (540, 610, 34, 34, (110, 84, 64)))): p.col(c).poly([(x, y), (x + w, y + 4), (x + w - 3, y + h), (x + 4, y + h - 3)]); p.col((60, 42, 32)); [p.line([(x + a * w, y - 5), (x + a * w, y + 7)], 3, 0) for a in (.1, .35, .6, .85)]; [p.line([(x + a * w, y + h - 6), (x + a * w, y + h + 6)], 3, 0) for a in (.1, .35, .6, .85)]; [p.line([(x + q_, y + a * h), (x + q_ + 11, y + a * h)], 3, 0) for a in (.2, .5, .8) for q_ in (-5, w - 6)]
        p.col((196, 158, 98)).poly([(880, 850), (1500, 850), (1640, 1010), (800, 1010)]); p.col((138, 102, 60)); [p.line([(880 + i * 48, 850), (800 + i * 65, 1010)], 4, 0) for i in range(14)]; [p.line([(872 - i * 17, 866 + i * 32), (1514 + i * 28, 866 + i * 32)], 4, 0) for i in range(5)]
        j = (188, 118, 76); p.grad(1640, 0, 1840, 0, dk(j, 1.1), dk(j, .62)).blob([(1690, 960), (1640, 850), (1650, 740), (1706, 680), (1710, 630), (1770, 630), (1776, 680), (1834, 740), (1842, 850), (1790, 960)]); p.col(dk(j, .5)).ell(1740, 632, 34, 10).line([(1652, 760), (1740, 778), (1830, 760)], 5)
        p.col((120, 80, 50)).ell(1150, 905, 104, 34); p.col((166, 120, 78)).ell(1150, 893, 98, 28); p.col((74, 40, 30)); [p.ell(1150 + x, 886 + y, 17, 10, a) for x, y, a in zip(r.uniform(-66, 66, 26), r.uniform(-18, 10, 26), r.uniform(-1, 1, 26))]; p.grad(1290, 860, 1420, 920, (214, 170, 112), (150, 108, 66)).ell(1350, 896, 72, 27); p.col((120, 84, 50)).ell(1330, 886, 9, 4).ell(1370, 892, 9, 4)
        p.col((104, 74, 46)).line([(236, 1000), (300, 330)], 17, 0)
    im = still("emh", b); r = A(12); return on(im, full(lambda p: [p.col((255, 250, 230)).ell(1450 - 480 * q + 40 * sin(t + i), 360 + 560 * q, 3.4) for i, q in enumerate((r.random(26) + t * .03) % 1)]))


@hand()
def two_crowns(t):
    """two old empires: the crowns of Rome and Persia stand on pillars - and fall"""
    def b(p): hills(p, 560, 60, 44, (212, 200, 176)); ground(p, 760, SAND, 8, 45)
    im = still("tcr", b); f = soft(t, 4.2, 6.0)
    def pillar(p, x, f, s):
        c = p.c; q = (222, 212, 190); c.save(); c.translate(x, 960); c.rotate(s * .10 * f)
        p.col(dk(q, .8)).poly([(-150, 0), (-150, -44), (150, -44), (150, 0)]); p.grad(-104, 0, 104, 0, dk(q, 1.08), dk(q, .70)).poly([(-104, -44), (-94, -520), (94, -520), (104, -44)]); p.col(dk(q, .6)); [p.line([(k * 26, -52), (k * 23.5, -512)], 5, 0) for k in range(-3, 4)]; p.col(dk(q, .95)).poly([(-140, -520), (-150, -572), (150, -572), (140, -520)])
        if f > 0: p.col((52, 40, 34)).line([(-100, -300), (-44, -340), (-10, -280), (40, -330), (100, -292)][:2 + int(3 * f)], 9, 0).line([(-20, -520), (6, -440), (-24, -400), (16, -330)][:2 + int(2 * f)], 7, 0)
        c.restore()
    def crowns(p):
        c = p.c; g = (222, 176, 78)
        for x, s, kind in ((600, -1, 0), (1320, 1, 1)):
            q = max(0, t - 5.0) if f > 0 else 0; y = 388 + min(520, 300 * q * q); c.save(); c.translate(x + s * (60 * f + 120 * min(1.36, q)), y - 26 * f); c.rotate(s * (.24 * f + min(1.36, q) * 1.0))
            if kind == 0:                                     # Roman emperor: a wide jewelled band with pearls hanging down
                p.grad(-130, 0, 130, 0, dk(g, 1.15), dk(g, .65)).blob([(-132, 0), (-140, -92), (-60, -112), (0, -132), (60, -112), (140, -92), (132, 0), (0, 16)], .7); [p.col(k).ell(X, Y, 17, 20) for X, Y, k in ((-92, -52, (170, 40, 44)), (-34, -60, (50, 96, 160)), (34, -60, (60, 130, 90)), (92, -52, (170, 40, 44)))]; p.col((250, 246, 232)); [p.ell(X, -4 + 7 * sin(X), 9) for X in range(-124, 130, 24)]; [p.ell(X, 24 + j * 20, 8) for X in (-128, 128) for j in range(5)]; p.ell(0, -146, 16)
            else:                                             # Persian king: battlements, wings and a ball on top
                p.grad(-120, 0, 120, 0, dk(g, 1.15), dk(g, .65)).poly([(-120, 0), (-130, -90), (-96, -90), (-96, -120), (-60, -120), (-60, -90), (-22, -90), (-22, -130), (22, -130), (22, -90), (60, -90), (60, -120), (96, -120), (96, -90), (130, -90), (120, 0)]); [p.col(dk((236, 214, 160), 1 - .1 * j)).blob([(v * 20, -120 - j * 14), (v * 90, -190 - j * 12), (v * 150, -230 - j * 16), (v * 120, -160 - j * 12), (v * 50, -112 - j * 12)]) for v in (-1, 1) for j in range(3)]; p.col((120, 70, 130)).ell(0, -196, 46); p.col((250, 246, 232)); [p.ell(X, -14, 9) for X in range(-104, 110, 23)]; p.col((170, 40, 44)).ell(0, -56, 22)
            c.restore()
    im = on(im, full(lambda p: (pillar(p, 600, f, -1), pillar(p, 1320, f, 1)))); im = on(im, full(crowns))
    if t > 6.35: q = t - 6.35; [im := puff(im, x + s * (120 + 60 * j) * min(1, q), 985 - 10 * j, 26 + 34 * q, .6 - .3 * q, 60 + j, (206, 190, 160)) for x, s in ((400, -1), (1520, 1)) for j in range(2)]
    return im


@hand()
def tracks(t):
    """the tracks of a running camel - and beside them the footprints of a man who runs along"""
    def b(p):
        hills(p, 430, 70, 51, (214, 194, 162)); r = A(52); p.grad(0, 480, 0, H, (238, 220, 184), (222, 196, 150)).poly([(0, 480), (W, 470), (W, H), (0, H)]); p.col((206, 178, 132)); [p.line([(x, y), (x + 60 + (y - 480) * .5, y - 7), (x + 130 + (y - 480) * .9, y)], 2 + (y - 480) * .004) for x, y in zip(r.uniform(-100, W, 46), r.uniform(500, H, 46))]
        for i in range(9): x = 800 + i * 44; adobe(p, x, 486 + (i % 3) * 4, 44, 26 + (i * 7) % 16, dk(MUD, .9), i)
        p.col((92, 108, 66)); [(p.line([(x, 480), (x + 3, 440)], 5, 0), [p.line([(x + 3, 440), (x + 3 + 18 * cos(a), 440 - 13 * sin(a))], 4, 0) for a in np.arange(-.3, 3.6, .55)]) for x in (770, 850, 1010, 1130, 1216)]
        for i in range(17):                                         # camel: two soft toes in every print
            k = 1 - i / 17; k = k ** 1.7; y = 500 + 560 * k; s = .10 + k * .95; x = 1010 + (210 if i % 2 else 120) * k * 1.0 + 170 * k; [p.col((160, 126, 82)).ell(x + d * 26 * s, y, 24 * s, 30 * s) for d in (-1, 1)]; [p.col((196, 164, 116)).ell(x + d * 26 * s, y + 5 * s, 17 * s, 21 * s) for d in (-1, 1)]
    im = still("trk", b, (244, 234, 212)); n = min(19., t * 2.6)
    def d(p):
        for i in range(int(n)):
            k = 1 - i / 19; k = k ** 1.7; y = 505 + 560 * k; s = .10 + k * .92; x = 930 - 170 * k - (74 if i % 2 else 0) * k; m = -1 if i % 2 else 1; q = (150, 114, 72); p.col(q).blob([(x - 20 * s, y + 46 * s), (x - 23 * s, y + 10 * s), (x - 29 * s, y - 30 * s), (x + 4 * s, y - 48 * s), (x + 29 * s, y - 28 * s), (x + 19 * s, y + 10 * s), (x + 18 * s, y + 46 * s), (x, y + 60 * s)]); [p.ell(x + m * (-24 + j * 13) * s, y - (56 + (0, 9, 10, 6, -2)[j]) * s, (11 - j) * s * .8) for j in range(5)]
    im = on(im, full(d)); q = min(1, t / 9); s = 200 * (1 - q) ** 1.6 + 26; L = Layer(); live(L, lambda p, z: camel(p, z, (170, 128, 80), True, dict(cloth=(90, 110, 140), hat="turban")), 1050 + 330 * (1 - q) ** 1.6, 520 + 470 * (1 - q) ** 1.6, max(26, int(s / 6) * 6), "trc", t, 12, .8) if t < 9.4 else None; return L.over(im)


@hand()
def camel_empty(t):
    """one camel with an empty saddle comes to an old walled city on the hills"""
    def b(p):
        hills(p, 520, 130, 61, (208, 196, 168)); hills(p, 610, 60, 63, (218, 204, 170)); r = A(64); q = (204, 176, 130)
        for i in range(30): x = 1060 + r.uniform(-20, 680); w = r.uniform(34, 76); h = r.uniform(50, 120); y = 500 + abs(x - 1400) * .10; p.grad(x, 0, x + w, 0, dk(q, 1.08), dk(q, .80)).poly([(x, y), (x, y - h), (x + w, y - h), (x + w, y)]); p.col((96, 72, 54)); p.poly([(x + w * .4, y - h * .5), (x + w * .4, y - h * .7), (x + w * .56, y - h * .7), (x + w * .56, y - h * .5)])
        p.grad(1330, 0, 1470, 0, dk(q, 1.0), dk(q, .7)).blob([(1330, 392), (1336, 330), (1400, 290), (1464, 330), (1470, 392)]); p.col(dk(q, .9)).poly([(1322, 440), (1322, 390), (1478, 390), (1478, 440)])
        p.grad(980, 0, 1820, 0, dk(q, 1.05), dk(q, .74)).poly([(980, 610), (990, 520), (1810, 520), (1830, 610)]); p.col(dk(q, .92)); [p.poly([(x, 524), (x, 504), (x + 18, 504), (x + 18, 524)]) for x in range(990, 1806, 34)]; [p.poly([(x, 612), (x + 4, 478), (x + 66, 478), (x + 70, 612)]) for x in (970, 1230, 1540, 1770)]; p.col((74, 52, 40)).blob([(1370, 612), (1370, 560), (1402, 536), (1434, 560), (1434, 612)], .7)
        ground(p, 700, SAND, 8, 65); p.col((236, 220, 180)).poly([(1384, 612), (1420, 612), (1330, 800), (900, H), (300, H), (1180, 790)])
        for x, y, s in ((200, 760, 1.2), (500, 720, .8), (1740, 800, 1.3)): p.col((104, 84, 62)).line([(x, y), (x + 8 * s, y - 60 * s), (x - 10 * s, y - 110 * s)], 22 * s); [p.col(dk((136, 148, 104), z)).ell(x + a * s, y - bb * s, 54 * s, 40 * s) for a, bb, z in ((-50, 130, .85), (40, 140, 1.), (0, 180, 1.12))]
    im = still("cme", b, (242, 234, 214)); x = 560 + 13 * t; im = on(im, full(lambda p: p.col((96, 66, 40)).line([(x + 440, 400 + 5 * sin(t * 4)), (x + 520, 700 + 8 * sin(t * 2)), (x + 800, 830), (W + 20, 850)], 8, 1.))); L = Layer()
    def d(p, q): camel(p, q, (176, 136, 86), True); s = .01 * sin(q * 4 * pi); p.col((96, 62, 40)).blob([(-.30, 1.02 + s), (-.40, .86), (-.34, .66), (-.22, .62), (-.12, .70), (-.12, .94), (-.18, 1.04 + s)]); p.col((210, 180, 120)).line([(-.30, 1.02 + s), (-.16, 1.22), (-.10, 1.02)], .018)
    live(L, d, x, 1010, 400, "cmd", t, 20, 1.9, box=(-.9, -.1, 1.4, 1.9)); im = L.over(im); birds(im, t, 180, 8, 7); return im


@hand()
def city_keys(t):
    """the big iron keys of a city lie on a wall, the open gate behind"""
    def b(p):
        q = (222, 200, 160); hills(p, 330, 80, 71, (214, 204, 178)); p.grad(0, 0, W, 0, dk(q, 1.06), dk(q, .86)).poly([(0, 700), (0, 200), (620, 200), (620, 120), (1300, 120), (1300, 200), (W, 200), (W, 700)]); p.col(dk(q, .7)); [p.line([(0, y), (W, y)], 3, 0) for y in range(160, 700, 54)]; [p.line([(x + (40 if (y // 54) % 2 else 0), y), (x + (40 if (y // 54) % 2 else 0), y + 54)], 3, 0) for y in range(160, 690, 54) for x in range(0, W, 100)]
        p.col((248, 242, 222)).blob([(720, 700), (720, 420), (780, 280), (960, 210), (1140, 280), (1200, 420), (1200, 700)], .8); p.col((232, 222, 194)).poly([(722, 700), (722, 590), (840, 560), (960, 586), (1080, 552), (1198, 580), (1198, 700)]); p.col((224, 204, 160)).poly([(900, 700), (944, 584), (980, 584), (1030, 700)]); p.col((110, 76, 48)); p.poly([(720, 700), (720, 380), (620, 330), (620, 760)]).poly([(1200, 700), (1200, 380), (1300, 330), (1300, 760)]); p.col((64, 44, 32)); [p.ell(x, y, 8) for x in (650, 690, 1232, 1272) for y in range(400, 720, 60)]
        p.grad(0, 690, 0, H, (228, 206, 164), (176, 146, 104)).poly([(0, 700), (W, 700), (W, H), (0, H)]); r = A(72); p.col((168, 136, 94)); [p.line([(x, y), (x + r.uniform(20, 110), y + 3)], 3, 0) for x, y in zip(r.uniform(0, W, 90), r.uniform(720, 1070, 90))]; p.col((132, 104, 72)).ell(960, 930, 470, 60)
    im = still("ck", b, (238, 232, 216)); s = 6 * sin(t * 1.2)
    def key(p, x, y, a, L_, r):
        c = p.c; c.save(); c.translate(x, y); c.rotate(a); p.c.set_line_width(26 * r); p.col(IRON); c.arc(0, 0, 74 * r, 0, TAU); c.stroke(); c.arc(0, 0, 34 * r, 0, TAU); c.stroke(); p.grad(0, -22, 0, 22, (150, 148, 154), (62, 60, 66)).poly([(74 * r, -17 * r), (L_, -17 * r), (L_, 17 * r), (74 * r, 17 * r)]); p.col(IRON); [p.poly([(x_, -28 * r), (x_ + 18 * r, -28 * r), (x_ + 18 * r, 28 * r), (x_, 28 * r)]) for x_ in (100 * r, 140 * r)]; p.poly([(L_ - 96 * r, 12 * r), (L_ - 96 * r, 104 * r), (L_ - 66 * r, 104 * r), (L_ - 66 * r, 56 * r), (L_ - 44 * r, 56 * r), (L_ - 44 * r, 116 * r), (L_ - 8 * r, 116 * r), (L_ - 8 * r, 12 * r)]); c.restore()
    return on(im, full(lambda p: (key(p, 640, 850, -.16, 800, 1.16), key(p, 660, 890, .07 + s * .002, 640, .95), key(p, 640, 900, -.02, 430, .7), p.col((96, 44, 38)).line([(610, 830), (540, 780), (440, 800 + s), (360, 900 + s), (270, 930)], 14))))


@hand(post=names(("شعبان", "SHA'BAN", 690, 470, "red", 150, .6), ("پچھلا؟", "THE LAST ONE?", 1420, 330, "ink", 76, 2.6), ("یہ والا؟", "THIS ONE?", 1420, 540, "ink", 76, 4.0), ("یا اگلا؟", "OR THE NEXT ONE?", 1420, 750, "ink", 76, 5.4)))
def which_month(t):
    """a debt paper: 'to be paid in Sha'ban' - which one? Above it the moon grows and shrinks"""
    def b(p):
        r = A(81); p.grad(0, 0, 0, H, (206, 210, 216), (238, 226, 200)).poly([(0, 0), (W, 0), (W, H), (0, H)]); p.grad(300, 300, 1100, 1000, (250, 238, 206), (222, 200, 154)).blob([(290, 320), (420, 300), (700, 312), (1000, 296), (1096, 316), (1080, 560), (1100, 840), (1084, 1004), (800, 1016), (520, 1000), (296, 1012), (310, 760), (286, 560)], .6); p.col((150, 120, 80)).line([(290, 320), (420, 300), (700, 312), (1000, 296), (1096, 316), (1080, 560), (1100, 840), (1084, 1004), (800, 1016), (520, 1000), (296, 1012), (310, 760), (286, 560), (290, 320)], 6, .6)
        p.col((96, 76, 58)); [p.line([(1030 - w - o, y + 5 * sin(o * .02)) for o in np.linspace(0, r.uniform(30, 120), 5)], 7) for y in (392, 440, 846, 900) for w in np.arange(0, 640, 132)]; p.grad(380, 880, 480, 980, (190, 56, 48), (120, 28, 28)).ell(430, 930, 56); p.col((120, 28, 28)).ell(430, 930, 34); p.col((206, 80, 66)).ell(424, 924, 24)
    im = still("wm", b)
    def d(p):
        for i in range(9):
            x = 160 + i * 200; ph = (i / 8 + t * .06) % 1; k = cos(ph * TAU); p.col((92, 98, 120)).ell(x, 140, 62); p.col((252, 246, 220)); c = p.c; s = 1 if ph < .5 else -1; c.save(); c.translate(x, 140); c.scale(s, 1); c.arc(0, 0, 58, -pi / 2, pi / 2); c.save(); c.scale(max(.01, abs(k)), 1); (c.arc_negative if k > 0 else c.arc)(0, 0, 58, pi / 2, -pi / 2); c.restore(); c.close_path(); c.fill(); c.restore()
    return on(im, full(d))


@hand()
def registers(t):
    """the first state register: a pen writes names, scrolls on the shelf, coins in rows"""
    def b(p):
        wall(p, (218, 192, 150), 640, 14); r = A(91); p.col((132, 92, 58)).poly([(180, 80), (1740, 80), (1740, 470), (180, 470)]); p.col((74, 50, 36)).poly([(210, 104), (1710, 104), (1710, 262), (210, 262)]).poly([(210, 290), (1710, 290), (1710, 446), (210, 446)])
        for y in (262, 446):
            for i in range(24): x = 244 + i * 62; q = r.uniform(.86, 1.08); [(p.col(dk((232, 212, 168), q * (1 - .1 * j))).ell(x + (31 if j % 2 else 0), y - 30 - j * 46, 27), p.col((120, 88, 56)).ell(x + (31 if j % 2 else 0), y - 30 - j * 46, 10)) for j in range(3 if r.random() < .7 else 2)]
        p.grad(0, 640, 0, H, (168, 120, 76), (110, 74, 46)).poly([(0, 660), (W, 640), (W, H), (0, H)]); p.col((92, 60, 38)); [p.line([(0, y), (W, y - 14)], 5, 0) for y in (760, 880, 1010)]
        for s in (-1, 1): p.grad(960, 700, 960 + s * 560, 1000, (250, 240, 212), (226, 206, 164)).blob([(960, 716), (960 + s * 260, 690), (960 + s * 530, 716), (960 + s * 590, 1010), (960 + s * 300, 984), (960, 1012)], .5); p.col((150, 118, 78)).line([(960, 716), (960 + s * 260, 690), (960 + s * 530, 716), (960 + s * 590, 1010), (960 + s * 300, 984), (960, 1012)], 6, .5)
        p.line([(960, 716), (960, 1012)], 7, 0); p.col((86, 66, 50)); [p.line([(1040 + k * 104, 756 + j * 50), (1040 + k * 104 + r.uniform(40, 86), 752 + j * 50)], 7, 0) for j in range(5) for k in range(4)]
        for i in range(5): [coin(p, 150 + i * 66, 980 - j * 15 - (i % 2) * 34, 28) for j in range(3 + (i * 3) % 7)]
    im = still("rg", b); u = min(1, t / 8.5) * 20; r = A(92)
    def d(p):
        p.col((86, 66, 50)); X = Y = 0
        for i in range(20):
            if i >= u: break
            f = min(1, u - i); j, k = i // 4, i % 4; x0 = 890 - k * 112; L_ = r.uniform(50, 88); X, Y = x0 - L_ * f, 756 + j * 50; p.line([(x0, 756 + j * 50), (X, Y)], 7, 0)
        w = 5 * sin(t * 13); p.grad(X, Y, X + 160, Y - 240, (150, 104, 62), (206, 164, 104)).poly([(X, Y), (X + 16, Y - 30 + w), (X + 176, Y - 262 + w), (X + 156, Y - 274 + w), (X + 2, Y - 40 + w)]); p.col((40, 28, 24)).poly([(X, Y), (X + 14, Y - 26 + w), (X + 2, Y - 30 + w)])
    return on(im, full(d))


@hand()
def canal_boats(t):
    """grain boats on the old canal between the Nile and the Red Sea"""
    def b(p):
        r = A(95); p.col((222, 200, 156)); [p.poly([(x - w, 470), (x, 470 - h), (x + w, 470)]) for x, w, h in ((330, 150, 190), (560, 110, 140), (120, 90, 112))]; p.col((186, 158, 114)); [p.poly([(x, 470 - h), (x + w, 470), (x + w * .24, 470)]) for x, w, h in ((330, 150, 190), (560, 110, 140), (120, 90, 112))]
        p.col((206, 196, 140)).poly([(0, 470), (W, 470), (W, H), (0, H)]); p.grad(0, 560, 0, 1000, (170, 206, 214), (110, 160, 178)).poly([(0, 600), (W, 560), (W, 900), (0, 1010)]); p.col((168, 132, 84)).line([(0, 600), (W, 560)], 12, 0).line([(0, 1010), (W, 900)], 18, 0); p.col((120, 140, 84)); [p.line([(x, y), (x + r.uniform(-12, 12), y - r.uniform(20, 60))], 5, 0) for x, y in zip(r.uniform(0, W, 120), [600 - q * 40 / W for q in r.uniform(0, W, 120)])]
    im = still("cb", b, (240, 234, 214)); L = Layer(); [palmy(L, x, y, s, 20 + i) for i, (x, y, s) in enumerate(((760, 580, 200), (980, 576, 240), (1500, 566, 250), (1760, 560, 220), (1230, 570, 180)))]; im = L.over(im)
    def boat(p, x, y, s, k):
        c = p.c; c.save(); c.translate(x, y + 5 * sin(t * 1.6 + k)); c.scale(s, s); c.rotate(.012 * sin(t * 1.3 + k)); p.col((90, 64, 42)).line([(20, -30), (30, -470)], 13, 0); p.grad(-240, -400, 200, -60, (248, 238, 214), (206, 186, 148)).blob([(36, -500), (-60, -330), (-270, -80), (60, -96), (170, -150)], .5); p.col((150, 120, 84)); [p.line([(30 - q * 40, -470 + q * 96), (120 - q * 14, -210 + q * 26)], 4) for q in range(4)]; [sack(p, X, -34, .34, seed=int(X) % 7) for X in (-190, -130, 90, 150, 206)]; p.grad(0, -40, 0, 70, (150, 104, 64), (84, 56, 38)).blob([(-330, -70), (-270, -26), (0, -14), (270, -30), (340, -92), (290, 34), (150, 74), (-150, 74), (-280, 30)], .7); p.col((62, 42, 30)).line([(-300, 0), (0, 16), (300, -8)], 6); c.restore()
    im = on(im, full(lambda p: (boat(p, 1280 - 22 * t, 700, .74, 2), boat(p, 560 - 30 * t + 120, 850, 1.12, 0)))); return on(im, full(lambda p: (p.col((236, 246, 248)), [p.line([((x - t * 34) % (W + 200) - 100, y), ((x - t * 34) % (W + 200) - 30, y + 3 * sin(t * 2 + x))], 4) for x, y in zip(np.linspace(0, 2000, 34) * 7.3 % 2100, 640 + (np.arange(34) * 47) % 280)])))


def _np(p, t):
    r = A(101); xs, ys, z = r.uniform(0, W, 90), r.uniform(0, 430, 90), r.uniform(1.6, 4.6, 90); p.col((250, 246, 222)); [p.ell(x, y, q * (.8 + .3 * sin(t * 2 + i))) for i, (x, y, q) in enumerate(zip(xs, ys, z))]; tongues(p, 975, 1004, 200, 120, t, 3); tongues(p, 1150, 1004, 180, 110, t + 2, 5); r = A(7)
    for i in range(16): q = (t * .4 + r.random()) % 1; p.col((250, 180, 90)).ell(1060 + r.uniform(-190, 190) + 30 * sin(t * 2 + i), 960 - 420 * q, 3.4 * (1 - q) + 1)


@hand(night=True, post=ink_over(_np))
def night_pot(t):
    """night outside the town: a pot on the fire, three small empty bowls"""
    def b(p):
        p.grad(0, 0, 0, 700, (96, 108, 146), (176, 176, 190)).poly([(0, 0), (W, 0), (W, 760), (0, 760)]); hills(p, 590, 70, 102, (122, 126, 150)); ground(p, 700, (166, 156, 148), 8, 103)
        for x, y, s in ((300, 800, 1.),): p.grad(x - 230, 0, x + 230, 0, (128, 112, 102), (84, 74, 74)).poly([(x - 250, y), (x - 120, y - 220), (x + 40, y - 270), (x + 200, y - 190), (x + 300, y)]); p.col((56, 46, 48)).poly([(x - 30, y), (x + 40, y - 250), (x + 110, y)]); p.col((70, 60, 60)).line([(x - 250, y), (x - 330, y + 26)], 6, 0).line([(x + 300, y), (x + 380, y + 26)], 6, 0)
    im = still("np", b)
    def d(p):
        for x, y, s in ((900, 980, 74), (1220, 982, 78), (1060, 1006, 60)): p.grad(x - s, y - s, x + s, y, (146, 132, 122), (80, 70, 68)).blob([(x - s, y), (x - s * .8, y - s * .72), (x, y - s * .94), (x + s * .84, y - s * .66), (x + s, y)])
        q = (74, 62, 58); p.grad(850, 0, 1270, 0, dk(q, 1.5), dk(q, .7)).blob([(866, 720), (848, 800), (900, 892), (1060, 920), (1220, 892), (1272, 800), (1254, 720)], .8); p.col((40, 32, 32)).ell(1060, 718, 200, 40); p.col((170, 190, 206)).ell(1060, 722, 176, 30); p.col((226, 236, 240)); [p.ell(1060 + 140 * sin(i * 2.1 + t * .3), 722 + 18 * cos(i * 1.7), 9 + 6 * abs(sin(t * 3 + i)), 5) for i in range(7)]; p.col(dk(q, .8)).line([(866, 740), (820, 760), (836, 812), (870, 800)], 14).line([(1254, 740), (1300, 760), (1284, 812), (1250, 800)], 14)
        for x, y in ((1450, 990), (1570, 960), (1660, 1012)): p.grad(x - 56, 0, x + 56, 0, (196, 152, 106), (120, 84, 60)).blob([(x - 58, y - 26), (x - 36, y + 16), (x, y + 24), (x + 36, y + 16), (x + 58, y - 26)]); p.col((90, 62, 48)).ell(x, y - 26, 58, 16); p.col((150, 112, 82)).ell(x, y - 23, 44, 10)
    im = on(im, full(d)); [im := puff(im, 1060 + 40 * sin(t + j) + 26 * j, 660 - 64 * ((t * .5 + j * .33) % 1) * 3, 34 + 60 * ((t * .5 + j * .33) % 1), .5 * (1 - (t * .5 + j * .33) % 1), 110 + j, (206, 206, 214)) for j in range(3)]; return im


def _fl(p, t):
    u = min(1, t / 6.5); r = A(121); P = [(560, 1010), (760, 990), (960, 940), (1120, 890), (1240, 846), (1330, 806), (1360, 760)]; k = r.random(620); o = r.normal(0, 1, (620, 2)); z = r.uniform(4, 12, 620); p.col((250, 248, 240))
    for q, (a, c), s in zip(k, o, z):
        if q > u: continue
        i = min(int(q * 6), 5); f = q * 6 - i; x = P[i][0] + (P[i + 1][0] - P[i][0]) * f; y = P[i][1] + (P[i + 1][1] - P[i][1]) * f; p.ell(x + a * 24 * (1 - .6 * q), y + c * 8, s * (1 - .55 * q), s * .5 * (1 - .5 * q))


@hand(night=True, post=ink_over(_fl))
def flour_sack(t):
    """the store at night: one sack has gone, a white trail of flour runs out of the door"""
    def b(p):
        wall(p, (150, 132, 112), 760, 21); p.col((118, 128, 164)).poly([(1130, 800), (1130, 170), (1560, 170), (1560, 800)]); p.col((250, 246, 226)).ell(1440, 270, 44); hills_ = [(1130, 800), (1130, 640), (1240, 610), (1360, 650), (1470, 600), (1560, 640), (1560, 800)]; p.col((92, 96, 124)).poly(hills_); p.col((74, 52, 40)).line([(1130, 800), (1130, 170), (1560, 170), (1560, 800)], 30, 0); p.col((96, 70, 50)).poly([(1576, 830), (1576, 170), (1800, 100), (1800, 930)]); p.col((56, 40, 32)); [p.line([(x, 160 - (x - 1576) * .3), (x, 840 + (x - 1576) * .42)], 5, 0) for x in (1630, 1690, 1748)]
        p.col((176, 170, 160)).poly([(1130, 806), (1560, 806), (1300, H), (520, H)]); [sack(p, x, y, s, (196, 178, 146), True, i) for i, (x, y, s) in enumerate(((170, 830, 1.05), (430, 826, 1.), (300, 910, 1.15), (690, 850, 1.02)))]; j = (166, 104, 70); p.grad(880, 0, 1050, 0, dk(j, 1.1), dk(j, .6)).blob([(920, 850), (884, 760), (900, 670), (940, 630), (940, 596), (1000, 596), (1000, 630), (1040, 670), (1052, 760), (1016, 850)]); p.col(dk(j, .5)).ell(970, 598, 31, 9)
    return still("fs", b)


@hand()
def ash_year(t):
    """nine months without rain: cracked ground, dead palms, bones, the wind carries dust like ash"""
    def b(p):
        r = A(131); p.grad(0, 0, 0, 600, (226, 218, 204), (238, 224, 196)).poly([(0, 0), (W, 0), (W, 620), (0, 620)]); p.col((252, 246, 226)).ell(1420, 210, 92); hills(p, 540, 90, 132, (206, 192, 168)); p.grad(0, 610, 0, H, (222, 204, 172), (190, 166, 130)).poly([(0, 610), (W, 610), (W, H), (0, H)]); p.col((96, 74, 54))
        for j in range(11):                                              # cracked mud: cells that grow towards us
            y = 640 + j * j * 4.2; n = 26 - j * 1.6; s = W / n
            for i in range(int(n) + 2): x = (i - .5) * s + r.uniform(-.2, .2) * s + (s * .5 if j % 2 else 0); h = 8.4 * j + 12; p.line([(x, y), (x + r.uniform(-.2, .2) * s, y + h * .5), (x + s * r.uniform(.3, .5), y + h)], 2 + j * .62, 0).line([(x, y), (x + s * .5, y + r.uniform(-.2, .2) * h), (x + s, y)], 2 + j * .62, 0)
        for x, y, s in ((300, 760, 1.25), (560, 690, .8), (1690, 780, 1.35)):
            p.grad(x - 20, 0, x + 20, 0, (150, 120, 88), (96, 72, 54)).poly([(x - 20 * s, y), (x - 4 * s, y - 330 * s), (x + 18 * s, y - 334 * s), (x + 20 * s, y)]); p.col((80, 60, 46)); [p.line([(x - 17 * s, y - q * s), (x + 16 * s, y - (q - 9) * s)], 4 * s, 0) for q in range(16, 320, 28)]; p.col((132, 108, 76)); [p.line([(x + 6 * s, y - 334 * s), (x + (a * .6) * s, y - (350 - abs(a) * .2) * s), (x + a * s, y - (270 - abs(a) * .5 + 40 * abs(sin(a))) * s)], 9 * s) for a in (-110, -76, -40, 36, 80, 116)]
        q = (244, 236, 216); [p.col(q).line([(930 + i * 44, 900), (950 + i * 44, 840 - 12 * sin(i * .6)), (1000 + i * 42, 836)], 13) for i in range(6)]; p.col(q).line([(960, 838), (1250, 838)], 15, 0); p.blob([(1270, 850), (1300, 806), (1366, 812), (1430, 870), (1420, 896), (1350, 884), (1290, 890)]); p.line([(1300, 812), (1280, 764), (1236, 750)], 13).line([(1350, 810), (1372, 762), (1420, 752)], 13); p.col((70, 54, 44)).ell(1336, 844, 12)
    im = still("ay", b); r = A(133); return on(im, full(lambda p: [p.col((140, 130, 120)).ell((x + t * v) % (W + 60) - 30, y + 26 * sin(t * 1.4 + i), s, s * .55, i) for i, (x, y, v, s) in enumerate(zip(r.uniform(0, W, 260), r.uniform(160, 1060, 260), r.uniform(130, 420, 260), r.uniform(2, 7, 260)))]))


def _myth(p, t):
    k = min(1, max(0, t - 1.2) / 2.4) * (1 - soft(t, 5.4, 6.2))
    if k > .04: [tongues(p, 140 + i * 235, 872, 210 * (.5 + .5 * k), (430 + 100 * ((i * 2) % 3)) * k, t + i, i) for i in range(8)]
    q = soft(t, 5.0, 5.7); u = soft(t, 5.6, 6.3); p.col((150, 30, 26))
    if q > 0: p.line([(420, 200), (420 + 1080 * q, 200 + 700 * q)], 30, 0)
    if u > 0: p.line([(1500, 200), (1500 - 1080 * u, 200 + 700 * u)], 30, 0)


@hand(post=both(ink_over(_myth), names(("چھ سو سال بعد لکھی گئی کہانی", "WRITTEN 600 YEARS LATER", 960, 862, "red", 78, 6.4))))
def library_myth(t):
    """the great library with scrolls; fire in the story - then the story is crossed out"""
    def b(p):
        r = A(141); p.col((226, 208, 172)).poly([(0, 0), (W, 0), (W, 860), (0, 860)]); p.grad(0, 860, 0, H, (206, 186, 150), (164, 140, 106)).poly([(0, 860), (W, 860), (W, H), (0, H)])
        for i in range(4):
            x = 70 + i * 460; p.col((122, 84, 54)).poly([(x, 860), (x, 210), (x + 370, 210), (x + 370, 860)]); [p.col((74, 50, 36)).poly([(x + 18, y), (x + 18, y - 134), (x + 352, y - 134), (x + 352, y)]) for y in (370, 526, 682, 838)]
            for y in (370, 526, 682, 838):
                for j in range(3):
                    for k in range(8 - j): q = r.uniform(.85, 1.1); X = x + 42 + k * 41 + j * 20; Y = y - 20 - j * 35; p.col(dk((236, 216, 170), q)).ell(X, Y, 19); p.col((130, 96, 60)).ell(X, Y, 7)
        for x in (0, 460, 920, 1380, 1840): p.grad(x, 0, x + 80, 0, (240, 228, 200), (186, 164, 126)).poly([(x + 8, 860), (x + 12, 160), (x + 68, 160), (x + 72, 860)]); p.col((214, 196, 160)).poly([(x - 8, 160), (x - 14, 112), (x + 94, 112), (x + 88, 160)]); p.col((160, 136, 100)); [p.line([(x + q, 850), (x + q, 170)], 4, 0) for q in (26, 40, 54)]
        p.col((206, 186, 150)).poly([(0, 112), (W, 112), (W, 60), (0, 60)])
    im = still("lbm", b)
    return im


@hand()
def workshop(t):
    """the bench of a craftsman: hammer, saw, a glowing blade, the drawing of a windmill"""
    def b(p):
        wall(p, (206, 178, 138), 620, 31); r = A(151); q = (236, 220, 180); p.col(q).poly([(1230, 90), (1700, 110), (1690, 540), (1220, 520)]); p.col((130, 100, 66)).line([(1230, 90), (1700, 110), (1690, 540), (1220, 520), (1230, 90)], 6, 0); p.col((74, 52, 42)).line([(1400, 500), (1430, 300), (1500, 300), (1530, 505)], 8, 0).line([(1420, 300), (1465, 256), (1510, 300)], 8, 0); [p.line([(1465, 290), (1465 + 160 * cos(a), 290 + 150 * sin(a)), (1465 + 160 * cos(a + .3), 290 + 150 * sin(a + .3)), (1465, 290)], 7, 0) for a in (.5, 2.07, 3.64, 5.21)]
        p.col((84, 58, 40)); [p.line([(x, 130), (x, 160)], 14, 0) for x in (220, 420, 640, 860)]; p.grad(150, 0, 330, 0, (180, 184, 190), (110, 112, 120)).poly([(210, 170), (232, 170), (300, 470), (170, 470)]); p.col((60, 60, 66)); [p.poly([(172 + i * 13, 470), (179 + i * 13, 488), (185 + i * 13, 470)]) for i in range(10)]; p.col((120, 80, 50)).line([(420, 170), (420, 450)], 22, 0); p.col(IRON).poly([(360, 190), (480, 190), (480, 246), (360, 246)]); p.col((120, 80, 50)).line([(640, 170), (640, 300)], 26, 0); p.col((150, 154, 162)).poly([(622, 300), (658, 300), (650, 480), (630, 480)]); p.col(IRON).line([(850, 170), (820, 330), (850, 480)], 13).line([(870, 170), (900, 330), (870, 480)], 13)
        p.grad(0, 640, 0, H, (150, 106, 68), (96, 64, 42)).poly([(0, 720), (W, 690), (W, H), (0, H)]); p.col((74, 48, 32)); [p.line([(0, y), (W, y - 18)], 6, 0) for y in (820, 930, 1040)]; p.grad(620, 700, 1240, 900, (118, 116, 122), (52, 50, 56)).poly([(560, 720), (1180, 700), (1400, 740), (1190, 800), (1080, 850), (1100, 940), (760, 950), (790, 850), (640, 800)])
        p.col((200, 180, 140)); [p.line([(x, y), (x + 26, y + 9 * sin(x)), (x + 44, y - 5)], 5) for x, y in zip(r.uniform(60, 1800, 30), r.uniform(850, 1050, 30))]
    im = still("wks", b); g = .5 + .5 * sin(t * 2.2)
    im = on(im, full(lambda p: (p.col((236, 110 + 50 * g, 50)).poly([(700, 706), (1060, 690), (1190, 700), (1060, 716), (700, 730)]), p.col((255, 214, 130)).line([(720, 717), (1060, 703), (1170, 702)], 6, 0), p.col((110, 74, 46)).poly([(560, 700), (704, 704), (704, 734), (560, 738)])))); q = (t * .8) % 1; r = A(int(t * .8) + 5); a = r.uniform(-2.9, -.2, 26); v = r.uniform(200, 560, 26)
    return on(im, full(lambda p: [p.col((250, 190, 90)).line([(960 + cos(b) * w * q, 700 + sin(b) * w * q + 420 * q * q), (960 + cos(b) * w * (q + .05), 700 + sin(b) * w * (q + .05) + 420 * (q + .05) ** 2)], 5, 0) for b, w in zip(a, v)] if q < .6 else None))


@hand()
def debt_scale(t):
    """a pair of scales: the coins he owes on one side, almost nothing on the other"""
    im = still("dsc", lambda p: (wall(p, (220, 196, 156), 820, 41), p.col((120, 82, 52)).poly([(380, 900), (1540, 900), (1620, 960), (300, 960)]), p.col((84, 56, 38)).poly([(300, 960), (1620, 960), (1620, 1010), (300, 1010)]))); a = .20 * soft(t, 1., 3.) + .012 * sin(t * 3) * (t > 3)
    def d(p):
        g = (196, 150, 70); p.grad(930, 0, 990, 0, dk(g, 1.2), dk(g, .6)).poly([(944, 900), (950, 260), (970, 260), (976, 900)]); p.col(dk(g, .8)).blob([(850, 900), (880, 866), (960, 850), (1040, 866), (1070, 900)]); p.ell(960, 246, 26); x0, y0 = 960 - 400 * cos(a), 270 + 400 * sin(a); x1, y1 = 960 + 400 * cos(a), 270 - 400 * sin(a); p.col(dk(g, .9)).line([(x0, y0), (960, 262), (x1, y1)], 20, 0)
        for x, y in ((x0, y0), (x1, y1)): p.col((90, 70, 44)); [p.line([(x, y), (x + s * 150, y + 330)], 5, 0) for s in (-1, 0, 1)]; p.grad(x - 170, 0, x + 170, 0, dk(g, 1.15), dk(g, .6)).blob([(x - 176, y + 326), (x - 110, y + 390), (x, y + 410), (x + 110, y + 390), (x + 176, y + 326)]); p.col(dk(g, .6)).ell(x, y + 327, 176, 26)
        heap(p, x0, y0 + 318, 200, 150, 90, 7, 26); p.col((236, 216, 172)).ell(x1 - 20, y1 + 306, 76, 20).ell(x1 - 20, y1 + 292, 70, 17); p.col((120, 84, 54)).ell(x1 + 50, y1 + 300, 16)
    return on(im, full(d))


@hand()
def grain_road(t):
    """grain comes: camels with sacks, one behind the other, up to the horizon"""
    def b(p): hills(p, 470, 110, 161, (212, 192, 158)); p.grad(0, 520, 0, H, (238, 220, 184), (214, 188, 142)).poly([(0, 530), (W, 520), (W, H), (0, H)]); r = A(162); p.col((206, 178, 132)); [p.line([(x, y), (x + 90, y - 6), (x + 180, y)], 3) for x, y in zip(r.uniform(-100, W, 70), r.uniform(560, H, 70))]
    im = still("grr", b, (244, 234, 212)); L = Layer()
    def d(p, q, i): camel(p, q, [(170, 128, 80), (190, 150, 100), (150, 110, 70)][i % 3], False); s = .012 * sin(q * 4 * pi); [(p.grad(x - .2, 0, x + .2, 0, (206, 160, 100), (140, 100, 62)).blob([(x - .17, 1.22 + s), (x - .22, .98), (x - .18, .74), (x + .16, .74), (x + .2, .98), (x + .15, 1.22 + s)]), p.col((120, 86, 54)).line([(x - .15, 1.18 + s), (x + .14, 1.18 + s)], .02)) for x in (.0,)]; p.col((120, 86, 54)).line([(-.24, 1.18), (-.06, 1.44), (.22, 1.18)], .025)
    for i in range(9): k = (i / 9) ** 1.5; s = int((80 + 330 * k) / 10) * 10; live(L, lambda p, q, i=i: d(p, q, i), 1680 - 1560 * k + 9 * t * (1 + k * 2), 560 + 450 * k, s, ("gc", i % 3), t + i * .37, 16, 1.7, box=(-.9, -.1, 1.4, 1.9))
    return L.over(im)
