"""The noises of the valley, calculated. NOISES[name] = [(function, 0, start of the loop, length of the loop, quality), …]; several entries are variants."""
import numpy as np
from tone import *
def clicks(sec, rate, lo, hi, d, seed, curve=None):
    """crackling: many tiny bursts, each with an own pitch"""
    r = rng(seed); n = int(sec * SR); y = np.zeros(n)
    for s in np.sort(r.uniform(0, sec, int(sec * rate))):
        v = r.uniform(.15, 1) ** 2.2 * (1 if curve is None else curve(s)); k = int(.03 * SR); i = int(s * SR); f = np.exp(r.uniform(np.log(lo), np.log(hi))); t = np.arange(k) / SR; g = v * (np.sin(TAU * f * t + r.uniform(0, 6)) * .6 + r.standard_normal(k) * .5) * np.exp(-t * d * r.uniform(.6, 1.6)); m = min(k, n - i); y[i:i + m] += g[:m]
    return y
def burst(sec, d, lo, hi, seed=0): return shape(noise(sec, seed), lambda q: high(lo)(q) * low(hi)(q)) * np.exp(-T(sec) * d)
def sweep(sec, F, E, q, seed): return moving_band(noise(sec, seed), env(sec, *F), q) * env(sec, *E)
def tone(sec, f, H, seed=0, jitter=0.0):
    """a voice: f = pitch for every sample, H(k, f) = loudness of partial k"""
    ph = np.cumsum(f * (1 + jitter * smooth_noise(sec, 90, seed))) / SR; x = np.zeros(len(ph)); k = 1
    while k * f.min() < 9000 and k < 50: x += H(k, f) * np.sin(TAU * k * ph) * (k * f < SR * .46); k += 1
    return x
def loop(x, L, m=.35):
    """a noise that repeats every L seconds; x is a little longer than L"""
    n, k = int(L * SR), int(m * SR); y = x[:n].copy(); w = np.linspace(0, 1, k); y[:k] = x[:k] * np.sqrt(w) + x[n:n + k] * np.sqrt(1 - w); return np.concatenate([y[-int(.05 * SR):], y, y[:int(.09 * SR)]])

# ---------- the interface: wood, paper, iron ----------
def tap(): return fade(mix((partials(.09, [(1180, 1, 92), (1890, .5, 120), (2950, .25, 170)], 1, .0004), 0, 1), (burst(.02, 300, 1500, 9000, 2), 0, .5)), 0, .03)
def sheet(): return fade(mix((sweep(.26, [(0, 420), (.2, 2500)], [(0, 0), (.05, 1), (.15, .35), (.26, 0)], 1.1, 3), 0, 1), (partials(.12, [(210, 1, 40), (390, .5, 55)], 2, .002), .10, .55), (clicks(.24, 60, 1500, 5000, 260, 4), 0, .35)), 0, .04)
def close(): return fade(mix((sweep(.20, [(0, 2300), (.2, 450)], [(0, 0), (.02, 1), (.10, .35), (.20, 0)], 1.1, 5), 0, 1), (partials(.10, [(170, 1, 46), (330, .5, 60)], 2, .002), .07, .6)), 0, .04)
def card(): return fade(mix((sweep(.30, [(0, 2600), (.12, 4200), (.3, 1500)], [(0, 0), (.015, 1), (.06, .22), (.13, .75), (.30, 0)], .9, 6), 0, 1), (clicks(.28, 220, 1200, 6500, 380, 7, lambda s: 1 - s * 3), 0, .9)), 0, .05)
def paper(): return fade(mix((sweep(.95, [(0, 1500), (.4, 3300), (.95, 1700)], [(0, 0), (.05, .6), (.3, 1), (.62, .5), (.95, 0)], .8, 8), 0, .55), (clicks(.95, 260, 900, 6000, 300, 9, lambda s: np.sin(np.pi * min(1, s / .9 + .08))), 0, 1.1), (partials(.12, [(180, 1, 40), (340, .4, 60)], 3, .002), .74, .5)), 0, .06)
def lever(): return fade(mix((partials(.16, [(830, .6, 60), (2130, .7, 70), (3420, .5, 85), (5200, .3, 110)], 4, .0003), 0, .55), (partials(.22, [(410, 1, 42), (1240, .8, 52), (2630, .55, 62), (4100, .3, 80)], 5, .0003), .062, 1), (burst(.05, 90, 60, 700, 10), .062, .9)), 0, .06)
def valve():
    y = [(partials(.12, [(1520 + 60 * i, .7, 75), (2890, .5, 95), (4300, .3, 120)], i, .0003), .036 * i, .30 + .13 * i) for i in range(4)]; return fade(mix(*y, (sweep(.55, [(0, 160), (.18, 420), (.55, 200)], [(0, 0), (.13, .2), (.2, 1), (.55, 0)], .7, 11), 0, 1.5), (clicks(.5, 40, 900, 3500, 200, 12), .1, .4)), 0, .1)
