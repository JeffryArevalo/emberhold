# All models of the world. Blender: x right, y away from the viewer, z up; the front of a house looks to -y.
from kit import *
from parts import *
ALL = {}
def model(name, **k):
    def deco(fn): ALL[name] = (fn, k); return fn
    return deco

# ============ THE FURNACE: a giant hearth lantern ============
def furnace(m, lv):
    R = [3.1, 3.5, 3.9, 4.2, 4.5, 4.8][lv - 1]; n = [18, 20, 22, 24, 26, 28][lv - 1]; stone = [STONED, STONE, STONE, STONE, STONEL, STONEL][lv - 1]
    # steps
    stones_ring(m, R, .42, n, 0, 1.0, stone); stones_ring(m, R - .72, .42, n - 3, .4, .95, stone, off=7); m.lathe([(R - 1.3, 0), (R - 1.3, .8)], 20, mat='stone', col=STONED)
    r = [1.55, 1.7, 1.85, 1.95, 2.05, 2.15][lv - 1]; z = .8; H = [1.7, 1.8, 1.9, 2.0, 2.1, 2.2][lv - 1]; band = BRASS if lv >= 3 else IRONL
    # fire box of masonry with four mouths
    m.lathe([(r * 1.12, 0), (r * 1.1, .2), (r, .32), (r, H * .5), (r, H - .25), (r * 1.08, H - .12), (r * 1.08, H)], 24, z=z, mat='brick', col=mix(hexc('8a5a48'), stone, .35), sharp=30)
    for q in (.34, H - .3): m.lathe([(r * 1.02, q - .07), (r * 1.05, q - .05), (r * 1.05, q + .05), (r * 1.02, q + .07)], 24, z=z, col=band, mat='gold' if lv >= 3 else 'metal', cap=False)
    for a, i in ring(4, 45):
        with m.at(0, 0, z, rz=a), m.one():
            w, h = .5, .62; pts = [(-w, 0)] + [(-w * math.cos(t), h + w * .85 * math.sin(t)) for t in [math.pi * j / 8 for j in range(9)]] + [(w, 0)]; y = -r - .06
            m.put([(x, y, .32 + zz) for x, zz in pts], [tuple(range(len(pts)))], [[(x + .5, zz) for x, zz in pts]], 'fire', GLOW, extra=1)
            m.tube([(x * 1.12, y - .06, .32 + zz * 1.08) for x, zz in pts], .1, 6, col=IRON if lv < 4 else BRASS, mat='metal' if lv < 4 else 'gold'); m.box(1.5, .5, .14, 0, y - .16, .2, 'metal', IRON)
            for x in (-.25, 0, .25): m.tube([(x, y - .07, .34), (x, y - .07, .32 + h + w * .8 * math.cos(x * 2.4))], .03, 5, col=IRON)
            m.mark('mouth', 0, y - .3, .7)
    z += H; r2 = r * 1.24; m.lathe([(r * 1.05, 0), (r2, .16), (r2 + .06, .22), (r2 + .06, .38), (r2 - .1, .44), (r * .7, .44)], 24, z=z, col=IRON, sharp=30)
    for a, i in ring(16): x, y = pol(a, r2 + .07); m.ball(.05, x, y, z + .3, 1, mat='gold', col=BRASS)
    z += .42; C = [2.7, 3.0, 3.3, 3.6, 3.9, 4.2][lv - 1]; cr = r * 1.0     # cage around the fire
    m.lathe([(cr * .95, 0), (cr * 1.0, .1), (cr * .8, .2)], 20, z=z, mat='gold' if lv > 1 else 'metal', col=BRASS if lv > 1 else IRONL); ribs = [8, 10, 10, 12, 12, 14][lv - 1]
    bul = lambda q: cr * (.9 + .3 * math.sin(math.pi * min(1, q * 1.02)) - .12 * q)
    for a, i in ring(ribs, 11):
        c, sn = math.cos(math.radians(a)), math.sin(math.radians(a)); m.tube([(bul(q) * c, bul(q) * sn, z + .06 + C * q) for q in [j / 7 for j in range(8)]], .075, 6, col=IRON)
    for q in ((.36, .7) if lv > 1 else (.5,)): m.tube([(bul(q) * 1.015 * math.cos(t), bul(q) * 1.015 * math.sin(t), z + .06 + C * q) for t in [math.tau * j / 24 for j in range(24)]], .06, 6, col=BRASS if lv > 1 else IRONL, mat='gold' if lv > 1 else 'metal', closed=True)
    m.lathe([(cr * .86, 0), (cr * .84, C * .05), (cr * .62, C * .12), (cr * .3, C * .16), (0, C * .17)], 18, z=z + .1, mat='fire', col=GLOW, wob=.25, extra=.55); m.mark('core', 0, 0, z + C * .16, round(cr, 2), round(C, 2))
    z += C + .06; d = r * 1.12                                         # iron hood
    m.lathe([(d * .8, -.06), (d, -.02), (d * 1.02, .08), (d * .95, .16), (d * .8, .44), (d * .56, .78), (d * .34, .98), (d * .3, 1.0)], 24, z=z, col=mix(IRON, STEEL, .16), sharp=26)
    for a, i in ring(12, 15): c, sn = math.cos(math.radians(a)), math.sin(math.radians(a)); m.tube([(d * q * c, d * q * sn, z + h) for q, h in ((.98, .17), (.82, .47), (.58, .81), (.36, 1.0))], .045, 5, col=IRONL)
    m.lathe([(d * 1.0, -.05), (d * 1.05, 0), (d * 1.05, .07), (d * 1.0, .1)], 24, z=z, mat='gold' if lv > 2 else 'metal', col=BRASS if lv > 2 else IRONL, cap=False)
    for a, i in ring(8, 22): x, y = pol(a, d * .69); m.box(.26, .1, .16, x, y, z + .62, 'fire', GLOW, bev=0, rz=a + 90, rx=-38, extra=.7, base=False)
    z += .96; s = r * .36; ch = [1.5, 2.0, 2.4, 2.9, 3.3, 3.8][lv - 1]     # stack
    m.lathe([(s * 1.25, -.05), (s * 1.2, .12), (s, .2), (s * .94, ch * .5), (s * .9, ch - .3), (s * 1.18, ch - .12), (s * 1.24, ch), (s * 1.02, ch), (s * .86, ch - .22)], 16, z=z, col=IRON, sharp=30, cap=False)
    m.lathe([(s * .88, 0), (s * .5, .05), (0, .07)], 14, z=z + ch - .34, mat='fire', col=GLOW, extra=1, cap=False)
    for q in [.3, .62] + ([.86] if lv > 3 else []): m.lathe([(s * 1.0, ch * q - .07), (s * 1.09, ch * q - .04), (s * 1.09, ch * q + .04), (s * 1.0, ch * q + .07)], 16, z=z, mat='gold' if lv > 1 else 'metal', col=BRASS if lv > 1 else IRONL, cap=False)
    m.mark('stack', 0, 0, z + ch + .1, round(s, 2)); top = z + ch
    # boilers, pipes and more with every level
    if lv >= 2:
        for a in ((90, 270) if lv < 4 else (0, 90, 180, 270)):
            with m.at(0, 0, .8, rz=a), m.one():
                x = r + .75; hh = 1.5 + .16 * lv; m.lathe([(.5, 0), (.5, .1), (.46, .14), (.46, hh * .5), (.46, hh), (.36, hh + .22), (.12, hh + .32), (0, hh + .34)], 14, x, 0, 0, 'metal', COPPER, sharp=32)
                for q in (.3, hh * .55, hh - .06): m.lathe([(.465, q - .05), (.5, q - .03), (.5, q + .03), (.465, q + .05)], 14, x, 0, 0, 'gold', BRASS, cap=False)
                m.tube([(x, 0, hh + .3), (x, 0, hh + .62), (x - .15, 0, hh + .8), (x - .5, 0, hh + .84), (r * .9, 0, hh + .84)], .1, 7, col=BRASS, mat='gold'); m.lathe([(.19, 0), (.19, .05), (.14, .07), (0, .07)], 12, x + .47, 0, hh * .8, 'gold', BRASS, ry=90); m.lathe([(.14, .0), (0, .001)], 12, x + .545, 0, hh * .8, 'plain', CREAM, ry=90, cap=False)
                m.box(.02, .16, .02, x + .555, .03, hh * .8, 'plain', RED, bev=0, rx=35, base=False)
    if lv >= 3:                                                       # walkway with railing
        zz = .8 + H + .5; rr = r2 + .75
        for a, i in ring(24): x, y = pol(a, rr - .32); m.box(.72, rr * .258, .07, x, y, zz, col=mix(WOOD, WOODD, rnd.random() * .5), bev=.015, rz=a, axis=1)
        for a, i in ring(12): x, y = pol(a, rr - .02); m.tube([(x, y, zz), (x, y, zz + .72)], .035, 5, col=IRON); x2, y2 = pol(a, r2 - .1); m.beam((x2, y2, zz - .45), (x * .97, y * .97, zz), .08, mat='metal', col=IRON)
        for h in (.42, .72): m.tube([(*pol(360 * j / 24, rr - .02), zz + h) for j in range(24)], .032, 5, col=BRASS if h > .5 else IRON, mat='gold' if h > .5 else 'metal', closed=True)
        with m.at(0, 0, 0, rz=-68), m.one():
            for x in (-.22, .22): m.tube([(x, -rr - .5, .3), (x, -rr + .05, zz + .1)], .04, 5, col=IRON)
            for q in range(9): t = (q + .5) / 9; m.tube([(-.22, -rr - .5 + .55 * t, .3 + (zz - .2) * t), (.22, -rr - .5 + .55 * t, .3 + (zz - .2) * t)], .028, 5, col=IRON)
    if lv >= 4:                                                       # four burner posts at the edge of the steps
        for a in (45, 135, 225, 315):
            with m.at(*pol(a, R - .1), .3, rz=a), m.one():
                m.box(.56, .56, .8, mat='stone', col=STONEL, bev=.07); m.lathe([(.2, 0), (.15, .1), (.12, 1.1), (.24, 1.3), (.38, 1.62), (.4, 1.68), (.3, 1.66), (.12, 1.4)], 12, 0, 0, .8, 'metal', IRON, cap=False); m.lathe([(.32, 0), (.2, .12), (0, .2)], 10, 0, 0, 2.38, 'fire', GLOW, wob=.2, extra=1, cap=False); m.mark('bowl', 0, 0, 2.5, .34)
    if lv >= 5:                                                       # brass petals around the fire throw the heat outwards
        zz = .8 + H + .44 + C + .12
        for a, i in ring(12, 0):
            with m.at(0, 0, zz, rz=a), m.one(): P = [[(x * w * .5 + d * .92, y * w, h) for y, w in ((-1, 1), (0, 1), (1, 1))] for x, w, h in ((0, .4, .0), (.9, .46, .2), (1.75, .34, .52), (2.35, .04, .98))]; P = [[(d * .95 + q[0], q[1] * q[2], q[3] + (0 if j == 1 else .07)) for j in range(3) for q in [((0, .3, .7, 1.0)[i2], (-1, 0, 1)[j], (.42, .48, .34, .03)[i2], (0, .1, .36, .8)[i2])]] for i2 in range(4)]; m.sheet(P, mat='gold', col=BRASS, sharp=70); m.sheet([r_[::-1] for r_ in [[(x, y, z_ - .035) for x, y, z_ in r_] for r_ in P]], mat='gold', col=COPPER, sharp=70)
    if lv >= 6:                                                       # crown of the last level
        m.lathe([(s * 1.24, 0), (s * 1.55, .12), (s * 1.6, .3), (s * 1.3, .34), (s * 1.2, .1)], 18, z=top - .16, mat='gold', col=BRASS, cap=False)
        for a, i in ring(8): x, y = pol(a, s * 1.52); m.lathe([(.09, 0), (.1, .1), (.05, .5), (0, .72)], 6, x, y, top + .1, 'gold', BRASS, rx=0); m.ball(.075, x, y, top + .86, 1, mat='gold', col=GLOW)
    # life around the base
    for a in (20, 200) if lv < 3 else (15, 105, 195, 285):
        with m.at(*pol(a, R + .55), 0, rz=a + 90): m.woodpile(0, 0, 0, 1.3, 4, .13, snow=False) if a in (20, 200, 15, 195) else None
        if a in (105, 285):
            with m.at(*pol(a, R + .6), 0), m.one():
                for i in range(12): m.ball(.2 + .12 * rnd.random(), (rnd.random() - .5) * 1.1, (rnd.random() - .5) * .9, .08 + .2 * rnd.random(), 1, mat='coal', col=hexc('23252e'), rough=.4, sharp=20)
