# Buildings, part four: scout camp, hearth hall, greenhouse, fishing hut, beacon, and small things.
from kit import *
from parts import *
from models import ALL, model
from models2 import fish_rack, table
from models3 import lerp_, telescope

def sled(m, x, y, rz=0, load=True, z=0):
    with m.at(x, y, z, rz), m.one():
        for s_ in (-1, 1): m.tube([(s_ * .34, 1.0, .06), (s_ * .34, -.7, .06), (s_ * .34, -1.05, .16), (s_ * .32, -1.25, .42)], .04, 6, 'wood', WOODL); [m.box(.05, .05, .3, s_ * .33, q, .06, col=WOODD, bev=.01) for q in (-.55, .1, .75)]
        for i in range(4): m.box(.16, 1.75, .05, -.27 + i * .18, .05, .35, col=WOOD, bev=.012, axis=1)
        for s_ in (-1, 1): m.log((s_ * .33, .95, .3), (s_ * .3, 1.2, 1.05), .03, 5, col=WOODL)
        m.log((-.36, 1.2, 1.03), (.36, 1.2, 1.03), .035, 6, col=WOODD)
        if load: m.box(.62, .9, .34, 0, .25, .4, 'cloth', hexc('a5794c'), bev=.1); m.box(.5, .5, .3, 0, -.4, .4, col=WOOD, bev=.03); [m.tube([(-.34, q, .4), (-.3, q, .78), (.3, q, .78), (.34, q, .4)], .02, 4, 'straw', CREAM) for q in (.05, .5)]
def tent(m, x, y, L=2.6, W=1.35, H=2.0, col=hexc('d39b3f'), rz=0, z=0):
    with m.at(x, y, z, rz):
        for sd in (-1, 1): P = [[(-W * 1.0 * sd * (1 - t) * 1.0, -L / 2 + L * i / 6, H * t - .1 * math.sin(math.pi * t) * (1 if i % 2 else .3)) for t in [j / 5 for j in range(6)]] for i in range(7)]; m.sheet(P if sd < 0 else [r[::-1] for r in P], mat='cloth', col=mix(col, (0, 0, 0), .0 if sd < 0 else .08), sharp=80, extra=.05, vc=lambda p, n, c: mix(c, hexc('6e4d33'), max(0, 1 - p.z / .5) * .5))
        m.put([(-W, L / 2, 0), (W, L / 2, 0), (0, L / 2, H)], [(1, 0, 2)], None, 'cloth', mix(col, (0, 0, 0), .15)); m.put([(-W * .5, -L / 2 + .03, 0), (W * .5, -L / 2 + .03, 0), (0, -L / 2 + .03, H * .86)], [(0, 1, 2)], [[(0, 0), (1, 0), (.5, 1)]], 'window', GLOW, extra=.8); m.put([(-W, -L / 2, 0), (-W * .5, -L / 2, 0), (0, -L / 2, H * .9), (0, -L / 2, H)], [(0, 1, 2, 3)], None, 'cloth', col); m.put([(W * .5, -L / 2, 0), (W, -L / 2, 0), (0, -L / 2, H), (0, -L / 2, H * .9)], [(0, 1, 2, 3)], None, 'cloth', col)
        for q in (-L / 2 - .06, L / 2 + .06): [m.log((-W * 1.05 * s_, q, 0), (W * .12 * s_, q, H * 1.12), .05, 6, col=WOODD) for s_ in (-1, 1)]
        m.log((0, -L / 2 - .25, H + .04), (0, L / 2 + .25, H + .04), .05, 6, col=WOODD); m.pillow(L * .9, math.hypot(W, H) * 1.25, .14, .18, 5, 4, bend=m.gable(1, W, H), m=Euler((0, 0, math.pi / 2)).to_matrix().to_4x4() @ M.Translation((0, 0, .02))); m.mark('door', 0, -L / 2 - .9, 0); m.mark('pane', 0, -L / 2 - .1, .7, .8)
def signpost(m, x, y, h=2.0):
    with m.at(x, y, 0), m.one():
        m.log((0, 0, -.1), (0, 0, h), .07, 6, col=WOODD)
        for i, (a, c) in enumerate(((15, WOODL), (-160, WOOD), (60, WOODL))): 
            with m.at(0, 0, h - .3 - i * .3, a): v = [(.02, -.04, -.1), (.75, -.04, -.1), (.92, -.04, 0), (.75, -.04, .1), (.02, -.04, .1)]; v += [(a_, .04, c_) for a_, b_, c_ in v]; m.put(v, [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(k, 5 + k, 5 + (k + 1) % 5, (k + 1) % 5) for k in range(5)], None, 'wood', c)
        m.snowbun(0, 0, h - .03, .12, h=.1, seg=7)
def kennel(m, x, y, rz=0):
    with m.at(x, y, 0, rz): m.box(1.1, 1.2, .75, col=hexc('a87443'), bev=.03); m.put([(-.3, -.61, .02), (.3, -.61, .02), (.3, -.61, .42), (0, -.61, .62), (-.3, -.61, .42)], [(0, 1, 2, 3, 4)], None, 'plain', (.03, .025, .02)); 
    with m.at(x, y, 0, rz), m.at(0, 0, .75, rz=90): gable_roof(m, 1.2, .55, .5, 0, ROOFR, over=.14, rows=3, snow=.16, ends=False, board=.05); m.box(1.15, .95, .24, 0, 0, -.02, col=hexc('a87443'), bev=.02)
@model('scout1')
def _(m): tent(m, -.6, .5, 3.0, 1.55, 2.3); sled(m, 1.9, -.5, 25); flag(m, 1.6, 1.4, 0, 3.4, 1.0, .65, hexc('d39b3f')); m.crate(-2.4, -.6, 0, .6, 15); signpost(m, .9, -1.9); m.barrel(-2.5, -1.3, r=.26, h=.6); m.mark('work', .9, -2.6, 0); m.mark('dog', 2.4, -1.9, 0); m.lantern(-.6, -1.6, 1.6); m.box(1.0, .7, .5, -1.9, -1.9, 0, col=WOOD, bev=.03)
@model('scout2')
def _(m):
    L, D, h, rh = 3.7, 3.2, 1.9, 1.5; O = hexc('d39b3f')
    with m.at(-.9, .3, 0): m.box(L + .3, D + .3, .2, mat='stone', col=STONED, bev=.06, z=-.05); 
    with m.at(-.9, .3, .13): log_walls(m, L, D, h, .16, gable=rh * .9); gable_roof(m, L, D / 2, rh, h + .02, hexc('b98232')); m.door(.85, 1.45, .7, -D / 2 - .13, 0, col=O); m.window(.75, .66, -.75, -D / 2 - .17, .72); m.window(.62, .6, -L / 2 - .17, 0, .75, -90); m.window(.7, .62, 0, D / 2 + .17, .74, 180); chimney(m, -1.1, .7, h + .3, 1.6, .52); m.lantern(1.35, -D / 2 - .45, 1.4)
    sled(m, 2.4, -1.6, 20); kennel(m, 2.2, 1.0, -15); flag(m, 1.35, 2.2, 0, 4.4, 1.2, .8, O); signpost(m, .6, -D / 2 - .75); m.crate(-2.7, -D / 2 - .3, 0, .6, 12); table(m, -1.2, -D / 2 - .9, 0, 1.3, 0); m.box(.9, .5, .02, -1.2, -D / 2 - .9, .745, 'plain', CREAM, bev=0, rz=4); m.mark('work', -.8, -D / 2 - 1.8, 0); m.mark('dog', 2.2, -.2, 0)