def knock(): k = lambda p: partials(.16, [(185 * p, 1, 38), (322 * p, .7, 46), (540 * p, .35, 60), (1100 * p, .12, 90)], 6, .0008); return fade(mix((k(1), 0, .8), (k(.86), .115, 1), (burst(.02, 200, 200, 2500, 1), 0, .15), (burst(.02, 200, 200, 2500, 2), .115, .2)), 0, .05)
def thud(): return fade(mix((np.sin(glide(.4, 128, 50, .03)) * np.exp(-T(.4) * 14), 0, 1), (burst(.32, 15, 200, 2300, 12), 0, .75), (clicks(.34, 420, 900, 5200, 330, 13, lambda s: np.exp(-s * 9)), 0, .85), (partials(.15, [(420, 1, 50), (910, .5, 70)], 7, .0005), .012, .35)), 0, .1)
def crumble():
    r = rng(14); y = [(partials(.2, [(f := r.uniform(240, 520), 1, 40), (f * 2.1, .6, 55), (f * 3.7, .3, 75)], i, .0006), s, .9 - .45 * s) for i, s in enumerate([0, .09, .16, .27, .33, .47, .60])]; return fade(mix(*y, (clicks(1.0, 200, 700, 5000, 240, 15, lambda s: np.exp(-s * 2.6)), 0, .9), (burst(.8, 5, 90, 900, 16), .12, .8), (np.sin(glide(.5, 90, 44, .05)) * np.exp(-T(.5) * 9), .3, .7)), 0, .2)

# ---------- work ----------
def chop(): return room(mix((partials(.24, [(395, 1, 44), (842, .75, 56), (1490, .45, 74), (2600, .22, 100)], 1, .0004), 0, 1), (burst(.05, 130, 900, 7000, 2), 0, .85), (clicks(.16, 90, 1200, 5200, 300, 3, lambda s: np.exp(-s * 14)), .01, .5)), .45, .10)
def pick(): return room(mix((partials(.4, [(2340, .8, 20), (3910, .65, 26), (5620, .4, 34), (7900, .2, 46)], 2, .0003), 0, .8), (burst(.14, 42, 300, 4200, 4), 0, 1), (clicks(.22, 130, 1500, 6500, 300, 5, lambda s: np.exp(-s * 12)), .02, .6)), .6, .14)
def hammer(): return room(mix((partials(.2, [(262, 1, 42), (560, .6, 52), (1180, .35, 70)], 3, .0005), 0, 1), (partials(.22, [(2980, .5, 34), (4630, .3, 44), (6900, .15, 60)], 4, .0003), 0, .8), (burst(.03, 180, 800, 8000, 6), 0, .7)), .45, .10)
def saw():
    sec = 1.15; t = T(sec); e = env(sec, (0, 0), (.06, 1), (.42, .8), (.50, 0), (.60, 0), (.68, .8), (1.02, .65), (1.12, 0), (1.15, 0)); f = env(sec, (0, 80), (.45, 112), (.6, 70), (1.05, 96), (1.15, 90)); g = .35 + .65 * np.maximum(0, np.sin(TAU * np.cumsum(f) / SR)) ** 2; return room(shape(noise(sec, 7) * g, peaks([(980, 420, 1), (2250, 700, .9), (3900, 1300, .5)], .05)) * e, .4, .08)
