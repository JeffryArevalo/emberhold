# The places of the frozen lands and the props of the stories (js/show.js).
from parts import *
PLACE = {}
def place(name, **k):
    def deco(fn): PLACE[name] = (fn, {'ground': True, 'ao': .9, 'reach': 2.4, **k}); return fn
    return deco
ROCK, ROCKD, DARK, RUST, SAND = hexc('6d7484'), hexc('4b5160'), hexc('22242e'), hexc('8d4f34'), hexc('cdb78f')
def U(a, b): return a + (b - a) * rnd.random()
def mound(m, x, y, rx, ry, h, **k): m.ball(1, x, y, 0, 3, sx=rx, sy=ry, sz=h, mat='snow', col=SNOW, rough=.16, freq=1.3, flat=0, sharp=80, extra=0, **k)
def cloth(m, pts, sag=.25, n=7, col=RED, snow=False):      # a sheet hanging between four corners
    a, b, c, d = [V(p) for p in pts]; P = [[a.lerp(b, i / n).lerp(d.lerp(c, i / n), j / n) + V((0, 0, -sag * math.sin(math.pi * i / n) * math.sin(math.pi * j / n) + .05 * nz(i * .7, j * .7, 3))) for j in range(n + 1)] for i in range(n + 1)]
    m.sheet(P, mat='cloth', col=col, sharp=85); m.sheet([r[::-1] for r in P], mat='cloth', col=mix(col, DARK, .35), sharp=85)
    if snow: m.sheet([[p + V((0, 0, .1 * math.sin(math.pi * min(1, .1 + i / n)) * math.sin(math.pi * min(1, .1 + j / n)))) for j, p in enumerate(r)] for i, r in enumerate(P)], mat='snow', col=SNOW, sharp=85, extra=.1)
def cliff(m, x, y, rx, ry, h, n=9, col=ROCK, snow=True, steps=4, sd=None):   # a rock tower with ledges
    sd = sd if sd is not None else rnd.random() * 60; seg = n * 2; prof = []
    for i in range(steps): q = 1 - .13 * i; prof += [(q, i / steps), (q * .97, (i + .82) / steps)]
    prof.append((1 - .13 * steps + .03, 1.)); G = []
    for j in range(seg):
        a = math.tau * j / seg; row = []
        for k, (q, z) in enumerate(prof): w = 1 + .20 * nz(math.cos(a) * 1.5 + sd, math.sin(a) * 1.5, z * 1.3) + .13 * nz(math.cos(a) * 4 + sd, math.sin(a) * 4, z * 3 + 7); row.append((x + rx * q * w * math.cos(a), y + ry * q * w * math.sin(a), z * h * (1 + .12 * nz(math.cos(a) + sd, math.sin(a), 9)) - .1))
        G.append(row)
    m.sheet(G, wrap=True, mat='stone', col=col, sharp=28, uvs=.6, var=.05); top = [r[-1] for r in G]; c = sum((V(p) for p in top), V((0, 0, 0))) / seg; m.sheet([[p, tuple(V(p).lerp(c, .5) + V((0, 0, .12))), tuple(c + V((0, 0, .2)))] for p in top], wrap=True, mat='stone', col=col, sharp=40)
    if snow:
        m.sheet([[tuple(V(p).lerp(c, .02) + V((0, 0, -.12))), tuple(V(p).lerp(c, .02) + V((0, 0, .2))), tuple(V(p).lerp(c, .3) + V((0, 0, .5))), tuple(c + V((0, 0, .62)))] for p in top], wrap=True, sharp=80)
        for i in range(1, steps): k = i * 2; m.sheet([[r[k - 1], tuple(V(r[k - 1]) * .985 + V((x, y, 0)) * .015 + V((0, 0, .16))), tuple(V(r[k]) + V((0, 0, .12)))] for r in G], wrap=True, sharp=80)
    return c
def windowhole(m, w, h, x, y, z, rz=0, col=DARK): m.box(w, .12, h, x, y, z, 'plain', col, bev=.02, rz=rz, var=0)
def shards(m, L, col=hexc('8fe6ff'), mat='ice'):
    for x, y, z, r, h, rx, ry in L: m.lathe([(r * .7, -.2), (r, h * .18), (r * .82, h * .72), (0, h)], 6, x, y, z, mat, col, rx=rx, ry=ry, sharp=14, extra=1)
def person(m, x, y, z=0, col=RED, k=1, rz=0):
    with m.at(x, y, z, rz, k=k), m.one(): m.lathe([(.34, 0), (.36, .15), (.27, .75), (.16, .98)], 9, mat='cloth', col=col, sharp=70); m.ball(.21, 0, 0, 1.12, 2, mat='cloth', col=mix(col, CREAM, .5)); m.ball(.13, 0, -.12, 1.1, 1, mat='plain', col=hexc('e8b48c'))

@place('pl_sled')
def _(m):
    from models4 import sled
    for i, (x, y, rz, rx) in enumerate(((-3.1, .6, 24, 5), (.3, -.5, 8, -4), (3.4, .8, -16, 6))):
        with m.at(x, y, -.05, rz, rx, k=1.35): sled(m, 0, 0)
        mound(m, x - .5, y + .9, 1.9, 1.1, .75); mound(m, x + 1.1, y - .5, .9, .6, .32)
    with m.at(.3, -.5, .5, 8): cloth(m, ((-1.5, -.75, .7), (1.5, -.75, .6), (1.4, .8, 1.0), (-1.4, .8, 1.2)), -.35, col=hexc('7a5a44'), snow=True)
    m.barrel(-1.4, -1.6, 0, .34, .8); m.crate(1.9, -1.7, -.1, .7, 20); m.crate(5.0, -.7, -.2, .6, -30); sack(m, -4.4, -.9); m.log((-1.2, 1.2, -.2), (-1.0, 1.1, 2.7), .07, 7, col=WOODD); m.tube([(-1.0, 1.1, 2.6), (-.6, .8, 2.62)], .03, 5, 'metal', IRON); m.lantern(-.6, .8, 2.1, 1.4, hang=False)
    cloth(m, ((-1.02, 1.1, 2.5), (-2.2, 1.3, 2.4), (-2.1, 1.25, 1.7), (-1.05, 1.1, 1.85)), .05, 5, RED)
