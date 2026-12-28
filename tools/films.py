"""Writes films/index.html: one self-contained page (pictures inside) that introduces the five films. python tools/films.py"""
import base64, io
from pathlib import Path
from PIL import Image
SITE = Path(__file__).resolve().parent.parent; WEB = 'https://toontalk.github.io/euclid/'

def pic(path, wide):
    im = Image.open(SITE / path).convert('RGB'); im = im.resize((wide, round(wide * im.height / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'JPEG', quality=84, optimize=True, progressive=True)
    return f'src="data:image/jpeg;base64,{base64.b64encode(b.getvalue()).decode()}" width="{im.width}" height="{im.height}"'

ICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%230b1430'/%3E%3Cg fill='%23f3e9d0'%3E"
        + ''.join(f"%3Ccircle cx='{x}' cy='{y}' r='2.6'/%3E" for y in (9, 16, 23) for x in (9, 16)) + "%3C/g%3E%3Ccircle cx='24' cy='23' r='3.4' fill='%23ffc24a'/%3E%3C/svg%3E")
stones = ''.join(f'<ellipse cx="{18 + x * 32}" cy="{16 + y * 30}" rx="{12.5 - (x * 3 + y) % 3 * 0.8:.1f}" ry="{10 - (x + y * 2) % 3 * 0.7:.1f}"/>' for y in range(5) for x in range(6))

HTML = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The primes never run out</title>
<meta name="description" content="Three stories for children, told in five films, about Euclid’s proof that the prime numbers never run out.">
<meta property="og:title" content="The primes never run out">
<meta property="og:description" content="Three stories for children, told in five films, about Euclid’s proof that the prime numbers never run out.">
<meta property="og:type" content="website">
<meta property="og:url" content="{WEB}films/">
<meta property="og:image" content="{WEB}trailer/cover.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{ICON}">
<style>
:root {{ --hand: "Segoe Print", "Bradley Hand", "Chalkboard SE", "Comic Neue", cursive; --sign: Bahnschrift, "DIN Alternate", "Segoe UI", system-ui, sans-serif; --face: "Segoe UI", system-ui, -apple-system, "Helvetica Neue", sans-serif; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; font: 18px/1.6 var(--face); background: #0b1226; color: #f4eee0; }}
.band {{ background: var(--ground); color: var(--text); padding: 72px 0; }}
.wrap {{ width: min(1120px, 100% - 40px); margin-inline: auto; }}
.night {{ --ground: #0b1226; --text: #f4eee0; --quiet: #b6bdd0; --accent: #ffcb85; --on: #14182a; }}
.pebble {{ --ground: #f8f2e6; --text: #3a2f28; --quiet: #6b5b4e; --accent: #9a4a25; --on: #fffaf0; }}
.lighthouse {{ --ground: #020308; --text: #f4eee0; --quiet: #b6bdd0; --accent: #ffdf8a; --on: #14182a; }}
.soccer {{ --ground: #1b4e9b; --text: #fff8ea; --quiet: #d5e0f2; --accent: #ffe06b; --on: #17325f; }}
h1, h2, h3 {{ font-family: var(--hand); line-height: 1.25; margin: 0; text-wrap: balance; }}
h1 {{ font-size: clamp(2.3rem, 6vw, 4rem); line-height: 1.15; }}
h2 {{ font-size: clamp(1.8rem, 4vw, 2.6rem); }}
.lighthouse h2 {{ font-family: var(--sign); }}
.night h2 {{ font-size: 1.6rem; }}
p {{ margin: 16px 0 0; max-width: 40rem; text-wrap: pretty; }}
a {{ color: var(--accent); text-underline-offset: 3px; }}
:focus-visible {{ outline: 3px solid var(--accent); outline-offset: 4px; }}
.top {{ display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 56px; align-items: center; }}
.top p {{ font-size: 1.2rem; color: var(--quiet); }}
.top svg {{ display: block; width: 260px; height: auto; }}
.three {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 24px; margin-top: 28px; }}
.look {{ display: block; color: var(--text); text-decoration: none; }}
.look img, .shot img {{ display: block; width: 100%; height: auto; border-radius: 8px; }}
.look strong {{ display: block; margin-top: 12px; font-size: 1.15rem; line-height: 1.35; color: var(--accent); text-decoration: underline; text-underline-offset: 4px; }}
.look span {{ display: block; color: var(--quiet); line-height: 1.45; }}
.side {{ display: grid; grid-template-columns: minmax(0, 7fr) minmax(0, 5fr); gap: 48px; align-items: center; }}
.watch {{ display: flex; flex-wrap: wrap; align-items: center; gap: 12px 20px; margin-top: 24px; }}
.watch span {{ color: var(--quiet); font-size: 1rem; }}
.go {{ display: inline-block; padding: 11px 24px; border-radius: 999px; background: var(--accent); color: var(--on); font-weight: 600; text-decoration: none; }}
.go:hover, .look:hover img, .shot:hover img {{ filter: brightness(1.08); }}
.long {{ color: var(--quiet); }}
.pair {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 56px; }}
footer {{ margin-top: 56px; color: var(--quiet); font-size: 0.95rem; }}
footer p {{ max-width: 46rem; }}
@media (max-width: 760px) {{
  body {{ font-size: 17px; }} .band {{ padding: 52px 0; }}
  .top, .three, .side, .pair {{ grid-template-columns: 1fr; gap: 32px; }}
  .top svg {{ width: 190px; }}
}}
</style>
</head>
<body>
<main>
<header class="band night"><div class="wrap top">
  <div>
    <h1>The primes never run out</h1>
    <p>Three stories for children, told in five films. They all show the same proof, which Euclid wrote down about 2,300 years ago.</p>
    <p class="watch"><a class="go" href="{WEB}">Watch the trailer for all three</a> <span>1:08</span></p>
  </div>
  <svg viewBox="0 0 232 152" role="img" aria-label="Thirty pebbles in a rectangle, and one more that doesn’t fit"><g fill="#cfc7b4">{stones}</g><ellipse cx="216" cy="136" rx="13" ry="10.5" fill="#ffc24a"/></svg>
</div></header>

<section class="band pebble"><div class="wrap">
  <h2>One More Pebble</h2>
  <p>About 20,000 years ago, beside a lake in Africa, Zuri lays pebbles in rectangles. Some numbers refuse, and make only a line. She calls them stubborn, and she wants to know whether they ever run out. Her little brother Tau always wants one more pebble.</p>
  <p>The story was told three times, with the same voices and music. This is one moment from each film:</p>
  <div class="three">
    <a class="look" href="{WEB}pebble/first/"><img {pic('pebble/first/cover.jpg', 800)} alt="Zuri and Tau on the beach, in computer animation"><strong>Computer animation</strong><span>The first version. 7:50</span></a>
    <a class="look" href="{WEB}pebble/clay/"><img {pic('pebble/clay/cover.jpg', 800)} alt="The same moment, as if made of clay"><strong>Clay</strong><span>It looks modeled by hand, but there is no real clay in it. 7:50</span></a>
    <a class="look" href="{WEB}pebble/"><img {pic('pebble/cover-beach.jpg', 800)} alt="The same moment, as if painted in watercolor"><strong>Watercolor</strong><span>As if painted on paper, with a Making Of at the end. 11:02</span></a>
  </div>
  <p class="watch"><a href="{WEB}pebble/#trailer">Watch the trailer</a> <span>1:10, from the watercolor version</span></p>
  <p>Zuri is made up, but the bone in her story is real. The <a href="https://en.wikipedia.org/wiki/Ishango_bone">Ishango bone</a> is about 20,000 years old, and one of its columns of notches is 11, 13, 17 and 19. Nobody knows why.</p>
</div></section>

<section class="band lighthouse"><div class="wrap side">
  <a class="shot" href="{WEB}lighthouse/" tabindex="-1" aria-hidden="true"><img {pic('lighthouse/cover.jpg', 1120)} alt=""></a>
  <div>
    <h2>The Last Lighthouse</h2>
    <p>Ships cross the dark between two galaxies in jumps, one on every beat of a clock, and on every beat a lighthouse has to shine. The Grand Keeper says the last one is built. Kit, the youngest lamplighter, and Tock, a robot that counts everything, are not so sure.</p>
    <p class="watch"><a class="go" href="{WEB}lighthouse/">Watch The Last Lighthouse</a> <a href="{WEB}lighthouse/#trailer">Watch the trailer</a></p>
    <p class="long">Science fiction. 9:54, with a Making Of. The trailer is 1:10</p>
  </div>
</div></section>

<section class="band soccer"><div class="wrap side">
  <a class="shot" href="{WEB}soccer/" tabindex="-1" aria-hidden="true"><img {pic('soccer/cover.jpg', 1120)} alt=""></a>
  <div>
    <h2>The One Left Over</h2>
    <p>On a small Greek island there is a rule on the soccer field: equal teams, nobody left over. Thea always comes last, and makes twelve children thirteen. She thinks about the numbers that never make equal teams, and hopes that they run out.</p>
    <p class="watch"><a class="go" href="{WEB}soccer/">Watch The One Left Over</a> <a href="{WEB}soccer/#trailer">Watch the trailer</a></p>
    <p class="long">It looks like an oil painting. 9:54, with a Making Of. The trailer is 1:11</p>
  </div>
</div></section>

<section class="band night"><div class="wrap">
  <div class="pair">
    <div>
      <h2>The proof</h2>
      <p>Take any list of prime numbers, such as 2, 3 and 5. Multiply them all: 30. Add one: 31. Now every prime on the list leaves one over. But some prime has to divide the new number, so your list was missing one. That happens with every list.</p>
      <p><a href="https://en.wikipedia.org/wiki/Euclid%27s_theorem#Euclid%27s_proof">Euclid’s proof on Wikipedia</a></p>
    </div>
    <div>
      <h2>How the films came about</h2>
      <p>Ken Kahn had the idea. Claude, an AI, wrote the stories and made the films in code. Ken’s post shows what the prompts were:</p>
      <p><a href="https://docs.google.com/document/d/1lby-3bB2ye6y4ZhF2TM_2JmfkwxX27K4VF7D1hzuMDs/edit?usp=sharing">Claude made three animated stories about Euclid’s proof that there is no limit to the prime numbers</a></p>
    </div>
  </div>
  <footer><p>The voices are AI-generated, by OpenAI. Posters and full-quality copies are on <a href="{WEB}">the films’ own site</a>.</p></footer>
</div></section>
</main>
</body>
</html>
'''
(SITE / 'films').mkdir(exist_ok=True); (SITE / 'films/index.html').write_text(HTML, encoding='utf-8', newline='\n')
print('films/index.html', round(len(HTML.encode()) / 1000), 'KB')
