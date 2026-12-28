#!/bin/bash
# renders the two scenes of page stages and page hall (making/cache/set)
cd "$(dirname "$0")/../.."; O=../last-lighthouse/making/cache/set; B="bash cache/bl.sh ../making/tools/theater.py"
$B hall lamp $O/hall 223 0:223:2 1920 & $B hall lamp $O/hall 223 1:223:2 1920 & wait
($B house gray $O/gray 386 0:280:1 1920; $B house color $O/color 386 244:320:1 1920) & ($B house night $O/night 386 280:362:1 1920; $B house lamp $O/lamp 386 324:386:1 1920) & wait
