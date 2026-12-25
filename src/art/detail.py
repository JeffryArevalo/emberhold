# Fine surface structures: 12 seamless height pictures (256 x 256) in one strip, used by the painter for every material.
import numpy as np, os, base64
from PIL import Image
N = 256; rng = np.random.default_rng(5); here = os.path.dirname(os.path.abspath(__file__)); y, x = np.mgrid[0:N, 0:N] / N
def fbm(beta=1.8, sx=1, sy=1, lo=1, hi=128, seed=0):
    """seamless cloud noise; sx sy stretch it"""
    r = np.random.default_rng(seed); f = np.fft.fft2(r.standard_normal((N, N))); ky = np.fft.fftfreq(N)[:, None] * N * sy; kx = np.fft.fftfreq(N)[None] * N * sx; k = np.hypot(kx, ky); k[0, 0] = 1; g = np.where((k >= lo) & (k <= hi), k ** -beta, 0); g[0, 0] = 0; a = np.real(np.fft.ifft2(f * g)); return a / a.std()
def cells(n, seed, jitter=.9, aniso=1):
    r = np.random.default_rng(seed); p = (np.stack(np.meshgrid(np.arange(n), np.arange(n)), -1).reshape(-1, 2) + .5 + (r.random((n * n, 2)) - .5) * jitter) / n; d1 = np.full((N, N), 9.); d2 = d1.copy(); idx = np.zeros((N, N), int)
    for i, (px, py) in enumerate(p):
        dx = np.abs(x - px); dx = np.minimum(dx, 1 - dx); dy = np.abs(y - py); dy = np.minimum(dy, 1 - dy) * aniso; d = np.hypot(dx, dy) * n; m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); idx = np.where(m, i, idx); d1 = np.where(m, d, d1)
    return d1, d2, idx, r.random(n * n)
