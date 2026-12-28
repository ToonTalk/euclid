"""Makes the soundtrack: the voices, an island band, and the game.
The tune is a dance in seven (3 + 2 + 2). Two, three, five and seven each have a note of the D major chord, so an even crowd is a whole chord;
the one left over is always the same lone E, which never fits, until the very end, when the band makes a place for it.
python tools/sound.py  ->  audio/mix.wav, out/film.srt"""
import hashlib, math
from band import *
import band
wetfx = np.zeros((N, 2))
def hit(x, t, g, p=0.0, w=0.3): s = pan(x, p) if x.ndim == 1 else x; add(fx, s, t, g); add(wet, s, t, g * w); add(wetfx, s, t, g * w)          # the noises also have an echo of their own, so that the trailer can use them without the band
band.hit = hit
FF = imageio_ffmpeg.get_ffmpeg_exe(); tt = np.arange(N) / SR; w, nth, E_ = T.w, T.nth, T.E_
import cuts
def one_of(i, *names):
    """The listener writes big numbers in different ways: the first of these spellings it used."""
    v = [x[0].lower().strip('.,?!') for x in T.W[i]['words']]; return w(i, next(n for n in names if any(n in x for x in v)))
AT, END = cuts.AT, cuts.ENDS; G = np.random.default_rng(12)
def load(i): raw = subprocess.run([FF, '-loglevel', 'error', '-i', os.path.join(T.ROOT, 'audio', i + '.wav'), '-af', 'atempo=%g' % T.tempo(i), '-ar', '48000', '-ac', '1', '-f', 's16le', '-'], capture_output=True, check=True).stdout; return np.frombuffer(raw, '<i2') / 32768
C_ = lambda *a: tuple(m(x) for x in a); _c = {}
def kept(f):
    def g(*a):
        k = (f.__name__,) + a
        if k not in _c: _c[k] = f(*a)
        return _c[k]
    return g
def stored(name, key, make):
    """Long sounds are worked out once and kept."""
    p = os.path.join(T.ROOT, 'cache', 'pads', name + hashlib.md5(repr(key).encode()).hexdigest() + '.npy')
    if os.path.exists(p): return np.load(p)
    os.makedirs(os.path.dirname(p), exist_ok=True); x = make().astype(np.float32); np.save(p, x); return x

# ---------------------------------------------------------------- instruments
_strings = strings
def strings(notes, d, a=0.7, r=0.9, bright=2200): return stored('s', (tuple(notes), round(d, 4), a, r, bright), lambda: _strings(notes, d, a, r, bright))
def pad(notes, d, a=1.2, r=1.4, bright=1500, seed=0):
    def make():
        n = int(d * SR); t = np.arange(n) / SR; out = np.zeros((n, 2)); g = np.random.default_rng(seed + len(notes))
        for q in notes:
            for i in range(3): f = hz(q + g.normal(0, 0.05)); ph = 2 * np.pi * f * t + 0.9 * np.sin(2 * np.pi * g.uniform(0.15, 0.35) * t + g.uniform(0, 6)) + g.uniform(0, 6); out += pan(sum(np.sin(k * ph) / k ** 1.45 for k in range(1, min(6, int(5000 / f)) + 1)), g.uniform(-0.8, 0.8)) * 0.3
        return filt(out, 80, bright) * env(n, min(a, d * 0.4), min(r, d * 0.45), 1.3)[:, None] / len(notes) ** 0.6
    return stored('p', (notes, round(d, 4), a, r, bright, seed), make)
@kept
def bouz(q, d=0.9):
    """A bouzouki: two thin steel strings side by side, one of them a shade sharp, and the click of the pick."""
    n = int(d * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for c in (-0.035, 0.045):
        f = hz(q + c)
        for k in range(1, min(16, int(10000 / f)) + 1): x += np.sin(2 * np.pi * f * k * t * (1 + 0.00016 * k * k)) * np.sin(np.pi * k * 0.13) / k ** 0.85 * np.exp(-t * (2.6 + 0.9 * k))
    c = int(0.005 * SR); x[:c] += np.random.default_rng(q).normal(size=c) * 0.35 * np.linspace(1, 0, c); return filt(x, 170) * env(n, 0.001, 0.12) * 0.42
@kept
def gut(q, d=0.8): n = int(d * SR); t = np.arange(n) / SR; f = hz(q); return filt(sum(np.sin(2 * np.pi * f * k * t) / k ** 1.25 * np.exp(-t * (4.2 + 3.0 * k)) for k in range(1, min(9, int(8000 / f)) + 1)), 80) * env(n, 0.002, 0.1) * 0.55
@kept
def acc(q, d):
    """An accordion: three reeds, not quite in tune with each other."""
    n = int(d * SR); t = np.arange(n) / SR; x = 0
    for c, a in ((-0.09, 0.8), (0.0, 1.0), (0.10, 0.8)): f = hz(q + c); x = x + a * sum(np.sin(2 * np.pi * f * k * t + k * c * 9) / k ** (0.95 if k % 2 else 1.25) for k in range(1, min(14, int(7000 / f)) + 1))
    return filt(x, 180, 3600) * env(n, 0.035, min(0.10, d * 0.4)) * (1 + 0.05 * np.sin(2 * np.pi * 5.5 * t)) * 0.17
@kept
def clar(q, d):
    """A clarinet that leans into its notes."""
    n = int(d * SR); t = np.arange(n) / SR; f = hz(q) * (1 - 0.030 * np.exp(-t * 22) + 0.0050 * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - 0.25) / 0.35, 0, 1)); ph = 2 * np.pi * np.cumsum(f) / SR; b = env(n, 0.06, min(0.18, d * 0.4)); return filt(sum(a * np.sin(k * ph) * b ** (0.7 + 0.2 * k) for k, a in ((1, 1), (2, 0.06), (3, 0.42), (4, 0.05), (5, 0.20), (7, 0.09), (9, 0.04))), 120, 4200) * 0.42
@kept
def kick(f=48, d=0.42): n = int(d * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * (f * t + 1.9 * (1 - np.exp(-t * 34)))) * np.exp(-t * 8.5) * env(n, 0.001, 0.05)
@kept
def dum(d=0.40): n = int(d * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * (92 * t + 0.55 * (1 - np.exp(-t * 40)))) * np.exp(-t * 11) + 0.25 * np.sin(2 * np.pi * 163 * t) * np.exp(-t * 18)) * env(n, 0.001, 0.05)
@kept
def tek(s=1): n = int(0.10 * SR); t = np.arange(n) / SR; return filt(np.random.default_rng(s).normal(size=n), 900, 6500) * np.exp(-t * 65) * 0.55 + np.sin(2 * np.pi * 410 * t) * np.exp(-t * 60) * 0.5
@kept
def tuba(q, d): n = int(d * SR); t = np.arange(n) / SR; ph = 2 * np.pi * hz(q) * t; b = env(n, 0.03, min(0.12, d * 0.4)); return filt(sum(np.sin(k * ph) / k ** 1.1 * b ** (0.8 + 0.25 * k) for k in range(1, 9)), 50, 1300) * 0.42
@kept
def ting(q=91, d=2.2): n = int(d * SR); t = np.arange(n) / SR; f = hz(q); return sum(a * np.sin(2 * np.pi * f * r_ * t) * np.exp(-t * k) for a, r_, k in ((1, 1, 2.4), (0.35, 2.76, 5.5), (0.16, 5.4, 10), (0.25, 0.5, 4))) * env(n, 0.001, 0.2) * 0.42
@kept
def yay(seed, d=1.1, up=True):
    """One child who cheers: a young throat behind a mouth that goes from 'a' to 'ee'."""
    r_ = np.random.default_rng(seed); n = int(d * SR); u = np.linspace(0, 1, n); f0 = r_.uniform(290, 520); f = f0 * (1 + (0.40 if up else -0.18) * np.sin(np.pi * u ** 0.55) * r_.uniform(0.5, 1.1)) * (1 + 0.012 * np.sin(2 * np.pi * r_.uniform(5, 8) * u * d + seed)); ph = 2 * np.pi * np.cumsum(f) / SR; s = u ** 0.8; F1, F2, F3 = 860 - 460 * s, 2150 + 850 * s, 3900 + 0 * s; x = np.zeros(n)
    for k in range(1, 14): q = f * k; x += np.sin(k * ph) * k ** -0.35 * (1 / (1 + ((q - F1) / 170) ** 2) + 0.55 / (1 + ((q - F2) / 260) ** 2) + 0.22 / (1 + ((q - F3) / 400) ** 2) + 0.03)
    x += 0.10 * filt(r_.normal(size=n), 900, 6000); return x * np.sin(np.pi * u) ** 0.55 * 0.5
