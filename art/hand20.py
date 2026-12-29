"""PEN SCENES OF tk020 (Second Battle of Panipat, 1556). Use: python hand.py sheet x.jpg NAME | make NAME"""
from hand19 import *
from hand19 import _
from hand import _Flip, _B2
MUG = [dict(cloth=(70, 100, 146), hat="turban", hatc=(238, 230, 208)), dict(cloth=(96, 118, 86), hat="turban", hatc=(214, 180, 120)), dict(cloth=(120, 86, 126), hat="turban", hatc=(232, 220, 190)), dict(cloth=(188, 146, 82), hat="turban", hatc=(150, 60, 48)), dict(cloth=(60, 88, 128), hat="helm", armour=True)]
SUR = [dict(cloth=(176, 72, 54), hat="turban", hatc=(236, 216, 170)), dict(cloth=(196, 134, 62), hat="turban", hatc=(150, 52, 44)), dict(cloth=(150, 104, 66), hat="helm"), dict(cloth=(206, 178, 130), hat="turban", hatc=(190, 70, 50))]
NOW = dict(weapon="none", shield=None)


@hand()
def bazaar(t):
    """a market street: a trader weighs goods, sacks of saltpetre and grain"""
    def b(p):
        ground(p, 700, SAND, 5, 201); r = A(202)
        for i in range(7): x = -40 + i * 290; h = r.uniform(420, 560); q = dk((222, 196, 152), r.uniform(.9, 1.06)); p.grad(x, 0, x + 280, 0, dk(q, 1.06), dk(q, .84)).poly([(x, 712), (x, 712 - h), (x + 278, 712 - h), (x + 278, 712)]); p.col(dk(q, .62)).line([(x - 6, 712 - h), (x + 284, 712 - h)], 9, 0); [arch(_Flip(p, 712 - h * .56), x + 70 + j * 140, 0, 60, 120, (110, 80, 58)) for j in range(2)]; arch(_Flip(p, 712), x + 140, 0, 190, 230, (120, 86, 60)); arch(_Flip(p, 712), x + 140, 0, 168, 214, (76, 54, 42))
        for x, c in ((180, (176, 66, 54)), (820, (80, 110, 150)), (1440, (196, 150, 70))):
            p.col((104, 72, 46)); [p.line([(x + d, 800), (x + d, 430)], 13, 0) for d in (-200, 230)]
            for j in range(9): p.col(c if j % 2 else (240, 230, 204)).poly([(x - 240 + j * 57, 470), (x - 200 + j * 48, 396), (x - 152 + j * 48, 396), (x - 183 + j * 57, 470), (x - 211 + j * 57, 494)])
    im = still("bzr", b); L = Layer()
    for i, (x, y, f) in enumerate(((380, 860, 0), (1500, 850, 0), (1790, 866, 1))): live(L, lambda p, q, i=i: man(p, q, dict(SUR[i], **NOW), .75), x + (24 * t if not f else -20 * t), y, 300, ("bzm", i), t + i, 16, 1.6, f)
    im = L.over(im, (1.04, 1., .97), (226, 212, 186), .2)
    def d(p):
        [sack(p, x, y, s, c, tie, i) for i, (x, y, s, c, tie) in enumerate(((180, 1000, .9, (216, 196, 156), False), (400, 1020, .95, (190, 160, 112), True), (1560, 1016, 1., (222, 204, 166), False), (1790, 1000, .92, (190, 160, 112), True)))]; p.grad(0, 900, 0, 1040, (150, 104, 64), (92, 62, 40)).poly([(700, 930), (1300, 930), (1340, 990), (660, 990)]); p.col((92, 62, 40)).poly([(660, 990), (1340, 990), (1340, 1060), (660, 1060)]); [p.col(c).blob([(x - 60, 934), (x, 884), (x + 60, 934)]) for x, c in ((760, (240, 236, 226)), (1240, (206, 150, 70)))]
        x, y = 1098, 640 + 4 * sin(t * 2); a = .10 * sin(t * 1.5); g = (190, 146, 70); p.col(dk(g, .7)).line([(x - 112 * cos(a), y - 112 * sin(a)), (x + 112 * cos(a), y + 112 * sin(a))], 11, 0)
        for s in (-1, 1): X, Y = x + s * 112 * cos(a), y + s * 112 * sin(a); p.col((90, 70, 50)); [p.line([(X, Y), (X + v * 52, Y + 130)], 3.4, 0) for v in (-1, 0, 1)]; p.col(g).blob([(X - 60, Y + 128), (X, Y + 160), (X + 60, Y + 128)]); p.col((240, 236, 226) if s > 0 else (110, 110, 116)).blob([(X - 34, Y + 128), (X, Y + (92 if s > 0 else 100)), (X + 34, Y + 128)])
    L = Layer(); live(L, lambda p, q: man(p, .02 * sin(q * TAU), dict(cloth=(214, 160, 84), hat="turban", hatc=(176, 62, 48), **NOW), 0, "point"), 950, 1000, 470, "hem", t, 6, 3.); im = L.over(im); return on(im, full(d))


