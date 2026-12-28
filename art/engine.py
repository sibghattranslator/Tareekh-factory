"""Drawing engine of Tareekh Ki Kahani: our own animated history illustrations (no outside pictures, no copyright problems).
Figures are drawn as vector art with cairo, crowds / light / dust / water / fire are mixed with OpenCV. Used by scenes.py -> clips\\*.mp4"""
import math, subprocess
from functools import lru_cache
import numpy as np, cv2, cairocffi as cairo

W, H, FPS = 1920, 1080, 30
TAU = math.tau
sin, cos, pi = math.sin, math.cos, math.pi


# ------------------------------------------------------------------ vector pen
class Pen:
    def __init__(s, c): s.c = c
    def col(s, rgb, a=1.0): s.c.set_source_rgba(rgb[0] / 255, rgb[1] / 255, rgb[2] / 255, a); return s
    def grad(s, x0, y0, x1, y1, c0, c1, a0=1, a1=1):
        g = cairo.LinearGradient(x0, y0, x1, y1); g.add_color_stop_rgba(0, *[v / 255 for v in c0], a0); g.add_color_stop_rgba(1, *[v / 255 for v in c1], a1); s.c.set_source(g); return s
    def path(s, pts, closed=True, t=.5):
        n = len(pts); s.c.move_to(*pts[0])
        for i in range(n if closed else n - 1):
            g = (lambda k: pts[k % n]) if closed else (lambda k: pts[min(max(k, 0), n - 1)])
            p0, p1, p2, p3 = g(i - 1), g(i), g(i + 1), g(i + 2)
            s.c.curve_to(p1[0] + (p2[0] - p0[0]) * t / 3, p1[1] + (p2[1] - p0[1]) * t / 3, p2[0] - (p3[0] - p1[0]) * t / 3, p2[1] - (p3[1] - p1[1]) * t / 3, *p2)
        if closed: s.c.close_path()
        return s
    def blob(s, pts, t=1.0): s.path(pts, True, t); s.c.fill(); return s
    def poly(s, pts): s.c.move_to(*pts[0]); [s.c.line_to(*p) for p in pts[1:]]; s.c.close_path(); s.c.fill(); return s
    def line(s, pts, w, t=1.0): s.c.set_line_width(w); s.c.set_line_cap(cairo.LINE_CAP_ROUND); s.c.set_line_join(cairo.LINE_JOIN_ROUND); s.path(pts, False, t); s.c.stroke(); return s
    def ell(s, x, y, rx, ry=None, rot=0):
        s.c.save(); s.c.translate(x, y); s.c.rotate(rot); s.c.scale(rx, ry or rx); s.c.arc(0, 0, 1, 0, TAU); s.c.restore(); s.c.fill(); return s
    def limb(s, x0, y0, x1, y1, w0, w1):
        a = math.atan2(y1 - y0, x1 - x0); dx, dy = -sin(a), cos(a); c = s.c
        c.move_to(x0 + dx * w0, y0 + dy * w0); c.line_to(x1 + dx * w1, y1 + dy * w1); c.arc_negative(x1, y1, w1, a + pi / 2, a - pi / 2); c.line_to(x0 - dx * w0, y0 - dy * w0); c.arc_negative(x0, y0, w0, a - pi / 2, a - 3 * pi / 2); c.close_path(); c.fill(); return s


