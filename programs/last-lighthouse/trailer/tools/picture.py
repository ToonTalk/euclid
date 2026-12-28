"""The trailer's pictures: the film's pictures graded as in the film, with titles of their own. python trailer/tools/picture.py [workers] -> trailer/cache/pieces/*.mp4"""
import os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cut as C
import numpy as np, finish as G, imageio_ffmpeg
LET = [('THE LAST LIGHTHOUSE', 0.40, 0.20, C.TITLE, 1e9, 0.112, G.F, G.CREAM), ('A story about Euclid’s proof', 0.40, 0.325, C.SUB, 1e9, 0.044, G.G, G.CREAM), ('An idea by Ken Kahn', 0.40, 0.395, C.SUB + 0.5, 1e9, 0.034, G.G, G.SOFT)]
G.TITLES = [(a, x, y, 1e9, 2e9, s, f, c) for a, x, y, _, _, s, f, c in LET]
def picture(seg, f):
    i, n, a, b, g0, v, _ = seg; g = g0 + (f - a) * v; x = np.frombuffer(G.grade((G.pic(g), g / 24, None, 1)), np.uint8).reshape(1080, 1920, 3); t = f / 24
    if i < len(C.SEG) - 1 and t > 0.6: return x
    y = x.astype(np.float32) / 255
    for j, (_, _, _, t0, _, _, _, col) in enumerate(LET):
        k = float(np.clip((t - t0) / 0.7, 0, 1)); k = k * k * (3 - 2 * k)
        if k > 0: a_, sh = G.title(1920, 1080, j); y = y * (1 - 0.55 * k * sh); y = y + (np.array(col, np.float32) - y) * a_ * k * 0.97
    y = y * min(1, t / 0.6) * float(np.clip((C.LENGTH - t) / 0.8, 0, 1)); return (np.clip(y, 0, 1) * 255 + 0.5).astype(np.uint8)
def piece(seg):
    i, n, a, b = seg[:4]; out = os.path.join(C.ROOT, 'cache', 'pieces', '%02d.mp4' % i); p = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '24', '-i', '-'] + G.X264[:-4] + ['-threads', '2'] + G.X264[-2:] + [out], stdin=subprocess.PIPE)
    for f in range(a, b): p.stdin.write(picture(seg, f).tobytes())
    p.stdin.close(); return n, p.wait()
if __name__ == '__main__':
    some = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else None; S = [s for s in C.SEG if some is None or s[0] in some]
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 2) as ex: r = list(ex.map(piece, sorted(S, key=lambda s: s[2] - s[3])))
    print(len(r), 'pieces,', [n for n, c in r if c] or 'all well')