@hand()
def library_stairs(t):
    """the steep stone stairs of a library tower; a book and a turban come tumbling down"""
    N = 11; X = lambda i: 520 + i * 92; Y = lambda i: 230 + i * 74
    def b(p):
        q = (214, 186, 146); r = A(211); p.col(q).poly([(0, 0), (W, 0), (W, H), (0, H)]); p.col(dk(q, .74))
        for j in range(15): y = j * 74; p.line([(0, y), (W, y)], 3.4, 0); [p.line([(x, y), (x, y + 74)], 3.4, 0) for x in np.arange((60 if j % 2 else 0), W, 150)]
        p.col((250, 240, 214)).poly([(120, 230), (120, 60), (260, -20), (430, 60), (430, 230)]); p.col((110, 78, 54)).line([(120, 230), (120, 60), (260, -20), (430, 60), (430, 230)], 12, 0)
        for i in range(3): p.col((122, 84, 54)).poly([(1250 + i * 210, 330), (1250 + i * 210, 60), (1430 + i * 210, 60), (1430 + i * 210, 330)]); p.col((70, 48, 34)).poly([(1262 + i * 210, 318), (1262 + i * 210, 72), (1418 + i * 210, 72), (1418 + i * 210, 318)]); [p.col([(170, 60, 50), (70, 100, 140), (190, 150, 70), (90, 116, 80)][(i + j + k) % 4]).poly([(1270 + i * 210 + k * 24, 314 - j * 122), (1270 + i * 210 + k * 24, 224 - j * 122), (1290 + i * 210 + k * 24, 224 - j * 122), (1290 + i * 210 + k * 24, 314 - j * 122)]) for j in range(2) for k in range(6)]
        P = [(0, 230), (520, 230)]; [P.extend([(X(i + 1), Y(i)), (X(i + 1), Y(i + 1))]) for i in range(N)]; P += [(W, Y(N)), (W, H), (0, H)]; p.grad(0, 200, W, H, (196, 164, 122), (140, 108, 78)).poly(P); p.col((96, 68, 50)).line([(0, 230), (520, 230)] + [v for i in range(N) for v in ((X(i + 1), Y(i)), (X(i + 1), Y(i + 1)))] + [(W, Y(N))], 9, 0); p.col((236, 214, 176)); [p.line([(X(i) + 6, Y(i) + 9), (X(i + 1) - 6, Y(i) + 9)], 6, 0) for i in range(N)]; p.col(dk(q, .6)); [p.line([(x, y), (x + r.uniform(20, 80), y + 4)], 3, 0) for x, y in zip(r.uniform(0, 1500, 60), r.uniform(700, 1070, 60))]
    im = still("lst", b)
    def fall(t0, sp):                                                   # position on the stairs: bounces from step to step
        u = max(0, t - t0) * sp; i = min(int(u), N + 1); f = u - int(u); x = X(min(u, N + 1.6)) + 40; y = Y(min(i, N)) + (74 if i < N else 0) * f - 120 * f * (1 - f) * (1 if i < N else .2); return x, y, min(u, N + 1.6)
    def d(p):
        c = p.c
        for t0, sp, kind in ((1.0, 2.1, 0), (1.5, 1.9, 1), (2.3, 2.3, 2)):
            x, y, u = fall(t0, sp); c.save(); c.translate(x, y - 44); c.rotate(u * 2.1 if u < N + 1 else 0)
            if kind == 0: q = (236, 226, 200); p.grad(0, -50, 0, 50, q, dk(q, .8)).blob([(-78, 26), (-70, -20), (-20, -50), (40, -44), (78, -8), (74, 28), (0, 42)]); p.col(dk(q, .66)); [p.line([(-70, 20 - j * 17), (0, 32 - j * 20), (72, 16 - j * 14)], 5) for j in range(4)]; p.col((190, 60, 50)).ell(20, -44, 16)
            else: q = (150, 54, 46) if kind == 1 else (60, 90, 130); p.col(dk(q, .8)).poly([(-60, -40), (60, -40), (60, 40), (-60, 40)]); p.col((244, 234, 206)).poly([(-50, -30), (68, -30), (68, 30), (-50, 30)]); p.col(q).poly([(-60, -44), (56, -44), (56, 24), (-60, 24)]); p.col((214, 172, 88)).line([(-46, -32), (42, -32), (42, 12), (-46, 12), (-46, -32)], 4, 0)
            c.restore()
    return on(im, full(d))


