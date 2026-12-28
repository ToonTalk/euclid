"""The trailer's sound: the film's own noises where its pictures run, and one dance tune of its own by the island band. python trailer/tools/sound.py -> trailer/audio/mix.wav, trailer/out/film.srt"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cut as C; F = C.F
Z_ = F.LENGTH; F.LENGTH = C.LENGTH; from band import *; F.LENGTH = Z_          # the band's tape is as long as the trailer
src = open(os.path.join(C.MAIN, 'tools', 'sound.py'), encoding='utf-8').read(); exec(compile(src[:src.index('# ================================================================ where we are')], 'sound.py: instruments', 'exec'))
B0 = np.load(os.path.join(C.MAIN, 'cache', 'fx.npy'), mmap_mode='r'); bed0 = np.zeros((N, 2)); s = C.start
for i, n, a, b, g0, v, g in C.SEG:          # the film's own noises, cut with the pictures; a tiny overlap keeps the cuts from clicking
    k = int(0.03 * SR); i0, i1 = int(a / 24 * SR) - k, int(b / 24 * SR) + k; j0 = int(g0 / 24 * SR) - k; x = np.array(B0[j0:j0 + i1 - i0], float); m_ = np.minimum(1, np.minimum(np.arange(len(x)), np.arange(len(x))[::-1]) / (2 * k)); p = max(0, -i0); q = min(len(x), N - i0); bed0[i0 + p:i0 + q] += (x * m_[:, None] * g)[p:q]
here = C.here; w = F.w
# the dance, until somebody is left over
stop = here(w('b5', 0)) - 0.12; e = syrto(0.0, stop, 12, 0.80, 0, 1.0, 1.0, 1.0, 1.0, ('b',), 0, stop=stop); lone(stop + 0.15, 1.0, 1.7)
# alone on the wall, thinking
a, z = s(5), s(8); flow(a, z, ('Bmi', 'Gj', 'D9', 'Asus'), 0.034, 'c', 0.034, 0.045, (z - a) / 16); slow(a + 0.35, 0.36, clar, 0.040, TH[4:6], 0, 0.1, 1.0, z - 0.4)
# "shall we test it?": the drums get ready
a, z = s(8), s(9); [play(tek(i % 5 + 1), a + (z - a) * (i / 9) ** 0.8, 0.030 + 0.009 * i, -0.2, 0.3) for i in range(9)]; gliss(z - 0.45, C_('A4', 'B4', 'C#5', 'D5', 'E5', 'F#5', 'G5', 'A5'), 0.42, 0.040)
# soccer, the crowd, and Euclid with his lyre
a, z = s(9), s(14); syrto(a, z, 4, 1.02, 4, 1.0, 1.1, 1.0, 1.0, ('b', 'a')); a, z = s(14), s(15); wide('D3 A3 D4 F#4', a, z - a + 0.3, 0.050, 0.4, 0.9); flow(a, z - 0.2, ('D', 'Gj'), 0.050, 'd', 0.0, 0.05, (z - 0.2 - a) / 8); slow(a + 0.1, 0.27, flute, 0.040, TH[6:8], 0, 0.2, 1.1, z - 0.3)
# the gate opens, and there is that note again
soft('B2 F#3 C#4', s(15) + 0.6, s(17), 0.026, 900, 3, 1.4, 1.0); lone(here(w('d16', 3, True), 17) + 0.05, 0.9, 1.2)
# another rule: the drums start walking
a, z = s(18), s(20); n = 7; [play(dum() if i % 2 == 0 else tek(i), a + (z - a) * i / n, 0.085 + 0.012 * i, -0.2, 0.25) for i in range(n) if a + (z - a) * i / n < s(19) + 0.05 or i >= n - 2]; [play(bouz(m(q), 0.7), a + 0.23 * i, 0.055, -0.15, 0.5) for i, q in enumerate(('A4', 'B4', 'C#5', 'D5', 'E5'))]
# the goal, the title, and everybody dances
a, z = s(20), s(23) - 0.05; syrto(a, z, 7, 1.12, 1, 1.0, 1.15, 1.0, 1.05, ('b', 'a', 'f')); wide('D3 A3 D4 F#4 A4', s(22) + 2.4, 3.6, 0.070, 0.3, 1.0); cheer(here(364.7) - 0.9, 2.6, 0.050, 22, 5); play(kick(44, 0.9), here(8.6, 22), 0.12, 0, 0.5); gliss(C.TAG - 0.05, C_('D5', 'F#5', 'A5', 'D6', 'E6'), 0.4, 0.030, box)
# one more at the gate: the lone note, and this time the whole band has a place for it
t = here(w('e14', 3, True), 23) + 0.10; play(ting(m('E6'), 2.4), t, 0.080, 0.25, 1.3); wide('D3 A3 D4 F#4 A4 E5', t + 0.22, C.LENGTH - t, 0.085, 0.04, 0.6); play(low(m('D2'), 1.4), t + 0.22, 0.12); play(dum(), t + 0.22, 0.12); [play(bouz(m(q), 1.1), t + 0.22 + 0.03 * i, 0.055, -0.2 + 0.1 * i, 0.6) for i, q in enumerate(('D4', 'A4', 'D5', 'F#5', 'A5', 'E6'))]
# ---------------------------------------------------------------- the voices, as they sound in the film
def level(x, d): a = np.sort(np.abs(x))[int(len(x) * 0.6):]; return x * 10 ** (d / 20) / np.sqrt((a ** 2).mean())
CAP = []
def say(x, who, t, text, wt=0.03): x = level(x, -16.0 + dict(ari=-1.5, pim=-1.5).get(who, 0)); x = np.tanh(x * 1.1) / 1.1; add(voice, pan(x, dict(stavros=0.10, niko=-0.10, ari=0.05, pim=0.05).get(who, 0)) / 0.85, t); add(vwet, x, t, wt); a, z = int((t - 0.08) * SR), int((t + len(x) / SR + 0.06) * SR); clean[max(0, a):z] = 1; CAP.append((t, t + len(x) / SR, text))
def raw(p, tempo): r = subprocess.run([FF, '-loglevel', 'error', '-i', p, '-af', 'atempo=%g' % tempo, '-ar', '48000', '-ac', '1', '-f', 's16le', '-'], capture_output=True, check=True).stdout; return filt(np.frombuffer(r, '<i2') / 32768, 85)
TEXT = dict(a6='Equal teams! Nobody left over!', b3='Then Thea ran in, all out of breath. And now there were thirteen.', b4='Teams of six!', b5='One left over.', b13='Sorry, Thea. It’s the rule.', c1='But if you can’t play, you can still think.', c7='The one-team numbers get rarer. Maybe they run out!', c9='Shall we test it?', d15='And then, very quietly, the gate opened.', d16='Can I play, too?', g3='So let’s change the rule.', e14='Can I play, too?')
for i, a, z, t in C.FILM:
    x = raw(os.path.join(C.MAIN, 'audio', i + '.wav'), F.tempo(i)); w_ = F.W[i]['words']; f0 = w_[a][1] / F.tempo(i); before = w_[a - 1][2] / F.tempo(i) if a else 0; lo = max(0, f0 - 0.06) if a == 0 else before + 0.5 * (f0 - before) if f0 - before > 0.12 else f0 - 0.02; end_ = w_[z][2] / F.tempo(i); last = z + 1 >= len(w_); nx = 1e9 if last else w_[z + 1][1] / F.tempo(i); hi = len(x) / SR if last else min(len(x) / SR, end_ + max(0.01, (nx - end_) * 0.6)); y = x[int(lo * SR):int(hi * SR)]; y = y * env(len(y), 0.012, 0.05); print('%s %.2f-%.2f' % (i, t - (f0 - lo), t - (f0 - lo) + len(y) / SR), end='  '); say(y, F.WHO[i], t - (f0 - lo), TEXT[i], 0.10 if i in ('d15', 'd16', 'e14') else 0.03)
for i, t in C.NEW.items(): say(raw(os.path.join(C.ROOT, 'audio', i + '.wav'), C.TEMPO.get(i, 1.0)), C.SC[i]['who'], t, C.SC[i]['text'])
print(); k = int(0.22 * SR); duck = fftconvolve(clean, np.hanning(k) / np.hanning(k).sum(), 'same'); big, room = hall(2.6), hall(1.6, 4200, 2); bed = bed0 + 1.70 * (music * 1.05 + fx + reverb(wet, big) * 0.45); bed *= (1 - 0.48 * duck)[:, None]; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); low_ = []
for c_, l, g_ in sorted((t, e_, 0) for t, e_, _ in CAP):          # every word must stand clear of the band
    A, B = int(c_ * SR), int(l * SR); r = db(voice[A:B]) - db(bed[A:B]); low_.append(round(r))
    if r < 11: g_ = 10 ** ((r - 11) / 20); bed *= np.interp(np.arange(N), [A - 0.15 * SR, A, B, B + 0.25 * SR], [1, g_, g_, 1])[:, None]
mix = bed + voice + reverb(vwet, room) * 0.8; tm = np.arange(N) / SR; mix *= (np.minimum(1, tm / 0.10) * np.clip((C.LENGTH - tm) / 0.6, 0, 1) ** 1.2)[:, None]; pk = np.abs(mix).max(); mix = np.tanh(mix * 1.05 / max(1, pk ** 0.5)) if pk > 1 else mix; print('voice over band before help, dB:', low_); print('peak %.2f' % pk, '| each part, dB:', ' '.join('%s %.0f' % (q[1], db(mix[int(q[2] / 24 * SR):int(q[3] / 24 * SR)])) for q in C.SEG))
with wave.open(os.path.join(C.ROOT, 'audio', 'mix.wav'), 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(mix, -1, 1) * 32700).astype('<i2').tobytes())
CAP.sort(); st = lambda t: '%02d:%02d:%02d,%03d' % (t // 3600, t // 60 % 60, t % 60, round(t % 1 * 1000) % 1000)
def wrap(q):
    if len(q) <= 44: return q
    h = min((x.start() for x in re.finditer(' ', q)), key=lambda e: abs(e - len(q) / 2)); return q[:h] + '\n' + q[h + 1:]
open(os.path.join(C.ROOT, 'out', 'film.srt'), 'w', encoding='utf-8').write('\n'.join('%d\n%s --> %s\n%s\n' % (i + 1, st(a), st(min(z + 0.3, CAP[i + 1][0] - 0.02 if i + 1 < len(CAP) else 9e9)), wrap(q)) for i, (a, z, q) in enumerate(CAP)))
