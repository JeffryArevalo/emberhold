"""The orchestra of Emberhold, calculated. Every entry of BAND makes one sample: (function, note, start of the loop, length of the loop, quality)."""
import numpy as np
from tone import *
CELLO = body(11, [(98, 14, 6), (172, 20, 7), (220, 26, 5), (318, 40, 4), (460, 60, 3)], (1450, .70, 10)); VIOLA = body(31, [(196, 22, 7), (330, 34, 6), (470, 50, 4), (700, 80, 3)], (2100, .62, 11)); VIOLIN = body(23, [(278, 24, 7), (460, 40, 6), (550, 50, 5), (890, 90, 3)], (2700, .62, 13), 4.5, 6800); HARP = body(43, [(130, 30, 4), (210, 40, 6), (330, 60, 5), (520, 90, 3)], (1100, .8, 3), 3.0, 7000)
def wood(m): return CELLO if m < 55 else VIOLA if m < 65 else VIOLIN

# ---------- held ----------
def cello(m): return fade(room(bowed(m, CELLO, 3.45, .85, 2.5, seed=m, vib=5.2, depth=14, cut=3400, air=.020), .7, .10)[:int(3.45 * SR)], .001, .02)
def violin(m): return fade(room(bowed(m, VIOLIN, 3.05, .75, 2.2, seed=m, vib=5.7, depth=15, att=.085, cut=6200, air=.014), .7, .10)[:int(3.05 * SR)], .001, .02)
def strings(m): return fade(crowd(bowed, 11, m, m, wood(m), 4.6, 1.0, 3.5, att=.24, cut=2400 if m < 60 else 3600, air=.012, onset=.3), .001, .02)
def shiver(m): return fade(crowd(bowed, 9, m + 7, m, wood(m), 3.6, .7, 2.8, att=.10, cut=2800, air=.05, onset=.3, shaking=11.5), .001, .02)
AH = {0: vowel([(520, 110, 1), (900, 130, .60), (2350, 260, .16), (2900, 300, .10)]), 1: vowel([(560, 130, 1), (1000, 150, .50), (2700, 300, .13), (3400, 380, .07)])}
def choir(m): return fade(crowd(sung, 10, m + 3, m, AH[int(m > 57)], 4.6, 1.0, 3.5, spread=9, slow=.06), .001, .02)
def flute(m):
    sec, a, L = 2.75, .55, 2.1; f0 = hz(m); ph, f = turns(f0, a, L, sec, 4.9, 8, .5, m, scoop=-38, drift=3); t = T(sec); e = 1 - np.exp(-(t / .045) ** 1.3); n = round(4.9 * L); am = 1 + .10 * np.clip((t - .25) / .5, 0, 1) * np.sin(TAU * n / L * (t - a) + 1.1); x = np.zeros(len(t))
    for k, v in enumerate([1, .38, .17, .06, .028, .012], 1): x += v * e ** (1 + .4 * k) * np.sin(TAU * k * ph + k) * am ** (.6 + .5 * k)
    nz = seam_noise(sec, a, L, m); x += shape(nz, band(f0 * 2, 1.2)) * .018 * e + shape(nz, band(3600, .5)) * .010 * e; c = noise(.11, m + 1); x[:len(c)] += shape(c, band(f0 * 2, 2.5)) * np.exp(-T(.11) * 38) * .16 * (1 - np.exp(-T(.11) / .004)); return fade(room(x, .8, .10)[:len(t)], .001, .02)
def horn(m):
    sec, a, L = 2.95, .65, 2.2; f0 = hz(m); ph, f = turns(f0, a, L, sec, 4.4, 3, .8, m, scoop=-30, drift=2.5); t = T(sec); e = (1 - np.exp(-(t / .075) ** 1.6)) * (1 + .16 * np.exp(-((t - .16) / .09) ** 2)); s = steady(sec, a, L, .04, m); x = np.zeros(len(t)); fc = 200 + 620 * e * s; k = 1
    while k * f0 < 6000: x += np.exp(-(k * f0 / fc) ** 1.05) * (1 + .8 * np.exp(-((k * f0 - 430) / 160) ** 2)) * np.sin(TAU * k * ph + .3 * k) * e; k += 1
    x += shape(seam_noise(sec, a, L, m), band(700, .7)) * .004 * e; return fade(room(x, 1.1, .16)[:len(t)], .001, .02)

# ---------- plucked and struck ----------
def strung(m, sec, at_, soft, die, detune, B=HARP, seed=0, knock=.05, slope=1.2, stiff=0.0, bright=1800):
    f0 = hz(m); t = T(sec); x = np.zeros(len(t)); r = rng(seed + m); n = 1
    while n * f0 < 11000:
        fn = n * f0 * np.sqrt(1 + stiff * n * n); v = abs(np.sin(n * np.pi * at_)) / n ** slope * np.exp(-fn / soft) * at(B, fn); d = die + f0 / 420 + (fn / bright) ** 1.25
        for c, w, q in ((-detune, .55, 1.0), (detune, .45, .72)): x += v * w * np.exp(-d * q * t) * np.sin(TAU * fn * 2 ** (c / 1200) * t + r.uniform(0, .5))
        n += 1
    k = shape(noise(.09, m), low(2600)) * np.exp(-T(.09) * 120); x *= 1 - np.exp(-t / .0008); x[:len(k)] += k * knock * np.abs(x).max(); return fade(x, 0, .25)
