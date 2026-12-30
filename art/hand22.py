"""PEN SCENES OF tk022 (East India Company). Use: python hand.py sheet x.jpg NAME | make NAME"""
from hand21 import *
from hand21 import _
from hand import _Flip, _B2
RED, BLK = (182, 48, 42), (56, 50, 54)


def tricorn(p, c=BLK): p.col(c).blob([(-.105, 1.015), (-.05, 1.045), (.0, 1.085), (.05, 1.05), (.125, 1.02), (.06, 1.005), (-.04, 1.0)]); p.col((214, 180, 96)).line([(-.10, 1.018), (0, 1.02), (.115, 1.02)], .010)
def musket(p, x=.12, y=.45, a=.10, L=.92): ux, uy = sin(a), cos(a); p.col(WOOD).line([(x, y), (x + ux * L * .62, y + uy * L * .62)], .030, 0); p.col((92, 96, 106)).line([(x + ux * L * .3, y + uy * L * .3), (x + ux * L, y + uy * L)], .016, 0); p.col((176, 182, 192)).line([(x + ux * L, y + uy * L), (x + ux * (L + .16), y + uy * (L + .16))], .009, 0)
def brit(p, q=0., walk=0., pose="walk", gun_=True, c=RED):
    """a European soldier or merchant of the 18th century"""
    man(p, q, dict(cloth=c, hat="bare", weapon="none", shield=None), walk, pose); p.col((240, 234, 218)).line([(-.055, .80), (.05, .52)], .026, 0).line([(.055, .80), (-.05, .52)], .026, 0) if gun_ else None; tricorn(p)
    if gun_: musket(p)
def sepoy(p, q=0., walk=0.): man(p, q, dict(cloth=RED, hat="turban", hatc=(60, 70, 110), weapon="none", shield=None), walk); p.col((240, 234, 218)).line([(-.055, .80), (.05, .52)], .024, 0).line([(.055, .80), (-.05, .52)], .024, 0); musket(p)
def wood(p, y0=0, c=(150, 104, 70), seed=1): r = A(seed); p.grad(0, y0, 0, H, dk(c, 1.12), dk(c, .74)).poly([(0, y0), (W, y0), (W, H), (0, H)]); p.col(dk(c, .55)); [p.line([(0, y), (W, y + 14)], 5, 0) for y in range(int(y0) + 8, H, 128)]; [p.line([(x, y), (x + r.uniform(50, 230), y + 4)], 2.6, 0) for x, y in zip(r.uniform(0, W, 80), r.uniform(y0, H, 80))]
def sheet_(p, x, y, w, h, c, a=0., n=8, seed=5):
    """a written paper lying on a table"""
    r = A(seed); k = p.c; k.save(); k.translate(x, y); k.rotate(a); p.col(dk(c, .45)).poly([(-w / 2 + 10, -h / 2 + 14), (w / 2 + 12, -h / 2 + 12), (w / 2 + 14, h / 2 + 14), (-w / 2 + 12, h / 2 + 16)]); p.grad(0, -h / 2, 0, h / 2, dk(c, 1.05), dk(c, .90)).poly([(-w / 2, -h / 2), (w / 2, -h / 2 - 6), (w / 2 + 4, h / 2), (-w / 2 + 3, h / 2 + 5)]); p.col((66, 48, 42))
    for j in range(n):
        yy = -h / 2 + 74 + j * (h - 250) / n; x0 = -w / 2 + 50
        while x0 < w / 2 - 70 - (120 if j == n - 1 else 0): L = r.uniform(26, 74); p.line([(x0, yy), (x0 + L * .3, yy - 10), (x0 + L * .6, yy + 5), (x0 + L, yy - 4)], 5.5); x0 += L + 20
    k.restore()
def quill(p, x, y, a=-.9, s=1.): k = p.c; k.save(); k.translate(x, y); k.rotate(a); p.grad(0, -30, 0, 30, (250, 248, 240), (206, 200, 190)).blob([(60 * s, 0), (150 * s, -30 * s), (320 * s, -44 * s), (440 * s, -10 * s), (330 * s, 26 * s), (160 * s, 22 * s)]); p.col((120, 104, 90)).line([(0, 0), (430 * s, -10 * s)], 6 * s, 0); k.restore()
def sign(p, x, y, k, c, s=1.):
    """a signature that is being written: k 0..1, returns the point of the pen"""
    P = [(x + s * (i * 4.6), y + s * (26 * sin(i * .55) * (1 - i / 90) - 8 * sin(i * .21))) for i in range(70)] + [(x + s * (322 - i * 9), y + s * (34 + 5 * sin(i * .3))) for i in range(34)]; n = max(2, int(len(P) * k)); p.col(c).line(P[:n], 7 * s); return P[n - 1]


