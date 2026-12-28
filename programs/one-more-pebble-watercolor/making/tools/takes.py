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
NUM = {str(i): w for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split())}
NUM.update({'20000': 'twenty thousand', '30': 'thirty', '31': 'thirty one', '113': 'a hundred and thirteen', '127': 'a hundred and twenty seven', '1950': 'nineteen fifty', '2300': 'two thousand three hundred', '1957': 'nineteen fifty seven', '5600': 'five thousand six hundred'})
def words(s): s = re.sub(r'(?<=\d),(?=\d)', '', s.lower().replace('’', "'")); s = re.sub(r'\d+', lambda m: NUM.get(m[0], m[0]), s); s = s.replace('nineteen fifty', '1950x').replace('tao', 'tau').replace('one hundred', 'a hundred').replace('zuri', 'zuri'); return re.findall(r"[a-z0-9']+", s)
P = os.path.join(ROOT, 'audio', 'words.json'); res = json.load(open(P, encoding='utf-8')) if os.path.exists(P) else {}
def bad(l, heard):
    a, b = words(l['text']), words(heard); return [(' '.join(a[i:j]), ' '.join(b[k:m])) for t, i, j, k, m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if t != 'equal']
def take(a):
    l, k = a; q = dict(l, id=f"{l['id']}_t{k}"); f = os.path.join(ROOT, 'audio', 'raw', q['id'] + '.wav')
    for i in range(4):
        try: return l['id'], k, one(q)[1]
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
    c = [(k, r) for i, k, r in T if i == l['id']]; med = np.median([r['length'] for _, r in c]); score = lambda r: (len(bad(l, r['heard'])), r['length'] if r['length'] > 0.8 * med else 99); k, r = min(c, key=lambda q: score(q[1])); b = bad(l, r['heard'])
    os.replace(os.path.join(ROOT, 'audio', f"{l['id']}_t{k}.wav"), os.path.join(ROOT, 'audio', l['id'] + '.wav')); res[l['id']] = dict(r, text=l['text']); print(l['id'], 'take', k, [x['length'] for _, x in c], 'CHECK ' + str(b) if b else 'ok')
    for j, _ in c:
        f = os.path.join(ROOT, 'audio', f"{l['id']}_t{j}.wav")
        if os.path.exists(f): os.remove(f)
json.dump({l['id']: res[l['id']] for l in S['lines'] if l['id'] in res}, open(P, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); print('total speech %.1f s' % sum(r['length'] for r in res.values()))
