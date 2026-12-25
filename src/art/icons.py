# Small models for the pictures of the interface. They are only photographed (art/photo.mjs), the game itself does not load them.
from parts import *
import folk
ICON = {}
def icon(*names, **k):
    def deco(fn):
        for n in names: ICON[n] = (fn, dict(ground=False, ao=.9, reach=1.1, **k))
        return fn
    return deco
GOLD, GOLDD, INK, PAPER, WARM, LEAF, LEAFD = hexc('e59a2c'), hexc('b06f1c'), hexc('3a2c28'), hexc('f1ddb0'), hexc('ff8a2a'), hexc('7fb04a'), hexc('4c7f3a')
MEAT, BONE, CLAY, ROSE = hexc('a94f2a'), hexc('f3e6cf'), hexc('b5583a'), hexc('e8453c')

def puff(m, pts, d=.2, mat='plain', col=GOLD, y=0, prof=None, **k):
    """soft thick shape from an outline of (x, z) points, looking to the front"""
    cx, cz = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts); pr = prof or [(0, -1.), (.45, -.99), (.72, -.9), (.89, -.68), (.98, -.32), (1, 0), (.97, .4), (.8, .8), (0, 1.)]
    area = sum(pts[i - 1][0] * pts[i][1] - pts[i][0] * pts[i - 1][1] for i in range(len(pts))); pts = pts if area < 0 else pts[::-1]
    k.setdefault('sharp', 70); return m.sheet([[(cx + (px - cx) * q, y + g * d, cz + (pz - cz) * q) for q, g in pr] for px, pz in pts], wrap=True, mat=mat, col=col, **k)
def slab(m, pts, d=.12, mat='plain', col=GOLD, y=0, e=.03, **k):
    """flat plate with small round edges"""
    return puff(m, pts, d, mat, col, y, [(0, -1), (1 - e * 2, -1), (1 - e * .6, -.86), (1, -.5), (1, .5), (1 - e * .6, .86), (1 - e * 2, 1), (0, 1)], sharp=48, **k)