@place('pl_tree')
def _(m):
    P = []; n = 26
    for j in range(n):
        a = math.tau * j / n; row = []
        for i in range(11): t = i / 10; z = 7.4 * t; r = (2.15 + 2.1 * (1 - t) ** 5 * (1 + .55 * math.cos(5 * a + .4)) + .35 * t ** 4) * (1 + .10 * math.sin(9 * a + z * .5) + .12 * nz(math.cos(a) * 2, math.sin(a) * 2, z * .5)); row.append((r * math.cos(a), r * math.sin(a), z - .2))
        P.append(row)
    m.sheet(P, wrap=True, mat='wood', col=hexc('7a5844'), sharp=60, uvs=.6, vc=lambda p, nn, c: mix(c, hexc('3f2c26'), min(1, max(0, .5 - p.z * .05 + .5 * nz(p.x * 2, p.y * 2, p.z * .4)))))
    m.ball(2.7, 0, 0, 7.0, 3, sz=.42, mat='snow', col=SNOW, rough=.2, flat=-.1, sharp=80, extra=.2)
    for a, l, z, u in ((20, 4.2, 5.4, 1.9), (75, 3.5, 6.2, 2.4), (140, 4.4, 5.2, 1.8), (205, 3.6, 6.0, 2.2), (325, 3.9, 6.3, 2.1), (285, 2.7, 6.6, 1.5)):
        p0 = V((*pol(a, 1.5), z)); p1 = V((*pol(a + 8, l * .62), z + u * .6)); p2 = V((*pol(a + 2, l), z + u)); m.tube([p0, p1, p2], [.55, .36, .16], 9, 'wood', hexc('6b4c3c')); m.tube([p1, p1 + V((*pol(a + 60, 1.1), .9)), p1 + V((*pol(a + 40, 1.7), 1.7))], [.2, .13, .05], 6, 'wood', hexc('6b4c3c')); m.tube([p + V((0, 0, .22 - .05 * i)) for i, p in enumerate((p0.lerp(p1, .4), p1, p2))], [.32, .28, .1], 7, 'snow', SNOW)
    m.door(1.15, 1.9, .1, -2.75, -.05, 0, col=hexc('a5432f')); m.window(.8, .8, 1.35, -2.18, 2.9, 24); m.window(.7, .7, -1.15, -2.2, 3.9, -24)
    m.beam((-.7, -3.2, 2.25), (.9, -3.2, 2.25), .14); m.pillow(1.9, .9, .2, .16, 4, 3, m=M.Translation((.1, -3.0, 2.3)))
    m.tube([(2.0, .3, 4.2), (2.9, .3, 4.3), (3.0, .3, 5.4)], .16, 8, 'metal', IRON); m.lathe([(.1, 0), (.3, .02), (0, .2)], 8, 3.0, .3, 5.5, 'metal', IRON); m.mark('smoke', 3.0, .3, 5.8, .5); m.lantern(-.95, -3.05, 1.5, 1.5); m.barrel(2.2, -2.7); m.barrel(2.8, -2.3, 0, .26, .6); m.woodpile(-2.9, -2.5, 0, 1.3, 4, .13, 20); mound(m, -1.7, -3.6, 1.2, .5, .28); mound(m, 2.9, -3.2, 1.5, .6, .3)
@place('pl_spring')
def _(m):
    for i, (x, y, r, z) in enumerate(((-1.7, 1.9, 2.1, 1.7), (1.9, 1.0, 2.0, 1.05), (-1.1, -1.2, 1.9, .55), (2.0, -2.0, 1.5, .25))):
        m.lathe([(r * 1.25, -.4), (r * 1.18, z * .4), (r * 1.08, z), (r * .98, z + .14), (r * .9, z + .02)], 22, x, y, 0, 'stone', hexc('b59a7a') if i % 2 else hexc('c4a888'), wob=.13, cap=False, sharp=50); m.lathe([(r * .97, 0), (0, .001)], 22, x, y, z + .03, 'ice', hexc('35c3c9'), wob=.10, cap=False, extra=1)
        for k in range(9): a = U(0, 360); m.ball(U(.16, .42), x + r * 1.12 * math.cos(math.radians(a)), y + r * 1.12 * math.sin(math.radians(a)), z + .02, 2, sz=.7, mat='stone', col=mix(ROCK, SAND, U(.1, .6)), rough=.35, sharp=35)
        for k in range(12):
            a = U(0, 360); q = r * U(1.12, 1.35); X, Y = x + q * math.cos(math.radians(a)), y + q * math.sin(math.radians(a))
            for g in range(5): m.tube([(X, Y, z * .6), (X + U(-.16, .16), Y + U(-.16, .16), z * .6 + U(.35, .7))], [.045, .008], 4, 'leaf', mix(hexc('6fae48'), hexc('a8c95a'), rnd.random()))
        m.mark('steam', x, y, z + .2, r)
    for a, r, k in ((165, 4.6, 1.1), (100, 4.7, 1.5), (62, 4.8, 1.2), (22, 5.0, 1.0)): rock(m, k, *pol(a, r), sz=1.1)
    for a, r in ((200, 4.3), (240, 4.4), (300, 4.6), (345, 4.5), (130, 5.0)): x, y = pol(a, r); mound(m, x, y, 1.5, 1.0, .35)
@place('pl_village')
def _(m):
    mound(m, 0, .6, 7.2, 5.2, 1.5); mound(m, -3.2, 1.8, 3.4, 2.4, 2.4); mound(m, 3.4, 1.4, 3.2, 2.6, 2.1)
    def tip(x, y, z, rz, L, W, H, col, sm=False):
        with m.at(x, y, z, rz): gable_roof(m, L, W, H, 0, col, over=.4, rows=5, snow=.36); m.box(L - .1, W * 1.7, .9, 0, 0, -.8, 'plain', CREAM, bev=.02); [m.beam((s_ * L / 2, -.02, -.4), (s_ * L / 2, 0, H - .1), .14, col=WOODD) for s_ in (-1, 1)]; chimney(m, L * .22, .3, .3, H + .9, .6)
        if sm: q = V((x, y, z)) + Euler((0, 0, math.radians(rz))).to_matrix() @ V((L * .22, .3, H + 1.5)); m.mark('smoke', q.x, q.y, q.z, .5)
    tip(-3.4, 1.4, 1.9, 20, 3.0, 1.5, 1.5, ROOFR); tip(2.9, 1.8, 1.7, -16, 3.2, 1.6, 1.6, ROOFB); tip(-.2, -1.0, 1.0, 6, 2.8, 1.5, 1.45, hexc('7a4a34'), True); tip(4.6, -1.6, .5, -30, 2.4, 1.3, 1.3, ROOFG)
    with m.at(-.2, -1.0, .55, 6): m.window(.7, .55, 0, -1.55, .15); mound(m, -1.2, -1.9, .9, .4, .4); mound(m, 1.3, -1.9, .9, .4, .45)
    m.box(1.9, 1.9, 3.4, .4, 3.6, .6, 'brick', STONE, bev=.05, cut=.7); m.lathe([(1.5, 0), (1.35, .2), (.14, 3.2), (0, 3.4)], 4, .4, 3.6, 3.95, 'wood', ROOFB, rz=45, sharp=20); m.lathe([(1.05, 1.0), (.2, 3.0), (0, 3.3)], 4, .4, 3.6, 4.1, 'snow', SNOW, rz=45, sharp=60); windowhole(m, .6, 1.0, .4, 2.62, 2.5); m.lathe([(.32, 0), (.26, .2), (.16, .42), (.05, .46)], 10, .4, 2.55, 2.75, 'gold', BRASS)
    m.log((5.9, -2.9, -.2), (5.9, -2.9, 1.6), .08, 7, col=WOODD); m.box(1.2, .08, .4, 5.6, -2.95, 1.1, col=WOODL, bev=.03, rz=8); m.fence((-6, -2.6, .1), (-3.2, -3.3, .1))
