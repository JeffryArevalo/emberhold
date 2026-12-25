# The modelling kit of Emberhold. Runs inside Blender. A Model is a list of small bevelled pieces;
# every corner stores place, light direction, color, material, soft shadow (calculated here) and the
# order in which it drops into place when the building goes up.
import bpy, bmesh, math, random, struct, json, contextlib
from mathutils import Vector as V, Matrix as M, Euler, noise
from mathutils.bvhtree import BVHTree

MATS = ['plain', 'wood', 'stone', 'brick', 'metal', 'snow', 'window', 'fire', 'cloth', 'pine', 'ice', 'coat', 'coat2', 'skin', 'hair', 'fur', 'coal', 'glass', 'straw', 'gold', 'leaf']
MAT = {n: i for i, n in enumerate(MATS)}
rnd = random.Random(7)

def hexc(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
def mix(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
def nz(x, y=0, z=0): return noise.noise(V((x, y, z)))

# ---------- colors ----------
WOOD, WOODD, WOODL, WOODR = hexc('9a6238'), hexc('5f3a24'), hexc('c08a52'), hexc('8a4a30')
STONE, STONED, STONEL = hexc('8b929e'), hexc('5c6270'), hexc('b3b9c2')
IRON, IRONL, BRASS, COPPER, STEEL = hexc('3f4450'), hexc('6d7583'), hexc('d9a441'), hexc('c8713f'), hexc('8f9bab')
SNOW, ICE = hexc('f4f8ff'), hexc('a9dcf5')
GLOW, RED, BLUE, GREEN, CREAM, TEAL = hexc('ffb547'), hexc('b8402f'), hexc('3f6fa8'), hexc('5b8f55'), hexc('ead9b8'), hexc('3b8a8c')
ROOFR, ROOFB, ROOFG = hexc('a5432f'), hexc('4a6685'), hexc('51705a')

class Piece:
    __slots__ = ('v', 'f', 'uv', 'mat', 'col', 'part', 'sharp', 'extra', 'order', 'vc')
    def __init__(s, v, f, uv, mat, col, sharp, extra=0): s.v, s.f, s.uv, s.mat, s.col, s.sharp, s.extra = v, f, uv, mat, col, sharp, extra; s.part = None; s.order = None; s.vc = None

class Model:
    def __init__(s, name, ground=True, ao=1.0, reach=2.2, bones=False):
        s.name, s.ground, s.ao, s.reach, s.bones, s.pieces, s.marks, s.tm, s.g, s.bone = name, ground, ao, reach, bones, [], [], [M()], 0, 0; s.pivot = {}; s.scale = 1024
    # ----- where the next pieces go -----
    @contextlib.contextmanager
    def at(s, x=0, y=0, z=0, rz=0, rx=0, ry=0, k=1):
        s.tm.append(s.tm[-1] @ M.Translation((x, y, z)) @ Euler((math.radians(rx), math.radians(ry), math.radians(rz))).to_matrix().to_4x4() @ M.Scale(k, 4)); yield s; s.tm.pop()
    @contextlib.contextmanager
    def one(s):                                    # everything inside drops into place together
        s.g += 1; keep, s.cur = getattr(s, 'cur', None), s.g; yield s; s.cur = keep
    @contextlib.contextmanager
    def on(s, bone): keep, s.bone = s.bone, bone; yield s; s.bone = keep
    def put(s, v, f, uv, mat, col, sharp=40, var=0, extra=0, m=None, vc=None):
        t = s.tm[-1] @ m if m is not None else s.tm[-1]; k = 1 + (rnd.random() * 2 - 1) * var; col = tuple(min(1, c * k) for c in col)
        flip = t.determinant() < 0; p = Piece([t @ V(q) for q in v], [tuple(reversed(q)) for q in f] if flip else f, [list(reversed(u)) for u in uv] if flip and uv else uv, MAT[mat], col, sharp, extra)
        if getattr(s, 'cur', None): p.part = s.cur
        else: s.g += 1; p.part = s.g
        p.order = s.bone; p.vc = vc; s.pieces.append(p); return p
    def mark(s, kind, x=0, y=0, z=0, *more): q = s.tm[-1] @ V((x, y, z)); s.marks.append([kind, round(q.x, 3), round(q.z, 3), round(-q.y, 3), *more])

    # ----- shapes -----
    def bm(s, bm, mat, col, m=None, axis=None, **k):
        """take over a bmesh piece; axis: 0 1 2 = grain direction"""
        bm.normal_update(); vs = [v.co.copy() for v in bm.verts]; bm.verts.index_update(); lo = V([min(v[i] for v in vs) for i in range(3)]); hi = V([max(v[i] for v in vs) for i in range(3)]); d = hi - lo
        a = axis if axis is not None else max(range(3), key=lambda i: d[i]); o = (rnd.random() * 8, rnd.random() * 8); f, uv = [], []
        for q in bm.faces:
            n = [abs(c) for c in q.normal]; b = n.index(max(n)); rest = [i for i in range(3) if i != b]
            if a in rest: u, w = a, [i for i in rest if i != a][0]
            else: u, w = rest
            f.append(tuple(v.index for v in q.verts)); uv.append([(v.co[u] + o[0], v.co[w] + o[1]) for v in q.verts])
        bm.free(); return s.put(vs, f, uv, mat, col, m=m, **k)
    def box(s, w, d, h, x=0, y=0, z=0, mat='wood', col=WOOD, bev=.035, rz=0, rx=0, ry=0, cut=0, var=.09, taper=0, warp=0, base=True, axis=None, **k):
        """box standing on z (base=True) or centered"""
        b = bmesh.new(); bmesh.ops.create_cube(b, size=1)
        for v in b.verts: v.co = V((v.co.x * w, v.co.y * d, v.co.z * h))
        if cut:
            for i, l in enumerate((w, d, h)):
                n = int(l / cut)
                for j in range(1, n): c = V((0, 0, 0)); c[i] = -l / 2 + l * j / n; no = V((0, 0, 0)); no[i] = 1; bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=c, plane_no=no)
        if bev: es = [e for e in b.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .5]; bmesh.ops.bevel(b, geom=es, offset=min(bev, w * .42, d * .42, h * .42), segments=1, affect='EDGES', profile=.5)
        if taper or warp:
            sd = rnd.random() * 99
            for v in b.verts:
                q = 1 - taper * (v.co.z / h + .5); v.co.x *= q; v.co.y *= q
                if warp: v.co += V((nz(sd, v.co.z * .7, v.co.y * .5), nz(v.co.x * .7, sd, v.co.z * .7), nz(v.co.x * .6, v.co.y * .6, sd))) * warp
        t = M.Translation((x, y, z + (h / 2 if base else 0))) @ Euler((math.radians(rx), math.radians(ry), math.radians(rz))).to_matrix().to_4x4(); return s.bm(b, mat, col, t, axis, var=var, **k)
    def beam(s, a, b, w=.16, d=None, mat='wood', col=WOODD, **k):
        """beam from point a to point b"""
        a, b = V(a), V(b); l = (b - a).length; q = (b - a).to_track_quat('X', 'Z').to_matrix().to_4x4(); bb = bmesh.new(); bmesh.ops.create_cube(bb, size=1); d = d or w
        for v in bb.verts: v.co = V((v.co.x * l, v.co.y * w, v.co.z * d))
        bmesh.ops.bevel(bb, geom=bb.edges[:], offset=min(w, d) * .16, segments=1, affect='EDGES', profile=.5); k.setdefault('var', .09); return s.bm(bb, mat, col, M.Translation((a + b) / 2) @ q, 0, **k)
    def lathe(s, prof, seg=16, x=0, y=0, z=0, mat='metal', col=IRON, wob=0, arc=360, sharp=35, rx=0, ry=0, rz=0, cap=True, var=.04, **k):
        """turned shape; prof = [(radius, height), ...] from bottom to top"""
        v, f, uv, sd = [], [], [], rnd.random() * 50; full = arc >= 360; n = seg if full else seg + 1; ln = [0]
        for i in range(1, len(prof)): ln.append(ln[-1] + math.hypot(prof[i][0] - prof[i - 1][0], prof[i][1] - prof[i - 1][1]))
        rm = max(p[0] for p in prof)
        for r, h in prof:
            for j in range(n): a = math.radians(arc) * j / seg; q = r * (1 + wob * nz(math.cos(a) * 1.7 + sd, math.sin(a) * 1.7, h * .8)); v.append((q * math.cos(a), q * math.sin(a), h + (wob * .6 * nz(sd, a * 2, h) if wob else 0)))
        for i in range(len(prof) - 1):
            for j in range(seg):
                a, b = i * n + j, i * n + (j + 1) % n; c, d = b + n, a + n; ua, ub = j / seg * math.radians(arc) * rm, (j + 1) / seg * math.radians(arc) * rm
                if prof[i][0] < 1e-6: f.append((a, c, d)); uv.append([(ua, ln[i]), (ub, ln[i + 1]), (ua, ln[i + 1])])
                elif prof[i + 1][0] < 1e-6: f.append((a, b, c)); uv.append([(ua, ln[i]), (ub, ln[i]), (ub, ln[i + 1])])
                else: f.append((a, b, c, d)); uv.append([(ua, ln[i]), (ub, ln[i]), (ub, ln[i + 1]), (ua, ln[i + 1])])
        if cap and full:
            for i, up in ((0, 0), (len(prof) - 1, 1)):
                if prof[i][0] > 1e-6: r = list(range(i * n, i * n + n)); r = r if up else r[::-1]; f.append(tuple(r)); uv.append([(v[q][0], v[q][1]) for q in r])
        return s.put(v, f, uv, mat, col, sharp=sharp, var=var, m=M.Translation((x, y, z)) @ Euler((math.radians(rx), math.radians(ry), math.radians(rz))).to_matrix().to_4x4(), **k)
    def log(s, a, b, r=.16, seg=9, col=WOOD, end=None, wob=.05, taper=.06, **k):
        """round log between two points with pale cut ends"""
        a, b = V(a), V(b); l = (b - a).length; q = M.Translation(a) @ (b - a).to_track_quat('Z', 'Y').to_matrix().to_4x4(); n = max(1, int(l / 1.1)); sd = rnd.random() * 50; e = r * .14; k.setdefault('var', .08)
        rings = [(r - e, 0), (r, e)] + [(r, e + (l - 2 * e) * i / n) for i in range(1, n)] + [(r * (1 - taper), l - e), (r * (1 - taper) - e, l)]; v, f, uv = [], [], []
        for rr, h in rings:
            for j in range(seg): t = math.tau * j / seg; w = 1 + wob * nz(math.cos(t) * 1.5 + sd, math.sin(t) * 1.5, h * .9); v.append((rr * w * math.cos(t), rr * w * math.sin(t), h))
        for i in range(len(rings) - 1):
            for j in range(seg): p, w = i * seg + j, i * seg + (j + 1) % seg; f.append((p, w, w + seg, p + seg)); uv.append([(rings[i][1], j * r * 6.28 / seg), (rings[i][1], (j + 1) * r * 6.28 / seg), (rings[i + 1][1], (j + 1) * r * 6.28 / seg), (rings[i + 1][1], j * r * 6.28 / seg)])
        pieces = s.put(v, f, uv, 'wood', col, m=q, **k); part = pieces.part; end = end or mix(col, WOODL, .75)
        for i, up in ((0, 0), (len(rings) - 1, 1)): idx = [v[i * seg + j] for j in range(seg)]; fc = tuple(range(seg)); fc = fc if up else fc[::-1]; p = s.put(idx, [fc], [[(idx[t][0] * .4, idx[t][1] * 2.5) for t in fc]], 'wood', end, m=q, var=.05); p.part = part
        return pieces
    def tube(s, pts, r=.08, seg=8, mat='metal', col=IRON, closed=False, caps=True, **k):
        pts = [V(p) for p in pts]; v, f, uv = [], [], []; n = len(pts); up = None; ln = 0
        for i, p in enumerate(pts):
            t = ((pts[(i + 1) % n] - pts[i - 1]) if closed else (pts[min(n - 1, i + 1)] - pts[max(0, i - 1)])).normalized(); up = (up - t * up.dot(t)).normalized() if up else t.orthogonal().normalized(); w = t.cross(up); rr = r[i] if isinstance(r, (list, tuple)) else r
            if i: ln += (p - pts[i - 1]).length
            for j in range(seg): a = math.tau * j / seg; v.append(p + (up * math.cos(a) + w * math.sin(a)) * rr)
            if i or closed:
                b = i - 1 if i else n - 1
                for j in range(seg): j2 = (j + 1) % seg; f.append((b * seg + j, b * seg + j2, i * seg + j2, i * seg + j)); uv.append([(ln - .3, j * .1), (ln - .3, j * .1 + .1), (ln, j * .1 + .1), (ln, j * .1)])
        if caps and not closed: f.append(tuple(range(seg))[::-1]); uv.append([(0, 0)] * seg); f.append(tuple(range((n - 1) * seg, n * seg))); uv.append([(0, 0)] * seg)
        k.setdefault('sharp', 50); return s.put(v, f, uv, mat, col, **k)
    def ball(s, r, x=0, y=0, z=0, sub=2, sx=1, sy=1, sz=1, mat='stone', col=STONE, rough=0, freq=1.2, flat=None, sharp=60, rz=0, rx=0, ry=0, var=.05, seed=None, **k):
        """ball or rock; flat = cut off below this height (share of r)"""
        b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1); sd = seed if seed is not None else rnd.random() * 90
        for v in b.verts:
            q = v.co.normalized(); g = 1 + rough * (nz(q.x * freq + sd, q.y * freq, q.z * freq) + .5 * nz(q.x * freq * 2.3, q.y * freq * 2.3 + sd, q.z * freq * 2.3)); v.co = V((q.x * sx, q.y * sy, q.z * sz)) * r * g
            if flat is not None and v.co.z < flat * r: v.co.z = flat * r
        if flat is not None: bmesh.ops.delete(b, geom=[f for f in b.faces if all(v.co.z <= flat * r + 1e-4 for v in f.verts)], context='FACES')
        return s.bm(b, mat, col, M.Translation((x, y, z)) @ Euler((math.radians(rx), math.radians(ry), math.radians(rz))).to_matrix().to_4x4(), 0, sharp=sharp, var=var, **k)
    def sheet(s, P, wrap=False, mat='snow', col=SNOW, sharp=75, var=0, extra=0, uvs=1, **k):
        """surface through a grid of points"""
        nu, nv = len(P), len(P[0]); v = [p for r in P for p in r]; f, uv = [], []
        for i in range(nu - 1 + (1 if wrap else 0)):
            for j in range(nv - 1): a, b, c, d = i * nv + j, ((i + 1) % nu) * nv + j, ((i + 1) % nu) * nv + j + 1, i * nv + j + 1; f.append((a, b, c, d)); uv.append([(v[q][0] * uvs, v[q][1] * uvs) for q in (a, b, c, d)])
        return s.put(v, f, uv, mat, col, sharp=sharp, var=var, extra=extra, **k)

    def loft(s, rings, seg=12, mat='fur', col=CREAM, sharp=80, cap=True, **k):
        """soft body through cross sections: rings = [(center, rx, rz)] standing across the way from ring to ring"""
        C = [V(r[0]) for r in rings]; v, f, uv = [], [], []; n = len(C); up0 = V((0, 0, 1))
        for i, c in enumerate(C):
            t = (C[min(n - 1, i + 1)] - C[max(0, i - 1)]).normalized(); sd = t.cross(up0 if abs(t.z) < .9 else V((0, -1, 0))).normalized(); sd = -sd if i and sd.dot(last) < 0 else sd; last = sd; u = sd.cross(t)
            for j in range(seg): a = math.tau * j / seg; v.append(c + sd * math.cos(a) * rings[i][1] + u * math.sin(a) * rings[i][2])
        for i in range(n - 1):
            for j in range(seg): p, q = i * seg + j, i * seg + (j + 1) % seg; f.append((p, p + seg, q + seg, q)); uv.append([(i * .2, j * .1), (i * .2 + .2, j * .1), (i * .2 + .2, j * .1 + .1), (i * .2, j * .1 + .1)])
        if cap:
            for i, r in ((0, 1), (n - 1, 0)): o = len(v); d = (C[i] - C[i + 1 if i == 0 else i - 1]).normalized(); v.append(C[i] + d * min(rings[i][1], rings[i][2]) * .55); idx = list(range(i * seg, i * seg + seg)); f += [(idx[j], idx[(j + 1) % seg], o) if r else (idx[(j + 1) % seg], idx[j], o) for j in range(seg)]; uv += [[(0, 0), (0, .1), (.1, 0)]] * seg
        return s.put(v, f, uv, mat, col, sharp=sharp, **k)
    # ----- snow -----
    def pillow(s, lu, lv, T=.28, e=.26, nu=6, nv=4, bend=None, lump=.3, drip=.12, m=None, **k):
        """thick soft slab, lu by lv, bend(u, v, w) puts it on a roof"""
        rim = [1.85, 1.45, .95, .45]; sd = rnd.random() * 99
        def line(L, n): L = L / 2; a = [(-L + e - e * math.sin(t), math.cos(t)) for t in rim]; m_ = [(-L + e + (2 * L - 2 * e) * i / n, 1.) for i in range(n + 1)]; return a + m_ + [(L - e + e * math.sin(t), math.cos(t)) for t in rim[::-1]]
        U, W = line(lu, nu), line(lv, nv); G = []
        for u, fu in U:
            row = []
            for v, fv in W:
                h = fu * fv if fu > 0 and fv > 0 else min(fu, fv) * .55; eg = 1 - min(1, max(0, min(fu, fv))); w = T * h * (1 + lump * (nz(u * .9 + sd, v * .9) + .4 * nz(u * 2.1, v * 2.1 + sd)))
                a = u + math.copysign(eg * drip, u) * nz(v * 1.6 + sd, u * .3) * 1.6; c = v + math.copysign(eg * drip, v) * nz(u * 1.6, sd + v * .3) * 1.9; row.append((bend or (lambda a, c, w: (a, c, w)))(a, c, w))
            G.append(row)
        return s.sheet(G, extra=T, m=m, **k)
    def gable(s, L, W, H, over=.0, **k):
        """bend for a pitched roof: ridge along x, half width W, height H"""
        sl = math.hypot(W, H); c, si = W / sl, H / sl
        def bend(u, v, w):
            r = .28; q = math.sqrt(v * v + r * r) - r; d = v / math.sqrt(v * v + r * r); t = V((c, -si * d)); t.normalize(); return (u, v * c - (-si * d) * w * 1.0 / math.hypot(c, si * d), H - q * si + c / math.hypot(c, si * d) * w)
        return bend
    def snowbun(s, x, y, z, rx=.3, ry=None, h=.12, seg=9, **k):
        """little heap of snow on top of something"""
        ry = ry or rx; sd = rnd.random() * 50; P = []
        for j in range(seg): a = math.tau * j / seg; w = 1 + .14 * nz(math.cos(a) * 1.6 + sd, math.sin(a) * 1.6); P.append([(x + rx * w * q * math.cos(a), y + ry * w * q * math.sin(a), z + h * g) for q, g in ((1.0, -.25), (1.02, .22), (.78, .74), (.4, .97), (0, 1.03))])
        k.setdefault('extra', h); return s.sheet(P, wrap=True, **k)
    def drift(s, pts, w=.5, h=.28, **k):
        """snow blown against a wall along a line of points"""
        P = []; sd = rnd.random() * 50; n = len(pts)
        for i, p in enumerate(pts):
            p = V(p); t = (V(pts[min(n - 1, i + 1)]) - V(pts[max(0, i - 1)])).normalized(); o = V((t.y, -t.x, 0)); g = (.65 + .7 * abs(nz(i * .8 + sd))) * (0.05 if i in (0, n - 1) else 1); P.append([tuple(p + o * (w * a * (0.7 + .3 * g)) + V((0, 0, h * b * g - .03))) for a, b in ((-.25, .9), (.0, 1.), (.28, .72), (.62, .3), (1., 0.))])
        return s.sheet(P, extra=0, **k)
    def icicles(s, a, b, n=8, l=.35, r=.035):
        a, b = V(a), V(b)
        with s.one():
            for i in range(n):
                t = (i + .2 + rnd.random() * .6) / n; p = a.lerp(b, t); q = l * (.35 + rnd.random() * .75); rr = r * (.6 + .6 * rnd.random()); s.lathe([(0, -q), (rr * .45, -q * .5), (rr, 0)], 5, p.x, p.y, p.z, 'ice', ICE, cap=False, sharp=80)

    # ----- parts of houses -----
    def window(s, w=.62, h=.72, x=0, y=0, z=0, rz=0, frame=WOODL, cross=True, sill=True, snow=True, arch=False):
        """window looking to -y"""
        with s.one(), s.at(x, y, z, rz):
            s.put([(-w / 2, -.02, 0), (w / 2, -.02, 0), (w / 2, -.02, h), (-w / 2, -.02, h)], [(0, 1, 2, 3)], [[(0, 0), (1, 0), (1, 1), (0, 1)]], 'window', GLOW, extra=1)
            t = .09
            for a, b, c, d in ((-w / 2 - t / 2, 0, t, h + t), (w / 2 + t / 2, 0, t, h + t)): s.box(c, .12, d, a, -.03, b - t / 2, col=frame, bev=.02)
            s.box(w + 2.6 * t, .15, t * 1.1, 0, -.035, h, col=frame, bev=.02)
            if cross: s.box(.05, .06, h, 0, -.035, 0, col=frame, bev=0); s.box(w, .06, .05, 0, -.035, h * .52, col=frame, bev=0)
            if sill:
                s.box(w + 3.2 * t, .2, .08, 0, -.07, -t * 1.1, col=frame, bev=.02)
                if snow: s.snowbun(0, -.09, -.02, w * .52, .1, .07, 8)
            s.mark('pane', 0, -.05, h / 2, round(w, 2))
    def door(s, w=.85, h=1.5, x=0, y=0, z=0, rz=0, col=WOODR, frame=WOODD, arch=0):
        with s.one(), s.at(x, y, z, rz):
            n = 4
            for i in range(n): s.box(w / n - .01, .1, h, -w / 2 + w * (i + .5) / n, -.02, 0, col=col, bev=.015, var=.12)
            for q in (.28, .74): s.box(w * .96, .05, .12, 0, -.09, h * q, 'metal', IRON, bev=.012)
            s.box(.14, .2, h + .1, -w / 2 - .07, -.03, 0, col=frame, bev=.03); s.box(.14, .2, h + .1, w / 2 + .07, -.03, 0, col=frame, bev=.03); s.box(w + .5, .24, .18, 0, -.04, h + .02, col=frame, bev=.04); s.ball(.045, w * .3, -.1, h * .48, 1, mat='gold', col=BRASS)
            s.mark('door', 0, -.6, 0)
    def lantern(s, x, y, z, k=1, hang=True):
        with s.one(), s.at(x, y, z, k=k):
            if hang: s.beam((0, .32, .42), (0, -.02, .42), .05, mat='metal', col=IRON); s.beam((0, 0, .42), (0, 0, .28), .02, mat='metal', col=IRON)
            s.lathe([(.05, .32), (.13, .22), (.13, .2)], 6, col=IRON); s.lathe([(.1, 0), (.11, .1), (.1, .2)], 6, mat='window', col=GLOW, cap=False, extra=1); s.lathe([(.12, -.05), (.13, 0), (.1, .01)], 6, col=IRON); s.mark('lamp', 0, 0, .1)
    def barrel(s, x, y, z=0, r=.3, h=.72, col=WOOD, snow=True):
        with s.one():
            s.lathe([(r * .82, 0), (r * .97, h * .22), (r, h * .5), (r * .97, h * .78), (r * .82, h), (r * .72, h), (r * .7, h - .05)], 12, x, y, z, 'wood', col, var=.1)
            for q in (.2, .8): s.lathe([(r * .985, h * q - .04), (r * 1.01, h * q), (r * .985, h * q + .04)], 12, x, y, z, 'metal', IRONL, cap=False)
            if snow: s.snowbun(x, y, z + h - .02, r * .85, h=.12, seg=8)
    def crate(s, x, y, z=0, a=.6, rz=0, col=WOODL, snow=True):
        with s.one(), s.at(x, y, z, rz):
            s.box(a * .92, a * .92, a * .92, 0, 0, a * .04, col=mix(col, WOOD, .5), bev=.01)
            for i in (-1, 1):
                for j in (-1, 1): s.box(a * .14, a * .14, a, i * a * .45, j * a * .45, 0, col=col, bev=.02)
                for q in (0, a * .86): s.box(a * .8, a * .12, a * .14, 0, i * a * .46, q, col=col, bev=.02); s.box(a * .12, a * .8, a * .14, i * a * .46, 0, q, col=col, bev=.02)
            if snow: s.snowbun(0, 0, a * .98, a * .47, h=.13, seg=8)
    def woodpile(s, x, y, z=0, l=1.2, n=4, r=.13, rz=0, rows=3, snow=True):
        with s.at(x, y, z, rz), s.one():
            for q in range(rows):
                for i in range(n - q): rr = r * (.86 + .24 * rnd.random()); s.log((-l / 2 + rnd.random() * .08, (i - (n - q - 1) / 2) * r * 2.02, r + q * r * 1.75), (l / 2 - rnd.random() * .08, (i - (n - q - 1) / 2) * r * 2.02, r + q * r * 1.75), rr, 7, col=mix(WOOD, WOODD, rnd.random() * .6))
            if snow: s.pillow(l * .9, r * 2 * max(1.4, n - rows + 1.2), .16, .12, 3, 2, m=M.Translation((0, 0, rows * r * 1.8)))
    def fence(s, a, b, h=.95, step=1.4, snow=True):
        a, b = V(a), V(b); n = max(1, round((b - a).length / step)); d = (b - a) / n
        for i in range(n + 1):
            p = a + d * i; hh = h * (.94 + .14 * rnd.random()); s.lathe([(.085, -.2), (.085, hh * .86), (.02, hh)], 6, p.x, p.y, p.z, 'wood', WOODD, wob=.1)
            if snow: s.snowbun(p.x, p.y, p.z + hh * .9, .1, h=.09, seg=6)
            if i < n:
                for q in (.35, .68): o = V((0, 0, h * q + (rnd.random() - .5) * .06)); s.beam(p + o - d * .04, p + d * 1.04 + o + V((0, 0, (rnd.random() - .5) * .08)), .055, .13, col=WOOD)

    # ----- finish: normals, soft shadow, order, packing -----
    def finish(s, rays=40):
        # merge into triangles with corner normals
        P, tris, info = [], [], []
        for pi, p in enumerate(s.pieces):
            o = len(P); P += p.v
            for fi, f in enumerate(p.f): tris.append(tuple(o + i for i in f))
        bvh = BVHTree.FromPolygons(P + ([V((-40, -40, 0)), V((40, -40, 0)), V((40, 40, 0)), V((-40, 40, 0))] if s.ground else []), tris + ([(len(P), len(P) + 1, len(P) + 2, len(P) + 3)] if s.ground else []), epsilon=0)
        lowest = {}
        for p in s.pieces:
            z = min(v.z for v in p.v) + (4 if p.mat in (MAT['snow'], MAT['ice']) else 0) * .55 + 0; lowest[p.part] = min(lowest.get(p.part, 1e9), z)
        rank = {k: i for i, k in enumerate(sorted(lowest, key=lambda k: lowest[k]))}; top = max(1, len(rank) - 1)
        dirs = []; g = (1 + 5 ** .5) / 2
        for i in range(rays): z = math.sqrt(1 - (i + .5) / rays); a = math.tau * i / g; r = math.sqrt(1 - z * z); dirs.append(V((r * math.cos(a), r * math.sin(a), z)))
        out, idx, seen, cache = [], [], {}, {}
        def hidden(c, n, f, pv):                       # nobody can ever see this face: leave it out
            t1 = n.orthogonal().normalized(); t2 = n.cross(t1)
            for o in [c] + [c.lerp(pv[q], .86) for q in f]:
                for d in dirs[::2]:
                    if bvh.ray_cast(o + n * .014, t1 * d.x + t2 * d.y + n * d.z, 60)[0] is None: return False
            return True
        for p in s.pieces:
            fn, area = [], []
            for f in p.f:
                n = V((0, 0, 0)); a0 = p.v[f[0]]
                for i in range(1, len(f) - 1): n += (p.v[f[i]] - a0).cross(p.v[f[i + 1]] - a0)
                area.append(n.length / 2); fn.append(n.normalized() if n.length > 1e-12 else V((0, 0, 1)))
            around = [[] for _ in p.v]; key = {}; same = []
            for i, v in enumerate(p.v): k = (round(v.x, 4), round(v.y, 4), round(v.z, 4)); same.append(key.setdefault(k, i))
            for i, f in enumerate(p.f):
                for q in f: around[same[q]].append(i)
            pv = V(s.pivot.get(p.order, (0, 0, 0))) if s.bones else None; lim = math.cos(math.radians(p.sharp)); order = p.order if s.bones else round(rank[p.part] / top * 255)
            for i, f in enumerate(p.f):
                if area[i] < 1e-9: continue
                if not s.bones and p.mat not in (MAT['cloth'], MAT['pine'], MAT['ice']) and s.name != "mountains" and hidden(sum((p.v[w] for w in f), V((0, 0, 0))) / len(f), fn[i], f, p.v): continue
                corner = []
                for j, q in enumerate(f):
                    n = V((0, 0, 0))
                    for t in around[same[q]]:
                        if fn[t].dot(fn[i]) >= lim: n += fn[t] * area[t]
                    n = n.normalized() if n.length > 1e-9 else fn[i]; v = p.v[q]; ak = (round(v.x, 3), round(v.y, 3), round(v.z, 3), round(n.x, 1), round(n.y, 1), round(n.z, 1)); ao = cache.get(ak)
                    if ao is None:
                        t1 = n.orthogonal().normalized(); t2 = n.cross(t1); o = v + n * .012 + (sum((p.v[w] for w in f), V((0, 0, 0))) / len(f) - v) * .02; hit = 0.
                        for d in dirs:
                            r = bvh.ray_cast(o, t1 * d.x + t2 * d.y + n * d.z, s.reach)
                            if r[0] is not None: hit += 1 - (r[3] / s.reach) ** 1.0 * .85
                        ao = cache[ak] = max(0., 1 - hit / rays * s.ao)
                    c = p.vc(v, n, p.col) if p.vc else p.col; u = p.uv[i][j] if p.uv else (v.x, v.y); e = p.extra(v) if callable(p.extra) else p.extra
                    rec = (*(max(-32767, min(32767, round(w * s.scale))) for w in ((v.x - pv.x, v.z - pv.z, pv.y - v.y) if pv else (v.x, v.z, -v.y))), p.mat, round(ao * 255), *(round(w * 127) for w in (n.x, n.z, -n.y)), order, *(max(0, min(255, round(w * 255))) for w in c), max(0, min(255, round(e * 255))), *(max(-32767, min(32767, round(w * 256))) for w in u))
                    if rec not in seen: seen[rec] = len(out); out.append(rec)
                    corner.append(seen[rec])
                for j in range(1, len(corner) - 1): idx += [corner[0], corner[j], corner[j + 1]]
        assert len(out) < 65536, s.name; s.out, s.idx = out, idx; xs = [r[0] / s.scale for r in out]; ys = [r[1] / s.scale for r in out]; zs = [r[2] / s.scale for r in out]
        s.info = {'name': s.name, 'v': len(out), 'i': len(idx), 'k': round(1 / s.scale, 8), 'h': round(max(ys), 2), 'r': round(max(math.hypot(a, b) for a, b in zip(xs, zs)), 2), 'marks': s.marks}; return s

def write(models, path):
    """models.bin: all corners (20 bytes each), then all corner lists; models.json: the table"""
    vb, ib, table, base, first = bytearray(), bytearray(), [], 0, 0
    for m in models:
        for r in m.out: vb += struct.pack('<3hBB3bB4B2h', *r)
        ib += struct.pack(f'<{len(m.idx)}H', *m.idx); m.info['b'] = base; m.info['f'] = first; base += len(m.out); first += len(m.idx); table.append(m.info)
    open(path + '.bin', 'wb').write(struct.pack('<2I', len(vb), len(ib)) + bytes(vb) + bytes(ib)); open(path + '.json', 'w').write(json.dumps(table, separators=(',', ':'))); print('CORNERS', base, 'TRIANGLES', first // 3, 'BYTES', len(vb) + len(ib))
