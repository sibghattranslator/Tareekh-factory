"""SCENES DRAWN BY HAND FOR THE PEN STYLE (from tk018 on).   python hand.py list | sheet OUT.jpg [NAME ...] | make NAME ... | all
Every scene is a function of the time t (0-10 seconds) on light paper colours; pen.py turns it into ink. Result: clips\\pen_NAME.mp4
A new scene = one new function with @hand(). Figures come from engine.py (man, rider, horse, elephant, seated ...)."""
import sys
from scenes import *
from scenes import _
import pen

HD = {}
SAND, SKYC = (232, 214, 178), (238, 230, 212)


def hand(night=False, post=None):
    def d(f): HD[f.__name__] = (f, night, post); return f
    return d


def full(draw, bg=None):
    """draw(pen) in screen pixels (y down)"""
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(sf)
    if bg is not None: c.set_source_rgb(*[v / 255 for v in bg]); c.paint()
    draw(Pen(c)); sf.flush(); return np.frombuffer(sf.get_data(), np.uint8).reshape(H, W, 4).copy()


def base(draw, bg=SKYC): return full(draw, bg)[..., :3].copy()
def on(im, sheet): L = Layer(); L.a = sheet; L.y0, L.y1 = 0, H; return L.over(im)
def ground(p, y, c=SAND, amp=14, seed=1): ys = ridge(W, y, amp, seed, 4); p.grad(0, y, 0, H, c, dk(c, .80)).poly([(0, H)] + [(x, ys[min(x, W - 1)]) for x in range(0, W + 1, 24)] + [(W, H)])
def hills(p, y, amp, seed, c): ys = ridge(W, y, amp, seed, 5); p.col(c).poly([(0, H)] + [(x, ys[min(x, W - 1)]) for x in range(0, W + 1, 12)] + [(W, H)])
def soft(t, a, b): x = min(1., max(0., (t - a) / (b - a))); return x * x * (3 - 2 * x)


def puff(im, x, y, r, k, seed=0, col=(196, 190, 184)):
    """one round cloud of gun smoke"""
    if k <= .02 or r < 6: return im
    R = np.random.default_rng(seed); s = full(lambda p: [p.col(dk(col, q), min(1, k * 1.4)).ell(x + dx * r, y + dy * r, r * z) for dx, dy, z, q in [(R.uniform(-.75, .75), R.uniform(-.5, .4), R.uniform(.34, .62), R.uniform(.80, 1.12)) for _i in range(9)]]); return on(im, s)


# ------------------------------------------------------------------ things
def wheel(p, x, y, r, a=0., c=WOOD):
    p.col(dk(c, .55)).ell(x, y, r); p.col((226, 208, 172)).ell(x, y, r * .82); p.col(dk(c, .8)); [p.line([(x, y), (x + cos(a + i * TAU / 10) * r * .86, y + sin(a + i * TAU / 10) * r * .86)], r * .085, 0) for i in range(10)]; p.col(dk(c, .6)).ell(x, y, r * .2); p.col((150, 150, 156)).ell(x, y, r * .08)


def cart(p, seed=0):
    """bullock cart, about 2 wide, 1.1 high (y up)"""
    c = [(150, 108, 66), (132, 92, 58), (164, 124, 78)][seed % 3]; p.col(dk(c, .6)).line([(-1.0, .50), (1.28, .58)], .06, 0); p.grad(0, .8, 0, .4, dk(c, 1.15), dk(c, .8)).poly([(-.92, .46), (-.92, .60), (.86, .62), (.86, .48)])
    for i in range(7): x = -.88 + i * .285; p.col(dk(c, .7)).line([(x, .58), (x, 1.0)], .035, 0)
    p.col(dk(c, .95)).line([(-.94, .78), (.88, .80)], .05, 0).line([(-.94, 1.0), (.88, 1.02)], .055, 0); wheel(p, -.05, .36, .37, .3 * seed, dk(c, .9))
    if seed % 2: p.col((206, 186, 142)).blob([(-.7, .66), (-.55, .98), (-.1, 1.06), (.4, .98), (.62, .66)]); p.col((120, 90, 60)).line([(-.45, .72), (-.3, 1.0)], .02).line([(.1, .70), (.12, 1.04)], .02)


def gun(p, a=0., rec=0.):
    """bronze field gun on two wheels, muzzle to the right (y up)"""
    c = p.c; c.save(); c.translate(-rec, 0); b = (176, 128, 62); p.col(dk(WOOD, .9)).poly([(-1.25, .04), (-1.15, .16), (.10, .58), (.30, .50), (.05, .36)]); c.save(); c.translate(0, .60); c.rotate(a)
    p.grad(0, .16, 0, -.16, dk(b, 1.35), dk(b, .55)).blob([(-.62, .02), (-.56, .15), (-.40, .165), (.95, .115), (1.02, .145), (1.10, .14), (1.10, -.14), (1.02, -.145), (.95, -.115), (-.40, -.165), (-.56, -.15)], .5); p.col(dk(b, .55)); [p.line([(x, -h), (x, h)], .035, 0) for x, h in ((-.38, .16), (-.05, .15), (.42, .135), (.96, .125))]; p.ell(-.68, 0, .065); p.col((30, 22, 18)).ell(1.10, 0, .035, .10); c.restore(); wheel(p, 0, .42, .42, -rec * 2, dk(WOOD, 1.1)); c.restore()


def matchlock(p, k, lift=0.):
    """a man on one knee behind the shield with a long matchlock"""
    c = p.c; q = k["cloth"]; p.col(dk(q, .7)).limb(.0, .36, .22, .30, .07, .055).limb(.22, .30, .20, .03, .05, .04).limb(-.02, .36, -.22, .08, .07, .05).limb(-.22, .08, -.42, .05, .045, .035); p.grad(-.12, .5, .13, .55, dk(q, .75), dk(q, 1.1)).blob([(-.05, .78), (-.12, .70), (-.11, .34), (.13, .34), (.11, .70), (.05, .78)], .9); p.col(LEATHER).line([(-.10, .42), (.11, .42)], .03)
    p.col(WOOD).line([(-.02, .66), (.30, .705 + lift), (1.0, .78 + lift * 2)], .035, 0); p.col((90, 92, 100)).line([(.20, .715 + lift), (1.12, .80 + lift * 2)], .02, 0); p.col(dk(q, 1.0)).limb(.03, .70, .20, .60, .045, .036).limb(.20, .60, .42, .70 + lift, .034, .026); p.col(SKIN).ell(.43, .715 + lift, .03); head(p, .035, .86, k)


