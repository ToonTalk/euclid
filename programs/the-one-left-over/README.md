# The One Left Over

A story film (7:05, with a Making Of 9:59) that proves there are infinitely many prime numbers, for a child who is excited about soccer. It looks like an animation painted in oils. Made on 27 December 2026. On the web: <https://toontalk.github.io/euclid/soccer/>.

On a small Greek island there is a rule on the soccer field: equal teams, nobody left over. Thea lives at the top of all the steps, always comes last, and makes twelve children thirteen. So she sits on the wall and thinks about the numbers that never make equal teams, and hopes that they run out. They don't, and the child who proves it is the one left over. Then she changes the rule.

- `out/the-one-left-over.mp4`: the film, 1920 × 1080, with captions that can be turned on in players that see them (Windows Media Player does not, inside an .mp4). `out/the-one-left-over.mkv`: the same picture and sound with subtitles Media Player can turn on and off. `out/the-one-left-over-small.mp4`: the copy for a phone. `out/film.srt`: the captions by themselves.
- `STORY.md`: every word, with what is seen.
- `poster/out/`: the poster, A3 at 300 dots per inch (`.png`, `.pdf` to print, and a small `.jpg`). `trailer/out/the-one-left-over-trailer.mp4`: the trailer, 1:05. The trailer for this film together with *One More Pebble* and *The Last Lighthouse* is in `../euclid-trilogy`.

## The proof, and where each step is

| Step | In the film |
|---|---|
| A number that makes no equal teams is prime ("one-team numbers") | Thea's olives: 2, 3, 5, 7, 11, 13 |
| They get rarer, so perhaps they run out | what she hopes for |
| Every number from two on has a prime that divides it: if a team can still be split, split it again | "Because if a team can still be split, I just split it again" |
| Multiply all the primes on the list: that crowd makes teams of every one of them | friends fetch friends: 2, 2 × 3 = 6, 6 × 5 = 30, 30 × 7 = 210, then the same 210 in fives, threes and twos |
| One more child, and every kind of team leaves one over | 211 |
| So some prime was not on the list; sometimes it is the new number itself | 211 is prime |
| Sometimes it only divides the new number | 210 × 211 + 1 = 44,311 = 73 × 607 |
| Any list is missing one, so they never run out | "It doesn't matter how long my list is" |

`python tools/plan.py` checks the numbers, and that every crowd has as many children as the label says. The crowds in the pictures are counted, not suggested: 210 children, 211, and 44,310.

In the music every one-team number has a note of its own, and the one left over is always a lone E. It finds its way home, up to F sharp, on "there will always be a place for one".

## What is real

The people and the island are made up. The proof is [Euclid's, Elements IX.20](https://mathcs.clarku.edu/~djoyce/java/elements/bookIX/propIX20.html). Coaches do use a joker, a neutral player who plays for the team with the ball. The Greek ball game is [episkyros](https://en.wikipedia.org/wiki/Episkyros): two teams, and a line of stones across the middle; the film claims no more than that. No picture of Euclid from his own time exists, so his face is invented.

## How it is made

Everything is made in code: Blender (EEVEE) records twelve poses a second, a painter written in Python paints every one of them with brushstrokes, numpy makes the music and the sounds, and OpenAI voices speak the lines in `script.json`.

| Step | Command |
|---|---|
| Script and voices | `python tools/mkscript.py`, `python tools/narrate.py`, `python tools/takes.py` |
| When everything happens | `tools/timing.py`; the shots: `tools/cuts.py` |
| A few test pictures | `bash cache/bl.sh film.py --at grow:0.9,sea:0.5 --height 540 --out C:/…/cache/t1` |
| Soundtrack and captions | `python tools/sound.py` |
| All pictures | `bash cache/bl.sh film.py --part 0/2` and `--part 1/2` (they go on from where they stopped) |
| Painting them | `python tools/paintfilm.py --part 0/3` and so on (only pictures that are newer than their painting) |
| The film | `python tools/finish.py` |
| A rough film from the small pictures in `cache/rough` | `python tools/finish.py rough` |
| Phone copy, and the copy with subtitles for Windows | `bash tools/small.sh out/the-one-left-over.mp4`, `sh tools/subtitles.sh` |
| Checks | `python tools/plan.py`, `python tools/check_sound.py <sound file>` |
| Did the painter lose anything? Every thing in a picture must keep its own color | `python tools/lost.py 4 3` (every fourth painting, three at once) |
| Poster | `bash poster/cache/full.sh` |
| Trailer | `python trailer/tools/sound.py`, `python trailer/tools/picture.py tag`, `python trailer/tools/picture.py 2`, `python trailer/tools/join.py` |
| Search for things that jump, without drawing anything | `bash cache/bl.sh pops.py 0/1 [shots a,b]` |

`oil.py` is the painter: long strokes first, then shorter ones where there is detail, laid along the shapes, with paint that is thick enough to catch the light. `island.py`, `sets.py` and `base.py` are the places, `kids.py` and `folk.py` the people, `crowd.py` and `plan.py` the crowds, `stage.py` cameras and acting, `shots_a.py`, `shots_b.py`, `shots_c.py` the 69 shots, `band.py` the instruments.

The recorder gives every thing in a picture a number of its own (up to 2,031; children in crowds from 1,024), so that the painter knows which strokes belong together. Two things must never share a number: when they did, a girl lost her legs in the grass. That is what `lost.py` looks for.

If a shot changes, record and paint the whole shot again: swaying and blinking depend on the time.

## The Making Of

`making/` holds the last part of the film: the notes that changed the story, how a painting grows stroke by stroke, and how Thea once lost her legs. `out/the-one-left-over-story.mp4` is the film without it, `out/the-making-of.mp4` is that part alone.

    python making/tools/mkscript.py; python making/tools/narrate.py          # the words and the voices
    python making/tools/timing.py                                            # when everything happens
    bash cache/bl.sh ../making/tools/theater.py wall                         # the white wall with its writing; the same with "island 0:104:1 104"
    python making/tools/zoom.py layers; python making/tools/zoom.py light; python making/tools/zoom.py legs
    python making/tools/pages.py part 0/3                                    # and 1/3 and 2/3: paints it
    python making/tools/sound.py                                             # the film's own band, and the captions
    python making/tools/join.py                                              # behind the film, as a chapter of its own

The last screen gives the address of the page that answers questions about the film, <https://toontalk.github.io/euclid/question/>. It was added on 29 December 2026 by `python tools/ask.py make soccer` in the `euclid` folder, which makes the last seconds again, five seconds longer; run it after `making/tools/join.py`. Its page on the wall is `ask` in `making/pages.json`, made by `making/tools/theater.py wall ask`.
