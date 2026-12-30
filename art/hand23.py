"""PEN SCENES OF tk023 (the conquest of Constantinople, 1453). Use: python hand.py sheet x.jpg NAME | make NAME"""
from hand22 import *
from hand22 import _
from hand import _Flip, _B2
OTT = [dict(cloth=(178, 58, 50), hat="turban", hatc=(240, 234, 216)), dict(cloth=(62, 104, 92), hat="turban", hatc=(240, 234, 216)), dict(cloth=(70, 90, 138), hat="turban", hatc=(236, 226, 200)), dict(cloth=(196, 150, 78), hat="turban", hatc=(240, 234, 216))]
GRK = [dict(cloth=(96, 86, 130), hat="helm", armour=True), dict(cloth=(140, 104, 84), hat="helm"), dict(cloth=(90, 110, 120), hat="hood", hatc=(120, 100, 84))]
STONE_ = (214, 196, 164)


def sea(p, y0, c=((184, 212, 218), (112, 160, 178)), seed=3, n=46): p.grad(0, y0, 0, H, *c).poly([(0, y0), (W, y0), (W, H), (0, H)])
def glints(im, t, y0, y1, seed=3, n=46, v=50): r = A(seed); return on(im, full(lambda p: (p.col((238, 247, 249)), [p.line([((x + t * v) % (W + 180) - 90, y), ((x + t * v) % (W + 180) - 10, y + 4 * sin(t * 2 + x))], 4) for x, y in zip(r.uniform(0, 2100, n), r.uniform(y0, y1, n))])))
def bigdome(p, x, y, s, c=(206, 176, 136)):
    """a great church with a wide dome (Hagia Sophia as it stood in 1453, without minarets)"""
    p.grad(x - 230 * s, 0, x + 230 * s, 0, dk(c, 1.08), dk(c, .78)).poly([(x - 230 * s, y), (x - 230 * s, y - 120 * s), (x - 160 * s, y - 160 * s), (x + 160 * s, y - 160 * s), (x + 230 * s, y - 120 * s), (x + 230 * s, y)])
    for d, w, h in ((-150, 90, 60), (150, 90, 60)): p.grad(x + (d - w) * s, 0, x + (d + w) * s, 0, dk((150, 170, 176), 1.1), dk((150, 170, 176), .8)).blob([(x + (d - w) * s, y - 150 * s), (x + (d - w * .7) * s, y - (150 + h) * s), (x + d * s, y - (158 + h * 1.3) * s), (x + (d + w * .7) * s, y - (150 + h) * s), (x + (d + w) * s, y - 150 * s)], .8)
    p.col(dk(c, .94)).poly([(x - 116 * s, y - 160 * s), (x - 116 * s, y - 216 * s), (x + 116 * s, y - 216 * s), (x + 116 * s, y - 160 * s)]); p.col((70, 54, 44)); [p.ell(x + d * s, y - 192 * s, 8 * s, 16 * s) for d in range(-96, 110, 32)]; [p.ell(x + d * s, y - 74 * s, 13 * s, 28 * s) for d in range(-190, 200, 54)]
    q = (150, 170, 176); p.grad(x - 130 * s, 0, x + 130 * s, 0, dk(q, 1.14), dk(q, .74)).blob([(x - 126 * s, y - 214 * s), (x - 104 * s, y - 280 * s), (x - 50 * s, y - 322 * s), (x, y - 332 * s), (x + 50 * s, y - 322 * s), (x + 104 * s, y - 280 * s), (x + 126 * s, y - 214 * s)], .9)
def cwall(p, x0, x1, y, h, c=STONE_, step=250, tw=92, th=1.45, broken=None):
    """a city wall with square towers and red brick bands"""
    p.grad(0, y - h, 0, y, dk(c, 1.08), dk(c, .82)).poly([(x0, y), (x0, y - h), (x1, y - h), (x1, y)]); p.col(dk(c, .92)); [p.poly([(x, y - h + 2), (x, y - h - h * .10), (x + 22, y - h - h * .10), (x + 22, y - h + 2)]) for x in range(int(x0), int(x1), 42)]; p.col((186, 108, 82)); [p.poly([(x0, y - h * f), (x1, y - h * f), (x1, y - h * f + 7), (x0, y - h * f + 7)]) for f in (.32, .66)]
    for i, x in enumerate(range(int(x0) + 60, int(x1), step)): H_ = h * th; p.grad(x, 0, x + tw, 0, dk(c, 1.12), dk(c, .74)).poly([(x, y + 6), (x, y - H_), (x + tw, y - H_), (x + tw, y + 6)]); p.col(dk(c, .92)); [p.poly([(X, y - H_ + 2), (X, y - H_ - h * .11), (X + tw * .18, y - H_ - h * .11), (X + tw * .18, y - H_ + 2)]) for X in np.arange(x, x + tw - 4, tw * .30)]; p.col((186, 108, 82)); [p.poly([(x, y - H_ * f), (x + tw, y - H_ * f), (x + tw, y - H_ * f + 7), (x, y - H_ * f + 7)]) for f in (.3, .55, .8)]; p.col((66, 50, 42)).ell(x + tw / 2, y - H_ * .68, tw * .08, h * .09)
