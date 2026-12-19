#!/bin/sh
# Finish the film: mix the music bed under the render, then master it.
#
#     hd run --release -- job film --out review/film/elysia-stage-cut.mp4 \
#       --codec h264-hw --quality 70 --workers 3 --segment-seconds 30
#     scripts/master.sh
#
# The bed (hd run music_mix) goes under review/film/elysia-stage-cut.mp4
# into elysia-stage-cut.music.mp4; that is set to -16 LUFS, -1.5 dBTP
# (two-pass loudnorm), the picture copied, into elysia-stage-cut-final.mp4.
set -eu
cd "$(dirname "$0")/.."
hd run music_mix
in=review/film/elysia-stage-cut.music.mp4
out=review/film/elysia-stage-cut-final.mp4
m=$(ffmpeg -nostats -i "$in" -vn -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
v() { echo "$m" | sed -n "s/.*\"$1\" : \"\(.*\)\".*/\1/p"; }
ffmpeg -y -v error -i "$in" \
  -af "loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=$(v input_i):measured_TP=$(v input_tp):measured_LRA=$(v input_lra):measured_thresh=$(v input_thresh):offset=$(v target_offset):linear=true,aresample=48000" \
  -c:v copy -c:a aac -b:a 192k -movflags +faststart "$out"
echo "$out: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$out")s, $(ffmpeg -nostats -i "$out" -af ebur128=peak=true -f null - 2>&1 | grep -E '^ +(I:|Peak:)' | tr -s ' ' | tr '\n' ' ')"
