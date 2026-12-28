"""The oil painter. It looks at a picture from Blender and at its _info.png (which thing is where, how finely it wants to be painted, which way strokes go on it),
and paints it again with thousands of brushstrokes: big ones first, smaller ones over them where there is something to say, each with its own bristles and thickness.
The strokes are laid by the graphics card, as thick paint on canvas, and lit from the upper left.
python tools/oil.py one <picture.png> <out.png|jpg> [height] [k=v ...]"""
import ctypes as C, ctypes.wintypes as W, math, os, sys, time
import numpy as np
from PIL import Image
from scipy import ndimage as ND
import OpenGL; OpenGL.ERROR_CHECKING = False; OpenGL.ERROR_LOGGING = False
from OpenGL import GL as g
FINE = 1.0          # how large the brushes are, against the film's
F = np.float32; KT, K = 9, 17          # points along a stroke: when it is found, when it is drawn


def context():
    """OpenGL without anything on the screen: a window that is never shown."""
    u, d, o = C.WinDLL('user32'), C.WinDLL('gdi32'), C.WinDLL('opengl32'); u.CreateWindowExW.restype = W.HWND; u.CreateWindowExW.argtypes = [W.DWORD, W.LPCWSTR, W.LPCWSTR, W.DWORD] + [C.c_int] * 4 + [W.HWND, W.HMENU, W.HINSTANCE, W.LPVOID]; u.GetDC.restype = W.HDC; u.GetDC.argtypes = [W.HWND]; h = u.CreateWindowExW(0, 'STATIC', 'oil', 0, 0, 0, 8, 8, None, None, None, None); dc = u.GetDC(h)
    class P(C.Structure): _fields_ = [('nSize', W.WORD), ('nVersion', W.WORD), ('dwFlags', W.DWORD), ('iPixelType', C.c_ubyte), ('cColorBits', C.c_ubyte), ('x', C.c_ubyte * 13), ('cDepthBits', C.c_ubyte), ('y', C.c_ubyte * 3), ('d', W.DWORD * 3)]
    p = P(); p.nSize, p.nVersion, p.dwFlags, p.cColorBits, p.cDepthBits = 40, 1, 0x25, 32, 24; d.ChoosePixelFormat.argtypes = [W.HDC, C.c_void_p]; d.SetPixelFormat.argtypes = [W.HDC, C.c_int, C.c_void_p]; o.wglCreateContext.restype = C.c_void_p; o.wglCreateContext.argtypes = [W.HDC]; o.wglMakeCurrent.argtypes = [W.HDC, C.c_void_p]; d.SetPixelFormat(dc, d.ChoosePixelFormat(dc, C.byref(p)), C.byref(p)); assert o.wglMakeCurrent(dc, o.wglCreateContext(dc)), 'no OpenGL'; return h


VS = """#version 430
layout(std430,binding=0) readonly buffer P{vec2 p[];}; struct S{vec4 a,b,c;}; layout(std430,binding=1) readonly buffer Q{S s[];};
uniform vec2 size; const int K=%d; out vec2 uv; flat out vec4 A,B,D;
void main(){int i=gl_InstanceID,k=gl_VertexID/2; float side=float(gl_VertexID&1)*2.-1.; S q=s[i]; vec2 a=p[i*K+max(k-1,0)],b=p[i*K+min(k+1,K-1)],c=p[i*K+k]; vec2 t=normalize(b-a+vec2(1e-4,0)); vec2 n=vec2(-t.y,t.x); float hw=q.a.w*.5;
 float e=(k==0?-1.:k==K-1?1.:0.)*hw*.55; vec2 x=c+n*side*hw*1.12+t*e*1.0; uv=vec2(float(k)/float(K-1)*q.b.w+e,side*1.12); A=q.a;B=q.b;D=q.c; gl_Position=vec4(x/size*2.-1.,0,1);}""" % K
