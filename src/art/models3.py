# Buildings, part three.
from kit import *
from parts import *
from models import ALL, model, saw
from models2 import barn_door, table, cauldron

# ============ MINES ============
def portal(m, x, y, z=0, w=1.7, h=2.0, light=True):
    """timber frame of a tunnel, dark inside"""
    with m.at(x, y, z), m.one():
        m.put([(-w / 2, .12, 0), (w / 2, .12, 0), (w / 2, .12, h), (-w / 2, .12, h)], [(0, 1, 2, 3)], None, 'plain', (.015, .015, .025)); 
        for q in range(2): yy = -.12 - q * .55; [m.box(.24, .24, h + .05, s_ * (w / 2 + .05), yy, 0, col=WOODD, bev=.04, rz=0, ry=s_ * -3) for s_ in (-1, 1)]; m.box(w + .75, .28, .28, 0, yy, h, col=WOODD, bev=.05); [m.beam((s_ * (w / 2), yy, h - .45), (s_ * (w / 2 - .42), yy, h + .02), .12) for s_ in (-1, 1)]
        for i in range(6): m.box((w + .5) / 6 - .01, .8, .07, -(w + .5) / 2 + (w + .5) * (i + .5) / 6, -.42, h + .28, col=mix(WOOD, WOODD, rnd.random() * .5), bev=.015, axis=1)
        m.pillow(w + .7, 1.0, .24, .2, 4, 3, m=M.Translation((0, -.42, h + .36)))
        if light: m.lantern(w / 2 + .1, -.98, h - .45)
def cliff(m, k=1, col=hexc('565d6d'), big=True):
    for x, y, r, sx, sy, sz in ((-1.6, 1.3, 1.9, 1, 1.0, 1.25), (1.7, 1.4, 1.8, 1, 1, 1.15), (0, 2.0, 2.2, 1.2, .9, 1.35), (-2.9, .7, 1.1, 1, 1, .9), (2.9, .6, 1.0, 1, 1.1, .85)) if big else (): rock(m, r * k, x * k, y * k, sx, sy, sz, 3 if r > 1.5 else 2, mix(col, STONED, rnd.random() * .4), rz=rnd.random() * 360)
def headframe(m, x, y, h=5.0, mat='wood', col=WOODD, r=.62):
    with m.at(x, y, 0):
        w = .9; t = .17
        for sx in (-1, 1):
            m.beam((sx * w, -.75, 0), (sx * .42, 0, h), t, t, mat, col); m.beam((sx * w, .75, 0), (sx * .42, 0, h), t, t, mat, col)
            for q in (.3, .6): m.beam((sx * lerp_(w, .42, q), -.75 * (1 - q), h * q), (sx * lerp_(w, .42, q), .75 * (1 - q), h * q), .11, .11, mat, col)
        for q in (.3, .6): [m.beam((-lerp_(w, .42, q), s_ * .75 * (1 - q), h * q), (lerp_(w, .42, q), s_ * .75 * (1 - q), h * q), .11, .11, mat, col) for s_ in (-1, 1)]
        m.beam((-.7, 0, h), (.7, 0, h), .2, .2, mat, col); m.beam((0, 0, h), (0, 2.6, .3), .15, .15, mat, col)
        with m.at(0, 0, h + r * .55, rz=90), m.one(): m.lathe([(r, -.06), (r * 1.05, -.03), (r * .98, 0), (r * 1.05, .03), (r, .06)], 18, mat='metal', col=IRONL, rx=90, cap=False); m.lathe([(r * .9, -.05), (r * .9, .05)], 18, mat='metal', col=IRON, rx=90, cap=False); [m.beam((0, 0, 0), (*[r * .93 * f for f in (math.cos(a), 0, math.sin(a))],), .05, .05, 'metal', IRONL) for a in [math.tau * i / 6 for i in range(6)]]; m.lathe([(.1, -.1), (.1, .1)], 8, col=BRASS, mat='gold', rx=90)
        m.mark('wheel', 0, 0, h + r * .55, r); m.tube([(0, -r, h + r * .5), (0, -r, .4)], .02, 4, 'metal', IRONL)
        m.pillow(1.5, .5, .16, .12, 3, 2, m=M.Translation((0, 0, h + .1))) if mat == 'wood' else None
def lerp_(a, b, t): return a + (b - a) * t
@model('coalmine1', reach=2.6)
def _(m): cliff(m, .92); portal(m, 0, -.35); rails(m, -.7, -3.2); cart(m, 0, -2.3); heap(m, -1.9, -1.9, .8); m.crate(1.9, -1.6, 0, .6, 15); m.barrel(2.45, -1.2); m.mark('work', 1.1, -2.4, 0); m.mark('work', -1.0, -2.9, 0); m.mark('door', 0, -2.9, 0); [m.log((x, -1.05, 0), (x + .12, -.95, 1.0), .025, 5, col=WOODL) for x in (1.35, 1.5)]
@model('coalmine2', reach=2.6)
def _(m):
    cliff(m, .98); portal(m, .5, -.35, 0, 1.8, 2.1); rails(m, -.7, -3.3, .5); cart(m, .5, -2.4); heap(m, 2.4, -2.1, .95, 28); headframe(m, -1.6, -.9, 5.2)
    with m.at(-1.6, -.9, 0): plank_walls(m, 1.9, 1.7, 1.25, hexc('7a5a42'), w=.38); m.pillow(1.9, 1.7, .16, .14, 3, 3, m=M.Translation((0, 0, 1.26)))
    m.window(.5, .45, -1.6, -1.82, .5, snow=False); m.crate(1.9, -1.0, 0, .6, 15); m.mark('work', 1.6, -2.8, 0); m.mark('work', -.6, -2.8, 0); m.mark('door', .5, -3, 0); m.lantern(-2.65, -1.55, 1.3)
