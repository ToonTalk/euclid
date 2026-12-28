"""The subtitles as plain text, one a line: number, start, words. python tools/words.py  ->  out/one-more-pebble-watercolor-subtitles.txt"""
import os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); rows = []
for b in re.split(r'\n\s*\n', open(os.path.join(R, 'out', 'film.srt'), encoding='utf-8-sig').read().strip()):
    l = b.split('\n'); h, m, s = re.match(r'(\d+):(\d+):(\d+)', l[1]).groups(); rows.append('%3d   %d:%s   %s' % (int(l[0]), int(h) * 60 + int(m), s, ' '.join(l[2:])))
open(os.path.join(R, 'out', 'one-more-pebble-watercolor-subtitles.txt'), 'w', encoding='utf-8-sig', newline='\r\n').write('One More Pebble: the subtitles\nNumber, start time, words\n\n' + '\n'.join(rows) + '\n'); print(len(rows), 'lines')
