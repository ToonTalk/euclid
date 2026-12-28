"""The band: every instrument and noise, made from sums. They come from the family films; tools/sound.py plays them."""
import json, os, re, subprocess, sys, wave
import numpy as np
import imageio_ffmpeg
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timing as T
SR = 48000; N = int(T.LENGTH * SR); rng = np.random.default_rng(4); L = T.L
NOTE = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def m(s): return 12 * (int(s[-1]) + 1) + NOTE[s[0]] + s.count('#') - s.count('b')          # 'F#4' to a MIDI number
hz = lambda n: 440 * 2 ** ((n - 69) / 12)


def filt(x, lo=None, hi=None, order=2):
    if lo: x = sosfilt(butter(order, lo, 'high', fs=SR, output='sos'), x, axis=0)
    if hi: x = sosfilt(butter(order, hi, 'low', fs=SR, output='sos'), x, axis=0)
    return x
def env(n, a, r, curve=1.0):
    e = np.ones(n); a, r = min(n, int(a * SR)), min(n, int(r * SR))
    if a: e[:a] *= np.linspace(0, 1, a) ** curve
    if r: e[-r:] *= np.linspace(1, 0, r) ** curve
    return e
def pan(x, p):
    a = (np.clip(p, -1, 1) + 1) * np.pi / 4; return np.stack([x * np.cos(a), x * np.sin(a)], 1) * 1.2
def add(bus, x, t, g=1.0):
    if x.ndim == 1: x = np.stack([x, x], 1)
    i = int(t * SR); j = max(0, -i); i = max(0, i); n = min(len(x) - j, N - i)
    if n > 0: bus[i:i + n] += g * x[j:j + n]
def hall(sec, dark=5000, seed=1):
    n = int(sec * SR); x = np.random.default_rng(seed).normal(size=(n, 2)) * np.exp(-6.2 * np.arange(n) / n)[:, None]; x = filt(x, 200, dark); x[: int(0.012 * SR)] *= 0.2; return x / np.sqrt((x ** 2).sum(0))
def reverb(x, ir): return np.stack([fftconvolve(x[:, k], ir[:, k])[:len(x)] for k in (0, 1)], 1)


# ---------------------------------------------------------------- instruments
def harp(q, dur=2.6):
    """A plucked string: every overtone dies away faster than the one below it."""
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(q); x = np.zeros(n); d0 = 1.1 + f / 420
    for k in range(1, min(13, int(9000 / f)) + 1): x += np.sin(2 * np.pi * f * k * t * (1 + 0.00012 * k * k)) * np.sin(np.pi * k * 0.19) / k ** 1.15 * np.exp(-t * d0 * (0.75 + 0.42 * k))
    x[: int(0.004 * SR)] += np.random.default_rng(q).normal(size=int(0.004 * SR)) * 0.05; return filt(x, 60) * env(n, 0.0015, 0.25)
def bell(q, dur=2.6):
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(q); return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * d) for k, a, d in ((1, 1, 2.0), (2.0, 0.22, 3.6), (2.76, 0.18, 6), (5.4, 0.07, 12))) * env(n, 0.002, 0.1) * 0.5
def flute(q, dur, seed=0):
    n = int(dur * SR); t = np.arange(n) / SR; v = 1 + 0.0042 * np.sin(2 * np.pi * 5.1 * t) * np.clip((t - 0.22) / 0.35, 0, 1); ph = 2 * np.pi * np.cumsum(hz(q) * v) / SR; b = filt(np.random.default_rng(seed + q).normal(size=n), hz(q) * 0.8, min(hz(q) * 2.4, 15000)); return (np.sin(ph) + 0.24 * np.sin(2 * ph) + 0.09 * np.sin(3 * ph) + 0.035 * b) * env(n, 0.07, 0.16) * (0.9 + 0.1 * np.sin(2 * np.pi * 5.1 * t)) * 0.5
def strings(notes, dur, a=0.7, r=0.9, bright=2200):
    n = int(dur * SR); t = np.arange(n) / SR; out = np.zeros((n, 2))
    for q in notes:
        for i in range(5):
            f = hz(q + rng.normal(0, 0.055)); vb = 0.0028 * np.sin(2 * np.pi * rng.uniform(4.6, 6.0) * t + rng.uniform(0, 6)); ph = 2 * np.pi * np.cumsum(f * (1 + vb)) / SR + rng.uniform(0, 6); x = np.zeros(n)
            for k in range(1, min(10, int(7000 / f)) + 1): x += np.sin(k * ph) / k ** 1.3
            out += pan(x, rng.uniform(-0.8, 0.8)) * 0.2
    return filt(out, 90, bright) * env(n, a, r, 1.3)[:, None] / len(notes) ** 0.6
