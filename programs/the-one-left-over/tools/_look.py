"""Looks at places: _look.py <out.png prefix> <height> name|x,y,z|x,y,z|lens ..."""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sets import *
a = sys.argv[sys.argv.index('--') + 1:]
for i, q in enumerate(a[2:]):
    t = time.time(); n, p, c, l = q.split('|'); setting(n); ready(int(a[1]), 12); f = lambda s: [float(v) for v in s.split(',')]
    if n in ('town', 'dusk'): Gate().set(0.0)
    if n == 'gate': Gate((0, 0, 0), 1.95, marble(), 1.5).set(1.0)
    camera(f(p), f(c), float(l), None); bpy.context.scene.render.filepath = a[0] + '%d.png' % i; print('INFO', n, 'open %.1f s' % (time.time() - t), ID[0]); t = time.time(); bpy.ops.render.render(write_still=True); print('INFO drawn %.1f s' % (time.time() - t))
