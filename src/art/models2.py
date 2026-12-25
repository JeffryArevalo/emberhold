# Buildings, part two. Every house looks to -y and stays inside about 6 x 5 meters.
from kit import *
from parts import *
from models import ALL, model, saw

# ============ SAWMILL ============
@model('sawmill2')
def _(m):
    L, D, h = 5.4, 3.6, 2.4
    with m.at(-1.35, .1, 0): plank_walls(m, 2.7, D, h, hexc('a87443'))
    with m.at(0, .1, 0): gable_roof(m, L, D / 2, 1.55, h, hexc('9c5a34'), over=.45, rows=5)
    for x in (0.05, L / 2 - .05):
        for y in (-D / 2 + .1, D / 2): m.log((x, y, -.1), (x, y, h + .06), .14, 8, col=WOODD)
    for x in (L / 2 - .05,): m.beam((x, -D / 2 + .1, h - .1), (x, D / 2, h - .1), .16); m.beam((x, .1, h - .1), (x, .1, h + 1.45), .16)
    for i in range(7): m.box(.32, .07, 1.0, .35 + i * .37, D / 2 + .06, 0, col=mix(WOOD, WOODD, rnd.random() * .5), bev=.015)
    m.box(3.0, .9, .1, 1.7, -.3, .72, col=WOODL, bev=.02, axis=0); [m.box(.13, .13, .72, x, y, 0, col=WOODD, bev=.02) for x in (.5, 2.9) for y in (-.62, .02)]; saw(m, .74, 1.3, -.3, .84, rx=90); m.log((1.55, -.3, 1.05), (3.6, -.3, 1.05), .24, 9)
    m.door(.8, 1.5, -.75, -D / 2 + .02, 0); m.window(.7, .66, -1.9, -D / 2 + .04, .8); m.window(.66, .62, -2.76, .1, .85, -90); m.window(.7, .66, -1.4, D / 2 + .16, .8, 180)
    with m.at(-1.35, -D / 2 - .3, h + .35), m.one(): saw(m, .52, 0, 0, 0, rx=90, teeth=14); m.ball(.09, 0, -.05, 0, 1, mat='gold', col=BRASS)
    with m.at(3.15, 1.1, 0), m.one(): m.lathe([(.42, 0), (.42, .1), (.38, .14), (.38, 1.3), (.28, 1.5), (.1, 1.56)], 14, mat='metal', col=mix(IRON, COPPER, .4)); m.lathe([(.13, 0), (.13, 2.4), (.2, 2.55), (.17, 2.55)], 10, 0, 0, 1.4, col=IRON); [m.lathe([(.39, q), (.42, q + .02), (.42, q + .08), (.39, q + .1)], 14, mat='gold', col=BRASS, cap=False) for q in (.35, .95)]; m.mark('smoke', 0, 0, 4.1, .4)
    gear(m, .42, 2.62, 1.1, .75, rz=90, mat='metal', col=IRONL)
    with m.at(-2.1, -D / 2 - .85): 
        with m.one(): [m.box(1.7, .3, .07, (i % 2) * .05, -.34 + .34 * j, .08 * i + .1, col=WOODL, bev=.012, var=.12, axis=0) for i in range(6) for j in range(3)]; [m.box(.12, 1.1, .1, x, 0, 0, col=WOODD, bev=.01) for x in (-.6, .6)]
        m.pillow(1.5, 1., .16, .14, 3, 2, m=M.Translation((0, 0, .58)))
    m.woodpile(2.3, -D / 2 - .7, 0, 2.3, 5, .19, rows=3); m.lantern(.05, -D / 2 - .08, 1.65); m.mark('work', 1.2, -1.6, 0); m.mark('work', .2, -2.6, 0); m.mark('dust', 1.3, -.3, 1.0); m.ball(.6, 1.3, .3, 0, 2, sz=.35, mat='straw', col=hexc('d9b36c'), rough=.2, flat=0)

