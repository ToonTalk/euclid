"""Puts the Making Of behind the film: pictures copied, sound joined, subtitles moved, two chapters. python making/tools/join.py
->  out/one-more-pebble-watercolor.mp4 (.mkv, -subtitles.txt), out/the-making-of.mp4 (that part alone)"""
import os, re, subprocess, sys, wave, glob
import numpy as np, imageio_ffmpeg
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import timing as T
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); M = os.path.dirname(R); FF = imageio_ffmpeg.get_ffmpeg_exe(); J = lambda *a: os.path.join(*a).replace('\\', '/'); C = J(R, 'cache'); NAME = J(M, 'out', 'one-more-pebble-watercolor'); A_, B_ = 11274, round(T.LENGTH * 24); FA, FB = A_ / 24, B_ / 24
def run(*a): r = subprocess.run([FF, '-hide_banner', '-loglevel', 'warning', '-y', *a], capture_output=True, text=True); print(r.stderr[-1500:], end=''); assert r.returncode == 0
def snd(p, s): f = wave.open(p); assert (f.getnchannels(), f.getframerate()) == (2, 48000); x = np.frombuffer(f.readframes(f.getnframes()), '<i2').reshape(-1, 2); n = round(s * 48000); print(os.path.basename(os.path.dirname(os.path.dirname(p))), 'sound', len(x) / 48000, 's for', s, 's of pictures'); return np.vstack([x, np.zeros((max(0, n - len(x)), 2), '<i2')])[:n]
a, b = snd(J(M, 'audio', 'mix.wav'), FA), snd(J(R, 'audio', 'mix.wav'), FB)
with wave.open(C + '/all.wav', 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(48000); f.writeframes(np.vstack([a, b]).astype('<i2').tobytes())
sec = lambda s: sum(float(v) * k for v, k in zip(s.replace(',', '.').split(':'), (3600, 60, 1))); st = lambda t: '%02d:%02d:%02d,%03d' % (t // 3600, t // 60 % 60, int(t) % 60, round(t % 1 * 1000) % 1000)
def cap(p, off): return [(sec(l[1].split(' --> ')[0]) + off, sec(l[1].split(' --> ')[1]) + off, '\n'.join(l[2:])) for l in (q.split('\n') for q in re.split(r'\n\s*\n', open(p, encoding='utf-8-sig').read().strip()))]
K = cap(J(M, 'out', 'film.srt'), 0) + cap(J(R, 'out', 'film.srt'), FA); open(C + '/all.srt', 'w', encoding='utf-8').write('\n'.join('%d\n%s --> %s\n%s\n' % (i + 1, st(x), st(y), s) for i, (x, y, s) in enumerate(K))); print(len(K), 'captions')
open(NAME + '-subtitles.txt', 'w', encoding='utf-8-sig', newline='\r\n').write('One More Pebble: the subtitles\nNumber, start time, words\n\n' + '\n'.join('%3d   %d:%02d   %s' % (i + 1, x // 60, int(x) % 60, s.replace('\n', ' ')) for i, (x, y, s) in enumerate(K)) + '\n')
mine = sorted(glob.glob(R + '/cache/pieces/*.mp4')); L = [J(M, 'cache', 'pieces', re.match(r"file '(.*)'", l).group(1)) for l in open(J(M, 'cache', 'pieces', 'list.txt')) if l.strip()]
count = lambda p: int(re.findall(r'frame= *(\d+)', subprocess.run([FF, '-hide_banner', '-i', p, '-map', '0:v', '-c', 'copy', '-f', 'null', '-'], capture_output=True, text=True).stderr)[-1])
assert sum(map(count, mine)) == B_, 'the pages are not all drawn'; assert sum(map(count, L)) == A_, 'pieces of the film are missing'
open(C + '/all.txt', 'w').write(''.join("file '%s'\n" % p.replace('\\', '/') for p in L + mine)); open(C + '/mine.txt', 'w').write(''.join("file '%s'\n" % p.replace('\\', '/') for p in mine))
TX = 'One More Pebble (in watercolor)'; CM = 'Why the prime numbers never run out, with a Making Of. A watercolor look, made in a computer. Voices: AI-generated (OpenAI). Story, pictures and music made in code by Claude, with Blender.'
open(C + '/chapters.txt', 'w', encoding='utf-8').write(';FFMETADATA1\ntitle=%s\ncomment=%s\n' % (TX, CM) + ''.join('[CHAPTER]\nTIMEBASE=1/1000\nSTART=%d\nEND=%d\ntitle=%s\n' % (x * 1000, y * 1000, n) for x, y, n in ((0, FA, 'One More Pebble'), (FA, FA + FB, 'The Making Of'))))
SND = ['-c:a', 'aac', '-b:a', '224k', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '48000']; SUB = ['-c:s', 'mov_text', '-metadata:s:s:0', 'language=eng', '-disposition:s:0', '0', '-movflags', '+faststart']
run('-f', 'concat', '-safe', '0', '-i', C + '/all.txt', '-i', C + '/all.wav', '-i', C + '/all.srt', '-i', C + '/chapters.txt', '-map', '0:v', '-map', '1:a', '-map', '2:s', '-map_metadata', '3', '-map_chapters', '3', '-c:v', 'copy', *SND, *SUB, '-movie_timescale', '1000', '-t', '%.3f' % (FA + FB), NAME + '.mp4')
run('-i', NAME + '.mp4', '-i', C + '/all.srt', '-map', '0:v', '-map', '0:a', '-map', '1:s', '-c:v', 'copy', '-c:a', 'copy', '-c:s', 'srt', '-metadata:s:s:0', 'language=eng', '-metadata:s:s:0', 'title=English', '-disposition:s:0', '0', '-default_mode', 'infer_no_subs', NAME + '.mkv')
run('-f', 'concat', '-safe', '0', '-i', C + '/mine.txt', '-i', R + '/audio/mix.wav', '-i', R + '/out/film.srt', '-map', '0:v', '-map', '1:a', '-map', '2:s', '-metadata', 'title=The Making Of One More Pebble', '-c:v', 'copy', *SND, *SUB, '-t', '%.3f' % FB, J(M, 'out', 'the-making-of.mp4'))
