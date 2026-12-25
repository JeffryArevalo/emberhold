// The pictures for outside, taken from the real game: the preview picture for links, and the card on the website.
//   node src/art/cards.mjs [folder]     writes share.jpg next to src; into the folder also game-emberhold-scene.webp and -logo.webp
// Needs Chrome, playwright-core (PLAYWRIGHT=path of a file next to its node_modules), Python with Pillow, and the finished game (PAGE=file, else index.html next to src).
import fs from 'fs'; import path from 'path'; import { createRequire } from 'module'; import { fileURLToPath, pathToFileURL } from 'url'; import { execFileSync } from 'child_process';
const here = path.dirname(fileURLToPath(import.meta.url)), root = path.join(here, '../..'), out = path.join(here, 'out/pics'), page = process.env.PAGE || path.join(root, 'index.html'), folder = process.argv[2] ? path.resolve(process.argv[2]) : '';
const pw = createRequire(process.env.PLAYWRIGHT || import.meta.url)('playwright-core'), b = await pw.chromium.launch({ channel: 'chrome', args: ['--use-angle=d3d11', '--ignore-gpu-blocklist'] });
const shoot = async (name, w, h, cam, hour) => {          // an evening after the Great Frost, seen by a camera of its own
  const p = await (await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 2 })).newPage(); await p.goto(pathToFileURL(page) + '?test'); await p.waitForFunction(() => window.EH && EH.Game.mode !== 'load', null, { timeout: 90000 });
  await p.evaluate(([text, hour, cam]) => { const s = JSON.parse(text), b = s.b.find(b => b.k === 'beacon'), { Game, Scene, Cam } = EH; s.t = Math.floor(s.t / 24) * 24 + hour; b.lv = 4; b.left = b.to = 0; Game.load(s); Game.mode = 'end'; Scene.clock = hour; Scene.quiet = 1; Scene.auroraTo = Scene.aurora = 1.1; document.body.classList.add('quiet'); Cam.locked = true; Object.assign(Cam, cam, { y: 9, fly_: null, cover: 0, side: 0, cover_: 0, side_: 0 }); Cam.derive(); }, [fs.readFileSync(path.join(here, 'evening.json'), 'utf8'), hour, cam]);
  await p.waitForTimeout(2600); const f = path.join(here, 'out', name + '.png'); await p.screenshot({ path: f }); await p.close(); return f;
};
const [a, c] = await Promise.all([shoot('share_raw', 1200, 630, { x: -9.5, z: -5, dist: 57, yaw: .3, tilt: 10 }, 19.6), folder ? shoot('card_raw', 960, 600, { x: -6, z: -4, dist: 56, yaw: .3, tilt: 11 }, 19.6) : '']); await b.close();
fs.writeFileSync(path.join(here, 'out', 'cards.py'), `
import sys, os
from PIL import Image
raw, card, pics, root, folder = sys.argv[1:6]; logo = Image.open(os.path.join(pics, 'logo.png')); logo = logo.crop(logo.getbbox())
def shade(im, top, power):          # darker towards the top, so that the name can be read
    w, h = im.size; m = Image.new('L', (1, h)); m.putdata([int(255 * power * max(0, 1 - y / (h * top)) ** 1.3) for y in range(h)]); im.paste((10, 14, 40), (0, 0), m.resize((w, h))); return im
im = shade(Image.open(raw).convert('RGB').resize((1200, 630), Image.LANCZOS), .75, .55); L = logo.resize((548, round(548 * logo.height / logo.width)), Image.LANCZOS); im.paste(L, (40, 24), L); im.save(os.path.join(root, 'share.jpg'), quality=90, optimize=True, progressive=True)
if folder:
    shade(Image.open(card).convert('RGB').resize((960, 600), Image.LANCZOS), .7, .45).save(os.path.join(folder, 'game-emberhold-scene.webp'), quality=84, method=6); L = logo.resize((720, round(720 * logo.height / logo.width)), Image.LANCZOS); L.save(os.path.join(folder, 'game-emberhold-logo.webp'), quality=86, method=6)
`); process.stdout.write(execFileSync('python', [path.join(here, 'out', 'cards.py'), a, c, out, root, folder]).toString()); console.log('share.jpg', fs.statSync(path.join(root, 'share.jpg')).size, 'bytes');