@place('pl_station')
def _(m):
    m.box(8.4, 2.4, .5, 0, .9, 0, 'stone', STONE, bev=.05, cut=1.2); m.box(8.4, .2, .54, 0, -.3, 0, 'stone', STONEL, bev=.04, cut=.8)
    with m.at(-1.8, 1.2, .5): timber_walls(m, 4.0, 2.0, 2.0, bays=(4, 2), col=hexc('d8c4a0'), gable=1.1); gable_roof(m, 4.0, 1.0, 1.1, 2.0, ROOFG, over=.5, snow=.3); m.door(.9, 1.6, -.1, -1.08, 0, col=TEAL); m.window(.7, .8, -1.35, -1.08, .8); m.window(.7, .8, 1.2, -1.08, .8); chimney(m, 1.2, .4, 2.0, 1.6, .55)
    with m.at(1.0, .2, .5): m.lathe([(.18, 0), (.12, .15), (.07, .3), (.07, 2.5)], 8, col=IRON); m.lathe([(.52, -.14), (.56, -.1), (.56, .1), (.52, .14)], 18, 0, 0, 2.9, 'metal', IRON, rx=90); m.lathe([(.47, 0), (0, .001)], 18, 0, -.15, 2.9, 'window', hexc('ffe9b8'), rx=90, cap=False, extra=1); m.beam((0, -.18, 2.9), (0, -.18, 3.24), .05, .03, 'plain', DARK); m.beam((0, -.18, 2.9), (.24, -.18, 2.8), .05, .03, 'plain', DARK); m.snowbun(0, 0, 3.44, .5, .16, .14)
    with m.at(3.6, 1.2, .5): m.box(.16, .16, 4.4, col=WOODD, bev=.03); m.box(1.3, .08, .26, .62, -.05, 3.8, 'plain', RED, bev=.03, ry=24); m.lantern(.1, -.2, 3.0, 1.2); m.bench_ = 0
    for s_ in (-1, 1): m.box(13, .07, .1, 0, -1.9 + s_ * .42, .1, 'metal', STEEL, bev=.012, axis=0)
    for i in range(17): m.box(.18, 1.5, .09, -6.4 + i * .8, -1.9, .03, col=WOODD, bev=.015)
    with m.at(3.1, -1.9, .2):                          # the engine
        for x in (-1.3, -.45, .4): [m.lathe([(.42, -.06), (.45, 0), (.42, .06)], 14, x, s_ * .5, .42, 'metal', RUST if x < 0 else IRON, rx=90) for s_ in (-1, 1)]
        m.box(3.7, .95, .3, -.3, 0, .62, 'metal', IRON, bev=.04); m.lathe([(.55, -1.6), (.6, -1.5), (.6, 1.0), (.5, 1.12), (0, 1.14)], 16, 0, 0, 1.4, 'metal', hexc('39505a'), ry=90); [m.lathe([(.615, -.04), (.615, .04)], 16, x, 0, 1.4, 'gold', BRASS, ry=90, cap=False) for x in (-.9, 0, .8)]; m.lathe([(.16, 0), (.18, .5), (.32, .8), (.28, .82)], 10, .75, 0, 1.9, 'metal', IRON); m.lathe([(.26, 0), (.24, .2), (0, .36)], 10, 0, 0, 1.95, 'gold', BRASS)
        m.box(1.2, 1.2, 1.5, -1.65, 0, .75, 'metal', hexc('39505a'), bev=.05); m.box(1.5, 1.4, .1, -1.65, 0, 2.25, 'metal', IRON, bev=.03); m.pillow(1.5, 1.4, .24, .18, 3, 3, m=M.Translation((-1.65, 0, 2.34))); windowhole(m, .5, .5, -1.65, -.6, 1.5); m.pillow(2.2, .8, .16, .16, 5, 3, m=M.Translation((-.1, 0, 1.98))); m.lathe([(.16, 0), (.2, .14), (.16, .16)], 10, 1.22, 0, 1.9, 'window', GLOW, ry=90, extra=1); m.lathe([(.0, 0), (.6, .5)], 4, 1.7, 0, .15, 'metal', RUST, ry=-90, cap=False)
    mound(m, -4.8, -2.4, 2.2, .9, .8); mound(m, 5.6, -2.6, 1.7, .8, .6); mound(m, .3, -3.1, 2.4, .6, .3); m.barrel(-4.0, .4, .5); m.crate(2.2, 1.4, .5, .7, 14); m.crate(2.9, 1.5, .5, .5, -20)
@place('pl_canyon')
def _(m):
    for x, y, rx, ry, h in ((-4.2, .8, 2.7, 2.5, 7.4), (4.3, .6, 2.8, 2.6, 8.2), (-3.0, 4.2, 2.8, 2.4, 9.2), (3.6, 4.4, 3.0, 2.4, 9.8), (-6.4, -1.4, 1.8, 1.7, 3.8), (6.6, -1.6, 1.9, 1.7, 3.4), (.2, 7.0, 3.6, 2.0, 8.6)): cliff(m, x, y, rx, ry, h, steps=4 if h > 5 else 3, col=mix(ROCK, hexc('7a6a6a'), U(0, .5)))
    for i in range(5):                                  # ribs of something large
        y = -1.7 - i * .55; k = 1 - .07 * abs(i - 2)
        for s_ in (-1, 1): m.tube([(-.2 + s_ * .12, y, .12), (-.2 + s_ * 1.0 * k, y - .05, .55 * k), (-.2 + s_ * .95 * k, y - .1, 1.25 * k), (-.2 + s_ * .4 * k, y - .12, 1.62 * k)], [.08, .09, .07, .025], 6, 'plain', CREAM)
    m.tube([(-.2, -1.3, .16), (-.2, -2.8, .2), (-.2, -4.3, .1)], [.12, .15, .08], 7, 'plain', CREAM); m.ball(.42, .1, -4.9, .3, 2, sy=1.35, mat='plain', col=CREAM, rough=.1); [m.ball(.1, .1 + s_ * .17, -5.35, .38, 1, mat='plain', col=DARK) for s_ in (-1, 1)]
    for i in range(7): x, y = U(-2.2, 2.2), U(-5, -1); m.tube([(x, y, .05), (x + U(-.5, .5), y + U(-.3, .3), .08)], .05, 5, 'plain', CREAM)
    mound(m, -2.0, -3.4, 1.6, .9, .4); mound(m, 2.4, -3.0, 1.7, .9, .45)
    for x, y, z in ((-.9, 2.4, .9), (.5, 2.0, .7), (1.5, 3.0, 1.5), (-1.7, 1.4, 2.9), (2.1, 1.5, 3.4), (.0, 3.6, 1.2)): m.mark('eyes', x, y, z)