def circle(r, n=24, x=0, z=0, a0=0): return [(x + r * math.cos(a0 + math.tau * i / n), z + r * math.sin(a0 + math.tau * i / n)) for i in range(n)]
def arc(r, a, b, n=12, x=0, z=0): return [(x + r * math.cos(math.radians(a + (b - a) * i / n)), z + r * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
def star(n, r, q, a0=90): return [((r if i % 2 == 0 else r * q) * math.cos(math.radians(a0 + 180 * i / n)), (r if i % 2 == 0 else r * q) * math.sin(math.radians(a0 + 180 * i / n))) for i in range(2 * n)]
def tint(m, coat, hat, skin, hair):                    # people parts are white where the game gives them a color
    for p in m.pieces:
        c = {11: coat, 12: hat, 13: skin, 14: hair}.get(p.mat)
        if c: p.col = tuple(a * b for a, b in zip(p.col, c)); f = p.vc; p.vc = (lambda q, n, k, f=f, c=c: tuple(a * b for a, b in zip(f(q, n, k), c))) if f else None
def flame(m, s=1, x=0, z=0, y=0, cols=((1, .30, .06), (1, .60, .12), (1, .92, .55))):
    out = [(0, 1.62), (.16, 1.30), (.42, 1.05), (.56, .70), (.60, .38), (.48, .10), (.25, -.04), (0, -.08), (-.25, -.04), (-.48, .10), (-.60, .38), (-.55, .66), (-.40, .86), (-.33, 1.12), (-.20, .98), (-.08, 1.22)]
    for i, (k, dz, dy) in enumerate(((1, 0, 0), (.68, .03, -.13), (.36, .05, -.23))): puff(m, [(x + px * k * s, z + (pz * k + dz) * s) for px, pz in out], .20 * s * k + .06 * s, 'window', cols[i], y + dy * s, extra=1, sharp=85)
def gem(m, r, h, x=0, y=0, z=0, col=hexc('ffb23c'), n=6, **k): m.lathe([(r * .55, 0), (r, h * .28), (r * .86, h * .66), (0, h)], n, x, y, z, 'ice', col, sharp=12, extra=1, **k)

# ---------- supplies ----------
@icon('wood')
def _(m): 
    for x, z in ((-.46, .40), (.46, .40), (0, 1.16)): m.log((x, -.78, z), (x * .98, .75, z + .02), .42, 14, col=hexc('a4683a'), end=hexc('e2b478'), wob=.03); [m.lathe([(a, 0), (b, 0)], 20, x, -.782 - .003 * j, z, 'plain', c, rx=90, cap=False, var=0) for j, (a, b, c) in enumerate(((0, .36, hexc('e8bd84')), (.29, .325, hexc('b98550')), (.19, .22, hexc('b98550')), (.08, .11, hexc('a8743f'))))]
@icon('coal')
def _(m):
    for i, (x, y, z, r) in enumerate(((-.52, .05, .38, .5), (.5, .1, .36, .48), (.02, -.42, .36, .46), (.02, .15, .92, .46), (-.1, .5, .4, .45))): m.ball(r, x, y, z, 2, mat='coal', col=hexc('343845'), rough=.5, freq=1.1, sharp=18, seed=i * 7.3 + 2)
@icon('iron')
def _(m):
    for x, y, z, r in ((-.42, 0, 0, 8), (.44, .05, 0, -6), (0, 0, .46, 14)): m.box(.74, 1.35, .44, x, y, z, 'metal', hexc('aab6c6'), bev=.07, rz=r, taper=.16, var=.05)
@icon('food')
def _(m):
    with m.at(0, 0, .95, ry=38):
        m.loft([((0, 0, .72), .2, .2), ((0, 0, .60), .44, .42), ((0, 0, .28), .60, .56), ((0, 0, -.08), .56, .52), ((0, 0, -.40), .36, .34), ((0, 0, -.58), .17, .17)], 18, 'plain', MEAT, vc=lambda p, n, c: mix(hexc('8a3b1e'), hexc('d9783a'), max(0, min(1, .5 + .5 * n.z + .2 * nz(p.x * 3, p.y * 3, p.z * 3))))); m.tube([(0, 0, -.5), (0, 0, -1.02)], .115, 10, 'plain', BONE); [m.ball(.17, s_ * .13, 0, -1.08, 2, mat='plain', col=BONE, sharp=80) for s_ in (-1, 1)]
@icon('sun')
def _(m): gem(m, .44, 1.7, 0, 0, 0, hexc('ff8f22'), ry=4); gem(m, .3, 1.05, .5, -.1, 0, hexc('f56a18'), ry=26); gem(m, .28, .95, -.48, -.08, 0, hexc('ffb03a'), ry=-24); gem(m, .2, .6, .12, -.42, 0, hexc('ff7a1c'), rx=24)
@icon('people')
def _(m): folk.ALL['body1'][0](m); folk.ALL['head1'][0](m); tint(m, hexc('d9512f'), hexc('2f8f8a'), hexc('f0b98e'), hexc('6a4028'))
@icon('people2')
def _(m): folk.ALL['body2'][0](m); folk.ALL['head3'][0](m); tint(m, hexc('3f7fc0'), hexc('d99a34'), hexc('b57850'), hexc('2e211c'))
@icon('child')
def _(m): folk.ALL['body3'][0](m); folk.ALL['head7'][0](m); tint(m, hexc('6aa84a'), hexc('e0573a'), hexc('f3c49c'), hexc('8a4a22'))

# ---------- weather and states ----------
def thermo(m, col, lv):
    m.lathe([(.0, -.02), (.26, .06), (.36, .28), (.28, .52), (.17, .62), (.17, 1.75), (.12, 1.9), (0, 1.94)], 18, mat='plain', col=hexc('eef4fb'), sharp=80, var=0); m.ball(.27, 0, -.13, .29, 3, mat='window', col=col, sharp=80, extra=1); m.box(.12, .08, lv, 0, -.17, .45, 'window', col, bev=.03, extra=1, var=0); [m.box(.13, .03, .035, .12, -.17, z, 'plain', INK, bev=0, var=0) for z in (.9, 1.12, 1.34, 1.56)]; m.lathe([(.19, 0), (.2, .06), (.19, .12)], 16, 0, 0, .66, 'gold', GOLD)
@icon('thermo')
def _(m): thermo(m, ROSE, .85)
@icon('ill')
def _(m):
    m.ball(.86, 0, .1, .86, 3, sx=1, sy=.62, sz=1, mat='plain', col=hexc('a8d06a'), sharp=85, var=0); [m.tube([(s_ * .42, -.40, 1.12), (s_ * .29, -.45, 1.02), (s_ * .16, -.47, 1.1)], .045, 7, 'plain', INK) for s_ in (-1, 1)]; m.tube([(-.3, -.42, .52), (-.15, -.48, .6), (0, -.5, .52), (.15, -.5, .6)], .045, 7, 'plain', INK)
    with m.at(.2, -.55, .55, rx=62, ry=0, rz=28): m.lathe([(0, 0), (.075, .02), (.085, .1), (.085, .7), (.05, .78)], 10, mat='plain', col=hexc('f4f8ff'), sharp=80); m.ball(.1, 0, 0, .76, 2, mat='window', col=ROSE, extra=1, sharp=80)
def flake(m, col, r=.92, t=.085, y=0, z=.95):
    for i in range(6):
        with m.at(0, y, z, ry=60 * i): m.box(t, t * 1.2, r, 0, 0, 0, 'ice', col, bev=.03, var=0, extra=1); [m.beam((0, 0, r * q), (s_ * r * l, 0, r * (q + l)), t * .86, t * 1.1, mat='ice', col=col, var=0, extra=1) for q, l in ((.42, .3), (.7, .2)) for s_ in (-1, 1)]
    m.ball(t * 1.5, 0, y, z, 1, mat='ice', col=col, sharp=20, extra=1)
@icon('cold')
def _(m): flake(m, hexc('7fd0ff'), t=.11)
@icon('nohand')
def _(m):
    m.loft([((0, 0, .25), .30, .22), ((0, 0, .5), .36, .25), ((0, 0, .85), .42, .27), ((0, 0, 1.2), .40, .25), ((.02, 0, 1.48), .27, .19), ((.02, 0, 1.6), .1, .08)], 16, 'knit' if 'knit' in MAT else 'cloth', hexc('d96a35')); m.loft([((-.3, 0, .62), .15, .15), ((-.48, 0, .86), .17, .16), ((-.58, 0, 1.06), .14, .13), ((-.61, 0, 1.14), .06, .06)], 12, 'cloth', hexc('d96a35')); m.lathe([(.3, 0), (.42, .06), (.44, .2), (.40, .32), (.3, .36)], 18, 0, 0, 0, 'fur', CREAM, sharp=80); m.beam((-.72, -.42, .22), (.72, -.42, 1.62), .15, .15, mat='plain', col=ROSE)
@icon('idea')
def _(m):
    m.lathe([(.2, 0), (.24, .1), (.36, .32), (.56, .58), (.64, .88), (.56, 1.18), (.34, 1.4), (0, 1.48)], 22, 0, 0, .42, 'window', hexc('ffe07a'), sharp=85, extra=1, cap=False); [m.lathe([(.22, 0), (.27, .04), (.22, .08)], 16, 0, 0, .12 + i * .1, 'gold', GOLD) for i in range(3)]; m.lathe([(.0, 0), (.12, .02), (.2, .14)], 14, 0, 0, 0, 'metal', IRON)
@icon('heart')
def _(m):
    P = []
    for i in range(40): t = math.tau * i / 40; P.append((.062 * 16 * math.sin(t) ** 3 * .92, .95 + .062 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))))
    puff(m, P, .42, 'plain', hexc('ee4a3a'), sharp=85); m.ball(.13, -.42, -.36, 1.36, 2, sx=1.2, sy=.3, sz=.8, mat='plain', col=hexc('ffc4b0'), sharp=85, ry=-30)
