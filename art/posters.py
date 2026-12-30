"""Thumbnails (1280x720) and Shorts covers (1080x1920) for every video -> ..\\thumbnails\\tkNNN\\...jpg     python posters.py [tk016 ...]"""
import sys, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT / "factory"))
import scenes as S
from scenes import *
from engine import _glow
import v2
from PIL import Image, ImageDraw

PASH = dict(cloth=(206, 196, 168), hat="turban", hatc=(70, 66, 70), weapon="none", shield=None, cloak=(96, 72, 54)); PASH2 = dict(PASH, cloth=(120, 132, 118), hatc=(226, 218, 198), cloak=(70, 60, 56)); BAL = dict(cloth=(226, 220, 204), hat="turban", hatc=(240, 236, 224), weapon="none", shield=None, cloak=(120, 92, 66)); ELD = dict(PASH, cloth=(168, 150, 120), hatc=(232, 226, 210))
RED = dict(cloth=(158, 34, 34), hat="shako", beard=0, weapon="spear", shield=None); GREEK = dict(cloth=(150, 40, 36), hat="helm", weapon="spear", shield="round", shieldc=(196, 150, 70), armour=True, beard=0, cloak=(140, 34, 34))


def base(h0, *c, sun=None, hill=(120, 84, 80), land=(110, 74, 58), amp=160, seed=5, snow=0): im = sky(*c, sun, clouds=.6, cloudc=(230, 180, 150), seed=seed, horizon=.62, w=W); im = fill_below(im, ridge(W, h0 - 60, amp, seed, 6, 5), hill, dk(hill, 1.3)); im = fill_below(im, ridge(W, h0, 40, seed + 2), land, dk(land, .5), .4, 3); return im


@scene(1)
def snow_retreat(t, front=1):
    im = base(640, (70, 84, 110), (130, 144, 168), (206, 212, 220), hill=(120, 132, 156), land=(214, 220, 230), amp=300, seed=9); im = fill_below(im, ridge(W, 760, 24, 12), (222, 228, 238), (150, 162, 186), .2, 3); L = Layer(); rows(L, t, crowd("british", 120, 2, 1), 800, 12, -60, W + 60, 10, 1, 3, jy=12); im = L.over(im, (.8, .82, .9), (190, 200, 216), .2); L = Layer(); front and live(L, lambda p, q: rider(p, .0, dict(RED, weapon="none", cloak=(60, 60, 74)), (110, 84, 66), "walk"), 980, 1010, 420, "snr", t, 1); im = L.over(im, (.8, .8, .86), rim=(3, 3), rimc=(255, 255, 255), rimk=.6); r = A(3)
    for i in range(700): x, y = int(r.uniform(0, W)), int((r.uniform(0, H) + t * 200) % H); cv2.circle(im, (x, y), int(r.integers(1, 5)), (255, 255, 255), -1, cv2.LINE_AA)
    return im


@scene(1)
def redcoats(t):
    im = base(690, (96, 120, 150), (214, 184, 150), (246, 212, 160), sun=(1480, 420, 50), hill=(150, 116, 100), land=(170, 128, 94), seed=14); L = Layer(); rows(L, t, crowd("british", 130, 2, 1), 760, 22, -60, W + 60, 10, 1, 5, jy=8); im = L.over(im, (.8, .72, .68), (220, 170, 130), .2); L = Layer(); rows(L, t, crowd("british", 380, 2, 1), 1040, 8, -200, W + 200, 10, 1, 6, jy=14); return vign(dust(L.over(im, (.72, .62, .58), rim=(-3, 2), rimc=(255, 226, 170)), t, 860, 1080, (220, 170, 126), .4), .45)


@scene(1)
def afghan_battle(t):
    im = base(660, (70, 66, 86), (196, 128, 96), (250, 190, 124), sun=(960, 410, 56), seed=17); L = Layer(); rows(L, t, crowd("folk", 130, 6, 2), 760, 14, -60, 900, 10, 1.4, 7); rows(L, t, crowd("british", 130, 2, 1), 760, 14, 1020, W + 60, 10, 1, 8, True); im = L.over(im, (.66, .52, .48), (220, 150, 110), .22); im = dust(im, t, 640, 850, (226, 160, 116), .7); L = Layer(); c = Crowd(lambda p, ph, k: rider(p, ph, k, (90, 60, 40), "gallop", "raise"), [dict(PASH, weapon="sword"), dict(PASH2, weapon="sword")], 330, 6, BIG); [L.put(c.get(i, i * .3), 260 + i * 430, 1010) for i in range(2)]; m = crowd("british", 330, 2, 1, walk=0., phases=1); [L.put(m.get(1, 0), 1290 + i * 170, 1030, True) for i in range(4)]; return vign(dust(L.over(im, (.52, .40, .38), rim=(0, 3), rimc=(255, 206, 130), rimk=1.), t, 860, 1080, (206, 142, 100), .5), .5)


@scene(1)
def greeks(t, front=1):
    im = base(660, (80, 110, 150), (224, 184, 140), (255, 216, 150), sun=(1400, 420, 54), hill=(140, 116, 110), land=(160, 120, 86), amp=260, seed=21); c = Crowd(lambda p, ph, k: man(p, ph, k), [GREEK, dict(GREEK, cloth=(60, 80, 110)), dict(GREEK, cloth=(190, 170, 130))], 140, 8, BIG); L = Layer(); rows(L, t, c, 770, 26, -60, W + 60, 10, 1, 4); im = L.over(im, (.8, .7, .62), (226, 180, 130), .2); L = Layer(); front and live(L, lambda p, q: rider(p, 0, dict(GREEK, weapon="sword", shield=None), (52, 40, 36), "stand", "raise"), 960, 1040, 460, "grr", t, 1); return vign(L.over(im, (.72, .62, .56), rim=(-3, 3), rimc=(255, 226, 160), rimk=1.), .45)