@model('scout3')
def _(m):
    L, D, h, rh = 3.7, 3.2, 2.0, 1.6; O = hexc('d39b3f')
    with m.at(-1.1, .3, 0): stone_walls(m, L, D, h, 0, STONE); [m.put([(s_ * L / 2, -D / 2, h), (s_ * L / 2, D / 2, h), (s_ * L / 2, 0, h + rh)], [(0, 1, 2)[::s_]], [[(0, 0), (D, 0), (D / 2, rh)][::s_]], 'brick', STONE) for s_ in (-1, 1)]; gable_roof(m, L, D / 2, rh, h, hexc('b98232')); m.door(.9, 1.5, .7, -D / 2 - .04, 0, col=O); m.window(.8, .7, -.8, -D / 2 - .05, .78); m.window(.66, .64, -L / 2 - .05, 0, .8, -90); m.window(.7, .66, 0, D / 2 + .05, .8, 180); chimney(m, -1.1, .7, h + .3, 1.7, .55); m.lantern(1.4, -D / 2 - .35, 1.5)
    with m.at(2.2, 1.1, 0):                                           # tethered balloon
        m.lathe([(1.25, 0), (1.25, .16), (1.15, .2)], 14, mat='wood', col=WOOD); m.mark('balloon', 0, 0, 3.4)
        with m.at(0, 0, 1.2), m.one(): m.lathe([(.42, 0), (.48, .1), (.5, .62), (.54, .66), (.54, .74), (.46, .74), (.42, .1)], 12, mat='straw', col=hexc('c08a52'), cap=False); m.lathe([(0, .08), (.42, .09)], 12, mat='wood', col=WOODD, cap=False); [m.tube([(*pol(a, .5), .7), (*pol(a, .62), 1.75)], .02, 4, 'straw', CREAM) for a, i in ring(6)]; m.lathe([(.1, 0), (.16, .12), (.1, .2)], 8, 0, 0, 1.0, 'gold', COPPER)
        with m.at(0, 0, 2.9), m.one():
            prof = [(.5, 0), (.72, .28), (1.18, .85), (1.5, 1.5), (1.55, 2.1), (1.32, 2.72), (.8, 3.14), (.25, 3.3), (0, 3.32)]; n = 16
            for i in range(n): a0, a1 = math.tau * i / n, math.tau * (i + 1) / n; am = (a0 + a1) / 2; P = [[(r * math.cos(a) * b, r * math.sin(a) * b, z) for r, z in prof] for a, b in ((a0, 1), (am, 1.035), (a1, 1))]; m.sheet(P, mat='cloth', col=O if i % 4 < 2 else hexc('b8402f') if i % 4 == 2 else CREAM, sharp=80, extra=0, uvs=.6)
            m.lathe([(1.56, 1.9), (1.6, 1.95), (1.6, 2.1), (1.55, 2.15)], 24, mat='gold', col=BRASS, cap=False); m.lathe([(1.1, 2.86), (.8, 3.2), (.3, 3.4), (0, 3.44)], 16, mat='snow', col=SNOW, wob=.12, sharp=80, extra=.1)
        for a in (30, 150, 270): m.tube([(*pol(a, .5), 1.4), (*pol(a, 1.5), .1)], .02, 4, 'straw', CREAM); m.box(.12, .12, .4, *pol(a, 1.5), -.05, col=WOODD, bev=.02)
    sled(m, 2.6, -1.9, 28); kennel(m, -.3, -D / 2 - 1.0, 12); telescope(m, .9, -2.4, 0, 20); flag(m, -3.2, 1.6, 0, 4.2, 1.1, .8, O); m.mark('work', .2, -D / 2 - 1.9, 0); m.mark('dog', 1.2, -2.9, 0)

# ============ HEARTH HALL ============
def dragon(m, x, y, z, rz, k=1):
    """carved ram head at the end of a roof beam"""
    with m.at(x, y, z, rz, k=k), m.one(): m.tube([(0, .1, -.1), (0, -.18, .14), (0, -.3, .44), (0, -.46, .56)], [.12, .11, .1, .085], 7, 'wood', WOODD); m.ball(.15, 0, -.52, .56, 1, sx=.8, sy=1.3, sz=.85, mat='wood', col=WOODD); [m.tube([(s_ * .06, -.44, .66), (s_ * .22, -.3, .82), (s_ * .34, -.34, .62), (s_ * .3, -.48, .5)], [.05, .045, .035, .012], 6, 'plain', CREAM) for s_ in (-1, 1)]
@model('hall1')
def _(m):
    [m.ball(.2, *pol(a, .95), .08, 1, mat='stone', col=mix(STONE, STONED, rnd.random()), rough=.3, sharp=30) for a, i in ring(13)]
    with m.one(): [m.log((*pol(a, .7), .06), (*pol(a + 180, .12), .85), .1, 7, col=mix(WOODD, (0.05, .03, .03), .5)) for a, i in ring(6)]; m.lathe([(.68, 0), (.45, .2), (0, .34)], 12, mat='fire', col=GLOW, wob=.3, extra=1); m.mark('bonfire', 0, 0, .35, .75)
    for a in (-150, -90, -30, 30, 90, 150):
        with m.at(*pol(a, 2.35), 0, rz=a + 90): m.log((-.85, 0, .24), (.85, 0, .24), .23, 9, col=WOOD); m.snowbun(.3, 0, .43, .35, .16, .07, 8) if a in (30, 90) else None
        m.mark('seat', *pol(a, 2.15), .3)
    for a in (0, 60, 120, 180, 240, 300):
        with m.at(*pol(a, 3.05), 0, rz=a + 90), m.one(): m.box(.34, .34, 2.1, col=WOODD, bev=.05, cut=.6, taper=.12); m.box(.44, .44, .2, 0, 0, 1.4, col=RED if a % 120 else hexc('d39b3f'), bev=.03); m.lathe([(.24, 0), (.3, .18), (.1, .44), (0, .46)], 8, 0, 0, 2.08, 'wood', WOODR); m.snowbun(0, 0, 2.48, .16, h=.1)
    n = 18; pts = [(*pol(360 * i / 36, 3.0), 2.0 - .28 * abs(math.sin(math.pi * i / 6))) for i in range(36)]; m.tube(pts, .02, 4, 'straw', CREAM, closed=True); [m.put([(*pol(360 * i / 36 - 3, 3.0), pts[i][2]), (*pol(360 * i / 36 + 3, 3.0), pts[i][2]), (*pol(360 * i / 36, 3.0), pts[i][2] - .3)], [(0, 1, 2)], None, 'cloth', (RED, hexc('d39b3f'), TEAL)[i % 3], extra=.15) for i in range(36) if i % 6 and i % 6 != 3 or 0]; m.mark('door', 0, -3.4, 0)