@place('pl_ship')
def _(m):
    L, st = 6.4, 15; G = []
    with m.at(0, 0, .3, 0, 0, 7), m.at(0, 0, 0, 0, 9):
        for i in range(st):
            t = i / (st - 1) * 2 - 1; w = 1.75 * (1 - max(0, t) ** 3.2) ** .75 * (1 - max(0, -t) ** 6 * .45) + .02; ht = 2.5 + 1.2 * abs(t) ** 2.6 + (.5 if t > 0 else .3) * abs(t); x = L * t; row = []
            for j in range(9): q = j / 8 * 2 - 1; a = abs(q); row.append((x + (1.0 * t ** 3 * (a ** 2) if t > 0 else -.2 * a), math.copysign(w * (1 - (1 - a) ** 2.2), q), ht * a ** 2.4 - .4))
            G.append(row)
        band = lambda p, n, c: mix(c, WOODD, .5) if int((p.z + 9) / .42) % 3 == 0 else c
        m.sheet(G, mat='wood', col=hexc('7a4c36'), sharp=60, vc=band); m.sheet([r[::-1] for r in G], mat='wood', col=WOODD, sharp=60)
        dk = [[(r[0][0] * .97, V(r[1]).lerp(V(r[7]), k / 6).y * .98, r[1][2] * .62 + .5) for k in range(7)] for r in G]; m.sheet(dk, mat='snow', col=SNOW, sharp=80)
        for s_ in (0, 8): m.tube([V(r[s_]) + V((0, 0, .06)) for r in G], .12, 6, 'wood', WOODL)
        for x, h in ((-2.2, 7.4), (1.6, 8.4)):
            m.log((x, 0, 1), (x, 0, h), .17, 8, col=WOODD)
            for z, w in ((h - 1.2, 1.9), (h - 3.4, 2.5)): m.log((x, -w, z), (x, w, z), .09, 7, col=WOODD); m.pillow(.2, w * 2, .14, .08, 2, 6, m=M.Translation((x, 0, z + .06)))
            cloth(m, ((x + .1, -1.7, h - 1.3), (x + .1, 1.7, h - 1.3), (x + .5, 1.9, h - 3.0), (x + .4, -.7, h - 2.6)), .0, 6, hexc('cbbd9f')); [m.tube([(x, 0, h - .3), (x - 1.7, s_ * 1.7, 2.3)], .025, 4, 'straw', CREAM) for s_ in (-1, 1)]; m.icicles((x, -1.7, h - 1.25), (x, 1.7, h - 1.25), 9, .5)
        with m.at(-4.7, 0, 1.9): m.box(2.2, 2.6, 1.5, mat='wood', col=hexc('8a5a3c'), bev=.06, cut=.7); m.pillow(2.5, 2.9, .34, .26, 4, 4, m=M.Translation((0, 0, 1.5))); m.window(.6, .6, -.4, -1.32, .5); m.window(.6, .6, .5, -1.32, .5)
        m.log((L - .2, 0, 3.0), (L + 2.6, 0, 4.1), .13, 7, col=WOODD); m.tube([(1.6, 0, 8.0), (L + 2.4, 0, 4.0)], .025, 4, 'straw', CREAM); m.icicles((L, 0, 3.0), (L + 2.2, 0, 3.8), 8, .5)
    for i in range(20): a = U(0, 360); r = U(.85, 1.1); x, y = 6.4 * r * math.cos(math.radians(a)), 3.0 * r * math.sin(math.radians(a)); m.box(U(.7, 1.6), U(.6, 1.2), .3, x, y, -.05, 'ice', mix(ICE, SNOW, U(.1, .6)), bev=.05, rz=U(0, 90), rx=U(-24, 24), ry=U(-24, 24))
    for x, y, r, h in ((-6, -2.2, 1.2, .5), (5, -2.7, 1.5, .5), (0, -3.0, 1.8, .4)): mound(m, x, y, r * 1.4, r * .7, h)
@place('pl_bridge')
def _(m):
    def arch(x0, x1, z, r, d=2.0):
        n = 15
        for i in range(n):
            a = math.pi * (i + .5) / n; cx = (x0 + x1) / 2; q = r + .45; m.box(.9, d, math.pi * q / n * 1.02, cx + q * math.cos(a), 0, z + q * math.sin(a), 'stone', mix(STONE, STONEL, U(0, .5)), bev=.06, ry=90 - math.degrees(a) - 90, base=False, var=.12)
    for x, w, h in ((-8.4, 2.6, 7.6), (-3.0, 1.8, 6.6), (3.1, 1.8, 6.6), (8.5, 2.6, 7.6)):
        n = int(h / .75)
        for i in range(n): m.box(w * (1.08 - .02 * i), 2.5 - .02 * i, h / n * .98, x, 0, i * h / n - .3, 'stone', mix(STONE, STONED, U(0, .6)), bev=.07, var=.12)
    arch(-7.2, -3.8, 4.2, 1.75); arch(3.9, 7.3, 4.2, 1.75)
    for x0, x1 in ((-9.6, -1.6), (2.2, 9.8)): m.box(x1 - x0, 2.6, .9, (x0 + x1) / 2, 0, 6.3, 'brick', STONE, bev=.06, cut=.9); [m.box(.5, .32, .7, x0 + .5 + i * 1.0, s_ * 1.2, 7.2, 'stone', STONEL, bev=.06) for i in range(int(x1 - x0)) for s_ in (-1, 1)]; m.pillow(x1 - x0 - .3, 2.0, .3, .3, 8, 3, m=M.Translation(((x0 + x1) / 2, 0, 7.2)))
    for x, y, z, r in ((-1.2, .2, 5.9, .6), (1.8, -.2, 5.8, .55), (-.4, -.5, .1, 1.0), (.9, .6, .0, .9), (.4, -1.2, .0, .6)): m.ball(r, x, y, z, 2, mat='stone', col=STONE, rough=.35, sharp=30)
    for x in (-8.4, 8.5):                               # stone giants on both ends
        with m.at(x, 0, 7.2): m.box(1.5, 1.3, 1.9, mat='stone', col=STONEL, bev=.18, taper=.2); m.box(1.9, 1.1, 1.3, 0, 0, 1.8, 'stone', STONE, bev=.3); m.ball(.66, 0, -.05, 3.6, 2, mat='stone', col=STONEL, rough=.1, sharp=40); m.snowbun(0, 0, 4.0, .56, h=.34); [m.snowbun(s_ * .72, 0, 3.0, .32, h=.22) for s_ in (-1, 1)]; m.box(.3, .3, .5, 0, -.62, 3.35, 'stone', STONEL, bev=.05)
    m.icicles((-7, -1.2, 6.3), (-2, -1.2, 6.3), 16, 1.0, .07); m.icicles((3, -1.2, 6.3), (8, -1.2, 6.3), 16, 1.0, .07); [m.tube([(-1.7, s_ * .9, 7.1), (.2, s_ * .9, 5.4), (2.3, s_ * .9, 7.0)], .05, 5, 'straw', CREAM) for s_ in (-1, 1)]; [mound(m, x, U(-1.6, -1), 2.2, 1.0, .6) for x in (-8, -3, 3.4, 8)]
