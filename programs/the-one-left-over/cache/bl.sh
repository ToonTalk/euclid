#!/bin/bash
# cache/bl.sh <script> args...: run a script of tools/ in Blender without its chatter
S=$1; shift; "/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 --python ../the-one-left-over/tools/$S -- "$@" 2>&1 | grep -E "^(BUILT|FRAME|INFO|DONE)|Error|error:|Traceback|File \"|^    " | grep -v HIPEW