@model('sawmill3')
def _(m):
    L, D, h = 5.6, 3.9, 2.7; 
    with m.at(-1.3, .2, 0): stone_walls(m, 3.0, D, 1.2, 0, STONE); 
    with m.at(-1.3, .2, 1.2): plank_walls(m, 3.0, D, h - 1.2, hexc('b07b46'))
    with m.at(0, .2, 0): gable_roof(m, L, D / 2, 1.85, h, hexc('9c5a34'), over=.5, rows=6, snow=.32)
    with m.at(-1.3, -.95, h + .15, rz=90): gable_roof(m, 2.6, 1.05, 1.15, .3, hexc('9c5a34'), over=.25, rows=4, snow=.24, ends=True); m.box(2.2, 1.9, .5, 0, 0, -.1, col=WOOD, bev=.02)
    with m.at(-1.3, -2.32, h + .72), m.one(): saw(m, .66, 0, 0, 0, rx=90, teeth=16); m.ball(.11, 0, -.06, 0, 1, mat='gold', col=BRASS)
    for x in (.3, L / 2 - .05):
        for y in (-D / 2 + .3, D / 2 + .1): m.box(.36, .36, .7, x, y, 0, 'stone', STONEL, bev=.05); m.log((x, y, .6), (x, y, h + .06), .15, 8, col=WOODD)
    m.beam((L / 2 - .05, -D / 2 + .3, h - .1), (L / 2 - .05, D / 2 + .1, h - .1), .17); m.beam((L / 2 - .05, .2, h - .1), (L / 2 - .05, .2, h + 1.7), .17)
    for i in range(6): m.box(.36, .07, 1.2, .55 + i * .4, D / 2 + .16, 0, col=mix(WOOD, WOODD, rnd.random() * .5), bev=.015)
    m.box(3.1, 1.0, .12, 1.75, -.35, .74, 'metal', IRONL, bev=.02, axis=0); [m.box(.16, .16, .74, x, y, 0, 'metal', IRON, bev=.02) for x in (.5, 3.0) for y in (-.72, .02)]; saw(m, .86, 1.3, -.35, .86, rx=90, teeth=20); m.log((1.6, -.35, 1.12), (3.8, -.35, 1.12), .27, 9)
    m.door(.9, 1.6, -.55, -D / 2 + .16, 0, col=GREEN); m.window(.8, .74, -1.85, -D / 2 + .14, 1.0); m.window(.7, .7, -2.83, .1, 1.0, -90); m.window(.74, .7, -1.3, D / 2 + .26, 1.0, 180)
    with m.at(3.3, 1.5, 0), m.one(): m.box(.9, .9, 2.0, mat='brick', col=hexc('9a5a44'), bev=.05); m.lathe([(.3, 0), (.24, 2.6), (.34, 2.76), (.3, 2.8), (.22, 2.8)], 12, 0, 0, 2.0, 'brick', hexc('a8674a'), cap=False); m.lathe([(.27, 0), (.3, .02), (.3, .1), (.27, .12)], 12, 0, 0, 3.6, 'gold', BRASS, cap=False); m.mark('smoke', 0, 0, 5.0, .6)
    gear(m, .5, 2.72, 1.5, 1.1, rz=90); gear(m, .3, 2.72, .85, .75, rz=90, teeth=9, mat='metal', col=IRONL)
    with m.at(-3.1, -1.6, 0), m.one(): m.log((0, 0, -.1), (0, 0, 3.0), .13, 8, col=WOODD); m.beam((0, .5, 2.85), (0, -1.9, 3.15), .14); m.beam((0, 0, 2.0), (0, -1.2, 2.98), .09); m.tube([(0, -1.75, 3.08), (0, -1.75, 1.35)], .018, 4, 'straw', CREAM); m.log((-.9, -1.75, 1.2), (.9, -1.75, 1.2), .2, 8); m.tube([(-.3, -1.75, 1.42), (0, -1.75, 1.8), (.3, -1.75, 1.42)], .018, 4, 'straw', CREAM)
    m.woodpile(2.4, -D / 2 - .72, 0, 2.4, 6, .19, rows=4); m.woodpile(-1.3, -D / 2 - .85, 0, 1.6, 5, .12, rows=3); m.lantern(.3, -D / 2 + .1, 1.75); m.mark('work', 1.1, -1.75, 0); m.mark('work', .3, -2.7, 0); m.mark('dust', 1.3, -.35, 1.05)

# ============ HUNTER ============
def hide_frame(m, x, y, rz=0, col=hexc('b58a5e')):
    with m.at(x, y, 0, rz), m.one():
        for s_ in (-1, 1): m.log((s_ * .55, 0, -.1), (s_ * .5, 0, 1.75), .05, 6, col=WOODD)
        for z in (.3, 1.6): m.beam((-.7, 0, z), (.7, 0, z), .07)
        P = [[(-.42 + .84 * i / 4 + .07 * nz(i, j * 2), -.02, .42 + 1.04 * j / 4 + .06 * nz(j, i * 3)) for j in range(5)] for i in range(5)]; m.sheet(P, mat='fur', col=col, sharp=80); m.sheet([r[::-1] for r in P], mat='fur', col=mix(col, (0, 0, 0), .2), sharp=80)
