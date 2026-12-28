"""Makes the soundtrack: the voices, a small prehistoric band (thumb piano, bone flute, hand drums, shaker) and the sounds, all placed by tools/timing.py and tools/plan.py.
Every pebble that lands makes a click; the white one rings. python tools/sound.py  ->  audio/mix.wav, out/film.srt"""
from band import *
import plan as PL
FF = imageio_ffmpeg.get_ffmpeg_exe(); tt = np.arange(N) / SR; w, nth, E_, AT, END = T.w, T.nth, T.E_, T.AT, T.ENDS; G = np.random.default_rng(12)
def load(i): raw = subprocess.run([FF, '-loglevel', 'error', '-i', os.path.join(T.ROOT, 'audio', i + '.wav'), '-af', 'atempo=%g' % T.tempo(i), '-ar', '48000', '-ac', '1', '-f', 's16le', '-'], capture_output=True, check=True).stdout; return np.frombuffer(raw, '<i2') / 32768

# ---------------------------------------------------------------- the band
_c = {}
def kal(q, d=1.5):
    """A thumb piano: a plucked tongue, with its two high overtones and the knock of the thumb."""
    if ('k', q, d) not in _c: n = int(d * SR); t = np.arange(n) / SR; f = hz(q); x = np.sin(2 * np.pi * f * t) * np.exp(-t * (2.6 + f / 700)) + 0.16 * np.sin(2 * np.pi * f * 2.01 * t) * np.exp(-t * 6) + 0.13 * np.sin(2 * np.pi * f * 5.42 * t) * np.exp(-t * 22) + 0.05 * np.sin(2 * np.pi * min(f * 9.1, 15000) * t) * np.exp(-t * 60); x[:int(0.006 * SR)] += filt(np.random.default_rng(q).normal(size=int(0.006 * SR)), 300, 2500) * 0.25; _c[('k', q, d)] = x * env(n, 0.0012, 0.15) * 0.8
    return _c[('k', q, d)]
def bone_flute(q, d, seed=0, scoop=0.6):
    """A flute made of a bone: breathy, and it slides up into its notes."""
    n = int(d * SR); t = np.arange(n) / SR; u = t / d; b = -scoop * np.exp(-t * 16); v = 0.0065 * np.sin(2 * np.pi * 4.9 * t) * np.clip((t - 0.3) / 0.5, 0, 1); f = hz(q + b) * (1 + v); ph = 2 * np.pi * np.cumsum(f) / SR; r = np.random.default_rng(seed + q); br = filt(r.normal(size=n), hz(q) * 0.9, min(9000, hz(q) * 3.0)) * 0.10 + filt(r.normal(size=n), 1800, 7000) * 0.022; return (np.sin(ph) + 0.30 * np.sin(2 * ph) + 0.06 * np.sin(3 * ph) + br * (1 + 1.2 * np.exp(-t * 12))) * env(n, 0.06, min(0.35, d * 0.4)) * 0.42
def pad(notes, d, a=1.2, r=1.4, bright=1500, seed=0):
    import hashlib; kf = os.path.join(T.ROOT, 'cache', 'pads', hashlib.md5(repr((notes, round(d, 4), a, r, bright, seed)).encode()).hexdigest() + '.npy')          # worked out once, then kept
    if os.path.exists(kf): return np.load(kf)
    x = _pad(notes, d, a, r, bright, seed); os.makedirs(os.path.dirname(kf), exist_ok=True); np.save(kf, x.astype(np.float32)); return x
def _pad(notes, d, a, r, bright, seed):
    n = int(d * SR); t = np.arange(n) / SR; out = np.zeros((n, 2)); g = np.random.default_rng(seed + len(notes))
    for q in notes:
        for i in range(3):
            f = hz(q + g.normal(0, 0.05)); ph = 2 * np.pi * f * t + 0.9 * np.sin(2 * np.pi * g.uniform(0.15, 0.35) * t + g.uniform(0, 6)) + g.uniform(0, 6); out += pan(sum(np.sin(k * ph) / k ** 1.45 for k in range(1, min(6, int(5000 / f)) + 1)), g.uniform(-0.8, 0.8)) * 0.3
    return filt(out, 80, bright) * env(n, min(a, d * 0.4), min(r, d * 0.45), 1.3)[:, None] / len(notes) ** 0.6
def drum(kind, seed=0):
    k = ('d', kind, seed % 3)
    if k not in _c:
        g = np.random.default_rng(seed % 3)
        if kind == 'bass': n = int(0.5 * SR); t = np.arange(n) / SR; x = np.sin(2 * np.pi * (62 * t + 1.6 * (1 - np.exp(-t * 30)))) * np.exp(-t * 9) + filt(g.normal(size=n), 60, 500) * np.exp(-t * 60) * 0.3
        elif kind == 'tone': n = int(0.28 * SR); t = np.arange(n) / SR; x = 0.8 * np.sin(2 * np.pi * (196 * t + 0.5 * (1 - np.exp(-t * 60)))) * np.exp(-t * 18) + 0.35 * np.sin(2 * np.pi * 312 * t) * np.exp(-t * 26) + filt(g.normal(size=n), 300, 2500) * np.exp(-t * 90) * 0.35
        elif kind == 'slap': n = int(0.14 * SR); t = np.arange(n) / SR; x = filt(g.normal(size=n), 900, 6000) * np.exp(-t * 55) * 0.6 + 0.3 * np.sin(2 * np.pi * 420 * t) * np.exp(-t * 45)
        else: n = int(0.09 * SR); t = np.arange(n) / SR; x = filt(g.normal(size=n), 4200, 12000) * np.sin(np.pi * np.clip(t / 0.09, 0, 1)) ** 1.6 * 0.5          # seeds in a gourd
        _c[k] = x * env(n, 0.001, 0.03)
    return _c[k]