def shieldwall(p, c=(150, 110, 70)): p.grad(-.2, 0, .2, 0, dk(c, .85), dk(c, 1.15)).poly([(-.20, 0), (-.20, .74), (-.12, .82), (.12, .82), (.20, .74), (.20, 0)]); p.col(dk(c, .6)); [p.line([(x, .02), (x, .78)], .014, 0) for x in (-.10, 0, .10)]; p.line([(-.20, .22), (.20, .22)], .035, 0).line([(-.20, .58), (.20, .58)], .035, 0); p.line([(.0, .5), (-.42, .0)], .035, 0)


def bow_man(p, q, k):
    """archer: q 0..1 = draw and shoot"""
    pull = soft(q, .05, .55) * (q < .62); man(p, 0, dict(k, weapon="none", shield=None), 0); c = p.c; a = .38; c.save(); c.translate(.05, .80); c.rotate(a); x = .40; p.col(dk(k["cloth"], 1.05)).limb(0, 0, x, .0, .045, .03); p.col((70, 44, 28)).line([(x - .10, .46), (x + .05, .22), (x + .07, 0), (x + .05, -.22), (x - .10, -.46)], .026); s = x - .10 - pull * .30; p.col((90, 80, 70)).line([(x - .10, .46), (s, 0), (x - .10, -.46)], .008, 0)
    if q < .62: p.col((60, 44, 30)).line([(s, 0), (s + .58, 0)], .012, 0)
    p.col(dk(k["cloth"], .95)).limb(0, 0, s * .5, -.10, .042, .034).limb(s * .5, -.10, s, 0, .032, .025); p.col(SKIN).ell(s, 0, .028).ell(x + .03, 0, .028); c.restore()


def ink_over(draw):
    """lines written directly with the pen, after the ink filter"""
    def f(im, t): q = full(lambda p: draw(p, t)).astype(np.float32); a = q[..., 3:] / 255; return np.clip(im * (1 - a) + q[..., :3], 0, 255).astype(np.uint8)
    return f


def arrow(p, x, y, a, L=46): dx, dy = cos(a), sin(a); p.line([(x, y), (x + dx * L, y + dy * L)], 3.2, 0); p.poly([(x + dx * (L + 13), y + dy * (L + 13)), (x + dx * L - dy * 5, y + dy * L + dx * 5), (x + dx * L + dy * 5, y + dy * L - dx * 5)]); p.line([(x, y), (x - dx * 9 - dy * 7, y - dy * 9 + dx * 7)], 2.4, 0).line([(x, y), (x - dx * 9 + dy * 7, y - dy * 9 - dx * 7)], 2.4, 0)


# ================================================================== PANIPAT
KM = [dict(cloth=(60, 88, 128), hat="turban", hatc=(236, 226, 200)), dict(cloth=(150, 58, 46), hat="helm"), dict(cloth=(96, 108, 78), hat="turban", hatc=(214, 180, 120)), dict(cloth=(186, 146, 84), hat="helm")]


@hand()
def carts_guns(t):
    def b(p): p.col((222, 214, 198)).poly([(0, 470), (W, 455), (W, 540), (0, 540)]); hills(p, 468, 34, 41, (214, 200, 172)); ground(p, 520, SAND, 8, 42)
    im = base(b) if "cg" not in _B2 else _B2["cg"].copy(); _B2.setdefault("cg", im.copy()); L = Layer(); rows(L, t, crowd("muslim", 74, 6, 1, walk=.0, phases=1), 566, 40, -60, W + 60, 0, 0, 5); rows(L, t, crowd("muslim", 104, 6, 1, "rider", gait="stand"), 622, 17, -80, W + 80, 0, .2, 6); im = L.over(im, (1.06, 1.02, .98), (226, 212, 184), .30); dx = -t * 9
    L = Layer(); X = [i * 470 - 150 + dx for i in range(5)]
    for i, x in enumerate(X): stand(L, lambda p, i=i: cart(p, i), x + 130, 905, 178, ("cart", i), box=(-1.3, -.1, 1.5, 1.4))
    im = L.over(im); im = on(im, full(lambda p: [p.col((112, 80, 48)).line([(x + 290, 806), (x + 350, 842 + 3 * sin(t + i)), (x + 440, 812)], 9) for i, x in enumerate(X)])); L = Layer()
    for i, x in enumerate(X):
        g = i % 2 == 1; sh = (t * .30 + i * .37) % 1; X2 = x + 372
        if g: r = max(0., 1 - abs(sh - .5) * 14); stand(L, lambda p, r=round(r, 1): gun(p, .05, r * .16), X2, 1000, 170, ("gun", round(r, 1)), box=(-1.5, -.1, 1.4, 1.2)); stand(L, lambda p: man(p, 0, dict(KM[2], weapon="none", shield=None), 0, "point"), X2 - 250, 1010, 235, "gnr")
        else: stand(L, lambda p, i=i: matchlock(p, dict(KM[i % 4], beard=1)), X2 - 84, 985, 230, ("ml", i % 4)); stand(L, shieldwall, X2 + 60, 992, 205, "sw", box=(-.6, -.05, .4, .9))
    im = L.over(im)
    for i, x in enumerate(X):
        sh = (t * .30 + i * .37) % 1; X2 = x + 372; q = sh - .5
        if q > 0:
            y, xx = (890, X2 + 230) if i % 2 else (800, X2 + 190); s = 1.5 if i % 2 else .62
            if q < .04: im = on(im, full(lambda p: p.col((250, 190, 70)).poly([(xx - 14, y - 9), (xx + 120 * s, y - 40 * s), (xx + 80 * s, y), (xx + 130 * s, y + 34 * s), (xx - 14, y + 9)])))
            im = puff(im, xx + (70 + 260 * q) * s, y - 130 * q * s, (46 + 150 * q) * s, 1 - q * 1.9, i)
    return im


_B2 = {}


def plan_text(im, t):
    """names on the battle plan (Urdu in Nastaleeq, written after the ink)"""
    from PIL import Image, ImageDraw
    import v2
    k = ("pt", t > 1.0, t > 5.2)
    if k not in _B2:
        o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o); red, blue, ink = (140, 34, 28, 255), (34, 60, 112, 255), (40, 28, 24, 255)
        def w(ur, en, x, y, c, s=84): v2.draw_c(d, ur, v2.urdu(s), x, y, c, True, stroke=0); v2.draw_c(d, en, v2.latin(int(s * .42)), x, y + s * 1.95, c, False, stroke=0)
        w("پانی پت", "PANIPAT", 1690, 800, ink, 80); w("کھائی", "DITCH", 200, 800, ink, 74); w("بابر", "BABUR", 640, 842, blue, 82)
        if k[1]: w("ابراہیم لودھی", "IBRAHIM LODI", 960, -8, red, 78)
        if k[2]: w("تلغمہ", "TULUGHMA", 314, 380, blue, 74); w("تلغمہ", "TULUGHMA", 1606, 380, blue, 74)
        _B2[k] = np.asarray(o)[..., [2, 1, 0, 3]].astype(np.float32)
    q = _B2[k]; a = q[..., 3:] / 255; return np.clip(im * (1 - a) + q[..., :3] * a, 0, 255).astype(np.uint8)


