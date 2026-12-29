# One More Pebble, in clay

The clay animation version of [One More Pebble](../one-more-pebble/README.md), made on 26 December 2026: the same story, proof, voices, music and timing (7:55), with every picture made again as if it had been modeled in clay and moved by hand. No real clay was used: it is made in Blender, in code. On the web: <https://toontalk.github.io/euclid/pebble/clay/>.

- `out/one-more-pebble-clay.mp4`: the film, 1920 × 1080. `.mkv`: the same with subtitles that Windows Media Player can switch on. `-small.mp4`: the copy for a phone. `film.srt` and `-subtitles.txt`: the captions by themselves.

The proof step by step, what is real and what is made up, and how the sound was made are all in the README of the first version; `script.json`, `audio/` and `tools/plan.py` are copies of its files.

The last screen gives the address of the page that answers questions about the film, <https://toontalk.github.io/euclid/question/>. It was added on 29 December 2026 by `python tools/ask.py make clay` in the `euclid` folder, which makes the last seconds again, five seconds longer; run it after `tools/finish.py`.

## What makes it clay

| What | Where |
|---|---|
| One material for everything: soft lumps, thumbprints with ridges, uneven color. Ridges fade where the picture is too coarse to show them. The marks are kept with the points of each thing (`rest`), so they stay on an arm that bends | `tools/clay.py`: `surface`, `prints`, `keep_rest` |
| Twelve poses a second, each on the screen for two pictures, counted from the start of each shot | `timing.py`: `pose_of`, `poses` |
| The clay is touched again for every pose: skin and clothes change a little, heads do not come back to quite the same place, lamps flicker by about 1% | `CL.tick`, `alive=True`; `act` in `film.py`; `flick` in `world.py` |
| Mouths are one of seven shapes | `MOUTHS` in `film.py` |
| Hair, beard and fur: pellets pressed on one by one | `clay.py`: `spread_on`, `pellets` |
| The lake: 84 rolls of blue clay creeping toward the shore, with white clay where they break, moved every fourth picture | `world.py`: `water`, `waves` |
| The sky: smeared strokes, clouds of flattened balls, stars that are little balls | `world.py`: `sky` |
| Fire: six modeled fires, one after another | `world.py`: `Fire` |
| Numbers and words: cut from a slab and rubbed round | `clay.py`: `letters`; `text` and `ink` in `film.py` |
| The title | `tools/title.py` → `title/`, laid over the film by `finish.py` |
| Less in focus, softer shadows, as on a small set | `MINI` in `base.py` |

One correction: the lines on Euclid's papyrus are now true to scale (2, 3 and 5; then 30 and 1 more).

## Commands

| Step | Command |
|---|---|
| A few test pictures | `bash cache/try.sh <name> 3 800 girl:0.5,fire:0.8 last:0.5` |
| A short moving piece with sound | `bash cache/clip.sh <name> <from s> <seconds>` |
| Rough film, and sheets of it | `bash cache/rough.sh`, `python cache/rsheet.py out.jpg 0 48` |
| Title | `blender -b -P tools/title.py --` |
| All pictures (5,650 poses) | `bash tools/render.sh` (goes on from where it stopped) |
| The film and its copies | `python tools/finish.py 6`, `bash tools/small.sh out/one-more-pebble-clay.mp4`, `sh tools/subtitles.sh`, `python tools/words.py` |
| Checks | `bash cache/after.sh` (copies, picture counts, loudness, captions), `python cache/popsf.py` (single odd pictures), `python cache/jumpf.py` (sudden changes inside a shot) |

State on 26 December 2026: finished. 5,650 poses, 11,274 pictures, 113 captions, −16 LUFS; every scene looked at on contact sheets.
