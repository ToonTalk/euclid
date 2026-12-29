"""The address of One more question on the last screen of the five films.
python tools/ask.py look <film>      a few moments of the new ending, as <film>/cache/ask/look.jpg
python tools/ask.py make <film>      the film again, five seconds longer; the one before is kept in <film>/cache/before-ask/
films: first clay water light soccer. Only the last piece of a film is encoded again; every picture before it is copied as it is."""
import glob, os, re, shutil, subprocess, sys, wave
import numpy as np, imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFilter, ImageFont
FF = imageio_ffmpeg.get_ffmpeg_exe(); HOME = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); W, H, F = 1920, 1080, np.float32; WANT, MORE = None, 120          # so many pictures longer
SITE = 'toontalk.github.io/euclid/question'; ASK = 'Questions? Ask them here'; WIN = 'C:/Windows/Fonts/'
# folder, film, sound before its loudness is set, captions, notes of the last chord
FILMS = dict(first=('one-more-pebble', 'one-more-pebble', 'audio/mix.wav', 'out/film.srt'), clay=('one-more-pebble-clay', 'one-more-pebble-clay', 'audio/mix.wav', 'out/film.srt'),
             water=('one-more-pebble-watercolor', 'one-more-pebble-watercolor', 'making/cache/all.wav', 'making/cache/all.srt'), light=('last-lighthouse', 'the-last-lighthouse', 'making/cache/all.wav', 'making/cache/all.srt'),
             soccer=('the-one-left-over', 'the-one-left-over', 'making/cache/all.wav', 'making/cache/all.srt'))
CHORD = dict.fromkeys(('first', 'clay', 'water', 'light'), (48, 55, 60, 64, 67, 72)); CHORD['soccer'] = (50, 57, 62, 66, 69, 74)          # the chord each film ends on: C, and D for soccer
K = sys.argv[2]; D, NAME, WAV, SRT = FILMS[K]; R = os.path.join(HOME, D).replace('\\', '/'); A = R + '/cache/ask'; OLD = R + '/cache/before-ask'; os.makedirs(A, exist_ok=True); BT = K in ('water', 'soccer')
sm = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(float(np.clip((x - a) / (b - a), 0, 1)))
def run(*a): r = subprocess.run([FF, '-hide_banner', '-loglevel', 'warning', '-y', *a], capture_output=True, text=True, encoding='utf-8'); print(r.stderr[-900:], end=''); assert r.returncode == 0
def info(p): return subprocess.run([FF, '-hide_banner', '-i', p], capture_output=True, text=True, encoding='utf-8').stderr
def count(p): return int(re.findall(r'frame= *(\d+)', subprocess.run([FF, '-hide_banner', '-i', p, '-map', '0:v', '-c', 'copy', '-f', 'null', '-'], capture_output=True, text=True).stderr)[-1])
def avcc(p):
    """How the decoder is set up: it must be the same in every piece of a film."""
    s = b''.join(iter(lambda f=open(p, 'rb'): f.read(1 << 20), b'')); i = s.rindex(b'avcC'); return s[i:i + int.from_bytes(s[i - 4:i], 'big') - 4]
def movie(p):
    q = subprocess.run([FF, '-loglevel', 'error', '-i', p, '-vf', 'scale=in_color_matrix=%s:in_range=tv,format=rgb24' % ('bt709' if BT else 'bt601'), '-f', 'rawvideo', '-'], capture_output=True).stdout; return np.frombuffer(q, np.uint8).reshape(-1, H, W, 3)
def pieces():
    if K in ('first', 'clay'): return [R + '/cache/pieces/' + re.match(r"file '(.*)'", l).group(1) for l in open(R + '/cache/pieces/list.txt') if l.strip()]
    return [re.match(r"file '(.*)'", l).group(1) for l in open(R + '/making/cache/all.txt') if l.strip()]
