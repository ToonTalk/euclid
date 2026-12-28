"""The sound of the Making Of: the voices, the film's own little band, and the noises of a sketchbook (pencil, wet brush, paper, tape, pebbles), each where pages.py draws it.
python making/tools/sound.py  ->  making/audio/mix.wav, making/out/film.srt"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); MAIN = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE); import timing as T; sys.path.insert(1, os.path.join(MAIN, 'tools'))
from band import *
src = open(os.path.join(MAIN, 'tools', 'sound.py'), encoding='utf-8').read(); a, b = src.index('# ---------------------------------------------------------------- the lake'), src.index('# ---------------------------------------------------------------- the voices'); exec(compile(src[:a].replace('import plan as PL', ''), 'sound.py: instruments', 'exec'))          # the band of the film
C_ = lambda *q: [m(x) for x in q]

# ---------------------------------------------------------------- what the pages do, and when: the drawing commands write it down instead of drawing
import pages as P
EV = set(); P.painted = lambda pg, n, x, y, t, t0, out=None, *a, **k: EV.add(('brush', round(t0, 3), 0.9, x / 960 - 0.7)); P.hand = lambda pg, s, x, y, size, t, t0, t1=None, *a, **k: EV.add(('pencil', round(t0, 3), round((t1 or t0 + 0.035 * len(s) + 0.15) - t0, 3), x / 960 - 0.8)); P.stroke = lambda pg, pts, wd, t, t0, t1, *a, **k: EV.add(('line', round(t0, 3), round(t1 - t0, 3), float(np.asarray(pts)[0][0]) / 960 - 1)); P.stuck = lambda pg, key, pic, cx, cy, wd, t, t0, *a, **k: EV.add(('paper', round(t0, 3), 0, cx / 960 - 1)); P.pebble = lambda pg, x, y, r, i, u=1.0, white=False, lit=0: None; P.brushed = lambda *a, **k: None; E0 = np.full((1080, 1920, 3), 0.9, np.float32); P.view = lambda *a: E0; P.front = lambda *a: E0[..., :1]
for n, a0 in T.S:
    if n not in ('stars', 'wall', 'list'):
        for t in np.arange(a0 + 0.05, T.ENDS[n], 0.5): P.PAGES[n](t)
EV.add(('pencil', w('e1', 'add') - 0.1, 1.4, -0.4)); [EV.add(('line', AT['list'] + 0.75 + P.TICK * i, 0.14, -0.7)) for i in range(13)]; EV.add(('line', w('e1', 'add') + 1.6, 0.14, -0.7)); EV.add(('paper', w('w5', 'paintings') - 1.35, 0, 0)); S0 = AT['wash']
for x in ('few', 'color', 'bumps'): EV.add(('brush', w('w3', x) - 0.2, 1.4, 0))
EV.add(('brush', w('w3', 'far') + 0.7, 1.4, 0)); EV.add(('pencil', w('w3', 'last') + 0.5, 1.3, 0)); EV.add(('brush', w('w4', 'every') - 0.45, 2.1, 0))
def pencil(d, seed):          # graphite on rough paper, stroke after stroke
    n = int(d * SR); t = np.arange(n) / SR; g = np.random.default_rng(seed); k = np.cumsum(g.uniform(0.07, 0.17, int(d / 0.07) + 2)); u = np.interp(t, np.r_[0, k], np.arange(len(k) + 1)) % 1; return filt(g.normal(size=n), 1500, 6500) * np.sin(np.pi * u) ** 0.8 * (0.6 + 0.4 * np.sin(2 * np.pi * 5 * t)) * env(n, 0.01, 0.03) * 0.5
def brush(d, seed): n = int(d * SR); t = np.arange(n) / SR; return filt(np.random.default_rng(seed).normal(size=n), 350, 2600) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.3 * 0.5
r_ = np.random.default_rng(6)
for i, (k, t, d, p) in enumerate(sorted(EV)):
    if not 0 <= t < T.LENGTH: continue
    s_ = t * 7919 % 997; s_ = int(s_)
    if k == 'pencil': hit(pencil(max(0.15, d), s_), t, 0.026, 0.6 * p, 0.12)
    if k == 'line': hit(pencil(max(0.10, d), s_), t, 0.040, 0.6 * p, 0.12)
    if k == 'brush': hit(brush(d, s_), t, 0.030, 0.6 * p, 0.2)
    if k == 'paper' and t > 1: hit(pat_(s_), t + 0.14, 0.11, 0.6 * p, 0.2); hit(filt(np.random.default_rng(s_).normal(size=int(0.12 * SR)), 1200, 7000) * env(int(0.12 * SR), 0.02, 0.09), t + 0.05, 0.016, 0.6 * p, 0.1)
for n, t in T.S[1:]: hit(swish(0.55, 900, 3600, int(t), 0.9), t - 0.03, 0.045, 0.3, 0.15); hit(pat_(int(t)), t + 0.40, 0.05, -0.4, 0.2)          # a page turns
a, z = w('k2', 'typed') - 0.2, w('k2', 'humans', True); L_ = sum(map(len, P.FIRST)); x = ''.join(P.FIRST)          # typing: a soft key for every other letter
for i in range(0, L_, 2):
    if x[i] != ' ' and r_.uniform() < 0.85: n = int(0.03 * SR); hit(filt(r_.normal(size=n), 700, 4200) * np.exp(-np.arange(n) / SR * 170), a + (z - a) * i / L_ + r_.normal(0, 0.012), 0.050 * r_.uniform(0.6, 1.1), r_.uniform(-0.5, -0.2), 0.1)
A = [w('s3', 'question'), w('s3', 'three'), w('s3', 'pebble') - 0.2, w('s3', 'try'), T.nth('s3', 'pile', 1)]; kk = [0, 0.02, 0.095, 0.275, 0.45, 0.62, 0.86, 1.0]; q = [L['s3'] + 0.9, L['s3'] + 1.4, *A, A[4] + 1.6]          # the path of pebbles
for i in range(150): hit(click(i), float(np.interp(i / 149, kk, q)), 0.016 * r_.uniform(0.6, 1.2), r_.uniform(-0.6, 0.6), 0.5)
lake = waves(); o = L['e2'] + 1.75; bed_(0.8, 11.5, lake, 0.012); bed_(L['e2'] - 0.6, T.LENGTH, lake, 0.022); chirp(5, 2.6, 0.016, 0.4); chirp(8, L['e2'] - 0.35, 0.016, -0.4)

# ---------------------------------------------------------------- the music: the film's own tunes, smaller
gliss(0.75, C_('C5', 'D5', 'E5', 'G5', 'A5', 'C6', 'D6', 'E6', 'G6', 'A6', 'C7'), 0.95, 0.034, kal); b = groove(1.9, AT['words'], CS, 0.052, 'a', 1, 0.060, 0.024, 0.024, 0.050, 0.5); air(1.9, b, A1 + A2, 0.048, 0, 'k', 0, 1.0)
b = groove(AT['words'], AT['proof'], ('Am7', 'F9', 'C', 'Gs'), 0.046, 'b', 0, 0, 0.018, 0.034, 0.044, 0.55)
b = groove(AT['proof'], w('s1', 'needs') - 0.1, ('Am7', 'Em7', 'F9', 'Gs'), 0.046, 'a', 0, 0, 0.018, 0.034, 0.050, 0.5); t = w('s1', 'needs') - 0.1; b = groove(t, AT['bone'], ('F9', 'Gs', 'C'), 0.054, 'a', 2, 0.080, 0.028, 0.026, 0.054, 0.47); hit(ting(91, 2.6), w('s1', 'little') - 0.1, 0.075, 0.2, 1.0)
t = AT['bone'] + 0.2; play(pad(C_('A2', 'E3', 'A3', 'C4', 'E4'), 5.6, 1.2, 1.8, 1000, 201), t, 0.050, 0, 1.0); air(t + 0.2, 0.62, [(1, 'E5'), (1, 'D5'), (2, 'C5'), (1, 'D5'), (3, 'A4')], 0.030, 0, 'fl', 0.2, 1.3); t = w('s2', 'So') - 0.2; play(pad(C_('F2', 'C3', 'A3', 'C4', 'G4'), 2.6, 0.6, 1.0, 1500, 202), t, 0.048, 0, 1.0); t = w('s2', 'Zuri') - 0.1; play(pad(C_('C3', 'G3', 'C4', 'E4', 'G4'), 2.6, 0.4, 1.4, 2000, 203), t, 0.056, 0, 1.0); [play(kal(m(q_), 2.2), t + 0.1 * i, 0.044, 0.25 * i - 0.3, 0.9) for i, q_ in enumerate(('G5', 'C6', 'E6'))]
b = groove(AT['path'], AT['notes'], CS, 0.054, 'a', 1, 0.066, 0.026, 0.026, 0.050, 0.5); air(AT['path'], b, THEME, 0.030, 0, 'k', 0.1, 1.0, AT['notes'] - 0.5)
z = L['p2'] - 0.4; b = groove(AT['notes'], z, ('C', 'F9', 'Am7', 'Gs'), 0.050, 'b', 1, 0.060, 0.024, 0.026, 0.048, 0.52); air(w('p1', 'whole') - 0.1, b, A3, 0.030, 0, 'k', 0.1, 1.0, z)
y = w('p2', 'true') - 0.3; b = groove(z, y, ('Am7', 'Em7'), 0.042, 'c', 0, 0, 0.016, 0.034, 0.044, 0.55); b = groove(y, L['p3'] - 0.4, ('F9', 'C'), 0.054, 'a', 2, 0.076, 0.028, 0.026, 0.054, 0.5); [play(kal(m(q_), 1.8), t + 0.3, 0.048, 0.2, 0.8) for t, q_ in ((w('p2', 'true') + 0.1, 'E6'), (w('p2', 'I') - 0.05, 'G6'), (w('p2', 'fixed') + 0.1, 'C7'))]
z = w('p3', 'So') - 0.3; b = groove(L['p3'] - 0.4, z, ('Am7', 'Em7'), 0.042, 'b', 0, 0, 0.014, 0.034, 0.044, 0.55); b = groove(z, L['p4'] - 0.4, ('F9', 'Gs', 'C'), 0.050, 'a', 1, 0.066, 0.026, 0.028, 0.052, 0.5); a, z_ = w('p3', 'drawing') + 0.2, w('p3', 'cut') - 0.1; [play(kal(m(('A5', 'C6', 'D6', 'E6', 'G6')[i % 5]), 0.8), a + (z_ - a) * i / 20, 0.012, 0.6 * i / 10 - 0.6, 0.6) for i in range(20)]
b = groove(L['p4'] - 0.4, AT['theater'], ('C', 'Gs'), 0.054, 'a', 2, 0.080, 0.028, 0.026, 0.054, 0.48)
# how it is painted
z = AT['records']; b = groove(AT['theater'], z, ('F9', 'Gs', 'Am7', 'C'), 0.052, 'd', 3, 0.090, 0.032, 0.036, 0.056, 0.48, 1800); b = groove(z, AT['wash'], ('Am7', 'F9'), 0.046, 'b', 0, 0, 0.016, 0.034, 0.046, 0.52); [play(kal(m(q_), 1.8), w('w2', x_) - 0.05, 0.050, p_, 0.9) for x_, q_, p_ in (('colors', 'C6', -0.4), ('light', 'E6', 0), ('map', 'A6', 0.4))]
t = [AT['wash'], w('w3', 'few') - 0.2, w('w3', 'far') + 0.3, w('w3', 'color') - 0.1, w('w3', 'bumps') - 0.1, w('w3', 'last') + 0.3, w('w4', 'white') - 0.5, AT['stars']]
for i, (a, z, c) in enumerate(zip(t, t[1:], ('Gs', 'C', 'Em7', 'F9', 'Am7', 'Gs', 'C'))): play(pad(CH[c][:5], z - a + 1.3, 0.5, 1.1, 1100 + 170 * i, 210 + i), a - 0.1, 0.036 + 0.003 * i, 0, 1.0); [play(harp(CH[c][1 + (0, 2, 1, 3, 4, 3, 2, 1)[j % 8]] + 12, 1.8), a + 0.26 * j, 0.030, 0.3 * (-1) ** j, 0.7) for j in range(int((z - a) / 0.26))]
t = AT['stars']; play(pad(C_('F2', 'C3', 'G3', 'A3', 'E4'), AT['wall'] - t + 0.8, 0.8, 1.2, 1500, 220), t, 0.050, 0, 1.2); [play(bell(m(q_), 2.2), t + 0.7 + 0.55 * i, 0.016, 0.6 * (-1) ** i, 1.4) for i, q_ in enumerate(('E6', 'A6', 'G6', 'C7', 'B6', 'E7', 'D7', 'G7'))]
a, z = AT['wall'], AT['music']; y = w('w5', '12') - 0.5; b = groove(a, y, ('C', 'F9'), 0.052, 'a', 1, 0.076, 0.028, 0.026, 0.050, 0.5); b = groove(y, z, ('F9', 'Gs'), 0.060, 'a', 3, 0.105, 0.036, 0.044, 0.060, 0.47, 2000); gliss(y, C_('A4', 'C5', 'D5', 'E5', 'G5', 'A5', 'C6', 'D6', 'E6', 'G6', 'A6', 'C7', 'D7', 'E7'), w('w5', 'paintings') - 0.6 - y, 0.030, kal)
N_ = T.tune(); [play(bone_flute(m(q_), d * 0.98 + 0.05, int(t * 7)), t, 0.105, 0.05, 0.9) for t, d, q_ in N_]; [hit(click(i), t, 0.030, 0, 0.4) for i, (t, d, q_) in enumerate(N_)]; [play(pad(CH[c][:5], 4 * T.BEAT + 0.8, 0.3, 0.8, 1300, 230 + i), T.TUNE0 + 4 * T.BEAT * i, 0.032, 0, 0.8) for i, c in enumerate(('C', 'Am7', 'F9'))]
a = AT['list']; [play(kal(m(q_), 1.4), a + 0.78 + P.TICK * i, 0.034, 0.05 * i - 0.3, 0.8) for i, q_ in enumerate(('C5', 'E5', 'G5', 'A5', 'G5', 'C6', 'A5', 'D6', 'C6', 'E6', 'D6', 'G6', 'A6'))]; z = L['e2'] - 0.5; b = groove(a + 0.3, z, ('F9', 'Gs'), 0.048, 'a', 1, 0.066, 0.026, 0.028, 0.050, 0.5)
t = L['e2'] + 0.1; hit(ting(91, 3.0), t + 0.35, 0.115, 0.05, 1.4); play(pad(C_('C2', 'C3', 'G3', 'C4', 'E4', 'G4'), T.LENGTH - t - 0.3, 0.5, 1.6, 2100, 240), t + 0.5, 0.066, 0, 1.2); air(t + 1.1, 0.33, A2 + A5, 0.058, 0, 'k', 0, 1.1, T.LENGTH - 0.6); hit(ting(91, 1.6), o + 1.0, 0.050, 0, 1.2)

# ---------------------------------------------------------------- voices and mixing, exactly as in the film
exec(compile(src[b0:] if (b0 := src.index('# ---------------------------------------------------------------- the voices')) else '', 'sound.py: mixing', 'exec'))