for i in range(1, 7): ALL[f'furnace{i}'] = ((lambda lv: lambda m: furnace(m, lv))(i), dict(reach=2.6))

# ============ SHELTER ============
@model('shelter1')
def _(m):
    L, W, H = 4.6, 2.05, 2.9; hide, hide2 = hexc('b98d5c'), hexc('a5794c'); w = W; sl = math.hypot(W, H)
    # hides over crossed poles
    for sd in (-1, 1):
        P = []
        for i in range(9):
            u = -L / 2 + L * i / 8; row = []
            for j in range(7): t = j / 6; sag = .16 * math.sin(math.pi * t) * (1 - .8 * (i % 2 == 0)) ; row.append((u, sd * (W * t - sag * .8), H * (1 - t) - sag * .3 + .03))
            P.append(row if sd > 0 else row[::-1])
        m.sheet(P, mat='cloth', col=hide if sd < 0 else hide2, sharp=80, extra=.05, uvs=1.4, vc=lambda p, n, c: mix(c, hexc('6e4d33'), max(0, 1 - p.z / .7) * .5))
        for i in range(0, 5): u = -L / 2 + L * i / 4; m.beam((u, sd * (W + .06), -.05), (u, -sd * .3, H * 1.0 + .42), .1, col=WOODD)
        for i in range(4): u = -L / 2 + L * (i + .5) / 4; m.beam((u, sd * W * .9, H * .12), (u, sd * (W + .75), 0), .025, mat='straw', col=CREAM); m.box(.07, .07, .3, u, sd * (W + .75), -.05, col=WOODL, bev=.01, rx=sd * 20)
        m.beam((-L / 2, sd * W * .52, H * .5), (L / 2, sd * W * .52, H * .5), .07, col=WOOD)
    m.log((-L / 2 - .35, 0, H + .06), (L / 2 + .35, 0, H + .06), .085, 7, col=WOODD)
    for sd in (-1, 1):                                                # ends
        x = sd * (L / 2 - .04); m.put([(x, -W, 0), (x, W, 0), (x, 0, H), (x, 0, 0), (x, -W * .5, H * .5), (x, W * .5, H * .5)], [(0, 3, 4), (3, 1, 5), (3, 5, 2), (3, 2, 4)] if sd > 0 else [(0, 4, 3), (3, 5, 1), (3, 2, 5), (3, 4, 2)], [[(0, 0), (1, 0), (0, 1)]] * 4, 'cloth', hexc('8f6841'), extra=0)
    # entrance on the long side
    with m.at(0, -W * .7, 0), m.one():
        P = [(-.5, 0), (-.5, 1.1), (-.28, 1.52), (0, 1.64), (.28, 1.52), (.5, 1.1), (.5, 0)]; m.put([(x, -.34 + .0 * z, z) for x, z in P], [tuple(range(7))[::-1]], [[(x + .5, z / 1.6) for x, z in P][::-1]], 'window', GLOW, extra=.8)
        m.put([(x, -.3, z) for x, z in P] + [(x, .9, z) for x, z in P], [(i, i + 1, i + 8, i + 7)[::-1] for i in range(6)], None, 'cloth', hide2, sharp=80)
        m.tube([(x * 1.04, -.34, z * 1.01) for x, z in P], .06, 6, 'wood', WOODD)
        m.sheet([[(-.52, -.38, z), (-.66, -.56, z), (-.86, -.5, z), (-1.0, -.3, z)] for z in (0, .5, 1.0, 1.35)], mat='cloth', col=hexc('c9553c'), sharp=80, extra=.1); m.mark('door', 0, -1, 0); m.mark('pane', 0, -.4, .8, .9)
    m.pillow(L * .96, sl * 1.36, .24, .24, 7, 6, bend=m.gable(L, W, H), m=M.Translation((0, 0, .06)))
    m.lantern(.95, -W - .2, 1.25); m.beam((.95, -W + .1, 0), (.95, -W + .12, 1.75), .08); m.barrel(-1.75, -W - .5); m.crate(-2.4, -W - .25, a=.5, rz=20); m.woodpile(2.1, -W - .62, 0, 1.1, 4, .11)
    with m.at(1.3, .55, H * .7), m.one(): m.tube([(0, 0, -.3), (0, 0, .95)], .11, 8, col=IRON); m.lathe([(.2, 0), (.03, .16)], 8, 0, 0, 1.0, col=IRONL); m.mark('smoke', 0, 0, 1.2, .35)

