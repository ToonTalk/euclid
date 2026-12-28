"""Collects what the Making Of shows: moments from the finished paintings, pictures from the earlier versions, the three records of one picture. python making/tools/assets.py  ->  making/cache/clips"""
import os, sys, json, subprocess
from concurrent.futures import ThreadPoolExecutor
import numpy as np, imageio_ffmpeg
from PIL import Image
MAIN = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(MAIN, 'tools'))
import timing as T
FF = imageio_ffmpeg.get_ffmpeg_exe(); OUT = os.path.join(MAIN, 'making', 'cache', 'clips'); os.makedirs(OUT, exist_ok=True); L, AT, E = T.L, T.AT, T.ENDS
FILM = os.path.join(MAIN, 'out', 'one-more-pebble-watercolor-story.mp4'); OLD = os.path.join(MAIN, '..', 'one-more-pebble', 'cache', 'one-more-pebble_v2.mp4'); NEW = os.path.join(MAIN, '..', 'one-more-pebble', 'out', 'one-more-pebble.mp4')
def grab(f, t, n, w, crop=None):
    """n pictures from time t, two film pictures apart, w wide; crop: x, y, w, h in the 1920 x 1080 picture."""
    vf = "select='not(mod(n,2))'," + ('crop=%d:%d:%d:%d,' % (crop[2], crop[3], crop[0], crop[1]) if crop else ''); a = (crop[3] / crop[2]) if crop else 9 / 16; h = int(round(w * a / 2)) * 2
    r = subprocess.run([FF, '-loglevel', 'error', '-threads', '2', '-ss', '%.4f' % (round(t * 24) / 24 + 0.004), '-i', f, '-an', '-vf', vf + 'scale=%d:%d:flags=lanczos' % (w, h), '-fps_mode', 'passthrough', '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True); assert r.stdout, r.stderr.decode()[-400:]
    return np.frombuffer(r.stdout, np.uint8).reshape(-1, h, w, 3)
J = dict(girl=(FILM, AT['girl'] + 1.4, 80, 1060), rect=(FILM, 41.4, 46, 760), hunter=(FILM, AT['fishers'] + 1.6, 66, 760), spoiled=(FILM, L['f4'] - 1.75, 58, 1120), museum=(FILM, AT['museum'] + 8.0, 84, 1060), zuri=(FILM, AT['nolast'], 38, 1060),
         q1=(FILM, AT['fire'] + 1.2, 60, 560), q2=(FILM, AT['tens'] + 4.0, 80, 560), q3=(FILM, AT['thirtyone'] + 0.6, 40, 560), q4=(FILM, AT['fifteen'] + 11.0, 40, 560), q5=(FILM, AT['over'] + 9.0, 48, 560), count=(FILM, AT['count'] + 0.3, 174, 1080),
         old_hold=(OLD, 15.9, 1, 760, (560, 60, 800, 800)), new_hold=(NEW, 15.9, 1, 760, (560, 60, 800, 800)), old_night=(OLD, 359.0, 1, 900), old_day=(OLD, 364.6, 1, 900), new_dawn=(NEW, 368.0, 1, 900), old_bone=(OLD, 412.6, 1, 900, (160, 380, 1440, 400)), new_bone=(NEW, AT['museum'] + 12.6, 1, 900, (300, 350, 1320, 367)), cgi=(NEW, 16.0, 1, 900), water=(FILM, 16.0, 1, 900), one=(FILM, L['b3'] - 0.45, 90, 1920))
if __name__ == '__main__':
    some = sys.argv[1:] or list(J)
    with ThreadPoolExecutor(4) as ex:
        for n, x in zip(some, ex.map(lambda n: grab(*J[n]), some)): np.save(os.path.join(OUT, n + '.npy'), x); print(n, x.shape, end=' | ')
    json.dump(dict(b3=L['b3'], poses=T.poses(1)), open(os.path.join(OUT, 'times.json'), 'w')); print()