CH.update({k: [m(x) for x in v] for k, v in dict(C=('C3', 'G3', 'C4', 'E4', 'G4', 'C5'), F9=('F2', 'C3', 'A3', 'C4', 'G4', 'C5'), Am7=('A2', 'E3', 'G3', 'C4', 'E4', 'G4'), Em7=('E2', 'B2', 'G3', 'D4', 'E4', 'B4'), Gs=('G2', 'D3', 'G3', 'C4', 'D4', 'G4'), G6=('G2', 'D3', 'G3', 'B3', 'E4', 'G4'), Dm7=('D3', 'A3', 'C4', 'F4', 'A4', 'D5'), Fl=('F2', 'C3', 'F3', 'A3', 'E4', 'A4')).items()})
PAT = dict(a=(0, 2, 1, 3, 2, 1, 3, 2), b=(0, 9, 2, 9, 1, 9, 3, 2), c=(3, 9, 9, 2, 9, 9, 1, 9), d=(0, 1, 2, 3, 4, 3, 2, 1)); DR = {0: '', 1: 'b...t...b...t.t.', 2: 'b..tb.t.b..tb.ts', 3: 'b..tb.tsb.tts.tt'}
def groove(t0, t1, chs, k=0.075, pat='a', dr=0, dg=0.10, sh=0.0, pd=0.0, bs=0.0, beat=0.5, bright=1500, end=False, up=12):
    """Bars of four that fill the time exactly. chs: a chord for every bar, repeated. Returns the length of a beat."""
    nb = max(1, round((t1 - t0) / (4 * beat))); B = (t1 - t0) / nb; b = B / 4
    for i in range(nb):
        n = CH[chs[i % len(chs)]]; t = t0 + i * B
        for j, p in enumerate(PAT[pat]):
            if p < 9 and k: play(kal(n[1 + p] + up, 1.4), t + j * b / 2 + G.normal(0, 0.004), k * (1.0 if j % 4 == 0 else 0.68) * G.uniform(0.85, 1.1), 0.35 * ((-1) ** j), 0.45)
        if pd: play(pad(n[1:5], B + 1.2, 0.6, 1.0, bright, i), t - 0.25, pd, 0, 0.7)
        if bs: play(kal(n[0] + (12 if n[0] < 40 else 0), 1.6), t, bs, 0, 0.25); play(kal(n[0] + (12 if n[0] < 40 else 0) + 7, 1.2), t + 2.5 * b, bs * 0.6, 0, 0.25)
        for j, c in enumerate(DR[dr]):
            if c != '.': play(drum(dict(b='bass', t='tone', s='slap')[c], i * 16 + j), t + j * b / 4 + G.normal(0, 0.003), dg * dict(b=1.15, t=0.55, s=0.40)[c] * G.uniform(0.85, 1.1), dict(b=0, t=-0.25, s=0.25)[c], 0.25)
        if sh: [play(drum('seed', j), t + j * b / 2, sh * (1.0 if j % 2 else 0.55), 0.4, 0.2) for j in range(8)]
    return b
def air(t, b, notes, g, up=0, ins='fl', p=0.15, w_=0.9, stop=9e9):
    """A tune: (beats, note or None), one after another."""
    for bt, q in notes:
        if t >= stop: break
        if q: x = bone_flute(m(q) + up, min(bt * b * 0.98 + 0.05, stop - t + 0.2), int(t * 7)) if ins == 'fl' else kal(m(q) + up, 1.8); play(x, t, g, p, w_)
        t += bt * b
    return t
A1 = [(1, 'E5'), (.5, 'G5'), (.5, 'A5'), (1, 'G5'), (1, 'E5')]; A2 = [(1, 'C5'), (.5, 'D5'), (.5, 'E5'), (2, 'A4')]; A3 = [(1, 'A4'), (.5, 'C5'), (.5, 'D5'), (1, 'C5'), (1, 'A4')]; A4 = [(.5, 'G4'), (.5, 'A4'), (.5, 'D5'), (.5, 'E5'), (1, 'D5'), (1, 'G5')]; A5 = [(.5, 'G4'), (.5, 'A4'), (.5, 'D5'), (.5, 'E5'), (1, 'C5'), (1, 'C6')]          # the last note of each is one more than you expect
THEME, CLOSE, CS = A1 + A2 + A3 + A4, A1 + A2 + A3 + A5, ('C', 'Am7', 'F9', 'Gs')

# ---------------------------------------------------------------- noises
def click(seed, f=None):
    """Stone on stone."""
    k = ('c', seed % 24)
    if k not in _c: g = np.random.default_rng(seed % 24); n = int(0.07 * SR); t = np.arange(n) / SR; f0 = g.uniform(1500, 2700); _c[k] = (sum(a * np.sin(2 * np.pi * f0 * r_ * t + g.uniform(0, 6)) * np.exp(-t * d) for a, r_, d in ((1, 1, 95), (0.7, 1.72, 130), (0.4, 2.63, 180))) + filt(g.normal(size=n), 700, 6000) * np.exp(-t * 260) * 1.0) * env(n, 0.0005, 0.02) * 0.45
    return _c[k]
def ting(q=91, d=2.2): n = int(d * SR); t = np.arange(n) / SR; f = hz(q); x = sum(a * np.sin(2 * np.pi * f * r_ * t) * np.exp(-t * k) for a, r_, k in ((1, 1, 2.4), (0.35, 2.76, 5.5), (0.16, 5.4, 10), (0.25, 0.5, 4))) * env(n, 0.001, 0.2) * 0.42; c = click(5); x[:len(c)] += c * 0.9; return x
def rain(t0, d, n, g, seed=0, sp=1.0):
    r_ = np.random.default_rng(seed); u = r_.beta(2, 2, n) * d
    for i, a in enumerate(u): hit(click(int(r_.integers(24))), t0 + a, g * r_.uniform(0.3, 1.0), r_.uniform(-sp, sp), 0.8)
def scrape(d, seed=0): n = int(d * SR); t = np.arange(n) / SR; g = np.random.default_rng(seed); return filt(g.normal(size=n), 1400, 5200) * (0.55 + 0.45 * np.sin(2 * np.pi * 46 * t)) * np.sin(np.pi * t / d) ** 0.7 * 0.5
def pat_(seed): n = int(0.09 * SR); t = np.arange(n) / SR; return filt(np.random.default_rng(seed).normal(size=n), 120, 1100) * np.exp(-t * 48) * 0.8
def bed_(t0, t1, x, g, fade=0.8): n = int((t1 - t0) * SR); y = np.resize(x, (n,) + x.shape[1:]) * env(n, min(fade, (t1 - t0) / 3), min(fade, (t1 - t0) / 3))[(slice(None),) + (None,) * (x.ndim - 1)]; hit(y, t0, g, 0, 0.0)
def waves(d=24.0):
    n = int(d * SR); t = np.arange(n) / SR; g = np.random.default_rng(31); a = 0.30 + 0.70 * np.clip(np.sin(2 * np.pi * t / 4.8), 0, 1) ** 1.6 * (0.8 + 0.2 * np.sin(2 * np.pi * t / 12)); return np.stack([filt(g.normal(size=n), 180, 1700) * np.roll(a, k) for k in (0, 9000)], 1)
