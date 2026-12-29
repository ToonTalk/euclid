# One More Pebble

An eight-minute story film (7:55) that proves there are infinitely many prime numbers, for a girl who is fascinated by prehistoric people. Made on 25 December 2026; the multiplication scene was added the same day, and then three lines got new words, every hand that holds something was remade, and the bone was remodeled on the real one. On the web: <https://toontalk.github.io/euclid/pebble/first/>.

Zuri lives beside a great lake in Africa 20,000 years ago and lays out pebbles in rectangles. Some numbers will not make one, only a long thin line; she calls them stubborn. Her little brother Tau spoils every rectangle with one more pebble, and that joke turns out to be the proof.

- `out/one-more-pebble.mp4`: the film, 1920 × 1080, with captions that can be turned on in players that see them (Windows Media Player does not, inside an .mp4). `out/one-more-pebble.mkv`: the same picture and sound with subtitles Media Player can turn on and off, made by `tools/subtitles.sh`. `out/one-more-pebble-small.mp4`: the copy for a phone. `out/film.srt`: the captions by themselves.

The last screen gives the address of the page that answers questions about the film, <https://toontalk.github.io/euclid/question/>. It was added on 29 December 2026 by `python tools/ask.py make first` in the `euclid` folder, which makes the last seconds again, five seconds longer; run it after `tools/finish.py`.

## The proof, and where each step is

| Step | In the film |
|---|---|
| A composite number is one that makes a rectangle with at least two rows and two columns; a prime makes only a line | 12 and 13, then 2 to 7. One is "just a pebble" |
| Primes thin out: 114 to 126 are all composite, so perhaps they stop | the long walk after 113, and then 127 |
| Multiplying is doing the same thing over and over: a rectangle for every pebble in a line, and take one pebble away each time, so an empty line means done | two rows of five, laid down once for each of the three red pebbles: 10 + 10 + 10 = 3 × 2 × 5 = 30 |
| Every one of the primes divides that pile, and the pile shows why | end to end: rows of 2; one from each rectangle: rows of 3; stacked: rows of 5 |
| Add one and every one leaves one over, because each needs a whole new row and gets one pebble | 2 × 3 × 5 + 1 = 31 |
| The new number need not be prime itself | 2 × 7 + 1 = 15 = 3 × 5 |
| Every composite number has a prime factor: the short side of its thinnest rectangle | 24 as 4 × 6, then 2 × 12 |
| So any list of primes misses one, and there is no last prime | the bone with every stubborn number on it, among the stars |

`python tools/plan.py` works out every arrangement and checks the arithmetic, that the primes are prime, and that no two pebbles overlap.

## What is real

Zuri, Tau and Grandmother are made up. The bone is real: the [Ishango bone](https://ishango.naturalsciences.be/en/en-ishango-20.html), found in 1950 by Jean de Heinzelin beside Lake Edward, in what is now the Democratic Republic of the Congo, and kept by the Royal Belgian Institute of Natural Sciences in Brussels. It is about 10 cm long, with a piece of quartz in one end and 168 notches in three columns; one column is 11, 13, 17, 19. It is usually dated to about 20,000 years ago, and the museum puts the site at about 25,000. Nobody knows what the notches mean, and the film says so. In the film every notch of the dug-up bone is where it is on the drawing its discoverer published in 1957 (`tools/ishango.py`: three columns, 60 + 48 + 60 = 168, read by eye from the copy in [arXiv:2504.06412](https://arxiv.org/html/2504.06412v3)); the shape is measured on the museum's photographs there. When the bone turns on its stand it shows the middle column: 3, 6, 4, 8, 10, 5, 5, 7. Two liberties: the bone in Zuri's hands has only the column of primes, and a bare end to hold it by. The proof is [Euclid's, Elements IX.20](https://mathcs.clarku.edu/~djoyce/java/elements/bookIX/propIX20.html).

## How it is made

Everything is made in code: Blender (EEVEE) for the pictures, numpy for the music (thumb piano, bone flute, hand drums) and the sounds, and OpenAI voices for the lines in `script.json`.

| Step | Command |
|---|---|
| Voices | `python tools/narrate.py`, `python tools/takes.py` |
| When everything happens | `tools/timing.py`; the pebbles are in `tools/plan.py` |
| A few test pictures | `bash cache/tryat.sh <name> 3 640 girl:0.9 last:0.5` |
| Rough film | `bash cache/rough.sh` |
| Soundtrack and captions | `python tools/sound.py` |
| All pictures | `bash tools/render.sh` (goes on from where it stopped) |
| The film | `python tools/finish.py 6` (every shot becomes a piece in `cache/pieces`; only shots whose pictures changed are made again) |
| Phone copy | `bash tools/small.sh out/one-more-pebble.mp4` |
| Copy with subtitles for Windows, and the subtitles as text | `sh tools/subtitles.sh`, `python tools/words.py` |
| Close pictures of a hand holding something | `blender -b -P tools/griptest.py -- <folder> ball zuri` (or `rod man`, `tip zuri`, `flint zuri`) |
| The bone from four sides | `blender -b -P tools/bonetest.py -- <picture> [hers]` |
| Checks | `blender -b -P cache/turncheck.py -- tools/film.py girl,count,spoiled` (whether a held thing turns inside the hand; it must say 0 for the hand that holds it), `python cache/jumps.py 0 11235`, `python tools/snaps.py out/one-more-pebble-small.mp4` (single pictures that jump; in close-ups most are talking mouths), `python tools/check_sound.py <sound file only>` |

To change a line, edit `script.json` and record it again; the timing follows the recordings, so the pictures from that point on have to be rendered again.

The film was seven minutes long at first. The multiplication scene (lines `q1` to `r3`) and the line `f8` start everything after them a whole number of pictures later (`WAS` in `tools/timing.py`), so the other pictures were kept under new numbers. If one of those shots ever changes, render the whole shot again and not a part of it: things that sway or blink depend on the time.

A hand that holds something is shaped for it: `Person.grasp('ball' | 'rod' | 'tip', radius)` in `tools/folk.py` bends the fingers round the thing, and `Rg`/`Lg` in a pose puts the thing, not the hand, at the given place. A held pebble also turns with the hand and never inside it: `fit(pebble, hand)` once, at the moment it is picked up or let go, then `hold(..., lies(pebble, hand))`. A pebble that is let go falls from where the hand was (`let_go` in `tools/film.py`).

Nothing should switch in a single picture. `turn(person, pose, pose, u)` in `tools/film.py` blends any two poses. `daybreak` is one slow dawn across the four shots from the last night picture to Grandmother's answer. Where the story moves to another time of day at a cut, `MELT` in `tools/finish.py` makes a short dissolve.