@model('hall2')
def _(m):
    L, D, h, rh = 5.6, 3.5, 1.7, 2.3; G = hexc('c98a34')
    with m.at(0, .1, 0, rz=0):
        m.box(L + .4, D + .4, .24, mat='stone', col=STONED, bev=.07, z=-.05)
        with m.at(0, 0, .15): plank_walls(m, L, D, h, hexc('9a6a40'), gable=rh, trim=WOODD); gable_roof(m, L, D / 2, rh, h, hexc('8a4a30'), over=.55, rows=6, snow=.32)
        for s_ in (-1, 1): dragon(m, s_ * (L / 2 + .72), 0, h + rh + .38, 90 * s_, 1.15)
        for s_ in (-1, 1): [m.beam((s_ * (L / 2 + .56), q * .25, h + rh + .62), (s_ * (L / 2 + .56), -q * (D / 2 + .5), h - .3), .12, .2, col=G) for q in (-1, 1)]
        with m.at(0, -D / 2 + .1, 0): m.box(1.9, 1.3, h + .5, 0, -.35, .1, col=hexc('9a6a40'), bev=.02); m.door(1.15, 1.7, 0, -1.02, .1, col=RED)
        with m.at(0, -D / 2 - .15, h + .5, rz=90): gable_roof(m, 1.6, 1.0, .95, .02, hexc('8a4a30'), over=.28, rows=3, snow=.22); m.put([(-.82, -.98, 0), (-.82, .98, 0), (-.82, 0, .95)], [(1, 0, 2)], None, 'wood', G)
        [m.window(.55, .75, x, -D / 2 - .06, .6, frame=G) for x in (-2.1, -1.35, 1.35, 2.1)]; [m.window(.55, .75, x, D / 2 + .06, .6, 180, frame=G) for x in (-1.8, 0, 1.8)]; [m.window(.6, .7, s_ * (L / 2 + .06), q, .6, 90 * s_, frame=G) for s_ in (-1, 1) for q in (-.8, .8)]
        with m.at(0, .3, h + rh + .1), m.one(): m.box(.9, .8, .5, col=WOODD, bev=.04); m.box(1.2, 1.1, .1, 0, 0, .62, col=WOOD, bev=.03); [m.box(.1, .1, .2, a * .36, b * .3, .45, col=WOODD, bev=.01) for a in (-1, 1) for b in (-1, 1)]; m.pillow(1.2, 1.1, .16, .14, 3, 3, m=M.Translation((0, 0, .72))); m.mark('smoke', 0, 0, .9, .7)
    for s_ in (-1, 1): m.lantern(s_ * .95, -D / 2 - 1.25, 1.7); flag(m, s_ * 2.7, -D / 2 - .5, 0, 3.4, .9, 1.1, RED if s_ < 0 else hexc('d39b3f'), tail=False)
    m.box(2.0, .7, .2, 0, -D / 2 - 1.4, -.04, 'stone', STONE, bev=.05); m.mark('door', 0, -D / 2 - 2.2, 0); m.mark('seat', -1.6, -D / 2 - 1.6, 0); m.mark('seat', 1.6, -D / 2 - 1.6, 0)
@model('hall3')
def _(m):
    L, D, h, rh = 5.7, 3.9, 2.0, 2.0; G = hexc('c98a34'); Rf = hexc('8a4a30'); stone_walls(m, L, D, 1.0, 0, STONE)
    with m.at(0, 0, 1.0): plank_walls(m, L - .1, D - .1, h, hexc('9a6a40'), trim=WOODD)
    z = 1.0 + h; gable_roof(m, L, D / 2, 1.15, z, Rf, over=.65, rows=4, snow=.3, ends=False); 
    with m.at(0, 0, z + .62): plank_walls(m, L - 1.3, 1.9, 1.1, hexc('9a6a40'), gable=rh * .85); [m.window(.42, .4, x, -.98, .38, frame=G, sill=False, cross=False) for x in (-1.5, -.5, .5, 1.5)]
    gable_roof(m, L - 1.3, .95, rh * .85, z + 1.72, Rf, over=.6, rows=4, snow=.3); top = z + 1.72 + rh * .85
    for s_ in (-1, 1): dragon(m, s_ * (L / 2 + .12), 0, top + .5, 90 * s_, 1.3); [m.beam((s_ * (L / 2 - .06), q * .2, top + .62), (s_ * (L / 2 - .06), -q * 1.65, z + 1.1), .13, .22, col=G) for q in (-1, 1)]
    with m.at(0, 0, top - .2), m.one(): m.box(1.1, 1.1, .7, col=WOODD, bev=.04); [m.box(.13, .13, .95, a * .42, b * .42, .65, col=G, bev=.02) for a in (-1, 1) for b in (-1, 1)]; m.lathe([(1.0, 0), (.96, .08), (.4, .8), (.08, 1.5), (0, 1.54)], 4, 0, 0, 1.6, 'wood', Rf, sharp=20, rz=45); m.lathe([(.98, .1), (.88, .24), (.38, .9), (.1, 1.52), (0, 1.58)], 4, 0, 0, 1.6, 'snow', SNOW, sharp=60, rz=45, extra=.12); m.lathe([(.3, 0), (.26, .1), (.17, .36), (0, .44)], 12, 0, 0, .98, 'gold', BRASS); m.ball(.12, 0, 0, 3.16, 1, mat='gold', col=BRASS)
    with m.at(0, -D / 2 + .1, 0): m.box(2.2, 1.3, z - .1, 0, -.35, 0, col=hexc('9a6a40'), bev=.02); m.door(1.4, 1.9, 0, -1.02, .3, col=RED)
    with m.at(0, -D / 2 - .15, z - .1, rz=90): gable_roof(m, 1.6, 1.15, 1.1, .02, Rf, over=.3, rows=4, snow=.24); m.put([(-.82, -1.12, 0), (-.82, 1.12, 0), (-.82, 0, 1.1)], [(1, 0, 2)], None, 'wood', G)
    with m.at(0, -D / 2 - 1.12, z + .3), m.one(): m.lathe([(.3, 0), (.3, .08)], 12, mat='gold', col=BRASS, rx=90); m.lathe([(.0, 0), (.17, .1), (.1, .3), (0, .48)], 7, 0, -.1, -.2, 'fire', GLOW, extra=1)
    [m.window(.7, .85, x, -D / 2 - .02, 1.35, frame=G) for x in (-2.15, -1.4, 1.4, 2.15)]; [m.window(.7, .85, x, D / 2 + .02, 1.35, 180, frame=G) for x in (-1.8, 0, 1.8)]; [m.window(.7, .85, s_ * (L / 2 + .02), q, 1.35, 90 * s_, frame=G) for s_ in (-1, 1) for q in (-.95, .95)]
    for i, w in enumerate((2.7, 2.2)): m.box(w, .5, .17 * (i + 1), 0, -D / 2 - 1.75 + i * .4, 0, 'stone', STONEL, bev=.04)
    for s_ in (-1, 1):
        with m.at(s_ * 1.75, -D / 2 - 1.3, 0), m.one(): m.box(.5, .5, .7, mat='stone', col=STONEL, bev=.06); m.lathe([(.12, 0), (.1, .5), (.34, .78), (.36, .84), (.26, .82), (.1, .62)], 11, 0, 0, .7, 'metal', IRON, cap=False); m.lathe([(.28, 0), (.18, .12), (0, .2)], 9, 0, 0, 1.5, 'fire', GLOW, wob=.2, extra=1, cap=False); m.mark('bowl', 0, 0, 1.6, .3)
        flag(m, s_ * 2.8, -D / 2 - .6, 0, 4.0, 1.0, 1.3, RED if s_ < 0 else hexc('d39b3f'), tail=False)
    m.mark('door', 0, -D / 2 - 2.5, 0); m.mark('seat', -1.2, -D / 2 - 2.2, 0); m.mark('seat', 1.2, -D / 2 - 2.2, 0); m.icicles((-L / 2 - .6, -D / 2 - .72, z - .4), (-1.5, -D / 2 - .72, z - .4), 7, .45); m.icicles((1.5, -D / 2 - .72, z - .4), (L / 2 + .6, -D / 2 - .72, z - .4), 7, .45)