def galley(p, x, y, s=1., sail=0., c=(150, 98, 60), rot=0., oars=0):
    """an Ottoman galley; sail 0..1 = how much the sail is up"""
    k = p.c; k.save(); k.translate(x, y); k.scale(s, s); k.rotate(rot); p.col((104, 74, 50)).line([(20, -40), (6, -330)], 13, 0).line([(-190, -196 - 60 * sail), (230, -336)], 9)
    if sail > .05: p.grad(-190, 0, 230, 0, (244, 234, 206), (208, 190, 152)).blob([(-186, -200 - 60 * sail), (20, -300), (226, -332), (210, -332 + 210 * sail), (120, -330 + 260 * sail), (-60, -260 + 176 * sail)], .7); p.col((186, 60, 50)); [p.poly([(-186 + 412 * a, -200 - 60 * sail - 72 * a + 6), (-186 + 412 * (a + .11), -200 - 60 * sail - 72 * (a + .11) + 6), (-60 + 250 * (a + .11), (-262 + 60 * a) + 172 * sail), (-60 + 250 * a, (-262 + 60 * a) + 172 * sail)]) for a in (.16, .40, .64)]; p.col((84, 60, 44)).line([(-190, -200 - 60 * sail), (230, -338)], 11, 0)
    p.grad(0, -46, 0, 56, dk(c, 1.2), dk(c, .66)).blob([(-400, -92), (-350, -30), (-200, -14), (200, -14), (350, -30), (460, -56), (380, 16), (240, 50), (-240, 52), (-360, 10)], .7); p.col((214, 176, 104)).line([(-366, -26), (0, 6), (400, -34)], 8); p.col((52, 38, 30)); [p.ell(d, 6, 7, 7) for d in range(-260, 280, 58)]
    if oars: p.col((120, 88, 58)); [p.line([(d, 6), (d - 40 + 26 * sin(oars * 2.4), 96)], 6, 0) for d in range(-250, 270, 58)]
    k.restore()
def ox(p, q=0., c=(196, 170, 136)):
    """a pulling ox, facing right, height about 1"""
    s = sin(q * TAU) * .10
    for x, f, z in ((-.52, 1, .72), (.34, -1, .72), (-.42, -1, 1.), (.46, 1, 1.)): p.col(dk(c, z)).limb(x, .46, x + s * f, .22, .085, .055).limb(x + s * f, .22, x + s * f * .7 - .02, .02, .05, .042)
    p.grad(0, .95, 0, .35, dk(c, 1.14), dk(c, .74)).blob([(-.72, .72), (-.60, .90), (-.10, .86), (.28, 1.0), (.56, .86), (.62, .58), (.40, .42), (-.20, .40), (-.62, .46)], .9); p.col(dk(c, .96)).blob([(.50, .84), (.74, .82), (.98, .60), (1.0, .50), (.88, .46), (.70, .58), (.54, .60)], .8); p.col((236, 226, 200)).line([(.72, .80), (.80, .98), (.92, 1.04)], .035).line([(.66, .82), (.66, 1.0), (.76, 1.10)], .035); p.col((40, 30, 26)).ell(.80, .66, .018); p.col(dk(c, .7)).line([(-.71, .72), (-.82, .50), (-.80, .28)], .03)


@hand()
def chain_walls(t):
    """the great walls of Constantinople: three lines of wall with towers, a moat, the big dome behind"""
    def b(p): p.grad(0, 0, 0, 560, (204, 214, 224), (248, 232, 200)).poly([(0, 0), (W, 0), (W, 620), (0, 620)]); hills(p, 470, 26, 611, (206, 202, 178)); bigdome(p, 1330, 470, .82); [(p.col(c).poly([(x, 480), (x, 480 - h), (x + 80, 480 - h), (x + 80, 480)]), p.col((180, 96, 74)).poly([(x - 8, 482 - h), (x + 40, 450 - h), (x + 88, 482 - h)])) for x, h, c in ((90, 90, (222, 200, 166)), (230, 120, (206, 180, 146)), (420, 80, (228, 208, 176)), (640, 110, (214, 190, 154)), (820, 86, (224, 202, 170)), (1660, 100, (214, 188, 152)), (1790, 76, (226, 206, 172)))]; cwall(p, -20, W + 20, 610, 150, step=300, tw=108); cwall(p, -90, W + 20, 760, 96, dk(STONE_, .96), 260, 74, 1.35); cwall(p, -20, W + 20, 850, 44, dk(STONE_, .92), 5000); p.grad(0, 850, 0, 960, (168, 200, 206), (120, 164, 178)).poly([(0, 850), (W, 850), (W, 966), (0, 966)]); p.grad(0, 960, 0, H, (206, 190, 142), (170, 150, 106)).poly([(0, 960), (W, 960), (W, H), (0, H)])
    im = still("cwl", b); im = glints(im, t, 872, 950, 612, 22, 20); L = Layer(); [live(L, lambda p, q, i=i: man(p, q, dict(GRK[i % 3], weapon="spear"), .4), 170 + i * 300 + 8 * sin(t * .5 + i), 470, 74, ("cwg", i % 3), t + i, 12, 2.6) for i in range(6)]; im = L.over(im); birds(im, t, 150, 11, 31); return im