def fish_rack(m, x, y, rz=0, n=5, fish=True):
    with m.at(x, y, 0, rz), m.one():
        for s_ in (-1, 1): m.log((s_ * .8, -.3, 0), (s_ * .75, .04, 1.65), .045, 6, col=WOODD); m.log((s_ * .8, .3, 0), (s_ * .75, -.04, 1.65), .045, 6, col=WOODD)
        m.log((-.95, 0, 1.58), (.95, 0, 1.58), .045, 6, col=WOOD)
        for i in range(n):
            q = -.62 + 1.24 * i / (n - 1)
            if fish: m.ball(.1, q, 0, 1.24, 1, sx=.42, sy=.8, sz=2.4, mat='metal', col=mix(hexc('8fa6b8'), hexc('c98b6b'), rnd.random()), sharp=80); m.lathe([(.0, 0), (.09, -.12)], 4, q, 0, 1.0, 'metal', hexc('7b93a6'), cap=False)
            else: m.box(.16, .07, .5, q, 0, 1.0, 'plain', mix(hexc('9b4a38'), hexc('c27a5a'), rnd.random()), bev=.03, taper=.3)
@model('hunter1')
def _(m):
    W, L = 2.3, 3.9                                                   # open lean-to of poles, bark and hides
    for i in range(6): x = -L / 2 + L * i / 5; m.log((x, 1.75, -.1), (x, -1.0, 2.75), .075, 6, col=WOODD)
    for x in (-L / 2, L / 2): m.log((x, -1.0, -.1), (x, -.95, 2.8), .1, 7, col=WOODD); m.beam((x, -.95, 1.2), (x, .5, 1.25), .09)
    m.log((-L / 2 - .4, -.97, 2.72), (L / 2 + .4, -.97, 2.72), .1, 7, col=WOOD); sl = math.hypot(2.75, 2.7); an = math.degrees(math.atan2(2.7, 2.75))
    for r_ in range(4):
        for i in range(4): t = (r_ + .5) / 4; m.box(L / 4 + .1, sl / 4 * 1.25, .06, -L / 2 + L * (i + .5) / 4 + (.1 if r_ % 2 else -.1), 1.82 - 2.75 * t, .1 + 2.72 * t, 'fur', mix(hexc('8a6a48'), hexc('b89468'), rnd.random()), bev=.03, rx=-an + 3, base=False, warp=.05, axis=1)
    m.pillow(L * .95, sl * .62, .22, .22, 6, 4, m=M.Translation((0, .75, 1.32)) @ Euler((math.radians(-an), 0, 0)).to_matrix().to_4x4())
    m.box(2.4, .8, .22, -.4, .5, 0, 'fur', hexc('8c7356'), bev=.08); m.box(1.2, .5, .5, 1.1, .25, 0, col=WOOD, bev=.03); antlers(m, 0, -1.06, 2.75, .9)
    hide_frame(m, 2.35, -1.5, -25); fish_rack(m, -2.1, -1.75, 15, 5, False)
    with m.at(-.1, -1.95), m.one(): [m.ball(.13, *pol(a, .42), .05, 1, mat='stone', col=STONED, rough=.3, sharp=30) for a, i in ring(8)]; m.lathe([(.32, 0), (.2, .12), (0, .2)], 8, mat='fire', col=GLOW, wob=.3, extra=.9); m.mark('fire', 0, 0, .15, .3)
    m.mark('work', .7, -2.2, 0); m.mark('work', -1.0, -2.7, 0); m.lantern(L / 2, -1.45, 1.55); m.mark('door', 0, -2.3, 0)
