"""Makes the soundtrack: the voices, the party band, and the lighthouses. Every lighthouse has a note of its own (2: C, 3: G, 5: C, 7: E, 11: G, 13: B, and so on up),
so wherever the film counts beats, the music is the arithmetic itself. After the great flash there is nothing at all.
python tools/sound.py  ->  audio/mix.wav, out/film.srt"""
import hashlib, math
from band import *
import plan as PL, events as EV
FF = imageio_ffmpeg.get_ffmpeg_exe(); tt = np.arange(N) / SR; w, nth, E_, AT, END = T.w, T.nth, T.E_, T.AT, T.ENDS; G = np.random.default_rng(12)
def load(i): raw = subprocess.run([FF, '-loglevel', 'error', '-i', os.path.join(T.ROOT, 'audio', i + '.wav'), '-af', 'atempo=%g' % T.tempo(i), '-ar', '48000', '-ac', '1', '-f', 's16le', '-'], capture_output=True, check=True).stdout; return np.frombuffer(raw, '<i2') / 32768
C_ = lambda *a: tuple(m(x) for x in a); _c = {}
def kept(f):
    def g(*a):
        k = (f.__name__,) + a
        if k not in _c: _c[k] = f(*a)
        return _c[k]
    return g

# ---------------------------------------------------------------- instruments
def pad(notes, d, a=1.2, r=1.4, bright=1500, seed=0):
    kf = os.path.join(T.ROOT, 'cache', 'pads', hashlib.md5(repr((notes, round(d, 4), a, r, bright, seed)).encode()).hexdigest() + '.npy')
    if os.path.exists(kf): return np.load(kf)
    n = int(d * SR); t = np.arange(n) / SR; out = np.zeros((n, 2)); g = np.random.default_rng(seed + len(notes))
    for q in notes:
        for i in range(3): f = hz(q + g.normal(0, 0.05)); ph = 2 * np.pi * f * t + 0.9 * np.sin(2 * np.pi * g.uniform(0.15, 0.35) * t + g.uniform(0, 6)) + g.uniform(0, 6); out += pan(sum(np.sin(k * ph) / k ** 1.45 for k in range(1, min(6, int(5000 / f)) + 1)), g.uniform(-0.8, 0.8)) * 0.3
    x = filt(out, 80, bright) * env(n, min(a, d * 0.4), min(r, d * 0.45), 1.3)[:, None] / len(notes) ** 0.6; os.makedirs(os.path.dirname(kf), exist_ok=True); np.save(kf, x.astype(np.float32)); return x
_strings = strings
def strings(notes, d, a=0.7, r=0.9, bright=2200):
    kf = os.path.join(T.ROOT, 'cache', 'pads', 's' + hashlib.md5(repr((tuple(notes), round(d, 4), a, r, bright)).encode()).hexdigest() + '.npy')          # worked out once, then kept
    if os.path.exists(kf): return np.load(kf)
    x = _strings(notes, d, a, r, bright); np.save(kf, x.astype(np.float32)); return x
FIRST = dict(zip(PL.SIX, C_('C3', 'G3', 'C4', 'E4', 'G4', 'B4')))
def note_of(p):
    """The note of lighthouse number p."""
    if p in FIRST: return FIRST[p]
    i = PL.TOWERS.index(p) - 6 if p in PL.TOWERS else 7; i = i % 14; return m('D5') + [0, 2, 5, 7, 10][i % 5] + 12 * (i // 5)
@kept
def lamp(q, d=2.4):
    """A lighthouse: glass and brass, struck by light."""
    n = int(d * SR); t = np.arange(n) / SR; f = hz(q); x = sum(a * np.sin(2 * np.pi * f * k * t + 0.6 * a * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 7)) * np.exp(-t * r_) for k, a, r_ in ((1, 1, 1.9), (2, 0.34, 2.8), (3.01, 0.20, 4.5), (4.98, 0.08, 9), (0.5, 0.22 if q > 55 else 0, 2.2))); return x * env(n, 0.004, 0.4) * 0.5
@kept
def pluck(q, d=0.9): n = int(d * SR); t = np.arange(n) / SR; f = hz(q); return filt(sum(np.sin(2 * np.pi * f * k * t) / k ** 1.2 * np.exp(-t * (4 + 3.2 * k)) for k in range(1, min(9, int(9000 / f)) + 1)), 80) * env(n, 0.002, 0.1) * 0.55
@kept
def kick(f=48, d=0.42): n = int(d * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * (f * t + 1.9 * (1 - np.exp(-t * 34)))) * np.exp(-t * 8.5) * env(n, 0.001, 0.05)
@kept
def tuba(q, d): n = int(d * SR); t = np.arange(n) / SR; ph = 2 * np.pi * hz(q) * t; b = env(n, 0.03, min(0.12, d * 0.4)); return filt(sum(np.sin(k * ph) / k ** 1.1 * b ** (0.8 + 0.25 * k) for k in range(1, 9)), 50, 1300) * 0.42
@kept
def squeak(q, d, seed=0):
    """The singer of the party band: a cheerful little synthesizer."""
    n = int(d * SR); t = np.arange(n) / SR; f = hz(q) * (1 + 0.010 * np.sin(2 * np.pi * 6.3 * t) * np.clip(t / 0.15, 0, 1) - 0.06 * np.exp(-t * 40)); ph = 2 * np.pi * np.cumsum(f) / SR; return filt(sum(np.sin(k * ph) / k for k in (1, 3, 5, 7)) + 0.4 * np.sin(2 * ph), 200, 5200) * env(n, 0.006, min(0.08, d * 0.4)) * 0.4
@kept
def ting(q=91, d=2.2): n = int(d * SR); t = np.arange(n) / SR; f = hz(q); return sum(a * np.sin(2 * np.pi * f * r_ * t) * np.exp(-t * k) for a, r_, k in ((1, 1, 2.4), (0.35, 2.76, 5.5), (0.16, 5.4, 10), (0.25, 0.5, 4))) * env(n, 0.001, 0.2) * 0.42
@kept
def woo(seed, up=True, d=1.3):
    """One guest who cheers: a buzzing throat behind a mouth that opens."""
    r_ = np.random.default_rng(seed); n = int(d * SR); u = np.linspace(0, 1, n); f0 = float(r_.choice([110, 150, 220, 300, 420, 560])) * r_.uniform(0.9, 1.15); f = f0 * (1 + (0.55 if up else -0.30) * np.sin(np.pi * u ** 0.6) * r_.uniform(0.6, 1.1)) * (1 + 0.02 * np.sin(2 * np.pi * r_.uniform(5, 8) * u * d)); ph = 2 * np.pi * np.cumsum(f) / SR; x = sum(np.sin(k * ph) / k for k in range(1, min(14, int(8000 / f0)))) + 0.15 * r_.normal(size=n); a, b = r_.uniform(500, 850), r_.uniform(1000, 2200); return (filt(x, a * 0.75, a * 1.3) + 0.6 * filt(x, b * 0.85, b * 1.2)) * np.sin(np.pi * u) ** 0.6 * 0.5
def cheer(t0, d, g, n=26, seed=0, up=True):
    r_ = np.random.default_rng(seed)
    for i in range(n): hit(woo(seed * 100 + i % 18, up, float(r_.choice([0.7, 1.0, 1.4]))), t0 + r_.uniform(0, max(0.05, d - 0.7)) * (1 if i > 5 else 0.1), g * r_.uniform(0.4, 1), r_.uniform(-0.9, 0.9), 0.5)
    if up: [hit(tick_(1500, 0.03, int(q) % 9), t0 + 0.1 + r_.uniform(0, d), g * r_.uniform(0.5, 1.2), r_.uniform(-1, 1), 0.4) for q in range(int(60 * d))]
def jump(t, g=0.05, p=0.0): hit(swish(0.42, 300, 2600, int(t * 10) % 9, 0.6), t - 0.36, g, p - 0.2, 0.5); hit(kick(52, 0.42), t, g * 1.6, p, 0.4); hit(swish(0.35, 1800, 500, 3, 0.7), t, g * 0.5, p + 0.2, 0.5)
def flash_(t, ps, g=0.07, up=0, wt=1.0): [play(lamp(note_of(p) + up), t, g / max(1, len(ps)) ** 0.45 * (0.8 if p == 2 else 1), 0.12 * (i % 7 - 3), wt) for i, p in enumerate(ps)]
def divs(n, ps): return [p for p in ps if n % p == 0]
def raise_(t, p, g=0.055):
    """A lighthouse is built: stones, brass, and then its note."""
    [hit(clank(420 + 90 * i, 0.22, i + 3, 3.0), t - 0.36 + 0.10 * i, g * (0.35 + 0.08 * i), 0.25 * (-1) ** i, 0.4) for i in range(8)]; hit(swish(0.8, 260, 1700, p, 0.5), t - 0.36, g * 0.7, 0, 0.5); [play(box(q, 1.4), t + 0.34 + 0.045 * i, g * 0.55, 0.3 * (-1) ** i, 0.9) for i, q in enumerate(C_('G5', 'C6', 'E6', 'G6'))]; play(lamp(note_of(p), 3.0), t + 0.45, g * 1.9, 0, 1.1); play(lamp(note_of(p) + 12, 3.0), t + 0.45, g * 0.8, 0, 1.1)