# ============ GREENHOUSE ============
LEAF = [hexc('5f9a4a'), hexc('86b85a'), hexc('3f7d46'), hexc('a9c765')]
def plants(m, x0, x1, y, z, n=8, k=.2, fruit=None):
    with m.one():
        for i in range(n):
            x = x0 + (x1 - x0) * (i + .5) / n; c = LEAF[rnd.randrange(4)]
            for j in range(5): a = rnd.random() * 6.3; m.put([(x, y, z), (x + k * .5 * math.cos(a - .45), y + k * .5 * math.sin(a - .45), z + k * .7), (x + k * 1.1 * math.cos(a), y + k * 1.1 * math.sin(a), z + k * (.75 + .5 * rnd.random())), (x + k * .5 * math.cos(a + .45), y + k * .5 * math.sin(a + .45), z + k * .7)], [(0, 1, 2, 3)], None, 'leaf', mix(c, (0, 0, 0), .15 * rnd.random()), sharp=80, extra=.1)
            if fruit and i % 2 == 0: m.ball(.06, x + .08, y - .1, z + k * .6, 1, mat='plain', col=fruit)
def glassrow(m, x0, x1, pts, n, col, frame, mat='metal', glow=.6, w=.07):
    """glass between frames: pts = outline (y, z) swept along x"""
    for i in range(n + 1): x = x0 + (x1 - x0) * i / n; [m.beam((x, *a), (x, *b), w, mat=mat, col=frame) for a, b in zip(pts, pts[1:])]
    for y, z in pts: m.beam((x0 - .03, y, z), (x1 + .03, y, z), w * 1.1, mat=mat, col=frame)
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        for p, q in zip(pts, pts[1:]): m.put([(a, *p), (b, *p), (b, *q), (a, *q)], [(0, 1, 2, 3)], [[(0, 0), (1, 0), (1, 1), (0, 1)]], 'glass', mix(col, (1, 1, 1), rnd.random() * .12), extra=glow)
@model('greenhouse1')
def _(m):
    for k, y in enumerate((-1.25, .35, 1.9)):
        with m.at(0, y, 0):
            for s_, h in ((-1, .42), (1, .8)): m.box(4.4, .1, h, 0, s_ * .5, 0, col=WOOD, bev=.02, axis=0, cut=1)
            for s_ in (-1, 1): m.put([(s_ * 2.2, -.5, 0), (s_ * 2.2, .5, 0), (s_ * 2.2, .5, .8), (s_ * 2.2, -.5, .42)], [(0, 1, 2, 3)[::s_]], None, 'wood', WOOD)
            m.box(4.3, .92, .3, 0, 0, 0, 'plain', hexc('4a3426'), bev=0); plants(m, -2.05, 2.05, -.12, .3, 11, .3, hexc('d8523a') if k == 1 else None); plants(m, -2.05, 2.05, .2, .32, 9, .3)
            if k != 1: glassrow(m, -2.2, 2.2, [(-.54, .46), (.54, .86)], 4, hexc('bfe6d0'), CREAM, 'wood', .35, .06)
            else: m.at(0, .54, .86).__enter__(); glassrow(m, -2.2, 2.2, [(0, 0), (.42, 1.0)], 4, hexc('bfe6d0'), CREAM, 'wood', .35, .06); m.tm.pop()
    m.barrel(2.75, -1.1); m.crate(-2.8, .2, 0, .55, 10); m.lantern(2.55, .95, 1.1); m.beam((2.55, 1.3, 0), (2.55, 1.3, 1.65), .08); m.mark('work', -.6, -2.4, 0); m.mark('work', 1.2, -2.4, 0); m.mark('door', 0, -2.6, 0); m.mark('grow', 0, .3, .8, 1.8)
@model('greenhouse2')
def _(m):
    L, D = 4.8, 3.2; F = hexc('5e8f7a'); m.box(L + .2, D + .2, .7, mat='brick', col=STONEL, bev=.05, cut=.7); m.box(L - .2, D - .2, .1, 0, 0, .68, 'plain', hexc('4a3426'), bev=0)
    glassrow(m, -L / 2, L / 2, [(-D / 2, .7), (-D / 2, 1.7), (0, 3.0), (D / 2, 1.7), (D / 2, .7)], 6, hexc('bfe6d0'), F, 'metal', .55)
    for s_ in (-1, 1): m.put([(s_ * L / 2, -D / 2, .7), (s_ * L / 2, D / 2, .7), (s_ * L / 2, D / 2, 1.7), (s_ * L / 2, 0, 3.0), (s_ * L / 2, -D / 2, 1.7)], [(0, 1, 2, 3, 4)[::s_]], [[(0, 0), (1, 0), (1, .5), (.5, 1), (0, .5)][::s_]], 'glass', hexc('bfe6d0'), extra=.55); [m.beam((s_ * (L / 2 + .02), y, .7), (s_ * (L / 2 + .02), y, 3.0 - abs(y) * .81), .06, mat='metal', col=F) for y in (-.8, 0, .8)]
    with m.at(0, -D / 2 - .05, 0): m.box(1.2, .3, .75, 0, .05, 0, 'stone', STONE, bev=.03); m.door(.9, 1.75, 0, -.1, 0, col=F, frame=WOODL)
    m.beam((-L / 2 - .2, 0, 3.05), (L / 2 + .2, 0, 3.05), .12, mat='gold', col=BRASS); [m.lathe([(.08, 0), (.03, .2), (0, .4)], 6, s_ * (L / 2 + .15), 0, 3.05, 'gold', BRASS) for s_ in (-1, 1)]; m.pillow(L * .9, 1.35, .14, .16, 6, 3, m=M.Translation((0, .75, 2.5)) @ Euler((math.radians(-40), 0, 0)).to_matrix().to_4x4())
    with m.at(2.75, .9, 0), m.one(): m.lathe([(.3, 0), (.3, 1.0), (.18, 1.15)], 12, col=mix(IRON, COPPER, .5)); m.lathe([(.12, 0), (.12, 2.2), (.18, 2.3)], 9, 0, 0, 1.1, col=IRON); m.mark('smoke', 0, 0, 3.6, .35)
    for x in (-1.8, 1.8): m.box(1.5, .5, .4, x, -D / 2 - .7, 0, col=WOOD, bev=.04); plants(m, x - .65, x + .65, -D / 2 - .72, .4, 5, .26)
    m.mark('work', -1.0, -D / 2 - 1.5, 0); m.mark('work', 1.3, -D / 2 - 1.6, 0); m.mark('grow', 0, 0, 1.6, 2.4); m.lantern(.7, -D / 2 - .3, 1.75)