@scene(1)
def jirga(t):
    im = base(620, (80, 110, 150), (226, 190, 150), (255, 222, 170), sun=(300, 380, 46), hill=(140, 120, 120), land=(168, 128, 92), amp=280, seed=25); im = lay(im, paint(lambda p: [box(p, x - .3, x + .3, 0, h, (186, 134, 90)) for x, h in ((-1.6, .5), (-1.0, .8), (1.2, .6), (1.8, .9))], 300, 960, 660, W), (.9, .8, .74)); L = Layer(); stand(L, lambda p: palm(p, 3), 1560, 760, 420, "jp", box=(-.8, -.05, .8, 1.6)); K_ = [PASH, PASH2, ELD, BAL, dict(PASH, cloth=(110, 90, 70))]
    for i, (x, y, f) in enumerate(((420, 800, 0), (680, 760, 0), (1220, 760, 1), (1480, 800, 1), (300, 960, 0), (1620, 960, 1))): stand(L, lambda p, i=i: seated(p, K_[i % 5], 0, False), x, y, 290 + (y - 760), ("jm", i), bool(f), box=(-.6, 0, .7, 1.4))
    stand(L, lambda p: man(p, 0, ELD, 0, "point"), 930, 800, 330, "jst"); return vign(L.over(im, (.78, .68, .60), rim=(3, 2), rimc=(255, 230, 180), rimk=.7), .5)


@scene(1)
def pashtun(t):
    im = base(640, (52, 70, 116), (214, 140, 104), (255, 206, 146), sun=(1380, 470, 60), hill=(110, 84, 96), land=(96, 66, 58), amp=330, seed=29); im = lay(im, paint(lambda p: [box(p, x - .3, x + .3, 0, h, (156, 112, 80)) for x, h in ((-1.9, .5), (-1.3, .8), (.2, .5), (.9, .7))], 220, 960, 700, W), (.7, .6, .56)); return vign(im, .45)


@scene(1)
def tribe_tree(t):
    im = base(760, (46, 60, 100), (200, 140, 110), (255, 210, 150), sun=(960, 470, 90), hill=(104, 80, 90), land=(70, 50, 46), amp=200, seed=33)
    def d(p):
        r = A(4)
        def br(x, y, a, l, w, n):
            x1, y1 = x + cos(a) * l, y + sin(a) * l; p.col((44, 30, 26)).line([(x, y), ((x + x1) / 2 + r.uniform(-.04, .04), (y + y1) / 2), (x1, y1)], w)
            if n: [br(x1, y1, a + da + r.uniform(-.1, .1), l * .74, w * .62, n - 1) for da in (-.55, 0, .55)]
            else: p.col(dk((90, 116, 60), r.uniform(.6, 1.2))).ell(x1, y1, .11, .09)
        br(0, 0, pi / 2, .9, .2, 4)
    return vign(lay(im, paint(d, 290, 960, 900, W), (.8, .72, .62), rim=(0, 3), rimc=(255, 214, 140), rimk=.8), .45)


@scene(1)
def greeks_bg(t): return greeks(t, 0)
@scene(1)
def snow_bg(t): return snow_retreat(t, 0)


def dark(a, b, seed=91): im = np.zeros((H, W, 3), np.uint8); im[:] = rgb(a).astype(np.uint8); n = cv2.resize(noise(seed, 1024, 1024, 4, 6), (W, H)); im = np.clip(im * (.5 + n[..., None]), 0, 255).astype(np.uint8); return add_at(im, cv2.resize(_glow(120), (1700, 1300))[..., None] * rgb(b), 110, -110)


@scene(1)
def coin_king(t):
    im = dark((40, 28, 20), (150, 100, 40)); g = (226, 172, 66)
    def d(p): p.col((110, 72, 22)).ell(0, -.05, 1.62); p.grad(-1.6, 1, 1.6, -1, (255, 226, 140), (150, 100, 34)).ell(0, 0, 1.6); p.col((130, 86, 28)).ell(0, 0, 1.46); p.grad(-1.4, 1, 1.4, -1, g, (180, 126, 46)).ell(0, 0, 1.42); [p.col((255, 224, 140)).ell(1.5 * cos(a), 1.5 * sin(a), .045) for a in np.arange(0, TAU, .13)]; p.col((150, 100, 34)).blob([(-.35, -1.1), (-.55, -.5), (-.62, .1), (-.5, .62), (-.05, .86), (.38, .7), (.5, .34), (.66, .02), (.5, -.06), (.48, -.3), (.36, -.52), (.12, -.6), (.2, -1.1)]); p.col((255, 226, 140)).blob([(-.72, .30), (-.62, .82), (-.05, 1.12), (.5, .86), (.68, .44), (.1, .42)]); p.col((160, 110, 40)).line([(-.7, .34), (.1, .44), (.66, .46)], .05); p.col((255, 232, 160)).blob([(-.2, 1.08), (-.6, 1.0), (-1.0, .4), (-.98, -.3), (-.72, .3)])
    return vign(lay(im, paint(d, 300, 960, 540, W)), .6)


@scene(1)
def lapis(t):
    im = dark((22, 26, 44), (60, 80, 150))
    def d(p):
        r = A(5); P_ = [(-1.5, -.9), (-1.75, .1), (-1.0, 1.0), (.1, 1.25), (1.2, .85), (1.7, 0), (1.2, -.95), (0, -1.2)]; p.col((14, 28, 84)).poly(P_)
        for i in range(8): a, b, c = P_[i], P_[(i + 1) % 8], (r.uniform(-.35, .35), r.uniform(-.1, .4)); p.col(dk((38, 74, 190), (.45 + .85 * r.random()))).poly([a, b, c])
        for i in range(70): x, y = r.normal(0, .7), r.normal(0, .45); abs(x) < 1.3 and abs(y) < .85 and p.col((236, 190, 90), r.uniform(.5, 1)).ell(x, y, r.uniform(.01, .04), .012, r.uniform(0, 3))
    return vign(lay(im, paint(d, 290, 960, 540, W), rim=(-5, 5), rimc=(170, 200, 255), rimk=.8), .6)


@scene(1)
def dna(t):
    im = pashtun(0).copy()
    def d(p):
        for i in range(60):
            y = -1.8 + i * .062; a = i * .30; x0, x1 = .55 * cos(a), -.55 * cos(a)
            if i % 2 == 0: p.col((255, 214, 120), .55).line([(x0, y), (x1, y)], .03, 0)
            p.col(dk((90, 190, 230), .7 + .3 * sin(a))).ell(x0, y, .075); p.col(dk((240, 120, 90), .7 - .3 * sin(a))).ell(x1, y, .075)
    return lay(im, paint(d, 290, 960, 560, W))


