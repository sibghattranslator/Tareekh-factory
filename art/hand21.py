"""PEN SCENES OF tk021 (Third Battle of Panipat, 1761). Use: python hand.py sheet x.jpg NAME | make NAME"""
from hand20 import *
from hand20 import _
from hand import _Flip, _B2
MAR = [dict(cloth=(214, 132, 60), hat="turban", hatc=(196, 66, 48)), dict(cloth=(232, 220, 190), hat="turban", hatc=(214, 120, 50)), dict(cloth=(170, 60, 48), hat="turban", hatc=(236, 216, 170)), dict(cloth=(206, 170, 96), hat="turban", hatc=(150, 50, 44))]
AFG = [dict(cloth=(74, 96, 130), hat="turban", hatc=(228, 220, 196)), dict(cloth=(104, 118, 84), hat="turban", hatc=(190, 170, 130)), dict(cloth=(120, 88, 66), hat="turban", hatc=(236, 230, 212)), dict(cloth=(60, 82, 112), hat="helm", armour=True)]


@hand()
def pearl_letter(t):
    """a letter with a riddle: two pearls dissolve in a glass, gold coins roll away"""
    def b(p):
        r = A(301); p.grad(0, 0, 0, H, (196, 150, 104), (150, 106, 70)).poly([(0, 0), (W, 0), (W, H), (0, H)]); p.col((120, 82, 54)); [p.line([(0, y), (W, y + 18)], 5, 0) for y in range(-10, H, 130)]; [p.line([(x, y), (x + r.uniform(60, 240), y + 4)], 2.6, 0) for x, y in zip(r.uniform(0, W, 90), r.uniform(0, H, 90))]
        p.grad(0, 120, 0, 960, (252, 242, 214), (228, 208, 164)).blob([(110, 170), (420, 130), (860, 150), (1010, 170), (990, 520), (1020, 900), (700, 950), (330, 930), (120, 950), (140, 560)], .6); p.col((150, 118, 78)).line([(110, 170), (420, 130), (860, 150), (1010, 170), (990, 520), (1020, 900), (700, 950), (330, 930), (120, 950), (140, 560), (110, 170)], 6, .6); p.col((70, 52, 42))
        for j in range(8): y = 260 + j * 82; x = 920; [p.line([(x - i * 104, y + 6 * sin(i)), (x - i * 104 - 34, y - 9), (x - i * 104 - r.uniform(56, 84), y + 5)], 8) for i in range(7 if j < 7 else 4)]
        p.grad(200, 830, 330, 940, (190, 56, 48), (120, 28, 28)).ell(250, 880, 58); p.col((120, 28, 28)).ell(250, 880, 34)
    im = still("plt", b); k = soft(t, 2.0, 7.5)
    def d(p):
        x, y = 1430, 820; p.col((206, 226, 232)).poly([(x - 170, y - 420), (x + 170, y - 420), (x + 130, y), (x - 130, y)]); p.grad(0, y - 330, 0, y, (170, 206, 216), (130, 180, 196)).poly([(x - 162, y - 330), (x + 162, y - 330), (x + 126, y - 10), (x - 126, y - 10)]); p.col((90, 120, 134)).line([(x - 170, y - 420), (x - 130, y), (x + 130, y), (x + 170, y - 420)], 9, 0); p.ell(x, y, 132, 20); p.col((226, 240, 244)).ell(x, y - 330, 160, 26)
        for s in (-1, 1): R_ = 56 * (1 - k) + 6; X, Y = x + s * 60, y - 60 - 20 * (1 - k); p.col((170, 166, 176)).ell(X, Y, R_ + 5); p.grad(X - R_, Y - R_, X + R_, Y + R_, (255, 254, 250), (206, 200, 210)).ell(X, Y, R_); p.col((255, 255, 255)).ell(X - R_ * .3, Y - R_ * .34, R_ * .22); [p.col((250, 250, 252)).ell(X + 30 * sin(i * 2.2 + t), Y - ((t * 46 + i * 37) % 230), 3 + 5 * k * abs(sin(i))) for i in range(9)] if k > .02 else None
        r = A(302)
        for i in range(27): a = r.uniform(0, TAU); u = min(1, max(0, t - .4 - i * .08) / 3); X = 1080 + (i % 9) * 92 + 40 * cos(a) + 190 * u * (.2 + (i % 3) * .3); Y = 900 + (i // 9) * 62 + 12 * sin(a); coin(p, X, Y, 32, (222, 176, 78))
    return on(im, full(d))


@hand()
def cup_full(t):
    """a cup that is full to the brim: one more drop and it runs over"""
    def b(p): wall(p, (206, 180, 142), 760, 51); p.grad(0, 760, 0, H, (150, 104, 66), (96, 64, 42)).poly([(0, 760), (W, 760), (W, H), (0, H)]); p.col((74, 48, 32)); [p.line([(0, y), (W, y + 8)], 5, 0) for y in (860, 970)]
    im = still("cfl", b); q = (t % 2.0) / 2.0; ov = soft(t, 5.0, 6.0)
    def d(p):
        g = (206, 160, 78); x, y = 960, 900; p.col((96, 64, 42)).ell(x, y + 6, 330, 40); p.grad(x - 260, 0, x + 260, 0, dk(g, 1.15), dk(g, .60)).blob([(x - 268, y - 420), (x - 250, y - 250), (x - 160, y - 130), (x - 60, y - 96), (x + 60, y - 96), (x + 160, y - 130), (x + 250, y - 250), (x + 268, y - 420)], .8); p.poly([(x - 60, y - 104), (x + 60, y - 104), (x + 40, y - 30), (x - 40, y - 30)]); p.blob([(x - 150, y), (x - 120, y - 34), (x, y - 46), (x + 120, y - 34), (x + 150, y)]); p.col(dk(g, .55)); [p.line([(x - 236 + i * 4, y - 300 + i * 44), (x, y - 282 + i * 44), (x + 236 - i * 4, y - 300 + i * 44)], 6) for i in range(2)]; [p.blob([(x - 190 + i * 76, y - 270), (x - 170 + i * 76, y - 300), (x - 150 + i * 76, y - 270), (x - 170 + i * 76, y - 240)]) for i in range(6)]
        p.col(dk(g, .7)).ell(x, y - 420, 268, 46); p.col((120, 170, 190)).ell(x, y - 424 - 5 * ov, 258, 42); p.col((226, 240, 244)); [p.line([(x - 60 - 120 * u, y - 424), (x, y - 424 + 24 * u), (x + 60 + 120 * u, y - 424)], 4) for u in ((q * 1.3) % 1, (q * 1.3 + .5) % 1)]
        if q < .55: Y = 60 + (y - 480) * (q / .55) ** 2; p.col((110, 164, 188)).blob([(x, Y - 40), (x - 20, Y + 6), (x, Y + 26), (x + 20, Y + 6)])
        if ov > 0:
            p.col((120, 170, 190)); [p.line([(x + a, y - 400), (x + a * .99, y - 400 + 120 * ov), (x + a * .82, y - 400 + 300 * ov)], 15 - i * 3) for i, a in enumerate((-250, 232, -214))]; p.ell(x - 150, y + 30, 210 * ov, 22 * ov); p.ell(x + 170, y + 36, 170 * ov, 18 * ov)
    return on(im, full(d))


@hand()
def indus_fort(t):
    """riders reach a wide river, a strong fort stands on the bank"""
    def b(p):
        hills(p, 420, 150, 311, (204, 190, 164)); hills(p, 500, 80, 313, (214, 200, 170)); c = (206, 170, 126); p.grad(0, 520, 0, 800, (176, 206, 212), (120, 168, 184)).poly([(0, 560), (W, 540), (W, 830), (0, 770)]); p.col((216, 196, 158)).poly([(0, 770), (W, 830), (W, H), (0, H)])
        for i, (x, w, h) in enumerate(((1100, 140, 190), (1240, 200, 150), (1440, 150, 220), (1590, 210, 170), (1790, 180, 240))): p.grad(x, 0, x + w, 0, dk(c, 1.05), dk(c, .74)).poly([(x, 556), (x + 8, 556 - h), (x + w - 8, 556 - h), (x + w, 556)]); p.col(dk(c, .9)); [p.poly([(X, 558 - h), (X, 536 - h), (X + 15, 536 - h), (X + 15, 558 - h)]) for X in range(int(x + 10), int(x + w - 20), 28)]; p.col((96, 70, 52)); [p.poly([(x + w * u, 556 - h * .6), (x + w * u, 556 - h * .72), (x + w * u + 9, 556 - h * .72), (x + w * u + 9, 556 - h * .6)]) for u in (.25, .5, .75)]
    im = still("inf", b); r = A(312); im = on(im, full(lambda p: (p.col((236, 246, 248)), [p.line([((x - t * v) % (W + 200) - 100, y), ((x - t * v) % (W + 200) - 20, y + 4 * sin(t * 2 + x))], 4) for x, y, v in zip(r.uniform(0, 2000, 44), r.uniform(590, 760, 44), r.uniform(40, 90, 44))]))); L = Layer(); go = min(t, 5.) * 60
    for i in range(6): live(L, lambda p, q, i=i: rider(p, q, dict(MAR[i % 4], weapon="spear", shield="round"), [(110, 72, 46), (150, 120, 90), (70, 54, 44)][i % 3], "walk" if t < 5 else "stand"), -260 + i * 200 + go, 960 + (i % 3) * 40, 270, ("ifr", i, t < 5), t + i * .3, 16, 1.3)
    im = L.over(im); birds(im, t, 180, 9, 12); return im


@hand()
def silver_ceiling(t):
    """soldiers on ladders pull the silver plates off the ceiling of the imperial hall"""
    def b(p):
        q = (238, 230, 214); p.col(q).poly([(0, 0), (W, 0), (W, H), (0, H)]); p.grad(0, 860, 0, H, (222, 212, 194), (186, 172, 150)).poly([(0, 860), (W, 860), (W, H), (0, H)]); p.col((196, 200, 208)).poly([(0, 0), (W, 0), (W, 210), (0, 210)]); p.col((120, 126, 138)); [p.line([(x, 0), (x, 210)], 4, 0) for x in range(0, W, 120)]; [p.line([(0, y), (W, y)], 4, 0) for y in (6, 70, 140, 208)]; p.col((150, 156, 168)); [p.poly([(x + 60, y + 10), (x + 92, y + 34), (x + 60, y + 58), (x + 28, y + 34)]) for x in range(0, W, 120) for y in (2, 72, 142)]
        for i in range(6): x = i * 372 + 20; p.grad(x - 34, 0, x + 34, 0, (250, 246, 234), (200, 188, 166)).poly([(x - 34, 860), (x - 30, 400), (x + 30, 400), (x + 34, 860)]); p.col((196, 160, 90)); [p.ell(x, y, 13, 20) for y in (520, 640, 760)]; p.col((228, 218, 198)).poly([(x - 50, 860), (x - 50, 820), (x + 50, 820), (x + 50, 860)])
        for i in range(5):
            x = i * 372 + 206; c = p.c; p.col((226, 214, 192)); c.move_to(x - 156, 400); [c.line_to(x - 156 * cos(a) , 400 - 130 * sin(a) - 16 * abs(sin(a * 5))) for a in np.linspace(0, pi, 41)]; c.line_to(x + 186, 400); c.line_to(x + 186, 210); c.line_to(x - 186, 210); c.line_to(x - 186, 400); c.close_path(); c.fill(); p.col((150, 126, 92)).line([(x - 156 * cos(a), 400 - 130 * sin(a) - 16 * abs(sin(a * 5))) for a in np.linspace(0, pi, 41)], 6, 0)
        p.col((236, 224, 196)); [p.poly([(x, 170 + 0), (x + 116, 170), (x + 116, 210), (x, 210)]) for x in (484, 604, 1204)]
    im = still("slc", b)
    def lad(p):
        for x in (560, 1290): p.col((120, 82, 50)); [p.line([(x + d - 60, 980), (x + d + 40, 190)], 13, 0) for d in (-44, 44)]; [p.line([(x - 104 + i * 9.5, 930 - i * 74), (x - 16 + i * 9.5, 930 - i * 74)], 9, 0) for i in range(10)]
        for i, (x, y0, t0) in enumerate(((650, 220, 1.5), (720, 220, 4.4), (1390, 220, 2.8), (1450, 220, 6.2))): u = max(0, t - t0); y = min(960 + (i % 2) * 20, y0 + 700 * u * u); (p.c.save(), p.c.translate(x + 30 * u if y < 950 else x + 30 * min(u, 1.05), y), p.c.rotate(u * 3 if y < 950 else .06 * i), p.grad(-56, 0, 56, 0, (236, 240, 246), (166, 172, 184)).poly([(-56, -30), (56, -30), (56, 30), (-56, 30)]), p.col((110, 116, 128)).line([(-56, -30), (56, -30), (56, 30), (-56, 30), (-56, -30)], 5, 0), p.c.restore()) if u > 0 else None
        for i in range(12): x = 860 + (i % 6) * 52; y = 980 - (i // 6) * 26; p.grad(x, 0, x + 60, 0, (236, 240, 246), (166, 172, 184)).poly([(x, y), (x + 14, y - 24), (x + 74, y - 24), (x + 60, y)])
    im = on(im, full(lad)); L = Layer(); [live(L, lambda p, q, i=i: man(p, .04 * sin(q * TAU), dict(MAR[i], **NOW), .4, "raise"), x, y, 330, ("slm", i), t + i, 8, 1.6) for i, (x, y) in enumerate(((560, 640), (1290, 610)))]; [live(L, lambda p, q, i=i: man(p, .01 * sin(q * TAU), dict(MAR[i + 2], **NOW), 0, "point"), x, 1040, 400, ("sln", i), t, 6, 3., f) for i, (x, f) in enumerate(((300, 0), (1660, 1)))]; return L.over(im)


@hand()
def river_ford(t):
    """an army rides through a river in flood"""
    def b(p): hills(p, 420, 60, 331, (204, 206, 176)); p.col((206, 200, 152)).poly([(0, 460), (W, 460), (W, 540), (0, 540)]); p.grad(0, 520, 0, H, (176, 204, 208), (112, 158, 172)).poly([(0, 520), (W, 510), (W, H), (0, H)])
    im = still("rfd", b, (230, 230, 222)); r = A(332)
    def row(n, y, px, sp, k0, dep, md):
        nonlocal im
        L = Layer()
        for i in range(n): live(L, lambda p, q, i=i: rider(p, q, dict(AFG[i % 4], weapon="spear" if i % 2 else "sword"), [(110, 72, 46), (150, 120, 90), (70, 54, 44)][i % 3], "walk"), (i * (W + 500) / n + sp * t) % (W + 500) - 250, y + 6 * sin(t * 2 + i), px, (k0, i % 6), t + i * .3, 16, 1.5)
        L.a[int(y - px * dep):] = 0; L.y1 = min(L.y1, int(y - px * dep)); im = L.over(im)
        im = on(im, full(lambda p: (p.col((226, 240, 244)), [p.line([((i * (W + 500) / n + sp * t) % (W + 500) - 250 + a * px, y - px * dep + 6 * sin(t * 3 + i + a * 4)), ((i * (W + 500) / n + sp * t) % (W + 500) - 250 + (a + .22) * px, y - px * dep + 9 * sin(t * 3 + i + a * 4 + 1))], 7) for i in range(n) for a in (-.7, -.4, -.1, .2, .5)])))
    row(11, 640, 120, 26, "rf1", .34, 0); im = on(im, full(lambda p: (p.col((236, 246, 248)), [p.line([((x + t * 120) % (W + 200) - 100, y), ((x + t * 120) % (W + 200) + 10, y + 6 * sin(t * 3 + x)), ((x + t * 120) % (W + 200) + 90, y)], 5) for x, y in zip(r.uniform(0, 2000, 50), r.uniform(550, 1060, 50))]))); row(7, 840, 220, 40, "rf2", .36, 0); row(5, 1120, 340, 56, "rf3", .40, 0); return im


@hand()
def red_tent(t):
    """before dawn: a small red tent on a mound, the king sits with his water pipe and watches"""
    def b(p):
        p.grad(0, 0, 0, 640, (196, 200, 214), (244, 224, 190)).poly([(0, 0), (W, 0), (W, 700), (0, 700)]); hills(p, 560, 40, 341, (210, 200, 180)); ground(p, 640, SAND, 8, 342); p.grad(0, 760, 0, H, (222, 200, 158), (190, 162, 118)).blob([(-100, H + 60), (200, 900), (700, 800), (1200, 800), (1700, 900), (2020, H + 60)], .9)
        c = (190, 52, 44); p.grad(420, 0, 940, 0, dk(c, 1.12), dk(c, .74)).poly([(400, 880), (470, 600), (680, 410), (890, 600), (960, 880)]); p.col(dk(c, .5)).poly([(600, 880), (680, 470), (770, 880)]); p.col((222, 180, 92)).line([(470, 600), (680, 560), (890, 600)], 11).line([(400, 880), (470, 600), (680, 410), (890, 600), (960, 880)], 7, 0); p.col((92, 62, 40)).line([(680, 412), (680, 340)], 10, 0); p.col((222, 180, 92)).ell(680, 336, 13)
    im = still("rtt", b); L = Layer(); [stand(L, lambda p, i=i: tent(p, [(196, 164, 112), (170, 140, 98)][i % 2]), x, 690 + (i * 31) % 26, 90, ("rts", i % 2), box=(-.7, -.05, .7, 1.)) for i, x in enumerate((60, 190, 330, 1010, 1150, 1290, 1440, 1590, 1730, 1860))]; im = L.over(im, (1, 1, 1), (230, 218, 196), .22); L = Layer(); live(L, lambda p, q: seated(p, dict(cloth=(60, 86, 120), hat="turban", hatc=(236, 230, 212), cloak=(110, 70, 50)), q, False), 1060, 900, 380, "rtk", t, 8, 4.); live(L, lambda p, q: horse(p, q, (96, 64, 44), "stand"), 1540, 960, 330, "rth", t, 6, 3., True, box=(-1.4, -.1, 1.4, 1.9)); stand(L, lambda p: man(p, 0, dict(AFG[3], weapon="spear"), 0), 330, 990, 390, "rtg"); im = L.over(im)
    im = on(im, full(lambda p: (p.grad(1230, 0, 1310, 0, (120, 150, 160), (70, 96, 110)).blob([(1236, 940), (1228, 890), (1258, 850), (1286, 850), (1314, 890), (1306, 940)]), p.col((150, 110, 60)).line([(1272, 852), (1272, 730)], 12, 0), p.col((190, 90, 50)).blob([(1246, 730), (1252, 696), (1272, 690), (1292, 696), (1298, 730)]), p.col((130, 50, 44)).line([(1282, 846), (1340, 800), (1260, 770), (1180, 790 + 4 * sin(t)), (1150, 742)], 8))))
    for j in range(3): q = (t * .32 + j * .33) % 1; im = puff(im, 1272 + 24 * sin(t + j * 2), 680 - 160 * q, 12 + 30 * q, .6 * (1 - q), 345 + j, (206, 206, 210))
    return im


@hand()
def hungry_camp(t):
    """the surrounded camp: ditch, tents, an empty pot, thin oxen, tired people"""
    def b(p):
        hills(p, 500, 40, 351, (212, 204, 180)); ground(p, 580, SAND, 7, 352); r = A(353); p.col((150, 116, 78)).poly([(0, 640), (W, 610), (W, 660), (0, 694)]); p.col((92, 68, 48)).line([(0, 640), (W, 610)], 7, 0).line([(0, 694), (W, 660)], 7, 0); [p.line([(x, 646 - x * .016), (x + 10, 688 - x * .018)], 4, 0) for x in range(10, W, 46)]; [p.line([(x, 610 - x * .016), (x + 16, 566 - x * .016)], 9, 0) for x in range(20, W, 62)]
    im = still("hgc", b); L = Layer(); [stand(L, lambda p, i=i: tent(p, [(206, 170, 116), (206, 120, 70), (176, 146, 108)][i % 3]), x, 830 + (i * 41) % 40, 230, ("hgt", i % 3), box=(-.7, -.05, .7, 1.)) for i, x in enumerate((110, 370, 640, 1300, 1560, 1810))]; im = L.over(im, (1, 1, 1), (226, 214, 190), .15); L = Layer()
    def ox(p, q): c = (176, 146, 112); n = .02 * sin(q * TAU); [p.col(dk(c, .62)).limb(x, .62, x + .02, .02, .06, .03) for x in (-.46, .34)]; p.grad(0, 1., 0, .4, dk(c, 1.1), dk(c, .72)).blob([(-.66, .82), (-.60, .98), (-.30, .90), (.10, .94), (.36, 1.06), (.56, .92), (.54, .62), (.10, .54), (-.40, .56), (-.64, .62)]); p.col(dk(c, .45)); [p.line([(x, .88), (x - .03, .74), (x, .60)], .018) for x in (-.36, -.26, -.16, -.06, .04, .14)]; [p.col(dk(c, .9)).limb(x, .62, x - .02, .02, .065, .032) for x in (-.54, .44)]; p.col(c).limb(.50, .86, .78, .62 + n, .12, .08).blob([(.70, .72 + n), (.82, .70 + n), (.98, .44 + n), (.94, .36 + n), (.82, .40 + n), (.70, .56 + n)]); p.col((90, 74, 62)).line([(.76, .72 + n), (.70, .92 + n), (.82, 1.02 + n)], .035).line([(.84, .70 + n), (.90, .88 + n), (1.02, .94 + n)], .035); p.ell(.86, .58 + n, .018)
    live(L, ox, 420, 1010, 280, "hgo", t, 8, 3.4, box=(-.9, -.1, 1.2, 1.2))
    def sit(p, q, k): z = k["cloth"]; p.col(dk(z, .66)).limb(-.02, .10, .24, .30, .08, .06).limb(.24, .30, .34, .03, .055, .04); p.grad(-.2, .6, .2, .1, dk(z, 1.05), dk(z, .7)).blob([(-.04, .60), (-.15, .48), (-.17, .04), (.12, .03), (.13, .46), (.06, .60)]); p.col(dk(z, .9)).limb(.06, .48, .22, .30, .045, .036).limb(.22, .30, .16, .52, .034, .028); head(p, .06, .66 - .012 * sin(q * TAU), k, .25)
    [live(L, lambda p, q, i=i: sit(p, q, [MAR[0], MAR[3], MAR[2]][i]), x, y, 390, ("hgs", i), t + i, 8, 4., f, box=(-.6, -.1, .8, 1.1)) for i, (x, y, f) in enumerate(((880, 1010, 0), (1330, 1016, 1), (1560, 1000, 1)))]; im = L.over(im)
    return on(im, full(lambda p: (p.grad(1010, 0, 1200, 0, (120, 104, 96), (64, 54, 52)).blob([(1014, 960), (1006, 990), (1030, 1030), (1104, 1044), (1178, 1030), (1202, 990), (1194, 960)]), p.col((44, 36, 36)).ell(1104, 960, 92, 20), p.col((150, 140, 132)), [p.ell(x, 1050, 15, 9) for x in (1020, 1056, 1150, 1190)], p.col((206, 180, 140)).ell(1240, 1040, 40, 11))))


@hand()
def camel_guns(t):
    """swivel guns on the backs of camels fire one after the other"""
    def b(p): hills(p, 540, 40, 361, (216, 202, 174)); ground(p, 640, SAND, 9, 362)
    im = still("cgn", b); L = Layer(); rows(L, t, crowd("muslim", 96, 6, 1, "rider", gait="stand"), 700, 15, -80, W + 80, 0, .2, 363); im = L.over(im, (1.04, 1., .96), (226, 212, 184), .32)
    def zam(p, rec, i):
        camel(p, 0, [(176, 136, 86), (150, 112, 72), (190, 152, 104)][i % 3], True); c = p.c; c.save(); c.translate(.06 - rec * .12, 1.50); p.col((96, 66, 42)).line([(0, -.16), (0, .06)], .05, 0); p.grad(0, .06, 0, -.06, (206, 154, 82), (110, 74, 38)).blob([(-.34, .05), (-.30, .12), (.70, .10), (.76, .13), (.76, .01), (.70, .03), (-.30, .0)], .6); c.restore()
        c.save(); c.rectangle(-2, 1.30, 4, 3); c.clip(); c.translate(-.40, 1.02); c.scale(.92, .92); man(p, 0, dict(AFG[i % 4], weapon="none", shield=None, armour=False), 0, "point"); c.restore()
    S = [(260, 860, 200, 0), (640, 850, 200, 1), (1010, 860, 200, 2), (180, 1050, 300, 1), (800, 1060, 300, 2)]
    for k, (x, y, s, i) in enumerate(S): q = (t * .34 + k * .23) % 1; rec = max(0., 1 - abs(q - .5) * 14); stand(L := Layer(), lambda p: zam(p, rec, i), x, y, s, ("zmb", i, round(rec, 1)), box=(-1., -.1, 1.4, 2.6)); im = L.over(im)
    for k, (x, y, s, i) in enumerate(S):
        q = (t * .34 + k * .23) % 1 - .5; X, Y = x + .86 * s, y - 1.56 * s
        if 0 < q < .05: im = on(im, full(lambda p: (p.col((248, 170, 60)).poly([(X - 6, Y - 14), (X + .5 * s, Y - .24 * s), (X + .36 * s, Y), (X + .62 * s, Y + .1 * s), (X - 6, Y + 14)]), p.col((255, 232, 150)).poly([(X, Y - 7), (X + .3 * s, Y - 8), (X, Y + 9)]))))
        if q > 0: [im := puff(im, X + (.2 + .22 * j) * s + 200 * q, Y - 90 * q - 10 * j, (.16 + .5 * q) * s, 1 - q * 1.9, 370 + k * 3 + j) for j in range(2)]
    return im


@hand()
def wazir_call(t):
    """soldiers run back; one old commander on foot in armour stands and calls them"""
    def b(p): hills(p, 540, 40, 381, (216, 202, 174)); ground(p, 640, SAND, 9, 382)
    im = still("wzc", b); L = Layer(); rows(L, t, crowd("muslim", 110, 6, 1), 730, 20, -80, W + 80, 60, 1.5, 383, True); im = L.over(im, (1.04, 1., .96), (226, 212, 184), .28)
    for j in range(7): im = puff(im, (j * 330 + t * 40) % 2300 - 160, 760 - (j % 3) * 40, 110 + 16 * (j % 3), .55, 384 + j, (222, 206, 176))
    L = Layer(); [live(L, lambda p, q, i=i: man(p, q, dict(AFG[i % 3], weapon="none" if i % 2 else "sword", shield=None), 1.2), (1900 + i * 330 - t * 190) % 2400 - 200, 930 + (i * 47) % 50, 290, ("wzr", i), t + i * .2, 16, .85, True) for i in range(6)]; im = L.over(im); L = Layer(); live(L, lambda p, q: man(p, .03 * sin(q * TAU), dict(cloth=(60, 82, 112), hat="helm", armour=True, weapon="none", shield=None, cloak=(120, 44, 40)), 0, "raise"), 960, 1040, 560, "wzk", t, 8, 1.6); im = L.over(im); return im


@hand()
def refugees(t):
    """tired people come to a fort; at the gate others wait with bread and blankets"""
    def b(p):
        p.grad(0, 0, 0, 640, (206, 206, 214), (246, 226, 194)).poly([(0, 0), (W, 0), (W, 700), (0, 700)]); hills(p, 560, 40, 391, (212, 204, 178)); ground(p, 660, SAND, 8, 392); c = (212, 168, 124); p.grad(1240, 0, W, 0, dk(c, 1.06), dk(c, .84)).poly([(1240, 900), (1240, 300), (W, 300), (W, 900)]); p.col(dk(c, .92)); [p.blob([(x, 304), (x, 262), (x + 25, 236), (x + 50, 262), (x + 50, 304)], .7) for x in range(1246, 1910, 64)]; p.col(dk(c, .7)); [p.line([(1240, y), (W, y)], 3, 0) for y in range(350, 900, 50)]
        arch(_Flip(p, 900), 1600, 0, 330, 470, dk(c, .62)); arch(_Flip(p, 900), 1600, 0, 290, 440, (252, 232, 186)); p.col((110, 74, 46)).poly([(1455, 900), (1455, 600), (1390, 570), (1390, 930)]).poly([(1745, 900), (1745, 600), (1810, 570), (1810, 930)])
    im = still("rfg", b); L = Layer(); K = [dict(MAR[i % 4], **NOW, cloak=[(150, 120, 90), (120, 100, 110), None][i % 3], hat="turban" if i % 3 else "bare") for i in range(6)]
    for i in range(9): live(L, lambda p, q, i=i: (man(p, q, K[i % 6], .5), p.col([(196, 160, 110), (170, 70, 56)][i % 2]).blob([(-.22, .80), (-.26, .62), (-.12, .54), (-.04, .66), (-.08, .82)]) if i % 2 else None), min(1180 - i * 40, -60 + 1100 - i * 165 + t * 26), 900 + (i % 3) * 44, 290 + (i % 3) * 26, ("rfp", i), t + i * .37, 16, 2.0)
    for i, (x, c) in enumerate(((1430, (176, 60, 90)), (1760, (90, 120, 96)))): live(L, lambda p, q, c=c: (man(p, .02 * sin(q * TAU), dict(cloth=c, hat="turban", hatc=(240, 230, 206), **NOW), 0, "point"), p.col((214, 170, 110)).ell(.40, .90, .10, .035).ell(.40, .94, .09, .03)), x, 960 + i * 20, 390, ("rfh", i), t, 6, 3., True)
    im = L.over(im); return on(im, full(lambda p: [(p.grad(x, 0, x + 130, 0, (150, 104, 64), (100, 68, 44)).blob([(x, 1000), (x + 14, 1050), (x + 116, 1050), (x + 130, 1000)]), p.col((222, 180, 118)), [p.ell(x + 26 + j * 26, 998 - (j % 2) * 12, 26, 13) for j in range(4)]) for x in (1540, 1310)]))


@hand()
def hill_grief(t):
    """evening on a hill with a temple: a lonely man in a shawl sits on the steps"""
    def b(p):
        p.grad(0, 0, 0, 700, (214, 206, 214), (248, 220, 176)).poly([(0, 0), (W, 0), (W, 760), (0, 760)]); p.col((250, 226, 170)).ell(430, 470, 84); hills(p, 600, 60, 401, (200, 196, 176)); p.grad(0, 500, 0, H, (206, 196, 150), (160, 150, 112)).blob([(500, H + 100), (760, 800), (1050, 560), (1300, 480), (1600, 500), (1960, 640), (2100, H + 100)], .9); c = (226, 206, 170)
        p.grad(1230, 0, 1590, 0, dk(c, 1.05), dk(c, .76)).poly([(1240, 520), (1240, 380), (1580, 380), (1580, 520)]); p.col((96, 70, 54)); [arch(_Flip(p, 520), x, 0, 56, 96, (96, 70, 54)) for x in (1300, 1410, 1520)]; p.grad(1330, 0, 1490, 0, dk(c, 1.05), dk(c, .74)).blob([(1320, 380), (1336, 260), (1376, 160), (1410, 110), (1444, 160), (1484, 260), (1500, 380)], .8); p.col(dk(c, .6)); [p.line([(1326 + i * 9, 350 - i * 46), (1494 - i * 9, 350 - i * 46)], 5, 0) for i in range(5)]; p.col((206, 164, 84)).line([(1410, 112), (1410, 66)], 8, 0)
        for i in range(12): y = 530 + i * 46; x0, x1 = 1330 - i * 44, 1500 - i * 26; p.grad(0, y, 0, y + 46, (236, 222, 190), (196, 176, 138)).poly([(x0, y), (x1, y), (x1 - 26, y + 46), (x0 - 44, y + 46)]); p.col((120, 98, 74)).line([(x0, y), (x1, y)], 5, 0)
    im = still("hgf", b); L = Layer()
    def sit(p, q): z = (232, 224, 206); n = .008 * sin(q * TAU); p.col((206, 196, 176)).limb(.0, .12, .26, .24, .09, .07).limb(.26, .24, .34, .02, .06, .045); p.grad(-.25, .7, .25, .1, z, dk(z, .7)).blob([(-.03, .70 + n), (-.18, .58 + n), (-.24, .04), (.20, .02), (.20, .40), (.12, .60 + n), (.05, .70 + n)]); p.col(dk(z, .6)).line([(-.10, .62), (-.02, .36), (-.08, .06)], .018).line([(.08, .60), (.12, .34), (.10, .06)], .018); head(p, .08, .74 + n, dict(hat="turban", hatc=(196, 70, 50)), .42)
    live(L, sit, 1000, 905, 330, "hgp", t, 8, 4.4, True, box=(-.6, -.1, .8, 1.2)); im = L.over(im); birds(im, t, 260, 9, 14); return im


@hand()
def trade_ship(t):
    """a big European merchant ship at an Indian port, boxes and barrels on the quay"""
    def b(p): hills(p, 520, 30, 411, (206, 206, 180)); p.grad(0, 540, 0, H, (176, 206, 214), (112, 160, 178)).poly([(0, 540), (W, 540), (W, H), (0, H)]); r = A(412); p.col((226, 240, 244)); [p.line([(x, y), (x + 60, y + 3)], 4) for x, y in zip(r.uniform(0, W, 60), r.uniform(560, 900, 60))]
    im = still("tds", b); y0 = 760 + 5 * sin(t * 1.1)
    def ship_(p):
        c = p.c; c.save(); c.translate(820, y0); c.rotate(.010 * sin(t * .9)); s = (214, 188, 140); m = (104, 74, 48)
        for x, h in ((-300, 520), (0, 600), (290, 480)):
            p.col(m).line([(x, -40), (x, -40 - h)], 17, 0)
            for j, (w, a, b_) in enumerate(((190, .16, .46), (150, .50, .74), (104, .78, .95))): y1, y2 = -40 - h * b_, -40 - h * a; p.col(m).line([(x - w, y1), (x + w, y1)], 9, 0); bl = 26 + 6 * sin(t * 1.3 + x); p.grad(x - w, 0, x + w, 0, s, dk(s, .80)).blob([(x - w + 6, y1 + 4), (x + w - 6, y1 + 4), (x + w + bl, (y1 + y2) / 2), (x + w + 4, y2), (x + bl, y2 - 16), (x - w + 4, y2), (x - w + bl, (y1 + y2) / 2)], .7); p.col((170, 150, 118)).line([(x - w * .4, y1 + 8), (x - w * .4 + bl * .7, y2 - 10)], 3).line([(x + w * .4, y1 + 8), (x + w * .4 + bl * .7, y2 - 10)], 3)
        p.col(m); [p.line([(a, -40), (b_, -520)], 3, 0) for a, b_ in ((-420, -300), (-160, -300), (-140, 0), (150, 0), (170, 290), (420, 290))]; p.line([(470, -70), (660, -190)], 13, 0); p.grad(0, -120, 0, 90, (168, 116, 70), (92, 60, 40)).blob([(-520, -150), (-470, -30), (-500, 40), (-420, 96), (0, 110), (400, 90), (480, 10), (540, -96), (470, -66), (300, -36), (0, -30), (-300, -44), (-430, -120)], .7); p.col((236, 214, 160)).line([(-486, -26), (-200, 14), (0, 18), (300, 8), (500, -40)], 20); p.col((56, 40, 32)); [p.poly([(x, -12 + 12 * cos(x / 260)), (x + 26, -12 + 12 * cos(x / 260)), (x + 26, 14 + 12 * cos(x / 260)), (x, 14 + 12 * cos(x / 260))]) for x in range(-400, 420, 78)]; [p.poly([(-500 + i * 30, -104), (-484 + i * 30, -104), (-484 + i * 30, -76), (-500 + i * 30, -76)]) for i in range(2)]; c.restore()
        p.col((120, 170, 188)).poly([(0, 850), (W, 836), (W, 960), (0, 960)]); p.col((226, 240, 244)); [p.line([((x * 97 + t * 40) % (W + 100) - 50, 860 + (x * 31) % 60), ((x * 97 + t * 40) % (W + 100) + 20, 862 + (x * 31) % 60)], 4) for x in range(26)]
    im = on(im, full(ship_))
    def quay(p):
        p.grad(0, 930, 0, H, (222, 200, 158), (176, 146, 104)).poly([(0, 960), (W, 920), (W, H), (0, H)]); p.col((120, 94, 66)).line([(0, 960), (W, 920)], 9, 0)
        for x, y, w, h in ((1240, 1010, 170, 140), (1420, 1030, 150, 120), (1270, 872, 150, 110), (1610, 1000, 130, 110)): p.grad(x, 0, x + w, 0, (196, 146, 92), (146, 102, 62)).poly([(x, y), (x, y - h), (x + w, y - h), (x + w, y)]); p.col((92, 62, 40)).line([(x, y), (x, y - h), (x + w, y - h), (x + w, y), (x, y)], 7, 0).line([(x, y), (x + w, y - h)], 6, 0)
        for x, y in ((1090, 1030), (1010, 1040), (1820, 1020)): p.grad(x - 46, 0, x + 46, 0, (176, 124, 76), (104, 70, 44)).blob([(x - 38, y), (x - 50, y - 60), (x - 38, y - 120), (x + 38, y - 120), (x + 50, y - 60), (x + 38, y)], .7); p.col((70, 50, 38)).line([(x - 46, y - 30), (x + 46, y - 30)], 7, 0).line([(x - 46, y - 92), (x + 46, y - 92)], 7, 0)
    im = on(im, full(quay)); L = Layer(); live(L, lambda p, q: man(p, .01 * sin(q * TAU), dict(cloth=(232, 226, 210), hat="turban", hatc=(196, 90, 60), **NOW), 0, "point"), 420, 1050, 360, "td1", t, 6, 3.); live(L, lambda p, q: man(p, q, dict(cloth=(206, 170, 110), hat="turban", hatc=(236, 226, 200), **NOW), .7), 640 + 22 * t, 1046, 350, "td2", t, 16, 1.6); im = L.over(im); birds(im, t, 150, 8, 15); return im


# ------------------------------------------------------------------ the plan
@hand(post=names(("مرہٹے", "MARATHAS", 960, 0, "red", 74, .6), ("احمد شاہ ابدالی", "AHMAD SHAH ABDALI", 960, 908, "blue", 66, .6), ("گاردی", "GARDI", 1620, 84, "red", 62, 1.2), ("بھاؤ", "BHAU", 1270, 84, "red", 62, 2.2), ("ہولکر، سندھیا", "HOLKAR, SCINDIA", 310, 66, "red", 58, 1.2), ("روہیلے", "ROHILLAS", 1640, 750, "blue", 58, 1.2), ("وزیر", "WAZIR", 960, 752, "blue", 52, 1.2), ("نجیب", "NAJIB", 300, 650, "blue", 58, 1.2), ("تازہ دستے", "RESERVES", 560, 910, "blue", 58, 5.2)))
def plan_1761(t):
    """plan: the Gardis push one side back, Bhau breaks into the centre, then the fresh reserves come round"""
    BL, RD = (74, 106, 160), (190, 96, 50); r = A(421); a1, a2, res = soft(t, 1.4, 3.4), soft(t, 2.6, 5.0), soft(t, 5.6, 8.4); back = soft(t, 7.4, 9.2)
    def block(p, x, y, w, h, c, n=6): p.col(dk(c, .55)).poly([(x - w / 2 - 4, y - h / 2 - 4), (x + w / 2 + 4, y - h / 2 - 4), (x + w / 2 + 4, y + h / 2 + 4), (x - w / 2 - 4, y + h / 2 + 4)]); p.col(c).poly([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)]); p.col(dk(c, .5)); [p.line([(x - w / 2 + (j + .5) * w / n, y - h * .28), (x - w / 2 + (j + .5) * w / n, y + h * .28)], 3, 0) for j in range(n)]
    def ar(p, P, c, w=15):
        p.col(c).line(P, w); (x0, y0), (x, y) = P[-2], P[-1]; a = math.atan2(y - y0, x - x0); p.poly([(x + 44 * cos(a), y + 44 * sin(a)), (x + 27 * cos(a + 2.1), y + 27 * sin(a + 2.1)), (x + 27 * cos(a - 2.1), y + 27 * sin(a - 2.1))])
    def part(Q, f): u = f * (len(Q) - 1); i = min(int(u), len(Q) - 2); g = u - i; return Q[:i + 1] + [(Q[i][0] + (Q[i + 1][0] - Q[i][0]) * g, Q[i][1] + (Q[i + 1][1] - Q[i][1]) * g)]
    def d(p):
        p.c.translate(W, 0); p.c.scale(-1, 1)                    # both armies look at each other: the left wing of the Marathas is on the right of the picture
        p.col((206, 190, 156)); [p.line([(x, y), (x + 20, y - 3)], 2, 0) for x, y in zip(r.uniform(40, 1880, 60), r.uniform(120, 1040, 60))]
        block(p, 330, 250 + 230 * a1 * (1 - .5 * back), 330, 56, RD, 10); block(p, 960, 250 + 330 * a2 - 210 * back, 420, 60, RD, 11); block(p, 1620, 250, 330, 56, RD, 9); block(p, 960, 196 + 130 * a2 - 60 * back, 300, 40, dk(RD, .85), 8)
        block(p, 330, 600 + 90 * a1 * (1 - back), 330, 56, BL, 10); block(p, 960, 620 + 110 * a2 * (1 - back), 420, 56, BL, 11); block(p, 1620, 600, 330, 56, BL, 9)
        if a1 > .02: ar(p, [(500, 330), (500, 330 + 170 * a1 + 6)], dk(RD, .9))
        if a2 > .02: ar(p, [(760, 330), (760, 330 + 210 * a2 + 6)], dk(RD, .9))
        if res <= 0: block(p, 1260, 850, 300, 48, dk(BL, 1.15), 8)
        else:
            for Q in ([(1260, 840), (1240, 760), (1230, 640), (1200, 520)], [(1130, 880), (640, 874), (560, 720), (620, 560), (700, 500)]): P = part(Q, res); ar(p, P, dk(BL, .9)); block(p, P[-1][0], P[-1][1] + 44, 110, 40, dk(BL, 1.15), 4)
    im = base(d, (240, 230, 206))
    if t > 2: [im := puff(im, x, y - 30 * ((t * .5 + i * .3) % 1), 18 + 34 * ((t * .5 + i * .3) % 1), 1 - ((t * .5 + i * .3) % 1) * 1.2, 430 + i) for i, (x, y) in enumerate(((1500, 500), (1660, 520), (360, 540), (200, 530)))]
    return im
