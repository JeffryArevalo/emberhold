# Bigger building blocks shared by the models: whole houses, roofs, chimneys, trees, stones.
from kit import *

def ring(n, a0=0): return [(a0 + 360 * i / n, i) for i in range(n)]
def pol(a, r): return r * math.cos(math.radians(a)), r * math.sin(math.radians(a))

def stones_ring(m, R, h, n, z=0, d=.7, col=STONE, bev=.06, var=.13, off=0, mat='stone', gap=.03):
    """a round course of cut stones"""
    for a, i in ring(n, off):
        x, y = pol(a, R - d / 2); w = math.tau * R / n - gap; b = m.box(d, w, h * (.96 + .08 * rnd.random()), x, y, z, mat, col, bev=bev, rz=a, var=var, taper=.02, axis=1)

def chimney(m, x, y, z, h=1.6, w=.62, col=STONE, pot=True, smoke=.5):
    with m.at(x, y, z), m.one():
        m.box(w, w, h, mat='brick', col=col, bev=.05, cut=.6, axis=0); m.box(w * 1.28, w * 1.28, .16, 0, 0, h - .02, 'stone', mix(col, STONEL, .3), bev=.05)
        if pot: m.lathe([(w * .3, 0), (w * .34, .1), (w * .27, .36), (w * .31, .42), (w * .22, .42), (w * .2, .3)], 9, 0, 0, h + .12, 'metal', IRON, cap=False)
        m.pillow(w * 1.24, w * 1.24, .15, .12, 3, 3, m=M.Translation((0, 0, h + .13)))
        m.mark('smoke', 0, 0, h + (.6 if pot else .2), smoke)

def gable_roof(m, L, W, H, z, col=WOODR, over=.42, rows=5, snow=.3, cover=.93, board=.08, lump=.3, ends=True, mat='wood'):
    """pitched roof, ridge along x; L = length of the house, W = half depth, H = rise. Snow lies on it."""
    w = W + over; h = H * w / W; sl = math.hypot(w, h); an = math.degrees(math.atan2(h, w)); LL = L + 2 * over; z0 = z + H - h
    for sd in (-1, 1):
        for i in range(rows):
            t = (i + .5) / rows; y, zz = sd * w * t, z0 + h * (1 - t); n = V((0, sd * h / sl, w / sl)); p = V((0, y, zz)) + n * (.05 + (.02 if i % 2 else 0)); m.box(LL + (rnd.random() - .5) * .1, sl / rows * 1.12, board, p.x, p.y, p.z, mat, mix(col, WOODD, rnd.random() * .25) if mat == 'wood' else col, bev=.022, rx=-sd * (an - 3), base=False, var=.12, axis=0, cut=1.6)
    if ends:
        for sx in (-1, 1):
            x = sx * (LL / 2 - .02)
            for sd in (-1, 1): m.beam((x, sd * .02, z0 + h + .06), (x, sd * (w + .06), z0 + .02), .1, .2, col=WOODD)
        m.log((-LL / 2 - .14, 0, z0 + h + .03), (LL / 2 + .14, 0, z0 + h + .03), .1, 7, col=WOODD)
    if snow: m.pillow(LL * .99, sl * 2 * cover, snow, .24, 7, 6, bend=m.gable(L, w, h), m=M.Translation((0, 0, z0 + .1)), lump=lump)
    return z0, h, w, sl