@scene(1)
def line_map(t):
    im = dark((92, 72, 50), (120, 92, 56), 92)
    def d(p):
        p.grad(-3, 0, 3, 0, (206, 176, 124), (236, 212, 160)).poly([(-3.0, -1.6), (-2.9, 1.65), (2.95, 1.6), (3.0, -1.7)]); r = A(6); p.col((120, 92, 60))
        for i in range(60): x, y = r.uniform(-2.6, 2.6), r.uniform(-1.3, 1.3); p.line([(x - .11, y - .08), (x, y + .08), (x + .11, y - .08)], .018, 0)
        p.col((90, 120, 140)).line([(-2.6, .5), (-1.8, .3), (-1.2, .6), (-.6, .4)], .03).line([(1.0, 1.4), (1.1, .5), (.8, -.3), (1.2, -1.4)], .04); L_ = [(1.5, 1.45), (.95, 1.1), (.55, .75), (.62, .35), (.2, .05), (-.25, -.25), (-.7, -.6), (-1.4, -.85), (-2.6, -.95)]; p.col((160, 24, 24)).line(L_, .075); p.col((255, 240, 220)); [p.ell(*q, .05) for q in L_[1:-1]]
        p.c.save(); p.c.translate(1.5, 1.45); p.c.rotate(-.7); p.col((30, 26, 30)).poly([(-.02, 0), (-.09, .28), (.09, .28), (.02, 0)]); p.col((110, 40, 36)).poly([(-.09, .28), (-.09, 1.5), (.09, 1.5), (.09, .28)]); p.c.restore()
    return vign(lay(im, paint(d, 300, 960, 540, W), rim=(-4, 4), rimc=(255, 236, 190), rimk=.4), .55)


@scene(1)
def two_sides(t):
    im = base(620, (70, 90, 130), (220, 160, 120), (255, 214, 156), sun=(960, 380, 60), hill=(120, 96, 104), land=(150, 112, 84), amp=300, seed=37); cv2.fillPoly(im, [np.array([(940, 640), (980, 640), (1130, 1080), (790, 1080)], np.int32)], (40, 40, 170), cv2.LINE_AA); L = Layer(); [stand(L, lambda p, k=k: man(p, 0, k, 0), x, y, px, ("ts", i), f) for i, (k, x, y, px, f) in enumerate(((PASH, 610, 1030, 470, 0), (ELD, 380, 1010, 430, 0), (dict(PASH2), 1310, 1030, 470, 1), (BAL, 1540, 1010, 430, 1)))]; return vign(L.over(im, (.70, .60, .54), rim=(0, 3), rimc=(255, 224, 170), rimk=.9), .5)


@scene(1)
def surgery(t):
    im = dark((50, 40, 34), (150, 104, 56), 95)
    def d(p):
        p.grad(-2.4, 0, 2.4, 0, (190, 160, 112), (232, 208, 158)).poly([(-2.3, -1.5), (-2.3, 1.5), (2.3, 1.5), (2.3, -1.5)]); s = (176, 182, 190)
        for i, x in enumerate((-1.7, -1.0, -.3, .4, 1.1, 1.8)):
            p.col((60, 48, 40), .35).limb(x + .06, -1.1, x + .06, 1.0, .06, .04); p.grad(x - .06, 0, x + .06, 0, dk(s, .6), dk(s, 1.3)).limb(x, -1.15, x, .3, .055, .045); q = i % 6
            if q == 0: p.poly([(x - .05, .3), (x - .12, .9), (x + .02, 1.2), (x + .06, .3)])
            elif q == 1: p.line([(x, .3), (x, .9), (x + .16, 1.12), (x + .24, .92)], .05)
            elif q == 2: p.line([(x, .3), (x - .14, .8), (x - .05, 1.15)], .045).line([(x, .3), (x + .14, .8), (x + .05, 1.15)], .045)
            elif q == 3: p.poly([(x - .04, .3), (x - .02, 1.2), (x + .16, .9), (x + .05, .3)])
            elif q == 4: p.poly([(x - .05, .3), (x - .05, 1.1), (x + .05, 1.1), (x + .05, .3)]); [p.poly([(x + .05, y), (x + .13, y + .04), (x + .05, y + .08)]) for y in np.arange(.35, 1.0, .1)]
            else: p.ell(x, .75, .14, .34); p.col((214, 190, 144)).ell(x, .75, .08, .25)
            p.col((150, 60, 44)).limb(x, -1.15, x, -.75, .062, .062)
    return vign(lay(im, paint(d, 300, 960, 540, W), rim=(-3, 3), rimc=(255, 244, 214), rimk=.4), .6)


@scene(1)
def pillars(t):
    im = base(780, (40, 50, 90), (200, 130, 100), (255, 204, 140), sun=(960, 520, 90), hill=(100, 76, 86), land=(80, 58, 52), amp=260, seed=41); return vign(lay(im, paint(lambda p: [(p.grad(x - .3, 0, x + .3, 0, (90, 70, 60), (226, 196, 150)).poly([(x - .26, 0), (x - .22, 2.3), (x + .22, 2.3), (x + .26, 0)]), p.poly([(x - .38, 2.3), (x - .44, 2.52), (x + .44, 2.52), (x + .38, 2.3)]).poly([(x - .4, 0), (x - .4, .16), (x + .4, .16), (x + .4, 0)])) for x in (-1.3, 0, 1.3)], 300, 960, 930, W), (.85, .75, .68), rim=(0, 3), rimc=(255, 220, 160), rimk=.7), .5)


@scene(1)
def cliff(t):
    im = base(900, (60, 90, 140), (190, 190, 200), (250, 226, 190), hill=(140, 144, 160), land=(90, 76, 70), amp=200, seed=45); x = np.arange(W); y = 1080 - 900 * np.clip((x - 700) / 160., 0, 1) + ridge(W, 0, 30, 46, 6, 10); im = fill_below(im, y, (150, 128, 108), (80, 64, 60), .7, 5); L = Layer(); [stand(L, lambda p, i=i: man(p, .2 * i, dict(GREEK, shield=None, weapon="none"), 1, "raise"), 760 - i * 6 + 22 * i, 980 - i * 170, 190, ("cl", i)) for i in range(5)]; [cv2.line(im, (800, 180), (770, 1080), (60, 80, 110), 5, cv2.LINE_AA)]; return vign(L.over(im, (.8, .74, .7), rim=(3, 2), rimc=(255, 240, 210)), .45)