def crickets(d=12.0):
    n = int(d * SR); t = np.arange(n) / SR; o = np.zeros((n, 2))
    for i, (f, r_, q, p) in enumerate(((4300, 2.0, 21, -0.7), (4750, 1.5, 24, 0.6), (3900, 1.0, 18, 0.1))): u = (t * r_ + i * 0.37) % 1; o += pan(np.sin(2 * np.pi * f * t) * np.clip(np.sin(2 * np.pi * q * t), 0, 1) ** 1.5 * (u < 0.5) * np.sin(np.pi * np.clip(u / 0.5, 0, 1)), p) * (0.5, 0.35, 0.25)[i]
    return o
def crackle(d=14.0):
    n = int(d * SR); g = np.random.default_rng(33); x = filt(g.normal(size=n), 90, 700) * 0.35 * (0.8 + 0.2 * np.sin(2 * np.pi * np.arange(n) / SR * 1.0 / d * 9)); o = np.stack([x, np.roll(x, 5000)], 1)
    for _ in range(int(d * 9)): k = int(g.uniform(0.002, 0.012) * SR); a = int(g.integers(0, n - 900)); y = filt(g.normal(size=k + 300), 900, 7000) * np.exp(-np.arange(k + 300) / (0.0016 * SR)); o[a:a + len(y)] += pan(y, g.uniform(-0.5, 0.5)) * g.pareto(2.2) * 0.55
    return np.clip(o, -2.5, 2.5)
def honk(d, f0, f1, seed=0): n = int(d * SR); t = np.arange(n) / SR; f = np.linspace(f0, f1, n) * (1 + 0.05 * np.sin(2 * np.pi * 11 * t)); ph = 2 * np.pi * np.cumsum(f) / SR; x = sum(np.sin(k * ph) / k ** 0.8 for k in range(1, 12)); return filt(x * (0.75 + 0.25 * np.sin(2 * np.pi * 27 * t)) + filt(np.random.default_rng(seed).normal(size=n), 100, 900) * 0.4, 50, 900) * env(n, 0.06, 0.18) * 0.35
def chirp(seed, t, g, p=0.0): x = bird(seed); hit(x / np.abs(x).max(), t, g, p, 0.7)
def steps(t0, t1, g=0.05, p=0.4, rate=4.8): [hit(pat_(i), t, g, p, 0.15) for i, t in enumerate(np.arange(t0, t1, 1 / rate))]

# ---------------------------------------------------------------- the lake, the birds, the night
lake, cr, fr = waves(), crickets(), crackle(); DAY = [(0.0, AT['fire'], 0.030), (AT['fire'], AT['pick'], 0.010), (AT['pick'], AT['lie'], 0.026), (AT['lie'], AT['allbone'] + 1, 0.012), (AT['nolast'], AT['wake'], 0.010), (AT['wake'], AT['years'] + 1, 0.022), (AT['years'], AT['dig'], 0.026), (AT['dig'], AT['museum'], 0.012), (AT['yours'], AT['last'], 0.018), (AT['last'], T.LENGTH, 0.026)]
[bed_(a - 0.4 if a else a, b + 0.4, lake, g) for a, b, g in DAY]; [bed_(a, b, cr, g) for a, b, g in ((0, AT['girl'] - 3, 0.010), (AT['fire'], AT['pick'], 0.014), (AT['lie'], AT['allbone'] + 1.5, 0.014), (AT['nolast'], AT['wake'], 0.010), (AT['last'] + 1.5, T.LENGTH, 0.013))]
bed_(AT['fire'], AT['pick'] - 0.2, fr, 0.052); bed_(AT['wake'], AT['show'] + 0.4, fr, 0.026); bed_(AT['show'], AT['show'] + 2.6, fr, 0.014); bed_(AT['years'], w('m1', 'out') + 0.5, fr, 0.034); bed_(AT['euclid'], AT['yours'], fr, 0.010)
BIRDS = [(7.6, 3), (9.2, 8), (13.6, 5), (17.0, 12), (21.4, 8), (30.6, 3), (35.6, 14), (47.8, 5), (58.4, 8), (70.6, 3), (79.0, 14), (95.4, 8), (103.0, 5), (110.4, 3), (149.4, 3), (155.0, 8), (162.3, 5), (170.2, 14), (184.6, 3), (196.0, 12), (207.4, 5), (235.4, 12), (255.7, 14), (265.5, 8), (278.8, 3), (287.8, 5), (360.8, 3), (365.2, 8), (370.8, 5), (377.8, 14), (386.4, 3), (402.4, 8), (439.8, 3), (447.4, 5)]
[chirp(s_, t, 0.020, ((i * 0.37) % 1.4) - 0.7) for i, (t, s_) in enumerate(BIRDS)]

# ---------------------------------------------------------------- every pebble
r_ = np.random.default_rng(5)
for name, f in PL.DANCES.items():
    if name == 'tau': continue
    d = f(); q = [88, 91, 93, 96]
    for t, x, k in d.hits:
        if t > END[name] + (6 if name == 'twelve' else 0.3): continue
        if k == 'w': hit(ting(91), t, 0.105, x * 0.8, 0.8)
        elif k == 'k': hit(scrape(0.35, int(t)), t - 0.25, 0.05, x, 0.3); hit(click(3), t, 0.10, x, 0.3)
        else: hit(click(int(r_.integers(24))), t, 0.080 * r_.uniform(0.6, 1.0) * min(1, (14 / max(14, len(d.hits))) ** 0.35 + 0.15), np.clip(x, -0.8, 0.8), 0.25)
for i in range(3): hit(ting(91), nth('f6', 'one', i) + 0.02, 0.080, -0.1 * i, 0.8); hit(ting(91), nth('i5', 'one', i) - 0.02, 0.085, 0, 1.2)          # one left over, one left over, one left over
hit(ting(91), nth('b5', 'one', 0), 0.05, 0.3, 0.8); hit(ting(91), nth('b5', 'one', 1), 0.05, 0.3, 0.8); hit(ting(91), nth('j2', 'one', 0) - 0.02, 0.08, 0.4, 1.1)
hit(ting(91), AT['proud'] + (w('c4', 'People') - 0.2 - AT['proud']) + 1.25, 0.07, 0.05, 0.6); hit(click(9), L['a3'] - 3.3, 0.05, 0.1, 0.3)
t0, t1 = AT['far'] + 0.3, w('d2', 'rectangle') + 0.3; ti = t0 + 0.5 + (t1 - t0 - 1.0) * (np.arange(13) / 12) ** 0.85; [rain(t, 0.55, 26, 0.050, 60 + i, 0.6) for i, t in enumerate(ti)]
t0, j = AT['line127'], L['d5']; u = np.linspace(0, 1, 2000); s_ = u * u * (3 - 2 * u); hx = np.minimum(1, s_ * 1.18 + 0.12); [hit(click(i), t0 + (j - 0.25 - t0) * float(np.interp(i / 126, hx, u)) + 0.05, 0.055, 0.5 * i / 126 - 0.1, 0.4) for i in range(14, 127)]
[steps(a, a + 0.55, 0.05, p) for a, p in ((L['b3'] - 0.75, 0.6), (w('c4', 'People') - 0.2, 0.6), (AT['spoiled'] + 0.72, -0.5))]