@hand(post=plan_text)
def battle_plan(t):
    BL, RD = (74, 106, 160), (176, 66, 54); adv, sq = soft(t, .6, 3.8), soft(t, 2.6, 4.6); fl = soft(t, 4.6, 8.4); r = A(9); D = [(r.uniform(-1, 1), r.uniform(0, 1), r.uniform(-1, 1)) for _i in range(230)]
    def path(s, q):                                              # the way of the flanking riders: out, up and round behind the enemy
        P = [(300, 700), (170, 560), (150, 400), (240, 230), (420, 150), (640, 150)]; u = q * (len(P) - 1); i = min(int(u), len(P) - 2); f = u - i; x = P[i][0] + (P[i + 1][0] - P[i][0]) * f; y = P[i][1] + (P[i + 1][1] - P[i][1]) * f; return (x if s else W - x), y
    def d(p):
        p.col((206, 190, 156)); [p.line([(x, y), (x + 20, y - 3)], 2, 0) for x, y in zip(r.uniform(40, 1880, 60), r.uniform(120, 1040, 60))]
        for i, (x, y) in enumerate(((1560, 640), (1640, 600), (1730, 625), (1810, 590), (1600, 700), (1700, 690), (1790, 680), (1860, 640))): c = [(206, 164, 116), (190, 140, 100), (214, 184, 140)][i % 3]; p.col(c).poly([(x - 32, y + 26), (x - 32, y - 16), (x + 32, y - 16), (x + 32, y + 26)]); p.col((150, 72, 54)).poly([(x - 40, y - 14), (x, y - 44), (x + 40, y - 14)]); p.col((70, 50, 40)).poly([(x - 8, y + 26), (x - 8, y + 4), (x + 8, y + 4), (x + 8, y + 26)])
        p.col((120, 92, 60)).line([(90, 640), (200, 690), (320, 640), (380, 700)], 26); p.col((92, 104, 62)); [(p.line([(x, y), (x + 14 * cos(a), y - 30)], 4, 0), p.line([(x + 5, y - 12), (x + 22, y - 26)], 3, 0), p.line([(x + 4, y - 16), (x - 14, y - 28)], 3, 0)) for x, y, a in zip(np.linspace(90, 370, 11), 640 + 26 * np.sin(np.linspace(0, 6, 11)), r.uniform(0, 3, 11))]
        for i in range(13): x = 470 + i * 82; p.col((156, 112, 68)).poly([(x - 28, 716), (x - 28, 690), (x + 28, 690), (x + 28, 716)]); wheel(p, x - 15, 722, 12, 0); wheel(p, x + 15, 722, 12, 0); p.col((112, 80, 48)).line([(x + 28, 704), (x + 54, 706)], 4, 0)
        def block(x, y, w, h, c, n=5):
            p.col(dk(c, .72)).poly([(x - w / 2 - 4, y - h / 2 - 4), (x + w / 2 + 4, y - h / 2 - 4), (x + w / 2 + 4, y + h / 2 + 4), (x - w / 2 - 4, y + h / 2 + 4)]); p.col(c).poly([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)]); p.col(dk(c, .55)); [p.line([(x - w / 2 + (j + .5) * w / n, y - h * .28), (x - w / 2 + (j + .5) * w / n, y + h * .28)], 3, 0) for j in range(n)]
        for x, w in ((700, 190), (960, 220), (1220, 190)): block(x, 806, w, 60, BL, 8)
        block(960, 884, 300, 44, dk(BL, .85), 11); block(470, 790, 130, 52, BL, 6); block(1450, 790, 130, 52, BL, 6)
        for u, v, z in D:                                       # Ibrahim's army: many men, pressed into a narrow space
            wd = 600 - 290 * sq * v; x = 960 + u * wd + 4 * sin(t * 2 + z * 9); y = 196 + v * 190 + adv * .86 * (190 + 110 * v) + 6 * sin(t * 3 + z * 5); y = min(y, 650 + z * 8); p.col(RD if z < .55 else (120, 112, 108)); (p.poly([(x - 11, y - 11), (x + 11, y - 11), (x + 11, y + 11), (x - 11, y + 11)]) if z < .55 else p.ell(x, y, 15, 11))
        if adv < 1: p.col(RD).poly([(925, 470 + 90 * adv), (995, 470 + 90 * adv), (995, 540 + 90 * adv), (1040, 540 + 90 * adv), (960, 610 + 90 * adv), (880, 540 + 90 * adv), (925, 540 + 90 * adv)])
        if fl > 0:
            for s in (0, 1):
                P = [path(s, fl * j / 24) for j in range(25)]; p.col(dk(BL, .9)).line(P, 15); x, y = P[-1]; x0, y0 = P[-3]; a = math.atan2(y - y0, x - x0); p.poly([(x + 44 * cos(a), y + 44 * sin(a)), (x + 27 * cos(a + 2.1), y + 27 * sin(a + 2.1)), (x + 27 * cos(a - 2.1), y + 27 * sin(a - 2.1))]); X, Y = path(s, max(0, fl - .10)); block(X, Y, 84, 42, dk(BL, 1.1), 4)
        else: block(300, 700, 84, 42, dk(BL, 1.1), 4); block(W - 300, 700, 84, 42, dk(BL, 1.1), 4)
    im = base(d, (240, 230, 206))
    if t > 3.2:
        for i, x in enumerate((640, 860, 1060, 1290)): q = (t * .55 + i * .31) % 1; im = puff(im, x, 672 - 34 * q, 18 + 34 * q, 1 - q * 1.2, 30 + i)
    return im


