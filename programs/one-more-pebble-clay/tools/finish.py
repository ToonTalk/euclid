"""Color, soft glow and titles for every picture, then the film with its sound and captions.
python tools/finish.py [workers]                 every shot becomes a piece in cache/pieces (only if its pictures changed), then the pieces are joined
python tools/finish.py [workers] shots a,b,c     only the pieces of these shots, while other shots are still being rendered"""
import hashlib, os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timing as T
ROOT = T.ROOT; N = round(T.LENGTH * T.FPS); Z = T.LENGTH
CREAM, SOFT = (1, 0.93, 0.80), (0.86, 0.84, 0.80); F, G = 'segoeprb.ttf', 'segoepr.ttf'
# words, where across, where down, from, to, size, font, color
TITLES = [('Zuri, Tau and Grandmother are made up.', 0.5, 0.64, Z - 6.9, 1e9, 0.034, G, SOFT),
          ('The Ishango bone is real: Royal Belgian Institute of Natural Sciences, Brussels.', 0.5, 0.70, Z - 6.9, 1e9, 0.034, G, SOFT), ('The proof is Euclid’s: Elements, Book IX, Proposition 20.', 0.5, 0.76, Z - 6.9, 1e9, 0.034, G, SOFT)]
# a new time of day comes in as a short dissolve: the last picture of the shot before, fading into this one (seconds)
MELT = dict(girl=0.6, fire=0.8, pick=0.8, lie=0.8, years=0.8, dig=0.8, real=0.6, last=0.6)
_t, _v = {}, {}


def title(w, h, i):
    """Lettering with a soft shadow, so that it reads against anything."""
    if (w, i) not in _t:
        s, x_, y, _, _, size, font, _ = TITLES[i]; f = ImageFont.truetype('C:/Windows/Fonts/' + font, max(6, int(h * size))); f_ = Image.new('L', (w, h), 0); d = ImageDraw.Draw(f_); b = d.textbbox((0, 0), s, font=f); d.text((w * x_ - (b[2] + b[0]) / 2, h * y - (b[3] + b[1]) / 2), s, fill=255, font=f); k = h / 1080 * min(1, size / 0.06)
        a = np.asarray(f_, np.float32) / 255; sh = np.asarray(f_.filter(ImageFilter.GaussianBlur(12 * k)), np.float32) / 255 * 1.5 + np.asarray(f_.filter(ImageFilter.GaussianBlur(3 * k)), np.float32) / 255 * 0.5; _t[(w, i)] = (a[..., None], np.clip(sh, 0, 1)[..., None])
    return _t[(w, i)]