def timber():
    sec = 1.35; t = T(sec); r = rng(8); rate = env(sec, (0, 9), (.8, 26), (1.35, 74)); ph = np.cumsum(rate) / SR; hit = np.diff(np.floor(ph + .18 * smooth_noise(sec, 25, 9)), prepend=0) > 0; x = hit * r.uniform(.4, 1, len(t)); wood_ = partials(.09, [(310, 1, 60), (640, .8, 70), (1130, .6, 85), (2050, .35, 110)], 9, .0003); cr = np.convolve(x, wood_)[:len(t)] * env(sec, (0, .25), (.9, .7), (1.3, 1), (1.35, .4))
    fall = sweep(.9, [(0, 300), (.6, 1100), (.9, 700)], [(0, 0), (.55, 1), (.75, .5), (.9, 0)], .8, 10); crash = mix((np.sin(glide(.9, 96, 38, .06)) * np.exp(-T(.9) * 6), 0, 1.3), (burst(1.1, 4.2, 80, 2600, 11), 0, 1.1), (clicks(1.0, 190, 500, 4200, 200, 12, lambda s: np.exp(-s * 4)), 0, 1.3)); return fade(room(mix((norm(cr), 0, .5), (norm(fall), 1.0, .55), (norm(crash), 1.72, 1)), 1.1, .2)[:int(3.4 * SR)], .001, .5)
def door():
    sec = .62; r = rng(9); t = T(sec); f = env(sec, (0, 420), (.2, 610), (.36, 540), (.62, 760)) * (1 + .05 * smooth_noise(sec, 30, 3)); cr = tone(sec, f, lambda k, f: 1 / k ** .9 * np.exp(-((k * f - 1300) / 1500) ** 2), 4, .02) * env(sec, (0, 0), (.05, .5), (.2, 1), (.3, .35), (.45, .8), (.62, 0)) * (.6 + .4 * np.abs(smooth_noise(sec, 70, 5)))
    return room(mix((partials(.12, [(690, .8, 60), (1720, .7, 75), (3050, .4, 90)], 5, .0003), 0, .8), (norm(cr), .06, .22), (partials(.25, [(118, 1, 24), (242, .7, 34), (505, .3, 50)], 6, .001), .60, 1), (burst(.05, 90, 200, 2600, 12), .60, .5)), .4, .1)

# ---------- fire and steam ----------
def ignite():
    y = [(burst(.03, 160, 2500, 11000, i), .11 * i, .5) for i in range(2)]; return fade(mix(*y, (sweep(2.3, [(0, 190), (.45, 900), (1.2, 480), (2.3, 260)], [(0, 0), (.16, .12), (.36, 1), (.8, .55), (2.3, 0)], .8, 13), .2, 1), (shape(noise(2.3, 14), low(150, 2)) * env(2.3, (0, 0), (.3, 1), (.9, .6), (2.3, 0)), .2, 2.4), (clicks(2.2, 34, 700, 5200, 170, 15, lambda s: np.exp(-s * .8)), .3, .9)), 0, .5)