def harp(m): return strung(m, 3.3 if m < 60 else 2.6 if m < 72 else 1.9, .30, 3600, .55, .9)
def cither(m): return strung(m, 2.4 if m < 65 else 1.9, .13, 5600, .95, 2.8, knock=.09, slope=.95, bright=2400)                # a hammered zither: bright, two strings for every note
def pizz(m): return strung(m, .9, .22, 2600, 5.5, 1.4, wood(m), knock=.12, bright=900)
def bass(m): return strung(m, 2.2, .24, 1100, 1.5, 1.0, CELLO, knock=.07, bright=520)
def piano(m):
    f0 = hz(m); sec = {0: 4.4, 1: 4.0, 2: 3.4, 3: 2.6}[min(3, max(0, (m - 38) // 11))]; t = T(sec); x = np.zeros(len(t)); r = rng(m); st = .00022 * 2 ** ((m - 50) / 14); n = 1
    while n * f0 < 6500:
        fn = n * f0 * np.sqrt(1 + st * n * n); v = (.25 + abs(np.sin(n * np.pi / 8.3))) / n ** .85 * np.exp(-fn / (620 + 2.0 * f0)); d = .32 + f0 / 900 + (fn / 1700) ** 1.2
        for c in (-.45, .1, .5): x += v / 3 * (.72 * np.exp(-d * 2.6 * t) + .28 * np.exp(-d * .62 * t)) * np.sin(TAU * fn * 2 ** (c / 1200) * t + r.uniform(0, .4))
        n += 1
    x *= 1 - np.exp(-t / .0032); k = shape(noise(.16, m), lambda q: low(620)(q) * high(70)(q)) * np.exp(-T(.16) * 42) + .3 * partials(.16, [(182, 1, 38), (311, .6, 50)]); x[:len(k)] += k * .085 * np.abs(x).max(); return fade(room(x, .9, .07)[:len(t)], 0, .4)
def celesta(m): f = hz(m); return fade(partials(2.3, [(f, 1, 2.3), (f * 1.0009, .3, 2.0), (2.003 * f, .07, 4), (4.02 * f, .24, 7.5), (6.9 * f, .06, 22), (9.8 * f, .03, 40)], m, .0011) + pad(shape(noise(.05, m), band(2100, .8)) * np.exp(-T(.05) * 170) * .10, int(2.3 * SR)), 0, .3)
def ice(m): f = hz(m); return fade(room(partials(2.7, [(f, 1, 1.5), (f * 1.0016, .5, 1.3), (2.32 * f, .42, 3.0), (4.25 * f, .20, 5.5), (6.63 * f, .10, 9), (9.38 * f, .05, 14)], m, .004), 1.4, .2)[:int(2.7 * SR)], 0, .5)
def bell(m): f = hz(m); return fade(partials(5.2, [(.5 * f, .55, .55), (f, .75, .85), (1.183 * f, .62, 1.1), (1.189 * f, .3, 1.0), (1.506 * f, .40, 1.5), (2 * f, 1, 1.35), (2.004 * f, .4, 1.2), (2.514 * f, .34, 2.4), (2.662 * f, .32, 2.7), (3.011 * f, .40, 3.0), (4.166 * f, .26, 4.4), (5.433 * f, .16, 6.5), (6.796 * f, .09, 9), (8.2 * f, .05, 13)], 5, .0012) + pad(shape(noise(.06, 2), band(1900, .6)) * np.exp(-T(.06) * 90) * .22, int(5.2 * SR)), 0, .8)
def stab(m):
    """short strokes of many bows"""
    sec = .62; x = crowd(bowed, 7, m + 17, m, wood(m), sec, .1, .5, att=.014, cut=2600, air=.05, onset=9, slow=.006, spread=5); t = T(sec); return fade(room(x * np.exp(-np.maximum(t - .05, 0) * 9.5), .8, .16)[:int(.8 * SR)], .001, .12)

# ---------- drums ----------
def skin(sec, f0, L, drop, tau, slap, tone, seed, drive=1.6):
    t = T(sec); w = 1 + drop * np.exp(-t / tau); ph = np.cumsum(f0 * w) / SR; x = sum(v * np.sin(TAU * r * ph) * np.exp(-d * t) for r, v, d in L); k = min(sec, .25); n = shape(noise(k, seed), lambda q: low(tone)(q) * high(120)(q)); x[:len(n)] += n * np.exp(-T(k) * 48) * slap; return np.tanh(x * drive) / np.tanh(drive)
def drum(m): return fade(room(skin(2.0, 55, [(1, 1, 3.6), (1.59, .60, 6), (2.14, .42, 8.5), (2.30, .32, 9.5), (2.65, .24, 12), (2.92, .18, 15), (3.6, .13, 20), (4.6, .08, 28)], .42, .020, .30, 1700, 4), 1.7, .30)[:int(2.6 * SR)], 0, .6)
def tom(m): return fade(room(skin(.8, 104, [(1, 1, 11), (1.59, .5, 17), (2.14, .32, 22), (2.65, .2, 30), (3.5, .12, 40)], .22, .014, .22, 2600, 6, 1.2), .6, .14)[:int(.9 * SR)], 0, .2)
def rim(m): return fade(room(partials(.2, [(640, 1, 62), (1490, .7, 80), (2270, .42, 95), (3900, .2, 130)], 3, .0004), .5, .10)[:int(.35 * SR)], 0, .1)
def shaker(m): x = noise(.13, 8); return fade(shape(x, lambda q: high(4300)(q) * low(11000)(q)) * env(.13, (0, 0), (.022, 1), (.05, .35), (.13, 0)), 0, .02)
def sleigh(m):
    r = rng(12); y = np.zeros(int(.6 * SR))
    for i in range(34):
        s = int(min(.30, r.exponential(.055)) * SR) if i else 0; t = np.arange(len(y) - s) / SR; f = r.uniform(3300, 6100); q = f * np.array([1, 1.42, 1.93, 2.4]) * r.uniform(.98, 1.02, 4); q = q[q < 14500]; y[s:] += r.uniform(.25, 1) * np.exp(-s / SR * 6) * (np.array([1, .8, .5, .35])[:len(q), None] * np.sin(TAU * q[:, None] * t + r.uniform(0, 6, (len(q), 1)))).sum(0) * np.exp(-t * r.uniform(11, 22))
    return fade(y, 0, .15)
def anvil(m): return fade(room(partials(1.1, [(1130, .7, 6.5), (1136, .4, 6), (2310, 1, 8), (3190, .7, 10), (4420, .5, 13), (5870, .32, 18), (7400, .2, 26)], 6, .0004), .9, .12)[:int(1.2 * SR)], 0, .3)
def swell(m): sec = 2.7; x = shape(noise(sec, 21), lambda q: high(900)(q) * low(7800)(q)) + .5 * shape(noise(sec, 22), peaks([(1450, 60, 6), (2130, 70, 6), (3260, 90, 6), (4710, 110, 5), (6200, 140, 4)])); return fade(x * env(sec, (0, 0), (.6, .06), (1.3, .25), (1.85, 1), (1.95, .8), (2.7, 0)) , .01, .1)
def deep(m): return fade(room(skin(3.4, 41, [(1, 1, 1.5), (1.51, .5, 2.4), (2.02, .35, 3.4), (2.61, .22, 5), (3.3, .14, 7)], .6, .05, .12, 700, 9, 2.0), 2.4, .5, dark=1500)[:int(4.2 * SR)], 0, 1.4)

K1, V1, S1, C1 = (.85, 2.5), (.75, 2.2), (1.0, 3.5), (1.0, 3.5)
BAND = {
    'cello': [(cello, m, *K1, 1) for m in (38, 45, 52, 59)], 'violin': [(violin, m, *V1, 2) for m in (62, 69, 76, 83)], 'strings': [(strings, m, *S1, 1) for m in (40, 50, 60, 70)], 'shiver': [(shiver, m, .7, 2.8, 1) for m in (57, 69)],
    'choir': [(choir, m, *C1, 1) for m in (48, 60, 69, 77)], 'flute': [(flute, m, .55, 2.1, 1) for m in (69, 78)], 'horn': [(horn, m, .65, 2.2, 0) for m in (48, 57, 66)],
    'harp': [(harp, m, 0, 0, 1) for m in (46, 57, 67, 78)], 'cither': [(cither, m, 0, 0, 2) for m in (57, 67, 77)], 'pizz': [(pizz, m, 0, 0, 1) for m in (48, 62)], 'bass': [(bass, 38, 0, 0, 0)], 'piano': [(piano, m, 0, 0, 0) for m in (38, 50, 61, 72)],
    'celesta': [(celesta, m, 0, 0, 2) for m in (72, 84)], 'ice': [(ice, 81, 0, 0, 2)], 'bell': [(bell, 57, 0, 0, 1)], 'stab': [(stab, m, 0, 0, 1) for m in (40, 50, 62)],
    'drum': [(drum, 0, 0, 0, 1)], 'tom': [(tom, 0, 0, 0, 1)], 'rim': [(rim, 0, 0, 0, 2)], 'shaker': [(shaker, 0, 0, 0, 2)], 'sleigh': [(sleigh, 0, 0, 0, 2)], 'anvil': [(anvil, 0, 0, 0, 2)], 'swell': [(swell, 0, 0, 0, 1)], 'deep': [(deep, 0, 0, 0, 0)],
}