def log_walls(m, L, D, h, r=.17, col=WOOD, seg=7, gable=0):
    n = max(2, round(h / (2 * r * .94))); st = h / n; ex = .24
    for i in range(n):
        c = mix(col, WOODD, rnd.random() * .28)
        for sd in (-1, 1): m.log((-L / 2 - ex, sd * D / 2, r * .9 + i * st), (L / 2 + ex, sd * D / 2, r * .9 + i * st), r, seg, col=c); m.log((sd * L / 2, -D / 2 - ex, r * .9 + (i + .5) * st), (sd * L / 2, D / 2 + ex, r * .9 + (i + .5) * st), r, seg, col=c)
    m.box(L - .1, D - .1, h, mat='wood', col=WOODD, bev=0, var=0)
    if gable:
        k = max(2, round(gable / (2 * r)))
        for i in range(k):
            hw = D / 2 * (1 - (i + .25) / k)
            for sd in (-1, 1): m.log((sd * L / 2, -hw, h + r + i * gable / k), (sd * L / 2, hw, h + r + i * gable / k), r * .96, seg, col=mix(col, WOODD, rnd.random() * .25))
        m.put([(-L / 2 + .05, -D / 2, h), (-L / 2 + .05, D / 2, h), (-L / 2 + .05, 0, h + gable), (L / 2 - .05, -D / 2, h), (L / 2 - .05, D / 2, h), (L / 2 - .05, 0, h + gable)], [(0, 2, 1), (3, 4, 5)], [[(0, 0), (1, 1), (1, 0)], [(0, 0), (1, 0), (1, 1)]], 'wood', WOODD)

def plank_walls(m, L, D, h, col=WOOD, gable=0, w=.34, z=0, trim=WOODD, posts=True, ridge='x'):
    m.box(L - .12, D - .12, h, 0, 0, z, 'wood', WOODD, bev=0, var=0)
    for sd in (-1, 1):
        n = round(L / w)
        for i in range(n): x = -L / 2 + L * (i + .5) / n; m.box(L / n - .015, .09, h, x, sd * D / 2, z, col=mix(col, WOODD, rnd.random() * .22), bev=.016, var=.1, cut=1.)
        n = round(D / w)
        for i in range(n):
            y = -D / 2 + D * (i + .5) / n; g = gable * (1 - abs(y) / (D / 2)) if gable else 0; m.box(.09, D / n - .015, h + g, sd * L / 2, y, z, col=mix(col, WOODD, rnd.random() * .22), bev=.016, var=.1, cut=1.)
    if posts:
        for a in (-1, 1):
            for b in (-1, 1): m.box(.2, .2, h + .06, a * L / 2, b * D / 2, z, col=trim, bev=.03, cut=1.)

def timber_walls(m, L, D, h, z=0, col=CREAM, beam=WOODD, gable=0, bays=(3, 2), cross=True):
    """plaster between dark beams"""
    m.box(L, D, h, 0, 0, z, 'plain', col, bev=0, var=0, cut=.55); t = .17
    for sd in (-1, 1):
        for zz in (z + t / 2, z + h - t / 2): m.beam((-L / 2 - .05, sd * D / 2, zz), (L / 2 + .05, sd * D / 2, zz), t, t, col=beam); m.beam((sd * L / 2, -D / 2 - .05, zz), (sd * L / 2, D / 2 + .05, zz), t, t, col=beam)
        for i in range(bays[0] + 1): x = -L / 2 + L * i / bays[0]; m.box(t, t, h, x, sd * D / 2, z, col=beam, bev=.025)
        for i in range(1, bays[1]): y = -D / 2 + D * i / bays[1]; m.box(t, t, h, sd * L / 2, y, z, col=beam, bev=.025)
        if cross:
            q = L / bays[0]; m.beam((-L / 2 + .05, sd * (D / 2 + .01), z + .1), (-L / 2 + q - .05, sd * (D / 2 + .01), z + h - .1), .12, .12, col=beam); m.beam((L / 2 - .05, sd * (D / 2 + .01), z + .1), (L / 2 - q + .05, sd * (D / 2 + .01), z + h - .1), .12, .12, col=beam)
        if gable:
            x = sd * L / 2; m.put([(x, -D / 2, z + h), (x, D / 2, z + h), (x, 0, z + h + gable), (x, 0, z + h), (x, -D / 4, z + h + gable / 2), (x, D / 4, z + h + gable / 2)], [(0, 3, 4), (3, 1, 5), (3, 5, 2), (3, 2, 4)] if sd > 0 else [(0, 4, 3), (3, 5, 1), (3, 2, 5), (3, 4, 2)], None, 'plain', col)
            m.beam((x, 0, z + h), (x, 0, z + h + gable), t, t, col=beam); m.beam((x, -D / 4, z + h + gable * .42), (x, D / 4, z + h + gable * .42), .13, .13, col=beam)

