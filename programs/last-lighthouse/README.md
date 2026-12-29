# The Last Lighthouse

A story film (7:16, with a Making Of 9:59) that proves there are infinitely many prime numbers, for a child who loves science fiction. Made on 26 December 2026. On the web: <https://toontalk.github.io/euclid/lighthouse/>.

Ships cross the Long Dark between two galaxies in jumps, one on every beat of the clock, and on every beat a lighthouse has to shine. Lighthouse number 3 flashes on beats 3, 6, 9 and so on. The lamplighters build a new one only where it is dark, so the lighthouses are the prime numbers. The Grand Keeper declares them finished at 217. Kit, the youngest lamplighter, and Tock, a robot that counts everything, stop the party.

- `out/the-last-lighthouse.mp4`: the film, 1920 × 1080, with captions that can be turned on in players that see them (Windows Media Player does not, inside an .mp4). `out/the-last-lighthouse.mkv`: the same picture and sound with subtitles Media Player can turn on and off. `out/the-last-lighthouse-small.mp4`: the copy for a phone. `out/film.srt`: the captions by themselves.

## The proof, and where each step is

| Step | In the film |
|---|---|
| A lighthouse is built on every beat where no earlier one shines, which is the sieve of Eratosthenes: the built ones are exactly the primes | the first road, beats 1 to 13 |
| Primes thin out, so perhaps they stop: 1,328 to 1,360 are 33 beats in a row that are all lit | after lighthouse 1,327 |
| Two neighboring beats have no lighthouse in common, because a lamp must rest for at least one beat after a flash | the one rule, on lighthouse 3 |
| Multiply all the numbers on the list: every lighthouse flashes on that beat | 2 × 3 × 5 = 30, counted up in twos, threes and fives |
| So one beat later every one of them is resting | 31 is dark |
| The new number need not be prime itself: then a light shines that was not on the list | 2 × 3 × 5 × 7 × 11 × 13 + 1 = 30,031 = 59 × 509 |
| Either way any list of primes is missing one, so there is no last prime | "Any list. Every list." |

`python tools/plan.py` checks all of it: that the rule builds exactly the primes, that there are 217 up to 1,327, that no earlier stretch of lit beats was as long as 33, that the next dark beat is 1,361, that the product of all 217 has 566 digits, and that all of them flash on it and none on the next. The lights that flash in the last count before the great flash are the true ones: *m* beats before it, the lighthouses whose numbers go into *m*. In the music every lighthouse has a note of its own, so wherever beats are counted you hear the arithmetic.

## What is real

Kit, Tock and the Grand Keeper are made up. The proof is [Euclid's, Elements IX.20](https://mathcs.clarku.edu/~djoyce/java/elements/bookIX/propIX20.html); the lines A, B, Γ and the long line with one unit more at its end are his own picture of it. He worked in Alexandria around 300 BC, and the [lighthouse of Alexandria](https://en.wikipedia.org/wiki/Lighthouse_of_Alexandria) was built there early in the next century: square, then eight-sided, then round, with a statue on top, tritons at the corners and a ramp on arches. The surviving measurements come mostly from [a visitor of 1166](https://www.aramcoworld.com/articles/2015/travelers-of-alandalus-part-iii-ibn-alshaykh-and-the-lighthouse-of-alexandria). No picture of Euclid from his own time exists, so his face is invented. The biggest known prime, 2^136,279,841 − 1, has [41,024,320 digits](https://www.mersenne.org/primes/press/M136279841.html); the digits the ship flies over are its first and last 4,000.

## How it is made

Everything is made in code: Blender (EEVEE) for the pictures, numpy for the music and the sounds, and OpenAI voices for the lines in `script.json`.

| Step | Command |
|---|---|
| Script and voices | `python tools/mkscript.py`, `python tools/narrate.py`, `python tools/takes.py` |
| When everything happens | `tools/timing.py`; moments shared by picture and sound: `tools/events.py` |
| A few test pictures | `bash cache/tryat.sh <name> 3 640 keeper:0.9 hook:0.5` (each group gets a Blender of its own) |
| Soundtrack and captions | `python tools/sound.py` |
| All pictures | `bash tools/render.sh` (goes on from where it stopped) |
| The film | `python tools/finish.py 6` (every shot becomes a piece in `cache/pieces`; only shots whose pictures changed are made again) |
| Phone copy | `bash tools/small.sh out/the-last-lighthouse.mp4` |
| Trailer (1:04) | `python trailer/tools/narrate.py`, `trailer/tools/picture.py`, `trailer/tools/sound.py`, `trailer/tools/join.py`; the cut list is `trailer/tools/cut.py` |
| Poster (A3) | `bash poster/cache/full.sh` draws and letters it; the results are in `poster/out` |
| Copy with subtitles for Windows, and the subtitles as text | `sh tools/subtitles.sh`, `python tools/words.py` |
| Checks | `python tools/plan.py`, `python tools/events.py`, `python tools/check_sound.py <sound file>`, `python tools/snaps.py` |
| Search for things that jump, without drawing anything | `blender -b -P tools/pops.py -- 0/1 [shots a,b]`: everything that moves far on the screen in one picture and is calm before and after |
| Does the hammer stand on the ground? | `blender -b -P tools/reach.py` |

`space.py` is outer space, the lighthouses and the ships; `rooms.py` the party deck, the workshop and Alexandria; `cast.py` and `folk.py` the characters; `stage.py` cameras and acting; `shots_a.py`, `shots_b.py`, `shots_c.py` the 57 shots.

If a shot changes, render the whole shot again: swaying and blinking depend on the time.

## The Making Of

`making/` holds the last part of the film: where the story came from, how the arithmetic was checked, and how a lighthouse is built, from its shape to its lamp. `out/the-last-lighthouse-story.mp4` is the film without it, `out/the-making-of.mp4` is that part alone.

    python making/tools/mkscript.py; python making/tools/narrate.py          # the words and the voices
    python making/tools/timing.py                                            # when everything happens
    bash making/tools/sets.sh; python making/tools/assets.py                 # the lighthouse and the party hall from outside; pictures from the film
    python making/tools/pages.py film 4                                      # draws it
    python making/tools/sound.py                                             # the film's own band, and the captions
    python making/tools/join.py                                              # behind the film, as a chapter of its own

The last screen gives the address of the page that answers questions about the film, <https://toontalk.github.io/euclid/question/>. It was added on 29 December 2026 by `python tools/ask.py make light` in the `euclid` folder, which makes the last seconds again, five seconds longer; run it after `making/tools/join.py`.
