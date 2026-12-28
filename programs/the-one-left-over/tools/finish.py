"""The paintings, 12 a second, joined into the film with its sound and captions.
python tools/finish.py [workers]                 every shot becomes a piece in cache/pieces (only if its paintings changed), then the pieces are joined
python tools/finish.py [workers] shots a,b,c     only the pieces of these shots
python tools/finish.py rough                     the rough film, small and unpainted, from cache/rough"""
import hashlib, os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cuts, imageio_ffmpeg
ROOT = cuts.ROOT; N12 = cuts.N12; Z = N12 / 12; FF = imageio_ffmpeg.get_ffmpeg_exe(); OUT = os.path.join(ROOT, 'out', 'the-one-left-over.mp4'); FR, PIECES = os.path.join(ROOT, 'cache', 'painted'), os.path.join(ROOT, 'cache', 'pieces')
# another time or place comes in as a dissolve (seconds): the last painting of the shot before is painted over with this one
MELT = dict(grow=0.9, must=0.6, itself=0.5, add=0.5, fetch=0.6, gate=0.4, knew=0.5, laugh=0.4, seventy=0.4, either=0.4, open2=1.3, next=1.1, euclid=1.2, end=1.2)
X264 = ['-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-threads', '3', '-video_track_timescale', '12288']
def pic(f, d=FR): return os.path.join(d, 'p%05d.png' % f)
def shots():
    n = [cuts.shot(f) for f in range(N12)]; e = [i for i in range(N12) if i == 0 or n[i] != n[i - 1]] + [N12]; return [(n[a], a, b) for a, b in zip(e, e[1:])]
def lay(h, w, seed):
    """When each part of the canvas is painted over, 0 to 1: broad diagonal strokes, one after the other."""
    g = np.random.default_rng(seed); n = 46; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u = (xx * 0.80 + yy * 0.60) / h; v = (xx * -0.60 + yy * 0.80) / h; band = np.floor((v + 1.2) * n / 3.2 + 0.25 * np.sin(u * 7 + seed)).astype(int); seg = np.floor(u * 3.2 + g.uniform(0, 1, 200)[band % 200]).astype(int); T = g.uniform(0, 1, (200, 16))[band % 200, seg % 16]; return (0.72 * T + 0.28 * ((u * 3.2 + g.uniform(0, 1, 200)[band % 200]) % 1.0)).astype(np.float32)
def piece(q):
    n, a, b = q; t0 = time.time(); m = n in MELT; files = [pic(f) for f in range(a, b)] + ([pic(a - 1)] if m else []); missing = [f for f in files if not os.path.exists(f)]
    if missing: return n, 'MISSING %d paintings' % len(missing)
    look = open(os.path.abspath(__file__), encoding='utf-8').read(); look = look[look.index('def lay'):look.index("if __name__ == '__main__'")]; sig = hashlib.md5(repr((look if m else 1, MELT.get(n), X264, a, b, Z, [(os.path.basename(f), os.stat(f).st_mtime_ns, os.stat(f).st_size) for f in files])).encode()).hexdigest(); out = os.path.join(PIECES, n + '.mp4')
    if os.path.exists(out) and os.path.exists(out + '.txt') and open(out + '.txt').read() == sig: return n, 'as before'
    p = subprocess.Popen([FF, '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '24', '-i', '-'] + X264 + [out], stdin=subprocess.PIPE); old = np.asarray(Image.open(pic(a - 1)).convert('RGB'), np.float32) if m else None; T = lay(1080, 1920, a) if m else None
    for f in range(a, b):
        x = np.asarray(Image.open(pic(f)).convert('RGB'))
        for j in (0, 1):
            t = f / 12 + j / 24; u = (2 * (f - a) + j + 1) / (MELT[n] * 24 + 1) if m else 1.0; y = x
            if u < 1: k = np.clip((u * 1.22 - T) / 0.22, 0, 1)[..., None]; k = k * k * (3 - 2 * k); y = old + (x - old) * k
            e = min(1.0, (t + 1 / 24) / 0.7) * float(np.clip((Z - t) / 0.7, 0, 1)); y = y * e if e < 1 else y; p.stdin.write(np.clip(np.asarray(y, np.float32) + 0.5, 0, 255).astype(np.uint8).tobytes() if y is not x else x.tobytes())
    p.stdin.close()
    if p.wait(): return n, 'FAILED'
    open(out + '.txt', 'w').write(sig); return n, '%d paintings, %.0f s' % (b - a, time.time() - t0)
def join(video, out, extra):
    mix = os.path.join(ROOT, 'audio', 'mix.wav'); lu = subprocess.run([FF, '-hide_banner', '-nostats', '-i', mix, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; up = -16.0 - float(lu[lu.rindex('I:') + 2:].split()[0]); print('sound: %+.1f dB' % up)          # one gain for the whole film
    r = subprocess.run([FF, '-hide_banner', '-loglevel', 'warning', '-y'] + video + ['-i', mix, '-i', os.path.join(ROOT, 'out', 'film.srt'), '-map', '0:v', '-map', '1:a', '-map', '2:s', '-metadata', 'title=The One Left Over', '-metadata', 'comment=Why the prime numbers never run out. An idea by Ken Kahn. An oil paint look, made in a computer. Voices: AI-generated (OpenAI). Pictures and music made in code by Claude, with Blender.'] + extra + ['-c:a', 'aac', '-b:a', '224k', '-af', 'volume=%.2fdB,alimiter=limit=0.82:level=false:attack=3:release=60' % up, '-ar', '48000', '-c:s', 'mov_text', '-metadata:s:s:0', 'language=eng', '-disposition:s:0', '0', '-movflags', '+faststart', '-t', '%.3f' % Z, out]); print(out, '%.1f MB, exit %d' % (os.path.getsize(out) / 1e6, r.returncode)); return r.returncode


if __name__ == '__main__':
    if sys.argv[1:2] == ['rough']:
        d = os.path.join(ROOT, 'cache', 'rough'); miss = [f for f in range(N12) if not os.path.exists(pic(f, d))]; print(len(miss), 'pictures missing', sorted({cuts.shot(f) for f in miss})); sys.exit(join(['-framerate', '12', '-i', os.path.join(d, 'p%05d.png')], os.path.join(ROOT, 'out', 'rough.mp4'), ['-c:v', 'libx264', '-crf', '23', '-pix_fmt', 'yuv420p', '-r', '24']))
    k = int(sys.argv[1]) if len(sys.argv) > 1 else 3; some = sys.argv[3].split(',') if len(sys.argv) > 3 else None; S = shots(); os.makedirs(PIECES, exist_ok=True); bad = 0; t0 = time.time(); assert all(n in dict(cuts.S) for n in MELT)
    with ProcessPoolExecutor(k) as ex:
        for n, m in ex.map(piece, sorted([q for q in S if not some or q[0] in some], key=lambda q: q[1] - q[2])): print('%-10s %s' % (n, m), flush=True); bad += m.startswith(('MISSING', 'FAILED'))
    print('%.0f s, %d not made' % (time.time() - t0, bad), flush=True)
    if bad or some: sys.exit(1 if bad else 0)
    open(os.path.join(PIECES, 'list.txt'), 'w').write(''.join("file '%s.mp4'\n" % n for n, _, _ in S)); sys.exit(join(['-f', 'concat', '-safe', '0', '-i', os.path.join(PIECES, 'list.txt')], OUT, ['-c:v', 'copy']))