def stone_walls(m, L, D, h, z=0, col=STONE, quoin=True):
    m.box(L, D, h, 0, 0, z, 'brick', col, bev=.03, var=0, cut=.6)
    if quoin:
        n = max(2, round(h / .42))
        for a in (-1, 1):
            for b in (-1, 1):
                for i in range(n): q = i % 2; m.box(.62 if q else .4, .4 if q else .62, h / n * .95, a * (L / 2 - (.31 if q else .2) + .05), b * (D / 2 - (.2 if q else .31) + .05), z + i * h / n, 'stone', STONEL, bev=.045, var=.12)

def pine(m, h=5.2, r=1.55, tiers=6, seg=11, lean=.12, snow=1.0, col=hexc('2f5d4e'), col2=hexc('4f8a6c'), trunk=True, low=.7, lod=0):
    """snow covered fir: pleated skirts of branches, each with its own load of snow"""
    if trunk: m.log((0, 0, -.2), (lean * .3, 0, h * .45), .17 * h / 5, 6 if lod else 8, col=WOODD, wob=.1, taper=.45)
    sd = rnd.random() * 90
    for t in range(tiers):
        q = t / (tiers - 1); z = low + (h - low) * (q ** .92) * .86; rr = r * (1 - q) ** .82 + .16; th = (h - low) / tiers * (1.75 - .25 * q); n = max(6, round(seg * (1 - .38 * q))); a0 = rnd.random() * 6; ox, oy = lean * q * 1.2 * nz(sd, 3), lean * q * 1.2 * nz(sd, 7)
        tip, mid, top = [], [], []
        for j in range(n * 2):
            a = a0 + math.pi * j / n; lon = j % 2 == 0; w = 1 + .2 * nz(j * 1.7, sd, t); R1 = rr * (w if lon else .66 * w); dz = -th * .2 * (1.2 if lon else .3) + .1 * nz(j, t, sd)
            tip.append((ox + R1 * math.cos(a), oy + R1 * math.sin(a), z + dz)); mid.append((ox + R1 * .55 * math.cos(a), oy + R1 * .55 * math.sin(a), z + th * .34 + (.05 if lon else -.03)))
        ap = (ox * 1.1, oy * 1.1, z + th); N = n * 2; v = tip + mid + [ap] + [(ox, oy, z + th * .12)]; f, uv = [], []
        for j in range(N):
            k = (j + 1) % N; f += [(j, k, N + k, N + j), (N + j, N + k, 2 * N), (k, j, 2 * N + 1)]; uv += [[(j * .3, 0), (j * .3 + .3, 0), (j * .3 + .3, .8), (j * .3, .8)], [(j * .3, .8), (j * .3 + .3, .8), (j * .3 + .15, 1.6)], [(j * .3, 0), (j * .3 + .3, 0), (j * .3, 1)]]
        zt = z
        def shade(p, nn, c, zt=zt, th=th, rr=rr): d = min(1, math.hypot(p.x - ox, p.y - oy) / rr); return mix(mix(col, (0.05, .12, .12), .45), col2, d ** 1.5) if nn.z > -.2 else mix(col, (0.04, .09, .1), .6)
        with m.one():
            m.put(v, f, uv, 'pine', col, sharp=38, extra=lambda p, zt=zt: min(1, max(0, p.z / h)) , vc=shade)
            if snow:
                k0 = .8 * snow; sv, sf = [], []
                for j in range(N):
                    a = a0 + math.pi * j / n; lon = j % 2 == 0; w = .84 + .24 * nz(j * 2.3 + 9, sd, t * 3); T, Md = V(tip[j]), V(mid[j]); base = Md.lerp(T, min(1, k0 * w if lon else k0 * w * .9)); up = V((0, 0, .05 + .1 * (rr / r))); sv.append(tuple(base + V((0, 0, .015)))); sv.append(tuple(base.lerp(Md, .16) + up)); sv.append(tuple(Md.lerp(V(ap), .12) + up * 1.5))
                sv.append((ap[0], ap[1], ap[2] + .1)); c = len(sv) - 1
                for j in range(N): a, b = j * 3, ((j + 1) % N) * 3; sf += [(a, b, b + 1, a + 1), (a + 1, b + 1, b + 2, a + 2), (a + 2, b + 2, c)]
                m.put(sv, sf, None, 'snow', SNOW, sharp=62, extra=.0)

