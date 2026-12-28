"""Record several takes of each line, listen to each with a speech recognizer, and keep the best one that has every word.
python tools/takes.py [-n takes] [ids...]     no ids = every line without a good take. Writes audio/<id>.wav and audio/words.json"""
import json, os, re, sys, time, wave, uuid, difflib
from concurrent.futures import ThreadPoolExecutor
import numpy as np
sys.argv, ARG = sys.argv[:1], sys.argv[1:]
import importlib.util
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); src = open(os.path.join(ROOT, 'tools', 'narrate.py'), encoding='utf-8').read().split("\nold = os.path.join")[0]; exec(compile(src.replace('__file__', repr(os.path.join(ROOT, 'tools', 'narrate.py'))), 'narrate', 'exec'))
n = 3
if ARG[:1] == ['-n']: n = int(ARG[1]); ARG = ARG[2:]
ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split(); TENS = 'zero ten twenty thirty forty fifty sixty seventy eighty ninety'.split()
def say(n):
    """A number in words, the way the script says it."""
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + (' ' + ONES[n % 10] if n % 10 else '')
    if n < 1000: return ONES[n // 100] + ' hundred' + (' and ' + say(n % 100) if n % 100 else '')
    return say(n // 1000) + ' thousand' + ('' if not n % 1000 else ' and ' + say(n % 1000) if n % 1000 < 100 else ' ' + say(n % 1000))
def words(s):
    s = re.sub(r'(?<=\d),(?=\d)', '', s.lower().replace('\u2019', "'").replace('\u00d7', ' times ')); s = re.sub(r'\d+', lambda m: ' ' + say(int(m[0])) + ' ', s).replace('two thousand three hundred', '2300x').replace('light years', 'lightyears').replace('light-years', 'lightyears').replace('moustache', 'mustache').replace('further', 'farther').replace('alright', 'all right'); return re.findall(r"[a-z0-9']+", s.replace('-', ' '))
P = os.path.join(ROOT, 'audio', 'words.json'); res = json.load(open(P, encoding='utf-8')) if os.path.exists(P) else {}
def bad(l, heard):
    a, b = words(l['text']), words(heard); return [(' '.join(a[i:j]), ' '.join(b[k:m])) for t, i, j, k, m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if t != 'equal']
LOW = dict(thea=235, theaj=245, niko=225, ari=250, pim=250)          # children should not sound too low
def f0(i):
    """How high a take sounds, in hertz."""
    with wave.open(os.path.join(ROOT, 'audio', i + '.wav')) as f: sr = f.getframerate(); x = np.frombuffer(f.readframes(f.getnframes()), '<i2') / 32768
    v = []
    for k in range(0, len(x) - 2048, 1024):
        s = x[k:k + 2048] * np.hanning(2048)
        if np.sqrt((s ** 2).mean()) > 0.02: c = np.correlate(s, s, 'full')[2047:]; j = sr // 500 + int(np.argmax(c[sr // 500:sr // 70])); v += [sr / j] if c[j] > 0.45 * c[0] else []
    return float(np.median(v)) if v else 0.0
def take(a):
    l, k = a; q = dict(l, id=f"{l['id']}_t{k}"); f = os.path.join(ROOT, 'audio', 'raw', q['id'] + '.wav')
    for i in range(4):
        try: r = one(q)[1]; return l['id'], k, dict(r, f0=round(f0(q['id'])))
        except Exception as e:                       # a silent take, or the service is busy
            err = e; time.sleep(1 + 2 * i)
            if os.path.exists(f): os.remove(f)
    raise err
L = [l for l in S['lines'] if (l['id'] in ARG if ARG else (l['id'] not in res or res[l['id']].get('text') != l['text'] or bad(l, res[l['id']]['heard'])))]
for l in L:
    for k in range(n):
        f = os.path.join(ROOT, 'audio', 'raw', f"{l['id']}_t{k}.wav")
        if os.path.exists(f): os.remove(f)
with ThreadPoolExecutor(12) as ex: T = list(ex.map(take, [(l, k) for l in L for k in range(n)]))
for l in L:
    c = [(k, r) for i, k, r in T if i == l['id']]; med = np.median([r['length'] for _, r in c]); score = lambda r: (len(bad(l, r['heard'])), max(0, LOW.get(l['who'], 0) - r['f0']) // 12, r['length'] if r['length'] > 0.8 * med else 99); k, r = min(c, key=lambda q: score(q[1])); b = bad(l, r['heard'])
    os.replace(os.path.join(ROOT, 'audio', f"{l['id']}_t{k}.wav"), os.path.join(ROOT, 'audio', l['id'] + '.wav')); res[l['id']] = dict(r, text=l['text']); print(l['id'], 'take', k, [(x['length'], x['f0']) for _, x in c], 'CHECK ' + str(b) if b else 'ok')
    for j, _ in c:
        f = os.path.join(ROOT, 'audio', f"{l['id']}_t{j}.wav")
        if os.path.exists(f): os.remove(f)
json.dump({l['id']: res[l['id']] for l in S['lines'] if l['id'] in res}, open(P, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); print('total speech %.1f s' % sum(r['length'] for r in res.values()))
