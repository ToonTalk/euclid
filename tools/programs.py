"""Copies the programs that made the films into programs/, without the places where they lie on one computer. python tools/programs.py"""
import os, re, shutil
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); H = os.path.dirname(R); OUT = os.path.join(R, 'programs'); n = 0
if os.path.isdir(OUT): shutil.rmtree(OUT)
for d in ('one-more-pebble', 'one-more-pebble-clay', 'one-more-pebble-watercolor', 'last-lighthouse', 'the-one-left-over', 'euclid-trilogy'):
    for root, dirs, files in os.walk(os.path.join(H, d)):
        dirs[:] = [x for x in dirs if x not in ('cache', 'frames', 'out', 'raw', '__pycache__', 'test') and not x.startswith('frames_')]
        for f in files + (['bl.sh'] if root == os.path.join(H, d) and os.path.exists(os.path.join(root, 'cache', 'bl.sh')) else []):
            p = os.path.join(root, 'cache', f) if f == 'bl.sh' else os.path.join(root, f)
            if not f.endswith(('.py', '.sh', '.md', '.json')): continue
            s = open(p, encoding='utf-8').read(); s = re.sub(r"(?i)(/c|c:)[\\/]+users[\\/]+\w+[\\/]+", '../', s); o = os.path.join(OUT, os.path.relpath(p, H)); os.makedirs(os.path.dirname(o), exist_ok=True); open(o, 'w', encoding='utf-8', newline='\n').write(s); n += 1
print(n, 'files')