@icon('good')
def _(m): m.beam((-.62, 0, .72), (-.14, 0, .26), .34, .34, mat='plain', col=hexc('7cc443')); m.beam((-.22, -.01, .2), (.78, -.01, 1.42), .34, .34, mat='plain', col=hexc('7cc443'))
@icon('bad')
def _(m): m.beam((-.6, 0, .2), (.6, 0, 1.4), .32, .32, mat='plain', col=ROSE); m.beam((.6, -.01, .2), (-.6, -.01, 1.4), .32, .32, mat='plain', col=ROSE)
@icon('ask')
def _(m): m.lathe([(.13, 0), (.2, .1), (.33, 1.0), (.3, 1.12), (.18, 1.2), (0, 1.22)], 18, 0, 0, .56, 'gold', hexc('f7a92c'), sharp=70); m.ball(.25, 0, 0, .22, 3, mat='gold', col=hexc('f7a92c'), sharp=85)
@icon('plus')
def _(m): m.box(.46, .3, 1.5, 0, 0, 0, 'gold', hexc('f2a62c'), bev=.12, var=0); m.box(1.5, .298, .46, 0, 0, .52, 'gold', hexc('f2a62c'), bev=.12, var=0)
@icon('w_sun')
def _(m): m.ball(.52, 0, 0, .95, 3, mat='window', col=hexc('ffd451'), sharp=85, extra=1); [puff(m, [(x * 1 + 0, .95 + z) for x, z in ((.66 * math.cos(a - .17), .66 * math.sin(a - .17)), (.98 * math.cos(a), .98 * math.sin(a)), (.66 * math.cos(a + .17), .66 * math.sin(a + .17)))], .1, 'gold', hexc('ffb52e')) for a in [math.tau * i / 8 for i in range(8)]]
def cloud(m, col, z=.8, mat='snow'): [m.ball(r, x, y, z + dz, 3, sz=.86, mat=mat, col=col, sharp=85, var=0) for x, y, dz, r in ((-.52, 0, 0, .4), (.5, 0, 0, .42), (-.12, .02, .22, .54), (.26, -.06, .12, .42), (0, -.12, -.06, .42))]
@icon('w_cloud')
def _(m): cloud(m, hexc('dbe7f6')); [m.ball(.1, x, -.1, z, 2, mat='plain', col=WHITE_, sharp=85) for x, z in ((-.45, .2), (0, .06), (.45, .22))]
WHITE_ = (1, 1, 1)
@icon('w_storm')
def _(m): cloud(m, hexc('8296c4'), .98, 'plain'); [m.tube([(-.75 + i * .12, -.3, .42 - i * .2), (-.2 + i * .1, -.32, .5 - i * .2), (.3 + i * .1, -.32, .4 - i * .2), (.72 + i * .06, -.3, .48 - i * .2)], [.02, .06, .06, .02], 8, 'plain', hexc('e8f4ff')) for i in range(3)]
@icon('w_frost')
def _(m): [m.lathe([(r * .6, 0), (r, h * .25), (r * .8, h * .7), (0, h)], 6, x, y, 0, 'ice', c, ry=ry, rx=rx, sharp=12, extra=1) for r, h, x, y, ry, rx, c in ((.36, 1.8, 0, .1, 3, 0, hexc('8fdcff')), (.26, 1.25, .46, 0, 24, 0, hexc('6cc4f7')), (.26, 1.15, -.46, 0, -24, 0, hexc('a5e6ff')), (.18, .7, .1, -.35, 10, 24, hexc('c9f2ff')))]
@icon('w_moon')
def _(m): P = arc(.8, 62, 298, 18, 0, .95); Q = arc(.66, 285, 75, 18, .34, .95); n = len(P); m.sheet([[(P[i][0] * (1 - t) + Q[n - 1 - i][0] * t, -.2 * math.sin(math.pi * t) ** .6, P[i][1] * (1 - t) + Q[n - 1 - i][1] * t) for t in (0, .08, .25, .5, .75, .92, 1)] for i in range(n)][::-1], mat='window', col=hexc('ffe9b0'), extra=1, sharp=85)

# ---------- signs of the interface ----------
@icon('fire')
def _(m): flame(m, 1.08)
@icon('hammer')
def _(m):
    with m.at(0, 0, .15, ry=38): m.tube([(0, 0, -.35), (0, 0, 1.35)], [.115, .1], 10, 'wood', hexc('b9783f')); m.box(1.02, .42, .46, 0, 0, 1.18, 'metal', hexc('8c97a8'), bev=.08, var=0); m.box(.1, .46, .5, -.32, 0, 1.16, 'gold', GOLD, bev=.02, var=0); m.box(.1, .46, .5, .32, 0, 1.16, 'gold', GOLD, bev=.02, var=0)
def scroll(m, w=1.25, h=1.35, col=PAPER, z0=.18):
    n = 9; m.sheet([[(-w / 2 + w * i / 4, -.03 + .05 * math.sin(j / n * 3.1), z0 + h * j / n) for j in range(n + 1)] for i in range(5)], mat='plain', col=col, sharp=80); m.sheet([[(-w / 2 + w * i / 4, .05 + .05 * math.sin(j / n * 3.1), z0 + h * j / n) for j in range(n + 1)] for i in range(5)][::-1], mat='plain', col=mix(col, INK, .2), sharp=80)
    for z in (z0, z0 + h): m.lathe([(.15, 0), (.155, w + .1)][::1], 14, -w / 2 - .05, 0, z, 'plain', mix(col, WOODL, .18), ry=90); [m.ball(.12, s_ * (w / 2 + .12), 0, z, 2, mat='wood', col=WOODR, sharp=80) for s_ in (-1, 1)]
