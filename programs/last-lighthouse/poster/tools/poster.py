"""Grades the poster's picture like the film and sets the words. python poster/tools/poster.py <picture.png> <out.png|jpg>"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
F = np.float32; m = Image.open(sys.argv[1]).convert('RGB'); W, H = m.size; x = np.asarray(m, F) / 255
g = np.asarray(m.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(H / 200)).resize((W, H), Image.BILINEAR), F) / 255; x = 1 - (1 - x) * (1 - 0.06 * g - 0.22 * np.clip(g - 0.70, 0, 1)); x = x ** 0.86          # the film's glow and color, a little lighter for paper
l = (x @ np.array([.2126, .7152, .0722], F))[..., None]; s = (x.max(-1) - x.min(-1))[..., None]; x = np.clip(l + (x - l) * (1 + 0.26 * (1 - s)), 0, 1); x = x + 0.26 * (x * x * (3 - 2 * x) - x)
y_ = np.linspace(0, 1, H, dtype=F)[:, None, None]; x = x * (1 - 0.62 * np.clip((0.215 - y_) / 0.13, 0, 1)) * (1 - 0.55 * np.clip((y_ - 0.905) / 0.05, 0, 1))          # quiet places for the words
CREAM, SOFT, GOLD = (1, 0.90, 0.68), (0.84, 0.87, 0.92), (1.0, 0.78, 0.38)
def track(d, s, f, sp): return sum(d.textlength(c, font=f) for c in s) + sp * (len(s) - 1)
WORDS = [('THE LAST', 0.0790, 0.076, 0.030, CREAM, 'bahnschrift.ttf'), ('LIGHTHOUSE', 0.1560, 0.138, 0.010, CREAM, 'bahnschrift.ttf'), ('How do you know when you’ve built the last one?', 0.9475, 0.0365, 0.0005, CREAM, 'bahnschrift.ttf'), ('A science-fiction story with Euclid’s proof at its heart', 0.9650, 0.0205, 0.0006, SOFT, 'bahnschrift.ttf'), ('An idea by Ken Kahn  ·  Written, drawn and composed in code by Claude, an AI  ·  Voices by OpenAI', 0.9800, 0.0138, 0.0004, SOFT, 'bahnschrift.ttf')]
for s, base, size, sp, col, font in WORDS:
    f = ImageFont.truetype('C:/Windows/Fonts/' + font, round(size * W)); I = Image.new('L', (W, H), 0); d = ImageDraw.Draw(I); sp *= W; w = track(d, s, f, sp); assert w < 0.95 * W, (s, w / W); X = (W - w) / 2
    for c in s: d.text((X, base * H), c, fill=255, font=f, anchor='ls'); X += d.textlength(c, font=f) + sp
    a = np.asarray(I, F)[..., None] / 255; k = size * W; sh = np.clip(np.asarray(I.filter(ImageFilter.GaussianBlur(0.16 * k)), F) / 255 * 1.3, 0, 1)[..., None]; x = x * (1 - 0.60 * sh); x = x + (np.array(col, F) - x) * a * 0.98
    if size > 0.07: gl = np.asarray(I.filter(ImageFilter.GaussianBlur(0.10 * k)), F)[..., None] / 255; x = 1 - (1 - x) * (1 - 0.16 * gl * (1 - a) * np.array(GOLD, F))
r = np.random.default_rng(1); x = x + r.standard_normal((H, W, 1), F) * F(0.006); q = Image.fromarray((np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)); q.save(sys.argv[2], dpi=(300, 300), **(dict(quality=94) if sys.argv[2].endswith('jpg') else {})); print(sys.argv[2], q.size)