@hand()
def garden_crown(t):
    """a brick platform in a garden far from the capital: a boy of thirteen becomes king"""
    def b(p):
        hills(p, 470, 60, 221, (208, 208, 176)); p.col((206, 208, 160)).poly([(0, 520), (W, 520), (W, H), (0, H)]); r = A(222); q = (196, 126, 90)
        for x, y, s in ((120, 640, 1.3), (330, 590, 1.), (1600, 600, 1.05), (1810, 650, 1.35)): p.col((112, 84, 58)).line([(x, y), (x + 8 * s, y - 130 * s), (x - 6 * s, y - 210 * s)], 28 * s); [p.col(dk((112, 138, 84), z)).ell(x + a * s, y - bb * s, 84 * s, 70 * s) for a, bb, z in ((-70, 240, .85), (66, 250, .96), (0, 316, 1.1))]
        for k, (x0, x1, y0, y1) in enumerate(((430, 1490, 1000, 900), (560, 1360, 900, 810))): p.grad(x0, 0, x1, 0, dk(q, .9), dk(q, 1.1)).poly([(x0, y0), (x0, y1), (x1, y1), (x1, y0)]); p.col(dk(q, .66)); [p.line([(x0, y), (x1, y)], 2.6, 0) for y in np.arange(y1 + 20, y0, 20)]; [p.line([(x + (22 if j % 2 else 0), y), (x + (22 if j % 2 else 0), y + 20)], 2.4, 0) for j, y in enumerate(np.arange(y1, y0 - 4, 20)) for x in np.arange(x0 + 8, x1 - 20, 48)]; p.col(dk(q, 1.2)).poly([(x0 - 12, y1), (x0 - 12, y1 - 15), (x1 + 12, y1 - 15), (x1 + 12, y1)])
        p.col((110, 74, 46)); [p.line([(x, 806), (x, 380)], 12, 0) for x in (700, 1220)]; p.grad(0, 300, 0, 420, (190, 62, 52), (130, 38, 34)).poly([(660, 400), (960, 300), (1260, 400), (1220, 440), (960, 356), (700, 440)]); p.col((214, 172, 88)).line([(660, 402), (960, 302), (1260, 402)], 9, 0); p.col((160, 54, 46)).poly([(760, 806), (820, 760), (1100, 760), (1160, 806)])
    im = still("gcr", b, (238, 232, 216)); L = Layer(); live(L, lambda p, q: seated(p, dict(cloth=(206, 160, 76), hat="turban", hatc=(244, 238, 220), beard=0), q), 960, 770, 300, "ak13", t, 8, 4.)
    for i, (x, f) in enumerate(((330, 0), (520, 0), (1400, 1), (1590, 1), (1760, 1))): live(L, lambda p, q, i=i: man(p, .02 * sin(q * TAU), dict(MUG[i], weapon="sword" if i == 4 else "none", shield=None), 0, "raise" if i in (1, 2) else "walk"), x, 1030, 400, ("gcn", i), t, 6, 3.4, f)
    live(L, lambda p, q: man(p, .01 * sin(q * TAU), dict(cloth=(110, 46, 60), hat="turban", hatc=(236, 226, 196), cloak=(90, 36, 48), **NOW), 0), 1180, 806, 340, "brm", t, 6, 4., True); im = L.over(im); birds(im, t, 190, 8, 9); return im