@scene(1)
def ether(t):
    im = dark((30, 34, 46), (120, 110, 90), 97)
    def d(p): p.grad(-1, 0, 1, 0, (120, 170, 180), (214, 236, 236), .75, .55).blob([(-.32, 1.15), (-.32, .7), (-.95, .2), (-1.0, -.8), (-.7, -1.2), (.7, -1.2), (1.0, -.8), (.95, .2), (.32, .7), (.32, 1.15)], .7); p.col((240, 226, 170), .8).blob([(-.96, -.1), (-1.0, -.8), (-.7, -1.17), (.7, -1.17), (1.0, -.8), (.96, -.1), (0, -.02)], .7); p.col((120, 80, 46)).poly([(-.28, 1.1), (-.34, 1.5), (.34, 1.5), (.28, 1.1)]); p.col((236, 222, 186)).poly([(-.6, -.75), (-.6, .0), (.6, .0), (.6, -.75)]); p.col((90, 50, 36)); [p.line([(-.45, y), (.45, y)], .05, 0) for y in (-.2, -.38, -.56)]; p.col((255, 255, 255), .5).blob([(-.8, .1), (-.86, -.6), (-.74, -.6), (-.68, .12)])
    return vign(lay(im, paint(d, 330, 960, 560, W), rim=(-4, 4), rimc=(255, 250, 230), rimk=.6), .6)


@scene(1)
def fire_altar(t):
    im = base(760, (14, 16, 38), (60, 40, 70), (170, 90, 60), hill=(40, 32, 50), land=(34, 26, 32), amp=260, seed=49); im = lay(im, paint(lambda p: (p.grad(-1, 0, 1, 0, (70, 54, 50), (176, 130, 96)).poly([(-.9, 0), (-.7, .18), (-.4, .22), (-.34, 1.1), (-.7, 1.25), (-.7, 1.45), (.7, 1.45), (.7, 1.25), (.34, 1.1), (.4, .22), (.7, .18), (.9, 0)])), 330, 960, 980, W), (.8, .6, .5), rim=(0, -4), rimc=(255, 170, 90), rimk=.7); return vign(fire(im, 2.3, 960, 520, 420, 520, 3, 1.15, 1.3), .55)


@scene(1)
def dentist(t):
    im = dark((58, 46, 38), (150, 110, 64), 96)
    def d(p): q = (240, 230, 208); p.grad(-1.2, 1, 1.2, -1, q, dk(q, .62)).blob([(-1.0, .9), (-.5, 1.12), (0, .95), (.5, 1.12), (1.0, .9), (1.12, .2), (.85, -.4), (.7, -1.4), (.42, -1.45), (.2, -.5), (0, -.35), (-.2, -.5), (-.42, -1.45), (-.7, -1.4), (-.85, -.4), (-1.12, .2)], .8); p.col((70, 46, 34)).ell(.32, .5, .2, .18); p.c.save(); p.c.translate(.32, .5); p.c.rotate(-.5); p.col((110, 76, 48)).limb(0, .3, 0, 2.2, .06, .08); p.col((90, 96, 104)).poly([(-.07, .32), (0, -.12), (.07, .32)]); p.c.restore()
    return vign(lay(im, paint(d, 300, 900, 580, W), rim=(-5, 5), rimc=(255, 250, 226), rimk=.6), .6)