def rock(m, r=1., x=0, y=0, sx=1, sy=1, sz=.8, sub=2, col=STONED, snow=True, rz=0):
    p = m.ball(r, x, y, r * sz * .25, sub, sx, sy, sz, 'stone', col, rough=.42, freq=.9, sharp=32, rz=rz, var=.1)
    if snow:
        v, f = p.v, p.f; keep = []
        for q in f:
            n = (v[q[1]] - v[q[0]]).cross(v[q[2]] - v[q[0]]).normalized()
            if n.z > .58: keep.append(q)
        ids = sorted({i for q in keep for i in q}); at = {i: k for k, i in enumerate(ids)}; cnt = {}
        for q in keep:
            for a, b in zip(q, q[1:] + q[:1]): cnt[(min(a, b), max(a, b))] = cnt.get((min(a, b), max(a, b)), 0) + 1
        rim = {i for e, c in cnt.items() if c == 1 for i in e}; inv = m.tm[-1].inverted(); pts = [inv @ v[i] + V((0, 0, -.02 if i in rim else .1 * r ** .5)) for i in ids]
        if keep: m.put(pts, [tuple(at[i] for i in q) for q in keep], None, 'snow', SNOW, sharp=75, extra=0)

def gear(m, r, x, y, z, th=.12, teeth=12, mat='gold', col=BRASS, spokes=5, **k):
    """toothed wheel looking to -y"""
    with m.at(x, y, z, **k), m.one():
        n = teeth * 4; prof = [r * (1.0 if i % 4 in (0, 1) else .84) for i in range(n)]; ri = r * .62; v, f = [], []
        for s_ in (-1, 1):
            for i in range(n): a = math.tau * (i + (.28 if i % 4 == 0 else -.28 if i % 4 == 1 else 0)) / n; v += [(prof[i] * math.cos(a), s_ * th / 2, prof[i] * math.sin(a)), (ri * math.cos(a), s_ * th / 2, ri * math.sin(a))]
        for i in range(n): a, b = 2 * i, 2 * ((i + 1) % n); c, d = a + 2 * n, b + 2 * n; f += [(a, b, b + 1, a + 1), (d, c, c + 1, d + 1), (b, a, c, d), (a + 1, b + 1, d + 1, c + 1)]
        m.put(v, f, None, mat, col, sharp=30)
        for i in range(spokes): a = math.tau * i / spokes; m.beam((0, 0, 0), (r * .68 * math.cos(a), 0, r * .68 * math.sin(a)), r * .13, th * .7, mat, col)
        m.lathe([(r * .2, -th * .8), (r * .2, th * .8)], 10, 0, 0, 0, mat, col, rx=90)

def sign(m, x, y, z, draw, rz=0, w=.62, h=.5, col=WOODL):
    """board hanging from an iron arm; draw(m) puts the picture on it, looking to -y"""
    with m.at(x, y, z, rz), m.one():
        m.beam((0, .5, .12), (0, -.45, .12), .05, mat='metal', col=IRON); m.box(w, .07, h, 0, 0, -h - .04, col=col, bev=.03, axis=0); m.box(w * 1.1, .1, .07, 0, 0, -.06, col=WOODD, bev=.015); m.snowbun(0, 0, 0, w * .5, .07, .07, 8)
        with m.at(0, -.045, -h / 2 - .04): draw(m)