@hand(post=names(("کابل", "KABUL?", 300, 200, "ink", 110, 1.2), ("دہلی", "DELHI!", 1630, 200, "red", 110, 4.6)))
def tent_council(t):
    """council of war: all point back to Kabul, one man points to Delhi"""
    def b(p):
        p.grad(0, 0, 0, H, (232, 208, 168), (206, 176, 132)).poly([(0, 0), (W, 0), (W, H), (0, H)]); p.col((176, 84, 66)); [p.poly([(960, -60), (x, H), (x + 118, H)]) for x in range(-420, 2300, 236)]; p.col((224, 206, 168)).poly([(420, 200), (1500, 200), (1700, 800), (220, 800)]); p.col((214, 190, 148)).poly([(0, 800), (W, 800), (W, H), (0, H)]); p.col((110, 74, 46)); [p.line([(x, 820), (x, 90)], 20, 0) for x in (430, 1490)]; p.col((150, 54, 48)).poly([(380, 860), (1540, 860), (1720, 1040), (200, 1040)]); p.col((214, 172, 88)).line([(380, 860), (1540, 860), (1720, 1040), (200, 1040), (380, 860)], 9, 0)
    im = still("tco", b); L = Layer(); live(L, lambda p, q: seated(p, dict(cloth=(206, 160, 76), hat="turban", hatc=(244, 238, 220), beard=0), q), 990, 890, 330, "ak13", t, 8, 4.)
    for i, x in enumerate((330, 520, 700)): live(L, lambda p, q, i=i: man(p, .02 * sin(q * TAU), dict(MUG[i], **NOW), 0, "point"), x, 1010 + (i % 2) * 14, 440, ("tcm", i), t + i * .4, 6, 2.6, True)
    live(L, lambda p, q: man(p, .02 * sin(q * TAU), dict(cloth=(110, 46, 60), hat="turban", hatc=(236, 226, 196), cloak=(90, 36, 48), **NOW), 0, "point"), 1360, 1016, 490, "brp", t, 6, 3.); return L.over(im)


def _ts(p, t):
    k = 1 - soft(t, 6.2, 6.5)
    if k > 0: tongues(p, 1118, 640, 40, 74 * k, t, 2)


@hand(night=True, post=ink_over(_ts))
def tent_shadow(t):
    """a big tent at night: the shadows of two men on the cloth - then the lamp goes out"""
    k = 1 - soft(t, 6.2, 6.6)
    def b(p): p.grad(0, 0, 0, 700, (100, 110, 146), (170, 172, 190)).poly([(0, 0), (W, 0), (W, 760), (0, 760)]); p.col((250, 246, 226)).ell(330, 180, 54); hills(p, 620, 50, 231, (124, 128, 150)); ground(p, 780, (166, 158, 150), 8, 232)
    im = still("tsh", b); L = Layer(); [stand(L, lambda p, i=i: tent(p, [(150, 134, 116), (132, 118, 104)][i % 2]), x, 800, 130, ("sst", i % 2), box=(-.7, -.05, .7, 1.)) for i, x in enumerate((130, 380, 1640, 1830))]; im = L.over(im)
    def d(p):
        q = (232, 196, 132) if k > .5 else (120, 110, 112); p.grad(960, 300, 960, 960, dk(q, 1.05), dk(q, .86)).poly([(420, 960), (560, 470), (960, 210), (1360, 470), (1500, 960)]); p.col(dk((150, 60, 50), 1 if k > .5 else .6)).poly([(560, 470), (960, 210), (1360, 470), (1330, 510), (960, 274), (590, 510)]); p.col((70, 50, 44)); [p.line([(960, 230), (x, 958)], 5, 0) for x in (600, 780, 1140, 1320)]; p.line([(420, 960), (560, 470), (960, 210), (1360, 470), (1500, 960)], 8, 0); p.line([(960, 210), (960, 130)], 9, 0); p.line([(420, 960), (300, 990)], 6, 0).line([(1500, 960), (1620, 990)], 6, 0)
        if k > .5:
            s = (92, 66, 54); a = soft(t, 3.4, 5.4)                 # shadows only
            for x, f, up in ((800 + 90 * a, 1, a), (1010, -1, 0)): p.col(s).ell(x, 560, 34, 42); p.blob([(x - 46, 530), (x, 494), (x + 46, 530), (x, 546)]); p.blob([(x - 60, 940), (x - 58, 700), (x - 40, 610), (x + 40, 610), (x + 58, 700), (x + 60, 940)]); p.limb(x + f * 26, 640, x + f * (96 + 20 * up), 690 - 110 * up, 19, 13)
            p.col((74, 52, 44)).line([(1118, 940), (1118, 660)], 12, 0).ell(1118, 650, 34, 11)
    im = on(im, full(d)); L = Layer(); stand(L, lambda p: man(p, 0, dict(MUG[4], weapon="spear"), 0), 1600, 1010, 400, "tsg", True); return L.over(im)


