"""The scenes of the film as the stage sets they are, seen from places where the film's camera never stands.
bash cache/bl.sh ../making/tools/theater.py <hall|house> <style> <out folder> <pictures> <first:last:step> [width]
styles: gray (only shapes), color (shapes and colors, no light of their own), night (the film's light, lamp out), lamp (as in the film)"""
import os, sys, math
MAIN = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(MAIN, 'tools')); A = sys.argv[sys.argv.index('--') + 1:]
import film as FM; from stage import *
import bpy; from mathutils import Matrix, Vector
if A[0] == 'tock':          # Tock as in shot meet, but with another number: tock <text> <out folder> <first picture> <pictures>
    import shots_a as Q; os.makedirs(A[2], exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); FM.space._f.clear(); FM.space._tw.clear(); setup(1920, 1080, 16); old = Q.tock; Q.tock = lambda *a, **k: old(*a, **{**k, 'num': A[1]}); go = FM.SHOTS['meet']()
    for i in range(int(A[4])): go((int(A[3]) + i) / 24); bpy.context.view_layer.update(); bpy.context.scene.render.filepath = os.path.join(A[2], 't%04d.png' % i); bpy.ops.render.render(write_still=True)
    print('INFO done tock'); sys.exit(0)
which, style, out, n, rng = A[0], A[1], A[2], int(A[3]), [int(x) for x in A[4].split(':')]; w_ = int(A[5]) if len(A) > 5 else 1920; os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); FM.space._f.clear(); FM.space._tw.clear(); setup(w_, w_ * 9 // 16, 16)
shot, t = dict(hall=('finished', AT['finished'] + 5.0), house=('mine', AT['mine'] + 2.0))[which]; go = FM.SHOTS[shot](); go(t); bpy.context.view_layer.update(); sc = bpy.context.scene; cam0 = sc.camera; M0 = cam0.matrix_world.copy(); lens0 = cam0.data.lens; p0 = M0.translation.copy(); print('INFO camera', tuple(round(x, 2) for x in p0), lens0)
def flat():
    """No lights: gray clay, or the plain colors of the materials."""
    sc.compositing_node_group = None; sc.render.use_compositing = False; sc.render.engine = 'BLENDER_WORKBENCH'; s = sc.display.shading; s.light = 'STUDIO'; s.color_type = 'SINGLE' if style == 'gray' else 'MATERIAL'; s.single_color = (0.62, 0.70, 0.80); s.show_cavity = True; s.cavity_type = 'BOTH'; s.show_shadows = True; s.shadow_intensity = 0.4; sc.render.film_transparent = True; sc.display.render_aa = '8'; sc.view_settings.view_transform = 'Standard'; sc.world.color = (0.010, 0.022, 0.045)
    for m in bpy.data.materials:
        b = next((x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None) if m.node_tree else None
        if b: m.diffuse_color = tuple(b.inputs['Base Color'].default_value)[:3] + (1,)
def plain():
    """Daylight for a scene that has none: only the colors of things."""
    for o in sc.objects:
        if o.type == 'LIGHT': o.hide_render = True
    b = next(x for x in sc.world.node_tree.nodes if x.type == 'BACKGROUND'); [sc.world.node_tree.links.remove(l) for l in list(b.inputs[0].links) + list(b.inputs[1].links)]; b.inputs[0].default_value = (0.80, 0.90, 1.0, 1); b.inputs[1].default_value = 0.75; q = bpy.data.lights.new('sun', 'SUN'); q.energy = 2.2; q.angle = 0.2; o = bpy.data.objects.new('sun', q); sc.collection.objects.link(o); o.rotation_euler = (math.radians(48), 0, math.radians(-38)); sc.compositing_node_group = None; sc.render.use_compositing = False; sc.render.film_transparent = True
def solid(o): return any(m and m.node_tree and any(x.type == 'BSDF_PRINCIPLED' for x in m.node_tree.nodes) for m in o.data.materials)
if style in ('gray', 'color'):          # glows and far pictures are only light, not things
    for o in list(sc.objects):
        if o.type in ('MESH', 'CURVE') and not solid(o): o.hide_render = True
def rod(a, c, r, m): v = c - a; bpy.ops.mesh.primitive_cylinder_add(radius=1, depth=1, vertices=12); o = bpy.context.object; o.data.materials.append(m); o.matrix_world = Matrix.LocRotScale((a + c) / 2, v.to_track_quat('Z', 'Y'), Vector((r, r, v.length))); return o
if style == 'gray': flat()
if style == 'color': plain()
S5 = lambda a, b, x: (lambda u: u * u * u * (u * (u * 6 - 15) + 10))(min(1, max(0, (x - a) / (b - a))))
c2 = bpy.data.objects.new('seen', bpy.data.cameras.new('seen')); sc.collection.objects.link(c2); sc.camera = c2; c2.data.clip_end = 9000; c2.data.clip_start = 0.02; q0 = M0.to_quaternion(); fw = (q0 @ Vector((0, 0, -1))).normalized(); extra = []
if which == 'hall':          # the roof becomes a lid that can be lifted, and a little moonlight falls on the outside
    wall = bpy.data.objects['deck wall']; me = wall.data; k = [j for j, m in enumerate(me.materials) if m.name == 'deck roof'][0]; import bmesh; lid = wall.copy(); lid.data = me.copy(); sc.collection.objects.link(lid)
    for o, keep_ in ((wall, False), (lid, True)): bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f.material_index == k) != keep_], context='FACES'); bm.to_mesh(o.data); bm.free()
    L0 = lid.matrix_world.copy(); e_ = [lamp('moon', 'AREA', 9.0, (0.55, 0.68, 1.0), 5200), lamp('warm', 'AREA', 6.0, (1.0, 0.72, 0.45), 1500)]; aim(e_[0], (-13, -20, 16), (0, 0, 1)); aim(e_[1], (17, -9, 5), (0, 0, 2)); ins = lamp('inside', 'AREA', 5.0, (1.0, 0.86, 0.70), 0); aim(ins, (0, -1, 8.5), (0, 0, 0))