@hand()
def cannon_fire(t):
    def b(p): hills(p, 520, 46, 51, (216, 202, 176)); ground(p, 600, SAND, 9, 52)
    if "cf" not in _B2: _B2["cf"] = base(b)
    im = _B2["cf"].copy(); L = Layer(); rows(L, t, crowd("india", 92, 6, 1), 640, 12, 1180, W + 200, 16, 1.0, 5, True); im = L.over(im, (1.05, 1., .96), (226, 212, 184), .34); q = (t % 3.4) / 3.4; f = q - .30; rec = max(0., 1 - abs(f - .02) * 16) if f > -.02 else 0; L = Layer()
    stand(L, lambda p: cart(p, 1), 140, 930, 300, "bigcart", box=(-1.3, -.1, 1.5, 1.4)); live(L, lambda p, s: man(p, .02 * sin(s * TAU), dict(KM[0], weapon="none", shield=None), 0, "point"), 470, 985, 470, "gn1", t, 6, 3.4); stand(L, lambda p, r=round(rec, 1): gun(p, .10, r * .18), 960, 985, 400, ("biggun", round(rec, 1)), box=(-1.6, -.1, 1.5, 1.3)); stand(L, lambda p: man(p, 0, dict(KM[1], weapon="none", shield=None, armour=True), 0, "raise"), 620, 1030, 480, "gn2"); im = L.over(im)
    im = on(im, full(lambda p: (p.col((92, 64, 40)).line([(618, 588), (850, 652)], 9, 0), p.col((240, 120, 40)).ell(852, 652, 10 + 3 * sin(t * 20)))))
    if f > 0:
        x, y = 1440, 700
        if f < .05: im = on(im, full(lambda p: (p.col((248, 170, 60)).poly([(x - 20, y - 34), (x + 210, y - 120), (x + 150, y - 34), (x + 330, y - 20), (x + 160, y + 20), (x + 220, y + 96), (x - 20, y + 34)]), p.col((255, 232, 150)).poly([(x - 10, y - 18), (x + 130, y - 40), (x + 200, y - 8), (x + 110, y + 26), (x - 10, y + 18)]))))
        for j in range(5): im = puff(im, x + 40 + j * 110 * min(1, f * 6) + 90 * f, y - 150 * f - 14 * j, 70 + 150 * min(1, f * 3) - 12 * j, 1 - f * 1.35, 60 + j)
    return im


def _fly(p, t):
    r = A(17); p.col((44, 32, 28))
    for _i in range(70): x0, ph, x1, hh = r.uniform(-60, 620), r.uniform(0, 1), r.uniform(1050, 1880), r.uniform(330, 520); q = (t * .42 + ph) % 1; x = x0 + (x1 - x0) * q; y = 640 - 4 * hh * q * (1 - q) + 120 * q; arrow(p, x, y, math.atan2(-4 * hh * (1 - 2 * q) + 120, x1 - x0), 50)


@hand(post=ink_over(_fly))
def arrow_storm(t):
    def b(p): hills(p, 560, 60, 61, (218, 204, 178)); ground(p, 650, SAND, 9, 62)
    if "as" not in _B2: _B2["as"] = base(b)
    im = _B2["as"].copy(); L = Layer(); rows(L, t, crowd("muslim", 88, 6, 1, walk=0., phases=1), 690, 11, -40, 720, 0, 0, 9); rows(L, t, crowd("india", 96, 6, 2), 700, 14, 1000, W + 80, 9, 1., 12, True); im = L.over(im, (1.04, 1., .96), (226, 212, 184), .30)
    L = Layer()
    for i in range(4): live(L, lambda p, q, i=i: bow_man(p, (q + i * .23) % 1, KM[i]), 130 + i * 205, 1010 + (i % 2) * 22, 360, ("bm", i), t, 20, 2.4)
    for i in range(3): live(L, lambda p, q, i=i: man(p, q, dict([dict(cloth=(190, 130, 60), hat="turban", hatc=(190, 70, 50)), dict(cloth=(206, 178, 130), hat="turban", hatc=(226, 216, 196)), dict(cloth=(160, 70, 40), hat="turban", hatc=(214, 180, 110))][i], weapon="sword", shield="round", shieldc=(90, 70, 56)), .8, "raise"), 1330 + i * 215 - t * 10, 1020, 350, ("sm", i), t, 12, 1.1, True)
    return L.over(im)


@hand(night=True)
def night_raid(t):
    def b(p): p.grad(0, 0, 0, 620, (120, 132, 168), (196, 200, 214)).poly([(0, 0), (W, 0), (W, 700), (0, 700)]); p.col((250, 246, 226)).ell(1500, 190, 62); hills(p, 560, 70, 71, (150, 156, 178)); ground(p, 640, (168, 168, 178), 10, 72)
    if "nr" not in _B2: _B2["nr"] = base(b)
    im = _B2["nr"].copy(); L = Layer(); [stand(L, lambda p, i=i: tent(p, [(196, 172, 128), (176, 150, 116)][i % 2]), 1180 + i * 112, 668 + (i * 37) % 22, 62, ("nt", i % 2), box=(-.7, -.05, .7, 1.)) for i in range(7)]; im = L.over(im, (.72, .74, .86), (150, 156, 178), .25); [fire(im, t + i, 1230 + i * 230, 690, 34, 52, i, 1., .5) for i in range(3)]
    for k, (y, px, n, sp) in enumerate(((740, 118, 9, 46), (860, 190, 6, 80))): L = Layer(); rows(L, t, crowd("muslim", px, 6, 1, "rider"), y, n, -260, W + 260, sp, 1.6, 71 + k); im = L.over(im, (.50, .52, .64), (150, 156, 178), .16 - .08 * k)
    L = Layer(); c = crowd("muslim", 330, 6, 1, "rider", 16); [L.put(c.get(i * 2, (t * 1.8 + i * .4) % 1), (i * 820 + 130 * t) % 2700 - 380, 1040 + (i % 2) * 26) for i in range(3)]; return L.over(im, (.34, .35, .46))