def raster(draw, px, box=(-1, -.1, 1, 1.5)):
    """draw(pen) in units (y up, feet on y=0), px = pixels per unit. Returns (bgra premultiplied, anchor x, anchor y)."""
    x0, y0, x1, y1 = box; w, h = max(2, int((x1 - x0) * px) + 2), max(2, int((y1 - y0) * px) + 2)
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(sf); c.translate(-x0 * px, y1 * px); c.scale(px, -px); draw(Pen(c)); sf.flush()
    a = np.frombuffer(sf.get_data(), np.uint8).reshape(h, sf.get_stride() // 4, 4)[:, :w].copy()
    ys, xs = np.where(a[..., 3] > 0)
    if len(ys) == 0: return a[:1, :1], 0, 0
    t, b, l, r = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    return a[t:b, l:r].copy(), -x0 * px - l, y1 * px - t


# ------------------------------------------------------------------ people
SKIN = (128, 86, 60); STEEL = (150, 156, 165); WOOD = (92, 64, 40); LEATHER = (84, 54, 34)
CLOTH = [(196, 172, 128), (150, 104, 58), (126, 48, 40), (92, 76, 54), (70, 92, 84), (172, 138, 84), (108, 60, 44), (60, 74, 100)]
GOTH = [(86, 74, 70), (120, 44, 38), (70, 82, 70), (104, 90, 72), (66, 70, 90), (134, 112, 80)]


def dk(c, k): return tuple(max(0, min(255, v * k)) for v in c)


def head(p, x, y, kit, tilt=0, s=1.0):
    c = p.c; c.save(); c.translate(x, y); c.rotate(tilt); c.scale(s, s)
    p.col(SKIN).ell(0, 0, .052, .066); p.poly([(.045, .012), (.066, -.012), (.045, -.02)]); p.limb(-.012, -.05, -.02, -.10, .034, .04)
    if kit.get("beard", 1): p.col((38, 28, 24)).blob([(-.02, -.012), (.03, -.026), (.058, -.03), (.052, -.075), (.022, -.105), (-.004, -.07)])
    h = kit.get("hat", "turban")
    if h == "turban":
        q = kit.get("hatc", (214, 200, 168)); p.col(q).blob([(-.07, .012), (-.075, .055), (-.03, .092), (.03, .092), (.066, .058), (.062, .02), (0, .03)])
        p.col(dk(q, .75)).line([(-.066, .03), (0, .058), (.06, .036)], .008).line([(-.06, .062), (0, .08), (.05, .066)], .007); p.col(dk(q, .85)).blob([(-.062, .02), (-.05, -.02), (-.075, -.10), (-.10, -.09), (-.085, -.02)])
    elif h == "helm":
        p.grad(-.06, 0, .06, .05, dk(STEEL, .6), dk(STEEL, 1.15)).blob([(-.064, .01), (-.058, .06), (-.02, .10), (0, .15), (.02, .10), (.058, .06), (.064, .01)], .8); p.col(dk(STEEL, .5)).line([(-.064, .012), (.064, .012)], .012)
        p.col(dk(STEEL, .62)).blob([(-.062, .012), (-.02, .0), (-.03, -.07), (-.06, -.11), (-.09, -.08)])
    elif h == "nasal":
        p.grad(-.06, 0, .06, .05, dk(STEEL, .55), dk(STEEL, 1.1)).blob([(-.062, .01), (-.055, .062), (0, .098), (.055, .062), (.062, .01)], 1); p.col(dk(STEEL, .7)).line([(.054, .03), (.062, -.03)], .012, 0); p.col(dk(STEEL, .45)).line([(-.062, .012), (.062, .012)], .012)
        p.col((70, 46, 28)).blob([(-.06, .0), (-.03, -.03), (-.045, -.09), (-.075, -.08)])
    elif h == "crown":
        p.col((72, 46, 28)).blob([(-.06, .05), (0, .078), (.05, .05), (.03, .02), (-.03, -.02), (-.05, -.10), (-.085, -.09), (-.075, 0)])
        p.grad(-.06, 0, .06, 0, (170, 120, 40), (250, 210, 110)).poly([(-.062, .035), (-.07, .105), (-.038, .07), (-.02, .125), (0, .075), (.02, .125), (.038, .07), (.07, .105), (.062, .035)])
    elif h == "hood": p.col(kit.get("hatc", (92, 76, 54))).blob([(-.08, -.07), (-.082, .03), (-.04, .095), (.03, .09), (.058, .045), (.03, .03), (.02, -.04), (-.01, -.10)])
    elif h == "bare": p.col((44, 32, 26)).blob([(-.06, -.01), (-.056, .05), (0, .078), (.05, .05), (.045, .03), (0, .035), (-.03, 0)])
    elif h == "shako": p.col((24, 24, 28)).poly([(-.055, .02), (-.06, .15), (.06, .15), (.055, .02)]); p.col((210, 170, 80)).ell(.03, .09, .016); p.col((20, 20, 22)).poly([(.045, .02), (.09, .005), (.05, .035)])
    c.restore()


def leg(p, x, y, a, kn, col, boot=LEATHER, L=.235, w=.05):
    kx, ky = x + sin(a) * L, y - cos(a) * L; b = a - kn; fx, fy = kx + sin(b) * L, ky - cos(b) * L
    p.col(col).limb(x, y, kx, ky, w, w * .72); p.col(dk(col, .9)).limb(kx, ky, fx, fy, w * .7, w * .5)
    p.col(boot).limb(kx + (fx - kx) * .55, ky + (fy - ky) * .55, fx, fy, w * .62, w * .55); c = p.c; c.save(); c.translate(fx, fy); c.rotate(b * .6); p.blob([(-.035, .03), (-.04, -.022), (.085, -.026), (.075, .0), (.03, .025)]); c.restore()


def man(p, ph=0., kit=None, walk=1.0, pose="walk"):
    """ph 0..1 = walking phase. kit: cloth, hat, weapon(spear/sword/bow/banner/none), shield(round/kite/None), cloak, armour"""
    k = dict(cloth=CLOTH[1], hat="turban", weapon="spear", shield="round", cloak=None, armour=False); k.update(kit or {}); c = p.c; t = ph * TAU; q = k["cloth"]
    s = sin(t) * walk; bob = abs(cos(t)) * .014 * walk; c.save(); c.translate(0, bob); lean = -.05 * walk
    kn = lambda a: max(0., sin(a + 1.0)) * .85 * walk + .06
    trou = dk(q, .62)
    # far arm + far leg
    if pose == "charge": a1 = 1.2
    leg(p, -.012, .47, -.42 * s, kn(t + pi), dk(trou, .7))
    sx, sy = .02, .80
    if k["weapon"] == "bow": p.col((60, 40, 26)).line([(.30, 1.05), (.38, .80), (.30, .55)], .016); p.col((220, 210, 190)).line([(.30, 1.05), (.12, .80), (.30, .55)], .005, 0)
    if k["cloak"]:
        w = [sin(t * 1 + i * .9) * .022 for i in range(4)]; p.col(dk(k["cloak"], .8)).blob([(.0, .83), (-.085, .80), (-.15 + w[0], .62), (-.21 + w[1], .42), (-.24 + w[2], .26), (-.08 + w[3], .24), (-.02, .5)])
    # near leg
    leg(p, .012, .47, .42 * s, kn(t), trou)
    c.save(); c.translate(0, .47); c.rotate(lean); c.translate(0, -.47)
    # tunic
    sw = .035 * s; p.grad(-.12, .5, .13, .55, dk(q, .62), dk(q, 1.08)).blob([(-.055, .845), (-.105, .78), (-.095, .62), (-.11, .47), (-.135 - abs(sw), .315), (0, .30), (.13 + abs(sw), .315), (.105, .47), (.095, .62), (.11, .77), (.055, .845)], .9)
    p.col(dk(q, .5)).line([(-.02, .45), (-.035 + sw, .32)], .008).line([(.04, .45), (.06 + sw, .32)], .008)
    if k["armour"]: p.grad(-.1, .6, .12, .7, dk(STEEL, .45), dk(STEEL, .95)).blob([(-.055, .85), (-.108, .785), (-.10, .62), (-.105, .50), (.10, .50), (.10, .62), (.112, .775), (.055, .85)], .9); p.col(dk(STEEL, .4)); [p.line([(-.10, y), (0, y - .012), (.10, y)], .006) for y in (.56, .62, .68, .74)]
    p.col(LEATHER).line([(-.10, .505), (0, .49), (.10, .505)], .026); p.col((196, 160, 84)).ell(.05, .495, .014)
    head(p, .012, .93, k, tilt=.0)
    wp = k["weapon"]; hx, hy = .17, .66
    if pose == "raise": hx, hy = .16, 1.10
    elif pose == "strike": hx, hy = .27, .86
    elif pose == "point": hx, hy = .33, .86
    elif wp in ("spear", "banner"): hx, hy = .15 + .01 * s, .62
    else: hx, hy = .10 + .10 * -s, .52
    # weapon in the near hand
    if wp == "spear":
        a = .06 if pose != "strike" else -1.25; ln0, ln1 = -.55, 1.02; ux, uy = sin(a), cos(a); p.col(WOOD).line([(hx + ux * ln0, hy + uy * ln0), (hx + ux * ln1, hy + uy * ln1)], .016, 0)
        tx, ty = hx + ux * ln1, hy + uy * ln1; p.col(dk(STEEL, 1.25)).poly([(tx - uy * .022, ty + ux * .022), (tx + ux * .15, ty + uy * .15), (tx + uy * .022, ty - ux * .022), (tx - ux * .03, ty - uy * .03)])
    elif wp == "banner":
        p.col(WOOD).line([(hx, hy - .6), (hx + .03, hy + 1.25)], .018, 0); f = k.get("flag", (150, 40, 36)); y1 = hy + 1.2; w = lambda i: sin(t - i * 1.1) * .035 * i / 3
        p.grad(hx, 0, hx - .6, 0, f, dk(f, .6)).blob([(hx + .02, y1), (hx - .18, y1 + .02 + w(1)), (hx - .38, y1 - .02 + w(2)), (hx - .60, y1 + w(3)), (hx - .55, y1 - .15 + w(3)), (hx - .60, y1 - .30 + w(3)), (hx - .38, y1 - .33 + w(2)), (hx - .18, y1 - .29 + w(1)), (hx + .015, y1 - .31)], .9)
    elif wp == "sword":
        a = {"raise": .35, "strike": 1.1, "point": 1.45}.get(pose, 2.6); ux, uy = sin(a), cos(a); p.col(dk(STEEL, 1.3)).poly([(hx - uy * .017, hy + ux * .017), (hx + ux * .50 - uy * .012, hy + uy * .50 + ux * .012), (hx + ux * .57, hy + uy * .57), (hx + uy * .017, hy - ux * .017)]); p.col((190, 150, 70)).line([(hx - uy * .06, hy + ux * .06), (hx + uy * .06, hy - ux * .06)], .02, 0)
    ex, ey = (sx + hx) / 2 + .02, (sy + hy) / 2 - .05; p.col(dk(q, .95)).limb(sx, sy, ex, ey, .046, .036); p.col(dk(q, 1.05)).limb(ex, ey, hx, hy, .036, .026); p.col(SKIN).ell(hx, hy, .028)
    sh = k["shield"]
    if sh:
        f = k.get("shieldc", (128, 62, 40)); X, Y = -.03 + .02 * s, .63
        if sh == "round": p.col(dk(f, .5)).ell(X, Y, .155, .185); p.grad(X - .1, Y, X + .12, Y + .1, dk(f, .75), dk(f, 1.25)).ell(X, Y, .138, .168); p.col(dk(STEEL, .9)).ell(X, Y, .04, .048); p.col((206, 170, 96)); [p.ell(X + .09 * cos(i * TAU / 6), Y + .11 * sin(i * TAU / 6), .01) for i in range(6)]
        else: p.col(dk(f, .5)).blob([(X - .13, Y + .17), (X, Y + .22), (X + .13, Y + .17), (X + .10, Y - .08), (X, Y - .30), (X - .10, Y - .08)]); p.grad(X - .1, Y, X + .12, Y + .1, dk(f, .8), dk(f, 1.2)).blob([(X - .11, Y + .155), (X, Y + .20), (X + .11, Y + .155), (X + .085, Y - .07), (X, Y - .27), (X - .085, Y - .07)]); p.col(dk(STEEL, .9)).line([(X, Y + .18), (X, Y - .22)], .014)
    c.restore(); c.restore()


def seated(p, kit, ph=0, throne=True):
    q = kit["cloth"]; b = sin(ph * TAU) * .004
    if throne:
        g = (120, 84, 40); p.grad(-.3, 0, .2, 0, dk(g, .5), g).poly([(-.27, 0), (-.27, 1.32), (-.20, 1.42), (-.13, 1.32), (-.13, .46), (.22, .46), (.22, 0)]); p.col((150, 40, 36)).poly([(-.24, .50), (-.24, 1.22), (-.155, 1.22), (-.155, .50)]); p.col((226, 184, 90)).ell(-.20, 1.43, .035).ell(.22, .66, .03); p.line([(-.13, .66), (.22, .66)], .035, 0).line([(.20, .66), (.20, .46)], .03, 0); p.col(dk(g, .7)).poly([(.10, 0), (.10, .10), (.50, .10), (.50, 0)])
    p.col(dk(q, .7)).blob([(-.12, .47), (-.10, .62), (.10, .64), (.27, .58), (.31, .35), (.30, .12), (.14, .12), (.13, .40)]); p.col(LEATHER).blob([(.20, .17), (.19, .10), (.40, .10), (.38, .14), (.29, .18)])
    p.grad(-.12, .8, .14, .8, dk(q, .65), dk(q, 1.1)).blob([(-.05, 1.0 + b), (-.115, .92 + b), (-.12, .70), (-.11, .48), (.12, .48), (.10, .72), (.11, .92 + b), (.05, 1.0 + b)], .9); p.col((214, 176, 90)).line([(0, .98), (.02, .75), (.02, .50)], .025); p.col(LEATHER).line([(-.11, .54), (.11, .54)], .03)
    p.col(dk(q, 1.05)).limb(.0, .93, .13, .76, .05, .04).limb(.13, .76, .25, .70, .04, .03); p.col(SKIN).ell(.27, .70, .03)
    head(p, .015, 1.08 + b, kit)


# ------------------------------------------------------------------ animals
def horse(p, ph=0., col=(96, 62, 40), gait="gallop", tack=(120, 40, 36)):
    c = p.c; t = ph * TAU; g = gait == "gallop"; amp = 1. if g else (.42 if gait == "walk" else .16); t = t if gait != "stand" else .9
    off = (0, .10, .48, .60) if g else (0, .5, .25, .75)
    c.save(); c.translate(0, (.045 * sin(t + 2.2) if g else .008 * sin(2 * t) * (amp > 0))); c.translate(0, .75); c.rotate(.055 * sin(t + .8) if g else 0); c.translate(0, -.75); far = dk(col, .55)

    def fore(o, cc):
        a = t + o * TAU; up = (.12 + .78 * sin(a)) if g else amp * .75 * sin(a); fl = max(0., cos(a)) * (1.55 if g else .9 * amp); x, y = .33, .62; kx, ky = x + sin(up) * .27, y - cos(up) * .27; b = up - fl; fx, fy = kx + sin(b) * .25, ky - cos(b) * .25; h = b - .35 * (fl > .3) + .25 * (fl <= .3)
        p.col(cc).limb(x - .01, y + .06, kx, ky, .088, .042).limb(kx, ky, fx, fy, .036, .024); hx, hy = fx + sin(h) * .075, fy - cos(h) * .075; p.limb(fx, fy, hx, hy, .027, .03); p.col((30, 24, 22)).limb(fx + (hx - fx) * .75, fy + (hy - fy) * .75, hx + .012, hy, .032, .036)

    def hind(o, cc):
        a = t + o * TAU; up = (.10 + .72 * sin(a)) if g else amp * .7 * sin(a); fl = max(0., cos(a)) * (1.15 if g else .7 * amp); x, y = -.31, .74; kx, ky = x + .10 * 1 + sin(up) * .14, y - .16 - .03 * cos(up); hk = up - .55 - fl * .45; ox, oy = kx + sin(hk) * .25, ky - cos(hk) * .25; b = hk + .62 + fl * .1 - (.5 * fl); fx, fy = ox + sin(b) * .25, oy - cos(b) * .25; h = b + .25 - fl * .6
        p.col(cc).limb(x, y, kx, ky, .155, .092).limb(kx, ky, ox, oy, .088, .036).limb(ox, oy, fx, fy, .036, .025); hx, hy = fx + sin(h) * .075, fy - cos(h) * .075; p.limb(fx, fy, hx, hy, .028, .031); p.col((30, 24, 22)).limb(fx + (hx - fx) * .75, fy + (hy - fy) * .75, hx + .012, hy, .032, .037)
    fore(off[3], far); hind(off[1], far)
    fl = (.34 if g else .06); w = sin(t + 1) * .05; p.col((34, 26, 22)).blob([(-.44, .92), (-.55 - fl * .4, .93 + fl * .1 + w), (-.66 - fl, .80 + fl * .32 + w), (-.80 - fl * .9, .58 + fl * .5 - w), (-.62 - fl * .5, .60 + fl * .4), (-.52, .74)])
    n = .03 * sin(t + .4) if g else .012 * sin(t * 2) * (amp > 0); e = .06 if g else 0
    body = [(.28, 1.0), (.05, .945), (-.16, .965), (-.33, .97), (-.45, .88), (-.485, .72), (-.40, .60), (-.24, .56), (-.04, .49), (.18, .455), (.36, .52), (.465, .66), (.515, .79), (.64 + e, .98 + n), (.74 + e, 1.06 + n), (.79 + e, 1.03 + n), (.90 + e, .90 + n), (.985 + e, .84 + n), (1.045 + e, .875 + n), (1.03 + e, .945 + n), (.93 + e, 1.10 + n), (.85 + e, 1.235 + n), (.80 + e, 1.27 + n), (.70 + e, 1.235 + n), (.50, 1.12)]
    p.grad(0, 1.1, 0, .45, dk(col, 1.18), dk(col, .72)).blob(body, .95); p.col(dk(col, 1.0)).poly([(.80 + e, 1.24 + n), (.785 + e, 1.355 + n), (.845 + e, 1.25 + n)]); p.col((22, 16, 14)).ell(.905 + e, 1.105 + n, .013)
    m = [(.83 + e, 1.29 + n), (.70 + e, 1.27 + n)] + [(.58 - .02 * i + e * .5, 1.20 - .055 * i) for i in range(4)]; s = .11 if g else .02; p.col((34, 26, 22)).blob(m + [(.42 - s, 1.02 + .05 * sin(t)), (.52 - s, 1.13 + .05 * sin(t + 1)), (.64 + e - s, 1.24 + .04 * sin(t + 2)), (.76 + e - s, 1.33 + n)])
    p.col(tack).line([(.74 + e, 1.23 + n), (.84 + e, 1.02 + n)], .02, 0).line([(.95 + e, 1.04 + n), (.92 + e, .885 + n)], .018, 0).line([(.92 + e, .93 + n), (.55, .99), (.28, 1.06)], .012)
    hind(off[0], dk(col, .92)); fore(off[2], dk(col, .92)); p.col(tack).blob([(.32, 1.01), (.10, .97), (-.10, .975), (-.12, .76), (.05, .70), (.30, .76)]); p.col((214, 176, 90)).line([(-.115, .77), (.05, .715), (.295, .77)], .014)
    c.restore()


def rider(p, ph=0., kit=None, col=(96, 62, 40), gait="gallop", pose="ride"):
    k = dict(cloth=CLOTH[1], hat="turban", weapon="spear", shield="round", cloak=(120, 40, 36), armour=False); k.update(kit or {}); q = k["cloth"]; horse(p, ph, col, gait, k.get("tack", (120, 40, 36))); c = p.c; t = ph * TAU; g = gait == "gallop"
    c.save(); c.translate(.10, .98 + (.05 * sin(t + 2.6) if g else .006 * sin(2 * t))); c.rotate(-.22 if g else -.02)
    if k["cloak"]:
        s = 1 if g else .25; w = [sin(t * 1 - i) * .05 * s for i in range(4)]; p.grad(0, .5, -.6, .3, k["cloak"], dk(k["cloak"], .6)).blob([(.02, .48), (-.07, .46), (-.10 - .22 * s, .36 + .12 * s + w[1]), (-.12 - .48 * s, .20 + .24 * s + w[2]), (-.13 - .62 * s, .02 + .32 * s + w[3]), (-.10 - .36 * s, -.02 + .20 * s + w[2]), (-.08, .08)])
    wp = k["weapon"]; hx, hy = {"raise": (.16, .72), "point": (.36, .47)}.get(pose, (.23, .24))
    p.grad(-.1, .2, .12, .3, dk(q, .62), dk(q, 1.1)).blob([(-.05, .50), (-.105, .43), (-.095, .25), (-.12, .02), (.12, .02), (.095, .25), (.11, .42), (.05, .50)], .9)
    if k["armour"]: p.grad(-.1, .2, .12, .35, dk(STEEL, .45), dk(STEEL, 1.0)).blob([(-.05, .51), (-.108, .44), (-.10, .25), (-.10, .12), (.10, .12), (.10, .25), (.112, .43), (.05, .51)], .9)
    p.col(dk(q, .72)).limb(.02, .04, .20, -.12, .085, .055).limb(.20, -.12, .13, -.37, .052, .036); p.col(LEATHER).limb(.155, -.26, .13, -.38, .045, .04).blob([(.09, -.35), (.09, -.42), (.24, -.41), (.22, -.375), (.17, -.35)]); p.col(LEATHER).line([(-.10, .12), (.10, .12)], .028)
    head(p, .02, .595, k)
    if wp in ("spear", "banner"):
        a = -1.32 if (g and wp == "spear") else .10; a = -a if g and wp == "spear" else a; ux, uy = sin(a), cos(a); l0, l1 = (-.62, 1.05) if g and wp == "spear" else (-.45, 1.15); p.col(WOOD).line([(hx + ux * l0, hy + uy * l0), (hx + ux * l1, hy + uy * l1)], .017, 0); tx, ty = hx + ux * l1, hy + uy * l1
        if wp == "spear": p.col(dk(STEEL, 1.25)).poly([(tx - uy * .024, ty + ux * .024), (tx + ux * .16, ty + uy * .16), (tx + uy * .024, ty - ux * .024)])
        else:
            f = k.get("flag", (150, 40, 36)); w = lambda i: sin(t * (1 if g else 1) - i * 1.1) * .04 * i / 3; p.col(f).blob([(tx, ty), (tx - .18, ty + w(1)), (tx - .40, ty - .02 + w(2)), (tx - .66, ty + w(3)), (tx - .58, ty - .15 + w(3)), (tx - .66, ty - .30 + w(3)), (tx - .40, ty - .33 + w(2)), (tx - .18, ty - .30 + w(1)), (tx - .03, ty - .31)], .9)
    elif wp == "sword":
        a = {"raise": .5, "point": 1.4}.get(pose, 1.0); ux, uy = sin(a), cos(a); p.col(dk(STEEL, 1.3)).poly([(hx - uy * .018, hy + ux * .018), (hx + ux * .55, hy + uy * .55), (hx + ux * .62, hy + uy * .62), (hx + uy * .018, hy - ux * .018)]); p.col((190, 150, 70)).line([(hx - uy * .06, hy + ux * .06), (hx + uy * .06, hy - ux * .06)], .022, 0)
    ex, ey = hx * .5 + .03, (.42 + hy) / 2 - .06; p.col(dk(q, .98)).limb(.02, .43, ex, ey, .05, .038).limb(ex, ey, hx, hy, .038, .028); p.col(SKIN).ell(hx, hy, .03)
    if k["shield"]: f = k.get("shieldc", (128, 62, 40)); p.col(dk(f, .5)).ell(-.05, .20, .15, .175); p.grad(-.15, .1, .08, .3, dk(f, .75), dk(f, 1.25)).ell(-.05, .20, .133, .158); p.col(dk(STEEL, .9)).ell(-.05, .20, .04, .046)
    c.restore()


def camel(p, ph=0., col=(158, 120, 76), load=True, man_kit=None):
    c = p.c; t = ph * TAU; far = dk(col, .6); c.save(); c.translate(0, .01 * sin(2 * t))

    def lg(x, y, a, cc, h=False):
        up = .36 * sin(a); fl = max(0., cos(a)) * .75; L = .39; kx, ky = x + sin(up) * L, y - cos(up) * L; b = up - fl * (1 if not h else .8); fx, fy = kx + sin(b) * .40, ky - cos(b) * .40; p.col(cc).limb(x, y + .05, kx, ky, .095 if not h else .12, .042).limb(kx, ky, fx, fy, .04, .026); p.ell(kx, ky, .045); p.blob([(fx - .04, fy + .035), (fx - .055, fy - .015), (fx + .085, fy - .018), (fx + .06, fy + .02)])
    lg(.36, .80, t + pi, far); lg(-.38, .80, t + pi * 1.5, far, True); n = .02 * sin(2 * t)
    p.col(dk(col, .7)).line([(-.54, 1.06), (-.62, .92), (-.60, .74)], .03)
    p.grad(0, 1.6, 0, .7, dk(col, 1.15), dk(col, .72)).blob([(.40, 1.16), (.22, 1.20), (.10, 1.36), (-.03, 1.47), (-.15, 1.37), (-.28, 1.20), (-.46, 1.14), (-.56, 1.0), (-.50, .82), (-.25, .77), (.10, .74), (.36, .76), (.50, .86), (.66, .94 + n), (.80, 1.12 + n), (.86, 1.36 + n), (.90, 1.44 + n), (1.04, 1.40 + n), (1.14, 1.42 + n), (1.15, 1.50 + n), (1.04, 1.58 + n), (.90, 1.63 + n), (.80, 1.58 + n), (.74, 1.40 + n), (.66, 1.20 + n), (.54, 1.13)], .95); p.col(dk(col, .8)).poly([(.86, 1.60 + n), (.82, 1.70 + n), (.90, 1.62 + n)]); p.col((24, 18, 14)).ell(.985, 1.545 + n, .013)
    p.col((110, 34, 30)).line([(1.03, 1.55 + n), (1.06, 1.42 + n)], .016, 0).line([(.90, 1.60 + n), (.92, 1.44 + n)], .016, 0)
    if load: p.col((140, 44, 38)).blob([(.24, 1.21), (.0, 1.40), (-.24, 1.21), (-.26, .92), (-.02, .86), (.24, .92)], .7); p.col((206, 168, 92)).line([(-.25, .94), (-.02, .88), (.23, .94)], .02); p.col((120, 88, 52)).blob([(-.23, 1.18), (-.02, 1.23), (.20, 1.18), (.19, .96), (-.02, .92), (-.22, .96)], .8); p.col((70, 46, 28)).line([(-.12, 1.20), (-.12, .94)], .014).line([(.08, 1.20), (.08, .94)], .014)
    lg(.36, .80, t, dk(col, .95)); lg(-.38, .80, t + pi * .5, dk(col, .95), True)
    if man_kit:
        c.save(); c.translate(-.04, 1.36); k = dict(cloth=CLOTH[0], hat="turban"); k.update(man_kit); q = k["cloth"]; p.col(dk(q, .7)).limb(0, .08, .20, .0, .075, .05).limb(.20, 0, .17, -.24, .048, .034); p.grad(-.1, .2, .12, .3, dk(q, .62), dk(q, 1.1)).blob([(-.05, .50), (-.11, .42), (-.12, .02), (.13, .02), (.11, .42), (.05, .50)], .9); p.col(q).limb(.02, .42, .12, .24, .045, .035).limb(.12, .24, .25, .22, .034, .026); head(p, .02, .595, k); c.restore()
    c.restore()


def elephant(p, ph=0., col=(112, 106, 104), men=True, kit=None):
    c = p.c; t = ph * TAU; far = dk(col, .6)

    def lg(x, a, cc): up = .22 * sin(a); fl = max(0., cos(a)) * .4; kx, ky = x + sin(up) * .42, .84 - cos(up) * .40; b = up - fl; fx, fy = kx + sin(b) * .40, ky - cos(b) * .40; p.col(cc).limb(x, .86, kx, ky, .19, .13).limb(kx, ky, fx, fy + .03, .13, .12); p.col(dk(cc, 1.35)); [p.ell(fx + .04 * i + .03, fy - .06, .02, .024) for i in range(3)]
    c.save(); c.translate(0, .012 * sin(2 * t)); lg(.40, t + pi, far); lg(-.50, t + pi * 1.5, far); tr = .06 * sin(t); r = kit.get("trunk", 0) if kit else 0
    p.col(dk(col, .75)).line([(-.80, 1.30), (-.90, 1.05), (-.88, .80)], .035)
    p.grad(0, 1.8, 0, .6, dk(col, 1.2), dk(col, .7)).blob([(.42, 1.66), (.10, 1.76), (-.25, 1.74), (-.60, 1.58), (-.80, 1.30), (-.80, .95), (-.60, .72), (-.2, .64), (.25, .66), (.52, .78), (.66, 1.0), (.62, 1.45)], .95)
    p.grad(.6, 1.9, 1.2, 1, dk(col, 1.25), dk(col, .8)).blob([(.55, 1.60), (.70, 1.86), (.92, 1.92), (1.08, 1.78), (1.16, 1.52), (1.24, 1.25 + tr), (1.28 + tr, .95), (1.30 + tr * 2, .62), (1.42 + tr * 2, .46 + r), (1.40 + tr * 2, .36 + r), (1.24 + tr * 2, .40), (1.14 + tr, .70), (1.06, 1.02), (.92, 1.18), (.74, 1.15), (.60, 1.30)], .95)
    p.col((232, 222, 196)).blob([(1.02, 1.16), (1.12, 1.02), (1.34, .98), (1.52, 1.10), (1.36, 1.04), (1.16, 1.12), (1.06, 1.24)]); p.col((22, 18, 18)).ell(1.0, 1.56, .02); e = .05 * sin(t * 1); p.col(dk(col, .82)).blob([(.80, 1.76), (.62 - e, 1.82), (.44 - e, 1.62), (.44 - e, 1.32), (.58 - e, 1.10), (.72, 1.22), (.84, 1.46)]); p.col(dk(col, .62)).line([(.70 - e, 1.72), (.54 - e, 1.50), (.58 - e, 1.20)], .012)
    lg(.40, t, dk(col, .95)); lg(-.50, t + pi * .5, dk(col, .95)); f = (142, 40, 36); p.grad(0, 1.7, 0, .9, f, dk(f, .7)).blob([(.34, 1.70), (.05, 1.77), (-.28, 1.74), (-.50, 1.62), (-.52, 1.0), (-.10, .92), (.34, 1.0)], .7); p.col((222, 182, 90)).line([(-.51, 1.02), (-.10, .94), (.33, 1.02)], .03).line([(-.50, 1.12), (-.10, 1.04), (.33, 1.12)], .012)
    if men:
        p.col((104, 72, 40)).poly([(-.40, 1.72), (-.44, 2.06), (.20, 2.06), (.16, 1.74)]); p.col((204, 164, 84)).line([(-.44, 2.06), (.20, 2.06)], .03, 0).line([(-.42, 1.88), (.18, 1.88)], .016, 0)
        for x, w in ((-.24, "spear"), (.06, "bow")):
            c.save(); c.translate(x, 1.62); c.rectangle(-1, .42, 3, 3); c.clip(); man(p, 0, dict(kit or {}, weapon=w, shield=None), 0); c.restore()
        c.save(); c.translate(.62, 1.42); k = dict(kit or {}); q = k.get("cloth", CLOTH[0]); p.col(q).limb(0, .40, .0, .66, .08, .07).limb(0, .64, .18, .52, .04, .03); head(p, 0, .80, dict(k, hat="turban")); c.restore()
    c.restore()


# ------------------------------------------------------------------ ships
def ship(p, t=0., sail=(214, 196, 158), men=9, oars=True, furl=False, seed=0):
    """Mediterranean galley with a lateen sail. length about 2.6 units, water line at y=0"""
    c = p.c; w = (104, 70, 42); r = np.random.default_rng(seed); c.rectangle(-3, -.075, 6, 6); c.clip()
    if not furl:
        b = .10 + .03 * sin(t); p.col((60, 42, 28)).line([(.05, .30), (.12, 2.05)], .05, 0); y0, y1 = (-.95, .85), (.95, 2.42)
        p.grad(-.9, .8, .9, 2.0, dk(sail, 1.05), dk(sail, .68)).blob([(-.93, .84), (-.45, 1.25), (.1, 1.72), (.93, 2.38), (.86 + b, 1.85), (.80 + b * 1.6, 1.30), (.62 + b, .78), (.1, .62 - b * .3), (-.45, .66)], .55); p.col(dk(sail, .55))
        for f in (.25, .5, .75): p.line([(-.93 + 1.86 * f, .84 + 1.54 * f), (-.50 + 1.25 * f + b * f, .70 + .22 * f)], .009)
        p.col((60, 42, 28)).line([y0, (.0, 1.66), y1], .042); p.col((70, 52, 36)).line([(.12, 2.05), (1.22, .52)], .008, 0).line([(.12, 2.05), (-1.18, .55)], .008, 0); f = (150, 40, 36); u = sin(t * 2) * .04; p.col(f).blob([(.13, 2.12), (-.05, 2.16 + u), (-.30, 2.10 - u), (-.05, 2.02 + u), (.13, 2.03)])
    else: p.col((60, 42, 28)).line([(.05, .30), (.10, 2.0)], .05, 0).line([(-.8, 1.28), (.9, 2.1)], .05, 0); p.col(dk(sail, .6)).line([(-.7, 1.28), (.1, 1.62), (.8, 2.02)], .10)
    for i in range(men):
        x = -.85 + 1.7 * i / max(1, men - 1) + r.uniform(-.03, .03); q = CLOTH[int(r.integers(len(CLOTH)))]; h = .52 + r.uniform(-.03, .04) + .01 * sin(t * 2 + i); p.col(q).limb(x, .30, x, h - .04, .075, .06); c.save(); c.translate(x, h + .05); c.scale(1.05, 1.05); head(p, 0, 0, dict(hat=("turban", "turban", "helm")[int(r.integers(3))], hatc=dk((214, 200, 168), r.uniform(.7, 1.05)))); c.restore()
        if i % 2: p.col(WOOD).line([(x + .06, .30), (x + .09, 1.02)], .014, 0); p.col(dk(STEEL, 1.2)).poly([(x + .072, 1.02), (x + .093, 1.12), (x + .11, 1.02)])
    hull = [(-1.32, .78), (-1.16, .50), (-.8, .36), (0, .31), (.8, .37), (1.18, .52), (1.42, .92), (1.38, .60), (1.20, .16), (.95, -.12), (0, -.2), (-.9, -.12), (-1.18, .12), (-1.34, .5)]
    p.grad(0, .6, 0, -.1, dk(w, 1.2), dk(w, .5)).blob(hull, .8); p.col(dk(w, .55))
    for y in (.22, .10, -.02): p.line([(-1.2, y + .16), (-.7, y + .02), (0, y - .02), (.75, y + .03), (1.24, y + .2)], .010)
    p.col((196, 150, 74)).line([(-1.28, .70), (-1.10, .46), (-.7, .35), (0, .315), (.7, .36), (1.12, .49), (1.40, .90)], .035)
    for i in range(7): x = -.78 + i * .26; f = [(128, 50, 40), (150, 120, 66), (70, 84, 92)][i % 3]; p.col(dk(f, .5)).ell(x, .25, .09, .1); p.col(f).ell(x, .25, .075, .085); p.col(STEEL).ell(x, .25, .02)
    if oars:
        for i in range(9): x = -.8 + i * .2; a = -.5 + .35 * sin(t * 2.0 + i * .12); p.col((120, 88, 56)).line([(x, .16), (x + sin(a) * .62, .16 - cos(a) * .42)], .018, 0)


# ------------------------------------------------------------------ buildings (y up, ground = 0)
STONE = (150, 122, 92)


def crenel(p, x0, x1, y, h=.06, w=.052):
    n = max(3, int((x1 - x0) / (w * 1.7))); s = (x1 - x0) / n
    for i in range(n): p.poly([(x0 + i * s, y - .01), (x0 + i * s, y + h), (x0 + i * s + s * .58, y + h), (x0 + i * s + s * .58, y - .01)])


def box(p, x0, x1, y0, y1, c, lit=1.12, dark=.62, cren=True): p.grad(x0, 0, x1, 0, dk(c, dark), dk(c, lit)).poly([(x0, y0), (x0, y1), (x1, y1), (x1, y0)]); cren and crenel(p, x0, x1, y1)


def arch(p, x, y, w, h, col, a=1, horseshoe=False):
    c = p.c; p.col(col, a); r = w / 2 * (1.12 if horseshoe else 1); yc = y + h - r; c.move_to(x - w / 2, y); c.line_to(x - w / 2, yc - (.35 * r if horseshoe else 0)); c.arc_negative(x, yc, r, pi + (.32 if horseshoe else 0), -.32 if horseshoe else 0); c.line_to(x + w / 2, y); c.close_path(); c.fill()


def windows(p, x0, x1, y0, y1, n, seed=0, col=(255, 196, 96), s=.022):
    r = np.random.default_rng(seed)
    for _ in range(n): x, y = r.uniform(x0, x1), r.uniform(y0, y1); arch(p, x, y, s, s * 1.9, col, r.uniform(.6, 1))


def castle(p, c=STONE, lit=0, seed=0, gate=True):
    """stone fortress about 3 wide and 1.7 high"""
    box(p, -.45, .35, .3, 1.25, dk(c, .8)); box(p, -.28, .02, 1.2, 1.62, dk(c, .85)); box(p, -1.55, 1.55, 0, .62, c)
    for x, h, w in ((-1.5, .98, .34), (1.5, .92, .34), (-.62, .88, .28), (.62, .88, .28)): box(p, x - w / 2, x + w / 2, 0, h, dk(c, 1.02)); p.col(dk(c, .42)); arch(p, x, h * .62, .05, .14, dk(c, .3))
    p.col(dk(c, .62)); r = np.random.default_rng(seed); [p.line([(x, y), (x + r.uniform(.05, .12), y)], .010, 0) for x, y in zip(r.uniform(-1.5, 1.4, 60), r.uniform(.05, .58, 60))]
    if gate: arch(p, 0, 0, .40, .50, dk(c, .22)); p.col((70, 46, 30)); [p.line([(x, 0), (x, .34)], .018, 0) for x in (-.13, -.065, 0, .065, .13)]
    if lit: windows(p, -1.4, 1.4, .2, .5, 10 * lit, seed); windows(p, -.4, .3, .7, 1.15, 8 * lit, seed + 1)


def minaret(p, x, h, c, w=.12): box(p, x - w / 2, x + w / 2, 0, h, c); box(p, x - w * .32, x + w * .32, h + .06, h + .26, dk(c, 1.05), cren=False); p.col((196, 150, 74)).blob([(x - w * .36, h + .26), (x, h + .42), (x + w * .36, h + .26)]).line([(x, h + .38), (x, h + .52)], .012, 0); arch(p, x, h * .7, w * .4, .12, dk(c, .4)); arch(p, x, h * .4, w * .4, .12, dk(c, .4))


def dome(p, x, y, r, c): p.grad(x - r, y, x + r, y, dk(c, .6), dk(c, 1.2)).blob([(x - r, y), (x - r * 1.06, y + r * .45), (x - r * .55, y + r * 1.05), (x, y + r * 1.45), (x + r * .55, y + r * 1.05), (x + r * 1.06, y + r * .45), (x + r, y)], .9); p.col((214, 170, 90)).line([(x, y + r * 1.35), (x, y + r * 1.8)], .02 * max(.5, r * 3), 0)


def city(p, c=(170, 134, 98), seed=1, lit=0, style="east", w=5.0):
    r = np.random.default_rng(seed)
    for row, (n, hh, k) in enumerate(((26, .75, .72), (22, .55, .86), (18, .38, 1.0))):
        for i in range(n):
            x = -w / 2 + w * (i + r.uniform(.1, .9)) / n; a = r.uniform(.14, .34); h = hh * r.uniform(.6, 1.15); q = dk(c, k * r.uniform(.88, 1.1)); box(p, x - a / 2, x + a / 2, 0, h, q, cren=r.random() < .4)
            if r.random() < .2 and style == "east": dome(p, x, h, a * .36, dk((120, 150, 150), k))
            for _ in range(2): arch(p, x + r.uniform(-a * .3, a * .3), h * r.uniform(.35, .7), .024, .055, (255, 196, 100) if lit and r.random() < lit else dk(c, .3))
        if style == "east" and row < 2: [minaret(p, x, 1.25 - row * .25 + r.uniform(-.1, .15), dk(c, k * 1.05)) for x in ((-1.4, .5, 1.9) if row == 0 else (-.55, 1.2))]
        if style == "east" and row == 0: dome(p, -.6, .85, .36, (96, 146, 150)); box(p, -1.0, -.2, 0, .86, dk(c, .8))
        if style == "goth" and row == 0:
            for x, h in ((-.7, 1.25), (.1, 1.45), (1.1, 1.1)): box(p, x - .14, x + .14, 0, h, dk(c, .78)); p.col((92, 58, 48)).poly([(x - .17, h + .02), (x, h + .42), (x + .17, h + .02)])
    box(p, -w / 2, w / 2, 0, .24, dk(c, 1.06)); [box(p, x - .09, x + .09, 0, .36, dk(c, 1.1)) for x in np.linspace(-w / 2 + .2, w / 2 - .2, 7)]; arch(p, 0, 0, .16, .22, dk(c, .22))


def temple(p, c=(176, 138, 100), lit=0):
    """old Indian temple by the sea"""
    p.grad(-1.3, 0, 1.3, 0, dk(c, .7), dk(c, 1.1)).poly([(-1.35, 0), (-1.3, .14), (1.3, .14), (1.35, 0)]).poly([(-1.2, .14), (-1.16, .24), (1.16, .24), (1.2, .14)])
    def tower(x, w, y, h, k):
        L = []; n = 9
        for i in range(n + 1): f = i / n; L.append((w * (1 - f ** 2.1 * .74), y + h * f))
        p.grad(x - w, 0, x + w, 0, dk(c, k * .62), dk(c, k * 1.2)).blob([(x - a, b) for a, b in L] + [(x + a, b) for a, b in L[::-1]], .6); p.col(dk(c, k * .5)); [p.line([(x - a, b), (x + a, b)], .012, 0) for a, b in L[1:]]; [p.line([(x + s * a * .5, b) for a, b in L], .010, .6) for s in (-1, 1)]; p.col(dk(c, k * 1.1)).ell(x, y + h + .03, w * .42, .045); p.col((222, 178, 90)).blob([(x - .035, y + h + .07), (x, y + h + .2), (x + .035, y + h + .07)])
    tower(.55, .46, .24, 1.75, 1.0); tower(-.25, .36, .24, .95, .95); tower(-.85, .26, .24, .55, .9)
    for x in np.linspace(-1.08, .1, 9): p.grad(x - .03, 0, x + .03, 0, dk(c, .55), dk(c, 1.2)).poly([(x - .028, .24), (x - .028, .60), (x + .028, .60), (x + .028, .24)])
    p.col(dk(c, 1.05)).poly([(-1.16, .60), (-1.12, .68), (.14, .68), (.18, .60)]); arch(p, .55, .24, .2, .36, (255, 190, 90) if lit else dk(c, .25)); f = (214, 96, 40); p.col((80, 56, 36)).line([(.55, 2.15), (.55, 2.55)], .016, 0); p.col(f).poly([(.55, 2.55), (.90, 2.46), (.55, 2.36)])


def tent(p, c=(196, 172, 128)): p.grad(-.5, 0, .5, 0, dk(c, .6), dk(c, 1.12)).poly([(-.55, 0), (-.36, .42), (0, .74), (.36, .42), (.55, 0)]); p.col(dk(c, .3)).poly([(-.10, 0), (0, .50), (.12, 0)]); p.col(dk(c, .55)).line([(-.36, .42), (0, .36), (.36, .42)], .012); p.col((150, 40, 36)).poly([(0, .74), (0, .92), (-.16, .86), (0, .82)])


def palm(p, seed=0, sw=0.):
    r = np.random.default_rng(seed); b = r.uniform(-.14, .14); p.col((84, 62, 44)).line([(0, 0), (b * .5, .55), (b, 1.05)], .055); X, Y = b, 1.07
    for i in range(11): a = -2.9 + i * .58 + r.uniform(-.1, .1); L = .46 * r.uniform(.85, 1.15); ex, ey = X + cos(a) * L, Y + sin(a) * L * .5 + .10 + sw * .04 * cos(i); p.col(dk((62, 86, 48), r.uniform(.7, 1.15))).blob([(X, Y), ((X + ex) / 2, max(Y, ey) + .09), (ex, ey - .12), ((X + ex) / 2, max(Y, ey) + .0)], .9)


def tomb(p, c=(178, 140, 104)): box(p, -.8, .8, 0, .85, c, cren=False); p.col(dk(c, 1.12)).poly([(-.86, .85), (-.86, .93), (.86, .93), (.86, .85)]); dome(p, 0, .93, .52, (150, 160, 150)); arch(p, 0, 0, .46, .66, dk(c, .55)); arch(p, 0, 0, .34, .55, (62, 42, 30)); p.col((30, 20, 16)).line([(0, 0), (0, .5)], .014, 0); [arch(p, x, .12, .18, .42, dk(c, .62)) for x in (-.55, .55)]


def doors(p, op=0., c=(110, 72, 42)):
    """the famous carved wooden doors, 1.5 wide, 2.2 high"""
    for s in (-1, 1):
        w = .74 * (1 - op * .75); x0, x1 = s * .02, s * (.02 + w); p.grad(x0, 0, x1, 0, dk(c, .75), dk(c, 1.15)).poly([(x0, 0), (x0, 2.2), (x1, 2.2), (x1, 0)]); p.col(dk(c, .45)).line([(x0, 0), (x0, 2.2), (x1, 2.2), (x1, 0)], .03, 0); cx = (x0 + x1) / 2
        for j in range(5): y = .24 + j * .43; k = w / .74; p.col(dk(c, .5)).poly([(cx - .28 * k, y - .17), (cx - .28 * k, y + .17), (cx + .28 * k, y + .17), (cx + .28 * k, y - .17)]); p.col(dk(c, 1.3)); [p.poly([(cx + k * .15 * cos(a + q), y + .15 * sin(a + q)) for q in (0, .22, .44)] + [(cx, y)]) for a in np.arange(0, TAU, TAU / 6)]; p.col((206, 164, 88)).ell(cx, y, .035 * k, .035)
    p.col((190, 146, 72)).ell(-.10, 1.05, .035).ell(.10, 1.05, .035)


# ------------------------------------------------------------------ textures, sky, water, fire
@lru_cache(None)
def noise(seed=0, w=1024, h=1024, base=4, octv=6, gain=.55):
    """tileable cloud noise 0..1"""
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); a = 1.
    for o in range(octv):
        n = base * 2 ** o
        if n > min(w, h) // 2: break
        g = r.random((n, n)).astype(np.float32); g = np.pad(g, 3, mode="wrap"); k = cv2.resize(g, ((n + 6) * w // n, (n + 6) * h // n), interpolation=cv2.INTER_CUBIC); out += a * k[3 * h // n:3 * h // n + h, 3 * w // n:3 * w // n + w]; a *= gain
    out -= out.min(); return out / out.max()


def roll(tex, dx, dy, w, h):
    y = (np.arange(h) + int(dy)) % tex.shape[0]; x = (np.arange(w) + int(dx)) % tex.shape[1]; return tex[y][:, x]


def rgb(c): return np.array([c[2], c[1], c[0]], np.float32)


def sky(top, mid, low, sun=None, sunc=(255, 230, 180), glow=1.0, clouds=.35, cloudc=(255, 200, 150), seed=1, horizon=.62, stars=0, w=W + 160, h=H):
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]; a, b, c = rgb(top), rgb(mid), rgb(low); k = np.clip(y / horizon, 0, 1); im = np.where(k < .6, a + (b - a) * (k / .6), b + (c - b) * ((k - .6) / .4)); im = np.repeat(im, w, 1).astype(np.float32)
    if stars:
        r = np.random.default_rng(seed + 9); n = np.zeros((h, w), np.float32); m = int(700 * stars); n[r.integers(0, int(h * horizon), m), r.integers(0, w, m)] = r.random(m) ** 3 * 255; im += (cv2.GaussianBlur(n, (0, 0), .8) * 2.2)[..., None]
    if clouds:
        n = cv2.resize(noise(seed, 1024, 1024, 3, 7), (w * 2, int(h * .7)))[:, :w]; q = np.zeros((h, w), np.float32); q[:n.shape[0]] = np.clip((n - .48) * 3.2, 0, 1) * np.linspace(.6, 1, n.shape[0])[:, None]; q = cv2.GaussianBlur(q, (0, 0), 3) * clouds; im = im * (1 - q[..., None]) + rgb(cloudc) * q[..., None]
    if sun:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); d = np.hypot(xx - sun[0], yy - sun[1]); r = sun[2]; im += rgb(sunc) * (np.exp(-(d / (r * 5)) ** 1.1) * .42 * glow + np.exp(-(d / (r * 1.9)) ** 2) * .30 * glow)[..., None]; m = np.clip((r - d) + .5, 0, 1)[..., None]; im = im * (1 - m) + (rgb(sunc) * .35 + 255 * .65) * m
    return np.clip(im, 0, 255).astype(np.uint8)


