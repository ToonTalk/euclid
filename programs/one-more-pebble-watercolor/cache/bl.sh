#!/bin/bash
# cache/bl.sh <script> args...: run a script in Blender without its chatter
S=$1; shift; "/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 --python ../one-more-pebble-watercolor/tools/$S -- "$@" 2>&1 | grep -E "^(BUILT|FRAME|INFO)|Error|error:|Traceback|File \"|^    " | grep -v HIPEW