@model('greenhouse3')
def _(m):
    F = hexc('5e8f7a'); GL = hexc('bfe6d0'); L, D = 5.4, 2.7; m.box(L + .2, D + .2, .7, mat='brick', col=STONEL, bev=.05, cut=.7)
    glassrow(m, -L / 2, L / 2, [(-D / 2, .7), (-D / 2, 1.6), (0, 2.6), (D / 2, 1.6), (D / 2, .7)], 7, GL, F, 'metal', .55)
    for s_ in (-1, 1): m.put([(s_ * L / 2, -D / 2, .7), (s_ * L / 2, D / 2, .7), (s_ * L / 2, D / 2, 1.6), (s_ * L / 2, 0, 2.6), (s_ * L / 2, -D / 2, 1.6)], [(0, 1, 2, 3, 4)[::s_]], [[(0, 0), (1, 0), (1, .5), (.5, 1), (0, .5)][::s_]], 'glass', GL, extra=.55); [m.beam((s_ * (L / 2 + .02), y, .7), (s_ * (L / 2 + .02), y, 2.6 - abs(y) * .74), .06, mat='metal', col=F) for y in (-.7, 0, .7)]
    m.beam((-L / 2 - .2, 0, 2.65), (L / 2 + .2, 0, 2.65), .12, mat='gold', col=BRASS); R = 1.85                             # dome in the middle
    m.lathe([(R + .12, 0), (R + .12, .7), (R, .74)], 12, mat='brick', col=STONEL, sharp=20); prof = [(R, .7), (R, 1.95), (R * .96, 2.4), (R * .82, 3.0), (R * .55, 3.5), (R * .2, 3.8)]; n = 12
    for i in range(n):
        a0, a1 = math.tau * i / n, math.tau * (i + 1) / n
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]): m.put([(r0 * math.cos(a0), r0 * math.sin(a0), z0), (r0 * math.cos(a1), r0 * math.sin(a1), z0), (r1 * math.cos(a1), r1 * math.sin(a1), z1), (r1 * math.cos(a0), r1 * math.sin(a0), z1)], [(0, 1, 2, 3)], [[(0, 0), (1, 0), (1, 1), (0, 1)]], 'glass', mix(GL, (1, 1, 1), rnd.random() * .15), extra=.7)
        m.tube([(r * 1.01 * math.cos(a0), r * 1.01 * math.sin(a0), z) for r, z in prof], .045, 5, 'metal', F)
    for q in (1, 2, 3, 4): r, z = prof[q]; m.tube([(r * 1.015 * math.cos(math.tau * i / 12), r * 1.015 * math.sin(math.tau * i / 12), z) for i in range(12)], .05, 5, 'gold' if q in (1, 4) else 'metal', BRASS if q in (1, 4) else F, closed=True)
    m.lathe([(R * .26, 0), (R * .24, .2), (.3, .3), (.12, .5), (.06, .9), (0, 1.0)], 12, 0, 0, 3.78, 'gold', BRASS); m.pillow(1.5, .9, .12, .16, 3, 2, m=M.Translation((-1.9, .7, 2.15)) @ Euler((math.radians(-36), 0, 0)).to_matrix().to_4x4()); m.pillow(1.3, .8, .12, .16, 3, 2, m=M.Translation((2.0, .7, 2.15)) @ Euler((math.radians(-36), 0, 0)).to_matrix().to_4x4())
    with m.at(0, -R - .05, 0): m.box(1.4, .4, .75, 0, .05, 0, 'stone', STONE, bev=.03); m.door(1.0, 1.85, 0, -.14, 0, col=F, frame=BRASS)
    for x in (-2.0, 2.0): m.box(1.4, .5, .42, x, -D / 2 - .7, 0, 'stone', STONEL, bev=.05); plants(m, x - .6, x + .6, -D / 2 - .72, .42, 5, .3, hexc('d8523a')); m.lantern(x * .45, -R - .35, 1.7)
    m.mark('work', -1.4, -D / 2 - 1.6, 0); m.mark('work', 1.5, -D / 2 - 1.6, 0); m.mark('grow', 0, 0, 1.8, 3.2)

# ============ FISHING HUT ON THE LAKE ============
def hole(m, x, y, r=.55): m.lathe([(r * 1.35, 0), (r * 1.25, .1), (r * 1.02, .12), (r, .02)], 14, x, y, 0, 'snow', SNOW, wob=.12, sharp=70, cap=False, extra=0); m.lathe([(0, .02), (r * 1.02, .021)][::-1], 14, x, y, 0, 'plain', (.02, .09, .14), cap=False)
def rod(m, x, y, tx, ty): m.log((x, y, 0), (x, y, .5), .04, 5, col=WOODD); m.tube([(x, y, .45), (lerp_(x, tx, .5), lerp_(y, ty, .5), .95), (tx, ty, 1.05)], [.025, .018, .01], 5, 'wood', WOODL); m.tube([(tx, ty, 1.04), (tx, ty, .03)], .006, 3, 'straw', CREAM)
@model('fishery1')
def _(m):
    L, D, h = 2.6, 2.2, 1.75; B = hexc('4a7d8c')
    with m.at(-.6, .7, .12): m.box(L + .5, D + .5, .14, 0, 0, -.12, col=WOODD, bev=.03, cut=.8); plank_walls(m, L, D, h, B, gable=1.05); gable_roof(m, L, D / 2, 1.05, h, hexc('6d5a4a'), over=.3, rows=4); m.door(.75, 1.4, .45, -D / 2 - .02, 0, col=WOODR); m.window(.55, .55, -.6, -D / 2 - .04, .7); m.window(.55, .55, L / 2 + .06, 0, .7, 90); m.window(.5, .5, -L / 2 - .06, 0, .7, -90)
    with m.at(-1.3, 1.2, h + .6), m.one(): m.lathe([(.12, 0), (.12, 1.1), (.2, 1.2)], 8, col=IRON); m.mark('smoke', 0, 0, 1.4, .3)
    hole(m, 1.0, -1.5); rod(m, 1.9, -1.0, 1.05, -1.45); hole(m, -.9, -1.7, .45); rod(m, -1.7, -1.4, -.95, -1.65); fish_rack(m, 1.9, .8, 78, 4); m.barrel(1.1, -.3, r=.24, h=.55); m.mark('work', 1.9, -1.9, 0); m.mark('work', -.2, -2.1, 0); m.mark('door', 0, -2.4, 0); m.lantern(.9, -.6, 1.5)