@place('pl_camp')
def _(m):
    def tent(x, y, r, h, col, rz=0):
        with m.at(x, y, 0, rz):
            n = 9; top = V((0, 0, h)); P = [[tuple(V((*pol(20 + 320 * j / (n * 2), r), -.05)).lerp(top, t) * (1 + (0 if t in (0, 1) else -.08 * math.sin(math.pi * t)))) for t in (0, .25, .5, .75, .97)] for j in range(n * 2 + 1)]; m.sheet([[(q[1], -q[0], q[2]) for q in r_] for r_ in P][::-1], mat='cloth', col=col, sharp=50, vc=lambda p, nn, c: mix(c, DARK, .3 * max(0, nz(p.x * 2, p.y * 2, p.z * 2)) + (.25 if int((p.z + 9) * 1.6) % 2 else 0))); [m.log((*pol(a, r * .96), 0), (*pol(a + 180, .35), h * 1.22), .07, 6, col=WOODD) for a in (30, 105, 180, 255, 330)]; m.snowbun(r * .3, r * .3, h * .55, .7, .5, .16)
    tent(-3.6, 1.2, 1.9, 3.6, hexc('7d5a48'), 12); tent(3.6, 1.0, 2.0, 3.9, hexc('5e5a5e'), -14); tent(.2, 3.2, 2.2, 4.4, hexc('8d4a3a'))
    def mask(x, y, h, col, rz=0):
        m.log((x, y, -.2), (x, y, h * .8), .07, 7, col=WOODD)
        with m.at(x, y, h * .30, rz, k=.62), m.one(): m.ball(.46, 0, -.08, h + .1, 2, sy=.45, sz=1.2, mat='wood', col=col, sharp=60); [m.box(.16, .1, .09, s_ * .17, -.27, h + .16, 'plain', DARK, bev=.02, rz=0, ry=s_ * 18) for s_ in (-1, 1)]; m.box(.3, .1, .08, 0, -.26, h - .18, 'plain', DARK, bev=.02); [m.tube([(s_ * .3, -.05, h + .45), (s_ * .62, -.05, h + .8), (s_ * .55, -.05, h + 1.2)], [.09, .07, .02], 6, 'plain', CREAM) for s_ in (-1, 1)]; cloth(m, ((-.3, -.1, h - .4), (.3, -.1, h - .4), (.22, -.12, h - 1.2), (-.2, -.12, h - 1.05)), .0, 4, RED)
    mask(-1.75, -.2, 2.9, hexc('c9b48f'), 8); mask(1.7, .2, 3.3, hexc('b0523a'), -8); mask(-5.0, -.6, 2.6, hexc('8f8a86'), 24); mask(4.9, -.9, 2.7, hexc('c9b48f'), -20)
    for a in range(-70, 251, 14): x, y = pol(a, 6.4); m.lathe([(.14, -.3), (.13, 1.3), (0, 1.75)], 6, x, y * .8 + .6, 0, 'wood', WOODD, rx=U(4, 18) * math.sin(math.radians(a)), ry=U(4, 18) * -math.cos(math.radians(a)))
    [m.ball(.2, *pol(a, .72), .05, 1, mat='stone', col=STONED, rough=.3, sharp=30) for a in range(0, 360, 40)]; [m.log((*pol(a, .5), .05), (*pol(a + 170, .15), .45), .07, 6, col=DARK) for a in (20, 100, 190, 280)]; m.snowbun(0, 0, .1, .4, h=.16); m.crate(-4.9, -1.2, 0, .7, 20); m.barrel(-4.1, -1.6); mound(m, 3.6, -1.6, 1.4, .6, .35)
@place('pl_cave')
def _(m):
    for x, y, rx, ry, h in ((-4.0, 1.4, 2.4, 2.6, 5.6), (4.0, 1.4, 2.5, 2.6, 6.2), (-2.5, 4.4, 3.0, 2.2, 7.4), (2.4, 4.6, 3.0, 2.2, 8.0), (0, 6.0, 3.2, 2.2, 8.6)): cliff(m, x, y, rx, ry, h, col=mix(ROCKD, hexc('4a5a78'), .5))
    m.ball(1, 0, 3.4, 5.2, 3, sx=3.9, sy=2.4, sz=1.7, mat='stone', col=mix(ROCKD, hexc('4a5a78'), .5), rough=.28, sharp=30); m.ball(1, 0, 3.4, 6.1, 3, sx=3.6, sy=2.2, sz=1.2, mat='snow', col=SNOW, rough=.2, flat=0, sharp=80); m.sheet([[(3.7 * math.cos(math.pi * i / 12), 1.7 + 3.0 * math.sin(math.pi * i / 12), z) for z in (-.2, 1.6, 3.4, 5.4)] for i in range(13)][::-1], mat='stone', col=hexc('2c4a63'), sharp=70)
    L = [(-1.7, 1.6, 0, .42, 3.0, 6, -14), (-.9, 2.2, 0, .5, 4.0, 4, -5), (.2, 2.6, 0, .6, 4.6, 0, 3), (1.2, 2.0, 0, .46, 3.4, 4, 10), (2.0, 1.4, 0, .36, 2.4, 8, 18), (-2.3, .7, 0, .3, 1.7, 10, -24), (2.5, .5, 0, .3, 1.5, 12, 26), (-.3, 1.3, 0, .26, 1.8, 14, -8), (.8, 1.0, 0, .22, 1.3, 18, 12), (-1.2, .5, 0, .2, 1.0, 20, -16)]; shards(m, L); shards(m, [(x * .8, 2.6, 5.0 - abs(x) * .3, .22, h, 180 + rx, 0) for x, h, rx in ((-2.4, 1.3, 4), (-1.3, 1.9, -4), (-.2, 1.5, 6), (1.0, 2.1, 0), (2.2, 1.4, -6))], hexc('a9c8ff'))
    m.icicles((-2.6, .9, 5.0), (2.6, .9, 5.0), 18, 1.3, .09); mound(m, -3.2, -1.2, 2.0, .8, .5); mound(m, 3.3, -1.4, 2.2, .8, .5); m.lantern(-3.0, -.7, .5, 1.3, hang=False); m.crate(2.7, -.9, 0, .7, 24); m.mark('glow', 0, 1.8, 2.0)
@place('pl_dome')
def _(m):
    c = cliff(m, 0, 1.2, 5.0, 3.9, 3.4, 11, steps=3); z = 3.3
    with m.at(0, 1.0, z):
        m.lathe([(2.7, -.4), (2.7, .3), (2.55, .34), (2.5, 2.5), (2.7, 2.56), (2.7, 2.8), (2.5, 2.84)], 24, mat='brick', col=STONE, sharp=30); [m.box(.3, .3, 2.2, *pol(a, 2.55), .3, 'stone', STONEL, bev=.05, rz=a) for a in range(15, 360, 30)]
        G = [[(2.55 * math.cos(math.radians(b)) * math.cos(math.radians(a)), 2.55 * math.cos(math.radians(b)) * math.sin(math.radians(a)), 2.8 + 2.45 * math.sin(math.radians(b))) for b in (0, 12, 26, 40, 54, 68, 80, 90)] for a in range(-52, 233, 12)]; m.sheet(G, mat='gold', col=hexc('c98f45'), sharp=55, uvs=.4); [m.tube([(2.6 * math.cos(math.radians(b)) * math.cos(math.radians(a)), 2.6 * math.cos(math.radians(b)) * math.sin(math.radians(a)), 2.8 + 2.5 * math.sin(math.radians(b))) for b in range(0, 91, 10)], .07, 6, 'gold', BRASS) for a in (-52, -4, 44, 92, 140, 188, 232)]
        m.lathe([(2.35, 2.75), (0, 2.76)], 20, mat='plain', col=DARK, cap=False); m.lathe([(.55, 0), (.55, 2.0), (.42, 2.05), (.42, 3.4), (.5, 3.45), (.5, 3.8), (.4, 3.8), (.38, 3.5)], 14, 0, 0, 3.4, 'gold', BRASS, rx=48); m.lathe([(.38, 0), (0, .001)], 12, 0, -2.75, 5.86, 'window', hexc('9fdcff'), rx=48, cap=False, extra=1); m.box(.5, .5, 1.2, 0, 0, 2.6, 'metal', IRON, bev=.05)
        G2 = [[tuple(V(p) * 1.015 + V((0, 0, .02 + .16 * min(1, k / 3)))) for k, p in enumerate(r[4:])] for r in G]; m.sheet(G2, sharp=85); m.door(.9, 1.6, 0, -2.72, 0, col=TEAL); m.window(.6, .8, 1.75, -1.95, .9, 40); m.window(.6, .8, -1.75, -1.95, .9, -40); m.lantern(.95, -2.8, 1.4, 1.2)
    for i in range(9): m.box(1.3, .5, .4, -.2 + .35 * math.sin(i * .5), -3.0 - i * .30 + .6, z - .4 - i * .38, 'stone', STONEL, bev=.05); 
    m.pillow(2.2, .7, .2, .2, 4, 2, m=M.Translation((-2.7, -1.2, z + .1))); flag(m, 2.9, .2, z, 3.6, 1.0, .6, BLUE); mound(m, -3.2, -3.0, 2.2, 1.0, .6); mound(m, 3.3, -2.8, 2.2, 1.0, .6)