def out(): return fade(mix((sweep(1.9, [(0, 4800), (.6, 2600), (1.9, 700)], [(0, 0), (.03, 1), (.5, .5), (1.9, 0)], .7, 16), 0, 1), (tone(1.6, env(1.6, (0, 150), (1.6, 46)), lambda k, f: 1 / k ** 1.6, 3, .02) * env(1.6, (0, 0), (.1, 1), (1.6, 0)), 0, .55), (clicks(1.4, 26, 900, 4200, 220, 17, lambda s: np.exp(-s * 1.6)), 0, .7)), 0, .3)
def steam(): return fade(mix((shape(noise(1.35, 18), lambda q: high(1900)(q) * low(9000)(q)) * env(1.35, (0, 0), (.025, 1), (.35, .72), (1.35, 0)), 0, 1), (sweep(1.35, [(0, 900), (1.35, 420)], [(0, 0), (.04, 1), (1.35, 0)], 1.4, 19), 0, .5)), 0, .2)
def blast(): return fade(room(np.tanh(1.7 * mix((np.sin(glide(1.5, 150, 34, .07)) * np.exp(-T(1.5) * 3.6), 0, 1.3), (shape(noise(1.5, 20), low(2600)) * np.exp(-T(1.5) * 6), 0, 1.5), (burst(.06, 60, 900, 12000, 21), 0, .9), (clicks(1.3, 150, 500, 4800, 170, 22, lambda s: np.exp(-s * 3)), .06, 1.0), (shape(noise(1.5, 23), low(320)) * np.exp(-T(1.5) * 2.6), 0, 2.6))), 1.5, .25)[:int(2.4 * SR)], 0, .7)
def twang(): return fade(mix((partials(.3, [(196 * k, 1 / k, 16 + 5 * k) for k in range(1, 12)], 3, .0006), 0, 1), (burst(.04, 120, 400, 5000, 4), 0, .5), (sweep(.34, [(0, 3400), (.34, 1100)], [(0, 0), (.05, 1), (.34, 0)], 2.2, 5), .03, .7)), 0, .06)
def whoosh(): return fade(mix((sweep(.85, [(0, 340), (.35, 1250), (.85, 520)], [(0, 0), (.3, 1), (.85, 0)], 1.1, 24), 0, 1), (clicks(.8, 60, 900, 4600, 220, 25, lambda s: np.sin(np.pi * min(1, s / .8))), 0, .8)), 0, .1)
def chug(): return fade(mix((shape(noise(.42, 26), lambda q: high(260)(q) * low(2400)(q)) * env(.42, (0, 0), (.02, 1), (.12, .4), (.42, 0)), 0, 1), (np.sin(glide(.3, 92, 58, .04)) * np.exp(-T(.3) * 16), 0, .8), (partials(.14, [(720, .5, 60), (1930, .3, 80)], 8, .0005), .16, .4)), 0, .1)

# ---------- weather ----------
def gust(): return fade(mix((sweep(3.6, [(0, 230), (1.1, 820), (2.0, 560), (3.6, 260)], [(0, 0), (.9, 1), (1.7, .55), (2.2, .75), (3.6, 0)], 1.3, 27), 0, 1), (sweep(3.6, [(0, 480), (1.2, 1180), (2.2, 860), (3.6, 520)], [(0, 0), (1.0, 1), (1.8, .3), (2.3, .6), (3.6, 0)], 9, 28), 0, .5), (shape(noise(3.6, 29), low(120)) * env(3.6, (0, 0), (1.0, 1), (3.6, 0)), 0, 2.2)), .02, .6)
def icecrack():
    """the sound of a big sheet of ice: high tones run ahead of the deep ones"""
    r = rng(30); y = []
    for s, v, f0, f1 in [(0, 1, 5200, 170), (.11, .5, 3900, 240), (.42, .75, 4600, 130), (.50, .4, 6100, 300), (.97, .6, 3600, 110), (1.35, .35, 5000, 260)]: d = r.uniform(.28, .5); y.append((np.sin(glide(d, f0, f1, .030)) * np.exp(-T(d) * 11), s, v)); y.append((burst(.05, 100, 1500, 12000, int(s * 100)), s, v * .8))
    return fade(room(mix(*y, (np.sin(glide(1.8, 70, 31, .1)) * np.exp(-T(1.8) * 2.3), .02, .9)), 2.6, .5, dark=3000, gap=.03)[:int(3.8 * SR)], 0, 1.2)
def drip():
    r = rng(31); y = [(np.sin(TAU * np.cumsum(f * (1 + 1.1 * T(.09) / .09 * .7)) / SR) * np.exp(-T(.09) * 42) * (1 - np.exp(-T(.09) / .002)), s, v) for s, f, v in [(0, 980, 1), (.23, 1320, .6), (.39, 860, .8), (.71, 1180, .7), (.80, 1540, .4), (1.12, 930, .9), (1.41, 1250, .5)]]; return fade(room(mix(*y), 1.3, .35)[:int(2.4 * SR)], 0, .6)
