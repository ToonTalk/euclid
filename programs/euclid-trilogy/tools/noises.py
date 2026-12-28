"""The noises of one of the older films without its band, for the trailer: runs that film's own sound program up to the mixing, and writes nothing into the film's folder.
python euclid-trilogy/tools/noises.py <film's folder> <echo> <name>  ->  euclid-trilogy/cache/fx_<name>.npy"""
import os, sys
D, ECHO, NAME = os.path.abspath(sys.argv[1]), float(sys.argv[2]), sys.argv[3]; OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'cache', 'fx_%s.npy' % NAME); os.chdir(D); sys.path.insert(0, os.path.join(D, 'tools')); p = os.path.join(D, 'tools', 'sound.py'); s = open(p, encoding='utf-8').read()
own = '''from band import *
import band
wetfx = np.zeros((N, 2))
def hit(x, t, g, p=0.0, w=0.3): s = pan(x, p) if x.ndim == 1 else x; add(fx, s, t, g); add(wet, s, t, g * w); add(wetfx, s, t, g * w)
band.hit = hit
'''
assert s.count('from band import *\n') == 1; end = s.index("k = int(0.22 * SR); duck = fftconvolve(clean"); s = s[:end].replace('from band import *\n', own); g = dict(__name__='__main__', __file__=p); exec(compile(s, p, 'exec'), g)
np = g['np']; x = 1.85 * (g['fx'] + g['reverb'](g['wetfx'], g['hall'](3.0)) * ECHO); np.save(OUT, x.astype(np.float32)); print('DONE', NAME, x.shape, 'peak %.2f' % np.abs(x).max())
