"""Close looks at the paint: a painting growing stroke by stroke, light that moves across it, and Thea's legs, painted away and painted back.
python making/tools/zoom.py [layers|light|legs] [try]  ->  making/cache/zoom/<what>%04d.png, one for every pose of the Making Of"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(HERE); MAIN = os.path.dirname(R); sys.path[:] = [os.path.join(MAIN, 'tools')] + [q for q in sys.path if os.path.abspath(q or '.') != HERE]          # there are two files called timing.py: the film's, and the one here
import numpy as np
from PIL import Image
import importlib.util; sp = importlib.util.spec_from_file_location('mtiming', os.path.join(HERE, 'timing.py')); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
import oil; from oil import g
import cuts
OUT = os.path.join(R, 'cache', 'zoom'); os.makedirs(OUT, exist_ok=True); NAMES = [n for n, _ in cuts.S]; rd = lambda p: np.asarray(Image.open(p).convert('RGB')); S5 = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(min(1.0, max(0.0, (x - a) / (b - a))))
P0 = 4712; pose = lambda t: math.ceil(t * 12 - 1e-6); LAY, FOL, THK, NUMS = pose(T.AT['strokes']), pose(T.w('m7', 'Every') - 0.2), pose(T.AT['thick']), pose(T.AT['numbers'])
class Close(oil.Painter):
    """A painter with more canvas than the picture shows, so that one can step up to it, and with a lamp that can be moved."""
    def __init__(s, w, h, over):
        super().__init__(w, h, over); f = oil.FQ.replace('vec2 p=t*size;', 'vec2 p=(off+t*part)*size;').replace('uniform vec2 size;', 'uniform vec2 size,off,part; uniform vec3 lamp;').replace('vec3(-.55,.62,.62)', 'lamp').replace('texture(c,t)', 'texture(c,p/size)'); assert f.count('lamp') >= 2 and f.count('off') == 2
        q = g.glCreateProgram()
        for t, x in ((g.GL_VERTEX_SHADER, oil.VQ), (g.GL_FRAGMENT_SHADER, f)): k = g.glCreateShader(t); g.glShaderSource(k, x); g.glCompileShader(k); assert g.glGetShaderiv(k, g.GL_COMPILE_STATUS), g.glGetShaderInfoLog(k).decode(); g.glAttachShader(q, k)
        g.glLinkProgram(q); s.view_ = q
    def view(s, x, y, z, lamp=(-0.55, 0.62, 0.62), W=1920, H=1080):
        """What a camera sees, z times closer, with x, y (0 to 1, from the top left) in the middle."""
        a = 1 / z; ox, oy = min(max(x - a / 2, 0), 1 - a), min(max(1 - y - a / 2, 0), 1 - a); g.glBindFramebuffer(g.GL_FRAMEBUFFER, s.fb[1]); g.glUseProgram(s.view_); g.glViewport(0, 0, W * 2, H * 2)
        for i, (t, nm) in enumerate(((s.tc, 'c'), (s.th, 'h'), (s.nz, 'nz'))): g.glActiveTexture(g.GL_TEXTURE0 + i); g.glBindTexture(g.GL_TEXTURE_2D, t); g.glUniform1i(s.U(s.view_, nm), i)
        g.glUniform2f(s.U(s.view_, 'size'), s.W, s.H); g.glUniform2f(s.U(s.view_, 'off'), ox, oy); g.glUniform2f(s.U(s.view_, 'part'), a, a); g.glUniform3f(s.U(s.view_, 'lamp'), *lamp); g.glUniform1f(s.U(s.view_, 'px'), s.px); g.glUniform1f(s.U(s.view_, 'relief'), 1.0); g.glDisable(g.GL_BLEND); g.glDrawArrays(g.GL_TRIANGLES, 0, 3); g.glPixelStorei(g.GL_PACK_ALIGNMENT, 1)
        b = np.frombuffer(g.glReadPixels(0, 0, W * 2, H * 2, g.GL_RGB, g.GL_UNSIGNED_BYTE), np.uint8).reshape(H * 2, W * 2, 3)[::-1].astype(np.uint16); return ((b[::2, ::2] + b[1::2, ::2] + b[::2, 1::2] + b[1::2, 1::2] + 2) // 4).astype(np.uint8), (ox, 1 - oy - a, a)
def save(k, i, x): Image.fromarray(x).save(os.path.join(OUT, '%s%04d.png' % (k, i)), compress_level=2)
what = sys.argv[1]; TRY = 'try' in sys.argv; step = 17 if TRY else 1
if what in ('layers', 'light'):
    f = os.path.join(MAIN, 'cache', 'film', 'p%05d' % P0); pic, info = rd(f + '.png'), rd(f + '_info.png'); L = oil.Look(pic, info); pl = oil.plan(L, 1 + NAMES.index('always'), P0)
if what == 'layers':
    p = oil.Painter(1920, 1080); w = T.w; print('strokes', [len(q[0]) for q in pl])
    t2 = T.nth('m7', 'then', 1); E = [w('m7', 'big') - 0.15, w('m7', 'first') + 0.7, t2 + 0.1, t2 + 0.9, w('m7', 'wherever') - 0.1, w('m7', 'something'), w('m7', 'see') - 0.2, w('m7', 'see') + 0.55]          # when each kind of brush begins; the last number is when all is done
    few = lambda q, m: tuple(np.asarray(a)[:m] if np.ndim(a) else a for a in q)
    for i in range(LAY, FOL, step):
        t = i / 12 + 0.02; u = S5(T.AT['strokes'] + 0.3, w('m7', 'brush') + 0.4, t)          # first the thin wash takes the place of the smooth picture
        if t < E[0]:
            x = p.strokes([few(pl[0], 1)], L.wash) if u > 0 else pic; x = (pic * (1 - u) + x.astype(np.float32) * u + 0.5).astype(np.uint8)
        else:
            G = []
            for k, q in enumerate(pl):
                n = len(q[0]); m = int(round(n * min(1.0, max(0.0, (t - E[k]) / (E[k + 1] - E[k])))))
                if m: G.append(few(q, m))
            x = p.strokes(G or [few(pl[0], 1)], L.wash)
        save('z', i, x)
if what == 'light':
    p = Close(1920, 1080, 4); p.strokes(pl, L.wash); a, e = FOL / 12, NUMS / 12; k0 = THK / 12
    for i in range(FOL, NUMS, step):
        t = i / 12 + 0.02; u = S5(a, k0 + 0.6, t); z = 4.0 ** u; cx, cy = 0.5 + (0.497 - 0.5) * u, 0.5 + (0.665 - 0.5) * u; v = S5(k0 + 0.2, e, t); an = math.radians(131.6 - 200 * v); low = 0.62 - 0.17 * math.sin(math.pi * v); r = 0.829; save('z', i, p.view(cx, cy, z, (r * math.cos(an), r * math.sin(an), low))[0])
if what == 'legs':
    p = Close(1920, 1080, 4); f = os.path.join(MAIN, 'cache', 'film', 'p00791'); pic, info = rd(f + '.png'), rd(f + '_info.png'); n = info[..., 2].astype(int) + 256 * (info[..., 0].astype(int) >> 5); yy, xx = np.mgrid[0:1080, 0:1920]; legs = (n != 3) & (abs(xx - 940) < 62) & (yy > 836) & (yy < 965); arms = legs & (yy < 875) & (abs(xx - 940) > 33); legs &= ~arms
    for nm in ('good', 'bad'):
        k = info.copy()
        q = pic
        if nm == 'bad': m = legs[..., None]; k = np.where(m, info[1000, 300], info).astype(np.uint8); q = np.where(m, 0.90 * np.roll(pic, 170, 1) + 0.10 * pic, pic).astype(np.uint8)          # her legs get the number of the ground, and ground is painted over them; a little of their color shows through, as it did in the film
        L = oil.Look(q, k); p.strokes(oil.plan(L, 1 + NAMES.index(cuts.shot(791)), 791), L.wash); x, box = p.view(940 / 1920, 815 / 1080, 3.2); save(nm, 0, x); print(nm, box)
print('DONE', what)