def thud(t, g=0.2): hit(kick(40, 0.7), t, g, 0, 0.6); hit(clank(210, 0.9, 4, 0.8), t, g * 0.55, -0.1, 0.7); hit(knock(120, 0.25, 2), t, g * 0.9, 0, 0.4)
CH.update({k: [m(x) for x in v] for k, v in dict(F9=('F2', 'C3', 'A3', 'C4', 'G4', 'C5'), Am7=('A2', 'E3', 'G3', 'C4', 'E4', 'G4'), Em7=('E2', 'B2', 'G3', 'D4', 'E4', 'B4'), Gs=('G2', 'D3', 'G3', 'C4', 'D4', 'G4'), Dm7=('D3', 'A3', 'C4', 'F4', 'A4', 'D5'), Fl=('F2', 'C3', 'F3', 'A3', 'E4', 'A4'), Cj=('C3', 'G3', 'C4', 'E4', 'G4', 'B4')).items()})
PAT = dict(a=(1, 3, 2, 4, 3, 2, 4, 3), b=(1, 9, 3, 9, 2, 9, 4, 3), c=(1, 9, 9, 3, 9, 9, 2, 9), d=(1, 2, 3, 4, 5, 4, 3, 2))
def flow(t0, t1, chs, k=0.045, pat='a', pd=0.036, bs=0.05, dr=0.0, beat=0.5, bright=1500, ins=pluck, up=12, sh=0.0):
    """Bars of four that fill the time exactly: a picked figure, a warm pad, a bass, and perhaps a soft drum."""
    nb = max(1, round((t1 - t0) / (4 * beat))); B = (t1 - t0) / nb; b = B / 4
    for i in range(nb):
        n = CH[chs[i % len(chs)]]; t = t0 + i * B
        for j, p in enumerate(PAT[pat]):
            if p < 9 and k: play(ins(n[p] + up), t + j * b / 2, k * (1.0 if j % 4 == 0 else 0.7) * G.uniform(0.88, 1.08), 0.35 * ((-1) ** j), 0.6)
        if pd: play(pad(n[1:5], B + 1.2, 0.6, 1.0, bright, i), t - 0.25, pd, 0, 0.7)
        if bs: play(low(n[0], b * 2.2), t, bs, 0, 0.2); play(low(n[0] + 7, b * 1.2), t + 2.5 * b, bs * 0.6, 0, 0.2)
        for j in range(4 if dr else 0): play(kick(), t + j * b, dr * (1 if j % 2 == 0 else 0.6), 0, 0.15); play(tick_(6000, 0.05, j), t + (j + 0.5) * b, dr * 0.30, 0.3, 0.2)
        for j in range(8 if sh else 0): play(tick_(7200, 0.04, j), t + j * b / 2, sh * (1 if j % 2 else 0.55), 0.4, 0.2)
    return b
def air(t, b, notes, g, ins=flute, up=0, p=0.1, w_=0.9, stop=9e9):
    for bt, q in notes:
        if t >= stop: break
        if q: d = min(bt * b * 0.98 + 0.05, stop - t + 0.2); play(ins(m(q) + up, d) if ins in (flute, horn, tuba, squeak) else ins(m(q) + up), t, g, p, w_)
        t += bt * b
    return t
# the lighthouse tune: it climbs, and it never quite comes home until somebody goes home
T1 = [(1.5, 'C5'), (.5, 'G4'), (2, 'E5'), (1, 'D5'), (1, 'B4'), (2, 'G4')]; T2 = [(1.5, 'A4'), (.5, 'C5'), (2, 'E5'), (1, 'G5'), (3, 'D5')]; T3 = [(1.5, 'C5'), (.5, 'E5'), (2, 'G5'), (1, 'A5'), (1, 'G5'), (2, 'E5')]; T4 = [(1, 'F5'), (1, 'E5'), (1, 'D5'), (1, 'G4'), (4, 'C5')]; TC = ('C', 'Gb', 'Fl', 'Gs', 'Am7', 'Em7', 'F9', 'C')

# ---------------------------------------------------------------- the party
PB = np.zeros((N, 2)); pb = 60 / 129.0
def pp(x, t, g, p=0.0): add(PB, pan(x, p) if x.ndim == 1 else x, t, g)
PT = [(('F2', 'F'), [(.5, 'C5'), (.5, 'F5'), (.5, 'A5'), (.5, 'F5'), (1, 'C6'), (1, 'A5')]), (('D2', 'Dm'), [(.5, 'D5'), (.5, 'F5'), (.5, 'A5'), (.5, 'F5'), (1, 'D6'), (1, 'A5')]), (('Bb1', 'Bb'), [(.5, 'Bb5'), (.5, 'A5'), (.5, 'G5'), (.5, 'F5'), (1, 'D5'), (1, 'F5')]), (('C2', 'C7'), [(.5, 'G5'), (.5, 'G5'), (.5, 'A5'), (.5, 'Bb5'), (1, 'C6'), (1, None)]),
      (('F2', 'F'), [(.5, 'C5'), (.5, 'F5'), (.5, 'A5'), (.5, 'F5'), (1, 'C6'), (1, 'A5')]), (('D2', 'Dm'), [(.5, 'D6'), (.5, 'C6'), (.5, 'A5'), (.5, 'F5'), (1, 'D5'), (1, 'A5')]), (('Bb1', 'Bb'), [(.5, 'Bb5'), (.5, 'D6'), (.5, 'C6'), (.5, 'Bb5'), (.5, 'A5'), (.5, 'G5'), (1, 'F5')]), (('C2', 'C7'), [(.5, 'E5'), (.5, 'G5'), (.5, 'E5'), (.5, 'C5'), (1, 'F5'), (1, None)])]
def party(t0, t1, first=0):
    i = first; t = t0
    while t < t1:
        (bn, cn), tu = PT[i % 8]; n = CH[cn]
        for j in range(4):
            pp(kick(50, 0.36), t + j * pb, 0.17); pp(tick_(6800, 0.05, j), t + (j + .5) * pb, 0.045, 0.3); [pp(tick_(1700, 0.05, z + j), t + j * pb + 0.008 * z, 0.05, -0.2) for z in range(3) if j % 2]
            pp(tuba(m(bn) + 12, pb * 0.42), t + j * pb, 0.085); pp(tuba(m(bn) + 24, pb * 0.30), t + (j + .5) * pb, 0.060); [pp(pan_drum(q + 12, 0.5), t + (j + .5) * pb, 0.022, 0.35 * (z - 1)) for z, q in enumerate(n[2:5])]
        u = t
        for bt, q in tu:
            if q: pp(squeak(m(q), bt * pb * 0.92), u, 0.046, -0.15); pp(marimba(m(q) + 12), u, 0.030, 0.25)
            u += bt * pb
        if i % 4 == 3: pp(slide(500, 1500, pb * 0.9), t + 3 * pb, 0.05, 0.4)
        t += 4 * pb; i += 1
def scratch(t, g=1.0):
    """The needle is dragged across the record."""
    d = 0.62; n = int(d * SR); u = np.arange(n) / SR; r_ = np.interp(u, [0, 0.05, 0.10, 0.20, 0.27, 0.36, 0.44, 0.62], [1, -0.2, -3.2, -1.0, 2.6, 1.0, -1.6, 0]); pos = t * SR + np.cumsum(r_); i = np.clip(pos, 0, N - 2); k = i.astype(int); fr = (i - k)[:, None]; x = PB[k] * (1 - fr) + PB[k + 1] * fr; x = x * np.minimum(1, np.abs(r_) * 1.5)[:, None] * env(n, 0.002, 0.10)[:, None]; hiss = filt(np.random.default_rng(3).normal(size=n), 900, 5200) * np.abs(r_) * 0.020 * env(n, 0.01, 0.1); return x * g * 1.25 + pan(hiss, 0)