@place('pl_quarry')
def _(m):
    for x, y, rx, ry, h in ((-4.6, 2.6, 2.6, 2.4, 5.0), (4.6, 2.4, 2.6, 2.4, 5.6), (0, 5.0, 5.2, 2.2, 6.6), (-6.0, -.6, 1.7, 1.6, 2.4), (6.2, -.8, 1.6, 1.6, 2.2)): cliff(m, x, y, rx, ry, h, col=hexc('6b5a55'), steps=3)
    S = hexc('ff8a24'); shards(m, [(-2.9, 2.4, 0, .4, 2.6, 6, -12), (-2.1, 3.0, 0, .5, 3.4, 4, -3), (-1.2, 2.8, 0, .34, 2.2, 6, 10), (2.6, 2.6, 0, .46, 3.0, 4, 8), (3.3, 2.0, 0, .3, 1.8, 10, 20), (1.7, 3.0, 0, .36, 2.4, 6, -8), (-4.4, .2, 0, .24, 1.2, 14, -10), (4.7, .0, 0, .26, 1.3, 14, 14), (.2, 3.2, .9, .3, 1.8, 4, 4), (-3.4, 1.0, 3.2, .24, 1.3, 40, 0), (3.6, .9, 3.0, .26, 1.4, 40, 10)], S)
    rails(m, -4.6, 2.4, 0, .5); cart(m, 0, -1.2, .08, 90, None); [m.lathe([(.1, -.05), (.16, .1), (.13, .3), (0, .42)], 6, x, y, .8, 'ice', S, sharp=14, extra=1, rx=U(-30, 30), ry=U(-30, 30)) for x, y in ((-.14, -1.5), (.14, -1.3), (-.1, -1.05), (.12, -.85), (0, -1.2))]
    with m.at(-2.6, -.6, 0): m.log((-.7, 0, -.1), (0, 0, 4.2), .13, 7, col=WOODD); m.log((.7, 0, -.1), (0, 0, 4.2), .13, 7, col=WOODD); m.log((0, 1.2, -.1), (0, 0, 4.2), .13, 7, col=WOODD); m.log((-.6, .2, 4.0), (2.3, -.7, 4.8), .11, 7, col=WOODD); m.tube([(2.2, -.66, 4.75), (2.2, -.66, 2.4)], .025, 4, 'straw', CREAM); m.lathe([(.24, 0), (.32, .44), (.29, .44)], 10, 2.2, -.66, 2.0, 'wood', WOOD); m.snowbun(0, 0, 4.2, .24, h=.16)
    m.crate(2.4, -1.5, 0, .8, 12); m.crate(3.2, -1.2, 0, .6, -20); m.lantern(2.4, -1.5, .84, 1.3, hang=False); heap(m, -4.0, -1.8, .8, 18, 'ore'); m.mark('glow', 0, 1.8, 1.4); mound(m, 3.6, -3.0, 2.0, .7, .4); mound(m, -3.4, -3.2, 2.0, .7, .4)
@place('pl_city')
def _(m):
    def house(x, y, w, d, h, col, rf, rz=0, lit=0):
        with m.at(x, y, 0, rz):
            m.box(w, d, h, mat='brick', col=col, bev=.05, cut=1.0); m.box(w * 1.08, d * 1.08, .22, 0, 0, h - .1, 'stone', STONEL, bev=.05)
            for s_ in range(int(h / 1.15) - 0):
                for k in range(max(2, int(w / .75))):
                    X = -w / 2 + w * (k + .5) / max(2, int(w / .75)); windowhole(m, .34, .56, X, -d / 2 - .02, .5 + s_ * 1.1, col=hexc('2b3a55')); m.snowbun(X, -d / 2 - .08, .46 + s_ * 1.1, .22, .08, .06, 6)
            if rf == 0: m.lathe([(w * .78, 0), (w * .7, .1), (.06, h * .32), (0, h * .33)], 4, 0, 0, h + .1, 'metal', hexc('4d6f78'), rz=45, sharp=20); m.lathe([(w * .56, h * .07), (.08, h * .3), (0, h * .33)], 4, 0, 0, h + .16, 'snow', SNOW, rz=45, sharp=60)
            else: m.pillow(w, d, .34, .26, 4, 4, m=M.Translation((0, 0, h + .1)))
            m.icicles((-w / 2, -d / 2 - .06, h - .05), (w / 2, -d / 2 - .06, h - .05), 8, .8, .05)
    house(-5.2, 2.6, 2.6, 2.4, 6.4, hexc('7f7a88'), 0, 6); house(-2.6, 4.4, 2.4, 2.4, 9.0, hexc('8d8390'), 0); house(.6, 5.2, 2.6, 2.2, 7.2, hexc('6f7c92'), 1); house(3.4, 4.2, 2.4, 2.4, 10.2, hexc('857a80'), 0, -4); house(6.0, 2.4, 2.6, 2.4, 6.0, hexc('75819a'), 1, -8); house(-7.2, .2, 2.0, 2.2, 4.2, hexc('6f7c92'), 1, 12); house(8.0, -.2, 2.0, 2.2, 4.6, hexc('8d8390'), 0, -12)
    with m.at(.2, .2, 0, k=.62):                        # a cold Furnace like ours
        stones_ring(m, 3.4, .5, 22, 0, 1.0, STONE); stones_ring(m, 2.8, .5, 18, .5, .9, STONEL, off=9); m.lathe([(2.0, 1), (2.1, 1.3), (1.9, 3.0), (2.1, 3.2), (2.1, 3.5)], 20, mat='metal', col=IRON); [m.tube([(1.9 * math.cos(a), 1.9 * math.sin(a), 3.5), (2.3 * math.cos(a), 2.3 * math.sin(a), 5.0), (1.5 * math.cos(a), 1.5 * math.sin(a), 6.8)], .1, 6, 'metal', IRON) for a in [math.tau * i / 10 for i in range(10)]]; m.lathe([(1.7, 0), (1.5, .3), (.6, 1.3), (.6, 3.2), (.8, 3.3), (.7, 3.3)], 16, 0, 0, 6.8, 'metal', IRON); m.lathe([(1.55, .3), (.7, 1.32), (.6, 1.4)], 16, 0, 0, 6.86, 'snow', SNOW, cap=False); m.ball(1.5, 0, 0, 3.5, 2, sz=.5, mat='snow', col=SNOW, flat=0, sharp=80, extra=0)
    with m.at(4.4, -1.4, 0, 14): m.box(3.2, 1.2, 1.3, 0, 0, .3, 'metal', hexc('8a4438'), bev=.1); m.box(3.3, 1.3, .14, 0, 0, 1.6, 'metal', IRON, bev=.05); m.pillow(3.3, 1.3, .32, .24, 5, 3, m=M.Translation((0, 0, 1.72))); [windowhole(m, .42, .5, -1.2 + i * .6, -.61, .9, col=hexc('2b3a55')) for i in range(5)]; mound(m, -1.2, -.8, 1.1, .5, .5)
    for x, y in ((-3.0, -1.6), (2.2, -2.4)): m.lathe([(.16, 0), (.08, .2), (.07, 2.4)], 7, x, y, 0, 'metal', IRON); m.lathe([(.18, 0), (.2, .3), (.05, .46)], 7, x, y, 2.4, 'metal', hexc('52607a')); m.snowbun(x, y, 2.84, .2, h=.12)
    [mound(m, *q) for q in ((-5.2, -1.4, 2.4, .9, .7), (.2, -2.6, 3.0, .7, .4), (6.6, -2.4, 2.2, .8, .6), (-1.6, 2.0, 1.4, .8, .7))]
