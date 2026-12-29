# Three stories, one proof

Three films for children about why the prime numbers never run out, all with the same proof: Euclid's, from about 2,300 years ago.

**Watch them: <https://toontalk.github.io/euclid/>**

| Film | Picture of the proof | Look |
| --- | --- | --- |
| [One More Pebble](https://toontalk.github.io/euclid/pebble/) | pebbles that make rectangles, and one more pebble | watercolor |
| [The Last Lighthouse](https://toontalk.github.io/euclid/lighthouse/) | lighthouses that all flash at once, and the beat after | science fiction |
| [The One Left Over](https://toontalk.github.io/euclid/soccer/) | teams with nobody left over, and one more child | oil paint |

*One More Pebble* was made three times, with the same story, voices and music: [first in computer animation](https://toontalk.github.io/euclid/pebble/first/), then [in clay](https://toontalk.github.io/euclid/pebble/clay/) (a clay look; there is no real clay in it), and then in watercolor.

Each of the three films in the table has a Making Of at its end, a trailer and a poster, and there is one trailer for all three. Captions can be switched on in every video.

The copies on the pages are smaller, because GitHub takes no file over 100 MB. The films in full quality are under [Releases](https://github.com/ToonTalk/euclid/releases).

## What is here

- `index.html`, `pebble/`, `lighthouse/`, `soccer/`, `trailer/`: the site, with the web copies of the films. `tools/site.py` writes the pages, `tools/web.sh` and `tools/pictures.py` make what they show. `films/` is one page that introduces all five films, written by `tools/films.py`.
- `question/`: *One more question*, a page that answers questions about the three films, helps try the proof with pebbles, and helps plan a film of your own. This copy is made for [Gemini](https://gemini.google.com/) Canvas, where Gemini answers; opened on its own, the scenes, the pebble table and the notebook work, and it shows how to make a Canvas of it.
- `programs/`: the programs that made the films, one folder for each film and version, and one for the trailer of all three. Each has a README. They need [Blender](https://www.blender.org/) 5.2, Python with numpy, scipy and Pillow, and ffmpeg. The voices need an OpenAI key. The recordings and the rendered pictures are not included.

## Who made it

An idea by Ken Kahn. Claude, an AI, wrote the stories and made the pictures and the music in code. The voices are AI-generated, by OpenAI. The proof is Euclid's: *Elements*, Book IX, Proposition 20.

MIT license.