def cheer(t0, d, g, n=20, seed=0, up=True, wt=0.45):
    r_ = np.random.default_rng(seed)
    for i in range(n): hit(yay((seed * 7 + i) % 24, float(r_.choice([0.7, 1.0, 1.35])), up), t0 + r_.uniform(0, max(0.05, d - 0.8)) * (1 if i > 4 else 0.12), g * r_.uniform(0.4, 1), r_.uniform(-0.9, 0.9), wt)
def crowd(d, seed=1):
    """Hundreds of children at once."""
    def make():
        n = int(d * SR); x = np.zeros((n, 2)); r_ = np.random.default_rng(seed)
        for i in range(int(70 * d)): y = pan(yay(i % 24, float((0.7, 1.0, 1.35)[i % 3]), True), r_.uniform(-0.95, 0.95)) * r_.uniform(0.3, 1.0); a = int(r_.uniform(-0.4, d - 0.2) * SR); b = max(0, -a); a = max(0, a); k = min(len(y) - b, n - a); x[a:a + k] += y[b:b + k] if k > 0 else 0
        return x / 4.0
    return stored('crowd', (round(d, 3), seed), make)
def step_(s): n = int(0.07 * SR); t = np.arange(n) / SR; return filt(np.random.default_rng(s).normal(size=n), 140, 1100) * np.exp(-t * 62) * env(n, 0.002, 0.02)
STEP = [step_(i) for i in range(12)]
def patter(t0, t1, rate, g, p=0.7, seed=0):
    """Running feet."""
    r_ = np.random.default_rng(seed + int(t0 * 10))
    for i in range(int(rate * (t1 - t0))): u = r_.uniform(0, 1); hit(STEP[int(r_.integers(12))], t0 + (t1 - t0) * u, g * r_.uniform(0.4, 1.0) * (0.35 + 0.65 * math.sin(math.pi * u)), r_.uniform(-p, p), 0.12)
def feet(t0, t1, per, g, p0=0.0, p1=None):
    n = max(1, int((t1 - t0) / per)); [hit(STEP[i % 12], t0 + per * i, g * (1.0 if i % 2 else 0.85), p0 + ((p1 if p1 is not None else p0) - p0) * i / n, 0.15) for i in range(n)]
def ball(t, g=0.10, p=0.0, big=False): hit(dum(0.22), t, g * 1.3, p, 0.15); hit(knock(190 if not big else 150, 0.10, 3), t, g * (1.4 if big else 0.7), p, 0.2); (hit(kick(60, 0.4), t, g * 1.5, p, 0.3) if big else None)
def creak(t, d=1.2, g=0.05, p=0.0): hit(filt(groan(d * 0.7, 52, 96, 2), 380, 3000), t, g, p, 0.7); hit(filt(groan(d * 0.35, 100, 70, 5), 380, 3000), t + d * 0.68, g * 0.6, p, 0.7); hit(clank(820, 0.25, 3, 4.0), t - 0.10, g * 0.9, p, 0.6)
def rolls(t, d, g, p=0.0, seed=1): n = int(d * SR); r_ = np.random.default_rng(seed); u = np.arange(n) / n; hit(filt(r_.normal(size=n), 350, 1500) * (0.6 + 0.4 * np.sin(2 * np.pi * 17 * u * d)) * (1 - u) ** 1.3 * env(n, 0.02, 0.05), t, g, p, 0.25)
def brush(t, d, g=0.05, p=0.0, seed=1): hit(swish(d, 1300, 2600, seed, 0.8), t, g, p, 0.3)

# ---------------------------------------------------------------- the dance in seven
CH.update({k: [m(x) for x in v] for k, v in dict(A=('A2', 'E3', 'A3', 'C#4', 'E4', 'A4'), A7=('A2', 'E3', 'G3', 'C#4', 'E4', 'A4'), Bmi=('B2', 'F#3', 'B3', 'D4', 'F#4', 'B4'), F_m=('F#2', 'C#3', 'F#3', 'A3', 'C#4', 'F#4'), Gj=('G2', 'D3', 'G3', 'B3', 'F#4', 'A4'), D9=('D3', 'A3', 'E4', 'F#4', 'A4', 'D5'), Emi=('E2', 'B2', 'E3', 'G3', 'B3', 'E4'), Asus=('A2', 'E3', 'A3', 'D4', 'E4', 'A4')).items()})
TH = [('D', [(3, 'A4'), (2, 'D5'), (2, 'E5')]), ('D', [(3, 'F#5'), (1, 'E5'), (1, 'D5'), (2, 'E5')]), ('G', [(3, 'G5'), (2, 'F#5'), (2, 'E5')]), ('A', [(1.5, 'F#5'), (1.5, 'E5'), (2, 'C#5'), (2, 'A4')]), ('D', [(3, 'A4'), (2, 'D5'), (2, 'E5')]), ('Bmi', [(3, 'F#5'), (1, 'G5'), (1, 'F#5'), (2, 'D5')]), ('A7', [(3, 'E5'), (1, 'F#5'), (1, 'E5'), (2, 'C#5')]), ('D', [(3, 'D5'), (4, None)])]
TB = [('G', [(3, 'B5'), (2, 'A5'), (2, 'G5')]), ('D', [(3, 'A5'), (1, 'G5'), (1, 'F#5'), (2, 'D5')]), ('Emi', [(3, 'G5'), (2, 'F#5'), (2, 'E5')]), ('A7', [(1.5, 'A5'), (1.5, 'G5'), (2, 'F#5'), (2, 'E5')])]
def syrto(t0, t1, bars, g=1.0, first=0, tune=1.0, drum=1.0, gtr=1.0, bass=1.0, lead=('b',), up=0, th=TH, stop=9e9):
    """Bars of seven that fill the time exactly. first: where in the tune they begin; lead: b bouzouki, a accordion, c clarinet, f flute, x music box."""
    B = (t1 - t0) / bars; e = B / 7
    for i in range(bars):
        c, tu = th[(first + i) % len(th)]; n = CH[c]; t = t0 + i * B; r_ = G
        if t > stop: break
        for j, a, q in ((0, 1.0, n[0]), (3, 0.75, n[0] + 7), (5, 0.65, n[0] + 12)): play(low(q if q < 52 else q - 12, e * 2.6), t + j * e, 0.105 * bass * g * a, 0, 0.12)
        for j in (2, 4, 6): [play(gut(q + 12, 0.45), t + j * e + 0.012 * z, 0.026 * gtr * g * (1.15 if j == 4 else 1), 0.42, 0.35) for z, q in enumerate(n[2:5])] if gtr else None
        for j, x, a in ((0, dum(), 0.110), (2, tek(1), 0.030), (3, tek(2), 0.060), (5, tek(3), 0.060), (6, tek(4), 0.026)): play(x, t + j * e, a * drum * g, -0.25, 0.25) if drum else None
        if drum > 0.8: [play(tick_(7800, 0.05, j), t + j * e, 0.016 * drum * g * (1.5 if j in (0, 3, 5) else 1), 0.5, 0.15) for j in range(7)]
        u = t
        for ln, q in tu if tune else ():
            if q and u < stop:
                k = m(q) + up; d = ln * e
                if 'b' in lead: [play(bouz(k, 0.8), u + z * e / 2, 0.082 * tune * g * (1 if z == 0 else 0.50) * r_.uniform(0.92, 1.05), -0.18, 0.5) for z in range(max(1, int(ln * 2 - 0.5) if ln >= 3 else 1))]
                if 'a' in lead: play(acc(k, round(d * 0.96, 3)), u, 0.060 * tune * g, 0.22, 0.6)
                if 'c' in lead: play(clar(k, round(d * 0.98 + 0.04, 3)), u, 0.050 * tune * g, 0.05, 0.8)
                if 'f' in lead: play(flute(k + 12, d * 0.98 + 0.05), u, 0.040 * tune * g, 0.25, 0.9)
                if 'x' in lead: play(box(k + 12, 1.4), u, 0.036 * tune * g, 0.1, 1.0)
            u += ln * e
    return e
def slow(t, e, ins, g, bars, up=0, p=0.05, wt=1.0, stop=9e9):
    """The same tune, slowly and alone."""
    for c, tu in bars:
        for ln, q in tu:
            if q and t < stop: d = min(ln * e * 0.98 + 0.06, stop - t + 0.3); play(ins(m(q) + up, round(d, 3)) if ins in (clar, flute, acc, horn, tuba) else ins(m(q) + up), t, g, p, wt)
            t += ln * e
    return t