@hand()
def guns_taken(t):
    """horsemen ride down on the guns, the few guards run away"""
    def b(p): hills(p, 520, 44, 241, (214, 200, 172)); ground(p, 610, SAND, 9, 242)
    im = still("gtk", b); L = Layer()
    for i in range(3): stand(L, lambda p, i=i: gun(p, .05), 1010 + i * 250, 800 + i * 74, 190 + i * 24, ("ggn", i), True, box=(-1.6, -.1, 1.5, 1.3)); stand(L, lambda p, i=i: cart(p, i), 1330 + i * 240, 790 + i * 80, 180 + i * 20, ("gct", i), box=(-1.3, -.1, 1.5, 1.4))
    for i in range(5): live(L, lambda p, q, i=i: man(p, q, dict(SUR[i % 4], weapon="none", shield=None), 1.3), 1180 + i * 130 + t * (70 + 11 * i), 900 + (i * 53) % 130, 290, ("grn", i), t + i * .2, 16, .8)
    im = L.over(im); L = Layer(); c = crowd("muslim", 210, 6, 1, "rider", 16); [L.put(c.get(i, (t * 1.7 + i * .3) % 1), -420 + i * 190 + t * 122, 800 + (i * 67) % 90) for i in range(6)]; im = L.over(im, (1.04, 1., .97)); L = Layer(); c = crowd("muslim", 320, 6, 2, "rider", 16); [L.put(c.get(i * 2, (t * 1.8 + i * .4) % 1), -760 + i * 420 + t * 150, 1030 + (i % 2) * 20) for i in range(3)]; im = L.over(im)
    for j in range(5): im = puff(im, -200 + j * 190 + t * 120, 1000 - (j % 2) * 40, 60 + 8 * j, .42, 240 + j, (222, 206, 176))
    return im


def howdah(p, man_k=1., lean=0., col=(176, 58, 48)):
    """a big war elephant with a wooden seat, 'man_k' = how far the commander is still up (1 = stands, 0 = gone)"""
    c = p.c; g = (206, 160, 80)
    if man_k > 0: c.save(); c.rectangle(-2, 2.02, 4, 3); c.clip(); c.translate(-.14 - lean * .5, 1.44 - .86 * (1 - man_k)); c.scale(1.28, 1.28); c.rotate(lean * 1.2); man(p, 0, dict(cloth=(214, 160, 84), hat="turban", hatc=(176, 62, 48), armour=True, weapon="none", shield=None), 0, "raise" if man_k > .98 else "walk"); c.restore()
    p.grad(-.6, 0, .4, 0, dk(col, 1.1), dk(col, .7)).poly([(-.60, 1.70), (-.66, 2.10), (.36, 2.10), (.30, 1.70)]); p.col(g).line([(-.66, 2.10), (.36, 2.10)], .045, 0).line([(-.62, 1.88), (.33, 1.88)], .022, 0); [p.ell(x, 1.99, .035) for x in (-.5, -.32, -.14, .04, .22)]; p.col((92, 62, 40)).line([(-.60, 1.70), (-.62, 1.40)], .03, 0).line([(.30, 1.70), (.30, 1.36)], .03, 0)


HEM = dict(cloth=(150, 104, 66))


def _arr(p, t):
    p.col((44, 32, 28)); r = A(251)
    for i in range(34): q = (t * .55 + r.random()) % 1; x0, x1, y0 = r.uniform(1700, 2100), r.uniform(100, 1300), r.uniform(60, 420); x = x0 + (x1 - x0) * q; y = y0 + 340 * q * q + 60 * q; arrow(p, x, y, math.atan2(680 * q + 60, x1 - x0), 46)
    if 4.2 < t < 5.05: q = (t - 4.2) / .85; p.col((150, 30, 26)); arrow(p, 1960 - 1140 * q, 170 + 130 * q, math.atan2(130, -1140), 90)


