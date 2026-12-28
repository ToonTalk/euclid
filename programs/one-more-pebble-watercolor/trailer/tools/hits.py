"""Every pebble that lands in the film, in the film's own time, for the trailer's sound. python trailer/tools/hits.py -> trailer/cache/hits.json"""
import json, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(R), 'tools')); import plan as PL, timing as T
out = [(float(t), float(x), k, n) for n, f in PL.DANCES.items() if n != 'tau' for t, x, k in f().hits if t <= T.ENDS[n] + 0.3]; json.dump(out, open(os.path.join(R, 'cache', 'hits.json'), 'w')); print(len(out), 'pebbles')
