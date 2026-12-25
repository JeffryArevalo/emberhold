"""The storyteller, the people of the settlement and their crowds. Spoken with the open Kokoro voice model (Apache 2.0 licence, so the clips may be published).
   python voice.py <folder with model.onnx, voices.bin, config.json> [try]      "try" compares voices. Writes ../js/voice.js"""
import base64, io, json, os, subprocess, sys, site
sys.path.append(site.getusersitepackages())
import numpy as np, onnxruntime as ort
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lines import *
K = sys.argv[1]; OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True); SR = 24000
vocab = json.load(open(os.path.join(K, 'config.json'), encoding='utf-8'))['vocab']; voices = np.load(os.path.join(K, 'voices.bin'), allow_pickle=False)
opt = ort.SessionOptions(); opt.intra_op_num_threads = 6; model = ort.InferenceSession(os.path.join(K, 'model.onnx'), opt, providers=['CPUExecutionProvider'])
def speak(text, voice, speed):
    ids = [vocab[ch] for ch in text]; mix = sum(voices[n] * w for n, w in voice); a = model.run(None, {'tokens': np.array([[0, *ids, 0]], np.int64), 'style': mix[len(ids)].astype(np.float32), 'speed': np.array([speed], np.float32)})[0].reshape(-1)
    loud = np.where(np.abs(a) > .012)[0]; a = a[max(0, loud[0] - 240):loud[-1] + 1200]; return a / np.abs(a).max() * .9
def save(name, a):
    p = os.path.join(OUT, name + '.wav'); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', p], input=a.astype(np.float32).tobytes(), check=True); return p
def pitch(a):
    f = []
    for s in range(0, len(a) - 1200, 480):
        w = a[s:s + 1200]
        if np.sqrt((w * w).mean()) < .06: continue
        r = np.correlate(w, w, 'full')[1199:]; lo, hi = SR // 320, SR // 60; k = lo + int(np.argmax(r[lo:hi]))
        if r[k] > .45 * r[0]: f.append(SR / k)
    return (round(float(np.median(f))), round(float(np.std(12 * np.log2(np.array(f) / np.median(f)))), 1)) if f else (0, 0)
if 'try' in sys.argv:
    L = [('bm_george', [('bm_george', 1)]), ('bm_lewis', [('bm_lewis', 1)]), ('bm_fable', [('bm_fable', 1)]), ('bm_daniel', [('bm_daniel', 1)]), ('geo_lewis', [('bm_george', .6), ('bm_lewis', .4)]), ('geo_fable', [('bm_george', .55), ('bm_fable', .45)]), ('bf_emma', [('bf_emma', 1)]), ('bf_isabella', [('bf_isabella', 1)])]
    for n, v in L:
        P = []
        for w in ('in0', 'ch2', 'ch4', 'end2'): t = TALE[w]; a = speak(t[1], v, t[2]); save(f'try_{n}_{w}', a); P.append((*pitch(a), round(len(a) / SR, 1)))
        print(n, P, flush=True)
    sys.exit()
def ff(a, chain):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', chain, '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-'], input=a.astype(np.float32).tobytes(), capture_output=True, check=True); return np.frombuffer(r.stdout, np.float32).copy()
rng = np.random.default_rng(7)
def hall(a, sec, wet, gap=.03, dark=6):
    n = int(SR * sec); t = np.arange(n) / SR; x = rng.standard_normal(n) * np.exp(-t * 6.9 / sec); k = np.exp(-np.arange(24) / dark); x = np.convolve(x, k / k.sum(), 'same'); x[:int(gap * SR)] = 0; x /= np.sqrt((x * x).sum()); N = len(a) + n; F = 2 ** int(np.ceil(np.log2(N))); return np.pad(a, (0, n)) + wet * np.fft.irfft(np.fft.rfft(a, F) * np.fft.rfft(x, F), F)[:N]
