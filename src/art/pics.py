# Packs the finished pictures (art/out/pics) for the game: js/icons.js (small ones), js/pics.js (buildings, heads, stories).
import os, io, base64
from PIL import Image, ImageFilter
here = os.path.dirname(os.path.abspath(__file__)); d = os.path.join(here, 'out', 'pics')
def data(im, q, **k): b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=6, **k); return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
def soft(im, r=3.2, dy=3, a=.55):                      # a soft dark edge, so that a picture stands out on every background
    w, h = im.size; big = Image.new('RGBA', (w, h), (0, 0, 0, 0)); sh = Image.new('L', (w, h), 0); sh.paste(im.getchannel('A'), (0, dy)); sh = sh.filter(ImageFilter.GaussianBlur(r)).point(lambda v: int(v * a)); big.paste((14, 16, 34, 255), (0, 0), sh); big.putalpha(sh); return Image.alpha_composite(big, im)
def write(name, var, items): t = f'/* made by art/pics.py */\nconst {var} = {{\n' + ',\n'.join(f'  {k}: "{v}"' for k, v in items) + '\n};\n'; open(os.path.join(here, '../js', name), 'w', newline='\n').write(t); print(name, len(items), 'pictures', len(t) // 1024, 'KB')
def load(f, size=None): im = Image.open(os.path.join(d, f + '.png')).convert('RGBA'); return im.resize(size, Image.LANCZOS) if size else im
F = sorted(f[:-4] for f in os.listdir(d) if f.endswith('.png'))
def warm(im):                                         # yellow turns into the warm gold of the buttons
    import colorsys; import numpy as np; a = np.asarray(im).astype(np.float32) / 255; r, g, b = a[..., 0], a[..., 1], a[..., 2]; mx, mn = a[..., :3].max(-1), a[..., :3].min(-1); d = np.maximum(mx - mn, 1e-5); s = d / np.maximum(mx, 1e-5); h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60; k = np.clip((h - 36) / 6, 0, 1) * np.clip((72 - h) / 8, 0, 1) * np.clip((s - .30) / .25, 0, 1); h2 = h - k * (h - 36) * .62; c = mx - mn; x = c * (1 - np.abs((h2 / 60) % 2 - 1)); n = np.stack([mx, mn + x, mn], -1); t = ((h2 >= 0) & (h2 < 60) & (k > 0))[..., None]; o = a.copy(); o[..., :3] = np.where(t, n, a[..., :3]); return Image.fromarray((np.clip(o, 0, 1) * 255 + .5).astype(np.uint8))
write('icons.js', 'ICONS', [(f[2:], data(soft(warm(load(f, (150, 150))), 3, 3), 86, alpha_quality=88)) for f in F if f.startswith('i_') and f != 'i_isle'])
house = [f for f in F if not f.startswith(('i_', 'h_')) and f not in ('logo', 'cap')]; logo = load('logo'); logo = logo.crop(logo.getbbox()); logo = logo.resize((960, round(960 * logo.height / logo.width)), Image.LANCZOS); print('logo', logo.size)
write('pics.js', 'PICS', [(f, data(load(f, (288, 270)), 78, alpha_quality=80)) for f in house] + [(f, data(load(f, (216, 216)), 82, alpha_quality=84)) for f in F if f.startswith('h_') and f not in ('h_deer', 'h_owl')] + [('logo', data(logo, 88, alpha_quality=88)), ('cap', data(load('cap'), 84, alpha_quality=88))])