@model('coalmine3', reach=2.6)
def _(m):
    cliff(m, 1.02); portal(m, .9, -.35, 0, 1.9, 2.2); rails(m, -.7, -3.4, .9); cart(m, .9, -2.0); cart(m, .9, -3.2, rz=4); heap(m, 2.85, -2.3, 1.05, 32); headframe(m, -1.5, -.8, 6.3, 'metal', mix(IRON, COPPER, .28), .78)
    with m.at(-2.2, -.7, 0): m.box(2.6, 2.0, 1.9, mat='brick', col=hexc('9a5a44'), bev=.05, cut=.7); m.window(.62, .62, -.6, -1.02, .75); m.window(.62, .62, .5, -1.02, .75); m.box(2.9, 2.3, .14, 0, 0, 1.88, 'stone', STONED, bev=.04, cut=1); m.pillow(2.8, 2.2, .24, .2, 4, 4, m=M.Translation((0, 0, 2.02)))
    with m.at(-3.3, -.1, 1.9), m.one(): m.lathe([(.3, 0), (.24, 2.3), (.33, 2.44), (.29, 2.48), (.21, 2.48)], 12, 0, 0, 0, 'brick', hexc('a8674a'), cap=False); m.mark('smoke', 0, 0, 2.7, .7)
    gear(m, .46, -3.55, -.9, 1.0, rz=-90); m.mark('work', 2.0, -3.1, 0); m.mark('work', -.2, -2.9, 0); m.mark('door', .9, -3.4, 0); m.lantern(-1.0, -1.9, 1.35)
@model('ironmine1', reach=2.6)
def _(m): cliff(m, .92, hexc('6d5650')); portal(m, .2, -.35); rails(m, -.7, -3.2, .2); cart(m, .2, -2.2, load='iron'); heap(m, 2.0, -1.8, .75, 20, 'iron'); m.crate(-1.9, -1.5, 0, .65, -12); m.barrel(-2.5, -1.2); m.mark('work', 1.2, -2.7, 0); m.mark('work', -.9, -2.7, 0); m.mark('door', .2, -3, 0); [m.log((x, -1.05, 0), (x - .12, -.95, 1.0), .025, 5, col=WOODL) for x in (-1.2, -1.35)]
@model('ironmine2', reach=2.6)
def _(m):
    cliff(m, .98, hexc('6d5650')); portal(m, -.6, -.35, 0, 1.8, 2.1); rails(m, -.7, -3.3, -.6); cart(m, -.6, -2.3, load='iron'); heap(m, -2.6, -1.9, .85, 24, 'iron')
    with m.at(1.9, -1.3, 0), m.one(): m.box(1.1, 1.1, .5, mat='stone', col=STONED, bev=.06); m.log((0, 0, .4), (0, 0, 3.6), .15, 8, col=WOODD); m.beam((-.2, .9, 3.35), (.2, -2.1, 3.7), .17); m.beam((0, 0, 2.3), (.1, -1.2, 3.52), .1); m.tube([(.18, -1.95, 3.62), (.18, -1.95, 1.9)], .02, 4, 'metal', IRONL); m.lathe([(.22, 0), (.3, .42), (.27, .42)], 10, .18, -1.95, 1.45, 'metal', IRONL); [m.ball(.12, .18 + rnd.random() * .2 - .1, -1.95 + rnd.random() * .2 - .1, 1.88, 1, mat='stone', col=hexc('8d5a44'), rough=.4, sharp=20) for _ in range(4)]; gear(m, .36, -.6, .0, .95, rz=-90, mat='metal', col=IRONL); m.snowbun(0, .9, 3.4, .2)
    m.crate(-2.9, -.8, 0, .6, 8); m.mark('work', .6, -2.7, 0); m.mark('work', -1.8, -3.0, 0); m.mark('door', -.6, -3.2, 0); m.lantern(.55, -1.4, 1.4)
