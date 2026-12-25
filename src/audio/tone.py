"""Tools for calculated sound: filters, strings, voices, bells, noises. Only numpy is needed."""
import numpy as np
SR = 32000; TAU = 2 * np.pi
def hz(m): return 440.0 * 2 ** ((m - 69) / 12)
def T(sec): return np.arange(int(round(sec * SR))) / SR
def rng(seed): return np.random.default_rng(seed)
def norm(x, top=.92): return x / (np.abs(x).max() + 1e-9) * top
def db(v): return 10 ** (v / 20)
def fade(x, a=.002, b=.03):
    x = x.copy(); n, m = int(a * SR), int(b * SR)
    if n: x[:n] *= np.linspace(0, 1, n)
    if m: x[-m:] *= np.linspace(1, 0, m) ** 1.6
    return x
def pad(x, n): return np.pad(x, (0, max(0, n - len(x))))[:n]
def mix(*parts):
    """(signal, start in seconds, loudness) ..."""
    n = max(int(s * SR) + len(x) for x, s, _ in parts); y = np.zeros(n)
    for x, s, v in parts: i = int(s * SR); y[i:i + len(x)] += x * v
    return y

# ---------- filters: any loudness curve over frequency ----------
def shape(x, curve, extra=0):
    n = len(x) + extra; F = np.fft.rfft(x, 2 * n); f = np.fft.rfftfreq(2 * n, 1 / SR); return np.fft.irfft(F * curve(f), 2 * n)[:n]
def low(fc, order=2): return lambda f: 1 / np.sqrt(1 + (f / fc) ** (2 * order))
def high(fc, order=2): return lambda f: 1 / np.sqrt(1 + (fc / np.maximum(f, 1e-3)) ** (2 * order))
def band(fc, q=1.0): return lambda f: 1 / np.sqrt(1 + (q * (f / fc - fc / np.maximum(f, 1e-3))) ** 2)
def peaks(L, base=0.0):
    """resonances: (frequency, width in Hz, strength)"""
    def c(f):
        y = np.full(np.shape(f), base, float)
        for f0, w, a in L: y = y + a / (1 + ((f - f0) / (w / 2)) ** 2)
        return y
    return c
def noise(sec, seed=0): return rng(seed).standard_normal(int(round(sec * SR)))
def smooth_noise(sec, rate, seed=0):
    """a slow random curve, about -1 to 1, with `rate` changes a second"""
    n = int(round(sec * SR)); k = max(4, int(sec * rate) + 4); p = rng(seed).standard_normal(k); return np.interp(np.linspace(0, k - 1, n), np.arange(k), np.clip(p, -2, 2)) * .6
def moving_band(x, fc, q=2.0):
    """a band filter whose centre moves with the curve fc (Hz for every sample)"""
    k = 2 * np.sin(np.pi * np.minimum(fc, SR / 6.5) / SR); lo = bd = 0.0; y = np.empty(len(x)); d = 1 / q
    for i, (v, g) in enumerate(zip(x.tolist(), k.tolist())): lo += g * bd; bd += g * (v - lo - d * bd); y[i] = bd
    return y
def room(x, sec=1.2, wet=.25, seed=3, dark=4200, gap=.012):
    n = int(sec * SR); t = np.arange(n) / SR; ir = noise(sec, seed) * np.exp(-6.9 * t / sec); ir[:int(gap * SR)] = 0; ir = shape(ir, low(dark, 1)); ir /= np.sqrt((ir ** 2).sum())
    N = len(x) + n; k = 1 << int(np.ceil(np.log2(N))); w = np.fft.irfft(np.fft.rfft(x, k) * np.fft.rfft(ir, k), k)[:N]; return pad(x, N) + wet * w

