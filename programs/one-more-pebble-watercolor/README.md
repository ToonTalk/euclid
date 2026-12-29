# One More Pebble, in watercolor

The 7:50 film "One More Pebble" painted again, with a Making Of of 3:18 behind it (11:07 in all): the same story, voices, music, subtitles and timing, with every picture made as a watercolor on paper. Computer-made, not painted by hand. On the web: <https://toontalk.github.io/euclid/pebble/>.

It starts from the clay version (`../one-more-pebble-clay`), whose shapes, scenes and twelve poses a second it keeps; neither that folder nor the first film is changed.

## How a picture is made

1. `tools/film.py` in Blender 5.2 (EEVEE) builds each scene. `tools/paint.py` is the one material for everything. It does not make a finished picture but writes down three: the paint (`f00000.png`), the light (`f00000_light.png`), and how much pigment settled, which thing it is and how wet the paper was (`f00000_info.png`).
2. `tools/wash.py` paints from those three, in numpy: a few glazes of light and shadow, detail gathered into washes, wet-in-wet for what is far from the point of interest, pigment pooled at the edges and in the hollows of the paper, pencil lines, stars as masking fluid, indigo instead of black, and a border where the painting stops short of the edge of the sheet. The edges take four turns, a new one every quarter of a second, so the picture breathes a little without flickering.
3. `tools/finish.py` paints every pose, lets the film bloom out of an empty sheet and back into it, brings a new time of day in as wet paint, and joins the shots with sound and subtitles.

## To make it again

    bash tools/render.sh                                        # 5,650 poses into frames/, can be stopped and started again
    python tools/finish.py 6                                    # out/one-more-pebble-watercolor.mp4
    bash tools/small.sh out/one-more-pebble-watercolor.mp4      # a small copy to send
    bash cache/rough.sh; python cache/look.py cache/look.jpg 0 470 4 8 320      # a small rough film, and a painted contact sheet of it

## The Making Of

`making/` holds the last three minutes, which look like a sketchbook: where the story came from, a summary of the prompts, and how a painting is built up wash by wash. Everything on its pages is real: pictures from the film and from its earlier versions, the three records Blender writes, lines of the program. `out/one-more-pebble-watercolor-story.mp4` is the film without it, `out/the-making-of.mp4` is that part alone.

    python making/tools/takes.py                                # the voice (making/script.json), several takes, the best one kept
    python making/tools/timing.py                               # when every word is said, and when every page turns
    blender -b --factory-startup -P making/tools/theater.py -- making/cache/th 114 0 1 1920      # the gray 3D set
    python making/tools/assets.py; python making/tools/stages.py           # moments from the films; one painting stopped after every step
    python making/tools/pages.py wall; python making/tools/pages.py film 5      # all paintings side by side; then the pages themselves
    python making/tools/sound.py; python making/tools/captions.py; python making/tools/join.py

`tools/finish.py` still makes the film without the Making Of under the name `out/one-more-pebble-watercolor.mp4`; run `making/tools/join.py` after it to put the Making Of back. The closing credits are in two places: `TITLES` in `tools/finish.py` (the end of the story) and `end` in `making/tools/pages.py` (the last page).

The last screen gives the address of the page that answers questions about the film, <https://toontalk.github.io/euclid/question/>. It was added on 29 December 2026 by `python tools/ask.py make water` in the `euclid` folder, which makes the last seconds again, five seconds longer; run it after `making/tools/join.py`.

## The poster

`poster/` holds the A3 poster (3508 x 4961, 300 dots an inch). `poster/tools/scene.py` builds its scene in Blender with the film's own figures, `poster/tools/pwash.py` lets the film's painter work on an upright sheet of any size, and `poster/tools/poster.py` paints it and adds the words (`words=0` leaves them out).

    blender -b --factory-startup -P poster/tools/scene.py -- 4961 48 C:/.../poster/cache/full      # full path; about a minute
    python poster/tools/poster.py poster/cache/full poster/out/one-more-pebble-poster.png          # about two minutes
    bash poster/cache/d.sh draft 1100                                                              # a quick draft

The PDF (`-A3.pdf`) and the small JPG beside the PNG are made from it with Pillow.

## The trailer

`trailer/` holds the 1:04 trailer. Its pictures are painted again from the poses in `frames/`, so paint can bloom and run where the film has a plain cut; the lines spoken by the characters stay with their lips, and the storyteller's lines are new. It asks the question and does not give the answer away.

    python trailer/tools/takes.py -n 4          # the new lines (trailer/script.json), the best of four takes
    python trailer/tools/timing.py              # the cut list
    python trailer/tools/paint.py sheet trailer/cache/s.jpg 7 366 1.0,2.6,3.3      # a quick look at any moments
    python trailer/tools/hits.py; python trailer/tools/sound.py        # when pebbles land; music, sounds, captions
    python trailer/tools/paint.py film 6; python trailer/tools/join.py             # out/one-more-pebble-trailer.mp4