@hand(post=names(("اصلی", "REAL", 520, -6, "ink", 88, 4.4), ("نقلی", "FAKE", 1400, -6, "red", 88, 7.6)))
def two_papers(t):
    """two treaties on one table, a white one and a red one; on the red one the signature is forged"""
    im = still("tpp", lambda p: (wood(p, 0, (128, 88, 60), 501), sheet_(p, 520, 645, 640, 760, (246, 238, 216), -.03, 9, 502), sheet_(p, 1400, 645, 640, 760, (206, 92, 78), .03, 9, 502))); a, b = soft(t, .6, 3.6), soft(t, 4.6, 7.8)
    def d(p):
        for x, y in ((720, 930), (1600, 934)): p.grad(x - 50, y - 50, x + 50, y + 50, (196, 60, 50), (116, 26, 26)).ell(x, y, 50); p.col((116, 26, 26)).ell(x, y, 29)
        q = sign(p, 260, 915, max(.02, a), (40, 34, 60), .95)
        if b > 0: q = sign(p, 1140, 925, b, (40, 24, 34), .95)
        quill(p, *q)
    return on(im, full(d))


@hand()
def london_shop(t):
    """London, 1600: merchants around a table, a royal paper with a big seal, coins"""
    def b(p):
        c = (176, 132, 92); p.col(c).poly([(0, 0), (W, 0), (W, 760), (0, 760)]); p.col(dk(c, .72)); [p.line([(x, 0), (x, 760)], 7, 0) for x in range(60, W, 210)]; [p.line([(0, y), (W, y)], 7, 0) for y in (90, 700)]
        for x in (430, 1490): p.col((92, 66, 48)).poly([(x - 150, 470), (x - 150, 130), (x + 150, 130), (x + 150, 470)]); p.grad(0, 150, 0, 450, (236, 240, 236), (246, 230, 196)).poly([(x - 134, 456), (x - 134, 146), (x + 134, 146), (x + 134, 456)]); p.col((92, 66, 48)); [p.line([(x + d, 140), (x + d, 460)], 7, 0) for d in (-67, 0, 67)]; [p.line([(x - 140, y), (x + 140, y)], 7, 0) for y in (225, 303, 381)]
        p.grad(0, 760, 0, H, (150, 106, 72), (104, 72, 50)).poly([(0, 760), (W, 760), (W, H), (0, H)])
    im = still("lsh", b); L = Layer(); K = [(60, 66, 92), (96, 60, 50), (70, 88, 74), (110, 84, 56), (74, 62, 86), (56, 58, 66)]
    for i, (x, f) in enumerate(((330, 0), (590, 0), (850, 0), (1110, 1), (1370, 1), (1620, 1))):
        def m(p, q, i=i): man(p, .015 * sin(q * TAU), dict(cloth=K[i], hat="bare", weapon="none", shield=None, cloak=dk(K[i], .7) if i % 2 else None), 0, "point" if i in (1, 4) else "walk"); p.col((40, 36, 42)).blob([(-.12, 1.0), (.0, .985), (.14, 1.0), (.0, 1.02)]).poly([(-.06, 1.01), (-.05, 1.12), (.06, 1.12), (.07, 1.01)]); p.col((246, 242, 230)).ell(.01, .855, .062, .022)
        live(L, m, x, 960, 520, ("lsm", i), t + i * .4, 6, 3.4, bool(f))
    im = L.over(im)
    def d(p):
        p.grad(0, 820, 0, H, (142, 92, 58), (88, 56, 38)).poly([(150, 830), (1770, 830), (1900, 1090), (20, 1090)]); p.col((70, 46, 32)).line([(150, 830), (1770, 830)], 9, 0); p.grad(0, 850, 0, 1060, (250, 242, 216), (226, 208, 168)).poly([(660, 850), (1240, 850), (1310, 1056), (600, 1056)]); p.col((96, 74, 56)); [p.line([(690 - j * 10, 880 + j * 28), (1060 + j * 8, 880 + j * 28)], 5) for j in range(5)]; p.grad(1130, 960, 1230, 1050, (190, 56, 48), (116, 26, 26)).ell(1190, 1000, 58, 42); p.col((116, 26, 26)).ell(1190, 1000, 32, 23); heap(p, 420, 1020, 210, 90, 60, 503, 22); heap(p, 1500, 1010, 190, 80, 50, 504, 22)
        k = soft(t, 1.0, 5.5); q = sign(p, 760, 1020, max(.02, k), (40, 34, 60), .62); quill(p, q[0], q[1], -.95, .8)
    return on(im, full(d))