# ---------------------------------------------------------------- hands, hippo, fire, ash
def cuts(groups, words, sd):
    for i, a in enumerate(words):
        z = words[i + 1] - 0.12 if i + 1 < len(words) else a + min(1.3, 0.25 + 0.07 * groups[i]); d = min(z - a, 0.25 + 0.085 * groups[i]); [hit(scrape(min(0.11, d / groups[i] * 0.9), sd + i * 20 + k), a - 0.12 + d * k / groups[i], 0.060, -0.2 + 0.15 * i, 0.25) for k in range(groups[i])]
cuts((2, 3, 5, 7), [w('c3', x) for x in ('two', 'three', 'five', 'seven')], 1); cuts((11, 13, 17, 19), [w('l1', x) for x in ('11', '13', '17', '19')], 200)
tk = w('a4', 'kept'); hit(splash_(1.2, 3, 200, 3000), AT['fishers'] + 1.7, 0.030, 0.4, 0.3); hit(honk(0.9, 92, 70, 1), tk + 0.35, 0.090, 0.45, 0.5); [hit(honk(0.22, 84 - 4 * i, 74 - 4 * i, 2 + i), tk + 1.40 + 0.30 * i, 0.070, 0.45, 0.5) for i in range(3)]; [hit(splash_(0.7, 5 + i, 300, 4200), tk + 0.6 + 0.42 * i, 0.034, 0.1, 0.2) for i in range(4)]; hit(splash_(1.4, 11, 200, 3200), tk + 2.7, 0.040, 0.4, 0.3)
q0 = w('l2', 'white') + 0.15; hit(knock(900, 0.08, 4), q0, 0.08, -0.1, 0.3); hit(ting(96), q0 + 0.03, 0.050, -0.1, 0.9); hit(ting(91), E_['l3'] + 0.10, 0.080, -0.1, 1.0)
v = w('m1', 'volcano'); n = int(7.5 * SR); x = filt(np.random.default_rng(40).normal(size=n), 28, 130, 3) * env(n, 0.5, 5.0, 1.5) * 1.6; hit(np.stack([x, np.roll(x, 700)], 1), v - 0.25, 0.30, 0, 0.3); hit(swish(1.2, 900, 250, 3), w('m1', 'out') - 0.2, 0.030, 0.1, 0.4); hit(np.stack([noise(6.0, 250, 1100, 41), noise(6.0, 250, 1100, 42)], 1) * env(int(6.0 * SR), 2.2, 2.4)[:, None], w('m1', '20') - 1.6, 0.030, 0, 0.5)
for i in range(11): a = AT['dig'] + 0.05 + 0.436 * i; hit(scrape(0.34, 300 + i) if a < AT['dig'] + 4.4 else np.zeros(9), a, 0.045, 0.3 * (-1) ** i, 0.2)
hit(ting(84), AT['dig'] + 4.9, 0.030, 0, 1.0)

