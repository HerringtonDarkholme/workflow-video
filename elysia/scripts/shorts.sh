#!/bin/sh
# Render the vertical shorts and finish their sound.
#
#     scripts/shorts.sh short_fast      # one short
#     scripts/shorts.sh                 # all five, one after another
#
# Each short renders like the film, in 30 s segments on three workers
# (nippo's `job`). Then the music bed goes under it: "Dreams" (CC0), steady
# at the film's under-the-voice level (bed() in src/tools: -39 dB, about
# 24 dB under the voice), faded in and out. The mix is set to -14 LUFS,
# -1.5 dBTP (two-pass loudnorm, YouTube's reference) and the picture is
# encoded once with libx264 for upload. Output: release/shorts/NAME.mp4.
#
# Narration first: hd run shorts
set -eu
cd "$(dirname "$0")/.."
mkdir -p tmp/shorts release/shorts
MUSIC=assets/music/dreams.mp3
MUSIC_DB=-39

names=${*:-short_ergonomic short_typesafe short_fast short_weeb short_rust}
for n in $names; do
  echo "$n: rendering"
  hd run --release -- job "$n" --out "tmp/shorts/$n.raw.mp4" --codec h264-hw --quality 80 --workers 3 --segment-seconds 30 >/dev/null
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "tmp/shorts/$n.raw.mp4")
  out=$(awk "BEGIN { printf \"%.2f\", $d - 1.5 }")
  bed="[1:a]aresample=48000,atrim=0:$d,asetpts=N/SR/TB,afade=t=in:d=0.5,afade=t=out:st=$out:d=1.5,volume=${MUSIC_DB}dB[m];[0:a][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.84:level=false"
  m=$(ffmpeg -nostats -i "tmp/shorts/$n.raw.mp4" -i "$MUSIC" -filter_complex "$bed,loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json[o]" -map "[o]" -f null - 2>&1 | sed -n '/^{/,/^}/p')
  v() { echo "$m" | sed -n "s/.*\"$1\" : \"\(.*\)\".*/\1/p"; }
  ffmpeg -y -v error -i "tmp/shorts/$n.raw.mp4" -i "$MUSIC" \
    -filter_complex "$bed,loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(v input_i):measured_TP=$(v input_tp):measured_LRA=$(v input_lra):measured_thresh=$(v input_thresh):offset=$(v target_offset):linear=true,aresample=48000[o]" \
    -map 0:v -map "[o]" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
    -c:a aac -b:a 192k -movflags +faststart "release/shorts/$n.mp4"
  echo "$n done: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "release/shorts/$n.mp4")s, $(ffmpeg -nostats -i "release/shorts/$n.mp4" -af ebur128=peak=true -f null - 2>&1 | grep -E '^ +(I:|Peak:)' | tr -s ' ' | tr '\n' ' ')"
done