# ================================================================== AGRA, KABUL
@hand()
def poison_plate(t):
    def b(p):
        p.col((214, 178, 128)).poly([(0, 430), (W, 430), (W, H), (0, H)]); p.col((150, 108, 70)); [p.line([(0, y), (W, y + 4)], 4, 0) for y in (430, 600, 800, 1010)]; r = A(3); p.col((176, 134, 90)); [p.line([(x, y), (x + 120, y + 5)], 2.4) for x, y in zip(r.uniform(0, 1800, 46), r.uniform(450, 1060, 46))]
        for i in range(3): x = 330 + i * 640; arch(_Flip(p, 430), x, 0, 380, 400, (170, 140, 104)); arch(_Flip(p, 430), x, 0, 340, 376, (226, 212, 184))
        p.col((186, 150, 110)).ell(975, 850, 590, 190); p.col((70, 100, 150)).ell(960, 820, 560, 178); p.col((244, 240, 228)).ell(960, 812, 536, 164); p.col((70, 100, 150)); [p.ell(960 + 480 * cos(a), 812 + 142 * sin(a), 15, 8) for a in np.arange(0, TAU, TAU / 26)]; p.col((232, 228, 214)).ell(960, 812, 400, 118)
        p.grad(700, 740, 1200, 900, (238, 206, 150), (206, 158, 98)).blob([(620, 800), (720, 728), (930, 706), (1160, 730), (1290, 800), (1190, 872), (960, 900), (720, 876)]); p.col((170, 112, 64)); [p.ell(x, y, 17, 8) for x, y in ((760, 790), (880, 752), (1020, 770), (1150, 800), (900, 850), (1050, 860), (800, 840))]
        for x, y, s in ((1060, 742, 1.), (1160, 775, .8), (1110, 700, .7), (1010, 712, .75)): p.grad(x - 60, y - 40, x + 60, y + 40, (176, 96, 60), (110, 54, 38)).blob([(x - 78 * s, y + 6), (x - 50 * s, y - 44 * s), (x + 20 * s, y - 52 * s), (x + 74 * s, y - 10 * s), (x + 50 * s, y + 38 * s), (x - 40 * s, y + 40 * s)])
        for s in (-1, 1): p.grad(0, 600, 0, 800, (206, 164, 84), (146, 104, 48)).blob([(960 + s * 770 - 100, 760), (960 + s * 770 - 84, 690), (960 + s * 770 - 40, 640), (960 + s * 770 - 34, 570), (960 + s * 770 + 34, 570), (960 + s * 770 + 40, 640), (960 + s * 770 + 84, 690), (960 + s * 770 + 100, 760), (960 + s * 770 + 60, 800), (960 + s * 770 - 60, 800)])
    if "pp" not in _B2: _B2["pp"] = base(b, (236, 224, 200))
    im = _B2["pp"].copy(); tilt = soft(t, .8, 2.2); pour = max(0., min(1., (t - 1.8) * 2)) * (1 - soft(t, 8.2, 9.2)); r = A(5)
    def d(p):
        c = p.c; c.save(); c.translate(760, 430 - 6 * sin(t * 1.3)); c.rotate(-.1 + .75 * tilt); q = (238, 230, 206); p.col((128, 60, 52)).poly([(-420, -120), (-150, -78), (-150, 52), (-420, 60)]); p.col((206, 170, 96)).line([(-152, -80), (-152, 54)], 16, 0); p.col(dk(SKIN, 1.25)).blob([(-160, -50), (-70, -66), (0, -52), (34, -26), (20, 4), (-40, 26), (-160, 30)]).limb(-20, -30, 74, -14, 22, 15).limb(-30, 4, 66, 16, 20, 14); p.col(q).poly([(10, -56), (150, -20), (168, 16), (30, 34)]); p.col(dk(q, .8)).line([(10, -56), (92, -10), (30, 34)], 4, 0).line([(92, -10), (168, 16)], 4, 0); c.restore()
        if pour > 0:
            p.col((92, 120, 84))
            for i in range(70): u = (t * .9 + r.random()) % 1; x = 868 + (r.random() - .5) * (16 + 70 * u) + 26 * u; y = 560 + 230 * u; p.ell(x, y, r.uniform(2.6, 5.4))
            p.ell(905, 800, 60 * pour * min(1, (t - 1.8) / 4), 13 * pour)
    im = on(im, full(d)); im = on(im, full(lambda p: (p.grad(0, 250, 0, 420, (206, 164, 84), (140, 100, 46)).blob([(1520, 520), (1450, 470), (1440, 410), (1560, 384), (1690, 404), (1800, 366), (1790, 420), (1700, 470), (1640, 520)]), p.col((255, 214, 110)).blob([(1782, 366), (1768, 330), (1786 + 5 * sin(t * 9), 276 + 8 * sin(t * 13)), (1804, 332), (1796, 366)])))); return im


def dog(p, q):
    """a sick dog lying on the floor (y up), belly swollen"""
    s = .02 * sin(q * TAU); f = (196, 150, 100); p.col(dk(f, .7)).limb(-.62, .16, -.98, .08, .07, .04).limb(-.98, .08, -1.12, .05, .04, .03); p.col(dk(f, .8)).line([(-.86, .26), (-1.16, .16), (-1.30, .05), (-1.20, .02)], .05); p.grad(0, .6, 0, 0, dk(f, 1.15), dk(f, .75)).blob([(-.95, .12), (-.92, .34), (-.62, .48), (-.20, .60 + s * 1.6), (.20, .56 + s), (.52, .46), (.62, .24), (.50, .05), (-.1, .0), (-.75, .02)]); p.col(dk(f, 1.2)).blob([(-.55, .10), (-.30, .34 + s), (.05, .36 + s), (.28, .16), (.0, .04)])
    p.col(dk(f, .85)).limb(.42, .14, .80, .05, .075, .045).limb(.80, .05, 1.04, .045, .042, .05).limb(.30, .10, .62, .03, .06, .04); p.grad(.6, .4, 1.1, .1, dk(f, 1.1), dk(f, .8)).blob([(.52, .40), (.66, .47), (.84, .44), (.96, .32), (1.16, .22), (1.20, .13), (1.10, .09), (.86, .11), (.66, .14), (.52, .24)]); p.col(dk(f, .5)).blob([(.60, .44), (.54, .34), (.55, .16), (.66, .14), (.72, .28), (.72, .42)]); p.col((30, 22, 20)).ell(1.17, .185, .035, .028).line([(.86, .315), (.93, .30), (.985, .315)], .014); p.line([(1.16, .12), (1.0, .125), (.90, .16)], .010)


@hand()
def sick_dog(t):
    im = view(hall("sdh", (206, 188, 160), (226, 226, 214), 5), 40 + t * 2); L = Layer(); [stand(L, lambda p, i=i: man(p, 0, dict(KM[i], shield=None if i else "round"), 0), x, 1000, 520, ("sdm", i), f) for i, (x, f) in enumerate(((260, 0), (1590, 1), (1800, 1)))]; im = L.over(im, (1.05, 1., .96), (214, 200, 176), .18); L = Layer(); live(L, dog, 930, 1010, 330, "dog", t, 12, 2.6, box=(-1.5, -.1, 1.4, .8)); im = L.over(im)
    return on(im, full(lambda p: (p.col((120, 88, 60)).ell(1400, 1034, 108, 28), p.col((216, 206, 186)).ell(1400, 1020, 98, 22), p.col((170, 110, 70)).ell(1398, 1018, 62, 12))))


