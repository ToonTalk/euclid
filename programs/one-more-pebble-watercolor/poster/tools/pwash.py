"""The film's painter (tools/wash.py) for a sheet that stands upright: the same hand and the same brushes on a taller paper, so everything that wash.py measures against a picture 1080 high is measured against one REF high.
python poster/tools/pwash.py <folder with f00000.png> <out.jpg> [REF]"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
def load(ref=1527):
    import types
    f = os.path.join(ROOT, 'tools', 'wash.py'); m = types.ModuleType('pwash_%d' % ref); m.__file__ = f; exec(compile(open(f, encoding='utf-8').read().split("if __name__")[0].replace('1080', str(ref)), 'wash.py for %d' % ref, 'exec'), m.__dict__); return m
if __name__ == '__main__': w = load(int(sys.argv[3]) if len(sys.argv) > 3 else 1527); w.show(w.painting(os.path.join(sys.argv[1], 'f00000.png'), 0, 3)).save(sys.argv[2], quality=93)
