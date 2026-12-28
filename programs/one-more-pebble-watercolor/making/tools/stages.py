"""One painting, built up step by step: the program that paints the film (tools/wash.py), with a knob on each of its steps. python making/tools/stages.py [names]  ->  making/cache/stages, at twice the size of the film"""
import os, sys, inspect, time
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
MAIN = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(MAIN, 'tools'))
import wash
src = inspect.getsource(wash.painting)
def knob(a, b):
    global src
    assert src.count(a) == 1, a; src = src.replace(a, b)
knob('def painting(', 'def staged(K, '); knob('T = T + (R - T) * a\n', "T = T + (R - T) * a * K['wet']\n"); knob('* 1.5 + np.clip(e2, 0, 0.4) * 0.45;', "* 1.5 * K['edge'] + np.clip(e2, 0, 0.4) * 0.45 * K['edge'];"); knob("* 0.5; dry = 1 - 0.75 * a[..., 0]", "* 0.5 * K['edge']; dry = 1 - 0.75 * a[..., 0]"); knob("band * dry * c['rim']", "band * dry * c['rim'] * K['edge']"); knob('grain = 1 - P * (0.17', "grain = 1 - K['grain'] * P * (0.17"); knob("gap = band", "gap = K['edge'] * band"); knob("bloom = c['bloom'] * calm", "bloom = c['bloom'] * calm * K['edge']"); knob("mult = 1 + (c['flow']", "mult = 1 + (0.3 + 0.7 * K['grain']) * (c['flow']")
exec(src, vars(wash))
D = os.path.join(MAIN, 'making', 'cache', 'stages'); FR = os.path.join(MAIN, 'frames'); TAU, SKY = 1190, 7215
JOBS = dict(s1=(TAU, 4, dict(wet=0, edge=0, grain=0), 0), s2=(TAU, 4, dict(wet=1, edge=0, grain=0), 0), s3=(TAU, 4, dict(wet=1, edge=1, grain=0), 0), s4=(TAU, 4, dict(wet=1, edge=1, grain=1), 0), s5=(TAU, 4, dict(wet=1, edge=1, grain=1), 1.0), sky=(SKY, 31, dict(wet=1, edge=1, grain=1), 1.0))
def make(n):
    f, seed, K, pen = JOBS[n]; t0 = time.time(); x = wash.staged(K, os.path.join(FR, 'f%05d.png' % f), f, seed, h=2160, pencil=pen); Image.fromarray((x * 255 + 0.5).astype(np.uint8)).save(os.path.join(D, n + '.png')); return n, time.time() - t0
if __name__ == '__main__':
    os.makedirs(D, exist_ok=True); some = sys.argv[1:] or list(JOBS)
    with ProcessPoolExecutor(3) as ex: [print(n, '%.0f s' % s, end=' | ') for n, s in ex.map(make, some)]
    print()