FS = """#version 430
in vec2 uv; flat in vec4 A,B,D; layout(location=0) out vec4 col; layout(location=1) out vec4 hgt; uniform sampler2D nz; uniform float px;
void main(){float w=A.w,l=max(B.w,1.),v=uv.y,u=uv.x,sd=D.x; float br=texture(nz,vec2(v*w/(px*3.1)/512.+sd*.731,u/(px*95.)/512.+sd*.377)).r; float b2=texture(nz,vec2(v*w/(px*7.)/512.+sd*.213,u/(px*260.)/512.+sd*.619)).g; float gr=texture(nz,vec2(u,v*w)/(px*3.)/512.+sd).b;
 float edge=1.-smoothstep(.80,1.02,abs(v)+(br-.5)*.42); float x=u/l; float st=smoothstep(-.50,-.30,u/w+(br-.5)*.30-.52*v*v); float en=1.-smoothstep(-.10,.42,(u-l)/w+(br-.5)*1.5*D.z+(b2-.5)*.8+.55*v*v); float a=smoothstep(.30,.62,edge*st*en);
 if(a<.01)discard; vec3 c=mix(A.rgb,B.rgb,smoothstep(.30,.74,b2+.16*v)); c*=1.+(br-.5)*.20; float ridge=smoothstep(.45,.88,abs(v))*(1.-smoothstep(.90,1.05,abs(v))); float h=D.y*(.55+.36*br+.50*ridge+.30*smoothstep(.6,.95,x)*(1.-x)*4.);
 col=vec4(c,a*D.w); hgt=vec4(h,0,0,a*D.w);}"""
VQ = "#version 430\nout vec2 t; void main(){vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1)*2.; t=q; gl_Position=vec4(q*2.-1.,0,1);}"
FQ = """#version 430
in vec2 t; out vec4 o; uniform sampler2D c,h; uniform sampler2D nz; uniform vec2 size; uniform float px,relief;
float weave(vec2 p){vec2 q=p/(px*2.6); float a=sin(q.x*3.14159),b=sin(q.y*3.14159); float k=step(0.,sin(q.x*1.5708)*sin(q.y*1.5708)); return mix(a*a,b*b,k);}
float H(vec2 p){float z=texture(h,p/size).r; return z*relief+weave(p)*.16*exp(-z*1.6);}
void main(){vec2 p=t*size; float e=px*.75; float l=H(p-vec2(e,0)),r=H(p+vec2(e,0)),d=H(p-vec2(0,e)),u=H(p+vec2(0,e)); vec3 n=normalize(vec3((l-r),(d-u),1.15)); vec3 L=normalize(vec3(-.55,.62,.62)); float f=dot(n,L)/L.z; vec3 k=texture(c,t).rgb; float s=pow(max(dot(n,normalize(L+vec3(0,0,1))),0.),46.);
 float lum=dot(k,vec3(.3,.6,.1)); k*=mix(1.,f,.62); k+=vec3(1.,.97,.90)*(s-.36)*.155*(.35+lum); o=vec4(clamp(k,0.,1.),1);}"""