for i in range(*rng):
    u = i / max(1, n - 1)
    if which == 'hall':
        v = S5(0.60, 0.90, u); z = S5(0.62, 1.0, u); az = math.radians(-118 + 40 * u); el = math.radians(9 + 31 * S5(0.38, 0.88, u)); r = 27 - 6.5 * z; look = Vector((0, 0.3, 2.6 - 1.3 * z)); pos = look + Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))) * r; c2.matrix_world = Matrix.LocRotScale(pos, (look - pos).to_track_quat('-Z', 'Y'), None); c2.data.lens = 38
        sc.camera = cam0; go(AT['finished'] + 4.6 + i / 24); sc.camera = c2; lid.matrix_world = Matrix.Translation((5.5 * v * v, 2.0 * v * v, 10.0 * v)) @ Matrix.Rotation(math.radians(24 * v), 4, 'Y') @ L0; ins.data.energy = 900 * v
    else: v = S5(0.0, 1.0, u); az = math.radians(-112 + 34 * u); look = Vector((0.1, 0, 3.2)); pos = look + Vector((math.cos(az), math.sin(az), -0.02 + 0.06 * u)) * 12.6; c2.matrix_world = Matrix.LocRotScale(pos, (look - pos).to_track_quat('-Z', 'Y'), None); c2.data.lens = 27 + 3 * v
    if style in ('night', 'lamp') and which == 'house': sc.camera = cam0; go(AT['mine'] + (0.6 if style == 'night' else 4.2)); sc.camera = c2
    bpy.context.view_layer.update(); sc.render.filepath = os.path.join(out, 't%04d.png' % i); bpy.ops.render.render(write_still=True)
print('INFO done', style)
