"""Shows sounds as pictures: python look.py out.png a.wav b.wav …   (left: loudness over time, right: pitch from 50 Hz to 11 kHz over time)"""
import sys, wave, numpy as np
from PIL import Image, ImageDraw
def read(p):
    with wave.open(p, 'rb') as w: x = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(float) / 32768; x = x.reshape(-1, w.getnchannels()).mean(1); return x, w.getframerate()
def picture(p, W=300, H=170):
    x, sr = read(p); n = 2048; hop = max(1, (len(x) - n) // W) if len(x) > n else 1; x = np.pad(x, (0, max(0, n + hop * W - len(x)))); f = np.geomspace(50, min(11000, sr * .49), H); S = np.empty((H, W)); w = np.hanning(n)
    for i in range(W): s = np.abs(np.fft.rfft(x[i * hop:i * hop + n] * w)) / n * 4; S[:, i] = np.interp(f, np.arange(len(s)) * sr / n, s)
    d = np.clip((20 * np.log10(S + 1e-6) + 78) / 70, 0, 1)[::-1]; rgb = np.stack([np.clip(d * 2.2, 0, 1), np.clip(d * 2.2 - .7, 0, 1), np.clip(.25 + d * 1.2 - 1.3 * np.clip(d - .4, 0, 1), 0, 1)], -1); im = Image.fromarray((rgb * 255).astype(np.uint8)); w2 = Image.new('RGB', (W, 34), (12, 14, 30)); D = ImageDraw.Draw(w2); k = max(1, len(x) // W)
    for i in range(W): s = x[i * k:(i + 1) * k]; D.line((i, 17 - 16 * s.max(), i, 17 - 16 * s.min()), (140, 200, 255))
    o = Image.new('RGB', (W, H + 34 + 13)); o.paste(w2, (0, 13)); o.paste(im, (0, 47)); rms = 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); ImageDraw.Draw(o).text((3, 0), f"{p.replace(chr(92), '/').split('/')[-1][:-4]}  {len(x) / sr:.1f}s  {rms:.0f} dB", (255, 255, 255)); return o
if __name__ == '__main__':
    P = [picture(p) for p in sys.argv[2:]]; c = min(6, len(P)); w, h = P[0].size; o = Image.new('RGB', (c * (w + 4), -(-len(P) // c) * (h + 4)))
    for i, q in enumerate(P): o.paste(q, (i % c * (w + 4), i // c * (h + 4)))
    o.save(sys.argv[1]); print(o.size)
