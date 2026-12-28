"""The sound of the Making Of: the voices, the film's own band and lighthouses, and the noises of a console, each where pages.py draws it.
python making/tools/sound.py  ->  making/audio/mix.wav, making/out/film.srt"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); MAIN = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE); import timing as T; sys.path.insert(1, os.path.join(MAIN, 'tools'))
src = open(os.path.join(MAIN, 'tools', 'sound.py'), encoding='utf-8').read(); a = src.index("door = w('a1', 'ruined')"); exec(compile(src[:a].replace('import plan as PL, events as EV', 'import plan as PL'), 'sound.py: instruments', 'exec'))          # the band of the film
i = src.index('def waves(d):'); exec(compile(src[i:src.index('\n', src.index('return', i))], 'sound.py: the sea', 'exec'))
import pages as P; AT, END = T.AT, T.ENDS
def soft(c_, a, z, g=0.034, br=1200, s_=0, at=0.7, rl=0.9): play(pad(C_(*c_.split()), z - a + rl * 0.7, at, rl, br, s_), a - 0.1, g, 0, 0.9)
def key(t, g=0.05): n = int(0.03 * SR); hit(filt(G.normal(size=n), 900, 5200) * np.exp(-np.arange(n) / SR * 170), t, g * G.uniform(0.7, 1.1), G.uniform(-0.4, 0.1), 0.1)
def blip(t, q=88, g=0.030, p=0.0): play(beep([q], 0.05), t, g, p, 0.4)
def opens(t, p=0.0): hit(swish(0.30, 700, 3400, int(t * 7) % 9, 0.5), t, 0.040, p, 0.3); blip(t + 0.02, 84, 0.020, p)
for n, t in T.S:          # the beam goes by
    if t and n not in P.HARD: hit(swish(0.75, 350, 2300, int(t) % 9, 0.8), t - 0.08, 0.085, 0.0, 0.7)

# the title, the first message
t = 0.35; b = 0.56; play(strings(C_('C3', 'G3', 'C4', 'E4', 'G4'), 2.9, 0.5, 0.8, 2600), t, 0.10, 0, 0.9); play(strings(C_('B2', 'D3', 'G3', 'B3', 'D4'), 2.6, 0.4, 1.4, 2600), t + 4 * b + 0.05, 0.09, 0, 0.9); play(low(m('C2'), 2.4), t + 0.05, 0.14); play(low(m('B1'), 2.4), t + 4 * b + 0.05, 0.12); air(t + 0.05, b, T1, 0.075, horn, 0, -0.1, 1.0); hit(swish(1.5, 260, 900, 4, 0.9), 1.5, 0.06, 0.1, 0.7)
flow(t + 8 * b + 0.1, AT['words'], ('Am7', 'F9', 'Gs'), 0.040, 'b', 0.030, 0.045, 0, 0.5, 1400); opens(w('t1', 'is') - 0.35, 0.2); play(beep([84, 88, 91]), w('t1', 'is') - 0.1, 0.034, 0.3, 0.4)
for i, (s, (p, q)) in enumerate(zip(P.MSG, [(w('t2', 'Please') - 0.1, w('t2', "Euclid's") - 0.1), (w('t2', "Euclid's") - 0.08, w('t2', 'who') - 0.05), (w('t2', 'who'), w('t2', 'fiction', True) - 0.1)])): [key(p + (q - p) * j / len(s)) for j in range(0, len(s), 2) if s[j] != ' ']
soft('F2 C3 G3 A3', AT['words'], w('t2', 'fiction'), 0.036, 1200, 1); z = w('t2', 'fiction', True) - 0.1; play(lamp(m('G3'), 3.0), z, 0.12, 0.3, 1.2); play(lamp(m('G4'), 3.0), z, 0.05, 0.3, 1.2); soft('C3 G3 C4 E4', z - 0.2, AT['proof'] + 0.3, 0.034, 1500, 2)
# the idea
q3 = w('t3', 'But') - 0.1; q5 = nth('t3', 'one', 2) - 0.1; q6 = w('t3', 'So') - 0.1; zz = w('t3', 'lighthouses') - 0.15; flow(AT['proof'], q3, ('Am7', 'F9', 'Gs'), 0.038, 'a', 0.030, 0.050, 0, 0.5, 1400); [play(pluck(note_of(p) + 12), w('t3', 'Multiply') - 0.05 + 0.26 * i, 0.055, 0.2 * i - 0.4) for i, p in enumerate((2, 3, 5, 7))]; play(box(m('E6'), 2.4), w('t3', 'add') - 0.05, 0.075, 0.2, 1.2); play(box(m('B5'), 2.4), w('t3', 'add') + 0.10, 0.05, 0.2, 1.2)
soft('A2 E3 B3 C4', q3, q5, 0.036, 1000, 3); [play(box(m(q), 2.0), q3 + 0.3 + 0.55 * i, 0.024, 0.5 * (-1) ** i, 1.4) for i, q in enumerate(('E6', 'B5', 'D6', 'A5'))]; TB = [q5, nth('t3', 'one', 2) + 0.32] + [q6 + 0.15 + i / 12 * (zz - q6 - 0.15) for i in range(1, 13)]
for i, a in enumerate(TB): play(tick_(3000, 0.05, i), a, 0.11, 0.1 * i - 0.6, 0.4); play(lamp(m('C5') if i < 2 else m('G4') + (0, 2, 4)[i % 3], 1.2), a, 0.030, 0.1 * i - 0.6, 0.8)
soft('F2 C3 A3 E4', q5, q6, 0.034, 1300, 4); soft('G2 D3 G3 C4', q6, zz, 0.036, 1500, 5)
for j, p in enumerate((2, 3, 5, 7, 11, 13)): g = nth('t3', 'primes', 1) + 0.16 * j; play(lamp(note_of(p), 2.6), g + 0.25, 0.095, 0.3 * j - 0.8, 1.0); hit(clank(420 + 60 * j, 0.2, j + 3, 3.0), g, 0.018, 0.3 * j - 0.8, 0.4)
play(strings(C_('C3', 'G3', 'C4', 'E4', 'G4', 'B4'), AT['city'] - zz + 0.3, 0.2, 0.7, 2400), zz + 0.2, 0.070, 0, 1.0)
# Alexandria: the harp and the sea of the film
a, z = AT['city'], AT['check']; add(fx, waves(z - a + 0.6), a, 0.050); HM = ('D4', 'A4', 'D5', 'F5', 'E5', 'C5', 'D5', 'A4', 'G4', 'D5', 'C5', 'A4', 'F4', 'A4', 'D5', 'E5', 'D5', 'A4', 'C5', 'D5'); [play(harp(m(q), 2.6), a + 0.4 + 0.44 * i, 0.058, 0.3 * (-1) ** i, 0.9) for i, q in enumerate(HM) if a + 0.4 + 0.44 * i < z - 0.3]; soft('D3 A3 D4', a, z, 0.036, 900, 6); c = w('t4', 'famous') - 0.1; play(lamp(m('D4'), 3.0), c, 0.08, 0.3, 1.3); play(lamp(m('A4'), 3.0), c, 0.05, 0.3, 1.3)
# the arithmetic
a = AT['check']; s0, s1 = w('t5', 'program') - 0.2, w('t5', '217') + 0.2; [key(a + 0.6 + 0.022 * i, 0.03) for i in range(52)]; soft('C3 G3 C4 D4', a, s1, 0.034, 1500, 7); flow(s0, w('t5', '33') - 0.1, ('C', 'F9'), 0, 'a', 0, 0.045, 0.038, 0.44, sh=0.015)
for i, p in enumerate(PL.TOWERS):
    if i % 3 == 0 or i < 12: play(box(note_of(p) + (12 if i % 2 == 0 else 0), 0.9), s0 + (s1 - s0) * ((p - 1) / 1326) ** (1 / 1.8), 0.018, 0.8 * math.sin(i * 1.7), 0.8)
g0, g1 = w('t5', '33') - 0.1, w('t5', 'row', True)
for n in range(1, 34): on = [p for p in PL.TOWERS if (1327 + n) % p == 0]; flash_(g0 + (g1 - g0) * n / 33, [p for p in on if p <= 13] or [on[0]], 0.060, 12 if n > 20 else 0)
play(strings(C_('G2', 'D3', 'G3', 'C4', 'D4'), AT['digits'] - g1 + 0.6, 0.1, 0.6, 2200), g1, 0.080, 0, 0.9); a = AT['digits']; [play(tick_(5200, 0.03, i % 9), a + 0.4 + 2.0 * i / 60, 0.045, 0.6 * math.sin(i), 0.2) for i in range(60)]; soft('A2 E3 G3 C4', a, L['t5b'], 0.034, 1200, 8); a = L['t5b']; play(strings(C_('C3', 'G3', 'C4', 'E4', 'G4'), AT['stages'] - a + 0.3, 0.05, 0.8, 2400), a, 0.052, 0, 1.0); play(low(m('C2'), 2.0), a, 0.08); hit(ting(91, 2.6), a + 0.1, 0.06, 0.2, 0.9)
# how it is built
a = AT['stages']; g = [w('t6', 'shapes') - 0.15, w('t6', 'colors') - 0.1, w('t6', 'night') - 0.1]; z = w('t6', 'lamp') - 0.05; flow(a, g[0], ('F9', 'Am7', 'Em7', 'Gs'), 0.036, 'c', 0.032, 0.048, 0, 0.5, 1300); [play(box(m(q), 1.6), w('t6', 'Blender') + 0.12 * i, 0.030, 0.3 * i - 0.4, 0.9) for i, q in enumerate(('G5', 'C6', 'E6'))]
for x, c_, i in zip(g, ('F2 C3 A3 C4', 'G2 D3 G3 C4 E4', 'A2 E3 B3 C4'), (0, 1, 2)): hit(swish(0.8, 400, 2600, i + 2, 0.7), x - 0.1, 0.10, -0.2, 0.7); play(lamp(m(('A4', 'D5', 'E4')[i]), 2.4), x + 0.3, 0.050, 0, 1.0); soft(c_, x, ([*g, z])[i + 1], 0.044, (1300, 1900, 800)[i], 9 + i, 0.4)
play(strings(C_('C3', 'G3', 'C4', 'E4', 'G4'), AT['hall'] - z + 0.5, 0.03, 0.8, 2800), z, 0.105, 0, 1.0); play(low(m('C2'), 2.2), z, 0.14); play(lamp(m('D5'), 3.4), z, 0.10, 0, 1.4); play(lamp(m('D4'), 3.4), z, 0.08, 0, 1.4); hit(kick(44, 0.6), z, 0.10)
# the party hall: a party that can only be heard through the wall, until the lid comes off
a, z = AT['hall'], AT['faults']; party(a + 0.1, z + 0.3, 0); party(AT['keeper'], AT['kit'] + 0.4, 4); lid = np.interp(tt, [w('t7', 'Lift') - 0.2, w('t7', 'lid') + 0.5], [1, 0]); lv = np.interp(tt, [a, a + 0.5, w('t7', 'Lift'), w('t7', 'lid') + 0.6, z - 0.1, z + 0.4, AT['keeper'] - 0.01, AT['keeper'] + 0.02, AT['kit'] + 0.03, AT['kit'] + 0.10], [0, 0.8, 0.8, 0.40, 0.40, 0, 0, 0.55, 0.55, 0]); sos = butter(3, 330, 'low', fs=SR, output='sos'); PL_ = sosfilt(sos, PB, axis=0) * 1.6; PM = (PB * (1 - lid)[:, None] + PL_ * lid[:, None]) * lv[:, None]; music += PM * 0.95; wet += PM * 0.22; t = w('t7', 'Lift') - 0.1; hit(swish(1.6, 200, 1500, 5, 0.9), t, 0.10, 0.1, 0.8); hit(clank(260, 0.8, 4, 1.2), t, 0.05, 0, 0.7); cheer(w('t7', 'lid') + 0.35, 1.7, 0.020, 18, 3); soft('F2 C3 G3', a, t, 0.030, 700, 14)
# mistakes, and the programs that look for them
a = AT['faults']; q0, q1, q2, q3 = w('t8', 'hammer') - 0.15, w('t8', 'once') - 0.1, w('t8', 'wrote') - 0.1, w('t8', 'measures') - 0.1; f0, f1 = q3 + 0.9, L['t8k'] - 0.25; opens(q0, -0.4); opens(q1, 0.4); wrong = lambda t, p: [play(pizz(m(q), 0.6), t + 0.16 * i, 0.10, p, 0.6) for i, q in enumerate(('E3', 'Eb3'))]; wrong(w('t8', 'above') - 0.05, -0.4); wrong(w('t8', 'close') + 0.05, 0.4)
flow(a, q2, ('Am7', 'F9', 'Em7'), 0.030, 'c', 0.030, 0.045, 0, 0.5, 1100); flow(q2, f1, ('F9', 'Gs'), 0.040, 'a', 0.030, 0.050, 0.030, 0.48, 1500, sh=0.012); [blip(q2 + 0.45 + 0.34 * j, (88, 88, 77, 93)[j], 0.036, -0.4) for j in range(4)]; [play(tick_(4200, 0.03, i), q3 + 0.9 * i / 13, 0.06, 0.3, 0.2) for i in range(13)]; opens(f0, -0.4); hit(kick(46, 0.4), f0 + 0.1, 0.16, -0.3, 0.4); hit(clank(230, 0.6, 4, 1.0), f0 + 0.1, 0.05, -0.3, 0.6); opens(f1, 0.4); play(strings(C_('C3', 'G3', 'C4', 'E4'), AT['music'] - f1 + 0.4, 0.1, 0.8, 2200), f1, 0.070, 0, 0.9)
# listen: only the lighthouses
a = AT['music']; d0 = w('t9', 'note') - 1.1; [flash_(d0 + 0.55 * j, [p], 0.16, 0, 1.2) for j, p in enumerate((2, 3, 5))]; soft('C3 G3 D4', a, T.B0 - 0.3, 0.024, 900, 15)
for n, t in T.BEATS[:-1]:
    on = divs(n, [2, 3, 5]); play(tick_(3000, 0.05, n), t, 0.060, 0.2, 0.3)
    if on and n < 30: flash_(t, on, 0.150)
    if n == 30: flash_(t, on, 0.22, 0, 1.4); play(strings(C_('C3', 'G3', 'C4', 'E4', 'G4'), 1.5, 0.03, 0.9, 2200), t, 0.06, 0, 1.0); hit(kick(44, 0.7), t, 0.14, 0, 0.6); play(low(m('C2'), 1.6), t, 0.12)
BE = T.BEATS[-1][1]
# all the pictures
a = AT['wall']; z = w('t10', '10'); flow(a + 0.1, z, ('F9', 'Gs'), 0.050, 'd', 0.034, 0.060, 0.050, 0.46, 1700, sh=0.018); [play(tick_(4200, 0.03, i % 9), a + 0.6 + (z - a - 0.4) * (i / 90) ** 0.6, 0.035, 0.7 * math.sin(i), 0.2) for i in range(90)]; play(strings(C_('C3', 'G3', 'C4', 'E4', 'G4', 'B4'), 2.2, 0.05, 1.0, 2600), z, 0.105, 0, 1.0); play(low(m('C2'), 2.0), z, 0.13); soft('F2 C3 G3 A3', z + 1.6, AT['list'], 0.034, 1300, 16); opens(L['t10k'] - 0.3, -0.4); opens(L['t10b'] - 0.25, 0.3); play(beep([88, 91, 88, 95], 0.06), E_['t10b'] + 0.05, 0.034, 0.3, 0.4)
# the messages
a = AT['list']; g = [a + 0.8 + 0.55 * i for i in range(4)] + [w('t11', 'Add') - 0.1]; [(play(lamp(note_of(p), 2.4), t, 0.10, -0.4, 1.1), play(box(note_of(p) + 24, 1.4), t, 0.022, -0.3, 0.9)) for t, p in zip(g, (2, 3, 5, 7, 11))]; [blip(a + 4.0 + 0.55 * i, 86, 0.024, -0.4) for i in range(3)]; flow(a + 0.2, AT['keeper'], ('C', 'Am7', 'F9', 'Gs'), 0.034, 'b', 0.030, 0.048, 0, 0.5, 1400)
# finished? wait one beat
cheer(AT['keeper'] + 0.1, 1.9, 0.024, 20, 5); hit(kick(60, 0.3), AT['kit'] + 0.02, 0.10); K1 = k = AT['end'] + 0.95; play(tick_(3000, 0.05, 3), k - 0.62, 0.10, 0, 0.6); play(tick_(3000, 0.05, 4), k - 0.31, 0.10, 0, 0.6); hit(kick(44, 0.6), k, 0.14, 0, 0.6); play(lamp(m('D5'), 3.4), k, 0.12, 0.2, 1.4); play(lamp(m('D4'), 3.4), k, 0.10, 0.2, 1.4); b = 0.54
play(strings(C_('G2', 'D3', 'G3', 'B3', 'D4'), 4 * b + 0.6, 0.06, 0.8, 2400), k, 0.10, 0, 1.0); play(strings(C_('F2', 'C3', 'F3', 'A3', 'E4'), 4 * b + 0.6, 0.4, 0.8, 2400), k + 4 * b, 0.09, 0, 1.0); play(strings(C_('C3', 'G3', 'C4', 'E4', 'G4'), T.LENGTH - k - 8 * b, 0.4, 2.0, 2600), k + 8 * b, 0.10, 0, 1.0); play(low(m('G1'), 2.0), k, 0.12); play(low(m('F1'), 2.0), k + 4 * b, 0.11); play(low(m('C2'), 3.0), k + 8 * b, 0.13); air(k, b, [(1, 'D5'), (1, 'G5'), (2, 'B5'), (1, 'A5'), (1, 'G5'), (1, 'E5'), (1, 'D5'), (5, 'C5')], 0.066, horn, 0, -0.1, 1.1); [play(box(m(q), 2.4), k + 8 * b + 0.3 * i, 0.028, 0.3 * (-1) ** i, 1.2) for i, q in enumerate(('C6', 'E6', 'G6', 'B6', 'C7'))]

# voices and mixing, as in the film; after beat thirty there is nothing at all
v = src[src.index('# ---------------------------------------------------------------- the voices'):]; i, j = v.index('quiet = np.ones(N)'), v.index('mix = bed + voice'); v = v[:i] + "quiet = np.interp(tt, [BE - 0.30, BE - 0.02, AT['wall'] - 0.15, AT['wall'] + 0.1], [1, 0, 0, 1]) * np.interp(tt, [AT['kit'] + 0.12, AT['kit'] + 0.2, K1 - 0.70, K1 - 0.66], [1, 0, 0, 1]); bed = bed * quiet[:, None]\n" + v[j:]; v = v.replace("; a = int((F + BE + 0.1) * SR); print('after the flash: %.0f dB' % db(mix[a:a + SR]))", '')
exec(compile(v, 'sound.py: mixing', 'exec'))
