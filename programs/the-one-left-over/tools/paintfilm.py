"""Paints the recorded pictures in oil, shot by shot. python tools/paintfilm.py [--part i/n] [--shots a,b] [--wait]
A painting is made again only if its picture is newer. --wait: keep going while the recorder is still working (until cache/film/recorded exists)."""
import argparse, os, sys, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import oil, cuts
ROOT = cuts.ROOT; SRC, OUT = os.path.join(ROOT, 'cache', 'film'), os.path.join(ROOT, 'cache', 'painted'); NAMES = [n for n, _ in cuts.S]
def src(f): return os.path.join(SRC, 'p%05d.png' % f)
def dst(f): return os.path.join(OUT, 'p%05d.png' % f)
def due(f):
    a, b = src(f), dst(f); return os.path.exists(a) and os.path.exists(a[:-4] + '_info.png') and (not os.path.exists(b) or os.path.getmtime(b) < os.path.getmtime(a))
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--part', default='0/1'); a.add_argument('--shots', default=''); a.add_argument('--wait', action='store_true'); a = a.parse_args(); os.makedirs(OUT, exist_ok=True); i, n = map(int, a.part.split('/')); some = a.shots.split(',') if a.shots else None
    mine = [f for f in range(cuts.N12) if f % n == i and (not some or cuts.shot(f) in some)]; p = None; k = 0; t0 = time.time(); busy = 0.0
    while True:
        over = os.path.exists(os.path.join(SRC, 'recorded')); todo = [f for f in mine if due(f)]
        for f in todo:
            t = time.time(); p = p or oil.Painter(*Image.open(src(f)).size); x = oil.paint(p, src(f), 1 + NAMES.index(cuts.shot(f)), f); tmp = dst(f)[:-4] + '.part.png'; Image.fromarray(x).save(tmp, compress_level=2); os.replace(tmp, dst(f)); k += 1; busy += time.time() - t
            if k % 100 == 0: print('painted %d, %.2f s each, now at %s' % (k, busy / k, cuts.shot(f)), flush=True)
        if not a.wait or (over and not [f for f in mine if due(f)]): break
        time.sleep(5)
    print('DONE painted %d in %.0f min; %d of my pictures have no painting' % (k, (time.time() - t0) / 60, sum(not os.path.exists(dst(f)) for f in mine)))
