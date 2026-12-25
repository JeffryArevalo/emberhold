"""Calculates the sounds and packs them as small mp3 files into ../js/samples.js.   python make.py [names…]   (only these are made again)
   Samples stay as wav files in out/, so they can be looked at with look.py."""
import base64, io, json, os, subprocess, sys, time, wave
import numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True); sys.path.insert(0, HERE)
from tone import SR, norm
from band import BAND
try: from noises import NOISES
except ImportError: NOISES = {}
RATE = {0: ('24000', '32k'), 1: ('24000', '40k'), 2: ('32000', '56k'), 3: ('32000', '64k')}          # quality: samples and bits a second
def path(name, m): return os.path.join(OUT, f'{name}{m or ""}')
def one(job):
    name, i = job; f, m, a, L, q = (BAND.get(name) or NOISES[name])[i]; x = norm(f(m) if name in BAND else f()); p = path(name, m if name in BAND else i)
    with wave.open(p + '.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
    rate, v = RATE[q]; subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', p + '.wav', '-c:a', 'libmp3lame', '-b:a', v, '-ac', '1', '-ar', rate, '-write_xing', '0', '-id3v2_version', '0', p + '.mp3'], check=True)
    return name, i, len(x) / SR
if __name__ == '__main__':
    want = sys.argv[1:]; ALL = {**BAND, **NOISES}; jobs = [(n, i) for n, L in ALL.items() for i in range(len(L)) if not want or n in want]; t0 = time.time()
    with ProcessPoolExecutor(6) as ex:
        for r in ex.map(one, jobs): pass
    pack = {}; size = {}
    for n, L in ALL.items():
        for i, (f, m, a, l, q) in enumerate(L):
            p = path(n, m if n in BAND else i) + '.mp3'
            if os.path.exists(p):
                with wave.open(p[:-3] + 'wav') as w: x = np.abs(np.frombuffer(w.readframes(int(.3 * SR)), '<i2').astype(float))
                b = open(p, 'rb').read(); on = round(float(np.argmax(x > x.max() * .12)) / SR, 4); size[n] = size.get(n, 0) + len(b); pack.setdefault(n, []).append([m or 60, a, l, on, base64.b64encode(b).decode()])
    io.open(os.path.join(HERE, '..', 'js', 'samples.js'), 'w', encoding='utf8').write('/* Made by audio/make.py: [note, start of the loop, length of the loop, when it gets loud, mp3] for every sample. */\nconst SAMPLES = ' + json.dumps(pack, separators=(',', ':')) + ';\n')
    print(len(jobs), 'made in', round(time.time() - t0), 's;', round(sum(size.values()) / 1024), 'KB:', {k: round(v / 1024) for k, v in size.items()})