@icon('oath')
def _(m): scroll(m); [m.box(w, .02, .055, x, -.06, z, 'plain', mix(PAPER, INK, .55), bev=0, var=0) for w, x, z in ((.8, 0, 1.28), (.9, 0, 1.1), (.7, -.1, .92))]; m.lathe([(0, 0), (.24, .01), (.27, .05), (.2, .1), (0, .1)][::1], 16, .22, -.05, .52, 'plain', hexc('c8322b'), rx=90, wob=.06, sharp=60); puff(m, [(x * .5 + .22, z * .5 + .52) for x, z in star(5, .26, .45)], .04, 'plain', hexc('ef6a55'), -.15)
@icon('map')
def _(m):
    X = [-.88, -.44, 0, .44, .88]; Y = [-.12, .10, -.10, .10, -.12]; c = lambda p, n, k: mix(PAPER, hexc('d3b478'), .25 if n.x > 0 else 0)
    m.sheet([[(X[i], Y[i], z) for z in (1.62, .85, .1)] for i in range(5)][::-1], mat='plain', col=PAPER, sharp=20, vc=c); m.sheet([[(X[i], Y[i] + .035, z) for z in (1.62, .85, .1)] for i in range(5)], mat='plain', col=mix(PAPER, INK, .3), sharp=20)
    for i, (x, z) in enumerate(((-.7, .32), (-.55, .47), (-.36, .55), (-.14, .56), (.03, .68), (.17, .86))): q = max(0, min(3, int((x + .88) / .44))); t = (x - X[q]) / .44; m.box(.1, .03, .05, x, Y[q] * (1 - t) + Y[q + 1] * t - .03, z, 'plain', hexc('8a3b22'), bev=0, ry=-30, var=0)
    with m.at(.48, .02, 1.18): m.beam((-.19, 0, -.19), (.19, 0, .19), .1, .09, mat='plain', col=hexc('d23a2c')); m.beam((-.19, 0, .19), (.19, 0, -.19), .1, .09, mat='plain', col=hexc('d23a2c'))
    [puff(m, [(x + a * s, z + b * s) for a, b in ((-.2, 0), (0, .34), (.2, 0))], .03, 'plain', hexc('7d8f9e'), y) for x, z, s, y in ((-.62, 1.15, 1, -.06), (-.36, 1.24, .8, .0))]
@icon('gift')
def _(m):
    m.box(1.35, .95, .62, 0, 0, 0, 'wood', hexc('a4683a'), bev=.05, axis=0, cut=.7); n = 9; m.sheet([[(-.675 + 1.35 * i / 3, -.475 * math.cos(math.pi * j / n), .62 + .42 * math.sin(math.pi * j / n)) for j in range(n + 1)] for i in range(4)][::-1], mat='wood', col=hexc('b5753f'), sharp=60)
    for s_ in (-1, 1): m.put([(s_ * .675, 0, .62)] + [(s_ * .675, -.475 * math.cos(math.pi * j / n), .62 + .42 * math.sin(math.pi * j / n)) for j in range(n + 1)], [(0, j + 1, j + 2) if s_ < 0 else (0, j + 2, j + 1) for j in range(n)], None, 'wood', WOODD); m.tube([(s_ * .5, -.5 * math.cos(math.pi * j / 8), .62 + .45 * math.sin(math.pi * j / 8)) for j in range(9)], .055, 6, 'gold', GOLD); m.box(.13, 1.0, .64, s_ * .5, 0, 0, 'gold', GOLD, bev=.02, var=0)
    m.box(1.4, 1.0, .1, 0, 0, .55, 'gold', GOLD, bev=.02, var=0); m.box(.3, .12, .36, 0, -.52, .42, 'gold', hexc('ffd66a'), bev=.04, var=0); m.ball(.05, 0, -.6, .6, 1, mat='plain', col=INK)