@hand()
def iron_chain(t):
    """a giant iron chain on floating logs closes the harbour; ships wait outside"""
    def b(p): p.grad(0, 0, 0, 480, (206, 214, 222), (246, 230, 200)).poly([(0, 0), (W, 0), (W, 520), (0, 520)]); hills(p, 430, 34, 621, (204, 202, 176)); cwall(p, -20, 760, 520, 120, step=230, tw=84); bigdome(p, 330, 404, .5); c = STONE_; p.grad(1560, 0, 1800, 0, dk(c, 1.1), dk(c, .74)).poly([(1570, 560), (1570, 210), (1790, 210), (1790, 560)]); p.grad(1560, 0, 1800, 0, (190, 100, 78), (140, 66, 54)).poly([(1548, 212), (1680, 80), (1812, 212)]); p.col((66, 50, 42)); [p.ell(x, y, 14, 26) for x in (1630, 1730) for y in (290, 400)]; sea(p, 520)
    im = still("ich", b); im = glints(im, t, 540, 1060, 622)
    im = on(im, full(lambda p: [galley(p, x + 8 * sin(t * .8 + i), 640 + 4 * sin(t * 1.4 + i), s, 1., oars=0) for i, (x, s) in enumerate(((560, .34), (900, .38), (1240, .34)))]))
    def ch(p):
        P = [(-60 + i * 74, 900 - 130 * (i / 27.) ** 1.2 + 8 * sin(t * 1.5 + i * .5)) for i in range(29)]
        for i in range(0, 29, 4): x, y = P[i]; p.grad(0, y, 0, y + 66, (176, 126, 80), (112, 76, 50)).blob([(x - 120, y + 22), (x - 112, y + 62), (x + 112, y + 56), (x + 122, y + 16), (x + 110, y - 6), (x - 110, y)], .5); p.col((92, 64, 44)); p.ell(x + 116, y + 26, 13, 29)
        for i in range(28):
            (x, y), (x2, y2) = P[i], P[i + 1]; g = math.atan2(y2 - y, x2 - x); k = p.c; k.save(); k.translate((x + x2) / 2, (y + y2) / 2 - 8); k.rotate(g)
            if i % 2: p.col((62, 62, 70)).line([(-50, 0), (50, 0)], 25, 0); p.col((150, 152, 162)).line([(-46, -5), (46, -5)], 6, 0)
            else: p.col((62, 62, 70)); p.line([(-34, -21), (34, -21), (52, 0), (34, 21), (-34, 21), (-52, 0), (-34, -21)], 17)
            k.restore()
    im = on(im, full(ch)); birds(im, t, 170, 9, 32); return im


@hand()
def ships_hill(t):
    """ships on dry land: oxen and men pull galleys with raised sails over a hill on greased logs"""
    def b(p): p.grad(0, 0, 0, 620, (204, 212, 224), (250, 230, 194)).poly([(0, 0), (W, 0), (W, 700), (0, 700)]); p.grad(0, 500, 0, 640, (180, 208, 214), (134, 176, 190)).poly([(0, 520), (W, 520), (W, 660), (0, 660)]); hills(p, 500, 20, 631, (204, 206, 184)); p.grad(0, 520, 0, H, (200, 192, 144), (158, 144, 102)).blob([(-80, H + 60), (-80, 1000), (300, 930), (800, 800), (1240, 700), (1560, 690), (2000, 800), (2000, H + 60)], .8)
    im = still("shh", b)
    y_ = lambda x: float(np.interp(x, [-600, -80, 300, 800, 1240, 1560, 2000, 2400], [1060, 1000, 932, 806, 706, 694, 796, 900])); go = t * 30
    im = on(im, full(lambda p: [(p.grad(0, y_(x) + 4, 0, y_(x) + 34, (178, 128, 82), (112, 78, 52)).poly([(x - 9, y_(x) + 8), (x + 13, y_(x) + 2), (x + 26, y_(x) + 86), (x + 2, y_(x) + 92)])) for x in range(-40, 1960, 46)]))
    for i, (x0, s) in enumerate(((1500, .56), (240, 1.05))): x = x0 + go; g = math.atan2(y_(x + 150) - y_(x - 150), 300); im = on(im, full(lambda p: (p.col((112, 78, 52)).line([(x - 230 * s, y_(x - 230 * s) + 14), (x + 250 * s, y_(x + 250 * s) + 14)], 24 * s, 0), galley(p, x, y_(x) - 44 * s, s, 1., rot=g))))
    X = 900 + go; L = Layer()
    for j in range(3): live(L, lambda p, q, j=j: ox(p, q, [(150, 104, 72), (112, 82, 62), (172, 126, 88)][j]), X + 20 + j * 150, y_(X + 20 + j * 150) + 40, 136, ("sho", j), t + j * .3, 16, 1.5, box=(-1.1, -.1, 1.3, 1.3))
    for j in range(5): live(L, lambda p, q, j=j: man(p, q, dict(OTT[j % 4], **NOW), .8, "point"), go + j * 118 - 60, y_(go + j * 118 - 60) + 182, 205, ("shm", j % 4), t + j * .23, 16, 1.2)
    im = on(im, full(lambda p: (p.col((120, 92, 62)).line([(680 + go, y_(680 + go) - 64), (X + 20, y_(X) - 50), (X + 330, y_(X + 330) - 50)], 9)))); im = L.over(im)
    for j in range(5): q = (t * .4 + j * .2) % 1; im = puff(im, 100 + go + j * 170 - 90 * q, y_(100 + go + j * 170) + 20 - 60 * q, 26 + 50 * q, .55 * (1 - q), 632 + j, (226, 210, 178))
    birds(im, t, 160, 8, 33); return im


