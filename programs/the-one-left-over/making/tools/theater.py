"""Two kinds of pictures for the Making Of, from the film's own island:
bash cache/bl.sh ../making/tools/theater.py wall [page,page]        the white wall with every page of writing, line by line, ready for the painter (making/cache/wall)
bash cache/bl.sh ../making/tools/theater.py island <first:last:step> <pictures>        shot always as the model it is, seen from outside, and then into the film's own camera (making/cache/island)"""
import os, sys, math, json, glob
MAIN = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(MAIN, 'tools')); A = sys.argv[sys.argv.index('--') + 1:]
import film as FM; from stage import *
import shots_c as Q; from cuts import AT, ENDS; from mathutils import Vector, Matrix as Mx
OUT = os.path.join(MAIN, 'making', 'cache', A[0]); os.makedirs(OUT, exist_ok=True); BLUE, YEL, RED = (0.008, 0.040, 0.170), (0.62, 0.30, 0.010), (0.42, 0.018, 0.012); ev = lambda: bpy.context.view_layer.update()
def shoot_(f_, name):
    sc = bpy.context.scene; p = os.path.join(OUT, name + '.png'); tmp = 'tmp%d_' % os.getpid(); f_.directory = OUT; f_.file_name = tmp; sc.render.filepath = p; ev(); bpy.ops.render.render(write_still=True); g = glob.glob(os.path.join(OUT, tmp + '*')); assert len(g) == 1, g; os.replace(g[0], p[:-4] + '_info.png')
if A[0] == 'wall':
    P = json.load(open(os.path.join(MAIN, 'making', 'pages.json'), encoding='utf-8')); some = A[1].split(',') if len(A) > 1 else list(P)
    for nm in some:
        FM.setting('town'); FM.ready(1080, 16); Gate(); cy = -4.58; ob = []
        for o in list(bpy.context.scene.objects):          # the low wall of the field stands in front of the hut: away with it
            if o.type != 'MESH' or not len(o.data.vertices): continue
            B = np.array([o.matrix_world @ Vector(c) for c in o.bound_box]); lo, hi = B.min(0), B.max(0)
            if hi[0] > -1.5 and lo[0] < 2.0 and hi[1] > -7.0 and lo[1] < -2.4 and 0.25 < hi[2] < 1.9: print('INFO near', o.name, lo.round(2), hi.round(2)); o.hide_render = 'hut' not in o.name
        for i, (s, size, x, z, c, *al) in enumerate(P[nm]):          # words, size, middle or left end (meters to the right), height, color, l for left
            ob.append(flat_text(s, size, dict(b=BLUE, y=YEL, r=RED)[c], (HX, cy - x, z), (0, -1, 0), (0, 0, 1), '%s %d' % (nm, i))); X_ = [v.co.x for v in ob[-1].data.vertices]; print('INFO width %.2f m' % (max(X_) - min(X_)), s[:30].encode('ascii', 'replace').decode())
            if al: ob[-1].matrix_world = Mx.Translation((0, min(X_), 0)) @ ob[-1].matrix_world          # to the right is -y
        cam(0.0, [(0, (-2.75, cy, 1.14), (HX, cy, 1.14), 44)]); f_ = FM.record(bpy.context.scene)
        for k in range(len(ob) + 1): [show(o, i < k) for i, o in enumerate(ob)]; shoot_(f_, '%s_%d' % (nm, k))
        print('INFO wall', nm, len(ob), 'lines', flush=True)
if A[0] == 'island':
    rng = [int(x) for x in A[1].split(':')]; n = int(A[2]); a, e = AT['always'], ENDS['always']; FM.setting(Q.SHOTS['always'][0]); FM.ready(1080, 8); go = Q.SHOTS['always'][1](a, e); sc = bpy.context.scene; go(a + 1.0); ev(); cam0 = sc.camera
    sc.render.engine = 'BLENDER_WORKBENCH'; s = sc.display.shading; s.light = 'STUDIO'; s.color_type = 'MATERIAL'; s.show_cavity = True; s.cavity_type = 'BOTH'; s.show_shadows = True; s.shadow_intensity = 0.35; s.background_type = 'VIEWPORT' if False else 'WORLD'; sc.display.render_aa = '8'; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = 0; sc.world.color = (0.80, 0.84, 0.88); sc.compositing_node_group = None; sc.render.use_compositing = False
    for m in bpy.data.materials: m.diffuse_color = (0.50, 0.68, 0.86, 1) if any(q in m.name.lower() for q in ('sea', 'water')) else (0.86, 0.87, 0.90, 1) if 'sky' in m.name.lower() else (1.0, 0.985, 0.95, 1)
    print('INFO materials', [m.name for m in bpy.data.materials])
    red = bpy.data.materials.new('camera red'); red.diffuse_color = (0.95, 0.10, 0.04, 1)
    def rod(r): bpy.ops.mesh.primitive_cylinder_add(radius=1, depth=1, vertices=12); o = bpy.context.object; o.data.materials.append(red); o['r'] = r; return o
    def lay(o, p, q): v = q - p; o.matrix_world = Mx.LocRotScale((p + q) / 2, v.to_track_quat('Z', 'Y'), Vector((o['r'], o['r'], v.length)))
    bpy.ops.mesh.primitive_cube_add(size=1); body = bpy.context.object; body.data.materials.append(red); R8 = [rod(0.022) for _ in range(8)]; c2 = bpy.data.objects.new('seen', bpy.data.cameras.new('seen')); sc.collection.objects.link(c2); c2.data.clip_end = 9000; c2.data.clip_start = 0.02
    S5 = lambda a, b, x: (lambda u: u * u * u * (u * (u * 6 - 15) + 10))(min(1, max(0, (x - a) / (b - a))))
    for i in range(*rng):
        u = i / max(1, n - 1); sc.camera = cam0; go(a + (e - 1 / 24 - a) * u); ev(); M = cam0.matrix_world.copy(); p0 = M.translation.copy(); q0 = M.to_quaternion(); fw = q0 @ Vector((0, 0, -1)); lens = cam0.data.lens; v = 1 - S5(0.62, 0.99, u); look = p0 + fw * 11.0; az = math.radians(-96 - 34 * u); mid = Vector((-2.0, 6.0, 0.2)); far = mid + Vector((math.cos(az) * 27, math.sin(az) * 27, 13.5)); pos = p0.lerp(far, v); q = q0.slerp((mid - pos).to_track_quat('-Z', 'Y'), v) if v < 1 else (mid - pos).to_track_quat('-Z', 'Y'); c2.matrix_world = Mx.LocRotScale(pos, q, None); c2.data.lens = lens * (1 - v) + 34 * v; sc.camera = c2
        rt, up = q0 @ Vector((1, 0, 0)), q0 @ Vector((0, 1, 0)); hx = 18 / lens; hy = hx * 9 / 16; D = 2.6; C = [p0 + (fw + rt * hx * x + up * hy * y) * D for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; body.matrix_world = Mx.LocRotScale(p0 - fw * 0.42, q0, Vector((0.42, 0.36, 0.70))); [lay(R8[k], p0, C[k]) for k in range(4)]; [lay(R8[4 + k], C[k], C[(k + 1) % 4]) for k in range(4)]; [setattr(o, 'hide_render', v < 0.12) for o in [body] + R8]; ev(); sc.render.filepath = os.path.join(OUT, 't%04d.png' % i); bpy.ops.render.render(write_still=True)
    print('INFO island done', n)