@hand()
def diamond(t):
    im = view(hall("dih", (214, 198, 170), (232, 230, 216), 5), 30 + t * 2); cx, cy = 960, 520; R = 300
    def cush(p): p.grad(0, 700, 0, 1000, (190, 58, 50), (110, 28, 28)).blob([(420, 800), (520, 730), (960, 706), (1400, 730), (1500, 800), (1470, 960), (960, 1010), (450, 960)], .8); p.col((214, 172, 88)).line([(430, 806), (540, 752), (960, 732), (1380, 752), (1490, 806)], 16); [p.ell(x, y, 26) for x, y in ((424, 806), (1496, 806), (462, 958), (1458, 958))]; p.col((214, 172, 88)); [p.line([(x, 985), (x + 5 * sin(i), 1022)], 5) for i, x in enumerate(np.linspace(520, 1400, 40))]
    im = on(im, full(cush)); a0 = t * .22
    def gem(p):
        n = 8; top = [(cx + R * .56 * cos(a0 + i * TAU / n), cy - 150 + R * .12 * sin(a0 + i * TAU / n)) for i in range(n)]; gir = [(cx + R * cos(a0 + (i + .5) * TAU / n), cy - 40 + R * .20 * sin(a0 + (i + .5) * TAU / n)) for i in range(n)]; tip = (cx, cy + 250)
        def shade(i, k): v = .5 + .5 * cos(a0 + i * TAU / n * 1.0 + k); return tuple(int(q + (255 - q) * v * .9) for q in (120, 160, 196))
        F = []
        for i in range(n):
            j = (i + 1) % n; F.append((gir[i][1] + gir[j][1], [gir[i], gir[j], tip], shade(i, .6))); F.append((gir[i][1] + top[i][1] + 60, [top[i], gir[i], gir[i - 1]], shade(i, 2.2))); F.append((gir[i][1] + top[j][1] + 60, [top[i], top[j], gir[i]], shade(i, 1.1)))
        for _y, pts, col in sorted(F, key=lambda q: q[0]): p.col(col).poly(pts); p.col((60, 84, 116)).line(pts + [pts[0]], 4, 0)
        p.col((236, 246, 250)).poly(top); p.col((60, 84, 116)).line(top + [top[0]], 4, 0)
    im = on(im, full(gem))
    def glint(p):
        for i in range(6):
            q = (t * .5 + i * .17) % 1; s = 90 * max(0., sin(q * pi)) ** 5; x, y = [(760, 420), (1130, 380), (960, 330), (840, 560), (1080, 560), (980, 460)][i]
            if s > 5: p.col((255, 250, 214)); [p.poly([(x - dx * s, y - dy * s), (x + dy * s * .1, y + dx * s * .1), (x + dx * s, y + dy * s), (x - dy * s * .1, y - dx * s * .1)]) for dx, dy in ((1, 0), (0, 1))]
    return on(im, full(glint))


@hand()
def dungeon(t):
    def b(p):
        r = A(21); p.col((196, 184, 164)).poly([(0, 0), (W, 0), (W, 860), (0, 860)])
        for j in range(11):
            y = j * 80
            for i in range(-1, 13): x = i * 165 + (82 if j % 2 else 0); p.col(dk((192, 178, 156), r.uniform(.86, 1.10))).poly([(x + 5, y + 5), (x + 160, y + 5), (x + 160, y + 75), (x + 5, y + 75)])
        p.col((150, 138, 120)).poly([(0, 860), (W, 860), (W, H), (0, H)]); p.col((246, 240, 214)).poly([(820, 330), (820, 150), (960, 70), (1100, 150), (1100, 330)]); p.col((70, 62, 58)).line([(820, 330), (820, 150), (960, 70), (1100, 150), (1100, 330), (820, 330)], 20, 0); [p.line([(x, 330), (x, 100)], 13, 0) for x in (875, 930, 990, 1045)]; p.line([(820, 220), (1100, 220)], 12, 0)
        p.col((110, 78, 50)).poly([(1540, 860), (1540, 400), (1660, 300), (1780, 400), (1780, 860)]); p.col((60, 42, 30)).line([(1540, 860), (1540, 400), (1660, 300), (1780, 400), (1780, 860)], 18, 0); [p.line([(x, 860), (x, 380)], 6, 0) for x in (1600, 1660, 1720)]; p.col((60, 56, 56)).line([(1540, 520), (1780, 520)], 16, 0).line([(1540, 720), (1780, 720)], 16, 0)
    if "du" not in _B2: _B2["du"] = base(b)
    im = _B2["du"].copy()
    def ch(p):
        for i, (x, n) in enumerate(((300, 8), (470, 10), (640, 7), (1260, 9), (1400, 7))):
            a = .05 * sin(t * 1.2 + i); p.col((70, 66, 68)).ell(x, 96, 20)
            for j in range(n): X, Y = x + sin(a * (j + 1) * .5) * j * 34, 120 + j * 36; p.c.save(); p.c.translate(X, Y); p.c.rotate(0 if j % 2 else 1.3); p.c.scale(9 if j % 2 else 20, 20 if j % 2 else 9); p.c.arc(0, 0, 1, 0, TAU); p.c.restore(); p.c.set_line_width(7); p.c.stroke()
            X, Y = x + sin(a * n * .5) * n * 34, 128 + n * 36; p.c.save(); p.c.translate(X, Y); p.c.arc(0, 0, 30, 0, TAU); p.c.restore(); p.c.set_line_width(11); p.c.stroke()
    im = on(im, full(ch)); L = Layer(); live(L, lambda p, q: man(p, 0, dict(cloth=(176, 60, 48), hat="turban", hatc=(240, 214, 140), weapon="none", shield=None, cloak=(120, 40, 36)), 0, "point"), 760, 1010, 430, "dg1", t, 2, 4); live(L, lambda p, q: man(p, .02 * sin(q * TAU), dict(cloth=(96, 118, 88), hat="turban", weapon="none", shield=None), 0), 1090, 1016, 410, "dg2", t, 6, 3, True); stand(L, lambda p: man(p, 0, dict(KM[1], armour=True), 0), 470, 1012, 420, "dg3"); im = L.over(im)
    return on(im, full(lambda p: (p.col((92, 64, 40)).line([(1470, 560), (1470, 700)], 20, 0), p.col((255, 190, 80)).blob([(1446, 560), (1440, 510), (1470 + 8 * sin(t * 9), 430 + 12 * sin(t * 12)), (1500, 512), (1494, 560)]))))