@hand()
def great_gun(t):
    """the giant bronze cannon of Orban, pulled by a long line of oxen, men walk beside it"""
    def b(p): p.grad(0, 0, 0, 560, (206, 212, 220), (248, 230, 196)).poly([(0, 0), (W, 0), (W, 640), (0, 640)]); hills(p, 520, 50, 641, (208, 200, 170)); ground(p, 650, SAND, 8, 642)
    im = still("ggn", b); go = 14 * t; L = Layer(); rows(L, t, crowd("muslim", 100, 6, 1), 720, 17, -60, W + 60, 14, 1.4, 643); im = L.over(im, (1.04, 1., .96), (228, 214, 186), .3); L = Layer()
    for j in range(5): live(L, lambda p, q, j=j: ox(p, q, [(150, 104, 72), (112, 82, 62), (172, 126, 88)][j % 3]), 1130 + j * 190 + go, 880, 180, ("gg1", j % 3), t + j * .3, 16, 1.7, box=(-1.1, -.1, 1.3, 1.3))
    im = L.over(im); im = on(im, full(lambda p: p.col((110, 84, 56)).line([(960 + go, 846), (1500 + go, 806), (2100, 800)], 10, 0)))
    def g(p):
        k = p.c; k.save(); k.translate(go, 0); b_ = (178, 128, 64); p.col((120, 84, 54)).poly([(60, 890), (90, 852), (980, 836), (1000, 880)])
        p.poly([(150, 860), (180, 820), (330, 800), (1010, 812), (1010, 850)]); b_ = (150, 104, 52)
        p.grad(0, 640, 0, 830, dk(b_, 1.45), dk(b_, .50)).blob([(66, 735), (74, 700), (110, 682), (370, 678), (410, 640), (1000, 626), (1000, 838), (410, 826), (370, 792), (110, 788), (74, 770)], .45); p.col(dk(b_, .45)); [p.line([(x, 735 - h), (x + 9, 735), (x, 735 + h)], 21) for x, h in ((128, 52), (240, 55), (352, 56), (424, 93), (620, 98), (810, 102), (984, 107))]; p.ell(60, 735, 26, 30); p.col(dk(b_, .8)).ell(1002, 732, 40, 106); p.col((34, 26, 24)).ell(1006, 732, 25, 74)
        for x in (190, 470, 760): wheel(p, x, 868, 92, t * .3, (150, 104, 66))
        k.restore()
    im = on(im, full(g)); L = Layer(); [live(L, lambda p, q, i=i: man(p, q, dict(OTT[i % 4], **NOW), .8), x + go * 1.2, 1066, 310, ("gg2", i % 4), t + i * .3, 16, 1.4) for i, x in enumerate((-30, 1150, 1370, 1590, 1810))]; return L.over(im)


@hand()
def wall_breaks(t):
    """a stone ball as big as a man's waist smashes into the city wall: a tower cracks and falls"""
    def b(p): p.grad(0, 0, 0, 640, (204, 210, 220), (246, 226, 192)).poly([(0, 0), (W, 0), (W, 760), (0, 760)]); ground(p, 760, SAND, 8, 651); cwall(p, 620, W + 40, 800, 380, step=640, tw=230, th=1.32)
    im = still("wbr", b); hit = 2.0; u = t - hit; r = A(652)
    if t < hit and t > .7: q = (t - .7) / (hit - .7); im = on(im, full(lambda p: (p.col((120, 112, 104)).ell(-60 + 950 * q, 700 - 330 * q * (1.5 - q), 42), p.col((180, 170, 156)).ell(-72 + 950 * q, 688 - 330 * q * (1.5 - q), 17))))
    if u > 0:
        k = min(1., u / 1.6)
        def hole(p):
            p.grad(0, 330, 0, 800, (150, 122, 96), (112, 88, 68)).blob([(760 - 40 * k, 810), (770 - 70 * k, 620), (800 - 60 * k, 470 - 120 * k), (900, 420 - 160 * k), (1010 + 60 * k, 480 - 110 * k), (1040 + 90 * k, 640), (1060 + 80 * k, 810)], .35); p.col((92, 72, 56)); [p.line([(900 + 150 * cos(a), 560 + 170 * sin(a)), (900 + (230 + 90 * k) * cos(a + .1), 560 + (240 + 100 * k) * sin(a + .1)), (900 + (270 + 170 * k) * cos(a - .06), 560 + (290 + 150 * k) * sin(a - .06))], 7, 0) for a in (-.3, -2.8)]
            for i in range(34): x, v, h_, s = r.uniform(760, 1080), r.uniform(-260, 200), r.uniform(100, 420), r.uniform(16, 46); w = min(u, 1.6); y = min(480 - h_ * w * 1.6 + 520 * w * w * .8, r.uniform(800, 900)); X = x + v * w * .7; p.col(dk(STONE_, r.uniform(.7, 1.05))).poly([(X - s, y), (X - s * .7, y - s), (X + s * .6, y - s * 1.1), (X + s, y - s * .2), (X + s * .5, y + s * .3)])
        im = on(im, full(hole)); [im := puff(im, 900 + (i - 2) * 110, 600 - 90 * u - (i % 2) * 60, 90 + 70 * u, max(0, 1 - u / 4.2), 653 + i, (214, 200, 176)) for i in range(5)]
    L = Layer(); [live(L, lambda p, q, i=i: (lambda: (man(p, .03 * sin(q * TAU), dict(OTT[i % 4], **NOW), 0, "raise" if u > .6 and i % 2 else "point")))(), 90 + i * 150, 1040 + (i % 2) * 20, 330, ("wbm", i, u > .6), t + i * .2, 8, 1.8) for i in range(4)]; return L.over(im)


def _nr(im, t):
    for i, (x, y) in enumerate(((300, 560), (1640, 560), (980, 500))): im = tongues_on(im, x, y, 52, 84, t, i)
    return im