X264 = eval(re.search(r'X264 = (\[.*?\])\n', open(R + '/tools/finish.py', encoding='utf-8').read()).group(1))
def letters(s, y, size, font):
    ft = ImageFont.truetype(WIN + font, size); I = Image.new('L', (W, H), 0); ImageDraw.Draw(I).text((W / 2, y), s, fill=255, font=ft, anchor='mm'); a = np.asarray(I, F) / 255; k = min(1, size / 65)
    b = np.asarray(I.filter(ImageFilter.GaussianBlur(12 * k)), F) / 255 * 1.5 + np.asarray(I.filter(ImageFilter.GaussianBlur(3 * k)), F) / 255 * 0.5; return a[..., None], np.clip(b, 0, 1)[..., None]


# Each gives: how many pictures at the end are made new, and how many of those the film had; the pictures; where the old pieces are cut
def pebble():
    """The sky goes on rising, slower and slower, and the address stands under the other words."""
    cut = 250 if K == 'first' else 232; src = movie(pieces()[-1])[cut:]; n = len(src); a, z = 262 - cut, 391 - cut; L = z - a; out = n + MORE; d = out - a - 19          # from picture a on it slows down, until z
    w = [(*letters(ASK, 0.842 * H, 37, 'segoepr.ttf'), (0.86, 0.84, 0.80), a + 14), (*letters(SITE, 0.905 * H, 56, 'segoeprb.ttf'), (1, 0.93, 0.80), a + 24)]
    def pics():
        for i in range(out):
            if WANT and i not in WANT: yield None; continue
            j = i if K == 'first' else i // 2 * 2 + cut % 2; x = max(0.0, j - a) / d; s = j if j < a else a + L * (1 - (1 - min(1, x)) ** (d / L)); q = min(z, int(s)); u = s - q
            if K == 'clay': p = src[min(z, int(round(s)))].astype(F) / 255          # clay moves in poses
            else: p = src[q].astype(F) / 255; p = p + (src[min(z, q + 1)].astype(F) / 255 - p) * u if u > 0.001 else p
            for m, sh, c, t in w: k = sm(t, t + 17, i); p = p * (1 - 0.55 * k * sh); p = p + (np.array(c, F) - p) * m * k * 0.97
            yield p * min(1, max(0, (out - 1 - i) / 19))
    return out, n, pics, (1, cut)