PAT = dict(a=(1, 3, 2, 4, 3, 2, 4, 3), b=(1, 9, 3, 9, 2, 9, 4, 3), c=(1, 9, 9, 3, 9, 9, 2, 9), d=(1, 2, 3, 4, 5, 4, 3, 2))
def flow(t0, t1, chs, k=0.045, pat='a', pd=0.034, bs=0.05, beat=0.5, bright=1500, ins=gut, up=12):
    nb = max(1, round((t1 - t0) / (4 * beat))); B = (t1 - t0) / nb; b = B / 4
    for i in range(nb):
        n = CH[chs[i % len(chs)]]; t = t0 + i * B
        for j, q in enumerate(PAT[pat]): play(ins(n[q] + up), t + j * b / 2, k * (1.0 if j % 4 == 0 else 0.7) * G.uniform(0.88, 1.08), 0.35 * ((-1) ** j), 0.6) if q < 9 and k else None
        if pd: play(pad(tuple(n[1:5]), B + 1.2, 0.6, 1.0, bright, i), t - 0.25, pd, 0, 0.7)
        if bs: play(low(n[0] if n[0] < 50 else n[0] - 12, b * 2.2), t, bs, 0, 0.2); play(low(n[0] + 7 if n[0] < 44 else n[0] - 5, b * 1.2), t + 2.5 * b, bs * 0.6, 0, 0.2)
    return b
def soft(c, a, z, g=0.034, br=1200, s_=0, at=0.7, rl=0.9): play(pad(C_(*c.split()), z - a + rl * 0.7, at, rl, br, s_), a - 0.1, g, 0, 0.9)
def wide(c, a, d, g=0.09, at=0.3, rl=0.8, br=2400): play(strings(C_(*c.split()), d, at, rl, br), a, g, 0, 0.9)
# ---------------------------------------------------------------- numbers as music
NL = {2: 'D4', 3: 'A4', 5: 'D5', 7: 'F#5', 211: 'A5'}
def lone(t, g=1.0, long=1.6): play(ting(m('E6'), 2.4), t, 0.075 * g, 0.25, 1.3); play(clar(m('E5'), long), t, 0.050 * g, 0.1, 1.1)
def groups(t, k, n, g=0.06, d=0.075, gap=0.13, ins=marimba, notes=('D5', 'F#5', 'A5', 'D6')):
    """k teams of n: k handfuls of n quick notes, every team on a note of its own."""
    for a in range(k):
        for b in range(n): play(ins(m(notes[a % len(notes)]) if ins is not tek else b), t, g * (1.25 if b == 0 else 0.8), -0.5 + a / max(1, k - 1), 0.5); t += d
        t += gap
    return t
def fits(t, p, g=0.10, d=2.6): q = m(NL[p]); play(gut(q, 1.2), t, g, 0, 0.6); play(box(q + 12, d), t, g * 0.55, 0.1, 1.0); play(pad((q - 12, q), d, 0.05, d * 0.7, 1800, p), t, g * 0.45, 0, 0.8)

# ================================================================ where we are: the sea, the crickets
def sea_bed():
    x = np.zeros((N, 2)); t = tt
    for k in (0, 1): g_ = np.random.default_rng(90 + k); x[:, k] = filt(g_.normal(size=N), 120, 900) * (0.35 + 0.65 * np.clip(np.sin(2 * np.pi * t / 5.6 + k * 0.9), 0, 1) ** 1.5) + 0.35 * filt(g_.normal(size=N), 900, 4200) * np.clip(np.sin(2 * np.pi * t / 5.6 - 0.5 + k * 0.9), 0, 1) ** 3
    return x
IMAG = [(AT['grow'], END['cheer']), (AT['gate'], END['same']), (AT['itself'], AT['add']), (AT['fetch'], AT['laugh']), (AT['seventy'], AT['either'])]
place = np.ones(N)
for a, z in IMAG: place *= 1 - np.interp(tt, [a - 0.25, a + 0.25, z - 0.25, z + 0.25], [0, 1, 1, 0])
near = np.interp(tt, [0, AT['watch'] - 0.3, AT['watch'] + 0.3, AT['next'] - 0.3, AT['next'] + 0.3, AT['euclid'] - 0.4, AT['euclid'] + 0.4, AT['end'] - 0.4, AT['end'] + 0.4, T.LENGTH], [0.6, 0.6, 1.0, 1.0, 0.6, 0.6, 1.0, 1.0, 0.7, 0.7])
fx += stored('sea', (N, 1), sea_bed) * (place * near * 0.030)[:, None]
dusk = np.interp(tt, [AT['open2'] - 0.4, AT['open2'] + 0.8, AT['next'] - 0.3, AT['next'] + 0.3], [0, 1, 1, 0])
def cicadas(): return filt(np.random.default_rng(5).normal(size=N), 4200, 7600) * (0.55 + 0.45 * np.sin(2 * np.pi * 13.0 * tt)) * (0.6 + 0.4 * np.sin(2 * np.pi * tt / 9.0))
add(fx, pan(stored('cic', (N,), cicadas) * place * (1 - dusk) * 0.0055, 0.5), 0)
for j, (a, p, f) in enumerate(((0.0, -0.6, 4300), (0.37, 0.7, 4650))):          # two crickets on the wall
    t = AT['open2'] - 0.3 + a
    while t < AT['next'] - 0.2:
        n = int(0.022 * SR); u = np.arange(n) / SR; c = np.sin(2 * np.pi * f * u) * np.sin(np.pi * np.arange(n) / n); [hit(c, t + 0.036 * i, 0.011, p, 0.4) for i in range(4)]; t += 0.71 + 0.05 * j
for a, s in ((3.5, 3), (9.6, 5), (21.0, 8), (40.5, 11), (114.5, 14), (AT['next'] + 0.4, 17), (AT['paint'] + 2.0, 20)): hit(bird(s), a, 0.012, 0.6 * (-1) ** s, 0.7)

# ================================================================ the score
# the title: she keeps the ball in the air
syrto(0.25, AT['top'] - 0.15, 10, 0.95, 0, 0.9, 0.55, 0.9, 0.8, ('b',)); [ball(0.84 * k - 0.35, 0.030, 0.25) for k in range(1, 16) if 0.84 * k - 0.35 < AT['top']]; play(ting(m('E6'), 2.6), E_['a1'] + 0.40, 0.050, 0.2, 1.2); a = AT['top']; wide('D3 A3 D4 F#4', a - 0.1, 2.0, 0.060)
a, z = AT['top'], END['top']; [play(gut(m('D3') + q, 0.9), a + 0.15 + (z - a - 1.2) * (i / 27) ** 0.92, 0.050 + 0.0006 * i, -0.4 + 0.03 * i, 0.6) for i, q in enumerate([o * 12 + s for o in range(4) for s in (0, 2, 4, 6, 7, 9, 11)])]; soft('G2 D3 B3 D4', a + 1.6, a + 3.6, 0.034, 1500, 1); soft('A2 E3 C#4 E4', a + 3.6, z, 0.036, 1700, 2)
a, z = AT['bottom'], END['bottom']; soft('G2 D3 G3 B3', a, a + 3.0, 0.036, 1300, 3); soft('E2 B2 G3 D4', a + 3.0, z, 0.036, 1300, 4); [play(gut(m(q), 1.0), a + 0.3 + 0.42 * i, 0.045, 0.3 * (-1) ** i, 0.8) for i, q in enumerate(('D6', 'B5', 'A5', 'G5', 'F#5', 'D5', 'B4', 'A4', 'G4', 'F#4', 'E4', 'D4'))]; [hit(yay(i, 0.7, i % 2 == 0), w('a3', 'soccer') + 0.2 + 0.75 * i, 0.006, 0.5 * (-1) ** i, 1.6) for i in range(4)]; ball(w('a3', 'field') - 0.2, 0.012, 0.3)
a, z = AT['steps'], END['steps']; feet(E_['a3'] - 0.2 if E_['a3'] < a else a, z - 0.05, 0.150, 0.055, -0.1); syrto(a, z, 3, 0.9, 4, 0.8, 0.9, 1.0, 1.0, ('b',))
# the rule: a little march for a little rule
a, z = AT['rule'], L['a6'] - 0.15; b = 0.46; [(play(tuba(m('D2' if i % 4 < 2 else 'A1') + (0 if i % 2 == 0 else 7), 0.22), a + b * i, 0.10, -0.1, 0.3), [play(pizz(q + 12), a + b * (i + 0.5), 0.040, 0.3, 0.4) for q in CH['D' if i % 8 < 4 else 'A'][2:5]]) for i in range(int((z - a) / b))]; [hit(tek(i % 5), L['a6'] - 0.35 + 0.045 * i, 0.03 + 0.007 * i, 0, 0.3) for i in range(8)]; hit(dum(), L['a6'] - 0.02, 0.18, 0, 0.4); [play(horn(m(q), 0.35), L['a6'] - 0.02, 0.05, 0, 0.6) for q in ('D3', 'A3', 'D4')]; [play(horn(m(q), 0.6), E_['a6'] + 0.08, 0.06, 0, 0.6) for q in ('D3', 'A3', 'D4', 'F#4')]; hit(dum(), E_['a6'] + 0.08, 0.16, 0, 0.4)
# twelve: a lovely number
a, z = AT['twelve'], END['twelve']; q = lambda k: nth('b2', k, 0); t1, t2, t3 = q('two') - 0.35, q('three') - 0.35, nth('b2', 'four', 1) - 0.35; flow(a, z, ('D', 'Gj', 'D', 'A'), 0.030, 'b', 0.034, 0.055, 0.46); gliss(w('b1', 'lovely') - 0.1, C_('A4', 'D5', 'F#5', 'A5', 'D6'), 0.4, 0.045, box)
for t_, k, n in ((t1, 2, 6), (t2, 3, 4), (t3, 4, 3)): patter(t_, t_ + 1.1, 46, 0.045); groups(t_ + 0.75, k, n, 0.060, 0.062, 0.10)
a = w('b2', 'nobody') - 0.1; wide('D3 A3 D4 F#4 A4', a, z - a + 0.4, 0.075); cheer(E_['b2'] - 0.1, 1.2, 0.014, 9, 1)
# and now there are thirteen
feet(AT['runin'], AT['sixes'] + 1.0, 0.23, 0.060, -0.4, 0.1); soft('B2 F#3 D4', AT['runin'], AT['sixes'] + 1.4, 0.034, 1200, 5); lone(w('b3', 'thirteen'), 0.8, 1.2)
ts = [L[k] - 0.15 for k in ('b4', 'b6', 'b8', 'b10')]; ends = ts[1:] + [END['sixes']]
for j, (t_, z_, (k, n), c) in enumerate(zip(ts, ends, ((2, 6), (3, 4), (4, 3), (2, 5)), ('Bmi', 'G', 'Emi', 'F_m'))):
    [play(tuba(CH[c][0] - (12 if CH[c][0] > 45 else 0) + (0 if i % 2 == 0 else 7), 0.2), t_ + 0.44 * i, 0.075, -0.1, 0.3) for i in range(int((z_ - t_) / 0.44))]; patter(t_, t_ + 1.35, 48, 0.050); groups(t_ + 0.95, k, n, 0.055, 0.060, 0.10); play(pad(tuple(CH[c][1:5]), z_ - t_ + 0.4, 0.3, 0.5, 1200, 10 + j), t_, 0.030, 0, 0.8)
