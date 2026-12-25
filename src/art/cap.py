"""A strip of snow with a few icicles for the upper edge of the panels.   python src/art/cap.py   draws art/out/pics/cap.png"""
import sys, os, math, subprocess
here = os.path.dirname(os.path.abspath(__file__)); png = os.path.join(here, 'out', 'pics', 'cap.png'); W, H = 1170, 102
if '--inside' not in sys.argv:
    BL = os.environ.get('BLENDER') or os.path.expandvars(r'%TEMP%\claude\blender_app\blender-4.5.18-windows-x64\blender.exe'); r = subprocess.run([BL, '-b', '--factory-startup', '-P', os.path.abspath(__file__), '--', '--inside'], capture_output=True, text=True); print('cap' if 'READY' in r.stdout else r.stdout[-1500:] + r.stderr[-1500:]); sys.exit()
import bpy, bmesh, random
from mathutils import Vector as V, Matrix as M, noise
D = random.Random(11); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = 64; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; sc.render.film_transparent = True; sc.render.resolution_x, sc.render.resolution_y = W, H; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
def mat(c, rough, sss=0, emit=0): m = bpy.data.materials.new('m'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.05, .08, .15); b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = emit; return m
L = W / H; bm = bmesh.new(); N = 620                                # one unit = height of the strip, the edge of the panel lies at y = 0
for i in range(N):
    u = i / (N - 1); x = (u - .5) * (L - .55); e = min(1, min(u, 1 - u) * 14) ** .6; n = noise.noise(V((x * .9, 1, 4))) * .5 + noise.noise(V((x * 2.3, 5, 2))) * .32; r = (.155 + .105 * n) * e + .022; drip = max(0, noise.noise(V((x * 2.9, 9, 9))) - .22) * .55 * e
    for z in (-.05, .06): bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r, matrix=M.Translation((x, r * .62 - .035, z)))
    if drip > .02:
        for k in range(4): bmesh.ops.create_icosphere(bm, subdivisions=1, radius=max(.022, r * .55 * (1 - k * .2)), matrix=M.Translation((x, -drip * (k + 1) / 4, .08)))
me = bpy.data.meshes.new('s'); bm.to_mesh(me); o = bpy.data.objects.new('s', me); sc.collection.objects.link(o); bpy.context.view_layer.objects.active = o; md = o.modifiers.new('r', 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = .02; md.use_smooth_shade = True; s = o.modifiers.new('s', 'SMOOTH'); s.iterations = 8; s.factor = .6; me.materials.append(mat((.90, .94, 1), .6, .3))
ICE = mat((.55, .80, .95), .1, 0, .12)
for i in range(15): x = D.uniform(-.47, .47) * (L - 1.2); h = D.uniform(.12, .34); bpy.ops.mesh.primitive_cone_add(radius1=.03 + h * .05, radius2=.002, depth=h, vertices=12, location=(x, -h / 2 - .01, .06), rotation=(math.radians(90), 0, 0)); bpy.context.object.data.materials.append(ICE); bpy.ops.object.shade_smooth()
def sun(d, power, c): l = bpy.data.lights.new('a', 'SUN'); l.energy = power; l.color = c; l.angle = .5; q = bpy.data.objects.new('a', l); q.rotation_euler = V(d).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(q)
sun((.35, -1, -.75), 4.2, (.95, .975, 1)); sun((0, 1, -.8), .6, (1, .74, .5)); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.12, .18, .36, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = L; co = bpy.data.objects.new('c', cam); co.location = (0, .02, 9); sc.collection.objects.link(co); sc.camera = co; sc.render.filepath = png; bpy.ops.render.render(write_still=True); print('READY')