@model('ironmine3', reach=2.6)
def _(m):
    cliff(m, 1.0, hexc('6d5650')); portal(m, -1.2, -.35, 0, 1.9, 2.2); rails(m, -.7, -3.4, -1.2); cart(m, -1.2, -2.3, load='iron'); heap(m, -3.0, -1.9, .9, 26, 'iron')
    with m.at(1.75, -1.0, 0):                                       # smelter
        m.box(2.3, 2.1, .4, mat='stone', col=STONED, bev=.06, cut=.7); m.lathe([(.98, 0), (1.0, .3), (.86, 1.5), (.62, 2.3), (.5, 3.5), (.62, 3.62), (.6, 3.72), (.46, 3.72)], 16, 0, 0, .4, 'brick', hexc('9a5a44'), sharp=35, cap=False)
        for q, r in ((.7, .98), (1.55, .87), (2.4, .62), (3.3, .54)): m.lathe([(r, 0), (r * 1.05, .03), (r * 1.05, .12), (r, .15)], 16, 0, 0, q, col=IRONL, cap=False)
        with m.one(): pts = [(-.34, .5), (-.34, .9), (0, 1.2), (.34, .9), (.34, .5)]; m.put([(x, -.99 + (z - .5) * .06, z) for x, z in pts], [tuple(range(5))[::-1]], [[(x, z) for x, z in pts][::-1]], 'fire', GLOW, extra=1); m.tube([(x * 1.12, -1.03 + (z - .5) * .06, z + .02) for x, z in pts], .07, 6, col=IRON); m.box(.5, .9, .1, 0, -1.4, .28, 'fire', GLOW, bev=.02, extra=.7); m.box(.72, 1.0, .16, 0, -1.4, .16, 'stone', STONED, bev=.03); m.mark('mouth', 0, -1.4, .8)
        m.mark('smoke', 0, 0, 4.4, .8); [m.box(.5, .2, .14, -1.45 + (i % 2) * .05, -1.6 + (i // 2) * .24, .02 + (i % 3) * .0, 'metal', STEEL, bev=.03, axis=0) for i in range(6)]
    m.crate(3.2, -1.9, 0, .55, 8); m.mark('work', .6, -3.0, 0); m.mark('work', 2.6, -2.9, 0); m.mark('door', -1.2, -3.3, 0); m.lantern(.0, -1.0, 1.5)

# ============ INFIRMARY ============
def carepost(m, x, y, h=2.3, k=.26):
    with m.at(x, y, 0), m.one(): m.log((0, 0, -.1), (0, 0, h), .06, 6, col=WOODD); m.box(.86, .08, .86, 0, -.06, h - .75, 'plain', CREAM, bev=.05); m.snowbun(0, -.06, h + .1, .44, .1, .08, 8); 
    with m.at(x, y - .11, h - .33), m.one(): heartleaf(m, k)
@model('infirmary1')
def _(m):
    W, L, h, H = 2.0, 4.4, 1.35, 2.75; col = hexc('eef0ea')         # white wall tent
    P = []
    for i in range(9):
        u = -L / 2 + L * i / 8; s_ = .05 * math.sin(math.pi * (i % 2)); P.append([(u, -W - .3, 0), (u, -W - .02, h * .5), (u, -W + s_, h), (u, -W * .52, lerp_(h, H, .48) - .07), (u, 0, H), (u, W * .52, lerp_(h, H, .48) - .07), (u, W - s_, h), (u, W + .02, h * .5), (u, W + .3, 0)])
    m.sheet([r[::-1] for r in P], mat='cloth', col=col, sharp=60, extra=.04, vc=lambda p, n, c: mix(c, hexc('9fb0b8'), max(0, 1 - p.z / .6) * .4)); m.log((-L / 2 - .3, 0, H + .04), (L / 2 + .3, 0, H + .04), .07, 6, col=WOODD)
    for s_ in (-1, 1):
        x = s_ * (L / 2 - .02); v = [(x, -W, 0), (x, W, 0), (x, W, h), (x, 0, H), (x, -W, h)]; m.put(v, [(0, 1, 2, 3, 4)[::s_]], None, 'cloth', mix(col, hexc('9fb0b8'), .2)); [m.log((s_ * (L / 2 + .06), q * W, 0), (s_ * (L / 2 + .06), q * W, h + .1), .06, 6, col=WOODD) for q in (-1, 1)]; [m.beam((s_ * L * .35, q * W, h), (s_ * L * .42, q * (W + 1.0), 0), .025, mat='straw', col=CREAM) for q in (-1, 1)]
    with m.at(0, -W - .02, 0), m.one(): m.put([(-.5, -.06, 0), (.5, -.06, 0), (.42, -.04, 1.5), (0, .02, 1.72), (-.42, -.04, 1.5)], [(0, 1, 2, 3, 4)], [[(0, 0), (1, 0), (.9, .9), (.5, 1), (.1, .9)]], 'window', GLOW, extra=.9); m.tube([(-.55, -.09, 0), (-.46, -.07, 1.5), (0, -.02, 1.78), (.46, -.07, 1.5), (.55, -.09, 0)], .06, 6, 'wood', WOODD); m.sheet([[(.52, -.1, z), (.7, -.3, z), (.92, -.26, z), (1.08, -.1, z)] for z in (0, .5, 1.0, 1.42)], mat='cloth', col=TEAL, sharp=80, extra=.1); m.mark('door', 0, -1.1, 0); m.mark('pane', 0, -.1, .8, .9)
    m.pillow(L * .94, 3.3, .2, .22, 6, 5, bend=m.gable(1, W, H - h), m=M.Translation((0, 0, h + .06))); carepost(m, -1.6, -W - .75); m.lantern(1.0, -W - .15, 1.25); m.beam((1.0, -W + .15, 0), (1.0, -W + .17, 1.75), .08); m.crate(1.9, -W - .55, 0, .5, 10); m.barrel(2.4, -W - .3, r=.25, h=.6); m.box(1.7, .62, .3, .0, W + 1.0, 0, col=WOOD, bev=.03)
@model('infirmary2')
def _(m):
    L, D, h, rh = 4.6, 3.6, 2.1, 1.75; T = hexc('2f7f82'); m.box(L + .4, D + .4, .24, mat='stone', col=STONE, bev=.06, z=-.05)
    with m.at(0, .1, .16):
        timber_walls(m, L, D, h, 0, hexc('eef0ea'), hexc('7a5236'), rh, (4, 2)); gable_roof(m, L, D / 2, rh, h + .02, T); m.door(.9, 1.55, 0, -D / 2 - .05, 0, col=T); m.window(.8, .74, -1.55, -D / 2 - .06, .75, frame=T); m.window(.8, .74, 1.55, -D / 2 - .06, .75, frame=T); m.window(.7, .7, L / 2 + .05, -.05, .8, 90, frame=T); m.window(.7, .7, -L / 2 - .05, -.05, .8, -90, frame=T); [m.window(.7, .66, x, D / 2 + .05, .8, 180, frame=T) for x in (-1.2, 1.2)]
        with m.at(0, -D / 2 - .5, h + .62), m.one(): m.lathe([(.5, 0), (.5, .07), (.44, .1)], 18, 0, 0, 0, 'plain', CREAM, rx=90); m.lathe([(.5, -.01), (.55, .02), (.55, .08), (.5, .1)], 18, 0, 0, 0, 'gold', BRASS, rx=90, cap=False)
        with m.at(0, -D / 2 - .63, h + .6), m.one(): heartleaf(m, .3)
        chimney(m, 1.5, .8, h + .3, 1.85, .58); m.lantern(-.75, -D / 2 - .35, 1.45)
    for i in range(2): x = -1.7 + i * 3.4; m.box(1.3, .5, .34, x, -D / 2 - .55, 0, col=WOOD, bev=.04); [m.ball(.13, x - .45 + q * .3, -D / 2 - .55, .4, 1, mat='leaf', col=mix(GREEN, hexc('8fb573'), rnd.random()), rough=.4, sharp=30) for q in range(4)]
    m.mark('work', 1.2, -D / 2 - 1.4, 0)
@model('infirmary3')
def _(m):
    L, D, h, rh = 4.9, 3.8, 2.2, 1.9; T = hexc('2f7f82'); W_ = hexc('eef0ea'); x0 = .55
    with m.at(x0, .1, 0):
        stone_walls(m, L, D, h, 0, STONEL)
        with m.at(0, 0, h): timber_walls(m, L + .1, D + .1, 1.3, .06, W_, hexc('7a5236'), rh, (5, 2), cross=False)
        z = h + 1.36; gable_roof(m, L + .1, (D + .1) / 2, rh, z, T, over=.5, rows=6, snow=.32); m.door(1.05, 1.65, 0, -D / 2 - .04, .06, col=T); [m.window(.85, .85, x, -D / 2 - .05, .75, frame=T) for x in (-1.6, 1.6)]; [m.window(.6, .72, x, -D / 2 - .1, h + .36, frame=T) for x in (-1.7, -.0, 1.7)]
        for s_ in (-1, 1): m.window(.75, .8, s_ * (L / 2 + .05), -.6, .8, 90 * s_, frame=T); m.window(.6, .7, s_ * (L / 2 + .1), -.6, h + .36, 90 * s_, frame=T); m.window(.6, .7, s_ * (L / 2 + .1), .7, h + .36, 90 * s_, frame=T)
        [m.window(.8, .8, x, D / 2 + .05, .8, 180, frame=T) for x in (-1.3, 1.3)]; chimney(m, 1.7, .8, z + .4, 2.0, .66)
        with m.at(0, -.3, z + rh - .25), m.one(): m.box(1.0, 1.0, .9, mat='wood', col=W_, bev=.03); [m.box(.14, .14, .75, a * .42, b * .42, .85, col=WOODD, bev=.02) for a in (-1, 1) for b in (-1, 1)]; m.lathe([(.9, 0), (.86, .06), (.45, .55), (.08, 1.1), (0, 1.14)], 8, 0, 0, 1.55, 'metal', T, sharp=20); m.lathe([(.24, 0), (.2, .1), (.14, .3), (0, .36)], 10, 0, 0, 1.08, 'gold', BRASS)
        m.pillow(.95, .9, .1, .12, 2, 2, m=M.Translation((0, -.3, z + rh + .64)))
        with m.at(0, -D / 2 - .98, h + .62), m.one(): m.lathe([(.46, 0), (.46, .07), (.4, .1)], 18, 0, 0, 0, 'plain', CREAM, rx=90); m.lathe([(.46, -.01), (.51, .02), (.51, .08), (.46, .1)], 18, 0, 0, 0, 'gold', BRASS, rx=90, cap=False)
        with m.at(0, -D / 2 - 1.11, h + .6), m.one(): heartleaf(m, .28)
        porch(m, 1.8, .9, 1.95, -D / 2 + .1, T); m.box(1.9, .9, .14, 0, -D / 2 - .45, -.04, 'stone', STONEL, bev=.04)
    with m.at(-2.75, -.2, 0):                                         # herb house of glass
        m.box(1.7, 2.6, .5, mat='brick', col=STONEL, bev=.04); 
        for i in range(4): y = -1.25 + i * .83; [m.beam((s_ * .8, y, .5), (s_ * .8, y, 1.5), .08, mat='metal', col=T) for s_ in (-1, 1)]; [m.beam((s_ * .8, y, 1.5), (0, y, 2.1), .07, mat='metal', col=T) for s_ in (-1, 1)]
        for s_ in (-1, 1): m.put([(s_ * .78, -1.25, .5), (s_ * .78, 1.25, .5), (s_ * .78, 1.25, 1.5), (s_ * .78, -1.25, 1.5)], [(0, 1, 2, 3)[::s_]], [[(0, 0), (1, 0), (1, 1), (0, 1)]], 'glass', hexc('a8d8c0'), extra=.6); m.put([(s_ * .8, -1.27, 1.5), (s_ * .8, 1.27, 1.5), (0, 1.27, 2.1), (0, -1.27, 2.1)], [(0, 1, 2, 3)[::s_]], [[(0, 0), (1, 0), (1, 1), (0, 1)]], 'glass', hexc('a8d8c0'), extra=.6); m.put([(-.78, s_ * 1.24, .5), (.78, s_ * 1.24, .5), (.78, s_ * 1.24, 1.5), (0, s_ * 1.24, 2.08), (-.78, s_ * 1.24, 1.5)], [(0, 1, 2, 3, 4)[::-s_]], [[(0, 0), (1, 0), (1, .6), (.5, 1), (0, .6)]], 'glass', hexc('a8d8c0'), extra=.6)
        m.beam((0, -1.35, 2.1), (0, 1.35, 2.1), .1, mat='metal', col=T); m.pillow(.62, 2.5, .1, .1, 2, 4, m=M.Translation((.34, 0, 1.9)) @ Euler((0, math.radians(37), 0)).to_matrix().to_4x4())
    m.lantern(x0 - .85, -D / 2 - .4, 1.7); m.mark('work', 1.6, -D / 2 - 1.5, 0); carepost(m, 2.9, -D / 2 - .9, 2.1, .24)

# ============ WORKSHOP ============
def telescope(m, x, y, z, rz=0):
    with m.at(x, y, z, rz), m.one(): [m.beam((*pol(a, .38), 0), (0, 0, .85), .05, col=WOODD) for a, i in ring(3)]; m.lathe([(.09, 0), (.09, .5), (.12, .52), (.12, 1.0), (.15, 1.02), (.15, 1.16)], 10, 0, .35, .72, 'gold', BRASS, rx=52); m.ball(.1, 0, 0, .88, 1, mat='gold', col=COPPER)
@model('workshop1')
def _(m):
    L, D, h, rh = 3.9, 3.1, 2.0, 1.4; C = hexc('b5732f')
    with m.at(.3, .2, 0): plank_walls(m, L, D, h, hexc('8f6a48'), gable=rh); gable_roof(m, L, D / 2, rh, h, hexc('7a5b48')); m.door(.85, 1.5, -.9, -D / 2 - .02, 0, col=C); m.window(1.0, .7, .75, -D / 2 - .04, .8); m.window(.7, .66, L / 2 + .06, 0, .85, 90); m.window(.7, .66, 0, D / 2 + .05, .85, 180)
    with m.at(1.4, .9, h + .2), m.one(): m.lathe([(.2, 0), (.2, 1.5), (.3, 1.62), (.27, 1.66), (.17, 1.66)], 10, col=mix(IRON, COPPER, .6), cap=False); m.mark('smoke', 0, 0, 1.9, .45)
    gear(m, .55, .3, -D / 2 - .3, h + .75, th=.1); m.box(1.7, .7, .1, 1.7, -D / 2 - .85, .74, col=WOODL, bev=.02, axis=0); [m.box(.1, .5, .74, 1.7 + s_ * .65, -D / 2 - .85, 0, col=WOODD, bev=.02) for s_ in (-1, 1)]; gear(m, .22, 1.4, -D / 2 - .85, .9, th=.07, teeth=9, rx=80, mat='metal', col=IRONL); m.box(.34, .22, .16, 2.0, -D / 2 - .8, .84, 'gold', COPPER, bev=.03); m.box(.3, .4, .02, 1.75, -D / 2 - .95, .84, 'plain', CREAM, bev=0, rz=20)
    m.barrel(-1.9, -D / 2 - .2); m.crate(-2.1, .2, 0, .7); m.lantern(-.25, -D / 2 - .08, 1.6); gear(m, .5, -2.05, -.75, .5, rz=-70, mat='metal', col=mix(IRONL, COPPER, .4)); m.mark('work', 1.6, -D / 2 - 1.55, 0); m.mark('work', -.2, -D / 2 - 1.5, 0)
@model('workshop2')
def _(m):
    L, D, h = 4.7, 3.7, 2.4; B = hexc('9a5a44'); C = hexc('b5732f')
    with m.at(0, .15, 0):
        m.box(L, D, h, mat='brick', col=B, bev=.04, cut=.6); [m.box(.34, .34, h + .1, a * L / 2, b * D / 2, 0, 'stone', STONE, bev=.05, cut=.8) for a in (-1, 1) for b in (-1, 1)]
        for i in range(3):                                            # saw tooth roof with skylights
            x = -L / 2 + L / 3 * (i + .5); w = L / 3; v = [(x - w / 2, -D / 2 - .1, h), (x + w / 2, -D / 2 - .1, h), (x - w / 2, -D / 2 - .1, h + 1.0), (x - w / 2, D / 2 + .1, h), (x + w / 2, D / 2 + .1, h), (x - w / 2, D / 2 + .1, h + 1.0)]; m.put(v, [(0, 1, 2), (4, 3, 5), (1, 4, 5, 2)], [[(0, 0), (w, 0), (0, 1)], [(0, 0), (w, 0), (w, 1)], [(0, 0), (D, 0), (D, w), (0, w)]], 'brick', B); m.put([(x - w / 2 - .01, D / 2, h + .12), (x - w / 2 - .01, -D / 2, h + .12), (x - w / 2 - .01, -D / 2, h + .92), (x - w / 2 - .01, D / 2, h + .92)], [(0, 1, 2, 3)], [[(0, 0), (1, 0), (1, 1), (0, 1)]], 'window', GLOW, extra=.8)
            sl = math.hypot(w, 1.0); m.box(sl + .1, D + .35, .08, x, 0, h + .53, 'metal', hexc('6b5a52'), bev=.02, ry=math.degrees(math.atan2(1.0, w)), base=False, axis=1); m.pillow(sl * .92, D + .2, .22, .18, 3, 5, m=M.Translation((x + .03, 0, h + .58)) @ Euler((0, math.atan2(1.0, w), 0)).to_matrix().to_4x4())
        m.door(1.1, 1.7, -1.3, -D / 2 - .02, 0, col=C); m.window(1.6, 1.0, .75, -D / 2 - .03, .75, frame=IRONL); [m.window(.9, .8, s_ * (L / 2 + .02), 0, .85, 90 * s_, frame=IRONL) for s_ in (-1, 1)]; [m.window(.9, .8, x, D / 2 + .02, .85, 180, frame=IRONL) for x in (-1.1, 1.1)]
    with m.at(2.0, 1.6, 0), m.one(): m.lathe([(.42, 0), (.36, 3.4), (.3, 4.6), (.42, 4.76), (.38, 4.82), (.26, 4.82)], 12, 0, 0, 0, 'brick', hexc('a8674a'), cap=False); m.mark('smoke', 0, 0, 5.1, .6)
    gear(m, .72, -.15, -D / 2 - .05, h + .35, th=.12, teeth=14); gear(m, .4, .85, -D / 2 - .05, h + .05, th=.12, teeth=9, mat='metal', col=IRONL); m.tube([(L / 2 + .1, -1.2, .1), (L / 2 + .35, -1.2, .1), (L / 2 + .35, -1.2, 2.0), (L / 2 + .1, -1.2, 2.2)], .1, 8, 'gold', COPPER); m.lantern(-.6, -D / 2 - .2, 1.8); m.crate(2.4, -D / 2 - .5, 0, .7, 10); m.box(1.4, .6, .1, .7, -D / 2 - 1.0, .7, col=WOODL, bev=.02); [m.box(.1, .44, .7, .7 + s_ * .55, -D / 2 - 1.0, 0, col=WOODD, bev=.02) for s_ in (-1, 1)]; gear(m, .2, .5, -D / 2 - 1.0, .86, th=.07, teeth=8, rx=80); m.mark('work', .7, -D / 2 - 1.75, 0); m.mark('work', -1.2, -D / 2 - 1.4, 0)
@model('workshop3')
def _(m):
    L, D, h = 5.0, 4.0, 2.5; B = hexc('9a5a44'); C = hexc('b5732f')
    with m.at(0, .1, 0):
        m.box(L, D, h, mat='brick', col=B, bev=.04, cut=.6); [m.box(.4, .4, h + .1, a * L / 2, b * D / 2, 0, 'stone', STONEL, bev=.05, cut=.8) for a in (-1, 1) for b in (-1, 1)]; m.box(L + .5, D + .5, .22, 0, 0, h, 'stone', STONE, bev=.06, cut=.9); m.pillow(L + .2, D + .2, .2, .2, 6, 5, m=M.Translation((0, 0, h + .22)))
        with m.at(-.4, 0, h + .2):                                    # brass dome with an eye to the stars
            m.lathe([(1.55, 0), (1.55, .7), (1.68, .74), (1.68, .86), (1.5, .9)], 20, mat='brick', col=B, cap=False); [m.window(.42, .42, *pol(a, 1.56), .16, a + 90, frame=BRASS, cross=False, sill=False) for a, i in ring(8, 22)]
            m.lathe([(1.5, 0), (1.42, .42), (1.18, .84), (.8, 1.18), (.34, 1.38), (0, 1.42)], 20, 0, 0, .88, 'gold', COPPER, sharp=50); [m.tube([(1.52 * math.cos(b) * math.cos(a), 1.52 * math.cos(b) * math.sin(a), .88 + 1.44 * math.sin(b)) for b in [math.pi / 2 * q / 6 for q in range(7)]], .05, 5, 'gold', BRASS) for a in [math.tau * i / 8 for i in range(8)]]
            m.lathe([(.3, 0), (.3, 1.3), (.38, 1.34), (.38, 1.6), (.3, 1.62)], 14, 0, -.55, 1.35, 'gold', BRASS, rx=48); m.ball(.13, 0, 0, 2.36, 1, mat='gold', col=BRASS)
        m.door(1.2, 1.8, 0, -D / 2 - .02, 0, col=C); [m.window(1.1, 1.1, x, -D / 2 - .03, .75, frame=IRONL) for x in (-1.65, 1.65)]; [m.window(1.0, 1.0, s_ * (L / 2 + .02), 0, .8, 90 * s_, frame=IRONL) for s_ in (-1, 1)]; [m.window(.95, 1.0, x, D / 2 + .02, .8, 180, frame=IRONL) for x in (-1.4, 0, 1.4)]
    with m.at(1.95, 1.4, 0), m.one(): m.lathe([(.44, 0), (.36, 4.0), (.3, 5.2), (.44, 5.38), (.4, 5.44), (.26, 5.44)], 12, 0, 0, 0, 'brick', hexc('a8674a'), cap=False); [m.lathe([(.36, q), (.42, q + .03), (.42, q + .13), (.36, q + .16)], 12, mat='gold', col=BRASS, cap=False) for q in (3.3, 4.6)]; m.mark('smoke', 0, 0, 5.7, .7)
    gear(m, .62, -2.0, -D / 2 - .2, h + .15, th=.13, teeth=14); gear(m, .36, -1.18, -D / 2 - .2, h + .42, th=.13, teeth=9, mat='metal', col=IRONL); gear(m, .5, 1.7, -D / 2 - .2, h + .2, th=.13, teeth=12, col=COPPER); m.lantern(-.85, -D / 2 - .15, 1.95); m.lantern(.85, -D / 2 - .15, 1.95); telescope(m, 2.9, -D / 2 - .7, 0, 25); m.crate(-2.8, -D / 2 - .4, 0, .7, 10); m.mark('work', 1.9, -D / 2 - 1.3, 0); m.mark('work', -1.5, -D / 2 - 1.4, 0)

# ============ WATCHTOWER ============
def ballista(m, z, k=1.0):
    with m.at(0, 0, z, k=k), m.one(): m.lathe([(.2, 0), (.14, .5)], 8, mat='wood', col=WOODD); m.beam((0, .55, .55), (0, -.95, .68), .14, .12); m.tube([(-.85, -.3, .66), (-.5, -.68, .66), (0, -.8, .66), (.5, -.68, .66), (.85, -.3, .66)], .05, 6, 'wood', WOODL); m.tube([(-.85, -.3, .66), (0, .3, .66), (.85, -.3, .66)], .015, 4, 'straw', CREAM); m.log((0, .3, .72), (0, -1.15, .8), .025, 5, col=WOODL); m.lathe([(.05, 0), (0, .16)], 5, 0, -1.15, .8, 'metal', STEEL, rx=84)
def tower_top(m, z, w, roof=True, col=ROOFR, light=True):
    m.box(w * 2 + .3, w * 2 + .3, .14, 0, 0, z, col=WOOD, bev=.03, cut=.8)
    for s_ in (-1, 1):
        for q in range(5): x = -w + w * 2 * q / 4; m.box(.1, .1, .75, x, s_ * w, z + .14, col=WOODD, bev=.02); m.box(.1, .1, .75, s_ * w, x, z + .14, col=WOODD, bev=.02) if 0 < q < 4 else None
        m.box(w * 2 + .2, .1, .12, 0, s_ * w, z + .8, col=WOOD, bev=.02); m.box(.1, w * 2 + .2, .12, s_ * w, 0, z + .8, col=WOOD, bev=.02)
        m.box(w * 2, .06, .3, 0, s_ * w, z + .3, col=mix(WOOD, WOODD, .3), bev=.015); m.box(.06, w * 2, .3, s_ * w, 0, z + .3, col=mix(WOOD, WOODD, .3), bev=.015)
    if roof:
        [m.box(.13, .13, 1.75, a * w * .92, b * w * .92, z + .1, col=WOODD, bev=.02) for a in (-1, 1) for b in (-1, 1)]; R = w * 1.42 * 1.35; m.lathe([(R, 0), (R * .98, .08), (R * .5, .72), (.1, 1.35), (0, 1.38)], 4, 0, 0, z + 1.8, 'wood', col, sharp=20, rz=45); m.lathe([(R * .98, .1), (R * .9, .28), (R * .47, .88), (.14, 1.42), (0, 1.46)], 4, 0, 0, z + 1.8, 'snow', SNOW, sharp=60, rz=45, extra=.2)
    if light: m.lantern(w * .9, -w - .35, z + .75)
@model('watchtower1')
def _(m):
    h = 3.6
    for a in (-1, 1):
        for b in (-1, 1): m.log((a * 1.25, b * 1.25, -.2), (a * .95, b * .95, h + .1), .13, 7, col=WOODD)
    for q in (0, 1):
        z0, z1 = h * q / 2 + .1, h * (q + 1) / 2 - .05; r0, r1 = 1.25 - .15 * q, 1.1 - .15 * q
        for s_ in (-1, 1): m.beam((-r0, s_ * r0, z0), (r1, s_ * r1, z1), .09); m.beam((s_ * r0, r0, z0), (s_ * r1, -r1, z1), .09); m.beam((-r1, s_ * r1, z1), (r1, s_ * r1, z1), .11); m.beam((s_ * r1, -r1, z1), (s_ * r1, r1, z1), .11)
    tower_top(m, h, 1.15); ballista(m, h + .14, .9)
    with m.one(): [m.log((x, -1.75, 0), (x, -1.2, h + .3), .05, 5, col=WOOD) for x in (-.25, .25)]; [m.log((-.27, -1.72 + .5 * i / 9, .3 + i * .36), (.27, -1.72 + .5 * i / 9, .3 + i * .36), .032, 5, col=WOODL) for i in range(10)]
    m.crate(1.7, .9, 0, .55, 12); m.mark('muzzle', 0, 0, h + 1.0); m.mark('door', 0, -2.4, 0); m.mark('post', .55, .45, h + .14); flag(m, 0, 0, h + 3.0, 1.2, .8, .5, RED)
@model('watchtower2')
def _(m):
    h = 4.3; m.box(2.9, 2.9, 1.5, mat='brick', col=STONE, bev=.06, cut=.7, taper=.05); m.box(3.1, 3.1, .2, 0, 0, 1.45, 'stone', STONEL, bev=.05, cut=1); m.door(.8, 1.2, 0, -1.47, 0)
    for a in (-1, 1):
        for b in (-1, 1): m.log((a * 1.2, b * 1.2, 1.5), (a * 1.05, b * 1.05, h + .1), .15, 7, col=WOODD)
    for i in range(7): [m.box(.31, .08, h - 1.75, -1.0 + i * .33, s_ * 1.1, 1.65, col=mix(WOOD, WOODD, rnd.random() * .4), bev=.015, cut=1) for s_ in (-1, 1)]; [m.box(.08, .31, h - 1.75, s_ * 1.1, -1.0 + i * .33, 1.65, col=mix(WOOD, WOODD, rnd.random() * .4), bev=.015, cut=1) for s_ in (-1, 1)]
    m.window(.4, .55, 0, -1.16, 2.5, cross=False); m.window(.4, .55, 1.16, 0, 2.5, 90, cross=False); m.window(.4, .55, -1.16, 0, 2.5, -90, cross=False); tower_top(m, h, 1.35, col=ROOFB); ballista(m, h + .14, 1.1); m.barrel(1.85, -1.1); m.crate(-1.95, -.9, 0, .6, 8); flag(m, 0, 0, h + 3.2, 1.3, .9, .55, RED); m.mark('muzzle', 0, 0, h + 1.1); m.mark('door', 0, -2.4, 0); m.mark('post', .65, .55, h + .14)
@model('watchtower3')
def _(m):
    h = 5.2; m.lathe([(1.75, 0), (1.72, .3), (1.5, .5), (1.36, 2.6), (1.3, h - .7), (1.75, h - .2), (1.78, h)], 16, mat='brick', col=STONE, sharp=30); m.lathe([(1.78, 0), (1.85, .04), (1.85, .2), (1.78, .24)], 16, 0, 0, .3, 'stone', STONEL)
    for a, i in ring(10): m.box(.42, .62, .55, *pol(a, 1.62), h, 'stone', STONEL, bev=.06, rz=a); m.snowbun(*pol(a, 1.62), h + .54, .24, .3, .1, 8)
    m.lathe([(1.4, 0), (0, .001)], 16, 0, 0, h + .02, 'stone', STONE, cap=False); m.door(.85, 1.4, 0, -1.6, 0); [m.window(.36, .6, *pol(a, 1.42), z, a + 90, cross=False, sill=False) for a, z in ((-90, 2.6), (0, 2.0), (180, 2.0), (-45, 3.6), (225, 3.6))]
    m.lathe([(.25, 0), (.2, .8), (.55, 1.15), (.85, 1.45), (.88, 1.55), (.7, 1.52), (.2, 1.2)], 14, 0, 0, h, 'metal', IRON, cap=False); m.lathe([(.74, 0), (.5, .22), (0, .36)], 12, 0, 0, h + 1.42, 'fire', GLOW, wob=.25, extra=1, cap=False); m.mark('bowl', 0, 0, h + 1.65, .72); [m.tube([(*pol(a, .86), h + 1.5), (*pol(a, 1.0), h + 1.9)], .04, 5, col=IRON) for a, i in ring(6)]
    with m.at(0, -1.05, 0): ballista(m, h + .02, .95)
    flag(m, -1.4, .6, h + .3, 2.3, 1.0, .7, RED); m.mark('muzzle', 0, -1.0, h + 1.0); m.mark('door', 0, -2.6, 0); m.mark('post', -.75, -.6, h + .02); m.lantern(.7, -1.95, 1.7); m.barrel(2.0, -.7); m.crate(-2.1, -.6, 0, .6, 12)