@hand(post=ink_over(_arr))
def hemu_arrow(t):
    """the commander stands high on his elephant; one arrow - and he sinks down into the seat"""
    def b(p): hills(p, 540, 50, 252, (216, 202, 174)); ground(p, 640, SAND, 9, 253)
    im = still("hma", b); L = Layer(); rows(L, t, crowd("india", 96, 6, 1), 700, 16, -80, W + 80, 9, 1., 254); im = L.over(im, (1.04, 1., .96), (226, 212, 184), .32); L = Layer(); [live(L, lambda p, q: elephant(p, q, (128, 122, 118), True, SUR[0]), x + 12 * t, 790, 190, "hmb", t + x, 12, 2.2, box=(-1.1, -.1, 1.8, 2.7)) for x in (160, 1560)]; im = L.over(im, (1.03, 1., .97), (226, 212, 184), .18)
    k = 1 - soft(t, 5.05, 6.6); L = Layer(); x = 760 + 9 * t
    live(L, lambda p, q: elephant(p, q, (122, 116, 112), False, HEM), x, 1030, 320, "hmc", t, 16, 2.6, box=(-1.1, -.1, 1.8, 2.7)); stand(L, lambda p, k=round(k, 2): howdah(p, k, .5 * (1 - k)), x, 1030, 320, ("hmd", round(k, 2)), box=(-1.2, 1.2, 1.2, 3.2)); im = L.over(im); L = Layer()
    for i in range(5): run = max(0, t - 6.4); live(L, lambda p, q, i=i: man(p, q, dict(SUR[i % 4], weapon="spear" if i % 2 else "sword"), .9), [90, 330, 1330, 1560, 1780][i] + 12 * t - 90 * run, 1050, 300, ("hmf", i), t + i * .3, 16, 1.4, run > 0)
    return L.over(im)


@hand()
def empty_howdah(t):
    """the great elephant without its rider: the seat is empty, men look up, then run"""
    def b(p): hills(p, 520, 50, 262, (216, 202, 174)); ground(p, 620, SAND, 9, 263)
    im = still("eho", b); L = Layer(); rows(L, t, crowd("india", 100, 6, 1), 700, 18, -80, W + 80, 60, 1.5, 264, True); im = L.over(im, (1.04, 1., .96), (226, 212, 184), .30); L = Layer(); stand(L, lambda p: (elephant(p, .1, (122, 116, 112), False, HEM), howdah(p, 0)), 960, 1010, 390, "ehe", box=(-1.1, -.1, 1.8, 2.7)); im = L.over(im); L = Layer(); run = max(0, t - 3.6)
    for i, x in enumerate((170, 400, 1640, 1810)): f = x < 960; live(L, lambda p, q, i=i: man(p, q if run > 0 else 0, dict(SUR[i], weapon="none", shield=None), 1.2 if run > 0 else 0, "walk" if run > 0 else "point"), x + (-1 if f else 1) * 130 * run, 1050, 330, ("ehm", i, run > 0), t + i * .3, 16, .9, (not f) != (run > 0) if True else 0)
    im = L.over(im)
    for j in range(6): im = puff(im, (j * 370 + t * 50) % 2200 - 140, 1010 - (j % 3) * 60, 90 + 14 * (j % 3), .40, 265 + j, (222, 206, 176))
    return im


@hand()
def catch_elephant(t):
    """a rider gallops beside the runaway elephant and grabs the rope"""
    def b(p): hills(p, 520, 60, 271, (206, 204, 170)); ground(p, 620, SAND, 9, 272); r = A(273); [(p.col((108, 86, 60)).line([(x, y), (x + 6, y - 80), (x - 6, y - 130)], 14), [p.col(dk((122, 140, 88), z)).ell(x + a, y - bb, 58, 42) for a, bb, z in ((-44, 140, .85), (40, 150, 1.), (0, 190, 1.12))]) for x, y in zip(r.uniform(40, 1880, 12), r.uniform(610, 690, 12))]
    im = still("cel", b); x = 980 + 22 * t; L = Layer(); live(L, lambda p, q: (elephant(p, q, (122, 116, 112), False, HEM), howdah(p, 0)), x, 1000, 360, "cee", t, 16, 1.1, box=(-1.1, -.1, 1.8, 2.7)); im = L.over(im); xr = 100 + 74 * min(t, 6.2) + 22 * max(0, t - 6.2); g = t > 6.0
    L = Layer(); live(L, lambda p, q: rider(p, q, dict(MUG[4], weapon="none", shield=None), (110, 72, 46), "gallop"), xr, 1040, 330, "cer", t, 16, .62); [live(L, lambda p, q, i=i: rider(p, q, dict(MUG[i], weapon="spear"), (150, 120, 90), "gallop"), xr - 420 - i * 260, 960 + i * 40, 250, ("ces", i), t + i * .2, 16, .64) for i in range(2)]; im = L.over(im)
    if g: im = on(im, full(lambda p: p.col((96, 66, 42)).line([(xr + 70, 700), ((xr + x) / 2 + 60, 720 + 20 * sin(t * 5)), (x - 40, 640)], 10)))
    for j in range(5): im = puff(im, xr - 60 - j * 170, 1010 - (j % 2) * 30, 60 + 12 * j, .5 - .06 * j, 275 + j, (222, 206, 176))
    return im


