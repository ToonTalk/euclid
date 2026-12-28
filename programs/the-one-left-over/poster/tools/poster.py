"""Paints the poster in oil: the picture from scene.py with the title added as things of their own, so that strokes run along the letters.
python poster/tools/poster.py <folder with p.png and p_info.png> <out.png|jpg> [size of the brushes 0.6]"""
import os, sys; M = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(M, 'tools'))
import numpy as np, oil
from PIL import Image, ImageDraw, ImageFilter, ImageFont
oil.FINE = float(sys.argv[3]) if len(sys.argv) > 3 else 0.60; F = np.float32
pic = np.asarray(Image.open(os.path.join(sys.argv[1], 'p.png')).convert('RGB')).astype(F) / 255; info = np.asarray(Image.open(os.path.join(sys.argv[1], 'p_info.png')).convert('RGB')).copy(); H, W = pic.shape[:2]
assert not np.isin(info[..., 2], (250, 251, 252)).any(); CREAM, INK, BLUE = np.array((1.0, 0.93, 0.74), F), np.array((0.035, 0.085, 0.24), F), np.array((0.06, 0.17, 0.42), F)
def letters(s, cx, base, size, font='segoeprb.ttf', edge=0.0):
    f = ImageFont.truetype('C:/Windows/Fonts/' + font, round(size * W)); I = Image.new('L', (W, H), 0); ImageDraw.Draw(I).text((cx * W, base * H), s, fill=255, font=f, anchor='ms', stroke_width=round(edge * size * W), stroke_fill=255); assert f.getlength(s) < 0.95 * W, (s, f.getlength(s) / W); return np.asarray(I, F) / 255
y = np.linspace(0, 1, H, dtype=F)[:, None, None]
for s, cx, base, size in (('The One', 0.5, 0.138, 0.186), ('Left Over', 0.5, 0.262, 0.186)):
    e = letters(s, cx, base, size, edge=0.050)[..., None]; a = letters(s, cx, base, size)[..., None]; warm = CREAM * (1.03 - 0.16 * np.clip((y - base + 0.10) / 0.12, 0, 1)); pic = pic * (1 - e) + INK * e; pic = pic * (1 - a) + warm * a
    m, n = e[..., 0] > 0.5, a[..., 0] > 0.5; info[m, 2] = 251; info[n, 2] = 250; info[m, 1] = 116; info[m, 0] |= 224
e = H % 2; even = lambda a: np.concatenate([a, a[-1:]]) if e else a          # the painter works with halved pictures, so it needs an even number of rows
L = oil.Look((np.clip(even(pic), 0, 1) * 255).astype(np.uint8), even(info)); p = oil.Painter(W, H + e); x = p.strokes(oil.plan(L, 5, 0), L.wash)[:H].astype(F) / 255
# the small words, with a fine brush at the end; the ground under them a little darker
x = x * (1 - 0.40 * np.clip((y - 0.925) / 0.045, 0, 1))
for s, base, size, col, font in (('What do you do with the one left over?', 0.9525, 0.0420, CREAM, 'segoeprb.ttf'), ('A soccer story with Euclid’s proof at its heart', 0.9705, 0.0205, (1, 0.96, 0.88), 'segoeprb.ttf'), ('An idea by Ken Kahn  ·  Painted, composed and written in code by Claude, an AI  ·  Voices by OpenAI  ·  The proof is Euclid’s', 0.9860, 0.0130, (1, 0.96, 0.88), 'segoeprb.ttf')):
    a = letters(s, 0.5, base, size, font); sh = np.clip(np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.16 * size * W)), F) / 255 * 1.6, 0, 1)[..., None]; x = x * (1 - 0.55 * sh); l = x.mean(-1, keepdims=True) - 0.35; x = x + (np.array(col, F) * (1 + 0.10 * l) - x) * a[..., None] * 0.98
q = Image.fromarray((np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)); q.save(sys.argv[2], dpi=(300, 300), **(dict(quality=94) if sys.argv[2].endswith('jpg') else {})); print('DONE', sys.argv[2], q.size)
