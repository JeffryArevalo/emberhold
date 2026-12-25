# The mountains around the valley: a ring of alpine summits.   python src/art/peaks.py , then   python src/art/make.py mountains
# The land rises where a summit shall stand, and water carves it at the same time (stream power erosion), so valleys, ribs and ridges are where nature has them.
# Result: out/peaks.npy (heights, for the model) and js/peaks.js (a picture of the fine relief: slope to the right, slope to the front, soft shade).
import numpy as np, os, math, random, time, base64
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); D = random.Random(41); g = np.random.default_rng(5); R0, R1 = 106, 386; T0 = time.time()
perm = g.permutation(256); perm = np.concatenate([perm, perm, perm[:2]]); GA = g.uniform(0, math.tau, 512)
def pn(x, y):                                      # smooth noise for whole fields, about -1 to 1
    xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = x - xi, y - yi; u, v = fx ** 3 * (fx * (fx * 6 - 15) + 10), fy ** 3 * (fy * (fy * 6 - 15) + 10); xi &= 255; yi &= 255
    def q(i, j, dx, dy): h = GA[perm[perm[(xi + i) & 255] + ((yi + j) & 255)]]; return np.cos(h) * dx + np.sin(h) * dy
    a, b = q(0, 0, fx, fy), q(1, 0, fx - 1, fy); c, d = q(0, 1, fx, fy - 1), q(1, 1, fx - 1, fy - 1); return ((a + (b - a) * u) + ((c + (d - c) * u) - (a + (b - a) * u)) * v) * 1.5