def norm(a, lo=0, hi=1): a = (a - a.min()) / (a.max() - a.min()); return lo + a * (hi - lo)
sm = lambda a, b, t: (lambda q: q * q * (3 - 2 * q))(np.clip((t - a) / (b - a), 0, 1))
L = []
L.append(np.full((N, N), .5))                                                                                                    # 0 plain
g = fbm(1.0, 9, .55, 2, 128, 1) * .5 + fbm(.7, 22, .4, 4, 128, 2) * .35; ln = np.abs(np.sin((y * 14 + fbm(2, 1.2, 1, 1, 6, 3) * .22) * np.pi)); L.append(np.clip(.52 + g * .13 - (1 - sm(0, .35, ln)) * .24 + fbm(1.6, 1, 1, 1, 9, 4) * .05, 0, 1))   # 1 wood
r = 1 - np.abs(fbm(1.7, 1, 1, 2, 90, 5)) * .5; r2 = 1 - np.abs(fbm(1.5, 1, 1, 5, 120, 6)) * .5; L.append(np.clip(.35 + norm(r) * .4 + norm(r2) * .2 + fbm(1, 1, 1, 20, 128, 7) * .03, 0, 1))                     # 2 rock
rows, cols = 6, 3; ry = y * rows; row = np.floor(ry).astype(int); rx = x * cols + (row % 2) * .5 + .06 * np.sin(row * 2.7); cx = np.floor(rx).astype(int) % cols; wob = fbm(1.6, 1, 1, 2, 40, 8) * .018; ex = np.minimum((rx % 1), 1 - (rx % 1)) / cols * rows + wob; ey = np.minimum(ry % 1, 1 - ry % 1) + wob; e = sm(.05, .17, np.minimum(ex, ey)); tone = rng.random((rows, cols)); L.append(np.clip(.14 + e * (.42 + .24 * tone[row, cx]) + e * fbm(1.3, 1, 1, 6, 128, 9) * .045, 0, 1))   # 3 masonry
L.append(np.clip(.55 + fbm(2.2, 1, 1, 3, 14, 10) * .05 + fbm(.6, .3, 14, 8, 128, 11) * .035 + fbm(1, 1, 1, 24, 128, 12) * .02, 0, 1))                                # 4 metal
L.append(np.clip(.52 + fbm(2.1, 1, 1, 1, 12, 13) * .1 + fbm(1.1, 1, 1, 14, 128, 14) * .055, 0, 1))                                                                # 5 snow
d1, d2, idx, t = cells(7, 15, .75); e = sm(.03, .3, d2 - d1); L.append(np.clip(.08 + e * (.5 + .3 * t[idx]) + (1 - np.clip(d1, 0, 1)) * .14 * e + fbm(1.2, 1, 1, 8, 128, 16) * .03, 0, 1))                    # 6 cobbles
w = np.sin(x * N / 4 * np.pi) * np.sin(y * N / 4 * np.pi); L.append(np.clip(.52 + w * .1 + fbm(2, 1.6, 1, 1, 8, 17) * .09 + fbm(1, 1, 1, 10, 100, 18) * .03, 0, 1))                                      # 7 cloth
L.append(np.clip(.46 + fbm(.8, 9, 1.4, 6, 128, 19) * .15 + fbm(1.4, 3, 1, 2, 30, 20) * .1, 0, 1))                                                                  # 8 needles
d1, d2, idx, t = cells(4, 21, 1); a1, a2, _, _ = cells(9, 22, 1); cr = np.exp(-((d2 - d1 + fbm(1.5, 1, 1, 3, 60, 23) * .012) / .02) ** 2) * .5 + np.exp(-((a2 - a1) / .025) ** 2) * .22; L.append(np.clip(.42 + cr + fbm(2.2, 1, 1, 1, 14, 24) * .09, 0, 1))                             # 9 ice
d1, d2, idx, t = cells(16, 25, 1); peb = np.clip(1 - d1 / .48, 0, 1) ** .6 * (t[idx] > .72); L.append(np.clip(.4 + fbm(1.5, 1, 1, 2, 128, 26) * .11 + peb * .32, 0, 1))                                                    # 10 earth
yy = (y * 24) % 1; xx = (x * 20) % 1; kn = np.cos((yy + np.abs(xx - .5) * 1.1) * 2 * np.pi) * .5 + .5; kn *= sm(0, .2, np.minimum(xx, 1 - xx)); L.append(np.clip(.3 + kn * .38 + fbm(1.5, 1, 1, 3, 60, 27) * .04, 0, 1))                          # 11 knit
ft = np.full((N, N), .62) + fbm(1.6, 1, 1, 2, 90, 28) * .035                                                                             # 12 footprints
r = np.random.default_rng(29)
for i in range(46):
    px, py, a = r.random(), r.random(), r.random() * 2 * np.pi; dx = (x - px + .5) % 1 - .5; dy = (y - py + .5) % 1 - .5; u = dx * np.cos(a) + dy * np.sin(a); v = -dx * np.sin(a) + dy * np.cos(a); q = np.hypot(u / .052, v / .024); ft = np.where(q < 1.45, ft * .35 + .65 * (np.minimum(ft, .62) - .34 * (1 - sm(.55, 1.0, q)) + .12 * np.exp(-((q - 1.18) / .16) ** 2)), ft)
L.append(np.clip(ft, 0, 1))
L.append(np.clip(.5 + fbm(2.0, 1, 1, 2, 64, 31) * .17, 0, 1))                                                                                            # 13 soft blotches
S = Image.fromarray((np.concatenate(L) * 255 + .5).astype(np.uint8)); p = os.path.join(here, 'out', 'detail.webp'); S.save(p, quality=82, method=6); S2 = Image.new('L', (N * 6, N * 2)); [S2.paste(S.crop((0, i * N, N, i * N + N)), ((i % 6) * N, i // 6 * N)) for i in range(12)]; S.crop((0, 12 * N, N, 13 * N)).save(os.path.join(here, 'out', 'foot.png')); S2.save(os.path.join(here, 'out', 'detail_view.png')); b = base64.b64encode(open(p, 'rb').read()).decode()
open(os.path.join(here, '../js/detail.js'), 'w', newline='\n').write(f'/* made by art/detail.py */\nconst DETAIL="data:image/webp;base64,{b}";\n'); print(len(b) // 1024, 'KB')
