"""The trailer's sound: the film's band and noises, cut to trailer/tools/timing.py. python trailer/tools/sound.py -> trailer/audio/mix.wav, trailer/out/film.srt"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); MAIN = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE); import timing as T; sys.path.insert(1, os.path.join(MAIN, 'tools'))
T.nth = T.w
from band import *
src = open(os.path.join(MAIN, 'tools', 'sound.py'), encoding='utf-8').read(); a, b = src.index('# ---------------------------------------------------------------- the lake'), src.index('# ---------------------------------------------------------------- the voices'); exec(compile(src[:a].replace('import plan as PL', ''), 'sound.py: instruments', 'exec'))          # the band of the film
C_ = lambda *q: [m(x) for x in q]; s = lambda i: T.start(i); BAR = 4 * T.BEAT; L = T.L; E_ = T.E_
def brush(d, seed): n = int(d * SR); t = np.arange(n) / SR; return filt(np.random.default_rng(seed).normal(size=n), 350, 2600) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.3 * 0.5
# ---------------------------------------------------------------- places
lake, cr, fr = waves(), crickets(), crackle(); bed_(0.2, 22.6, lake, 0.028); bed_(38.25, 43.75, lake, 0.026); bed_(50.1, 53.2, lake, 0.024); bed_(52.9, 63.4, lake, 0.018); bed_(22.1, 37.3, cr, 0.016); bed_(22.1, 37.3, fr, 0.052); bed_(53.2, 63.2, cr, 0.012); [chirp(q, t, 0.020, p) for q, t, p in ((3, 1.0, -0.5), (8, 3.9, 0.5), (5, 6.0, -0.4), (12, 11.7, 0.6), (14, 39.6, 0.4))]
for t, d in ((0.25, 1.9), (s(1) - 0.1, 0.8), (s(5) - 0.1, 0.8), (s(7) - 0.1, 0.8), (s(8) - 0.1, 0.9), (s(9) - 0.1, 1.2), (36.75, 0.75), (s(23), 0.45), (s(23) + 0.45, 0.45), (s(27) - 0.1, 0.9), (T.TITLE, 1.6), (T.OUT, 1.6)): hit(brush(d, int(t * 10)), t, 0.060, 0.3 * math.sin(t), 0.25)          # a wet brush, whenever paint runs
# ---------------------------------------------------------------- pebbles
r_ = np.random.default_rng(5); n_ = 0
for t0, x, k, nm in json.load(open(os.path.join(T.ROOT, 'cache', 'hits.json'))):
    for t in T.here(t0):
        n_ += 1; hit(ting(91), t, 0.115, 0.8 * x, 0.8) if k == 'w' else hit(click(int(r_.integers(24))), t, 0.070 * r_.uniform(0.6, 1.0), float(np.clip(x, -0.8, 0.8)), 0.25)
print(n_, 'pebbles land'); [rain(s(7) + 0.1 + 0.4 * i, 0.5, 20, 0.050, 60 + i, 0.6) for i in range(7)]; rain(s(20), 0.9, 60, 0.040, 70); rain(s(21), 0.7, 60, 0.045, 71); rain(s(22) + 0.9, 0.9, 70, 0.040, 72); [hit(scrape(0.26, i), s(6) + 0.12 + 0.40 * i, 0.075, 0.1, 0.3) for i in range(3)]; steps(T.here(44.05)[0], T.here(44.6)[0], 0.05, 0.4)
drop = T.here(457.11)[0]; hit(ting(91, 3.2), drop, 0.150, 0.05, 1.3)
# ---------------------------------------------------------------- music. Opening: paint blooms, a flute, then the thumb piano
gliss(0.35, C_('C5', 'D5', 'E5', 'G5', 'A5', 'C6', 'D6', 'E6', 'G6', 'A6', 'C7'), 1.2, 0.030, kal); play(pad(C_('C3', 'G3', 'C4', 'E4', 'G4'), 5.4, 0.9, 1.4, 1500, 301), 0.3, 0.050, 0, 1.0); air(0.9, 0.52, [(1, 'E5'), (.5, 'G5'), (.5, 'A5'), (1, 'G5'), (3, 'E5')], 0.045, 0, 'fl', 0.2, 1.2)
b = groove(s(2), s(2) + 2 * BAR, ('C', 'Gs'), 0.060, 'a', 1, 0.070, 0.028, 0.030, 0.055, T.BEAT); air(s(2), b, A1 + A2[:3], 0.030, 0, 'k', 0.1, 1.0, s(2) + 2 * BAR - 0.3)
t = s(3) + 0.05; [play(pizz(m(q_), 0.4), t + 0.30 * i, 0.10, 0.2 * (-1) ** i, 0.4) for i, q_ in enumerate(('G4', 'E4', 'D4', 'C4'))]          # not funny, says her face
z = s(8) - 2 * T.BEAT; z0 = z - 5 * BAR; b = groove(z0, z0 + 2 * BAR, ('Am7', 'Em7'), 0.050, 'c', 0, 0, 0.020, 0.030, 0.050, T.BEAT); b = groove(z0 + 2 * BAR, z, ('F9', 'Gs', 'Am7'), 0.058, 'a', 2, 0.085, 0.032, 0.034, 0.056, T.BEAT); air(L['t4'] + 2.0, b, [(.5, 'A4'), (.5, 'C5'), (1, 'D5'), (2, 'E5'), (.5, 'G5'), (.5, 'E5'), (1, 'D5'), (2, 'C5')], 0.030, 0, 'fl', 0.2, 1.2, z)
play(pad(C_('A2', 'E3', 'A3', 'C4', 'E4'), 3.4, 0.4, 1.8, 1000, 302), z, 0.052, 0, 1.1); air(z + 0.2, 0.55, [(1, 'E5'), (1, 'D5'), (2, 'A4')], 0.034, 0, 'fl', 0.2, 1.4)
# night: very little
play(pad(C_('A2', 'E3', 'B3', 'C4'), 5.0, 1.0, 1.6, 800, 303), s(9) + 0.4, 0.044, 0, 1.1); play(pad(C_('F2', 'C3', 'A3', 'E4'), 7.6, 1.2, 1.8, 800, 304), s(11) - 0.1, 0.042, 0, 1.1); [play(kal(m(q_), 2.4), t, 0.034, 0.2, 1.1) for t, q_ in ((T.w('e3', 'fish') + 0.4, 'E5'), (T.w('e3', 'fire') + 0.45, 'C5'), (T.w('e3', 'grandmothers') + 0.95, 'A4'))]
t = s(12); play(pad(C_('F2', 'C3', 'A3', 'C4', 'G4'), 2.2, 0.5, 0.6, 1500, 305), t, 0.050, 0, 1.0); play(pad(C_('G2', 'D3', 'B3', 'D4', 'G4', 'A4'), 1.9, 0.5, 0.35, 2400, 306), t + 1.5, 0.064, 0, 1.0); hit(swish(0.9, 500, 5200, 9, 0.9)[::1], 36.55, 0.075, 0, 0.3)
for t, k, g in ((37.79, 'tone', 0.10), (38.02, 'tone', 0.13), (38.135, 'slap', 0.10)): play(drum(k, 1), t, g, -0.2, 0.3)          # a breath, and off
# the hunt
t = s(14); e = t + 7 * BAR; b = groove(t, t + 4 * BAR, ('Am7', 'F9', 'C', 'Gs'), 0.070, 'a', 3, 0.150, 0.050, 0.050, 0.075, T.BEAT, 2200); b = groove(t + 4 * BAR, e, ('Am7', 'F9', 'Gs'), 0.074, 'd', 3, 0.160, 0.055, 0.058, 0.080, T.BEAT, 2600); air(t, b, A3 + A2 + A1 + A4, 0.052, 0, 'fl', 0.15, 1.0); air(t + 4 * BAR, b, A3 + A2 + A4, 0.036, 0, 'k', -0.1, 1.0, e); [play(drum('bass', i), t + i * BAR, 0.13, 0, 0.4) for i in range(8)]
[play(kal(m(q_), 1.0), e + 0.2292 * i, 0.050 - 0.004 * i, 0.3 * (-1) ** i, 0.7) for i, q_ in enumerate(('G5', 'E5', 'D5', 'C5', 'A4', 'G4'))]          # who always wants...
# the title
t = s(28); z = t + 4 * BAR; play(drum('bass', 0), t, 0.20, 0, 0.6); b = groove(t, z, CS, 0.066, 'a', 2, 0.115, 0.040, 0.050, 0.070, T.BEAT, 2300); air(t, b, CLOSE, 0.060, 0, 'fl', 0.1, 1.1, z + 0.1); air(t, b, CLOSE, 0.030, 12, 'k', -0.2, 1.1, z); gliss(T.TITLE - 0.05, C_('C5', 'E5', 'G5', 'A5', 'C6', 'D6', 'E6', 'G6', 'A6', 'C7', 'D7', 'E7', 'G7'), 1.5, 0.034, kal)
play(pad(C_('C2', 'C3', 'G3', 'C4', 'E4', 'G4'), 1.6, 0.1, 1.2, 2000, 307), z - 0.05, 0.070, 0, 1.2); [play(kal(m(q_), 1.8), z + 0.05 * i, 0.050, 0.2 * i - 0.2, 1.0) for i, q_ in enumerate(('C5', 'G5', 'C6'))]
# ---------------------------------------------------------------- voices and mixing, exactly as in the film
exec(compile(src[b_:] if (b_ := src.index('# ---------------------------------------------------------------- the voices')) else '', 'sound.py: mixing', 'exec'))
