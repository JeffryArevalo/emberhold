# Builds the models with Blender, several at once, and packs them for the game.
#   python src/art/make.py            everything that is missing     python src/art/make.py shelter2 pine*   only these
# Names with i_ in front are small models for the pictures of the interface (icons.py), pl_ and pr_ are the places and props of the stories (places.py).
import sys, os, subprocess, json, hashlib, struct, zlib, base64, pickle, re
here = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(here, 'out'); os.makedirs(out, exist_ok=True)
if 'bpy' in sys.modules or '--inside' in sys.argv:
    sys.path.insert(0, here); import kit, models, models2, models3, models4, folk, icons, places, importlib, random, time; ALL = {**models.ALL, **{'i_' + k: v for k, v in icons.ICON.items()}, **places.PLACE}
    for name in sys.argv[sys.argv.index('--inside') + 1:]:
        t = time.time(); fn, o = ALL[name]; o = dict(o); kit.rnd.seed(int(hashlib.md5(re.sub(r'\d$', '', name).encode()).hexdigest()[:6], 16)); m = kit.Model(name, **o); fn(m); m.finish(); pickle.dump((m.out, m.idx, m.info), open(os.path.join(out, name + '.pkl'), 'wb')); print('MADE', name, len(m.out), 'corners', len(m.idx) // 3, 'triangles', round(time.time() - t, 1), 's', 'r', m.info['r'], 'h', m.info['h'], flush=True)
    sys.exit()
BL = os.environ.get('BLENDER') or os.path.expandvars(r'%TEMP%\claude\blender_app\blender-4.5.18-windows-x64\blender.exe')
def names():
    r = subprocess.run([BL, '-b', '--factory-startup', '--python-expr', f"import sys,json;sys.path.insert(0,{here!r});import models,models2,models3,models4,folk,icons,places;print('@@'+json.dumps([list(models.ALL)+list(places.PLACE),['i_'+k for k in icons.ICON]]))"], capture_output=True, text=True)
    if '@@' not in r.stdout: sys.exit(r.stdout[-900:] + r.stderr[-1500:])
    return json.loads(r.stdout.split('@@')[1].splitlines()[0])
def pack(keep=None, to=None):
    order = [f[:-4] for f in sorted(os.listdir(out)) if f.endswith('.pkl')]; order = [n for n in order if keep is None or n in keep]; vb, ib, table, base, first = [], [], [], 0, 0
    for n in order: o, i, info = pickle.load(open(os.path.join(out, n + '.pkl'), 'rb')); vb.append(b''.join(struct.pack('<3hBB3bB4B2h', *r) for r in o)); ib.append(struct.pack(f'<{len(i)}H', *i)); info['b'], info['f'] = base, first; base += len(o); first += len(i); table.append(info)
    v, i = b''.join(vb), b''.join(ib)
    # corners are stored column by column and as differences: that packs far better
    import numpy as np
    a = np.frombuffer(v, np.uint8).reshape(-1, 20); cols = []
    for c in (0, 2, 4, 16, 18): w = a[:, c:c + 2].copy().view('<i2')[:, 0].astype(np.int32); d = np.diff(w, prepend=0).astype(np.int16).view(np.uint8).reshape(-1, 2); cols += [d[:, 0], d[:, 1]]
    for c in (6, 7, 8, 9, 10, 11, 12, 13, 14, 15): cols.append(np.diff(a[:, c].astype(np.int16), prepend=0).astype(np.uint8))
    ii = np.frombuffer(i, '<u2').astype(np.int32); d = np.diff(ii, prepend=0).astype(np.int16).view(np.uint8).reshape(-1, 2); raw = b''.join(c.tobytes() for c in cols) + d[:, 0].tobytes() + d[:, 1].tobytes()
    co = zlib.compressobj(9, zlib.DEFLATED, -15); z = co.compress(raw) + co.flush()
    js = f'/* made by art/make.py */\nconst MODELS={{n:{base},i:{first},t:{json.dumps(table, separators=(",", ":"))},d:"{base64.b64encode(z).decode()}"}};\n'; open(to or os.path.join(here, '../js/models.js'), 'w', newline='\n').write(js); print('PACKED', len(order), 'models', base, 'corners', first // 3, 'triangles', len(js) // 1024, 'KB')
if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('-')]; known, small = names()
    todo = [n for n in known + small if (n in args or any(n.startswith(a[:-1]) for a in args if a.endswith('*')))] if args else [n for n in known + small if not os.path.exists(os.path.join(out, n + '.pkl'))]
    if '--all' in sys.argv: todo = known + small
    if todo:
        k = min(6, len(todo)); jobs = [subprocess.Popen([BL, '-b', '--factory-startup', '-t', '1', '-P', os.path.abspath(__file__), '--', '--inside', *todo[i::k]], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for i in range(k)]
        for j in jobs:
            t = j.communicate()[0]; print('\n'.join(l for l in t.splitlines() if l.startswith('MADE')))
            if 'Error' in t or 'Traceback' in t: print(t[-1800:])
    if not args or any(n in known for n in todo): pack(known)
    pack(known + small, os.path.join(out, 'studio.js'))          # everything, only for art/photo.mjs
