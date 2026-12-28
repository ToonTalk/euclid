"""Records the film, shot by shot, 12 poses a second. blender -b -P tools/film.py -- [--part i/n] [--shots a,b] [--at shot:0.5,...] [--step k] [--height 1080] [--samples 16] [--out folder]"""
import os, sys, time, glob, importlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage import *
from cuts import S, AT, ENDS, shot, N12
SHOTS = {}
for m in ('shots_a', 'shots_b', 'shots_c'):
    if os.path.exists(os.path.join(ROOT, 'tools', m + '.py')): SHOTS.update(importlib.import_module(m).SHOTS)
def cool(limit=94):
    """Waits while the graphics card is too hot."""
    import subprocess
    for _ in range(60):
        try: c = int(subprocess.run(['nvidia-smi', '--query-gpu=temperature.gpu', '--format=csv,noheader'], capture_output=True, text=True, timeout=10).stdout.split()[0])
        except Exception: return
        if c < limit: return
        time.sleep(4)
if __name__ == '__main__':
    import argparse; a = argparse.ArgumentParser(); [a.add_argument('--' + n, default=d) for n, d in (('part', '0/1'), ('shots', ''), ('at', ''), ('step', '1'), ('height', '1080'), ('samples', '16'), ('out', ''))]; a = a.parse_args(sys.argv[sys.argv.index('--') + 1:]); out = a.out or os.path.join(ROOT, 'cache', 'film'); os.makedirs(out, exist_ok=True); F = list(range(0, N12, int(a.step))); again = bool(a.at)
    if a.at: F = sorted({min(int((AT[n] + float(u) * (ENDS[n] - AT[n])) * 12 + 1e-6), N12 - 1) for n, u in ((x.split(':') + ['0.5'])[:2] for x in a.at.split(','))})
    jobs = {}
    for f in F: jobs.setdefault(shot(f), []).append(f)
    if a.shots: jobs = {n: v for n, v in jobs.items() if n in a.shots.split(',')}
    i, n = map(int, a.part.split('/'))
    if n > 1:          # share the shots out evenly
        load = [0] * n; mine = {}
        for nm in sorted(jobs, key=lambda q: -len(jobs[q])): j = load.index(min(load)); load[j] += len(jobs[nm]) + 14; mine.setdefault(j, []).append(nm)
        jobs = {nm: jobs[nm] for nm in jobs if nm in mine.get(i, [])}
    def one(nm, fr):
        todo = [f for f in fr if again or not os.path.exists(os.path.join(out, 'p%05d.png' % f))]
        if not todo: return
        t0 = time.time(); place_, make = SHOTS[nm]; setting(place_); ready(int(a.height), int(a.samples)); go_ = make(AT[nm], ENDS[nm]); sc = bpy.context.scene; f_ = record(sc); print('BUILT %s %.1f s, %d pictures, %d things' % (nm, time.time() - t0, len(todo), ID[0]), flush=True); t0 = time.time()
        for f in todo:
            if f % 6 == 0: cool()
            go_(f / 12 + 1e-6); bpy.context.view_layer.update(); p = os.path.join(out, 'p%05d.png' % f); tmp = 'tmp%d_%d_' % (os.getpid(), f); f_.directory = out; f_.file_name = tmp; sc.render.filepath = p[:-4] + '.part.png'; bpy.ops.render.render(write_still=True); g = glob.glob(os.path.join(out, tmp + '*')); assert len(g) == 1, g; os.replace(g[0], p[:-4] + '_info.png'); os.replace(p[:-4] + '.part.png', p)
        print('FRAME %s done, %.2f s a picture' % (nm, (time.time() - t0) / len(todo)), flush=True)
    import traceback; bad = 0
    for nm, fr in jobs.items():
        if nm not in SHOTS: print('Error: no shot', nm); bad += 1; continue
        try: one(nm, fr)
        except Exception: traceback.print_exc(); bad += 1; print('Error in shot', nm, flush=True)
    print('DONE'); sys.exit(1 if bad else 0)