@model('shelter2')
def _(m):
    L, D, h, rh = 4.7, 3.5, 2.1, 1.75; m.box(L + .5, D + .5, .24, mat='stone', col=STONED, bev=.07, z=-.05); 
    with m.at(0, 0, .16):
        log_walls(m, L, D, h, .165, gable=rh * .9); gable_roof(m, L, D / 2, rh, h + .02, ROOFR); m.door(.86, 1.5, 0, -D / 2 - .14, 0); m.window(.7, .66, -1.45, -D / 2 - .17, .72); m.window(.7, .66, 1.45, -D / 2 - .17, .72); m.window(.62, .6, L / 2 + .17, 0, .78, 90); m.window(.62, .6, -L / 2 - .17, 0, .78, -90); m.window(.7, .62, -.9, D / 2 + .17, .74, 180); m.window(.7, .62, 1.0, D / 2 + .17, .74, 180)
        chimney(m, 1.35, .75, h + .3, 1.95, .62); m.lantern(-.75, -D / 2 - .5, 1.42); m.icicles((-L / 2 - .3, -D / 2 - .48, h - .24), (L / 2 + .3, -D / 2 - .48, h - .24), 13, .4)
        for x in (-.75, .75): m.box(.14, .14, 1.95, x * 1.0, -D / 2 - 1.05, -.1, col=WOODD, bev=.025)      # little porch
        m.beam((-1.05, -D / 2 - 1.05, 1.86), (1.05, -D / 2 - 1.05, 1.86), .13, col=WOODD)
        for i in range(5): m.box(.44, 1.25, .06, -.88 + .44 * i, -D / 2 - .62, 1.98, col=mix(ROOFR, WOODD, rnd.random() * .3), bev=.015, rx=14, axis=1)
        m.pillow(2.15, 1.2, .22, .2, 4, 3, m=M.Translation((0, -D / 2 - .64, 2.06)) @ Euler((math.radians(14), 0, 0)).to_matrix().to_4x4())
        m.box(1.5, .8, .12, 0, -D / 2 - .72, -.16, col=WOOD, bev=.03, axis=0)
    m.woodpile(2.0, -D / 2 - .75, 0, 1.3, 5, .12, rows=3); m.barrel(-2.0, -D / 2 - .65); m.barrel(-2.5, -D / 2 - .3, r=.26, h=.6)