@hand(post=names(("?", "", 1010, 150, "red", 190, 5.0)))
def boy_sword(t):
    """a boy before a dying prisoner; the regent points at the sword"""
    def b(p):
        p.grad(0, 0, 0, H, (236, 216, 178), (210, 182, 138)).poly([(0, 0), (W, 0), (W, H), (0, H)]); p.col((186, 92, 72)); [p.poly([(960, -120), (x, 860), (x + 100, 860)]) for x in range(-700, 2700, 200)]; p.col((236, 224, 192)).poly([(560, 330), (1360, 330), (1470, 860), (450, 860)]); hills_ = None; p.col((222, 200, 158)).poly([(0, 850), (W, 850), (W, H), (0, H)]); p.col((110, 74, 46)); [p.line([(x, 870), (x, 200)], 18, 0) for x in (540, 1380)]; p.col((150, 54, 48)).poly([(300, 900), (1660, 900), (1800, 1050), (160, 1050)]); p.col((214, 172, 88)).line([(300, 900), (1660, 900), (1800, 1050), (160, 1050), (300, 900)], 9, 0)
    im = still("bsw", b); L = Layer()
    live(L, lambda p, q: man(p, .01 * sin(q * TAU), dict(cloth=(206, 160, 76), hat="turban", hatc=(244, 238, 220), beard=0, **NOW), 0), 820, 1010, 400, "bs1", t, 6, 4.); live(L, lambda p, q: man(p, .02 * sin(q * TAU), dict(cloth=(110, 46, 60), hat="turban", hatc=(236, 226, 196), cloak=(90, 36, 48), **NOW), 0, "point"), 560, 1006, 520, "bs2", t, 6, 3.); [stand(L, lambda p, i=i: man(p, 0, dict(MUG[4], weapon="spear", shield="round"), 0), x, 996, 480, ("bs3", i), f) for i, (x, f) in enumerate(((260, 0), (1640, 1)))]
    def pris(p, q): c = p.c; z = (214, 160, 84); p.col(dk(z, .6)).limb(0, .30, .30, .08, .10, .06).limb(.30, .08, .52, .06, .06, .05); p.grad(-.2, .6, .2, .2, dk(z, 1.05), dk(z, .7)).blob([(-.06, .72), (-.17, .60), (-.20, .10), (.16, .08), (.14, .58), (.06, .72)]); c.save(); c.translate(.10, .78); c.rotate(-.62 + .02 * sin(q * TAU)); head(p, 0, 0, dict(hat="bare")); p.col((240, 236, 226)).line([(-.062, .02), (.0, .034), (.062, .02)], .034); c.restore(); p.col(dk(z, .9)).limb(.08, .60, .20, .36, .05, .04).limb(.20, .36, .28, .16, .04, .03)
    live(L, pris, 1230, 1016, 430, "bsp", t, 8, 4., True, box=(-.8, -.1, .9, 1.1)); im = L.over(im)
    return on(im, full(lambda p: (p.col((206, 212, 220)).poly([(930, 1016), (1090, 1000), (1112, 1008), (1090, 1020), (932, 1030)]), p.col((206, 160, 80)).line([(926, 1000), (934, 1044)], 11, 0), p.col((96, 60, 40)).line([(884, 1026), (930, 1022)], 15, 0))))


