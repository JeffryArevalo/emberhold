# Contact sheet of finished pictures: python src/art/view.py PREFIX OUT.png [columns] [cell size]
import sys, os
from PIL import Image, ImageDraw
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'pics'); pre, to = sys.argv[1:3]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 10; c = int(sys.argv[4]) if len(sys.argv) > 4 else 150
L = sorted(f for f in os.listdir(d) if f.startswith(tuple(pre.split(',')))); S = Image.new('RGB', (n * c, ((len(L) + n - 1) // n) * (c + 16)), (34, 42, 68)); g = ImageDraw.Draw(S)
for i, f in enumerate(L): im = Image.open(os.path.join(d, f)).convert('RGBA'); im.thumbnail((c - 6, c - 6), Image.LANCZOS); S.paste(im, (i % n * c + 3, i // n * (c + 16) + 2), im); g.text((i % n * c + 6, i // n * (c + 16) + c), f[:-4], fill=(255, 230, 190))
S.save(to); print(len(L), S.size)