door = w('a1', 'ruined') - 0.15; SC1 = door + 0.22; SC2 = L['h1'] + 0.40; HOR = w('e6', 'horrible') - 0.2
party(0.0, SC1 + 1, 0); party(AT['finished'] - 0.1, AT['loft'] + 1, 0); party(AT['stop'] - 0.05, SC2 + 1, 4)
S1, S2 = scratch(SC1), scratch(SC2); ch = E_['e4'] - 0.15
lv = np.interp(tt, [0, SC1, SC1 + 0.004, AT['finished'] - 0.1, AT['finished'], ch, ch + 0.25, AT['cake'] - 0.02, AT['cake'] + 0.02, AT['doubt'] - 0.02, AT['doubt'] + 0.05, HOR, HOR + 1.4, AT['loft'] - 0.5, AT['loft'], AT['stop'] - 0.02, AT['stop'], SC2, SC2 + 0.004, T.LENGTH], [1, 1, 0, 0, 0.30, 0.34, 1, 1, 0.8, 0.8, 0.95, 0.95, 0.75, 0.55, 0, 0, 1, 1, 0, 0]); mf = np.interp(tt, [0, AT['cake'] - 0.02, AT['cake'], AT['doubt'] - 0.02, AT['doubt'], HOR, HOR + 1.2, AT['loft'], AT['stop'] - 0.02, AT['stop'] + 0.40, AT['stop'] + 0.44, T.LENGTH], [0, 0, 0.25, 0.25, 0, 0, 1, 1, 0.9, 0.9, 0, 0])
sos = butter(3, 420, 'low', fs=SR, output='sos'); PL_ = sosfilt(sos, PB, axis=0) * 1.5; PM = (PB * (1 - mf)[:, None] + PL_ * mf[:, None]) * lv[:, None]; add(PM, S1, SC1); add(PM, S2, SC2); music += PM * 0.95; wet += PM * 0.22