def flag(m, x, y, z, h=3.2, w=1.1, hh=.7, col=RED, rz=0, tail=True, pole=True):
    with m.at(x, y, z, rz), m.one():
        if pole: m.log((0, 0, 0), (0, 0, h), .05, 6, col=WOODD); m.ball(.09, 0, 0, h + .04, 1, mat='gold', col=BRASS)
        P = [[(.04 + w * i / 6, 0, h - .08 - hh * j / 2 * (1 - .1 * i / 6) - (.1 * hh * (i / 6)) - (0)) for j in range(3)] for i in range(7)]
        if tail: P[-1][1] = (w * .78, 0, P[-1][1][2])
        m.sheet(P, mat='cloth', col=col, sharp=85, extra=lambda p, q=m.tm[-1].inverted(): min(1, max(0, (q @ p).x / w)) * .9, uvs=1)

def heartleaf(m, k=.2, mat='plain', col=RED):
    """the sign of care: a heart growing out of two leaves"""
    pts = [(.0, -.9), (-.55, -.35), (-.95, .2), (-.86, .68), (-.45, .86), (-.12, .7), (0, .42), (.12, .7), (.45, .86), (.86, .68), (.95, .2), (.55, -.35)]; n = len(pts); v = [(x * k, -.02, y * k + .1 * k) for x, y in pts] + [(x * k, .02, y * k + .1 * k) for x, y in pts]
    m.put(v, [tuple(range(n))[::-1]] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], None, mat, col)
    for s_ in (-1, 1): m.put([(0, -.03, -.75 * k), (s_ * .5 * k, -.03, -1.15 * k), (s_ * 1.15 * k, -.03, -.75 * k), (s_ * .55 * k, -.03, -.62 * k)], [(0, 1, 2, 3)[::s_ if s_ > 0 else -1]], None, 'plain', GREEN)

def sack(m, x, y, z=0, r=.26, col=hexc('c9a877'), snow=True):
    with m.one():
        m.ball(r, x, y, z + r * .72, 2, sx=1, sy=.85, sz=1, mat='cloth', col=col, rough=.14, sharp=80, extra=0); m.lathe([(r * .28, 0), (r * .2, .06), (r * .34, .16)], 7, x, y, z + r * 1.6, 'cloth', col, cap=False)
        if snow: m.snowbun(x, y - .02, z + r * 1.42, r * .5, h=.07, seg=7)

def cart(m, x, y, z=0, rz=0, load='coal', snow=False):
    """ore cart on two axles"""
    with m.at(x, y, z, rz), m.one():
        for a in (-.32, .32):
            for b in (-.36, .36): m.lathe([(.17, -.04), (.17, .04)], 11, a, b, .17, 'metal', IRONL, rx=90)
        m.box(1.02, .6, .08, 0, 0, .25, 'metal', IRON, bev=.02); P = [(-.5, -.34), (.5, -.34), (.5, .34), (-.5, .34)]
        v = [(a * .84, b * .84, .33) for a, b in P] + [(a * 1.1, b * 1.12, .86) for a, b in P] + [(a * 1.0, b * 1.0, .86) for a, b in P] + [(a * .78, b * .78, .5) for a, b in P]; f = []
        for i in range(4): j = (i + 1) % 4; f += [(i, j, 4 + j, 4 + i), (4 + i, 4 + j, 8 + j, 8 + i), (8 + i, 8 + j, 12 + j, 12 + i)]
        m.put(v, f + [(12, 13, 14, 15)], None, 'metal', mix(IRON, COPPER, .25), sharp=30)
        for q in (-1, 1): m.beam((-.55, q * .385, .84), (.55, q * .385, .84), .05, mat='metal', col=IRONL)
        if load:
            for i in range(11): m.ball(.12 + .07 * rnd.random(), (rnd.random() - .5) * .78, (rnd.random() - .5) * .46, .76 + .12 * rnd.random(), 1, mat='coal' if load == 'coal' else 'stone', col=hexc('23252e') if load == 'coal' else mix(hexc('8d5a44'), hexc('6d7f97'), rnd.random()), rough=.4, sharp=20)