@model('fishery2')
def _(m):
    L, D, h = 3.3, 2.6, 1.95; B = hexc('4a7d8c')
    with m.at(-.6, .8, .14): m.box(L + .6, D + .6, .16, 0, 0, -.14, col=WOODD, bev=.03, cut=.8); plank_walls(m, L, D, h, B, gable=1.3, trim=CREAM); gable_roof(m, L, D / 2, 1.3, h, hexc('6d5a4a'), over=.36, rows=4); m.door(.85, 1.5, .8, -D / 2 - .02, 0, col=WOODR, frame=CREAM); m.window(.8, .62, -.6, -D / 2 - .04, .75, frame=CREAM); m.window(.6, .6, L / 2 + .06, 0, .75, 90, frame=CREAM); m.window(.6, .6, -L / 2 - .06, 0, .75, -90, frame=CREAM); chimney(m, -1.0, .6, h + .2, 1.5, .48)
    for i in range(7): m.box(.34, 1.5, .08, -2.9 + i * .37 + .3, -1.35, .16, col=mix(WOOD, WOODD, rnd.random() * .4), bev=.015, axis=1)
    hole(m, 1.3, -1.7, .65); rod(m, 2.2, -1.2, 1.35, -1.65); rod(m, 1.7, -2.6, 1.35, -1.8); hole(m, -1.6, -2.7, .5); rod(m, -2.2, -2.0, -1.65, -2.65); fish_rack(m, 2.4, .8, 78, 6); m.barrel(1.0, -.6, r=.26, h=.6); m.crate(1.5, -.35, 0, .5, 12); m.mark('work', .4, -2.4, 0); m.mark('work', -.7, -3.0, 0); m.mark('door', .3, -2.4, 0); m.lantern(.7, -.85, 1.6)
@model('fishery3')
def _(m):
    L, D, h = 3.8, 2.9, 2.1; B = hexc('4a7d8c')
    with m.at(-.6, .9, .16): m.box(L + .7, D + .7, .2, 0, 0, -.18, 'stone', STONED, bev=.05, cut=.9); plank_walls(m, L, D, h, B, gable=1.5, trim=CREAM); gable_roof(m, L, D / 2, 1.5, h, hexc('6d5a4a'), over=.42, rows=5, snow=.32); m.door(.95, 1.55, .0, -D / 2 - .02, 0, col=WOODR, frame=CREAM); [m.window(.7, .66, x, -D / 2 - .04, .75, frame=CREAM) for x in (-1.25, 1.25)]; [m.window(.66, .64, s_ * (L / 2 + .06), 0, .8, 90 * s_, frame=CREAM) for s_ in (-1, 1)]; chimney(m, -1.2, .6, h + .3, 1.7, .52)
    with m.at(-.6, -.75, h + .9), m.one(): m.ball(.42, 0, 0, 0, 2, sx=1.35, sy=.3, sz=.62, mat='gold', col=COPPER, sharp=80); m.put([(.5, 0, 0), (.95, 0, .3), (.82, 0, 0), (.95, 0, -.3)], [(0, 1, 2, 3)], None, 'gold', COPPER)
    for i in range(12): m.box(.34, 1.6, .09, -2.8 + i * .37, -1.45, .16, col=mix(WOOD, WOODD, rnd.random() * .4), bev=.015, axis=1)
    [m.log((x, -2.2, -.2), (x, -2.2, .75), .09, 7, col=WOODD) for x in (-2.8, -1.0, 1.2)]; hole(m, 2.3, -2.0, .8); rod(m, 3.2, -1.4, 2.4, -1.9); rod(m, 1.5, -2.9, 2.2, -2.1); hole(m, -.4, -3.0, .55); fish_rack(m, 2.7, .7, 82, 7)
    with m.at(-2.6, -2.9, .1, 100), m.one(): m.sheet([[(w * math.sin(t), y, .5 * h_ - .45 * h_ * math.cos(t)) for t in [-1.25, -.75, -.3, .3, .75, 1.25]] for y, w, h_ in ((-1.35, .05, 1.35), (-1.0, .38, 1.1), (-.3, .6, 1.0), (.5, .6, 1.0), (1.1, .5, 1.05))], mat='wood', col=hexc('b8402f'), sharp=60); m.box(.9, .22, .05, 0, .3, .34, col=WOODL, bev=.01)
    m.barrel(1.35, -.7); m.mark('work', .7, -2.9, 0); m.mark('work', -1.4, -2.7, 0); m.mark('door', -.6, -2.9, 0); m.lantern(.3, -.85, 1.7)

# ============ AURORA BEACON ============
def beacon(m, st):
    G = BRASS; stones_ring(m, 4.0, .4, 24, 0, 1.1, STONEL); stones_ring(m, 3.2, .4, 20, .36, 1.0, STONEL, off=8); m.lathe([(2.5, 0), (2.5, .76)], 20, mat='stone', col=STONE)
    [m.box(.6, .6, .9, *pol(a, 3.55), .3, 'stone', STONEL, bev=.08, rz=a) for a, i in ring(6, 30)]; h = [1.4, 4.4, 6.4, 6.4][st - 1]
    m.lathe([(1.9, 0), (1.85, .3), (1.62, .5)] + [(1.62 - .5 * (z / 6.4), z) for z in [q * h / 6 for q in range(1, 7)] if z > .6], 16, 0, 0, .74, 'brick', STONEL, sharp=30); [m.box(.3, .3, h, *pol(a, 1.62 - .22), .76, 'stone', STONE, bev=.05, rz=a, cut=.9, ry=-4.4) for a, i in ring(8, 22)] if st > 1 else None
    with m.at(0, 0, .74): m.door(.95, 1.5, 0, -1.82, 0, col=hexc('2f7f82'))
    if st in (1, 2):                                                  # scaffold and stone blocks
        for a, i in ring(8, 22): m.log((*pol(a, 2.35), .7), (*pol(a, 2.3), h + 2.0), .07, 6, col=WOODD)
        for z in (h * .55 + .9, h + .9):
            for a, i in ring(8, 22): m.beam((*pol(a, 2.33), z), (*pol(a + 45, 2.33), z), .08); m.box(.8, 1.75, .06, *pol(a + 22.5, 1.98), z + .04, col=mix(WOOD, WOODD, rnd.random() * .5), bev=.012, rz=a + 22.5, axis=1)
        [m.box(.62, .42, .36, x, y, z, 'stone', STONEL, bev=.05, rz=r_) for x, y, z, r_ in ((3.6, -2.4, 0, 10), (4.2, -2.1, 0, -20), (3.85, -2.3, .36, 30), (-3.9, -2.2, 0, 15))]
    if st >= 3:
        z = h + .7; m.lathe([(1.15, 0), (1.75, .3), (1.8, .36), (1.8, .5), (1.7, .56)], 18, 0, 0, z, 'stone', STONEL, sharp=30); [m.box(.1, .1, .6, *pol(a, 1.68), z + .55, 'gold', G, bev=.015) for a, i in ring(14)]; m.tube([(*pol(360 * j / 28, 1.68), z + 1.15) for j in range(28)], .05, 6, 'gold', G, closed=True); z += .56
        for a, i in ring(4, 45): m.tube([(*pol(a, r), z + q) for r, q in ((.95, 0), (1.3, .7), (1.38, 1.5), (1.2, 2.3), (.75, 2.95), (.3, 3.2))], .09, 7, 'gold', G)
        for k_, (r, t) in enumerate(((1.5, 24), (1.34, -32))): m.tube([M.Rotation(math.radians(t), 4, 'X') @ V((r * math.cos(q), r * math.sin(q), 0)) + V((0, 0, z + 1.55)) for q in [math.tau * j / 32 for j in range(32)]], .055, 6, 'gold', G, closed=True)
        m.lathe([(.5, 0), (.34, .3), (.42, .55)], 10, 0, 0, z, 'gold', COPPER); m.lathe([(.34, 0), (.3, .2), (.05, .9), (0, 1.0)], 8, 0, 0, z + 3.15, 'gold', G)
        if st == 4: m.lathe([(0, 0), (.52, .5), (.66, .95), (.5, 1.55), (0, 2.2)], 6, 0, 0, z + .55, 'ice', hexc('9ff5d8'), sharp=15, extra=1); [m.lathe([(0, 0), (.16, .2), (0, .75)], 5, *pol(a, .55), z + .5, 'ice', hexc('b8ffe8'), sharp=15, rx=0) for a, i in ring(5, 10)]
        m.mark('lens', 0, 0, z + 1.55); [m.window(.4, .7, *pol(a, 1.42), 2.6, a + 90, cross=False, sill=False) for a in (-90, 0, 180, 90)]; [m.window(.36, .6, *pol(a, 1.25), 4.6, a + 90, cross=False, sill=False) for a in (-45, 45, 135, 225)]
        for a in (-50, -130): 
            with m.at(*pol(a, 3.55), 1.2), m.one(): m.lathe([(.12, 0), (.1, .4), (.36, .7), (.38, .78), (.28, .76), (.1, .55)], 11, col=IRON, cap=False); m.lathe([(.3, 0), (.2, .12), (0, .2)], 9, 0, 0, .72, 'fire', GLOW, wob=.2, extra=1, cap=False); m.mark('bowl', 0, 0, .85, .3)
    m.mark('door', 0, -4.6, 0); m.mark('work', 2.2, -4.2, 0); m.mark('work', -2.2, -4.3, 0)
