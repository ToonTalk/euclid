"""Color, soft glow and titles for every picture, then the film with its sound and captions.
python tools/finish.py [workers]                 every shot becomes a piece in cache/pieces (only if its pictures changed), then the pieces are joined
python tools/finish.py [workers] shots a,b,c     only the pieces of these shots, while other shots are still being rendered"""
import hashlib, os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timing as T, wash
ROOT = T.ROOT; N = round(T.LENGTH * T.FPS); Z = T.LENGTH
CREAM, SOFT = (1, 0.93, 0.80), (0.86, 0.84, 0.80); F, G = 'segoeprb.ttf', 'segoepr.ttf'
# words, where across, where down, from, to, size, font, color
TITLES = [('Zuri, Tau and Grandmother are made up.', 0.5, 0.64, Z - 6.9, 1e9, 0.034, G, SOFT),
          ('The Ishango bone is real: Royal Belgian Institute of Natural Sciences, Brussels.', 0.5, 0.70, Z - 6.9, 1e9, 0.034, G, SOFT), ('The proof is Euclid’s: Elements, Book IX, Proposition 20.', 0.5, 0.76, Z - 6.9, 1e9, 0.034, G, SOFT)]
# a new time of day comes in as a short dissolve: the last picture of the shot before, fading into this one (seconds)
MELT = dict(girl=1.0, fire=1.1, pick=1.1, lie=1.1, years=1.1, dig=1.1, real=0.9, last=1.0)
_t, _v = {}, {}


def title(w, h, i):
    """Lettering with a soft shadow, so that it reads against anything."""
    if (w, i) not in _t:
        s, x_, y, _, _, size, font, _ = TITLES[i]; f = ImageFont.truetype('C:/Windows/Fonts/' + font, max(6, int(h * size))); f_ = Image.new('L', (w, h), 0); d = ImageDraw.Draw(f_); b = d.textbbox((0, 0), s, font=f); d.text((w * x_ - (b[2] + b[0]) / 2, h * y - (b[3] + b[1]) / 2), s, fill=255, font=f); k = h / 1080 * min(1, size / 0.06)
        a = np.asarray(f_, np.float32) / 255; sh = np.asarray(f_.filter(ImageFilter.GaussianBlur(12 * k)), np.float32) / 255 * 1.5 + np.asarray(f_.filter(ImageFilter.GaussianBlur(3 * k)), np.float32) / 255 * 0.5; _t[(w, i)] = (a[..., None], np.clip(sh, 0, 1)[..., None])
    return _t[(w, i)]
NAMES = [n for n, _ in T.S]
def cover(t): return float(np.clip(min((t + 0.05) / 1.9, (Z - 0.15 - t) / 1.6), 0, 1))          # the film begins and ends as an empty sheet of paper
def ghost(t):
    """How much of Zuri there is behind the bone in the museum (as in film.py, shot real)."""
    if T.shot(int(t * T.FPS + 1e-3)) != 'real': return 1.0
    sm = lambda a, b: float(wash.ss(a, b, t)); a, b = T.w('m4', 'made') - 0.7, T.w('m4', 'but') - 0.2; u = sm(a, a + 0.9) * (1 - sm(b, b + 0.9)); return u if u > 0.003 else 1.0          # once she is gone nothing may fade: the bone's near end is out of focus too
def painted(i):
    """The painting for picture i of the film."""
    n = T.pose_of(i); t = n / T.FPS; return wash.painting(os.path.join(FR, 'f%05d.png' % n), n, NAMES.index(T.shot(i)), t=t, cover=cover(t), ghost=ghost(t))
def closing(x, t):
    """The closing words, in white body color."""
    h, w = x.shape[:2]
    for i, (_, _, _, t0, t1, _, _, col) in enumerate(TITLES):
        k = float(np.clip((t - t0) / 0.9, 0, 1) * np.clip((t1 - t) / 0.7, 0, 1) * np.clip((Z - 0.9 - t) / 0.8, 0, 1)); k = k * k * (3 - 2 * k)
        if k > 0: a_, sh = title(w, h, i); x = x * (1 - 0.40 * k * sh); x = x + (np.array(col, np.float32) - x) * a_ * k * (0.97 - 0.10 * wash.paper(w, h)[..., None] ** 2)
    return x
def grade(a):
    """For contact sheets: (file, time, ...) -> painted picture."""
    i = int(a[1] * T.FPS + 1e-3); q = wash.painting(a[0], T.pose_of(i), NAMES.index(T.shot(i)), t=T.pose_of(i) / T.FPS, cover=cover(a[1]), ghost=ghost(a[1])); return (np.clip(closing(q, a[1]), 0, 1) * 255 + 0.5).astype(np.uint8).tobytes()