@place('pl_tower')
def _(m):
    cliff(m, 0, 1.0, 4.2, 3.4, 4.6, 11, steps=4); z = 4.5
    with m.at(0, .8, z):
        m.lathe([(2.0, -.5), (1.95, .4), (1.8, .46), (1.5, 5.2), (1.75, 5.3), (1.95, 5.6), (1.95, 5.9), (1.8, 5.95)], 20, mat='brick', col=hexc('9a93a0'), sharp=30); [m.box(.34, .4, .42, *pol(a, 1.82), 5.9, 'stone', STONEL, bev=.05, rz=a) for a in range(0, 360, 36)]
        [m.box(.24, .24, 2.3, *pol(a, 1.15), 5.9, 'gold', BRASS, bev=.04, rz=a) for a in range(22, 360, 45)]; m.lathe([(1.75, 0), (1.6, .12), (.9, .9), (.14, 1.7), (.1, 2.5), (0, 2.6)], 16, 0, 0, 8.1, 'metal', hexc('4d7a78')); m.lathe([(1.5, .28), (.8, 1.05), (.1, 1.75)], 16, 0, 0, 8.12, 'snow', SNOW, cap=False); m.lathe([(0, 0), (.55, .3), (.7, .8), (.55, 1.3), (0, 1.6)], 10, 0, 0, 6.3, 'ice', hexc('bff3ff'), sharp=20, extra=1); m.mark('glow', 0, 0, 7.1)
        m.door(.95, 1.7, 0, -1.98, -.1, col=hexc('7a4566')); m.window(.55, .8, .3, -1.72, 2.5); m.window(.5, .7, -.4, -1.62, 4.0); m.icicles((-1.6, -.9, 5.3), (1.6, -.9, 5.3), 10, .8, .05); m.lantern(.9, -2.0, 1.5, 1.2)
    for i in range(12): m.box(1.2, .46, .4, .5 * math.sin(i * .45), -2.1 - i * .27 + .3, z - .45 - i * .39, 'stone', STONEL, bev=.05)
    mound(m, -3.0, -2.8, 2.0, 1.0, .6); mound(m, 3.0, -2.6, 2.0, 1.0, .6); m.fence((1.6, -2.3, z - .3), (3.4, -.6, z - .4))

# ---------- props for the pictures of what happens in the settlement ----------
@place('pr_chest')
def _(m):
    with m.at(0, 0, 0, 14, -8): m.box(1.1, .72, .52, mat='wood', col=hexc('8a5a34'), bev=.04); [m.box(.1, .76, .56, s_ * .4, 0, -.01, 'metal', IRON, bev=.015) for s_ in (-1, 1)]; m.box(1.14, .1, .1, 0, -.35, .46, 'gold', BRASS, bev=.02)
    with m.at(0, .3, .5, 14, -56): m.lathe([(.36, -.55), (.36, .55)], 14, 0, .02, .06, 'wood', hexc('9a6a3c'), ry=90, arc=180); [m.lathe([(.375, -.05), (.375, .05)], 14, s_ * .4, .02, .06, 'metal', IRON, ry=90, arc=180, cap=False) for s_ in (-1, 1)]
    for i in range(6): m.lathe([(.11, 0), (.11, .2)], 10, U(-.36, .36), U(-.16, .16), .44, 'gold', mix(BRASS, STEEL, U(0, 1)))
    m.log((-.3, .1, .5), (.35, -.05, .72), .06, 6); m.log((-.2, -.1, .5), (.3, .14, .66), .06, 6); [m.snowbun(x, y, 0, r, r * .8, .2) for x, y, r in ((-.9, .2, .5), (.9, .3, .5), (.2, .8, .6), (-.7, -.5, .3), (.8, -.45, .34))]
@place('pr_violin')
def _(m):
    m.scale = 4096
    with m.at(0, 0, 0, 0, 0, 0, .9): m.box(.24, .07, .2, 0, 0, 0, col=hexc('a8522a'), bev=.05); m.box(.19, .07, .2, 0, 0, .2, col=hexc('a8522a'), bev=.05); m.box(.12, .072, .1, 0, 0, .15, col=hexc('a8522a'), bev=.02); m.box(.035, .03, .34, 0, -.04, .3, 'plain', DARK, bev=.005); m.ball(.03, 0, -.04, .66, 1, mat='wood', col=WOODD); [m.tube([(x, -.055, .1), (x, -.055, .62)], .004, 4, 'metal', CREAM) for x in (-.012, 0, .012)]
@place('pr_bow')
def _(m): m.scale = 4096; m.log((0, 0, 0), (0, 0, .62), .012, 5, col=WOODD); m.tube([(.03, 0, .02), (.03, 0, .6)], .006, 4, 'plain', CREAM)
@place('pr_cradle')
def _(m):
    for s_ in (-1, 1): m.tube([(s_ * .55, -.4, .16), (s_ * .55, -.2, .04), (s_ * .55, 0, 0), (s_ * .55, .2, .04), (s_ * .55, .4, .16)], .05, 6, 'wood', WOODD); m.box(.08, .66, .62 if s_ < 0 else .42, s_ * .56, 0, .14, col=WOODL, bev=.05)
    for s_ in (-1, 1): m.box(1.1, .07, .34, 0, s_ * .32, .14, col=WOOD, bev=.03, rx=-s_ * 10, axis=0)
    m.box(1.0, .56, .1, 0, 0, .14, col=WOODD, bev=.01); m.pillow(1.0, .54, .2, .14, 4, 3, m=M.Translation((.1, 0, .28)), mat='cloth', col=hexc('d6553f')); m.ball(.17, -.32, -.02, .5, 2, mat='plain', col=hexc('f3c7a4'), sharp=80); m.ball(.2, -.36, 0, .5, 2, mat='cloth', col=hexc('f4e6c8'), sharp=80, sx=.9); [m.ball(.018, -.25 + .0 * s_, -.17 + .02 * abs(s_), .53, 1, mat='plain', col=DARK) for s_ in (0,)]
