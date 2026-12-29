"""Writes the four pages of the site from one pattern. python tools/site.py  (after tools/web.sh, which makes the films, captions and pictures the pages show)"""
import html, json, os, re, subprocess
import imageio_ffmpeg
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); URL = 'https://toontalk.github.io/euclid/'; REL = 'https://github.com/ToonTalk/euclid/releases/download/films/'; FF = imageio_ffmpeg.get_ffmpeg_exe()
def length(p): h, m, s = re.search(r'Duration: (\d+):(\d+):([\d.]+)', subprocess.run([FF, '-hide_banner', '-i', os.path.join(R, p)], capture_output=True, text=True).stderr).groups(); return int(h) * 3600 + int(m) * 60 + float(s)
def clock(t): t = int(t + 0.5); return '%d:%02d' % (t // 60, t % 60)
def spoken(t): t = int(t + 0.5); m, s = divmod(t, 60); return '%d minute%s %d seconds' % (m, '' if m == 1 else 's', s) if s else '%d minutes' % m
def size(p): n = os.path.getsize(p) / 1e6; return '%d MB' % round(n) if n < 1000 else '%.1f GB' % (n / 1000)
HOME = os.path.dirname(R)
ICON = dict(
    all="%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%230b1430'/%3E%3Cg fill='%23f3e9d0'%3E%3Ccircle cx='9' cy='9' r='2.6'/%3E%3Ccircle cx='16' cy='9' r='2.6'/%3E%3Ccircle cx='9' cy='16' r='2.6'/%3E%3Ccircle cx='16' cy='16' r='2.6'/%3E%3Ccircle cx='9' cy='23' r='2.6'/%3E%3Ccircle cx='16' cy='23' r='2.6'/%3E%3C/g%3E%3Ccircle cx='24' cy='23' r='3.4' fill='%23ffc24a'/%3E%3C/svg%3E",
    pebble="%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%23c79a63'/%3E%3Cg%3E%3Cellipse cx='8.5' cy='13' rx='4' ry='3.2' fill='%236f86a8'/%3E%3Cellipse cx='17.5' cy='13' rx='4' ry='3.2' fill='%23b5583f'/%3E%3Cellipse cx='8.5' cy='21' rx='4' ry='3.2' fill='%23889a63'/%3E%3Cellipse cx='17.5' cy='21' rx='4' ry='3.2' fill='%23594a7a'/%3E%3Cellipse cx='26' cy='21' rx='3.8' ry='3.2' fill='%23fffaf0'/%3E%3C/g%3E%3C/svg%3E",
    lighthouse="%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%23060a16'/%3E%3Cpath d='M16 9 1 4v10zM16 9l15-5v10z' fill='%23ffdf8a' opacity='.55'/%3E%3Cpath d='M12.6 13h6.8l2.4 16H10.2z' fill='%23f1ede4'/%3E%3Cpath d='M12 17h8l.6 4h-9.2zM10.8 25h10.4l.6 4H10.2z' fill='%23d8912f'/%3E%3Crect x='13' y='6.5' width='6' height='6' rx='1' fill='%23fff3c4'/%3E%3Cpath d='M12 6.5 16 3l4 3.5z' fill='%23d8912f'/%3E%3C/svg%3E",
    soccer="%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%23f0c63a'/%3E%3Ccircle cx='16' cy='16' r='11' fill='%23fff' stroke='%231d3f7d' stroke-width='1.6'/%3E%3Cpath d='M16 11.2l4.6 3.3-1.8 5.4h-5.6l-1.8-5.4z' fill='%231d3f7d'/%3E%3Cg stroke='%231d3f7d' stroke-width='1.6'%3E%3Cpath d='M16 11.2V5.4M20.6 14.5l5.6-1.6M18.8 19.9l3.4 4.8M13.2 19.9l-3.4 4.8M11.4 14.5l-5.6-1.6'/%3E%3C/g%3E%3C/svg%3E")
FILMS = dict(
 pebble=dict(name='One More Pebble', look='a watercolor', color='#ffcb85', dir='one-more-pebble-watercolor', story=469.75, full='one-more-pebble-watercolor.mp4', trailer='one-more-pebble-trailer.mp4', pdf='one-more-pebble-poster-A3.pdf',
  line='Do the stubborn numbers ever run out?', short='Long ago, Zuri lays pebbles in rectangles. Some numbers refuse.',
  about='Long ago, beside a lake, Zuri lays pebbles in rectangles. Some numbers refuse, and make only a line. She calls them the stubborn numbers, and she wants to know whether they ever run out. Her little brother Tau always wants one more pebble.',
  proof=[('Prime numbers', 'They are the piles that make only a line. All the other piles, from four up, make a rectangle.'), ('Multiply every prime on a list', 'Rectangles of 2 × 5 pebbles, one for each of 3 red pebbles, make 30. That pile can be laid in twos, in threes and in fives.'), ('Add one', 'Tau brings one more pebble. Now twos, threes and fives all leave one over.')],
  real='Zuri, Tau and their grandmother are made up. The bone in the film is real: it is the <a href="https://ishango.naturalsciences.be/en/en-ishango-20.html">Ishango bone</a>, about 20,000 years old, and one of its columns of notches is 11, 13, 17, 19. Nobody knows what the notches meant to the person who made them.'),
 lighthouse=dict(name='The Last Lighthouse', look='science fiction', color='#9edcff', dir='last-lighthouse', story=10481 / 24, full='the-last-lighthouse.mp4', trailer='the-last-lighthouse-trailer.mp4', pdf='the-last-lighthouse-poster-A3.pdf',
  line='How do you know when you’ve built the last one?', short='In the dark between two galaxies, the last lighthouse is finished. Or is it?',
  about='Ships cross the dark between two galaxies in jumps, one on every beat of a clock. On every beat, a lighthouse has to shine. The Grand Keeper says the last one is built, and there is a party. Kit, the youngest lamplighter, and Tock, a robot that counts everything, are not so sure.',
  proof=[('Prime numbers', 'Lighthouse 3 flashes on beats 3, 6, 9 and so on. A new lighthouse is built only where a beat is still dark, so the lighthouses are the prime numbers.'), ('Multiply every prime on a list', '2 × 3 × 5 is 30. On beat 30, lighthouses 2, 3 and 5 all flash together.'), ('Add one', 'After a flash, every lamp must rest for a beat. So beat 31 is dark.')],
  real='The road, the ships and the lamplighters are made up. The numbers are right: there really are 217 primes up to 1,327, and after it come 33 numbers in a row that are not prime. The lighthouse near the end stood in Alexandria, the city where Euclid is said to have taught. It was built around the time he lived, or soon after.'),
 soccer=dict(name='The One Left Over', look='an oil painting', color='#ffe06b', dir='the-one-left-over', story=10202 / 24, full='the-one-left-over.mp4', trailer='the-one-left-over-trailer.mp4', tdir='trailer/out', pdf='the-one-left-over-poster-A3.pdf',
  line='What do you do with the one left over?', short='Equal teams, nobody left over. And then Thea makes thirteen.',
  about='On a small Greek island there is a rule on the soccer field: equal teams, nobody left over. Thea lives at the top of all the steps, always comes last, and makes twelve children thirteen. So she sits on the wall and thinks about the numbers that never make equal teams, and hopes that they run out.',
  proof=[('Prime numbers', 'They are the crowds that never make equal teams, unless everybody is on one team.'), ('Multiply every prime on a list', 'Two children fetch friends until they are 2 × 3 = 6, then 6 × 5 = 30, then 30 × 7 = 210. That crowd makes teams of two, three, five and seven.'), ('Add one', 'One more child comes through the gate. With 211, every kind of team leaves one over.')],
  real='The island and the children are made up. The crowds are counted: there really are 210, 211 and 44,310 children in those pictures.'))
VERSIONS = dict(
 first=dict(name='One More Pebble, the first version', card='The first version', look='computer animation', dir='one-more-pebble', full='one-more-pebble.mp4', line='The first version, computer-animated', short='Smooth people, real-looking sand and water.',
  about='This is how Zuri’s story was first told, on 25 December 2026. The clay and the watercolor versions were made from it. All three tell the same story, with the same voices and music. Only the pictures are different.',
  how=['The people, the lake, the sky and every pebble are built and lit in Blender, by programs.', 'The notches on the bone in the museum follow the drawing that its discoverer, Jean de Heinzelin, published in 1957.', 'The lines on Euclid’s papyrus aren’t to scale here. The later versions put that right.']),
 clay=dict(name='One More Pebble, in clay', card='In clay', look='a clay animation look', dir='one-more-pebble-clay', full='one-more-pebble-clay.mp4', line='In clay, but without any clay', short='Lumps, thumbprints and a lake of rolled blue clay.',
  about='Here the story looks as if somebody had modeled it in clay and moved it by hand. There is no real clay in it: a program makes every lump and every thumbprint. The story, the voices and the music are those of the first version.',
  how=['There are twelve poses a second, and each one stays for two pictures, as in many clay animations.', 'For every pose the clay is touched again, so skin and clothes change a little, and heads don’t come back to quite the same place.', 'Every mouth is one of seven shapes.', 'The lake is 84 rolls of blue clay that creep toward the shore.']))
def tie(s): return re.sub(r'(\d) ([×+]) (?=\d)', '\\1\u00a0\\2\u00a0', s)          # a product stays on one line
def head(k, title, desc, up, img, kind='video.movie', path=None):
    u = URL + (path or ('' if k == 'all' else k + '/')); e = html.escape
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="{kind}">
<meta property="og:url" content="{u}">
<meta property="og:image" content="{u}{img}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="data:image/svg+xml,{ICON[k]}">
<link rel="stylesheet" href="{up}style.css">
</head>
<body class="{k}">
<main class="wrap">
'''
def video(i, folder, src, cover, label, end=''):
    return f'''  <div class="screen">
    <video id="{i}" controls playsinline preload="metadata" poster="{folder}{cover}" src="{folder}{src}.mp4" aria-label="{html.escape(label)}">
      <track kind="captions" srclang="en" label="English" src="{folder}{src}.vtt">
      <a href="{folder}{src}.mp4">Download the video</a>
    </video>{end}
  </div>
'''
def ask(up): return f'''  <p class="after"><a class="go" href="{up}question/">Ask a question about the film</a> <span>or try the proof with pebbles, or plan a story of your own</span></p>
'''
def over(links, i): return f'''
    <div class="over" data-for="{i}" hidden>
{links}
      <button type="button" class="again">Play the trailer again</button>
    </div>'''
def words(p):
    """Everything said, from the captions, as running text."""
    s = open(os.path.join(R, p), encoding='utf-8').read(); out = [' '.join(b.split('\n')[1:]) for b in re.split(r'\n\s*\n', s) if '-->' in b.split('\n')[0]]; return [(float(b.split('\n')[0].split(' --> ')[0].split(':')[-2]) * 60 + float(b.split('\n')[0].split(' --> ')[0].split(':')[-1]), ' '.join(b.split('\n')[1:])) for b in re.split(r'\n\s*\n', s) if '-->' in b.split('\n')[0]]
def running(q): t = ' '.join(x for _, x in q); S = re.findall(r'.+?[.?!]+["”’]?(?=\s|$)\s*', t); return '\n'.join('<p>%s</p>' % html.escape(''.join(S[i:i + 7]).strip()) for i in range(0, len(S), 7))
CREDIT = '<p>An idea by Ken Kahn. Claude, an AI, wrote the stories and made the pictures and the music in code. The voices are AI-generated, by OpenAI. The scenes were built in <a href="https://www.blender.org/">Blender</a>. The proof is Euclid’s: <i>Elements</i>, Book IX, Proposition 20.</p>\n    <p><a href="https://github.com/ToonTalk/euclid">The programs that made the films</a> are free to use (MIT license).</p>'
def film(k):
    f = FILMS[k]; full = length(k + '/film.mp4'); t = length(k + '/trailer.mp4'); st = f['story']; q = words(k + '/film.vtt'); others = [o for o in FILMS if o != k]; big = os.path.join(HOME, f['dir'], 'out', f['full']); tr = os.path.join(HOME, f['dir'], f.get('tdir', 'out'), f['trailer'])
    p = head(k, f['name'], f['short'] + ' A film about why the prime numbers never run out.', '../', 'cover.jpg')
    p += f'''  <nav><a href="../">Three stories, one proof</a></nav>
  <header>
    <h1>{f['name']}</h1>
    <p class="text">{f['line']}</p>
  </header>

''' + video('film', '', 'film', 'cover.jpg', f['name'] + ', the whole film')
    p += f'''  <div class="parts" data-for="film">
    <button type="button" data-from="0" data-to="{st:.3f}" style="--len:{st:.0f}"><i></i><span>The film</span><small>{clock(st)}</small></button>
    <button type="button" data-from="{st:.3f}" data-to="{full:.3f}" style="--len:{full - st:.0f}"><i></i><span>The Making Of</span><small>{clock(full - st)}</small></button>
  </div>
{ask('../')}  <p class="text story">{f['about']}</p>

  <section>
    <h2>The trailer</h2>
''' + video('trailer', '', 'trailer', 'trailer.jpg', f['name'] + ', the trailer', over(f'      <a class="go" href="#film">Watch the whole film</a>', 'trailer'))
    p += f'''    <p class="after"><a class="go" href="#film">Watch the whole film</a> <span>{spoken(full)}, with the Making Of</span></p>
  </section>

''' + (looks('') if k == 'pebble' else '') + f'''  <section class="text" id="proof">
    <h2>The proof in the film</h2>
    <p>Take any list of prime numbers. This shows that at least one is missing from it.</p>
    <ol class="proof">
''' + ''.join(f'      <li><b>{a}.</b> {b}</li>\n' for a, b in f['proof']) + f'''      <li><b>What divides the new number?</b> Some prime does, because one always does. It is none of those on the list, so the list was missing one. That works for every list, so the primes never run out.</li>
    </ol>
    <h3>What is true, and what is made up</h3>
    <p>{f['real']}</p>
  </section>

  <section class="poster">
    <a href="poster.jpg"><img src="poster.jpg" width="{POSTER[k][0]}" height="{POSTER[k][1]}" alt="Poster for {f['name']}" loading="lazy"></a>
    <div>
      <h2>To keep</h2>
      <ul class="files">
        <li><a href="{f['pdf']}">The poster to print</a><span>A3, PDF, {size(os.path.join(R, k, f['pdf']))}</span></li>
        <li><a href="{REL}{f['full']}">The film in full quality</a><span>MP4, 1080p, {size(big)}</span></li>
        <li><a href="{REL}{f['trailer']}">The trailer in full quality</a><span>MP4, 1080p, {size(tr)}</span></li>
      </ul>
    </div>
  </section>

  <section class="text">
    <h2>Read the words</h2>
    <details><summary>Everything said in the film</summary><div>
{running([x for x in q if x[0] < st - 0.3])}
    </div></details>
    <details><summary>Everything said in the Making Of</summary><div>
{running([x for x in q if x[0] >= st - 0.3])}
    </div></details>
  </section>

  <section>
    <h2>The other two stories</h2>
    <div class="cards two">
{''.join(card(o, '../') for o in others)}    </div>
  </section>

  <footer class="text">
    {CREDIT}
  </footer>
</main>
<script src="../site.js"></script>
</body>
</html>
'''
    open(os.path.join(R, k, 'index.html'), 'w', encoding='utf-8', newline='\n').write(tie(p))
def card(k, up=''):
    f = FILMS[k]; return f'''      <a class="card {k}" href="{up}{k}/"><img src="{up}{k}/cover.jpg" width="1280" height="720" alt="" loading="lazy"><span class="name">{f['name']}</span><span class="what">{f['short']}</span><span class="long">{clock(FULL[k])}, {f['look']}</span></a>
'''
def vcard(v, up): q = VERSIONS[v]; return f'''      <a class="card pebble" href="{up}{v}/"><img src="{up}{v}/cover.jpg" width="1280" height="720" alt="" loading="lazy"><span class="name">{q['card']}</span><span class="what">{q['short']}</span><span class="long">{clock(FULL[v])}, {q['look']}</span></a>
'''
def looks(up, title='The same story in two other looks', text='The story was told three times: first in computer animation, then in clay, and then in watercolor. The voices and the music stayed the same.'): return f'''  <section>
    <h2>{title}</h2>
    <p class="text">{text}</p>
    <div class="cards two">
{''.join(vcard(v, up) for v in VERSIONS)}    </div>
  </section>

'''
def version(v):
    q = VERSIONS[v]; o = next(x for x in VERSIONS if x != v); big = os.path.join(HOME, q['dir'], 'out', q['full']); f = FILMS['pebble']
    p = head('pebble', q['name'], q['about'].split('. ')[0] + '.', '../../', 'cover.jpg', path='pebble/' + v + '/')
    p += f'''  <nav><a href="../../">Three stories, one proof</a><a href="../">One More Pebble</a></nav>
  <header>
    <h1>One More Pebble</h1>
    <p class="text">{q['line']}</p>
  </header>

''' + video('film', '', 'film', 'cover.jpg', q['name'])
    p += ask('../../') + f'''  <p class="text story">{q['about']}</p>

  <section class="text">
    <h2>How it was made</h2>
    <ul class="proof">
''' + ''.join(f'      <li>{x}</li>\n' for x in q['how']) + f'''    </ul>
    <p>The <a href="../#proof">proof in the film</a>, what is true in it, and all the words are on the page of the watercolor version.</p>
    <h3>To keep</h3>
    <ul class="files">
      <li><a href="{REL}{q['full']}">The film in full quality</a><span>MP4, 1080p, {size(big)}</span></li>
    </ul>
  </section>

  <section>
    <h2>The same story in two other looks</h2>
    <div class="cards two">
{vcard(o, '../')}      <a class="card pebble" href="../"><img src="../cover-beach.jpg" width="1280" height="720" alt="" loading="lazy"><span class="name">In watercolor</span><span class="what">As if painted on paper, with a Making Of at the end.</span><span class="long">{clock(FULL['pebble'])}, a watercolor</span></a>
    </div>
  </section>

  <footer class="text">
    {CREDIT}
  </footer>
</main>
<script src="../../site.js"></script>
</body>
</html>
'''
    os.makedirs(os.path.join(R, 'pebble', v), exist_ok=True); open(os.path.join(R, 'pebble', v, 'index.html'), 'w', encoding='utf-8', newline='\n').write(tie(p))
def front():
    p = head('all', 'Three stories, one proof', 'Three films for children about why the prime numbers never run out: pebbles, lighthouses and soccer.', '', 'trailer/cover.jpg', 'website')
    p += '''  <header>
    <h1>Three stories, one proof</h1>
    <p class="text">Do the prime numbers ever run out? Three films for children answer with the same proof, which is more than two thousand years old.</p>
  </header>

''' + video('trailer', 'trailer/', 'trailer', 'cover.jpg', 'The trailer for all three films', over('      <p>See the whole films</p>\n' + ''.join(f'      <a class="go" href="{k}/">{f["name"]}</a>\n' for k, f in FILMS.items()).rstrip('\n'), 'trailer'))
    p += f'''  <p class="after"><span>This is the trailer for all three. The whole films are here:</span></p>
  <div class="cards">
{''.join(card(k) for k in FILMS)}  </div>

  <p class="after"><a href="films/">A short introduction to all five films</a> <span>with the two other versions of One More Pebble</span></p>
''' + looks('pebble/', title='One More Pebble in two other looks', text='Zuri’s story was told three times: first in computer animation, then in clay, and then in watercolor. The voices and the music stayed the same.') + f'''  <section class="text">
    <h2>The proof</h2>
    <p>A prime number can’t be split into equal groups, except into groups of one or one single group: 2, 3, 5, 7, 11, 13 and so on. They get rarer and rarer. Around 2,300 years ago, Euclid showed that they never stop.</p>
    <ol class="proof">
      <li>Take any list of prime numbers, such as 2, 3 and 5.</li>
      <li>Multiply them all: 2 × 3 × 5 = 30. Every prime on the list divides that number.</li>
      <li>Add one: 31. Now each prime on the list leaves one over.</li>
      <li>Some prime divides the new number, because one always does. It isn’t on the list. So every list is missing one.</li>
    </ol>
    <p>The new number doesn’t have to be prime itself. Take 2 and 7: 2 × 7 + 1 = 15, which is 3 × 5. Two primes that were missing.</p>
  </section>

  <section>
    <h2>The posters</h2>
    <div class="posters">
{''.join(f'      <a href="{k}/{f["pdf"]}"><img src="{k}/poster.jpg" width="{POSTER[k][0]}" height="{POSTER[k][1]}" alt="Poster for {f["name"]}" loading="lazy"><span>To print (A3 PDF)</span></a>' + chr(10) for k, f in FILMS.items())}    </div>
  </section>

  <section class="text">
    <h2>To keep</h2>
    <ul class="files">
{''.join(f'      <li><a href="{REL}{f["full"]}">{f["name"]}</a><span>MP4, 1080p, {size(os.path.join(HOME, f["dir"], "out", f["full"]))}</span></li>' + chr(10) for f in FILMS.values())}{''.join(f'      <li><a href="{REL}{q["full"]}">{q["name"]}</a><span>MP4, 1080p, {size(os.path.join(HOME, q["dir"], "out", q["full"]))}</span></li>' + chr(10) for q in VERSIONS.values())}      <li><a href="{REL}three-stories-one-proof.mp4">The trailer for all three</a><span>MP4, 1080p, {size(os.path.join(HOME, 'euclid-trilogy', 'out', 'three-stories-one-proof.mp4'))}</span></li>
    </ul>
  </section>

  <footer class="text">
    {CREDIT}
  </footer>
</main>
<script src="site.js"></script>
</body>
</html>
'''
    open(os.path.join(R, 'index.html'), 'w', encoding='utf-8', newline='\n').write(tie(p))
if __name__ == '__main__':
    from PIL import Image
    POSTER = {k: Image.open(os.path.join(R, k, 'poster.jpg')).size for k in FILMS}; FULL = {**{k: length(k + '/film.mp4') for k in FILMS}, **{v: length('pebble/%s/film.mp4' % v) for v in VERSIONS}}; [film(k) for k in FILMS]; [version(v) for v in VERSIONS]; front(); print('written', {k: clock(v) for k, v in FULL.items()})