FR, PIECES = os.path.join(ROOT, 'frames'), os.path.join(ROOT, 'cache', 'pieces')
X264 = ['-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-threads', '4', '-video_track_timescale', '12288']
TITLES.append(('An idea by Ken Kahn', 0.5, 0.555, Z - 6.9, 1e9, 0.042, G, CREAM))          # added 27 December 2026, down here so that only the last shot counts as changed
def pic(i): return os.path.join(FR, 'f%05d.png' % T.pose_of(i))          # every pose is on the screen for two pictures
def shots():
    """[(name, first picture, one past the last)]"""
    n = [T.shot(f) for f in range(N)]; e = [i for i in range(N) if i == 0 or n[i] != n[i - 1]] + [N]; return [(n[a], a, b) for a, b in zip(e, e[1:])]
def piece(q):
    import imageio_ffmpeg
    n, a, b = q; t0 = time.time(); files = [pic(f)[:-4] + e for f in sorted({T.pose_of(f) for f in range(a, b)}) + ([T.pose_of(a - 1)] if n in MELT else []) for e in ('.png', '_light.png', '_info.png')]; missing = [f for f in files if not os.path.exists(f)]
    if missing: return n, 'MISSING %d pictures' % len(missing)
    look = open(os.path.abspath(__file__), encoding='utf-8').read().split('FR, PIECES')[0] + open(wash.__file__, encoding='utf-8').read().split("if __name__")[0] + (repr(TITLES[3:]) if n == 'last' else ''); sig = hashlib.md5(repr((look, X264, a, b, Z, [(os.path.basename(f), os.stat(f).st_mtime_ns, os.stat(f).st_size) for f in files])).encode()).hexdigest(); out = os.path.join(PIECES, n + '.mp4')
    if os.path.exists(out) and os.path.exists(out + '.txt') and open(out + '.txt').read() == sig: return n, 'as before'
    p = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', str(T.FPS), '-i', '-'] + X264 + [out], stdin=subprocess.PIPE); old = painted(a - 1) if n in MELT else None; last = -1; data = None
    for f in range(a, b):          # every painting is on the screen for two pictures
        t = f / T.FPS; u = (f - a + 1) / (MELT[n] * T.FPS + 1) if n in MELT else 1; new = T.pose_of(f) != last
        if new: x, last = painted(f), T.pose_of(f)
        if new or u < 1 or t > Z - 7.2:
            y = x
            if u < 1: m = wash.sweep(u, wash.fields(1920, 1080, NAMES.index(n)))[..., None]; y = old + (x - old) * m; y = y * (1 - 0.35 * m * (1 - m) * np.clip(6 * np.abs(x - old).mean(-1, keepdims=True), 0, 1))          # a new time of day comes in as wet paint
            data = (np.clip(closing(y, t), 0, 1) * 255 + 0.5).astype(np.uint8).tobytes()
        p.stdin.write(data)
    p.stdin.close()
    if p.wait(): return n, 'FAILED'
    open(out + '.txt', 'w').write(sig); return n, '%d pictures, %.0f s' % (b - a, time.time() - t0)


if __name__ == '__main__':
    import imageio_ffmpeg
    FF = imageio_ffmpeg.get_ffmpeg_exe(); k = int(sys.argv[1]) if len(sys.argv) > 1 else 6; some = sys.argv[3].split(',') if len(sys.argv) > 3 else None; S = shots(); os.makedirs(PIECES, exist_ok=True); bad = 0; t0 = time.time()
    with ProcessPoolExecutor(k) as ex:
        for n, m in ex.map(piece, sorted([q for q in S if not some or q[0] in some], key=lambda q: q[1] - q[2])): print('%-10s %s' % (n, m), flush=True); bad += m.startswith(('MISSING', 'FAILED'))
    print('%.0f s, %d not made' % (time.time() - t0, bad), flush=True)
    if bad or some: sys.exit(1 if bad else 0)
    open(os.path.join(PIECES, 'list.txt'), 'w').write(''.join("file '%s.mp4'\n" % n for n, _, _ in S)); out = os.path.join(ROOT, 'out', 'one-more-pebble-watercolor.mp4')
    r = subprocess.run([FF, '-hide_banner', '-loglevel', 'warning', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(PIECES, 'list.txt'), '-i', os.path.join(ROOT, 'audio', 'mix.wav'), '-i', os.path.join(ROOT, 'out', 'film.srt'), '-map', '0:v', '-map', '1:a', '-map', '2:s',
        '-metadata', 'title=One More Pebble (in watercolor)', '-metadata', 'comment=Why the prime numbers never run out. A watercolor look, made in a computer. Voices: AI-generated (OpenAI). Pictures and music made in code by Claude, with Blender.', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '224k', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '48000', '-c:s', 'mov_text', '-metadata:s:s:0', 'language=eng', '-disposition:s:0', '0', '-movflags', '+faststart', '-t', '%.3f' % Z, out])
    print(out, '%.1f MB, %d pictures, exit %d' % (os.path.getsize(out) / 1e6, N, r.returncode))
