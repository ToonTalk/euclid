"""Captions in short pieces, each on screen while it is said. python tools/captions.py  ->  out/film.srt"""
import os, re, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timing as T
L, E_ = T.L, T.E_
caps = []
for l in T.SC['lines']:
    i = l['id']; S_ = re.findall(r'.+?(?:[.?!]+(?=\s|$)|$)\s*', l['text']); P_ = []
    for s in S_:          # sentences, joined while they are short and cut at a comma when they are long
        s = s.strip()
        if not s: continue
        if P_ and len(P_[-1]) + len(s) < 74: P_[-1] += ' ' + s
        elif len(s) > 84: h = min((x.end() for x in re.finditer(r'[,:]\s', s)), key=lambda e: abs(e - len(s) / 2), default=None) or s.rfind(' ', 0, len(s) // 2 + 6) + 1; P_ += [s[:h].strip(), s[h:].strip()]
        else: P_.append(s)
    ws = T.W[i]['words']; n = sum(len(x) for x in P_); c = 0; st_ = [L[i]]
    lo = 1
    for x in P_[:-1]:
        c += len(x); q = c / n * T.LEN[i]; best = min(range(lo, len(ws)), key=lambda k: abs(ws[k][1] / T.tempo(i) - q) - 1.6 * (ws[k][1] - ws[k - 1][2])); lo = best + 1; st_.append(L[i] + ws[best][1] / T.tempo(i) - 0.05)
    caps += [[a, z, x] for a, z, x in zip(st_, st_[1:] + [E_[i] + 0.35], P_)]
caps.sort()
for a, z in zip(caps, caps[1:]): a[1] = min(a[1], z[0] - 0.02)
def wrap(s):
    if len(s) <= 44: return s
    h = min((x.start() for x in re.finditer(' ', s)), key=lambda e: abs(e - len(s) / 2)); return s[:h] + '\n' + s[h + 1:]
st = lambda t: '%02d:%02d:%02d,%03d' % (t // 3600, t // 60 % 60, t % 60, round(t % 1 * 1000) % 1000); open(os.path.join(T.ROOT, 'out', 'film.srt'), 'w', encoding='utf-8').write('\n'.join('%d\n%s --> %s\n%s\n' % (i + 1, st(a), st(z), wrap(s)) for i, (a, z, s) in enumerate(caps))); print(len(caps), 'captions, longest %d letters, shortest %.1f s' % (max(len(c[2]) for c in caps), min(c[1] - c[0] for c in caps)))