[lone(L[k] + 0.05, 0.75, 1.0) for k in ('b5', 'b7', 'b9')]; [play(ting(m(x), 1.8), L['b11'] + 0.05 + 0.17 * i, 0.055, 0.2 * i, 1.0) for i, x in enumerate(('E6', 'F6', 'C6'))]; [play(clar(m(x), 0.3), L['b11'] + 0.05 + 0.17 * i, 0.04, 0.2 * i, 1.0) for i, x in enumerate(('E5', 'F5', 'C5'))]
# the one left over
SAD = [('Bmi', [(3, 'F#5'), (2, 'E5'), (2, 'D5')]), ('G', [(3, 'B4'), (4, 'D5')]), ('Emi', [(3, 'E5'), (2, 'D5'), (2, 'B4')]), ('F_m', [(3, 'C#5'), (4, 'A4')])]
def sad(t0, z, e, g=0.055, n=4, up=0, ins=clar, first=0):
    for i in range(n):
        t = t0 + 7 * e * i
        if t < z - 0.3: c = SAD[(first + i) % 4]; play(pad(tuple(CH[c[0]][1:5]), min(7 * e, z - t) + 0.9, 0.7, 0.9, 1200, 20 + i), t - 0.15, 0.040, 0, 0.9); play(gut(CH[c[0]][0] + 12, 1.4), t, 0.05, 0, 0.6); slow(t, e, ins, g, [c], up, 0.05, 1.1, z)
sad(AT['leftover'], AT['watch'] - 0.1, 0.30)
# on the wall: the game goes on without her
a, z = AT['watch'], AT['wonder']; soft('E2 B2 G3 D4', a, z, 0.036, 1100, 30); feet(a, z - 0.3, 0.115, 0.016, 0.0, -0.2); [ball(x, 0.022, -0.2) for x in (a + 0.7, a + 1.9, a + 3.1)]; [hit(yay(i + 3, 0.7, True), a + 0.5 + 0.9 * i, 0.007, -0.3, 1.0) for i in range(4)]; sad(a + 0.6, z, 0.30, 0.032, 2, 0, flute, 2)
z = AT['against']; flow(AT['wonder'], z - 0.1, ('Gj', 'Bmi', 'Gj', 'A'), 0.034, 'c', 0.032, 0.045, 0.5, 1300, harp, 0); [play(box(m(q), 1.6), w('c2', 'and') - 0.2 + 0.3 * i, 0.026, 0.3 * (-1) ** i, 1.0) for i, q in enumerate(('B5', 'A5', 'F#5', 'E5'))]
for i, (k, n, t) in enumerate([(2, 2, L['c3'] + 0.05), (2, 3, w('c3', 'six')), (2, 4, w('c3', 'eight')), (3, 3, w('c3', 'nine')), (2, 5, w('c3', 'ten')), (3, 4, w('c3', 'twelve'))]): rolls(t - 0.42, 0.5, 0.020, -0.6 + 0.24 * i, i); groups(t + 0.02, k, n, 0.060, 0.045, 0.09)
for i, (n, x) in enumerate(((2, 'two'), (3, 'three'), (5, 'five'), (7, 'seven'), (11, 'eleven'), (13, 'thirteen'))): t = w('c4', x); rolls(t - 0.42, 0.5, 0.020, -0.6 + 0.24 * i, i + 9); [play(marimba(m('D4')), t + 0.02 + 0.045 * j, 0.060 * (1.2 if j == 0 else 0.8), -0.6 + 0.24 * i, 0.5) for j in range(n)]
a, z = AT['against'], AT['lines']; [play(pizz(m(q), 0.6), a + 0.10 + 0.34 * i, 0.085, 0, 0.5) for i, q in enumerate(('D3', 'C#3', 'B2', 'A2', 'G2', 'F#2', 'E2'))]; k = L['c5']; soft('B2 F#3 B3 D4', k - 0.2, z, 0.034, 1000, 31); [play(tuba(m(q), 0.32), w('c5', 'like') + 0.30 * i, 0.09, 0, 0.4) for i, q in enumerate(('F#2', 'F2', 'E2'))]
# Mr. Stavros: slow, warm, and in no hurry
STV = [('D', [(3, 'D5'), (2, 'C5'), (2, 'A4')]), ('G', [(3, 'B4'), (4, 'G4')]), ('Emi', [(3, 'E4'), (2, 'G4'), (2, 'B4')]), ('A', [(5, 'A4'), (2, None)])]
def stavros(t0, z, e, g=0.045, first=0, ins=clar, up=-12):
    i = 0; t = t0
    while t < z - 0.5: c = STV[(first + i) % 4]; [play(gut(q + 12, 1.2), t + 0.02 * j, 0.034, 0.3, 0.6) for j, q in enumerate(CH[c[0]][:5])]; [play(gut(CH[c[0]][k_] + 12, 0.9), t + n_ * e, 0.036, 0.3, 0.5) for n_, k_ in ((3, 2), (5, 3)) if t + n_ * e < z]; play(low(CH[c[0]][0] - (12 if CH[c[0]][0] > 49 else 0), e * 5), t, 0.07, 0, 0.2); slow(t, e, ins, g, [c], up, -0.05, 0.9, z); t += 7 * e; i += 1