@place('pr_plans')
def _(m):
    m.box(2.0, 1.1, .1, 0, 0, .86, col=WOODL, bev=.03, axis=0, cut=.5); [m.box(.12, .12, .86, a * .85, b * .42, 0, col=WOODD, bev=.02) for a in (-1, 1) for b in (-1, 1)]
    with m.at(0, -.04, .965, 6): m.box(1.15, .74, .015, 0, 0, 0, 'plain', hexc('2f5f92'), bev=0); [m.lathe([(r, 0), (r - .02, .003)], 24, x, y, .017, 'plain', CREAM, cap=False) for x, y, r in ((-.25, .05, .2), (-.25, .05, .1), (.2, -.08, .14), (.36, .16, .1))]; [m.box(w, .014, .004, x, y, .016, 'plain', CREAM, bev=0, rz=r) for w, x, y, r in ((.5, .1, .25, 0), (.3, .3, -.27, 0), (.4, -.2, -.25, 0), (.3, .02, .0, 38))]
    gear(m, .15, .74, -.12, 1.12, .07); gear(m, .10, .90, .12, 1.07, .07, 9); m.lathe([(.07, 0), (.08, .02), (.05, .06), (.05, .2), (.07, .22)], 9, -.78, .25, .96, 'gold', BRASS); m.lathe([(.03, 0), (.03, .16), (0, .24)], 7, -.78, .25, 1.2, 'fire', GLOW, extra=1); m.lathe([(.05, -.35), (.05, .35)], 8, .0, .38, 1.02, 'plain', CREAM, ry=90); m.mark('lamp', -.78, .25, 1.35)
@place('pr_hatch')
def _(m):
    stones_ring(m, .82, .3, 12, 0, .2, STONEL); m.lathe([(.7, 0), (0, .001)], 16, 0, 0, .13, 'window', GLOW, cap=False, extra=1); [m.box(.05, 1.3, .05, s_ * .2, .1, .14, 'metal', IRON, bev=.01) for s_ in (-1, 1)]; [m.box(.42, .06, .05, 0, -.45 + i * .3, .15, 'metal', IRON, bev=.01) for i in range(4)]
    with m.at(0, .78, .22, 0, -62): m.lathe([(.78, 0), (.8, .05), (.78, .12), (0, .13)], 18, 0, -.8, 0, 'wood', WOOD); [m.box(1.4, .12, .05, 0, -.8 + q, .12, 'metal', IRON, bev=.01) for q in (-.35, .35)]; m.lathe([(.1, 0), (.12, .03), (.1, .05)], 10, 0, -1.3, .13, 'gold', BRASS)
    m.mark('glow', 0, 0, .4)
@place('pr_letter')
def _(m): m.scale = 4096; m.lathe([(.045, -.13), (.05, -.12), (.05, .12), (.045, .13)], 9, 0, 0, .05, 'plain', hexc('f3e6c6'), ry=90); m.lathe([(.054, -.02), (.054, .02)], 9, 0, 0, .05, 'plain', RED, ry=90, cap=False)
@place('pr_hole', ground=False)
def pr_hole(m):
    """broken ice: dark water, a crooked rim of thick ice and floes that drift in it"""
    n = 15; D = random.Random(5); R = [(math.tau * i / n + D.uniform(-.1, .1), D.uniform(1.25, 1.85) * (1.25 if i % 7 < 2 else 1)) for i in range(n)]; P = [(r * math.cos(a) * 1.25, r * math.sin(a)) for a, r in R]
    v = [(0, 0, -.16)] + [(x, y, -.16) for x, y in P]; f = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]; m.put(v, f, [[(v[q][0] * .3, v[q][1] * .3) for q in t] for t in f], 'plain', hexc('0d3348'), sharp=80)
    v = [(x, y, -.2) for x, y in P] + [(x * 1.02, y * 1.02, .03) for x, y in P] + [(x * 1.09, y * 1.09, .035) for x, y in P] + [(x * 1.24, y * 1.24, -.22) for x, y in P]; f = []
    for k in range(3): f += [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i)[::-1] for i in range(n)]
    m.put(v, f, [[(v[q][0] * .6, v[q][1] * .6 + v[q][2]) for q in t] for t in f], 'ice', hexc('bfe6f7'), sharp=30)
    def floe(x, y, r, rz, tilt, k):
        a = [(math.tau * i / k + D.uniform(-.25, .25), r * D.uniform(.75, 1.15)) for i in range(k)]; q = [(c * math.cos(t), c * math.sin(t)) for t, c in a]; w = [(u, z, .09) for u, z in q] + [(u * .96, z * .96, -.10) for u, z in q]; g = [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, k + i, k + (i + 1) % k, (i + 1) % k) for i in range(k)]
        m.put(w, g, [[(w[e][0] * .6, w[e][1] * .6 + w[e][2]) for e in t] for t in g], 'ice', hexc('d9f1fb'), sharp=20, m=M.Translation((x, y, -.10)) @ Euler((math.radians(tilt), math.radians(tilt * .6), math.radians(rz))).to_matrix().to_4x4())
    floe(-.75, .25, .48, 20, 6, 6); floe(.55, -.45, .40, 70, -9, 5); floe(.95, .55, .30, 10, 14, 5); floe(-.15, -.85, .26, 40, -16, 5); floe(1.95, -1.0, .42, 0, 24, 5); floe(-2.1, .75, .36, 60, -26, 5)

@place('pr_cracks', ground=False)
def _(m):
    def go(p, a, n, w):
        L = [p]
        for i in range(n): a += U(-.6, .6); p = p + V((math.cos(a), math.sin(a), 0)) * U(.5, 1.1); L.append(p); (i % 3 == 1 and w > .05) and go(p, a + (1 if rnd.random() < .5 else -1) * U(.6, 1.2), max(2, n // 2), w * .6)
        P = []
        for i, q in enumerate(L): d = (L[min(i + 1, len(L) - 1)] - L[max(0, i - 1)]).normalized(); s = V((-d.y, d.x, 0)) * w * (1 - i / len(L)) * U(.7, 1.3); P.append([tuple(q + s + V((0, 0, .03))), tuple(q - s + V((0, 0, .03)))])
        m.sheet(P, mat='plain', col=hexc('0c2436')); m.sheet([[(b[0], b[1], .02), (b[0] * 1.012 + .03, b[1] * 1.012 + .03, .02)] for a_, b in P], mat='ice', col=hexc('dff6ff'))
    for k in range(6): go(V((0, 0, 0)), math.tau * k / 6 + U(-.3, .3), 7, .11)
