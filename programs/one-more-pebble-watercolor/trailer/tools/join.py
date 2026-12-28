"""Joins the painted pieces and the sound. python trailer/tools/join.py -> out/one-more-pebble-trailer.mp4 (+ -small.mp4)"""
import glob, os, re, subprocess, sys
import imageio_ffmpeg
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import timing as T
R = T.ROOT; M = os.path.dirname(R); FF = imageio_ffmpeg.get_ffmpeg_exe(); J = lambda *a: os.path.join(*a).replace('\\', '/'); C = J(R, 'cache'); OUT = J(M, 'out', 'one-more-pebble-trailer')
def run(*a): r = subprocess.run([FF, '-hide_banner', '-loglevel', 'warning', '-y', *a], capture_output=True, text=True); print(r.stderr[-1500:], end=''); assert r.returncode == 0
count = lambda p: int(re.findall(r'frame= *(\d+)', subprocess.run([FF, '-hide_banner', '-i', p, '-map', '0:v', '-c', 'copy', '-f', 'null', '-'], capture_output=True, text=True).stderr)[-1])
L = [J(C, 'pieces', '%02d_%s.mp4' % (q[0], q[1])) for q in T.SEG]; bad = [(p, count(p), q[3] - q[2]) for p, q in zip(L, T.SEG) if count(p) != q[3] - q[2]]; assert not bad, bad
open(C + '/list.txt', 'w').write(''.join("file '%s'\n" % p for p in L))
CM = 'Trailer for a film about why the prime numbers never run out. A watercolor look, made in a computer. Voices: AI-generated (OpenAI). Story, pictures and music made in code by Claude, with Blender.'
SUB = ['-c:s', 'mov_text', '-metadata:s:s:0', 'language=eng', '-disposition:s:0', '0', '-movflags', '+faststart']
run('-f', 'concat', '-safe', '0', '-i', C + '/list.txt', '-i', R + '/audio/mix.wav', '-i', R + '/out/film.srt', '-map', '0:v', '-map', '1:a', '-map', '2:s', '-metadata', 'title=One More Pebble: the trailer', '-metadata', 'comment=' + CM, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '224k', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '48000', *SUB, '-t', '%.3f' % T.LENGTH, OUT + '.mp4')
print(OUT + '.mp4', count(OUT + '.mp4'), 'pictures of', T.N, os.path.getsize(OUT + '.mp4'), 'bytes')