@scene(1)
def camel_wall(t):
    im = dark((120, 98, 72), (110, 84, 50), 98); r = A(3); [cv2.line(im, (0, y), (W, y), (40, 56, 74), 5) for y in (180, 940)]; L = Layer(); stand(L, lambda p: camel(p, .1, (196, 164, 120), False), 1040, 930, 420, "cwb", box=(-1.2, -.1, 1.4, 2.3)); stand(L, lambda p: man(p, .1, dict(cloth=(190, 158, 114), hat="hood", hatc=(196, 164, 120), weapon="none", shield=None), 1), 330, 930, 560, "cwm"); L.a[..., :3] = (cv2.cvtColor(cv2.cvtColor(L.a[..., :3], cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR) * np.array([.62, .82, 1.0])).astype(np.uint8); return vign(L.over(im, (1.25, 1.25, 1.25), rim=(-6, 6), rimc=(255, 232, 186), rimk=.8), .5)


def bust(p, k):
    """large portrait, looking right: face, eye, beard, turban with folds, waistcoat and shawl"""
    r = A(k.get("seed", 3)); sk = k.get("skin", (158, 108, 76)); q = k["cloth"]; v = k.get("vest", (58, 46, 44)); hc = k.get("hatc", (226, 218, 198)); bc = k.get("beardc", (34, 26, 24)); sh = k.get("shawl")
    # body
    p.grad(-1.1, 0, .95, 0, dk(q, .5), dk(q, 1.12)).blob([(-.20, -.12), (-.52, -.28), (-.92, -.46), (-1.12, -.80), (-1.22, -1.5), (-1.25, -2.3), (1.0, -2.3), (.96, -1.5), (.86, -.84), (.66, -.50), (.36, -.30), (.20, -.14)], .9)
    p.col(dk(q, .55)); [p.line([(-.78 + i * .05, -.62 - i * .25), (-.86 + i * .10, -1.1 - i * .2), (-.80 + i * .12, -1.7)], .012) for i in range(4)]; [p.line([(.70 - i * .05, -.66 - i * .2), (.78 - i * .08, -1.2 - i * .2)], .012) for i in range(3)]
    p.grad(-.8, 0, .7, 0, dk(v, .6), dk(v, 1.5)).blob([(-.30, -.20), (-.66, -.42), (-.74, -.9), (-.80, -2.3), (.72, -2.3), (.68, -.95), (.56, -.52), (.34, -.30), (.24, -.62), (.20, -1.0), (.10, -.62), (-.10, -.30)], .8)
    gold = (206, 160, 80); p.col(gold).line([(-.12, -.30), (.09, -.62), (.19, -1.02), (.20, -2.3)], .022).line([(.35, -.32), (.25, -.62), (.21, -1.02)], .022); [p.col(gold).ell(.25, -1.2 - i * .2, .022) for i in range(5)]; p.col(dk(gold, .8)); [p.ell(-.24 + .02 * sin(i), -.56 - i * .12, .012) or p.ell(-.32, -.62 - i * .12, .008) for i in range(12)]
    # neck and face
    p.grad(-.3, 0, .3, 0, dk(sk, .42), dk(sk, .78)).blob([(-.30, .22), (-.32, -.12), (-.36, -.32), (.02, -.46), (.30, -.32), (.20, -.08), (.22, .1)], .8)
    p.grad(-.36, .3, .50, .5, dk(sk, .52), dk(sk, 1.18)).blob([(.0, .98), (.28, .88), (.375, .70), (.385, .62), (.40, .56), (.45, .47), (.525, .37), (.515, .325), (.44, .30), (.425, .275), (.45, .235), (.435, .20), (.418, .185), (.437, .15), (.415, .105), (.40, .07), (.415, .01), (.37, -.07), (.22, -.12), (.02, -.05), (-.14, .06), (-.27, .28), (-.34, .55), (-.24, .84)], .75)
    p.col(dk(sk, .55), .55).blob([(.06, .33), (.22, .28), (.30, .16), (.20, .02), (.02, .10)]); p.col(dk(sk, 1.3), .5).blob([(.16, .43), (.30, .41), (.33, .35), (.22, .31), (.12, .36)]); p.col(dk(sk, .5), .7).blob([(.29, .57), (.38, .55), (.36, .49), (.26, .465), (.17, .50), (.20, .56)])
    p.col((226, 216, 204)).blob([(.195, .515), (.27, .552), (.345, .528), (.335, .497), (.26, .485)]); p.col((52, 32, 22)).ell(.297, .521, .026, .032); p.col((10, 8, 8)).ell(.303, .521, .013, .018); p.col((255, 255, 255)).ell(.311, .533, .007); p.col((26, 18, 16)).line([(.18, .512), (.265, .556), (.352, .530)], .017); p.col(dk(sk, .5)).line([(.21, .485), (.27, .472), (.33, .487)], .008); p.col(dk(bc, .9)).blob([(.12, .60), (.22, .655), (.33, .638), (.392, .598), (.33, .605), (.22, .615)])
    p.col(dk(sk, .45)).line([(.465, .315), (.435, .33), (.425, .365)], .012); [p.col(dk(sk, .5), .7).line([(.14, .50 - i * .022), (.08, .505 - i * .035)], .007) for i in range(3)]
    p.grad(-.16, .4, .02, .4, dk(sk, .55), dk(sk, .95)).blob([(-.02, .56), (-.11, .59), (-.15, .50), (-.11, .36), (-.05, .30), (-.01, .38)]); p.col(dk(sk, .45)).line([(-.04, .52), (-.10, .54), (-.11, .46), (-.06, .40)], .012)
    if k.get("beard", 1):
        p.col(dk(bc, .8)).blob([(-.03, .44), (.02, .30), (.13, .23), (.24, .235), (.33, .275), (.43, .27), (.445, .245), (.38, .215), (.34, .175), (.40, .145), (.425, .09), (.43, -.02), (.42, -.20), (.33, -.36), (.18, -.40), (.02, -.24), (-.09, .02), (-.10, .28)], .85); p.col(dk(sk, .72)).blob([(.36, .222), (.445, .232), (.43, .20), (.44, .165), (.37, .172)]); p.col(dk(sk, .35)).line([(.36, .200), (.432, .200)], .011)
        for i in range(120): x = r.uniform(-.05, .40); y = r.uniform(-.24, .20); (y < .13 or x < .30) and p.col(dk(bc, r.uniform(1.2, 2.3)), .75).line([(x, y), (x + r.uniform(-.01, .03), y - .07), (x + r.uniform(-.01, .05), y - .15)], .007)
    else: p.col(dk(bc, .9)).blob([(.30, .25), (.37, .285), (.44, .265), (.455, .24), (.38, .235)]); p.col(dk(sk, .4)).line([(.34, .20), (.43, .20)], .011)
    # head-dress
    if k.get("hat") == "cap": p.grad(-.35, 0, .4, 0, dk(hc, .45), dk(hc, 1.1)).blob([(-.36, .55), (-.40, .80), (-.26, 1.06), (.06, 1.14), (.32, 1.02), (.42, .78), (.40, .68), (.02, .72), (-.24, .62)], .9); p.grad(-.4, 0, .45, 0, dk(hc, .3), dk(hc, .8)).blob([(-.40, .54), (-.42, .72), (.0, .82), (.42, .80), (.43, .66), (.02, .68), (-.22, .58)], .9)
    else:
        p.grad(-.6, 0, -.2, 0, dk(hc, .4), dk(hc, .85)).blob([(-.34, .62), (-.46, .40), (-.50, .0), (-.62, -.60), (-.56, -1.05), (-.34, -1.0), (-.30, -.50), (-.27, .0), (-.24, .40)], .9); p.col(dk(hc, .5)); [p.line([(-.38 + i * .04, .40), (-.42 + i * .045, -.1), (-.50 + i * .06, -.9)], .010) for i in range(4)]
        p.grad(-.5, .7, .5, 1.1, dk(hc, .45), dk(hc, 1.15)).blob([(-.40, .56), (-.56, .80), (-.50, 1.12), (-.22, 1.34), (.12, 1.36), (.40, 1.20), (.52, .94), (.44, .68), (.20, .72), (-.10, .70)], .95)
        W_ = [((-.42, .58), (-.10, .84), (.46, .72)), ((-.50, .68), (-.08, 1.00), (.51, .86)), ((-.54, .82), (-.04, 1.16), (.50, 1.00)), ((-.50, 1.02), (.04, 1.28), (.42, 1.14))]
        for i, (a, b, c_) in enumerate(W_):
            u = np.linspace(0, 1, 9); top = [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * b[0] + t * t * c_[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * b[1] + t * t * c_[1]) for t in u]; w_ = lambda t: .135 * (.55 + .8 * sin(pi * t)); p.grad(-.5, 0, .5, .3, dk(hc, .50 + .05 * i), dk(hc, 1.08 + .05 * i)).blob([(x, y + w_(t)) for t, (x, y) in zip(u, top)] + [(x, y - .012) for x, y in top[::-1]], .8); p.col(dk(hc, .42)).line(top, .014); [p.col(dk(hc, .62)).line([(x, y + w_(t) * f) for t, (x, y) in zip(u, top)][1:-1], .007) for f in (.35, .68)]
        p.grad(-.5, .6, .5, 1.3, dk(hc, .55), dk(hc, 1.2)).blob([(-.46, 1.02), (-.20, 1.02), (.18, .86), (.47, .66), (.50, .80), (.24, 1.04), (-.12, 1.22), (-.38, 1.22)], .85); p.col(dk(hc, .5)).line([(-.42, 1.08), (-.14, 1.10), (.20, .95), (.47, .73)], .009).line([(-.36, 1.16), (-.10, 1.16), (.24, .99)], .008)
    if sh:
        p.grad(-1.2, 0, .3, 0, dk(sh, .42), dk(sh, 1.15)).blob([(-.36, -.10), (-.70, -.26), (-1.10, -.50), (-1.28, -1.0), (-1.36, -2.3), (-.52, -2.3), (-.40, -1.5), (-.46, -.8), (-.20, -.42)], .9); p.col(dk(sh, .5)); [p.line([(-.46 - i * .10, -.26 - i * .05), (-.66 - i * .10, -.95), (-.66 - i * .12, -2.2)], .013) for i in range(6)]; p.col(dk(sh, 1.5)).line([(-.24, -.42), (-.48, -.82), (-.42, -1.5), (-.54, -2.3)], .02)


B1 = dict(cloth=(196, 186, 160), hatc=(74, 72, 82), vest=(52, 44, 46), shawl=(112, 84, 62)); B2 = dict(cloth=(150, 160, 146), hatc=(228, 220, 200), vest=(84, 58, 40), beardc=(196, 190, 182), skin=(150, 104, 76), shawl=(92, 88, 84), seed=5); B3 = dict(cloth=(236, 230, 216), hatc=(244, 240, 230), vest=(36, 52, 60), shawl=None, seed=7); B4 = dict(cloth=(120, 130, 150), hatc=(110, 84, 58), vest=(74, 66, 60), hat="cap", beard=0, skin=(186, 138, 104), seed=8); B5 = dict(cloth=(160, 150, 130), hatc=(150, 60, 48), vest=(60, 66, 56), beardc=(70, 48, 36), skin=(176, 124, 90), seed=9)


# big figures in front -------------------------------------------------------------
BIGF = {
    "pashtun": lambda p: bust(p, B1), "elder": lambda p: bust(p, B2), "baloch": lambda p: bust(p, B3), "pashtun2": lambda p: bust(p, B5), "alex": lambda p: rider(p, 0, dict(GREEK, weapon="sword", shield=None), (52, 40, 36), "stand", "raise"), "brit": lambda p: rider(p, 0, dict(RED, weapon="none", cloak=(60, 60, 74)), (110, 84, 66), "walk"),
    "tariq": lambda p: rider(p, 0, HERO, (150, 126, 100), "stand", "raise"), "saladin": lambda p: rider(p, 0, dict(HERO, cloth=(190, 160, 90), cloak=(46, 70, 60), hatc=(240, 232, 210)), (70, 48, 38), "stand", "raise"), "king": lambda p: man(p, 0, dict(KING, armour=True, weapon="sword"), 0),
    "mahmud": lambda p: rider(p, 0, dict(HERO, cloth=(150, 104, 50), cloak=(110, 28, 40), hatc=(236, 224, 190), shield=None), (52, 38, 34), "stand", "raise"), "greek": lambda p: man(p, 0, GREEK, 0), "redcoat": lambda p: man(p, 0, RED, 0), "hood": lambda p: man(p, 0, dict(cloth=(64, 56, 52), hat="hood", hatc=(58, 50, 48), weapon="none", shield=None, cloak=(52, 46, 46)), 0),
    "hazara": lambda p: bust(p, B4), "scholar": lambda p: man(p, 0, dict(PASH2, cloth=(90, 100, 120)), 0),
}
#            scene, second, zoom, x, y  |  figure, x, y(feet), size, looks left   (thumbnail: 1280x720 units, cover: 1080x1920 units)
T = {
    "tk001": dict(t=("pashtun", 0, 1, .5, .5, "pashtun", 1010, 400, 285, 1), s=[("caravan", 4, 1, .62), ("old_book", 4, 1, .72), ("dna", 0, 1, .5)]),
    "tk002": dict(t=("tribe_tree", 0, 1.1, .5, .5, "elder", 1010, 400, 285, 1), s=[("robe_gift", 6, 1, .16), ("tribe_tree", 0, 1, .5), ("village", 5, 1, .45)]),
    "tk003": dict(t=("jirga", 0, 1.1, .5, .8, None), s=[("pashtun", 0, 1, .3, "elder", 500, 1280, 300, 0), ("pillars", 0, 1, .5), ("jirga", 0, 1, .5)]),
    "tk004": dict(t=("caravan", 5, 1.1, .5, .8, "baloch", 1010, 400, 285, 1), s=[("caravan", 3, 1, .3), ("old_book", 3.4, 1, .28), ("pashtun", 0, 1, .2, "baloch", 500, 1280, 300, 0)]),
    "tk005": dict(t=("pashtun", 0, 1.1, .3, .5, ["pashtun", "hazara", "elder", "pashtun2"]), s=[("village", 3, 1, .6), ("mystery", 4, 1, .62), ("pashtun", 0, 1, .7, "hazara", 500, 1280, 300, 0)]),
    "tk006": dict(t=("lapis", 0, 1, .5, .5, None), s=[("lapis", 0, 1, .5), ("messenger", 4, 1, .42), ("fire_altar", 0, 1, .5)]),
    "tk007": dict(t=("king_throne", 5, 1.5, 0, .45, "LEFT"), s=[("camel_wall", 0, 1, .55), ("letter", 4, 1, .5), ("empty_throne", 5, 1, .55)]),
    "tk008": dict(t=("greeks_bg", 0, 1.3, .5, .9, "alex", 1000, 700, 330, 1), s=[("golden_city", 3, 1, .35, "greek", 620, 2130, 1130, 0), ("fortress_attack", 4, 1, .72), ("cliff", 0, 1, .3)]),
    "tk009": dict(t=("coin_king", 0, 1, .5, .5, None), s=[("greeks", 0, 1, .5), ("coin_king", 0, 1, .5), ("fortress_attack", 6, 1, .66)]),
    "tk010": dict(t=("snow_bg", 0, 1.3, .5, .9, "brit", 1000, 700, 345, 1), s=[("snow_retreat", 0, 1, .5), ("fortress_attack", 3, 1, .7), ("scouts", 4, 1, .1)]),
    "tk011": dict(t=("desert_army", 6.5, 1.15, .4, .7, None), s=[("battle", 4, 1, .5), ("desert_army", 4, 1, .5), ("letter", 5, 1, .5)]),
    "tk012": dict(t=("afghan_battle", 0, 1.1, .4, .8, None), s=[("afghan_battle", 0, 1, .28), ("city_burning", 4, 1, .4), ("redcoats", 0, 1, .5)]),
    "tk013": dict(t=("golden_city", 4, 1.15, .4, .6, "saladin", 1000, 700, 330, 1), s=[("desert_army", 6, 1, .35), ("golden_city", 5, 1, .36, "saladin", 500, 1560, 330, 0), ("lonely", 4, 1, .33)]),
    "tk014": dict(t=("line_map", 0, 1.05, .5, .5, None), s=[("line_map", 0, 1, .60), ("two_sides", 0, 1, .5), ("letter", 5, 1, .5)]),
    "tk015": dict(t=("surgery", 0, 1.05, .5, .5, None), s=[("dentist", 0, 1, .46), ("court_trial", 4, 1, .75), ("ether", 0, 1, .5)]),
    "tk016": dict(t=("ships_burning", 4, 1.1, .35, .4, "tariq", 1000, 700, 330, 1), s=[]), "tk017": dict(t=("ink:throne", 0, 1.42, .48, .16, "INK", True), s=[]), "tk018": dict(t=("ink:elephants", 0, 1.16, .92, .35, "INK", False), s=[]),
    "tk019": dict(t=("pen_empty_house", 3, 1.30, .57, .30, "INK", True), s=[]), "tk020": dict(t=("pen_hemu_arrow", 4.65, 1.5, .40, .30, "INK", True), s=[]), "tk021": dict(t=("pen_pearl_letter", 4, 1.5, .92, .80, "INK", False), s=[]), "tk022": dict(t=("pen_two_papers", 7.2, 1.42, .90, .82, "INK", False), s=[]), "tk023": dict(t=("pen_ships_hill", 9.2, 1.55, 1.0, .92, "INK", True), s=[]),
}


def figure(im, name, x, y, px, flip, light=None): light = light or ((1.0, .88, .80) if name in ("pashtun", "elder", "baloch", "pashtun2", "hazara") else (.62, .52, .48)); L = Layer(im.shape[1], im.shape[0]); L.put(raster(BIGF[name], px, (-1.6, -2.4, 1.8, 2.5)), x, y, flip); return L.over(im, light, rim=(3 if not flip else -3, 3), rimc=(255, 206, 140), rimk=1.)


def pop(im): h = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(np.float32); h[..., 1] *= 1.22; h[..., 2] = 255 * np.clip((h[..., 2] / 255 - .02) * 1.16, 0, 1) ** .92; return cv2.cvtColor(np.clip(h, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR)


def balance(d, text, f, maxw, maxl):
    """lines of nearly equal length: no single small word alone at the end"""
    w = [q.replace("_", " ") for q in text.replace("صلاح الدین", "صلاح_الدین").replace("بن زیاد", "بن_زیاد").split()]
    for n in range(1, maxl + 1):
        best = None
        for cut in __import__("itertools").combinations(range(1, len(w)), n - 1):
            c = (0,) + cut + (len(w),); ls = [" ".join(w[a:b]) for a, b in zip(c, c[1:])]; m = max(v2.tlen(d, q, f, True) for q in ls)
            if m <= maxw and (best is None or m < best[0]): best = (m, ls)
        if best: return best[1]
    return ["x"] * 99


def urdu_block(img, text, x, y0, y1, maxw, size, maxl=3, gap=1.12):
    """Urdu lines as big as they fit between y0 and y1; the last line is golden. Measures the real letters, so nothing overlaps."""
    d = ImageDraw.Draw(img); W_, H_ = img.size
    while size > 60:
        f = v2.urdu(size); ls = balance(d, text, f, maxw, maxl)
        if len(ls) <= maxl:
            B = []
            for ln in ls: pr = Image.new("L", (W_, 900), 0); v2.draw_c(ImageDraw.Draw(pr), ln, f, x, 300, 255, True, stroke=0); B.append(pr.getbbox() or (0, 300, 1, 400))
            hs = [b[3] - b[1] for b in B]; g = size * .16; tot = sum(hs) + g * (len(ls) - 1)
            if tot <= y1 - y0: break
        size -= 6
    y = y0 + ((y1 - y0) - tot) / 2
    for i, (ln, b, h) in enumerate(zip(ls, B, hs)): v2.draw_c(d, ln, f, x, 300 + y - b[1], (255, 214, 70, 255) if (i == len(ls) - 1 and len(ls) > 1) else (255, 255, 255, 255), True, stroke=max(6, size // 18)); y += h + g
    return y - g


CHAN = "تاریخ کی کہانی"


def small(img, text, x, y0, y1, maxw, size, col=(255, 226, 150, 255), st=5):
    """one small Urdu line, centred between y0 and y1 by its real letters"""
    d = ImageDraw.Draw(img)
    while size > 26:
        f = v2.urdu(size); pr = Image.new("L", (img.width, 700), 0); v2.draw_c(ImageDraw.Draw(pr), text, f, x, 200, 255, True, stroke=0); b = pr.getbbox()
        if v2.tlen(d, text, f, True) <= maxw and b[3] - b[1] <= y1 - y0: break
        size -= 3
    v2.draw_c(d, text, f, x, 200 + (y0 + y1 - b[1] - b[3]) / 2, col, True, stroke=st)


def topil(im): return Image.fromarray(im[..., ::-1]).convert("RGBA")
def shade(img, a): img.alpha_composite(Image.fromarray(np.dstack([np.zeros(a.shape + (3,), np.uint8), np.clip(a, 0, 255).astype(np.uint8)]), "RGBA"))


def still(n, t=0, w=W, h=H):
    """picture of a scene: "ink:NAME" = pen drawing (art\\ink), "pen_NAME" = film in clips, else a scene of scenes.py"""
    if n.startswith("ink:"):
        im = cv2.imread(str(ROOT / "art/ink" / f"{n[4:]}.jpg")); s = im.astype(np.float32); g = s.mean(2, keepdims=True); flat = float(np.abs(s - g).mean()) < 9
        if flat: y, x = np.mgrid[0:1:im.shape[0] * 1j, 0:1:im.shape[1] * 1j].astype(np.float32); k = np.clip(1.25 - np.hypot((x - .62) * 1.3, (y - .25) * 1.5), 0, 1)[..., None]; tint = np.array([70, 150, 250], np.float32) * k + np.array([60, 70, 190], np.float32) * (1 - k); s = s * (tint / 255 * .85 + .15); im = np.clip(s * 1.12, 0, 255).astype(np.uint8)      # a drawing without colour gets a battle sky
        return cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
    if n.startswith("pen_"):
        c = cv2.VideoCapture(str(ROOT / "clips" / f"{n}.mp4")); c.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, im = c.read()
        if not ok: raise RuntimeError(n)
        return im
    return frame(n, t)


def thumb(ep, data, out, sub_ur=""):
    n, t, z, fx, fy, fig, *f = T[ep]["t"]; im = still(n, t); ink_ = fig == "INK"; im = im[:, ::-1].copy() if ink_ and f[0] else im; im = pop(im); w, h = int(W / z), int(H / z); X, Y = int((W - w) * fx), int((H - h) * fy); im = cv2.resize(im[Y:Y + h, X:X + w], (1280, 720), interpolation=cv2.INTER_AREA); many = isinstance(fig, list)
    if many:
        for i, q in enumerate(fig): im = figure(im, q, (170, 1110, 480, 800)[i], (468, 468, 486, 486)[i], 160, i % 2)
    elif ink_: f = [0, 0, 330, 1]                                                    # text on the left, the drawing itself is the hero on the right
    elif fig and fig != "LEFT": im = figure(im, fig, *f)
    img = topil(im); yy, xx = np.mgrid[0:720, 0:1280].astype(np.float32); shade(img, np.clip((900 - xx) / 640, 0, 1) ** .8 * (228 if ink_ else 175) if fig and not many else np.clip(1 - yy / 460, 0, 1) ** .7 * 190 + np.clip((yy - 470) / 250, 0, 1) * 110)
    cx, mw = (330, 600) if fig == "LEFT" else (365, 650) if fig and not many and f[2] > 300 else (400, 730) if fig and not many else (640, 1160); d = ImageDraw.Draw(img); urdu_block(img, data["thumb_ur"], cx, 34, 488 if fig and not many else 235 if many else 320, mw, 250 if fig and not many else 215, 3 if fig and not many else 1); en = (data.get("thumb_text") or "").upper(); s = 66
    while v2.tlen(d, en, v2.latin(s)) > mw: s -= 3
    tw = v2.tlen(d, en, v2.latin(s)); d.rounded_rectangle((cx - tw / 2 - 26, 522, cx + tw / 2 + 26, 522 + s * 1.42), 14, fill=(190, 24, 24, 240)); v2.draw_c(d, en, v2.latin(s), cx, 522 + s * .10, (255, 255, 255, 255), False)
    small(img, (sub_ur or CHAN).replace(" · ", "، "), cx, 632, 700, mw, 60); d.rectangle((0, 0, 1279, 719), outline=(226, 176, 70, 255), width=8); img.convert("RGB").save(out, quality=92)


def cover(spec, ur, en, out):
    n, t, z, fx, *f = spec; im = pop(still(n, t)); w = int(607 / z); h = int(1080 / z); X = int((W - w) * fx); im = im[H - h:, X:X + w]; im = cv2.resize(im, (1080, 1920), interpolation=cv2.INTER_CUBIC)
    if f: im = figure(im, *f)
    img = topil(im); yy = np.mgrid[0:1920, 0:1080][0].astype(np.float32); shade(img, np.maximum(np.clip(1 - (yy - 500) / 520, 0, 1) ** .8 * 165, np.clip((yy - 1330) / 420, 0, 1) * 205)); d = ImageDraw.Draw(img); urdu_block(img, ur, 540, 210, 860, 960, 215, 3)
    fe = v2.latin(62); ls = v2.wrap(d, en, fe, 920)[:3]; y = 1640 - 84 * len(ls)
    for ln in ls: v2.draw_c(d, ln, fe, 540, y, (255, 214, 70, 255), False, stroke=6); y += 84
    d.rounded_rectangle((330, 1680, 750, 1784), 18, fill=(190, 24, 24, 240)); small(img, CHAN, 540, 1692, 1772, 380, 62, (255, 255, 255, 255), 0); d.rectangle((0, 0, 1079, 1919), outline=(226, 176, 70, 255), width=10); img.convert("RGB").save(out, quality=90)


def run(eps):
    ct = json.loads((ROOT / "episodes/cover_text.json").read_text(encoding="utf-8"))
    for ep in eps:
        data = json.loads((ROOT / f"episodes/{ep}.json").read_text(encoding="utf-8")); o = ROOT / "thumbnails" / ep; o.mkdir(parents=True, exist_ok=True); thumb(ep, data, o / f"{ep}_thumbnail.jpg", ct.get(ep, {}).get("sub_ur", "")); L = data.get("shorts", [])
        for k, sh in enumerate(L, 1):
            ur = sh.get("ur") or ct.get(ep, {}).get("shorts_ur", [""] * 20)[k - 1]; sp = T[ep]["s"][k - 1] if T[ep]["s"] else (lambda q: ("ink:" + q["ink"] if q.get("ink") else q["clip"], (q.get("from", 0) + 3.5) % 9.5, 1, q.get("fx", .5)))(sh["scenes"][sh.get("cover", 0)]); cover(sp, ur, re.sub(r"\s*#Shorts", "", sh["title"]), o / f"{ep}_short{k}_cover.jpg")
        print(ep, 1 + len(L), flush=True)


if __name__ == "__main__": run(sys.argv[1:] or sorted(T))