@hand()
def boy_king(t):
    im = view(hall("bkh", (214, 196, 166), (228, 232, 224), 5, banner=(168, 60, 50)), 40 + t * 3); im = on(im, full(lambda p: (p.col((172, 60, 50)).poly([(620, 968), (1300, 968), (1240, 880), (680, 880)]), p.col((214, 172, 88)).line([(620, 968), (1300, 968)], 12, 0)))); L = Layer(); live(L, lambda p, q: seated(p, dict(cloth=(64, 98, 146), hat="turban", hatc=(240, 232, 210), beard=0), q), 960, 884, 330, "boy", t, 8, 4.)
    for i, (x, f) in enumerate(((330, 0), (520, 0), (1430, 1), (1620, 1))): live(L, lambda p, q, i=i: man(p, 0, dict(cloth=[(150, 58, 46), (96, 108, 78), (186, 146, 84), (110, 80, 116)][i], hat="turban", hatc=[(230, 214, 176), (206, 170, 110)][i % 2], weapon="sword" if i % 2 else "none", shield=None, cloak=dk((150, 120, 80), .9) if i % 2 else None), .06 * sin(q * TAU)), x, 1010, 460, ("bk", i), t, 6, 4., f)
    return L.over(im)


@hand()
def snow_pass(t):
    def b(p):
        r = A(31)
        for y, a, sd, c in ((400, 330, 81, (214, 220, 230)), (590, 230, 85, (226, 230, 236)), (716, 80, 87, (238, 240, 242))):
            hills(p, y, a, sd, c); ys = ridge(W, y, a, sd, 5); p.col((96, 106, 132))
            for x in range(20, W - 20, 17):                      # rock lines run down the slopes, the way old engravings show snow mountains
                up = ys[min(W - 1, x + 14)] - ys[max(0, x - 14)]; L_ = r.uniform(.12, .62) * a * (.35 if up > 0 else .8); k = 34 if up > 0 else -34; p.line([(x, ys[x] + 5), (x + k * .5, ys[x] + L_ * .5), (x + k * .8 + r.uniform(-8, 8), ys[x] + L_)], r.uniform(2.4, 5.5))
        p.col((250, 250, 250)); hills(p, 800, 40, 88, (246, 246, 244))
    if "sn" not in _B2: _B2["sn"] = base(b, (226, 230, 234))
    im = _B2["sn"].copy(); L = Layer(); rows(L, t, crowd("muslim", 120, 6, 1, "rider", gait="walk"), 770, 7, -160, W + 160, 13, .5, 81); im = L.over(im, (1., 1., 1.), (226, 230, 234), .35); L = Layer(); K = dict(cloth=(76, 96, 130), hat="turban", weapon="none", shield=None, cloak=(150, 58, 46)); live(L, lambda p, q: rider(p, q, K, (150, 126, 100), "walk"), 620 + t * 14, 985, 330, "sp1", t, 16, 1.7)
    for i in range(4): live(L, lambda p, q, i=i: man(p, (q + i * .3) % 1, dict(KM[i], cloak=dk((140, 110, 80), .9), weapon="spear" if i % 2 else "none", shield=None), .8), (1120 + i * 190 if i < 3 else 210) + t * 14, 1000 + (i % 2) * 16, 300, ("sp", i), t, 16, 1.5)
    im = L.over(im); r = A(33); return on(im, full(lambda p: [p.col((252, 252, 252)).ell((x + 40 * sin(t * .8 + i) - t * 70) % W, (y + t * v) % H, s) for i, (x, y, v, s) in enumerate(zip(r.uniform(0, W, 170), r.uniform(0, H, 170), r.uniform(70, 170, 170), r.uniform(3, 8, 170)))]))


@hand()
def babur_garden(t):
    def b(p):
        hills(p, 400, 70, 91, (212, 214, 196)); p.col((190, 200, 144)).poly([(0, 470), (W, 470), (W, H), (0, H)]); p.col((222, 206, 168)).poly([(760, 470), (1160, 470), (1760, H), (160, H)]); p.col((140, 186, 206)).poly([(900, 470), (1020, 470), (1240, H), (680, H)]); p.col((236, 226, 204)).line([(900, 470), (680, H)], 16, 0).line([(1020, 470), (1240, H)], 16, 0)
        p.col((222, 206, 168)).poly([(0, 690), (W, 690), (W, 760), (0, 760)]); p.col((140, 186, 206)).poly([(0, 708), (W, 708), (W, 742), (0, 742)])
        w = (224, 196, 150); p.grad(700, 0, 1220, 0, dk(w, .85), dk(w, 1.08)).poly([(700, 480), (700, 300), (1220, 300), (1220, 480)]); [arch(_Flip(p, 480), x, 0, 92, 140, (120, 92, 66)) for x in (780, 900, 1020, 1140)]; p.col(dk(w, .8)).poly([(680, 300), (680, 282), (1240, 282), (1240, 300)]); p.col((96, 150, 150)).blob([(860, 284), (850, 230), (900, 176), (960, 140), (1020, 176), (1070, 230), (1060, 284)]); p.col((206, 164, 84)).line([(960, 142), (960, 100)], 7, 0)
        for s in (-1, 1):
            for j, (d, y, h) in enumerate(((330, 520, 150), (430, 600, 210), (560, 720, 300), (740, 900, 420))): x = 960 + s * d; p.col((110, 80, 54)).line([(x, y), (x, y - h * .2)], h * .05, 0); p.grad(x - h * .1, 0, x + h * .1, 0, (74, 104, 66), (116, 146, 88)).blob([(x - h * .10, y - h * .14), (x - h * .12, y - h * .5), (x, y - h * 1.05), (x + h * .12, y - h * .5), (x + h * .10, y - h * .14)])
            r = A(90 + s); [p.col([(196, 70, 60), (222, 160, 70), (170, 90, 140), (240, 236, 220)][int(q)]).ell(960 + s * (x + (y - 700) * .9), y, 9 + (y - 640) * .012) for x, y, q in zip(r.uniform(380, 820, 60), r.uniform(790, 1050, 60), r.integers(0, 4, 60))]
    if "bg" not in _B2: _B2["bg"] = base(b, (230, 234, 228))
    im = _B2["bg"].copy()
    def wat(p):
        p.col((96, 146, 176)); [p.line([(960 - (60 + (y - 470) * .34) * .75 + 26 * sin(t * 2 + y), y), (960 + (60 + (y - 470) * .34) * .55 + 20 * sin(t * 2.4 + y * 1.3), y + 3)], 3.4) for y in [470 + ((i * 47 + t * 40) % 600) for i in range(13)]]
        for j in range(26): a = -pi / 2 + (j - 12.5) * .055; q = (t * .8 + j * .137) % 1; x = 960 + cos(a) * 270 * q; y = 712 + sin(a) * 330 * q + 330 * q * q; p.col((226, 240, 246)).ell(x, y, 6.5)
    im = on(im, full(wat)); L = Layer(); live(L, lambda p, q: man(p, q, dict(cloth=(60, 88, 140), hat="turban", hatc=(240, 230, 206), weapon="none", shield=None, cloak=(168, 56, 46)), .7), 420 + t * 10, 990, 330, "bg1", t, 16, 1.7); live(L, lambda p, q: man(p, (q + .4) % 1, dict(cloth=(186, 146, 84), hat="turban", weapon="none", shield=None), .7), 260 + t * 10, 1010, 320, "bg2", t, 16, 1.7); im = L.over(im); birds(im, t, 160, 8, 4); return im


