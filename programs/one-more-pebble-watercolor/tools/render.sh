#!/bin/bash
# tools/render.sh: every picture of the film, into frames/, with two Blenders at once. Pictures already there are skipped, so it can be stopped and started again.
R=../one-more-pebble-watercolor; O=$R/frames; mkdir -p $O; e=0
part() { for k in 1 2 3; do nice -n 10 "/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 --python $R/tools/film.py -- --part $1/2 --width 1920 --samples 16 --out $O > "$O/log_$1.txt" 2>&1 && return 0; sleep 5; done; echo "part $1 failed"; return 1; }
part 0 & a=$!; part 1 & b=$!; wait $a || e=1; wait $b || e=1; echo "$(ls $O/f?????.png | wc -l) pictures, exit $e, $(date +%H:%M)"; exit $e