def pizz(q, dur=0.45): n = int(dur * SR); t = np.arange(n) / SR; f = hz(q); return sum(np.sin(2 * np.pi * f * k * t) / k ** 1.3 * np.exp(-t * (9 + 5 * k)) for k in range(1, 7)) * env(n, 0.002, 0.05)
def low(q, dur): n = int(dur * SR); t = np.arange(n) / SR; f = hz(q); return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t) + 0.15 * np.sin(6 * np.pi * f * t)) * np.exp(-t * 1.6) * env(n, 0.01, 0.3)
def noise(dur, lo, hi, seed=0): return filt(np.random.default_rng(seed).normal(size=int(dur * SR)), lo, hi)
def swish(dur, f0, f1, seed=0, width=0.5):
    n = int(dur * SR); x = np.random.default_rng(seed).normal(size=n); out = np.zeros(n); c = np.log(np.geomspace(f0, f1, n))
    for b in np.geomspace(min(f0, f1) * 0.8, max(f0, f1) * 1.25, 12): out += filt(x, b * 0.86, b * 1.16) * np.exp(-((c - np.log(b)) / width) ** 2)
    return out * np.sin(np.linspace(0, np.pi, n)) ** 1.5 / (np.abs(out).max() + 1e-9)
def bird(seed):
    """A short phrase of whistles, every one sliding up or down."""
    r = np.random.default_rng(seed); out = []; f0 = r.uniform(2600, 4300)
    for _ in range(r.integers(2, 6)): d = r.uniform(0.05, 0.13); n = int(d * SR); u = np.linspace(0, 1, n); f = f0 * r.uniform(0.85, 1.2) * (1 + r.uniform(-0.25, 0.28) * u + 0.05 * np.sin(2 * np.pi * r.uniform(1, 4) * u)); out += [np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * u) ** 1.2, np.zeros(int(r.uniform(0.03, 0.09) * SR))]
    return np.concatenate(out)


music, fx, wet, voice, vwet = (np.zeros((N, 2)) for _ in range(5)); clean = np.zeros(N)
def play(x, t, g, p=0.0, w=0.5): s = pan(x, p) if x.ndim == 1 else x; add(music, s, t, g); add(wet, s, t, g * w)
def hit(x, t, g, p=0.0, w=0.3): s = pan(x, p) if x.ndim == 1 else x; add(fx, s, t, g); add(wet, s, t, g * w)

CH = dict(G=('G2', 'D3', 'G3', 'B3', 'D4', 'G4'), Em=('E2', 'B2', 'G3', 'B3', 'E4', 'G4'), C=('C3', 'G3', 'C4', 'E4', 'G4', 'C5'), D=('D3', 'A3', 'D4', 'F#4', 'A4', 'D5'), Am=('A2', 'E3', 'A3', 'C4', 'E4', 'A4'), Bm=('B2', 'F#3', 'B3', 'D4', 'F#4', 'B4'), Gb=('B2', 'D3', 'G3', 'B3', 'D4', 'G4'), Cm=('C3', 'G3', 'C4', 'Eb4', 'G4', 'C5'), D7=('D3', 'A3', 'C4', 'F#4', 'A4', 'D5'))
CH = {k: [m(x) for x in v] for k, v in CH.items()}