@model('shelter3')
def _(m):
    L, D, h = 5.0, 3.9, 1.9; stone_walls(m, L, D, h, 0, STONE)
    with m.at(0, 0, h): m.box(L + .5, D + .5, .16, col=WOODD, bev=.04, cut=.8); timber_walls(m, L + .3, D + .3, 1.75, .14, gable=1.9, bays=(4, 2))
    z = h + 1.9; gable_roof(m, L + .3, (D + .3) / 2, 1.95, z, ROOFB, over=.5, rows=6, snow=.32)
    m.door(.95, 1.5, 0, -D / 2 - .06, .08, col=ROOFB); m.box(1.7, .9, .2, 0, -D / 2 - .5, -.06, 'stone', STONEL, bev=.05)
    for x in (-1.6, 1.6): m.window(.74, .72, x, -D / 2 - .05, .75, frame=CREAM); m.window(.7, .74, x * .86, -D / 2 - .2, h + .62, frame=WOODD)
    m.window(.62, .8, 0, -D / 2 - .2, h + .6, frame=WOODD)
    for s_ in (-1, 1): m.window(.7, .7, s_ * (L / 2 + .05), -.7, .75, 90 * s_, frame=CREAM); m.window(.66, .74, s_ * (L / 2 + .2), -.75, h + .62, 90 * s_, frame=WOODD); m.window(.66, .74, s_ * (L / 2 + .2), .75, h + .62, 90 * s_, frame=WOODD)
    for x in (-1.4, 1.4): m.window(.7, .7, x, D / 2 + .05, .75, 180, frame=CREAM); m.window(.66, .74, x * .8, D / 2 + .2, h + .62, 180, frame=WOODD)
    with m.at(-1.25, -D / 2 + .35, z + .15):                                  # dormer
        with m.at(0, 0, 0): m.box(1.1, 1.3, 1.0, 0, .3, 0, 'plain', CREAM, bev=.02); m.window(.56, .6, 0, -.37, .22, frame=WOODD, sill=False)
        with m.at(0, .35, .96, rz=90): gable_roof(m, 1.35, .62, .55, 0, ROOFB, over=.16, rows=3, snow=.2, ends=False)
    chimney(m, 1.55, .55, z + .5, 2.2, .72, STONE); chimney(m, -1.9, .9, z + .25, 1.75, .55, STONE)
    m.lantern(-.85, -D / 2 - .42, 1.5); m.lantern(.85, -D / 2 - .42, 1.5); m.icicles((-L / 2 - .5, -D / 2 - .62, z - .34), (L / 2 + .5, -D / 2 - .62, z - .34), 16, .45)
    m.crate(2.3, -D / 2 - .7, a=.55, rz=12); m.barrel(-2.25, -D / 2 - .6)

