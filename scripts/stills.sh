#!/bin/sh
# Render a still near the end of each listed unit (85% through), then
# tile them four to an image for review: review/film/sheet-<first>.png
set -e
cd "$(dirname "$0")/.."
for u in "$@"; do
  t=$(awk -v u="$u" '$1==u {printf "%d", ($4 + 0.85*$6)*1000}' tmp/timeline.txt)
  hd run --release -- still durable_execution --at "$t" --out "review/film/$u.png" >/dev/null 2>&1 || echo "still failed: $u"
done
set -- "$@"
while [ $# -gt 0 ]; do
  a=$1; b=${2:-$1}; c=${3:-$1}; d=${4:-$1}
  ffmpeg -y -v error -i review/film/$a.png -i review/film/$b.png -i review/film/$c.png -i review/film/$d.png \
    -filter_complex "[0]scale=960:540[a];[1]scale=960:540[b];[2]scale=960:540[c];[3]scale=960:540[d];[a][b][c][d]xstack=inputs=4:layout=0_0|w0_0|0_h0|w0_h0" review/film/sheet-$a.png
  shift; [ $# -gt 0 ] && shift; [ $# -gt 0 ] && shift; [ $# -gt 0 ] && shift
done