# ------------------------------------------------------------------ the plan
@hand(post=names(("ہیمو", "HEMU", 960, 6, "red", 92, .6), ("علی قلی خان", "ALI QULI KHAN", 960, 842, "blue", 80, .6), ("گہرا نالہ", "RAVINE", 1690, 800, "ink", 74, 1.4), ("تیر انداز", "ARCHERS", 325, 330, "blue", 70, 6.0), ("تیر انداز", "ARCHERS", 1595, 330, "blue", 70, 6.0), ("اکبر: آٹھ میل پیچھے", "AKBAR: 8 MILES BEHIND", 370, 880, "blue", 60, 2.4)))
def plan_1556(t):
    """plan: Hemu's elephants break both wings, the ravine stops them, archers ride round the sides"""
    BL, RD = (74, 106, 160), (176, 66, 54); r = A(281); adv = soft(t, 1.4, 4.4); fl = soft(t, 5.2, 8.6)
    def eleph(p, x, y, s=1., c=RD): p.col(dk(c, .55)).ell(x, y, 30 * s, 21 * s); p.col(dk((150, 140, 134), 1)).ell(x, y, 25 * s, 17 * s); p.ell(x, y + 24 * s, 12 * s, 11 * s); p.col(c).poly([(x - 12 * s, y - 9 * s), (x + 12 * s, y - 9 * s), (x + 12 * s, y + 7 * s), (x - 12 * s, y + 7 * s)])
    def block(p, x, y, w, h, c, n=6): p.col(dk(c, .55)).poly([(x - w / 2 - 4, y - h / 2 - 4), (x + w / 2 + 4, y - h / 2 - 4), (x + w / 2 + 4, y + h / 2 + 4), (x - w / 2 - 4, y + h / 2 + 4)]); p.col(c).poly([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)]); p.col(dk(c, .5)); [p.line([(x - w / 2 + (j + .5) * w / n, y - h * .28), (x - w / 2 + (j + .5) * w / n, y + h * .28)], 3, 0) for j in range(n)]
    def ar(p, P, c): p.col(c).line(P, 15); (x0, y0), (x, y) = P[-2], P[-1]; a = math.atan2(y - y0, x - x0); p.poly([(x + 44 * cos(a), y + 44 * sin(a)), (x + 27 * cos(a + 2.1), y + 27 * sin(a + 2.1)), (x + 27 * cos(a - 2.1), y + 27 * sin(a - 2.1))])
    def d(p):
        p.col((206, 190, 156)); [p.line([(x, y), (x + 20, y - 3)], 2, 0) for x, y in zip(r.uniform(40, 1880, 60), r.uniform(120, 1040, 60))]
        P = [(430, 664), (600, 640), (780, 672), (960, 646), (1140, 676), (1320, 644), (1520, 668)]; p.col((186, 156, 112)).line(P, 54); p.col((84, 62, 46)); p.line([(x, y - 26 + 5 * sin(x)) for x, y in P], 7).line([(x, y + 26 + 5 * sin(x * 2)) for x, y in P], 7); [p.line([(x, 634), (x - 12, 662)], 4, 0) for x in range(440, 1510, 22)]
        for i in range(9): eleph(p, 620 + i * 85, 330 + 236 * adv + 8 * sin(i * 2 + t * 2) - 30 * (abs(i - 4) > 2) * 0, 1.15)
        block(p, 960, 270 + 170 * adv, 620, 56, RD, 14); block(p, 960, 190 + 130 * adv, 460, 50, dk(RD, .85), 10)
        for s in (-1, 1):
            push = soft(t, 2.0, 4.2); X, Y = 960 + s * (560 + 130 * push), 620 + 70 * push * 0 - 0; [eleph(p, 960 + s * (430 + j * 74), 330 + 190 * adv, 1.) for j in range(3)]; ar(p, [(960 + s * 500, 380), (960 + s * 505, 380 + 60 + 100 * adv)], RD) if adv < 1 and t > 1 else None
            if fl <= 0: block(p, X, 700, 170, 54, BL)
            else:
                Q = [(960 + s * 690, 690), (960 + s * 800, 560), (960 + s * 800, 380), (960 + s * 700, 250), (960 + s * 520, 200)]; u = fl * 4; i = min(int(u), 3); f = u - i; H_ = Q[:i + 1] + [(Q[i][0] + (Q[i + 1][0] - Q[i][0]) * f, Q[i][1] + (Q[i + 1][1] - Q[i][1]) * f)]; ar(p, H_, dk(BL, .9)) if len(H_) > 1 and fl > .02 else None; block(p, H_[-1][0] + s * 10, H_[-1][1] + 40, 96, 42, BL, 4)
        block(p, 960, 792, 520, 60, BL, 13); block(p, 370, 860, 90, 34, dk(BL, .8), 4)
    return base(d, (240, 230, 206))