stavros(AT['lines'] + 0.1, L['c7'] - 0.1, 0.285); [brush(AT['lines'] + 0.5 + 1.15 * i, 0.9, 0.022, 0.2, i) for i in range(5)]
a, z = AT['ask'], L['c9'] - 0.2; H = [('G', [(3, 'A4'), (2, 'D5'), (2, 'E5')]), ('A', [(3, 'F#5'), (2, 'E5'), (2, 'D5')]), ('Bmi', [(3, 'F#5'), (2, 'G5'), (2, 'A5')]), ('G', [(3, 'B5'), (4, 'A5')]), ('A', [(3, 'G5'), (2, 'F#5'), (2, 'E5')])]; e = (z - a) / 35
for i, c in enumerate(H): t = a + 7 * e * i; play(strings(tuple(CH[c[0]][1:5]), 7 * e + 0.8, 0.5, 0.8, 1700 + 200 * i), t - 0.1, 0.034 + 0.009 * i, 0, 0.9); slow(t, e, flute, 0.036 + 0.004 * i, [c], 0, 0.15, 1.0, z); [play(harp(CH[c[0]][k_] + 12, 1.4), t + j * e, 0.026, 0.3 * (-1) ** j, 0.8) for j, k_ in enumerate((0, 2, 3, 4, 3, 2, 3))]
stavros(L['c9'] - 0.1, L['d1'] - 0.3, 0.285, 0.040, 0)
# suppose: four numbers in white paint, four notes
a, z = AT['suppose'], AT['split']; soft('D3 A3', a, z, 0.030, 1000, 33)
for i, (p, x) in enumerate(((2, 'two'), (3, 'three'), (5, 'five'), (7, 'seven'))): t = w('d1', x); brush(t - 0.25, 0.5, 0.030, -0.4 + 0.27 * i, i); fits(t, p, 0.10)
a, z = AT['split'], AT['eyes']; t1, t2 = w('d2', 'crowd') + 0.55, w('d2', 'i') - 0.05; flow(a, z, ('Gj', 'A', 'Bmi', 'G'), 0.028, 'c', 0.030, 0.045, 0.47, 1300, harp, 0); rolls(t1, 0.9, 0.034, -0.1, 41); rolls(t2, 0.9, 0.034, 0.1, 42); groups(t1 + 0.35, 2, 14, 0.045, 0.036, 0.10); groups(t2 + 0.35, 4, 7, 0.050, 0.036, 0.09)
a, z = AT['eyes'], AT['grow']; k = w('d3', 'close'); stavros(a, k - 0.2, 0.285, 0.036, 2); soft('G2 D3 A3 B3', k - 0.2, z + 0.8, 0.040, 1400, 34); gliss(w('d3', 'eyes') + 0.3, C_('G4', 'A4', 'B4', 'D5', 'E5', 'F#5', 'A5', 'B5', 'D6'), 1.6, 0.034, box); hit(swish(1.8, 400, 2200, 6, 0.9), z - 1.0, 0.040, 0, 0.9)

# ---------------------------------------------------------------- friends fetch friends: every new number adds its note
T0 = [w(i, 'fetches') - 0.15 for i in ('d4', 'd6', 'd8')]; TL = [L['d4'] - 0.25, w('d5', 'threes') - 0.2, w('d7', 'fives') - 0.2, w('d9', 'sevens') - 0.2]; T1 = [L[i] for i in ('d5', 'd7', 'd9')]
a = AT['grow']; play(gut(m('D4'), 1.4), TL[0], 0.10, -0.3); play(gut(m('D4'), 1.4), TL[0] + 0.22, 0.10, 0.3); fits(TL[0], 2, 0.08, 4.0); patter(T0[0], T1[0], 16, 0.075, 0.5); groups(TL[1], 2, 3, 0.085, 0.10, 0.16); fits(TL[1], 3, 0.09, 4.0); patter(T0[1], T1[1], 34, 0.065, 0.7); groups(TL[2], 6, 5, 0.060, 0.034, 0.05, notes=('D5', 'A5', 'D6')); fits(TL[2], 5, 0.09, 4.0); patter(T0[2], T1[2], 110, 0.055, 0.9); fits(TL[3], 7, 0.11, 4.0)
soft('D3 A3', a, TL[1], 0.034, 1200, 35); soft('D3 A3 D4', TL[1], TL[2], 0.038, 1500, 36)
x0 = T0[1]; syrto(x0, T0[2], max(2, round((T0[2] - x0) / 1.25)), 0.62, 0, 0.0, 0.8, 0.9, 1.0); syrto(T0[2], END['grow'], round((END['grow'] - T0[2]) / 1.22), 0.85, 4, 0.8, 1.0, 1.0, 1.0, ('b', 'f')); cheer(E_['d5'] - 0.2, 0.9, 0.014, 5, 3); cheer(E_['d7'] - 0.1, 1.1, 0.013, 12, 4); play(crowd(3.0, 1), L['d9'] + 0.2, 0.0) ; hit(crowd(3.4, 1) * env(int(3.4 * SR), 0.5, 1.6)[:, None], L['d9'] + 0.9, 0.050, 0, 0.6); wide('D3 A3 D4 F#4 A4', L['d9'], 2.6, 0.080)
# that's all multiplying is
a, z = AT['friends'], AT['sevens']; soft('D3 A3 D4', a, w('d10', 'two', False), 0.036, 1400, 37); play(pad(C_('G2', 'D3', 'B3'), 3.4, 0.8, 1.0, 1300, 38), a - 0.1, 0.030, 0, 0.8); slow(L['d10'] + 0.2, 0.17, box, 0.028, [TH[0], TH[1]], 12, 0.1, 1.0, w('d10', 'two') - 0.1); [(fits(w('d10', x), p, 0.12), play(dum(), w('d10', x), 0.11, 0, 0.3)) for x, p in (('two', 2), ('three', 3), ('five', 5), ('seven', 7))]; a = E_['d10'] + 0.08; wide('D3 A3 D4 F#4 A4 D5', a, 1.6, 0.10, 0.04); hit(dum(), a, 0.16, 0, 0.4)
# teams of seven, of five, of three, of two
a = AT['sevens']; t5 = w('d12', 'fives') - 0.1; t3 = L['d13'] - 0.45; t2 = nth('d13', 'teams', 1) - 0.25; syrto(a, AT['cheer'], 11, 0.72, 0, 0.75, 0.95, 1.0, 1.0, ('b',)); [(patter(t, t + d, 100, 0.055, 0.9), fits(t + d - 0.25, p, 0.12)) for t, d, p in ((t5, 1.7, 5), (t3, 1.15, 3), (t2, 1.05, 2))]; fits(w('d11', 'teams'), 7, 0.10)
a, z = AT['cheer'], AT['gate']; syrto(a, a + 5.2, 4, 1.05, 4, 1.0, 1.1, 1.0, 1.1, ('b', 'a', 'f'), th=TH); wide('D3 A3 D4 F#4 A4', a + 3.9, 2.2, 0.09, 0.1, 1.2); hit(crowd(6.0, 2) * np.interp(np.arange(int(6.0 * SR)) / SR, [0, 0.5, 2.6, 4.2, 6.0], [0, 0.6, 1.0, 0.8, 0])[:, None], w('d14', 'whole', False) - 0.6, 0.085, 0, 0.6); [hit(tick_(1500 + 300 * (i % 4), 0.03, i % 9), a + 1.0 + G.uniform(0, 4.6), 0.030 * G.uniform(0.4, 1), G.uniform(-1, 1), 0.5) for i in range(240)]
# and then, very quietly
def gate(shot_, line, ask_, g=1.0):
    a, z = AT[shot_], END[shot_]; op = w(line, 'opened') - 0.35; play(pad(C_('D3', 'A3'), z - a + 1.0, 1.2, 1.0, 600, 40), a, 0.022 * g, 0, 1.0); creak(op, 1.3, 0.060, 0.0); feet(op + 0.95, op + 2.35, 0.24, 0.040, 0.05); [play(box(m(q), 2.4), L[ask_] - 0.75 + 0.30 * i, 0.034, 0.15 * i, 1.3) for i, q in enumerate(('A5', 'D6'))]; play(ting(m('E6'), 2.6), E_[ask_] + 0.10, 0.060, 0.1, 1.3)