# ================================================================ the score
# somebody ruins the party
cheer(0.0, 2.6, 0.030, 22, 1); hit(kick(44, 0.6), door + 0.10, 0.20, 0, 0.8); hit(knock(90, 0.3, 4), door + 0.10, 0.16, 0, 0.8); cheer(SC1 + 0.45, 0.9, 0.022, 12, 2, up=False); hit(slide(900, 240, 1.2, 0.05), door + 1.5, 0.020, 0.4, 0.6)
[play(pizz(m(q)), L['a2'] - 0.35 + 0.24 * i, 0.09, 0, 0.6) for i, q in enumerate(('G3', 'E3'))]; hit(ting(96, 1.2), E_['a2'] + 0.10, 0.055, -0.2, 0.8)
# the title: a light sweeps round
t = AT['title']; b = 0.56; play(strings(C_('C3', 'G3', 'C4', 'E4', 'G4'), 2.9, 0.5, 0.8, 2600), t, 0.12, 0, 0.9); play(strings(C_('B2', 'D3', 'G3', 'B3', 'D4'), 2.6, 0.4, 1.4, 2600), t + 4 * b + 0.05, 0.12, 0, 0.9); play(low(m('C2'), 2.4), t + 0.05, 0.16); play(low(m('B1'), 2.4), t + 4 * b + 0.05, 0.14); air(t + 0.05, b, T1, 0.085, horn, 0, -0.1, 1.0); air(t + 0.05, b, T1, 0.030, flute, 12, 0.3, 1.0); hit(swish(1.5, 260, 900, 4, 0.9), t + 1.30, 0.075, 0.1, 0.7); gliss(t + 2 * b, C_('C5', 'E5', 'G5', 'B5', 'D6', 'G6'), 0.5, 0.030, box)
# the Long Dark: almost nothing
t = AT['dark']; play(pad(C_('A2', 'E3', 'B3', 'C4'), 4.2, 1.4, 1.8, 900, 1), t - 0.3, 0.046, 0, 1.0); play(pad(C_('F2', 'C3', 'G3', 'A3'), 4.4, 1.4, 1.9, 700, 2), t + 3.2, 0.044, 0, 1.0); [play(box(m(q), 2.6), t + 0.9 * i + 0.3, 0.020 - 0.0016 * i, 0.6 * (-1) ** i, 1.5) for i, q in enumerate(('E6', 'B5', 'D6', 'A5', 'C6', 'G5', 'E5'))]
# ships cross it in jumps, one on every beat
W1 = [w('b3', i) for i in range(4)]; t0 = AT['jumps']; play(pad(C_('C3', 'G3', 'C4', 'D4'), W1[0] - t0 + 1.0, 0.8, 1.0, 1300, 3), t0 - 0.2, 0.040, 0, 0.9); bt = (W1[3] - W1[0]) / 3; jump(w('b2', 'jumps') + 0.05, 0.045, -0.5); n0 = int((W1[0] - w('b2', 'one')) / bt); [play(tick_(3000, 0.05, i), W1[0] - bt * i, 0.10, 0, 0.4) for i in range(1, n0 + 1)]
for i, a in enumerate(W1): jump(a, 0.065, 0.1 * i - 0.2); play(lamp(C_('C4', 'D4', 'E4', 'G4')[i]), a, 0.060, 0.1 * i - 0.2, 0.9); play(pad(C_('C3', 'G3', 'E4'), bt + 0.5, 0.05, 0.6, 1800, 4 + i), a, 0.030, 0, 0.8); play(tick_(3000, 0.05, i), a, 0.10, 0, 0.4)
# and one of them loses the light
H = [w('b4', 'single') - 0.1, w('b4', 'light') + 0.05, w('b4', 'steer') + 0.35, w('b4', 'one') + 0.05]; gone = w('b4', 'ever') - 0.10; play(pad(C_('A2', 'E3', 'A3', 'C4'), H[3] - AT['lost'] + 0.6, 0.6, 0.8, 1300, 9), AT['lost'], 0.040, 0, 0.9)
for i, a in enumerate(H): jump(a, 0.055); (flash_(a, [(5, 2, 3)[i]], 0.075) if i < 3 else None)
play(engine(gone - H[3], 34, 9, 1.0, 0.5), H[3], 0.16, 0, 0.3); play(pad(C_('E2', 'F2', 'B2'), gone - H[3] + 0.4, 0.2, 0.4, 500, 10), H[3], 0.10, 0, 0.6); hit(swish(0.5, 2200, 180, 8, 0.6), gone - 0.30, 0.09, 0, 0.9); hit(plop(300, 0.2), gone + 0.08, 0.07, 0, 1.0)
c = w('b5', 'lighthouses') - 0.05; play(strings(C_('C3', 'G3', 'C4', 'E4', 'G4'), AT['meet'] - c + 0.8, 0.06, 1.0, 2400), c, 0.095, 0, 1.0); play(low(m('C2'), 2.0), c, 0.13); play(lamp(m('G3'), 3.0), c, 0.10); play(lamp(m('G4'), 3.0), c, 0.05); air(c, 0.42, [(1.5, 'C5'), (.5, 'G4'), (2, 'E5')], 0.080, horn); hit(swish(1.4, 300, 1000, 5, 0.9), c + 0.1, 0.05, 0.2, 0.6)
# Kit and Tock
flow(AT['meet'], AT['three'], ('C', 'F9', 'Am7', 'Gs'), 0.050, 'b', 0.026, 0.055, 0.0, 0.46, 1500, pizz, 12, 0.020); play(beep([84, 88, 91]), w('b6', 'talk') + 0.35, 0.040, 0.4, 0.4); play(beep([88, 91, 88, 95], 0.06), L['b7'] - 0.30, 0.036, 0.4, 0.4); [hit(tick_(2400, 0.03, i), E_['b7'] - 0.25 + 0.05 * i, 0.05, -0.2, 0.3) for i in range(2)]
# number three: one, two, flash
WW = [L['c2'] + x[1] / T.tempo('c2') for x in T.W['c2']['words']]; play(pad(C_('G2', 'D3', 'G3', 'C4'), L['c2'] - AT['three'] + 0.8, 0.6, 0.8, 1300, 12), AT['three'], 0.036, 0, 0.9)
for i, a in enumerate(WW[:9]): (flash_(EV.THREE[i // 3], [3], 0.12), play(lamp(m('G4')), EV.THREE[i // 3], 0.05)) if i % 3 == 2 else hit(tick_(2600, 0.05, i), a, 0.13, 0.3, 0.4)
th = [w('c3', '3'), w('c3', '6'), w('c3', '9')]; play(pad(C_('G2', 'D3', 'G3', 'B3', 'E4'), END['nine'] - AT['nine'] + 0.6, 0.8, 0.8, 1300, 13), AT['nine'], 0.036, 0, 0.9)
for i in range(3, 121, 3):
    a = np.interp(i, [3, 6, 9], th) if i <= 9 else th[2] + 0.35 + (i - 9) * 0.10 * math.exp(-(i - 9) / 90)
    if a < END['nine'] + 0.2: play(lamp(m('G3') if i <= 9 else m('G4'), 1.6), a, 0.085 if i <= 9 else 0.040 * math.exp(-(i - 9) / 60), min(0.8, i / 60), 1.0)
rs = w('c4', 'flash', True) if False else w('c4', 'rest'); flow(AT['rule'], w('c4', 'after') - 0.1, ('Am7', 'F9'), 0.040, 'c', 0.032, 0.045, 0, 0.5); a = nth('c4', 'flash', 1) + 0.02; flash_(a, [3], 0.11); play(lamp(m('G4')), a, 0.05); play(pad(C_('G2', 'D3', 'C4'), 3.0, 1.2, 1.4, 900, 15), rs - 0.2, 0.034, 0, 0.9); [play(pizz(m(q), 0.7), w('c4', 'trouble') + 0.45 + 0.20 * i, 0.10, 0, 0.7) for i, q in enumerate(('E3', 'Eb3', 'D3'))]
# the first road: a sieve you can hear
flow(AT['road'], AT['names'] - 0.05, ('C', 'Am7', 'F9', 'Gs'), 0.026, 'c', 0.030, 0.045, 0.030, 0.5, 1300); HOP = dict((n, a) for a, n in EV.HOPS)
for a, n in EV.HOPS:
    jump(a, 0.050, 0.05); play(tick_(3000, 0.05, n), a, 0.09, 0, 0.4); on = [p for p in PL.SIX if n % p == 0 and n > p]
    if on: flash_(a, on, 0.105)
    elif n == 1: play(lamp(m('C5')), a, 0.06)
    else: play(low(m('A1'), 1.0), a, 0.12, 0, 0.5)
for p, a in EV.BUILT.items(): raise_(a, p)
for n, a in EV.SAID.items(): flash_(a, [2], 0.10); play(lamp(m('C4') + 0), a, 0.030)
for i, (p, a) in enumerate(EV.NAMES.items()): flash_(a, [p], 0.125); play(lamp(note_of(p) + 12), a, 0.045, 0.15 * i - 0.4, 1.0)
a = w('d6', 'primes'); flash_(a, PL.SIX, 0.24); play(strings(C_('C3', 'G3', 'C4', 'E4', 'G4', 'B4'), AT['onward'] - a + 0.9, 0.08, 0.9, 2600), a, 0.085, 0, 1.0); play(low(m('C2'), 2.0), a, 0.15)
# years and years: every new lighthouse adds its note, and they come more and more thinly
a0, z0 = AT['onward'], END['onward']; play(pad(C_('C3', 'G3', 'C4', 'D4', 'G4'), 4.8, 1.0, 1.4, 1600, 20), a0 - 0.1, 0.038, 0, 0.9); play(pad(C_('F2', 'C3', 'G3', 'A3', 'E4'), z0 - a0 - 3.6 + 0.8, 1.0, 1.0, 1900, 21), a0 + 3.8, 0.040, 0, 0.9); flow(a0, z0, ('C', 'F9'), 0, 'a', 0, 0.045, 0.040, 0.44, sh=0.016)
for i, p in enumerate(PL.TOWERS[6:]): play(box(note_of(p) + (12 if i % 3 == 0 else 0), 1.0), a0 + 0.15 + (z0 - a0 - 0.6) * ((p - 13) / 1314) ** (1 / 1.9), 0.022, 0.8 * math.sin(i * 1.7), 0.9)
# thirty-three beats in a row: each one sounds the lighthouses that light it
GT = [x for x, _ in EV.GAP]; GN = [n for _, n in EV.GAP]; play(pad(C_('G2', 'D3', 'G3', 'C4'), GT[0] - AT['gap'] + 0.8, 0.8, 0.6, 1200, 22), AT['gap'], 0.040, 0, 0.9)
def run33(tm, g, first=1, last=33):
    for n in range(first, last + 1): ps = PL.primes(1360); on = [p for p in ps if (1327 + n) % p == 0]; assert on; big = [p for p in on if p <= 13] or [on[0]]; flash_(tm(n), big, g * (0.8 + 0.2 * (n % 2)), 12 if n > 20 else 0)
run33(lambda n: float(np.interp(n, GN, GT)), 0.075); [(play(strings(C_(*c_), 1.5, 0.04, 0.9, 2400), a, 0.075 + 0.02 * i, 0, 0.9), play(kick(46, 0.6), a, 0.15, 0, 0.5)) for i, (a, c_) in enumerate(zip(GT[1:], (('C3', 'G3', 'E4'), ('F3', 'C4', 'A4'), ('G3', 'D4', 'G4', 'B4'))))]
# the Grand Keeper: a big soft tune for a big soft person
dn = w('e3', 'hammer') - 0.05; thud(dn, 0.24); t = dn + 0.55; b = 0.42; KT = [(1, 'C3'), (1, 'G2'), (.5, 'C3'), (.5, 'D3'), (1, 'E3'), (1, 'F3'), (1, 'C3'), (.5, 'E3'), (.5, 'D3'), (1, 'G2')]; air(AT['keeper'] + 0.1, 0.40, KT, 0.10, tuba, 0, 0, 0.5, dn - 0.2); air(t, b, KT + KT, 0.10, tuba, 0, 0, 0.5, AT['finished'] - 0.2); [play(pizz(q + 12), t + (2 * i + 1) * b, 0.035, 0.3, 0.5) for i in range(9) for q in CH['C' if i % 4 < 2 else 'F'][2:5] if t + (2 * i + 1) * b < AT['finished'] - 0.2]
ey = w('e3', 'eyes') - 0.2; [play(marimba(q), ey + 0.05 + 0.24 * i, 0.12, 0.3 * (i - 1), 0.5) for i, q in enumerate(C_('G5', 'C6', 'E6'))]; hit(boing(210, 0.7), w('e3', 'mustache') + 0.05, 0.10, 0, 0.5)
# finished!
play(horn(m('C4'), 0.5), L['e4'] - 0.12, 0.05); [play(horn(m(q), 0.9), AT['finished'] + 0.02, 0.045, 0, 0.7) for q in ('F3', 'A3', 'C4', 'F4')]; cheer(ch, 3.0, 0.042, 46, 5); cheer(AT['cake'] + 0.2, 2.0, 0.020, 18, 6); [play(ting(q, 1.4), w('e5', 'cake') + 0.06 * i, 0.030, 0.2 * i - 0.3, 0.8) for i, q in enumerate(C_('C6', 'F6', 'A6', 'C7'))]
# a horrible thought
play(pad(C_('D2', 'A2', 'D3', 'F3'), AT['loft'] - HOR + 0.6, 1.0, 0.8, 700, 30), HOR, 0.075, 0, 0.9); play(pad(C_('D3', 'Eb3'), 2.4, 0.9, 1.2, 900, 31), w('e6', 'how') - 0.4, 0.040, 0, 0.9)

# ---------------------------------------------------------------- the workshop: two, three and five count for themselves
def sieve(t0, t1, beat, ps, g, first=1, tick=0.0):
    """Beats from t0 on; on beat n the lighthouses whose numbers go into n sound."""
    n = first; t = t0
    while t < t1:
        on = divs(n, ps)
        if on: flash_(t, on, g)
        if tick: play(tick_(3000, 0.04, n % 5), t, tick, 0.2, 0.3)
        n += 1; t += beat
def soft(c_, a, z, g=0.034, br=1200, s_=0, at=0.7, rl=0.9): play(pad(C_(*c_.split()), z - a + rl * 0.7, at, rl, br, s_), a - 0.1, g, 0, 0.9)
sieve(AT['loft'] + 0.15, AT['seven'] - 0.1, 0.33, [2, 3, 5], 0.050, 1); soft('F2 C3 G3 A3', AT['loft'], AT['seven'], s_=33)
NN = [w('f2', 'two'), nth('f2', '3', 1), w('f2', '5')]; [flash_(a, [p], 0.12) for a, p in zip(NN, (2, 3, 5))]; q0 = w('f2', 'which') + 0.15; D = L['f3'] + 0.05; soft('A2 E3 G3 C4', AT['seven'], D, 0.030, s_=34)
for n in range(2, 8): a = q0 + (D - 0.1 - q0) * (n - 2) / 5; on = divs(n, [2, 3, 5]); hit(tick_(2800, 0.05, n), a, 0.09, 0.3, 0.4); flash_(a, on, 0.07) if on else play(low(m('A1'), 1.4), D, 0.10, 0, 0.8)
# upside down
q = w('f5', 'question') + 0.05; soft('F2 C3 F3 A3', AT['trick'], q - 0.3, 0.030, s_=35); [play(pluck(note_of(p)), AT['trick'] + 0.3 * i + 0.5 * p * k, 0.026, 0.3 * (i - 1), 0.6) for i, p in enumerate((2, 3, 5)) for k in range(int((q - 0.5 - AT['trick'] - 0.3 * i) / (0.5 * p)) + 1)]
hit(slide(420, 1250, 1.45, 0.03), q - 0.35, 0.045, 0, 0.8); [play(box(z, 2.0), q - 0.3 + 0.12 * i, 0.034, 0.5 * (-1) ** i, 1.1) for i, z in enumerate(C_('C5', 'D5', 'E5', 'F#5', 'G#5', 'A#5', 'C6', 'D6', 'E6', 'F#6'))]; play(pad(C_('C3', 'E3', 'G#3', 'D4', 'F#4'), w('f5', 'once') - q + 1.2, 1.0, 1.0, 1600, 36), q - 0.1, 0.040, 0, 1.0); bk = w('f5', 'once') + 0.15; flash_(bk, [2, 3, 5], 0.17); play(pad(C_('C3', 'G3', 'C4', 'E4'), 2.4, 0.1, 1.2, 1800, 37), bk, 0.045, 0, 1.0); hit(kick(46, 0.6), bk, 0.12)
# count in twos, in threes, in fives: every ladder ends on the same step
soft('F2 C3 F3 A3', AT['thirty'], w('f6', '30'), 0.028, s_=38); [flash_(w('f6', x), [p], 0.11) for x, p in (('two', 2), ('three', 3), ('five', 5))]; flash_(w('f6', '30'), [2, 3, 5], 0.14)
LAD = [m('C4') + 12 * (i // 5) + [0, 2, 4, 7, 9][i % 5] for i in range(16)]
for (a, z), p in zip((EV.TWOS, EV.THREES, EV.FIVES), (2, 3, 5)):
    k = 30 // p
    for i in range(1, k + 1): u = a + (z - a) * (i - 1) / max(1, k - 1); play(marimba(LAD[15 - (k - i) * (1 if p == 2 else 1)] if p < 5 else LAD[15 - 2 * (k - i)], 0.9), u, 0.085 if i < k else 0.12, -0.6 + 1.2 * i * p / 30, 0.6)
    flash_(z, [p], 0.10)
soft('G2 D3 G3 C4', EV.TWOS[0] - 0.2, EV.ALL30 - 0.4, 0.030, s_=39); A3 = EV.ALL30; flash_(A3, [2, 3, 5], 0.24); play(strings(C_('C3', 'G3', 'C4', 'E4', 'G4'), 2.2, 0.03, 1.4, 2800), A3, 0.12, 0, 1.0); hit(kick(44, 0.7), A3, 0.2, 0, 0.6); gliss(A3, C_('C5', 'E5', 'G5', 'C6', 'E6', 'G6'), 0.35, 0.040, box)
# and then they all have to rest
a = w('f7', 'so'); play(pad(C_('A2', 'E3', 'B3', 'C4'), 3.2, 1.0, 1.4, 900, 40), L['f7'] - 0.3, 0.036, 0, 0.9); play(pad(C_('F2', 'C3', 'G3', 'B3', 'E4'), L['f8'] - a + 0.3, 0.7, 0.5, 1500, 41), a - 0.2, 0.040, 0, 0.9); [play(box(m(q), 1.6), a + 0.32 * i, 0.026 + 0.003 * i, 0.4 * (-1) ** i, 1.0) for i, q in enumerate(('E5', 'G5', 'B5', 'C6', 'D6', 'E6'))]; play(low(m('A1'), 2.2), L['f8'] + 0.02, 0.10, 0, 1.0); a = L['f9'] - 0.1; play(strings(C_('F2', 'C3', 'A3', 'C4', 'E4'), 2.0, 0.4, 0.8, 1800), a, 0.070, 0, 1.0); play(strings(C_('G2', 'D3', 'G3', 'C4', 'D4'), 2.4, 0.4, 1.3, 2000), a + 1.7, 0.070, 0, 1.0); air(a, 0.42, [(1.5, 'A4'), (.5, 'C5'), (2, 'E5'), (1, 'G5'), (3, 'D5')], 0.034, flute)
# six of them
soft('C3 G3 D4', AT['six'], EV.TIMES6[0][0], 0.030, s_=42); [(flash_(a, [p], 0.125), play(pluck(note_of(p) + 12), a, 0.045)) for a, p in EV.TIMES6]; a = w('g1', '30'); play(pad(C_('C3', 'G3', 'C4', 'E4', 'G4'), EV.ALL6 - a + 0.5, 0.2, 0.5, 1700, 43), a, 0.036, 0, 0.9); a = EV.ALL6; flash_(a, PL.SIX, 0.30); play(strings(C_('C3', 'G3', 'C4', 'E4', 'G4', 'B4'), 1.7, 0.03, 1.2, 2800), a, 0.12, 0, 1.0); hit(kick(44, 0.7), a, 0.2, 0, 0.6); play(pad(C_('E2', 'B2'), 2.6, 1.0, 1.4, 500, 44), w('g1', 'later') - 0.8, 0.060, 0, 0.9)
# I see a light
see_ = w('g2', 'light'); two = lambda t, g: [play(lamp(q, 3.0), t + 0.16 * i, g, (-0.4, 0.5)[i], 1.6) for i, q in enumerate(C_('F#5', 'C#6'))]; two(see_ - 0.05, 0.050); play(pad(C_('F#4', 'C#5', 'G#5'), L['g3'] - see_ + 0.4, 0.5, 0.4, 2600, 45), see_ - 0.1, 0.020, 0, 1.4); [play(pizz(m(q)), L['g3'] - 0.10 + 0.13 * i, 0.09, 0, 0.6) for i, q in enumerate(('C4', 'F#4', 'B4'))]; n1, n2 = w('g4', '59'), nth('g4', '509', 0); play(pad(C_('B2', 'F#3', 'C#4'), AT['notlist'] - L['g4'] + 0.8, 1.0, 1.0, 1200, 46), L['g4'] - 0.3, 0.036, 0, 1.0); play(lamp(m('F#5'), 3.0), n1, 0.085, -0.4, 1.5); play(lamp(m('C#6'), 3.0), n2, 0.075, 0.5, 1.5)
oh = [x[0].lower().strip('.,!?') for x in T.W['g5']['words']]; OH = [L['g5'] + x[1] for x, s_ in zip(T.W['g5']['words'], oh) if s_ == 'oh']; OH = OH or [w('g5', 'list') + 0.5]; play(pad(C_('D3', 'A3', 'E4'), OH[0] - L['g5'] + 0.4, 0.8, 0.5, 1000, 47), L['g5'] - 0.3, 0.034, 0, 1.0); a = OH[-1]; play(strings(C_('G2', 'D3', 'G3', 'B3', 'E4', 'G4'), AT['secret'] - a + 0.8, 0.15, 0.9, 2600), a - 0.05, 0.10, 0, 1.0); gliss(a, C_('G4', 'B4', 'D5', 'E5', 'G5', 'B5', 'D6', 'G6'), 0.6, 0.036, box)
# the whole secret
sieve(AT['secret'] + 0.05, EV.BIG - 0.55, 0.45, PL.SIX, 0.060, 1); soft('C3 G3 D4 E4', AT['secret'], EV.BIG - 0.2, 0.036, 1500, 48); a = EV.BIG; flash_(a, PL.SIX, 0.28); hit(kick(44, 0.7), a, 0.18, 0, 0.6); play(strings(C_('C3', 'G3', 'C4', 'E4', 'G4', 'B4'), 1.3, 0.03, 0.6, 2600), a, 0.10, 0, 0.9); play(pad(C_('A2', 'E3', 'B3'), AT['either'] - a - 0.6, 0.5, 0.5, 700, 49), a + 0.95, 0.040, 0, 0.9)
bd, lt = w('g6', 'build') + 0.05, nth('g6', 'light', 0) - 0.05; play(low(m('A1'), 1.6), w('g6', 'dark') + 0.02, 0.15, 0, 0.8); soft('F2 C3 A3 E4', AT['either'], bd + 0.6, 0.036, 1300, 50); raise_(bd, 17, 0.05); soft('G2 D3 G3 C4', bd + 0.6, AT['every'], 0.036, 1500, 51); play(lamp(m('F#5') + 1, 3.0), lt, 0.080, 0.5, 1.5); play(lamp(m('G6'), 3.0), lt + 0.05, 0.030, 0.5, 1.5)
t = AT['every']; z = AT['stop']; e2 = nth('g6', 'list', 3) if oh and sum('list' == x[0].lower().strip('.,!?') for x in T.W['g6']['words']) > 3 else z - 1.5; [play(strings(C_(*c_), d + 0.6, 0.35, 0.6, br), a, g, 0, 0.9) for c_, a, d, g, br in ((('A2', 'E3', 'A3', 'C4', 'E4'), t, 1.7, 0.080, 1900), (('F2', 'C3', 'A3', 'C4', 'G4'), t + 1.7, 1.6, 0.095, 2300), (('G2', 'D3', 'G3', 'D4', 'G4'), t + 3.3, z - t - 3.3, 0.110, 2800))]; air(t, 0.42, [(1.5, 'C5'), (.5, 'E5'), (2, 'G5'), (1, 'A5'), (1, 'G5'), (2, 'E5'), (1, 'F5'), (1, 'A5'), (3, 'D6')], 0.060, horn, -12, 0, 0.9, z - 0.1); [play(kick(), t + 0.42 * i, 0.09 + 0.004 * i) for i in range(int((z - t) / 0.42))]

# ---------------------------------------------------------------- stop the party
d0 = AT['stop'] + 0.42; hit(kick(42, 0.7), d0 + 0.05, 0.26, 0, 0.8); hit(knock(88, 0.3, 4), d0 + 0.05, 0.22, 0, 0.8); hit(clank(300, 0.4, 7, 1.5), d0 + 0.18, 0.05, 0.3, 0.6); cheer(SC2 + 0.75, 1.0, 0.030, 16, 7, up=False); [hit(tick_(2600, 0.06, i), SC2 + 1.3 + 0.21 * i, 0.03, 0.5, 0.6) for i in range(3)]
def hum(a, z, g=0.030): play(pad(C_('C2', 'G2', 'C3'), z - a + 0.6, 0.6, 0.6, 320, 60), a - 0.2, g, 0, 0.3)
hum(AT['ask'], AT['closer'], 0.045); air(L['h2'] - 0.30, 0.48, [(1, 'A2'), (1, 'E3'), (1, 'C3'), (1, 'A2'), (1, 'D3'), (1, 'F3'), (1, 'E3'), (1, 'E2')], 0.070, tuba, 0, 0, 0.6, E_['h2'] + 0.1); play(pad(C_('A2', 'E3', 'A3', 'C4'), 3.0, 0.6, 1.0, 900, 61), L['h2'] - 0.3, 0.030, 0, 0.9); play(pad(C_('E2', 'B2', 'G#3', 'D4'), 2.6, 0.6, 0.9, 900, 62), w('h2', 'where') - 0.3, 0.034, 0, 0.9)
MU = w('h3', 'multiply'); soft('F2 C3 G3 A3', L['h3'], MU, 0.034, 1200, 63); FS = [(w('h3', 'two'), 2), (w('h3', 'three'), 3), (w('h3', 'five'), 5), (w('h3', 'seven'), 7)]; soft('C3 G3 D4', MU, FS[0][0], 0.034, 1400, 64); [(flash_(a, [p], 0.13), play(kick(), a, 0.10)) for a, p in FS]
al, z = nth('h3', 'all', 1), nth('h3', '1', 0) + 0.1; rest_ = PL.TOWERS[4:]; [play(box(m('G4') + int(38 * i / len(rest_)), 0.9), al + (z - al) * (i / len(rest_)) ** 0.8, 0.016 + 0.014 * i / len(rest_), 0.8 * math.sin(i), 0.8) for i in range(0, len(rest_), 3)]; play(pad(C_('C3', 'G3', 'C4', 'E4', 'G4'), w('h3', 'beat') - al + 0.3, 0.8, 0.5, 2000, 65), al, 0.044, 0, 0.9); a = w('h3', 'one', False) if False else nth('h3', 'one', 0) if any(x[0].lower() == 'one' for x in T.W['h3']['words']) else w('h3', 'beat'); hit(ting(92, 3.0), a, 0.13, 0, 1.2)
a, z = AT['digits'] + 0.05, END['digits'] - 0.95; [hit(tick_(3400 + 700 * (i % 5), 0.022, i % 9), a + (z - a) * i / 140, 0.040, -0.8 + 1.6 * (i % 12) / 11, 0.3) for i in range(140)]; play(beep([84, 91], 0.09), z + 0.05, 0.045, 0.1, 0.5); [play(beep([76 + i % 7], 0.03, 0.02), a + (z - a) * i / 30, 0.020, 0.1, 0.4) for i in range(30)]
a = w('h5', 'no'); [play(horn(m(q), 0.8), a - 0.06, 0.055, 0, 0.7) for q in ('E3', 'Bb3', 'D4')]; air(L['h5'], 0.40, [(1, 'E3'), (1, 'E3')], 0.07, tuba, 0, 0, 0.6); a2 = w('h5', 'not'); play(strings(C_('A2', 'E3', 'C4', 'E4'), 3.4, 0.5, 1.4, 1500), a2 - 0.1, 0.070, 0, 0.9); [play(box(m(q), 2.4), w('h5', 'burns') + 0.28 * i, 0.034 - 0.005 * i, 0.4 * (-1) ** i, 1.4) for i, q in enumerate(('E6', 'C6', 'A5', 'E5'))]
a = L['h6'] - 0.3; play(pad(C_('F2', 'C3', 'G3', 'A3', 'E4'), AT['closer'] - a + 0.8, 0.8, 1.0, 1500, 66), a, 0.042, 0, 1.0); [play(box(m(q), 2.2), w('h6', 'thinking') + 0.10 * i, 0.034, 0.3 * (-1) ** i, 1.3) for i, q in enumerate(('A5', 'C6', 'E6', 'G6'))]

# ---------------------------------------------------------------- the count, the flash, and nothing
F = T.FLASH; BE = EV.BEAT; m0 = int((F - AT['closer']) / BE)
for j in range(m0, 0, -1): t = F - j * BE; u = 1 - j / m0; play(kick(50, 0.42), t, 0.10 + 0.10 * u, 0, 0.4); play(kick(50, 0.3), t + 0.17, 0.05 + 0.05 * u, 0, 0.4); on = divs(j, PL.SIX); flash_(t, on, 0.055 + 0.055 * u) if on else None
play(pad(C_('C2', 'G2', 'C3', 'G3'), F - AT['closer'] + 0.05, 5.0, 0.02, 700, 70), AT['closer'], 0.075, 0, 0.7); play(pad(C_('C3', 'G3', 'C4', 'D4', 'G4'), F - L['i1'] - 4.2 + 0.05, 4.0, 0.02, 1600, 71), L['i1'] + 4.2, 0.070, 0, 0.8); play(pad(C_('G4', 'C5', 'D5', 'G5'), 3.2, 2.9, 0.02, 3800, 72), F - 3.15, 0.050, 0, 0.8); hit(swish(2.6, 240, 6500, 9, 0.7)[:int(2.0 * SR)], F - 1.98, 0.10, 0, 0.5)
def burst(F_, d, k=1.0, up=0):
    """Every lighthouse at once."""
    n = int((d + 0.05) * SR); t = np.arange(n) / SR; r_ = np.random.default_rng(5); x = np.zeros((n, 2))
    for i, p in enumerate(PL.TOWERS): q = note_of(p) + up; f = hz(q + r_.normal(0, 0.03)); x += pan(np.sin(2 * np.pi * f * t + r_.uniform(0, 6)) + 0.4 * np.sin(4 * np.pi * f * t), r_.uniform(-0.9, 0.9)) * (0.05 if i > 5 else 0.32)
    x *= (np.minimum(1, t / 0.006) * (0.55 + 0.45 * np.exp(-t * 4)))[:, None]; add(music, x, F_, 0.30 * k); add(wet, x, F_, 0.12 * k); play(strings([q + up for q in C_('C2', 'C3', 'G3', 'C4', 'E4', 'G4', 'B4', 'D5', 'G5')], d + 0.1, 0.01, 0.05, 5200), F_, 0.26 * k, 0, 0.5); [play(horn(m(q) + up, d + 0.1, 0.02), F_, 0.09 * k, 0.2 * i - 0.4, 0.5) for i, q in enumerate(('C3', 'G3', 'C4', 'E4', 'G4'))]; play(kick(36, 0.9), F_, 0.50 * k, 0, 0.5); hit(noise(0.6, 2500, 12000, 6) * np.exp(-np.arange(int(0.6 * SR)) / SR * 6), F_, 0.10 * k, 0, 0.6)
burst(F, BE)
[hit(plop(500 + 160 * (i % 4), 0.07), t, 0.050, (-0.5, 0.4, -0.2, 0.6, 0.1)[i], 0.0) for i, t in enumerate((F + 2.35, F + 2.52, F + 3.30, E_['i2'] + 0.42, E_['i2'] + 0.58))]          # somebody blinks
# one more, then
th = w('i4', '218') - 0.02; a = AT['more']; hum(L['i4'] - 0.4, F * 0 + T.AGAIN[0] - 0.3, 0.045); air(L['i4'] - 0.25, 0.44, [(1, 'C3'), (1, 'G2'), (1, 'C3'), (1, 'D3'), (1, 'E3'), (1, 'F3'), (2, 'G3')], 0.090, tuba, 0, 0, 0.6, L['i5'] - 0.2); thud(th, 0.24); [play(marimba(q), w('i4', 'finished') + 0.10 + 0.09 * i, 0.07, 0, 0.5) for i, q in enumerate(C_('C5', 'E5', 'G5'))]; [play(pizz(m(q)), L['i5'] - 0.1 + 0.36 * i, 0.075, -0.2, 0.6) for i, q in enumerate(('A3', 'C4', 'E4', 'F4', 'A4', 'C5', 'D5'))]
burst(T.AGAIN[0], 0.45, 0.85, 1); thud(L['i6'] + 0.25, 0.26); [play(pizz(m(q)), L['i7'] - 0.05 + 0.24 * i, 0.075, -0.2, 0.6) for i, q in enumerate(('Bb3', 'D4', 'F4', 'A4'))]; burst(T.AGAIN[1], 0.45, 0.85, 2)
# there is always one missing
a = L['i8'] - 0.2; play(tuba(m('A2'), 1.5), a, 0.075, 0, 0.8); play(tuba(m('E2'), 1.6), a + 1.5, 0.070, 0, 0.8); hit(knock(110, 0.2, 5), AT['however'] + 1.5, 0.08, 0.2, 0.5); a = L['i9'] - 0.15; play(strings(C_('F2', 'C3', 'A3', 'C4', 'E4'), 2.6, 0.5, 0.8, 1800), a, 0.075, 0, 1.0); play(strings(C_('G2', 'D3', 'G3', 'C4', 'D4'), AT['window'] - a - 2.2 + 0.4, 0.5, 1.3, 1900), a + 2.2, 0.075, 0, 1.0); air(a + 0.1, 0.52, [(1.5, 'A4'), (.5, 'C5'), (2, 'E5'), (1, 'G5'), (3, 'D5')], 0.045, flute, 0, -0.1, 1.1)

# ---------------------------------------------------------------- go home
t = AT['window']; [play(strings(C_(*c_), d + 0.9, 0.7, 0.9, 1700), a, 0.070, 0, 1.0) for c_, a, d in ((('A2', 'E3', 'A3', 'C4'), t, 3.0), (('F2', 'C3', 'F3', 'A3'), t + 3.0, AT['home'] - t - 3.0), (('D3', 'A3', 'C4', 'F4'), AT['home'], 2.6), (('G2', 'D3', 'G3', 'B3'), AT['home'] + 2.6, L['j3'] - AT['home'] - 2.7))]; air(t + 0.5, 0.62, [(2, 'E5'), (1, 'D5'), (1, 'C5'), (3, 'A4')], 0.030, flute, 0, 0.2, 1.3); [play(marimba(q), w('j1', 'three') + 0.05 + 0.26 * i, 0.055, 0.25 * (i - 1), 0.6) for i, q in enumerate(C_('E5', 'G5', 'C6'))]
t = L['j3'] - 0.1; z = AT['hammer']; d = (z - t) / 3; [play(strings(C_(*c_), d + 0.8, 0.5, 0.8, 2000), t + d * i, 0.078, 0, 1.0) for i, c_ in enumerate((('C3', 'G3', 'C4', 'E4'), ('A2', 'E3', 'A3', 'C4', 'G4'), ('F2', 'C3', 'A3', 'C4', 'E4')))]; air(t, d / 4, T1[:3] + [(1, 'D5'), (1, 'B4'), (2, 'C5')] + [(1.5, 'A4'), (.5, 'C5'), (2, 'E5')], 0.040, flute, 0, 0.1, 1.2)
go = AT['hammer'] + 1.05; [play(pizz(m(q)), AT['hammer'] + 0.10 + 0.22 * i, 0.09, -0.2, 0.5) for i, q in enumerate(('G3', 'A3', 'B3', 'C4'))]; hit(slide(620, 200, 0.24), go - 0.02, 0.05, -0.2, 0.4); thud(go + 0.20, 0.24); hit(clank(330, 0.8, 9, 0.9), go + 0.36, 0.05, 0, 0.6)
# the ships cross
t = AT['fleet'] - 0.05; b = (END['fleet'] - t + 0.05) / 10; play(kick(40, 0.9), t, 0.17, 0, 0.6); air(t, b, [(1.5, 'C5'), (.5, 'G4'), (2, 'E5'), (1, 'D5'), (1, 'B4'), (2, 'G4'), (1, 'A4'), (1, 'C5')], 0.080, horn, 0, -0.1, 1.0); air(t, b, [(1.5, 'C5'), (.5, 'G4'), (2, 'E5'), (1, 'D5'), (1, 'B4'), (2, 'G4'), (1, 'A4'), (1, 'C5')], 0.034, flute, 12, 0.3, 1.0); [play(strings(C_(*c_), n_ * b + 0.7, 0.15, 0.6, 3200), t + o_ * b, 0.088, 0, 1.0) for c_, o_, n_ in ((('C3', 'G3', 'C4', 'E4', 'G4'), 0, 4), (('B2', 'D3', 'G3', 'B3', 'D4', 'G4'), 4, 4), (('F2', 'C3', 'F3', 'A3', 'C4', 'E4'), 8, 2))]; [play(kick(), t + b * i, 0.14 if i % 2 == 0 else 0.09, 0, 0.3) for i in range(1, 10)]; [play(tick_(6500, 0.05, i), t + b * (i / 2), 0.045, 0.3, 0.3) for i in range(20)]; gliss(t, C_('C5', 'E5', 'G5', 'C6', 'E6', 'G6'), 0.4, 0.035, box); [hit(swish(1.2, 300, 1500, 20 + i, 0.7), t + 0.6 * i, 0.035, -0.6 + 0.4 * i, 0.6) for i in range(4)]
# after thirty-three bright beats
v0 = w('j5', 'bright') - 0.6; v1 = nth('j5', 'the', 0) - 0.35; ar, dk = w('j5', 'next') + 0.02, w('j5', 'dark'); soft('F2 C3 G3 A3', AT['next'], v0 + 0.3, 0.040, 1400, 80); run33(lambda n: v0 + (v1 - v0) * (n - 3) / 30, 0.065, 3); play(pad(C_('G2', 'D3', 'G3', 'C4'), ar - v0 + 0.4, 1.0, 0.4, 1500, 81), v0, 0.036, 0, 0.9); jump(ar, 0.05); play(pad(C_('G3', 'C4', 'D4'), dk - ar + 0.2, 0.8, 0.3, 1300, 82), ar, 0.030, 0, 1.0); play(low(m('A1'), 2.6), dk + 0.02, 0.13, 0, 1.2); play(lamp(m('A2'), 3.0), dk + 0.02, 0.04, 0, 1.4)
# this one's mine
on = w('j6', '1') - 0.05; soft('F2 C3 A3 E4', AT['mine'], on, 0.040, 1500, 83); play(lamp(m('D5'), 3.4), on, 0.12, 0, 1.4); play(lamp(m('D4'), 3.4), on, 0.09, 0, 1.4); z = AT['euclid']; d = (z - on) / 2; play(strings(C_('G2', 'D3', 'G3', 'B3', 'D4'), d + 0.7, 0.10, 0.7, 2400), on, 0.105, 0, 1.0); play(strings(C_('C3', 'G3', 'C4', 'E4', 'G4'), d + 1.4, 0.4, 1.6, 2400), on + d, 0.105, 0, 1.0); play(low(m('C2'), 2.4), on + d, 0.13); air(on, d / 4, [(1, 'D5'), (1, 'G5'), (1, 'F5'), (1, 'D5'), (4, 'C5')], 0.060, horn, 0, -0.1, 1.1)

# ---------------------------------------------------------------- long ago, on Earth: a harp in an old mode, and the sea
def waves(d):
    n = int(d * SR); t = np.arange(n) / SR; x = np.zeros((n, 2))
    for k in (0, 1): g_ = np.random.default_rng(90 + k); x[:, k] = filt(g_.normal(size=n), 120, 900) * (0.35 + 0.65 * np.clip(np.sin(2 * np.pi * t / 5.2 + k * 0.9), 0, 1) ** 1.5) + 0.35 * filt(g_.normal(size=n), 900, 4200) * np.clip(np.sin(2 * np.pi * t / 5.2 - 0.5 + k * 0.9), 0, 1) ** 3
    return x * env(n, 1.2, 1.4)[:, None]
a, z = AT['euclid'], END['pharos']; add(fx, waves(z - a + 0.9), a - 0.2, 0.050); K2 = L['k2']; HM = ('D4', 'A4', 'D5', 'F5', 'E5', 'C5', 'D5', 'A4', 'G4', 'D5', 'C5', 'A4', 'F4', 'A4', 'D5', 'E5', 'D5', 'A4', 'C5', 'D5', 'F5', 'E5', 'D5', 'C5', 'A4', 'D4'); [play(harp(m(q), 2.6), a + 0.35 + 0.44 * i, 0.058, 0.3 * (-1) ** i, 0.9) for i, q in enumerate(HM) if a + 0.35 + 0.44 * i < K2 - 0.4]; play(pad(C_('D3', 'A3', 'D4'), K2 - a + 0.6, 1.2, 1.4, 900, 90), a, 0.036, 0, 0.9)
ns, th_ = w('k1', 'no'), w('k1', 'thought'); [play(harp(m(q) + 12, 2.0), x, 0.060, 0.2 * i - 0.4, 0.9) for i, (x, q) in enumerate(zip((ns + 0.2, ns + 0.6, ns + 1.0, th_ - 0.4, th_ + 0.35), ('D4', 'F4', 'A4', 'D5', 'E5')))]
a = K2 - 0.2; ph = AT['pharos']; [play(strings(C_(*c_), d + 0.8, 0.8, 0.9, 1900), s_, g, 0, 1.0) for c_, s_, d, g in ((('F2', 'C3', 'F3', 'A3', 'C4'), a, (ph - a) / 2, 0.060), (('G2', 'D3', 'G3', 'Bb3', 'D4'), a + (ph - a) / 2, (ph - a) / 2, 0.066), (('F2', 'C3', 'A3', 'C4', 'E4'), ph, 2.8, 0.085), (('G2', 'D3', 'G3', 'C4', 'D4'), ph + 2.8, z - ph - 2.8, 0.085))]; air(ph + 0.1, 0.56, [(1.5, 'A4'), (.5, 'C5'), (2, 'E5'), (1, 'G5'), (4, 'D5')], 0.062, horn, 0, -0.1, 1.1); hit(horn(m('C3'), 2.2, 0.4), E_['k2'] - 0.1, 0.030, 0.4, 1.8)
# forty-one million digits
a, z = AT['forty'], END['forty']; flow(a, z, ('Am7', 'F9'), 0.034, 'd', 0.036, 0.045, 0.035, 0.46, 1800, box, 12, 0.014); mi = w('k3', '41'); [play(ting(q, 2.0), mi + 0.05 * i, 0.045, 0.2 * i - 0.3, 1.0) for i, q in enumerate(C_('E6', 'A6', 'C7'))]; [hit(tick_(5200 + 500 * (i % 5), 0.02, i % 9), a + 0.055 * i, 0.012, 0.9 * math.sin(i * 0.7), 0.4) for i in range(int((z - a) / 0.055))]
# it isn't the last one
k4 = L['k4']; a = AT['end']; play(pad(C_('F2', 'C3', 'G3', 'A3'), k4 + 1.2 - a, 0.4, 0.6, 1300, 95), a, 0.034, 0, 1.0); t = E_['k4'] + 0.15; b = 0.50; BR = ((('C3', 'G3', 'C4', 'E4', 'G4'), 4), (('B2', 'D3', 'G3', 'B3', 'D4'), 4), (('F2', 'C3', 'F3', 'A3', 'C4', 'E4'), 4), (('G2', 'D3', 'G3', 'C4', 'D4'), 3)); u = t
for c_, n_ in BR: play(strings(C_(*c_), n_ * b + 0.7, 0.25, 0.7, 2800), u, 0.100, 0, 1.0); play(low(m(c_[0]) - (12 if m(c_[0]) > 46 else 0), 1.8), u, 0.12); u += n_ * b
air(t, b, T1 + [(1.5, 'A4'), (.5, 'C5'), (2, 'E5'), (1, 'F5'), (2, 'D5')], 0.080, horn, 0, -0.1, 1.0); air(t, b, T1 + [(1.5, 'A4'), (.5, 'C5'), (2, 'E5'), (1, 'F5'), (2, 'D5')], 0.032, flute, 12, 0.3, 1.0); play(strings(C_('C2', 'C3', 'G3', 'C4', 'E4', 'G4'), T.LENGTH - u - 0.4, 0.15, 1.8, 2600), u, 0.110, 0, 1.1); play(low(m('C2'), 3.0), u, 0.16); [play(horn(m(q), 2.0), u, 0.045, 0, 1.0) for q in ('C4', 'G4', 'C5')]
for i in range(40):          # a new lighthouse, and another, and another
    a = k4 + 0.9 + i * 0.24
    if a < T.LENGTH - 0.5: play(box(m('C5') + [0, 4, 7, 9, 12, 14, 16, 19][i % 8] + 2 * (i // 16), 1.8), a, 0.034, 0.7 * math.sin(i * 1.3), 1.2)
play(lamp(m('D6'), 2.2), T.LENGTH - 1.55, 0.055, 0.2, 1.6)          # and one more

# ---------------------------------------------------------------- the voices
def level(x, d): a = np.sort(np.abs(x))[int(len(x) * 0.6):]; return x * 10 ** (d / 20) / np.sqrt((a ** 2).mean())
def tin(x):
    """Tock's voice: a small round metal box, still easy to understand."""
    n = len(x); t = np.arange(n) / SR; d = np.zeros(n)
    for ms, g in ((2.3, 0.26), (3.7, 0.18), (6.1, 0.12)): k = int(ms * SR / 1000); d[k:] += g * x[:-k]
    return (x + filt(d, 500, 5200)) * (1 + 0.12 * np.sin(2 * np.pi * 62 * t)) * 0.90
HALL = ('h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'i1', 'i2', 'i3', 'i4', 'i5', 'i6', 'i7', 'i8', 'i9', 'e4', 'j2', 'j3')
for i, t in L.items():
    who = T.WHO[i]; x = filt(load(i), 85); x = tin(x) if who == 'tock' else x; x = level(x, -16.0 - (0.5 if who == 'tock' else 0)); x = np.tanh(x * 1.1) / 1.1; p = dict(tock=0.16, keeper=0.06, keepq=0.06).get(who, -0.06 if who != 'kit' else 0); add(voice, pan(x, p) / 0.85, t); add(vwet, x, t, 0.13 if i in HALL else 0.03); a, z = int((t - 0.08) * SR), int((t + len(x) / SR + 0.06) * SR); clean[max(0, a):z] = 1
    if abs(len(x) / SR - T.LEN[i]) > 0.12: print('length differs', i, len(x) / SR, T.LEN[i])
k = int(0.22 * SR); duck = fftconvolve(clean, np.hanning(k) / np.hanning(k).sum(), 'same'); big, room = hall(3.0), hall(1.6, 4200, 2); bed = 1.85 * (music * 1.05 + fx + reverb(wet, big) * 0.50); bed *= (1 - 0.45 * duck)[:, None]
quiet = np.ones(N)          # after each great flash, nothing at all
for a, z, lo in ((F + BE, L['i4'] - 0.9, 0.0), (T.AGAIN[0] + 0.45, L['i6'] - 0.05, 0.0), (T.AGAIN[1] + 0.45, L['i8'] - 0.5, 0.0)): quiet *= np.interp(tt, [a - 0.02, a + 0.02, z, z + 0.4], [1, lo, lo, 1])
keep = np.zeros((N, 2)); s_ = slice(int((F + 2.2) * SR), int((E_['i2'] + 1.0) * SR)); keep[s_] = fx[s_] * 1.85
th2 = L['i6'] + 0.25; bed = bed * quiet[:, None] + keep * (1 - quiet)[:, None]
mix = bed + voice + reverb(vwet, room) * 0.8; mix *= (np.minimum(1, tt / 0.15) * np.clip((T.LENGTH - tt) / 0.9, 0, 1) ** 1.2)[:, None]; pk = np.abs(mix).max(); mix = np.tanh(mix * 1.05 / max(1, pk ** 0.5)) if pk > 1 else mix
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); on = clean > 0.5; print('peak %.2f | under the voice: voice %.1f dB, everything else %.1f dB | between lines %.1f dB' % (pk, db(voice[on]), db(bed[on]), db(bed[~on])))
for nm, a in T.S: s_ = slice(int(a * SR), int(END[nm] * SR)); print('%-8s %.0f' % (nm, db(bed[s_])), end=' | ')
print(); print('worst line for the voice:', sorted((round(db(voice[int(L[i] * SR):int(E_[i] * SR)]) - db(bed[int(L[i] * SR):int(E_[i] * SR)]), 1), i) for i in L)[:8]); a = int((F + BE + 0.1) * SR); print('after the flash: %.0f dB' % db(mix[a:a + SR]))
with wave.open(os.path.join(T.ROOT, 'audio', 'mix.wav'), 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(mix, -1, 1) * 32700).astype('<i2').tobytes())

import captions