for i in range(1, 5): ALL[f'beacon{i}'] = ((lambda st: lambda m: beacon(m, st))(i), dict(reach=2.6))

# ============ SMALL THINGS ============
@model('plot')
def _(m):
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): m.box(.13, .13, .75, a * 2.3, b * 1.8, -.1, col=WOODL, bev=.02, taper=.3); m.snowbun(a * 2.3, b * 1.8, .62, .1, h=.07, seg=6)
    for a, b in (((-2.3, -1.8), (2.3, -1.8)), ((2.3, -1.8), (2.3, 1.8)), ((2.3, 1.8), (-2.3, 1.8)), ((-2.3, 1.8), (-2.3, -1.8))): m.tube([(lerp_(a[0], b[0], t), lerp_(a[1], b[1], t), .5 - .16 * math.sin(math.pi * t)) for t in [i / 8 for i in range(9)]], .025, 4, 'straw', CREAM)
    with m.at(0, -1.8, 0), m.one(): m.box(.09, .09, .85, 0, 0, -.1, col=WOODD, bev=.015); m.box(.7, .07, .46, 0, -.03, .62, col=WOODL, bev=.03, axis=0); [m.box(a, .03, b, x, -.08, z, 'plain', WOODD, bev=.006, base=False) for a, b, x, z in ((.3, .07, 0, .85), (.07, .3, 0, .85))]; m.snowbun(0, -.03, 1.07, .34, .06, .06, 7)
@model('lamppost')
def _(m): m.lathe([(.2, 0), (.16, .1), (.07, .16), (.055, 2.3), (.08, 2.36)], 8, col=IRON); m.beam((0, 0, 2.3), (0, -.36, 2.42), .05, mat='metal', col=IRON); m.lantern(0, -.36, 1.92, 1.25, hang=False); m.snowbun(0, -.36, 2.33, .16, h=.09, seg=7)
@model('palisade')
def _(m):
    for i in range(10): h = 2.1 + .35 * rnd.random(); x = -1.62 + i * .36; m.lathe([(.18, -.2), (.18, h - .3), (.03, h)], 7, x, .04 * (-1) ** i, 0, 'wood', mix(WOOD, WOODD, rnd.random() * .7), wob=.08, ry=(rnd.random() - .5) * 3); m.snowbun(x, 0, h - .22, .14, h=.12, seg=6)
    [m.beam((-1.8, .22, z), (1.8, .22, z), .12) for z in (.6, 1.5)]
@model('gate')
def _(m):
    for s_ in (-1, 1): m.log((s_ * 2.1, 0, -.2), (s_ * 2.05, 0, 4.4), .24, 9, col=WOODD); m.snowbun(s_ * 2.05, 0, 4.38, .26, h=.14); m.lantern(s_ * 2.1, -.62, 2.5, 1.3); m.beam((s_ * 2.05, 0, 3.0), (s_ * 1.2, 0, 3.75), .14)
    m.log((-2.8, 0, 3.85), (2.8, 0, 3.85), .19, 8, col=WOODD); m.box(2.9, .14, .85, 0, -.1, 2.75, col=WOODL, bev=.06, cut=.8, axis=0); m.box(2.7, .03, .06, 0, -.19, 2.86, 'gold', BRASS, bev=0); m.box(2.7, .03, .06, 0, -.19, 3.42, 'gold', BRASS, bev=0); [m.tube([(x, 0, 3.8), (x, -.1, 3.55)], .025, 4, 'metal', IRON) for x in (-1.1, 1.1)]; m.pillow(5.4, .4, .2, .14, 7, 2, m=M.Translation((0, 0, 4.02)))
    with m.at(0, -.2, 2.98), m.one(): m.lathe([(0, 0), (.16, .1), (.1, .28), (0, .44)], 7, 0, -.02, -.02, 'fire', GLOW, extra=1); [m.box(.5, .03, .05, s_ * .55, 0, .16, 'gold', BRASS, bev=0) for s_ in (-1, 1)]
@model('sledge')
def _(m): sled(m, 0, 0)
@model('bench')
def _(m): m.log((-.9, 0, .24), (.9, 0, .24), .22, 9, col=WOOD); m.snowbun(-.5, 0, .42, .3, .15, .06, 8)
@model('campfire')
def _(m): [m.ball(.16, *pol(a, .55), .05, 1, mat='stone', col=STONED, rough=.3, sharp=30) for a, i in ring(9)]; [m.log((*pol(a, .42), .05), (*pol(a + 180, .1), .5), .06, 6, col=WOODD) for a, i in ring(5)]; m.lathe([(.4, 0), (.25, .14), (0, .22)], 9, mat='fire', col=GLOW, wob=.3, extra=1); m.mark('fire', 0, 0, .2, .42)
@model('snowman')
def _(m):
    [m.ball(r, 0, 0, z, 2, mat='snow', col=SNOW, rough=.05, sharp=80, extra=0) for r, z in ((.5, .42), (.36, 1.08), (.26, 1.56))]; m.lathe([(.05, 0), (0, .3)], 6, 0, -.24, 1.56, 'plain', hexc('e07b2e'), rx=95); [m.ball(.035, s_ * .1, -.235, 1.64, 1, mat='coal', col=(.05, .05, .06)) for s_ in (-1, 1)]; [m.ball(.04, 0, -.36 + .02 * i, 1.0 + i * .15, 1, mat='coal', col=(.05, .05, .06)) for i in range(2)]
    m.lathe([(.3, 0), (.3, .03), (.19, .04), (.18, .28), (0, .29)], 12, 0, .02, 1.76, 'wood', hexc('3a3340')); m.lathe([(.27, -.05), (.3, 0), (.27, .07)], 12, 0, 0, 1.36, 'cloth', RED, cap=False); [m.log((s_ * .3, 0, 1.12), (s_ * .85, -.05, 1.42), .025, 5, col=WOODD) for s_ in (-1, 1)]