gate('gate', 'd15', 'd16')
a = AT['eleven']; lone(L['e1'] + 0.1, 0.7, 1.4); soft('D2 A2 E3', a, AT['again'], 0.040, 800, 41); play(low(m('D2'), 2.0), L['e1'] + 0.05, 0.09)
# she tries everything on her list
T_ = [L['e2'] - 0.15, L['e4'] - 0.1, nth('e4', 'teams', 1) - 0.05, L['e6'] - 0.10]; zz = T_[1:] + [AT['same']]
for j, (t, z, p, c) in enumerate(zip(T_, zz, (2, 3, 5, 7), ('Bmi', 'G', 'Emi', 'F_m'))): patter(t, t + 1.2, 100, 0.055, 0.9); fits(t + 0.95, p, 0.10, 1.4); [play(dum(), t + 0.36 * i, 0.05 + 0.008 * j, -0.2, 0.2) for i in range(int((z - t) / 0.36))]; play(pad(tuple(CH[c][:4]), z - t + 0.4, 0.2, 0.4, 1000 + 150 * j, 42 + j), t, 0.036, 0, 0.8)
lone(L['e3'] + 0.05, 0.9, 1.0); lone(L['e5'] + 0.05, 0.85, 0.8); lone(nth('e5', 'one', 1), 0.95, 0.8); lone(L['e7'] + 0.05, 1.0, 1.5)
sad(AT['same'] + 0.6, AT['must'], 0.30, 0.050, 4)
# a number that isn't on the list
a, z = AT['must'], one_of('e9', 'eleven', '211') - 0.1; y = w('e8', 'so') - 0.1; soft('G2 D3 G3 B3', a, y, 0.040, 1500, 46); play(strings(C_('A2', 'E3', 'A3', 'C#4'), z - y + 0.2, 1.2, 0.3, 2000), y, 0.080, 0, 0.9); [play(harp(m(q), 1.2), y + (z - y) * i / 14, 0.030 + 0.002 * i, 0.4 * (-1) ** i, 0.8) for i, q in enumerate(('A3', 'C#4', 'E4', 'A4', 'B4', 'C#5', 'E5', 'F#5', 'A5', 'B5', 'C#6', 'E6', 'F#6', 'A6'))]; patter(AT['itself'], z + 0.1, 110, 0.055, 0.9); wide('A2 E3 A3 C#4 E4 A4', z + 0.05, AT['add'] - z + 0.5, 0.105, 0.04, 0.8, 2800); fits(z + 0.05, 211, 0.12); play(ting(m('E6'), 2.6), z + 0.05, 0.06, 0.2, 1.2); hit(dum(), z + 0.05, 0.17, 0, 0.4)
a, z = AT['add'], AT['fetch']; soft('D3 A3', a, z, 0.030, 1100, 47); [brush(t, 0.4, 0.028, 0.15 * i - 0.2, 20 + i) for i, t in enumerate((a + 0.5, a + 1.0, a + 1.35))]; [fits(w('e10', x), p, 0.09, 1.8) for x, p in (('two', 2), ('three', 3), ('five', 5), ('seven', 7))]; fits(one_of('e10', 'hundred', '211') - 0.2, 211, 0.11)
# each of them fetches two hundred and ten more
a, z = AT['fetch'], AT['sea']; t = w('e11', 'fetched') - 0.1; play(strings(C_('G2', 'D3', 'G3', 'B3', 'D4'), z - a + 0.5, 2.0, 0.5, 2000), a, 0.070, 0, 0.9)
def rumble(d): n = int(d * SR); r_ = np.random.default_rng(7); return np.stack([filt(r_.normal(size=n), 90, 700) * (0.8 + 0.2 * np.sin(2 * np.pi * 9 * np.arange(n) / SR + k)) for k in (0, 1)], 1)
d = z - t + 1.2; hit(rumble(d) * np.interp(np.linspace(0, d, int(d * SR)), [0, 1.2, d - 1.6, d], [0, 0.6, 1.0, 0])[:, None], t, 0.085, 0, 0.5); patter(t, z, 170, 0.040, 1.0); [play(dum(), t + 0.30 * i, 0.05 + 0.005 * i, 0, 0.3) for i in range(int((z - t) / 0.30))]; slow(t, 0.17, horn, 0.050, [TH[0], TH[1], TH[2]], -12, 0, 0.9, z - 0.1)
a, z = AT['sea'], AT['gate2']; ch = w('e12', 'cheer') - 0.5; x = w('e12', 'all') - 0.15; wide('D3 A3 D4 F#4 A4', a - 0.05, x - a + 0.6, 0.085, 0.1); wide('B2 F#3 B3 D4 F#4', x, ch - x + 0.4, 0.080, 0.3); wide('D2 A2 D3 A3 D4 F#4 A4 D5', ch, z - ch + 0.3, 0.125, 0.25, 1.1, 3000); slow(a, 0.20, horn, 0.062, [TH[0], TH[1]], -12, 0, 1.0, x + 0.4); slow(ch, 0.20, horn, 0.075, [TH[4], TH[5]], -12, 0, 1.0, z - 0.4); slow(ch, 0.20, flute, 0.034, [TH[4], TH[5]], 12, 0.2, 1.0, z - 0.4); hit(dum(), ch, 0.2, 0, 0.5); hit(kick(42, 0.7), ch, 0.18, 0, 0.5)
d = z - a + 0.2; n = int(d * SR); u = np.arange(n) / SR; swell = np.interp(u, [0, 0.6, ch - a - 0.2, ch - a + 0.6, d - 0.9, d], [0, 0.25, 0.35, 1.0, 0.9, 0]) * (0.72 + 0.28 * np.sin(2 * np.pi * u / 2.3 - 1.2)); cr = np.concatenate([crowd(6.0, 2), crowd(6.0, 3)])[:n]; hit(cr * swell[:, None], a, 0.105, 0, 0.8); hit(rumble(d) * swell[:, None], a, 0.030, 0, 0.6); hit(np.stack([filt(np.random.default_rng(70 + k).normal(size=n), 700, 3800) for k in (0, 1)], 1) * (swell ** 1.5)[:, None], a, 0.022, 0, 0.7)
gate('gate2', 'e13', 'e14', 0.8)
a, z = AT['colors'], AT['laugh']
for i, (x, n) in enumerate((('twos', 2), ('threes', 3), ('fives', 5), ('sevens', 7), ('hundred', 11))): t = (w('e15', x) if x != 'hundred' else one_of('e15', 'hundred', '211')) - 0.05; [play(pizz(m('D5') + (0, 4, 7, 12, 14)[i], 0.4), t + 0.040 * j, 0.060, -0.4 + 0.2 * i, 0.5) for j in range(n)]; play(ting(m('E6'), 1.0), t + 0.040 * n + 0.05, 0.045, 0.3, 0.9)
flow(a, z, ('G', 'A'), 0, 'c', 0.030, 0.06, 0.5); lone(w('e15', 'left'), 0.5, 0.6); a, z = AT['laugh'], AT['seventy']; [play(pizz(m(q), 0.4), a + 0.12 * i, 0.075, 0.2 * (-1) ** i, 0.5) for i, q in enumerate(('A5', 'F#5', 'D5', 'E5', 'A5', 'F#5', 'D5', 'E5', 'D6'))]
a, z = AT['seventy'], AT['either']; t = one_of('e16', '73', 'seventy'); patter(a + 0.7, t, 150, 0.045, 1.0); soft('G2 D3 G3 B3', a, t, 0.040, 1400, 48); wide('E3 B3 E4 G#4 B4', t - 0.05, z - t + 0.4, 0.085, 0.05); [play(ting(q, 1.6), t + 0.06 * i, 0.034, 0.2 * i - 0.2, 1.0) for i, q in enumerate(C_('E6', 'G#6', 'B6'))]
a = L['e17']; [play(pizz(m(q), 0.5), a - 0.2 + 0.24 * i, 0.080, 0.2 * (-1) ** i, 0.5) for i, q in enumerate(('E4', 'G#4', 'A4', 'C#5', 'B4', 'G#4'))]; play(tuba(m('A2'), 0.25), E_['e17'] + 0.10, 0.10, 0, 0.4); play(tuba(m('D2'), 0.45), E_['e17'] + 0.42, 0.11, 0, 0.4)