def ridge(w, y0, amp, seed, rough=5, base=2):
    n = noise(100 + seed, 2048, 64, 2, 4)[0]
    r = np.random.default_rng(seed); x = np.linspace(0, 1, w); y = np.zeros(w); a = 1.
    for o in range(rough): k = base * 2 ** o; g = r.uniform(-1, 1, k + 3); xi = x * k; i = xi.astype(int); f = xi - i; f = f * f * (3 - 2 * f); y += a * (g[i] * (1 - f) + g[i + 1] * f); a *= .5
    return y0 - amp * y


def fill_below(im, ys, col, col2=None, tex=0, seed=0):
    """paint land below the line ys (array) with a vertical gradient col -> col2"""
    h, w = im.shape[:2]; yy = np.arange(h, dtype=np.float32)[:, None]; m = np.clip(yy - ys[None, :w] + .5, 0, 1)[..., None]; k = np.clip((yy - ys.min()) / max(1, h - ys.min()), 0, 1)[..., None]; c = rgb(col) * (1 - k) + rgb(col2 or dk(col, .5)) * k; c = np.repeat(c, w, 1) if c.shape[1] == 1 else c
    if tex: n = cv2.resize(noise(seed + 40, 1024, 1024, 8, 7, .65), (w, h)); c = c * (1 + (n[..., None] - .5) * tex)
    return np.clip(im * (1 - m) + c * m, 0, 255).astype(np.uint8)


