#!/bin/bash
# tools/web.sh [pebble|first|clay|lighthouse|soccer|trailers]: the smaller copies of the films that the pages play (GitHub takes no file over 100 MB), with captions, posters and covers
cd "$(dirname "$0")/.." && H=.. && FF=$(python -c "import imageio_ffmpeg as f; print(f.get_ffmpeg_exe())"); mkdir -p pebble/first pebble/clay lighthouse soccer trailer; BT="-colorspace bt709 -color_primaries bt709 -color_trc bt709"
two() {  # source, target, width, video kbit/s, threads: two passes, so that the file has exactly the size there is room for
  L=$(mktemp -u ./pass.XXXXXX); "$FF" -hide_banner -loglevel error -y -i "$1" -map 0:v -vf "scale=$3:-2:flags=lanczos,format=yuv420p" -c:v libx264 -preset slow -b:v $4k -maxrate $(($4*3))k -bufsize $(($4*6))k -threads $5 -pass 1 -passlogfile $L -f null - && \
  "$FF" -hide_banner -loglevel error -y -i "$1" -map 0:v -map 0:a -map_metadata 0 -map_chapters 0 -vf "scale=$3:-2:flags=lanczos,format=yuv420p" $BT -c:v libx264 -preset slow -b:v $4k -maxrate $(($4*3))k -bufsize $(($4*6))k -threads $5 -pass 2 -passlogfile $L -c:a aac -b:a 128k -ar 48000 -movflags +faststart "$2"; rm -f $L*; }
vtt() { "$FF" -hide_banner -loglevel error -y -i "$1" -map 0:s:0 "$2"; }
P=$H/one-more-pebble-watercolor; L=$H/last-lighthouse; S=$H/the-one-left-over; T=$H/euclid-trilogy
case "$1" in
  pebble) two $P/out/one-more-pebble-watercolor.mp4 pebble/film.mp4 1280 980 4; vtt $P/out/one-more-pebble-watercolor.mp4 pebble/film.vtt;;
  first) two $H/one-more-pebble/out/one-more-pebble.mp4 pebble/first/film.mp4 1920 1400 4; vtt $H/one-more-pebble/out/one-more-pebble.mp4 pebble/first/film.vtt;;
  clay) two $H/one-more-pebble-clay/out/one-more-pebble-clay.mp4 pebble/clay/film.mp4 1920 1400 4; vtt $H/one-more-pebble-clay/out/one-more-pebble-clay.mp4 pebble/clay/film.vtt;;
  lighthouse) two $L/out/the-last-lighthouse.mp4 lighthouse/film.mp4 1920 1120 4; vtt $L/out/the-last-lighthouse.mp4 lighthouse/film.vtt;;
  soccer) two $S/out/the-one-left-over.mp4 soccer/film.mp4 1280 1100 4; vtt $S/out/the-one-left-over.mp4 soccer/film.vtt;;
  trailers) for q in "$P/out/one-more-pebble-trailer.mp4 pebble" "$L/out/the-last-lighthouse-trailer.mp4 lighthouse" "$S/trailer/out/the-one-left-over-trailer.mp4 soccer" "$T/out/three-stories-one-proof.mp4 trailer"; do set -- $q; two $1 $2/trailer.mp4 1920 3600 4; vtt $1 $2/trailer.vtt; done;;
esac
ls -la pebble pebble/first pebble/clay lighthouse soccer trailer | grep "mp4\|vtt"
