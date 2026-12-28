"""The film, shot by shot. blender -b -P tools/film.py -- [--part i/n] [--shots a,b] [--frames 10,20] [--at shot:0.5,...] [--step k] [--width 1920] [--samples 16] [--out folder]"""
import os, sys, time, importlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage import *
import space
SHOTS = {}
for m in ('shots_a', 'shots_b', 'shots_c'):
    if os.path.exists(os.path.join(T.ROOT, 'tools', m + '.py')): SHOTS.update(importlib.import_module(m).SHOTS)

def cool(limit=90):
    """Waits while the graphics card is too hot."""
    import subprocess
    for _ in range(60):
        try: c = int(subprocess.run(['nvidia-smi', '--query-gpu=temperature.gpu', '--format=csv,noheader'], capture_output=True, text=True, timeout=10).stdout.split()[0])
        except Exception: return
        if c < limit: return
        time.sleep(4)
if __name__ == '__main__':
    import argparse; a = argparse.ArgumentParser(); [a.add_argument('--' + n, default=d) for n, d in (('part', '0/1'), ('shots', ''), ('frames', ''), ('at', ''), ('step', '1'), ('width', '1920'), ('samples', '32'), ('out', ''))]; a = a.parse_args(sys.argv[sys.argv.index('--') + 1:]); out = a.out or os.path.join(T.ROOT, 'frames'); os.makedirs(out, exist_ok=True); F = list(range(0, round(T.LENGTH * T.FPS), int(a.step))); W_ = int(a.width); again_ = bool(a.frames or a.at)
    if a.frames: F = [int(x) for x in a.frames.split(',')]
    if a.at: F = [int((AT[n] + float(u) * (T.ENDS[n] - AT[n])) * T.FPS) for n, u in ((x.split(':') + ['0.5'])[:2] for x in a.at.split(','))]
    jobs = {}
    for f in F: jobs.setdefault(T.shot(f), []).append(f)
    if a.shots: jobs = {n: v for n, v in jobs.items() if n in a.shots.split(',')}
    i, n = map(int, a.part.split('/'))
    if n > 1:          # share the shots out evenly
        load = [0] * n; mine = {}
        for nm in sorted(jobs, key=lambda q: -len(jobs[q])): j = load.index(min(load)); load[j] += len(jobs[nm]) + 20; mine.setdefault(j, []).append(nm)
        jobs = {nm: jobs[nm] for nm in jobs if nm in mine.get(i, [])}
    def one(nm, fr):
        todo = [f for f in fr if again_ or not os.path.exists(os.path.join(out, 'f%05d.png' % f))]
        if not todo: return
        t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); space._f.clear(); space._tw.clear(); setup(W_, W_ * 9 // 16, int(a.samples)); go = SHOTS[nm](); print('BUILT %s %.1f s, %d pictures' % (nm, time.time() - t0, len(todo)), flush=True); t0 = time.time()
        for f in todo:
            if f % 40 == 0: cool()
            go(f / T.FPS + 1e-6); p = os.path.join(out, 'f%05d.png' % f); bpy.context.scene.render.filepath = p[:-4] + '.part.png'; bpy.ops.render.render(write_still=True); os.replace(p[:-4] + '.part.png', p)
        print('FRAME %s done, %.2f s a picture' % (nm, (time.time() - t0) / len(todo)), flush=True)

    import traceback; bad = 0
    for nm, fr in jobs.items():
        try: one(nm, fr)
        except Exception:
            traceback.print_exc(); bad += 1; print('Error in shot', nm, flush=True)
            if not again_: break
    if bad: sys.exit(1)