# ---------------------------------------------------------------- more instruments: a small brass-and-strings band with a workshop for its drums
def marimba(q, dur=0.7): n = int(dur * SR); t = np.arange(n) / SR; f = hz(q); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 6.5) + 0.30 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 19) + 0.10 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 45)) * env(n, 0.0015, 0.05)
def horn(q, dur, a=0.05):
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(q) * (1 + 0.003 * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - 0.25) / 0.3, 0, 1)); ph = 2 * np.pi * np.cumsum(f) / SR; b = env(n, a, min(0.2, dur * 0.4)); return sum(np.sin(k * ph) / k ** 1.25 * b ** (0.7 + 0.32 * k) for k in range(1, 11)) * 0.42
def tick_(f=5200, d=0.05, seed=1): n = int(d * SR); t = np.arange(n) / SR; return filt(np.random.default_rng(seed).normal(size=n), f * 0.6, min(f * 1.7, 20000)) * np.exp(-t * 90)
def clank(f, d=0.5, seed=1, damp=1.0):
    """A metal strip that lands: bending waves of a free bar, each with its own fading."""
    n = int(d * SR); t = np.arange(n) / SR; r = np.random.default_rng(seed); x = np.zeros(n)
    for k, g in ((1.0, 1.0), (2.756, 0.8), (5.404, 0.55), (8.933, 0.32), (13.34, 0.16)):
        fr = f * k * r.uniform(0.985, 1.015)
        if fr < 18000: x += g * np.sin(2 * np.pi * fr * t + r.uniform(0, 6)) * np.exp(-t * damp * (9 + 5.5 * k))
    m_ = int(0.004 * SR); x[:m_] += r.normal(size=m_) * 0.5; return x * env(n, 0.0004, 0.03) * 0.5
def knock(f=260, d=0.16, seed=1): n = int(d * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.4 * t)) * np.exp(-t * 42) * 0.7 + filt(np.random.default_rng(seed).normal(size=n), 400, 3500) * np.exp(-t * 90) * 0.3
def ratchet(t, dur, rate=24, g=0.05, p=0.0):
    for i in range(int(dur * rate)): hit(tick_(3600 + 500 * (i % 3), 0.03, i), t + i / rate, g * (0.7 + 0.3 * (i % 2)), p, 0.2)
def motor(dur, f0, f1, seed=0, buzz=0.5):
    """A small electric motor; f0 to f1 is how its whine glides."""
    n = int(dur * SR); t = np.arange(n) / SR; f = np.linspace(f0, f1, n) * (1 + 0.012 * np.sin(2 * np.pi * 7 * t)); ph = 2 * np.pi * np.cumsum(f) / SR; x = sum(np.sin(ph * k) / k ** 0.9 for k in (1, 2, 3, 5, 7)) * 0.3 + buzz * filt(np.random.default_rng(seed).normal(size=n), 600, 2600) * 0.12; return filt(x, 120, 3800) * env(n, min(0.08, dur * 0.3), min(0.12, dur * 0.4))
def beep(notes, d=0.10, gap=0.03, slide=0.12):
    """How Pip talks: round little tones that slide."""
    out = []
    for q in notes:
        n = int(d * SR); u = np.linspace(0, 1, n); f = hz(q) * (1 + slide * (u - 0.5)); ph = 2 * np.pi * np.cumsum(f) / SR; out += [(np.sin(ph) + 0.28 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)) * np.sin(np.pi * u) ** 0.5, np.zeros(int(gap * SR))]
    return np.concatenate(out)
def boing(f0=190, d=0.6): n = int(d * SR); t = np.arange(n) / SR; f = f0 * (1 + 0.30 * np.sin(2 * np.pi * 11 * t) * np.exp(-t * 5)); ph = 2 * np.pi * np.cumsum(f) / SR; return sum(np.sin(ph * k) / k for k in (1, 2, 3, 4)) * np.exp(-t * 6) * 0.4
def groan(dur, f0, f1, seed): n = int(dur * SR); t = np.arange(n) / SR; f = np.linspace(f0, f1, n) * (1 + 0.10 * np.sin(2 * np.pi * 3.1 * t + seed) + 0.03 * np.sin(2 * np.pi * 17 * t)); ph = np.cumsum(f) / SR; x = np.sign(np.sin(2 * np.pi * ph)) * (0.4 + 0.6 * (np.sin(2 * np.pi * 29 * t + seed) > 0)); return filt(x, 300, 2600) * env(n, 0.08, 0.15) * 0.3

CH.update({k: [m(x) for x in v] for k, v in dict(F=('F2', 'C3', 'F3', 'A3', 'C4', 'F4'), Bb=('Bb2', 'F3', 'Bb3', 'D4', 'F4', 'Bb4'), C7=('C3', 'G3', 'Bb3', 'E4', 'G4', 'C5'), Dm=('D3', 'A3', 'D4', 'F4', 'A4', 'D5'), Gm=('G2', 'D3', 'G3', 'Bb3', 'D4', 'G4'), Csus=('C3', 'G3', 'C4', 'F4', 'G4', 'C5'), Dim=('B2', 'F3', 'Ab3', 'D4', 'F4', 'B4')).items()})