TOPS = []
for i in range(40):                                # two ranges of summits; the highest stand in the north
    back = i % 5 < 2; n, k = (16, i // 5 * 2 + i % 5) if back else (24, i // 5 * 3 + i % 5 - 2); a = math.tau * (k + D.uniform(-.3, .3)) / n; r = D.uniform(258, 290) if back else D.uniform(144, 160); north = .5 + .5 * math.sin(a); TOPS.append((r * math.cos(a), r * math.sin(a), (D.uniform(78, 116) if back else D.uniform(28, 74)) * (.80 + .36 * north), D.uniform(1.4, 1.8)))
class Ring:
    def __init__(s, nu, nv):
        s.nu, s.nv, s.n = nu, nv, nu * nv; s.A = np.arange(nu) / nu * math.tau; s.R = np.linspace(R0, R1, nv); X, Y = s.X, s.Y = np.outer(np.cos(s.A), s.R), np.outer(np.sin(s.A), s.R); wx, wy = X + pn(X * .016, Y * .016) * 15 + pn(X * .06, Y * .06) * 4, Y + pn(X * .016 + 40, Y * .016) * 15 + pn(X * .06 + 9, Y * .06) * 4; S = np.zeros_like(X)
        for x, y, h, w in TOPS: S = np.maximum(S, h * np.maximum(0, 1 - np.hypot(wx - x, wy - y) / (h * w)))
        U = S * (1 + .5 * pn(X * .05, Y * .05) + .4 * pn(X * .12, Y * .12)) + 3 * np.maximum(0, pn(X * .02 + 7, Y * .02) + .3); s.edge = np.zeros((nu, nv), bool); s.edge[:, 0] = s.edge[:, -1] = 1; s.edge |= np.abs(np.hypot(X, Y) - 190 - 13 * pn(X * .02 + 3, Y * .02)) < 1.4 * (s.R[1] - s.R[0]); U[s.edge] = 0; s.U = np.maximum(0, U); ID = np.arange(s.n).reshape(nu, nv); s.nb, s.ds = [], []
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            q = np.roll(np.roll(ID, -di, 0), -dj, 1)
            if dj: q[:, -1 if dj > 0 else 0] = ID[:, -1 if dj > 0 else 0]
            q = q.ravel(); s.nb.append(q); s.ds.append(np.maximum(1e-3, np.hypot(X.ravel()[q] - X.ravel(), Y.ravel()[q] - Y.ravel())))
        s.nb, s.ds = np.array(s.nb), np.array(s.ds); s.cell = np.outer(np.ones(nu), s.R).ravel() * math.tau / nu * (s.R[1] - s.R[0])
    def carve(s, h, rounds, K=.17, m=.41, lift=.030, steep=1.75):
        h = h.ravel().copy(); up = s.U.ravel() * lift; edge = s.edge.ravel(); me = np.arange(s.n)
        for it in range(rounds):
            sl = (h[None] - h[s.nb]) / s.ds; k = sl.argmax(0); rec = np.where((sl.max(0) > 0) & ~edge, s.nb[k, me], me); dist = s.ds[k, me]; order = np.argsort(-h).tolist(); area = s.cell.tolist(); rl = rec.tolist()
            for i in order:
                j = rl[i]
                if j != i: area[j] += area[i]
            F = (K * np.array(area) ** m / dist).tolist(); hl = (h + up).tolist()
            for i in reversed(order):
                j = rl[i]
                if j != i: hl[i] = max(hl[j] + .02, (hl[i] + F[i] * hl[j]) / (1 + F[i]))          # water always finds its way out
            h = np.array(hl)
            for _ in range(3): h = np.minimum(h, (h[s.nb] + s.ds * steep).min(0))          # nothing stands steeper than about 65 degrees
        return h.reshape(s.nu, s.nv)
a = Ring(768, 100); r_ = np.hypot(a.X, a.Y); h = a.carve(np.where(r_ < 190, (42 - np.abs(r_ - 148)) * .5, (100 - np.abs(r_ - 284)) * .6) + 3 + g.uniform(0, .7, a.U.shape) + 5 * pn(a.X * .04, a.Y * .04), 64); print('first', round(time.time() - T0, 1), 's, top', round(h.max(), 1))
b = Ring(1536, 200); j = np.linspace(0, 99, 200); j0 = np.minimum(98, j.astype(int)); w = j - j0; q = h[:, j0] * (1 - w) + h[:, j0 + 1] * w; f = np.empty((1536, 200)); f[::2] = q; f[1::2] = (q + np.roll(q, -1, 0)) / 2; h = b.carve(f + g.uniform(0, .05, f.shape), 16); print('second', round(time.time() - T0, 1), 's, top', round(h.max(), 1))
env = np.zeros_like(h)
for x, y, t, w in TOPS: env = np.maximum(env, t * np.exp(-(np.hypot(b.X + pn(b.X * .02, b.Y * .02) * 10 - x, b.Y + pn(b.X * .02 + 9, b.Y * .02) * 10 - y) / (t * .8 + 14)) ** 2))
h *= np.where(np.hypot(b.X, b.Y) < 190, .30 + .70 * np.minimum(1, env / 60), .46 + .54 * np.minimum(1, env / 100)); print('slopes', np.percentile(np.hypot(np.gradient(h, b.R, axis=1), 0) * 142 / h.max(), [50, 80, 95, 99]).round(2)); h *= 142 / h.max(); soft = lambda h: np.concatenate([h[:, :1], ((np.roll(h, 1, 0) + np.roll(h, -1, 0))[:, 1:-1] + h[:, 2:] + h[:, :-2]) / 4, h[:, -1:]], 1); h = .5 * h + .5 * soft(h); np.save(os.path.join(here, 'out', 'peaks.npy'), h)
# the picture: slopes and shade
dr = np.gradient(h, b.R, axis=1); da = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * math.tau / b.nu * b.R[None]); ca, sa = np.cos(b.A)[:, None], np.sin(b.A)[:, None]; gx, gy = dr * ca - da * sa, dr * sa + da * ca; l = np.sqrt(gx * gx + gy * gy + 1); nx, nz = -gx / l, gy / l          # Blender's back is the game's north
op = np.zeros_like(h); dirs = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1))
for di, dj in dirs:
    best = np.zeros_like(h)
    for t in (1, 2, 3, 5, 8, 12, 18, 27):
        c = np.clip(np.arange(b.nv) + dj * t, 0, b.nv - 1); o = np.roll(h, -di * t, 0)[:, c]; d = np.hypot(np.roll(b.X, -di * t, 0)[:, c] - b.X, np.roll(b.Y, -di * t, 0)[:, c] - b.Y); best = np.maximum(best, (o - h) / np.maximum(1, d))
    op += 1 - best / np.sqrt(1 + best * best)
ao = np.clip(op / 8, 0, 1); ao = (ao - ao.min()) / (ao.max() - ao.min())
P = np.concatenate([nx.T * .5 + .5, nz.T * .5 + .5, ao.T]); im = Image.fromarray((np.clip(P, 0, 1) * 255 + .5).astype(np.uint8)); p = os.path.join(here, 'out', 'peaks.webp'); im.save(p, quality=70, method=6); im.save(os.path.join(here, 'out', 'peaks_view.png')); s = base64.b64encode(open(p, 'rb').read()).decode()
open(os.path.join(here, '../js/peaks.js'), 'w', newline='\n').write(f'/* made by art/peaks.py */\nconst PEAKS="data:image/webp;base64,{s}";\n'); print(len(s) // 1024, 'KB', round(time.time() - T0, 1), 's')
