"""The name of the game as a picture: iron letters lit by embers, snow on top, and the O is the door of the Furnace.
   python src/art/logo.py [width] [samples]      draws art/out/pics/logo.png (Blender does the work, the glow is added afterwards)
   python src/art/logo.py icon [samples]         only the door, large, as the sign of the game: icon.png next to src, and art/icon.b64 for the page itself"""
import sys, os, math, subprocess
here = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(here, 'out', 'pics'); raw = os.path.join(here, 'out', 'logo_raw.png'); bold = os.path.join(here, 'out', 'kreon-bold.ttf'); RATIO = 1.5; ICON = 'icon' in sys.argv

if '--inside' in sys.argv:
    import bpy, bmesh, random
    from mathutils import Vector as V, Matrix as M, noise
    W, SPP = (int(a) for a in sys.argv[sys.argv.index('--inside') + 1:][:2]); R = math.radians; D = random.Random(3)
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = SPP; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .02; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 7
    sc.render.film_transparent = True; sc.render.resolution_x, sc.render.resolution_y = W, W if ICON else round(W / RATIO); sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    lin = lambda h: tuple((lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4))
    def mat(name, base=None, rough=.5, metal=0, emit=None, power=1, sss=0, coat=0):
        m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat
        if base: b.inputs['Base Color'].default_value = (*lin(base), 1)
        if emit: b.inputs['Emission Color'].default_value = (*lin(emit), 1); b.inputs['Emission Strength'].default_value = power
        if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.06, .09, .16)
        return m
    def up_ramp(m, stops, lo, hi, emit=0):           # color from the bottom to the top of the word
        nt = m.node_tree; b = nt.nodes['Principled BSDF']; g = nt.nodes.new('ShaderNodeNewGeometry'); s = nt.nodes.new('ShaderNodeSeparateXYZ'); r = nt.nodes.new('ShaderNodeMapRange'); c = nt.nodes.new('ShaderNodeValToRGB'); r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = lo, hi
        nt.links.new(g.outputs['Position'], s.inputs[0]); nt.links.new(s.outputs['Y'], r.inputs['Value']); nt.links.new(r.outputs[0], c.inputs[0]); el = c.color_ramp.elements; el[0].position, el[0].color = stops[0][0], (*lin(stops[0][1]), 1); el[1].position, el[1].color = stops[-1][0], (*lin(stops[-1][1]), 1)
        for p, h in stops[1:-1]: el.new(p).color = (*lin(h), 1)
        nt.links.new(c.outputs[0], b.inputs['Base Color']); emit and (nt.links.new(c.outputs[0], b.inputs['Emission Color']), setattr(b.inputs['Emission Strength'], 'default_value', emit)); return m
    FACE = up_ramp(mat('face', rough=.34, coat=.5), [(0, 'ff8a1f'), (.22, 'ffb443'), (.42, 'ffdf9c'), (.56, 'fff0d2'), (.72, 'e9f1fb'), (1, 'bcd6f2')], -.15, 1.55, .16); SIDE = mat('side', '8a3b1c', .45, .3); BACK = mat('back', '141a38', .5, .2, coat=.3); SNOW = mat('snow', 'f3f8ff', .62, sss=.25); IRON = mat('iron', '3a4156', .38, .8); GOLD = mat('gold', 'f2b13c', .28, .9); ICE = mat('ice', 'bfe8ff', .12, emit='7cc4f0', power=.12, coat=1)
    F1 = mat('f1', 'ff5a12', 1, emit='ff4a08', power=3.0); F2 = mat('f2', 'ffa01e', 1, emit='ff9614', power=4.2); F3 = mat('f3', 'fff0a8', 1, emit='ffe88c', power=6.0); COAL = mat('coal', '3a0d06', 1, emit='ff3a06', power=.9)
    font = bpy.data.fonts.load(bold); snow = []
    def text(ch, x, y, rot, k, ex, bev, off, mats, z=0):
        cu = bpy.data.curves.new(ch, 'FONT'); cu.body = ch; cu.font = font; cu.size = 1; cu.extrude = ex; cu.bevel_depth = bev; cu.bevel_resolution = 3; cu.offset = off; cu.resolution_u = 10; ob = bpy.data.objects.new(ch, cu); sc.collection.objects.link(ob); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); sc.collection.objects.unlink(ob)
        ob = bpy.data.objects.new(ch, me); me.materials.clear(); [me.materials.append(m) for m in mats]; ob.matrix_world = M.Translation((x, y, z)) @ M.Rotation(rot, 4, 'Z') @ M.Scale(k, 4); sc.collection.objects.link(ob)
        for p in me.polygons: p.material_index = 0 if p.normal.z > .55 else 1; p.use_smooth = False
        return ob
    def width(ch): cu = bpy.data.curves.new(ch, 'FONT'); cu.body = ch + ch; cu.font = font; o2 = bpy.data.objects.new('w', cu); sc.collection.objects.link(o2); bpy.context.view_layer.update(); a = o2.dimensions.x; cu.body = ch; bpy.context.view_layer.update(); b = o2.dimensions.x; sc.collection.objects.unlink(o2); return a - b
    H = .70; T = 2.62; tops = []; L = []                       # H: height of the capital letters, T: width of both lines
    for word, y0, bend in (('EMBER', .86, .13), ('HOLD', -.17, .045)):
        adv = [width(c) * (1.08 if c != 'O' else 1.52) for c in word]; q = T / sum(adv); X = -T / 2
        for c, w in zip(word, adv): w *= q; mid = X + w / 2; u = mid / (T / 2); L.append((c, mid, w, y0 + bend * (1 - u * u), -math.atan2(2 * bend * u, T / 2), q * (1 + .06 * u * u))); X += w
    for i, (c, mid, w, y, a, k) in enumerate(L):
        if c == 'O': ox, oy, ok_ = mid, y, k; continue
        if ICON: continue
        px = mid - (w * .955 / 2) * math.cos(a) * k; py = y - (w * .955 / 2) * math.sin(a) * k; ob = text(c, px, py, a, k, .085, .020, 0, [FACE, SIDE]); text(c, px, py, a, k, .06, .030, .062, [BACK, BACK], -.10); tops.append(ob)
        me = ob.data; mw = ob.matrix_world          # snow lies where a face looks up
        for p in me.polygons:
            n = mw.to_3x3() @ p.normal; n.normalize(); q = mw @ p.center
            if n.y < .80 or abs(p.normal.z) > .5 or p.area < 1e-5: continue
            v = [mw @ me.vertices[j].co for j in p.vertices]; lo, hi = min(a_.x for a_ in v), max(a_.x for a_ in v); z0, z1 = min(a_.z for a_ in v), max(a_.z for a_ in v)
            if hi - lo < .02 or z1 - z0 < .05: continue
            hgt = (q.y - py) / k; big = 1 if hgt > H * .8 else .62; n_ = max(2, int((hi - lo) / .020))
            for s in range(n_):
                u = (s + .5) / n_; x = lo + (hi - lo) * u; e = min(1, min(u, 1 - u) * (hi - lo) / .05 + .35); h = (.062 + .034 * noise.noise(V((x * 5.1, i * 3.7, 1)))) * big * e
                yy = q.y + (x - q.x) * (-n.x / max(.2, n.y))
                for zz in (-.6, -.15, .3, .72): snow.append((x + D.uniform(-.006, .006), yy + h * .35, z0 + (z1 - z0) * (.5 + zz * .62), h * (1.0 if zz < .7 else .82)))
    # the door of the Furnace
    cx, cy_ = ox, oy + H * .49 * ok_; RO = .35 * ok_
    def ring(r, t, z, m, seg=72, sq=1): bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=t, major_segments=seg, minor_segments=20, location=(cx, cy_, z)); o = bpy.context.object; o.scale.z = sq; o.data.materials.append(m); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; return o
    ring(RO, .078, .02, IRON, sq=1.5); ring(RO - .078, .024, .10, GOLD); ring(RO + .030, .016, .125, GOLD)
    for i in range(10): a = math.tau * (i + .5) / 10; bpy.ops.mesh.primitive_uv_sphere_add(radius=.022, segments=16, ring_count=10, location=(cx + math.cos(a) * (RO - .010), cy_ + math.sin(a) * (RO - .010), .135)); bpy.context.object.data.materials.append(GOLD); bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_cylinder_add(radius=RO, depth=.04, vertices=64, location=(cx, cy_, -.10)); bpy.context.object.data.materials.append(COAL); bpy.ops.mesh.primitive_cylinder_add(radius=RO + .135, depth=.10, vertices=72, location=(cx, cy_, -.14)); bpy.context.object.data.materials.append(BACK)
    def flame(x, y, h, w, lean, m, z, ex=.02):       # one tongue of fire: a leaf with a bent tip
        n = 26; L, Rr = [], []
        for i in range(n + 1): t = i / n; ww = w * (math.sin(math.pi * min(1, t * 1.02) ** .62) ** .9) * (1 - t * .25); c = lean * t * t * h + math.sin(t * 5 + x * 9) * .02 * h; L.append((x + c - ww / 2, y + t * h)); Rr.append((x + c + ww / 2, y + t * h))
        P = L + Rr[::-1]; bm = bmesh.new(); f = bm.faces.new([bm.verts.new((a, b, 0)) for a, b in P]); r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 0, ex), verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('f'); bm.to_mesh(me); o = bpy.data.objects.new('f', me); o.location.z = z; me.materials.append(m); sc.collection.objects.link(o)
    b = cy_ - RO + .06; HANG = ((-.262, .10), (-.185, .16), (-.115, .085), (.150, .10), (.222, .17), (.292, .09)) if ICON else ()
    if ICON:          # large, the fire needs depth: every tongue goes from bright below to deep red above, before a dark oven
        lo, hi = b, b + .62; F1, F2, F3 = (up_ramp(mat(n, 'ff7a12', 1), s, lo, hi, 1.0) for n, s in (('i1', [(0, 'ffa32a'), (.45, 'ff6a14'), (1, 'b81f06')]), ('i2', [(0, 'ffe06a'), (.5, 'ffa51e'), (1, 'ff6a10')]), ('i3', [(0, 'fffbe2'), (.45, 'ffe978'), (.9, 'ffbe2c')]))); F0 = up_ramp(mat('i0', '7a1606', 1), [(0, 'd8420c'), (.6, '9c1f08'), (1, '5a0f08')], lo, hi + .1, .8); COAL.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .10
        for x, h, w, l in ((-.22, .52, .30, -.12), (.22, .56, .30, .12), (.02, .80, .44, .05), (-.10, .70, .30, -.14), (.13, .70, .30, .15)): flame(cx + x, b - .01, h, w, l, F0, -.075)
    for x, h, w, l in ((-.18, .46, .24, -.10), (.19, .50, .24, .12), (.02, .74, .34, .06), (-.09, .60, .22, -.16), (.11, .62, .2, .18)): flame(cx + x, b, h, w, l, F1, -.05)
    for x, h, w, l in ((-.13, .34, .17, -.08), (.14, .37, .17, .10), (.02, .54, .24, .05)): flame(cx + x, b, h, w, l, F2, -.02)
    for x, h, w, l in ((-.08, .20, .10, -.05), (.09, .22, .10, .08), (.02, .33, .15, .04)): flame(cx + x, b, h, w, l, F3, .01)
    for i in range(70):
        a = math.pi * (.14 + .72 * (i + .5) / 70); r = RO + .070; e = math.sin(math.pi * (i + .5) / 70) ** .45; h = (.052 + .022 * noise.noise(V((i * .13, 7, 1)))) * e * (1.45 if ICON else 1)
        for zz in (-.10, -.03, .04, .10): snow.append((cx + math.cos(a) * r, cy_ + math.sin(a) * r + h * .30, zz, h))
    for x, h in HANG: snow += [(cx + x + q, cy_ + math.sqrt((RO + .058) ** 2 - x * x), .125, .034) for q in (-.018, .018)]
    me = bpy.data.meshes.new('snow'); bm = bmesh.new()
    for x, y, z, r in snow: bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r, matrix=M.Translation((x, y, z)))
    bm.to_mesh(me); o = bpy.data.objects.new('snow', me); sc.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True); md = o.modifiers.new('r', 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = .0125; md.use_smooth_shade = True; s_ = o.modifiers.new('s', 'SMOOTH'); s_.iterations = 7; s_.factor = .6; me.materials.append(SNOW)
    if ICON:
        for x, h in HANG: bpy.ops.mesh.primitive_cone_add(radius1=.017 + h * .075, radius2=.002, depth=h, vertices=20, location=(cx + x, cy_ + math.sqrt((RO + .058) ** 2 - x * x) - h / 2 + .004, .135), rotation=(R(90), 0, 0)); bpy.context.object.data.materials.append(ICE); bpy.ops.object.shade_smooth()
    # icicles under the bars
    for ob in tops:
        me = ob.data; mw = ob.matrix_world; C = []
        for p in me.polygons:
            n = (mw.to_3x3() @ p.normal).normalized(); q = mw @ p.center
            if n.y < -.85 and abs(p.normal.z) < .5 and p.area > .004: v = [mw @ me.vertices[j].co for j in p.vertices]; C.append((min(a_.x for a_ in v), max(a_.x for a_ in v), q.y))
        for lo, hi, y in C:
            for _ in range(max(1, int((hi - lo) / .09))):
                if D.random() < .62: x = D.uniform(lo + .02, hi - .02); h = D.uniform(.05, .125); bpy.ops.mesh.primitive_cone_add(radius1=.015 + h * .05, radius2=.001, depth=h, vertices=10, location=(x, y - h / 2 + .006, D.uniform(.0, .07)), rotation=(R(90), 0, 0)); bpy.context.object.data.materials.append(ICE); bpy.ops.object.shade_smooth()
    # light and camera
    def area(loc, to, size, power, color): l = bpy.data.lights.new('a', 'AREA'); l.size = size; l.energy = power; l.color = lin(color); o = bpy.data.objects.new('a', l); o.location = loc; o.rotation_euler = (V(to) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
    area((-1.8, 3.6, 3.4), (0, .7, 0), 2.2, 120, 'eaf2ff'); area((3.2, 2.2, 1.8), (0, .7, 0), 1.6, 40, '9cc4ff'); area((.2, -2.0, 2.2), (.1, .3, 0), 2.0, 46, 'ff9a45'); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (*lin('5a6c9c'), 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
    p = bpy.data.lights.new('p', 'POINT'); p.energy = 9; p.color = lin('ff7a22'); p.shadow_soft_size = .3; o = bpy.data.objects.new('p', p); o.location = (cx, cy_ - .05, .5); sc.collection.objects.link(o)
    cam = bpy.data.cameras.new('c'); cam.lens = 85; co = bpy.data.objects.new('c', cam); tgt = V((-.035, .735, 0)); d = 7.62; co.location = tgt + V((0, math.sin(R(12)), math.cos(R(12)))) * d; co.rotation_euler = (R(-12), 0, 0); sc.collection.objects.link(co); sc.camera = co; cam.sensor_width = 36
    if ICON: tgt = V((cx, cy_ + .035, 0)); d = (RO + .215) * 2 * 85 / 36; co.location = tgt + V((0, math.sin(R(9)), math.cos(R(9)))) * d; co.rotation_euler = (R(-9), 0, 0)
    sc.render.filepath = raw; bpy.ops.render.render(write_still=True); print('WIDTH', T); sys.exit()

import numpy as np
from PIL import Image, ImageFilter
W, SPP = int(os.environ.get('ICON_SIZE', 1024)) if ICON else int(sys.argv[1]) if len(sys.argv) > 1 else 1500, int(sys.argv[2]) if len(sys.argv) > 2 else 110; os.makedirs(out, exist_ok=True)
if not os.path.exists(bold):
    from fontTools.ttLib import TTFont; from fontTools.varLib import instancer; f = TTFont(os.path.join(here, '../fonts/Kreon[wght].ttf')); instancer.instantiateVariableFont(f, {'wght': 700}, inplace=True); f.save(bold)
BL = os.environ.get('BLENDER') or os.path.expandvars(r'%TEMP%\claude\blender_app\blender-4.5.18-windows-x64\blender.exe'); r = subprocess.run([BL, '-b', '--factory-startup', '-P', os.path.abspath(__file__), '--', '--inside', str(W), str(SPP), *(['icon'] if ICON else [])], capture_output=True, text=True)
if 'WIDTH' not in r.stdout: sys.exit(r.stdout[-1500:] + r.stderr[-1500:])
im = Image.open(raw).convert('RGBA'); a = np.asarray(im).astype(np.float32) / 255; w, h = im.size; al = a[..., 3:]; rgb = a[..., :3]
if ICON:          # the night behind the door, a few stars, and the light of the fire on everything
    import base64, io; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) / w; d = np.hypot(xx - .5, yy - .56); t = np.clip(yy, 0, 1)[..., None]; sky = np.array([.055, .085, .24]) * (1 - t) + np.array([.17, .20, .46]) * t; sky += np.array([1, .42, .10]) * (np.clip(1 - d / .62, 0, 1) ** 1.6 * .62)[..., None]; rs = np.random.RandomState(4); star = np.zeros((h, w), np.float32)
    for _ in range(46): x, y, r = rs.rand() * w, rs.rand() ** 1.5 * h * .95, 1.6 + rs.rand() ** 3 * 6.5; X, Y = np.ogrid[-y:h - y, -x:w - x]; star = np.maximum(star, np.clip(1.4 - np.sqrt(X * X + Y * Y) / r, 0, 1) * (.35 + .6 * rs.rand()))
    sky = np.clip(sky + star[..., None] * np.array([.85, .92, 1]), 0, 1); hot = np.clip(rgb[..., 0] * 1.25 - rgb[..., 2] * 1.35 - .30, 0, 1) * al[..., 0] * (np.hypot(xx - .5, yy - .52) < .33); g = Image.fromarray((hot * 255).astype(np.uint8)); glow = sum(np.asarray(g.filter(ImageFilter.GaussianBlur(w * s))).astype(np.float32) / 255 * k for s, k in ((.012, .30), (.05, .42)))[..., None]
    o = np.clip((rgb * al + sky * (1 - al)) + glow * np.array([1, .50, .16]) * .55, 0, 1); im = Image.fromarray((o * 255).astype(np.uint8)); im.resize((512, 512), Image.LANCZOS).quantize(255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).save(os.path.join(here, '..', '..', 'icon.png'), optimize=True); im.save(os.path.join(out, 'icon.png')); b = io.BytesIO(); im.resize((96, 96), Image.LANCZOS).save(b, 'WEBP', quality=86); open(os.path.join(here, 'icon.b64'), 'w').write('data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()); print('icon', len(b.getvalue()), 'bytes in the page'); sys.exit()
# glow of the fire, and a soft dark edge behind the letters
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); fire = (np.hypot(xx / w - .485, (yy - h * .69) / w) < .150)[..., None]; hot = np.clip(rgb[..., 0:1] * 1.25 - rgb[..., 2:3] * 1.35 - .30, 0, 1) * al * fire; g = Image.fromarray((np.clip(hot[..., 0], 0, 1) * 255).astype(np.uint8)); glow = sum(np.asarray(g.filter(ImageFilter.GaussianBlur(w * s))).astype(np.float32) / 255 * k for s, k in ((.006, .5), (.018, .55), (.045, .8)))[..., None]
sh = np.asarray(Image.fromarray((al[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(w * .008))).astype(np.float32)[..., None] / 255 * .62; ga = np.clip(glow * .75, 0, .85); base_a = np.clip(sh + ga * (1 - sh), 0, 1); base = (np.array([.03, .04, .10]) * sh * (1 - ga) + np.array([1, .45, .10]) * ga) / np.maximum(base_a, 1e-4)
col = np.clip(rgb + glow * np.array([1, .50, .16]) * .38, 0, 1); oa = al + base_a * (1 - al); o = (col * al + base * base_a * (1 - al)) / np.maximum(oa, 1e-4); Image.fromarray((np.clip(np.concatenate([o, oa], 2), 0, 1) * 255).astype(np.uint8)).save(os.path.join(out, 'logo.png')); print('logo', w, h, r.stdout[r.stdout.index('WIDTH'):].split('\n')[0])
