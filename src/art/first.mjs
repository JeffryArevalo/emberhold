// The picture behind the loading bar: the title scene, small and out of focus, in four shapes. When the game is ready it seems to come into focus.
//   node src/art/first.mjs     writes art/first.json, build.mjs puts it into the page. Run it again when the title scene looks different.
// Needs the same as cards.mjs: Chrome, playwright-core (PLAYWRIGHT=path of a file next to its node_modules), Python with Pillow, a finished game (PAGE=file, else index.html next to src).
import fs from 'fs'; import path from 'path'; import { createRequire } from 'module'; import { fileURLToPath, pathToFileURL } from 'url'; import { execFileSync } from 'child_process';
const here = path.dirname(fileURLToPath(import.meta.url)), out = path.join(here, 'out'), page = process.env.PAGE || path.join(here, '../../index.html');
const SHAPES = { tall: [390, 690, 240], tablet: [820, 1130, 300], wide: [1536, 800, 420], low: [844, 370, 380] };
const pw = createRequire(process.env.PLAYWRIGHT || import.meta.url)('playwright-core'), b = await pw.chromium.launch({ channel: 'chrome', args: ['--use-angle=d3d11', '--ignore-gpu-blocklist'] });
for (const [name, [w, h]] of Object.entries(SHAPES)) {
  const p = await (await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1 })).newPage(); await p.goto(pathToFileURL(page) + '?test'); await p.waitForFunction(() => window.EH && EH.Game.mode === 'title' && !document.querySelector('#load'), null, { timeout: 90000 });
  await p.addStyleTag({ content: 'body > :not(#world) { display: none !important; }' }); await p.waitForTimeout(400); await p.evaluate(() => { EH.Cam.yaw = -.35; }); await p.waitForTimeout(60); await p.screenshot({ path: path.join(out, `first_${name}.png`) }); await p.close();
}
await b.close();
fs.writeFileSync(path.join(out, 'first.py'), `
import sys, os, io, json, base64
from PIL import Image, ImageFilter
out, target, shapes = sys.argv[1], sys.argv[2], json.loads(sys.argv[3]); R = {}
for k, (w, h, n) in shapes.items():
    im = Image.open(os.path.join(out, f'first_{k}.png')).convert('RGB').resize((n, round(n * h / w)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.7)); f = io.BytesIO(); im.save(f, 'WEBP', quality=66, method=6); R[k] = 'data:image/webp;base64,' + base64.b64encode(f.getvalue()).decode(); print(k, im.size, len(f.getvalue()), 'bytes')
json.dump(R, open(target, 'w'))
`); process.stdout.write(execFileSync('python', [path.join(out, 'first.py'), out, path.join(here, 'first.json'), JSON.stringify(SHAPES)]).toString());
