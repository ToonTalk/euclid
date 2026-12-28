"""The scene behind the painting, as the three-dimensional set it is: a gray model, seen from the side, from above, and at last through the camera of the film.
blender -b --factory-startup -P making/tools/theater.py -- <out folder> <pictures> <first> <step> [width]"""
import sys, os, math
A = sys.argv[sys.argv.index('--') + 1:]; MAIN = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(MAIN, 'tools')); sys.argv = sys.argv[:1]
import bpy, numpy as np
from mathutils import Vector, Matrix
import film as FM, timing as T
POSE = 1190; out, n, i0, st = A[0], int(A[1]), int(A[2]), int(A[3]); w = int(A[4]) if len(A) > 4 else 1920; os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); FM._font.clear(); FM.setup(w, w * 9 // 16, 8); FM.CL.tick(0, 36 / 35 / w); go = FM.SHOTS['tau'](); FM.CL.tick(POSE, 0.0); go(POSE / T.FPS + 1e-6); bpy.context.view_layer.update()
sc = bpy.context.scene; cam = sc.camera; M0 = cam.matrix_world.copy(); lens0 = cam.data.lens; p0 = M0.translation; fw = (M0.to_quaternion() @ Vector((0, 0, -1))).normalized(); rt = M0.to_quaternion() @ Vector((1, 0, 0)); up = M0.to_quaternion() @ Vector((0, 1, 0)); print('CAMERA', tuple(p0), tuple(fw), lens0)
sc.compositing_node_group = None if hasattr(sc, 'compositing_node_group') else None
if hasattr(sc, 'use_nodes'): sc.use_nodes = False
sc.render.use_compositing = False; sc.render.engine = 'BLENDER_WORKBENCH'; s = sc.display.shading; s.light = 'STUDIO'; s.studio_light = 'paint.sl' if 'paint.sl' in [q.name for q in bpy.context.preferences.studio_lights] else s.studio_light; s.color_type = 'MATERIAL'; s.show_cavity = True; s.cavity_type = 'BOTH'; s.show_shadows = True; s.shadow_intensity = 0.35; s.background_type = 'WORLD'; sc.display.render_aa = '8'; sc.display.light_direction = (-0.45, 0.35, 0.82); sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = 0; sc.view_settings.gamma = 1
if sc.world: sc.world.color = (0.93, 0.90, 0.83)
for m in bpy.data.materials: m.diffuse_color = (1.0, 0.985, 0.95, 1)
def mat(nm, c): m = bpy.data.materials.new(nm); m.diffuse_color = (*c, 1); return m
red, dark = mat('camera red', (0.62, 0.12, 0.07)), mat('camera dark', (0.10, 0.10, 0.12)); extra = []
def prim(f, m, **k): f(**k); o = bpy.context.object; o.data.materials.append(m); extra.append(o); return o
R = M0.to_3x3(); d0 = 0.16          # the film's own camera, drawn as a little model, and the edges of what it sees
b = prim(bpy.ops.mesh.primitive_cube_add, dark, size=1); b.matrix_world = Matrix.LocRotScale(p0 - fw * (d0 + 0.10), M0.to_quaternion(), Vector((0.20, 0.16, 0.26)))
l = prim(bpy.ops.mesh.primitive_cylinder_add, red, radius=0.5, depth=1); l.matrix_world = Matrix.LocRotScale(p0 - fw * (d0 - 0.08), M0.to_quaternion(), Vector((0.13, 0.13, 0.12)))
for q in (-1, 1): r = prim(bpy.ops.mesh.primitive_cylinder_add, dark, radius=0.5, depth=1); r.matrix_world = Matrix.LocRotScale(p0 - fw * (d0 + 0.10 + 0.07 * q) + up * 0.15, (M0 @ Matrix.Rotation(math.pi / 2, 4, 'Y')).to_quaternion(), Vector((0.15, 0.15, 0.05)))
hx = 18 / lens0; hy = hx * 9 / 16; D = 2.1; C = [p0 + (fw + rt * hx * x + up * hy * y) * D for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
def rod(a, c, r=0.006): v = c - a; o = prim(bpy.ops.mesh.primitive_cylinder_add, red, radius=1, depth=1); o.matrix_world = Matrix.LocRotScale((a + c) / 2, v.to_track_quat('Z', 'Y'), Vector((r, r, v.length)))
for k in range(4): rod(p0, C[k]); rod(C[k], C[(k + 1) % 4])
bpy.context.view_layer.update(); WM = [o.matrix_world.copy() for o in extra]; cam_ = extra[:4]
c2 = bpy.data.objects.new('seen', bpy.data.cameras.new('seen')); sc.collection.objects.link(c2); sc.camera = c2; c2.data.clip_end = 5000; c2.data.clip_start = 0.02; look = p0 + fw * 1.5
sm = lambda a, b_, x: (lambda u: u * u * u * (u * (u * 6 - 15) + 10))(min(1, max(0, (x - a) / (b_ - a))))
for i in range(i0, n, st):
    u = i / (n - 1); v = sm(0.03, 0.95, u); az = math.radians(-118 + 6 * u) * (1 - v); el = math.radians(27) * (1 - v) ** 0.8; r = 5.6 * (1 - v) + 1.5 * v
    f2 = Vector((fw.x, fw.y, 0)).normalized(); s2 = Vector((f2.y, -f2.x, 0)); pos = look - (f2 * math.cos(az) + s2 * math.sin(az)) * r * math.cos(el) + Vector((0, 0, 1)) * r * math.sin(el)
    e = sm(0.70, 0.97, u); pos = pos.lerp(p0, e); q = (look - pos).to_track_quat('-Z', 'Y').slerp(M0.to_quaternion(), e); c2.matrix_world = Matrix.LocRotScale(pos, q, None); c2.data.lens = 32 * (1 - v) + lens0 * v
    thin = 1 - sm(0.40, 0.60, u)
    for o, m_ in zip(extra, WM): o.hide_render = thin < 0.02 or (o in cam_ and u > 0.56); o.matrix_world = m_ if o in cam_ else m_ @ Matrix.Diagonal((max(thin, 0.02), max(thin, 0.02), 1, 1))
    sc.render.filepath = os.path.join(out, 't%03d.png' % i); bpy.ops.render.render(write_still=True)
print('DONE')
