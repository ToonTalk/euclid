#!/bin/sh
# The full-size film as .mkv, with subtitles that Windows Media Player can turn on and off (it does not see the ones inside an .mp4).
# Picture and sound are copied, not made again.  sh tools/subtitles.sh  ->  out/one-more-pebble-watercolor.mkv
cd "$(dirname "$0")/.." || exit 1
FF=$(python -c "import imageio_ffmpeg as i;print(i.get_ffmpeg_exe())")
"$FF" -hide_banner -loglevel error -y -i out/one-more-pebble-watercolor.mp4 -i out/film.srt -map 0:v -map 0:a -map 1:s -c:v copy -c:a copy -c:s srt \
  -metadata:s:s:0 language=eng -metadata:s:s:0 title=English -disposition:s:0 0 -default_mode infer_no_subs out/one-more-pebble-watercolor.mkv