@model('hunter2')
def _(m):
    L, D, h, rh = 4.7, 3.4, 2.05, 1.8; m.box(L + .4, D + .4, .22, mat='stone', col=STONED, bev=.07, z=-.05)
    with m.at(0, .15, .14):
        log_walls(m, L, D, h, .165, col=hexc('8a5b38'), gable=rh * .9); gable_roof(m, L, D / 2, rh, h + .02, ROOFG); m.door(.86, 1.5, -.7, -D / 2 - .14, 0, col=GREEN); m.window(.8, .66, 1.05, -D / 2 - .17, .72); m.window(.62, .6, L / 2 + .17, 0, .78, 90); m.window(.62, .6, -L / 2 - .17, 0, .78, -90); m.window(.7, .62, 0, D / 2 + .17, .74, 180)
        chimney(m, -1.5, .7, h + .3, 1.8, .6); antlers(m, -.7, -D / 2 - .42, 1.9, 1.0); m.lantern(.05, -D / 2 - .5, 1.4)
    porch(m, 2.2, 1.0, 1.95, -D / 2 + .1, hexc('51705a'), x=-.7); hide_frame(m, 2.2, -D / 2 - .85, -18); fish_rack(m, 3.0, .6, 80, 5, False); m.barrel(1.2, -D / 2 - .4); 
    with m.at(-2.3, -D / 2 - .95, 0, rz=20), m.one(): m.lathe([(.5, -.12), (.52, 0), (.5, .12)], 16, 0, 0, .72, 'straw', hexc('d9b978'), rx=90); [m.lathe([(r, 0), (r * .98, .012)], 16, 0, -.125, .72, 'plain', c, rx=90) for r, c in ((.4, RED), (.28, CREAM), (.15, RED))]; [m.log((x, .1, 0), (x * .7, 0, 1.3), .045, 6, col=WOODD) for x in (-.42, .42)]
    m.mark('work', 1.9, -D / 2 - 1.5, 0); m.mark('work', 2.4, .6, 0)
@model('hunter3')
def _(m):
    L, D, h, rh = 5.3, 3.8, 2.0, 2.2; stone_walls(m, L + .1, D + .1, .9, 0, STONED)
    with m.at(0, 0, .9): log_walls(m, L, D, h, .175, col=hexc('8a5b38'), gable=rh * .9); z0, hh, w, sl = gable_roof(m, L, D / 2, rh, h + .02, ROOFG, over=.55, rows=6, snow=.32)
    z = .9
    with m.at(0, -D / 2 + .25, z + h - .1, rz=90): m.box(1.9, 2.0, 1.0, -.35, 0, 0, col=hexc('8a5b38'), bev=.02); gable_roof(m, 2.1, 1.2, 1.2, .95, ROOFG, over=.3, rows=4, snow=.24)
    m.window(1.0, .8, 0, -D / 2 - .72, z + h + .05); antlers(m, 0, -D / 2 - .95, z + h + 1.35, 1.35)
    for x in (-1.05, 1.05): m.log((x, -D / 2 - .72, 0), (x, -D / 2 - .72, z + h + .1), .13, 8, col=WOODD)
    m.box(2.6, 1.0, .45, 0, -D / 2 - .5, 0, 'stone', STONE, bev=.06); m.box(2.2, .5, .22, 0, -D / 2 - 1.2, 0, 'stone', STONE, bev=.05); m.door(1.1, 1.7, 0, -D / 2 - .1, .45, col=GREEN); m.lantern(-.8, -D / 2 - .4, 1.9); m.lantern(.8, -D / 2 - .4, 1.9)
    for x in (-1.85, 1.85): m.window(.74, .72, x, -D / 2 - .18, 1.55)
    for s_ in (-1, 1): m.window(.74, .72, s_ * (L / 2 + .18), 0, 1.5, 90 * s_)
    for x in (-1.3, 1.3): m.window(.74, .72, x, D / 2 + .18, 1.5, 180)
    chimney(m, 1.75, .7, z + h + .45, 2.1, .72, STONED); m.icicles((-L / 2 - .5, -D / 2 - .7, z + h - .5), (-1.4, -D / 2 - .7, z + h - .5), 6, .45); m.icicles((1.4, -D / 2 - .7, z + h - .5), (L / 2 + .5, -D / 2 - .7, z + h - .5), 6, .45)
    hide_frame(m, 2.75, -D / 2 - .8, -20); fish_rack(m, -2.8, -D / 2 - .7, 15, 6, False); flag(m, -3.0, 1.2, 0, 4.3, 1.0, .8, GREEN); m.mark('work', 2.2, -D / 2 - 1.6, 0); m.mark('work', -2.2, -D / 2 - 1.5, 0)