# ============ SAWMILL ============
def saw(m, r, x, y, z, rz=0, rx=0, ry=0, teeth=18):
    v = [(0, 0, -.02), (0, 0, .02)]; f = []; n = teeth * 2
    for i in range(n): a = math.tau * i / n; q = r if i % 2 == 0 else r * .86; a += .1 if i % 2 == 0 else 0; v += [(q * math.cos(a), q * math.sin(a), -.018), (q * math.cos(a), q * math.sin(a), .018)]
    for i in range(n): a, b = 2 + 2 * i, 2 + 2 * ((i + 1) % n); f += [(0, b, a), (1, a + 1, b + 1), (a, b, b + 1, a + 1)]
    m.put(v, f, None, 'metal', STEEL, sharp=30, m=M.Translation((x, y, z)) @ Euler((math.radians(rx), math.radians(ry), math.radians(rz))).to_matrix().to_4x4()); 
@model('sawmill1')
def _(m):
    L, D, h = 5.0, 3.3, 2.35
    for x in (-L / 2, 0, L / 2):
        for y in (-D / 2, D / 2): m.log((x, y, -.2), (x, y, h + (.5 if y > 0 else 0)), .13, 8, col=WOODD); m.beam((x, y, h * .7), (x + (.5 if x <= 0 else -.5), y, h + .0), .09)
    for y, z in ((-D / 2, h), (D / 2, h + .5)): m.log((-L / 2 - .5, y, z), (L / 2 + .5, y, z), .11, 7, col=WOODD)
    sl = math.hypot(D + .9, .5 * (D + .9) / D); an = math.degrees(math.atan2(.5, D))
    for i in range(12): x = -L / 2 - .45 + (L + .9) * (i + .5) / 12; m.box((L + .9) / 12 - .02, sl, .07, x, 0, h + .36, col=mix(WOOD, WOODD, rnd.random() * .6), bev=.015, rx=an, axis=1, base=False, cut=1.2)
    m.pillow(L + .8, sl * .97, .3, .26, 7, 5, m=M.Translation((0, 0, h + .42)) @ Euler((math.radians(an), 0, 0)).to_matrix().to_4x4())
    for i in range(14): m.box(.3, .07, h + .3, -L / 2 + .18 + i * L / 14.2, D / 2, 0, col=mix(WOOD, WOODD, rnd.random() * .5), bev=.015, cut=1)
    m.box(2.9, .8, .1, -.5, -.35, .72, col=WOODL, bev=.02, axis=0, cut=.8)
    for x in (-1.8, .8):
        for y in (-.65, -.05): m.box(.12, .12, .72, x, y, 0, col=WOODD, bev=.02)
    saw(m, .62, .05, -.35, .84, rx=90); m.log((-2.3, -.35, 1.02), (-.1, -.35, 1.02), .22, 9, col=WOOD); m.woodpile(1.75, .55, 0, 1.5, 5, .17, rows=3, rz=90, snow=False)
    with m.at(1.6, -D / 2 - .85): 
        with m.one(): [m.box(1.9, .3, .07, (i % 2) * .05, -.34 + .34 * j, .08 * i + .1, col=WOODL, bev=.012, var=.12, axis=0) for i in range(5) for j in range(3)]; [m.box(.12, 1.1, .1, x, 0, 0, col=WOODD, bev=.01) for x in (-.7, .7)]
        m.pillow(1.7, 1., .16, .14, 3, 2, m=M.Translation((0, 0, .5)))
    with m.at(-1.9, -D / 2 - .75): m.lathe([(.3, -.05), (.27, .05), (.25, .42), (.2, .45)], 10, mat='wood', col=WOOD, wob=.08); m.beam((.05, 0, .42), (.42, -.1, 1.08), .05, col=WOODL); m.box(.3, .05, .2, .03, 0, .4, 'metal', STEEL, bev=.01, ry=-28); m.mark('work', .1, -.9, 0)
    m.ball(.7, .2, .35, 0, 2, sz=.34, mat='straw', col=hexc('d9b36c'), rough=.2, flat=0); m.mark('work', -.4, -1.4, 0); m.lantern(L / 2 + .02, -D / 2 - .42, 1.6); m.woodpile(-L / 2 - .75, .3, 0, 2.4, 4, .2, rz=90); m.mark('dust', .3, -.35, .9)

# ============ NATURE ============
for i, (h, r, t, s) in enumerate(((5.4, 1.65, 6, 12), (6.6, 1.75, 7, 12), (4.2, 1.45, 5, 11))): ALL[f'pine{i + 1}'] = ((lambda h, r, t, s: lambda m: pine(m, h, r, t, s))(h, r, t, s), dict(reach=1.4, ao=.8))
for i, (h, r, t, s) in enumerate(((5.6, 1.7, 4, 7), (6.8, 1.8, 5, 7))): ALL[f'pinefar{i + 1}'] = ((lambda h, r, t, s: lambda m: pine(m, h, r, t, s, lod=1, trunk=False))(h, r, t, s), dict(reach=1.4, ao=.8))
ALL['rock1'] = (lambda m: rock(m, 1.1, sx=1.2, sy=.9, sz=.8), {}); ALL['rock2'] = (lambda m: (rock(m, .8, sx=1, sy=1.2, sz=1.1), rock(m, .5, .9, .3), rock(m, .35, .3, -.9)), {}); ALL['rock3'] = (lambda m: rock(m, .5, sx=1.2, sz=.7), {})