class Layer:
    """a transparent sheet for sprites; light = ambient colour of the scene, haze = air between us and it, rim = light on the sun side"""
    def __init__(s, w=W, h=H): s.w, s.h = w, h; s.a = np.zeros((h, w, 4), np.uint8); s.y0, s.y1 = h, 0
    def clear(s):
        if s.y1 > s.y0: s.a[s.y0:s.y1] = 0
        s.y0, s.y1 = s.h, 0
    def put(s, spr, x, y, flip=False):
        im, ax, ay = spr; h, w = im.shape[:2]
        if flip: im = im[:, ::-1]; ax = w - ax
        X, Y = int(round(x - ax)), int(round(y - ay)); l, t, r, b = max(0, X), max(0, Y), min(s.w, X + w), min(s.h, Y + h)
        if r <= l or b <= t: return
        q = im[t - Y:b - Y, l - X:r - X]; d = s.a[t:b, l:r]; ia = cv2.merge([255 - q[..., 3]] * 4); d[:] = cv2.add(cv2.multiply(d, ia, scale=1 / 255), q); s.y0 = min(s.y0, t); s.y1 = max(s.y1, b)
    def over(s, im, light=(1, 1, 1), haze=(0, 0, 0), hz=0., rim=None, rimc=(255, 200, 130), rimk=.8):
        if s.y1 <= s.y0: return im
        t, b = s.y0, s.y1; q = s.a[t:b]; al = q[..., 3]; f = q[..., :3].astype(np.float32); f *= np.array([light[2], light[1], light[0]], np.float32) * (1 - hz)
        if hz: f += (al.astype(np.float32) * hz / 255)[..., None] * rgb(haze)
        if rim is not None:
            sh = cv2.warpAffine(al, np.float32([[1, 0, rim[0]], [0, 1, rim[1]]]), (al.shape[1], al.shape[0])); e = cv2.GaussianBlur(cv2.subtract(al, sh), (0, 0), .8).astype(np.float32) * (rimk / 255); f += e[..., None] * rgb(rimc)
        d = im[t:b]; ia = 255 - cv2.merge([al] * 3); im[t:b] = cv2.add(cv2.multiply(d, ia, scale=1 / 255), np.clip(f, 0, 255).astype(np.uint8)); return im