def loud(a, want):
    """the same loudness for all clips, measured over the voiced parts"""
    n = 1200; e = np.array([np.sqrt((a[i:i + n] ** 2).mean()) for i in range(0, len(a) - n, n)]); v = np.sqrt((np.sort(e)[-max(1, len(e) // 2):] ** 2).mean()); a = a * want / (v + 1e-9); return np.where(np.abs(a) > .8, np.sign(a) * (.8 + .18 * np.tanh((np.abs(a) - .8) / .18)), a)
def end(a, f=.35):
    q = np.where(np.abs(a) > .004)[0][-1] + 200; a = a[:q].copy(); n = min(int(f * SR), len(a)); a[-n:] *= np.linspace(1, 0, n) ** 1.4; return a
def tale(a): a = ff(a, 'rubberband=pitch=0.955:formant=shifted,highpass=f=65,bass=g=3:f=150,equalizer=f=380:t=q:w=1:g=-2,equalizer=f=3100:t=q:w=1:g=3,treble=g=2:f=7500,acompressor=threshold=0.12:ratio=3:attack=6:release=120:makeup=2'); return end(loud(hall(a, 1.3, .16), .22), .5)
def pack(name, a, rate='40k'):
    p = save(name, a); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', p, '-c:a', 'libmp3lame', '-b:a', rate, '-ac', '1', '-ar', '24000', '-write_xing', '0', '-id3v2_version', '0', p[:-3] + 'mp3'], check=True); return base64.b64encode(open(p[:-3] + 'mp3', 'rb').read()).decode()
V = {}; NARRATOR = [('bm_george', 1)]
if 'only' in sys.argv:                             # python voice.py <folder> only in3 end2 : just these lines, everything else stays as it is
    p = os.path.join(HERE, '..', 'js', 'voice.js'); s = io.open(p, encoding='utf-8').read()
    for w in sys.argv[sys.argv.index('only') + 1:]: q = f'"{w}":"'; s = s if q in s else s.replace('VOICE = {', 'VOICE = {' + q + '",', 1); a = s.index(q) + len(q); s = s[:a] + pack('v_' + w, tale(speak(TALE[w][1], NARRATOR, TALE[w][2]))) + s[s.index('"', a):]; print(w, 'done')
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s); sys.exit()
for w, (_, t, s) in TALE.items(): V[w] = pack('v_' + w, tale(speak(t, NARRATOR, s)))
P = {}
for g, L in FOLK.items():
    P[g] = [[pack(f'p_{g}{i}{j}', end(loud(hall(ff(speak(t, [(v, 1)], s), f'rubberband=pitch={p}:formant=shifted,highpass=f=110,equalizer=f=3000:t=q:w=1:g=2'), .5, .10), .24), .12), '32k') for j, (_, t, s) in enumerate(CHAT)] for i, (v, p) in enumerate(L)]
# crowds
ALL = ['am_michael', 'am_fenrir', 'am_puck', 'am_onyx', 'am_eric', 'bm_george', 'bm_daniel', 'bm_fable', 'af_heart', 'af_bella', 'af_nicole', 'af_kore', 'bf_emma', 'bf_isabella', 'af_sarah', 'af_sky']
def bend(a, k): n = int(len(a) / k); return np.interp(np.arange(n) * k, np.arange(len(a)), a)
def together(L, sec):
    y = np.zeros(int(sec * SR))
    for a, s, v in L: i = int(s * SR); a = a[:len(y) - i]; y[i:i + len(a)] += a * v
    return y
shout = [speak('huɹˈA!', [(v, 1)], .82) for v in ALL] + [speak('jˈɛə!', [(v, 1)], .7) for v in ALL[::2]]; y = [(bend(a, rng.uniform(.9, 1.16)), abs(rng.normal(0, .16)) + (.75 if i % 3 == 0 else 0), rng.uniform(.5, 1)) for i, a in enumerate(shout)] + [(bend(a, rng.uniform(1.0, 1.25)), rng.uniform(.7, 1.3), rng.uniform(.3, .6)) for a in shout[:12]]
clap = np.zeros(int(3 * SR))
for _ in range(150): i = int(rng.uniform(.5, 2.7) * SR); n = 420; clap[i:i + n] += np.convolve(rng.standard_normal(n), np.ones(3) / 3, 'same') * np.exp(-np.arange(n) / 70) * rng.uniform(.2, 1) * np.sin(np.pi * (i / SR - .4) / 2.5)
cheer = end(loud(hall(together(y, 3.0) + .5 * clap, 1.6, .5, dark=9), .20), .9); V['cheer'] = pack('c_cheer', cheer)
oh = end(loud(hall(together([(bend(speak('ˈO.', [(v, 1)], .75), rng.uniform(.9, 1.1)), abs(rng.normal(0, .07)), rng.uniform(.5, 1)) for v in ALL], 1.4), 1.2, .5, dark=9), .18), .5); V['oh'] = pack('c_oh', oh, '32k')
grains = []
for v, w in zip(ALL, ['in2', 'ch1', 'ch3', 'ch5', 'ch7', 'in0', 'ch2', 'ch4']): grains += [bend(a, rng.uniform(.92, 1.1)) for a in [speak(TALE[w][1], [(v, 1)], 1.0)]]
L = 8.0; m = np.zeros(int((L + 1.2) * SR))
for a in grains * 3:
    s = 0.0; sp = rng.uniform(.10, .5)
    while s < L + .9:
        n = int(rng.uniform(.28, .75) * SR); i = rng.integers(0, max(1, len(a) - n)); g = a[i:i + n] * np.hanning(len(a[i:i + n])) ** .4; j = int(s * SR); g = g[:len(m) - j]; m[j:j + len(g)] += g * sp; s += n / SR * rng.uniform(.8, 2.4)
m = ff(m, 'lowpass=f=1700,highpass=f=140'); m = hall(m, .9, .5, dark=9)[:len(m)]; n, k = int(L * SR), int(.8 * SR); q = m[:n].copy(); w = np.linspace(0, 1, k); q[:k] = m[:k] * np.sqrt(w) + m[n:n + k] * np.sqrt(1 - w); q = loud(q, .16); V['murmur'] = pack('c_murmur', np.concatenate([q[-int(.05 * SR):], q, q[:int(.09 * SR)]]), '32k')
io.open(os.path.join(HERE, '..', 'js', 'voice.js'), 'w', encoding='utf-8').write('/* Made by audio/voice.py: the storyteller, the crowds (VOICE) and the people (CHATS: man, woman, child). */\nconst VOICE = ' + json.dumps(V, separators=(',', ':')) + ', CHATS = ' + json.dumps(P, separators=(',', ':')) + ';\n')
print('KB', round(sum(len(x) for x in V.values()) * .75 / 1024), round(sum(len(c) for g in P.values() for v in g for c in v) * .75 / 1024), {k: round(len(v) * .75 / 5120, 1) for k, v in V.items()})