# ---------------------------------------------------------------- the first stars
a = AT['open2']; soft('D3 A3 E4', a - 0.2, AT['matter'], 0.036, 1200, 50, 1.4, 1.4); [play(box(m(q), 2.6), a + 0.7 + 0.62 * i, 0.026, 0.5 * (-1) ** i, 1.5) for i, q in enumerate(('F#6', 'A5', 'E6', 'D6', 'A5', 'B5', 'E6', 'D6'))]
a, z = AT['matter'], AT['never']; e = (z - a) / 49; CC = ('D9', 'D', 'Gj', 'A', 'D9', 'Bmi', 'G')
for i in range(7): c = CC[i]; t = a + 7 * e * i; play(pad(tuple(CH[c][1:5]), 7 * e + 1.0, 0.5, 0.9, 1300 + 60 * i, 52 + i), t - 0.15, 0.038, 0, 0.9); [play(gut(CH[c][k_] + 12, 1.1), t + j * e, 0.032, 0.3 * (-1) ** j, 0.7) for j, k_ in ((0, 0), (1, 2), (2, 3), (3, 2), (4, 4), (5, 3), (6, 2))]; slow(t, e, flute, 0.028 + 0.002 * i, [(0, TH[i][1])], 0, 0.15, 1.1, z)
a, z = AT['never'], AT['best']; wide('A2 E3 A3 C#4 E4', a - 0.1, L['f3'] - a + 0.6, 0.060, 0.4, 0.5, 1900); t = L['f3']; wide('D2 A2 D3 A3 D4 F#4', t, z - t + 0.9, 0.100, 0.35, 1.0, 2300); slow(t, 0.27, horn, 0.050, [TH[0], TH[1]], -12, -0.05, 1.1, z + 0.6); [play(box(m('D5') + [0, 4, 7, 9, 12, 14, 16, 19][i % 8] + 12 * (i // 8), 2.0), t + 0.3 + 0.20 * i, 0.024 - 0.0005 * i, 0.8 * math.sin(i * 1.3), 1.4) for i in range(18)]
a, z = AT['best'], AT['lookwho']; wide('G2 D3 G3 B3 D4', a, 2.4, 0.066, 0.5, 0.8, 1900); wide('A2 E3 A3 C#4 E4', a + 2.1, z - a - 1.6, 0.066, 0.5, 0.8, 1900); slow(a + 0.1, 0.29, clar, 0.040, [('G', [(3, 'B4'), (2, 'D5'), (2, 'G5')]), ('A', [(3, 'F#5'), (4, 'E5')])], 0, 0.05, 1.1, z)
a, z = AT['lookwho'], AT['next']; t = w('f5', 'one') - 0.05; soft('G2 D3 B3', a, t, 0.036, 1300, 60); play(ting(m('E6'), 2.4), t, 0.060, 0.2, 1.3); play(clar(m('E5'), 1.0), t, 0.045, 0.1, 1.1); k = E_['f5'] - 0.05; wide('D3 A3 D4 F#4 A4', k, z - k + 0.8, 0.080, 0.2, 0.9); play(ting(m('F#6'), 2.6), k, 0.055, 0.2, 1.3); play(ting(m('D6'), 2.6), k + 0.18, 0.045, -0.1, 1.3)

# ---------------------------------------------------------------- a new rule
a, z = AT['next'], AT['sorry2']; syrto(a, z, 4, 0.75, 0, 0.8, 0.5, 1.0, 0.9, ('b',)); patter(a, a + 1.4, 40, 0.035); feet(a, a + 1.3, 0.24, 0.045, 0.1)
lone(E_['g2'] - 0.05, 0.6, 0.9); a, z = AT['change'], AT['joker']; soft('G2 D3 G3 B3', a, z, 0.038, 1300, 61); k = w('g3', 'so') - 0.15; [play(harp(m(q), 1.4), k + 0.13 * i, 0.040, 0.3 * (-1) ** i, 0.9) for i, q in enumerate(('G4', 'A4', 'B4', 'D5', 'E5', 'F#5', 'A5', 'B5', 'D6'))]; soft('A2 E3 A3 C#4 E4', k, z, 0.036, 1700, 62)
a, z = AT['joker'], AT['shirts']; syrto(a, z, 4, 0.72, 0, 0.0, 0.7, 1.0, 1.0); patter(a, a + 1.4, 46, 0.045); t = w('g4', 'joker'); play(ting(m('E6'), 2.0), t, 0.060, 0.2, 1.2); groups(w('g4', 'two') + 0.1, 2, 6, 0.045, 0.055, 0.10); ball(w('g4', 'plays') + 0.45, 0.060, 0)
a, z = AT['shirts'], AT['whistle']; syrto(a, z, 6, 0.74, 0, 0.65, 0.8, 1.0, 1.0, ('b',)); play(ting(m('E6'), 2.2), w('g5', 'yellow') - 0.05, 0.075, 0.2, 1.2); play(ting(m('D6'), 1.4), w('g5', 'red') - 0.05, 0.035, -0.4, 1.0); play(ting(m('A5'), 1.4), w('g5', 'blue') - 0.05, 0.035, 0.4, 1.0)
a = AT['whistle']; bl = w('g6', 'blew'); [play(pizz(m(q), 0.5), a + 0.15 + 0.36 * i, 0.075, 0.1, 0.5) for i, q in enumerate(('D4', 'C#4', 'B3', 'A3', 'G3', 'A3')) if a + 0.15 + 0.36 * i < bl - 0.35]
def pea(d): n = int(d * SR); t = np.arange(n) / SR; k = 0.5 + 0.5 * np.sin(2 * np.pi * 34 * t); return (np.sin(2 * np.pi * (2850 + 90 * k) * t) * (0.35 + 0.65 * k) + 0.5 * np.sin(2 * np.pi * 3080 * t) * (1 - 0.6 * k) + 0.10 * filt(np.random.default_rng(3).normal(size=n), 2000, 5200)) * env(n, 0.012, 0.05)
hit(pea(0.16), bl, 0.050, -0.05, 0.6); hit(pea(0.62), bl + 0.24, 0.055, -0.05, 0.7); patter(bl + 0.5, AT['red'] + 0.3, 60, 0.050, 0.6); cheer(bl + 0.9, 1.1, 0.020, 9, 6)
# the game
a, kk = AT['red'], AT['shoot'] + 1.0; net = kk + 0.70; syrto(a, kk, 10, 1.10, 0, 1.0, 1.15, 1.0, 1.15, ('b', 'a'), th=TH + TB); feet(a, kk - 0.3, 0.125, 0.040, 0.0); patter(a, kk, 20, 0.045, 0.6)
for s0, z0, ps, pe in ((AT['red'], END['red'], 1.75, 2.45), (AT['blue'], END['blue'], 0.95, 1.60)): [ball(s0 + x, 0.042, 0.1) for x in np.arange(0.12, z0 - s0 - 0.1, 0.46) if not ps - 0.2 < x < pe]; ball(s0 + ps, 0.085, -0.1); ball(s0 + pe, 0.055, 0.1)
[ball(AT['run'] + x, 0.055, 0.1) for x in np.arange(0.12, 3.1, 0.46)]; [hit(yay(i * 5 % 24, 0.7, i % 2 == 0), a + 0.7 + 1.15 * i, 0.020, 0.6 * (-1) ** i, 0.5) for i in range(9)]
ball(kk, 0.150, -0.1, True); hit(swish(0.7, 900, 300, 9, 0.6), kk + 0.05, 0.050, 0.1, 0.5); hit(filt(noise(0.35, 900, 5200, 9), 900) * np.exp(-np.arange(int(0.35 * SR)) / SR * 11), net, 0.060, 0.2, 0.5); hit(clank(300, 0.3, 6, 3.0), net, 0.030, 0.2, 0.4); play(strings(C_('A2', 'E3', 'A3', 'C#4', 'G4'), 0.85, 0.5, 0.06, 2600), kk - 0.05, 0.075, 0, 0.7)
z = AT['paint']; syrto(net + 0.06, z, 4, 1.25, 4, 1.0, 1.2, 1.0, 1.2, ('b', 'a', 'f')); hit(kick(44, 0.7), net + 0.06, 0.20, 0, 0.5); hit(crowd(3.4, 4)[:, ::-1] * env(int(3.4 * SR), 0.05, 1.8)[:, None], net + 0.05, 0.040, 0, 0.5); cheer(net + 0.05, 2.6, 0.050, 26, 7); cheer(net + 1.3, 2.4, 0.036, 16, 8)
# half of the rule
a, z = AT['paint'], AT['small']; syrto(a, z - 0.1, 4, 0.72, 0, 0.8, 0.55, 1.0, 0.9, ('b', 'c')); [brush(a + 0.36 * i, 0.34, 0.034, 0.1 + 0.02 * i, i) for i in range(int((w('g8', 'rule') - a) / 0.36))]
# one more, and one more
a, z = AT['small'], AT['fourteen']; creak(a - 0.25, 0.8, 0.045, 0.1); feet(a + 0.1, a + 1.1, 0.20, 0.045, 0.1); soft('A2 E3 G3 C#4', a, z, 0.036, 1300, 63); play(box(m('A5'), 2.0), L['g9'] - 0.30, 0.034, 0, 1.2); play(box(m('D6'), 2.0), L['g9'], 0.034, 0.1, 1.2)
a, z = AT['fourteen'], AT['more']; syrto(a, z, 2, 0.80, 4, 0.7, 0.8, 1.0, 1.0, ('b',)); groups(w('g10', 'two') - 0.05, 2, 7, 0.055, 0.055, 0.10); cheer(a + 0.2, 1.0, 0.018, 7, 9)
a, z = AT['more'], AT['seventeen']; q = lambda k: w('g12', k); syrto(a, q('seventeen') - 0.3, 5, 0.66, 0, 0.0, 0.75, 1.0, 1.0); [feet(q(k) - 0.95, q(k) + 0.35, 0.19, 0.045, -0.2) for k in ('fifteen', 'sixteen', 'seventeen')]; groups(q('fifteen') + 0.05, 3, 5, 0.055, 0.050, 0.09); groups(q('sixteen') + 0.05, 2, 8, 0.055, 0.050, 0.10); lone(q('seventeen') + 0.05, 1.0, 1.2); soft('D3 A3', q('seventeen') - 0.2, z + 0.3, 0.036, 1300, 64)
a, z = AT['seventeen'], AT['always']; e = (z - a) / 14; [play(tek(i % 5), a + e * i, 0.030 + 0.004 * i, -0.2, 0.3) for i in range(14)]; [play(dum(), a + e * i, 0.09, -0.2, 0.3) for i in (0, 3, 5, 7, 10, 12, 13)]; play(strings(C_('A2', 'E3', 'G3', 'C#4', 'E4'), z - a + 0.1, 1.2, 0.08, 2600), a, 0.080, 0, 0.8); cheer(E_['g13'] - 0.2, 1.4, 0.024, 12, 10)
# there will always be a place for one: the lone E walks up to F sharp and is home
a, z = AT['always'], AT['euclid']; t = E_['g14'] - 0.25; syrto(a, t, 4, 1.10, 0, 1.0, 1.1, 1.0, 1.1, ('b', 'a', 'f')); patter(a, a + 3.3, 60, 0.050, 0.8); wide('D3 A3 D4 F#4 A4', a, 2.8, 0.055); play(ting(m('E6'), 1.6), t, 0.075, 0.2, 1.3); play(clar(m('E5'), 0.5), t, 0.050, 0.1, 1.0); t += 0.42; wide('D2 A2 D3 A3 D4 F#4 A4 D5', t, z - t + 1.4, 0.120, 0.05, 1.5, 2800); play(ting(m('F#6'), 3.0), t, 0.080, 0.2, 1.4); play(clar(m('F#5'), 1.4), t, 0.045, 0.1, 1.1); hit(dum(), t, 0.18, 0, 0.4); [play(bouz(m(q), 1.2), t + 0.045 * i, 0.06, -0.2, 0.6) for i, q in enumerate(('D4', 'A4', 'D5', 'F#5', 'A5'))]; cheer(t, 1.2, 0.022, 12, 11)

# ---------------------------------------------------------------- long ago: a lyre and a reed pipe
a, z = AT['euclid'], AT['end']; HM = ('D4', 'A4', 'D5', 'F5', 'E5', 'C5', 'D5', 'A4', 'G4', 'D5', 'C5', 'A4', 'F4', 'A4', 'D5', 'E5', 'D5', 'A4', 'C5', 'D5', 'F5', 'E5', 'D5', 'C5'); [play(harp(m(q), 2.6), a + 0.45 + 0.44 * i, 0.055, 0.3 * (-1) ** i, 0.9) for i, q in enumerate(HM) if a + 0.45 + 0.44 * i < AT['greeks'] - 0.3]; play(pad(C_('D3', 'A3', 'D4'), AT['greeks'] - a + 0.8, 1.2, 1.2, 900, 70), a, 0.034, 0, 0.9)
g1, g2 = AT['greeks'], AT['girl']; e = (g2 - g1) / 28; OLD = [(0, [(3, 'D5'), (2, 'F5'), (2, 'E5')]), (0, [(3, 'D5'), (2, 'C5'), (2, 'A4')]), (0, [(3, 'C5'), (2, 'D5'), (2, 'E5')]), (0, [(5, 'D5'), (2, None)])]; slow(g1, e, acc, 0.040, OLD, 0, 0.2, 1.0); [play(harp(m(q), 1.6), g1 + 7 * e * i + j * e, 0.050, 0.3 * (-1) ** j, 0.7) for i in range(4) for j, q in ((0, 'D4'), (3, 'A4'), (5, 'D5'))]; [play(dum(), g1 + 7 * e * i, 0.060, -0.2, 0.3) for i in range(4)]; [hit(yay(i * 3, 0.7, True), g1 + 0.8 + 1.3 * i, 0.010, 0.4 * (-1) ** i, 1.0) for i in range(5)]; play(pad(C_('D3', 'A3'), g2 - g1 + 0.6, 0.6, 1.0, 900, 71), g1, 0.030, 0, 0.9)
play(pad(C_('F2', 'C3', 'A3', 'E4'), w('h3', 'one') - g2 + 0.4, 0.8, 0.8, 1200, 72), g2, 0.036, 0, 1.0); [play(harp(m(q), 2.4), g2 + 0.2 + 0.72 * i, 0.044, 0.3 * (-1) ** i, 1.0) for i, q in enumerate(('A4', 'C5', 'E5', 'D5', 'C5'))]; t = w('h3', 'one'); play(ting(m('E6'), 3.0), t, 0.075, 0.2, 1.5); play(flute(m('E5'), 1.8), t, 0.040, 0.1, 1.4); play(pad(C_('A2', 'E3', 'A3', 'C#4'), z - t + 0.8, 1.0, 0.8, 1300, 73), t, 0.038, 0, 1.0)
# the end: the whole band, and one more note
a = AT['end']; e = 0.152; z = a + 7 * e * 7; syrto(a, z, 7, 1.05, 0, 1.0, 0.9, 1.0, 1.0, ('b', 'a')); wide('D3 A3 D4 F#4', a - 0.05, 2.4, 0.06); wide('D2 A2 D3 A3 D4 F#4 A4', a + 7 * e * 7, T.LENGTH - z - 0.1, 0.11, 0.05, 0.9, 2600); play(low(m('D2'), 2.0), z, 0.15); [play(bouz(m(q), 1.4), z + 0.05 * i, 0.07, -0.2, 0.6) for i, q in enumerate(('D4', 'A4', 'D5', 'F#5', 'A5', 'D6'))]; hit(dum(), z, 0.16, 0, 0.4); print('the end: last chord at %.2f of %.2f' % (z, T.LENGTH)); play(ting(m('E6'), 1.4), max(z + 0.35, T.LENGTH - 1.75), 0.06, 0.2, 1.4); play(ting(m('F#6'), 1.4), max(z + 0.75, T.LENGTH - 1.30), 0.06, 0.1, 1.4)
feet(a + 5.0, a + 6.9, 0.27, 0.030, -0.6, -0.2)

# ================================================================ the voices
def level(x, d): a = np.sort(np.abs(x))[int(len(x) * 0.6):]; return x * 10 ** (d / 20) / np.sqrt((a ** 2).mean())
inside = lambda t: any(a - 0.1 <= t <= z for a, z in IMAG)
for i, t in L.items():
    who = T.WHO[i]; x = filt(load(i), 85); x = level(x, -16.0 + dict(ari=-1.5, pim=-1.5).get(who, 0)); x = np.tanh(x * 1.1) / 1.1; p = dict(stavros=0.10, niko=-0.10, ari=0.05, pim=0.05).get(who, 0.0); add(voice, pan(x, p) / 0.85, t); add(vwet, x, t, 0.10 if inside(t) else 0.03); a, z = int((t - 0.08) * SR), int((t + len(x) / SR + 0.06) * SR); clean[max(0, a):z] = 1
    if abs(len(x) / SR - T.LEN[i]) > 0.12: print('length differs', i, len(x) / SR, T.LEN[i])
k = int(0.22 * SR); duck = fftconvolve(clean, np.hanning(k) / np.hanning(k).sum(), 'same'); big, room = hall(2.6), hall(1.6, 4200, 2); bed = 1.70 * (music * 1.05 + fx + reverb(wet, big) * 0.45); bed *= (1 - 0.50 * duck)[:, None]
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
np.save(os.path.join(T.ROOT, 'cache', 'bed.npy'), (1.70 * (music * 1.05 + fx + reverb(wet, big) * 0.45)).astype(np.float32))          # the band and the noises alone, for the trailer
np.save(os.path.join(T.ROOT, 'cache', 'fx.npy'), (1.70 * (fx + reverb(wetfx, big) * 0.45)).astype(np.float32))          # and the noises without the band
for i in L:          # every line must stand clear of the band: 11 dB, smoothly
    A, B = int(L[i] * SR), int(E_[i] * SR); r = db(voice[A:B]) - db(bed[A:B])
    if r < 11: g_ = 10 ** ((r - 11) / 20); bed[max(0, A - SR // 4):B + SR // 3] *= np.interp(np.arange(max(0, A - SR // 4), min(N, B + SR // 3)), [A - SR // 4, A, B, B + SR // 3], [1, g_, g_, 1])[:, None]
hush = np.ones(N)          # nearly nothing when the gate opens
for a, z in ((AT['gate'], w('d15', 'opened') - 0.5), (AT['gate2'] + 0.1, w('e13', 'opened') - 0.45)): hush *= np.interp(tt, [a - 0.1, a + 0.5, z, z + 0.1], [1, 0.22, 0.22, 1])
bed *= hush[:, None]; mix = bed + voice + reverb(vwet, room) * 0.8; mix *= (np.minimum(1, tt / 0.15) * np.clip((T.LENGTH - tt) / 0.7, 0, 1) ** 1.2)[:, None]; pk = np.abs(mix).max(); mix = np.tanh(mix * 1.05 / max(1, pk ** 0.5)) if pk > 1 else mix
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); on = clean > 0.5; print('peak %.2f | under the voice: voice %.1f dB, everything else %.1f dB | between lines %.1f dB' % (pk, db(voice[on]), db(bed[on]), db(bed[~on])))
for nm, a in cuts.S: s_ = slice(int(a * SR), int(END[nm] * SR)); print('%-9s %.0f' % (nm, db(bed[s_])), end=' | ')
print(); print('worst lines for the voice:', sorted((round(db(voice[int(L[i] * SR):int(E_[i] * SR)]) - db(bed[int(L[i] * SR):int(E_[i] * SR)]), 1), i) for i in L)[:10])
with wave.open(os.path.join(T.ROOT, 'audio', 'mix.wav'), 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(mix, -1, 1) * 32700).astype('<i2').tobytes())

import captions