def march(t0, t1, bars, tune=(), g=1.0, oom=0.13, plk=0.11, drum=0.10, pad=0.0, lead=marimba, lead_g=0.13, eighths=True, bright=2200):
    """Bars of four beats that fill the time exactly: bass, off-beat plucks, and a drum kit of ticks, knocks and tins. tune: (bar, beat, note, beats)."""
    B = (t1 - t0) / len(bars); b = B / 4
    for i, c in enumerate(bars):
        n = CH[c]; t = t0 + i * B
        if pad: play(strings(n[1:5], B + 0.6, 0.25, 0.6, bright), t - 0.10, pad * g, 0, 0.6)
        for j in range(4):
            u = t + j * b; play(low(n[0] + (7 if j == 2 else 0), b * 0.9), u, oom * g * (1 if j % 2 == 0 else 0.0), 0, 0.15)
            if j % 2 == 0: hit(knock(150 + 20 * (j == 2), 0.16, i * 4 + j), u, drum * g * 1.1, -0.1, 0.2)
            for q in (n[2], n[3], n[4]): play(pizz(q + 12, 0.30), u + (b / 2 if eighths else (b if j % 2 == 0 else 9e9)), plk * g * 0.55, 0.25, 0.35)
            hit(tick_(6500, 0.05, i * 4 + j), u + b / 2, drum * g * 0.45, 0.35, 0.2)
            if j % 2: hit(clank(1900, 0.12, 3, 4.0), u, drum * g * 0.35, 0.2, 0.3)
    for bar, beat, q, ln in tune: play(lead(m(q), max(0.25, ln * b * 0.95) if lead is horn else 0.8), t0 + bar * B + beat * b, lead_g * g, -0.12, 0.7)


def gliss(t, notes, d, g=0.09, inst=harp, p=(-0.5, 0.5)):
    for i, q in enumerate(notes): u = i / max(1, len(notes) - 1); play(inst(q), t + d * u, g * (0.7 + 0.3 * u), p[0] + (p[1] - p[0]) * u, 0.9)



def box(q, dur=1.8):
    """A music box: a small steel tooth."""
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(q); return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * d) for k, a, d in ((1, 1, 2.6), (2.0, 0.12, 5), (3.01, 0.20, 7), (6.2, 0.05, 16))) * env(n, 0.002, 0.2) * 0.5
def engine(dur, f0, f1=None, g0=1.0, g1=1.0, seed=0):
    """Brrrrm: a little toy motor, round and soft. f0 to f1: how fast it putters."""
    n = int(dur * SR); t = np.arange(n) / SR; f = np.linspace(f0, f1 or f0, n) * (1 + 0.02 * np.sin(2 * np.pi * 3.1 * t + seed)); ph = np.cumsum(f) / SR; p = ph % 1.0; puff = np.exp(-p * 5.0) * np.sin(2 * np.pi * p * 2.0); tone = 0.5 * np.sin(2 * np.pi * ph * 2) + 0.35 * np.sin(2 * np.pi * ph * 4 + 0.5) + 0.2 * np.sin(2 * np.pi * ph * 6); air = filt(np.random.default_rng(seed).normal(size=n), 200, 1100) * (0.4 + 0.6 * np.exp(-p * 4)) * 0.28
    return filt(puff * 0.8 + tone * 0.55 + air, 60, 1500) * np.linspace(g0, g1, n) * env(n, min(0.25, dur * 0.3), min(0.4, dur * 0.4)) * 0.6
def slide(f0, f1, d, wob=0.0, curve=1.0):
    """A slide whistle."""
    n = int(d * SR); u = np.linspace(0, 1, n); f = f0 * (f1 / f0) ** (u ** curve) * (1 + wob * np.sin(2 * np.pi * 7 * u * d)); ph = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(ph) + 0.12 * np.sin(2 * ph) + 0.05 * np.sin(3 * ph)) * env(n, 0.03, min(0.12, d * 0.4)) * 0.4