def add(im, light):          # additive light (float or uint8)
    return cv2.add(im, np.clip(light, 0, 255).astype(np.uint8))


def mixc(im, m, col):        # m 0..1 (h,w) towards a colour
    q = (np.clip(m, 0, 1) * 255).astype(np.uint8); q3 = cv2.merge([q] * 3); c = np.empty_like(im); c[:] = rgb(col).astype(np.uint8); return cv2.add(cv2.multiply(im, 255 - q3, scale=1 / 255), cv2.multiply(c, q3, scale=1 / 255))


def dust(im, t, y0, y1, col, k=.6, speed=60, seed=3, scale=1.):
    h = y1 - y0; hh, ww = h // 4, im.shape[1] // 4; n = roll(noise(seed, 1024, 512, 4, 6), t * speed / 4, 0, int(ww * scale) + 1, hh); n2 = roll(noise(seed + 1, 1024, 512, 6, 6), t * speed / 2.2 + 300, 40, int(ww * scale) + 1, hh); m = np.clip((n * .6 + n2 * .6 - .38) * 2.0, 0, 1); y = np.linspace(0, 1, hh, dtype=np.float32)[:, None]; m = m * np.clip(np.sin(y * pi), 0, 1) ** .8 * k; m = cv2.resize(m.astype(np.float32), (im.shape[1], h)); im[y0:y1] = mixc(im[y0:y1], m, col); return im