# ---------- the wooden body of string instruments: many small resonances, so a vibrato makes the sound shimmer ----------
_F = np.arange(0, SR // 2 + 2, 2.0)
def body(seed, main, hill, spread=5.0, roll=5200):
    r = rng(seed); y = np.zeros(len(_F)); f = 60.0
    while f < 9000: y += r.uniform(-1, 1) * spread * np.exp(-((_F - f) / (f * .045 + 14)) ** 2); f *= 1 + r.uniform(.05, .11)
    for f0, w, a in main: y += a * np.exp(-((_F - f0) / w) ** 2)
    f0, w, a = hill; y += a * np.exp(-((np.log2(np.maximum(_F, 20) / f0)) / w) ** 2); y -= 12 * np.log2(np.maximum(1, _F / roll)); y -= 10 * np.log2(np.maximum(1, main[0][0] * .7 / np.maximum(_F, 20))); return 10 ** (y / 20)
def at(curve, f): return np.interp(f, _F, curve)

# ---------- a held tone that repeats without a seam from `a` seconds on, every `L` seconds ----------
def turns(f0, a, L, sec, vib, depth, onset, seed, scoop=-22.0, drift=2.5):
    """phase in turns. Everything that moves repeats every L seconds after a"""
    r = rng(seed); f = max(1, round(f0 * L)) / L; t = T(sec); w = 2 * np.pi / L; nv = max(1, round(vib * L)); u = t - a
    c = depth * np.sin(w * nv * u + r.uniform(0, TAU)) * np.clip((t - onset * .4) / onset, 0, 1) ** 1.5
    for k in (1, 2, 3): c += drift * r.uniform(-.6, .6) * np.sin(w * k * u + r.uniform(0, TAU))
    after = np.where(t >= a, 1.0, 0.0); c += scoop * np.exp(-t / .045) * (1 - after); g = 2 ** (c / 1200); i = int(a * SR); m = g[i:i + int(L * SR)].mean(); g /= m; ph = np.cumsum(f * g) / SR; return ph - ph[i] + r.uniform(0, 1), f * g
def steady(sec, a, L, amount, seed):
    r = rng(seed); u = T(sec) - a; y = np.ones(len(u)); w = TAU / L
    for k in (1, 2, 3, 5): y += amount * r.uniform(-.7, .7) * np.sin(w * k * u + r.uniform(0, TAU))
    return y
def seam_noise(sec, a, L, seed):
    """noise that repeats every L seconds after a"""
    n = int(round(L * SR)); x = noise(sec + L, seed); i = int(a * SR); loop = x[i:i + n].copy(); m = int(.05 * SR); k = np.linspace(0, 1, m); loop[-m:] = loop[-m:] * np.sqrt(1 - k) + x[i - m:i] * np.sqrt(k); y = x[:int(round(sec * SR))].copy(); idx = np.arange(len(y) - i); y[i:] = loop[idx % n]; return y
def bowed(m, B, sec, a, L, seed=1, vib=5.4, depth=13.0, onset=.45, att=.10, cut=3200, air=.02, top=9500, off=0.0, late=0.0, shaking=0.0):
    f0 = hz(m + off / 100); ph, f = turns(f0, a, L, sec, vib, depth, onset, seed); t = T(sec); r = rng(seed + 9); x = np.zeros(len(t)); e = 1 - np.exp(-(np.maximum(t - late, 0) / att) ** 1.35); sw = steady(sec, a, L, .05, seed + 5); k = 1
    if shaking:                             # bows that move fast to and fro, every player with an own beat
        n = max(1, round(shaking * L)); sw = sw * (.42 + .58 * np.abs(np.sin(np.pi * n / L * (t - a) + r.uniform(0, 3)))) 
    while k * f0 < top:
        x += (-1) ** k / k * np.exp(-k * f0 / cut) * e ** (1 + .10 * min(k, 14)) * at(B, k * f) * np.sin(TAU * k * ph + r.uniform(-.25, .25)); k += 1
    nz = seam_noise(sec, a, L, seed + 7) * (.45 + .55 * (ph % 1.0)); nz = shape(nz, lambda q: at(B, q) * band(1500, .35)(q)); return x * sw + nz * air * e * sw * np.abs(x).max() / (np.abs(nz).max() + 1e-9) * 6
def vowel(L, floor=.012):
    y = np.full(len(_F), floor)
    for f0, w, a in L: y += a / np.sqrt(1 + ((_F - f0) / (w / 2)) ** 2)
    return y
def sung(m, V, sec, a, L, seed=1, vib=5.3, depth=20.0, onset=.6, att=.30, cut=2600, air=.05, top=8000, off=0.0, late=0.0):
    f0 = hz(m + off / 100); ph, f = turns(f0, a, L, sec, vib, depth, onset, seed, scoop=-35, drift=5); t = T(sec); r = rng(seed + 9); x = np.zeros(len(t)); e = 1 - np.exp(-(np.maximum(t - late, 0) / att) ** 1.5); sw = steady(sec, a, L, .10, seed + 5); k = 1
    while k * f0 < top: x += k ** -.75 * np.exp(-k * f0 / cut) * at(V, k * f) * np.sin(TAU * k * ph + r.uniform(0, TAU)); k += 1
    nz = shape(seam_noise(sec, a, L, seed + 7), lambda q: at(V, q) * high(600)(q)); return (x * sw + nz * air * np.abs(x).max() / (np.abs(nz).max() + 1e-9)) * e
def crowd(f, n, seed, *a, spread=6.0, slow=.035, **k):
    """n players of the same part, no two alike"""
    r = rng(seed); y = 0
    for i in range(n): y = y + f(*a, seed=seed * 31 + i, off=r.normal(0, spread), late=abs(r.normal(0, slow)), vib=r.uniform(4.7, 6.2), depth=r.uniform(7, 16) * (1.5 if f is sung else 1), **k)
    return y / np.sqrt(n)
def partials(sec, L, seed=0, rise=.001):
    """struck and plucked things: (frequency, loudness, fading per second)"""
    t = T(sec); r = rng(seed); y = np.zeros(len(t))
    for f, v, d in L:
        if f < SR * .46: y += v * np.sin(TAU * f * t + r.uniform(0, .6)) * np.exp(-d * t)
    return y * (1 - np.exp(-t / rise))
def glide(sec, f0, f1, tau): t = T(sec); return TAU * (f1 * t + (f0 - f1) * tau * (1 - np.exp(-t / tau)))
def env(sec, *pts):
    """a curve through (second, value) points"""
    return np.interp(T(sec), [p[0] for p in pts], [p[1] for p in pts])
