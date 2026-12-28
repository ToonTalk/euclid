"""Posters and covers for the pages. python tools/pictures.py [look <out.jpg>]"""
from PIL import Image, ImageDraw
import glob, os, subprocess, sys, imageio_ffmpeg, numpy as np
from concurrent.futures import ThreadPoolExecutor
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); H = os.path.dirname(R) + '/'; FF = imageio_ffmpeg.get_ffmpeg_exe(); P, L, S, T = (H + d for d in ('one-more-pebble-watercolor/', 'last-lighthouse/', 'the-one-left-over/', 'euclid-trilogy/'))
FILMS = dict(pebble=P + 'out/one-more-pebble-watercolor.mp4', lighthouse=L + 'out/the-last-lighthouse.mp4', soccer=S + 'out/the-one-left-over.mp4'); TRAIL = dict(pebble=P + 'out/one-more-pebble-trailer.mp4', lighthouse=L + 'out/the-last-lighthouse-trailer.mp4', soccer=S + 'trailer/out/the-one-left-over-trailer.mp4', trailer=T + 'out/three-stories-one-proof.mp4')
COVER = [('pebble/cover-beach', FILMS['pebble'], 214), ('pebble/first/cover', H + 'one-more-pebble/out/one-more-pebble.mp4', 214), ('pebble/clay/cover', H + 'one-more-pebble-clay/out/one-more-pebble-clay.mp4', 214), ('pebble/cover', FILMS['pebble'], 5.5), ('lighthouse/cover', FILMS['lighthouse'], 11.5), ('soccer/cover', FILMS['soccer'], 9.0), ('pebble/trailer', TRAIL['pebble'], 8), ('lighthouse/trailer', TRAIL['lighthouse'], 33), ('soccer/trailer', TRAIL['soccer'], 33), ('trailer/cover', TRAIL['trailer'], 55.5)]
def grab(p, t, w): h = w * 9 // 16; return Image.fromarray(np.frombuffer(subprocess.run([FF, '-loglevel', 'error', '-ss', str(t), '-i', p, '-frames:v', '1', '-vf', 'scale=%d:%d:in_color_matrix=bt709:in_range=tv:out_range=pc' % (w, h), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout, np.uint8).reshape(h, w, 3))
if __name__ == '__main__':
    if sys.argv[1:2] == ['look']:
        J = [(p, t) for p, q in ((FILMS['lighthouse'], (6, 9, 11.5, 14.5)), (FILMS['soccer'], (7.5, 9, 10.5, 216)), (FILMS['pebble'], (4, 5.5, 130, 214)), (TRAIL['pebble'], (8, 20, 33, 45)), (TRAIL['lighthouse'], (8, 20, 33, 45)), (TRAIL['soccer'], (8, 20, 33, 45)), (TRAIL['trailer'], (54, 55.5, 57, 58.5))) for t in q]; im = Image.new('RGB', (384 * 4, 216 * (len(J) // 4))); d = ImageDraw.Draw(im)
        for k, (a, x) in enumerate(zip(J, ThreadPoolExecutor(3).map(lambda a: grab(*a, 384), J))): im.paste(x, (k % 4 * 384, k // 4 * 216)); d.text((k % 4 * 384 + 4, k // 4 * 216 + 2), str(a[1]), fill=(255, 60, 60))
        im.save(sys.argv[2], quality=88); sys.exit()
    for n, d in (('pebble', P), ('lighthouse', L), ('soccer', S)): a = Image.open(glob.glob(d + 'poster/out/*small.jpg')[0]).convert('RGB'); a.thumbnail((1100, 1600), Image.LANCZOS); a.save(R + '/%s/poster.jpg' % n, quality=84, optimize=True, progressive=True); print(n, a.size)
    for o, p, t in COVER: grab(p, t, 1280).save(R + '/%s.jpg' % o, quality=86, optimize=True, progressive=True)