def mango(p, x, y, s, seed=0):
    r = A(seed); p.grad(x - 30 * s, 0, x + 30 * s, 0, (134, 98, 66), (88, 62, 44)).poly([(x - 30 * s, y), (x - 20 * s, y - 230 * s), (x - 74 * s, y - 330 * s), (x - 50 * s, y - 340 * s), (x, y - 262 * s), (x + 60 * s, y - 350 * s), (x + 82 * s, y - 338 * s), (x + 22 * s, y - 226 * s), (x + 32 * s, y)])
    for dx, dy, q in ((-120, -390, 118), (110, -400, 124), (0, -480, 140), (-60, -350, 90), (70, -350, 92)): p.grad(0, y + (dy - q) * s, 0, y + (dy + q) * s, (136, 164, 96), (86, 116, 70)).ell(x + dx * s, y + dy * s, q * s, q * .82 * s)
    p.col((226, 164, 66)); [p.ell(x + r.uniform(-190, 190) * s, y + r.uniform(-520, -330) * s, 10 * s, 13 * s) for _i in range(16)]


@hand()
def mango_grove(t):
    """Plassey: a few thousand men wait behind a mud bank in a mango grove, cannon balls fall"""
    def b(p): hills(p, 520, 20, 511, (212, 214, 186)); ground(p, 600, (206, 200, 150), 6, 512); [mango(p, x, 700 + (i % 2) * 30, .86, 513 + i) for i, x in enumerate(range(60, 1960, 270))]
    im = still("mgr", b); L = Layer()
    for i in range(9): live(L, lambda p, q, i=i: (sepoy if i % 3 else brit)(p, .02 * sin(q * TAU)), 90 + i * 216, 880 + (i * 37) % 24, 330, ("mgm", i % 3 == 0, i), t + i * .3, 6, 3.)
    im = L.over(im)
    def bank(p): r = A(520); p.grad(0, 800, 0, H, (190, 152, 108), (142, 108, 74)).blob([(-60, H + 60), (-60, 850), (300, 806), (700, 826), (1100, 800), (1500, 824), (1980, 806), (1980, H + 60)], .6); p.col((120, 90, 62)); [p.line([(x, y), (x + r.uniform(14, 50), y + r.uniform(-4, 4))], 4, 0) for x, y in zip(r.uniform(0, W, 90), r.uniform(850, 1060, 90))]
    im = on(im, full(bank))
    for j, (x, y, t0) in enumerate(((560, 240, 1.2), (1330, 300, 3.4), (900, 200, 5.6), (1640, 260, 7.8))):
        u = (t - t0) / 1.6
        if -.4 < u < 0: im = on(im, full(lambda p: p.col((40, 34, 32)).ell(x + 900 * -u * 1.6, y + 300 * u, 15)))
        if 0 <= u < 1: im = puff(im, x, y - 40 * u, 46 + 80 * u, 1 - u, 521 + j); im = on(im, full(lambda p: (p.col((104, 138, 78)), [p.ell(x + (i * 67 % 190 - 95) * (1 + u), y + 500 * u * u + (i * 41) % 60, 13, 7) for i in range(12)])))
    return im


def _rain(im, t):
    from PIL import Image
    r = A(531); k = min(1., t / 1.2); q = full(lambda p: (p.col((96, 120, 146)), [p.line([((x + y * -.16 + 40) % W, y), ((x + y * -.16 + 40) % W - 11, y + 54)], 3.4, 0) for x, y in ((a, (b_ + t * v) % (H + 80) - 60) for a, b_, v in zip(r.uniform(0, W, int(330 * k)), r.uniform(0, H, 330), r.uniform(900, 1300, 330)))])).astype(np.float32); a = q[..., 3:] / 255 * .72; return np.clip(im * (1 - a) + q[..., :3] * a, 0, 255).astype(np.uint8)