class Painter:
    def __init__(s, w, h, over=2):
        """Pictures of w x h, painted at `over` times that size."""
        s.win = context(); s.w, s.h, s.o = w, h, over; s.W, s.H = w * over, h * over; s.px = FINE * h * over / 1080.0
        def prog(a, b):
            p = g.glCreateProgram()
            for t, x in ((g.GL_VERTEX_SHADER, a), (g.GL_FRAGMENT_SHADER, b)): q = g.glCreateShader(t); g.glShaderSource(q, x); g.glCompileShader(q); assert g.glGetShaderiv(q, g.GL_COMPILE_STATUS), g.glGetShaderInfoLog(q).decode(); g.glAttachShader(p, q)
            g.glLinkProgram(p); assert g.glGetProgramiv(p, g.GL_LINK_STATUS), g.glGetProgramInfoLog(p); return p
        s.ps, s.pq = prog(VS, FS), prog(VQ, FQ); s.vao = g.glGenVertexArrays(1); g.glBindVertexArray(s.vao); s.buf = g.glGenBuffers(2)
        def tex(w, h, f, wrap=g.GL_CLAMP_TO_EDGE, data=None, fmt=g.GL_RGBA, typ=g.GL_FLOAT):
            t = g.glGenTextures(1); g.glBindTexture(g.GL_TEXTURE_2D, t); g.glTexImage2D(g.GL_TEXTURE_2D, 0, f, w, h, 0, fmt, typ, data); [g.glTexParameteri(g.GL_TEXTURE_2D, a, b) for a, b in ((g.GL_TEXTURE_MIN_FILTER, g.GL_LINEAR), (g.GL_TEXTURE_MAG_FILTER, g.GL_LINEAR), (g.GL_TEXTURE_WRAP_S, wrap), (g.GL_TEXTURE_WRAP_T, wrap))]; return t
        r = np.random.default_rng(1); n = np.stack([ND.gaussian_filter(r.random((512, 512)), q, mode='wrap') for q in (0.7, 0.9, 1.0, 1.0)], -1); n = (n - n.mean((0, 1))) / n.std((0, 1)) * 0.24 + 0.5; s.nz = tex(512, 512, g.GL_RGBA16F, g.GL_REPEAT, np.clip(n, 0, 1).astype(F)); s.tc, s.th, s.tf = tex(s.W, s.H, g.GL_RGBA16F), tex(s.W, s.H, g.GL_RGBA16F), tex(s.W, s.H, g.GL_RGBA8, fmt=g.GL_RGBA, typ=g.GL_UNSIGNED_BYTE); s.fb = g.glGenFramebuffers(3); s.tw = tex(8, 8, g.GL_RGB16F, fmt=g.GL_RGB)
        g.glBindFramebuffer(g.GL_FRAMEBUFFER, s.fb[0]); g.glFramebufferTexture2D(g.GL_FRAMEBUFFER, g.GL_COLOR_ATTACHMENT0, g.GL_TEXTURE_2D, s.tc, 0); g.glFramebufferTexture2D(g.GL_FRAMEBUFFER, g.GL_COLOR_ATTACHMENT1, g.GL_TEXTURE_2D, s.th, 0); g.glDrawBuffers(2, [g.GL_COLOR_ATTACHMENT0, g.GL_COLOR_ATTACHMENT1]); assert g.glCheckFramebufferStatus(g.GL_FRAMEBUFFER) == g.GL_FRAMEBUFFER_COMPLETE
        g.glBindFramebuffer(g.GL_FRAMEBUFFER, s.fb[1]); g.glFramebufferTexture2D(g.GL_FRAMEBUFFER, g.GL_COLOR_ATTACHMENT0, g.GL_TEXTURE_2D, s.tf, 0); s.U = lambda p, n: g.glGetUniformLocation(p, n)
    def strokes(s, L, wash, relief=1.0):
        """L: list of (points N x K x 2 in picture pixels from the top left, color N x 3, second color N x 3, width N, length N, seed N, thickness N, dryness N, strength N), painted in this order. wash: the thin first layer, a small picture. Returns the lit painting."""
        P = np.concatenate([l[0] for l in L]).astype(F) * s.o; P[..., 1] = s.H - P[..., 1]; n = len(P); S = np.empty((n, 12), F); c = lambda i: np.concatenate([np.broadcast_to(l[i], (len(l[0]),) + np.shape(l[1])[1:] if i in (1, 2) else (len(l[0]),)) for l in L]); S[:, :3], S[:, 3], S[:, 4:7], S[:, 7], S[:, 8], S[:, 9], S[:, 10], S[:, 11] = c(1), c(3) * s.o, c(2), c(4) * s.o, c(5), c(6), c(7), c(8)
        g.glBindFramebuffer(g.GL_FRAMEBUFFER, s.fb[0]); g.glViewport(0, 0, s.W, s.H); g.glClearBufferfv(g.GL_COLOR, 1, (C.c_float * 4)(0.05, 0, 0, 1)); g.glUseProgram(s.ps); g.glUniform2f(s.U(s.ps, 'size'), s.W, s.H); g.glUniform1f(s.U(s.ps, 'px'), s.px); g.glActiveTexture(g.GL_TEXTURE0); g.glBindTexture(g.GL_TEXTURE_2D, s.nz); g.glUniform1i(s.U(s.ps, 'nz'), 0); g.glEnable(g.GL_BLEND); g.glBlendFunc(g.GL_SRC_ALPHA, g.GL_ONE_MINUS_SRC_ALPHA)
        h, w = wash.shape[:2]; g.glBindTexture(g.GL_TEXTURE_2D, s.tw); g.glPixelStorei(g.GL_UNPACK_ALIGNMENT, 1); g.glTexImage2D(g.GL_TEXTURE_2D, 0, g.GL_RGB16F, w, h, 0, g.GL_RGB, g.GL_FLOAT, np.ascontiguousarray(wash[::-1], F)); g.glBindFramebuffer(g.GL_READ_FRAMEBUFFER, s.fb[2]); g.glFramebufferTexture2D(g.GL_READ_FRAMEBUFFER, g.GL_COLOR_ATTACHMENT0, g.GL_TEXTURE_2D, s.tw, 0); g.glDrawBuffers(1, [g.GL_COLOR_ATTACHMENT0]); g.glBlitFramebuffer(0, 0, w, h, 0, 0, s.W, s.H, g.GL_COLOR_BUFFER_BIT, g.GL_LINEAR); g.glDrawBuffers(2, [g.GL_COLOR_ATTACHMENT0, g.GL_COLOR_ATTACHMENT1]); g.glBindFramebuffer(g.GL_READ_FRAMEBUFFER, s.fb[0]); g.glBindTexture(g.GL_TEXTURE_2D, s.nz)
        for i, a in enumerate((P, S)): a = np.ascontiguousarray(a); g.glBindBuffer(g.GL_SHADER_STORAGE_BUFFER, s.buf[i]); g.glBufferData(g.GL_SHADER_STORAGE_BUFFER, a.nbytes, a, g.GL_STREAM_DRAW); g.glBindBufferBase(g.GL_SHADER_STORAGE_BUFFER, i, s.buf[i])
        g.glDrawArraysInstanced(g.GL_TRIANGLE_STRIP, 0, 2 * K, n); g.glDisable(g.GL_BLEND); g.glBindFramebuffer(g.GL_FRAMEBUFFER, s.fb[1]); g.glUseProgram(s.pq)
        for i, (t, nm) in enumerate(((s.tc, 'c'), (s.th, 'h'), (s.nz, 'nz'))): g.glActiveTexture(g.GL_TEXTURE0 + i); g.glBindTexture(g.GL_TEXTURE_2D, t); g.glUniform1i(s.U(s.pq, nm), i)
        g.glUniform2f(s.U(s.pq, 'size'), s.W, s.H); g.glUniform1f(s.U(s.pq, 'px'), s.px); g.glUniform1f(s.U(s.pq, 'relief'), relief); g.glDrawArrays(g.GL_TRIANGLES, 0, 3); g.glPixelStorei(g.GL_PACK_ALIGNMENT, 1); b = g.glReadPixels(0, 0, s.W, s.H, g.GL_RGB, g.GL_UNSIGNED_BYTE); a = np.frombuffer(b, np.uint8).reshape(s.H, s.W, 3)[::-1].astype(np.uint16); o = s.o; return (sum(a[i::o, j::o] for i in range(o) for j in range(o)) // (o * o)).astype(np.uint8)


# ================================================================ what the painter sees
def lum(a): return a @ np.array((0.30, 0.59, 0.11), F)
def ids(info):
    """Whole numbers of things; where the edge of two things mixed them, the nearest clean one."""
    b = info[..., 2].astype(np.int32) + 256 * (info[..., 0].astype(np.int32) >> 5); same = (ND.maximum_filter(b, 3) == b) | (ND.minimum_filter(b, 3) == b); flat = (b == np.roll(b, 1, 0)) & (b == np.roll(b, -1, 0)) | (b == np.roll(b, 1, 1)) & (b == np.roll(b, -1, 1)); ok = flat | (same & False); i = ND.distance_transform_edt(~ok, return_distances=False, return_indices=True); return b[tuple(i)], i
class Look:
    """The picture as a painter sees it, at half size for everything that need not be sharp."""
    def __init__(s, pic, info, h=1080, sat=1.30):
        a = np.asarray(pic, F) / 255; s.H, s.W = a.shape[:2]; s.q = q = FINE * s.H / 1080          # q: size of one 1080-line pixel in this picture
        l = lum(a)[..., None]; a = np.clip(l + (a - l) * sat, 0, 1); d = l - 0.42; a = np.clip(a + np.array((0.055, 0.012, -0.070), F) * np.clip(d, 0, 1) * 1.2 + np.array((-0.030, -0.012, 0.085), F) * np.clip(-d, 0, 1) * 1.3, 0, 1); s.a = a          # lights a little warmer, shadows a little bluer
        s.id, ix = ids(info); f = np.asarray(info, F) / 255; e = f[..., 1][tuple(ix)]; s.mov = e > 0.495; s.det = np.clip((e - 0.5 * s.mov) / 0.49, 0, 1); s.ang = ((np.asarray(info)[..., 0][tuple(ix)] & 31).astype(F) + 0.5) / 32 * np.pi; b = s.id; e = np.zeros(b.shape, bool); e[:, 1:] |= b[:, 1:] != b[:, :-1]; e[1:] |= b[1:] != b[:-1]; s.far = ND.distance_transform_edt(~(e[::2, ::2] | e[1::2, ::2] | e[::2, 1::2] | e[1::2, 1::2])).astype(F) * 2          # how far the nearest edge of a thing is
        m = (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4; y = lum(m); G = ND.gaussian_filter; k = q / 2; s.rough = np.sqrt(G((y - G(y, 6 * k)) ** 2, 5 * k)); s.fine = np.sqrt(G((y - G(y, 2.5 * k)) ** 2, 2.5 * k))          # how much goes on around a place, coarse and fine
        det, ang = s.det[::2, ::2], s.ang[::2, ::2]; near = det >= 0.30; y1 = G(y, 2.2 * k); gx, gy = ND.sobel(y1, 1), ND.sobel(y1, 0); es = e & ~ND.binary_dilation(s.mov, iterations=3); es = G(es[::2, ::2].astype(F), 1.5 * k); ax, ay = ND.sobel(es, 1), ND.sobel(es, 0); ee = G(e[::2, ::2].astype(F), 1.5 * k); ex, ey = ND.sobel(ee, 1), ND.sobel(ee, 0); yy, xx = np.mgrid[0:y.shape[0], 0:y.shape[1]].astype(F) / y.shape[0]; sky = det < 0.02
        ang = np.where(sky, 0.42 * np.sin(4.1 * xx + 1.7 * np.sin(3.3 * yy + 1.0)) + 0.30 * np.sin(7.3 * yy - 2.1 * xx + 2.0), ang + 0.16 * np.sin(6 * xx + 3 * yy) + 0.10 * np.sin(17 * yy - 5 * xx)); C2, S2 = np.cos(2 * ang), np.sin(2 * ang)
        for near_ in (False, True):          # things that matter are painted along their edges and shading; what lies behind them keeps its own sweep right up to them
            w = (near == near_).astype(F) * 1.0; u_, v_, g_ = (ex, ey, 1.0) if near_ else (ax, ay, s.far > 5 * q); a_ = 0.6 if near_ else 0.45; c2 = -G(w * (g_ * (gx * gx - gy * gy) + a_ * (u_ * u_ - v_ * v_)), (4.5 if near_ else 7) * k); s2 = -G(w * (g_ * 2 * gx * gy + 2 * a_ * u_ * v_), (4.5 if near_ else 7) * k); f0 = 0.0012 if near_ else 0.0200; C2 = np.where(near == near_, c2 + f0 * C2, C2); S2 = np.where(near == near_, s2 + f0 * S2, S2)
        s.dir = 0.5 * np.arctan2(S2, C2).astype(F); s.wash = np.stack([G(m[..., c], 5 * k) for c in range(3)], -1) * np.array((0.97, 0.93, 0.90), F); n = 2048; w = [np.bincount(b[::4, ::4].ravel(), v.ravel(), n) for v in (np.ones(b[::4, ::4].shape),) + tuple(np.mgrid[0:s.H:4, 0:s.W:4])]; s.cy, s.cx = w[1] / np.maximum(w[0], 1), w[2] / np.maximum(w[0], 1); mv = np.bincount(b[::4, ::4].ravel(), s.mov[::4, ::4].ravel(), n) > 0.5 * np.maximum(w[0], 1); o = ND.find_objects(b + 1, n); box = {int(i): (o[i][1].start, o[i][1].stop, o[i][0].start, o[i][0].stop) for i in np.flatnonzero(mv) if i < len(o) and o[i] is not None}; area = {i: (q[1] - q[0]) * (q[3] - q[2]) for i, q in box.items()}
        far_ = [i for i in box if area[i] > 0.15 * s.W * s.H and w[0][i] * 16 < 0.03 * area[i]]; s.mov = s.mov & ~np.isin(b, far_) if far_ else s.mov; s.movers = [(i,) + q for i, q in box.items() if i not in far_]          # a number shared by children all over the field is not one thing that moves
    def at(s, m, x, y):
        k = s.H // m.shape[0]; return m[np.clip((y / k).astype(np.int32), 0, m.shape[0] - 1), np.clip((x / k).astype(np.int32), 0, m.shape[1] - 1)]


def trace(L, x, y, l, stop, wobble, r1, r2):
    """Strokes of length l through x, y that follow the forms and stop where another thing begins or the color changes. Returns points, and how long each became."""
    n = len(x); i0 = L.at(L.id, x, y); c0 = L.at(L.a, x, y); P = np.empty((n, KT, 2), F); m = KT // 2; P[:, m] = np.stack([x, y], 1); th0 = L.at(L.dir, x, y) + (r1 * 2 - 1) * wobble * 1.7 + np.where(r2 < 0.5, np.pi, 0).astype(F); reach = []; st = l / (KT - 1)
    for sd in (1, -1):
        px, py = x.astype(F).copy(), y.astype(F).copy(); th = th0 + (np.pi if sd < 0 else 0); on = np.ones(n, bool); far = np.full(n, 0.35, F)
        for j in range(1, m + 1):
            nx, ny = px + np.cos(th) * st, py + np.sin(th) * st; on = on & (L.at(L.id, nx, ny) == i0) & (np.abs(L.at(L.a, nx, ny) - c0).sum(-1) < stop); px, py = nx, ny; P[:, m + sd * j] = np.stack([px, py], 1); far += on; d = (L.at(L.dir, px, py) - th + np.pi / 2) % np.pi - np.pi / 2; th = th + np.where(on, np.clip(d, -0.5, 0.5) * 0.6, 0)
        reach.append(np.minimum(far, m))
    t = (m - reach[1])[:, None] + (reach[0] + reach[1])[:, None] * np.linspace(0, 1, K, dtype=F); i = np.clip(t.astype(np.int32), 0, KT - 2); u = (t - i)[..., None]; r = np.arange(n)[:, None]; a, b, c, e = P[r, np.maximum(i - 1, 0)], P[r, i], P[r, i + 1], P[r, np.minimum(i + 2, KT - 1)]          # a smooth curve through the part that was free to paint
    return (b + 0.5 * u * (c - a + u * (2 * a - 5 * b + 4 * c - e + u * (3 * (b - c) + e - a)))).astype(F), (reach[0] + reach[1]) * st


# width, length, how far apart, how thick the paint, how freely the direction wanders, color change at which a stroke stops (1080-line pixels)
LAYERS = [dict(w=86, l=380, gap=44, h=0.50, wob=0.20, stop=9, jit=0.060), dict(w=52, l=250, gap=27, h=0.75, wob=0.15, stop=0.60, jit=0.070), dict(w=31, l=158, gap=16.5, h=0.95, wob=0.12, stop=0.42, jit=0.060), dict(w=16.5, l=84, gap=9.0, h=1.0, wob=0.09, stop=0.32, jit=0.038), dict(w=8.4, l=42, gap=4.9, h=0.9, wob=0.05, stop=0.24, jit=0.018), dict(w=4.8, l=21, gap=2.9, h=0.7, wob=0.03, stop=0.20, jit=0.007), dict(w=3.0, l=9.5, gap=1.9, h=0.55, wob=0.02, stop=0.14, jit=0.004)]
STILL, MOVE = 30, 16          # after how many poses a stroke is laid anew: on what stands still, on what moves
def rnd(i, j, a, b, n0, n1):
    """Random numbers n0 to n1 for every brushstroke, always the same ones for the same stroke."""
    U = np.uint32; u = lambda v: np.asarray(v, np.int64).astype(U)
    with np.errstate(over='ignore'):
        h = (u(i) * U(73856093) ^ u(j) * U(19349663) ^ u(a) * U(83492791) ^ u(b) * U(2654435761))[:, None] + np.arange(n0 + 1, n1 + 1, dtype=U) * U(0x9E3779B9)
        for s_, k in ((16, 0x7feb352d), (15, 0x846ca68b)): h ^= h >> U(s_); h *= U(k)
        h ^= h >> U(16)
    return h.astype(F) * F(2.0 ** -32)
def places(L, gap, w):
    """Where strokes may start: a lattice for all that stands still, and a small lattice of its own for each thing that moves, which goes along with it."""
    def box(x0, x1, y0, y1, cx, cy, t): i, j = np.meshgrid(np.arange(math.floor((x0 - cx) / gap) - 1, math.ceil((x1 - cx) / gap) + 2), np.arange(math.floor((y0 - cy) / gap) - 1, math.ceil((y1 - cy) / gap) + 2)); i, j = i.ravel(), j.ravel(); return np.stack([i, j, np.full(len(i), t)]), np.stack([(i + 0.5 * (j % 2)) * gap + cx, j * gap + cy])
    B = [box(0, L.W, 0, L.H, 0, 0, 0)] + [box(x0, x1, y0, y1, L.cx[t], L.cy[t], t) for t, x0, x1, y0, y1 in L.movers]; return np.concatenate([b[0] for b in B], 1), np.concatenate([b[1] for b in B], 1)
def plan(L, seed=0, boil=0):
    """All strokes for one picture. seed: the hand of this shot; boil: the number of the pose, so that now and then a stroke is laid anew."""
    out = []; q = L.q
    for k, y in enumerate(LAYERS):
        w, l, gap = y['w'] * q, y['l'] * q, y['gap'] * q; I, X_ = places(L, gap, w); own = rnd(I[0], I[1], I[2] + 1000 * seed, k + 1, 0, 2); life = np.floor(own[:, 0] + boil / np.where(I[2] > 0, MOVE, STILL)).astype(np.int64); jit = rnd(I[0], I[1], I[2] + 1000 * seed, (k + 1) * 1000 + life, 9, 11); x, y_ = X_[0] + (jit[:, 0] - 0.5) * gap * 1.1, X_[1] + (jit[:, 1] - 0.5) * gap * 1.1; ok = (x > -w) & (x < L.W + w) & (y_ > -w) & (y_ < L.H + w); xc, yc = np.clip(x, 0, L.W - 1), np.clip(y_, 0, L.H - 1); ok &= L.at(L.id, xc, yc) * L.at(L.mov, xc, yc) == I[2]          # only on its own thing
        if k > 3: d = L.at(L.det, xc, yc); ok &= d > 0.05
        I, own, life, xc, yc = I[:, ok], own[ok], life[ok], xc[ok], yc[ok]; ok = np.ones(len(xc), bool); o = rnd(I[0], I[1], I[2] + 1000 * seed, (k + 1) * 1000 + life, 0, 9); d, rough, fine, far = L.at(L.det, xc, yc), L.at(L.rough, xc, yc), L.at(L.fine, xc, yc), L.at(L.far, xc, yc)
        if k == 1: ok &= far > 0.20 * w
        if k == 2: ok &= (far > 0.24 * w) & ((rough > 0.012) | (d > 0.3) | (o[:, 4] < 0.62))
        if k == 3: ok &= (far > 0.26 * w) & ((rough > 0.030) & (d > 0.02) | (rough > 0.05) | (far < 1.3 * w) & (d > 0.30) | (d > 0.42) | (o[:, 4] < 0.07))
        if k == 4: ok &= (far > 0.24 * w) & ((fine > 0.026) & (d > 0.05) | (far < 1.3 * w) & (d > 0.30) | (d > 0.70))
        if k == 5: ok &= ((fine > 0.026) & (d > 0.40)) | ((d > 0.80) & (far < 3 * w)) | ((far < 1.0 * w) & (d > 0.40)) | ((fine > 0.05) & (d > 0.30))
        if k == 6: ok &= (d > 0.80) & (fine > 0.024)
        i = np.flatnonzero(ok); i = i[np.argsort(own[i, 1], kind='stable')]; n = len(i)
        if not n: continue
        xs, ys, o = xc[i].astype(F), yc[i].astype(F), o[i]; P, ln = trace(L, xs, ys, (l * (0.62 + 0.76 * o[:, 6])).astype(F), y['stop'], y['wob'], o[:, 0], o[:, 1]); id0 = L.at(L.id, xs, ys); C_ = np.zeros((n, 3), F); wt = np.zeros((n, 1), F)
        for j in range(0, K, 4 if k < 4 else 8): px, py = P[:, j, 0], P[:, j, 1]; m = (L.at(L.id, px, py) == id0)[:, None] * (1.0 if j != K // 2 else 1.5); C_ += L.at(L.a, px, py) * m; wt += m
        C_ = np.where(wt > 0, C_ / np.maximum(wt, 1e-3), L.at(L.a, xs, ys)) if k < 5 else L.at(L.a, xs, ys); jt = y['jit'] * np.where(L.at(L.det, xs, ys) > 0.7, 0.45, 1.0)[:, None]; v = (o[:, 7] - 0.5)[:, None] * 2 * jt; hue = (o[:, 8] - 0.5)[:, None] * 2 * jt * np.array((1.0, -0.12, -1.0), F); c1 = np.clip(C_ * (1 + v * 1.3) + hue * 0.75, 0, 1); c2 = np.clip(C_ * (1 - v * 1.1 + 0.05 * (o[:, 4] - 0.5)[:, None]) - hue * 0.65, 0, 1); lt = lum(C_); out.append((P, c1, c2, np.minimum(w * (0.70 + 0.60 * o[:, 3]), 0.34 * w + 2.3 * far[i]).astype(F), ln, o[:, 2] * 97, (y['h'] * (0.60 + 0.75 * lt) * np.where(L.at(L.det, xs, ys) > 0.7, 0.62, 1.0)).astype(F), 0.7 if k < 4 else 0.4, 1.0))
    return out


def paint(p, path, seed=0, boil=0): pic = np.asarray(Image.open(path).convert('RGB')); info = np.asarray(Image.open(path[:-4] + '_info.png').convert('RGB')); L = Look(pic, info); return p.strokes(plan(L, seed, boil), L.wash)
if __name__ == '__main__':
    if sys.argv[1] == 'one':
        im = Image.open(sys.argv[2]); t = time.time(); p = Painter(*im.size); t1 = time.time(); a = paint(p, sys.argv[2]); t2 = time.time(); Image.fromarray(a).save(sys.argv[3], quality=94); print(im.size, 'ready in %.1f s, painted in %.2f s' % (t1 - t, t2 - t1))
    if sys.argv[1] == 'seq':          # seq <folder of pictures> <shot> <folder for paintings> <first:last:step>
        A = [int(v) for v in sys.argv[5].split(':')]; os.makedirs(sys.argv[4], exist_ok=True); p = None; t = time.time(); n = 0
        for i in range(*A): f = os.path.join(sys.argv[2], '%s%04d.png' % (sys.argv[3], i)); p = p or Painter(*Image.open(f).size); a = paint(p, f, 1, i); Image.fromarray(a).save(os.path.join(sys.argv[4], '%s%04d.png' % (sys.argv[3], i)), compress_level=2); n += 1
        print('painted %d, %.2f s each' % (n, (time.time() - t) / n))
