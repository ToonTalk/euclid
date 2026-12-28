"""Collects what the Making Of shows from the finished film. python making/tools/assets.py  ->  making/cache/clips/*.npy, making/cache/thumbs.npy"""
import os, sys, subprocess
from concurrent.futures import ThreadPoolExecutor
import numpy as np, imageio_ffmpeg
MAIN = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(MAIN, 'tools')); import timing as T
FF = imageio_ffmpeg.get_ffmpeg_exe(); OUT = os.path.join(MAIN, 'making', 'cache', 'clips'); os.makedirs(OUT, exist_ok=True); FILM = os.path.join(MAIN, 'cache', 'story.mp4') if os.path.exists(os.path.join(MAIN, 'cache', 'story.mp4')) else os.path.join(MAIN, 'out', 'the-last-lighthouse.mp4'); N = 10481; TW, TH = 160, 90
def grab(t, n, w, crop=None, f=FILM):
    vf = ('crop=%d:%d:%d:%d,' % (crop[2], crop[3], crop[0], crop[1]) if crop else ''); a = (crop[3] / crop[2]) if crop else 9 / 16; h = int(round(w * a / 2)) * 2
    r = subprocess.run([FF, '-loglevel', 'error', '-threads', '2', '-ss', '%.4f' % (round(t * 24) / 24 - 0.012 if t > 0.02 else 0), '-i', f, '-an', '-vf', vf + 'scale=%d:%d:flags=lanczos' % (w, h), '-fps_mode', 'passthrough', '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True); assert r.stdout, r.stderr.decode()[-400:]
    return np.frombuffer(r.stdout, np.uint8).reshape(-1, h, w, 3)
def thumbs():
    p = os.path.join(MAIN, 'making', 'cache', 'thumbs.npy')
    if not os.path.exists(p):
        a = np.lib.format.open_memmap(p + '.part.npy', 'w+', np.uint8, (N, TH, TW, 3)); q = subprocess.Popen([FF, '-loglevel', 'error', '-i', FILM, '-an', '-vf', 'scale=%d:%d:flags=area' % (TW, TH), '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE); i = 0
        while (b := q.stdout.read(TW * TH * 3)): a[i] = np.frombuffer(b, np.uint8).reshape(TH, TW, 3); i += 1
        assert i == N, i; a.flush(); del a; os.replace(p + '.part.npy', p)
    return np.load(p, mmap_mode='r')
if __name__ == '__main__':
    thumbs(); import json; J = json.load(open(os.path.join(MAIN, 'making', 'clips.json'))) if os.path.exists(os.path.join(MAIN, 'making', 'clips.json')) else {}; some = sys.argv[1:] or list(J)
    with ThreadPoolExecutor(3) as ex:
        for n, x in zip(some, ex.map(lambda n: grab(*J[n]), some)): np.save(os.path.join(OUT, n + '.npy'), x); print(n, x.shape, end=' | ')