@hand(post=_rain)
def rain_powder(t):
    """heavy rain: on one side the powder is covered with cloth, on the other side it gets wet"""
    def b(p):
        p.grad(0, 0, 0, 620, (160, 166, 176), (206, 206, 202)).poly([(0, 0), (W, 0), (W, 700), (0, 700)]); hills(p, 540, 24, 532, (184, 188, 166)); ground(p, 630, (184, 172, 128), 6, 533); p.col((166, 178, 184)); [p.ell(x, y, w, w * .16) for x, y, w in ((420, 960, 220), (960, 1030, 260), (1540, 940, 230), (1180, 820, 120))]
        def keg(x, y): p.grad(x - 52, 0, x + 52, 0, (172, 122, 76), (100, 68, 44)).blob([(x - 42, y), (x - 56, y - 66), (x - 42, y - 132), (x + 42, y - 132), (x + 56, y - 66), (x + 42, y)], .7); p.col((66, 48, 36)); [p.line([(x - 50, y - d), (x + 50, y - d)], 7, 0) for d in (32, 100)]; p.col((44, 40, 40)).ell(x, y - 132, 42, 11)
        [keg(x, y) for x, y in ((1330, 880), (1460, 860), (1590, 884), (1400, 980), (1530, 984), (1700, 960))]
        c = (170, 104, 74); [keg(x, 900) for x in (300, 420, 540)]; p.grad(200, 0, 660, 0, dk(c, 1.08), dk(c, .74)).blob([(190, 920), (220, 800), (290, 742), (430, 722), (570, 744), (640, 800), (672, 920), (560, 896), (430, 912), (300, 896)], .8); p.col(dk(c, .6)); [p.line([(x, 750), (x + d, 890)], 5) for x, d in ((300, -50), (380, -16), (470, 16), (560, 46))]
    im = still("rpw", b); L = Layer(); live(L, lambda p, q: brit(p, .02 * sin(q * TAU), 0, "point"), 120, 1000, 430, "rpa", t, 6, 3.); live(L, lambda p, q: man(p, .02 * sin(q * TAU), dict(MAR[1], **NOW), 0, "raise"), 1810, 1010, 430, "rpb", t, 6, 2.4, True); im = L.over(im)
    return on(im, full(lambda p: (p.col((236, 244, 248)), [p.ell(x, y, 5 + 16 * u, 2 + 5 * u) for x, y, u in ((230 + (i * 173) % 1560, 860 + (i * 97) % 190, (t * 1.6 + i * .21) % 1) for i in range(18))])))


@hand()
def turban_feet(t):
    """a young ruler has thrown his turban at the feet of his commander"""
    def b(p): c = (196, 86, 66); p.col((238, 222, 188)).poly([(0, 0), (W, 0), (W, H), (0, H)]); [p.col(c if i % 2 else (246, 232, 200)).poly([(960, -260), (i * 190 - 380, 760), (i * 190 - 190, 760)]) for i in range(15)]; p.grad(0, 740, 0, H, (176, 62, 52), (120, 40, 38)).poly([(0, 760), (W, 760), (W, H), (0, H)]); p.col((224, 186, 110)); [p.line([(0, y), (W, y)], 7, 0) for y in (786, 1050)]; [p.poly([(x, 918), (x + 60, 868), (x + 120, 918), (x + 60, 968)]) for x in range(40, W, 210)]; p.col((120, 40, 38)); [p.poly([(x + 28, 918), (x + 60, 892), (x + 92, 918), (x + 60, 944)]) for x in range(40, W, 210)]
    im = still("tbf", b); L = Layer(); live(L, lambda p, q: man(p, .012 * sin(q * TAU), dict(cloth=(66, 92, 84), hat="turban", hatc=(236, 226, 200), cloak=(110, 70, 46), beard=True, **NOW), 0), 1370, 1000, 760, "tbj", t, 8, 4., True); im = L.over(im); L = Layer()
    def kneel(p, q): z = (222, 176, 84); n = .006 * sin(q * TAU); p.col(dk(z, .7)).limb(-.10, .10, .20, .08, .10, .06).limb(-.10, .12, -.34, .05, .08, .04); p.grad(-.25, .7, .25, .1, z, dk(z, .7)).blob([(.06, .62 + n), (-.12, .54 + n), (-.24, .10), (.16, .05), (.20, .36), (.18, .56 + n)]); p.col(dk(z, .9)).limb(.10, .54, .36, .42, .045, .036).limb(.36, .42, .52, .46, .034, .026); head(p, .15, .70 + n, dict(hat="bare"), .28)
    live(L, kneel, 560, 1000, 760, "tbn", t, 8, 3.6, box=(-.6, -.1, 1., 1.1)); im = L.over(im); k = soft(t, .6, 1.8); x, y = 860 + 190 * k, 780 + 210 * k - 240 * k * (1 - k)
    def tb(p): c = p.c; c.save(); c.translate(x, y); c.rotate(.5 * (1 - k)); p.col((60, 24, 24)).ell(4, 44, 128, 20) if k > .97 else None; q = (240, 232, 212); p.grad(-110, 0, 110, 0, q, dk(q, .7)).blob([(-112, 34), (-120, -10), (-70, -66), (10, -84), (84, -60), (122, -6), (108, 36), (0, 48)], .9); p.col(dk(q, .58)); [p.line([(-104 + i * 12, 20 - i * 15), (0, -4 - i * 17), (108 - i * 14, 14 - i * 13)], 6) for i in range(5)]; p.col((222, 176, 78)).ell(10, -40, 21, 25); p.col((176, 40, 46)).ell(10, -40, 11, 14); p.col((240, 236, 226)).blob([(8, -62), (30, -120), (74, -150), (50, -104), (18, -60)]); c.restore()
    return on(im, full(tb))


