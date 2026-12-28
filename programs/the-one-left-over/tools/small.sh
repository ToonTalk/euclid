#!/bin/bash
# tools/small.sh <film.mp4> [video kb/s] [width] [sound kb/s]: a smaller copy, easy to send to a phone (1280 x 720, about 25 MB for this film), saved beside it as <film>-small.mp4
F=$1; K=${2:-385}; W=${3:-1280}; A=${4:-88}; O=${F%.mp4}-small.mp4; FF=$(python -c "import imageio_ffmpeg as f; print(f.get_ffmpeg_exe())"); T=$(mktemp -d)
X="-vf scale=$W:$((W * 9 / 16)):flags=lanczos,hqdn3d=1.5:1.5:4:4 -c:v libx264 -preset slower -b:v ${K}k -threads ${THREADS:-10} -passlogfile $(cygpath -m "$T")/p"
"$FF" -hide_banner -loglevel error -y -i "$F" $X -pass 1 -an -sn -f null - && "$FF" -hide_banner -loglevel error -y -i "$F" -map 0:v -map 0:a -map 0:s $X -pass 2 -c:a aac -b:a ${A}k -c:s copy -disposition:s:0 0 -movflags +faststart "$O"
rm -r "$T"; ls -la "$O"