def wind(): sec = 9.0; b = noise(sec, 32); f = 300 + 130 * smooth_noise(sec, 1.1, 33) + 60 * smooth_noise(sec, 3, 34); return loop(moving_band(b, np.maximum(f, 90), .8) * (.62 + .30 * smooth_noise(sec, .9, 35)) + .8 * shape(noise(sec, 36), low(140)), 8.0, .8)
def gale():
    sec = 9.0; y = 0
    for i, (f0, w, q, v) in enumerate([(420, 170, 4.5, 1), (690, 260, 9, .75), (1080, 330, 14, .42)]): y = y + v * moving_band(noise(sec, 40 + i), np.maximum(f0 + w * smooth_noise(sec, 1.5, 50 + i) + w * .3 * smooth_noise(sec, 5, 55 + i), 120), q) * (.55 + .45 * smooth_noise(sec, 1.2, 60 + i))
    return loop(norm(y) + .22 * norm(shape(noise(sec, 65), lambda q: high(1500)(q) * low(6000)(q)) * (.6 + .4 * smooth_noise(sec, 2, 66))) + .5 * norm(shape(noise(sec, 67), low(110))), 8.0, .8)
def fire(): sec = 7.6; return loop(.40 * norm(shape(noise(sec, 70), lambda q: high(70)(q) * low(420, 1)(q)) * (.7 + .3 * smooth_noise(sec, 6, 71))) + .10 * norm(shape(noise(sec, 72), high(2500)) * (.6 + .4 * smooth_noise(sec, 5, 73))) + .85 * norm(clicks(sec, 15, 500, 5600, 190, 74)) + .3 * norm(clicks(sec, 60, 1500, 7000, 420, 75)), 7.0, .4)

# ---------- animals ----------
def formants(L): return lambda k, f: k ** -.55 * sum(a / np.sqrt(1 + ((k * f - F) / (w / 2)) ** 2) for F, w, a in L)
def howl():
    sec = 3.5; f = env(sec, (0, 250), (.35, 395), (.75, 505), (1.7, 520), (2.4, 478), (3.1, 390), (3.5, 310)) * (1 + .007 * np.sin(TAU * 5.1 * T(sec)) * np.clip(T(sec) - .8, 0, 1)); x = tone(sec, f, lambda k, f: (1, .55, .16, .07, .03, .015)[k - 1] if k < 7 else 0, 2, .003) * env(sec, (0, 0), (.25, .5), (.7, 1), (2.3, .8), (3.5, 0)); return fade(room(x + .02 * shape(noise(sec, 3), band(1100, 1)) * env(sec, (0, 0), (.6, 1), (3.5, 0)), 2.6, .5, dark=2200, gap=.05)[:int(5.0 * SR)], 0, 1.4)
def bark(p=1.0, seed=1): sec = .27; f = p * env(sec, (0, 270), (.035, 520), (.09, 460), (.27, 210)); x = tone(sec, f, formants([(760, 260, 1), (1500, 380, .75), (2650, 600, .4)]), seed, .10); n = shape(noise(sec, seed), peaks([(900, 500, 1), (1900, 800, .8)], .08)); return fade(room((norm(x) + .35 * norm(n)) * env(sec, (0, 0), (.012, 1), (.10, .7), (.27, 0)), .7, .16), 0, .15)
def bark2(): return bark(.88, 5)
def pant():
    y = []
    for i in range(7): s = .15; e = env(s, (0, 0), (.05, 1), (.15, 0)); y.append((shape(noise(s, 80 + i), peaks([(1150 if i % 2 else 1750, 700, 1), (3300, 1200, .5)], .02)) * e, .135 * i, .7 if i % 2 else 1))
    return fade(mix(*y), 0, .05)
