"""The trailer's sound: the film's own music and noises where its pictures run, and the film's band playing on underneath the hunt and the title. python trailer/tools/sound.py -> trailer/audio/mix.wav, trailer/out/film.srt"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cut as C; F = C.F
Z_ = F.LENGTH; F.LENGTH = C.LENGTH; from band import *; F.LENGTH = Z_          # the band's tape is as long as the trailer
src = open(os.path.join(C.MAIN, 'tools', 'sound.py'), encoding='utf-8').read(); exec(compile(src[:src.index('# ---------------------------------------------------------------- the party')], 'sound.py: instruments', 'exec'))
def soft(c_, a, z, g=0.034, br=1200, s_=0, at=0.7, rl=0.9): play(pad(C_(*c_.split()), z - a + rl * 0.7, at, rl, br, s_), a - 0.1, g, 0, 0.9)
B0 = np.load(os.path.join(C.ROOT, 'cache', 'bed.npy'), mmap_mode='r'); bed0 = np.zeros((N, 2)); s = C.start
for i, n, a, b, g0, v, g in C.SEG:          # the film's own tape, cut with the pictures; a tiny overlap keeps the cuts from clicking
    if not g: continue
    k = int(0.03 * SR); i0, i1 = int(a / 24 * SR) - k, int(b / 24 * SR) + k; j0 = int(g0 / 24 * SR) - k; x = np.array(B0[j0:j0 + i1 - i0], float); m_ = np.minimum(1, np.minimum(np.arange(len(x)), np.arange(len(x))[::-1]) / (2 * k)); p = max(0, -i0); q = min(len(x), N - i0); bed0[i0 + p:i0 + q] += (x * m_[:, None] * g)[p:q]
# out of the dark
play(pad(C_('A2', 'E3', 'B3', 'C4'), 4.6, 0.8, 1.6, 900, 1), 0.0, 0.040, 0, 1.0); hit(swish(1.6, 200, 900, 4, 0.9), 0.0, 0.040, 0, 0.7)
# the lighthouses, more and more of them
a, z = s(4), s(6); play(pad(C_('F2', 'C3', 'G3', 'A3'), z - a + 0.5, 0.5, 0.4, 1500, 2), a - 0.1, 0.036, 0, 0.9); [play(kick(), a + 0.44 * i, 0.07 + 0.004 * i, 0, 0.3) for i in range(int((z - a) / 0.44))]
# the hunt: a pulse that will not stop, one chord to a bar, and everything climbing toward the flash
a, z = s(10), s(20); n = round((z - a) / 0.46); b = (z - a) / n; CC = ('Am7', 'F9', 'C', 'Gs', 'Am7', 'F9', 'Dm7', 'Gs'); hit(kick(44, 0.7), a, 0.22, 0, 0.6)
for i in range(n):
    c = CH[CC[min(i // 4, 7)]]; t = a + b * i; u = i / n; play(kick(50, 0.36), t, 0.13 + 0.03 * u, 0, 0.2); play(tick_(6500, 0.05, i), t + b / 2, 0.05 + 0.03 * u, 0.3, 0.2); play(tuba(c[0] + (0 if i % 4 < 2 else 7), b * 0.6), t, 0.055, -0.1, 0.3); play(tuba(c[0] + 12, b * 0.35), t + b / 2, 0.035, 0.1, 0.3)
    for j in range(4): play(pluck(c[(1, 2, 3, 4)[(i * 4 + j) % 4]] + 12, 0.7), t + b * j / 4, 0.040 * (1.2 if j == 0 else 0.8) * (0.8 + 0.5 * u), 0.4 * (-1) ** j, 0.5)
    if i % 4 == 0: play(pad(tuple(c[1:5]), 4 * b + 0.6, 0.3, 0.5, 1400 + 900 * u, 10 + i), t - 0.05, 0.040, 0, 0.8)
air(a, b, [(1.5, 'C5'), (.5, 'E5'), (2, 'G5'), (1, 'A5'), (1, 'G5'), (2, 'E5')], 0.045, horn, -12, 0, 0.9); air(a + 16 * b, b, [(1.5, 'C5'), (.5, 'E5'), (2, 'G5'), (1, 'A5'), (1, 'G5'), (2, 'E5'), (1, 'F5'), (1, 'A5'), (2, 'C6'), (3, 'D6')], 0.055, horn, -12, 0, 0.9, z); hit(slide(420, 1250, 0.9, 0.03), s(10) + 0.05, 0.030, 0, 0.7); two = [play(lamp(q, 2.6), here_ + 0.16 * i, 0.060, (-0.4, 0.5)[i], 1.4) for here_ in (s(13) + 0.45,) for i, q in enumerate(C_('F#5', 'C#6'))]; [hit(tick_(3400 + 700 * (i % 5), 0.022, i % 9), s(18) + 0.018 * i, 0.035, -0.8 + 1.6 * (i % 12) / 11, 0.3) for i in range(48)]
# the title
t = s(24); b = 0.52; play(kick(40, 0.9), t, 0.17, 0, 0.7); [play(strings(C_(*c_), d, 0.12 if i == 0 else 0.35, 0.9, 2700), t + o, 0.105, 0, 1.0) for i, (c_, o, d) in enumerate(((('C3', 'G3', 'C4', 'E4', 'G4'), 0, 4 * b + 0.8), (('B2', 'D3', 'G3', 'B3', 'D4'), 4 * b, 4 * b + 0.8), (('F2', 'C3', 'A3', 'C4', 'G4'), 8 * b, 2 * b + 0.8), (('C3', 'G3', 'C4', 'E4', 'G4', 'B4'), 10 * b, 3.0)))]; [play(low(m(q), 2.2), t + o * b, 0.13) for q, o in (('C2', 0), ('B1', 4), ('F2', 8), ('C2', 10))]; air(t, b, T1 + [(1, 'A4'), (1, 'D5'), (3, 'C5')], 0.075, horn, 0, -0.1, 1.0); air(t, b, T1 + [(1, 'A4'), (1, 'D5'), (3, 'C5')], 0.030, flute, 12, 0.3, 1.0); gliss(C.TITLE - 0.1, C_('C5', 'E5', 'G5', 'B5', 'D6', 'G6'), 0.6, 0.034, box); play(lamp(m('D6'), 2.0), C.LENGTH - 1.3, 0.055, 0.2, 1.5)
# ---------------------------------------------------------------- the voices, as they sound in the film
def level(x, d): a = np.sort(np.abs(x))[int(len(x) * 0.6):]; return x * 10 ** (d / 20) / np.sqrt((a ** 2).mean())
i0 = src.index('def tin(x)'); exec(compile(src[i0:src.index('HALL = ')], 'sound.py: tin', 'exec')); CAP = []
def say(x, who, t, text, wt=0.03): x = tin(x) if who == 'tock' else x; x = level(x, -16.0); x = np.tanh(x * 1.1) / 1.1; add(voice, pan(x, dict(tock=0.16, keeper=0.06).get(who, 0)) / 0.85, t); add(vwet, x, t, wt); a, z = int((t - 0.08) * SR), int((t + len(x) / SR + 0.06) * SR); clean[max(0, a):z] = 1; CAP.append((t, t + len(x) / SR, text))
def raw(p, tempo): r = subprocess.run([FF, '-loglevel', 'error', '-i', p, '-af', 'atempo=%g' % tempo, '-ar', '48000', '-ac', '1', '-f', 's16le', '-'], capture_output=True, check=True).stdout; return filt(np.frombuffer(r, '<i2') / 32768, 85)
TEXT = dict(b3='One. Two. Three. Four.', b4='One dark beat, and nobody ever sees you again.', b5='So we build lighthouses.', e4='Finished! Two hundred and seventeen lighthouses, and we shall never need another.', g2='I see a light.', g3='What? You can’t!', h1='Stop! Stop the party!', h2='Where is this dark beat of yours?', h3='I know exactly where it is.', i1='And on that one beat, every lighthouse you ever built... flashes.', a1='This is the story of how I ruined the biggest party in the galaxy.', a2='I’m not even sorry.')
for i, a, z, t in C.FILM:
    x = raw(os.path.join(C.MAIN, 'audio', i + '.wav'), F.tempo(i)); w_ = F.W[i]['words']; f0 = w_[a][1] / F.tempo(i); lo = max(0, f0 - 0.06) if a == 0 or w_[a][1] - w_[a - 1][2] > 0.12 else f0 - 0.02; lo = lo - {'g2': 0.20}.get(i, 0) if a else lo; end_ = w_[z][2] / F.tempo(i); nx = w_[z + 1][1] / F.tempo(i) if z + 1 < len(w_) else 1e9; hi = min(len(x) / SR, end_ + min(0.16, max(0.01, (nx - end_) * 0.6))); y = x[int(lo * SR):int(hi * SR)]; y = y * env(len(y), 0.012, 0.05); print('%s %.2f-%.2f' % (i, t, t + len(y) / SR), end='  '); say(y, F.WHO[i], t - (f0 - lo), TEXT.get(i, 'And I had a horrible thought.' if a == 0 else 'How does he know?'), 0.13 if i[0] in 'hi' or i == 'e4' else 0.03)
for i, t in C.NEW.items(): say(raw(os.path.join(C.ROOT, 'audio', i + '.wav'), 1.05 if C.SC[i]['who'] == 'kit' else 1.0), C.SC[i]['who'], t, C.SC[i]['text'])
print(); k = int(0.22 * SR); duck = fftconvolve(clean, np.hanning(k) / np.hanning(k).sum(), 'same'); big, room = hall(3.0), hall(1.6, 4200, 2); bed = bed0 + 1.85 * (music * 1.05 + fx + reverb(wet, big) * 0.50); bed *= (1 - 0.48 * duck)[:, None]
for c_, l, g_ in sorted((t, e, 0) for t, e, _ in CAP):          # every word must stand clear of the band
    A, B = int(c_ * SR), int(l * SR); db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); r = db(voice[A:B]) - db(bed[A:B])
    if r < 10: h = np.interp(np.arange(N), [A - 0.15 * SR, A, B, B + 0.25 * SR], [1, 10 ** ((r - 10) / 20), 10 ** ((r - 10) / 20), 1]); bed *= h[:, None]
A, B = int((C.FLASH + 0.75) * SR), int((s(22) - 0.02) * SR); bed *= np.interp(np.arange(N), [A - 0.05 * SR, A, B, B + 0.02 * SR], [1, 0, 0, 1])[:, None]          # after the flash, nothing at all
mix = bed + voice + reverb(vwet, room) * 0.8; mix *= (np.minimum(1, tt[:N] / 0.15) * np.clip((C.LENGTH - tt[:N]) / 0.7, 0, 1) ** 1.2)[:, None]; pk = np.abs(mix).max(); mix = np.tanh(mix * 1.05 / max(1, pk ** 0.5)) if pk > 1 else mix; print('peak %.2f' % pk, '| each part, dB:', ' '.join('%s %.0f' % (q[1], db(mix[int(q[2] / 24 * SR):int(q[3] / 24 * SR)])) for q in C.SEG))
with wave.open(os.path.join(C.ROOT, 'audio', 'mix.wav'), 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(mix, -1, 1) * 32700).astype('<i2').tobytes())
CAP.sort(); st = lambda t: '%02d:%02d:%02d,%03d' % (t // 3600, t // 60 % 60, t % 60, round(t % 1 * 1000) % 1000)
def wrap(q):
    if len(q) <= 44: return q
    h = min((x.start() for x in re.finditer(' ', q)), key=lambda e: abs(e - len(q) / 2)); return q[:h] + '\n' + q[h + 1:]
open(os.path.join(C.ROOT, 'out', 'film.srt'), 'w', encoding='utf-8').write('\n'.join('%d\n%s --> %s\n%s\n' % (i + 1, st(a), st(min(z + 0.3, CAP[i + 1][0] - 0.02 if i + 1 < len(CAP) else 9e9)), wrap(q)) for i, (a, z, q) in enumerate(CAP)))