FIRE = np.zeros((256, 3), np.float32)
for _i in range(256): _v = _i / 255; FIRE[_i] = (150 * max(0, (_v - .80) / .20) ** 1.6, 226 * max(0, (_v - .25) / .75) ** 1.35, 255 * min(1, _v * 1.9) ** 1.25)


def flames(t, w, h, seed=0, power=1., speed=1.):
    """a fire of w x h pixels (bottom centre = root). Returns additive BGR float."""
    q = 3; ww, hh = max(8, w // q), max(8, h // q); y = np.linspace(1, 0, hh, dtype=np.float32)[:, None]; x = np.linspace(-1, 1, ww, dtype=np.float32)[None, :]; T = t * speed
    n1 = roll(noise(20, 512, 512, 6, 5), seed * 97, T * 150, ww, hh); n2 = roll(noise(21, 512, 512, 10, 5), seed * 53 + T * 20, T * 230, ww, hh); sway = (roll(noise(22, 512, 512, 3, 3), seed * 31, T * 70, ww, hh) - .5) * 1.1 * y
    d = np.abs(x + sway) / (1.02 - .62 * y ** .8); b = np.clip(1 - d ** 2, 0, 1) * (1 - y) ** .55; v = np.clip((b * 1.5 * power + (n1 - .5) * 1.25 + (n2 - .5) * .8 - .18 - y * .32) * 1.35, 0, 1) * np.clip(b * 6, 0, 1); v = v * np.clip((1 - y) * 0 + y * 9 + .05, 0, 1); im = FIRE[(v * 255).astype(np.uint8)]
    return cv2.resize(im, (w, h), interpolation=cv2.INTER_LINEAR)


def add_at(im, L, x, y):
    h, w = L.shape[:2]; X, Y = int(x), int(y); l, t, r, b = max(0, X), max(0, Y), min(im.shape[1], X + w), min(im.shape[0], Y + h)
    if r > l and b > t: d = im[t:b, l:r]; q = np.clip(L[t - Y:b - Y, l - X:r - X], 0, 255).astype(np.uint8); im[t:b, l:r] = cv2.add(cv2.multiply(d, 255 - q, scale=1 / 255), q)      # screen: bright, but never burnt out
    return im


def fire(im, t, cx, base, w, h, seed=0, power=1., glow=1.):
    if glow:
        R = int(max(w, h) * 1.5); g = _glow(R // 4); fl = (.8 + .2 * sin(t * 13 + seed) * sin(t * 7.3 + seed * 2)) * glow; G = cv2.resize(g, (R * 2, R * 2))[..., None] * np.array([10, 46, 120], np.float32) * fl; im = add_at(im, G, cx - R, base - h * .45 - R)
    return add_at(im, flames(t, w, h, seed, power), cx - w / 2, base - h)


@lru_cache(None)
def _glow(R): y, x = np.mgrid[-R:R, -R:R].astype(np.float32); return np.clip(1 - np.hypot(x, y) / R, 0, 1) ** 2


class Sparks:
    def __init__(s, n, x0, x1, y, seed=0, rise=170, life=3.2, wind=30): r = np.random.default_rng(seed); s.x = r.uniform(x0, x1, n); s.y = y; s.p = r.random(n); s.v = r.uniform(.5, 1.3, n) * rise; s.f = r.uniform(1, 4, n); s.a = r.uniform(5, 40, n); s.w = r.uniform(.4, 1.4, n) * wind; s.l = life; s.r = r.uniform(.8, 2.6, n)
    def draw(s, im, t, col=(255, 170, 70)):
        for i in range(len(s.x)):
            q = (t / s.l + s.p[i]) % 1; e = q * s.l; x = s.x[i] + sin(e * s.f[i] + i) * s.a[i] * q + s.w[i] * e; y = s.y - s.v[i] * e; k = (1 - q) ** .7
            if 8 < x < im.shape[1] - 8 and 8 < y < im.shape[0] - 8:
                X, Y = int(x), int(y); b = im[Y - 5:Y + 6, X - 5:X + 6]; o = np.zeros_like(b); cv2.circle(o, (40, 40), int(s.r[i] * 8), (int(col[2] * k), int(col[1] * k), int(col[0] * k)), -1, cv2.LINE_AA, 3); im[Y - 5:Y + 6, X - 5:X + 6] = cv2.max(b, o)


def water(im, t, hor, deep=(16, 40, 60), refl=.55, light=None, lc=(255, 210, 150), amp=1., seed=5):
    """the sea below the row hor: mirrors what is above, moves, glitters under the light column (light = x of sun/moon/fire)"""
    h, w = im.shape[:2]; n = h - hor; q = 2; nh, nw = n // q, w // q; top = cv2.resize(im[max(0, hor - n):hor], (nw, min(nh, hor // q)))[::-1]
    if top.shape[0] < nh: top = cv2.copyMakeBorder(top, 0, nh - top.shape[0], 0, 0, cv2.BORDER_REPLICATE)
    y = np.arange(nh, dtype=np.float32)[:, None]; d = (y + 3) / nh; X = np.arange(nw, dtype=np.float32)[None, :]; persp = 1 / (d * 1.1 + .06)
    a = np.sin(y * (.9 * persp ** .75) + t * 2.2 + np.sin(X * .012 * persp ** .5 + t * .9) * 2.2) + .7 * np.sin(X * .035 * persp ** .55 - t * 1.6 + y * .35 * persp ** .7)
    mx = X + a * (1.5 + 9 * d) * amp; my = np.clip(y * .92 + a * 2.2 * d * amp, 0, nh - 1); R = cv2.remap(top, np.broadcast_to(mx, (nh, nw)).astype(np.float32), np.broadcast_to(my, (nh, nw)).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    o = R * refl * (1 - .35 * d[..., None]) + rgb(deep) * (1 - refl * .6) * (1 - .3 * d[..., None]) + (a * 5.5 * (d + .25))[..., None]
    if light is not None:
        tx = noise(seed, 512, 512, 24, 3, .6); u = (X * .5 * persp ** .55 + t * 9).astype(np.int32) % 512; v = (y * 1.9 * persp ** .6 + t * 26 + 6 * np.sin(X * .02)).astype(np.int32) % 512; g = tx[v, u]; col = np.exp(-((X - light / q) / (nw * (.045 + .17 * d))) ** 2); o += (np.clip((g - .56) * 5, 0, 1) * col)[..., None] * rgb(lc) * 1.0
    im[hor:hor + nh * q] = cv2.resize(np.clip(o, 0, 255).astype(np.uint8), (w, nh * q))
    if hor + nh * q < h: im[hor + nh * q:] = im[hor + nh * q - 1]
    return im


def vign(im, k=.55, tint=None):
    global _V
    if k not in _V: y, x = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; _V[k] = cv2.merge([(255 * np.clip(1 - k * np.clip(np.hypot(x * .85, y * .95) - .45, 0, 9) ** 1.5, 0, 1)).astype(np.uint8)] * 3)
    return cv2.multiply(im, _V[k], scale=1 / 255)


_V = {}


def rays(im, x, y, k=.35, col=(255, 210, 150), t=0, seed=2):
    q = 4; h, w = im.shape[0] // q, im.shape[1] // q; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); a = np.arctan2(yy - y / q, xx - x / q); d = np.hypot(yy - y / q, xx - x / q) / w; n = noise(seed, 1024, 64, 8, 5)[int(t * 2) % 64]; s = n[((a + pi) / TAU * 1023 * 2 + t * 3).astype(int) % 1024]; m = np.clip((s - .45) * 3, 0, 1) * np.exp(-d * 2.2) * k; m = cv2.GaussianBlur(m, (0, 0), 3); return add(im, cv2.resize(m, (im.shape[1], im.shape[0]))[..., None] * rgb(col))


def zoom(im, k, cx=.5, cy=.5): M = np.float32([[k, 0, W * cx * (1 - k)], [0, k, H * cy * (1 - k)]]); return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


# ------------------------------------------------------------------ crowds
class Crowd:
    """many walking / riding figures; every figure has its own clothes, step and size"""
    def __init__(s, draw, kits, px, phases=12, box=(-1.1, -.15, 1.3, 2.4)): s.f = [[raster(lambda p, k=k, i=i: draw(p, i / phases, k), px, box) for i in range(phases)] for k in kits]; s.n = phases
    def get(s, k, ph): return s.f[k % len(s.f)][int(ph * s.n) % s.n]


def ffmpeg_out(path, crf=25): return subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(path)], stdin=subprocess.PIPE)
