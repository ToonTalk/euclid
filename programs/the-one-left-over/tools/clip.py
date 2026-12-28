"""Joins painted poses into a silent clip and checks it.  python tools/clip.py <out.mp4> <crf> <shot:first:last> ...   (cache/paint, 12 poses a second, 24 pictures a second)"""
import os, subprocess, sys, imageio_ffmpeg, numpy as np
from PIL import Image
ff = imageio_ffmpeg.get_ffmpeg_exe(); out, crf = sys.argv[1], sys.argv[2]; L = []
for a in sys.argv[3:]: n, i, j = a.split(':'); L += ['cache/paint/%s%04d.png' % (n, k) for k in range(int(i), int(j))]
gone = [f for f in L if not os.path.exists(f)]; assert not gone, ('missing', gone[:5])
p = subprocess.Popen([ff, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '12', '-i', '-', '-an', '-r', '24', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-preset', 'slow', '-crf', crf, '-movflags', '+faststart', out], stdin=subprocess.PIPE); last = None; D = []
for f in L: a = np.asarray(Image.open(f).convert('RGB')); assert a.shape == (1080, 1920, 3), f; p.stdin.write(a.tobytes()); s = a[::4, ::4].astype(float); D.append(0 if last is None else np.abs(s - last).mean()); last = s; assert 40 < a.mean() < 220, (f, a.mean())
p.stdin.close(); assert p.wait() == 0; r = subprocess.run([ff, '-v', 'error', '-i', out, '-map', '0:v', '-f', 'null', '-'], capture_output=True, text=True); n = subprocess.run([ff, '-i', out, '-map', '0:v', '-f', 'null', '-'], capture_output=True, text=True).stderr
print(len(L), 'poses;', [l for l in n.replace('\r', '\n').splitlines() if 'frame=' in l][-1].strip()[:60], '; errors:', r.stderr.strip() or 'none', '; %.1f MB' % (os.path.getsize(out) / 1e6)); D = np.array(D); m = np.median(D[1:]); print('change per pose: middle %.1f; larger than twice that at' % m, [(os.path.basename(L[i]), round(D[i], 1)) for i in np.flatnonzero(D > 2 * m)])