# ============ COOKHOUSE ============
def cauldron(m, x, y, z=0, r=.5, fire=True):
    with m.at(x, y, z), m.one():
        for a, i in ring(3, 90): m.log((*pol(a, r * 1.7), 0), (0, 0, r * 4.1), .05, 6, col=WOODD)
        m.lathe([(r * .3, 0), (r * .85, r * .22), (r, r * .7), (r * .9, r * 1.15), (r * 1.02, r * 1.25), (r * .9, r * 1.27), (r * .84, r * 1.05)], 14, 0, 0, r * .75, 'metal', IRON, cap=False); m.lathe([(0, 0), (r * .88, .001)][::-1], 14, 0, 0, r * 1.78, 'plain', hexc('d98a3d'), cap=False); m.tube([(0, 0, r * 2.05), (0, 0, r * 4)], .02, 4, 'metal', IRONL)
        for i in range(6): a = rnd.random() * 6.3; m.ball(.07, r * .55 * math.cos(a), r * .55 * math.sin(a), r * 1.8, 1, mat='plain', col=[hexc('e8c26a'), hexc('b04c34'), hexc('8fae4d')][i % 3])
        if fire: m.lathe([(r * .8, 0), (r * .5, .14), (0, .24)], 9, mat='fire', col=GLOW, wob=.3, extra=.9); m.mark('fire', 0, 0, .15, r * .6); m.mark('steam', 0, 0, r * 2.1, r)
def table(m, x, y, rz=0, l=1.6, bowls=3):
    with m.at(x, y, 0, rz), m.one():
        m.box(l, .62, .08, 0, 0, .66, col=WOODL, bev=.02, axis=0); [m.box(.1, .5, .66, a * l * .38, 0, 0, col=WOODD, bev=.02) for a in (-1, 1)]
        for s_ in (-1, 1): m.box(l, .26, .07, 0, s_ * .62, .38, col=WOOD, bev=.02, axis=0); [m.box(.09, .2, .38, a * l * .36, s_ * .62, 0, col=WOODD, bev=.02) for a in (-1, 1)]
        for i in range(bowls): m.lathe([(.05, 0), (.12, .08), (.1, .08), (.04, .03)], 9, -l * .32 + l * .64 * i / max(1, bowls - 1), .1 * (-1) ** i, .74, 'wood', WOODR)