@icon('gear')
def _(m): gear(m, .9, 0, 0, .95, th=.3, teeth=10)
@icon('lock')
def _(m): m.tube([(-.36, 0, .8), (-.36, 0, 1.18), (-.26, 0, 1.42), (0, 0, 1.54), (.26, 0, 1.42), (.36, 0, 1.18), (.36, 0, .8)], .1, 10, 'metal', hexc('aab4c2')); m.box(1.15, .46, .92, 0, 0, 0, 'gold', GOLD, bev=.12, var=0); m.lathe([(0, 0), (.14, .0), (.14, .03), (0, .03)], 14, 0, -.23, .52, 'plain', INK, rx=90); m.box(.1, .04, .3, 0, -.24, .2, 'plain', INK, bev=.02, var=0)
@icon('clock')
def _(m): m.lathe([(0, -.18), (.78, -.18), (.88, -.1), (.88, .1), (.78, .18), (.72, .12), (0, .12)], 28, 0, 0, .95, 'gold', GOLD, rx=90); m.lathe([(0, 0), (.72, 0), (.72, .02), (0, .02)], 28, 0, -.12, .95, 'plain', hexc('fbf1da'), rx=90); m.beam((0, -.17, .93), (0, -.17, 1.42), .07, .04, mat='plain', col=INK); m.beam((0, -.17, .95), (.33, -.17, .8), .08, .04, mat='plain', col=INK); [m.box(.05, .03, .12, .6 * math.sin(a), -.15, .89 + .6 * math.cos(a), 'plain', INK, bev=0, var=0) for a in (0, 1.571, 3.142, 4.712)]
@icon('star')
def _(m): puff(m, [(x, z + .95) for x, z in star(5, .98, .5)], .3, 'gold', hexc('f0a02a'), sharp=30, prof=[(0, -1.), (.96, -.35), (1, 0), (.96, .35), (0, 1.)])
@icon('coin')
def _(m): m.lathe([(0, 0), (.95, 0), (.98, .03), (.98, .15), (.95, .18), (.86, .18), (.82, .13), (0, .13)], 40, 0, .09, .98, 'gold', hexc('dd922a'), rx=90, sharp=50); [m.ball(.035, .89 * math.cos(a), -.1, .98 + .89 * math.sin(a), 1, mat='gold', col=hexc('ffd977')) for a in [math.tau * i / 24 for i in range(24)]]
@icon('ember')
def _(m): m.ball(.8, 0, 0, .8, 3, sx=1.02, sy=.8, sz=.92, mat='fire', col=(1, .55, .16), rough=.45, freq=1.1, sharp=22, extra=1, seed=4.4); [m.ball(.34, x, -.42, z, 2, mat='coal', col=hexc('2c2a30'), rough=.5, sharp=16, seed=i * 3.1) for i, (x, z) in enumerate(((-.45, .42), (.42, .5), (.02, 1.12)))]
@icon('shard')
def _(m): P = [(-.5, .1), (.36, .25), (.62, .95), (.2, 1.75), (-.28, 1.5), (-.62, .8)]; puff(m, P, .16, 'ice', hexc('b7efff'), sharp=16, extra=1, prof=[(0, -1), (.74, -.92), (1, 0), (.74, .92), (0, 1)]); m.tube([(x * 1.0, 0, z) for x, z in (P[0], P[5], P[4])], .06, 8, 'gold', GOLD)
@icon('bed')
def _(m):
    for z in (.18, 1.02): m.box(1.7, .8, .12, 0, 0, z, 'wood', WOOD, bev=.02, axis=0); m.box(1.56, .72, .17, 0, 0, z + .11, 'cloth', hexc('ead9b8'), bev=.07, var=0); m.box(1.02, .76, .2, .24, 0, z + .13, 'cloth', hexc('c8492f') if z < .5 else hexc('3f7fc0'), bev=.08, var=0); m.box(.36, .56, .16, -.55, 0, z + .24, 'cloth', hexc('fbf6ec'), bev=.07, var=0)
    [m.box(.13, .13, 1.62, x, y, 0, 'wood', WOODD, bev=.03) for x in (-.84, .84) for y in (-.38, .38)]
@icon('mug')
def _(m): m.lathe([(.44, 0), (.5, .06), (.5, .9), (.46, .94), (.42, .9), (.42, .8)], 22, mat='plain', col=hexc('d9512f'), cap=False, sharp=50); m.lathe([(.43, 0), (0, .02)], 20, 0, 0, .8, 'plain', hexc('5b2f1c'), cap=False); m.tube([(.48, 0, .74), (.78, 0, .72), (.84, 0, .48), (.74, 0, .24), (.47, 0, .2)], .075, 10, 'plain', hexc('d9512f')); m.lathe([(.505, 0), (.515, .06), (.505, .12)], 22, 0, 0, .4, 'plain', CREAM, cap=False); [m.tube([(x, 0, 1.05), (x + .1, 0, 1.22), (x - .06, 0, 1.4), (x + .06, 0, 1.6)], [.05, .06, .045, .01], 7, 'snow', hexc('e6eefa')) for x in (-.18, .16)]
@icon('bowl')
def _(m): m.lathe([(.3, 0), (.34, .08), (.62, .22), (.84, .58), (.86, .64), (.78, .62), (.6, .5)], 26, mat='wood', col=hexc('b9783f'), cap=False, sharp=50); m.lathe([(.8, 0), (0, .03)], 24, 0, 0, .54, 'plain', hexc('c9702e'), cap=False); [m.ball(.13, x, y, .6, 1, mat='plain', col=c, rough=.2) for x, y, c in ((-.3, -.1, hexc('e9b04a')), (.15, -.32, hexc('d8452f')), (.3, .1, hexc('7fae48')), (-.05, .25, hexc('e9b04a')), (-.45, .25, hexc('7fae48')))]; [m.tube([(x, .1, .85), (x + .12, .1, 1.02), (x - .06, .1, 1.22), (x + .06, .1, 1.42)], [.05, .06, .045, .01], 7, 'snow', hexc('e6eefa')) for x in (-.28, .06, .36)]
@icon('book')
def _(m):
    with m.at(0, 0, .1, rz=-14, rx=-12): m.box(1.2, .34, 1.5, 0, 0, 0, 'plain', hexc('9b3b2a'), bev=.05, var=0); m.box(1.12, .27, 1.42, .07, -.0, .04, 'plain', hexc('f6ead0'), bev=.02, var=0); m.box(1.22, .06, 1.52, 0, -.17, -.01, 'plain', hexc('b5482f'), bev=.03, var=0); puff(m, [(x * .36, .78 + z * .36) for x, z in star(6, 1, .55)], .05, 'gold', GOLD, -.21); [m.box(.16, .08, .16, x, -.18, z, 'gold', GOLD, bev=.02, var=0) for x in (-.5, .5) for z in (.0, 1.35)]
