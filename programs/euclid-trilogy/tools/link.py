"""The last page of all four trailers: where the whole films can be seen. python tools/link.py look | make
Keeps each trailer as it was in cache/base, and writes it again with six more seconds at its end."""
import os, re, shutil, subprocess, sys, wave
import numpy as np, imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cut as C, picture as PC
FF = imageio_ffmpeg.get_ffmpeg_exe(); HOME = C.HOME; R = C.ROOT; B = os.path.join(R, 'cache', 'base'); os.makedirs(B, exist_ok=True); W, H, F32 = 1920, 1080, np.float32; N = 144; WIN = 'C:/Windows/Fonts/'; SITE = 'toontalk.github.io/euclid'
C.MOVIE.update(P=os.path.join(C.DIR['P'], 'out', 'one-more-pebble-watercolor-story.mp4'), L=os.path.join(C.DIR['L'], 'out', 'the-last-lighthouse-story.mp4')); SEG, SHD = 'segoeprb.ttf', 'bahnschrift.ttf'
BT = ['-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']; X = lambda p, crf, bt=True: (BT if bt else ['-vf', 'format=yuv420p']) + ['-c:v', 'libx264', '-preset', p, '-crf', str(crf), '-threads', '4', '-video_track_timescale', '12288']
# file, film, its second, how slowly it runs, words (what, middle, baseline, size, font, color, when), how its pictures are written, notes of the last chord
T = dict(pebble=(os.path.join(C.DIR['P'], 'out', 'one-more-pebble-trailer.mp4'), 'P', 458.9, 2, [('See the whole film', 0.5, 0.235, 58, SEG, (0.98, 0.94, 0.84), 0.5), (SITE + '/pebble', 0.5, 0.365, 82, SEG, (1.0, 0.84, 0.56), 0.9)], X('slow', 19), (50, 57, 62, 66, 69, 74), 'The whole film: https://%s/pebble/' % SITE),
         lighthouse=(os.path.join(C.DIR['L'], 'out', 'the-last-lighthouse-trailer.mp4'), 'L', 424.4, 2, [('See the whole film', 0.5, 0.185, 56, SHD, (0.86, 0.90, 0.98), 0.5), (SITE + '/lighthouse', 0.5, 0.300, 84, SHD, (1.0, 0.88, 0.56), 0.9)], X('slow', 19, False), (48, 55, 60, 64, 67, 72), 'The whole film: https://%s/lighthouse/' % SITE),
         soccer=(os.path.join(C.DIR['S'], 'trailer', 'out', 'the-one-left-over-trailer.mp4'), 'S', 0.5, 1, [('See the whole film', 0.5, 0.185, 60, SEG, (0.98, 0.95, 0.86), 0.5), (SITE + '/soccer', 0.5, 0.315, 84, SEG, (1.0, 0.90, 0.60), 0.9)], X('medium', 20), (50, 57, 62, 66, 69, 78), 'The whole film: https://%s/soccer/' % SITE),
         all=(os.path.join(R, 'out', 'three-stories-one-proof.mp4'), None, 0, 1, [], X('medium', 18), (50, 57, 62, 66, 69, 74), 'All three films: https://%s/' % SITE))
def lines(L):
    out = []
    for s, x, y, z, f, c, t in L: ft = ImageFont.truetype(WIN + f, z); assert ft.getlength(s) < W - 160, s; I = Image.new('L', (W, H), 0); ImageDraw.Draw(I).text((W * x, H * y), s, fill=255, font=ft, anchor='ms'); a = np.asarray(I, F32)[..., None] / 255; b = np.asarray(I.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(5)), F32)[..., None] / 255; d = np.asarray(I.filter(ImageFilter.GaussianBlur(26)), F32)[..., None] / 255; out.append((a, np.clip(0.75 * b + 1.3 * d, 0, 1), np.array(c, F32), t))
    return out