def rails(m, y0, y1, x=0, gap=.5):
    n = int(abs(y1 - y0) / .5)
    for i in range(n): m.box(gap * 2, .16, .07, x, y0 + (y1 - y0) * (i + .5) / n, .0, col=WOODD, bev=.015)
    for s_ in (-1, 1): m.box(.06, abs(y1 - y0), .09, x + s_ * gap * .5 * 1.44, (y0 + y1) / 2, .06, 'metal', STEEL, bev=.012, axis=1)

def heap(m, x, y, r=.8, n=22, kind='coal', z=0):
    col = lambda: hexc('23252e') if kind == 'coal' else mix(hexc('8d5a44'), hexc('6d7f97'), rnd.random())
    with m.one():
        m.ball(r, x, y, z - .02, 2, sz=.5, mat='coal' if kind == 'coal' else 'stone', col=col(), rough=.3, flat=0, sharp=25)
        for i in range(n): a = rnd.random() * 6.3; q = r * rnd.random() ** .6; m.ball(.1 + .13 * rnd.random(), x + q * math.cos(a), y + q * math.sin(a), z + max(0, r * .48 * (1 - (q / r) ** 1.6)) + .04, 1, mat='coal' if kind == 'coal' else 'stone', col=col(), rough=.4, sharp=20)

def dome_oven(m, x, y, z=0, r=.7):
    with m.at(x, y, z), m.one(): m.lathe([(r * 1.1, 0), (r * 1.1, .4), (r, .44), (r * .98, .7), (r * .75, 1.05), (r * .36, 1.24), (0, 1.28)], 14, mat='brick', col=hexc('a8674a')); m.put([(-.24, -r * 1.02, .5), (.24, -r * 1.02, .5), (.24, -r * .93, .78), (0, -r * .86, .9), (-.24, -r * .93, .78)], [(0, 1, 2, 3, 4)], [[(0, 0), (.5, 0), (.5, .4), (.25, .6), (0, .4)]], 'fire', GLOW, extra=.8); m.mark('mouth', 0, -r - .2, .65)

def antlers(m, x, y, z, k=1):
    with m.at(x, y, z, k=k), m.one():
        m.ball(.13, 0, 0, 0, 1, sz=1.3, mat='plain', col=CREAM)
        for s_ in (-1, 1):
            m.tube([(s_ * .06, 0, .1), (s_ * .3, -.05, .3), (s_ * .5, -.1, .62), (s_ * .44, -.1, .92)], [.045, .042, .035, .012], 5, 'plain', CREAM)
            for a, b in (((s_ * .3, -.05, .3), (s_ * .22, -.14, .56)), ((s_ * .46, -.09, .5), (s_ * .72, -.14, .62)), ((s_ * .5, -.1, .66), (s_ * .68, -.12, .92))): m.tube([a, b], [.034, .01], 5, 'plain', CREAM)

def porch(m, w, d, h, y, col=WOODR, posts=2, snow=.2, x=0):
    """small roof in front of a door, y = wall"""
    for i in range(posts): q = -w / 2 + .12 + (w - .24) * i / (posts - 1); m.box(.14, .14, h, x + q, y - d + .1, 0, col=WOODD, bev=.025)
    m.beam((x - w / 2 - .1, y - d + .1, h), (x + w / 2 + .1, y - d + .1, h), .13, col=WOODD); n = round(w / .4); an = math.degrees(math.atan2(.32, d)); 
    for i in range(n): m.box(w / n + .02, d + .3, .06, x - w / 2 + w * (i + .5) / n, y - d / 2 - .02, h + .2, col=mix(col, WOODD, rnd.random() * .3), bev=.015, rx=an, axis=1)
    if snow: m.pillow(w + .1, d + .24, snow, .18, max(3, int(w / .6)), 3, m=M.Translation((x, y - d / 2 - .04, h + .28)) @ Euler((math.radians(an), 0, 0)).to_matrix().to_4x4())