@icon('coat')
def _(m): folk.ALL['body1'][0](m); tint(m, hexc('c8492f'), hexc('8a2f22'), hexc('f0b98e'), hexc('6a4028'))
@icon('paw')
def _(m): puff(m, [(x * 1.0, z) for x, z in ((-.46, .28), (-.3, .1), (0, .16), (.3, .1), (.46, .28), (.42, .55), (.2, .82), (0, .9), (-.2, .82), (-.42, .55))], .24, 'plain', hexc('e2622c'), sharp=85); [m.ball(.2, x, -.02, z, 3, sx=.86, sy=.9, sz=1.2, mat='plain', col=hexc('e2622c'), sharp=85, ry=r) for x, z, r in ((-.68, .92, -24), (-.25, 1.3, -8), (.25, 1.3, 8), (.68, .92, 24))]
@icon('sled')
def _(m):
    for s_ in (-1, 1): m.tube([(-.85, s_ * .3, .06), (.55, s_ * .3, .06), (.85, s_ * .3, .2), (.92, s_ * .3, .45)], .05, 8, 'wood', WOODL); [m.box(.07, .07, .3, x, s_ * .3, .06, 'wood', WOODD, bev=.01) for x in (-.6, 0, .5)]
    [m.box(1.4, .13, .05, -.1, y, .34, 'wood', WOOD, bev=.01, axis=0) for y in (-.3, -.1, .1, .3)]; m.box(.62, .5, .42, -.42, 0, .4, 'plain', hexc('c8492f'), bev=.08); m.box(.5, .46, .32, .22, 0, .4, 'wood', WOODL, bev=.04); m.tube([(-.42, -.28, .4), (-.42, -.28, .84), (-.42, .28, .84), (-.42, .28, .4)], .03, 6, 'straw', CREAM)

# ---------- inventions ----------
@icon('t_h1')
def _(m): m.box(1.7, .3, .2, 0, 0, 0, 'metal', IRONL, bev=.05, var=0); m.box(1.7, .3, .2, 0, 0, 1.4, 'metal', IRONL, bev=.05, var=0); [m.box(.15, .24, 1.3, x, 0, .15, 'metal', IRONL, bev=.04, var=0) for x in (-.74, -.37, 0, .37, .74)]; flame(m, .78, 0, .2, .3)
@icon('t_h2')
def _(m): [m.box(.78 if (z + i) % 2 or 1 else .5, .56, .34, x, 0, z * .38, 'brick', mix(CLAY, hexc('8a3a28'), (i * 3 + z * 5) % 4 / 5), bev=.05) for z in range(4) for i, x in enumerate((-.42, .42) if z % 2 else (-.84 + .2, .0, .84 - .2)) if not (z == 3 and i == 1)]
@icon('t_h3')
def _(m): m.lathe([(.3, 0), (.3, .5), (.42, .52), (.42, .64), (.3, .66), (.22, .9)], 20, 0, .1, 0, 'gold', GOLDD); m.tube([(math.cos(a) * .66, -.2, 1.12 + math.sin(a) * .66) for a in [math.tau * i / 24 for i in range(24)]], .1, 10, 'plain', hexc('d23a2c'), closed=True); [m.beam((0, -.2, 1.12), (math.cos(a) * .64, -.2, 1.12 + math.sin(a) * .64), .11, .09, mat='plain', col=hexc('d23a2c')) for a in (.5, 1.76, 3.01, 4.27, 5.53)]; m.lathe([(0, -.1), (.17, -.1), (.17, .08), (0, .1)], 16, 0, -.2, 1.12, 'gold', GOLD, rx=90)
@icon('t_h4')
def _(m): m.tube([(-.8, 0, .28), (-.1, 0, .28), (.14, 0, .36), (.24, 0, .6), (.24, 0, 1.15), (.32, 0, 1.36), (.54, 0, 1.46), (.9, 0, 1.46)], .24, 14, 'gold', hexc('c8713f')); [m.lathe([(.32, -.08), (.35, -.05), (.35, .05), (.32, .08)], 18, x, 0, z, 'gold', GOLD, ry=r) for x, z, r in ((-.72, .28, 90), (-.15, .28, 90), (.24, .72, 0), (.24, 1.08, 0), (.78, 1.46, 90))]
@icon('t_h5')
def _(m): gem(m, .4, 1.25, 0, 0, .34, hexc('ff8f22')); [m.tube([(math.cos(a) * .82, math.sin(a) * .82 * math.cos(t), .95 + math.sin(a) * .82 * math.sin(t)) for a in [math.tau * i / 28 for i in range(28)]], .065, 9, 'gold', GOLD, closed=True) for t in (.5, 2.2)]
@icon('t_c1')
def _(m): [m.log((-.85, 0, .22 + i * .36), (.85, 0, .22 + i * .36), .2, 12, col=hexc('a4683a')) for i in range(4)]; [m.log((x, -.32, .04 + i * .36), (x, .3, .04 + i * .36), .19, 12, col=hexc('b07443')) for i in range(5) for x in (-.62, .62)]; m.pillow(1.9, .62, .2, .14, 5, 3, m=M.Translation((0, 0, 1.6)))
@icon('t_c3')
def _(m):
    m.lathe([(.34, 0), (.4, .08), (.3, .2), (.6, .5), (.66, .86), (.58, .86), (.5, .6)], 24, mat='stone', col=hexc('b3b9c2'), cap=False); m.tube([(.15, 0, .55), (.62, -.05, 1.42)], [.13, .1], 10, 'stone', hexc('d5dae2')); 
    for a, h, l in ((-.5, .8, .62), (-.15, .85, .8), (-.85, .72, .5)): c = V((math.sin(a), 0, math.cos(a))); m.tube([(-.1, -.05, .6), tuple(V((-.1, -.05, .6)) + c * l)], .03, 6, 'leaf', LEAFD); [m.ball(.17, *(V((-.1, -.12, .6)) + c * l * q + V((s_ * .15, 0, .05))), 2, sx=.6, sy=.25, sz=1.1, mat='leaf', col=LEAF, sharp=80, ry=s_ * 38 + math.degrees(a)) for q in (.55, .95) for s_ in (-1, 1)]