# ---------------------------------------------------------------- the score
C_ = lambda *a: [m(x) for x in a]
# stars, and dawn
play(pad(C_('A2', 'E3', 'A3', 'C4', 'E4'), 7.0, 2.0, 2.4, 1100), 0.0, 0.060, 0, 0.9); play(pad(C_('F2', 'C3', 'A3', 'C4', 'G4'), 4.2, 1.6, 1.8, 1600, 3), 5.6, 0.060, 0, 0.9); play(pad(C_('C3', 'G3', 'C4', 'E4', 'G4'), 4.4, 1.4, 1.6, 2000, 5), 8.7, 0.062, 0, 0.9)
air(1.1, 0.62, [(2, 'A4'), (1, 'C5'), (1, 'D5'), (3.4, 'E5')], 0.060); [play(kal(m(q), 2.4), 0.6 + 0.55 * i, 0.030, 0.6 * (-1) ** i, 1.0) for i, q in enumerate(('A5', 'E6', 'C6', 'G6', 'E6', 'A6', 'G6', 'C7'))]
# the girl and her people
b = groove(AT['girl'], AT['fishers'], CS, 0.058, 'a', 0, 0, 0.020, 0.026, 0.050, 0.5); air(AT['girl'], b, THEME, 0.042, 0, 'fl', 0.2)
b = groove(AT['fishers'], AT['twelve'], CS, 0.056, 'a', 1, 0.075, 0.026, 0.026, 0.055, 0.5); air(AT['fishers'], b, A1 + A2, 0.040, 0, 'fl', 0.2)
b = groove(AT['twelve'], L['b3'] - 0.55, CS, 0.058, 'b', 0, 0, 0.020, 0.0, 0.050, 0.46); air(AT['twelve'], b, THEME, 0.060, 0, 'k', -0.2, 0.6, w('b2', 0) - 0.1)
play(kal(m('C6')), w('b2', 'Lovely') + 0.1, 0.05, 0, 0.8); play(kal(m('E6')), w('b2', 'Lovely') + 0.18, 0.05, 0.2, 0.8); play(kal(m('G6')), w('b2', 'Lovely') + 0.26, 0.05, 0.3, 0.8)
b = groove(E_['b3'] + 0.65, AT['thirteen'], ('F9', 'Gs', 'C'), 0.060, 'a', 2, 0.075, 0.030, 0, 0.055, 0.46)
b = groove(AT['thirteen'], AT['stubborn'], ('Am7', 'F9', 'C', 'Gs'), 0.046, 'b', 0, 0, 0.018, 0.022, 0.040, 0.5)
b = groove(AT['stubborn'], AT['row'], ('C', 'F9', 'Gs', 'C'), 0.056, 'a', 1, 0.080, 0.026, 0.026, 0.055, 0.5); air(w('b6', 'stubborn') + 0.6, b, [(.5, 'E5'), (.5, 'E5'), (.5, 'G5'), (.5, 'E5'), (1, 'C5')], 0.034, 0, 'fl', 0.2)
b = groove(AT['row'], w('c2', 0) - 0.2, ('C', 'Am7', 'F9', 'Gs'), 0.050, 'b', 1, 0.065, 0.024, 0.0, 0.048, 0.5)
for x, j in (('Two', 0), ('Three', 0), ('Five', 0), ('Seven', 0)): t = nth('c1', x, j); play(drum('bass'), t + 0.02, 0.10, 0, 0.3); play(kal(m('C5') + dict(Two=0, Three=2, Five=4, Seven=7)[x] + 12), t + 0.30, 0.055, 0.1, 0.9)
b = groove(AT['bone1'], AT['proud'], ('F9', 'C', 'Am7', 'Gs'), 0.046, 'b', 0, 0, 0.018, 0.026, 0.042, 0.5)
b = groove(AT['proud'], AT['far'], ('C', 'F9', 'C'), 0.058, 'a', 1, 0.075, 0.026, 0.026, 0.055, 0.5); air(AT['proud'], b, A1 + A5, 0.036, 0, 'fl', 0.2)
# farther and farther
b = groove(AT['far'], AT['alone'], ('Am', 'F9', 'Am', 'Em7', 'F9', 'Gs'), 0.050, 'd', 1, 0.070, 0.024, 0.030, 0.050, 0.48, 1300); play(pad(C_('A2', 'E3', 'A3', 'C4'), 5.0, 0.8, 1.8, 900), AT['alone'] - 0.2, 0.055, 0, 1.0); air(AT['alone'] + 0.15, 0.6, [(1, 'E5'), (1, 'D5'), (1, 'C5'), (2.4, 'A4')], 0.050, 0, 'fl', 0.1, 1.2, L['d4'] - 0.1)
u = AT['line127'] + 0.2; [play(drum('tone' if i % 4 else 'bass', i), u + (j - u) * (i / 20) ** 0.92, 0.035 + 0.055 * i / 20, 0.2 * (-1) ** i, 0.3) for i, j in ((i, L['d5'] - 0.05) for i in range(20))]
j = L['d5']; [play(drum('bass', i), j + 0.45 * i, 0.15, 0, 0.3) for i in range(3)]; [play(kal(q, 1.8), j + 0.05 * i, 0.070, 0.2 * i - 0.4, 0.8) for i, q in enumerate(C_('C5', 'E5', 'G5', 'C6', 'E6'))]; air(j + 0.35, 0.28, [(1, 'G5'), (1, 'A5'), (3, 'C6')], 0.040); play(pad(C_('C3', 'G3', 'C4', 'E4', 'G4'), 2.6, 0.1, 1.6, 2200), j, 0.065, 0, 0.9)
# by the fire
for i, (c, t) in enumerate(zip((('A2', 'E3', 'G3', 'C4'), ('F2', 'C3', 'A3', 'E4'), ('D3', 'A3', 'C4', 'F4'), ('E2', 'B2', 'G3', 'D4'), ('A2', 'E3', 'A3', 'C4')), (AT['fire'] + 0.5, L['e2'] - 0.3, L['e3'], w('e3', 'even') - 0.2, L['e4'] - 0.2))): play(pad(C_(*c), 6.0, 1.2, 2.2, 1000, i), t, 0.046, 0, 0.9)
air(AT['fire'] + 0.2, 0.55, [(1.5, 'A4'), (.5, 'C5'), (2, 'D5'), (1, 'C5'), (2.5, 'A4')], 0.036, 0, 'fl', 0.3, 1.2); [play(kal(m(q), 2.2), L['e4'] + 0.9 * i, 0.034, 0.3 * (-1) ** i, 0.9) for i, q in enumerate(('A4', 'E5', 'C5', 'D5'))]
t = L['e5'] + 0.5; play(pad(C_('F2', 'C3', 'A3', 'C4', 'G4'), 2.6, 0.7, 1.2, 1700, 7), t, 0.062, 0, 0.9); play(pad(C_('C3', 'G3', 'C4', 'E4', 'G4'), 2.4, 0.5, 1.2, 2200, 8), t + 1.55, 0.066, 0, 0.9); [play(kal(m(q), 2.4), t + 0.9 + 0.22 * i, 0.036, 0.4 * (-1) ** i, 1.0) for i, q in enumerate(('C5', 'G5', 'C6', 'E6', 'G6', 'C7'))]
# three stubborn numbers
b = groove(AT['pick'] + 0.3, AT['share'], CS, 0.054, 'b', 0, 0, 0.020, 0.022, 0.048, 0.48); air(AT['pick'] + 0.3, b, THEME, 0.050, 0, 'k', -0.2, 0.6, w('f1', 'just') - 0.2)
# a pile for all three: a rectangle down, a pebble away; every pebble Tau is given is one note higher, and the last one is home
b = groove(AT['share'], L['q3'] - 0.10, ('F9', 'C', 'Dm7', 'Gs'), 0.050, 'b', 1, 0.055, 0.020, 0.020, 0.044, 0.48); [play(kal(q, 1.6), E_['q3'] - 0.25 + 0.10 * k, 0.040, 0.2 * k - 0.2, 0.8) for k, q in enumerate(C_('G4', 'C5', 'E5'))]
b = groove(AT['count'], w('q6', 'line') - 0.25, ('Am7', 'F9', 'C', 'Gs'), 0.044, 'a', 2, 0.066, 0.026, 0.020, 0.044, 0.45); [play(kal(m(q), 2.2), t + 0.05, 0.062, -0.35, 0.9) for q, t in zip(('E5', 'G5', 'C6'), PL.GIVEN)]
play(pad(C_('F2', 'C3', 'G3', 'A3', 'C4'), 3.0, 0.6, 1.2, 1300), w('q6', 'line') - 0.35, 0.046, 0, 0.9); [play(kal(m(q), 2.2), w('q6', 'done') + 0.05 + 0.09 * k, 0.046, 0.2 * k - 0.3, 1.0) for k, q in enumerate(('C5', 'E5', 'G5', 'C6'))]
[play(kal(q, 1.8), nth('q7', 'ten', i) + 0.02, 0.055, (-0.4, 0, 0.4)[i], 0.9) for i in range(3) for q in C_('C5', 'G5')]; b = groove(w('q7', 'three') - 0.12, AT['thirty'], ('F9', 'Gs', 'C'), 0.048, 'b', 1, 0.055, 0.020, 0.022, 0.046, 0.5); play(pad(C_('D3', 'A3', 'C4', 'F4'), 3.6, 1.0, 1.0, 1100, 44), L['q7'] + 2.7, 0.036, 0, 0.9)
b = groove(AT['thirty'], AT['spoiled'] - 0.15, ('C', 'F9', 'C', 'Gs', 'Am7', 'F9'), 0.054, 'a', 1, 0.070, 0.026, 0.024, 0.052, 0.48)
for i, l_ in enumerate(('r1', 'r2', 'r3')): t = w(l_, 'perfect'); [play(kal(q + (0, 2, 4)[i], 1.8), t + 0.04 * k, 0.052, 0.2 * k - 0.2, 0.9) for k, q in enumerate(C_('G5', 'C6', 'E6'))]
[play(kal(m(q), 0.8), AT['spoiled'] + d, 0.050, -0.3, 0.4) for q, d in (('G4', 0.18), ('G4', 0.40), ('A4', 0.62))]          # Tau has an idea
hit(slide(700, 260, 0.55, 0.02), L['f4'] + 0.62, 0.030, -0.2, 0.5)
b = groove(AT['spoil3'], w('f6', 'the') - 0.4 if False else nth('f6', 'one', 2) + 1.3, ('Am7', 'F9', 'Dm7', 'Em7'), 0.044, 'c', 1, 0.050, 0.016, 0.020, 0.040, 0.5)
play(pad(C_('A2', 'E3', 'A3', 'D4'), 3.4, 1.2, 1.4, 900), w('f6', 'white') - 0.9, 0.040, 0, 1.0)
# they each want a whole row more, and get one pebble
[play(pad(C_(*c), 2.6, 0.5, 1.1, 1000, 40 + i), t, 0.040, 0, 0.9) for i, (c, t) in enumerate(((('A2', 'E3', 'C4'), AT['wanted']), (('D3', 'A3', 'F4'), nth('f8', 'three', 0) - 0.3), (('F2', 'C3', 'A3', 'E4'), nth('f8', 'five', 0) - 0.3), (('G2', 'D3', 'G3', 'C4'), w('f8', 'and') - 0.2)))]
for i, (k, a) in enumerate(((2, nth('f8', 'two', 1)), (3, nth('f8', 'three', 1)), (5, nth('f8', 'five', 1)))): [play(kal(m('C5') + (0, 2, 4, 7, 9)[j], 1.2), a - 0.05 + 0.07 * j, 0.034, 0.15 * j - 0.3, 0.7) for j in range(k)]
hit(ting(91), w('f8', 'one') + 0.02, 0.085, -0.1, 0.9)
# her mouth: only a heartbeat
t = AT['mouth'] + 0.7; [(play(drum('bass', i), t + 0.95 * i, 0.075, 0, 0.3), play(drum('bass', i + 1), t + 0.95 * i + 0.22, 0.045, 0, 0.3)) for i in range(6)]; [play(kal(m(q), 2.6), w('f7', 'slowly') + 0.42 * i, 0.028 + 0.004 * i, 0.4 * (-1) ** i, 1.2) for i, q in enumerate(('A5', 'C6', 'D6', 'E6', 'G6', 'A6', 'C7'))]
play(pad(C_('F2', 'C3', 'G3', 'A3', 'C4', 'E4'), 5.2, 1.8, 1.4, 1300), AT['thirtyone'] - 0.6, 0.052, 0, 1.0); play(pad(C_('G2', 'D3', 'G3', 'C4', 'D4'), 4.4, 1.2, 0.8, 1500), w('g1', 'Two') + 0.2, 0.052, 0, 1.0); [play(kal(m(q), 2.2), L['g1'] + 0.55 * i, 0.034, 0.35 * (-1) ** i, 1.0) for i, q in enumerate(('C5', 'E5', 'G5', 'C6', 'G5', 'E5', 'D5', 'G5', 'C6', 'D6', 'G6'))]
t = L['g2']; b = groove(t, AT['fifteen'], ('C', 'F9', 'C'), 0.060, 'a', 3, 0.100, 0.034, 0.040, 0.060, 0.46, 2000); air(t, b, A1 + A5, 0.040); play(drum('bass'), t, 0.16)
# two and seven
b = groove(AT['fifteen'], L['h2'] - 0.35, ('Am7', 'F9'), 0.050, 'b', 0, 0, 0.018, 0.020, 0.044, 0.48); b = groove(L['h3'], AT['thin'], ('C', 'Am7', 'F9', 'Gs', 'C'), 0.044, 'b', 0, 0, 0.018, 0.022, 0.042, 0.5); [play(kal(q, 1.8), w('h3', 'stubborn') - 0.05 + 0.06 * k, 0.045, 0, 0.9) for k, q in enumerate(C_('C5', 'E5', 'G5'))]
b = groove(AT['thin'], L['h5'] - 0.2, ('F9', 'C', 'Dm7', 'Am7', 'F9', 'Gs'), 0.040, 'c', 0, 0, 0.016, 0.024, 0.036, 0.52); b = groove(L['h5'] - 0.2, AT['lie'] - 0.1, ('F9', 'Gs', 'C'), 0.052, 'a', 1, 0.070, 0.024, 0.026, 0.050, 0.5); air(E_['h5'] - 1.0, 0.5, [(.5, 'D5'), (.5, 'E5'), (2, 'C5')], 0.030)
# as big as the sky
SKYC = [('A2', 'E3', 'A3', 'B3', 'E4'), ('F2', 'C3', 'G3', 'A3', 'E4'), ('C3', 'G3', 'D4', 'E4', 'G4'), ('G2', 'D3', 'A3', 'B3', 'D4')]
TS = [AT['lie'] + 0.4, w('i1', 'thought') - 0.3, L['i2'] - 0.2, w('i2', 'All') - 0.2, AT['pile'], w('i3', 'pile') + 0.6, nth('i3', 'rows', 0) - 0.4]
for i, t in enumerate(TS): z = (TS + [w('i3', 'Perfect') - 0.1])[i + 1]; play(pad(C_(*SKYC[i % 4]), z - t + 1.6, 1.2, 1.6, 1100 + 170 * i, 20 + i), t, 0.044 + 0.005 * i, 0, 1.1); [play(kal(m(q) + 12, 2.6), t + 0.5 * k, 0.020 + 0.002 * i, 0.6 * (-1) ** k, 1.3) for k, q in enumerate((SKYC[i % 4][2:] * 4)[:int((z - t) / 0.5)])]
t = w('i3', 'Perfect') - 0.02; play(pad(C_('C2', 'C3', 'G3', 'C4', 'E4', 'G4', 'C5'), 2.4, 0.08, 1.4, 2600, 40), t, 0.085, 0, 1.2); [play(bell(q, 2.6), t + 0.05 * k, 0.030, 0.2 * k - 0.4, 1.2) for k, q in enumerate(C_('C6', 'E6', 'G6', 'C7'))]
rain(AT['pile'] + 0.3, 3.4, 150, 0.030, 1); [rain(t, d, 110, 0.034, i + 2) for i, (t, d) in enumerate(((nth('i3', 'rows', 0) - 0.4, 1.5), (nth('i3', 'rows', 1) - 0.4, 1.1), (w('i3', 'even') - 0.1, 1.5)))]
hit(ting(91, 3.5), L['i4'] + 0.25, 0.125, 0, 1.6)
OV = [nth('i5', 'rows', 0), nth('i5', 'rows', 1), w('i5', 'Five'), w('i5', 'seven'), w('i5', '11'), w('i5', 'all')]; [rain(t - 0.3, 0.9, 60, 0.032, 10 + i) for i, t in enumerate(OV)]
for i, (t, z, c) in enumerate(zip(OV, OV[1:] + [E_['i5'] + 0.4], (('A2', 'E3', 'A3', 'C4'), ('B2', 'E3', 'G3', 'D4'), ('C3', 'E3', 'A3', 'E4'), ('D3', 'F3', 'A3', 'F4'), ('E3', 'G3', 'B3', 'G4'), ('F2', 'C3', 'F3', 'A3', 'A4')))): play(pad(C_(*c), z - t + 0.9, 0.35, 0.9, 1300 + 120 * i, 50 + i), t - 0.15, 0.050 + 0.004 * i, 0, 1.0); play(drum('bass', i), t, 0.085, 0, 0.6)
ST = [AT['what'], nth('j1', 'maybe', 0) - 0.2, nth('j1', 'or', 0) - 0.1, w('j1', 'then'), L['j2'] - 0.1, w('j2', 'because'), L['j3'] - 0.1]; SC_ = (('A2', 'E3', 'A3', 'C4'), ('F2', 'C3', 'A3', 'C4', 'G4'), ('D3', 'A3', 'C4', 'F4'), ('G2', 'D3', 'G3', 'C4'), ('A2', 'E3', 'B3', 'C4', 'E4'), ('F2', 'C3', 'G3', 'A3'), ('G2', 'D3', 'G3', 'C4', 'F4'))
for i, (t, z, c) in enumerate(zip(ST, ST[1:] + [L['j4'] - 0.15], SC_)): play(pad(C_(*c), z - t + 0.8, 0.5, 0.8, 1200 + 90 * i, 60 + i), t, 0.046 + 0.003 * i, 0, 1.0); [play(kal(m(c[1 + k % 3]) + 12, 1.6), t + 0.5 * k, 0.026, 0.4 * (-1) ** k, 0.9) for k in range(int((z - t) / 0.5))]
rain(nth('j1', 'maybe', 0) - 0.5, 1.1, 90, 0.032, 20); rain(nth('j1', 'or', 0) - 0.1, 1.1, 90, 0.032, 21); rain(w('j1', 'thinnest') - 0.4, 1.0, 80, 0.034, 22)
t = L['j4'] + 0.35; play(pad(C_('C2', 'G2', 'C3', 'G3', 'C4', 'E4', 'G4', 'C5'), AT['wake'] - t + 1.3, 0.9, 1.4, 2600, 70), t, 0.100, 0, 1.2); [play(kal(m(q), 2.6), E_['j4'] - 0.9 + 0.09 * k, 0.044, 0.2 * k - 0.7, 1.1) for k, q in enumerate(('C5', 'E5', 'G5', 'C6', 'E6', 'G6', 'C7', 'E7'))]
# morning
b = groove(AT['wake'], AT['quiet'], ('C', 'F9', 'Gs', 'C'), 0.056, 'a', 2, 0.080, 0.030, 0.026, 0.054, 0.45); play(pad(C_('F2', 'C3', 'A3', 'C4', 'E4'), 5.4, 1.0, 1.8, 1100, 80), AT['quiet'], 0.044, 0, 0.9); [play(kal(m(q), 2.4), AT['quiet'] + 0.8 + 1.0 * i, 0.030, 0.3 * (-1) ** i, 1.0) for i, q in enumerate(('C5', 'A4', 'E5', 'C5'))]
t = w('k3', 'You'); play(pad(C_('G2', 'D3', 'G3', 'C4', 'D4'), 2.2, 0.5, 0.9, 1500, 81), t - 0.2, 0.046, 0, 0.9); t = w('k3', 'another'); play(pad(C_('C3', 'G3', 'C4', 'E4', 'G4'), 3.0, 0.4, 1.6, 2000, 82), t, 0.058, 0, 0.9); [play(kal(q, 2.0), E_['k3'] + 0.02 + 0.07 * k, 0.045, 0.2 * k - 0.3, 0.9) for k, q in enumerate(C_('G5', 'C6', 'E6', 'G6'))]
b = groove(AT['newbone'], L['l2'] - 0.3, CS, 0.052, 'a', 1, 0.066, 0.024, 0.024, 0.050, 0.5); b = groove(L['l2'] - 0.3, L['l3'] - 0.1, ('F9', 'Gs'), 0.046, 'b', 0, 0, 0.016, 0.032, 0.044, 0.55); air(L['l2'] - 0.3, b, A3 + A4, 0.036); play(pad(C_('C3', 'G3', 'C4', 'E4', 'G4'), 3.2, 0.5, 1.8, 1900, 83), L['l3'], 0.056, 0, 1.0)
# twenty thousand years
play(pad(C_('A2', 'E3', 'A3', 'C4', 'E4'), 5.2, 1.4, 2.0, 1000, 90), AT['years'] + 0.2, 0.052, 0, 1.0); air(AT['years'] + 0.3, 0.62, [(1, 'E5'), (1, 'D5'), (2, 'C5'), (1, 'D5'), (3, 'A4')], 0.036, 0, 'fl', 0.2, 1.3); play(pad(C_('F2', 'C3', 'F3', 'Ab3', 'C4'), 4.0, 0.9, 2.0, 800, 91), v - 0.2, 0.060, 0, 1.0); t = w('m1', '20') - 0.2; play(pad(C_('F2', 'C3', 'G3', 'A3', 'E4'), AT['dig'] - t + 1.0, 1.2, 1.2, 1600, 92), t, 0.054, 0, 1.1); gliss(t, C_('A4', 'C5', 'D5', 'E5', 'G5', 'A5', 'C6', 'D6', 'E6', 'G6', 'A6', 'C7'), AT['dig'] - t - 0.2, 0.030, kal)
play(pad(C_('C3', 'G3', 'D4', 'E4'), 7.2, 1.2, 2.2, 1200, 93), AT['dig'] + 0.3, 0.040, 0, 1.0); ts = [w('m2', x) for x in ('11', '13', '17', '19')]
for i, (t, c, q) in enumerate(zip(ts, (('A2', 'E3', 'G3', 'C4'), ('F2', 'C3', 'A3', 'E4'), ('G2', 'D3', 'G3', 'D4'), ('C3', 'G3', 'C4', 'E4')), ('E6', 'G6', 'A6', 'C7'))): z = (ts + [L['m4'] + 0.6])[i + 1]; play(pad(C_(*c), z - t + 1.4, 0.4, 1.3, 1300 + 150 * i, 94 + i), t - 0.05, 0.044 + 0.004 * i, 0, 1.0); play(bell(m(q), 2.4), t + 0.04, 0.034, 0.2 * i - 0.3, 1.1); play(kal(m(q) - 12, 2.0), t + 0.04, 0.036, 0.2 * i - 0.3, 0.9)
play(pad(C_('F2', 'C3', 'A3', 'C4', 'G4'), 4.0, 0.8, 1.6, 1300, 99), w('m2', 14) - 0.4, 0.036, 0, 1.0)
air(AT['real'] + 0.6, 0.60, THEME, 0.052, 0, 'k', 0, 1.0, L['n1'] - 0.2); play(pad(C_('C3', 'G3', 'C4', 'E4'), 3.4, 0.9, 1.6, 1500, 100), w('m4', 'but') - 0.2, 0.048, 0, 1.0)
# Euclid: a harp in an old mode
t = AT['euclid'] + 0.1; [play(harp(m(q), 2.6), t + 0.42 * i, 0.044, 0.3 * (-1) ** i, 0.8) for i, q in enumerate(('D4', 'A4', 'D5', 'F5', 'E5', 'C5', 'D5', 'A4', 'G4', 'D5', 'C5', 'A4', 'F4', 'A4', 'D5', 'E5', 'D5'))]; play(pad(C_('D3', 'A3', 'D4'), 8.0, 1.2, 1.6, 900, 101), t, 0.034, 0, 0.9)
b = groove(AT['yours'], w('n2', 'and'), ('Am7', 'F9', 'C', 'Gs'), 0.056, 'a', 2, 0.085, 0.030, 0.030, 0.055, 0.47); b = groove(w('n2', 'and'), L['n3'] - 0.35, ('F9', 'Gs'), 0.060, 'a', 3, 0.105, 0.036, 0.046, 0.060, 0.5, 2000); air(w('n2', 'and'), b, A3 + A4, 0.038)
# they never run out
t = AT['last']; play(pad(C_('C2', 'C3', 'G3', 'C4', 'E4', 'G4', 'C5'), L['n4'] - t + 0.3, 0.6, 1.8, 2300, 110), t, 0.080, 0, 1.2); air(L['n3'] + 0.1, 0.5, [(1, None), (1, None), (1, 'E5'), (.5, 'G5'), (.5, 'A5'), (2.2, 'G5')], 0.036, 0, 'fl', 0.2, 1.3); [play(kal(m(q), 2.6), t + 0.8 + 0.25 * i, 0.028, 0.5 * (-1) ** i, 1.3) for i, q in enumerate(('C5', 'G5', 'C6', 'E6', 'G5', 'C6', 'E6', 'G6', 'C6', 'E6', 'G6', 'C7'))]
d = L['n4'] + 0.10 + 0.24; hit(ting(91, 3.0), d, 0.130, 0.05, 1.4); play(pad(C_('F2', 'C3', 'A3', 'C4', 'G4'), 2.2, 0.4, 1.2, 1700, 111), d + 0.5, 0.050, 0, 1.2); play(pad(C_('C2', 'C3', 'G3', 'C4', 'E4', 'G4'), T.LENGTH - d - 1.9, 0.3, 1.6, 2200, 112), d + 2.0, 0.074, 0, 1.2); b = 0.27; air(d + 0.75, b, [(1, 'G4'), (1, 'A4'), (1, 'D5'), (1, 'E5'), (2, 'C5'), (1, 'C6')], 0.070, 0, 'k', 0, 1.1); air(d + 4.4, 0.60, THEME, 0.050, 0, 'k', 0, 1.2, T.LENGTH - 2.2)          # and one more