@hand()
def silver_boats(t):
    """boats full of treasure chests go down a wide river"""
    def b(p): p.grad(0, 0, 0, 520, (206, 214, 220), (248, 230, 196)).poly([(0, 0), (W, 0), (W, 560), (0, 560)]); hills(p, 480, 26, 541, (196, 204, 172)); p.grad(0, 500, 0, H, (190, 212, 208), (124, 164, 170)).poly([(0, 510), (W, 510), (W, H), (0, H)])
    im = still("slb", b); L = Layer(); [stand(L, lambda p, i=i: palm(p, i), x, 520, 190, ("sbp", i % 3), box=(-.8, -.05, .8, 1.7)) for i, x in enumerate((90, 210, 620, 1110, 1240, 1700, 1830))]; im = L.over(im, (1, 1, 1), (236, 228, 206), .2); r = A(542); im = on(im, full(lambda p: (p.col((236, 246, 248)), [p.line([((x + t * 60) % (W + 160) - 80, y), ((x + t * 60) % (W + 160), y + 4 * sin(t * 2 + x))], 4) for x, y in zip(r.uniform(0, 2080, 50), r.uniform(560, 1060, 50))])))
    def boat(p, x, y, s, k):
        c = p.c; c.save(); c.translate(x, y + 6 * sin(t * 1.4 + k)); c.scale(s, s); c.rotate(.012 * sin(t * 1.2 + k)); m = (134, 92, 58)
        p.col((92, 62, 42)).line([(-60, 0), (-60, -430)], 13, 0); p.grad(-200, 0, 90, 0, (240, 226, 190), (200, 178, 134)).poly([(-210, -410), (90, -424), (106, -150), (-190, -140)]); p.col((160, 134, 96)); [p.line([(-206 + i * 4, -410 + i * 66), (92 + i * 4, -424 + i * 66)], 4, 0) for i in range(5)]
        for a, b_ in ((-300, 0), (-170, 0), (130, 0), (260, 0), (-235, -76), (195, -76)): p.grad(a, 0, a + 116, 0, (178, 128, 78), (120, 82, 52)).poly([(a, b_ - 10), (a, b_ - 82), (a + 116, b_ - 82), (a + 116, b_ - 10)]); p.col((222, 180, 90)).line([(a + 58, b_ - 84), (a + 58, b_ - 8)], 9, 0); p.col((70, 48, 36)).line([(a, b_ - 58), (a + 116, b_ - 58)], 5, 0)
        [coin(p, -20 + (i * 37) % 130, -16 - (i // 4) * 15, 21) for i in range(14)]
        p.grad(0, -20, 0, 100, dk(m, 1.15), dk(m, .65)).blob([(-470, -76), (-400, -12), (0, -6), (400, -12), (500, -96), (450, 20), (330, 84), (0, 96), (-330, 84), (-430, 20)], .7); p.col((220, 180, 100)).line([(-440, -14), (0, 14), (450, -20)], 9); c.restore()
    for i, (x, y, s) in enumerate(((1500, 640, .42), (820, 670, .50), (200, 700, .56), (1150, 900, .98), (160, 960, 1.06))): im = on(im, full(lambda p: boat(p, (x + t * (14 + 26 * s) + 600) % (W + 1100) - 540, y, s, i))) if i != 9 else im
    birds(im, t, 200, 8, 21); return im


@hand()
def grain_lock(t):
    """a famine: the grain store is locked, empty bowls and tired people outside"""
    def b(p):
        c = (206, 176, 132); wall(p, c, 780, 551); p.grad(0, 780, 0, H, (196, 166, 118), (150, 120, 82)).poly([(0, 780), (W, 780), (W, H), (0, H)]); p.col((120, 92, 62)); r = A(552); [p.line([(x, y), (x + r.uniform(-50, 50), y + r.uniform(14, 40)), (x + r.uniform(-90, 90), y + r.uniform(40, 80))], 4, 0) for x, y in zip(r.uniform(0, W, 46), r.uniform(800, 1010, 46))]
        p.col((86, 58, 40)).poly([(700, 800), (700, 230), (1220, 230), (1220, 800)]); p.grad(720, 0, 1200, 0, (154, 106, 68), (112, 76, 50)).poly([(724, 800), (724, 254), (1196, 254), (1196, 800)]); p.col((70, 48, 36)); [p.line([(x, 254), (x, 800)], 6, 0) for x in range(803, 1196, 79)]; p.col((96, 98, 106)); [p.poly([(700, y), (1220, y), (1220, y + 34), (700, y + 34)]) for y in (330, 660)]; p.col((60, 62, 70)); [p.ell(x, y + 17, 8) for y in (330, 660) for x in range(740, 1200, 88)]
        p.col((60, 42, 32)).poly([(1420, 560), (1420, 360), (1660, 360), (1660, 560)]); [sack(p, x, 556, .52, seed=i) for i, x in enumerate((1480, 1600))]; p.col((84, 86, 94)); [p.line([(x, 352), (x, 566)], 11, 0) for x in range(1440, 1660, 42)]
    im = still("gll", b)
    def lock(p): a = .05 * sin(t * 1.6); c = p.c; c.save(); c.translate(960, 500); c.rotate(a); p.col((76, 78, 86)).line([(-52, 20), (-52, -40), (-34, -74), (0, -88), (34, -74), (52, -40), (52, 20)], 21); p.grad(-90, 0, 90, 0, (196, 156, 84), (128, 92, 48)).blob([(-88, 14), (-92, 90), (-70, 140), (70, 140), (92, 90), (88, 14)], .5); p.col((50, 36, 28)).ell(0, 64, 17); p.poly([(-9, 66), (9, 66), (14, 112), (-14, 112)]); c.restore()
    im = on(im, full(lock)); L = Layer()
    def sit(p, q, z): n = .008 * sin(q * TAU); p.col(dk(z, .7)).limb(.0, .10, .24, .30, .07, .05).limb(.24, .30, .32, .02, .045, .035); p.grad(-.25, .7, .25, .1, z, dk(z, .7)).blob([(-.02, .62 + n), (-.16, .52 + n), (-.22, .04), (.16, .02), (.18, .38), (.12, .56 + n)]); p.col(dk(z, .85)).limb(.04, .52, .22, .36, .036, .028); head(p, .10, .67 + n, dict(hat="hood", hatc=dk(z, .8)), .5)
    for i, (x, z, f) in enumerate(((210, (150, 96, 74), 0), (470, (104, 112, 124), 0), (1480, (128, 104, 66), 1), (1750, (140, 84, 84), 1))): live(L, lambda p, q, z=z: sit(p, q, z), x, 960 + (i % 2) * 40, 420, ("gls", i), t + i * .7, 8, 4.6, bool(f), box=(-.6, -.1, .8, 1.1))
    im = L.over(im); return on(im, full(lambda p: [(p.col((104, 74, 52)).blob([(x - 62, 990), (x - 44, 1036), (x + 44, 1036), (x + 62, 990)], .8), p.col((66, 48, 38)).ell(x, 990, 62, 15)) for x in (690, 850, 1010, 1170, 1320)]))


def _tl(im, t): im = tongues_on(im, 300, 420, 46, 74, t, 1); return tongues_on(im, 1500, 470, 42, 66, t, 2)
def tongues_on(im, x, y, w, h, t, s):
    q = full(lambda p: tongues(p, x, y, w, h, t, s)).astype(np.float32); a = q[..., 3:] / 255; return np.clip(im * (1 - a) + q[..., :3] * a, 0, 255).astype(np.uint8)


@hand(night=True, post=_tl)
def tea_harbour(t):
    """Boston, a night in 1773: chests of tea fly from a ship into the harbour"""
    def b(p):
        p.grad(0, 0, 0, 600, (120, 134, 170), (186, 190, 206)).poly([(0, 0), (W, 0), (W, 640), (0, 640)]); r = A(561); c = (170, 160, 160)
        for i in range(9): x = i * 220 - 20; h = r.uniform(110, 200); p.col(dk(c, r.uniform(.8, 1.))).poly([(x, 610), (x, 610 - h), (x + 95, 610 - h - 66), (x + 190, 610 - h), (x + 190, 610)]); p.col((90, 86, 92)); [p.poly([(x + d, 610 - h + 40), (x + d + 24, 610 - h + 40), (x + d + 24, 610 - h + 74), (x + d, 610 - h + 74)]) for d in (34, 84, 132)]
        p.grad(0, 600, 0, H, (120, 146, 166), (74, 98, 124)).poly([(0, 606), (W, 606), (W, H), (0, H)])
    im = still("thb", b, (150, 160, 186)); y0 = 700 + 5 * sin(t)
    def ship(p):
        m = (96, 70, 50); [p.col(m).line([(x, y0 - 60), (x, 40)], 19, 0) for x in (560, 1080)]; [p.col(m).line([(x - 220, y), (x + 220, y)], 11, 0) for x in (560, 1080) for y in (150, 340)]; [p.col((206, 200, 186)).blob([(x - 214, y + 6), (x - 100, y + 34), (x, y + 10), (x + 100, y + 34), (x + 214, y + 6), (x, y - 6)], .7) for x in (560, 1080) for y in (150, 340)]; [p.line([(a, y0 - 60), (b_, 60)], 4, 0) for a, b_ in ((330, 560), (780, 560), (860, 1080), (1300, 1080))]
        p.grad(0, y0 - 100, 0, y0 + 170, (150, 106, 70), (80, 56, 42)).blob([(130, y0 - 130), (200, y0 - 40), (180, y0 + 90), (280, y0 + 170), (800, y0 + 180), (1350, y0 + 160), (1480, y0 + 40), (1560, y0 - 110), (1400, y0 - 60), (800, y0 - 40), (300, y0 - 60)], .7); p.col((222, 196, 140)).line([(190, y0 - 6), (800, y0 + 30), (1500, y0 - 20)], 17)
    im = on(im, full(ship)); L = Layer(); [live(L, lambda p, q, i=i: man(p, .05 * sin(q * TAU), dict(cloth=[(120, 90, 70), (90, 96, 110), (110, 70, 60)][i % 3], hat="hood", weapon="none", shield=None), 0, "raise" if i % 2 else "point"), 330 + i * 230, y0 - 30, 250, ("thm", i), t + i * .4, 8, 1.6) for i in range(5)]; im = L.over(im)
    def box(p, x, y, a, s=1.): c = p.c; c.save(); c.translate(x, y); c.rotate(a); c.scale(s, s); p.grad(-60, 0, 60, 0, (204, 160, 104), (146, 106, 66)).poly([(-60, -46), (60, -46), (60, 46), (-60, 46)]); p.col((92, 64, 42)).line([(-60, -46), (60, -46), (60, 46), (-60, 46), (-60, -46)], 7, 0).line([(-60, -46), (60, 46)], 6, 0).line([(60, -46), (-60, 46)], 6, 0); c.restore()
    def d(p):
        p.col((92, 118, 140)).poly([(0, 850), (W, 850), (W, H), (0, H)]); p.col((200, 214, 224)); [p.line([((x * 97 + t * 30) % (W + 100) - 50, 868 + (x * 53) % 200), ((x * 97 + t * 30) % (W + 100) + 30, 870 + (x * 53) % 200)], 5) for x in range(30)]
        for i in range(5):
            u = ((t * .42 + i * .2) % 1); x = 420 + i * 240 + 150 * u
            if u < .62: k = u / .62; box(p, x, y0 - 250 - 240 * k * (1 - k) * 1.6 + 470 * k * k, 5 * k + i)
            else: k = (u - .62) / .38; p.col((226, 236, 242)); [p.line([(x + d, 900), (x + d * 1.7, 900 - 130 * k * (1 - k) * 4)], 8, 0) for d in (-46, -16, 18, 50)]; p.ell(x, 906, 60 + 90 * k, 10 + 10 * k)
        [box(p, x, y + 5 * sin(t * 1.3 + x), a, .9) for x, y, a in ((250, 960, .3), (980, 1000, -.25), (1420, 950, .18), (1720, 1010, -.4))]
    return on(im, full(d))


@hand()
def sepoy_line(t):
    """the Company's army: long lines of Indian soldiers in red coats, one European officer on a horse"""
    def b(p): hills(p, 520, 36, 571, (212, 206, 178)); ground(p, 640, SAND, 8, 572)
    im = still("spl", b); go = t * 46
    for n, (y, px, m, tint) in enumerate(((720, 170, 15, .42), (840, 260, 11, .18), (1020, 400, 8, 0))):
        L = Layer(); sp = (W + 400) / m; [live(L, lambda p, q: sepoy(p, q, 1.), (i * sp + go * (px / 400)) % (W + 400) - 200, y, px, ("spm", n), t, 16, 1.1) for i in range(m)]; im = L.over(im, (1.02, 1., .97), (226, 212, 184), tint) if tint else L.over(im)
    L = Layer()
    def off(p, q): rider(p, q, dict(cloth=RED, hat="bare", weapon="sword", shield=None, cloak=(60, 54, 66)), (120, 84, 56), "walk"); c = p.c; c.save(); c.translate(0, 0); c.restore()
    live(L, off, 300 + go * .9, 900, 360, "spo", t, 16, 1.3); im = L.over(im); return on(im, full(lambda p: [p.col((214, 194, 156)).ell((x * 211 + go) % (W + 80) - 40, 1040 + (x * 17) % 30, 40, 9) for x in range(10)]))


@hand(post=names(("نواب کا کیمپ", "NAWAB'S CAMP", 760, 2, "ink", 60, .5), ("میر مدن", "MIR MADAN", 560, 330, "blue", 56, .9), ("رائے درلبھ", "RAI DURLABH", 1560, 168, "blue", 52, .9), ("یار لطف", "YAR LUTF", 1700, 420, "blue", 52, .9), ("میر جعفر", "MIR JAFAR", 1640, 690, "red", 64, .9), ("کلائیو", "CLIVE", 372, 800, "red", 62, .5), ("آم کا باغ", "MANGO GROVE", 760, 930, "ink", 56, .5), ("دریا", "RIVER", 110, 470, "ink", 54, .5), ("یہ تینوں ہلے ہی نہیں", "THESE THREE NEVER MOVED", 1196, 452, "red", 48, 5.0)))
def plan_1757(t):
    """plan of Plassey: Mir Madan attacks and falls, the three big wings never move, Clive walks into the camp"""
    BL, RD = (74, 106, 160), (196, 66, 52); r = A(581); a, die, adv = soft(t, 1.4, 3.4), soft(t, 3.6, 4.6), soft(t, 6.4, 9.2)
    def block(p, x, y, w, h, c, n=6, rot=0.):
        k = p.c; k.save(); k.translate(x, y); k.rotate(rot); p.col(dk(c, .55)).poly([(-w / 2 - 4, -h / 2 - 4), (w / 2 + 4, -h / 2 - 4), (w / 2 + 4, h / 2 + 4), (-w / 2 - 4, h / 2 + 4)]); p.col(c).poly([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]); p.col(dk(c, .5)); [p.line([(-w / 2 + (j + .5) * w / n, -h * .28), (-w / 2 + (j + .5) * w / n, h * .28)], 3, 0) for j in range(n)]; k.restore()
    def ar(p, P, c, w=15): p.col(c).line(P, w); (x0, y0), (x, y) = P[-2], P[-1]; g = math.atan2(y - y0, x - x0); p.poly([(x + 44 * cos(g), y + 44 * sin(g)), (x + 27 * cos(g + 2.1), y + 27 * sin(g + 2.1)), (x + 27 * cos(g - 2.1), y + 27 * sin(g - 2.1))])
    def d(p):
        p.grad(0, 0, 260, 0, (170, 200, 210), (196, 216, 218)).blob([(-60, -40), (190, -40), (250, 180), (180, 420), (250, 660), (170, 880), (230, 1140), (-60, 1140)], .8); p.col((206, 190, 156)); [p.line([(x, y), (x + 20, y - 3)], 2, 0) for x, y in zip(r.uniform(280, 1880, 60), r.uniform(120, 1040, 60))]
        p.col((120, 92, 64)).line([(330, 250), (500, 262), (700, 246), (900, 262), (1090, 244)], 13); [tent_(p, x, 216, 56) for x in range(380, 1080, 96)]
        [(p.col((92, 66, 46)).line([(x, y), (x, y - 26)], 9, 0), p.col((120, 150, 86)).ell(x, y - 44, 34, 27)) for x in range(480, 1060, 82) for y in (900, 960)]
        block(p, 760, 830 - 470 * adv, 330, 46, RD, 10)
        if 0 < adv < 1: ar(p, [(960, 826), (960, 826 - 440 * adv - 8)], dk(RD, .9))
        if die < 1: block(p, 560, 500 + 190 * a, 260 * (1 - .75 * die), 50 * (1 - .5 * die), BL, 8)
        if a > .02 and die < .8: ar(p, [(400, 500), (400, 500 + 180 * a + 6)], dk(BL, .9))
        block(p, 1330, 330, 360, 60, BL, 10, .42); block(p, 1500, 560, 360, 60, BL, 10, 1.0); block(p, 1420, 830, 380, 60, BL, 10, 1.62)
        [p.col((40, 32, 30)).ell(x, y, 10) for x, y in ((330, 560), (360, 600), (330, 640))]
    def tent_(p, x, y, s): p.col((214, 176, 120)).poly([(x - s * .6, y), (x, y - s), (x + s * .6, y)]); p.col((130, 96, 62)).line([(x - s * .6, y), (x, y - s), (x + s * .6, y)], 5, 0)
    im = base(d, (240, 230, 206))
    if t > 1: [im := puff(im, x, y - 30 * ((t * .5 + i * .3) % 1), 18 + 34 * ((t * .5 + i * .3) % 1), 1 - ((t * .5 + i * .3) % 1) * 1.2, 583 + i) for i, (x, y) in enumerate(((620, 760), (900, 764), (360, 520)))]
    return im