@icon('t_c5')
def _(m): m.box(1.9, 1.7, .16, 0, 0, 0, 'stone', hexc('6d7583'), bev=.05, var=0); [m.box(1.9, .27, .13, 0, .72 - i * .29, .34, 'wood', mix(WOODL, WOOD, i % 2 * .6), bev=.02, axis=0) for i in range(3)]; m.tube([(-.75, .1, .27), (.62, .1, .27), (.78, -.04, .27), (.62, -.2, .27), (-.62, -.2, .27), (-.78, -.36, .27), (-.62, -.52, .27), (.75, -.52, .27)], .1, 10, 'window', hexc('ff7a2a'), extra=1); [m.tube([(x, -.3, .55), (x + .1, -.3, .75), (x - .08, -.3, .98), (x + .04, -.3, 1.2)], [.05, .07, .05, .01], 7, 'window', hexc('ffb45a'), extra=1) for x in (-.5, 0, .5)]
@icon('t_w1')
def _(m): n = 22; P = []; [P.extend([(.92 * math.cos(math.tau * i / n), .95 + .92 * math.sin(math.tau * i / n)), (.76 * math.cos(math.tau * (i + .72) / n), .95 + .76 * math.sin(math.tau * (i + .72) / n))]) for i in range(n)]; slab(m, P, .05, 'metal', hexc('c3ccd8')); m.lathe([(0, -.08), (.24, -.08), (.24, .08), (0, .08)], 18, 0, -.02, .95, 'gold', GOLD, rx=90); m.lathe([(0, -.11), (.09, -.11), (.09, .1), (0, .1)], 12, 0, -.02, .95, 'metal', IRON, rx=90)
@icon('t_w2')
def _(m):
    m.log((-.95, 0, 1.62), (.95, 0, 1.62), .07, 8, col=WOOD)
    for x, k in ((-.46, 1), (.42, .92)):
        m.tube([(x, 0, 1.58), (x, 0, 1.32)], .03, 6, 'straw', CREAM); m.loft([((x, 0, 1.34 - 0 * k), .05, .05), ((x, 0, 1.16), .19 * k, .13), ((x, 0, .82), .27 * k, .17), ((x, 0, .46), .15 * k, .1), ((x, 0, .3), .06, .05)], 14, 'plain', hexc('c9803f'), vc=lambda p, n, c: mix(hexc('8a4a22'), hexc('e2a45a'), max(0, min(1, .5 - n.y * .5 + .3 * math.sin(p.z * 26))))); puff(m, [(x + a * k, z) for a, z in ((0, .36), (.24, .08), (.08, .12), (0, .02), (-.08, .12), (-.24, .08))], .05, 'plain', hexc('a45f2c')); m.ball(.04, x + .09, -.13, 1.16, 1, mat='plain', col=INK)
@icon('t_w3')
def _(m): m.put([(-.62, -.42, .36), (.62, -.42, .36), (.62, .42, .36), (-.62, .42, .36), (-.86, -.56, 1.05), (.86, -.56, 1.05), (.86, .56, 1.05), (-.86, .56, 1.05)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0)], None, 'wood', WOOD); [m.beam(a, b, .1, .1, mat='metal', col=IRONL) for a, b in (((-.88, -.58, 1.05), (.88, -.58, 1.05)), ((-.88, .58, 1.05), (.88, .58, 1.05)), ((-.88, -.58, 1.05), (-.88, .58, 1.05)), ((.88, -.58, 1.05), (.88, .58, 1.05)), ((-.62, -.44, .36), (-.86, -.58, 1.05)), ((.62, -.44, .36), (.86, -.58, 1.05)))]; [m.lathe([(0, -.06), (.27, -.06), (.27, .06), (0, .06)], 18, x, y, .27, 'metal', IRON, rx=90) for x in (-.42, .42) for y in (-.5, .5)]; [m.ball(.27, x, y, 1.08, 2, mat='stone', col=c, rough=.4, sharp=20, seed=i * 2.2) for i, (x, y, c) in enumerate(((-.42, -.1, hexc('b5683f')), (.05, -.2, hexc('7e8ea6')), (.46, .0, hexc('b5683f')), (-.15, .22, hexc('7e8ea6')), (.25, .25, hexc('b5683f'))))]
@icon('t_w4')
def _(m): m.box(1.1, .62, .22, 0, 0, 0, 'metal', IRON, bev=.05, var=0); m.box(.5, .4, .36, 0, 0, .2, 'metal', IRON, bev=.05, var=0); m.box(1.3, .56, .3, 0, 0, .54, 'metal', IRONL, bev=.07, var=0); m.put([(.65, -.2, .82), (.65, .2, .82), (1.05, 0, .76), (.65, 0, .58)], [(0, 2, 1), (0, 3, 2), (1, 2, 3)], None, 'metal', IRONL); m.box(.62, .46, .42, 0, 0, 1.18, 'metal', hexc('8c97a8'), bev=.07, var=0); m.lathe([(.13, 0), (.13, .34)], 14, 0, 0, 1.55, 'gold', GOLD); m.ball(.2, 0, -.1, .95, 2, mat='window', col=hexc('ff9a3a'), extra=1, sz=.3); [m.ball(.045, .5 * math.cos(a), -.35, .96 + .3 * math.sin(a), 1, mat='window', col=hexc('ffc04a'), extra=1) for a in (.3, .9, 2.1, 2.8)]
@icon('t_w5')
def _(m): m.lathe([(.4, 0), (.48, .06), (.48, .16), (.38, .22)], 8, 0, 0, 0, 'metal', IRON); m.lathe([(.34, 0), (.4, .45), (.34, .86)], 8, 0, 0, .22, 'window', hexc('ffd98a'), extra=1, cap=False); [m.tube([(.4 * math.cos(a), .4 * math.sin(a), .2), (.44 * math.cos(a), .44 * math.sin(a), .66), (.38 * math.cos(a), .38 * math.sin(a), 1.1)], .035, 6, 'metal', IRON) for a in [math.tau * i / 8 for i in range(8)]]; m.lathe([(.46, 0), (.48, .06), (.2, .36), (.1, .4)], 8, 0, 0, 1.06, 'metal', IRON); m.tube([(.0 + .22 * math.cos(a), 0, 1.6 + .2 * math.sin(a)) for a in [math.tau * i / 14 for i in range(14)]], .04, 7, 'gold', GOLD, closed=True)
@icon('t_f1')
def _(m): m.lathe([(0, -.16), (.8, -.16), (.9, -.08), (.9, .1), (.8, .18), (.74, .1), (0, .1)], 30, 0, 0, .95, 'wood', WOODR, rx=90); m.lathe([(0, 0), (.7, 0), (.7, .03), (0, .03)], 28, 0, -.1, .95, 'plain', hexc('fbf1da'), rx=90); [m.box(.045, .03, .13, .56 * math.sin(a), -.14, .89 + .56 * math.cos(a), 'plain', INK, bev=0, ry=math.degrees(a), var=0) for a in [-2.1 + i * .6 for i in range(8)]]; m.beam((-.12, -.16, .78), (.3, -.16, 1.4), .06, .04, mat='plain', col=hexc('d23a2c')); m.ball(.08, 0, -.16, .95, 2, mat='gold', col=GOLD); m.tube([(.7 * math.cos(a), -.13, .95 + .7 * math.sin(a)) for a in [math.tau * i / 28 for i in range(28)]], .05, 7, 'gold', GOLD, closed=True)
@icon('t_f2')
def _(m):
    for x, r in ((-.4, -10), (.42, 10)):
        with m.at(x, 0, .1, ry=r):
            P = [(.3 * math.sin(t) * (1.0 if math.cos(t) < 0 else 1.0), .82 - .72 * math.cos(t) - (.16 * max(0, math.cos(t)) ** 3)) for t in [math.tau * i / 26 for i in range(26)]]; m.tube([(px, 0, pz) for px, pz in P], .055, 8, 'wood', WOODL, closed=True); [m.tube([(-.27, 0, z), (.27, 0, z + d)], .018, 5, 'straw', CREAM) for z in (.4, .65, .9, 1.15) for d in (-.18, .18)]; m.box(.56, .07, .09, 0, 0, .62, 'wood', WOOD, bev=.02); m.box(.56, .07, .09, 0, 0, 1.06, 'wood', WOOD, bev=.02); m.box(.3, .09, .2, 0, -.05, .74, 'plain', hexc('c8492f'), bev=.03)