@hand(night=True, post=_nr)
def night_repair(t):
    """at night the people of the city fill the broken wall with barrels, earth and wood"""
    def b(p): p.col((166, 172, 196)).poly([(0, 0), (W, 0), (W, H), (0, H)]); p.col((236, 230, 206)).ell(1500, 170, 62); cwall(p, -20, 640, 860, 420, step=330, tw=170, th=1.2); cwall(p, 1330, W + 20, 860, 420, step=330, tw=170, th=1.2); p.grad(0, 800, 0, H, (150, 136, 112), (110, 98, 82)).poly([(0, 860), (W, 860), (W, H), (0, H)]); r = A(661); p.col((150, 134, 110)).blob([(560, 870), (640, 700), (800, 660), (980, 680), (1180, 650), (1340, 700), (1420, 870)], .8); [(p.col(dk(STONE_, r.uniform(.6, .95))).poly([(x - s, y), (x - s * .6, y - s), (x + s * .7, y - s), (x + s, y)])) for x, y, s in zip(r.uniform(560, 1420, 40), r.uniform(720, 880, 40), r.uniform(16, 40, 40))]; [p.col((96, 70, 50)).line([(x, y), (x, y - 270)], 12, 0) for x, y in ((300, 830), (1640, 830), (980, 770))]
    im = still("nrp", b, (150, 158, 186)); n = int(min(9, t * 1.15))
    def bar(p, x, y): p.grad(x - 46, 0, x + 46, 0, (186, 134, 86), (116, 80, 54)).blob([(x - 36, y), (x - 48, y - 56), (x - 36, y - 112), (x + 36, y - 112), (x + 48, y - 56), (x + 36, y)], .7); p.col((66, 50, 40)); [p.line([(x - 44, y - d), (x + 44, y - d)], 7, 0) for d in (28, 84)]
    im = on(im, full(lambda p: [bar(p, 690 + (i % 6) * 104 + (i // 6) * 52, 668 - (i // 6) * 104) for i in range(n)])); L = Layer()
    for i, (x, f) in enumerate(((420, 0), (700, 0), (1180, 1), (1470, 1))): live(L, lambda p, q, i=i: (man(p, q, dict(GRK[2 - i % 2], **NOW), .7, "raise" if i in (1, 2) else "walk"), (p.col((150, 104, 66)).ell(.16, 1.24, .13, .11) if i in (1, 2) else p.col((190, 160, 116)).ell(-.02, 1.05, .17, .10))), x + (18 * t if i == 0 else -18 * t if i == 3 else 0), 960 + (i % 2) * 30, 330, ("nrm", i), t + i * .4, 16, 1.5, bool(f))
    return L.over(im)


@hand()
def throat_fort(t):
    """the fortress called throat-cutter on a narrow strait; its guns hit a ship that does not stop"""
    def b(p): p.grad(0, 0, 0, 480, (204, 214, 224), (248, 232, 202)).poly([(0, 0), (W, 0), (W, 560), (0, 560)]); hills(p, 430, 40, 671, (200, 204, 172)); sea(p, 560); p.grad(0, 300, 0, 760, (196, 196, 146), (150, 150, 106)).blob([(-80, 800), (-80, 330), (260, 300), (620, 380), (860, 560), (980, 700), (700, 760), (300, 780)], .8); c = STONE_; p.grad(0, 380, 0, 640, dk(c, 1.05), dk(c, .8)).poly([(110, 460), (430, 330), (780, 560), (800, 640), (180, 660)]); p.col(dk(c, .6)).line([(110, 460), (430, 330), (780, 560)], 7, 0)
    def tw(p, x, y, w, h): c = STONE_; p.grad(x - w, 0, x + w, 0, dk(c, 1.12), dk(c, .68)).poly([(x - w, y), (x - w, y - h), (x + w, y - h), (x + w, y)]); p.col(dk(c, .9)); [p.poly([(X, y - h + 2), (X, y - h - 20), (X + w * .24, y - h - 20), (X + w * .24, y - h + 2)]) for X in np.arange(x - w, x + w - 4, w * .44)]; p.col((66, 50, 42)); [p.ell(x + d, y - h * f, 7, 14) for d, f in ((-w * .4, .7), (w * .3, .45))]
    im = still("tfr", lambda p: (b(p), tw(p, 150, 660, 74, 300), tw(p, 450, 420, 84, 250), tw(p, 760, 690, 82, 290))); im = glints(im, t, 806, 1060, 672, 30); sink = soft(t, 4.6, 9.5); x = 1650 - min(t, 4.4) * 70
    def sh(p):
        k = p.c; k.save(); k.rectangle(0, 0, W, 800); k.clip(); k.translate(x, 780 + 90 * sink); k.rotate(-.30 * sink); m = (104, 74, 50); p.col(m); [p.line([(d, -30), (d, -330)], 14, 0) for d in (-120, 110)]; [p.grad(d - 100, 0, d + 110, 0, (242, 232, 206), (204, 188, 152)).blob([(d - 100, -310), (d + 96, -310), (d + 122, -200), (d + 100, -110), (d, -124), (d - 100, -110), (d - 74, -200)], .7) for d in (-120, 110)]; p.grad(0, -60, 0, 90, (170, 116, 72), (96, 64, 44)).blob([(-270, -110), (-230, -20), (-240, 50), (0, 84), (240, 50), (290, -80), (230, -40), (0, -26), (-190, -40)], .7); k.restore()
    im = on(im, full(sh)); im = on(im, full(lambda p: (p.col((150, 188, 200)).poly([(x - 420, 800), (x + 420, 800), (x + 420, 860), (x - 420, 860)]) if sink else None)))
    if 3.2 < t < 4.5: q = (t - 3.2) / 1.3; im = on(im, full(lambda p: p.col((52, 46, 44)).ell(850 + (x - 1000) * q, 560 - 110 * q * (1 - q) * 4 + 140 * q, 15)))
    if t > 3.1: q = min(1, (t - 3.1) / 2.6); [im := puff(im, 850 + 110 * q + i * 26, 560 - 70 * q - i * 14, 30 + 80 * q, 1 - q, 673 + i) for i in range(3)]
    if t > 4.5: q = min(1, (t - 4.5) / 2.); [im := puff(im, x - 90 + i * 60, 700 - 60 * q, 40 + 60 * q, 1 - q, 677 + i, (236, 240, 242)) for i in range(3)]
    birds(im, t, 150, 8, 34); return im


@hand()
def sultan_sea(t):
    """the young sultan rides his horse into the waves and shouts at his ships"""
    def b(p): p.grad(0, 0, 0, 480, (200, 210, 222), (244, 230, 204)).poly([(0, 0), (W, 0), (W, 540), (0, 540)]); hills(p, 440, 24, 681, (200, 204, 182)); sea(p, 500)
    im = still("sse", b); im = on(im, full(lambda p: ([galley(p, x + 12 * t * (1 if i % 2 else -1), 610 + 5 * sin(t * 1.3 + i), s, .9, oars=t + i) for i, (x, s) in enumerate(((1180, .34), (1480, .40), (1760, .32)))], [galley(p, x, 580 + 6 * sin(t + i), .46, 1., (120, 84, 58)) for i, x in enumerate((880,))]))); im = glints(im, t, 540, 1060, 682, 40, 80); L = Layer(); live(L, lambda p, q: rider(p, q, dict(cloth=(178, 46, 44), hat="turban", hatc=(244, 238, 222), weapon="sword", shield=None, cloak=(60, 84, 126)), (226, 218, 206), "walk"), 560 + 16 * t, 1090 + 8 * sin(t * 2), 640, "ssr", t, 16, 1.9); L.a[930:] = 0; L.y1 = min(L.y1, 930); im = L.over(im); x = 560 + 16 * t
    def wv(p):
        for j, y in enumerate((910, 960, 1020)): P = [(X, y + 16 * sin(X / 70. + t * 2.4 + j * 1.7)) for X in range(-20, W + 40, 30)]; p.grad(0, y, 0, H, [(166, 200, 210), (144, 184, 198), (122, 166, 184)][j], (112, 156, 176)).poly([(-20, H)] + P + [(W + 40, H)]); p.col((236, 246, 249)).line(P, 7)
        p.col((240, 248, 250)); [p.ell(x + d + 10 * sin(t * 5 + d), 896 - 40 * abs(sin(t * 2.6 + d)), 12, 9) for d in (-190, -120, 60, 150, 230)]
    return on(im, full(wv))


@hand(night=False, post=lambda im, t: tongues_on(tongues_on(im, 560 + min(t, 6) * 22, 756, 30, 46, t, 1), 1400 - min(t, 6) * 22, 748, 30, 46, t, 2))
def tunnel_fight(t):
    """a cut through the earth: miners dig under the wall from one side, defenders dig towards them from the other"""
    def b(p):
        p.grad(0, 0, 0, 420, (206, 212, 222), (246, 230, 200)).poly([(0, 0), (W, 0), (W, 440), (0, 440)]); cwall(p, 760, 1180, 440, 210, step=260, tw=130, th=1.3); p.grad(0, 430, 0, H, (186, 146, 102), (120, 90, 64)).poly([(0, 440), (W, 430), (W, H), (0, H)]); r = A(691); p.col((110, 82, 58)); [p.blob([(x - s, y), (x - s * .4, y - s * .7), (x + s * .7, y - s * .5), (x + s, y + s * .2), (x, y + s * .6)]) for x, y, s in zip(r.uniform(0, W, 60), r.uniform(480, 1060, 60), r.uniform(8, 26, 60))]; [stand_tent(p, x, 440) for x in (120, 300, 470)]
        p.grad(0, 640, 0, 900, (92, 72, 58), (70, 54, 44)).poly([(-10, 640), (760, 640), (800, 700), (800, 900), (-10, 900)]); p.poly([(W + 10, 640), (1200, 640), (1160, 700), (1160, 900), (W + 10, 900)]); p.col((170, 122, 78)); [(p.poly([(x, 640), (x + 26, 640), (x + 26, 900), (x, 900)]), p.poly([(x - 60, 640), (x + 86, 640), (x + 86, 664), (x - 60, 664)])) for x in (150, 420, 1420, 1690)]
    def stand_tent(p, x, y): p.grad(x - 80, 0, x + 80, 0, (214, 90, 76), (150, 54, 48)).poly([(x - 84, y), (x, y - 130), (x + 84, y)])
    im = still("tun", b); g = min(t, 6) * 22; im = on(im, full(lambda p: (p.col((82, 64, 52)).poly([(790, 700), (790 + g * .9, 716), (790 + g * .9, 890), (790, 900)]), p.poly([(1170, 700), (1170 - g * .9, 716), (1170 - g * .9, 890), (1170, 900)])))); L = Layer()
    for i, (x, f, K) in enumerate(((250, 0, OTT[0]), (520, 0, OTT[1]), (690, 0, OTT[3]), (1270, 1, GRK[2]), (1460, 1, GRK[1]), (1750, 1, GRK[2]))):
        def dig(p, q, K=K): a = sin(q * TAU); man(p, .06 * a, dict(K, **NOW), 0, "strike"); p.col(WOOD).line([(.16, .80 + .10 * a), (.52, .62 + .22 * a)], .028, 0); p.col((120, 124, 134)).line([(.44, .78 + .22 * a), (.54, .62 + .22 * a), (.50, .46 + .22 * a)], .034)
        live(L, dig, x + (g if not f else -g), 896, 205, ("tnd", i), t + i * .37, 12, 1.1, bool(f))
    im = L.over(im); return on(im, full(lambda p: [p.col((58, 48, 42)).poly([(x - 12, 760), (x + 12, 760), (x + 8, 800), (x - 8, 800)]) for x in (560 + g, 1400 - g)]))


@hand(night=True)
def moon_city(t):
    """an eclipse of the moon over the besieged city: a dark shadow covers half of the moon"""
    def b(p): p.grad(0, 0, 0, 700, (118, 126, 168), (176, 180, 204)).poly([(0, 0), (W, 0), (W, H), (0, H)]); r = A(701); p.col((240, 236, 214)); [p.ell(x, y, 3.4) for x, y in zip(r.uniform(0, W, 60), r.uniform(20, 420, 60))]; p.col((146, 146, 160)); [p.poly([(x, 760), (x, 760 - h), (x + 110, 760 - h), (x + 110, 760)]) for x, h in ((40, 150), (200, 210), (420, 130), (1420, 180), (1600, 130), (1760, 200))]; bigdome(p, 980, 760, 1.25, (166, 156, 156)); cwall(p, -20, W + 20, 900, 150, (166, 158, 156), 330, 130, 1.3); p.col((120, 118, 128)).poly([(0, 900), (W, 900), (W, H), (0, H)])
    im = still("mnc", b, (130, 138, 176)); k = soft(t, 1.0, 7.0)
    def m(p): x, y, R_ = 430, 210, 122; p.col((250, 240, 206)).ell(x, y, R_); p.col((214, 200, 164)); [p.ell(x + a, y + b_, s) for a, b_, s in ((-40, -30, 22), (30, 36, 28), (46, -46, 14))]; c = p.c; c.save(); c.arc(x, y, R_, 0, TAU); c.clip(); p.col((92, 62, 74)).ell(x + 300 - 214 * k, y - 120 + 66 * k, 150); c.restore()
    im = on(im, full(m)); L = Layer(); [live(L, lambda p, q, i=i: man(p, .02 * sin(q * TAU), dict(GRK[2 - i % 2], **NOW), 0, "raise" if i % 2 else "point"), 240 + i * 290, 1050, 260, ("mnp", i % 2), t + i * .4, 6, 2.6, i > 2) for i in range(6)]; return L.over(im)


@hand()
def empty_palace(t):
    """an old imperial hall in ruins: a spider has made its curtain, an owl sits in the window"""
    def b(p): wall(p, (206, 190, 164), 860, 711); [(p.grad(x - 40, 0, x + 40, 0, (232, 224, 206), (176, 164, 144)).poly([(x - 36, 870), (x - 30, h), (x + 30, h), (x + 36, 870)]), p.col((190, 174, 146)).poly([(x - 54, h + 8), (x - 54, h - 34), (x + 54, h - 34), (x + 54, h + 8)])) for x, h in ((170, 180), (640, 180), (1290, 180), (1760, 470))]; arch(_Flip(p, 860), 960, 0, 420, 640, (150, 176, 196)); p.col((228, 214, 184)).ell(1060, 370, 42); p.col((166, 150, 126)); [p.poly([(x - s, 880 + s), (x - s * .5, 880), (x + s * .7, 876), (x + s, 880 + s)]) for x, s in ((300, 44), (430, 26), (1480, 52), (1620, 34), (1830, 40))]; p.grad(1560, 0, 1730, 0, (232, 224, 206), (176, 164, 144)).poly([(1530, 1010), (1810, 960), (1830, 1020), (1550, 1068)])
    im = still("epl", b); k = soft(t, .3, 7.5)
    def w(p):
        cx, cy = 400, 330; p.col((74, 70, 72)); n = 12; R_ = [250, 232, 250, 214, 240, 262, 236, 222, 250, 236, 226, 246]; [p.line([(cx, cy), (cx + R_[i] * cos(i * TAU / n), cy + R_[i] * .86 * sin(i * TAU / n))], 3.4, 0) for i in range(n)]; tot = int(k * 8 * n)
        for j in range(tot): i, ring = j % n, j // n + 1; a, b_ = i * TAU / n, (i + 1) * TAU / n; f = ring / 8.4; p.line([(cx + R_[i] * f * cos(a), cy + R_[i] * .86 * f * sin(a)), (cx + (R_[i] + R_[(i + 1) % n]) * .465 * f * cos((a + b_) / 2), cy + (R_[i] + R_[(i + 1) % n]) * .40 * f * sin((a + b_) / 2)), (cx + R_[(i + 1) % n] * f * cos(b_), cy + R_[(i + 1) % n] * .86 * f * sin(b_))], 3)
        a = tot * TAU / n; f = (tot // n + 1) / 8.4; x, y = cx + 240 * f * cos(a), cy + 206 * f * sin(a); p.col((40, 32, 32)).ell(x, y, 17, 21).ell(x, y - 20, 10); [p.line([(x, y - 4), (x + s * 26, y - 22 + d), (x + s * 38, y + 6 + d * 1.6)], 4) for s in (-1, 1) for d in (-12, 0, 12, 24)]
        X, Y = 1760, 430; q = (150, 116, 84); p.grad(X - 70, 0, X + 70, 0, dk(q, 1.2), dk(q, .72)).blob([(X - 58, Y - 120), (X - 76, Y - 50), (X - 48, Y + 6), (X + 48, Y + 6), (X + 76, Y - 50), (X + 58, Y - 120), (X + 50, Y - 176), (X + 24, Y - 156), (X - 24, Y - 156), (X - 50, Y - 176)], .8); p.col((236, 220, 190)).ell(X - 26, Y - 116, 25).ell(X + 26, Y - 116, 25); bl = (t % 3.2) < .16; p.col((40, 30, 26)); [p.ell(X + d + 5 * sin(t * .8), Y - 116, 11, 2 if bl else 12) for d in (-26, 26)]; p.col((206, 150, 60)).poly([(X - 9, Y - 98), (X + 9, Y - 98), (X, Y - 74)]); p.col(dk(q, .6)); [p.line([(X - 30 + i * 20, Y - 50 + j * 22), (X - 20 + i * 20, Y - 40 + j * 22), (X - 10 + i * 20, Y - 50 + j * 22)], 4) for i in range(3) for j in range(2)]
    return on(im, full(w))


@hand(post=names(("قسطنطنیہ", "CONSTANTINOPLE", 850, 610, "ink", 72, .4), ("گلاتا", "GALATA", 1140, 330, "ink", 54, .4), ("باسفورس", "BOSPHORUS", 1560, 20, "blue", 50, .4), ("زنجیر", "CHAIN", 1450, 606, "red", 62, 1.2), ("عثمانی توپیں", "OTTOMAN GUNS", 270, 560, "red", 58, .8), ("جہازوں کا راستہ", "THE SHIPS' ROAD", 1010, 20, "red", 60, 3.0), ("بندرگاہ", "HARBOUR", 560, 150, "blue", 52, 6.4)))
def plan_1453(t):
    """plan: the chain closes the harbour, so the ships go up over the hill behind Galata and down into the harbour"""
    r = A(721); go = soft(t, 3.0, 9.0); RD, BL = (190, 60, 48), (84, 96, 130)
    Q = [(1420, 262), (1330, 214), (1210, 190), (1080, 206), (970, 262), (880, 340), (800, 392)]
    def at(f): u = max(0., min(1., f)) * (len(Q) - 1); i = min(int(u), len(Q) - 2); g = u - i; return Q[i][0] + (Q[i + 1][0] - Q[i][0]) * g, Q[i][1] + (Q[i + 1][1] - Q[i][1]) * g
    def shp(p, x, y, c, s=1.): p.col(c).blob([(x - 25 * s, y - 2 * s), (x - 15 * s, y + 11 * s), (x + 15 * s, y + 11 * s), (x + 28 * s, y - 4 * s)], .7); p.col((248, 240, 218)).poly([(x - 2 * s, y - 4 * s), (x - 2 * s, y - 34 * s), (x + 18 * s, y - 8 * s)]); p.col((90, 64, 44)).line([(x - 3 * s, y), (x - 3 * s, y - 36 * s)], 3.4 * s, 0)
    def d(p):
        p.col((178, 206, 214)).poly([(0, 0), (W, 0), (W, H), (0, H)]); L_ = (232, 218, 178)
        p.col(L_).poly([(0, 0), (1470, 0), (1420, 150), (1390, 330), (1360, 470), (1326, 544), (1262, 640), (1200, 752), (980, 876), (760, 936), (560, 960), (380, 1010), (300, H), (0, H)]); p.poly([(1690, 0), (1660, 250), (1600, 470), (1650, 720), (1790, H), (W, H), (W, 0)])
        p.col((178, 206, 214)).line([(1330, 596), (1150, 540), (960, 470), (800, 392), (650, 280), (540, 170), (470, 60), (440, -20)], 92); p.col((214, 178, 126)).poly([(676, 372), (800, 452), (960, 532), (1120, 590), (1252, 644), (1196, 748), (980, 870), (760, 930), (650, 944)])
        p.col((206, 190, 156)); [p.line([(x, y), (x + 20, y - 3)], 2, 0) for x, y in zip(r.uniform(20, 420, 26), r.uniform(120, 1040, 26))]
        p.col((110, 82, 60)).line([(676, 372), (660, 560), (650, 944)], 25, 0); [p.poly([(662 - 22, y), (662 + 14, y), (662 + 14, y + 26), (662 - 22, y + 26)]) for y in range(390, 930, 60)]
        for i in range(5):
            y = 440 + i * 108; p.col((150, 104, 56)).line([(500, y), (560, y)], 17, 0); p.col((80, 58, 42)).ell(500, y + 9, 12); q = (t * .7 + i * .37) % 1
            if t > .8 and q < .7: p.col((50, 42, 40)).ell(566 + 76 * q / .7, y - 10 * sin(q / .7 * pi), 7)
        k = min(1., max(0., t - .6) / 1.2); [p.col((58, 58, 66)).ell(1264 + 82 * f, 640 - 92 * f, 9, 7) for f in np.linspace(0, k, max(1, int(9 * k)))]
        [shp(p, x, y, BL, .8) for x, y in ((1180, 572), (1110, 548), (1230, 590))]; [shp(p, x + 4 * sin(t + y), y, RD, .9) for x, y in ((1470, 330), (1520, 400), (1450, 440), (1540, 510), (1500, 250))]
        n = 2 + int(26 * min(1, max(0, t - 2.4) / 1.4)); p.col((120, 78, 48)); [p.line([(at(f / 28)[0] - 9, at(f / 28)[1] + 16), (at(f / 28)[0] + 9, at(f / 28)[1] - 4)], 5, 0) for f in range(n) if t > 2.4]
        if t > 3: [shp(p, *at(go * 1.75 - i * .15), RD, .95) if go * 1.75 - i * .15 > 0 else None for i in range(6)]
        if go > .7: [shp(p, x, y, RD, .8) for x, y in ((720, 330), (650, 270))[:1 + (go > .85)]]
    return base(d, (240, 230, 206))