def yelp(): sec = .30; f = env(sec, (0, 620), (.05, 1240), (.14, 980), (.30, 480)); return fade(room(tone(sec, f, formants([(1100, 420, 1), (2300, 700, .7)]), 6, .04) * env(sec, (0, 0), (.012, 1), (.16, .7), (.30, 0)), .7, .18), 0, .15)
def growl(): sec = 1.5; t = T(sec); f = env(sec, (0, 78), (.5, 96), (1.5, 70)); x = tone(sec, f, formants([(420, 260, 1), (980, 420, .7), (2100, 800, .3)]), 7, .12); return fade(room(norm(x * (.5 + .5 * np.abs(smooth_noise(sec, 46, 8)))) * env(sec, (0, 0), (.15, .7), (.8, 1), (1.5, 0)) + .12 * noise(sec, 9) * 0, .9, .16), 0, .3)
def raven():
    y = []
    for i, (s, d, v) in enumerate([(0, .34, 1), (.52, .30, .85), (1.02, .40, .7)]): f = env(d, (0, 172), (.08, 206), (d, 158)); y.append((norm(tone(d, f, formants([(1180, 340, 1), (1840, 460, .95), (2900, 760, .45)]), i, .14) * (.55 + .45 * np.abs(smooth_noise(d, 120, i)))) * env(d, (0, 0), (.03, 1), (d * .6, .8), (d, 0)), s, v))
    return fade(room(mix(*y), 2.0, .5, dark=2600, gap=.05)[:int(2.9 * SR)], 0, .8)
def owl():
    y = []
    for s, d, v in [(0, .30, .8), (.52, .16, .55), (.74, .55, 1)]: f = env(d, (0, 318), (d * .3, 352), (d, 326)); y.append((tone(d, f, lambda k, f: (1, .12, .05, .015)[k - 1] if k < 5 else 0, 1, .004) * env(d, (0, 0), (d * .25, 1), (d * .7, .8), (d, 0)), s, v))
    return fade(room(mix(*y), 2.2, .45, dark=1500, gap=.05)[:int(2.8 * SR)], 0, .8)

# ---------- snow ----------
def snow(): return fade(mix((burst(.16, 26, 300, 3000, 90), 0, 1), (clicks(.2, 700, 1200, 6500, 420, 91, lambda s: np.exp(-s * 16)), 0, 1.1), (np.sin(glide(.16, 150, 70, .02)) * np.exp(-T(.16) * 30), 0, .6)), 0, .06)
def slide(): return fade(mix((sweep(1.3, [(0, 900), (.5, 520), (1.3, 240)], [(0, 0), (.2, .6), (.55, 1), (1.3, 0)], .6, 92), 0, 1), (shape(noise(1.0, 93), low(170)) * env(1.0, (0, 0), (.08, 1), (1.0, 0)), .45, 1.8), (clicks(1.2, 160, 1200, 5200, 400, 94, lambda s: np.exp(-abs(s - .5) * 3)), 0, .4)), 0, .3)

W, G, F = (.05, 8.0), (.05, 8.0), (.05, 7.0)
NOISES = {n: [(f, 0, 0, 0, q)] for n, f, q in [('tap', tap, 2), ('sheet', sheet, 1), ('close', close, 1), ('card', card, 2), ('paper', paper, 1), ('lever', lever, 2), ('valve', valve, 1), ('knock', knock, 0), ('thud', thud, 1), ('crumble', crumble, 1),
    ('chop', chop, 1), ('pick', pick, 2), ('hammer', hammer, 2), ('saw', saw, 1), ('timber', timber, 1), ('door', door, 1), ('ignite', ignite, 1), ('out', out, 1), ('steam', steam, 1), ('twang', twang, 1), ('blast', blast, 1), ('whoosh', whoosh, 1), ('chug', chug, 0), ('gust', gust, 0), ('icecrack', icecrack, 1), ('drip', drip, 1),
    ('howl', howl, 0), ('pant', pant, 1), ('yelp', yelp, 1), ('growl', growl, 0), ('raven', raven, 1), ('owl', owl, 0), ('snow', snow, 1), ('slide', slide, 0)]}
NOISES['bark'] = [(bark, 0, 0, 0, 1), (bark2, 0, 0, 0, 1)]; NOISES['wind'] = [(wind, 0, *W, 0)]; NOISES['gale'] = [(gale, 0, *G, 0)]; NOISES['fire'] = [(fire, 0, *F, 1)]