@icon('t_f3')
def _(m):
    with m.at(0, 0, .95, ry=45): m.tube([(0, 0, -.95), (0, 0, .7)], .055, 8, 'wood', WOODL); m.lathe([(.05, 0), (.2, .14), (0, .55)], 4, 0, 0, .66, 'metal', STEEL, sharp=15); [m.box(.02, .3, .4, 0, 0, -.98, 'plain', hexc('c8492f'), bev=0, rz=a, var=0) for a in (0, 60, 120)]; flame(m, .52, 0, .28, -.05)
@icon('t_f4')
def _(m): [m.lathe([(.19, 0), (.2, h * .8), (.02, h)], 9, x, y, 0, 'wood', mix(WOOD, WOODL, i % 3 * .3), wob=.05) for i, (x, y, h) in enumerate(((-.78, 0, 1.5), (-.39, .02, 1.68), (0, 0, 1.58), (.39, .02, 1.7), (.78, 0, 1.5)))]; [m.beam((-.98, -.2, z), (.98, -.2, z), .11, .11, col=WOODD) for z in (.42, 1.02)]; [m.snowbun(x, 0, h, .15, h=.1, seg=8) for x, h in ((-.78, 1.22), (0, 1.3), (.78, 1.22))]
@icon('t_f5')
def _(m): scroll(m, 1.4, 1.3, hexc('2f4f86')); S = ((-.42, .5), (-.12, .82), (.22, .68), (.46, 1.05), (.1, 1.26), (-.38, 1.15)); [puff(m, [(x + a * (.13 if i % 2 else .1), z + b * (.13 if i % 2 else .1)) for a, b in star(5, 1, .45)], .03, 'window', hexc('ffe28a'), -.07, extra=1) for i, (x, z) in enumerate(S)]; [m.beam((S[i][0], -.05, S[i][1]), (S[i + 1][0], -.05, S[i + 1][1]), .018, .018, mat='plain', col=hexc('cfe0ff')) for i in range(4)]

# ---------- small islands under the pictures of the buildings ----------
@icon('isle')
def _(m):
    n = 44; R = [5.0 * (1 + .05 * nz(math.cos(a) * 1.4, math.sin(a) * 1.4, 3) + .025 * nz(math.cos(a) * 4, math.sin(a) * 4, 8)) for a in [math.tau * i / n for i in range(n)]]; ring_ = lambda q, z: [(R[i] * q * math.cos(math.tau * i / n), R[i] * q * math.sin(math.tau * i / n), z + (.10 * nz(i * .7, q * 5) if q > .3 else 0)) for i in range(n)]
    m.sheet([[r[i] for r in (ring_(.90, -.95), ring_(.97, -.52), ring_(1.0, -.2), ring_(.975, -.06), ring_(.92, .02), ring_(.8, .04), ring_(0, .03))] for i in range(n)], wrap=True, mat='snow', col=SNOW, sharp=85); m.sheet([[r[i] for r in (ring_(0, -3.0), ring_(.32, -2.5), ring_(.62, -1.75), ring_(.88, -1.0), ring_(.955, -.5))] for i in range(n)], wrap=True, mat='stone', col=hexc('5f5a62'), sharp=26, vc=lambda p, nn, c: mix(hexc('4a4650'), hexc('8a7a6c'), max(0, min(1, (p.z + 2.4) / 2.2 + .3 * nz(p.x, p.y, p.z)))))