# ---------------------------------------------------------------- the voices
def level(x, d): a = np.sort(np.abs(x))[int(len(x) * 0.6):]; return x * 10 ** (d / 20) / np.sqrt((a ** 2).mean())
SKYQ = ('i2', 'i3', 'i4', 'i5', 'j1', 'j2', 'j3')
for i, t in L.items():
    x = level(filt(load(i), 85), -16.0 - (1.0 if T.WHO[i][:3] == 'tau' else 0)); x = np.tanh(x * 1.1) / 1.1; p = dict(zuri=-0.10, tau=0.15, gran=0.08).get(T.WHO[i], 0); add(voice, pan(x, p) / 0.85, t); add(vwet, x, t, 0.16 if i in SKYQ else 0.05); a, z = int((t - 0.08) * SR), int((t + len(x) / SR + 0.06) * SR); clean[max(0, a):z] = 1
    if abs(len(x) / SR - T.LEN[i]) > 0.12: print('length differs', i, len(x) / SR, T.LEN[i])
k = int(0.22 * SR); duck = fftconvolve(clean, np.hanning(k) / np.hanning(k).sum(), 'same'); big, room = hall(3.0), hall(1.6, 4200, 2); bed = 1.85 * (music * 1.05 + fx + reverb(wet, big) * 0.50); bed *= (1 - 0.45 * duck)[:, None]
mix = bed + voice + reverb(vwet, room) * 0.8; mix *= (np.minimum(1, tt / 0.3) * np.clip((T.LENGTH - tt) / 0.9, 0, 1) ** 1.2)[:, None]; pk = np.abs(mix).max(); mix = np.tanh(mix * 1.05 / max(1, pk)) if pk > 1 else mix
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); on = clean > 0.5; print('peak %.2f | under the voice: voice %.1f dB, everything else %.1f dB | between lines %.1f dB' % (pk, db(voice[on]), db(bed[on]), db(bed[~on])))
for nm, a in T.S: s_ = slice(int(a * SR), int(END[nm] * SR)); print('%-10s bed %.0f' % (nm, db(bed[s_])), end=' | ')
print()
with wave.open(os.path.join(T.ROOT, 'audio', 'mix.wav'), 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(mix, -1, 1) * 32700).astype('<i2').tobytes())

import captions