def water():
    sys.path.insert(0, R + '/making/tools'); import pages as P; src = movie(pieces()[-1]); n = len(src); out = n + MORE; still = src[n - 19].astype(F) / 255; blank = src[-1].astype(F) / 255
    def pics():
        for i in range(out):
            if WANT and i not in WANT: yield None; continue
            p = (src[i].astype(F) / 255 if i < n - 19 else still).copy(); t = (i // 2 * 2) / 24
            P.hand(p, ASK, 960, 860, 44, t, 1.7, 2.6, center=True); P.hand(p, SITE, 960, 946, 58, t, 2.7, 4.2, P.RED, font='segoeprb.ttf', center=True); yield p + (blank - p) * sm(out - 17, out - 3, i)
    return out, n, pics, (1, 0)
def light():
    sys.path.insert(0, R + '/making/tools'); import pages as P; q = pieces(); src = np.concatenate([movie(q[-2]), movie(q[-1])]); n = len(src); out = n + MORE; z = n - 28; hold = src[z - 20:z]          # nothing moves any more but the grain
    def pics():
        for i in range(out):
            if WANT and i not in WANT: yield None; continue
            p = (src[i] if i < z else hold[(i - z) % 20]).astype(F) / 255; p = p.copy()
            P.text(p, ASK, 130, 828, 36, P.WHITE, sm(8, 20, i), glow=0.2); P.text(p, SITE, 130, 888, 48, P.AMBER, sm(18, 32, i), glow=0.4); yield p * (1 - sm(out - 26, out - 2, i))
    return out, n, pics, (2, 0)
def soccer():
    """The painter paints the wall again, with room for two more lines (page "ask" in making/pages.json, made by making/tools/theater.py wall ask)."""
    sys.path.insert(0, R + '/making/tools'); import pages as P; q = pieces(); src = np.concatenate([movie(p) for p in q[-4:]])[40:]; n = len(src); out = n + MORE; e = n - (P.N - round(P.AT['end'] * 24)); a = P.AT['end'] + 0.35; g = P.sweep(H, W, 43)
    M = [(a + x, a + y) for x, y in ((0, 0.95), (1.1, 2.0), (2.2, 3.2), (3.35, 4.0), (4.15, 4.6), (4.9, 5.5), (5.65, 6.75))]; old = src[e - 1].astype(F); print('the wall begins at picture', e, 'of', n)
    def pics():
        x, last = None, -1
        for i in range(out):
            if WANT and i not in WANT: yield None; continue
            if i < e: yield src[i].astype(F) / 255; continue
            f = P.N - n + i
            if f // 2 != last: last = b = f // 2; x = P.paint(P.write('ask', M, b / 12 + 0.02), 107, b).astype(F)
            u = (f / 24 + 1 / 48 - P.AT['end']) / P.MELT; p = x
            if u < 1: k = np.clip((u * 1.22 - g) / 0.22, 0, 1)[..., None]; k = k * k * (3 - 2 * k); p = old + (x - old) * k
            yield p / 255 * min(1, max(0, (out - 1 - i) / 20))
    return out, n, pics, (4, 40)
def chord(notes, d):
    """A quiet last chord: soft strings and a few bells, as at the end of the trailers."""
    n = int(d * 48000); t = np.arange(n) / 48000; g = np.random.default_rng(3); x = np.zeros((n, 2)); env = np.clip(t / 1.2, 0, 1) * np.clip((d - 0.1 - t) / 2.6, 0, 1) ** 1.3
    for i, q in enumerate(notes):
        f = 440 * 2 ** ((q - 69) / 12)
        for s, dt in ((0, 0.9985), (1, 1.0015)): x[:, s] += env * sum(np.sin(2 * np.pi * f * dt * k * t + g.uniform(0, 6)) / k ** 2.1 for k in range(1, 7)) * 0.16
        a = 1.1 + 0.28 * i; u = np.clip(t - a, 0, None); b = (t >= a) * np.minimum(1, u / 0.004) * (np.sin(2 * np.pi * 2 * f * u) * np.exp(-2.1 * u) + 0.35 * np.sin(2 * np.pi * 4 * f * u) * np.exp(-4 * u)) * 0.17; p = 0.5 + 0.3 * (-1) ** i; x += np.stack([b * (1 - p), b * p], 1) * 1.6
    return x * np.clip((d - t) / 0.3, 0, 1)[:, None]
def sound(n0, n1):
    """The film's own sound, set to its loudness as before, and the chord from where it dies away."""
    if K in ('light', 'soccer'): e = subprocess.run([FF, '-hide_banner', '-nostats', '-i', R + '/' + WAV, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; af = 'volume=%.2fdB,alimiter=limit=0.82:level=false:attack=3:release=60' % (-16 - float(e[e.rindex('I:') + 2:].split()[0]))
    else: af = 'loudnorm=I=-16:TP=-1.5:LRA=11'
    raw = subprocess.run([FF, '-loglevel', 'error', '-i', R + '/' + WAV, '-af', af, '-ar', '48000', '-ac', '2', '-f', 'f32le', '-'], capture_output=True).stdout; a = np.frombuffer(raw, '<f4').reshape(-1, 2); m = round(n0 / 24 * 48000); z = np.zeros((round(n1 / 24 * 48000), 2)); a = a[:m]; z[:len(a)] = a; s = m - 48000 * 21 // 10; c = chord(CHORD[K], (len(z) - s) / 48000); c *= 10 ** (-25 / 20) / np.sqrt((c[2 * 48000:4 * 48000] ** 2).mean()); z[s:s + len(c)] += c[:len(z) - s]; print('sound: loudest %.2f' % abs(z).max()); p = A + '/sound.wav'
    with wave.open(p, 'wb') as h: h.setnchannels(2); h.setsampwidth(2); h.setframerate(48000); h.writeframes((np.clip(z, -0.98, 0.98) * 32767).astype('<i2').tobytes())
    return p
def make():
    out, n, pics, (k, cut) = globals()[{'first': 'pebble', 'clay': 'pebble'}.get(K, K)](); full = R + '/out/%s.mp4' % NAME; base = OLD + '/%s.mp4' % NAME; os.makedirs(OLD, exist_ok=True)
    if not os.path.exists(base):
        for e in ('.mp4', '.mkv'): shutil.copy2(full[:-4] + e, base[:-4] + e)          # the film as it was
    tail = A + '/tail.mp4'; p = subprocess.Popen([FF, '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '24', '-i', '-'] + X264 + [tail], stdin=subprocess.PIPE)
    for x in pics(): p.stdin.write((np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
    p.stdin.close(); assert p.wait() == 0; P = pieces(); keep = P[:-k]
    if cut: run('-i', P[-k], '-map', '0:v', '-c', 'copy', '-frames:v', str(cut), '-video_track_timescale', '12288', A + '/cut.mp4'); keep = keep + [A + '/cut.mp4']; assert count(keep[-1]) == cut
    n0 = count(base); n1 = n0 + MORE; one = {avcc(q) for q in keep[-3:] + [tail]}; assert len(one) == 1, 'the pieces do not fit together'; assert count(tail) == out and sum(map(count, keep)) + out == n1, (sum(map(count, keep)), out, n1)
    open(A + '/list.txt', 'w').write(''.join("file '%s'\n" % q for q in keep + [tail])); wav = sound(n0, n1); run('-i', base, '-f', 'ffmetadata', A + '/meta.txt'); m = open(A + '/meta.txt', encoding='utf-8').read(); m = re.sub(r'(?m)^(encoder|major_brand|minor_version|compatible_brands)=.*\n', '', m); m = re.sub(r'(?m)^comment=', 'comment=Questions about the film: https://%s/ ' % SITE, m, count=1)
    if 'END=' in m: i = m.rindex('END='); tb = re.findall(r'TIMEBASE=1/(\d+)', m)[-1]; m = m[:i] + re.sub(r'^END=\d+', 'END=%d' % round(n1 / 24 * int(tb)), m[i:])
    open(A + '/meta.txt', 'w', encoding='utf-8').write(m); new = A + '/new.mp4'
    run('-f', 'concat', '-safe', '0', '-i', A + '/list.txt', '-i', wav, '-i', R + '/' + SRT, '-i', A + '/meta.txt', '-map', '0:v', '-map', '1:a', '-map', '2:s', '-map_metadata', '3', '-map_chapters', '3', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '224k', '-c:s', 'mov_text', '-metadata:s:s:0', 'language=eng', '-disposition:s:0', '0', '-movflags', '+faststart', '-movie_timescale', '1000', '-t', '%.3f' % (n1 / 24), new); assert count(new) == n1, count(new)
    run('-i', new, '-i', R + '/' + SRT, '-map', '0:v', '-map', '0:a', '-map', '1:s', '-c:v', 'copy', '-c:a', 'copy', '-c:s', 'srt', '-metadata:s:s:0', 'language=eng', '-metadata:s:s:0', 'title=English', '-disposition:s:0', '0', '-default_mode', 'infer_no_subs', A + '/new.mkv')
    os.replace(new, full); os.replace(A + '/new.mkv', full[:-4] + '.mkv'); print('DONE %s: %d + %d pictures, %d:%05.2f' % (K, n0, MORE, n1 / 24 // 60, n1 / 24 % 60))
if __name__ == '__main__':
    if sys.argv[1] == 'make': make()
    else:
        out, n, pics, _ = globals()[{'first': 'pebble', 'clay': 'pebble'}.get(K, K)](); q = [round(out * v) for v in (0.12, 0.35, 0.6, 0.93)]; WANT = set(q); im = Image.new('RGB', (1920, 1080))
        for i, x in enumerate(pics()):
            if i in q: j = q.index(i); im.paste(Image.fromarray((np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)).resize((960, 540), Image.LANCZOS), (j % 2 * 960, j // 2 * 540))
        im.save(A + '/look.jpg', quality=90); print(K, 'pictures', n, '->', out)