class _Flip:
    """lets y-up helpers (arch ...) draw on the y-down screen: y0 = the ground line"""
    def __init__(s, p, y0): s.p, s.y0 = p, y0; s.c = s
    def col(s, *a): s.p.col(*a); return s
    def move_to(s, x, y): s.p.c.move_to(x, s.y0 - y)
    def line_to(s, x, y): s.p.c.line_to(x, s.y0 - y)
    def arc_negative(s, x, y, r, a, b): s.p.c.arc(x, s.y0 - y, r, -a, -b)
    def close_path(s): s.p.c.close_path()
    def fill(s): s.p.c.fill()


@hand()
def lodi_tomb(t):
    def b(p):
        hills(p, 560, 40, 95, (206, 206, 176)); p.col((204, 202, 158)).poly([(0, 640), (W, 640), (W, H), (0, H)]); r = A(6)
        for x, y, s in ((210, 700, 1.3), (1690, 690, 1.45), (1480, 640, .8), (430, 650, .75)): p.col((112, 84, 58)).line([(x, y), (x + 10 * s, y - 130 * s), (x - 6 * s, y - 230 * s)], 30 * s); [p.col(dk((116, 138, 84), q)).ell(x + dx * s, y - (260 + dy) * s, z * s) for dx, dy, z, q in ((-80, 0, 86, .85), (70, 10, 92, .95), (0, 80, 104, 1.1), (-40, 40, 80, 1.), (60, 70, 76, 1.15))]
        c = (190, 122, 88)
        for k, (x0, x1, y0, y1) in enumerate(((430, 1490, 900, 790), (520, 1400, 790, 700))):
            p.grad(x0, 0, x1, 0, dk(c, .92), dk(c, 1.12)).poly([(x0, y0), (x0, y1), (x1, y1), (x1, y0)]); p.col(dk(c, .68)); [p.line([(x0, y), (x1, y)], 2.6, 0) for y in np.arange(y1 + 18, y0, 18)]; [p.line([(x + (9 if j % 2 else 0) * 2.2, y), (x + (9 if j % 2 else 0) * 2.2, y + 18)], 2.2, 0) for j, y in enumerate(np.arange(y1, y0 - 4, 18)) for x in np.arange(x0 + 8, x1 - 20, 44)]; p.col(dk(c, 1.2)).poly([(x0 - 14, y1), (x0 - 14, y1 - 16), (x1 + 14, y1 - 16), (x1 + 14, y1)])
        g = (206, 190, 160); p.grad(700, 0, 1220, 0, dk(g, .80), g).poly([(700, 684), (720, 612), (1200, 612), (1220, 684)]); p.grad(790, 0, 1132, 0, dk(g, .74), dk(g, 1.0)).poly([(790, 612), (806, 540), (1116, 540), (1132, 612)]); p.grad(816, 0, 1106, 0, dk(g, .80), dk(g, 1.04)).blob([(812, 542), (830, 490), (960, 462), (1092, 490), (1110, 542)]); p.col((92, 70, 52)).line([(700, 684), (720, 612), (1200, 612), (1220, 684)], 6, 0).line([(790, 612), (806, 540), (1116, 540), (1132, 612)], 6, 0); p.col(dk(c, .8)).poly([(880, 900), (880, 870), (900, 870), (900, 845), (920, 845), (920, 820), (1000, 820), (1000, 845), (1020, 845), (1020, 870), (1040, 870), (1040, 900)])
    if "lt" not in _B2: _B2["lt"] = base(b, (234, 230, 214))
    im = _B2["lt"].copy(); L = Layer(); live(L, lambda p, q: man(p, .01 * sin(q * TAU), dict(cloth=(232, 226, 210), hat="turban", hatc=(240, 236, 224), weapon="none", shield=None), 0), 560, 1010, 330, "lt1", t, 6, 4.); live(L, lambda p, q: man(p, .01 * sin(q * TAU), dict(cloth=(110, 124, 140), hat="bare", weapon="none", shield=None), 0), 1400, 1016, 330, "lt2", t, 6, 3.4, True); im = L.over(im); r = A(8)
    im = on(im, full(lambda p: [p.col((150, 120, 60)).blob([(x, y), (x + 9, y - 6), (x + 18, y), (x + 9, y + 6)]) for x, y in [((a + 60 * sin(t + i) - 40 * t) % W, (bb + t * v) % 900) for i, (a, bb, v) in enumerate(zip(r.uniform(0, W, 22), r.uniform(0, 900, 22), r.uniform(30, 70, 22)))]])); birds(im, t, 190, 9, 6); return im


# ------------------------------------------------------------------ film
def film(name):
    f, night, post = HD[name]
    if night: pen.NIGHT.add(name)
    k = pen.Inker(night=night, dark=night)
    for i in range(150):                                                             # 15 drawings a second, like real drawn animation (and small files)
        im = k(np.ascontiguousarray(f(i / 15)[:H, :W])); yield post(im, i / 15) if post else im


def make_hand(name): pen.write(name, film(name))


def cli(a):
    if a[0] == "list": print(*sorted(HD), sep="\n")
    elif a[0] == "sheet":
        L = []
        for n in a[2:] or sorted(HD):
            f, night, post = HD[n]
            for t in (3., 7.5):
                im = pen.Inker(night=night, dark=night)(np.ascontiguousarray(f(t)[:H, :W])); im = post(im, t) if post else im; im = cv2.resize(im, (640, 360), interpolation=cv2.INTER_AREA); cv2.putText(im, f"{n} {t}", (8, 24), 0, .7, (0, 0, 200), 2, cv2.LINE_AA); L.append(im)
        while len(L) % 4: L.append(np.zeros_like(L[0]))
        cv2.imwrite(a[1], np.vstack([np.hstack(L[i:i + 4]) for i in range(0, len(L), 4)]))
    else: [make_hand(n) for n in (sorted(HD) if a[0] == "all" else a[1:] if a[0] == "make" else a)]


if __name__ == "__main__":
    import hand, hand19, hand20, hand21, hand22, hand23                 # the scenes of the later videos (same tools, one file per video)
    hand.cli(sys.argv[1:])