def plop(f=420, d=0.14): n = int(d * SR); t = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(f * (1 + 1.3 * np.exp(-t * 0) * (t / d) ** 0.7)) / SR; return np.sin(ph) * np.exp(-t * 22) * env(n, 0.003, 0.03) * 0.8          # a bubble
def poof(d=0.5, seed=1): return swish(d, 900, 320, seed, 0.8)
def giggle(q, n=4): return beep([q + (3 if i % 2 else 0) - i // 2 for i in range(n)], 0.07, 0.035, 0.18)


# ---------------------------------------------------------------- the score, in C: gentle, simple and always coming back to the same little tune
r = np.random.default_rng(8)
CH.update({k: [m(x) for x in v] for k, v in dict(G7=('G2', 'D3', 'F3', 'B3', 'D4', 'G4'), Fm=('F2', 'C3', 'F3', 'Ab3', 'C4', 'F4')).items()})
def dance(t0, t1, bars, tune=(), g=1.0, lead=(marimba, box), lead_g=(0.10, 0.075), pad=0.05, bass=0.11, plk=0.075, shake=0.05, bright=2200, beats=4):
    """Soft bars that fill the time exactly: warm strings, plucked chords, a bass, a shaker, and the tune on two instruments at once."""
    B = (t1 - t0) / len(bars); b = B / beats
    for i, c in enumerate(bars):
        n = CH[c]; t = t0 + i * B
        if pad: play(strings(n[1:5], B + 0.7, 0.30, 0.7, bright), t - 0.12, pad * g, 0, 0.7)
        for j in range(beats):
            u = t + j * b
            if bass and j % 2 == 0: play(low(n[0] + (7 if j == 2 else 0), b * 1.6), u, bass * g, 0, 0.2)
            if plk: [play(harp(q + 12, 1.2), u + (b / 2 if j % 2 == 0 else 0), plk * g * 0.6, 0.3 * (k - 1), 0.5) for k, q in enumerate((n[2], n[3], n[4])) if (j + k) % 2 == 0]
            if shake: hit(tick_(6200, 0.06, i * 4 + j), u + b / 2, shake * g * 0.55, 0.3, 0.2); hit(tick_(4300, 0.05, j), u, shake * g * 0.30, -0.3, 0.2)
    for bar, beat, q, ln in tune:
        for ins, lg, up in zip(lead, lead_g, (0, 12)): play(ins(m(q) + up, 1.6) if ins is not horn else ins(m(q), ln * b * 0.95), t0 + bar * B + beat * b, lg * g, -0.15 + 0.3 * (up > 0), 0.8)

def jingle(d=0.35, seed=1):
    """Sleigh bells: many tiny bells at once."""
    n = int(d * SR); t = np.arange(n) / SR; r_ = np.random.default_rng(seed); return sum(np.sin(2 * np.pi * f * t + r_.uniform(0, 6)) * np.exp(-t * r_.uniform(12, 26)) for f in r_.uniform(4200, 9800, 16)) * env(n, 0.002, 0.05) * 0.10
def pan_drum(q, dur=1.1):
    """A steel drum: a bright bloom just after the stroke, with a shimmer."""
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(q); return sum(a * np.sin(2 * np.pi * f * k * t * (1 + 0.0010 * np.sin(2 * np.pi * 6 * t))) * np.exp(-t * d) * (1 - 0.6 * np.exp(-t * w)) for k, a, d, w in ((1, 1.0, 3.6, 300), (2.0, 0.55, 5.0, 60), (3.01, 0.26, 7.5, 40), (4.02, 0.14, 10, 40), (0.5, 0.10, 6, 300))) * env(n, 0.002, 0.12) * 0.55
def splash_(d=1.6, seed=1, lo=250, hi=5200):
    """Water thrown up, and the drops that fall back."""
    n = int(d * SR); t = np.arange(n) / SR; r_ = np.random.default_rng(seed); x = filt(r_.normal(size=n), lo, hi) * (np.exp(-t * 6.5) + 0.35 * np.exp(-((t - 0.38) / 0.22) ** 2)) * env(n, 0.012, 0.4)
    for _ in range(46): u = r_.uniform(0.25, d - 0.2); k = plop(r_.uniform(500, 1500), 0.07); a = int(u * SR); m_ = min(len(k), n - a); x[a:a + m_] += k[:m_] * r_.uniform(0.05, 0.30) * np.exp(-u * 1.2)
    return x * 0.6
def tune(t0, beat, notes, ins, g, up=0, p=-0.1, w=0.8, d=1.6):
    """notes: (beats, note or None) one after the other."""
    t = t0
    for b, q in notes:
        if q: play(ins(m(q) + up, d) if ins is not horn else ins(m(q) + up, b * beat * 0.95), t, g, p, w)
        t += b * beat
    return t