def loaf(m, k=.2): m.ball(k, 0, -.03, 0, 2, sx=1.25, sy=.35, sz=.72, mat='plain', col=hexc('d59a4c')); [m.box(k * .1, .03, k * .7, q * k, -.1 * k * 3.2 - .03, -k * .2, 'plain', hexc('f0cf8c'), bev=.01, ry=22) for q in (-.55, 0, .55)]
@model('cookhouse1')
def _(m):
    W, D, h = 3.9, 3.0, 2.3
    for x in (-W / 2, W / 2):
        for y, z in ((-D / 2, h), (D / 2, h + .35)): m.log((x, y, -.15), (x, y, z), .1, 7, col=WOODD)
    n = 9; P = []
    for i in range(n * 2 + 1):
        u = -W / 2 - .35 + (W + .7) * i / (n * 2); row = []
        for j in range(7): t = j / 6; v = -D / 2 - .45 + (D + .9) * t; ridge = 1.05 * (1 - abs(t * 2 - 1)); sag = .12 * math.sin(math.pi * (t * 2 % 1)) + .05 * abs(math.sin(math.pi * i / 6)); row.append((u, v, h + .1 + .3 * t + ridge - sag))
        P.append(row)
    for i in range(n * 2): m.sheet(P[i:i + 2], mat='cloth', col=hexc('c4523a') if (i // 2) % 2 else CREAM, sharp=85, extra=.06)
    m.log((-W / 2 - .45, .0, h + 1.28), (W / 2 + .45, .0, h + 1.28), .07, 6, col=WOODD); m.pillow(W * .92, 2.6, .2, .22, 6, 5, bend=m.gable(1, 1.9, 1.0), m=M.Translation((0, .02, h + .42)))
    cauldron(m, -.5, -.1, 0, .56); m.box(1.5, .6, .8, 1.15, .75, 0, col=WOOD, bev=.03, cut=.7); [m.lathe([(.1, 0), (.12, .16), (.08, .2), (.09, .24)], 8, .75 + i * .3, .7, .8, 'plain', c) for i, c in enumerate((TEAL, RED, CREAM))]
    [sack(m, x, y, 0, .27) for x, y in ((1.75, -.4), (1.45, -.75), (2.0, -.9))]; m.barrel(-1.7, .7, snow=False); table(m, .4, -D / 2 - 1.05); sign(m, -W / 2 - .05, -D / 2 - .1, 2.1, lambda q: loaf(q)); m.woodpile(-1.9, -1.2, 0, 1.0, 4, .1, rz=90); m.mark('work', .35, .35, 0); m.mark('seat', -.1, -D / 2 - .4, 0); m.lantern(W / 2, -D / 2 - .3, 1.55); m.mark('door', .4, -D / 2 - 1.9, 0)
@model('cookhouse2')
def _(m):
    L, D, h, rh = 4.4, 3.5, 2.1, 1.7; T = hexc('b5553a')
    with m.at(.3, .15, 0):
        stone_walls(m, L, D, h, 0, hexc('b7a48c')); 
        for s_ in (-1, 1): m.put([(s_ * L / 2, -D / 2, h), (s_ * L / 2, D / 2, h), (s_ * L / 2, 0, h + rh)], [(0, 1, 2)[::s_]], [[(0, 0), (D, 0), (D / 2, rh)][::s_]], 'brick', hexc('b7a48c'))
        gable_roof(m, L, D / 2, rh, h, T); m.door(.95, 1.55, .5, -D / 2 - .04, 0, col=hexc('b5762f')); m.window(.95, .75, -1.15, -D / 2 - .05, .78); m.window(.7, .7, L / 2 + .05, 0, .8, 90); m.window(.8, .7, .4, D / 2 + .05, .8, 180); m.window(.5, .5, L / 2 + .05, 0, h + .45, 90, sill=False)
    dome_oven(m, -2.45, -.1, 0, .82); chimney(m, -2.35, .55, .9, 3.5, .78, hexc('a8674a')); chimney(m, 1.6, .8, h + .3, 1.6, .55)
    porch(m, 1.9, .95, 1.98, -D / 2 + .14, T, x=.8); sign(m, 2.75, -D / 2 - .05, 2.35, lambda q: loaf(q, .22)); table(m, -.95, -D / 2 - 1.0, 0, 1.6); cauldron(m, 2.55, -D / 2 - .75, 0, .4)
    [sack(m, x, y, 0, .25) for x, y in ((-2.2, -1.75), (-2.65, -1.5))]; m.lantern(-.25, -D / 2 - .2, 1.55); m.barrel(1.95, -D / 2 - .2); m.mark('work', 2.0, -D / 2 - 1.2, 0); m.mark('work', -2.4, -1.6, 0); m.mark('seat', -1.3, -D / 2 - .4, 0)
@model('cookhouse3')
def _(m):
    L, D, h, rh = 5.4, 3.9, 2.3, 2.1; T = hexc('b5553a'); stone_walls(m, L, D, h, 0, hexc('b7a48c'))
    with m.at(0, 0, h): m.box(L + .3, D + .3, .16, col=WOODD, bev=.03, cut=1); timber_walls(m, L + .1, D + .1, .75, .1, gable=rh, bays=(5, 2), cross=False)
    z = h + .85; gable_roof(m, L + .1, (D + .1) / 2, rh, z, T, over=.5, rows=6, snow=.32); m.door(1.15, 1.7, 0, -D / 2 - .04, .1, col=hexc('b5762f')); m.box(2, .8, .16, 0, -D / 2 - .4, -.04, 'stone', STONEL, bev=.04)
    for x in (-1.8, 1.8): m.window(1.05, 1.0, x, -D / 2 - .05, .75, frame=CREAM)
    for x in (-1.75, -.6, .6, 1.75): m.window(.5, .42, x, -D / 2 - .1, h + .27, frame=WOODD, sill=False, cross=False)
    for s_ in (-1, 1): m.window(.8, .9, s_ * (L / 2 + .05), -.9, .8, 90 * s_, frame=CREAM); m.window(.6, .7, s_ * (L / 2 + .1), 0, z + .4, 90 * s_, frame=WOODD)
    for x in (-1.5, 0, 1.5): m.window(.85, .9, x, D / 2 + .05, .8, 180, frame=CREAM)
    for x, y in ((-1.7, .75), (1.7, .75)): chimney(m, x, y, z + .6, 2.0, .72, hexc('a8674a'))
    dome_oven(m, 3.15, .3, 0, .78); chimney(m, 3.15, .95, .8, 2.4, .5, hexc('a8674a'))
    with m.at(0, -D / 2 - .42, h + .55), m.one(): m.lathe([(.5, -.05), (.55, 0), (.5, .05)], 16, 0, 0, 0, 'gold', BRASS, rx=90); m.lathe([(.42, 0), (.4, .02)], 16, 0, -.05, 0, 'wood', WOODR, rx=90); [m.at(0, -.1, 0).__enter__()]; loaf(m, .26); m.tm.pop()
    table(m, -1.9, -D / 2 - 1.15); table(m, 1.9, -D / 2 - 1.15); m.lantern(-.85, -D / 2 - .4, 1.75); m.lantern(.85, -D / 2 - .4, 1.75); [sack(m, x, y, 0, .25) for x, y in ((3.0, -1.4), (3.45, -1.1))]; m.icicles((-L / 2 - .5, -D / 2 - .62, z - .34), (L / 2 + .5, -D / 2 - .62, z - .34), 14, .4); m.mark('work', 3.1, -1.0, 0); m.mark('seat', -1.6, -D / 2 - .5, 0); m.mark('seat', 1.6, -D / 2 - .5, 0)

# ============ STOREHOUSE ============
def barn_door(m, x, y, z, w, h, col=hexc('8d2f26'), trim=CREAM):
    for s_ in (-1, 1):
        with m.at(x + s_ * w / 4, y, z), m.one():
            for i in range(3): m.box(w / 6 - .01, .08, h, (i - 1) * w / 6, 0, 0, col=col, bev=.012)
            for a, b, c, d in ((0, 0, w / 2 - .02, .11), (0, h - .11, w / 2 - .02, .11), (0, h * .48, w / 2 - .02, .1)): m.box(c, .05, d, a, -.06, b, 'plain', trim, bev=.012)
            for q in (-1, 1): m.box(.1, .05, h, q * (w / 4 - .05), -.06, 0, 'plain', trim, bev=.012)
            m.beam((-w / 4 + .08, -.065, .1), (w / 4 - .08, -.065, h * .48), .08, .04, 'plain', trim); m.beam((w / 4 - .08, -.065, h * .55), (-w / 4 + .08, -.065, h - .1), .08, .04, 'plain', trim)
@model('storehouse1')
def _(m):
    W, D, h = 4.4, 3.0, 2.1
    for x in (-W / 2, 0, W / 2):
        for y, z in ((-D / 2, h + .3), (D / 2, h - .15)): m.log((x, y, -.1), (x, y, z), .11, 7, col=WOODD)
    for y, z in ((-D / 2, h + .3), (D / 2, h - .15)): m.log((-W / 2 - .4, y, z), (W / 2 + .4, y, z), .1, 7, col=WOODD)
    for i in range(12): m.box(.36, .07, h - .15, -W / 2 + .18 + i * W / 12, D / 2 + .05, 0, col=mix(hexc('a04a36'), WOODD, rnd.random() * .3), bev=.015, cut=1)
    P = [[(-W / 2 - .45 + (W + .9) * i / 10, -D / 2 - .5 + (D + 1.0) * j / 5, h + .45 - .5 * j / 5 - .07 * math.sin(math.pi * (i / 10 * 2 % 1)) * math.sin(math.pi * j / 5)) for j in range(6)] for i in range(11)]; m.sheet(P, mat='cloth', col=hexc('7d8b6a'), sharp=85, extra=.05)
    m.pillow(W + .3, D + .5, .24, .24, 7, 5, m=M.Translation((0, 0, h + .26)) @ Euler((math.radians(-7), 0, 0)).to_matrix().to_4x4())
    for x, y, z, a in ((-1.6, .6, 0, .85), (-.65, .7, 0, .85), (-1.15, .6, .86, .7), (.6, .75, 0, .8), (1.6, .7, 0, .9), (1.45, .7, .92, .65)): m.crate(x, y, z, a, rnd.random() * 12, snow=False)
    [m.barrel(x, y, 0, snow=False) for x, y in ((-1.8, -.5), (-1.15, -.6), (1.75, -.45))]; [sack(m, x, y, 0, .28, snow=False) for x, y in ((.3, -.4), (.85, -.6), (.55, -1.0))]; m.crate(2.6, -1.5, 0, .7, 15); m.barrel(-2.6, -1.3); m.lantern(0, -D / 2 - .3, 1.65); m.mark('door', 0, -D / 2 - .9, 0)
@model('storehouse2')
def _(m):
    L, D, h, rh = 4.2, 4.2, 2.3, 1.9; R_ = hexc('a83c2e')
    with m.at(0, .1, 0, rz=90): plank_walls(m, D, L, h, R_, gable=rh, trim=CREAM); gable_roof(m, D, L / 2, rh, h, hexc('6b5a52'), over=.42, rows=6)
    y = -D / 2 + .02; barn_door(m, 0, y, 0, 2.1, 1.95); m.box(1.0, .1, .9, 0, y, h + .25, col=hexc('5b2119'), bev=.02); [m.box(a, .12, b, x, y - .03, z, 'plain', CREAM, bev=.015) for a, b, x, z in ((1.2, .1, 0, h + 1.12), (1.2, .1, 0, h + .18), (.1, 1.0, -.55, h + .2), (.1, 1.0, .55, h + .2))]
    m.beam((0, y + .4, h + 1.62), (0, y - .85, h + 1.62), .14); m.tube([(0, y - .7, h + 1.55), (0, y - .7, 1.45)], .02, 4, 'straw', CREAM); m.crate(0, y - .7, .85, .6, 20, snow=False); m.crate(1.55, y - .6, 0, .75, -10); m.crate(2.15, y - .3, 0, .55, 10); m.barrel(-1.6, y - .55); m.barrel(-2.15, y - .35); [sack(m, x, y - .35 + q, 0, .26) for x, q in ((1.0, -.5),)]
    for s_ in (-1, 1): m.window(.6, .55, s_ * (L / 2 + .06), -.8, 1.0, 90 * s_, frame=CREAM); m.window(.6, .55, s_ * (L / 2 + .06), 1.0, 1.0, 90 * s_, frame=CREAM)
    m.window(.9, .7, 0, D / 2 + .16, 1.0, 180, frame=CREAM); m.lantern(1.25, y - .3, 1.75); m.mark('door', 0, y - 1.5, 0)
@model('storehouse3')
def _(m):
    L, D, h, rh = 4.2, 4.3, 2.8, 1.9; R_ = hexc('a83c2e'); x0 = -.75
    with m.at(x0, .1, 0): stone_walls(m, L + .1, D + .1, .8, 0, STONE)
    with m.at(x0, .1, .0, rz=90): plank_walls(m, D, L, h, R_, gable=rh, trim=CREAM); gable_roof(m, D, L / 2, rh, h, hexc('6b5a52'), over=.45, rows=6, snow=.32)
    y = -D / 2 + .0; barn_door(m, x0, y - .04, 0, 2.3, 2.2); m.box(1.0, .1, .9, x0, y, h + .25, col=hexc('5b2119'), bev=.02); [m.box(a, .12, b, x0 + x, y - .03, z, 'plain', CREAM, bev=.015) for a, b, x, z in ((1.2, .1, 0, h + 1.12), (1.2, .1, 0, h + .18), (.1, 1.0, -.55, h + .2), (.1, 1.0, .55, h + .2))]
    m.beam((x0, y + .4, h + 1.6), (x0, y - .95, h + 1.6), .15); m.tube([(x0, y - .8, h + 1.5), (x0, y - .8, 2.2)], .02, 4, 'straw', CREAM); [sack(m, x0 + q, y - .8, 1.55, .24, snow=False) for q in (-.15, .15)]
    with m.at(2.55, .35, 0):                                         # silo
        m.lathe([(1.12, 0), (1.12, .5)], 18, mat='stone', col=STONE); [m.box(.36, .1, 3.7, *pol(a, 1.03), .4, col=mix(hexc('c07a4a'), WOODD, rnd.random() * .25), bev=.02, rz=a + 90, cut=1.2) for a, i in ring(18)]; [m.lathe([(1.08, z), (1.12, z + .03), (1.12, z + .11), (1.08, z + .14)], 18, col=IRONL, cap=False) for z in (.9, 2.0, 3.1)]
        m.lathe([(1.3, 0), (1.26, .06), (.95, .5), (.5, .9), (.12, 1.1), (0, 1.12)], 18, 0, 0, 4.05, 'metal', hexc('6b5a52')); m.lathe([(1.22, .1), (1.2, .28), (.95, .68), (.5, 1.06), (.12, 1.26), (0, 1.28)], 18, 0, 0, 4.05, 'snow', SNOW, wob=.1, sharp=75, extra=.2); m.lathe([(.12, 0), (.12, .3), (0, .45)], 8, 0, 0, 5.25, 'gold', BRASS)
        with m.one(): [m.tube([(s_ * .2, -1.16, .3), (s_ * .2, -1.16, 4.1)], .03, 5, col=IRON) for s_ in (-1, 1)]; [m.tube([(-.2, -1.16, .5 + i * .36), (.2, -1.16, .5 + i * .36)], .022, 4, col=IRON) for i in range(10)]
    m.crate(.95, y - .7, 0, .8, 12); m.crate(1.0, y - .7, .8, .55, 30); m.barrel(-2.6, y - .5); m.barrel(-3.0, y); m.window(.6, .55, x0 - L / 2 - .06, -.6, 1.3, -90, frame=CREAM); m.window(.6, .55, x0 - L / 2 - .06, 1.1, 1.3, -90, frame=CREAM); m.window(.9, .7, x0, D / 2 + .16, 1.2, 180, frame=CREAM); m.lantern(x0 + 1.4, y - .3, 2.0); m.mark('door', x0, y - 1.5, 0)
