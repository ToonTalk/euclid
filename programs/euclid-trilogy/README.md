# Three stories, one proof

A one-minute trailer for three films about Euclid's proof that the prime numbers never run out:

| Film | Picture of the proof | Look |
|---|---|---|
| One More Pebble (`../one-more-pebble-watercolor`) | pebbles that make rectangles, and one more pebble | watercolor |
| The Last Lighthouse (`../last-lighthouse`) | lighthouses that all flash at once, and the beat after | science fiction |
| The One Left Over (`../the-one-left-over`) | teams with nobody left over, and one more child | oil paint |

The band plays one tune in three costumes: marimba and thumb piano for the pebbles, horns and strings for the lighthouses, bouzouki and accordion for soccer. On the end card they all play together. The pebble, the dark beat and the child at the gate share one note that does not fit, until the last chord.

| Step | Command |
|---|---|
| New lines | `python tools/narrate.py` (the narrator of the pebble film; everything else is said by the characters in their own films) |
| What is on the screen when | `tools/cut.py` (run it to see every shot and line with its time) |
| The noises of the two older films without their bands | `python tools/noises.py ../one-more-pebble-watercolor 0.5 pebble`, `python tools/noises.py ../last-lighthouse 0.5 lighthouse` |
| Pictures | `python tools/picture.py 2` |
| Sound and captions | `python tools/sound.py` |
| The trailer | `python tools/join.py` -> `out/three-stories-one-proof.mp4` |

An idea by Ken Kahn. Stories, pictures and music made in code by Claude, an AI. Voices by OpenAI.

`tools/link.py make` then adds the last page to all four trailers: where the whole films can be seen (<https://toontalk.github.io/euclid/>). It keeps each trailer as it was in `cache/base`.
