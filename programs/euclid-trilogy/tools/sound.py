"""The sound of the trailer for all three films: one dance tune that wears each film's costume in turn, the noises of the films, and their voices.
The pebbles have marimba and thumb piano, the lighthouses horns and strings, soccer a bouzouki and an accordion; at the end they all play together.
The one left over is the same lone E in all three stories. python tools/sound.py -> audio/mix.wav, out/film.srt"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cut as C
S_ = os.path.join(C.DIR['S'], 'tools'); sys.path.insert(1, S_); import timing as T0; assert os.path.dirname(os.path.abspath(T0.__file__)) == os.path.abspath(S_)
Z_ = T0.LENGTH; T0.LENGTH = C.LENGTH; from band import *; T0.LENGTH = Z_
src = open(os.path.join(S_, 'sound.py'), encoding='utf-8').read(); exec(compile(src[:src.index('# ================================================================ where we are')], 'sound.py: instruments', 'exec'))
TAPE = dict(P=os.path.join(C.ROOT, 'cache', 'fx_pebble.npy'), L=os.path.join(C.ROOT, 'cache', 'fx_lighthouse.npy'), S=os.path.join(C.DIR['S'], 'cache', 'fx.npy')); TAPE = {k: np.load(p, mmap_mode='r') for k, p in TAPE.items()}; bed0 = np.zeros((N, 2)); s, z_ = C.start, C.end
for i, k_, n, a, b, g0, g in C.SEG:          # the films' own noises, cut with the pictures; a tiny overlap keeps the cuts from clicking
    if not k_: continue
    k = int(0.03 * SR); i0, i1 = int(a / 24 * SR) - k, int(b / 24 * SR) + k; j0 = int(g0 / 24 * SR) - k; x = np.array(TAPE[k_][j0:j0 + i1 - i0], float); m_ = np.minimum(1, np.minimum(np.arange(len(x)), np.arange(len(x))[::-1]) / (2 * k)); p = max(0, -i0); q = min(len(x), N - i0); bed0[i0 + p:i0 + q] += (x * m_[:, None] * g)[p:q]
BAR = C.BAR / 24; e = BAR / 7; SIX = [TH[j] for j in (0, 1, 2, 3, 6, 7)]          # six bars that come home to D
def melody(t0, bars, th, f):
    """f(note, moment, length) for every note of the tune."""
    for i in range(bars):
        u = t0 + i * BAR
        for ln, q in th[i % len(th)][1]:
            if q: f(m(q), u, ln * e)
            u += ln * e
def pebbles(t0, bars, th, g=1.0):
    def note(q, u, d): play(marimba(q, 0.8), u, 0.105 * g, -0.15, 0.5); play(box(q + 12, 1.2), u, 0.030 * g, 0.25, 0.9); play(marimba(q - 12, 0.7), u + (e if d > 1.5 * e else 0), 0.050 * g, 0.2, 0.5)
    melody(t0, bars, th, note)
    for i in range(bars):
        c = CH[th[i % len(th)][0]]; t = t0 + i * BAR
        for j, a in ((0, 1.0), (3, 0.75), (5, 0.75)): play(low(c[0] if c[0] < 52 else c[0] - 12, 2.4 * e), t + j * e, 0.090 * a * g, 0, 0.12)
        for j in range(7): hit(knock((430, 610, 520, 700, 560, 480, 640)[j], 0.10, j + 1), t + j * e, 0.050 * g * (1.5 if j in (0, 3, 5) else 0.6), -0.45 + 0.15 * j, 0.25)
def lighthouses(t0, bars, th, g=1.0):
    def note(q, u, d): play(horn(q - 12, round(d * 0.98 + 0.05, 3)), u, 0.105 * g, -0.1, 0.9); play(flute(q + 12, round(d * 0.98 + 0.05, 3)), u, 0.022 * g, 0.3, 1.0)
    melody(t0, bars, th, note)
    for i in range(bars):
        c = CH[th[i % len(th)][0]]; t = t0 + i * BAR; play(strings(tuple(c[1:5]), BAR + 0.35, 0.10, 0.35, 2500), t, 0.080 * g, 0, 0.9); play(kick(46, 0.7), t, 0.15 * g, 0, 0.4); play(low(c[0] if c[0] < 50 else c[0] - 12, 6 * e), t, 0.095 * g, 0, 0.2); [play(kick(56, 0.4), t + j * e, 0.075 * g, 0, 0.4) for j in (3, 5)]
        for j in range(7): play(box(c[2 + (j * 2) % 4] + 24, 1.0), t + j * e, 0.020 * g, 0.7 * (-1) ** j, 1.1)
# the question, and an old Greek who knew the answer
a, z = 0.0, s('girl'); soft('D2 A2 F#3 A3', 0.0, s('pharos') + 0.3, 0.045, 1000, 1, 0.8, 1.0); [play(box(m(q), 2.4), 0.25 + 0.42 * i, 0.040, 0.5 * (-1) ** i, 1.3) for i, q in enumerate(('A5', 'D6', 'E6', 'F#6', 'E6', 'D6', 'A5', 'F#5'))]
soft('G2 D3 B3 F#4', s('pharos'), s('euclid') + 0.2, 0.045, 1400, 2, 0.5, 0.8); soft('A2 E3 A3 C#4', s('euclid'), z, 0.045, 1700, 3, 0.4, 0.6); slow(s('pharos') + 0.15, 0.24, flute, 0.036, TH[2:4], 0, 0.2, 1.1, s('girl') - 0.5); [play(harp(m(q)), s('euclid') + 0.18 * i, 0.045, -0.4 + 0.1 * i, 0.9) for i, q in enumerate(('A3', 'C#4', 'E4', 'A4', 'C#5', 'E5'))]; [play(tek(i % 5 + 1), z - 4 * e + i * e, 0.030 + 0.015 * i, -0.2, 0.3) for i in range(4)]
# three stories, one tune
pebbles(s('girl'), 6, SIX, 1.0); lighthouses(s('three'), 6, SIX, 1.0); syrto(s('run'), s('over'), 6, 1.05, 0, 1.0, 1.1, 1.0, 1.0, ('b', 'a'), 0, SIX)
# one more ... one beat later ... one more child: the same note that never fits
H_ = {(q[0], q[1]): q[4] for q in C.FILM}
for k_, i, a, z in (('P', 'i4', 'over', 'rest'), ('L', 'f8', 'rest', 'gate'), ('S', 'd16', 'gate', 'nolast')): soft('D2 A2 D3 A3', s(a), s(z), 0.030, 700, 5, 0.3, 0.5); f_ = C.F[k_]; lone(H_[k_, i] + (f_.w(i, dict(i4=1, f8=0, d16=3)[i], True) - f_.w(i, 0)) + 0.04, 0.95, 0.9)
# the answer, and everything begins to rise
a, b, c, z = s('nolast'), s('however'), s('never'), s('bone'); wide('G2 D3 B3 F#4', a, b - a + 0.4, 0.075, 0.5, 0.7, 1800); wide('E2 B2 G3 B3 E4', b, c - b + 0.4, 0.085, 0.4, 0.7, 2200); wide('A2 E3 A3 C#4 E4', c, z - c + 0.1, 0.100, 0.4, 0.3, 2800); [play(tek(i % 5 + 1), c + (z - c) * (i / 12) ** 0.8, 0.020 + 0.007 * i, -0.2, 0.3) for i in range(12)]; [play(dum(), c + (z - c) * i / 6, 0.05 + 0.015 * i, 0, 0.3) for i in range(6)]; gliss(z - 0.5, C_('A4', 'B4', 'C#5', 'D5', 'E5', 'F#5', 'G5', 'A5'), 0.46, 0.045)
# everybody plays
t = s('bone'); syrto(t, t + 8 * BAR, 8, 0.95, 0, 1.0, 1.1, 1.0, 1.0, ('b', 'a')); pebbles(t, 8, TH, 0.50); lighthouses(t, 8, TH, 0.62); cheer(s('shoot') + 1.3, 2.2, 0.045, 20, 5); [play(kick(42, 0.9), s('card') + 0.35 * j, 0.10, 0, 0.5) for j in range(3)]
# one more pebble; and the note that never fitted belongs to the chord
t = H_['P', 'n4'] + 0.95; play(ting(m('E6'), 2.4), t, 0.075, 0.25, 1.3); u = t + 0.16; wide('D3 A3 D4 F#4 A4 E5', u, C.LENGTH - u + 0.1, 0.085, 0.04, 0.5); play(low(m('D2'), 1.3), u, 0.12); [play(f, u + 0.02 * i, g_, p_, 0.6) for i, (f, g_, p_) in enumerate(((marimba(m('D5'), 0.8), 0.09, -0.3), (horn(m('A4'), 1.1), 0.05, 0), (bouz(m('F#5'), 1.1), 0.06, 0.3), (box(m('E6'), 1.4), 0.04, 0.1)))]
# ---------------------------------------------------------------- the voices, as they sound in their films
def level(x, d): a = np.sort(np.abs(x))[int(len(x) * 0.6):]; return x * 10 ** (d / 20) / np.sqrt((a ** 2).mean())
ls = open(os.path.join(C.DIR['L'], 'tools', 'sound.py'), encoding='utf-8').read(); i0 = ls.index('def tin(x)'); exec(compile(ls[i0:ls.index('HALL = ')], 'sound.py: tin', 'exec')); CAP = []
def say(x, who, t, text, wt=0.03): x = tin(x) if who == 'tock' else x; x = level(x, -16.0 + (-1.5 if who == 'ari' else 0)); x = np.tanh(x * 1.1) / 1.1; add(voice, pan(x, dict(tock=0.14, keeper=0.06, niko=-0.1).get(who, 0)) / 0.85, t); add(vwet, x, t, wt); a, z = int((t - 0.08) * SR), int((t + len(x) / SR + 0.06) * SR); clean[max(0, a):z] = 1; CAP.append((t, t + len(x) / SR, text))
def raw(p, tempo): r = subprocess.run([FF, '-loglevel', 'error', '-i', p, '-af', 'atempo=%g' % tempo, '-ar', '48000', '-ac', '1', '-f', 's16le', '-'], capture_output=True, check=True).stdout; return filt(np.frombuffer(r, '<i2') / 32768, 85)
TEXT = dict(b3='One more!', f5='Tau! You spoiled it!', e4='Finished! Two hundred and seventeen lighthouses.', h1='Stop! Stop the party!', a6='Equal teams! Nobody left over!', b13='Sorry, Thea. It’s the rule.', i4='One more.', f8='Thirty-one. Dark.', d16='Can I play, too?', j4='Then there is no last one.', i9='There isn’t a last lighthouse. There never will be.', f3='They never run out.', n4='One more!')
for k_, i, a, z, t in C.FILM: x = raw(os.path.join(C.DIR[k_], 'audio', i + '.wav'), C.F[k_].tempo(i)); f0, lo, hi = C.around(i, a, z, k_); y = x[int(lo * SR):int(hi * SR)]; y = y * env(len(y), 0.012, 0.05); say(y, C.F[k_].WHO[i], t - (f0 - lo), TEXT[i], 0.11 if i in ('i4', 'd16', 'j4', 'i9', 'f3', 'e4') else 0.03)
for i, t in C.NEW.items(): say(raw(os.path.join(C.ROOT, 'audio', i + '.wav'), C.TEMPO.get(i, 1.0)), C.SC[i]['who'], t, C.SC[i]['text'])
k = int(0.22 * SR); duck = fftconvolve(clean, np.hanning(k) / np.hanning(k).sum(), 'same'); big, room = hall(2.6), hall(1.6, 4200, 2); bed = bed0 + 1.70 * (music * 1.05 + fx + reverb(wet, big) * 0.45); bed *= (1 - 0.48 * duck)[:, None]; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); low_ = []
for c_, l, i in sorted((t, e_, i) for i, (t, e_, _) in enumerate(CAP)):          # every word must stand clear of the band
    A, B = int(c_ * SR), int(l * SR); r = db(voice[A:B]) - db(bed[A:B]); low_.append(round(r))
    if r < 11: g_ = 10 ** ((r - 11) / 20); bed *= np.interp(np.arange(N), [A - 0.15 * SR, A, B, B + 0.25 * SR], [1, g_, g_, 1])[:, None]
mix = bed + voice + reverb(vwet, room) * 0.8; tm = np.arange(N) / SR; mix *= (np.minimum(1, tm / 0.10) * np.clip((C.LENGTH - tm) / 0.6, 0, 1) ** 1.2)[:, None]; pk = np.abs(mix).max(); mix = np.tanh(mix * 1.05 / max(1, pk ** 0.5)) if pk > 1 else mix; print('voice over band before help, dB:', low_); print('peak %.2f' % pk, '| each part, dB:', ' '.join('%s %.0f' % (q[2], db(mix[int(q[3] / 24 * SR):int(q[4] / 24 * SR)])) for q in C.SEG))
with wave.open(os.path.join(C.ROOT, 'audio', 'mix.wav'), 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(mix, -1, 1) * 32700).astype('<i2').tobytes())
CAP.sort(); st = lambda t: '%02d:%02d:%02d,%03d' % (t // 3600, t // 60 % 60, t % 60, round(t % 1 * 1000) % 1000)
def wrap(q):
    if len(q) <= 44: return q
    h = min((x.start() for x in re.finditer(' ', q)), key=lambda e: abs(e - len(q) / 2)); return q[:h] + '\n' + q[h + 1:]
open(os.path.join(C.ROOT, 'out', 'film.srt'), 'w', encoding='utf-8').write('\n'.join('%d\n%s --> %s\n%s\n' % (i + 1, st(a), st(min(z + 0.3, CAP[i + 1][0] - 0.02 if i + 1 < len(CAP) else 9e9)), wrap(q)) for i, (a, z, q) in enumerate(CAP)))