def grade(a):
    """A soft glow, richer color and contrast, a touch of warmth."""
    fn, t, fn0, k0 = a; m = Image.open(fn).convert('RGB')
    if fn0: m = Image.blend(Image.open(fn0).convert('RGB'), m, k0)
    tp = os.path.join(ROOT, 'title', 't%05d.png' % T.pose_of(int(t * T.FPS + 1e-3)))          # the clay title lies over the picture, with a soft shadow
    if os.path.exists(tp):
        q = Image.open(tp).resize(m.size, Image.LANCZOS); a_ = q.getchannel('A'); s_ = m.size[1] / 1080; sh = Image.new('L', m.size, 0); sh.paste(a_, (int(-5 * s_), int(9 * s_))); sh = sh.filter(ImageFilter.GaussianBlur(9 * s_)).point(lambda v: int(v * 0.62)); m = Image.composite(Image.new('RGB', m.size, (4, 6, 14)), m, sh); m.paste(q.convert('RGB'), (0, 0), a_)
    w, h = m.size; x = np.asarray(m, np.float32) / 255; g = np.asarray(m.resize((w // 4, h // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(h / 130)).resize((w, h), Image.BILINEAR), np.float32) / 255; x = 1 - (1 - x) * (1 - 0.06 * g - 0.22 * np.clip(g - 0.70, 0, 1))
    x = x ** 0.90; l = (x @ np.array([.2126, .7152, .0722], np.float32))[..., None]; r, g_, b = x[..., 0], x[..., 1], x[..., 2]; s = (np.maximum(np.maximum(r, g_), b) - np.minimum(np.minimum(r, g_), b))[..., None]; x = np.clip(l + (x - l) * (1 + 0.22 * (1 - s)), 0, 1); x = x + 0.34 * (x * x * (3 - 2 * x) - x); x = x * np.array([1.015, 1.0, 0.985], np.float32)
    if (w, h) not in _v: yy, xx = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]; _v[(w, h)] = (1 - 0.10 * np.clip(xx * xx + yy * yy - 0.5, 0, 1.5) / 1.5)[..., None].astype(np.float32)
    x = x * _v[(w, h)]
    for i, (_, _, _, t0, t1, _, _, col) in enumerate(TITLES):
        k = float(np.clip((t - t0) / 0.7, 0, 1) * np.clip((t1 - t) / 0.7, 0, 1)); k = k * k * (3 - 2 * k)
        if k > 0: a_, sh = title(w, h, i); x = x * (1 - 0.55 * k * sh); x = x + (np.array(col, np.float32) - x) * a_ * k * 0.97
    f = min(1, t / 0.9) * float(np.clip((Z - t) / 0.8, 0, 1)); x = x * f                     # opens from black and closes to black
    rs = np.random.default_rng(int(t * 1000)); x = x + rs.standard_normal((h, w, 1), np.float32) * np.float32(0.0042); return (np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes()


FR, PIECES = os.path.join(ROOT, 'frames'), os.path.join(ROOT, 'cache', 'pieces')
X264 = ['-vf', 'format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-threads', '4', '-video_track_timescale', '12288']
def pic(i): return os.path.join(FR, 'f%05d.png' % T.pose_of(i))          # every pose is on the screen for two pictures
def shots():
    """[(name, first picture, one past the last)]"""
    n = [T.shot(f) for f in range(N)]; e = [i for i in range(N) if i == 0 or n[i] != n[i - 1]] + [N]; return [(n[a], a, b) for a, b in zip(e, e[1:])]
def piece(q):
    import imageio_ffmpeg
    n, a, b = q; jobs = []; t0 = time.time()
    for f in range(a, b): u = (f - a + 1) / (MELT[n] * T.FPS + 1) if n in MELT else 1; jobs.append((pic(f), f / T.FPS, pic(a - 1) if u < 1 else None, u * u * (3 - 2 * u) if u < 1 else 1))
    files = [j[0] for j in jobs] + ([pic(a - 1)] if n in MELT else []); missing = [f for f in files if not os.path.exists(f)]
    if missing: return n, 'MISSING %d pictures' % len(missing)
    look = open(os.path.abspath(__file__), encoding='utf-8').read().split('FR, PIECES')[0]; look = '\n'.join(l for l in look.split('\n') if not l.startswith('MELT')); sig = hashlib.md5(repr((look, MELT.get(n), X264, a, b, Z, [(os.path.basename(f), os.stat(f).st_mtime_ns, os.stat(f).st_size) for f in files + sorted({os.path.join(ROOT, 'title', 't%05d.png' % T.pose_of(f)) for f in range(a, b)}) if os.path.exists(f)])).encode()).hexdigest(); out = os.path.join(PIECES, n + '.mp4')
    if os.path.exists(out) and os.path.exists(out + '.txt') and open(out + '.txt').read() == sig: return n, 'as before'
    p = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', str(T.FPS), '-i', '-'] + X264 + [out], stdin=subprocess.PIPE)
    last = None
    for j in jobs:          # a held picture is graded once, except where a title or a fade changes it
        same = last and last[0] == (j[0], j[2], j[3]) and 1.0 < j[1] < Z - 7.8; last = last if same else ((j[0], j[2], j[3]), grade(j)); p.stdin.write(last[1])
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
    open(os.path.join(PIECES, 'list.txt'), 'w').write(''.join("file '%s.mp4'\n" % n for n, _, _ in S)); out = os.path.join(ROOT, 'out', 'one-more-pebble-clay.mp4')
    r = subprocess.run([FF, '-hide_banner', '-loglevel', 'warning', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(PIECES, 'list.txt'), '-i', os.path.join(ROOT, 'audio', 'mix.wav'), '-i', os.path.join(ROOT, 'out', 'film.srt'), '-map', '0:v', '-map', '1:a', '-map', '2:s',
        '-metadata', 'title=One More Pebble (in clay)', '-metadata', 'comment=Why the prime numbers never run out. A clay animation look, made in a computer. Voices: AI-generated (OpenAI). Pictures and music made in code by Claude, with Blender.', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '224k', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '48000', '-c:s', 'mov_text', '-metadata:s:s:0', 'language=eng', '-disposition:s:0', '0', '-movflags', '+faststart', '-t', '%.3f' % Z, out])
    print(out, '%.1f MB, %d pictures, exit %d' % (os.path.getsize(out) / 1e6, N, r.returncode))