@model('stump')
def _(m): m.lathe([(.36, -.1), (.29, .08), (.26, .38), (.22, .42)], 10, mat='wood', col=WOOD, wob=.12); m.snowbun(.02, 0, .4, .22, h=.12)
@model('logs')
def _(m): m.woodpile(0, 0, 0, 2.4, 5, .19)
@model('supplies')
def _(m): m.crate(0, 0, 0, .75, 12); m.crate(.85, .15, 0, .6, -14); m.crate(.1, .05, .75, .5, 30); m.barrel(-.7, .2); sack(m, .4, -.6)
@model('well')
def _(m):
    stones_ring(m, .85, .3, 12, 0, .28, STONE); stones_ring(m, .85, .3, 12, .28, .28, STONEL, off=15); m.lathe([(0, 0), (.6, .001)][::-1], 14, 0, 0, .45, 'plain', (.02, .06, .1), cap=False); [m.box(.13, .13, 1.7, s_ * .72, 0, .3, col=WOODD, bev=.02) for s_ in (-1, 1)]; m.log((-.8, 0, 1.45), (.8, 0, 1.45), .08, 7, col=WOOD); m.tube([(0, 0, 1.4), (0, 0, .95)], .018, 4, 'straw', CREAM); m.lathe([(.12, 0), (.16, .26), (.14, .26)], 9, 0, 0, .7, 'wood', WOOD)
    with m.at(0, 0, 1.95): gable_roof(m, 1.6, .6, .5, 0, ROOFR, over=.15, rows=3, snow=.18, ends=False, board=.05)
@model('board')
def _(m): [m.box(.12, .12, 1.7, s_ * .75, 0, -.1, col=WOODD, bev=.02) for s_ in (-1, 1)]; m.box(1.5, .08, .85, 0, 0, .65, col=WOOD, bev=.02, axis=0); [m.box(w, .015, h, x, -.05, z, 'plain', c, bev=0, ry=r_) for w, h, x, z, r_, c in ((.34, .42, -.45, .8, 4, CREAM), (.3, .36, .0, .88, -5, hexc('f2e6cc')), (.36, .3, .45, .8, 3, CREAM))]; m.pillow(1.8, .34, .14, .1, 4, 2, m=M.Translation((0, 0, 1.56)))
@model('crystal')
def _(m): [m.lathe([(0, -.1), (r, .1), (r * .8, h * .75), (0, h)], 6, x, y, 0, 'ice', hexc('ffc46b'), rx=rx, ry=ry, sharp=15, extra=1) for r, h, x, y, rx, ry in ((.2, 1.0, 0, 0, 0, 5), (.14, .7, .22, .05, -8, 24), (.12, .6, -.2, .06, -10, -26), (.1, .45, .05, -.2, 28, 4))]
@model('gift')
def _(m): m.box(.62, .62, .5, 0, 0, 0, 'plain', RED, bev=.05); m.box(.66, .66, .16, 0, 0, .46, 'plain', mix(RED, (0, 0, 0), .15), bev=.04); [m.box(a, b, .64, 0, 0, 0, 'gold', BRASS, bev=.01) for a, b in ((.12, .68), (.68, .12))]; [m.tube([(0, 0, .62), (s_ * .16, 0, .82), (s_ * .3, 0, .74), (s_ * .1, 0, .62)], .035, 5, 'gold', BRASS) for s_ in (-1, 1)]
@model('grave')
def _(m): m.box(.62, .18, .85, 0, 0, -.1, 'stone', STONEL, bev=.07); m.snowbun(0, 0, .72, .32, .14, .1, 8); [m.ball(.12, *pol(a, .5), .02, 1, mat='stone', col=STONED, rough=.3, sharp=30) for a in (200, 240, 300, 340)]; m.lathe([(.07, 0), (.08, .14), (.05, .2)], 7, .0, -.35, 0, 'window', GLOW, extra=1); m.mark('lamp', 0, -.35, .12)
@model('bush')
def _(m): 
    for i in range(16): a = rnd.random() * 6.3; q = .35 + rnd.random() * .4; m.tube([(0.05 * math.cos(a), .05 * math.sin(a), -.05), (q * .5 * math.cos(a), q * .5 * math.sin(a), .35), (q * math.cos(a + .3), q * math.sin(a + .3), .62 + rnd.random() * .3)], [.025, .018, .006], 4, 'wood', WOODD)
    m.snowbun(0, 0, .3, .4, h=.22); [m.ball(.035, *pol(rnd.random() * 360, .3 + rnd.random() * .3), .4 + rnd.random() * .3, 1, mat='plain', col=RED) for _ in range(8)]
@model('deadtree')
def _(m):
    def br(p, d, l, r, n): q = p + d * l; m.tube([p, p.lerp(q, .5) + V((nz(l, r), nz(r, l), 0)) * .08 * l, q], [r, r * .85, r * .62], 6, 'wood', hexc('5a4a44')); [br(q, (d + V((rnd.random() - .5, rnd.random() - .5, rnd.random() * .5 - .05)) * 1.5).normalized(), l * .68, r * .6, n - 1) for _ in range(2 + (n > 2))] if n else m.snowbun(q.x, q.y, q.z - .02, .09, h=.05, seg=5)
    br(V((0, 0, -.2)), V((.05, .03, 1)).normalized(), 1.5, .17, 3)
def mountains(m, faces=14000):
    """the ring of summits made by art/peaks.py, simplified so that the triangles follow the ridges; its picture (js/peaks.js) carries the fine relief"""
    import numpy as np, bpy, os
    m.scale = 82; h = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'peaks.npy')); h = h[::2]; h[:, 0] = h[:, -1] = -1; NU, NV = h.shape; A = np.arange(NU) / NU * math.tau; RR = np.linspace(106, 386, NV); X, Y = np.outer(np.cos(A), RR), np.outer(np.sin(A), RR); h = h - 1.2
    me = bpy.data.meshes.new('mt'); I, J = np.meshgrid(np.arange(NU), np.arange(NV - 1), indexing='ij'); I2 = (I + 1) % NU; F = np.stack([I * NV + J, I * NV + J + 1, I2 * NV + J + 1, I2 * NV + J], -1).reshape(-1, 4); me.from_pydata(np.stack([X, Y, h], -1).reshape(-1, 3).tolist(), [], F.tolist()); ob = bpy.data.objects.new('mt', me); bpy.context.collection.objects.link(ob); md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = faces / (len(F) * 2); md.use_collapse_triangulate = True; bpy.context.view_layer.update(); e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); v = [tuple(q.co) for q in e.vertices]; f, uv = [], []
    for q in e.polygons:                           # where on the picture: around the ring and outwards, both times 100
        w = [(math.atan2(v[i][1], v[i][0]) / math.tau % 1, (math.hypot(v[i][0], v[i][1]) - 106) / 280) for i in q.vertices]; far = max(u for u, _ in w) - min(u for u, _ in w) > .5; f.append(tuple(q.vertices)); uv.append([((u + (1 if far and u < .5 else 0)) * 100, k * 100) for u, k in w])
    m.put(v, f, uv, 'stone', hexc('5a6684'), sharp=180, extra=1)
ALL['mountains'] = (mountains, dict(ground=False, ao=0, reach=1))