def pages(n):
    q = T[n]; sm = lambda t, a, d: (lambda u: u * u * (3 - 2 * u))(float(np.clip((t - a) / d, 0, 1))); dark = np.array((0.03, 0.05, 0.13), F32)
    if q[1]:
        w = lines(q[4]); src = PC.movie(q[1], round(q[2] * 24), N // q[3] + 1); x = nx = None
        for j in range(N):
            if j % q[3] == 0: x = np.asarray(next(src), F32) / 255 if nx is None else nx; nx = np.asarray(next(src), F32) / 255 if q[1] == 'L' else None
            y = x if j % q[3] == 0 or nx is None else (x + nx) / 2          # the lighthouse turns slowly: half steps in between
            for a, b, c, t0 in w: e = sm(j / 24, t0, 0.5); y = y * (1 - 0.72 * e * b) + dark * 0.72 * e * b; y = y + (c - y) * a * e
            yield y
    else:
        G = PC.ground(); w = lines([('See all three films', 0.5, 0.150, 74, SEG, PC.CREAM, 0.4)]); P = [('P', 452.75, 1.0), ('L', 386.40, 1.0), ('S', 2.0, 1.0)]; pw, ph = 400, 225; src = [PC.movie(k, round(t * 24), N) for k, t, _ in P]; m = Image.new('L', (pw * 2, ph * 2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, pw * 2 - 1, ph * 2 - 1), 30, fill=255); m = np.asarray(m.resize((pw, ph), Image.LANCZOS), F32)[..., None] / 255; Y = [222, 487, 752]; tx = []
        for i, ((s, f, z, c), a) in enumerate(zip(PC.NAMES, ('/pebble', '/lighthouse', '/soccer'))):
            I = [Image.new('L', (W, H), 0) for _ in (0, 1)]; ImageDraw.Draw(I[0]).text((620, Y[i] + 92), s, fill=255, font=ImageFont.truetype(WIN + f, z + 8), anchor='ls'); ImageDraw.Draw(I[1]).text((620, Y[i] + 168), SITE + a, fill=255, font=ImageFont.truetype(WIN + SEG, 50), anchor='ls'); tx.append([(np.asarray(I[0], F32)[..., None] / 255, np.array(c, F32)), (np.asarray(I[1], F32)[..., None] / 255, np.array((0.93, 0.94, 0.98), F32))])
        for j in range(N):
            y = G.copy(); t = j / 24
            for i, s in enumerate(src):
                x = next(s); e = sm(t, 0.35 + 0.35 * i, 0.5); o = 42 if i == 0 else 0
                if e > 0: q_ = np.asarray(Image.fromarray(x[o:H - o, o:W - o]).resize((pw, ph), Image.LANCZOS), F32) / 255; a = m * e; y[Y[i]:Y[i] + ph, 160:160 + pw] = y[Y[i]:Y[i] + ph, 160:160 + pw] * (1 - a) + q_ * a; y = y + (tx[i][0][1] - y) * tx[i][0][0] * e; y = y + (tx[i][1][1] - y) * tx[i][1][0] * e
            for a, b, c, t0 in w: y = y + (c - y) * a * sm(t, t0, 0.5)
            yield y
def finished(n):
    for j, y in enumerate(pages(n)): e = min(1.0, (j + 1) / 10) * min(1.0, (N - 1 - j) / 14); yield (np.clip(y * e, 0, 1) * 255 + 0.5).astype(np.uint8)
def chord(notes, d):
    """A quiet last chord: soft strings and a few bells."""
    n = int(d * 48000); t = np.arange(n) / 48000; g = np.random.default_rng(3); x = np.zeros((n, 2)); env = np.clip(t / 0.7, 0, 1) * np.clip((d - 0.1 - t) / 2.2, 0, 1) ** 1.3
    for i, q in enumerate(notes):
        f = 440 * 2 ** ((q - 69) / 12)
        for s, dt in ((0, 0.9985), (1, 1.0015)): x[:, s] += env * sum(np.sin(2 * np.pi * f * dt * k * t + g.uniform(0, 6)) / k ** 2.1 for k in range(1, 7)) * 0.16
        a = 0.45 + 0.28 * i; u = np.clip(t - a, 0, None); b = (t >= a) * np.minimum(1, u / 0.004) * (np.sin(2 * np.pi * 2 * f * u) * np.exp(-2.1 * u) + 0.35 * np.sin(2 * np.pi * 4 * f * u) * np.exp(-4 * u)) * 0.17; p = 0.5 + 0.3 * (-1) ** i; x += np.stack([b * (1 - p), b * p], 1) * 1.6
    x *= np.clip((d - t) / 0.3, 0, 1)[:, None]; return x
def run(*a): r = subprocess.run([FF, '-hide_banner', '-loglevel', 'warning', '-y', *a], capture_output=True, text=True); print('\n'.join(l for l in r.stderr.splitlines() if 'Guessed' not in l)[-900:], end=''); assert r.returncode == 0
count = lambda p: int(re.findall(r'frame= *(\d+)', subprocess.run([FF, '-hide_banner', '-i', p, '-map', '0:v', '-c', 'copy', '-f', 'null', '-'], capture_output=True, text=True).stderr)[-1])
def make(n):
    f, _, _, _, _, x, notes, link = T[n]; base = os.path.join(B, n + '.mp4').replace('\\', '/')
    if not os.path.exists(base): shutil.copy2(f, base)
    page = os.path.join(B, n + '-page.mp4').replace('\\', '/'); p = subprocess.Popen([FF, '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '24', '-i', '-'] + x + [page], stdin=subprocess.PIPE); [p.stdin.write(y.tobytes()) for y in finished(n)]; p.stdin.close(); assert p.wait() == 0
    k = count(base); d = (k + N) / 24; raw = subprocess.run([FF, '-loglevel', 'error', '-i', base, '-map', '0:a', '-ar', '48000', '-ac', '2', '-f', 's16le', '-'], capture_output=True).stdout; a = np.frombuffer(raw, '<i2').reshape(-1, 2) / 32768; m = round(k / 24 * 48000); z = np.zeros((round(d * 48000), 2)); a = a[:m]; z[:len(a)] = a; c = chord(notes, N / 24); c *= 10 ** (-23 / 20) / np.sqrt((c[48000:3 * 48000] ** 2).mean()); z[m:m + len(c)] += c[:len(z) - m]; wv = os.path.join(B, n + '.wav').replace('\\', '/')
    with wave.open(wv, 'wb') as h: h.setnchannels(2); h.setsampwidth(2); h.setframerate(48000); h.writeframes((np.clip(z, -1, 1) * 32700).astype('<i2').tobytes())
    ls = os.path.join(B, n + '.txt'); open(ls, 'w').write("file '%s'\nfile '%s'\n" % (base, page)); old = subprocess.run([FF, '-hide_banner', '-i', base], capture_output=True, text=True, encoding='utf-8').stderr; cm = re.search(r'comment\s*: (.*)', old); ti = re.search(r'title\s*: (.*)', old); srt = os.path.join(B, n + '.srt'); run('-i', base, '-map', '0:s', srt)
    run('-f', 'concat', '-safe', '0', '-i', ls, '-i', wv, '-i', srt, '-map', '0:v', '-map', '1:a', '-map', '2:s', '-metadata', 'title=' + (ti.group(1) if ti else n), '-metadata', 'comment=' + link + ' ' + (cm.group(1) if cm else ''), '-c:v', 'copy', '-c:a', 'aac', '-b:a', '224k', '-c:s', 'mov_text', '-metadata:s:s:0', 'language=eng', '-disposition:s:0', '0', '-movflags', '+faststart', '-t', '%.3f' % d, f); q = count(f); assert q == k + N, (n, q, k + N); return '%s %d + %d pictures, %.2f s' % (n, k, N, d)
if __name__ == '__main__':
    from concurrent.futures import ThreadPoolExecutor
    if sys.argv[1] == 'look':
        im = Image.new('RGB', (960 * 2, 540 * 4))
        for i, n in enumerate(T):
            for j, y in enumerate(finished(n)):
                if j in (22, 100): im.paste(Image.fromarray(y).resize((960, 540), Image.LANCZOS), (960 * (j == 100), 540 * i))
        im.save(os.path.join(R, 'cache', 'link.jpg'), quality=88)
    else: [print(make(n), flush=True) for n in (sys.argv[2:] or T)]
